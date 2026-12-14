# Module 4: Audit Trail

## Start, 2026-12-13T15:17:18Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code, tests, and rule card. Created `guide-docs/guide-state.md` and started the audit trail.

**Decision:** Module 4 starts now. I will write the requirements questions next.

## Requirements, 2026-12-13T15:32:55Z
**Student said:** "Answered the questions. Proceed."

**Done:** Wrote requirement-verification-questions.md with 5 questions about edge cases (duplicate vs deadline priority, formatting, date arithmetic, vendor normalization, check recording). Student answered all with option A (my recommendations). Wrote requirements.md covering the three rules (FIN-001, FIN-003, FIN-008), the decision logic, and four guardrails (pure function, safe defaults, date comparison, efficient lookup).

**Decision:** Requirements approved. Moving to execution plan next.

## Execution Plan, 2026-12-13T15:38:05Z
**Student said:** "Proceed."

**Done:** Wrote execution-plan.md. One file changes (claim_rules.py), one function to implement (decide_claim), four test commands to run. No new tests needed (11 locked tests cover all paths). One unit of work, deliverable in one turn.

**Decision:** Execution plan approved. Moving to code generation plan next.

## Code Generation Plan, 2026-12-13T15:39:11Z
**Student said:** "Proceed."

**Done:** Wrote code-generation-plan.md with 10 steps: helper functions for vendor normalization and rupee formatting, build duplicate set from earlier_claims, parse expense_date, three checks (FIN-001, FIN-003, FIN-008), decision logic, return result. Each step has a checkbox. Plan explains why helpers avoid duplication, why set lookup is efficient, and why all three checks run even if one fails.

**Decision:** Code generation plan approved. Moving to code and test run next.

## Code and Test Run, 2026-12-13T15:42:56Z
**Student said:** "Proceed."

**Done:** Implemented `decide_claim()` in `claim_rules.py` with two helpers (_normalize_vendor, _rupees), duplicate set builder, three checks (FIN-001, FIN-003, FIN-008), and decision logic. All 10 steps in code-generation-plan.md completed and ticked. Ran tests:
- `uv run pytest tests/test_module4.py -v`: 11 passed in 0.03s
- `uv run pytest`: 43 passed in 17.06s (all tests including earlier modules)
- `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`: "Approved automatically (AUTO-001). Claim EXP-0034 is filed"
- `uv run check.py`: 8/8 checks passed

**Decision:** Code and tests complete. Ready for Finish stage after student approval.

## Code and Test Run Approval, 2026-12-13T16:01:11Z
**Student said:** "Okay. Please make sure guide-docs/guide-state.md and audit.md are up to date."

**Done:** Updated guide-state.md to show current stage (Code and Test Run, waiting for approval to move to Finish) and completed stages. Updated audit.md with this entry.

**Decision:** Documents updated. Waiting for student approval to proceed to Finish stage.

## Finish, 2026-12-13T16:03:27Z
**Student said:** "Proceed."

**Done:** Updated guide-state.md to mark Finish stage complete. Staged claim_rules.py and guide-docs/ (7 files total). Ran key check on staged files: no API keys found.

**Decision:** Module 4 complete. Ready to commit with student's commit message.

**Files staged for commit:**
- claim_rules.py
- guide-docs/audit.md
- guide-docs/build/plans/code-generation-plan.md
- guide-docs/discover/plans/execution-plan.md
- guide-docs/discover/requirements/requirement-verification-questions.md
- guide-docs/discover/requirements/requirements.md
- guide-docs/guide-state.md
