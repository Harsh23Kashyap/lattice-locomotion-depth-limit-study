import type { Case, Side } from "./types";

const NS = "http://www.w3.org/2000/svg";
const W = 560;
const H = 340;
const M = { left: 44, right: 12, top: 16, bottom: 40 };

function el<K extends keyof SVGElementTagNameMap>(name: K, attrs: Record<string, string | number>, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent?.appendChild(node);
  return node;
}

export interface ChartState { selected: number; revealed: number | null }

// Cube-stack chart: each paired difference is a stack of unit cubes on a ground line, one cube per time step.
export function drawChart(host: HTMLElement, side: Side, state: ChartState, onPick: (seed: number) => void): void {
  const cases = side.cases;
  const maxAbs = Math.max(6, ...cases.map((c) => Math.abs(c.step_difference)));
  const span = maxAbs + (maxAbs % 2);
  const plotW = W - M.left - M.right;
  const plotH = H - M.top - M.bottom;
  const unit = plotH / (2 * span);
  const y = (v: number) => M.top + plotH / 2 - v * unit;
  const colW = plotW / cases.length;
  const cube = Math.min(colW - 10, unit - 3);

  const s = side.summary;
  const label = `Paired differences in time steps for ${cases.length} seeds at cube side ${side.side}: mean ${s.mean.toFixed(1)}, 95 percent interval ${s.lo.toFixed(2)} to ${s.hi.toFixed(2)}, wider than the precision floor of ${s.precision_floor}.`;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": label });

  for (let v = -span; v <= span; v += 2) {
    if (v !== 0) el("line", { class: "grid", x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, svg);
    el("text", { class: "axis", x: M.left - 8, y: y(v) + 4, "text-anchor": "end", "font-size": 11 }, svg).textContent = v > 0 ? `+${v}` : String(v);
  }
  el("rect", { class: "band", x: M.left, width: plotW, y: y(s.hi), height: y(s.lo) - y(s.hi) }, svg);
  for (const v of [s.mean + s.precision_floor, s.mean - s.precision_floor]) el("line", { class: "floor", x1: M.left, x2: W - M.right, y1: y(v), y2: y(v) }, svg);

  cases.forEach((c: Case, i: number) => {
    const cx = M.left + colW * i + colW / 2;
    const x = cx - cube / 2;
    const later = state.revealed !== null && i > state.revealed;
    const on = state.revealed !== null ? i === state.revealed : c.seed === state.selected;
    const cls = later ? "cube later" : on ? "cube on" : "cube";
    const d = c.step_difference;
    if (d === 0) el("rect", { class: on && !later ? "zero on" : "zero", x, y: y(0) - 3, width: cube, height: 6 }, svg);
    for (let k = 0; k < Math.abs(d); k++) {
      const top = d > 0 ? y(k + 1) + 1.5 : y(-k) + 1.5;
      el("rect", { class: cls, x, y: top, width: cube, height: unit - 3 }, svg);
    }
    el("text", { class: "axis", x: cx, y: H - 14, "text-anchor": "middle", "font-size": 10 }, svg).textContent = String(c.seed);
    const hit = el("rect", { class: "hit", x: cx - colW / 2, y: M.top, width: colW, height: plotH }, svg);
    hit.addEventListener("click", () => onPick(c.seed));
  });
  el("line", { class: "ground", x1: M.left, x2: W - M.right, y1: y(0), y2: y(0) }, svg);
  el("text", { class: "axis", x: M.left, y: H - 1, "font-size": 10 }, svg).textContent = "seed";
  host.replaceChildren(svg);
}

// Small vertical stack used beside one case: one neutral cube per step of difference (d is never 0 here).
export function caseStack(d: number): SVGSVGElement {
  const n = Math.abs(d);
  const size = 10;
  const svg = el("svg", { class: "case-stack", width: size + 2, height: n * (size + 2), viewBox: `0 0 ${size + 2} ${n * (size + 2)}`, "aria-hidden": "true" });
  for (let k = 0; k < n; k++) el("rect", { x: 1, y: k * (size + 2) + 1, width: size, height: size }, svg);
  return svg;
}
