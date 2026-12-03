"""On-disk response cache (sqlite). Makes 100k-call runs resumable and re-runs free. Key = hash(model, prompt, max_tokens, temperature)."""
from __future__ import annotations

import sqlite3
import threading
from datetime import datetime, timezone

from structir.utils.hashing import sha256_json


class SqliteCache:
    def __init__(self, path: str):
        self._db = sqlite3.connect(path, check_same_thread=False, timeout=60)
        self._db.execute("CREATE TABLE IF NOT EXISTS responses (key TEXT PRIMARY KEY, model TEXT, response TEXT, created TEXT)")
        self._db.commit()
        self._lock = threading.Lock()

    @staticmethod
    def key(model: str, prompt: str, max_tokens: int, temperature: float) -> str:
        return sha256_json({"m": model, "p": prompt, "t": max_tokens, "T": temperature})

    def get(self, key: str) -> str | None:
        with self._lock:
            row = self._db.execute("SELECT response FROM responses WHERE key=?", (key,)).fetchone()
        return row[0] if row else None

    def put(self, key: str, model: str, response: str) -> None:
        with self._lock:
            self._db.execute("INSERT OR REPLACE INTO responses VALUES (?,?,?,?)",
                             (key, model, response, datetime.now(timezone.utc).isoformat(timespec="seconds")))
            self._db.commit()

    def __len__(self) -> int:
        with self._lock:
            return self._db.execute("SELECT COUNT(*) FROM responses").fetchone()[0]

    def close(self) -> None:
        self._db.close()
