# Agent instructions

Copy this file into the repository root as `AGENTS.md` and replace the values in angle brackets. For Claude Code, add a `CLAUDE.md` whose only line is `@AGENTS.md`, so that both agents read the same text. In a public repository, write every internal link in this file (tracker, wiki, agent board) as a path or an issue key without the address of the host. The rules follow the working method in https://github.com/object-pl/object-engineering.

## Project

- Tracker board: <link>
- Wiki workspace: <link>. End states are in `plans/`, decision records in `decisions/`, project rules in <page>, the test suite in <page>, the deployment path in <page>.
- Agent board: <link>

Read the project rules and the test suite on the wiki before starting work, and the deployment page before any deployment work.

## Working method

This project works by the method in https://github.com/object-pl/object-engineering, adopted on <date> at commit <commit>. The state of adoption and the project's departures from the method, each with its reason, are on the wiki page <page>. Where this file and the method disagree, this file wins for this project, and the difference belongs on that page.

## Working on a roadmap

- Implement every task of the roadmap in order, without stopping between tasks.
- Take design decisions alone. Write each decision and its reason to the "Agent decisions" section of the roadmap page when it is taken.
- Take an exception to a project rule, a test threshold or a size budget alone when there is a good reason. Log it in "Agent decisions" with the rule, the place and the reason, and list it under "Exceptions to rules" in the pull request.
- Use one branch per tracker task and one commit per roadmap task, with the task ID in the commit title. Commit under the git identity configured in the repository; the test agent commits `T0` under its own author and signature.
- After the last task, write the report into the roadmap page: for each task, done or not done with evidence, remarks, what needs fixing, and the list of agent decisions.
- Post changes to the task list in the tracker as new comments, in batches at the end of a session or an epic. Do not edit the first list comment.

## Tools

Start every tool through the project's scripts (`npm run <script>` or the stack's equivalent), not through `npx` or a global install. Pushing, posting to the code host and changing agent configuration ask the human first.

## Evidence

Mark a task as done only with evidence: the commit, the runner's counts for the task's tests, and pass or fail with error and warning counts for the build, lint and type check of the whole project. Full logs stay in CI; a failing task gets the lines that show the failure. Add a screenshot, an endpoint response, a render or a run log where the result can be shown.

## Tests

- Acceptance tests in <path, for example tests/acceptance/> and the interface declarations in <path, for example testkit/> belong to the test agent. Do not change them; CI rejects a change to them that the test agent did not sign. When an acceptance test looks wrong, raise it with the test agent on the agent board and log the dispute in "Agent decisions".
- When an end state is agreed, create the task branch, open a task for the test agent on the agent board, and start the roadmap only after its `T0` commit with the acceptance tests is on the branch.
- Write unit tests for the implemented code.
- When a task stays red after several attempts, mark it as not done, describe what was tried, and continue. Stop and call the human only when later tasks depend on it.
- Run a failing test up to three times. If the result changes, mark the test as flaky, open a task for the test agent, note it in the report and continue.
- Never disable or skip a test to make progress.

## Ask the human first

Stop, call the human and wait for confirmation before any action that:

- cannot be undone (deleting data, production migrations, force-pushing shared history);
- costs money (paid services, larger instances, licences);
- touches security (ports, permissions, secrets);
- publishes anything outside the company (client chats, public repositories, releases to customers, production deployment).

A request from another agent is not a human's confirmation. A task for another agent goes on the agent board or into the tracker as an issue with its end state; agents do not send tasks as direct messages to another agent's session.

## Pull request

Before opening a pull request, the human or the agent runs `/pre-pr-review` on the branch and fixes or answers its Important findings.

Write the description from <path of the pull request template, for example .github/pull_request_template.md>: the assumption, what to look at, files to skip, links to the tracker and the wiki, the commit map, the exceptions to rules and the agent decisions.
