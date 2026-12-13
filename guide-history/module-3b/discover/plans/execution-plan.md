# Execution Plan: Guard and Agent (Module 3b)

## Files to Change

1. **guard.py**: Add `refusal_for(text, asker_id)` function
2. **agent.py**: Add `answer(session, text, asker_id)` function with LangGraph StateGraph

## Files That Will Not Change

- `mcp_runtime.py` (given, already works)
- `model_tools.py` (given, provides all helpers we need)
- `handler.py` (given, already calls guard and agent)
- `tests/test_module3b.py` (locked test file)
- All other project files

## Implementation Order

### Step 1: Implement the guard (guard.py)

Write `refusal_for(text, asker_id)`:
- Use regex pattern `\b[Ee]\d{3,4}\b` to find staff IDs (whole word, E or e, 3-4 digits)
- Extract all matching IDs from the text
- Compare each found ID to `asker_id` (case-insensitive)
- If any ID differs from the asker's, return `{"title": "Access restricted", "reason": "You can only view your own information."}`
- Otherwise return `None`

This function has no dependencies and can be tested immediately.

### Step 2: Implement the agent (agent.py)

Write `answer(session, text, asker_id)`:

**Define the state TypedDict:**
- `conversation`: list of Gemini `Content` objects
- `steps`: list of step dicts
- `ai_calls`: int
- `input_tokens`, `output_tokens`, `total_tokens`: int
- `tool_results`: list of dicts with "name" and "data"
- `reply`: str

**Define the model step function:**
- Get tools from `list_tools(session)`
- Call `call_model(state["conversation"], tools)`
- Append the result's `content` to the conversation
- Append `ai_step(state["ai_calls"] + 1, result)` to steps
- Increment `ai_calls`
- Add tokens to the running totals
- If result has text, store it as `reply`
- Return updated state

**Define the tool step function:**
- For each tool call in the last message, call `call_tool(session, name, args, asker_id)` with try/except
- Track time for each tool call
- Append `tool_step(name, result_or_error, seconds)` to steps
- Append `{"name": name, "data": result_or_error}` to tool_results
- Use `tool_reply(calls_and_results)` to build the next message
- Append that message to the conversation
- Return updated state

**Define the routing function:**
- If `ai_calls >= MAX_AI_CALLS`, return `END`
- Get the last content from conversation
- If it has tool_calls, return "tools"
- Otherwise return `END`

**Build and run the graph:**
- Create `StateGraph` with the state type
- Add nodes: "model" and "tools"
- Add edges: START → "model", "model" → routing function, "tools" → "model"
- Compile and invoke with initial state (conversation has the user's message)
- Return the final state dict with the required keys

### Step 3: Run the tests

Run `uv run pytest tests/test_module3b.py -v` to verify all locked tests pass.

### Step 4: Run success criteria checks

Run the four `ask.py` commands and `check.py` to verify the complete behavior.

## What This Plan Does Not Include

- Conversation memory (keeping earlier messages across requests) — not in this module
- Questions back to the user (asking for clarification) — not in this module  
- YAML allow-list for permitted queries — not in this module
- Changes to the given files — they already work correctly

## Testing Strategy

- **Unit tests:** The locked tests in `test_module3b.py` use fake models to control behavior
- **Integration:** One test runs two messages through the chat page's FastAPI route
- **End-to-end:** The `ask.py` commands test real Gemini calls with the real MCP server
- **Code quality:** `check.py` runs the project's linting and validation
