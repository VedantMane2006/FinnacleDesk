# Requirements Verification Questions - Module 3a

## Questions

### 1. How should the tool handle an employee ID in the CSV that doesn't exist in employees.csv?
Options:
- **A. Return an empty list (no claims found for that employee) - RECOMMENDED**
- B. Raise an error that the employee doesn't exist
- C. Return claims for that employee if they exist in the claims CSV, regardless of whether they're in employees.csv
- D. Other (please describe)

**Reason:** Option A treats unknown employees the same as employees with no claims. It's simpler, and the test expects this behavior (test_an_unknown_employee_gets_no_claims).

[Answer]:A

---

### 2. Should the tool validate that claim amounts and dates are well-formed, or just return them as-is from the CSV?
Options:
- **A. Return them as-is from the CSV - RECOMMENDED**
- B. Parse dates and validate they're real dates
- C. Parse amounts and ensure they're positive numbers
- D. Other (please describe)

**Reason:** The CSV is trusted data from the company's system. Validation adds complexity with no security benefit here, since the data comes from our own file, not user input.

[Answer]:A

---

### 3. What fields should the tool return for each claim?
Options:
- **A. All fields from the CSV: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on - RECOMMENDED**
- B. Only the essential fields: claim_id, expense_date, vendor, amount, status
- C. All fields except internal ones like decided_by
- D. Other (please describe)

**Reason:** The test checks for all eight fields, and the AI model might need any of them to answer questions. For example, "who approved my meal claim?" needs decided_by.

[Answer]:A

---

### 4. If a claim's decided_by field is empty (pending claims), should we return it as an empty string or omit the field?
Options:
- **A. Return it as an empty string - RECOMMENDED**
- B. Omit the field entirely from the JSON
- C. Return null
- D. Other (please describe)

**Reason:** Consistent structure makes the tool's output easier to parse. Every claim has the same fields. The CSV shows decided_by is empty for pending claims (EXP-0033).

[Answer]:A

---

### 5. Should the CSV be read once at server startup or on every tool call?
Options:
- **A. Read it on every tool call - RECOMMENDED**
- B. Read it once when the server starts and cache it
- C. Read it once and watch the file for changes
- D. Other (please describe)

**Reason:** Module scope is one tool for one deliverable. Reading on every call is simpler and works correctly if the CSV is updated. Performance isn't a concern for a laptop app with a few rows.

[Answer]:A

---

### 6. Should the tool log every call, like search_handbook does?
Options:
- **A. Yes, log "get_my_expense_claims called by <employee_id>" to stderr - RECOMMENDED**
- B. No logging at all
- C. Log only errors
- D. Other (please describe)

**Reason:** Following the existing pattern in search_handbook. It helps with debugging and shows who is accessing their claims, which is useful for a finance system.

[Answer]:A

---

## Assumptions

1. **CSV format is fixed and trusted:** The CSV has a header row and all required columns. It comes from the company's system, not user input, so we don't need defensive parsing for malformed data.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The data shows uppercase IDs only.

3. **Dates are already in YYYY-MM-DD format in the CSV**, so we return them as-is. No parsing or reformatting needed.

4. **Amounts are already in rupees** as integers in the CSV. The tool's description will state "in rupees" so the model knows the currency.

5. **"Newest first" means sorted by expense_date descending.** If two claims have the same expense_date, the original CSV order is kept (Python's sort is stable).

6. **The CSV file path is `data/expense_claims.csv`**, relative to the project folder (the MCP server's working directory).

7. **An empty input Pydantic model** (a model with no fields) is enough to enforce "no inputs." The FastMCP library will refuse any arguments the model tries to pass.

8. **Status values** ("approved", "pending") come from the CSV and don't need validation. We're not enforcing a fixed set of statuses.
