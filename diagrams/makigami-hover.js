// Hover over a connection or its label: highlight the source, the connection and the target.
// Hover over a box: highlight the box, every connection to and from it, and the boxes at the other ends.
// Used inline by makigami.html and imported by the site.
export function attachMakigamiHover(svg) {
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
