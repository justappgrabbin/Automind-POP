// memory.js — save states. She remembers by snapshot, not by hoping: swarm + emergent net weights + state space
// + adapters + grammar events, versioned, in localStorage (main thread; IndexedDB can be added behind the same API).
const PREFIX = "synthia-r65:";
const ok = store => store && typeof store.getItem === "function";

export class Memory {
  constructor(store = (typeof localStorage !== "undefined" ? localStorage : null)) {
    this.store = ok(store) ? store : new MapStore();
  }
  /** Save one named state. payload must be JSON-safe. */
  save(name, payload) {
    const rec = { name, at: new Date().toISOString(), version: 1, payload };
    this.store.setItem(PREFIX + "state:" + name, JSON.stringify(rec));
    const list = this.list(); if (!list.includes(name)) this.store.setItem(PREFIX + "states", JSON.stringify([...list, name]));
    return rec.at;
  }
  load(name) {
    const raw = this.store.getItem(PREFIX + "state:" + name); if (!raw) return null;
    try { return JSON.parse(raw).payload; } catch { return null; }
  }
  remove(name) {
    if (this.store.removeItem) this.store.removeItem(PREFIX + "state:" + name);
    this.store.setItem(PREFIX + "states", JSON.stringify(this.list().filter(n => n !== name)));
  }
  list() {
    try { return JSON.parse(this.store.getItem(PREFIX + "states") ?? "[]"); } catch { return []; }
  }
  /** Everything, for export to a file or another Synthia. */
  exportAll() {
    const out = { format: "synthia-r65-memory/1", at: new Date().toISOString(), states: {} };
    for (const n of this.list()) out.states[n] = this.load(n);
    return out;
  }
  importAll(json, { overwrite = false } = {}) {
    if (json?.format !== "synthia-r65-memory/1") throw new Error("not an r65 memory export");
    for (const [n, p] of Object.entries(json.states)) if (overwrite || !this.load(n)) this.save(n, p);
    return Object.keys(json.states).length;
  }
}

/** Minimal in-memory store (Node tests, private mode). */
export class MapStore {
  constructor() { this.m = new Map(); }
  getItem(k) { return this.m.has(k) ? this.m.get(k) : null; }
  setItem(k, v) { this.m.set(k, String(v)); }
  removeItem(k) { this.m.delete(k); }
}
