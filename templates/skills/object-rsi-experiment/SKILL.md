---
name: object-rsi-experiment
description: Designs and evaluates an experiment that changes how the team works with agents, when the change needs a measure, a comparison with the current method or a retrospective. Writes the hypothesis, baseline and rejection condition before the trial.
---

# Improvement experiment

Follow the protocol in [references/protocol.md](references/protocol.md). Before the trial, choose a repeatable example and write down the baseline, the forecast, the unit, the horizon and the condition under which the change is rejected. Keep the observation apart from the decision.

Compare the same cases under both methods. Measure the person's working time, the cost of fixes, the errors found and the errors missed. Record the number of cases that were not assessed. A missing measurement stays missing and is never replaced with zero. Test at least one counterexample from outside the author's own data.

In the task tracker record the evidence and the next step; on the team wiki record the sources, the limits, a negative result if there is one, and the decision whether to continue. Only a practice that was confirmed and has a regression test goes into the skill library. Proposals that come out of a retrospective wait for a joint review with the owner.

## Provenance

Source: object-rsi, `.agents/skills/object-rsi-experiment/SKILL.md` and `BADANIA.md` (the research protocol), commit 09605c2. Version 1. The protocol in `references/` keeps the method and drops the internal trial data and tools. The procedure against drift is in [the skills index](https://github.com/object-pl/object-engineering/blob/main/templates/skills/README.md).
