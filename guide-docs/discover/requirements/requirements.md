# Requirements — Module 2: RAG over the handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook, not from Gemini's general knowledge. The desk must cite only rules the search actually found, never made-up rule IDs.

## Functional requirements

### R1: Split the handbook into searchable passages
`split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of rule passages, one per rule, in handbook order. Each passage is a dict with:
- `rule_id`: the rule ID (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content, from the end of its heading to the start of the next heading or end of document, with leading/trailing whitespace trimmed. Includes bullet lists and all sub-sections.
- `full_content`: the text that will be embedded, in the format `"{rule_id} {title}\n\n{text}"`

The function uses the given `RULE_ID_PATTERN` regex, which matches headings like `### FIN-001 Meals` and captures group 1 (the ID) and group 2 (the title). Rules with empty text are included (not skipped).

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` pass. The saved handbook has 12 rules; FIN-001's text contains "2,500" but not "FIN-003".

---

### R2: Search for the closest handbook passages
`search(question)` in `handbook_search.py` takes a question string and returns the TOP_K (5) closest handbook passages, best match first. It:
1. Calls `embed_question(question)` to get the question's embedding vector
2. Calls `open_collection()` to get the Chroma collection
3. Queries the collection with the question vector
4. Returns a list of passage dicts, each with `rule_id`, `title`, `text`, `source` (from metadata), and `score`

The score is 1 minus the cosine distance Chroma returns, clamped to [0, 1]: `max(0, min(1, 1 - distance))`. A score near 1 means the passage's meaning is very close to the question; near 0 means unrelated.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass. With a fake index where FIN-003's vector is `[0, 1, 0]` and the question embeds to `[0.05, 1, 0]`, FIN-003 comes first with a score > 0.99.

---

### R3: Filter citations to only rules the search found
`found_rule_ids(reply, passages)` in `handbook_search.py` takes the AI's reply and the search results, and returns the list of rule IDs that:
- Appear in the reply (matched by the `RULE_ID` regex, case-sensitive: uppercase letters, hyphen, three digits)
- Are in the passages list (the search actually found them)
- In the order the reply first mentions them, deduplicated (each ID appears at most once)

This prevents the desk from citing made-up rules like FIN-099 when the search never found them.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` passes: reply mentions FIN-099 and FIN-001, passages contain FIN-001 and FIN-003, so the function returns `["FIN-001"]`. Also `test_a_made_up_rule_is_never_shown_as_a_source` passes: handler cites only FIN-001, not the made-up FIN-099.

---

## Guardrails

**G1: No API keys in code or logs**  
Keys stay in `.env`. Never print, search or display the contents of `.env`. To check for leaked keys in staged files, search only the file names: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`. This checks the staged files without printing key values.

**G2: No changes to given code**  
`handler.py`, the download and embedding in `build_index.py`, `open_collection()` and `embed_question()` in `handbook_search.py`, `tests/test_module2.py`, and all other given files are not modified. Only the three functions and optionally a new test file change.

**G3: No made-up rule IDs as sources**  
If Gemini's reply mentions a rule ID the search didn't find, that ID is never added to the citations list. The finance team must be able to trust every citation links back to a real handbook passage the search retrieved.

**How the code enforces this:**  
- **G1:** Keys are loaded from `.env` by `dotenv`; no key appears in source code or is printed to console. The key-check command searches only filenames.
- **G2:** The module's scope is limited to three functions. The locked test file ensures the given interfaces don't change.
- **G3:** `found_rule_ids()` filters the reply's IDs against the passages list before returning. Handler uses this filtered list to build citations, so a made-up ID never reaches the UI.

---

## How each requirement is tested

| Requirement | Test method | Expected result |
|-------------|-------------|-----------------|
| R1: Split into rules | `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` | 12 rules, each with correct ID, title, text boundaries |
| R2: Search closest passages | `pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` | FIN-003 first with score > 0.99; all passages have required fields and are sorted best-first |
| R3: Filter citations | `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` | Only IDs in passages are returned; made-up FIN-099 is not cited |
| Integration | `uv run build_index.py` | Ends with "Rules indexed: 12" |
| Integration | `uv run ask.py "What is my meal limit?" --as E012` | Cites FIN-001; citations list only rules the reply names |
| Integration | `uv run ask.py "What does rule FIN-099 say?" --as E012` | No citation for FIN-099 |
| All code quality | `uv run check.py` | Every line PASS |

This module is complete when all tests pass and the five success criteria in the module prompt show real output proving each one.
