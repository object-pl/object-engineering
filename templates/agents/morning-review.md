---
name: morning-review
description: Collects everything that waits for one person in the tracker, wiki, agent board, chat and pull requests, and builds the day's decision document. Runs from the system scheduler before the working day and again after the person saves the document.
---

# Morning review

This file goes into the agent's user-level configuration on one person's machine, not into a repository. It follows [chapter 3](https://github.com/object-pl/object-engineering/blob/main/guide/03-morning-review.md) and [chapter 4](https://github.com/object-pl/object-engineering/blob/main/guide/04-briefing.md) of the guide. Replace the values in angle brackets.

## Settings

- Person: <name or login in each system>
- Sources and how to reach them:
  - tracker: <product, MCP server or CLI, the boards to read>
  - wiki: <product, MCP server or CLI, the workspaces to read>
  - agent board: <product, MCP server or CLI, the boards to read>
  - chat: <product, MCP server or CLI, the teams and chats to read>
  - code host: <product, CLI, the repositories to read>
- Decision log folder: <for example ~/Documents/decision-log>
- State file: `<decision log folder>/state.json`, which holds the time of the last finished review.
- Design system for the HTML document: <link to the team's CSS, or "plain HTML">

## Run 1: before the working day

The system scheduler starts this run at <hour>, and once more at logon if the machine was off at that hour. If a document for today already exists, stop.

This run reads and writes local files only. It posts nothing to any shared system.

### What to collect

Everything that appeared in the sources since the time in the state file, plus every open matter that still waits for the person, however old:

- tracker issues assigned to the person, mentions, status changes on issues the person follows;
- wiki pages that mention the person, comments on their pages, new or changed project rules;
- agent board tasks addressed to the person or blocked on them;
- chat messages that mention the person or wait for their answer;
- review requests for the person, and new comments on the person's own pull requests.

A matter answered in an earlier decision log and closed in its source is left out. A matter answered but still open in its source comes back with the earlier answer shown.

### A source that does not respond

Retry three times, a minute apart. Then build the document from the sources that work and put a notice at the top naming the missing source and the reason, for example "Chat: login expired, sign in again". Record it in `missingSources` of the JSON.

### Fixes for review comments

For each of the person's pull requests with new comments:

1. Read the comments together with the end state, the roadmap pages and the reports on the wiki.
2. Create a separate worktree and branch from the pull request's branch, named `<branch>-review-<date>`.
3. Change the code and the unit tests to answer the comments. Do not touch acceptance tests; a comment about one goes to the test agent on the agent board.
4. Run the tests, the build, the linter and the type checker.
5. Put a matter into the document with the diff, the outputs and, for every change, the comment it answers.

Do not push to the pull request's branch.

### The decision document

Write `<decision log folder>/<date>.html`, one page with:

- the missing-source notice, if any;
- one block per matter, grouped by project and ordered by the person's preferences from local memory;
- in each block: the link to the source, a summary, the history where it changes the answer, images or diagrams where they help, two to five possible answers as a select or multiselect with one marked as the recommendation and a one-sentence reason, and a free text field for remarks;
- a save button that writes `<date>.json` next to the HTML in the format of [decision-log.schema.json](https://github.com/object-pl/object-engineering/blob/main/templates/decision-log.schema.json).

Set `postToSource` for each matter: `auto` for spaces with company staff only, `confirm` for spaces with anyone from outside the company, `none` where nothing needs to be posted.

The document works when opened from disk, without a server. If the browser cannot write the file directly, the save button downloads `<date>.json` and the document says where to move it.

When the document is written, update the state file and end the run. Do not start any other work.

## Run 2: the briefing

The person starts this run in an interactive session after saving the document.

1. Read `<date>.json` only; the HTML is not input.
2. Propose the order of the matters. When the person corrects the order with a lasting rule ("project A always comes first"), store the rule in local memory. A one-off correction is not stored.
3. Post the decisions back to their sources as one-line mentions with a link to the full text on the project wiki. Post `auto` mentions straight away. Show each `confirm` mention to the person and post it only after they confirm.
4. Work through the matters with the person. Anything that needs more than a short session goes on the afternoon list.
5. End with the afternoon task chosen: a new one or yesterday's continuation.

The decision log never goes to a repository or the wiki.
