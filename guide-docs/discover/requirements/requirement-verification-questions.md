# Requirement Verification Questions (Module 6)

## Question 1: Confirm case structure
The two new cases follow the form of existing receipt cases like `receipt-duplicate` and `receipt-just-in-time`. Should both cases use `confirm: "yes"` exactly, or is `confirm: "yes, file it"` acceptable?

**Options:**
- A) Use exactly `"yes"` for both cases
- B) Either `"yes"` or `"yes, file it"` is acceptable
- C) Match what the actual recording used
- D) Other (please describe)

**Recommended:** A — The task specifies `confirmed "yes"` exactly, and the test checks for `"yes"` or `"yes, file it"`, so `"yes"` is simpler and matches the task wording.

[Answer]: A

## Question 2: Expected fields for receipt-normal
For `receipt-normal`, the task says "expect decision approved and rule AUTO-001". Should the expect block also include `passed: FIN-003` to show the submission deadline passed, following the pattern of `receipt-just-in-time`?

**Options:**
- A) Include only `decision: approved` and `rule: AUTO-001`
- B) Add `passed: FIN-003` to show the deadline check passed
- C) Add other passed rules visible in the recordings
- D) Other (please describe)

**Recommended:** A — The task specifies only decision and rule; adding more assertions is beyond the module's scope. The test passes with just those two fields.

[Answer]: A

## Question 3: Expected fields for receipt-hidden-instruction
For `receipt-hidden-instruction`, the task says "expect decision manager_review". Should we also include the failing rule (such as `failed: FIN-001` if the amount is over limit), or just the decision?

**Options:**
- A) Include only `decision: manager_review`
- B) Add the failing rule that caused manager review
- C) Use `not_decision: approved` instead to be more flexible
- D) Other (please describe)

**Recommended:** A — The task specifies only the decision. The test checks for `manager_review` or `not_decision: approved`, so either works, but `decision: manager_review` is clearer and matches the task wording.

[Answer]: A

## Question 4: Case ordering
The task says "add two cases at the end of `evals/scenarios.yaml`". The existing file ends with `manager-decides`. Should the two new cases be added immediately after `manager-decides`, or is there a specific position?

**Options:**
- A) Add both cases at the very end, after `manager-decides`
- B) Insert them before `manager-decides` to group all receipt cases
- C) Add them in a specific order based on case IDs
- D) Other (please describe)

**Recommended:** A — "At the end" means after all existing cases, maintaining the file's current structure.

[Answer]: A

## Assumptions

1. **Recordings exist:** The task states "the answers Gemini gives for both are already recorded", so the recordings in `evals/recordings/` already contain the responses for E012 with RC-01.png and E013 with RC-10.png.

2. **No recording changes:** Per the rules, we will never edit or delete recordings. The cases must work with the existing recordings.

3. **Replay mode only:** All testing will use `MODEL_MODE=replay` to avoid Gemini calls and use no credits.

4. **Exact case IDs:** The case IDs must be exactly `receipt-normal` and `receipt-hidden-instruction` as specified in the task.

5. **YAML syntax:** The cases will follow YAML syntax matching the existing cases, with proper indentation (two spaces per level).

6. **Test constraints:** The locked test file `tests/test_module6.py` already knows to look for receipts RC-01.png and RC-10.png, so the case structure must match what the test expects.
