// net.js — primitive neural nets. One small dependency-free engine, main thread, deterministic.
// A net is plain arrays (no tensors, no workers, no WASM). Two learning modes, both primitive:
//   backprop  — SGD on an MLP (tanh/sigmoid/linear), mean-square loss. The base model.
//   hebbian   — w += rate * a_i * a_j - decay * w, bounded. The bond learner (also used by emergent.js).
// Everything is seeded, so the same net + same data trains identically every time.
// LoRA adapters (lora.js) attach to a Linear layer: y = W x + b + scale * B·A·x. Training routes gradient
// to A and B; the base W and b stay frozen while an adapter is attached — that is the modular growth.

/** mulberry32 — small deterministic PRNG so every run replays. */
export function rng(seed = 1) {
  let s = seed >>> 0;
  return () => {
    s = Math.imul(s ^ (s >>> 15), s | 1); s ^= s + Math.imul(s ^ (s >>> 7), s | 61);
    return ((s ^ (s >>> 14)) >>> 0) / 4294967296;
  };
}

export const ACT = {
  tanh:    { f: x => Math.tanh(x), df: y => 1 - y * y },
  sigmoid: { f: x => 1 / (1 + Math.exp(-x)), df: y => y * (1 - y) },
  linear:  { f: x => x, df: () => 1 },
};

/** One linear layer: y = W x + b (+ scale * B·A·x when a LoRA adapter is attached). */
export class Linear {
  constructor(nIn, nOut, rand = Math.random, { scale = null } = {}) {
    const s = scale ?? (1 / Math.sqrt(nIn));
    this.nIn = nIn; this.nOut = nOut;
    this.W = Array.from({ length: nOut }, () => Array.from({ length: nIn }, () => (rand() * 2 - 1) * s));
    this.b = Array.from({ length: nOut }, () => 0);
    this.lora = null;   // { name, A: r x nIn, B: nOut x r, scale }
  }
  /** The base-plus-adapter weight matrix as forward() sees it. */
  effectiveW() {
    if (!this.lora) return this.W;
    const { A, B, scale } = this.lora;
    return this.W.map((row, o) => row.map((w, i) => w + scale * B[o].reduce((s, b, r) => s + b * A[r][i], 0)));
  }
  forward(x) { const W = this.effectiveW(); return W.map((row, o) => row.reduce((s, w, i) => s + w * x[i], this.b[o])); }
  toJSON() { return { nIn: this.nIn, nOut: this.nOut, W: this.W, b: this.b }; }
  static fromJSON(j) { const L = new Linear(j.nIn, j.nOut); L.W = j.W; L.b = j.b; return L; }
}

/** MLP: layers of Linear with activations. forward(x) -> y. */
export class MLP {
  /** sizes = [nIn, ...hidden, nOut]; acts = activation name per layer (default tanh..., last linear). */
  constructor(sizes, { acts = null, seed = 7 } = {}) {
    const rand = rng(seed);
    this.acts = acts ?? [...Array(sizes.length - 2).fill("tanh"), "linear"];
    this.layers = [];
    for (let i = 0; i < sizes.length - 1; i++) this.layers.push(new Linear(sizes[i], sizes[i + 1], rand));
    this.sizes = sizes;
  }
  forward(x) {
    this._in = x.slice(); this._out = [];
    let a = x;
    for (let i = 0; i < this.layers.length; i++) {
      a = this.layers[i].forward(a).map(ACT[this.acts[i]].f); this._out.push(a);
    }
    return a;
  }
  /** One SGD step on (x, y) with MSE loss. Frozen base (adapter attached) stays put; A and B learn. */
  train(x, y, lr = 0.05) {
    const out = this.forward(x), L = this.layers.length;
    let delta = out.map((o, j) => (o - y[j]) * ACT[this.acts[L - 1]].df(this._out[L - 1][j]) * 2 / out.length);
    const dnorm = Math.hypot(...delta);                      // gradient clip: keeps any data regime stable
    if (dnorm > 5) delta = delta.map(d => d * 5 / dnorm);
    const grads = new Array(L);
    for (let l = L - 1; l >= 0; l--) {
      const lay = this.layers[l], aIn = l === 0 ? this._in : this._out[l - 1], ad = lay.lora;
      const g = { dW: null, db: delta.slice(), dA: null, dB: null };
      if (!ad) {
        g.dW = delta.map(d => aIn.map(v => d * v));
      } else {
        const z = ad.A.map(row => row.reduce((s, ari, i) => s + ari * aIn[i], 0));        // z = A x
        g.dB = delta.map(d => z.map(zr => ad.scale * d * zr));                              // dB[o][r] = s * d[o] * z[r]
        g.dA = ad.A.map((row, r) => aIn.map(v => ad.scale * delta.reduce((s, d, o) => s + d * ad.B[o][r], 0) * v)); // dA[r][i] = s * (B^T d)[r] * x[i]
      }
      grads[l] = g;
      if (l > 0) {
        const Wl = lay.effectiveW();
        delta = this._out[l - 1].map((_, i) =>
          Wl.reduce((s, row, o) => s + row[i] * delta[o], 0) * ACT[this.acts[l - 1]].df(this._out[l - 1][i]));
      }
    }
    for (let l = 0; l < L; l++) {
      const lay = this.layers[l], g = grads[l];
      if (g.dW) for (let o = 0; o < lay.nOut; o++) for (let i = 0; i < lay.nIn; i++) lay.W[o][i] -= lr * g.dW[o][i];
      if (!lay.lora) for (let o = 0; o < lay.nOut; o++) lay.b[o] -= lr * g.db[o];   // adapter attached: base W and b frozen
      if (lay.lora) {
        if (g.dA) for (let r = 0; r < lay.lora.A.length; r++) for (let i = 0; i < lay.lora.A[r].length; i++) lay.lora.A[r][i] -= lr * g.dA[r][i];
        if (g.dB) for (let o = 0; o < lay.lora.B.length; o++) for (let r = 0; r < lay.lora.B[o].length; r++) lay.lora.B[o][r] -= lr * g.dB[o][r];
      }
    }
    return this;
  }
  /** Full training loop. samples = [{x, y}]. Returns loss history (deterministic given seed). */
  fit(samples, { lr = 0.05, epochs = 200, onEpoch = null } = {}) {
    const hist = [];
    for (let e = 0; e < epochs; e++) {
      let loss = 0;
      for (const s of samples) {
        const y = this.forward(s.x); loss += y.reduce((n, o, j) => n + (o - s.y[j]) ** 2, 0) / y.length;
        this.train(s.x, s.y, lr);
      }
      loss /= samples.length; hist.push(loss); onEpoch?.(e, loss);
    }
    return hist;
  }
  mse(samples) {
    let n = 0;
    for (const s of samples) { const y = this.forward(s.x); n += y.reduce((m, o, j) => m + (o - s.y[j]) ** 2, 0) / y.length; }
    return n / samples.length;
  }
  toJSON() { return { sizes: this.sizes, acts: this.acts, layers: this.layers.map(l => l.toJSON()) }; }
  static fromJSON(j) { const m = new MLP(j.sizes); m.acts = j.acts; m.layers = j.layers.map(Linear.fromJSON); return m; }
}

/** Hebbian update on a single bond weight (used by emergent nets). Bounded to [0, max]. */
export function hebbian(w, ai, aj, { rate = 0.05, decay = 0.01, max = 1 } = {}) {
  return Math.min(max, Math.max(0, w + rate * ai * aj - decay * w));
}
