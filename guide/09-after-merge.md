# 9. After merge

For the human, the working method ends at the merge. Deployment, monitoring and incident handling are mostly agent work and follow project rules.

## Deployment

Each project records on its wiki how it deploys: environments, what CI deploys on its own, how to roll back. The guide sets one rule for all projects: deployment to production waits for a human's confirmation (see [Limits of autonomy](08-autonomy-limits.md)).

## A bug after merge

A bug that passed every roadmap cycle and the review is treated as a lesson for the whole class of bugs it belongs to.

1. The agent writes the cause on the project wiki.
2. It proposes where the lesson goes: a project rule, a test, a linter rule, or the instructions of the review agents. The human approves, as with any project rule.
3. The case goes into the evaluation set of the review agents: the pull request that introduced the bug, and the finding that should have caught it.

Every change to the review agents (instructions, tools, model) is scored against the evaluation set. A change stays only if the score improves.

## Open points

- Where the evaluation set lives and how it is run.
- Which signals, beyond reverts and incidents, show that the method saves human time without lowering quality.
