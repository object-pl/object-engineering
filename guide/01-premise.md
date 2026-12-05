# 1. Premise

An agent working through a roadmap for an afternoon produces a pull request of 10,000 lines or more. A reviewer can read such a diff in places, never in full. Trust in the change has to come from other sources: a written end state agreed before any code exists, acceptance tests derived from it, reports with evidence for every roadmap item, and review agents whose findings are checked before a person reads them.

## The day

The guide follows one working day of one developer, from 9:00 to 17:00. Every chapter describes what the human does at that stage and what the agents do.

| Time | Stage | Chapter |
|---|---|---|
| Before 9:00 | The agent collects open matters from the tracker, wiki, agent board and chat, and prepares fixes for review comments | [Morning review](03-morning-review.md) |
| Morning | The human answers the decision document; human and agent clear the day's small matters together | [Briefing](04-briefing.md) |
| Afternoon | The human sets the end state of a project task; the agent plans and implements it, then reports | [Focus mode](05-focus-mode.md) |
| End of the task | A pull request goes to another person for review | [Pull request](07-pull-request.md) |

The [makigami diagram](../diagrams/makigami.svg) shows the same day with one lane per participant and every exchange between two of them.

The morning is mostly communication: answers for the team, unblocking people and agents who wait on a decision, and notes for the afternoon. The briefing supplements the team's daily meeting and does not replace it.

## What the human does

- Defines the end state of every task and agrees the acceptance scenarios.
- Answers decisions that agents and colleagues put in front of them.
- Reads reports and evidence, and decides what goes into the next roadmap.
- Reviews other people's pull requests, first alone and then with an agent.
- Confirms every action that is irreversible, costs money, touches security or publishes something outside the company.

## What the agents do

- Collect and summarise everything that waits for the human.
- Write the roadmap, the code, the unit tests and the reports.
- Take design decisions on their own and log every one of them.
- Write acceptance tests in a separate agent that never sees the implementation.
- Review pull requests through several narrow reviewers and a verifier.

## Scope

The guide covers project work: tasks with an end state, a roadmap and a pull request. Each project has its own tracker board, wiki workspace and agent board (see [Project setup](02-project-setup.md)). Deployment and operations differ between projects; [After merge](09-after-merge.md) gives the few rules they share.
