"""Generate diagrams/makigami.svg: one lane per participant, one column per stage of the day.

Run: python diagrams/makigami.py
Edit LANES, COLUMNS, STEPS and FLOWS below; the layout is computed.
"""

from pathlib import Path
from xml.sax.saxutils import escape

# Object design tokens (https://themes.apps.object.pl/api/kit/kit.css)
TEAL_50, TEAL_100, TEAL_700, TEAL_900 = "#f1f9f7", "#daf1ec", "#2c7a6e", "#174039"
ORANGE_500, ORANGE_50 = "#fc9a22", "#f9f6f4"
N50, N100, N200, N400, N600, N800, N950 = "#f0f0f0", "#e5e5e5", "#d2d2d2", "#adadad", "#818181", "#505050", "#282828"
FONT = "'IBM Plex Sans', 'Segoe UI', Arial, sans-serif"
MONO = "'IBM Plex Mono', Consolas, monospace"

LANES = [
    ("external", "External people", "human"),
    ("team", "Team members and their agents", "human"),
    ("author", "Author", "human"),
    ("aagent", "Author's agent", "agent"),
    ("test", "Test agent", "agent"),
    ("ci", "CI", "system"),
    ("reviewer", "Reviewer", "human"),
    ("ragent", "Reviewer's agent", "agent"),
    ("reviewers", "Review agents: bugs, security, end state, architecture", "agent"),
    ("verifier", "Verifier", "agent"),
]

COLUMNS = [
    ("Before 9:00", "Morning review"),
    ("Morning", "Briefing"),
    ("Afternoon", "End state"),
    ("Afternoon", "Roadmap and implementation"),
    ("Afternoon", "Report and pull request"),
    ("Reviewer", "Review alone"),
    ("Reviewer", "Review with agents"),
    ("Reviewer", "Comments"),
    ("Next morning", "Fixes for comments"),
    ("After approval", "Merge"),
]

# (id, lane, column, text)
STEPS = [
    ("t_leave", "team", 0, "Leave issues, questions and review requests"),
    ("a_collect", "aagent", 0, "Collect open matters, build the decision document, prepare review fixes on a branch"),
    ("h_answer", "author", 1, "Answer the decision document, settle the order, clear small matters"),
    ("a_post", "aagent", 1, "Save answers as JSON, post mentions, store priority rules"),
    ("t_read", "team", 1, "Read one-line mentions with links"),
    ("x_read", "external", 1, "Read mentions the author confirmed"),
    ("h_end", "author", 2, "Define the end state and Gherkin scenarios"),
    ("a_end", "aagent", 2, "Brainstorm options, write the end state to the wiki"),
    ("h_watch", "author", 3, "Keep the session on screen, step in, confirm limited actions"),
    ("a_impl", "aagent", 3, "Write the roadmap, implement task by task, log decisions"),
    ("s_accept", "test", 3, "Automate the scenarios without seeing the code"),
    ("h_report", "author", 4, "Read the report, agree the next version or open the PR"),
    ("a_report", "aagent", 4, "Write the report with evidence and the reviewer guide"),
    ("c_run", "ci", 5, "Run the full suite, mutation tests and security scans"),
    ("r_alone", "reviewer", 5, "Review alone, following the guide"),
    ("ra_run", "ragent", 6, "Run the review agents on the whole PR"),
    ("rv_find", "reviewers", 6, "Report findings with file, line and failure scenario"),
    ("v_check", "verifier", 6, "Confirm or refute each finding, tag the rest"),
    ("r_discuss", "reviewer", 7, "Discuss verified findings, approve or comment"),
    ("ra_post", "ragent", 7, "Post all comments in one batch, notify the author"),
    ("a_fix", "aagent", 8, "Weigh comments, prepare fixes on a branch, run tests"),
    ("h_fix", "author", 8, "Look at the proposal; fixes go into the next roadmap"),
    ("h_merge", "author", 9, "Merge"),
]

