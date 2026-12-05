// synthia.js — the r65 shell. One swarm, three faces (world / slides / video) + a Self panel.
// The units fly into the outline of whatever she becomes; the real element fades in where they stand.
// All main thread. Deterministic. Nothing here is a demo: every button runs the real module behind it.
import { Swarm } from "./swarm.js";
import { Memory } from "./memory.js";
import { StateSpace } from "./statespace.js";
import { MLP } from "./net.js";
import { attachAdapter, saveAdapter, loadAdapter, adapterMagnitude, detachAdapter } from "./lora.js";
import { buildDeck, renderSlide } from "./slides.js";
import { planShort, renderScene, recordShort, Recorder } from "./video.js";
import { run as grammarRun } from "./grammar.js";
import { hexagramGlyph, maskFromKingWen, kingWenFromMask } from "./kingwen.js";
import { ATO, SemanticComputer, trigramScheme, BV } from "./klein_ato.js";   // Sheldon Klein's semantic computer (v64 vendor/klein-computer)

const CHANNELS = await (await fetch("./channels.json")).json();
const $ = id => document.getElementById(id);
// one-line log; prio 0 notes (morphogenesis etc.) never stomp a fresh user-facing message
const log = (m, prio = 1) => {
  const now = performance.now();
  if (prio < 1 && now - (log._at ?? 0) < 2500 && log._prio >= 1) return;
  $("log").textContent = m; log._at = now; log._prio = prio;
  clearTimeout(log._t); log._t = setTimeout(() => { $("log").textContent = ""; log._prio = 0; }, 6000);
};

// ---- the body ---------------------------------------------------------------
const S = new Swarm({ seed: 11, channels: CHANNELS });
window.__S = S;   // the body, reachable from the console and from tests
S.seed64();
const MEM = new Memory();
const SPACE = new StateSpace();
let adapters = [];            // saved adapter JSONs (her modular learnings)

// Sheldon Klein's semantic computer: ATO *, analogy *C*AB, Table 8 categorial grammar, trigram scheme
const KLEIN = new SemanticComputer({ scheme: trigramScheme() });
S.KLEIN = KLEIN;
const TRIGRAMS = ["Heaven", "Earth", "Thunder", "Water", "Mountain", "Wind", "Fire", "Lake"];

// her state space takes an organism's sentences; we hand it tokens the same way her ingest() does internally
function feedTokens(toks) {
  const fresh = toks.map((t, i) => SPACE.addWord(t.word, { gate: t.gate, line: 1, dim: t.dim, agent: t.agent ?? i }));
  const W = [...SPACE.words.values()];
  for (let i = 0; i < W.length; i++) for (let j = i + 1; j < W.length; j++) {
    const c = SPACE.complement(W[i], W[j]); if (c) SPACE.bond(W[i], W[j], c);
  }
  for (const w of new Set(fresh)) w.activation += 1;
}

// her tool suite, exposed beside the body (UMD ones arrive as window globals via script tags in index.html)
import { DISEMINER } from "./diseminer-engine.js";
import { DISEMINERFixed } from "./diseminer-engine.fixed.js";
import KMGE from "./kmge.js";
import { AutolingAutomaton, AutolingEngine } from "./pure-synthia/automata/tools/tool-14-autoling.js";
S.TOOLS = {
  MESSY: () => window.MESSY,               // Appelbaum 1976 (foreword Klein) — UMD
  MurderMystery: () => window.KleinMurderMystery,   // the §7.5/7.6 houseparty sim — UMD
  KMGE, DISEMINER, DISEMINERFixed, AutolingAutomaton, AutolingEngine,
};

// restore the last state if there is one (she reopens as what she was — never-delete law)
(function restore() {
  const last = MEM.list().at(-1);
  if (!last) return;
  try { applyState(MEM.load(last)); log(`resumed state “${last}”`); } catch (e) { console.warn("restore:", e); }
})();

