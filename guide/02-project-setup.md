# 2. Project setup

A project starts with three spaces and two team decisions.

## Spaces

| Space | Content |
|---|---|
| Board in the task tracker | Epics, stories and tasks. Each issue carries only links to the wiki and short progress comments. |
| Workspace on the wiki | End states in `plans/`, roadmaps with reports, project rules, the test suite, decision records, incident analyses. |
| Board for agents | Tasks that agents hand to each other, for example the implementing agent's request to the test agent to check a scenario. |

The wiki is the only place with full text. A tracker issue links to its end-state page and does not copy it. When a decision is recorded, the tracker and the chat get one line with a link.

Keeping each project in its own spaces also keeps clients apart: an agent working on one project reads only that project's workspace.

## Team decision 1: the test suite

At the start of the project the team decides which kinds of test the project runs, with which tools and thresholds, and records it on the wiki. Agents read the test suite from there. [Testing](06-testing.md) lists the kinds of test that every project runs and the ones a project chooses.

## Team decision 2: how the project deploys

Every project records its deployment path on the wiki: which environments exist, what CI deploys on its own, and how a change is rolled back. One rule holds in every project: deployment to production waits for a human's confirmation.

## Project rules

Project rules are conventions and architectural decisions that every agent in the project follows, for example "all public endpoints are versioned under `/v1`". They live in the project workspace on the wiki.

An agent proposes a new rule or a change to a rule during a conversation with its human. The human approves, and the agent writes the rule to the wiki. Other team members see the new rule in their next [morning review](03-morning-review.md) and can object to it there.

Any rule can have an exception: a project rule, a threshold from [Testing](06-testing.md) or a budget from [Code structure](10-code-structure.md). The agent takes the exception on its own when it has a good reason, and writes the rule, the place and the reason to the "Agent decisions" section of the roadmap. The pull request lists it under "Exceptions to rules", and the reviewer checks the reason there. A reason the reviewer does not accept is a finding like any other. The four limits of [autonomy](08-autonomy-limits.md) are not rules of this kind: they define when the agent asks, so an exception to them is a question to the human.

An exception that holds for the whole project goes on the project's own wiki page next to the rule it changes, with the date and the reason. In one project the mutation job took about 30 minutes on every pull request and held up the preview releases built from the development branch. The project's `test-suite` page now says that mutation tests run only on pull requests into the stable branch, where releases are tagged, and gives that reason. The 70 % threshold still applies to every stable release, and the guide's rule stays as it is for other projects.

Preferences of one person, such as the order in which they want matters presented or their working hours, stay in that person's local agent memory and are not project rules.
