# Module 4: Code Generation Plan

## Implementation Steps

### Step 1: Helper function to normalize vendor names
- [x] Write `_normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses all whitespace to single spaces using `" ".join(vendor.split())`
- [x] This helper makes the duplicate logic clear and testable

### Step 2: Helper function to format rupees
- [x] Write `_rupees(amount: float) -> str` that returns "₹X,XXX" or "₹X,XXX.XX" for the "checked" text
- [x] Use `f"₹{amount:,.0f}"` for whole numbers, `f"₹{amount:,.2f}"` otherwise
- [x] Check if the amount is a whole number with `float(amount).is_integer()`

### Step 3: Build the duplicate set from earlier_claims
- [x] Create a set comprehension that iterates over `earlier_claims`
- [x] Each entry is a tuple `(_normalize_vendor(claim["vendor"]), claim["expense_date"])`
- [x] Store in a variable `earlier_set` before running any checks

### Step 4: Parse the expense_date to a date object
- [x] Use `expense_date_obj = date.fromisoformat(claim["expense_date"])` to convert the string to a `datetime.date`
- [x] This lets us do date arithmetic for the deadline check

### Step 5: Check FIN-001 meal limit
- [x] Get the grade from `claim["grade"]`
- [x] Look up the limit in `rules["meal_limit"].get(grade)`
- [x] If the grade is not in the dictionary or is empty, `limit` will be `None`
- [x] Compare `claim["amount"] <= limit` if limit exists
- [x] Build check dict: `{"rule_id": "FIN-001", "name": "Meal limit", "checked": "<formatted comparison>", "passed": <bool>}`
- [x] The "checked" text format: "₹1,800 against limit ₹2,500 for grade 3" or "grade '' has no known limit" if limit is None

### Step 6: Check FIN-003 deadline
- [x] Calculate age: `age_days = (today - expense_date_obj).days`
- [x] Compare: `age_days <= rules["max_age_days"]`
- [x] Build check dict: `{"rule_id": "FIN-003", "name": "Within 30 days", "checked": "expense date YYYY-MM-DD is N days old (limit 30)", "passed": <bool>}`

### Step 7: Check FIN-008 duplicate
- [x] Normalize the claim's vendor: `norm_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if `(norm_vendor, claim["expense_date"])` is in `earlier_set`
- [x] Build check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor and date against N earlier claims", "passed": <bool>}`

### Step 8: Determine decision and decided_by
- [x] Collect the three checks in a list: `checks = [fin001_check, fin003_check, fin008_check]`
- [x] Logic:
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (deadline): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else (FIN-001 failed or no limit): `decision = "manager_review"`, `decided_by = ""`

### Step 9: Return the result dictionary
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`

### Step 10: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`

## Why These Steps

**Helper functions (Steps 1-2):** The vendor normalization logic appears multiple times (building the set and checking the claim), so a helper avoids duplication. The rupees formatter keeps the "checked" text readable and consistent with how `claim_decision.py` formats amounts.

**Duplicate set first (Step 3):** Build it once before any checks, so the lookup is O(1) no matter how many earlier claims exist. This is guardrail G4 from the requirements.

**Date parsing early (Step 4):** Parse once and use the date object for arithmetic, so we're comparing dates not strings (guardrail G3).

**Check order (Steps 5-7):** FIN-001, FIN-003, FIN-008 as the docstring specifies. All three checks run and record results even if one fails (the tests expect all three in the result).

**Decision logic (Step 8):** Duplicate wins over deadline (test requirement). "Approved" only if all three pass. Anything unclear goes to manager review (guardrail G2).

## Estimated Lines of Code
~50 lines (including helpers, checks, and decision logic)
