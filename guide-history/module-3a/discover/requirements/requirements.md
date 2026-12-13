# Requirements: Get My Expense Claims Tool

## Goal

Add `get_my_expense_claims` tool to the MCP server so an AI agent can retrieve an employee's own expense claims. The tool enforces the most critical rule for finance data: an employee sees only their own claims, never anyone else's, no matter how the question is worded.

## Functional Requirements

**FR1: Identity from system, never from model**
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk sets. The AI model writes the tool's arguments, so the tool accepts no arguments at all—the model has no way to name an employee.

**Test:** Call the tool as E017; it returns only EXP-0033. Call it as E012; it returns EXP-0031 and EXP-0027, no other employee's claims.

**FR2: Newest claims first**
Claims are sorted by `expense_date` descending (most recent date first).

**Test:** E012's two claims come back as EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20), in that order.

**FR3: Complete claim data**
Each claim includes all eight fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings, amounts are integers in rupees. Empty fields (like `decided_by` for pending claims) return as empty strings.

**Test:** E017's claim (EXP-0033) has all eight fields; `expense_date` is "2026-12-07" and `decided_by` is an empty string.

**FR4: Return JSON list**
The tool returns a JSON array of claim objects. An employee with no claims gets an empty list `[]`. An unknown employee ID also gets an empty list.

**Test:** E999 (unknown) returns `[]`.

## Guardrails

**G1: No asker, no data**
If `ctx.request_context.meta` has no `asker_id`, the tool raises an error that says the asker is missing. It never returns claims without knowing who is asking.

**Test:** Call the tool with no `asker_id` in `_meta`; the call fails with an error message containing the word "asker".

**G2: No inputs accepted**
The tool's input schema has no properties. A Pydantic model with no fields enforces this. If the model tries to pass any argument, the MCP library rejects it before the tool runs.

**Test:** The tool's `inputSchema.properties` is empty or absent.

**G3: No output leaks**
The MCP server talks to the desk over standard output. The tool logs only to standard error (using Python's `logging` module), never `print()`. A single print to stdout breaks the connection.

**Test:** Code review confirms `logger.info()` or `logger.error()` for logging, no `print()` calls.

## How Each Requirement is Tested

- **FR1, FR2, FR3, FR4:** `pytest tests/test_module3a.py` and `tools_check.py --as <employee_id>` both call the real MCP server and check the returned claims.
- **G1:** The locked test `test_a_call_with_no_asker_is_refused` verifies the error.
- **G2:** The locked test `test_the_tool_takes_no_inputs` checks the input schema.
- **G3:** Code review during the build stage, and successful test runs confirm the server didn't crash from stdout pollution.
