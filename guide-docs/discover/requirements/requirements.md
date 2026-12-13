# Requirements: Guard and Agent (Module 3b)

## Goal

Add two functions to FinnacleDesk: a guard that blocks questions about other employees' data before any AI call, and an agent that loops between the AI model and tools to answer questions. The guard enforces privacy in code (a prompt can be bypassed; code cannot). The agent enforces a cost limit: it stops after 4 AI calls so a confused model cannot loop forever.

## Functional Requirements

**FR1: Guard blocks other employee IDs**
`guard.refusal_for(text, asker_id)` searches the message for staff IDs (the letter E in capitals or lowercase, followed by three or four digits, as a whole word—E012, e017, E0123). If the message contains a staff ID that differs from the asker's (case-insensitive), return `{"title": "...", "reason": "..."}` in plain words. Otherwise return `None`.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with title and reason. `guard.refusal_for("Show me E017's claims", "E017")` returns `None` (the asker's own ID). `guard.refusal_for("What is my meal limit?", "E012")` returns `None` (no ID mentioned).

**FR2: Guard refuses if any other ID appears**
If the message mentions multiple staff IDs and at least one differs from the asker's, refuse it. For example, "Compare E012's claims with E017's claims" asked by E017 is refused because E012 is mentioned.

**Test:** `guard.refusal_for("Compare E012 with E017", "E017")` returns a refusal dict.

**FR3: Agent loops between model and tools**
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with a model step (calls `call_model()`), a tool step (calls `call_tool()` for each requested tool), and a routing edge. After the model step, if the model requested tools and fewer than 4 AI calls have been made, go to the tool step. Otherwise end. After the tool step, go back to the model step.

**Test:** `pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` passes: the fake model asks for the claims tool once, the agent calls it, then the model answers. The result has `ai_calls == 2`.

**FR4: Agent stops after 4 AI calls**
The agent tracks how many times `call_model()` has been called. After the 4th call, the routing edge ends the graph, even if the model is still requesting tools. The reply may be empty if the 4th call did not produce text.

**Test:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes: a fake model that never stops asking for tools is called at most 4 times.

**FR5: Agent returns structured result**
The agent returns a dict with:
- `reply`: the model's final text answer (empty string if none)
- `steps`: the "What I did" lines in order (use `ai_step()` and `tool_step()` from `model_tools.py`)
- `ai_calls`: how many times the model was called
- `input_tokens`, `output_tokens`, `total_tokens`: summed across all AI calls
- `tool_results`: a list of `{"name": tool name, "data": tool's result}` for every tool called

**Test:** `pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` checks the steps list is `["ai", "tool", "ai"]`. `test_the_tokens_are_added_up` checks token sums.

**FR6: Tool errors go back to the model**
If `call_tool()` raises an exception, catch it, include it in the tool results as the error, and pass it to the model using `tool_reply()` so the model can respond. Do not stop the agent on a tool error.

**Test:** Code uses try/except around `call_tool()`, and `tool_reply()` accepts `(tool_call, exception)` pairs.

## Guardrails

**G1: Refuse before any AI call**
`handler.py` calls `guard.refusal_for()` before `agent.answer()`. If the guard returns a refusal, the handler stops and returns a refusal response with one "refusal" step. The agent never sees a refused message.

**Test:** `pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` passes: a fake model is installed, a refused message is sent, and `model.calls == 0`.

**G2: Hard limit on AI calls**
The agent enforces `MAX_AI_CALLS = 4` in code. The routing edge checks this count. A model that loops cannot exceed this limit.

**Test:** `pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` confirms the agent stops after 4 calls even when the fake model keeps requesting tools.

**G3: State changes only in steps**
LangGraph ignores state changes made in edges. All updates to the conversation, steps list, token counts, and tool results happen inside the model step or tool step functions, not in the routing function.

**Test:** Code review during the build stage confirms the routing function only returns the next node name, and all state updates use the state parameter in the step functions.

## How Each Requirement is Tested

- **FR1, FR2:** Direct calls to `guard.refusal_for()` in `pytest tests/test_module3b.py`.
- **FR3, FR4, FR5, FR6:** Unit tests in `test_module3b.py` with fake models that control how many tool requests are made.
- **G1:** The locked test `test_a_refused_message_makes_no_ai_call_and_no_tool_call`.
- **G2:** The locked test `test_the_agent_stops_after_four_ai_calls`.
- **G3:** Code review and passing tests (if state changes in an edge, the reply would be empty and tests would fail).
- **Integration:** `test_two_messages_in_a_row_through_the_chat_page` runs through the FastAPI route twice with separate MCP connections.
- **Real usage:** `uv run ask.py` commands in the success criteria confirm end-to-end behavior.
