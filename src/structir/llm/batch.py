from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Callable

from .cache import SqliteCache
from .client import LLMClient, LLMError


@dataclass
class Result:
    text: str | None
    error: str | None = None
    cached: bool = False


def run_prompts(client: LLMClient, prompts: list[str], cache: SqliteCache | None = None, workers: int = 8,
                max_tokens: int = 1024, temperature: float = 0.0, max_errors: int = 50,
                progress: Callable[[int, int], None] | None = None) -> list[Result]:
    """Run prompts concurrently, in order of input. Cached prompts never reach the client. Errors are captured per prompt;
    the run aborts (cache keeps everything done so far) once more than `max_errors` have failed."""
    out: list[Result | None] = [None] * len(prompts)
    todo: list[tuple[int, str, str]] = []
    for i, p in enumerate(prompts):
        key = SqliteCache.key(client.name, p, max_tokens, temperature)
        hit = cache.get(key) if cache is not None else None
        if hit is not None:
            out[i] = Result(hit, cached=True)
        else:
            todo.append((i, p, key))
    done, errors = len(prompts) - len(todo), 0

    def work(item):
        i, p, key = item
        try:
            text = client.complete(p, max_tokens=max_tokens, temperature=temperature)
        except LLMError as e:
            return i, Result(None, str(e))
        if cache is not None:   # NOT `if cache:` -- SqliteCache defines __len__, so an empty cache is falsy
            cache.put(key, client.name, text)
        return i, Result(text)

    if progress:
        progress(done, len(prompts))
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(work, t) for t in todo]
        for f in as_completed(futs):
            i, r = f.result()
            out[i] = r
            done += 1
            errors += r.error is not None
            if progress:
                progress(done, len(prompts))
            if errors > max_errors:
                for g in futs:
                    g.cancel()
                raise RuntimeError(f"aborting: {errors} failed calls (progress is cached; fix the cause and re-run to resume)")
    return [r if r is not None else Result(None, "not run") for r in out]
