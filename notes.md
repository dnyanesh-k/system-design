1. DSA
2. Projects
3. Revise
4. System Design
5. LLMOps

# **Switch preparation plan: December 20 → March 2027**

Your next switch should be approached as a **focused interview preparation sprint**, not as four separate subjects to master.

Based on the resume we recently discussed, you're positioning yourself as an experienced AI Engineer with:

- Enterprise RAG and knowledge retrieval
- MCP-powered tools and enterprise integrations
- Python, FastAPI and backend development
- AWS, deployment and production systems
- LLMOps and evaluation

You have approximately 3.2 years of experience, so interviewers will expect more than theoretical knowledge. They will expect you to explain architecture decisions, troubleshoot production scenarios, write code and defend the systems you've built.

The biggest risk is spending December and January consuming material without becoming interview-ready.

**Your goal should be to start applying in January, not to finish learning everything by January.**

## **1. Priority order**

I would prioritize your four areas like this:

## **1. Revision + project deep dive**

Your resume must be interview-ready first.

30%

## **2. System Design**

High leverage for experienced AI/backend roles.

25%

## **3. DSA**

Consistent practice; avoid an endless problem list.

25%

## **4. LLMOps**

Differentiate yourself through production AI knowledge.

20%

These percentages apply to your **preparation time**, not your total career importance.

Why this order?

Your resume already claims enterprise AI implementation. You need to be able to explain every bullet confidently. System Design and DSA will determine whether you can clear technical rounds outside the GenAI-specific discussion. LLMOps will help you stand out, but it shouldn't consume all your preparation time just because it's your specialization.

## **2. What to study in each subject**

### **Revision — 30%**

This is not simply rereading notes. It means converting your existing knowledge into interview answers.

Focus on:

- Python: OOP, collections, generators, decorators, async/await, exception handling.
- FastAPI: dependency injection, middleware, authentication, async endpoints, validation.
- PostgreSQL: indexing, joins, query optimization, transactions, connection pooling.
- RAG: chunking, embedding models, vector search, hybrid retrieval, reranking, grounding.
- MCP: client/server architecture, tools, resources, authorization and tool execution.
- AWS, Docker, Kubernetes and CI/CD: enough to explain deployment and production operations.

Your resume's CitiusTech experience includes MCP-based workflows, retrieval, session-aware grounding, RBAC and evaluation. These are strong interview discussion areas. Prepare them as real engineering decisions, not memorized definitions.

For every project bullet, prepare:

1. What problem did it solve?
2. What architecture did you implement?
3. Why did you choose that approach?
4. What alternatives did you consider?
5. What failed or was difficult?
6. How did you measure the result?

You should be able to explain your enterprise assistant architecture on a whiteboard in 10–15 minutes.

### **System Design — 25%**

Use your existing material, Hello Interview and ByteByteGo. Don't try to finish all three resources completely.

Your focus should be:

| Priority                   | Topics                                                               |
| -------------------------- | -------------------------------------------------------------------- |
| High                       | Load balancing, caching, databases, indexing, queues                 |
| High                       | API design, authentication, rate limiting, scalability               |
| High                       | Distributed systems, consistency, reliability                        |
| Very high for your profile | RAG architecture, AI assistant architecture, multi-tenant AI systems |
| Medium                     | Kafka, event-driven systems, sharding, replication                   |

Prepare at least these design problems:

- Design an enterprise RAG assistant.
- Design a document ingestion and indexing pipeline.
- Design a scalable chat application.
- Design a ticket automation system.
- Design a rate limiter.
- Design a notification system.

For AI Engineer interviews, prepare both conventional backend system design and AI system design. Don't assume every interviewer will ask only about LLMs.

### **DSA — 25%**

Use NeetCode as your primary source. You don't need multiple DSA courses.

Your objective is not to solve hundreds of random problems. It is to recognize patterns and write correct, optimized code under time pressure.

Recommended topic order

