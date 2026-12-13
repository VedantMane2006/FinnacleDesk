"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step as format_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get tools once at the start
    tools = await list_tools(session)
    
    # Define step functions inside to access session and asker_id from closure
    async def model_step(state: AgentState) -> dict:
        """Call the AI model and update state."""
        result = await call_model(state["conversation"], tools)
        
        # Build updates
        conversation = state["conversation"] + [result["content"]]
        ai_calls = state["ai_calls"] + 1
        steps = state["steps"] + [ai_step(ai_calls, result)]
        
        usage = result["usage_metadata"]
        input_tokens = state["input_tokens"] + usage["input_tokens"]
        output_tokens = state["output_tokens"] + usage["output_tokens"]
        total_tokens = state["total_tokens"] + usage["total_tokens"]
        
        reply = result["text"] if result["text"] else state["reply"]
        
        return {
            "conversation": conversation,
            "steps": steps,
            "ai_calls": ai_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "total_tokens": total_tokens,
            "tool_results": state["tool_results"],
            "reply": reply,
        }
    
    async def tool_step(state: AgentState) -> dict:
        """Call the requested tools and update state."""
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if hasattr(part, "function_call") and part.function_call]
        
        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])
        
        for tool_call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, tool_call.name, dict(tool_call.args), asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            new_steps.append(format_tool_step(tool_call.name, result, seconds))
            new_tool_results.append({"name": tool_call.name, "data": result})
            calls_and_results.append((tool_call, result))
        
        # Build the tool response message
        message = tool_reply(calls_and_results)
        conversation = state["conversation"] + [message]
        
        return {
            "conversation": conversation,
            "steps": new_steps,
            "ai_calls": state["ai_calls"],
            "input_tokens": state["input_tokens"],
            "output_tokens": state["output_tokens"],
            "total_tokens": state["total_tokens"],
            "tool_results": new_tool_results,
            "reply": state["reply"],
        }
    
    def should_continue(state: AgentState) -> str:
        """Route to tools if the model asked for them, otherwise end."""
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        last_content = state["conversation"][-1]
        has_tool_calls = any(hasattr(part, "function_call") and part.function_call for part in last_content.parts)
        
        return "tools" if has_tool_calls else END
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_step)
    graph.add_node("tools", tool_step)
    graph.add_edge(START, "model")
    graph.add_conditional_edges("model", should_continue)
    graph.add_edge("tools", "model")
    
    app = graph.compile()
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