# (from, to, label, side offset in px for parallel arrows)
FLOWS = [
    ("t_leave", "a_collect", "tracker, wiki, agent board, chat", 0),
    ("a_collect", "h_answer", "decision document (HTML)", 0),
    ("h_answer", "a_post", "answers", -30),
    ("a_post", "t_read", "tracker, chat", 0),
    ("a_post", "x_read", "chat, after confirmation", 0),
    ("h_end", "a_end", "conversation", 0),
    ("a_end", "s_accept", "end state on the wiki", 0),
    ("a_impl", "h_watch", "voice call", 0),
    ("a_impl", "s_accept", "disputes on the agent board", 30),
    ("a_report", "h_report", "report in the roadmap", 0),
    ("a_report", "r_alone", "PR with reviewer guide", 0),
    ("c_run", "r_alone", "CI results", 0),
    ("r_alone", "ra_run", "review together", 0),
    ("ra_run", "rv_find", "diff and end state", 0),
    ("rv_find", "v_check", "findings", 0),
    ("v_check", "r_discuss", "tagged findings", 0),
    ("r_discuss", "ra_post", "comments", 0),
    ("ra_post", "a_fix", "PR comments", 0),
    ("a_fix", "h_fix", "decision document", 0),
    ("r_discuss", "h_merge", "approval", 0),
]

LOOPS = {
    "h_report": "next version: back to implementation",
    "h_fix": "next roadmap version: back to implementation",
}

LABEL_W, COL_W, LANE_H, HEAD_H, PAD = 190, 176, 132, 64, 10
BOX_W, BOX_H = COL_W - 2 * PAD - 4, 92
W = LABEL_W + COL_W * len(COLUMNS) + 1
H = HEAD_H + LANE_H * len(LANES) + 70

lane_index = {k: i for i, (k, _, _) in enumerate(LANES)}
lane_kind = {k: kind for k, _, kind in LANES}


def box(step):
    _, lane, col, _ = step
    x = LABEL_W + col * COL_W + (COL_W - BOX_W) / 2
    y = HEAD_H + lane_index[lane] * LANE_H + (LANE_H - BOX_H) / 2
    return x, y


def wrap(text, width_chars):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + (1 if cur else 0) > width_chars:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}" if cur else w
    if cur:
        lines.append(cur)
    return lines


def text_lines(x, y, lines, size, fill, weight=400, family=FONT, anchor="start", lh=1.3):
    out = [f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">']
    for i, line in enumerate(lines):
        out.append(f'<tspan x="{x}" dy="{0 if i == 0 else size * lh}">{escape(line)}</tspan>')
    out.append("</text>")
    return "".join(out)


steps = {s[0]: s for s in STEPS}
svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    "<defs>",
    f'<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{N800}"/></marker>',
    "</defs>",
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
]

# column headers
for c, (when, stage) in enumerate(COLUMNS):
    x = LABEL_W + c * COL_W
    svg.append(f'<rect x="{x}" y="0" width="{COL_W}" height="{HEAD_H}" fill="{N50}" stroke="{N200}"/>')
    svg.append(text_lines(x + 10, 24, [when.upper()], 10, N600, 500, MONO))
    svg.append(text_lines(x + 10, 44, wrap(stage, 24), 13, N950, 400))

# lanes
for i, (key, name, kind) in enumerate(LANES):
    y = HEAD_H + i * LANE_H
    fill = TEAL_50 if kind == "agent" else ("#ffffff" if kind == "human" else ORANGE_50)
    svg.append(f'<rect x="0" y="{y}" width="{W - 1}" height="{LANE_H}" fill="{fill}" stroke="{N200}"/>')
    svg.append(f'<rect x="0" y="{y}" width="{LABEL_W}" height="{LANE_H}" fill="none" stroke="{N200}"/>')
    svg.append(text_lines(12, y + 26, [kind.upper()], 10, TEAL_700 if kind == "agent" else N600, 500, MONO))
    svg.append(text_lines(12, y + 46, wrap(name, 24), 13, N950, 500))
for c in range(len(COLUMNS) + 1):
    x = LABEL_W + c * COL_W
    svg.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{HEAD_H + LANE_H * len(LANES)}" stroke="{N100}"/>')

# flows (drawn before boxes so boxes sit on top)
# Routing keeps lines out of boxes: leave the source through the gap row next to it,
# run along the column gutter, enter the target through the gap row next to it.
GAP = (LANE_H - BOX_H) / 2
labels = []
for src, dst, label, off in FLOWS:
    s_, d_ = steps[src], steps[dst]
    sx, sy = box(s_)
    tx, ty = box(d_)
    scx, tcx = sx + BOX_W / 2 + off, tx + BOX_W / 2 + off
    si, ti = lane_index[s_[1]], lane_index[d_[1]]
    if si == ti:
        right = tx > sx
        y = sy + BOX_H / 2
        x1, x2 = (sx + BOX_W, tx) if right else (sx, tx + BOX_W)
        pts = [(x1, y), (x2, y)]
        lx, ly = (x1 + x2) / 2, y
    else:
        down = ti > si
        y_out = sy + BOX_H if down else sy
        y_in = ty if down else ty + BOX_H
        g1 = y_out + GAP if down else y_out - GAP
        g2 = y_in - GAP if down else y_in + GAP
        if abs(ti - si) == 1:
            pts = [(scx, y_out), (scx, g1), (tcx, g1), (tcx, y_in)]
            lx, ly = (scx + tcx) / 2, g1
        else:
            col_x = LABEL_W + d_[2] * COL_W
            gx = (col_x + 4 if tx >= sx and d_[2] != s_[2] else col_x + COL_W - 4) + off / 6
            pts = [(scx, y_out), (scx, g1), (gx, g1), (gx, g2), (tcx, g2), (tcx, y_in)]
            lx, ly = (scx + gx) / 2, g1
            if abs(gx - scx) < 120:
                lx = scx + (80 if gx >= scx else -80)
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    svg.append(f'<path d="{path}" fill="none" stroke="{N800}" stroke-width="1.2" marker-end="url(#arrow)"/>')
    labels.append((pts, label))

