# Skills

Each folder is one skill. A skill is installed by copying its whole folder into the agent's skill folder, for Claude Code `.claude/skills/<name>/` in the repository, and is started with `/<name>`. Every file a skill needs to run sits in its folder. Links that leave a skill folder (to another skill, to this index, to `templates/agents/`, to the guide) are relative to this repository: they work here and on GitHub, and in a copy installed elsewhere they name the file to open in https://github.com/object-pl/object-engineering.

| Skill | Use | Files besides SKILL.md | Version and source |
|---|---|---|---|
| [pre-pr-review](pre-pr-review/SKILL.md) | Review of the branch before a pull request with the installed reviewer agents, started by the developer only ([chapter 7](../../guide/07-pull-request.md)) | `pre-pr-checks.sh`, which goes to `tools/` | this repository |
| [object-pre-pr-review](object-pre-pr-review/SKILL.md) | The same review for a repository without the reviewer agents installed, or started by an agent inside an approved task; reviews an explicit range on its endpoints and falls back to a local review when delegation is not allowed | `references/`: the reviewer and verifier roles | 1, internal library 09605c2 |
| [object-ui-review](object-ui-review/SKILL.md) | Review of a web interface in Playwright at phone and desktop sizes, repeatability check, findings by cause, handover of changed views for a decision | `scripts/capture.mjs`, `scripts/compare.mjs`, `scripts/views.example.json` | 1, internal library 09605c2 |
| [object-visual-review](object-visual-review/SKILL.md) | Judgement of how readable a page or a view is, one cause at a time, on identical data | none | 1, internal library 09605c2 |
| [object-rsi-operator](object-rsi-operator/SKILL.md) | Running a queue of improvement tasks: oldest first, a resource gate before each start, independent acceptance, evidence in the tracker and the wiki | none | 1, internal library 97d0833 |
| [object-rsi-experiment](object-rsi-experiment/SKILL.md) | Designing and judging an experiment on the way of working: hypothesis, baseline, measures, rejection condition | `references/protocol.md` | 1, internal library 09605c2 |

`pre-pr-review` and `object-pre-pr-review` can be installed side by side. They share the finding format and `tools/pre-pr-checks.sh`.

## Where the skills come from and how the copies stay in step

The skills whose names start with `object-` were written in the team's internal skill library and copied here at the version and commit given in each skill's "Provenance" section. The commit is an opaque identifier in that library. The internal copies name internal tools; the copies here name the same tools by role (the task tracker, the team wiki, the agent board, a resource guard, a model router) and carry their own scripts instead of internal ones. The two copies are therefore not byte-equal, and the procedure keeps them in step:

1. A change to a rule is made here first, in a pull request, and then taken over into the internal copy.
2. A change made internally is ported here in a pull request that also moves the commit in the "Provenance" section and raises the version.
3. The author of every pull request that touches `templates/skills/` or `templates/agents/` runs `python tools/check-skills.py` by hand; no CI job runs it yet. It checks the frontmatter, that every relative link resolves in this repository and that the scripts and references a skill runs with sit in its own folder, that `object-pre-pr-review/references/` equals `templates/agents/`, and that every skill has a row in the table above whose version and commit match its "Provenance" section. A change to a reviewer role is made in `templates/agents/` and copied over. Given a clone of the source repository, `python tools/check-skills.py <clone>` also lists the commits made there to each source file of a skill after its recorded commit; a non-empty list means a port is due.
