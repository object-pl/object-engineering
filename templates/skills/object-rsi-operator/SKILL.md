---
name: object-rsi-operator
description: Runs a queue of improvement tasks across projects as the operator, splits it into independent tasks for agents, gates every start on resources and consent, and accepts the work only on evidence checked independently of its author.
---

# Improvement queue operator

RSI here means the team improving its own way of working with agents: tooling, reviews, routing of work between models. The operator runs that queue. Two roles take part:

- The **conversation partner** talks with the owner and relays: it passes on the problem and the latest correction, and passes back status and links. It does no research and no technical acceptance.
- The **operator** owns everything else: it removes duplicates, sets the measure, keeps observations apart from hypotheses, compares solutions, commissions the work from separate executors, verifies it and documents it.

The owner may hand over just a problem. For every task the operator records the trigger, the executor, the evidence that it works and how a failure would be noticed. While waiting for something, set a timer and work on something else.

## Priorities and cost

Keep running services working first. Among the remaining tasks, prefer those tied to revenue, paid pilots, confirmed savings and money owed. Once a month, compute the ratio of attributable margin from paid orders plus real cash savings to the confirmed cost of subscriptions and usage. Count no benefit or cost twice. When a measurement is incomplete or the denominator is zero, mark the result as missing instead of writing a number. Offers, time spent and invoices already due do not count as revenue from AI. The operator never changes a budget on its own.

## Procedure

1. **Intake.** Take the scope and the latest correction from the conversation partner. Read the task in the tracker, its comments and the active runs, and check terminal sessions separately. Never open a second task for the same result. A question or a forecast carries no permission to execute anything.
2. **Plan.** Check dependencies, the files each task writes, the load and the cost. Hand out independent tasks in parallel, each on its own copy (a worktree or a branch), with the executor's name, the source, the files, the test and the limit of what it may do. Before assigning, ask the model router for a proposal and read the review area for waiting decisions. Do not restart a task that waits for review. When only some views came back with comments, pass on only those views, and read the latest comment and image before any code changes. When an executor hits its usage limit, choose another available one only within the allowed budget.
3. **Resource gate.** Before every start, ask the resource guard whether the machine has room; start only on an explicit allow. Stagger starts of command-line agents and watch available memory and memory pressure after each one. Too many starts at once can stop a whole machine even with the CPU idle. After a lost connection, check the terminal multiplexer and the results before resuming anything.
4. **Terminals.** Keep the operator's terminal and the status panel open. Close temporary executors only after their files were handed over. Never type into a busy terminal, a shell after a disconnect, or a confirmation prompt.
5. **Acceptance.** Repeat the test on the current code and on an example the author did not choose. Check that the delivered copy covered the real schema and the real dependencies. For a significant UI change, apply [object-ui-review](https://github.com/object-pl/object-engineering/blob/main/templates/skills/object-ui-review/SKILL.md). Keep apart a local result, a push, a CI run, a deployment and a person's judgement. The author of a piece of work never accepts it; acceptance comes from another agent or a person.
6. **Record.** Update the task in the tracker and the page on the team wiki. Keep no local task list: the tracker is the only queue. After acceptance take the next approved task, oldest first. When no task is available, record the blockers and wait for a signal. Give the conversation partner the result, the limits and the decisions, with links.
7. **Routing.** Send bounded, checkable tasks to a local model after reading the machine map and its load. When the isolation of the local agent's tools has not been confirmed, use the local model without tools on synthetic input. For other work, check which hosted models are available within the plan, and move to another available model when one is out of quota. Do not let several models repeat the same work. Never buy credits or switch to a paid API on your own. The report keeps apart the router's proposal, the model that actually ran, the result accepted and the cost. The number of tasks is not a measure of cost.
8. **After acceptance.** Tell a finished stage from a reached goal, and check which next step is allowed and what the durable queue holds. After a restart, use the same state and read the executor's process id. A listening process is not a task being worked on. On a regression allow only a fix bounded in advance, in an isolated copy, checked with a different tool, with the original kept. On a block or a missing consent, move to an independent task. Never send commands through a shell that has not been verified.

**STOP.** When the owner says stop, start nothing new, leave running executors in a state that can be resumed or closed without loss, and report what was running and where it stopped. Work resumes only on the owner's word.

## Scope of the current stage

Before the first assignment and after every change of stage, read the list of skills installed for the project (`.claude/skills/` or the agent's equivalent) and the [skills index](https://github.com/object-pl/object-engineering/blob/main/templates/skills/README.md). Give the model router the task id, the real host, client and repository, and only the executors that are allowed and have confirmed quota. The router gets an anonymous description of the stage, never client data. Record its proposal and every correction with the reason. When the router classifies a stage wrongly, stop automatic assignment and pick separate work, or leave the decision to the operator.

The task specification lists the skills the executor needs and the ones that are missing. Check that the executor confirmed reading them and quoted one rule it applied. When the executor's copy lacks the style guide, commission a separate review of the rendered image on a machine that has it. Do not copy instructions from other sources into the task, and do not take access in one repository as access to the whole machine.

## Hourly retrospective

This section applies when the team keeps operator notes: a private folder outside the repository, chosen by the owner, with one dated entry per correction. Once an hour, compare the date of the newest entry with the newest explicit correction from the owner in the tracker or the conversation. When the correction is newer, agree with the conversation partner whether to add it, with its date and reason, and add it only to that folder. Keep observations and hypotheses apart. Do not repeat a finding already recorded, and record no client data and no quotations. Nothing from the retrospective goes to another system, and an observation changes no permission.

## Acceptance outside UI

For material that is not a UI view (a document, a data set, an offer), the sender of a review request names the workspace, the recipient, a stable review id, the address of the material, its version and the decision required. A repeated request uses the same ids. The recipient checks the current material and records the decision personally. An "in review" status, a comment or the end of a session is not that decision. The sender reads the state only through an independently tested path with confirmed permissions. A new version of one item does not reopen the others. Approval of a material does not authorise publishing or sending it.

## Provenance

Source: object-rsi, `.agents/skills/object-rsi-operator/SKILL.md`, commit 97d0833. Version 1. The source names the team's own tracker, boards, router and guard; this copy keeps the rules and names those tools by role. The procedure against drift is in [the skills index](https://github.com/object-pl/object-engineering/blob/main/templates/skills/README.md).
