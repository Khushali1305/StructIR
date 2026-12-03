# Annotation guidelines v0.1 (pilot)

**Task.** For each pair you see a QUERY, the ORIGINAL instruction and the CHANGED instruction. Annotate the **CHANGED instruction only**: list the
atomic statements about what makes a document relevant or not relevant, give each a role, and connect them where the text itself connects them.
Text inside `[[ ]]` in the template is new or rewritten compared to the original; the tool marks which atoms fall inside it automatically.

**Independence rules (important).** Annotate *before* looking at: relevance judgments or documents, another annotator's file, or any machine
(including Claude) output for these pairs. Do not change guidelines mid-way; write problems into `ambiguities`/`notes` and finish. Time yourself.

## 1. What to annotate
Annotate a sentence/phrase only if it **states a relevance condition**. Trigger words: *relevant, not relevant, irrelevant, must, only, exclude,
ignore, disregard, do not return, not interested, pertinent, unless, if*.
Do **not** annotate: the general topic or information requests ("Tell me about X", "Name the restaurants..."), background, definitions, examples
("Examples of new steps would be ..."). If you are unsure, skip it and add a note under `ambiguities` (tag: `implicit`).

## 2. Atoms
One atom = the **shortest verbatim phrase** that carries one condition. Copy it exactly (case-sensitive; the instruction is whitespace-collapsed).
If the phrase occurs more than once add `nth: 2` (etc.). Never type character offsets; the tool computes them.
Fields: `id` (a1, a2, ...), `quote`, `role`.

| role | use when the text says | example (synthetic) |
|---|---|---|
| `MUST` | a relevant document must/only/has to have this | "Relevant documents *report empirical evidence*" |
| `MUST_NOT` | documents with this are excluded (not relevant, ignore, disregard, do not return, exclude) | "*Documents concerning only developed countries* are not relevant" |
| `CONDITION` | the phrase is only a part of a relation (section 3) | "*Policy-focused documents* ... only if ..." |

Rules of thumb: quote the **content condition**, not the verdict words ("are not relevant"). "Only X are relevant" -> `MUST` X. "If the document
discusses Z, ignore it" -> `MUST_NOT` Z (an if-then whose consequence is "not relevant" is just an exclusion).
List separate exclusions as separate `MUST_NOT` atoms even when one sentence joins them ("X or Y are not relevant" -> two atoms).
Dates/metadata ("articles from 1990") are annotated like any other condition.

## 3. Relations (`rules:`)
| type | write it when | fields | semantics |
|---|---|---|---|
| `OR` | relevant if **at least one** of several things holds | `role: MUST`, `members: [..]` | one of them suffices |
| `AND` | excluded only if **all** hold ("not relevant if it is both X and Y") | `role: MUST_NOT`, `members: [..]` | |
| `ONLY_IF` | "A is relevant **only if** B" | `subject: A, requirement: B` (both `CONDITION`) | A => B. It does **not** mean B => A |
| `IMPLIES` | "if A then (a doc property) B" | `antecedent`, `consequent` (both `CONDITION`) | A => B |
| `EXCEPTION` | "X is not relevant **unless** E" | `rule: X` (a `MUST_NOT` atom), `exception: E` (`CONDITION`) | X excludes unless E holds |

`OR` over exclusions and `AND` over requirements are **rejected** by the validator: they mean the same as separate atoms. Each `MUST`/`MUST_NOT`
atom may be used by at most one relation. Every `CONDITION` atom must be used by a relation.

Worked example (synthetic). *"Relevant documents report measured pollutant concentrations. Literature reviews are not relevant unless they also report new measurements."*
```yaml
atoms:
  - {id: a1, quote: "report measured pollutant concentrations", role: MUST}
  - {id: a2, quote: "Literature reviews", role: MUST_NOT}
  - {id: a3, quote: "report new measurements", role: CONDITION}
rules:
  - {type: EXCEPTION, rule: a2, exception: a3}
```
*"Policy-focused documents are relevant only if they report measured effects on adoption."*
```yaml
atoms:
  - {id: a1, quote: "Policy-focused documents", role: CONDITION}
  - {id: a2, quote: "report measured effects on adoption", role: CONDITION}
rules:
  - {type: ONLY_IF, subject: a1, requirement: a2}
```

## 4. When the schema cannot express the text
Keep the whole phrase as **one** atom (best-effort role) and record it: `ambiguities: ["complex_condition: <short why>"]`. Typical cases: a
condition with an internal negation ("mention the company but do not mention the export"), quantities/ranges, comparisons, nested "if" inside "unless".
Other tags for `ambiguities`: `scope` (unclear what the condition covers), `implicit` (you skipped something), `metadata`, `contradiction`.
Do **not** invent PREFER/soft preferences; v0.1 has no such role.

## 5. Files and commands
`status: todo` -> `draft` -> `final`. Validate any time:
`python scripts/validate_annotations.py --pairs pairs.jsonl --file A1.yaml --out A1.compiled.jsonl`
The validator prints what to fix (quote not found, unknown atom, wrong role for a relation, ...). Only `final` pairs count.

## 6. Reporting notes (for the write-up)
Agreement (`scripts/annotation_agreement.py`) gives span F1 (IoU >= 0.5), role agreement on matched spans, and presence-agreement/kappa for roles
and relation types. With ~12 pairs these are indicative only (unstable kappa, skewed prevalence): always report the counts. A comparison between
one human and a machine draft is **not** inter-annotator agreement and must be labelled as such.
