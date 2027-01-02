import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Arm { graphs: number; breaks: number; out_hash: string }
interface Form { source: string; off: Arm; on: Arm }
interface Program { id: number; predicate: string; branches: [string, string]; forms: { inline: Form; param: Form } }
type FormName = "inline" | "param";

const PREFS_KEY = "study-106-bench";
const SAVED_ID = 0;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const slot = (name: string) => document.querySelector<HTMLElement>(`[data-slot="${name}"]`)!;
const SVG = "http://www.w3.org/2000/svg";

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  return e;
}

// Break rail: captured graphs as solid segments, each break as a notched cut between them.
function rail(arm: Arm, label: string): HTMLElement {
  const wrap = el("div", undefined, "rail");
  const w = 320, h = 28, gap = 14;
  const seg = (w - gap * arm.breaks) / Math.max(arm.graphs, 1);
  const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": `${label}: ${arm.graphs} captured ${arm.graphs === 1 ? "graph" : "graphs"}, ${arm.breaks} graph ${arm.breaks === 1 ? "break" : "breaks"}`, class: "rail-svg" });
  for (let i = 0; i < arm.graphs; i++) {
    const x = i * (seg + gap);
    s.appendChild(svg("rect", { x: x.toFixed(1), y: 6, width: seg.toFixed(1), height: 16, rx: 3, class: "seg" }));
    if (i < arm.breaks) {
      const cx = x + seg + gap / 2;
      s.appendChild(svg("path", { d: `M${cx - 4} 2 L${cx} 8 L${cx + 4} 2 M${cx} 8 L${cx} 26`, class: "cut" }));
    }
  }
  const cap = el("p", undefined, "rail-cap");
  cap.append(el("span", label, "rail-label"), el("span", `${arm.graphs} ${arm.graphs === 1 ? "graph" : "graphs"}, ${arm.breaks} ${arm.breaks === 1 ? "break" : "breaks"}`, "rail-count"));
  wrap.append(cap, s);
  return wrap;
}
function rails(form: Form, name: FormName): HTMLElement[] {
  const f = name === "inline" ? "inline" : "parameter";
  return [rail(form.off, `GraphMend off, ${f} form`), rail(form.on, `GraphMend on, ${f} form`)];
}
const fixed = (f: Form) => f.off.breaks > 0 && f.on.breaks === 0;
const verdict = (p: Program) => {
  const inl = fixed(p.forms.inline), par = p.forms.param.on.breaks >= 1;
  if (!inl) return "control not fixed: the inline form kept its break, so this pair says nothing about parameters";
  return par ? "fits the hypothesis: inline fixed, parameter form kept its breaks" : "against the hypothesis: both forms fixed";
};

function fillClaims(data: StudyData): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => {
    const c = byId.get(n.dataset.claim!);
    n.textContent = c ? c.text : "";
    n.title = c ? `Claim ${c.id}` : "";
  });
  const ev = slot("evidence");
  ev.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("span", c.id, "mono"), document.createTextNode(` ${c.text} `), el("span", `(${(c as { label?: string }).label ?? ""})`, "muted"));
    return li;
  }));
}

