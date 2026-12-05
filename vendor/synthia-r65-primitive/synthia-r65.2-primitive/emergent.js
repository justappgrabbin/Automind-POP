// emergent.js — neural nets that GROW out of the swarm's own connections (v64q line, extended with morphogenesis).
// Correct connections only: a synapse forms per level where a CHANNEL exists between two units — and only there.
//   gate      — the two gates make one of the 36 channels (channels.json / PARTNERS)
//   line/color/tone — values in harmony: equal, or opposite trigram position (differ by 3)   (BHANTUGH §19)
//   base      — equal, or mirror pair (sum to 6)                                              (BHANTUGH §19)
//   dimension — same dimension (optional, "depending on the matter")
// Learning is Hebbian with decay; weights bounded. A net = connected living synapses, named by its channels.
// NEURAL MORPHOGENESIS (v63 line): a dissonant channel (partnership with no harmony anywhere) builds tension;
// at threshold a changing line fires — one line bit flips in one unit's address (real Hamming-1 move, the gate can
// change) — and every synapse re-derives from the new addresses. The net that grows after a flip is a different net.
import { PARTNERS, CENTER } from "./address.js";
import { isHarmonic6 as h6, isHarmonicBase as hb } from "./bhantugh_ops.js";   // her §19 harmony laws
import { DIM_NAMES } from "./dimensions.js";
import { maskFromKingWen, kingWenFromMask } from "./kingwen.js";
import { BV } from "./klein_ato.js";   // Sheldon Klein's real Boolean-vector engine (vendor/klein-computer)
import { hebbian } from "./net.js";

let CHANNELS = null;
/** Keys are normalized ascending at load ("8-1" -> "1-8") so lookups are order-free. */
export function loadChannels(json) {
  CHANNELS = {};
  for (const [k, v] of Object.entries(json ?? {})) {
    const [a, b] = k.split("-").map(Number);
    CHANNELS[a < b ? `${a}-${b}` : `${b}-${a}`] = v;
  }
}
export const channelInfo = (g1, g2) => CHANNELS?.[g1 < g2 ? `${g1}-${g2}` : `${g2}-${g1}`] ?? null;


/** every level at which A and B form a channel — the correct-connection rule */
export function channelsBetween(A, B, { dimension = true } = {}) {
  const out = [];
  if (Number.isInteger(A.gate) && Number.isInteger(B.gate) && A.gate !== B.gate && PARTNERS[A.gate]?.has(B.gate)) {
    const c = channelInfo(A.gate, B.gate);
    out.push({ level: "gate", channel: `${Math.min(A.gate, B.gate)}-${Math.max(A.gate, B.gate)}`, name: c?.name ?? "channel", circuit: c?.circuit ?? null });
  }
  for (const k of ["line", "color", "tone"]) if (A[k] != null && B[k] != null && h6(A[k], B[k])) out.push({ level: k, channel: `${k} ${A[k]}-${B[k]}`, name: A[k] === B[k] ? "resonance" : "opposite-trigram harmony" });
  if (A.base != null && B.base != null && hb(A.base, B.base)) out.push({ level: "base", channel: `base ${A.base}-${B.base}`, name: A.base === B.base ? "resonance" : "mirror" });
  if (dimension && A.dimension && A.dimension === B.dimension) out.push({ level: "dimension", channel: A.dimension, name: "same dimension" });
  return out;
}

/** Units may be swarm unit objects ({address}) or bare addresses — either way. */
const addrOf = u => u.address ?? u;

/** A partnership that exists at the gate level but has NO harmony at any level = dissonance (morphogenesis fuel). */
export function dissonance(A, B) {
  if (!(Number.isInteger(A.gate) && Number.isInteger(B.gate)) || A.gate === B.gate) return false;
  if (!PARTNERS[A.gate]?.has(B.gate)) return false;
  return channelsBetween(A, B, { dimension: false }).filter(c => c.level !== "gate").length === 0;
}

/** Gate-level Klein vector (the unit's body at the gate level). */
export const gateBits = a => (maskFromKingWen(a.gate) >>> 0).toString(2).padStart(6, "0").split("").map(Number);

/** Changing line: flip one of the six line bits. bit = 0..5 (0 = bottom). Returns the new gate number. */
export function flipLine(gate, bit) {
  const m = maskFromKingWen(gate) ^ (1 << bit);
  return kingWenFromMask(m);
}

