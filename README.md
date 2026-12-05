# object-engineering

A working method for teams whose agents write pull requests of 10,000 lines and more. The guide describes one working day for a developer and for the agents around them: a morning review of everything the team left overnight, a briefing, an afternoon of focused work on a project task, and a pull request reviewed by another person and their agents.

Nobody reads a 10,000-line diff end to end. In this method the human defines the end state, reads the evidence the agents produce, and decides. Agents write the code, the tests and the reports, and check each other's work before a person sees it.

The method comes from daily practice at [Object](https://object.pl). It borrows several mechanisms from two articles by Anthropic and is not affiliated with Anthropic:

- [How Anthropic secures its AI-native software development lifecycle](https://claude.com/resources/articles/how-anthropic-secures-its-ai-native-software-development-lifecycle)
- [Solving code review at Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)

Parts of the method are still being tried out. Chapters state what is decided; open points are marked as open.

## Contents

1. [Premise](guide/01-premise.md)
2. [Project setup](guide/02-project-setup.md)
3. [Morning review](guide/03-morning-review.md)
4. [Briefing](guide/04-briefing.md)
5. [Focus mode](guide/05-focus-mode.md)
6. [Testing](guide/06-testing.md)
7. [Pull request](guide/07-pull-request.md)
8. [Limits of autonomy](guide/08-autonomy-limits.md)
9. [After merge](guide/09-after-merge.md)

Templates for the pages and files the method uses are in [templates/](templates/).

## Tools

The method needs five kinds of tool. Any product of the right kind works. The right-hand column shows the setup at Object, as one example.

| Role in the method | Example |
|---|---|
| Task tracker with one board per project | Jira |
| Team wiki with one workspace per project | Dexio |
| Task board where agents take and hand over work | Multica |
| Team chat | Microsoft Teams |
| Coding agents | Claude Code, OpenAI Codex |

The wiki holds the full text of every plan, roadmap, report and decision. The tracker and the chat hold only short entries with links to the wiki.

## Adopting the method

The guide is written for people and for agents. A team adopting it copies [templates/AGENTS.md](templates/AGENTS.md) into each repository, adjusts the tool names, and records its project rules and test suite on the project's wiki page.

## License

MIT, see [LICENSE](LICENSE).
