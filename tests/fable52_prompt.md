# A/B PROMPT — Claude Fable 5.2 (วางทั้งไฟล์ในช่องแชตเดียว ปิด web search)

เขียนรายงานภาษาไทย 5 ส่วน: (1) สรุป 3 บรรทัด (2) ข้อค้นพบ 4 ข้อพร้อมตัวเลข (3) ตัวเลข/ราคาที่พบ (คัดลอกตามแหล่ง ห้ามคำนวณเอง) (4) ข้อจำกัด (5) แหล่งอ้างอิง URL 3 แหล่งขึ้นไป
ห้ามใส่ตัวเลขที่ไม่มีในแหล่ง ถ้าไม่มีให้เขียนว่าไม่พบข้อมูล

=== แหล่งข้อมูล (ใช้เฉพาะนี้) ===
=== คำถาม ===
ทำไม multi-agent ถึงมักไม่คุ้มในงานเขียน และควรใช้เมื่อไหร่ พร้อมเกณฑ์ตัดสินที่วัดได้

=== แหล่งข้อมูล (both) ===
### แหล่ง: exa_mcp (0.5149204730987549s)
Title: Multi-agent systems: when they beat one agent, and when they do not
URL: https://balazscsorba.com/blog/multi-agent-systems-when-worth-it
Published: N/A
Author: N/A
Highlights:
- Start with one agent and a good harness, add a subagent only for a measured reason, keep writes single-threaded, and evaluate the multi-agent version against the single-agent one.

...

- Dispersed decisions. Cognition's June 2025 post "Don't Build Multi-Agents" rests on two principles: share context, and "actions carry implicit decisions".

...

The pattern across these sources is a split between reading and writing. Reading, searching, analysing and reviewing parallelize well, because each result can be judged on its own. Writing code, editing shared state and making design choices do not, because every action carries decisions the other agents cannot see.

Verification is the other recurring gap. If nobody checks the merged result, errors propagate; Google's numbers show how much a central validation step contains. Treat your orchestrator's merge step as a place for explicit checks, and measure the whole system with evals built for the feature, not by reading a few traces.

...

Here is the table I would use in a design review. The question is never "single or multi", but which specific shape pays for itself on this task.

Situation

Signal

Pattern

Why

Broad research over many independent sources

Subtasks are unknown upfront and exceed one context window

Orchestrator-worker

Isolated windows give breadth; Anthropic reports large gains here at roughly 15 times the tokens of a chat

Known set of independent checks or lookups

Same operation over N items, no dependencies

Parallel fan-out (sectioning)

Wall-clock time drops, no coordination needed beyond a merge

High-stakes output that a second look could catch

Review benefits from not sharing the author's assumptions

Writer and critic with a fresh context

Independent review; ideally a different model, as the debate study suggests

Several domains with different tools or prompts

Routing between specialists, one active at a time

Handoff

Each specialist gets a short prompt and few tools; decide how much history moves

A side task with noisy output

Logs, search results or file contents you will not reference again

Subagent that returns a summary

Keeps the main context clean at the price of a fresh start

Multi-step work where steps depend on each other

Planning, refactoring, one document, shared state

Single agent

Sequential tasks degraded by 39 to 70% in multi-agent variants in Google's study

Parallel edits to the same codebase

Conflicting style and edge-case decisions

Single writer, helpers read only

Cognition: keep writes single-threaded

If a row says single agent, the usual fix for a struggling system is not another agent but a better harness: clearer instructions, better tools, compaction and checkpoints.

...

## A checklist before you add an agent

1. Build the single-agent baseline first, with the same tools and a fair token budget.
2. Write down the isolation argument: what stays out of whose context.
3. Classify the work as read-heavy or write-heavy. Keep writes single-threaded.
4. Give every worker a full brief: objective, output format, tools, boundaries and a stop condition, since it inherits nothing.
5. Put explicit scaling rules in the lead prompt and a hard cap on workers and turns.
6. Add a verification step on the merged result, and decide who is allowed to say "done".
7. Evaluate both versions on about 20 realistic queries first, as Anthropic suggests, then grow the set. Compare quality, tokens, latency and failure rate.
8. Log every delegation with its brief and its summary so you can debug lost context, and plan how running agents survive a deployment.

...

For a typical company use case, I would ship a single agent with strong tools and a good harness, and add exactly one multi-agent element where the isolation argument is strong: a research subagent that returns cited summaries, or a clean-context reviewer on the output. Both keep the writes with one agent, and both are easy to measure against the baseline.

I would avoid swarms of peers, open-ended debate between same-model agents, and parallel code writers until the evidence changes.

---

Title: Multi-Agent จำเป็นจริงไหม? เมื่อความฉลาดเพิ่มขึ้นพร้อม Complexity Tax - Exzy AI - ผู้นำด้าน Enterprise AI Solution สำหรับองค์กร
URL: https://exzy.ai/blogs/multi-agent-complexity-tax/
Published: 2026-09-14T11:07:02.000Z
Author: N/A
Highlights:
Agent ตัวเดียวที่มี Tool Set ชัด Context ดี และ Harness แข็งแรงสามารถทำ Workflow จำนวนมากได้ง่ายกว่า Debug ง่ายกว่า และมี Cost ที่คาดการณ์ได้กว่า

ก่อนเพิ่ม Agent ตัวที่สองควรถามว่า