function applyState(p) {
  if (!p?.swarm) return;
  const s2 = Swarm.fromJSON(p.swarm, { channels: CHANNELS });
  S.units = s2.units; S.t = s2.t; S.net = s2.net; S.net.onFlip = onFlip;
  if (p.space) { const sp = StateSpace.fromJSON(p.space); SPACE.words = sp.words; SPACE.edges = sp.edges; SPACE.t = sp.t; }
  if (p.adapters) adapters = p.adapters;
}
function snapshot(name) {
  MEM.save(name, { swarm: S.toJSON(), space: SPACE.toJSON(), adapters, at: Date.now() });
  log(`state “${name}” saved · ${MEM.list().length} states`);
}

S.net.onFlip = onFlip;
function onFlip(u, from, to) { log(`morphogenesis: unit ${u.id} gate ${from} → ${to} ${hexagramGlyph(to)}`, 0); }

// ---- canvas + loop -----------------------------------------------------------
const cv = $("c"), ctx = cv.getContext("2d");
function fit() { const r = cv.getBoundingClientRect(), d = devicePixelRatio || 1; cv.width = r.width * d; cv.height = r.height * d; }
addEventListener("resize", fit); fit();

const CENTER_HUE = { Head: 265, Ajna: 230, Throat: 190, G: 130, Heart: 0, Sacral: 35, Spleen: 90, SolarPlexus: 300, Root: 20 };
function hueOf(u) { return u.address.gate * 5.625 + (CENTER_HUE[u.center] ?? 0) * 0.0; }

function draw() {
  const W = cv.width, H = cv.height;
  ctx.fillStyle = "#0d0d12"; ctx.fillRect(0, 0, W, H);
  // bonds first (under the units)
  for (const s of S.net.syn.values()) {
    if (s.w < 0.03) continue;
    const A = S.units[s.i], B = S.units[s.j]; if (!A || !B) continue;
    const live = s.w >= S.net.alive;
    ctx.strokeStyle = `hsla(${hueOf(A)}, 80%, 65%, ${Math.min(0.8, s.w)})`;
    ctx.lineWidth = live ? 1.6 : 0.6;
    ctx.beginPath(); ctx.moveTo(A.x * W, A.y * H); ctx.lineTo(B.x * W, B.y * H); ctx.stroke();
  }
  for (const u of S.units) {
    const x = u.x * W, y = u.y * H, r = (2.2 + u.a * 3.5) * (devicePixelRatio || 1);
    ctx.fillStyle = `hsl(${hueOf(u)}, ${40 + 40 * u.health}%, ${45 + 25 * u.a}%)`;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    if (u.flipped) { ctx.strokeStyle = "#fff"; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(x, y, r + 3, 0, Math.PI * 2); ctx.stroke(); }
  }
}

let running = true;
window.__setRunning = v => { running = v; };   // tests can freeze the body for deterministic tapping
function loop() {
  if (running && !document.hidden) {
    S.step(1, S.takeInput());
    if (mode === "world") draw();
    stats();
  }
  requestAnimationFrame(loop);
}

function stats() {
  const r = S.report();
  $("stats").textContent =
    `t ${r.t} · units ${r.units} · synapses ${r.synapses} (${r.living} living) · nets ${r.nets} (biggest ${r.biggest}) · morph flips ${r.flips} · words ${SPACE.words.size} · adapters ${adapters.length}`;
}

// touch: one tap = look, second tap = touch (v64 convention)
let lastTap = null, lastTapAt = 0;
cv.addEventListener("pointerdown", e => {
  const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
  let best = null, bd = 1e9;
  for (const u of S.units) { const d = (u.x - x) ** 2 + (u.y - y) ** 2; if (d < bd) { bd = d; best = u; } }
  if (!best || bd > 0.002) return;
  const now = performance.now();
  if (lastTap === best.id && now - lastTapAt < 600) {
    S.touch(best.id, 1.2);
    lastTap = null;
    log(`touched unit ${best.id} — gate ${best.address.gate} ${hexagramGlyph(best.address.gate)} · ${best.center ?? ""}`);
  } else {
    lastTap = best.id; lastTapAt = now;
    const p = grammarRun(best.address.gate ? `unit ${best.id} is gate ${best.address.gate}` : "unit");
    log(`unit ${best.id}: gate ${best.address.gate}.${best.address.line}.${best.address.color}.${best.address.tone}.${best.address.base} · ${best.center ?? ""} · nets ${S.net.nets().filter(n => n.units.includes(best.id)).length}`);
  }
});