# boxes
for sid, lane, col, text in STEPS:
    x, y = box(steps[sid])
    kind = lane_kind[lane]
    stroke = TEAL_700 if kind == "agent" else (ORANGE_500 if kind == "system" else N950)
    fill = "#ffffff"
    svg.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    lines = wrap(text, 23)
    svg.append(text_lines(x + 8, y + 17, lines, 11.5, N950, 400))
    if sid in LOOPS:
        svg.append(text_lines(x + 8, y + 17 + 15 * len(lines) + 4, wrap(f"↺ {LOOPS[sid]}", 26), 9.5, TEAL_900, 500, MONO))

# flow labels on top: try positions along each horizontal segment, skip spots that hit a box or a placed label
box_rects = [(*box(st), BOX_W, BOX_H) for st in STEPS]
placed = []


def hits(r, rects, margin=2):
    x, y, w, h = r
    return any(x < bx + bw + margin and bx < x + w + margin and y < by + bh + margin and by < y + h + margin for bx, by, bw, bh in rects)


def hlen(item):
    pts = item[0]
    hs = [abs(pts[i + 1][0] - pts[i][0]) for i in range(len(pts) - 1) if abs(pts[i][1] - pts[i + 1][1]) < 0.5]
    return (len(hs), sum(hs))


for pts, label in sorted(labels, key=hlen):
    w = len(label) * 5.7 + 10
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1) if abs(pts[i][1] - pts[i + 1][1]) < 0.5]
    cands = []
    for (x1, y1), (x2, _) in reversed(segs):
        lo, hi = min(x1, x2), max(x1, x2)
        for f in (0.5, 0.3, 0.7, 0.15, 0.85, 0.0, 1.0):
            cands.append((lo + (hi - lo) * f, y1))
        for k in (1, 2, 3):
            for sign in (1, -1):
                dx = sign * (k * (w / 2 + 6))
                cands.append((hi + dx if dx > 0 else lo + dx, y1))
    if not cands:
        (x1, y1), (x2, y2) = pts[0], pts[1]
        cands = [((x1 + x2) / 2, (y1 + y2) / 2)]
    choice = None
    for cx, cy in cands:
        r = (cx - w / 2, cy - 8, w, 15)
        if r[0] >= LABEL_W + 2 and r[0] + w <= W - 2 and not hits(r, box_rects) and not hits(r, placed):
            choice = r
            break
    if choice is None:
        cx, cy = cands[0]
        choice = (cx - w / 2, cy - 8, w, 15)
    placed.append(choice)
    x, y, _, _ = choice
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="15" fill="#ffffff" stroke="{N200}"/>')
    svg.append(text_lines(x + w / 2, y + 11.5, [label], 9.5, N800, 400, MONO, "middle"))

# legend
ly = HEAD_H + LANE_H * len(LANES) + 26
items = [("Human", N950, "#ffffff"), ("Agent", TEAL_700, TEAL_50), ("System", ORANGE_500, ORANGE_50)]
lx = 12
for name, stroke, fill in items:
    svg.append(f'<rect x="{lx}" y="{ly - 11}" width="22" height="14" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    svg.append(text_lines(lx + 30, ly, [name], 12, N950))
    lx += 110
svg.append(text_lines(lx + 20, ly, ["Arrows: an exchange between two participants, labelled with the channel it uses."], 12, N800))
svg.append(text_lines(12, ly + 26, ["object-engineering · makigami of one working day · https://github.com/object-pl/object-engineering"], 10, N600, 400, MONO))

svg.append("</svg>")
out = Path(__file__).with_name("makigami.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {out} ({W}x{H})")
