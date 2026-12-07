import "./base.css";
import "./styles.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { drawChart, caseStack, type ChartState } from "./chart";
import type { Case, Run, Side } from "./types";

const PREFS_KEY = "scalable-locomotion-prefs";
const CLAIMS_FOR_SIDE: Record<number, string[]> = { 5: ["C2", "C5", "C6", "C7", "C13", "C14"], 7: ["C8", "C9", "C13", "C14"] };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let data: StudyData;
let sides: Side[] = [];
let current = { side: 5, seed: 100 };
let chartState: ChartState = { selected: 100, revealed: null };
let playback: Playback | undefined;

const fmt2 = (v: number) => v.toFixed(2);
const sideOf = (n: number) => sides.find((s) => s.side === n) ?? sides[0];

function renderClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c as { id: string; text: string; label?: string }]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const claim = byId.get(node.dataset.claim!);
    if (!claim) return;
    const tag = document.createElement("span");
    tag.className = "claim-tag";
    tag.textContent = `${claim.id}, ${claim.label ?? ""}`;
    node.replaceChildren(document.createTextNode(claim.text), tag);
  });
}

function diffSentence(c: Case): string {
  const d = c.step_difference;
  if (d === 0) return `Both arms took ${c.control.time_steps} time steps.`;
  return `The depth-limited control took ${Math.abs(d)} ${d > 0 ? "more" : "fewer"} time steps than the unbounded arm (${c.control.time_steps} against ${c.treatment.time_steps}).`;
}

function armRows(target: HTMLElement, r: Run): void {
  const rows: [string, string][] = [
    ["Time steps", String(r.time_steps)],
    ["Total actuations", String(r.total_actuations)],
    ["Parallel actuations per step", fmt2(r.avg_parallel_actuations)],
    ["Average surface modules", fmt2(r.avg_surface_modules)],
    ["Move candidates", String(r.candidates)],
    ["Refused for locks", String(r.refused_lock)],
    [r.arm === "control" ? "Refused by the depth-limited search" : "Refused, no connecting path at all", String(r.refused_depth)],
    ["Of those, safe by a global check", r.arm === "control" ? String(r.depth_refusals_globally_safe) : "not checked in this arm"],
    ["Modules in the goal at the end", `${r.in_goal_at_end} of ${r.modules}`],
    ["Connected at the end", r.connected_at_end ? "yes" : "no"],
  ];
  target.replaceChildren(...rows.map(([k, v]) => {
    const row = document.createElement("div");
    const dt = document.createElement("dt");
    dt.textContent = k;
    const dd = document.createElement("dd");
    dd.textContent = v;
    row.append(dt, dd);
    return row;
  }));
}

function renderSeeds(side: Side): void {
  const list = $("#seed-list");
  list.replaceChildren(...side.cases.map((c) => {
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.seed = String(c.seed);
    b.setAttribute("aria-pressed", String(c.seed === current.seed));
    b.textContent = `Seed ${c.seed}`;
    b.addEventListener("click", () => select(side.side, c.seed));
    return b;
  }));
}

function renderCase(): void {
  const side = sideOf(current.side);
  const c = side.cases.find((x) => x.seed === current.seed) ?? side.cases[0];
  current.seed = c.seed;
  $("#case-title").textContent = `Cube side ${side.side}, seed ${c.seed}`;
  const diff = $("#case-diff");
  const text = document.createElement("span");
  text.textContent = `${diffSentence(c)} The control refused ${c.control.depth_refusals_globally_safe} moves that a global check found safe.`;
  diff.replaceChildren(...(c.step_difference === 0 ? [text] : [caseStack(c.step_difference), text]));
  armRows($("#case-control"), c.control);
  armRows($("#case-treatment"), c.treatment);
  document.querySelectorAll<HTMLButtonElement>("#seed-list button").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === c.seed)));
  $("#export-status").textContent = "";
}

function renderChart(): void {
  const side5 = sideOf(5);
  chartState.selected = current.side === 5 ? current.seed : -1;
  drawChart($("#chart"), side5, chartState, (seed) => select(5, seed));
  $("#chart-rows").replaceChildren(...side5.cases.map((c) => {
    const tr = document.createElement("tr");
    for (const v of [c.seed, c.control.time_steps, c.treatment.time_steps, c.step_difference > 0 ? `+${c.step_difference}` : c.step_difference]) {
      const td = document.createElement("td");
      td.textContent = String(v);
      tr.appendChild(td);
    }
    return tr;
  }));
}

function select(sideN: number, seed: number, save = true): void {
  const sideChanged = sideN !== current.side;
  current = { side: sideN, seed };
  ($("#side-select") as HTMLSelectElement).value = String(sideN);
  if (sideChanged) renderSeeds(sideOf(sideN));
  renderCase();
  if (chartState.revealed === null) renderChart();
  if (save) writePrefs(PREFS_KEY, current);
}

function exportCase(): void {
  const side = sideOf(current.side);
  const c = side.cases.find((x) => x.seed === current.seed)!;
  const name = `scalable-locomotion-side${side.side}-seed${c.seed}.json`;
  downloadJson(name, { case: { side: side.side, seed: c.seed, step_difference: c.step_difference, control: c.control, treatment: c.treatment }, source: data.sources }, data, CLAIMS_FOR_SIDE[side.side]);
  $("#export-status").textContent = `Saved ${name}`;
}

function setupPlayback(): void {
  const side5 = sideOf(5);
  const state = $("#playstate");
  if (reducedMotion.matches) state.textContent = "off under reduced motion";
  playback = new Playback(side5.cases.length, 700, (i) => {
    chartState.revealed = i;
    select(5, side5.cases[i].seed, false);
    renderChart();
  }, (s) => {
    state.textContent = s;
    if (s === "done") { chartState.revealed = null; renderChart(); }
  });
  $("#play").addEventListener("click", () => {
    if (chartState.revealed === null) playback!.reset();
    playback!.play();
  });
  $("#pause").addEventListener("click", () => playback!.pause());
}

function heroExample(): void {
  const c = sideOf(5).cases[0];
  $("#hero-example").textContent = `Seed ${c.seed} at cube side 5. ${diffSentence(c)} The depth-limited control still refused ${c.control.depth_refusals_globally_safe} moves that a global check found safe.`;
}

function render(d: StudyData): void {
  data = d;
  sides = d.sides as Side[];
  renderClaims();
  heroExample();
  const prefs = readPrefs(PREFS_KEY, { side: 5, seed: 100 });
  const side = sides.find((s) => s.side === Number(prefs.side)) ?? sideOf(5);
  const seed = side.cases.some((c) => c.seed === Number(prefs.seed)) ? Number(prefs.seed) : side.cases[0].seed;
  current = { side: side.side, seed };
  ($("#side-select") as HTMLSelectElement).value = String(side.side);
  renderSeeds(side);
  renderCase();
  renderChart();
  if (!playback) {
    setupPlayback();
    $("#side-select").addEventListener("change", (e) => {
      const n = Number((e.target as HTMLSelectElement).value);
      select(n, sideOf(n).cases[0].seed);
    });
    $("#export").addEventListener("click", exportCase);
  }
}

async function start(): Promise<void> {
  status.classList.remove("done");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray((d as StudyData & { sides?: unknown }).sides)) throw new Error("unexpected data shape");
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Data loaded";
    status.classList.add("done");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