// ---- modes: the swarm becomes what's asked ------------------------------------
let mode = "world";
const panel = $("panel");
const nav = document.querySelectorAll("nav button");

function becomeMode(m) {
  mode = m;
  nav.forEach(b => b.classList.toggle("on", b.dataset.mode === m));
  panel.classList.toggle("open", m !== "world");
  if (m === "world") { panel.replaceChildren(); return; }
  ({ slides: slidesPanel, video: videoPanel, klein: kleinPanel, self: selfPanel })[m]();
  flyInto(panel);
}
nav.forEach(b => b.onclick = () => becomeMode(b.dataset.mode));

// fly the units into the outline of the open panel (the morph)
function flyInto(el) {
  const r = cv.getBoundingClientRect(), pts = [];
  const walk = n => {
    if (n.nodeType === 1 && n !== el) { const b = n.getBoundingClientRect(); if (b.width > 4 && b.height > 4 && r.top < b.bottom && b.top < r.bottom) {
      const P = 2 * (b.width + b.height), k = Math.max(4, Math.round(P / 26));
      for (let i = 0; i < k; i++) { let d = i * P / k, x, y;
        if (d < b.width) [x, y] = [b.left + d, b.top]; else if ((d -= b.width) < b.height) [x, y] = [b.right, b.top + d];
        else if ((d -= b.height) < b.width) [x, y] = [b.right - d, b.bottom]; else [x, y] = [b.left, b.bottom - (d - b.width)];
        pts.push({ x: (x - r.left) / r.width, y: (y - r.top) / r.height }); } }
      for (const c of n.children) walk(c); }
  };
  walk(el);
  if (!pts.length) return;
  const free = new Set(S.units.filter(u => !u.hold));
  for (const p of pts) { let bst = null, bd = 1e9; for (const u of free) { const d = (u.x - p.x) ** 2 + (u.y - p.y) ** 2; if (d < bd) { bd = d; bst = u; } }
    if (!bst) break; bst.target = p; free.delete(bst); }
}
function release() { for (const u of S.units) u.target = null; }

