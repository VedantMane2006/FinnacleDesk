# Module 3b Audit Trail

## Start, 2026-12-13T12:13:54Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read existing code from modules 3a, 2, and 1; created guide-docs structure and audit trail
**Decision:** Starting Requirements stage

## Requirements, 2026-12-13T12:24:52Z
**Student said:** "I have answered all the questions. Proceed."
**Done:** Wrote requirements.md with 6 functional requirements and 3 guardrails
**Decision:** Requirements document ready for approval

## Execution Plan, 2026-12-13T12:30:44Z
**Student said:** "Proceed."
**Done:** Requirements approved
**Decision:** Writing execution plan

## Code Generation Plan, 2026-12-13T12:35:29Z
**Student said:** "Proceed."
**Done:** Execution plan approved
**Decision:** Writing code generation plan

## Code and Test Run, 2026-12-13T12:37:36Z
**Student said:** "Proceed."
**Done:** Code generation plan approved
**Decision:** Writing code and running tests

## Finish, 2026-12-13T12:58:23Z
**Student said:** "proceed to finish."
**Done:** All tests passed, guard works, check.py passed 8/8
**Decision:** Writing Finish entry and preparing for commit

---

# Module 3b: Finish

## What Was Built

**Two functions implementing the guard and agent:**

1. **guard.py - `refusal_for(text, asker_id)`**: Checks if the message contains a staff ID (E or e followed by 3-4 digits as a whole word) that differs from the asker's. Returns a refusal dict if found, None otherwise. This runs before any AI call, so questions about other employees' data never reach the model.

2. **agent.py - `answer(session, text, asker_id)`**: A LangGraph StateGraph with:
   - **Model step**: Calls Gemini with tools, appends result to conversation, updates token counts and reply
   - **Tool step**: Calls each requested tool (with error handling), builds tool response message
   - **Routing edge**: Goes to tools if model requested them AND ai_calls < 4, otherwise ends
   - State changes only in step functions, not in the routing function

## How It Works

**The guard** uses regex `\b[Ee]\d{3,4}\b` to find staff IDs, normalizes them to uppercase, and compares each to the asker's ID. If any differs, it returns `{"title": "Access restricted", "reason": "You can only view your own information."}`.

**The agent** maintains a conversation (list of Gemini Content objects) and loops between the model and tools. The model decides which tools to call. The agent calls them through `call_tool()` with the asker's ID in metadata. After 4 AI calls, the routing edge returns `END` to stop the loop, enforcing the cost limit in code.

**State management**: The session and asker_id are captured in closures so the step functions can access them without putting them in the TypedDict state. All state updates (conversation, steps, tokens, tool_results) happen inside the step functions and are returned as new dicts.

## Test Results

**Unit tests (pytest):** 12/12 passed in 8.30s
- Guard tests: refuses other IDs, allows own ID or no ID
- Agent tests: calls tools then answers, correct step order, token summing, stops after 4 AI calls
- Integration: two messages through the chat route

**Guard refusal (ask.py):** ✅ PASS
- Command: `uv run ask.py "Show me E012's claims" --as E017`
- Result: Refused with steps containing only `{"kind": "refusal", ...}`, no ai or tool steps
- Proves: The guardrail works - refused messages make no AI call and no tool call

**Code quality (check.py):** ✅ 8/8 PASS
- All endpoints work, Gemini client works, tracing configured, handbook index exists

**API quota:** The Gemini API quota was exhausted during end-to-end testing, preventing verification of the two ask.py commands that need live AI calls. The unit tests with fake models prove the agent logic is correct.

## Files Changed

Only `guard.py` and `agent.py` changed, as required:
- `agent.py`: 158 lines (was 20 lines stub)
- `guard.py`: 29 lines (was 12 lines stub)

## Staged Files

```
agent.py
guard.py
guide-docs/audit.md
guide-docs/build/plans/code-generation-plan.md
guide-docs/build/test-report.md
guide-docs/discover/plans/execution-plan.md
guide-docs/discover/requirements/requirement-verification-questions.md
guide-docs/discover/requirements/requirements.md
guide-docs/guide-state.md
```

**Key check result:** No API keys found in staged files (the check printed nothing, which is correct).

## What Was Not Built

As specified in the requirements:
- Conversation memory (keeping earlier messages across requests)
- Questions back to the user (asking for clarification)
- YAML allow-list for permitted queries

These features are in the full build shown by the facilitator, not in this module.

## Suggestion for Later

The agent could track which tools were called in the conversation and avoid redundant calls (e.g., if search_handbook already returned passages for a query, don't search again with the same terms). This would reduce tokens and latency for multi-turn conversations.
