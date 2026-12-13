# Requirement Verification Questions: Module 3b

## Q1: Staff ID format detection
When detecting staff IDs like E012 or e012 in the guard, should we match:
- A) Only the exact formats E012 or e012 (letter E followed by exactly 3 digits)
- B) Any letter followed by 3 digits (like A123, B456)
- C) Only E followed by digits of any length (E1, E12, E123, E1234)
- D) Other (please describe)

**Recommended:** A - Only E followed by exactly 3 digits, matching the employee ID format in employees.csv.

[Answer]:A

## Q2: Partial ID matches
If someone types "E01" or "E12345" (not matching the exact E### format), should the guard:
- A) Refuse it (treating any "E" with digits as suspicious)
- B) Let it through (only refuse if it matches the exact E### pattern)
- C) Check if it's a substring of a real employee ID in the CSV
- D) Other (please describe)

**Recommended:** B - Only refuse exact E### matches. "E01" and "E12345" don't match the staff ID pattern, so they're not trying to access another employee's data.

[Answer]:B

## Q3: Multiple IDs in one message
If a message mentions multiple staff IDs (like "Show me E012's and E013's claims"), should the guard:
- A) Refuse if any ID other than the asker's appears
- B) Refuse only if all IDs are different from the asker's
- C) Count how many different IDs appear and refuse if more than one
- D) Other (please describe)

**Recommended:** A - Refuse if any ID other than the asker's appears. The asker can ask about their own ID multiple times, but mentioning any other ID triggers the refusal.

[Answer]: A

## Q4: Agent loop exit condition
When the agent reaches 4 AI calls, it should:
- A) Return whatever text the model provided at that point, even if empty
- B) Return a standard "I couldn't complete this" message
- C) Make one final AI call without tools to force an answer
- D) Other (please describe)

**Recommended:** A - Return what the model gave, even if empty. The success criteria say the reply can be "" if stopped at the limit. The desk already has a fallback: handler.py returns "I couldn't answer that here. Please contact the Finance team." when reply is empty.

[Answer]: A

## Q5: Tool call error handling
If a tool call fails (the MCP server raises an exception), the agent should:
- A) Pass the error message back to the model as the tool result, let it decide what to say
- B) Stop immediately and return the error to the user
- C) Skip that tool and continue the loop
- D) Other (please describe)

**Recommended:** A - Pass the error to the model in the tool result. The given `model_tools.py` shows this pattern: `tool_reply()` accepts Exception objects and formats them as `{"error": str(result)}`. The model can then explain the problem or suggest alternatives.

[Answer]: A

## Q6: Starting the conversation
The agent starts with the employee's message. Should it also include:
- A) Just the user's text as a single Content with role="user"
- B) The user's text plus a system message describing the asker's identity
- C) The user's text plus the conversation history from earlier messages
- D) Other (please describe)

**Recommended:** A - Just the user's message. The task says to start with `[types.Content(role="user", parts=[types.Part(text=text)])]`. The system instruction in `model_tools.py` already tells the model what it is. Identity flows through the tool's metadata, not the prompt. History is out of scope for this module.

[Answer]: A

---

## Assumptions

1. **Staff ID pattern:** Employee IDs follow the pattern E### (capital E followed by exactly 3 digits), case-insensitive when typed by users.

2. **Guard runs first:** The guard's refusal happens before the agent runs, so a refused message never creates an MCP session or calls any tools.

3. **LangGraph state structure:** The state dict will track the conversation (list of Content objects), the reply text, the steps, token counts, and tool results as they accumulate.

4. **Tool listing happens once:** The agent calls `list_tools(session)` once at the start and passes the same tool list to every `call_model()` call.

5. **Edge routing is synchronous:** LangGraph's conditional edges inspect the current state and return the name of the next node or END. No async logic in the edge function.

6. **Steps are appended in order:** Each node appends its "What I did" step to the state's steps list, so they stay in chronological order.
