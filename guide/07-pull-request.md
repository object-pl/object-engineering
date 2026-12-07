# 7. Pull request

The pull request is opened once, at the end of the roadmap cycle, when neither the author nor their agent has any remark left. Another team member reviews it. The author merges it after the reviewer approves.

## The reviewer guide

The author's agent writes a short guide for the reviewer in the pull request description. It contains:

- the assumption of the change: what was to be built and why;
- what to look at closely;
- which files can be skipped, for example generated code or snapshot files;
- links to the tracker issue and to the wiki pages with the end state and the roadmap with its reports;
- a commit map: the commits with their roadmap task IDs, for reading the pull request task by task;
- the exceptions to rules the agent took, each with the rule, the place and the reason (see [Project rules](02-project-setup.md#project-rules));
- the design decisions the agent took alone, with a link to the "Agent decisions" section of the roadmap.

A template is in [templates/pull-request.md](../templates/pull-request.md).

## When the review happens

The review request reaches the reviewer through their next [morning review](03-morning-review.md) at the latest. A reviewer with time earlier, for example while their own agent works through a roadmap, takes it as soon as possible.

## Review in two passes

1. The reviewer goes through the pull request alone, following the guide: the assumption, the places marked as important, the links.
2. Then the reviewer goes through the whole pull request with their agent, including the files the guide allowed to skip.

The reviewer's agent has never seen the author's roadmap from the inside and does not share the author agent's blind spots.

## Review agents

The reviewer's agent runs a set of narrow review agents, each in its own context:

- bugs,
- security,
- conformance with the end state on the wiki,
- architecture.

Every finding must name a file, a line and a concrete failure scenario: which input leads to which wrong result. A finding about a requirement of the end state that the code does not implement names the requirement instead of a line.

Duplicate findings are merged first. A **verifier** then checks each finding tagged Important before the reviewer sees it. The verifier is a separate agent instance with a fresh context. It gets the finding, the code, the target branch and the wiki pages the finding refers to, not the reasoning of the reviewer that produced the finding, and tries to confirm or refute the finding. Findings without a failure scenario and findings the verifier refutes are dropped. Nit and Pre-existing findings reach the reviewer unverified. The tags:

| Tag | Meaning |
|---|---|
| Important | A bug introduced by this pull request |
| Nit | A minor issue |
| Pre-existing | A bug that was in the code before this pull request |

The review agents and the verifier are custom: the team writes and maintains their instructions. Generic review commands that ship with coding agents can be one part of the set; they are not enough on their own.

## Comments

The reviewer discusses the verified findings and their own remarks with their agent. At the end of the conversation the agent posts all comments to the pull request in one batch and notifies the author. Comments do not arrive one by one during the review.

## The author's side

The method assumes a working day from 9:00 to 17:00.

1. The next morning, before the author arrives, the author's agent finds the comments during the [morning review](03-morning-review.md).
2. It weighs them against the end state, the roadmap and earlier conversations with the author.
3. It writes the proposed changes as a diff into the decision document, without building or running anything.
4. The author looks at the proposal during the briefing. An accepted small fix is applied, tested and pushed in the briefing session.
5. Larger changes become part of the next roadmap version in the afternoon and go through the normal cycle of [focus mode](05-focus-mode.md).

## Rounds and the end of review

The number of review rounds has no fixed limit. Each round is run by a person together with their agent, and agent-to-agent review loops do not occur. A round with larger fixes takes a day, because they go through the author's afternoon; small fixes go back the same morning. The reviewer ends the review: no remarks means approval.

A pull request that needs many rounds points to an end state that was not clear enough, and the end state is the place to fix it.

## Merge

The author merges after the reviewer's approval.
