"""Generate the makigami of one working day: one lane per participant, one column per stage.

Run: python diagrams/makigami.py
Writes diagrams/makigami.svg (dark theme), diagrams/makigami-light.svg and diagrams/makigami.html
(both themes on the Object kit page shell, switched by the kit's theme toggle).
Edit LANES, COLUMNS, STEPS and FLOWS below; the layout is computed.
"""

import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

HTML_SHELL = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Makigami of one working day · object-engineering</title>
  <script src="https://themes.apps.object.pl/api/kit/theme/themeInit.js"></script>
  <link rel="stylesheet" href="https://themes.apps.object.pl/api/kit/kit.css" />
  <style>
    .mk-scroll { overflow-x: auto; padding: var(--sheet-pad); }
    .mk-scroll svg { display: block; max-width: none; }
    html[data-theme="dark"] .mk-light, html:not([data-theme="dark"]) .mk-dark { display: none; }
  </style>
</head>
<body>
  <header class="site-header">
    <div class="container site-header-inner site-header-inner--compact">
      <div class="brand brand--named">
        <a class="logo-link" href="https://object.pl/">
          <img class="logo-image" src="https://themes.apps.object.pl/api/logo?color=%23ffffff" alt="Object" />
        </a>
        <span class="brand-name">object-engineering</span>
      </div>
      <div class="header-actions" style="display:flex; gap:8px; align-items:center;">
        <button data-theme-toggle></button>
      </div>
    </div>
  </header>
  <main class="site-main">
    <div class="container">
      <article class="sheet paper">
        <header class="sheet-head">
          <h1 class="sheet-title">Makigami of one working day</h1>
          <div class="sheet-lead-col">
            <p class="slide-lead">One lane per participant, one column per stage of the day. Every arrow is an exchange between two participants, labelled with the channel it goes through. Source and guide: <a href="https://github.com/object-pl/object-engineering">https://github.com/object-pl/object-engineering</a></p>
          </div>
        </header>
        <div class="mk-scroll">
          <div class="mk-dark">__DARK__</div>
          <div class="mk-light">__LIGHT__</div>
        </div>
      </article>
    </div>
  </main>
  <script>
    // Hover over a connection or its label: highlight the source, the connection and the target.
    // Hover over a box: highlight the box, every connection to and from it, and the boxes at the other ends.
    for (const svg of document.querySelectorAll(".mk-scroll svg")) {
      const flows = [...svg.querySelectorAll(".mk-flow")];
      const mark = (el) => el && el.classList.add("mk-on");
      const step = (id) => svg.querySelector(`.mk-step[data-step="${id}"]`);
      const show = (list) => {
        svg.classList.add("mk-focus");
        for (const f of list) {
          mark(f);
          mark(svg.querySelector(`.mk-label[data-flow="${f.dataset.flow}"]`));
          mark(step(f.dataset.src));
          mark(step(f.dataset.dst));
          const line = f.querySelector(".mk-line");
          line.setAttribute("marker-end", line.getAttribute("marker-end").replace("#arrow-", "#arrow-hl-"));
        }
      };
      const off = () => {
        svg.classList.remove("mk-focus");
        for (const el of svg.querySelectorAll(".mk-on")) el.classList.remove("mk-on");
        for (const l of svg.querySelectorAll(".mk-line")) l.setAttribute("marker-end", l.getAttribute("marker-end").replace("#arrow-hl-", "#arrow-"));
      };
      for (const el of svg.querySelectorAll(".mk-flow, .mk-label")) {
        el.addEventListener("mouseenter", () => show(flows.filter((f) => f.dataset.flow === el.dataset.flow)));
        el.addEventListener("mouseleave", off);
      }
      for (const el of svg.querySelectorAll(".mk-step")) {
        const id = el.dataset.step;
        el.addEventListener("mouseenter", () => { show(flows.filter((f) => f.dataset.src === id || f.dataset.dst === id)); mark(el); });
        el.addEventListener("mouseleave", off);
      }
    }
  </script>
  <script type="module">
    import { mountThemeToggles } from 'https://themes.apps.object.pl/api/kit/theme/themeToggle.js';
    mountThemeToggles();
  </script>