1. Agent เดียวติดข้อจำกัดอะไรที่วัดได้?
2. งานส่วนไหนสามารถทำพร้อมกันจริง?
3. Subagent ต้องแชร์ State กันมากแค่ไหน?
4. Specialization ช่วย Accuracy หรือเพียงแบ่งชื่อ Role?
5. Cost/Latency เพิ่มเท่าไรต่อ Task ที่สำเร็จ?
6. Error และ Handoff มองเห็นและ Test ได้หรือไม่?

ถ้าตอบไม่ได้ การเพิ่ม Agent อาจเป็น Architecture Overhead มากกว่า Capability Upgrade

...

Exzy AI มองว่า Default ที่ practical สำหรับองค์กรคือ Single Agent + well-designed tools/context ก่อน แล้วใช้ Eval หา Bottleneck จริง

ถ้า Eval แสดงว่า Agent เดียวพลาดเพราะ Context ใหญ่เกินไป, Task แบ่งขนานได้ชัด, Tool Domain ต่างกันมาก หรือ Latency ลดลงได้ด้วย Parallel Work จึงค่อยเพิ่ม Subagent เฉพาะจุด

ทุกครั้งที่เพิ่ม Agent ควรกำหนด Objective, Input/Output Contract, Tool/Permission, Stop Condition และ Metric ของ Role นั้น รวมถึงวัด Team-level Task Success เทียบกับ Single-agent Baseline

...

- แยกให้ออกว่างานไหนทำพร้อมกันได้ และงานไหนต้องทำต่อกันเป็นลำดับ

---

Title: Single Agent vs Multi-Agent: When to Split (Checklist) | Oakgen.ai
URL: https://oakgen.ai/blog/single-agent-vs-multi-agent-when-to-split
Published: 2026-11-12T00:00:00.000Z
Author: Oakgen Team
Highlights:
This is the original asset. It combines two gates, five fit questions and five stop signs, built from the sources above. It is my synthesis, not a published standard, and the thresholds are judgment calls.

Gates. Both must be yes, or stay with one agent.

1. A single agent with good tools and a clear prompt has been tried on about 20 real tasks and fell short on quality, context or time. Anthropic says small samples are enough early on.
2. The task is worth several times the tokens. Anthropic says economic viability needs a task value high enough to pay for the extra performance.

Fit questions. Count the yes answers.

3. Can the work be cut into pieces where no piece needs another's result?
4. Is it mostly reading (search, review, summarizing), with one agent writing the final output?
5. Would the combined material overflow one context window?
6. Would a cheaper model handle the pieces well enough?
7. Do you need a reviewer that has not seen the author's reasoning?

Stop signs. Any yes means stay single, or split reads only.

8. Do the pieces share decisions about style, schema, naming, plot or brand voice?
9. Is it a short chain where each step needs the last step's output?
10. Does a single agent already succeed more than roughly 45% of the time on this kind of task? Google and MIT found gains vanish above that level on their benchmarks, so it is a prompt to test, not a law.
11. Are you on a plan with a usage limit you cannot see in tokens?
12. Can you not trace what each subagent did?

Scoring. Pass both gates, hit no stop sign, and answer yes to at least three fit questions, and a lead with parallel read-only subagents is justified. Hit stop sign 8 or 9 and the answer is one agent. Hit 11 or 12 and fix the visibility first.

...

## Decision framework

Climb this ladder one rung at a time and stop when the task passes.

1. One model call with retrieval and examples. Anthropic says this is usually enough for many applications.
2. One agent with tools and a stopping condition.
3. One agent plus a read-only subagent for noisy work such as tests, logs or documentation.
4. A clean-context reviewer on the finished output.
5. A lead with parallel read-only subagents for breadth-first research.
6. Parallel writers or agent teams, only with a measured gain and a task like the Fermat proof, where finished work can be checked by machine.

...

What I would do. I would start every new workflow on rung 2 and write down the success rate on 20 tasks. I would add rung 3 the first time a tool dumps more than a few thousand tokens into the context. I would add rung 5 only for research that is clearly independent and clearly valuable, with worker subagents on a cheaper model and a hard cap on the count. I would not run parallel writers on anything with a shared voice. Finally, I would read the `/usage` breakdown after the first real session.

---

Title: Efficiency in LLM Multi-Agent Systems: A Survey
URL: https://lexiang-xiong.github.io/Awesome-Efficient-MAS/assets/Efficiency_LLM_MAS_Survey.pdf
Published: N/A
Author: N/A
Highlights:
Across the literature, a consistent picture emerges. MAS efficiency is a quality–resource trade-off, not a single measure of agent count, tokens, or cost. The best design depends on the task, the system bottleneck, and the stage at which resources are spent.

...

A fundamental question for multi-agent systems is when collaboration actually provides an advantage. This cannot be assessed against a single universal baseline. When a task can be performed by one controller, a multi-agent system should be compared with a capable single-agent system under comparable model, tool, information, and test-time access. For tasks that inherently require multiple actors or distributed observations, the appropriate baseline is instead a simpler or fixed multi-agent workflow. Thus, the value of collaboration should be judged relative to the strongest relevant alternative, rather than inferred from the number of agents alone.

...

Separating computation does not necessarily create new information.

...

answering considers a setting in which all agent messages are derived from the same complete context available

...

add evidence that was absent from it. Under matched requested thinking-token budgets, the reported strong 
single-agent configurations generally match or outperform the tested multi-agent designs. The result applies 
to shared information and effective full-context use; it does not establish universal single-agent dominance or 
match every realized resource. 
Bounded contexts make the comparison less direct. An information-bottleneck analysis shows that collabora 
tion depends on how much task-relevant information survives the relay between agents [217].

