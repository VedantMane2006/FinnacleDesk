# Execution Plan — Module 2

## Files to change

### 1. `build_index.py`
**Change:** Fill in `split_into_rules(text)` function (currently raises `NotImplementedError`).

**What it does:** Parse the cleaned handbook text using `RULE_ID_PATTERN` to find all rule headings. For each match, extract the rule ID (group 1) and title (group 2), then slice the text from the end of this heading to the start of the next heading (or end of document). Return a list of dicts with `rule_id`, `title`, `text`, and `full_content`.

**Why:** The handbook must be split into individual passages before embedding. Each rule becomes one vector in the index, so a search can find specific rules rather than the whole handbook.

---

### 2. `handbook_search.py`
**Change:** Fill in two functions:
- `search(question)` — currently raises `NotImplementedError`
- `found_rule_ids(reply, passages)` — currently raises `NotImplementedError`

**What `search()` does:** Call `embed_question(question)` to get the question's vector, call `open_collection()` to get the Chroma collection, then query the collection with that vector. Transform the results into a list of passage dicts with metadata fields (`rule_id`, `title`, `text`, `source`) plus a score calculated as `max(0, min(1, 1 - distance))`. Return up to TOP_K passages, best first.

**Why:** This is the retrieval step of RAG. The search finds handbook rules whose meaning is close to the question, so Gemini can answer from those rules instead of guessing.

**What `found_rule_ids()` does:** Use the `RULE_ID` regex to find all rule IDs mentioned in the reply. Build a set of IDs from the passages. Walk through the reply's IDs in order, keeping only those in the passages set, deduplicated.

**Why:** Gemini sometimes invents rule IDs (like FIN-099) that don't exist. This function filters the reply's citations to only real rules the search found, so the finance team can trust every source.

---

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module2.py` — Six tests covering splitting, searching, and filtering, plus one live test (skipped without RUN_LIVE=1).

2. **Index building:** `uv run build_index.py` — Should download the handbook (or use the saved copy), clean it, split into 12 rules, embed each, and store in Chroma. Last line: "Rules indexed: 12".

3. **CLI integration:** 
   - `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001 and show it in the citations list.
   - `uv run ask.py "What does rule FIN-099 say?" --as E012` — Should show no citation for FIN-099 (made-up ID).

4. **Code quality:** `uv run check.py` — Runs all linters and type checks. Must pass every line.

---

## What I will NOT do

- **Not changing given code:** The download, cleaning, embedding and storing logic in `build_index.py` stay as-is. The given helpers `open_collection()` and `embed_question()` in `handbook_search.py` are not modified. `handler.py`, `main.py`, `ui/`, and the locked test file are unchanged.

- **Not adding new features:** No query expansion, no reranking, no hybrid search, no caching. The module's scope is the three functions.

- **Not changing dependencies:** `chromadb` stays at 1.5.9 as pinned in `pyproject.toml`. No new packages.

- **Not building a web UI test:** The success criteria test through the CLI (`ask.py`). The web UI uses the same handler, so if CLI works, the web UI works.

---

## Summary

**One unit of work:** Fill three functions in two files, verify with unit tests, integration tests via CLI, and code quality checks. The desk will then answer Finance questions from the handbook and cite only real rules.
