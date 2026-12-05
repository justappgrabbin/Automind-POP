// swarm.js — the primitive morphing swarm. All 64 gates are always present (user rule, Nov 24): the body is whole.
// A unit IS its address. Bonds and nets are not drawn in: they EMERGE from correct connections (emergent.js),
// learn by Hebbian fire-together-wire-together, and reshape by morphogenesis (dissonance -> changing line -> flip).
// Everything runs on the main thread in one step() call per frame; deterministic given the seed.
import { DIMENSIONS, CENTER } from "./address.js";
import { DIM_NAMES } from "./dimensions.js";
import { gateBits, EmergentNet, loadChannels } from "./emergent.js";
import { rng } from "./net.js";

export class Swarm {
  /** seed: charts optionally give [addresses]; otherwise the whole 64-gate body is seeded deterministically. */
  constructor({ seed = 11, channels = null, netOpts = {} } = {}) {
    this.seed = seed;
    this.rand = rng(seed); this.t = 0; this.units = []; this.events = [];
    if (channels) loadChannels(channels);
    // tensionGain/noise kept low: a flip is an event, not a blur (a morphing storm, not static).
    // reach = locality: a unit can only wire to units within sight — nets form in places, not everywhere at once.
    this.netOpts = { tensionGain: 0.8, noise: 0.02, reach: 0.16, ...netOpts };
    this.net = new EmergentNet(this.units, this.netOpts);
  }
  /** Add a unit. kind: person | mover | attractor | item (the v64 ecology, kept). */
  add(address, kind = "item", x = null, y = null) {
    const u = { id: this.units.length, address, kind,
      x: x ?? this.rand(), y: y ?? this.rand(),
      health: 1, a: 0, bits: gateBits(address),
      center: CENTER[address.gate] ?? null, flipped: null };
    this.units.push(u); return u;
  }
  /** Seed the whole body: all 64 gates, addresses spread deterministically over the wheel's fields. */
  seed64({ kinds = null } = {}) {
    for (let g = 1; g <= 64; g++) {
      const line = 1 + Math.floor(this.rand() * 6), color = 1 + Math.floor(this.rand() * 6),
            tone = 1 + Math.floor(this.rand() * 6), base = 1 + Math.floor(this.rand() * 5);
      const kind = kinds ? kinds[g % kinds.length] : (g % 7 === 0 ? "attractor" : g % 3 === 0 ? "mover" : "item");
      this.add({ gate: g, line, color, tone, base, dimension: DIMENSIONS[base - 1].name }, kind);
    }
    this.net = new EmergentNet(this.units, this.netOpts);
    return this;
  }
  /** One frame of life, main thread. input: {unitIndex: activation} from touches. */
  step(dt = 1, input = {}) {
    this.t += dt;
    this.net.units = this.units;
    // recurrence + a quiet ambient cycle (each unit breathes on its own gate's clock) — the world
    // comes alive on its own: co-active neighbours wire up where channels exist, nets form, things move
    const drive = { ...(input ?? {}) };
    for (const u of this.units) {
      const ambient = 0.08 * (0.5 + 0.5 * Math.sin(this.t / 37 + u.address.gate));
      const carry = u.a > 0.02 ? u.a * 0.55 : 0;
      drive[u.id] = (drive[u.id] ?? 0) + ambient + carry;
    }
    const a = this.net.step(drive);
    // the body moves: let the connection set follow it every few seconds (weights of persisting pairs kept)
    if (this.t % 300 === 0) { this.net.rewire(); this.net.perPair = null; }
    // movement: units drift; living bonds attract; no two units occupy one point
    for (const u of this.units) {
      u.a = a[u.id] ?? 0;
      // renewal from the nets it belongs to; decay otherwise
      let bonded = 0;
      for (const s of this.net.syn.values()) {
        if (s.i === u.id || s.j === u.id) { if (s.w >= this.net.alive) bonded += s.w; }
      }
      const renewal = 0.004 * (bonded + (u.kind === "attractor" ? 0.5 : 0.2));
      u.health = Math.max(0.05, Math.min(1, u.health + (renewal - 0.003) * dt));
      if (!u.target) {
        u.x += (this.rand() - 0.5) * 0.004 * dt; u.y += (this.rand() - 0.5) * 0.004 * dt;
        u.x = Math.min(1, Math.max(0, u.x)); u.y = Math.min(1, Math.max(0, u.y));
      } else {
        u.x += (u.target.x - u.x) * 0.18 * dt; u.y += (u.target.y - u.y) * 0.18 * dt;
      }
    }
    // channel attraction along living synapses (pairs share one pull)
    const pulled = new Set();
    for (const s of this.net.syn.values()) {
      if (s.w < this.net.alive) continue;
      const A = this.units[s.i], B = this.units[s.j];
      if (!A || !B || A.target || B.target) continue;
      const k = s.w * 0.0015 * dt, key = s.i < s.j ? `${s.i}|${s.j}` : `${s.j}|${s.i}`;
      if (pulled.has(key)) continue; pulled.add(key);
      const dx = B.x - A.x, dy = B.y - A.y, d = Math.hypot(dx, dy) || 1e-6;
      const f = k / d;
      A.x += dx * f; A.y += dy * f; B.x -= dx * f; B.y -= dy * f;
    }
    return this;
  }
  /** Touch a unit: pulse its activation (this is what "interactive" means — you are an input to the net). */
  touch(id, strength = 1) {
    const u = this.units[id]; if (!u) return null;
    this._input = { ...(this._input ?? {}), [id]: strength };
    u.health = Math.min(1, u.health + 0.05);
    this.events.push({ t: this.t, type: "touch", unit: id, gate: u.address.gate });
    return u;
  }
  /** consume pending touch input once per frame */
  takeInput() { const i = this._input ?? {}; this._input = {}; return i; }
  report() {
    const nets = this.net.nets();
    return { t: this.t, units: this.units.length, synapses: this.net.syn.size, living: [...this.net.syn.values()].filter(s => s.w >= this.net.alive).length,
             nets: nets.length, biggest: nets.reduce((m, n) => Math.max(m, n.units.length), 0), flips: this.net.shadow.length,
             health: +(this.units.reduce((s, u) => s + u.health, 0) / this.units.length).toFixed(3) };
  }
  toJSON() {
    return { t: this.t, seed: this.seed, units: this.units.map(u => ({ id: u.id, address: u.address, kind: u.kind, x: u.x, y: u.y, health: u.health })),
             net: this.net.toJSON() };
  }
  static fromJSON(j, { channels = null } = {}) {
    const s = new Swarm({ channels, seed: j.seed ?? 11 });
    s.t = j.t;
    for (const u of j.units) s.add(u.address, u.kind, u.x, u.y), Object.assign(s.units.at(-1), { id: u.id, health: u.health });
    s.net = new EmergentNet(s.units, s.netOpts);
    for (const syn of j.net.synapses) { const ex = s.net.syn.get(`${syn.i}|${syn.j}|${syn.level}`); if (ex) ex.w = syn.w; }
    s.net.shadow = j.net.shadow ?? [];
    return s;
  }
}
