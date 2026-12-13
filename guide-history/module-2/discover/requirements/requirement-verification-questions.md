# Requirements Verification Questions — Module 2

Before writing the requirements document, I need to confirm a few design choices:

## Question 1: Rule text boundaries
When splitting the handbook, a rule's text runs from the end of its heading to the start of the next heading (or end of document). Should this include:
- A) Only the paragraph(s) immediately following the heading, stopping at the next `###` heading
- B) Everything up to the next heading, including any bullet lists or sub-sections
- C) Everything including blank lines, but trimmed at start and end
- D) Other (please describe)

**Recommended: B** — The handbook has lists and nested content, all part of a rule's meaning.

[Answer]: B

## Question 2: Empty or malformed rules
What should happen if the handbook has a heading that matches the pattern (e.g., `### **FIN-999 Title**`) but has no text before the next heading?
- A) Skip it entirely (don't add to the index)
- B) Include it with empty text
- C) Raise an error and stop indexing
- D) Other (please describe)

**Recommended: B** — Better to index it and get a low match score than to silently drop a rule.

[Answer]: B

## Question 3: Score range when distance is negative or > 1
Chroma returns a cosine distance. The score is `1 - distance`, clamped between 0 and 1. If distance is negative (rare, due to floating-point errors) or > 1, should we:
- A) Clamp to [0, 1]: `max(0, min(1, 1 - distance))`
- B) Raise an error
- C) Return the raw value
- D) Other (please describe)

**Recommended: A** — Defensive: handles edge cases without breaking the search.

[Answer]: A

## Question 4: Ordering when reply mentions the same rule ID twice
If the reply says "Per FIN-001... and also FIN-001 covers...", should `found_rule_ids()` return:
- A) `["FIN-001"]` (deduplicated, first mention only)
- B) `["FIN-001", "FIN-001"]` (all mentions)
- C) Other (please describe)

**Recommended: A** — The list is for citations; duplicates would confuse the UI.

[Answer]: A

## Question 5: Case sensitivity in rule ID matching
When scanning the reply for rule IDs, should the regex be:
- A) Case-sensitive (only uppercase IDs like FIN-001)
- B) Case-insensitive (also match fin-001 or Fin-001)
- C) Other (please describe)

**Recommended: A** — The handbook pattern is uppercase, and Gemini will follow that format in its reply.

[Answer]: A

## Assumptions I'm making

1. **The handbook format is stable**: All rules follow the `### **RULE-ID Title**` pattern. The `RULE_ID_PATTERN` regex in `build_index.py` captures group 1 as the ID and group 2 as the title.

2. **Chroma's query returns results sorted by distance**: The collection's `query()` method returns passages in order of increasing distance (closest first), so I don't need to re-sort.

3. **The TOP_K constant is respected**: Even if Chroma could return more, I limit results to `handbook_search.TOP_K` (currently 5).

4. **No multimodal content**: Rules are text-only; no images, tables or embedded documents to handle.

5. **The cleaned text is well-formed**: By the time `split_into_rules()` sees it, `clean_markdown()` has already removed Google Docs artifacts.

6. **Handler.py is correct as-is**: It already calls `search()` and `found_rule_ids()`, passes the passages to Gemini, and builds citations. I don't change it.

Please confirm the answers above, and let me know if any assumption is wrong.
