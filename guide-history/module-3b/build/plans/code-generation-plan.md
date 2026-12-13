# Code Generation Plan: Guard and Agent (Module 3b)

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module for regex pattern matching
- [x] Define the regex pattern `\b[Ee]\d{3,4}\b` to match staff IDs as whole words
- [x] Use `re.findall()` to extract all matching staff IDs from the text
- [x] Normalize asker_id to uppercase for comparison
- [x] Loop through found IDs, normalize each to uppercase, and check if any differs from the asker's
- [x] If a different ID is found, return `{"title": "Access restricted", "reason": "You can only view your own information."}`
- [x] If no different ID is found, return `None`

## Step 2: Import dependencies in agent.py
- [x] Import `time` for tracking tool call duration
- [x] Import `TypedDict` from `typing` for state definition
- [x] Import `StateGraph, START, END` from `langgraph.graph`
- [x] Import `Content, Part` from `google.genai.types`
- [x] Import helper functions from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `ClientSession` from `mcp` (already there)

## Step 3: Define the state TypedDict
- [x] Create `AgentState` class inheriting from `TypedDict`
- [x] Add field `conversation`: list of `Content` objects
- [x] Add field `steps`: list of dict
- [x] Add field `ai_calls`: int
- [x] Add field `input_tokens`: int
- [x] Add field `output_tokens`: int
- [x] Add field `total_tokens`: int
- [x] Add field `tool_results`: list of dict
- [x] Add field `reply`: str

## Step 4: Implement the model step function
- [x] Define async function `model_step(state: AgentState)` that returns dict
- [x] Get tools from `await list_tools(state["session"])`
- [x] Call `result = await call_model(state["conversation"], tools)`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] Increment `ai_calls` by 1
- [x] Append `ai_step(state["ai_calls"] + 1, result)` to `state["steps"]`
- [x] Add `result["usage_metadata"]` tokens to running totals
- [x] If `result["text"]` is not empty, set `state["reply"] = result["text"]`
- [x] Return the updated state dict with all changes

## Step 5: Implement the tool step function
- [x] Define async function `tool_step(state: AgentState)` that returns dict
- [x] Get the last content from `state["conversation"]` (the model's message)
- [x] Extract `tool_calls` from that content's parts
- [x] Create empty list `calls_and_results` for tool_reply()
- [x] For each tool_call in tool_calls:
  - [x] Record start time
  - [x] Try: call `result = await call_tool(state["session"], tool_call.name, dict(tool_call.args), state["asker_id"])`
  - [x] Except: catch exception as `result`
  - [x] Calculate elapsed seconds
  - [x] Append `tool_step(tool_call.name, result, seconds)` to `state["steps"]`
  - [x] Append `{"name": tool_call.name, "data": result}` to `state["tool_results"]`
  - [x] Append `(tool_call, result)` to `calls_and_results`
- [x] Build tool response message: `message = tool_reply(calls_and_results)`
- [x] Append `message` to `state["conversation"]`
- [x] Return the updated state dict

## Step 6: Implement the routing function
- [x] Define function `should_continue(state: AgentState)` that returns str
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get last content from `state["conversation"]`
- [x] Check if any part has a `function_call` attribute
- [x] If tool calls exist, return `"tools"`
- [x] Otherwise return `END`

## Step 7: Build and run the StateGraph
- [x] In the main `answer()` function, create initial state dict with:
  - [x] `conversation`: one Content with user's text
  - [x] `session`: the MCP session
  - [x] `asker_id`: the asker's ID
  - [x] All other fields initialized to empty/zero
- [x] Create `StateGraph(AgentState)` instance
- [x] Add node `"model"` with `model_step` function
- [x] Add node `"tools"` with `tool_step` function
- [x] Add edge from `START` to `"model"`
- [x] Add conditional edge from `"model"` using `should_continue` function
- [x] Add edge from `"tools"` to `"model"`
- [x] Compile the graph: `app = graph.compile()`
- [x] Invoke with initial state: `result = await app.ainvoke(initial_state)`
- [x] Extract and return the required fields: `reply`, `steps`, `ai_calls`, tokens, `tool_results`

## Step 8: Handle the session in state
- [x] Since TypedDict cannot hold the session object directly, pass it differently:
  - [x] Option A: Add session to state as `Any` type
  - [x] Option B: Use closure to capture session in step functions
  - [x] Choose Option B: define step functions inside `answer()` to access session from closure
- [x] Move model_step and tool_step definitions inside `answer()` function
- [x] Remove session from state TypedDict
- [x] Access `session` and `asker_id` directly from closure in both step functions

## Step 9: Run the tests
- [x] Run `uv run pytest tests/test_module3b.py -v`
- [x] Verify all tests pass
- [x] Fix any issues revealed by the tests

## Step 10: Run success criteria checks
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 only
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI or tool calls
- [x] Run `uv run check.py` and verify all checks pass
