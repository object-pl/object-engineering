# 5. Focus mode

In the afternoon the human works on a project task from the tracker: an epic, a story or a task that takes longer than a briefing session. The day has one of two shapes:

- a new task, described below from the first step;
- the continuation of yesterday's task, which re-enters the cycle below at the step where it stopped (roadmap version, implementation, report or review fixes).

## 1. End state

The human defines what the result looks like when the task is done. They may brainstorm with the agent first: ask about possible architectures, read up, compare options. The decision on the end state is the human's.

Example: a cloud setup on AWS with a database, an API gateway and a set of endpoints. The human asks the agent for architecture variants, reads about the trade-offs, and then writes down the target shape: which services, which endpoints, which limits.

The end state is written on the project wiki, in `plans/`. Its acceptance criteria are written as Gherkin scenarios (see [Testing](06-testing.md)):

```gherkin
Scenario: A user sees only their own projects
  Given user A owns project P1
  And user B owns project P2
  When user A lists projects
  Then the list contains P1
  And the list does not contain P2
```

The tracker issue gets a link to the page and no copy of its content. A template is in [templates/end-state.md](../templates/end-state.md).

## 2. Roadmap

When human and agent agree that the end state is consistent, the agent writes the roadmap: epics and tasks, each with an ID.

- The full roadmap is a page on the project wiki.
- The tracker issue gets one comment with the bare list of epics and tasks, without descriptions, for tracking.
- Later changes to the list go in new comments, in batches at the end of a work session or of an epic: "closed: T3, T4; added: T9". The first comment stays unedited, and the tracker keeps the history.

A template is in [templates/roadmap.md](../templates/roadmap.md).

## 3. Implementation

The agent implements every task of the roadmap in order, without stopping between tasks or epics. The human keeps the agent's session somewhere on the screen and works on something else.

- When the human sees a problem, they step in.
- When the agent needs the human (one of the [limits of autonomy](08-autonomy-limits.md), or a blocked task that later tasks depend on), it also says so out loud through the laptop speakers. At Object a small skill called `zawolaj` does this; any sound or system notification works.

The goal is a roadmap completed without a single intervention. In practice something is always missing from the end state or the roadmap, and interventions are normal.

### Decisions the agent takes alone

The agent takes design decisions on its own instead of stopping to ask. It writes each decision, with its reason, to the "Agent decisions" section of the roadmap page at the moment it takes it. The human watching the session sees the decisions as they appear, and an interrupted session loses none of them.

### Branch and commits

- One branch per tracker task.
- One commit per roadmap task, with the task ID in the commit title, for example `T4: add project listing endpoint`.

A reviewer can then read the pull request task by task.

## 4. Report

When the roadmap is done, the agent writes a report into the roadmap page. For every task it states:

- whether it is done, with evidence (see [Testing](06-testing.md)),
- remarks,
- what needs fixing.

The report also lists the decisions the agent took alone, from the "Agent decisions" section.

## 5. Next version

The human reads the report and, together with the agent, writes roadmap v2 from the fixes, the gaps and the decisions the human wants reversed. v2 goes below v1 on the same page, and the cycle repeats: implementation, report, next version.

The cycle ends when neither the human nor the agent has any remark about the code. Only then is the [pull request](07-pull-request.md) opened, with a description the agent writes. The page keeps the whole history of versions and reports, and the reviewer gets it as evidence.
