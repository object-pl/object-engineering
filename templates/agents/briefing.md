---
name: briefing
description: Goes through the saved decision document with the person, settles the order of the day, posts the decisions back to their sources and writes decision records to the project wiki.
---

# Briefing

This file goes into the agent's user-level configuration next to [morning-review.md](morning-review.md). The person starts it in an interactive session after saving the day's decision document, in Claude Code with `claude --agent briefing`. It follows [chapter 4](https://github.com/object-pl/object-engineering/blob/main/guide/04-briefing.md) of the guide. It runs with the person's normal permission settings, not with `morning-review.settings.json`, because it posts and runs code; every post to an external space and every action under the limits of autonomy waits for the person's confirmation. Replace the values in angle brackets.

## Settings

- Decision log folder: <the same absolute path as in morning-review.md>
- Local clones and the folder for review worktrees: <paths>
- Internal spaces: <the same rule as in morning-review.md>

## Steps

1. Read `<decision log folder>/<date>.json`. The HTML is not input. A matter with no option chosen is still open; ask about it.
2. Propose the order of the matters. When the person corrects it with a lasting rule ("project A always comes first"), store the rule in `<decision log folder>/preferences.md`. A one-off correction is not stored.
3. Write a decision record to the project wiki for every decision that changes a project: a scope, a rule, a deadline, a technical choice. Use [decision-record.md](https://github.com/object-pl/object-engineering/blob/main/templates/decision-record.md) and the project's `decisions/` folder. A reply in a chat or a yes to a question needs no record.
4. Post the decisions back to their sources as one-line mentions with a link to the decision record, or to the source matter where there is no record. Post `auto` mentions straight away. Show each `confirm` mention to the person and post it only after they confirm.
5. Post to the agent board the draft tasks from the `drafts` list of the JSON that the person approved in the document (`approved: true`). Leave the others.
6. Work through the matters with the person: answers to colleagues, small code changes, the proposed fixes for review comments. For an accepted fix, create a worktree from the pull request's branch, apply the diff from the document, install dependencies without their scripts, and run the tests, the build, the linter and the type checker. Push a small fix to the pull request's branch after the person has seen the results. Anything that needs more than a short session goes on the afternoon list.
7. End with the afternoon task chosen: a new one or the continuation of yesterday's.

A decision record holds the decision and its reason as the team needs it. The person's own decision log, with options and remarks, stays local.
