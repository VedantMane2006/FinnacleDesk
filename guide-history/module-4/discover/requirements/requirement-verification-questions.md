# Module 4: Requirements Questions

## Question 1: Duplicate check priority
When a claim is both a duplicate (FIN-008) and past the 30-day deadline (FIN-003), which refusal reason should `decided_by` show?

A. FIN-008 (duplicate wins, as shown in test_a_duplicate_wins_over_the_deadline)  
B. FIN-003 (deadline check comes first in the order)  
C. Either one is acceptable  
D. Other (please describe)

**Recommended:** A — The test says "a duplicate wins over the deadline", so FIN-008 should be the `decided_by` value even though we check FIN-003 earlier.

[Answer]: A

---

## Question 2: What "checked" text format for FIN-001?
The check dictionary needs `"checked"` to say what was compared. For the meal limit check, what format?

A. "₹1,800 against limit ₹2,500 for grade 3"  
B. "1800.0 against limit 2500.0 for grade 3"  
C. "amount: 1800.0, limit: 2500.0, grade: 3"  
D. Other (please describe)

**Recommended:** A — Readable format with rupee symbol, matching how `claim_decision.py` formats amounts elsewhere.

[Answer]: A

---

## Question 3: Date comparison for FIN-003
The deadline is "at most max_age_days old". If today is 2026-12-09 and max_age_days is 30:
- 30 days ago is 2026-11-09 (passes)
- 31 days ago is 2026-11-08 (fails)

Is this calculation `(today - expense_date).days <= max_age_days`?

A. Yes, that's correct  
B. No, should be `< max_age_days` (30 days fails, 29 passes)  
C. No, need a different calculation  
D. Other (please describe)

**Recommended:** A — The tests confirm: 30 days passes, 31 fails, so `<=` is correct.

[Answer]: A

---

## Question 4: Vendor normalization for FIN-008
To compare vendors ignoring capitals and extra spaces, should I:

A. `.lower()` and collapse all whitespace to single spaces with `" ".join(vendor.split())`  
B. `.lower()` and `.strip()` only  
C. Remove all whitespace entirely  
D. Other (please describe)

**Recommended:** A — The test shows `"Cafe  Aroma "` (trailing space, double internal space) matching `"CAFE AROMA"`, so both case and all runs of whitespace need normalizing.

[Answer]: A

---

## Question 5: Check ordering and all-checks recording
Should the function:

A. Run all three checks and record all three in `checks`, even if an early one fails  
B. Stop at the first failure and only record checks up to that point  
C. Other (please describe)

**Recommended:** A — The tests call for all three checks in `result["checks"]` with rule IDs `["FIN-001", "FIN-003", "FIN-008"]`, regardless of which passes or fails.

[Answer]: A

---

## Assumptions

1. **Date parsing:** The `expense_date` arrives as a string "YYYY-MM-DD" and I'll parse it with `date.fromisoformat()`.

2. **Empty or missing grade:** If `claim["grade"]` is `""` or not in the meal_limit dictionary, the claim goes to manager_review (not approved), as the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms.

3. **Check dictionary shape:** Each check has exactly these keys: `rule_id`, `name`, `checked`, `passed`. The `name` can be a short human-readable description like "Meal limit" or "Within 30 days".

4. **Decision values:** Only three valid decisions: `"approved"`, `"refused"`, `"manager_review"`. Any unclear case defaults to `"manager_review"`.

5. **Earlier claims shape:** Each entry in `earlier_claims` has at least `vendor` and `expense_date`. I won't assume other fields are present.
