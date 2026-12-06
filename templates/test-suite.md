# Test suite: <project>

The team decided this at the start of the project ([guide, chapter 6](https://github.com/object-pl/object-engineering/blob/main/guide/06-testing.md)). Agents read it before running or writing tests. A change follows the same approval as a project rule.

## Mandatory kinds

| Kind | Tool | Command | Threshold | Runs |
|---|---|---|---|---|
| Acceptance | <runner> | `<command>` | every scenario passes | locally per task, CI on the pull request |
| Unit | <tool> | `<command>` | every test passes | locally per task, CI on the pull request |
| Build, lint, types | <tools> | `<command>` | no errors, no lint warnings | locally per task, CI on the pull request |
| Security scan | <tools> | `<command>` | no findings at severity high or above | CI on the pull request |
| Mutation, changed files | <tool> | `<command>` | mutation score of at least 70 % | CI on the pull request |

The thresholds above are starting values; the team adjusts them.

Code structure ([guide, chapter 10](https://github.com/object-pl/object-engineering/blob/main/guide/10-code-structure.md)): <the size budgets per language, the check command, the baseline file if any, and the formatter per language with its check command>.

Tool licences: <by default, tools that run only in development and CI may use any licence (permissive licences are preferred where an equivalent tool exists), while licence checks apply to distributed code; or state the project's stricter rule>.

## Chosen optional kinds

| Kind | Tool | Command | Threshold | Runs |
|---|---|---|---|---|

## Not chosen

| Kind | Reason |
|---|---|

## Acceptance test setup

- Folder: `<tests/acceptance/>`
- Public interface the tests use, including how a scenario sets up its state: <for example the HTTP API in docs/api.md, started with fixture data through `startServer({ data })`>
- Git author of the test agent: `<Test Agent <test-agent@example.com>>`
