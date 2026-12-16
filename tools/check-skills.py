"""Checks the skills in templates/skills before a change is merged.

Usage: python tools/check-skills.py [path to a clone of the source repository]

- Every SKILL.md has frontmatter whose name equals its folder and whose name and
  description are one plain line each.
- Every relative link in a skill folder resolves inside this repository. Links to
  files the skill needs at run time (scripts/, references/) stay inside its folder.
- The role files in object-pre-pr-review/references/ equal templates/agents/.
- Every skill has a row in templates/skills/README.md, and for a skill with a
  provenance line the row's version and commit equal the provenance line's.
- Every skill with a provenance line names its source paths and a commit. Given a
  clone of the source repository, the check lists commits made to those paths after
  the recorded commit: those are changes still to be ported.

Exit code 0 when everything holds, 1 otherwise.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "templates" / "skills"
AGENTS = ROOT / "templates" / "agents"
COPIED_ROLES = SKILLS / "object-pre-pr-review" / "references"
LINK = re.compile(r"\]\(([^)\s]+)\)")
PROVENANCE = re.compile(r"^Source: ([^`\n]+?), (`.*?), commit ([0-9a-f]{7,40})\. Version (\d+)\.", re.M)
INDEX_ROW = re.compile(r"^\| \[([\w-]+)\]\([\w-]+/SKILL\.md\) \|.*\| (\d+), [^|]*?([0-9a-f]{7,40}) \|$", re.M)
FIELD = re.compile(r"^([a-z-]+):(.*)$")

problems = []


def frontmatter(skill_md):
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        problems.append(f"{skill_md}: no frontmatter")
        return {}
    fields = {}
    for line in lines[1 : lines.index("---", 1)]:
        match = FIELD.match(line)
        if not match:
            problems.append(f"{skill_md}: frontmatter line is not 'key: value': {line!r}")
            continue
        key, value = match.group(1), match.group(2).strip()
        if value.startswith(("!", "|", ">")) or "$(" in value or "`" in value:
            problems.append(f"{skill_md}: frontmatter field {key} is not plain text")
        fields[key] = value
    return fields


def check_skill(folder):
    skill_md = folder / "SKILL.md"
    if not skill_md.is_file():
        problems.append(f"{folder}: no SKILL.md")
        return
    fields = frontmatter(skill_md)
    if fields.get("name") != folder.name:
        problems.append(f"{skill_md}: name {fields.get('name')!r} differs from folder {folder.name!r}")
    if not fields.get("description"):
        problems.append(f"{skill_md}: description missing")
    for md in folder.rglob("*.md"):
        for target in LINK.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^(https?:|mailto:|#)", target):
                continue
            resolved = (md.parent / target.split("#")[0]).resolve()
            if not resolved.exists():
                problems.append(f"{md}: link does not resolve: {target}")
            elif ROOT not in resolved.parents:
                problems.append(f"{md}: link leaves the repository: {target}")
            elif re.match(r"^(\./)?(scripts|references)/", target) and folder.resolve() not in resolved.parents:
                problems.append(f"{md}: run-time file outside the skill folder: {target}")


def check_copies():
    for copy in sorted(COPIED_ROLES.glob("*.md")):
        original = AGENTS / copy.name
        if not original.is_file():
            problems.append(f"{copy}: no original in templates/agents/")
        elif copy.read_bytes().replace(b"\r\n", b"\n") != original.read_bytes().replace(b"\r\n", b"\n"):
            problems.append(f"{copy}: differs from {original}; copy the original over it")


def check_source(source):
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        match = PROVENANCE.search(skill_md.read_text(encoding="utf-8"))
        if not match:
            continue
        _, paths, commit, _ = match.groups()
        paths = re.findall(r"`([^`]+)`", paths)
        result = subprocess.run(
            ["git", "-C", str(source), "log", "--oneline", f"{commit}..HEAD", "--", *paths],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            problems.append(f"{skill_md}: cannot read {paths} at {commit} in {source}: {result.stderr.strip()}")
        elif result.stdout.strip():
            problems.append(f"{skill_md}: source changed after {commit}, port these commits:\n{result.stdout.rstrip()}")


for folder in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
    check_skill(folder)
    if folder.name.startswith("object-") and (folder / "SKILL.md").is_file() and not PROVENANCE.search((folder / "SKILL.md").read_text(encoding="utf-8")):
        problems.append(f"{folder / 'SKILL.md'}: no provenance line")
check_copies()


def check_index():
    rows = {name: (version, commit) for name, version, commit in INDEX_ROW.findall((SKILLS / "README.md").read_text(encoding="utf-8"))}
    listed = re.findall(r"^\| \[([\w-]+)\]\(", (SKILLS / "README.md").read_text(encoding="utf-8"), re.M)
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        name = skill_md.parent.name
        if name not in listed:
            problems.append(f"{skill_md}: no row in templates/skills/README.md")
        match = PROVENANCE.search(skill_md.read_text(encoding="utf-8"))
        if match and rows.get(name) != (match.group(4), match.group(3)):
            problems.append(f"{skill_md}: version and commit {match.group(4)}, {match.group(3)} differ from the index row {rows.get(name)}")


check_index()
if len(sys.argv) > 1:
    check_source(Path(sys.argv[1]))

for problem in problems:
    print(problem)
print(f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
