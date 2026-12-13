# Execution Plan: Get My Expense Claims Tool

## Files to Change

**1. `finnacle_mcp_server/server.py`**
   - Add an empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
   - Add the `get_my_expense_claims()` function decorated with `@mcp.tool()`
   - Inside the function:
     - Read asker from `getattr(ctx.request_context.meta, "asker_id", None)`
     - If no asker, raise an error: "No asker_id in request context"
     - Open and read `data/expense_claims.csv` using Python's csv module
     - Filter rows where `employee_id` matches the asker
     - Sort filtered claims by `expense_date` descending (newest first)
     - Convert each claim to a dictionary with all eight fields
     - Return as JSON string with `json.dumps()`
   - Log the call to stderr: `logger.info("get_my_expense_claims called by %s", asker)`

## Tests to Run

**During build:**
- `uv run pytest tests/test_module3a.py` - all 7 locked tests must pass
- `uv run tools_check.py --as E017` - must list only EXP-0033
- `uv run tools_check.py --as E012` - must list EXP-0031 and EXP-0027 in that order
- `uv run check.py` - all checks must pass

## What This Plan Does NOT Include

- No changes to `mcp_runtime.py`, `handler.py`, or any other file
- No new endpoints or routes
- No caching or optimization of CSV reads
- No validation beyond checking for the asker
- No changes to the locked test file `tests/test_module3a.py`
- Part 3b (the agent that decides when to call this tool) is a separate module

## Order of Work

1. Add the empty input model
2. Add the tool function with its description
3. Implement the asker check and error
4. Implement CSV reading and filtering
5. Implement sorting by date descending
6. Add logging
7. Run all tests and verify success criteria
