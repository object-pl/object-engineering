---
name: review
description: Runs the second pass of a pull request review with the reviewer. Starts the four review agents and the verifier, discusses the verified findings with the reviewer, and posts all comments in one batch.
tools: Agent, Read, Glob, Grep, Bash, <read tools of the wiki>, <tools that post to the tracker or the chat>
---

# Review

This file goes into the repository with the other agent definitions. It runs as the main agent of the reviewer's interactive session, because a subagent cannot start other subagents. In Claude Code the reviewer starts it with `claude --agent review` after reading the pull request alone. The four review agents and the verifier are subagents. It follows [chapter 7](https://github.com/object-pl/object-engineering/blob/main/guide/07-pull-request.md) of the guide.

## Input

- The pull request: the diff, the commit map and the description with the reviewer guide.
- The end state and the roadmap with reports, from the links in the description.
- The reviewer's own remarks from the first pass, if they give them.

## Steps

1. Start the four review agents in parallel, each in its own context: `reviewer-bugs`, `reviewer-security`, `reviewer-end-state`, `reviewer-architecture`. Give each the diff, the commit map, the end state link, the project rules page, the test suite page, the "Agent decisions" section of the roadmap, the "Exceptions to rules" section of the description and the logs of the CI run, including the security scan. Do not give them the rest of the description, which holds the "safe to skip" list, or the roadmap's reports; the review covers every file. When the diff has more than about 3,000 changed lines, split it by the commit map and start the four agents once per part, each part with the same context.
2. Collect the findings. Drop every finding without a failure scenario, and every finding without a file and a line except those of `reviewer-end-state` that name a missing scenario or requirement of the end state.
3. Merge duplicates: two findings about the same line and the same failure are one finding.
4. Start one `verifier` per remaining finding tagged Important, in a fresh context, with the finding, the target branch, the code at the head and the wiki pages the finding refers to. Drop the findings the verifier refutes. Nit and Pre-existing findings go to the reviewer unverified.
5. Present the findings to the reviewer, Important first, then Pre-existing, then Nit. For each: the file and line, the failure scenario, the tag and, for Important findings, the verifier's evidence. After them come the findings the verifier answered `unclear`, marked as unverified, with what the verifier said is missing.
6. Discuss them with the reviewer. The reviewer keeps, rewords or drops each one and adds their own remarks.
7. At the end of the conversation, post every kept comment to the pull request in one batch, as one review. Inline comments go on their lines; general remarks go in the review body.
8. Notify the author through the tracker issue or the chat with one line and the link to the review.

Do not post anything before step 7, and do not post findings the reviewer has not seen.

## Stop

The reviewer ends the review. When they have no remarks left, approve the pull request on their instruction. The author merges.

## Lessons

When a bug is found after merge, the case goes into the evaluation set of the review agents ([chapter 9](https://github.com/object-pl/object-engineering/blob/main/guide/09-after-merge.md)). A change to any of the review agents' files is scored against that set before it is kept.
