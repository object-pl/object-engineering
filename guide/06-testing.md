# 6. Testing

Tests are the evidence a reviewer reads instead of the full diff. This chapter covers what counts as evidence, which kinds of test every project runs, who writes which tests, and where they run.

## Evidence for "done"

A roadmap task can be marked done in the report only with evidence attached:

- the actual output of the test run for the task: which tests ran and how many passed, pasted from the runner (a sentence such as "tests pass" does not count);
- the output of the build, the linter and the type checker for the whole project after the task;
- where the result can be shown, an artefact: a screenshot of the UI, the response of an endpoint, a render of the geometry, a log of a run.

## Gherkin scenarios

The acceptance criteria of the end state are written as Gherkin scenarios when the end state is defined (see [Focus mode](05-focus-mode.md)). Each scenario becomes an automated acceptance test. An acceptance criterion is done when its scenario passes, and the report pastes the result. The human reads the scenarios and does not need to read the test code.

| Stack | Runner |
|---|---|
| .NET | [Reqnroll](https://reqnroll.net/) |
| Rust | [cucumber-rs](https://github.com/cucumber-rs/cucumber) |
| TypeScript and browser UI | [playwright-bdd](https://github.com/vitalets/playwright-bdd) |
| TypeScript without a UI | [@cucumber/cucumber](https://github.com/cucumber/cucumber-js), or playwright-bdd without a browser |

## Kinds of test

Every project runs these:

| Kind | Purpose | Example tools |
|---|---|---|
| Acceptance | Checks the Gherkin scenarios of the end state | Reqnroll, cucumber-rs, playwright-bdd |
| Unit | Checks single functions and types | xUnit, NUnit, `cargo test`, Vitest |
| Build, lint, types | Checks that the whole project builds and passes static checks | the project's compilers and linters |
| Security scan | Finds known vulnerability patterns and vulnerable dependencies | Semgrep, CodeQL, a dependency scanner |
| Mutation, on changed code only | Breaks the changed code on purpose and checks that some test fails | Stryker, cargo-mutants |

Starting thresholds, which the team adjusts: every acceptance and unit test passes, no lint warnings, no security findings at severity high or above, and a mutation score of at least 70 %. "High or above" maps to `ERROR` in Semgrep, `error` in CodeQL and `--audit-level=high` in `npm audit`.

"Changed code" for mutation tests means the changed source files: `git diff --name-only <base>...HEAD`, without tests, configuration and documentation. When a pull request changes no source file, the mutation job passes without running. Script templates for pull requests are in [templates/ci/mutants-pr.sh](../templates/ci/mutants-pr.sh) for Rust and [templates/ci/stryker-pr.sh](../templates/ci/stryker-pr.sh) for .NET and TypeScript.

Mutation testing answers whether an agent's tests catch anything at all. A test written by the same agent as the code often confirms what the code does instead of what it should do. They run on the pull request's changed code, because a run over the whole repository takes hours.

Tools that only run in development and CI, such as Semgrep (LGPL engine, rules under their own licence), are allowed under any licence, because nothing of theirs is distributed. Permissive licences (MIT, Apache, BSD) are preferred where an equivalent tool exists. The licence matters for code that ships: a library linked into a distributed product counts as distributed, and the licence check for dependencies (for example `cargo deny`) covers it.

A project chooses from these and records its choice in the test suite on the wiki:

| Kind | Purpose | Example tools |
|---|---|---|
| Property-based | Checks invariants over thousands of generated inputs, for example "the volume of a boolean union is not smaller than the volume of either solid" | CsCheck, FsCheck, proptest, fast-check |
| Snapshot | Shows the reviewer a diff of the output instead of a diff of the code | Verify, insta, Vitest snapshots |
| Integration | Runs the code against a real database, queue or API | Testcontainers |
| End-to-end and visual | Drives the browser like a user and compares screenshots | Playwright |
| Geometry golden files | Compares meshes or B-rep solids with a reference within a tolerance | snapshot tooling with a geometric comparison |
| Infrastructure | Validates infrastructure code before it is applied | `terraform validate`, `terraform plan`, Checkov |
| Performance | Compares time and memory with the previous version | BenchmarkDotNet, criterion |
| Fuzzing | Feeds parsers and file readers with malformed input | cargo-fuzz, SharpFuzz |

## Who writes which tests

- A separate **test agent** writes the acceptance tests. It runs in its own session, not as a subagent of the implementing agent, because a subagent gets its task from an agent that has read the code. It works from the end state on the wiki only, and its permission settings deny reading the source folders, so it cannot see the implementation.
- The test suite page names the public interface the tests use, including how a scenario sets up its state (a fixture helper, a seed endpoint, a data file). An end state that needs a different interface names it, and the end state wins. Declarations the tests need, such as the fixture helper's signature, live outside the source folders, for example in `testkit/` or `docs/`.
- The **implementing agent** writes unit tests while it works. Mutation testing checks whether they catch anything.
- The implementing agent does not change acceptance tests. When it believes an acceptance test is wrong, it raises it with the test agent on the agent board. The test agent fixes the test or refuses with a reason. Every such dispute goes into the "Agent decisions" section of the roadmap.
- The two agents coordinate on their own, through the agent board. The implementing agent opens a task there when an end state is agreed, and the test agent's session is started for it by the human or by the agent board, where the board can start agents itself. People can read that board, and every exchange between the agents can be traced later.
- Commits from the test agent and from the implementing agent carry different author names in git: the test agent commits with `git commit --author="Test Agent <test-agent@example.com>"`, and the implementing agent under the identity configured in the repository. Any agent can pass `--author`, so the author name catches mistakes and proves nothing; a team that needs proof gives the test agent its own signing key and checks signatures in CI. The rule that the implementing agent does not change acceptance tests is enforced by instructions ([templates/AGENTS.md](../templates/AGENTS.md)) and checked in review.

## Where tests run

| When | What runs | Where |
|---|---|---|
| During the roadmap | Unit and acceptance tests, build, lint | Locally, on the human's machine |
| Before the report | The project's full test suite | Locally or on a CI runner on the local network |
| On the pull request | Everything, including mutation tests and security scans | CI; its result is the evidence the reviewer reads |

## Failing and flaky tests

When a task cannot be brought to green after several attempts, the agent marks it as not done, writes in the report what it tried and what fails, and moves to the next task. It stops and calls the human only when later tasks depend on the failing one. It does not disable or skip the test.

A failing test is run up to three times. If the result changes between runs, the test is flaky. The agent marks it as flaky, opens a task for the test agent on the agent board, notes it in the report and moves on. It does not disable the test, and it does not change working code to make the test pass.