- Arrays and hashing
- Two pointers and sliding window
- Stack and binary search
- Linked lists and trees
- Heap and intervals
- Graphs: BFS, DFS, topological sort
- Backtracking and basic dynamic programming

Start with NeetCode 150, but prioritize the core patterns rather than treating all 150 problems as mandatory before applying.

For each problem, write:

- Brute-force approach
- Optimized approach
- Time and space complexity
- Why the optimized approach works

Since you have mentioned that DSA is not your strongest area, make it a daily habit. Three hours of DSA once a week is less effective than 45–60 minutes most days.

### **LLMOps — 20%**

This should be your technical differentiator, not a separate theoretical course.

Study and implement:

| Area          | What you must understand                                 |
| ------------- | -------------------------------------------------------- |
| Evaluation    | RAGAS, retrieval metrics, faithfulness, answer relevance |
| Observability | Tracing, latency, token usage, cost, failure analysis    |
| Deployment    | Docker, FastAPI, AWS, CI/CD                              |
| Reliability   | Retries, timeouts, fallbacks, rate limits                |
| Security      | RBAC, prompt injection, data isolation, secrets          |
| Performance   | Caching, batching, async processing, model selection     |
| Operations    | Versioning, monitoring, regression tests, rollback       |

For your enterprise assistant, be prepared to discuss how you would evaluate retrieval quality, monitor tool calls, handle permission failures, and prevent regressions when prompts or models change.

RAGAS is worth adding to your preparation, but don't simply learn its metrics. Understand how you would build a representative evaluation dataset, establish a baseline and use results to improve the system.

## **3. Your preparation timeline**

Don't wait until March to become ready. Treat January as the start of active interviews and continue improving while interviewing.

## **December 20–31**

Foundation

**Objective: Build interview readiness**

- Complete core DSA patterns: arrays, hashing, two pointers, sliding window, stack, binary search.
- Revise Python, FastAPI, SQL and RAG fundamentals.
- Prepare your HCLTech and CitiusTech project explanations.
- Start basic and intermediate system design.
- Build your LLMOps evaluation and observability notes.

## **January 1–31**

Apply + Interview

**Objective: Start interviewing while preparing**

- Begin applying from the first week of January.
- Practice medium-level DSA problems and timed coding rounds.
- Complete 4–6 system design problems.
- Prepare detailed architecture discussions for your enterprise assistant.
- Conduct at least one mock interview each week.

## **February 1–28**

Interview Performance

**Objective: Improve conversion rate**

- Continue applications and referrals.
- Focus on weak areas discovered in actual interviews.
- Practice full technical interview simulations.
- Strengthen advanced RAG, LLMOps and backend design.
- Review previously solved DSA problems instead of constantly adding new ones.

## **March 1–31**

Close the Switch

**Objective: Convert interviews into offers**

- Prioritize active interview processes.
- Practice company-specific interview patterns.
- Negotiate compensation and evaluate roles.
- Continue applying until you have a suitable offer.

## **4. Daily schedule**

Assuming you can dedicate around 2.5–3 hours on weekdays:

Example weekday routine

60 min

**DSA**

One new problem or one new pattern + revision.

45 min

**System Design**

Study one concept or design one component.

45 min

**Revision / LLMOps**

Alternate between project revision and LLMOps.

15 min

**Interview notes**

Record mistakes, questions and concepts to revisit.

On weekends, use one longer session for a mock interview and one for revising the week's DSA and system design topics.

## **5. What I would avoid**

- Don't spend December completing every course or book.
- Don't solve DSA problems without revisiting them.
- Don't study system design only by reading diagrams.
- Don't build another large AI project before you can explain your existing enterprise work.
- Don't postpone applications until you feel 100% prepared.

## **My final recommendation**

Your strongest strategy is:

**December: revise and build fundamentals. January: apply and interview. February: improve based on interview feedback. March: maximize offer conversion.**

Keep DSA daily, System Design frequent, revision continuous, and LLMOps focused on production engineering.

You already have relevant enterprise AI experience. The switch will depend less on how many resources you finish and more on how clearly you can demonstrate engineering depth in interviews.