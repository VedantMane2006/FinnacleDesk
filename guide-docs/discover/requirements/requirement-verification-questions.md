# Requirement Verification Questions: Module 3b

## Assumptions

1. The guard uses a simple regex pattern to find staff IDs (E or e, followed by digits).
2. A staff ID is considered "another employee's" if it differs from the asker's ID (case-insensitive comparison).
3. The agent loop continues while the model asks for tools AND the AI call count is below the limit.
4. When the limit is hit, the agent returns whatever reply exists (even if empty).
5. Tool results are accumulated in a list throughout the conversation for the return value.
6. The LangGraph state tracks: conversation (list of Gemini Content objects), steps, ai_calls count, tokens, and tool_results.

## Questions

### Q1: Staff ID pattern matching
When checking for staff IDs in the guard, should it match patterns like "E12" (two digits) or "E0123" (four digits), or only three-digit IDs like "E012"?

**Options:**
A. Only three digits (E012, e017) — matches the examples in the module prompt  
B. Any number of digits (E12, E012, E0123)  
C. At least two digits (E12, E012, but not E1)  
D. Other (please describe)

**Recommended:** A — the data files and examples all use three-digit IDs

[Answer]: D : The letter E, in capitals or not, followed by three or four digits, as a whole word.

### Q2: Multiple staff IDs in one message
If a message mentions multiple staff IDs like "Compare E012's claims with E017's claims" and one of them is the asker (E017), should it be refused or allowed?

**Options:**
A. Refuse — any mention of another employee's ID is blocked  
B. Allow — the asker's own ID is in there  
C. Refuse only if ALL mentioned IDs are different from the asker's  
D. Other (please describe)

**Recommended:** A — the guardrail is "names a staff ID other than the asker's", so even one other ID triggers refusal

[Answer]: A

### Q3: Partial ID matches
Should "E01" or "E0" trigger the guard, or only complete three-digit patterns?

**Options:**
A. Only complete three-digit patterns like E012  
B. Any E or e followed by at least one digit  
C. Only patterns that match actual employee IDs in the data file  
D. Other (please describe)

**Recommended:** A — keeps the pattern simple and matches the data format

[Answer]: A

### Q4: Agent stop condition
When exactly 4 AI calls have been made, should the agent:

**Options:**
A. Stop immediately, returning whatever reply text exists (may be empty)  
B. Allow the 4th AI call to complete, then stop  
C. Stop before the 4th call if it would request more tools  
D. Other (please describe)

**Recommended:** A — the guardrail is "stops after 4 AI calls", meaning 4 is the maximum, so after the 4th call completes, we stop

[Answer]: A

### Q5: Tool error handling
If a tool call fails (raises an error), should the agent:

**Options:**
A. Pass the error back to the model so it can respond about the failure  
B. Stop immediately and return an error response  
C. Skip that tool and continue with other tools the model requested  
D. Other (please describe)

**Recommended:** A — `model_tools.tool_reply()` handles errors, suggesting the design expects them to go back to the model

[Answer]: A

### Q6: Empty or whitespace-only messages
The handler already checks for empty text before calling the agent, so the agent can assume:

**Options:**
A. The text is never empty or whitespace-only  
B. The agent should still validate and handle empty input  
C. The guard should check and refuse empty messages  
D. Other (please describe)

**Recommended:** A — `handler.py` already does this check, so the agent doesn't need to repeat it

[Answer]: A
