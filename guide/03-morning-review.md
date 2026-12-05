# 3. Morning review

Before the human sits down, their agent goes through every place where the team and other agents leave work: tracker issues, wiki pages, the agent board, chat threads. It compiles one decision document that replaces opening each system in turn.

## Start

- The review runs headless with read-only permissions: it reads the sources and writes local files, and posts nothing. Posting happens in the briefing.
- A system scheduler (cron, Windows Task Scheduler) starts the review at a fixed hour. Each person sets their own hour.
- If the computer is off at that hour, the review starts after the next login.

## Scope

The review takes everything that appeared since the previous review, plus every open matter that still waits for this person: assigned issues, mentions, review requests. The agent stores the time of the previous review. After a weekend or a holiday nothing is skipped, and an issue that has waited for a week stays in the document until it is answered.

## A source that does not respond

The agent retries a few times. If the source still fails, the agent builds the document from the sources that work and states at the top which source is missing and why, for example "Teams: login expired, sign in again".

## The decision document

The document is an HTML page built with the team's design system. For every matter it contains:

- a link to the source (issue, wiki page, chat thread),
- the context needed to decide: a summary, the history of the matter where it matters, and images or diagrams where they help,
- several possible answers as a select or multiselect, with one marked as the agent's recommendation and a one-sentence reason,
- a text field for the human's clarifications and remarks.

The document is built from a fixed skeleton ([templates/decision-document.html](../templates/decision-document.html)), and the agent fills in only its data block. The human fills the document in and saves it. The answers are written to a JSON file next to the HTML (where the browser cannot write the file directly, it downloads it and the human moves it), with the matter's ID, the link to the source, the chosen option and the remark. The agent reads its input from the JSON only. The pair of files, for example `2026-12-07.html` and `2026-12-07.json`, stays in a local folder in the user's documents and is the person's decision log. It never goes to a repository or the wiki.

At this point the agent does not start any work.

## Fixes for review comments

When someone has commented on one of the person's pull requests, the agent prepares the fixes during the morning review:

- It reads the comments together with the end state, the roadmap and earlier conversations with its human.
- It creates a separate worktree or branch and changes the code there.
- It runs the tests and the build.
- In the decision document it shows the diff, the test and build results, and which comment each change answers.

The agent does not push to the pull request's branch. The human looks at the proposal during the briefing and applies the changes in the afternoon, as part of the next roadmap version (see [Focus mode](05-focus-mode.md)).

## Decisions back to the team

During the briefing, the agent writes each decision that changes a project as a decision record in the project wiki's `decisions/` folder ([templates/decision-record.md](../templates/decision-record.md)). It then writes each decision back to its source as a one-line mention with a link to the record. A plain reply needs no record and goes back as the reply itself.

- In spaces where only company staff take part, the agent posts the mentions straight away.
- In spaces with people from outside the company, for example a chat with a client, the agent shows the text and waits for the human to confirm. This is one of the [limits of autonomy](08-autonomy-limits.md).
