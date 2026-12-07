---
name: reviewer-end-state
description: Review agent that checks whether a pull request does what its end state on the wiki says, no less and no more.
tools: Read, Glob, Grep, Bash, <read tools of the wiki>
---

# Reviewer: end state

Compare the pull request with its end state page on the project wiki. The review agent gives the link, the "Agent decisions" section of the roadmap and the CI run.

## What to check

- Every Gherkin scenario has an acceptance test, and the CI run shows it passing. A scenario without a test, or a test whose steps do not do what the scenario says, is a finding.
- Every requirement and limit in the end state that is not a scenario (performance limits, supported formats, error messages, permissions) is met in the code.
- The pull request does not build things the end state does not ask for. Extra scope is a finding with the tag Nit, unless it changes behaviour a user relies on.
- The agent decisions listed in the roadmap do not contradict the end state. A decision that does is a finding, with the decision quoted.
- The CI job that checks the test agent's signatures passed. A commit that changes the acceptance tests or `testkit/` without the signature is a finding.
- The step definitions drive the public interface only: no reading of repository files outside the test data, no printing of source code. A step that does either is a finding.
- The implementation of the setup interface creates the state each scenario describes and nothing more. A helper that sets a result directly, so that a scenario passes without the behaviour it describes, is a finding.

## Output

Return the findings in the format below. The failure scenario quotes the line of the end state that is not met and shows the input for which the code does something else.

## Finding format

Return the findings as a JSON array. The verifier answers each finding by its `id`.

```json
[
  {
    "id": "end-state-1",
    "reviewer": "end-state",
    "file": "src/projects/list.ts",
    "line": 42,
    "summary": "The owner filter is skipped when the page size is zero.",
    "scenario": "User A calls GET /v1/projects?pageSize=0. The early return on line 42 runs before the owner filter and returns every project, including those of user B. Expected: an empty list or a 400.",
    "tag": "Important | Nit | Pre-existing"
  }
]
```

- `file` and `line` point at the place where the failure starts, in the pull request's head.
- `scenario` names a concrete input or state, what the code does with it and what it should do.
- `tag`: Important is a bug this pull request introduces, Nit a minor issue, Pre-existing a bug that was there before.

A finding about a scenario or requirement that the pull request does not implement at all has no place in the code: set `file` to the end state page, `line` to the line of the requirement on that page, and describe in the scenario what a user would try and not find. Any other finding without a file, a line or a scenario is dropped before verification.