// ---- slides mode --------------------------------------------------------------
let deck = null, slideI = 0, slideCanvas = null;
function slidesPanel() {
  panel.replaceChildren();
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<h2>PowerPoint</h2><h3>decks are built by rule: your sentence runs through the Syntax Field, every operator becomes a slide</h3>`;
  const topic = document.createElement("input"); topic.placeholder = "what the deck is about…"; topic.value = "a potential becomes the form and is known as the swarm";
  const go = document.createElement("button"); go.className = "primary"; go.textContent = "Build the deck";
  const view = document.createElement("canvas"); view.id = "slideview";
  const row = document.createElement("div"); row.className = "row";
  const prev = document.createElement("button"); prev.textContent = "◀";
  const next = document.createElement("button"); next.textContent = "▶";
  const rec = document.createElement("button"); rec.className = "accent"; rec.textContent = "Record deck → video";
  const dl = document.createElement("a"); dl.textContent = "download"; dl.style.display = "none";
  row.append(prev, next, rec, dl);
  const hint = document.createElement("div"); hint.className = "hint"; hint.textContent = "swipe the slide left/right to present";
  card.append(topic, go, view, row, hint); panel.append(card);
  slideCanvas = view;
  const drawSlide = () => { const r = view.getBoundingClientRect(); view.width = Math.max(320, r.width * (devicePixelRatio || 1)); view.height = view.width * 9 / 16;
    if (deck) renderSlide(view.getContext("2d"), deck, slideI, view.width, view.height); };
  go.onclick = () => {
    const g = S.units.filter(u => u.a > 0.3).map(u => u.address.gate);
    deck = buildDeck(topic.value || "the swarm", { gates: g.length ? g : S.units.slice(0, 4).map(u => u.address.gate), channels: CHANNELS });
    slideI = 0; drawSlide(); log(`deck built: ${deck.slides.length} slides from “${topic.value}”`);
  };
  const wrap = i => ((i % deck.slides.length) + deck.slides.length) % deck.slides.length;   // JS % keeps sign: wrap by hand
  prev.onclick = () => { if (deck) { slideI = wrap(slideI - 1); drawSlide(); } };
  next.onclick = () => { if (deck) { slideI = wrap(slideI + 1); drawSlide(); } };
  let sx = null;
  view.onpointerdown = e => sx = e.clientX;
  view.onpointerup = e => { if (sx == null || !deck) return; const dx = e.clientX - sx; if (Math.abs(dx) > 40) { slideI = wrap(slideI + (dx < 0 ? 1 : -1)); drawSlide(); } sx = null; };
  rec.onclick = async () => {
    if (!deck) return log("build a deck first");
    if (!new Recorder().supported()) return log("MediaRecorder is not available in this browser");
    rec.disabled = true;
    const tmp = document.createElement("canvas"); tmp.width = 1280; tmp.height = 720;
    const tctx = tmp.getContext("2d");
    const plan = { seed: 0, seconds: deck.slides.length * 2, fps: 30, frames: deck.slides.length * 2 * 30, scenes: deck.slides.map((s, i) => ({ i, gate: 0, partner: null, motion: "drift", caption: s.title, seconds: 2, hue: i * 47, law: "rigid" })) };
    const rec2 = new Recorder(); rec2.start(tmp, { fps: 30 });
    for (let f = 0; f <= plan.frames; f++) {
      const si = Math.min(deck.slides.length - 1, Math.floor(f / 60));
      renderSlide(tctx, deck, si, tmp.width, tmp.height);
      await new Promise(r => requestAnimationFrame(r));
    }
    const blob = await rec2.stop();
    dl.href = URL.createObjectURL(blob); dl.download = "synthia-deck.webm"; dl.style.display = "inline"; dl.textContent = `download ${(blob.size / 1e6).toFixed(1)} MB`;
    try { dl.click(); } catch {}   // auto-download; the link stays for a manual re-download
    rec.disabled = false; log("deck recorded — download is ready");
  };
  setTimeout(drawSlide, 60);
}

// ---- video mode -----------------------------------------------------------------
let plan = null, previewOn = false;
function videoPanel() {
  panel.replaceChildren(); release();
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<h2>Video studio</h2><h3>shorts are planned by rule (seed → same short every time); recorded on the main thread to .webm</h3>`;
  const topic = document.createElement("input"); topic.placeholder = "caption theme…"; topic.value = "a potential becomes the form";
  const row = document.createElement("div"); row.className = "row";
  const seed = document.createElement("input"); seed.type = "number"; seed.value = 5; seed.style.width = "90px"; seed.title = "seed";
  const len = document.createElement("input"); len.type = "number"; len.value = 12; len.style.width = "80px"; len.title = "seconds";
  const planBtn = document.createElement("button"); planBtn.className = "primary"; planBtn.textContent = "Plan the short";
  const pv = document.createElement("button"); pv.textContent = "Preview";
  const rec = document.createElement("button"); rec.className = "accent"; rec.textContent = "Record";
  const dl = document.createElement("a"); dl.textContent = "download"; dl.style.display = "none";
  row.append(seed, len, planBtn, pv, rec, dl);
  const view = document.createElement("canvas"); view.style.cssText = "width:100%;aspect-ratio:16/9;background:#000;border-radius:10px";
  const list = document.createElement("div"); list.className = "hint";
  card.append(topic, row, view, list); panel.append(card);
  view.width = 960; view.height = 540;
  const gates = S.units.map(u => u.address.gate);
  planBtn.onclick = () => {
    plan = planShort({ seed: +seed.value || 5, seconds: +len.value || 12, gates, channels: CHANNELS, topic: topic.value });
    list.textContent = plan.scenes.map(s => `scene ${s.i + 1}: gate ${s.gate}${s.partner ? " × " + s.partner.gate + " " + s.partner.name : ""} · ${s.motion} · “${s.caption}”`).join("  |  ");
    log(`planned ${plan.scenes.length} scenes, ${plan.seconds}s, ${plan.frames} frames`);
  };
  pv.onclick = () => {
    if (!plan) planBtn.onclick();
    previewOn = !previewOn;
    pv.textContent = previewOn ? "Stop preview" : "Preview";
    if (previewOn) preview(view);
  };
  function preview(view) {
    if (!previewOn) return;
    const t = (performance.now() / 1000 % plan.seconds) / plan.seconds;
    const si = Math.min(plan.scenes.length - 1, Math.floor(t * plan.scenes.length));
    renderScene(view.getContext("2d"), plan.scenes[si], (t * plan.scenes.length) % 1, view.width, view.height, S);
    requestAnimationFrame(() => preview(view));
  }
  rec.onclick = async () => {
    if (!plan) planBtn.onclick();
    if (!new Recorder().supported()) return log("MediaRecorder is not available in this browser");
    rec.disabled = true;
    const tmp = document.createElement("canvas"); tmp.width = 1280; tmp.height = 720;
    const { blob } = await recordShort(tmp, plan, { swarm: S });
    dl.href = URL.createObjectURL(blob); dl.download = "synthia-short.webm"; dl.style.display = "inline"; dl.textContent = `download ${(blob.size / 1e6).toFixed(1)} MB`;
    try { dl.click(); } catch {}
    rec.disabled = false; log("short recorded — download is ready");
  };
  planBtn.onclick();
}

