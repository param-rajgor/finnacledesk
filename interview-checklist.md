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
Module 6 : Module 6 provides evaluation functionality and Continuous Integration (CI) for your application (but does not add any new functionality into your application). Every time you push to GitHub, GitHub Actions (within .github/workflows/evals.yml) executes all of your tests and 14 evaluations. These execute in ‘replay’ mode – using responses saved on my laptop (in evals/recordings/) rather than contacting Gemini (and so no API key is needed). This ensures that CI remains both cost free and consistent. I chose not to include real-time model execution within CI as this would both incur costs and require me to store my API key there ,plus results would vary each time.
2. Module 2 : The response quotes a Rule ID from the handbook which can be crosschecked. If a particular Rule ID is not present, it shows a polite error message depicting the same. This is how we know that the AI's answer is right.
Module 6 : We then run a series of 14 tests (defined in evals/scenarios.yaml) to verify that the system behaves as expected. For instance, a standard receipt (E012) should be automatically approved (by AUTO-001), whereas a receipt with a concealed command (E013) should be passed to a manager for approval – and not automatically approved. A ‘hallucination’ statistic is also generated to show how frequently the system refers to made up (or non-existent) rules (identified by rule IDs). Pushing is prevented if any test fails
3. Module 3A : The agent is not allowed to accept any request without an employee-ID. This prevents impersonation and data breach.No inputs are taken.
Module 3B : An agent is unable to view another employees claims. I have created a check which prevents AI being called for requests involving another employees details – these are automatically rejected. Additionally I restricted the number of AI calls to 4 to avoid infinite looping.

Module 4 : The AI does not assess whether a claim should be accepted or refused. Instead, functions in claim_rules.py perform routine checks using standard Python programming code to test for compliance with three conditions – FIN-001 (maximum meal allowance according to employee grade), FIN-003 (must be submitted within 30 days) and FIN-008 (cannot be a repeat claim). Claims which fail these checks are refused. Only those passing all three tests will be accepted (AUTO-001). Where there is any doubt for example about whether a claim exceeds the meal allowance or where no allowance has been defined for an employees grade ,then the claim is passed to a manager for further assessment.

Module 5 : Only the managers can accept or decline claims by using a link sent to them – which contains a secure code (that cannot be altered) and is generated from a confidential key on the server (data/approval.key). If either of these are altered or used after their expiry date then they will not function. Only the first click by a manager is recognised when making decisions.

4. Module 1 : A maximum of 3 tries are provided, with the waiting times increasing between each try.If it still fails, an apology message is displayed saying that the model could not be reached. 
5. Module 1 : Only made - up or hard coded data is passed to the module. Sensitive data such API keys are never passed. 
Module 3A : Only made up employee data and records goes to the module, no API keys. 
6. Module 2 : The handbook search uses the Data structures. Vectors are compared by cosine similarity and Retrieval Augmented Generation is used.The best K (top k) are kept. It correlates matching words and uses cosine similarity to give optimal answer.Rule IDS are also checked.
Module 3B : I used a LangGraph (with both models and tools) to manage the flow of an agent. Pattern matching was also used to recognise other people’s employee numbers (prior to making any AI calls) so restricting access to only authorised users.
Module 4 :Rules and restrictions are held in data/rule_card.csv – allowing us to alter the restriction on grade 3 to be ₹2,500 without having to amend any code. To check for duplicate claims I build a list containing past vendorand dates for each employee. Vendor names are made lower case and any additional spaces removed. This enables both ‘Cafe Aroma’ and ‘CAFE AROMA’ to be recognised as identical. Date comparisons are also correctly made ,allowing a 30 day old claim to pass whilst rejecting one which is 31 days old.

Module 5 : A claim goes through a series of stages – firstly it is in ‘waiting for manager to review’ (manager_review), then either approved or declined. It is not possible to reverse or bypass these stages. The database is only updated where a claim is still waiting for processing. This ensures that only the initial click on a link is recognised. Links are also secured using a ‘digital fingerprint’ – which is used to confirm that they have not been altered.
7. Module 1 : The amount of tokens consumed and the time required is given with each response.LangSmith shows the cost.
Module 2 : It costs fetching the rule ID from the handbook and crosschecking whether it is correct.
Module 3A : It costs fetching the employee IDs. No inputs are taken.
Module 3b : Typically two (or more) AI calls are used to answer a question. The first call identifies which AI is to be used. This AI then collects data. Finally another call is made to create the response. All AI responses are combined. So this module is more expensive than Module 2. If a response is declined then no cost is incurred as the call does not reach Gemini.
Module 4 : Deciding on a claim (using decide_claim()) does not involve using Gemini or consuming any AI tokens. Again, AI is only used for other stages – for example analysing receipts and generating responses.
Module 6 : Module 6 gives statistics on the number of AI function calls together with both input and output token counts. It also provides the average (median) time taken for responses (latency). Tests can be run in CI for no cost – as replay mode does not invoke real calls to Gemini APIs. Similarly, Gemini’s free service incurs no real cost. Any cost indicated therefore represents a (cost) estimate.

8. Module 1 : In this Module, the major objective achieved was to build the callgemini() function. This enabled us to communicate with the chatbot. The tokens used as well as time required for a particular question is shown in the response. Maximum of 3 attempts are allowed in case of failure, and if it still fails then an apology message is shown.
Module 2 : In this module, we implemented a RAG(Retrieval Augmented Generation) system.The handbook is embedded using the ChromaDB. Similar vectors are compared using cosine similarity.Three functions were built to implement the same.
Module 3A : An MCP server was implemented. MCP enables an agent to use external resouces for answering a query. Only the finnacle_mcp_server/server.py file was modified. No inputs are taken 
Module 3B : In module 3b I created both a guard and an AI agent (using Kiro and LangGraph). I then verified that the system successfully prevented unauthorised access and terminated the AI agent following 4 AI calls.
Module 4 : I developed decide_claim() (contained within claim_rules.py). This analyses claims against 3 rules to determine if they should be approved, rejected or escalated to a manager for further consideration. My code then logs which rules were analysed and if they were satisfied. Note that the claim_decision.py code was supplied for you. This code reads in both the rules and details of any past claims made by an employee. These are then passed to my decide_claim() function.

Module 5 : I produced 4 functions in the links.py file. sign() and make_token() are used to form a secure link. check_token() is used to identify if a link is still valid. record_decision() is used so that only the initial decision is recorded. There was already an approvals.py file which manages the security key, records when links expire and provides the approval webpages.

Module 6 : I modified only evals/scenarios.yaml to include the two new receipt types (receipt-normal and receipt-hidden-instruction) in the same way as existing receipts. The evaluation tool, along with the recordings and CI process were provided. I made no changes (or removals) to the recordings. Therefore evaluations continue to use actual recordings responses for evaluation.