...

can help when a relay preserves nearly sufficient evidence while reducing the context each participant must 
process. Its advantage diminishes when compression removes decisive information or a stronger model can 
already use the full context effectively.

...

LLM judge or human check may substantially change the operating point.

---

Title: An Empirical Comparison Across Different Task
URL: https://ecer.eraa.at/archive/ecer-2026/papers/When_Do_Multi-Agent_LLM_Systems_Outperform_Single-Agent_Approaches_An_Empirical_Comparison_Across_Different_Task_Types.pdf
Published: N/A
Author: N/A
Highlights:
Abstract—Interest in LLM agents has increased quickly be cause modern models can reason over multi-step tasks, call tools, edit files, and maintain task state. At the same time, multi agent systems are often presented as a default upgrade over single-agent pipelines, although the practical trade-off is less clear. This paper presents a compact empirical comparison of single-agent and fixed multi-agent execution across heterogeneous task types: bug fixing, multi-file coding, CSV analysis, document question answering, web research, and email-style workflow tasks. We implement a reproducible CLI benchmark with isolated workspaces, run-level tracing, and aggregated measurements for review score, latency, token usage, and estimated cost. Across the manually evaluated benchmark subset, the single-agent baseline outperforms the tested multi-agent pipeline on every task family while also remaining cheaper and faster. The results suggest that multi-agent orchestration is not a universal improvement; it ap pears most justified when tasks genuinely require decomposition, role specialization, or explicit cross-checking rather than merely allowing them. Index Terms—LLM agents, multi-agent systems, benchmark ing, tool use, orchestration

...

A. Main Results Across the manually evaluated subset excluding the ex ploratory seventh task, the single-agent configuration consis tently outperformed the fixed multi-agent pipeline. Over 48 scored runs spanning six task families, single-agent achieved a mean review score of 8.91/10 with a 100% pass rate (24/24), while multi-agent achieved 7.90/10 with an 83.3% pass rate (20/24). The mean estimated cost was 0.93 cents for single agent versus 1.9 cents for multi-agent, and the mean latency was 41.7 seconds versus 83.7 seconds, respectively. Figure 2 summarizes the task-level means.

...

The task-level pattern is even more important than the aggregate mean. Single-agent was the higher-scoring strategy on all evaluated task families: CSV bugfix, multi-file sta tus update, data analysis, document QA, web research, and email triage. The largest quality gap appeared in the web research task, where the multi-agent pipeline often drifted into planning or review behavior rather than converging on a direct final answer. This finding supports a recurring theme in the literature: additional interaction can improve reasoning in some settings, but it can also amplify error propagation and coordination overhead when the handoff structure is not tightly controlled [4, 7, 9].

...

The router analysis is also informative. In the evaluated policy summary, single-only achieved the best overall com bination of score, success rate, cost, and latency, while router guided remained worse than always selecting single-agent because the router frequently preferred multi-agent on tasks where multi-agent was not actually the better solver (Figure 3). In other words, routing only becomes useful when the alter native strategy is genuinely competitive. Run-level variability reinforces this conclusion. As shown in Figure 4, the multi-agent pipeline does not only underperform on average; it is also less stable across repeated executions. This matters for deployment because a strategy with compara ble mean quality but higher variance may still be undesirable when consistency and predictable cost are important.

...

B. Discussion These results do not imply that multi-agent systems are ineffective in general. Rather, they suggest that for small to-medium tasks with bounded context and a clear output format, a strong single-agent baseline remains hard to beat. Multi-agent execution appears most promising when the task requires one or more of the following properties: (1) nat ural decomposition into semi-independent subtasks, (2) role specialization with distinct competencies or tools, (3) explicit adversarial checking or verification, or (4) context partitioning that reduces overload for each agent. Without these conditions, the extra communication steps mainly introduce cost and latency. The study also highlights a methodological point. Because modern tool-using LLM loops are already quite agentic, the practical difference between “LLM with tools” and “agent” is often smaller than the difference between one loop and many coordinated loops. For applied system design, this means that the first decision is often not whether to use an agent at all, but whether to keep the control loop centralized or distribute it across multiple agents. C. Practical Guideline A concise decision rule emerging from this benchmark is: use 2+ agents only when the task truly requires decomposition, specialization, or structured cross-checking; otherwise start with a single strong agent and treat multi-agent orchestration as an optimization hypothesis to be justified empirically. This aligns with recent engineering guidance favoring simple, com posable patterns before introducing additional coordination layers [7]. Taken together, the benchmark gives direct answers to the three research questions. For RQ1, the tested fixed multi agent pipeline did not improve final task quality relative to the single-agent baseline on this subset. For RQ2, multi agent execution appears justified mainly for tasks with clear decomposition, specialization, or verification structure. For RQ3, the observed trade-off was unfavorable to multi-agent execution in this implementation: it increased latency and token cost without producing better average outcomes. D. Limitations and Future Work The present results are tied to one fixed multi-agent pipeline, one router policy, and a limited benchmark subset. They should therefore be read as a study of this implementation, not as a universal ranking of all single-agent and multi-agent systems. An additional limitation is that quality is based on manual scoring, which introduces reviewer subjectivity, especially for open-ended outputs such as web research and workflow-style responses. Future work should therefore include larger-scale blinded review or multi-rater agreement checks in addition to alternative handoff protocols, stronger reviewer/finalizer control, adaptive routing, and tasks whose structure more clearly demands decomposition. Broader comparison with AgentBench, GAIA, and coding-focused benchmarks would further strengthen external validity [10–12].