export class EmergentNet {
  constructor(units, { rate = 0.05, decay = 0.01, alive = 0.15, levels = null, dimension = true, tensionGain = 3, noise = 0.1, reach = null } = {}) {
    Object.assign(this, { units, rate, decay, alive, dimension, tensionGain, noise, reach, a: units.map(() => 0), syn: new Map(), tension: new Map(), shadow: [] });
    this.rewire(levels);
  }
  /** Locality (v63 rule): synapses only between units within `reach` (world units) when positions are known.
   *  Without it the body percolates into one giant net. Raw addresses (no x/y) ignore locality. */
  local(i, j) {
    if (this.reach == null) return true;
    const A = this.units[i], B = this.units[j];
    if (A?.x == null || B?.x == null) return true;
    return Math.hypot(A.x - B.x, A.y - B.y) <= this.reach;
  }
  /** (Re)derive every synapse from the units' current addresses. Weights are kept for pairs that persist.
   *  SYNAPSES stay local (nets form in places). The dissonance ledger scans the WHOLE body: a dissonant
   *  partnership is felt everywhere, so morphogenesis can fire anywhere — that is what makes her a
   *  morphing storm rather than a still picture. */
  rewire(levels = null) {
    const old = this.syn, keep = new Map();
    this.syn = new Map();
    for (let i = 0; i < this.units.length; i++) for (let j = i + 1; j < this.units.length; j++) {
      const Ai = addrOf(this.units[i]), Aj = addrOf(this.units[j]);
      // dissonance ledger (global)
      const dk = `${i}|${j}`;
      if (dissonance(Ai, Aj)) { if (!this.tension.has(dk)) this.tension.set(dk, 0); }
      else this.tension.delete(dk);
      // synapses (local)
      if (!this.local(i, j)) continue;
      for (const c of channelsBetween(Ai, Aj, { dimension: this.dimension })) {
        if (levels && !levels.includes(c.level)) continue;
        const key = `${i}|${j}|${c.level}`;
        const prev = old?.get(key);
        this.syn.set(key, { i, j, w: prev?.w ?? 0, ...c });
        if (prev) keep.set(key, true);
      }
    }
    return { synapses: this.syn.size, kept: keep.size };
  }
  /** one tick: inputs drive activity; activity spreads along synapses; co-activity strengthens them */
  step(input = {}) {
    const ext = i => (Array.isArray(input) ? input[i] : input[i]) ?? 0, sum = this.a.map(() => 0);
    this.perPair ??= [...this.syn.values()].reduce((m, s) => m.set(`${s.i}|${s.j}`, (m.get(`${s.i}|${s.j}`) ?? 0) + 1), new Map());
    for (const s of this.syn.values()) { const k = this.perPair.get(`${s.i}|${s.j}`); sum[s.i] += s.w * this.a[s.j] / k; sum[s.j] += s.w * this.a[s.i] / k; }
    this.a = this.a.map((_, i) => Math.tanh(ext(i) + sum[i]));
    for (const s of this.syn.values()) s.w = hebbian(s.w, this.a[s.i], this.a[s.j], { rate: this.rate, decay: this.decay });
    this.morphogenesis();
    return this.a;
  }
  /** dissonant pairs build tension in proportion to how CO-ACTIVE they are (metastable gain) plus how
   *  UNEVEN they are (one singing, one silent presses hardest); at threshold a changing line fires in
   *  the less-active partner. Quiet pairs barely tense. */
  morphogenesis() {
    for (const [dk, t] of [...this.tension]) {
      const [i, j] = dk.split("|").map(Number);
      const drive = this.tensionGain * (Math.abs(this.a[i] * this.a[j]) + 0.3 * Math.abs(this.a[i] - this.a[j])) + this.noise;
      const nt = t + 0.02 * drive;
      if (nt >= 1) {
        const bit = Math.floor(Math.abs(Math.sin(this.a[i] * 12.9898 + this.a[j] * 78.233) * 43758.5453) % 6);  // deterministic "which line" from state
        const victim = this.a[i] <= this.a[j] ? i : j;
        const u = this.units[victim], A = addrOf(u), before = A.gate;
        const newGate = flipLine(before, bit);
        const newAddr = { ...A, gate: newGate };
        if (u.address) { u.address = newAddr; u.bits = gateBits(newAddr); u.flipped = { from: before, bit, t: this.shadow.length }; }
        else this.units[victim] = newAddr;
        this.shadow.push({ i: victim, from: before, to: newGate, bit });
        this.tension.delete(dk);
        const r = this.rewire();
        this.perPair = null;
        this.onFlip?.(u, before, newGate, r);
      } else this.tension.set(dk, nt);
    }
  }
  /** the nets that have formed: connected groups of living synapses, named by their channels */
  nets() {
    const live = [...this.syn.values()].filter(s => s.w >= this.alive), parent = new Map();
    const find = x => parent.get(x) === x ? x : (parent.set(x, find(parent.get(x))), parent.get(x));
    for (const s of live) for (const x of [s.i, s.j]) if (!parent.has(x)) parent.set(x, x);
    for (const s of live) parent.set(find(s.i), find(s.j));
    const groups = new Map();
    for (const s of live) {
      const r = find(s.i);
      if (!groups.has(r)) groups.set(r, { units: new Set(), channels: new Set(), levels: new Set(), synapses: 0, strength: 0 });
      const g = groups.get(r); g.units.add(s.i).add(s.j);
      g.channels.add(s.level === "gate" ? (s.name ?? s.channel) : s.channel);
      g.levels.add(s.level); g.synapses++; g.strength += s.w;
    }
    return [...groups.values()].map(g => ({ units: [...g.units], channels: [...g.channels], levels: [...g.levels], synapses: g.synapses, strength: +g.strength.toFixed(3) }));
  }
  /** net kind by the leading dimension (v63 selection rule, simplified): what the net IS FOR reads off the swarm */
  netKind(net) {
    const dims = net.units.map(i => addrOf(this.units[i]).dimension);
    const count = {}; for (const d of dims) count[d] = (count[d] ?? 0) + 1;
    const lead = DIM_NAMES.slice().sort((a, b) => (count[b] ?? 0) - (count[a] ?? 0))[0];
    return { lead, kind: { Movement: "feedforward", Evolution: "markov", Being: "pulsed reservoir", Design: "residual", Space: "echo-state" }[lead] ?? "unresolved" };
  }
  possible() { return this.syn.size; }
  /** joint XNOR vector of a net = its emergent "essence" — Klein's * (strong equivalence) over member gate bits */
  essence(net) {
    return [...net.units.map(i => BV.fromList(gateBits(addrOf(this.units[i]))))
      .reduce((acc, v) => acc.xnor(v)).toString()].map(Number);
  }
  /** two nets' relatedness: Hamming distance of their essences */
  netDistance(n1, n2) {
    return BV.fromList(this.essence(n1)).hamming(BV.fromList(this.essence(n2)));
  }
  toJSON() { return { rate: this.rate, decay: this.decay, alive: this.alive, synapses: [...this.syn.values()].filter(s => s.w > 0), shadow: this.shadow }; }
}
