---
name: object-ui-review
description: Reviews a web interface in a real browser with Playwright, on phone and desktop sizes, to accept a view, find a regression or spare the owner from clicking through the application by hand. Produces screenshots, a manifest with checksums and a list of findings grouped by cause.
argument-hint: "[views file | task]"
---

# UI review

The review starts from the user's task and the path the user takes through the interface, not from a list of components. Read the project rules, the test suite page and the design system the project uses, if the wiki has them. Compare the version of the UI kit installed in the repository with the one the design system describes, and with the tests of the components actually used. Settle first what is being looked at: a commit, uncommitted changes of another session, or the deployed version. Write it into the report.

## Setting up the run

Use the project's own Playwright setup when it has one: a test build, an in-memory or seeded test database, a fake account and stubs for external services. Screens are filled with synthetic data only.

When the project has no capture of its own, use [scripts/capture.mjs](scripts/capture.mjs). It opens every view of a views file at each viewport and colour scheme, saves the screenshots, and writes `manifest.json` with the SHA-256 of each image and the page and viewport widths. A view that answers with an HTTP error or redirects elsewhere (an expired login, for example) is recorded as failed, not captured. [scripts/views.example.json](scripts/views.example.json) shows the format. It needs `playwright` or `@playwright/test` installed in the project and a running application. Run it from the project folder; with the skill installed in `.claude/skills/object-ui-review/`:

```bash
node .claude/skills/object-ui-review/scripts/capture.mjs views.json .ui-review/before
node .claude/skills/object-ui-review/scripts/capture.mjs views.json .ui-review/after
node .claude/skills/object-ui-review/scripts/compare.mjs .ui-review/before/manifest.json .ui-review/after/manifest.json
```

[scripts/compare.mjs](scripts/compare.mjs) lists the views that are new, changed, unchanged and missing between two manifests. With `--repeat` it exits with 1 when anything changed, which is the repeatability check below.

1. Capture the state before the change and keep it.
2. Capture twice on identical code and compare with `--repeat`. A view that changes by itself has a source of noise (a clock, random data, an animation, a font that loads late). Find the source before reading any other difference. The capture disables CSS animations and asks for reduced motion; write that into the report, and check motion separately when it is part of the task. Do not mask a difference in the data to make two images equal.
3. Capture after the change and compare with the state before it.

## The hard moments

Each project has its own; these are the kinds that break most often.

- Screens before and after login, on a narrow screen. The whole sign-in action and the save action stay visible. Measure the width of the page and of the container (`overflowX` in the manifest) and look at the screenshot as well.
- A switch between modes of one form, for example a timer and manual entry. Check the focus order, the hints, the fields and the submit button in both modes. Invalid input stays unsaved, the error message disappears once its cause is gone, and a corrected submit creates exactly one record. Run such a scenario after the screenshots, so that it does not change the data the screenshots show.
- Drag and drop: after the drop the dragged item is still readable. A test of resizing is a different test from a touch gesture on a touch screen; report which one ran.
- Wide content such as a calendar may scroll sideways on purpose. Report it when the whole page scrolls, or when the user loses access to a date or an action. Check every theme the application offers.
- Accessible names: judge a control by its role and name as Playwright reports them (`getByRole`). An SVG title, a separate label or `aria-labelledby` can give a name to an element without text.

## Findings

Group repeated symptoms by their cause. Each finding names the screen, the steps, the viewport, the theme, the effect, a link to the image and the test that will confirm the fix. Keep three kinds apart: an automated signal (a check or a measurement), an observation from an image, and a decision of the owner. A repeatable bug becomes a test on synthetic data. After a change to a shared UI kit, run the same scenario in every application that consumes it.

When the review tool exports comments placed on images, read every comment and the general note. Each comment has its own position, usually in percent of the image, and its own text. A decision such as "accepted" applies to the whole view, and comments may still apply to an accepted view.

## Handing over for a decision

When a change needs a person's judgement, publish an interactive report where the team reviews work (the review area of the task tracker or of the agent board), attach it to the task, check that it opens and that the images load, and give the direct link. The report shows phone and desktop views on synthetic data. A description, screenshots, a local HTML file or a task status of "in review" do not replace the publication. When publication is blocked, keep the report, write the reason into the task and publish once the block is gone. Never enter a decision on the owner's behalf; test decisions go into a separate browser context.

- Send only views that are new, changed or carry comments. Views already judged with identical content keep their decision.
- Before sending, look at the before and after images, and open the packed report without network access to see that it is complete.
- After publishing, compare the published files with the manifest of the batch that was sent (SHA-256), check the preview, and write both results into the task. When the published copy cannot be reached from where the review runs, say so instead of reporting success.

### Later rounds

- Compare with the last list handed over. Report the number of views still waiting and links to the new ones. No new items does not mean the waiting ones are accepted.
- Before publishing again on the same task, read every comment of the earlier rounds and the views still outstanding, also when the new batch is empty. Hand over comments addressed to the implementing agent for fixing. Publish only the difference (`compare.mjs` lists it); after a read error do not republish the full set in its place.
- After a change to a shared component, check that the published views cover every variant in the test plan. Explain the differences before sending significant changes to the owner.
- When a read was incomplete, list the tasks or views that are missing.

On the task, check the assignee, the version, the evidence and the remaining blockers. On the wiki, check that the decision has its reason and a link to the task. Report the links you confirmed, or that you had no access. A passing test run is not an approval of the design by a person.

## Provenance

Source: object-rsi, `.agents/skills/object-ui-review/SKILL.md`, commit 09605c2. Version 1. The source drives the review through internal scripts and boards; this copy keeps the review rules and replaces those scripts with `scripts/`. The procedure against drift is in [the skills index](https://github.com/object-pl/object-engineering/blob/main/templates/skills/README.md).
