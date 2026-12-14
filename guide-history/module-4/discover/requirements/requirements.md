# Module 4: Requirements

## Goal
Build `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three business rules, in plain Python with no AI, files, database, or clock access. The function takes all inputs as arguments so it's easy to test and reason about.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from the rules dictionary. If the grade is unknown or has no limit, the claim goes to manager review (not approval). Amounts at or below the limit pass; amounts above fail.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`

### FR2: Check FIN-003 30-day deadline
Calculate the age of the expense by subtracting the expense date from today. If the age in days is at most `max_age_days` (30), the claim passes. At 31 days or more, it's refused with `decided_by` set to "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`

### FR3: Check FIN-008 duplicates
Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` once at the start. Normalize vendors by converting to lowercase and collapsing all whitespace runs to single spaces. If the current claim's (vendor, date) pair is in the set, refuse it with `decided_by` set to "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`

### FR4: Decide based on the three checks
- If FIN-008 (duplicate) fails, refuse with `decided_by` = "FIN-008" (duplicate wins over deadline)
- Else if FIN-003 (deadline) fails, refuse with `decided_by` = "FIN-003"
- Else if all three pass, approve with `decided_by` = "AUTO-001"
- Else (FIN-001 failed or grade unknown), manager review with `decided_by` = ""

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_a_duplicate_wins_over_the_deadline`

### FR5: Return decision structure
Return a dictionary with:
- `decision`: "approved", "refused", or "manager_review"
- `decided_by`: the rule ID that made the decision, or "" for manager review
- `checks`: list of three check dictionaries in order (FIN-001, FIN-003, FIN-008), each with `rule_id`, `name`, `checked` (what was compared), and `passed` (boolean)

**Test:** `test_each_check_says_what_was_compared`

## Guardrails

**G1: Pure function**  
`decide_claim()` has no side effects. It calls no AI, reads no files, queries no database, and reads no clock. Every input arrives as an argument. This makes the function deterministic and testable: the same inputs always give the same output.

**How enforced:** The function signature takes `claim`, `rules`, `earlier_claims`, and `today` as arguments. The code uses only these values and Python's standard library for date arithmetic and string operations.

**G2: Safe defaults**  
Anything unclear goes to manager review, never to automatic approval. Unknown grades, missing limits, and amounts over the limit all escalate to a human.

**How enforced:** The FIN-001 check only passes if the grade has a known limit and the amount is at or below it. All other cases set `decision` to "manager_review".

**G3: Dates compared as dates**  
The 30-day calculation uses `datetime.date` objects, not string comparison, so the arithmetic is correct across month and year boundaries.

**How enforced:** Parse `expense_date` with `date.fromisoformat()` and subtract from `today` (already a `date` object). The result is a `timedelta` with a `.days` attribute.

**G4: Efficient duplicate lookup**  
Build the duplicate set once from `earlier_claims`, so each check is O(1) regardless of how many claims the employee has filed.

**How enforced:** Create the set at the start of the function with a set comprehension. The FIN-008 check is a single `in` test.

## How Requirements Will Be Tested

| Requirement | Test method |
|---|---|
| FR1 meal limit | Unit tests with amounts at, below, and above limits for each grade; unknown grade |
| FR2 deadline | Unit tests with expense dates exactly 30 and 31 days old |
| FR3 duplicates | Unit tests with matching and non-matching (vendor, date) pairs; vendor normalization |
| FR4 decision logic | Unit tests for all paths: approved, refused (FIN-003 and FIN-008), manager review |
| FR5 structure | Unit test checks the shape of the returned dictionary and each check |
| G1 pure function | The function signature and test harness confirm no external dependencies |
| G2 safe defaults | Unit tests for unknown grade and over-limit amounts expect manager review |
| G3 date comparison | Unit tests with specific date arithmetic (30 vs 31 days) |
| G4 efficient lookup | Code review confirms set-based lookup; performance not measured in this module |

---

**Word count:** ~300 (body text, excluding tables and test names)