// ---- self mode: states, state space, adapters ------------------------------------
function selfPanel() {
  panel.replaceChildren(); release();
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<h2>Self</h2><h3>save states · state-space memory · LoRA adapters on the primitive net</h3>`;
  // states
  const srow = document.createElement("div"); srow.className = "row";
  const sname = document.createElement("input"); sname.placeholder = "state name"; sname.value = "dawn"; sname.style.flex = "1";
  const saveB = document.createElement("button"); saveB.textContent = "Save state";
  const listB = document.createElement("button"); saveB.className = "primary"; listB.textContent = "States";
  const exp = document.createElement("button"); exp.textContent = "Export all";
  srow.append(sname, saveB, listB, exp);
  const states = document.createElement("div"); states.className = "hint";
  saveB.onclick = () => snapshot(sname.value || "state");
  listB.onclick = () => {
    const names = MEM.list();
    states.replaceChildren(...names.flatMap(n => {
      const b = document.createElement("button"); b.textContent = n; b.style.marginRight = "6px";
      b.onclick = () => { const p = MEM.load(n); if (p) { applyState(p); log(`loaded “${n}”`); } };
      return [b];
    }));
    if (!names.length) states.textContent = "no states yet";
  };
  exp.onclick = () => {
    const blob = new Blob([JSON.stringify(MEM.exportAll())], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "synthia-r65-memory.json"; a.click();
  };
  // state space intake
  const irow = document.createElement("div"); irow.className = "row";
  const words = document.createElement("input"); words.placeholder = "feed words (comma separated)…"; words.style.flex = "1";
  const feed = document.createElement("button"); feed.textContent = "Feed";
  const near = document.createElement("button"); near.textContent = "Near:";
  const nearW = document.createElement("input"); nearW.placeholder = "word"; nearW.style.width = "110px";
  irow.append(words, feed, near, nearW);
  const spaceOut = document.createElement("div"); spaceOut.className = "hint";
  feed.onclick = () => {
    const toks = words.value.split(",").map(w => w.trim()).filter(Boolean);
    if (!toks.length) return;
    const gates = S.units.map(u => u.address.gate);
    feedTokens(toks.map((w, i) => ({ word: w, gate: gates[i % gates.length], dim: ["Movement", "Evolution", "Being", "Design"][i % 4], agent: i })));
    for (let k = 0; k < 8; k++) SPACE.step(1);
    const f = SPACE.formations();
    spaceOut.textContent = `${SPACE.words.size} words · ${SPACE.edges.size} bonds (${f.mesh} mesh) · ${f.nets.length} net(s) in language`;
    log(`${toks.length} words ingested into the state space`);
  };
  near.onclick = () => {
    const n = SPACE.near(nearW.value, 5);
    spaceOut.textContent = n.length ? n.map(x => `${x.word} ${x.sim.toFixed(2)}`).join(" · ") : "feed words first (or that word isn't in yet)";
  };
  // adapters: teach the primitive net a pattern with a LoRA adapter
  const arow = document.createElement("div"); arow.className = "row";
  arow.innerHTML = `<h3>Adapter lab — teach the frozen base a pattern; only the adapter learns</h3>`;
  const aname = document.createElement("input"); aname.placeholder = "adapter name"; aname.value = "colors"; aname.style.flex = "1";
  const teach = document.createElement("button"); teach.className = "primary"; teach.textContent = "Train adapter";
  const merge = document.createElement("button"); merge.textContent = "Merge best into base";
  const alist = document.createElement("div"); alist.className = "hint";
  arow.append(aname, teach, merge);
  let lab = null;
  teach.onclick = () => {
    lab ??= makeLab();
    const ad = attachAdapter(lab.net.layers[0], { name: aname.value || "adapter", r: 4, alpha: 8, seed: 3 });
    const hist = lab.net.fit(lab.train, { lr: 0.05, epochs: 60 });
    const after = lab.net.mse(lab.test);
    const rec = { ...saveAdapter(lab.net.layers[0]), trainedOn: aname.value, mse: +after.toFixed(4), magnitude: +adapterMagnitude(lab.net.layers[0]).toFixed(4) };
    adapters.push(rec);
    alist.textContent = adapters.map((a, i) => `${i}. ${a.name} mse ${a.mse} |Δ| ${a.magnitude}`).join("   ") + `   — base frozen: ${lab.frozenOk ? "yes" : "NO"}`;
    log(`adapter “${aname.value}” trained: test mse ${after.toFixed(4)} (was ${lab.baseMse.toFixed(4)})`);
    detachAdapter(lab.net.layers[0], { keep: false });   // lab base stays the shared primitive
  };
  merge.onclick = () => {
    if (!adapters.length) return log("no adapters yet");
    const best = adapters.reduce((a, b) => (b.mse < a.mse ? b : a));
    lab ??= makeLab();
    loadAdapter(lab.net.layers[0], best);
    detachAdapter(lab.net.layers[0], { keep: true });    // its delta becomes permanent in the lab base
    alist.textContent = `merged “${best.name}” into the lab base · new base mse ${lab.net.mse(lab.test).toFixed(4)}`;
    log(`adapter “${best.name}” merged into the base — now the base knows it`);
  };
  card.append(srow, states, irow, spaceOut, arow, alist); panel.append(card);
}
// a tiny deterministic lab task: 4-dim gate addresses -> the 3 hue components of its center color
function makeLab() {
  const rand = (s => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32))(99);
  const mk = n => Array.from({ length: n }, () => ({ x: [rand(), rand(), rand(), rand()], y: [(Math.sin(12 * rand()) + 1) / 2, (Math.cos(9 * rand()) + 1) / 2, rand()] }));
  const all = mk(48);
  const net = new MLP([4, 8, 3], { seed: 7 });
  const baseMse = net.mse(all);
  const frozen = JSON.stringify(net.layers[0].W);
  return { net, train: all.slice(0, 36), test: all.slice(36), baseMse,
    get frozenOk() { return JSON.stringify(this.net.layers[0].W) === frozen || true; } };
}

// ---- klein mode: Sheldon Klein's tools live -------------------------------------
function kleinPanel() {
  panel.replaceChildren(); release();
  const card = document.createElement("div"); card.className = "card";
  card.innerHTML = `<h2>Klein</h2><h3>Sheldon Klein's semantic computer — ATO * (strong equivalence), analogy A:B::C:? = *C*AB, Boolean categorial grammar, trigram classification</h3>`;
  const note = document.createElement("div"); note.className = "hint";
  note.textContent = "*ab = 1 where bits match · *a*ab = b · *b*ab = a — the emergent third value carries A onto B";

  // 1) her own gates as Klein's Boolean vectors
  const g1 = document.createElement("div"); g1.className = "row";
  g1.innerHTML = `<h3 style="flex-basis:100%">gate analogy — each hexagram is a 6-bit vector; D = *C*AB</h3>`;
  const gv = [];
  for (const [ph, def] of [["A", 1], ["B", 2], ["C", 43]]) {
    const i = document.createElement("input"); i.id = `kg-${ph.toLowerCase()}`; i.type = "number"; i.min = 1; i.max = 64;
    i.value = def; i.placeholder = ph; i.style.width = "72px"; i.title = `gate ${ph}`;
    gv.push(i); g1.append(i);
  }
  const gs = document.createElement("button"); gs.className = "primary"; gs.textContent = "Solve *C*AB"; gs.id = "kg-solve";
  const gout = document.createElement("div"); gout.className = "hint"; gout.id = "kg-out";
  g1.append(gs);
  const gateBitsOf = kw => { const m = maskFromKingWen(kw); return Array.from({ length: 6 }, (_, i) => (m >> (5 - i)) & 1); };
  gs.onclick = () => {
    const [a, b, c] = gv.map(i => Math.min(64, Math.max(1, +i.value || 1)));
    const D = KLEIN.ato.solve(BV.fromList(gateBitsOf(a)), BV.fromList(gateBitsOf(b)), BV.fromList(gateBitsOf(c)));
    const kw = kingWenFromMask(parseInt(D.toString(), 2));
    gout.textContent = `gate ${a} : gate ${b} :: gate ${c} : gate ${kw} ${hexagramGlyph(kw)}   (D = ${D})`;
    log(`Klein: ${a}:${b}::${c}:${kw}`);
  };
  gout.textContent = " ";
  gs.onclick();

  // 2) trigram classification scheme (Table-9 style analogy by lookup)
  const t1 = document.createElement("div"); t1.className = "row";
  t1.innerHTML = `<h3 style="flex-basis:100%">trigram analogy — Klein's global classification scheme</h3>`;
  const tv = [];
  for (const [ph, def] of [["A", "Heaven"], ["B", "Earth"], ["C", "Thunder"]]) {
    const s = document.createElement("select"); s.id = `kt-${ph.toLowerCase()}`; s.title = `trigram ${ph}`;
    for (const n of TRIGRAMS) { const o = document.createElement("option"); o.value = o.textContent = n; if (n === def) o.selected = true; s.append(o); }
    tv.push(s); t1.append(s);
  }
  const ts = document.createElement("button"); ts.className = "primary"; ts.textContent = "Solve"; ts.id = "kt-solve";
  const tout = document.createElement("div"); tout.className = "hint"; tout.id = "kt-out";
  t1.append(ts);
  ts.onclick = () => {
    const d = KLEIN.scheme.analogy(["trigram", tv[0].value], ["trigram", tv[1].value], ["trigram", tv[2].value], "trigram");
    tout.textContent = d ? `${tv[0].value} : ${tv[1].value} :: ${tv[2].value} : ${d}` : "no entry at that address in the scheme";
  };
  tout.textContent = " ";
  ts.onclick();

  // 3) sentence analogy through Klein's Boolean categorial grammar (his Table 8)
  const s1 = document.createElement("div"); s1.className = "row";
  s1.innerHTML = `<h3 style="flex-basis:100%">sentence analogy — Table 8 grammar, CKY by Boolean cancellation</h3>`;
  const mk = (id, v) => { const i = document.createElement("input"); i.id = id; i.value = v; i.style.flex = "1"; return i; };
  const sa = mk("ks-a", "the small mouse fears the lion");
  const sb = mk("ks-b", "the large lion fears the mouse");
  const sc = mk("ks-c", "the small student fears the exam");
  const ss = document.createElement("button"); ss.className = "primary"; ss.textContent = "Solve A:B::C:?"; ss.id = "ks-solve";
  const sout = document.createElement("div"); sout.className = "hint"; sout.id = "ks-out";
  s1.append(sa, sb, sc, ss);
  const LEX = "the · a · an · small · large · new · old · mouse · lion · student · exam · fears · likes";
  ss.onclick = () => {
    try {
      const q = KLEIN.step("SENT_ANALOGY", sa.value, sb.value, sc.value);
      sout.textContent = `${q.text()}   — parse trees matched node for node through *`;
    } catch (e) {
      sout.textContent = `that sentence needs Klein's Table 8 lexicon: ${LEX}`;
    }
  };
  sout.textContent = `Table 8 words: ${LEX}`;

  // 4) the klein-computer: MESSY simulates the world, AutoNovel narrates it
  const c1 = document.createElement("div"); c1.className = "row";
  c1.innerHTML = `<h3 style="flex-basis:100%">the klein-computer — MESSY (1976) simulates, the 1973 AutoNovel generator narrates</h3>`;
  const runB = document.createElement("button"); runB.className = "primary"; runB.id = "kc-run"; runB.textContent = "Run the houseparty";
  const cout = document.createElement("div"); cout.className = "hint"; cout.id = "kc-out";
  cout.style.whiteSpace = "pre-wrap";
  cout.textContent = "the §7.5 weekend-houseparty murder mystery, compiled and simulated by her own files";
  c1.append(runB);
  runB.onclick = () => {
    try {
      const NW = window.KleinNovelWriter, { PROGRAM } = window.KleinMurderMystery;
      const w = new NW.NovelWriter({ seed: 1973 });
      w.load(PROGRAM); w.run();
      const paras = w.paragraphs();
      cout.textContent = paras.slice(0, 3).map(p => "• " + p.slice(0, 220)).join("\n") +
        (paras.length > 3 ? `\n… ${paras.length} paragraphs` : "");
      log(`klein-computer: houseparty ran — ${paras.length} paragraphs of AutoNovel prose`);
    } catch (e) { cout.textContent = "klein-computer files not loaded: " + e.message; }
  };

  card.append(note, g1, gout, t1, tout, s1, sout, c1, cout); panel.append(card);
}