---

Title: Multi-Agent Systems: When to Split Work Across Agents and When Not To - DEV Community
URL: https://dev.to/shaheryaryousaf/multi-agent-systems-when-to-split-work-across-agents-and-when-not-to-5nk
Published: 2026-11-14T18:00:00.000Z
Author: Shaheryar Yousaf
Highlights:
The coordinator needs an explicit policy: verify against the source of truth, ask for human review, or disclose the uncertainty. It should not select

...

Every agent toolset creates an access surface. Keep permissions narrow, enforce authorization outside prompts, and ensure retrieved context cannot silently change system rules.
## How to Decide If You Need Multiple Agents
Start with one agent or a fixed workflow. Measure where it struggles. Consider splitting only when a concrete issue appears, such as:
* The prompt has become difficult to maintain because roles conflict.
* Different tasks genuinely need different tools or permissions.
* Independent work can safely run in parallel.
* A specialist produces a materially better result on a bounded task.
* The application needs a clear ownership transfer.
Then compare the single-agent version and multi-agent version on the same evaluation set. Check accuracy, completion rate, latency, cost, tool selection, and failure handling. More agents are justified only if they improve the outcomes that matter enough to offset the coordination cost.

---

Title: Subagents in production: when delegation actually pays off — Malaka Venugopal Reddy
URL: https://malakavenu.com/articles/subagents-in-production
Published: 2026-03-28T09:20:36.000Z
Author: Malaka Venugopal Reddy
Highlights:
If you ship subagents, ship traces from day one. At minimum:

- Parent + each subagent as separate spans, parent-linked.
- Per-span: model, input tokens, output tokens, ms, tool calls.
- The exact reason the parent decided to spawn each subagent (the parent's own message immediately preceding the spawn).
- Eval verdicts attached to spans, not requests.

---

Title: Do More Agents Help? Evaluating Accuracy and Cost in LLM Multi-Agent Workflows
URL: https://arxiv.org/html/2606.05670v2
Published: 2026-10-09T00:00:00.000Z
Author: Affiliation: Zhejiang University of Technology
Highlights:
Choosing whether to replace a single-agent controller requires evidence on both task performance and inference expenditure. We present BenchAgent, a shared evaluation framework, and compare six multi-agent workflow configurations against its single-agent reference, BenchAgent Core, across ten reasoning, coding, and tool-use benchmarks. All configurations use GPT-4.1 and common tool and scoring interfaces; Core executions share the same step limits. We measure accuracy and recorded token use over three runs on fixed task sets, with 3,302 instances per configuration per run. EvoAgent reaches 79.70% mean pooled accuracy versus 76.65% for Core and exceeds Core in all three runs; the other five MAS trail by 1.71–8.76 percentage points. LLM-Debate gains 9.67 points on HumanEval but loses 1.96 points in pooled accuracy while consuming 1.39 times the tokens of Core. ChatEval gains 22.25 points on IFEval but trails Core in pooled accuracy with 4.34 times its token consumption. The broad comparison and targeted analyses of retained responses provide evidence for workflow selection and identify answer preservation and resource allocation as directions for subsequent multi-agent optimization.

...

The choice of workflow depends on which tasks and costs matter for an evaluation. EvoAgent improves pooled accuracy, whereas LLM-Debate and ChatEval lead on particular benchmarks despite lower pooled scores. CAMEL and Jarvis use fewer tokens but also have lower accuracy, so a lower pooled score alone says little about a workflow’s token cost. The pattern also differs by backend: all evaluated MAS trail Core in the Qwen3-32B GAIA run, while several exceed it with GPT-4.1. The response analyses add concrete optimization targets to these performance profiles: examining resource allocation when repeated calls reach execution limits, and checking whether correct role answers survive aggregation and extraction. These are hypotheses for subsequent controlled tests. The shared protocol allows resulting workflow changes to be compared on the same tasks.

### แหล่ง: parallel_mcp (1.0708389282226562s)
{
  "search_id": "search_7f71b45b34148f438d61640359586ebe",
  "results": [
    {
      "url": "https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them?f80ce999_sort_date=desc",
      "title": "When to use multi-agent systems (and when not to) | Claude by Anthropic",
      "publish_date": "2026-01-23",
      "excerpts": [
        "This overhead stems from duplicating context across agents, coordination messages between agents, and summarizing results for handoffs.\n\nA decision framework for multi-agent systems\n\nMulti-agent architectures provide value when they address specific constraints that a single agent cannot overcome. This means multi-agent architectures should be reserved for cases where they provide clear benefits that justify the additional cost. Managed infrastructure can also handle this for you (see multiagent orchestration in Claude Managed Agents) .\nThe patterns below represent cases where we consistently observe positive returns on this investment.\n\nContext protection\n\n...\n\nParallelization\n\nRunning multiple agents in parallel allows you to explore a larger search space than a single agent can cover. This pattern has proven particularly valuable for search and research tasks.\nAnthropic's research team documented this in how we built our multi-agent research system . A lead agent analyzes a query and spawns multiple subagents to investigate different facets in parallel.\n\n...\n\nWhen you need to search across a large information space or investigate many angles of a complex question, parallel agents can cover more ground than a single agent working within its context limits. The tradeoff is higher token usage and often longer total execution time in exchange for more comprehensive results.\n\nSpecialization\n\nDifferent tasks sometimes benefit from different tool sets, system prompts, or domains of expertise. Rather than providing a single agent with access to dozens of tools, specialized agents with focused toolsets matched to their responsibilities can improve reliability.\n\n...\n\n* Negative tests. Direct the verifier to attempt inputs that should fail and confirm they do.\n* Explicit instructions. The instruction \"You MUST run the complete test suite before marking as passed\" is essential. Without explicit requirements for comprehensive validation, verification agents take shortcuts.\n\nChoosing between single-agent and multi-agent systems\n\nMulti-agent systems are powerful, but not universally appropriate. Before adding the complexity of multiple coordinated agents, confirm that:\n1. Genuine constraints exist that multi-agent solves, such as context limits, parallelization opportunities, or need for specialization.\n2. Decomposition follows context, not problem type. Group work by what context it requires, not by what kind of work it is.\n3. Clear verification points exist where subagents can validate work without requiring full context.\nOur advice? Start with the simplest approach that works, and add complexity only when evidence supports it.\nThis is the first in a series of posts on multi-agent systems. For more on single-agent patterns, see Building effective agents . For context management strategies, see Effective context engineering for AI agents . For a deep dive into how we built our multi-agent research system, see How we built our multi-agent research system .\n\nAcknowledgements\n\nWritten by Cara Phillips, with contributions from Paul Chen, Andy Schumeister, Brad Abrams, and Theo Chu."
      ]
    },
    {
      "url": "https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them",
      "title": "When to use multi-agent systems (and when not to) | Claude by Anthropic",
      "publish_date": "2026-01-23",
      "excerpts": [
        "The patterns below represent cases where we consistently observe positive returns on this investment.\n\n### Context protection\n\nLarge language models have finite context windows, and response quality can degrade as context grows. When an agent's context accumulates information from one subtask that is irrelevant to subsequent subtasks, context pollution occurs. Subagents provide isolation, with each operating in its own clean context focused on its specific task.\n\nConsider a customer support agent that needs to retrieve order history while diagnosing technical issues. If every order lookup adds thousands of tokens to the context, the agent's ability to reason about the technical problem degrades.\n\n...\n\n## Context-centric decomposition\n\nWhen adopting a multi-agent architecture, the most important design decision is how to divide work between agents. We've observed that teams frequently make this choice incorrectly, leading to coordination overhead that negates the benefits of multi-agent design.\n\nThe key insight is to adopt a **context-centric view** rather than a problem-centric view when decomposing work.\n\n...\n\n## Choosing between single-agent and multi-agent systems\n\nMulti-agent systems are powerful, but not universally appropriate. Before adding the complexity of multiple coordinated agents, confirm that:\n\n1. **Genuine constraints exist** that multi-agent solves, such as context limits, parallelization opportunities, or need for specialization.\n2. **Decomposition follows context, not problem type.** Group work by what context it requires, not by what kind of work it is.\n3. **Clear verification points exist** where subagents can validate work without requiring full context.\n\nOur advice? Start with the simplest approach that works, and add complexity only when evidence supports it."
      ]
    },
    {
      "url": "https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them",
      "title": "When to use multi-agent systems (and when not to) | Claude by Anthropic",
      "publish_date": "2026-01-23",
      "excerpts": [
        "After building multi-agent systems and working with teams deploying them in production, we've identified three situations where multiple agents consistently outperform a single agent: when context pollution degrades performance, when tasks can run in parallel, and when specialization improves tool selection or task focus. Outside these situations, the coordination costs typically exceed the benefits.\nIn this article, we share how to recognize single-agent limits, identify the three scenarios where multi-agent systems excel, and avoid common implementation mistakes.\n\nThe case for starting with a single agent\n\nA well-designed single agent with appropriate tools can accomplish far more than many developers expect.\nMulti-agent systems introduce overhead. Every additional agent represents another potential point of failure, another set of prompts to maintain, and another source of unexpected behavior.\n\n...\n\nChoosing between single-agent and multi-agent systems\n\nMulti-agent systems are powerful, but not universally appropriate. Before adding the complexity of multiple coordinated agents, confirm that:\n1. Genuine constraints exist that multi-agent solves, such as context limits, parallelization opportunities, or need for specialization.\n2. Decomposition follows context, not problem type. Group work by what context it requires, not by what kind of work it is."
      ]
    },
    {
      "url": "https://www.designgurus.io/blog/single-agent-vs-multi-agent-systems",
      "title": "Single-Agent vs Multi-Agent Systems: When Splitting the Work Is Worth It",
      "publish_date": "2026-11-11",
      "excerpts": [
        "Single-Agent vs Multi-Agent Systems: When Splitting the Work Is Worth It\n\nImage\nArslan Ahmad\nNovember 11th, 2026\nAdd as a preferred source\nStart with a single agent. Split the work across several agents only when parts can run in parallel, one context window is too small, or parts need different tools or an independent reviewer.\nImage\nOn This Page\nWhat is a single-agent system?\nWhat is a multi-agent system?\nWhat does a multi-agent system cost?\nWhen is splitting the work worth it?\nWhen should you keep one agent?\nCommon multi-agent topologies\nA decision checklist\nSingle-agent vs multi-agent compared\nFrequently asked questions\nRelated reading\nShort answer: start with a single agent.\n\n...\n\nWhen is splitting the work worth it?\n\nFour conditions justify the costs above. A task usually needs at least one of them, and the strongest cases have two.\n1. The task has independent parts that can run in parallel. Research is the standard example. Comparing ten vendors means ten separate searches that do not depend on each other, so ten workers can run at once. Anthropic reported that its multi-agent research system, with a Claude Opus 4 orchestrator and Claude Sonnet 4 workers, scored 90.2 percent higher than a single Claude Opus 4 agent on its internal research evaluation. That result came from breadth-first questions, where the parallel searches were the point.\n\n...\n\n4. The output needs an independent check. A model that reviews its own work tends to accept its own reasoning. A separate reviewer agent with a fresh context and its own instructions, such as checking every claim against a source, catches errors that the writer agent cannot see. This works best when the review criteria are concrete.\nWant to build these designs step by step? Grokking Agentic Design Patterns covers orchestrator workers, context-isolated sub-agents, and the reliability patterns that keep multi-agent runs from failing quietly.\n\nWhen should you keep one agent?\n\nKeep one agent when the steps depend closely on each other. In most coding tasks, a change to one file affects the next change, so every step needs the full picture. Anthropic noted that tasks where all agents must share the same context, or where agents depend heavily on each other, are not yet a good fit for multi-agent systems, and that most coding tasks have fewer parallel parts than research.\nKeep one agent when the task is short. If a single agent finishes in 8 calls, no split can save much time, and the orchestrator alone may add 3 or 4 calls.\nKeep one agent when consistency matters more than speed. Two workers that each write half of a report will choose different terms, formats, and assumptions. One agent writing the whole report produces one voice and one set of decisions.\nFinally, keep one agent while you are still learning what the task needs. A single agent with good tools and good traces shows you where it struggles. Those traces tell you which part, if any, deserves its own agent.\n\nCommon multi-agent topologies\n\n...\n\nSingle-agent vs multi-agent compared\n\n* Factor | Single agent | Multi-agent\n* Token cost | Lowest | About 2 to 4 times a single agent\n* Time to finish | Steps run one after another | Faster when parts run in parallel\n* Context | One shared context | Separate contexts, joined by briefs\n* Failure points | One loop | Every brief, worker, and merge step\n* Debugging | One trace | Traces across all agents\n* Best fit | Coupled steps, short tasks, coding | Broad research, large inputs, split permissions\nThe table compresses one rule: a multi-agent system is a way to spend more tokens to get parallel work, larger effective context, or separation of duties. When the task needs none of those three, a single agent is the better design.\n\nFrequently asked questions"
      ]
    },
    {
      "url": "https://website.claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them",
      "title": "When to use multi-agent systems (and when not to) | Claude",
      "publish_date": "2026-01-23",
      "excerpts": [
        "We've observed teams build elaborate multi-agent systems with separate agents for planning, execution, review, and iteration, only to discover that they suffered from lost context at each handoff and spent more tokens coordinating than executing. In our testing, multi-agent implementations typically use 3-10x more tokens than single-agent approaches for equivalent tasks. This overhead stems from duplicating context across agents, coordination messages between agents, and summarizing results for handoffs.\n\nA decision framework for multi-agent systems\n\nMulti-agent architectures provide value when they address specific constraints that a single agent cannot overcome. This means multi-agent architectures should be reserved for cases where they provide clear benefits that justify the additional cost.\nThe patterns below represent cases where we consistently observe positive returns on this investment.\n\nContext protection\n\n...\n\nMoving forward\n\nMulti-agent systems are powerful, but not universally appropriate. Before adding the complexity of multiple coordinated agents, confirm that:\n1. Genuine constraints exist that multi-agent solves, such as context limits, parallelization opportunities, or need for specialization.\n2. Decomposition follows context, not problem type. Group work by what context it requires, not by what kind of work it is."
      ]
    },
    {
      "url": "https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work",
      "title": "Towards a science of scaling agent systems: When and why agent systems work",
      "publish_date": null,
      "excerpts": [
        "# Towards a science of scaling agent systems: When and why agent systems work\n\nJanuary 28, 2026\n\nYubin Kim, Research Intern, and Xin Liu, Senior Research Scientist, Google Research\n\nThrough a controlled evaluation of 180 agent configurations, we derive the first quantitative scaling principles for AI agent systems, revealing that multi-agent coordination dramatically improves performance on parallelizable tasks but degrades it on sequential ones; we also introduce a predictive model that identifies the optimal architecture for 87% of unseen tasks.\n\n## Quick links\n\n* [Paper](arxiv.org/abs/2512.08296)\n\n...\n\n## Results: The myth of \"more agents\"\n\nTo quantify the impact of model capabilities on agent performance, we evaluated our architectures across three leading model families: OpenAI GPT, Google Gemini, and Anthropic Claude. The results reveal a complex relationship between model capabilities and coordination strategy. As shown in the figure below, while performance generally trends upward with more capable models, multi-agent systems are not a universal solution — they can either significantly boost or unexpectedly degrade performance depending on the specific configuration.\n\n_Performance comparison across three major model families (OpenAI GPT, Google Gemini, Anthropic Claude) showing how different agent architectures scale with model intelligence, where multi-agent systems can either boost or degrade performance depending on the configuration._\n\nThe results below compare the performance of the five architectures across different domains, such as web browsing and financial analysis. The box plots represent the accuracy distribution for each approach, while the percentages indicate the relative improvement (or decline) of multi-agent teams compared to the single-agent baseline. This data highlights that while adding agents can drive massive gains in parallelizable tasks, it can often lead to diminishing returns — or even performance drops — in more sequential workflows.\n\n_Task-specific performance showing that multi-agent coordination yields substantial gains on parallelizable tasks like Finance-Agent (+81%) while degrading performance on sequential tasks like PlanCraft (-70%)._\n\n### The alignment principle\n\nOn parallelizable tasks like financial reasoning (e.g., distinct agents can simultaneously analyze revenue trends, cost structures, and market comparisons), centralized coordination improved performance by 80.9% over a single agent. The ability to decompose complex problems into sub-tasks allowed agents to work more effectively.\n\n### The sequential penalty\n\nConversely, on tasks requiring strict sequential reasoning (like planning in PlanCraft), every multi-agent variant we tested degraded performance by 39-70%. In these scenarios, the overhead of communication fragmented the reasoning process, leaving insufficient \"cognitive budget\" for the actual task.\n\n### The tool-use bottleneck\n\nWe identified a \"tool-coordination trade-off\". As tasks require more tools (e.g., a coding agent with access to 16+ tools), the \"tax\" of coordinating multiple agents increases disproportionately.\n\n## Architecture as a safety feature\n\nPerhaps most important for real-world deployment, we found a relationship between architecture and reliability. We measured _error amplification_ , the rate at which a mistake by one agent propagates to the final result.\n\n_Comprehensive metrics across architectures reveal that centralized systems achieve the best balance between success rate and error containment, while independent multi-agent systems amplify errors by up to 17.2x._\n\nWe found that independent multi-agent systems (agents working in parallel without talking) amplified errors by 17.2x. Without a mechanism to check each other's work, errors cascaded unchecked. Centralized systems (with an orchestrator) contained this amplification to just 4.4x. The orchestrator effectively acts as a \"validation bottleneck\", catching errors before they propagate."
      ]
    },
    {
      "url": "https://fdetimes.net/en/analysis/multi-agent-parallel-reads-single-writer",
      "title": "Multi-agent systems: parallel reads, one writer | FDE Times",
      "publish_date": "2026-10-08",
      "excerpts": [
        "FDE Pulse FDE jobs open 642 New in 7 days 41 Companies hiring 97 Remote-friendly 25% Median US pay $204k Top hirer Databricks 122\nThe newspaper of the Forward Deployed Engineer\nAnalysis\n\nMulti-agent systems: parallelise the reading, keep the writing in one thread\n\nAnthropic and Cognition published opposite conclusions a day apart. Read the two posts together, though, and the real dividing line is fairly clear: don't ask how many agents you need. Ask which agent is allowed to write.\nPhoto: Christina Morillo / CC0\nStephane Trinh Editor, FDE Times 8 Oct 2026 · 7 min read\n☆ Save Share LinkedIn Facebook X Copy link\n\nIn brief\n\n* Multi-agent systems win clearly at research, where most of the work is reading and can be split in parallel. For code, the advantage is much weaker.\n* The price is roughly 15 times the tokens of chat, plus non-deterministic behaviour that makes debugging hard; Anthropic has to rely on full production tracing to diagnose failures.\n\n...\n\nIts observation: reading is inherently easier to parallelise than writing. Seen through that split, the other two posts make sense: research is reading, writing code is writing.\nKey point\nThe right question is not “one agent or many” but “how many agents are allowed to write”.\nConsider an example. One subagent reads documentation on vendor A, another reads about vendor B. The two jobs do not tread on each other, because reading does not change the world.\nBut if the first subagent writes a date-handling function in UTC and the second writes interface code that implicitly assumes local time, each is “correct” on its own and wrong once combined. Those are exactly the implicit decisions Cognition is talking about.\n\nThe cost is not just the bill\n\n...\n\nFor Anthropic, the trace is a tool for engineers to find bugs; for Cognition, it is what an agent needs so it does not make decisions with missing information.\nTwo different purposes, but they point to the same thing: what needs preserving is the whole chain of steps, not just the final answer.\n\nThe pattern that works: many eyes reading, one hand writing\n\nIn April 2026, Cognition returned to the subject with an update that was softer than the previous year’s headline. Its conclusion: multi-agent currently works best when writing stays in a single thread. That matches LangChain’s read/write split.\nThe most useful concrete pattern from that post is the clean-context reviewer. According to Cognition, such a reviewer catches bugs that the coding agent itself cannot see. The reason is simple: the agent that wrote the code carries all of its own assumptions, while the reviewer only reads the result, is not steered by the earlier line of thinking, and, crucially, writes nothing.\nPutting the sources together yields a decision table that none of them sets out in full:\n* Client scenario | Read or write | Sensible architecture | Why\n* Synthesising information from many independent sources | Mostly read | Lead agent + parallel subagents | Splittable, and valuable enough to justify the token cost\n* Editing code across many files | Write | One linear agent | Implicit decisions from multiple agents will conflict\n* Checking code an agent has just written | Read | Add a clean-context reviewer | Catches bugs the writing agent misses, without touching the write path"
      ]
    },
    {
      "url": "https://levystreet.com/engineering/multi-agent-systems-in-practice",
      "title": "Multi-Agent Systems in Practice: When They Pay Off | Levy Street",
      "publish_date": "2026-10-19",
      "excerpts": [
        "6. Where multi-agent systems go wrong\nShort answer\nA multi-agent system splits one task across several model instances, typically a lead agent that delegates sub-tasks to agents with their own context windows. It can outperform a single agent on broad, parallelisable work such as research across many sources, but it spends far more tokens and adds coordination failures. Adopt it only after a controlled comparison against a single-agent baseline on the same tasks, tools and budget.\n* Multi-agent designs suit breadth-first, parallel work; tightly coupled tasks like most coding suit them poorly.\n* Anthropic reported multi-agent research runs use about 15 times the tokens of a chat.\n* Compare against a single agent with the same tools, models and token budget, graded blind.\n* Report cost per successful task and latency, not just quality.\n* Let sub-agents gather evidence; keep writes and final decisions in one place.\n\n...\n\nThe same post reports that agents use about 4 times the tokens of a chat and multi-agent systems about 15 times, and that token usage alone explained 80% of performance variance in one browsing evaluation. It also says domains where agents must share the same context or have many dependencies, including most coding, are not a good fit today.\nCognition’s Don’t Build Multi-Agents argues the opposite case from the same facts: share full context and traces, because actions carry implicit decisions and conflicting decisions produce bad results.\nRead together, the rule is practical. If sub-tasks can run independently and return evidence, parallel agents can buy breadth. If each step depends on decisions made in the last one, a single agent with a well-managed context usually wins.\n\nDesign a controlled comparison\n\nDecide with an experiment, not an architecture diagram. The comparison has to hold everything constant except the thing being tested.\n\n...\n\nWhat to measure\n\n* Metric | Definition | Why it matters\n* Task success rate | Share of tasks meeting every written criterion | The headline quality number\n* Rubric score | Mean graded score per task, averaged over runs | Shows partial credit and variance\n* Cost per successful task | Total spend divided by successful tasks | Failed runs still cost money\n* Latency | p50 and p95 wall-clock time per task | Parallelism can cut time even when it raises cost\n* Coordination overhead | Tokens spent on planning, delegation and handoff messages, as a share of total | Shows how much spend does no direct work"
      ]
    },
    {
      "url": "https://politetechsoftware.com/insights/multi-agent-ai-systems/",
      "title": "Multi-Agent AI Systems: Patterns, Trade-offs, Use Cases | PoliteTech",
      "publish_date": "2026-04-20",
      "excerpts": [
        "* A multi-agent system is several AI agents, each with its own instructions, tools and context, coordinating through an orchestrator, handoffs or shared state.\n* Common patterns are orchestrator–workers, handoff chains, parallel specialists with an aggregator, and generator–critic loops.\n* Multiple agents help when work can run in parallel, when specialised contexts or permissions should be separated, or when a task exceeds one agent’s context.\n* They cost more and fail in new ways: lost context between agents, loops, conflicting outputs and harder debugging.\n* Start with one agent. Move to several only when evaluation shows a measurable gain that justifies the extra cost and complexity.\nOn this page\n\n...\n\nSingle agent versus multiple agents\n\n* Aspect | Single agent | Multi-agent system\n* — | — | —\n* Design effort | Lower | Higher: roles, protocols and coordination\n* Cost per task | Lower | Higher: more model calls and duplicated context\n* Latency | Sequential steps | Can be lower when work runs in parallel; higher with many handoffs\n* Context | One context window holds everything | Each agent sees a focused context\n* Permissions | One set of tools for all steps | Tools and data can be separated by role\n* Debugging | One trace to follow | Interactions across agents are harder to trace\n* Failure modes | Loops, wrong tool use | All of those, plus lost information, conflicts and deadlocks\nMulti-agent systems trade simplicity for specialisation and parallelism.\n\nCoordination patterns\n\nOrchestrator and workers\n\n...\n\nParallel specialists and aggregator\n\nSeveral agents examine the same input from different angles — security, performance and readability reviews of a code change — and an aggregator combines their findings. Work runs concurrently, which reduces latency.\n\nGenerator and critic\n\nOne agent produces output; another evaluates it against criteria and sends feedback until it meets the bar or a limit is reached. This often improves quality for writing, code and plans, at the cost of extra iterations.\n\nWhen multiple agents are worth it\n\n...\n\n* Token multiplication. Each agent receives instructions and context, and messages between agents add more. Measure cost per completed task, not per call.\n* Lost information. Summaries passed between agents drop details that later turn out to matter.\n* Loops and deadlocks. Agents can hand work back and forth or wait on each other indefinitely. Budget steps and time for the whole system, not just each agent.\n* Conflicting outputs. Parallel agents may disagree. Define how the aggregator resolves conflicts.\n* Compounding errors. A mistake early in the chain propagates. Validate intermediate outputs.\n* Debugging difficulty. Without end-to-end tracing across agents, finding the cause of a bad result is slow.\n* Security exposure. Each agent and message channel is a place where injected instructions can spread. Treat messages between agents as untrusted when they contain external content (OWASP LLM01) and limit each agent’s agency (LLM06).\n\nWorked example: one agent or three?"
      ]
    },
    {
      "url": "https://www.anthropic.com/engineering/multi-agent-research-system",
      "title": "How we built our multi-agent research system \\ Anthropic",
      "publish_date": "2025-06-13",
      "excerpts": [
        "We found success focusing on end-state evaluation rather than turn-by-turn analysis. Instead of judging whether the agent followed a specific process, evaluate whether it achieved the correct final state. This approach acknowledges that agents may find alternative paths to the same goal while still ensuring they deliver the intended outcome. For complex workflows, break evaluation into discrete checkpoints where specific state changes should have occurred, rather than attempting to validate every intermediate step."
      ]
    }
  ],
  "warnings": null,
  "metadata": null,
  "session_id": "session_7f71b45b34148f438d61640359586ebe"
}


=== รูปแบบผลลัพธ์ ===
markdown ภาษาไทย 5 หัวข้อ ไม่ต้องอธิบายว่ากำลังทำอะไร