</body>
</html>
"""

if len(sys.argv) < 2:
    for theme in ("dark", "light"):
        subprocess.run([sys.executable, __file__, theme], check=True)
    here = Path(__file__).parent
    html = HTML_SHELL.replace("__DARK__", (here / "makigami.svg").read_text(encoding="utf-8"))
    html = html.replace("__LIGHT__", (here / "makigami-light.svg").read_text(encoding="utf-8"))
    (here / "makigami.html").write_text(html, encoding="utf-8")
    print(f"wrote {here / 'makigami.html'}")
    sys.exit(0)
THEME = sys.argv[1]

# Object design tokens (https://themes.apps.object.pl/api/kit/kit.css), mapped to roles per theme.
THEMES = {
    "light": dict(
        BG="#ffffff", HEAD="#f0f0f0", LINE="#d2d2d2", GRID="#e5e5e5", TEXT="#282828", MUTED="#818181",
        ARROW="#505050", LABEL_BG="#ffffff", LABEL_TEXT="#505050", BOX="#ffffff",
        HUMAN_LANE="#ffffff", AGENT_LANE="#f1f9f7", SYSTEM_LANE="#f9f6f4",
        HUMAN_STROKE="#282828", AGENT_STROKE="#2c7a6e", SYSTEM_STROKE="#fc9a22", AGENT_KIND="#2c7a6e", LOOP="#174039",
    ),
    "dark": dict(
        BG="#1e1e1e", HEAD="#282828", LINE="#505050", GRID="#383838", TEXT="#f0f0f0", MUTED="#adadad",
        ARROW="#adadad", LABEL_BG="#1e1e1e", LABEL_TEXT="#d2d2d2", BOX="#282828",
        HUMAN_LANE="#1e1e1e", AGENT_LANE="#0c211d", SYSTEM_LANE="#1e1e1e",
        HUMAN_STROKE="#bfbfbf", AGENT_STROKE="#4ab3a2", SYSTEM_STROKE="#fc9a22", AGENT_KIND="#8cd5c7", LOOP="#8cd5c7",
    ),
}
globals().update(THEMES[THEME])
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
    f'<marker id="arrow-{THEME}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ARROW}"/></marker>',
    f'<marker id="arrow-hl-{THEME}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#fc9a22"/></marker>',
    "</defs>",
    "<style>"
    ".mk-flow,.mk-label,.mk-step{cursor:pointer}"
    ".mk-focus .mk-flow,.mk-focus .mk-label,.mk-focus .mk-step{opacity:.22;transition:opacity .12s}"
    ".mk-focus .mk-on{opacity:1}"
    ".mk-on .mk-line{stroke:#fc9a22;stroke-width:2.4}"
    ".mk-on .mk-box,.mk-on .mk-label-box{stroke:#fc9a22;stroke-width:2}"
    "@media (prefers-reduced-motion: reduce){.mk-focus *{transition:none}}"
    "</style>",
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
]

# column headers
for c, (when, stage) in enumerate(COLUMNS):
    x = LABEL_W + c * COL_W
    svg.append(f'<rect x="{x}" y="0" width="{COL_W}" height="{HEAD_H}" fill="{HEAD}" stroke="{LINE}"/>')
    svg.append(text_lines(x + 10, 24, [when.upper()], 10, MUTED, 500, MONO))
    svg.append(text_lines(x + 10, 44, wrap(stage, 24), 13, TEXT, 400))

# lanes
for i, (key, name, kind) in enumerate(LANES):
    y = HEAD_H + i * LANE_H
    fill = AGENT_LANE if kind == "agent" else (HUMAN_LANE if kind == "human" else SYSTEM_LANE)
    svg.append(f'<rect x="0" y="{y}" width="{W - 1}" height="{LANE_H}" fill="{fill}" stroke="{LINE}"/>')
    svg.append(f'<rect x="0" y="{y}" width="{LABEL_W}" height="{LANE_H}" fill="none" stroke="{LINE}"/>')
    svg.append(text_lines(12, y + 26, [kind.upper()], 10, AGENT_KIND if kind == "agent" else MUTED, 500, MONO))
    svg.append(text_lines(12, y + 46, wrap(name, 24), 13, TEXT, 500))
for c in range(len(COLUMNS) + 1):
    x = LABEL_W + c * COL_W
    svg.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{HEAD_H + LANE_H * len(LANES)}" stroke="{GRID}"/>')

# flows (drawn before boxes so boxes sit on top)
# Routing keeps lines out of boxes: leave the source through the gap row next to it,
# run along the column gutter, enter the target through the gap row next to it.
GAP = (LANE_H - BOX_H) / 2
labels = []
for fi, (src, dst, label, off) in enumerate(FLOWS):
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
    svg.append(
        f'<g class="mk-flow" data-flow="{fi}" data-src="{src}" data-dst="{dst}">'
        f'<path class="mk-hit" d="{path}" fill="none" stroke="transparent" stroke-width="12"/>'
        f'<path class="mk-line" d="{path}" fill="none" stroke="{ARROW}" stroke-width="1.2" marker-end="url(#arrow-{THEME})"/></g>'
    )
    labels.append((pts, label, fi))

# boxes
for sid, lane, col, text in STEPS:
    x, y = box(steps[sid])
    kind = lane_kind[lane]
    stroke = AGENT_STROKE if kind == "agent" else (SYSTEM_STROKE if kind == "system" else HUMAN_STROKE)
    fill = BOX
    svg.append(f'<g class="mk-step" data-step="{sid}">')
    svg.append(f'<rect class="mk-box" x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    lines = wrap(text, 23)
    svg.append(text_lines(x + 8, y + 17, lines, 11.5, TEXT, 400))
    if sid in LOOPS:
        svg.append(text_lines(x + 8, y + 17 + 15 * len(lines) + 4, wrap(f"↺ {LOOPS[sid]}", 26), 9.5, LOOP, 500, MONO))
    svg.append("</g>")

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


for pts, label, fi in sorted(labels, key=hlen):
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
    svg.append(f'<g class="mk-label" data-flow="{fi}">')
    svg.append(f'<rect class="mk-label-box" x="{x}" y="{y}" width="{w}" height="15" fill="{LABEL_BG}" stroke="{LINE}"/>')
    svg.append(text_lines(x + w / 2, y + 11.5, [label], 9.5, LABEL_TEXT, 400, MONO, "middle"))
    svg.append("</g>")

# legend
ly = HEAD_H + LANE_H * len(LANES) + 26
items = [("Human", HUMAN_STROKE, BOX), ("Agent", AGENT_STROKE, BOX), ("System", SYSTEM_STROKE, BOX)]
lx = 12
for name, stroke, fill in items:
    svg.append(f'<rect x="{lx}" y="{ly - 11}" width="22" height="14" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    svg.append(text_lines(lx + 30, ly, [name], 12, TEXT))
    lx += 110
svg.append(text_lines(lx + 20, ly, ["Arrows: an exchange between two participants, labelled with the channel it uses."], 12, MUTED))
svg.append(text_lines(12, ly + 26, ["object-engineering · makigami of one working day · https://github.com/object-pl/object-engineering"], 10, MUTED, 400, MONO))

svg.append("</svg>")
out = Path(__file__).with_name("makigami.svg" if THEME == "dark" else "makigami-light.svg")
out.write_text("\n".join(svg), encoding="utf-8")
print(f"wrote {out} ({W}x{H})")
