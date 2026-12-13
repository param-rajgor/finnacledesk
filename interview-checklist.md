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

1. Module 1 : In this particular module, we implemented the callgemini() function. We ensured that the API keys were stored only in .env and were not pushed to github.Token counts are read from responses and a maximum of 3 tries are allowed, with the waiting time increasing after each try.
Module 3A : In this module, we implemented an MCP server. MCP server is used by an agent to connect to other data sources and resouces to extract information and work on the query.
Module 3B : A chat interface, back-end, handle method and set of MCP tools are used along with an AI created using LangGraph. The AI determines when to invoke tools and when to reply – always maintaining a well organised process.
2. Module 2 : The response quotes a Rule ID from the handbook which can be crosschecked. If a particular Rule ID is not present, it shows a polite error message depicting the same. This is how we know that the AI's answer is right.
3. Module 3A : The agent is not allowed to accept any request without an employee-ID. This prevents impersonation and data breach.No inputs are taken.
Module 3B : An agent is unable to view another employees claims. I have created a check which prevents AI being called for requests involving another employees details – these are automatically rejected. Additionally I restricted the number of AI calls to 4 to avoid infinite looping.
4. Module 1 : A maximum of 3 tries are provided, with the waiting times increasing between each try.If it still fails, an apology message is displayed saying that the model could not be reached. 
5. Module 1 : Only made - up or hard coded data is passed to the module. Sensitive data such API keys are never passed. 
Module 3A : Only made up employee data and records goes to the module, no API keys. 
6. Module 2 : The handbook search uses the Data structures. Vectors are compared by cosine similarity and Retrieval Augmented Generation is used.The best K (top k) are kept. It correlates matching words and uses cosine similarity to give optimal answer.Rule IDS are also checked.
Module 3B : I used a LangGraph (with both models and tools) to manage the flow of an agent. Pattern matching was also used to recognise other people’s employee numbers (prior to making any AI calls) so restricting access to only authorised users.
7. Module 1 : The amount of tokens consumed and the time required is given with each response.LangSmith shows the cost.
Module 2 : It costs fetching the rule ID from the handbook and crosschecking whether it is correct.
Module 3A : It costs fetching the employee IDs. No inputs are taken.
Module 3b : Typically two (or more) AI calls are used to answer a question. The first call identifies which AI is to be used. This AI then collects data. Finally another call is made to create the response. All AI responses are combined. So this module is more expensive than Module 2. If a response is declined then no cost is incurred as the call does not reach Gemini.
8. Module 1 : In this Module, the major objective achieved was to build the callgemini() function. This enabled us to communicate with the chatbot. The tokens used as well as time required for a particular question is shown in the response. Maximum of 3 attempts are allowed in case of failure, and if it still fails then an apology message is shown.
Module 2 : In this module, we implemented a RAG(Retrieval Augmented Generation) system.The handbook is embedded using the ChromaDB. Similar vectors are compared using cosine similarity.Three functions were built to implement the same.
Module 3A : An MCP server was implemented. MCP enables an agent to use external resouces for answering a query. Only the finnacle_mcp_server/server.py file was modified. No inputs are taken 
Module 3B : In module 3b I created both a guard and an AI agent (using Kiro and LangGraph). I then verified that the system successfully prevented unauthorised access and terminated the AI agent following 4 AI calls.