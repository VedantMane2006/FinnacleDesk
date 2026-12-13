"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase and collapse whitespace to single spaces."""
    return " ".join(vendor.lower().split())


def _rupees(amount: float) -> str:
    """Format amount as rupees: ₹1,800 or ₹1,234.56."""
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Build the duplicate set from earlier claims (one lookup per check)
    earlier_set = {
        (_normalize_vendor(ec["vendor"]), ec["expense_date"])
        for ec in earlier_claims
    }
    
    # Parse expense date to a date object for arithmetic
    expense_date_obj = date.fromisoformat(claim["expense_date"])
    
    # Check FIN-001: meal limit by grade
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    if limit is not None:
        fin001_passed = claim["amount"] <= limit
        fin001_checked = f"{_rupees(claim['amount'])} against limit {_rupees(limit)} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no known limit"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit",
        "checked": fin001_checked,
        "passed": fin001_passed,
    }
    
    # Check FIN-003: 30-day deadline
    age_days = (today - expense_date_obj).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Within 30 days",
        "checked": f"expense date {claim['expense_date']} is {age_days} days old (limit {max_age})",
        "passed": fin003_passed,
    }
    
    # Check FIN-008: duplicate
    norm_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (norm_vendor, claim["expense_date"]) in earlier_set
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor and date against {len(earlier_claims)} earlier claims",
        "passed": not is_duplicate,
    }
    
    # Collect all three checks
    checks = [fin001_check, fin003_check, fin008_check]
    
    # Determine decision and decided_by
    if is_duplicate:
        # Duplicate wins over deadline
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Deadline failure
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and not is_duplicate:
        # All three passed
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or no limit: manager review
        decision = "manager_review"
        decided_by = ""
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
