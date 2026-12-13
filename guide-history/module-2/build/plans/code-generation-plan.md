# Code Generation Plan — Module 2

This plan lists the steps to implement the three functions. Each step has a checkbox that I'll tick when it's done.

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
- [x] Calculate each rule's text: from the end of its heading line to the start of the next heading (or end of text if it's the last rule)
- [x] Strip leading/trailing whitespace from the text
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Return the list of rule dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Why this order:** The pattern matching finds the boundaries, then we extract the text between them. Building `full_content` last ensures it uses the cleaned text.

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract the results: iterate over `ids[0]`, `distances[0]`, and `metadatas[0]` (Chroma wraps them in lists)
- [x] For each result, calculate score as `max(0.0, min(1.0, 1.0 - distance))`
- [x] Build a passage dict with `rule_id`, `title`, `text`, `source` from metadata, plus `score`
- [x] Return the list of passages (already sorted best-first by Chroma)

**Why this order:** We need the question vector before querying. Chroma returns the closest matches, so we just transform the results and add scores.

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs from the passages: `{p["rule_id"] for p in passages}`
- [x] Find all rule IDs in the reply using `RULE_ID.findall(reply)` (the `RULE_ID` regex is already defined at the top of the file)
- [x] Walk through the found IDs in order, keeping only those in the passages set
- [x] Deduplicate: use a set to track already-seen IDs, skip duplicates
- [x] Return the filtered list in order of first mention

**Why this order:** Building the passages set first makes the lookup fast. Walking in order preserves the reply's citation order. Deduplicating ensures each ID appears once.

---

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all non-live tests pass
- [x] If any test fails, fix the issue and re-run

**Expected output:** Something like `6 passed, 1 skipped` (the live test is skipped without RUN_LIVE=1).

---

## Step 5: Build the index and test integration
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Check that FIN-001 is cited and appears in the citations list
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation for FIN-099 appears (made-up ID)

**Expected:** Index builds successfully, CLI questions return correct citations.

---

## Step 6: Run code quality checks
- [x] Run `uv run check.py`
- [x] Verify every line passes (linters, formatters, type checks)
- [x] Fix any issues and re-run until clean

**Expected:** All checks PASS.

---

## Verification

After all steps are complete, I'll confirm:
1. All unit tests pass
2. Index builds with 12 rules
3. CLI integration shows correct citations
4. Code quality checks all pass
5. No keys leaked in code

Then the module is ready for the Finish stage.
