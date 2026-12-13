# Code Generation Plan: Get My Expense Claims Tool

## Steps

- [x] **Step 1:** Add the empty Pydantic input model `GetMyExpenseClaimsInput(BaseModel)` with no fields, following the pattern of `SearchHandbookInput`

- [x] **Step 2:** Add the `@mcp.tool()` decorator and function signature for `get_my_expense_claims(ctx: Context) -> str`, with no other parameters

- [x] **Step 3:** Write the tool's docstring describing what it returns: a JSON list of the employee's expense claims, sorted newest first, with all eight fields (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees, status, decided_by, submitted_on as YYYY-MM-DD), and that it takes no input

- [x] **Step 4:** Read the asker with `asker = getattr(ctx.request_context.meta, "asker_id", None)` and log the call: `logger.info("get_my_expense_claims called by %s", asker)`

- [x] **Step 5:** Check if asker is None and raise `ValueError("No asker_id in request context")` if so

- [x] **Step 6:** Import Python's `csv` module at the top of the file and `Path` from `pathlib`

- [x] **Step 7:** Open and read `data/expense_claims.csv` using `csv.DictReader`, converting each row to a dictionary

- [x] **Step 8:** Filter the claims list to include only rows where `row["employee_id"] == asker`

- [x] **Step 9:** Sort the filtered claims by `expense_date` in descending order (newest first) using `sorted()` with `key=lambda c: c["expense_date"], reverse=True`

- [x] **Step 10:** Return the sorted claims as a JSON string using `json.dumps(claims, ensure_ascii=False)`

- [x] **Step 11:** Run `uv run pytest tests/test_module3a.py` and verify all tests pass

- [x] **Step 12:** Run `uv run tools_check.py --as E017` and verify it lists only EXP-0033

- [x] **Step 13:** Run `uv run tools_check.py --as E012` and verify it lists EXP-0031 then EXP-0027

- [x] **Step 14:** Run `uv run check.py` and verify all checks pass

- [x] **Step 15:** Write a short test report quoting the real test output from steps 11-14
