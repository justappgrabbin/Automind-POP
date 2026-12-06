// lora.js — LoRA-style modular adapters ("add to her model part so she can learn and grow, modular").
// An adapter is a low-rank delta on ONE Linear layer:  W_eff = W + (alpha/r) * B·A.
//   * base W stays frozen while the adapter is attached — the shared primitive model never drifts
//   * only A (r x nIn) and B (nOut x r) learn — tiny, fast, saveable as a few KB of JSON
//   * many adapters stack onto the same base — one per skill, one per place, one per person
//   * adapters toggle on/off, save/load independently, and can be merged into the base when settled
import { rng } from "./net.js";

export function attachAdapter(layer, { name = "adapter", r = 4, alpha = 8, seed = 3 } = {}) {
  if (layer.lora) detachAdapter(layer, { keep: false });
  const rand = rng(seed);
  layer.lora = {
    name, r, alpha, scale: alpha / r,
    A: Array.from({ length: r }, () => Array.from({ length: layer.nIn }, () => (rand() * 2 - 1) / Math.sqrt(layer.nIn))),
    B: Array.from({ length: layer.nOut }, () => Array.from({ length: r }, () => 0)),   // B starts at 0: adapter begins as identity delta
  };
  return layer.lora;
}

/** Remove the adapter. keep=true merges its delta into the base first (settled knowledge becomes permanent). */
export function detachAdapter(layer, { keep = true } = {}) {
  if (!layer.lora) return null;
  const ad = layer.lora;
  if (keep) {
    const d = adapterDelta(layer);
    for (let o = 0; o < layer.nOut; o++) for (let i = 0; i < layer.nIn; i++) layer.W[o][i] += d[o][i];
  }
  layer.lora = null;
  return ad;
}

/** The full delta matrix the adapter currently contributes:  scale * B·A. */
export function adapterDelta(layer) {
  const { A, B, scale } = layer.lora;
  return B.map((row, o) => A[0].map((_, i) => scale * row.reduce((s, b, r) => s + b * A[r][i], 0)));
}

/** Toggle without losing the adapter's weights: stash it on the layer, restore later. */
export function setAdapterActive(layer, active) {
  if (active && layer._stashedLora) { layer.lora = layer._stashedLora; layer._stashedLora = null; }
  if (!active && layer.lora) { layer._stashedLora = layer.lora; layer.lora = null; }
  return active;
}

/** Compact portable form: just the two small matrices + metadata. A base layer is never serialized here. */
export function saveAdapter(layer) {
  const ad = layer.lora ?? layer._stashedLora;
  if (!ad) return null;
  return { format: "synthia-lora/1", name: ad.name, layer: { nIn: layer.nIn, nOut: layer.nOut },
           r: ad.r, alpha: ad.alpha, scale: ad.scale, A: ad.A, B: ad.B };
}

export function loadAdapter(layer, json, { active = true } = {}) {
  if (json.format !== "synthia-lora/1") throw new Error("not a synthia adapter");
  if (json.layer.nIn !== layer.nIn || json.layer.nOut !== layer.nOut) throw new Error("adapter shape mismatch");
  attachAdapter(layer, { name: json.name, r: json.r, alpha: json.alpha });
  layer.lora.A = json.A; layer.lora.B = json.B; layer.lora.scale = json.scale;
  if (!active) setAdapterActive(layer, false);
  return layer.lora;
}

/** How much this adapter moves its layer: RMS of the delta. A cheap "how much did it learn" meter. */
export function adapterMagnitude(layer) {
  const d = adapterDelta(layer);
  const n = layer.nOut * layer.nIn;
  return Math.sqrt(d.flat().reduce((s, x) => s + x * x, 0) / n);
}
