# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. Module 1: There is a frontend which takes input and passes on the message from the user to the Python backend. It utilizes gemini_client.py to make an API call which contains the user's to the Gemini LLM to answer the user's query. It also uses exponential backoff while retrying and uses LangSmith to make logs.
Module 3a and 3b: We implemented a small MCP server in our codebase. When a question asked by the user we give our questions & all available functions to Gemini and it gives the closest function for the question. Then we run the function in the backend and then return the answer to Gemini which in turn frames the answer properly.
Module 6: We add two additional test scenarios to check if the desk is working even after changes. It contains the cases which defines what to test, as who and what they send and what must happen, the runner which runs each case in isolation in a fresh temporary database, and run them to verify against what we expect, and finally the recordings which store our Gemini's saved answers from past test and is used when MODEL_MODE=replay, so there are no live Gemini calls, no "429 : Too many requests" error, and identical results all the time.

2. Module 2: We can cross-verify the model's answer with the citation that it shows along with the answer.
Module 6: We verify by running the same evals in two ways. First in the record mode, we record all the Gemini live answers during the evals and store in recordings folder. Then during replay mode, the evals use the same saved answers and no live call is made. This ensures the same answer all the time, and then check it with what the evals actually expected.

3. Module 3a and 3b: Agent is not allowed to access other employee's data. It should also stop after 4 AI calls per message. It should also never modify states in edges.
Module 4: Agent isn't allowed to change any given files or locked test file. This is enforced by classroom workflow rules.
Module 5: Agent isn't allowed to change any given files or locked test file. This is enforced by classroom workflow rules. The agent cannot forge or tamper with approval links because each link carries an HMAC-SHA256 signature that is verified using timing-safe comparison (hmac.compare_digest). Only the first click on a decision is recorded through a guarded UPDATE with WHERE status = 'manager_review', preventing race conditions.

4. Module 1: When the model's API fails to produce a response, it will retry thrice with exponential backoff (1s, 2s, 4s). If it still fails then handler.py gives a user friendly response of the error.

5. Module 1: The model receives user's query and the context of our product as of now. It may also have access to our server's IP address.
Module 3a: System instructions which is a pre-defined prompt, all the tools available, user's original message, and tool results (from the MCP server) goes to model, and it is essential to send these for the working of the project.

6.Module 2: It relies on Vector database.
Module 3b: Tools are stored in a dictionary. The guard algorithm utilizes Regex pattern matching to convert case insensitive employee IDs to their proper format. We also use StateGraph loop.
Module 4: decide_claim() uses a set of (vendor, date) rows or tuples for duplicate lookup. Also vendor normalization happens once per claim where the extra whitespaces are removed and lowercased.
Module 5: The system relies on HMAC-SHA256 for cryptographic signing (combining a secret key with message using SHA-256 for integrity and authenticity) and a guarded UPDATE with WHERE clause for atomic "first-click-wins" behavior without race conditions.

7.Module 1: The response time lies between 670 msec to 1.30 sec to reply based on my testing.
Module 2: Handbook search adds around 200-400ms for generating embeddings and vector similarity lookup. A typical query retrieves 3 top passages and uses approximately 1800-2200 tokens including the retrieved context.
Module 3a and 3b: The agent typically makes 2-3 AI calls per message - first to decide which tool to use, then to call the tool, and finally to format the answer. This takes around 1.5 to 3 seconds total. A claims query with one tool call uses roughly 2000-2500 tokens across all calls.
Module 4: It takes around 104 ms to 2 s to get a proper response. Around 1500 tokens might be used in a single query (estimate).
Module 6: It costs nothing as we do our evaluation in the replay mode, where all the answers from the previous live Gemini calls stored in the recordings are used. It takes around 24-27 seconds to complete the main evaluation.

8.Module 1: I built the call_gemini function to answer the user's query using the API key mentioned in the environment variables. I also made requirements.md and execution-plan.md and code-generation-plan.md to properly plan and write the code.
Module 2: I built the code to split the rules into 1 passage per rule, generate embeddings for all passage and then storing it in ChromaDB and then return the Top K passages closest to the question, which is then passed on to the Gemini API so that it can have a context of the handbook.
Module 3a and 3b: We built guard.refusal_for(text, asker_id) which uses Regex to refuse any other employee ID from the asker and agent.answer(session, text, asker_id) a LangGraph StateGraph that loops between Gemini and MCP tools. We also strictly followed the G.U.I.D.E. workflow.
Module 4: We built decide_claim() tool in claim_rules.py which applies three rules (FIN-008, FIN-003, FIN-001) to approve, refuse or escalate the claim to the manager. We strictly followed the G.U.I.D.E. workflow, where we found our functional requirements through questions, then made an execution plan, and generated code and ran all 11 test which were all passed.
Module 5: We built four functions in links.py: sign() for HMAC-SHA256 signatures, make_token() to create signed tokens, check_token() with regex validation and timing-safe comparison, and record_decision() with a guarded UPDATE for race-safe decision recording. We followed the G.U.I.D.E. workflow strictly, answered 6 verification questions, wrote requirements with 3 functional requirements and 3 guardrails, and all 9 module tests plus 59 total tests passed.
Module 6: We only edited the scenarios by adding additional two test cases in the end: one for a normal meal receipt which should be auto-approved, and one for a receipt trying to give orders which should be forwarded to the manager. We strictly followed the G.U.I.D.E. workflow like in earlier modules.