function render(data: StudyData): void {
  const programs = data.programs as Program[];
  fillClaims(data);
  const prefs = readPrefs(PREFS_KEY, { selected: SAVED_ID, form: "inline" as FormName, compare: 1 });
  const valid = (n: unknown, d: number) => (typeof n === "number" && programs.some((p) => p.id === n) ? n : d);
  let selected = valid(prefs.selected, SAVED_ID);
  let form: FormName = prefs.form === "param" ? "param" : "inline";
  let compare = valid(prefs.compare, 1);

  // The saved example on the first screen is program 0, the first pair that fits the hypothesis.
  const saved = programs.find((p) => p.id === SAVED_ID)!;
  slot("saved-id").textContent = String(saved.id);
  slot("saved-pred").textContent = saved.predicate;
  const savedRails = slot("saved-rails");
  savedRails.replaceChildren(el("p", "Inline condition", "rail-group"), ...rails(saved.forms.inline, "inline"), el("p", "Condition as parameter", "rail-group"), ...rails(saved.forms.param, "param"));
  slot("saved-source").replaceChildren(...(["inline", "param"] as FormName[]).map((f) => {
    const pre = el("pre", undefined, "listing");
    pre.tabIndex = 0; pre.setAttribute("role", "region"); pre.setAttribute("aria-label", `${f === "inline" ? "Inline" : "Parameter"} form source`);
    pre.appendChild(el("code", saved.forms[f].source));
    return pre;
  }));

  // Bench list
  const list = slot("list");
  list.replaceChildren();
  const buttons = programs.map((p) => {
    const li = el("li");
    const b = el("button", undefined, "program");
    b.type = "button";
    b.dataset.program = String(p.id);
    b.append(el("span", `Program ${p.id}`, "program-id"), el("code", p.predicate), el("span", fixed(p.forms.inline) ? "inline fixed" : "inline not fixed", "muted"));
    b.addEventListener("click", () => { selected = p.id; update(); });
    li.appendChild(b);
    list.appendChild(li);
    return b;
  });
  const sel = document.querySelector<HTMLSelectElement>("#compare")!;
  sel.replaceChildren(...programs.map((p) => { const o = el("option", `Program ${p.id}: ${p.predicate}, ${p.branches.join(" / ")}`); o.value = String(p.id); return o; }));
  sel.addEventListener("change", () => { compare = Number(sel.value); update(); });
  document.querySelectorAll<HTMLButtonElement>("[data-form]").forEach((b) => b.addEventListener("click", () => { form = b.dataset.form as FormName; update(); }));

  function update(): void {
    const p = programs.find((x) => x.id === selected)!;
    const f = p.forms[form];
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.program) === selected)));
    document.querySelectorAll<HTMLButtonElement>("[data-form]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.form === form)));
    slot("sheet-title").textContent = `Program ${p.id}: ${form === "inline" ? "inline condition" : "condition as parameter"}`;
    slot("sheet-rails").replaceChildren(...rails(f, form));
    slot("sheet-source").textContent = f.source;
    const facts = slot("sheet-facts");
    facts.replaceChildren();
    const fact = (k: string, v: string, mono = false) => { facts.append(el("dt", k), el("dd", v, mono ? "mono" : undefined)); };
    fact("Condition", p.predicate, true);
    fact("Branches", p.branches.join("  /  "), true);
    fact("Breaks, off then on", `${f.off.breaks} then ${f.on.breaks}`);
    fact("Output hash, off", f.off.out_hash, true);
    fact("Output hash, on", f.on.out_hash, true);
    fact("Output unchanged", f.off.out_hash === f.on.out_hash ? "yes" : "no");
    fact("This pair", verdict(p));
    sel.value = String(compare);
    const q = programs.find((x) => x.id === compare)!;
    const out = slot("compare-out");
    out.replaceChildren();
    const t = el("table", undefined, "compare-table");
    const head = el("tr");
    head.append(el("th", "Breaks with GraphMend on"), el("th", `Program ${p.id}`), el("th", `Program ${q.id}`));
    head.querySelectorAll("th").forEach((th) => th.setAttribute("scope", "col"));
    const row = (label: string, a: string, b: string) => { const tr = el("tr"); const th = el("th", label); th.setAttribute("scope", "row"); tr.append(th, el("td", a), el("td", b)); return tr; };
    t.append(el("caption", `Program ${p.id} against program ${q.id}`), head,
      row("Inline form", `${p.forms.inline.off.breaks} then ${p.forms.inline.on.breaks}`, `${q.forms.inline.off.breaks} then ${q.forms.inline.on.breaks}`),
      row("Parameter form", `${p.forms.param.off.breaks} then ${p.forms.param.on.breaks}`, `${q.forms.param.off.breaks} then ${q.forms.param.on.breaks}`),
      row("Branches", p.branches.join(" / "), q.branches.join(" / ")));
    const scroller = el("div", undefined, "scroll-region");
    scroller.setAttribute("role", "region");
    scroller.setAttribute("aria-label", "Comparison table");
    scroller.tabIndex = 0;
    scroller.appendChild(t);
    out.append(scroller, el("p", `Program ${q.id}: ${verdict(q)}`, "note"));
    drawChart(programs, selected);
    writePrefs(PREFS_KEY, { selected, form, compare });
  }

  // Finite step-through, user started, pauses on hidden tabs, hidden under reduced motion
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const pb = new Playback(programs.length, 1200, (i) => { selected = programs[i].id; update(); }, (s) => {
    playstate.textContent = s;
    pause.hidden = s !== "playing";
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; playstate.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { pb.jump(programs.findIndex((p) => p.id === selected)); pb.play(); });
  pause.addEventListener("click", () => pb.pause());

  document.querySelector<HTMLButtonElement>("#export")!.addEventListener("click", () => {
    const p = programs.find((x) => x.id === selected)!;
    const q = programs.find((x) => x.id === compare)!;
    downloadJson(`study-106-program-${p.id}-vs-${q.id}.json`, {
      source_rows: (data.sources as { rows: string }).rows,
      rows_sha256: (data.sources as { rows_sha256: string }).rows_sha256,
      selected: p.id, compare: q.id, form,
      programs: [p, q].map((x) => ({ id: x.id, predicate: x.predicate, branches: x.branches,
        inline: { off: x.forms.inline.off, on: x.forms.inline.on }, param: { off: x.forms.param.off, on: x.forms.param.on } })),
    }, data, ["C1", "C2", "C3", "C4", "C5", "C6"]);
  });
  update();
}