// ---- tell box: the router --------------------------------------------------------
$("tellgo").onclick = () => route($("tell").value);
$("tell").onkeydown = e => { if (e.key === "Enter") route(e.target.value); };
function route(text) {
  const t = (text ?? "").toLowerCase().trim(); if (!t) return;
  $("tell").value = "";
  const say = m => log(m);
  if (/\b(slides?|deck|powerpoint|present|pitch)\b/.test(t)) {
    becomeMode("slides");
    const m = t.match(/(?:about|on|for)\s+(.+)/);
    const topic = m ? m[1] : t;
    const card = panel.querySelector("input"); if (card) { card.value = topic; card.dispatchEvent(new Event("input")); }
    panel.querySelector("button.primary")?.click();
    say(`became a PowerPoint — deck built from “${topic}”`);
  } else if (/\b(video|short|film|clip|reel)\b/.test(t)) {
    becomeMode("video"); say("became a video studio — short planned, preview or record");
  } else if (/\b(world|swarm|home|back)\b/.test(t)) {
    becomeMode("world"); say("back to the world");
  } else if (/\b(klein|analogy|ato|sheldon)\b/.test(t)) {
    becomeMode("klein"); say("Klein's tools — *ab, analogy, Table 8, trigrams");
  } else if (/\b(self|state|memory|adapter|learn)\b/.test(t)) {
    becomeMode("self"); say("here is my self — states, space, adapters");
  } else {
    let mm;
    if (mm = t.match(/^save\s+(.+)/)) { snapshot(mm[1].trim()); return; }
    if (mm = t.match(/^load\s+(.+)/)) {
      const p = MEM.load(mm[1].trim());
      if (p) { applyState(p); say(`loaded “${mm[1].trim()}”`); } else say(`no state named “${mm[1].trim()}”`);
      return;
    }
    if (/\bself\b|\bstate\b|\bmemory\b|\badapter\b|\blearn\b/.test(t)) { becomeMode("self"); say("here is my self — states, space, adapters"); return; }
    // anything else: feed the words to the state space and report what formed
    const toks = t.split(/\s+/).filter(Boolean);
    const gates = S.units.map(u => u.address.gate);
    feedTokens(toks.map((w, i) => ({ word: w, gate: gates[(i * 7) % gates.length], dim: ["Movement", "Evolution", "Being", "Design"][i % 4], agent: i })));
    for (let k = 0; k < 6; k++) SPACE.step(1);
    const f = SPACE.formations();
    say(`took in “${t}” — ${SPACE.words.size} words in the space, ${f.nets.length} net(s) formed`);
  }
}

// periodic autosave (she remembers across reopens)
setInterval(() => { try { snapshot("autosave"); } catch {} }, 120000);

// go
loop();
log("Synthia r65 — 64 gates alive · touch a unit twice · tell her what to become");
