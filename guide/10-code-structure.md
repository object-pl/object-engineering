# 10. Code structure

Four size budgets set the shape of the code. They are checked by a script in CI, like a test, and a pull request that breaks one fails. Layout within a line (indentation, braces, line length, import order) is left to the language's formatter.

## The budgets

| Budget | Limit | Checked for |
|---|---|---|
| File length | target 150 lines, at most 300 | every source file, without test code |
| Top-level types per file | one, and the file is named after it | languages with types and namespaces (C#, TypeScript classes and components) |
| Namespace depth | at most 4 segments, and the namespace follows the folder | languages with namespaces |
| Name collisions | no namespace segment carries the name of a type | languages with namespaces |

A reviewer reads a 300-line file in one pass. Without a budget an agent adds to the file it already has open, and after a few roadmaps one file holds a third of a feature. The line limit forces a split and the one-type rule decides where it goes. The namespace rules put each new file in a folder that matches its name. A 10,000-line pull request then arrives as a list of small files whose paths say what they contain.

A namespace that shares a name with a type, such as `Orders.Order` next to a class `Orders`, makes every reference ambiguous. The fix is a namespace named for the operations it holds.

Each project writes down how the budgets map to its languages on the `test-suite` page. Rust has modules instead of namespaces: one public type with its `impl` blocks per file is the usual equivalent. Test code is outside the budgets: test files and folders, and in Rust the `#[cfg(test)]` module at the end of a source file, whose lines the check does not count. Generated code, migrations and test data are outside the check as well.

## Existing code

A project that adopts the budgets late has files over the limits. The check records them once in a baseline file in the repository, with the size each one has today. [templates/ci/code-budgets.py](../templates/ci/code-budgets.py) does this for the file length budget; the other three budgets are left to the language's linters, which the script's header names for C# and TypeScript. From then on an entry may shrink or disappear and never grow, and a new file outside the budgets fails the check. When a file in the baseline gets smaller, the check fails until the baseline is lowered in the same pull request.

## Formatting

CI runs one formatter per language in check mode: `cargo fmt --check`, `dotnet format --verify-no-changes`, `prettier --check`. Its settings live in the repository (`rustfmt.toml`, `.editorconfig`, `.prettierrc`). Nobody reviews formatting by hand, and review agents do not report it.

## Agents

An implementing agent that reaches the line budget splits the file before it adds more, in a commit of its own. The reviewer then sees the move apart from the change. The agent decides how to split on its own and does not stop to ask. When a file cannot be split without harm, for example a generated parser or a table of constants, the agent excludes it from the check in the check's configuration. The exclusion is an exception to a rule and follows [Project rules](02-project-setup.md#project-rules): a reason in the roadmap and a check by the reviewer in the pull request.