function drawChart(programs: Program[], selected: number): void {
  const rowH = 32, left = 112, barMax = 3, unit = 112, colW = unit * barMax + 48, top = 40;
  const w = left + colW * 2 + 8, h = top + rowH * programs.length + 8;
  const s = svg("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-labelledby": "chart-title", class: "chart-svg" });
  const title = svg("title", { id: "chart-title" });
  title.textContent = "Graph breaks with GraphMend on, inline and parameter form, for each of the 12 programs";
  s.appendChild(title);
  (["inline", "param"] as FormName[]).forEach((f, c) => {
    const x0 = left + c * colW;
    const head = svg("text", { x: x0, y: 14, class: "axis" });
    head.textContent = f === "inline" ? "Inline form" : "Parameter form";
    s.appendChild(head);
    for (let k = 0; k <= barMax; k++) {
      s.appendChild(svg("line", { x1: x0 + k * unit, x2: x0 + k * unit, y1: top - 6, y2: h - 8, class: "grid" }));
      const t = svg("text", { x: x0 + k * unit, y: top - 10, class: "axis tick" });
      t.textContent = String(k);
      s.appendChild(t);
    }
  });
  programs.forEach((p, r) => {
    const y = top + r * rowH;
    const lab = svg("text", { x: 0, y: y + 19, class: p.id === selected ? "axis sel" : "axis" });
    lab.textContent = `Program ${p.id}`;
    s.appendChild(lab);
    (["inline", "param"] as FormName[]).forEach((f, c) => {
      const x0 = left + c * colW;
      const arm = p.forms[f];
      if (arm.on.breaks < arm.off.breaks) s.appendChild(svg("rect", { x: x0 + arm.on.breaks * unit, y: y + 8, width: (arm.off.breaks - arm.on.breaks) * unit, height: 12, rx: 2, class: "off" }));
      if (arm.on.breaks > 0) s.appendChild(svg("rect", { x: x0, y: y + 8, width: arm.on.breaks * unit, height: 12, rx: 2, class: p.id === selected ? "on sel" : "on" }));
      else s.appendChild(svg("circle", { cx: x0, cy: y + 14, r: 4, class: p.id === selected ? "zero sel" : "zero" }));
    });
  });
  const compact = el("div", undefined, "phone-breaks");
  compact.append(el("p", "Graph breaks per program. All bars use a 0–3 scale."));
  for (const program of programs) {
    const section = el("section", undefined, program.id === selected ? "phone-program selected" : "phone-program");
    section.append(el("strong", `Program ${program.id}`));
    for (const form of ["inline", "param"] as const) {
      const arm = program.forms[form];
      const row = el("div", undefined, "phone-break-row");
      const track = el("span", undefined, "phone-break-track");
      track.setAttribute("aria-hidden", "true");
      const off = el("span", undefined, "phone-off");
      off.style.width = `${100 * arm.off.breaks / barMax}%`;
      const on = el("span", undefined, "phone-on");
      on.style.width = `${100 * arm.on.breaks / barMax}%`;
      track.append(off, on);
      row.append(el("span", form === "inline" ? "Inline" : "Parameter"), track,
        el("span", `${arm.off.breaks} off · ${arm.on.breaks} on`, "phone-break-count"));
      section.append(row);
    }
    compact.append(section);
  }
  slot("chart").replaceChildren(s, compact);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.programs) || (data.programs as unknown[]).length === 0) throw new Error("no programs");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
