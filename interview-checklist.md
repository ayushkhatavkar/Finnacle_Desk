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

1.If the Gemini API fails or reaches its rate limit, my application does not stop immediately. It retries the API request up to 3 times, using exponential backoff, which means the waiting time increases after each failed attempt.

If all three attempts fail, the application displays an apology message to the user instead of crashing. We also have a Wi-Fi connectivity check to identify internet connection issues.

Example:
- 1st attempt → API fails → wait.
- 2nd attempt → API fails → wait longer.
- 3rd attempt → API fails → show an apology message.
Why exponential backoff?

It gives the API server time to recover and prevents sending too many requests continuously.

Important things to show in your code:
. Three retry attempts.
. Exponential backoff logic.
. Final error-handling/apology message.
. Wi-Fi connectivity check.



2.
3."In my FinnacleDesk project, the agent has certain restrictions to make sure it works safely and doesn't perform unauthorized actions.

For example, the claims tool does not accept an employee ID directly from the user, so an employee cannot access someone else's claims just by changing the ID in the chat.

We also have a security check that refuses unauthorized requests before they even reach the AI model. The agent has a maximum limit of 4 tool calls to prevent unnecessary or endless execution.

Another important thing is that the AI does not make the final claim approval decision on its own. The actual decision is handled by the application's code, and claims that require approval go through the manager."


4.
5."In my project, we use only made-up employee and company data, so we don't expose anyone's real financial or personal information to the AI model.

I have also stored the Gemini API key in the .env file instead of directly writing it in the code. One important security point is that we never trust the employee identity mentioned in the chat message. The system handles the identity separately, so an employee cannot simply pretend to be someone else by changing their message.

I believe we should send only the data that is actually required by the AI and avoid sharing unnecessary sensitive information."

 important points to remember:
. Made-up data: No real employee data is used.
. .env file: Keeps API keys out of the source code.
. Employee identity: Never take the asker's identity from the chat message.


6.
7."In my FinnacleDesk project, the cost and response time depend on how many AI calls are required to answer a question.

I track the number of tokens used and the time taken for each response. I also use LangSmith to monitor the cost and performance of the AI calls.

In Module 3b, sometimes the agent needs two or three AI calls because it first understands the user's question, then decides which tool to use, and finally processes the tool's result to generate the answer.

I also check the evaluation report to understand the average cost and response time and identify where performance can be improved."

Important points to remember:
. Tokens: How much input and output the model processes.
. Seconds: How long the AI takes to respond.
. LangSmith: Used to track AI call costs.
. Module 3b: Needs 2–3 AI calls for agent and tool execution.
. Evaluation report: Helps measure cost and latency.

8.
