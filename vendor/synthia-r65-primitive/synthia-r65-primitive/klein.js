// klein.js — the primitive Klein tools. Sheldon Klein's Analogical Transformation Operator (ATO) and
// the Boolean Klein-4 group, plus NAND as the universal substrate. Ported from Synthia v64 kernel/klein4.js.
//   strong equivalence (XNOR): 1 where bits match, 0 where they differ.
//   *ab = *ba   *a*ab = b   *b*ab = a   (Klein, Creativity paper, ATO section)
export const xnor = (a, b) => {
  if (a.length !== b.length) throw new Error(`ATO length mismatch ${a.length} vs ${b.length}`);
  return a.map((x, i) => (x === b[i] ? 1 : 0));
};
export const xor = (a, b) => {
  if (a.length !== b.length) throw new Error(`XOR length mismatch ${a.length} vs ${b.length}`);
  return a.map((x, i) => (x === b[i] ? 0 : 1));
};

/** *ab — the operator that carries a onto b (Klein's emergent third value). */
export const ato = xnor;

/** A : B :: C : ?  ->  D = *C(*AB) */
export const analogy = (A, B, C) => xnor(C, xnor(A, B));

/** Fold any number of vectors through the ATO (a cluster's own emergent vector). */
export const fold = vs => vs.reduce((acc, v) => xnor(acc, v));

export const bits = s => [...s].map(Number);
export const str = v => v.join("");
export const toBits = (n, width) => Array.from({ length: width }, (_, i) => (n >> (width - 1 - i)) & 1);
export const fromBits = v => v.reduce((n, b) => (n << 1) | b, 0);
export const hamming = (a, b) => a.reduce((d, x, i) => d + (x !== b[i]), 0);

// ---- NAND: the universal primitive ----------------------------------------------------------
export const nand1 = (a, b) => (a & b) ? 0 : 1;
export const nand = (a, b) => a.map((x, i) => nand1(x, b[i]));
export const xorFromNand1 = (a, b) => { const n = nand1(a, b); return nand1(nand1(a, n), nand1(b, n)); };
export const xnorFromNand1 = (a, b) => { const x = xorFromNand1(a, b); return nand1(x, x); };
export const xorFromNand = (a, b) => a.map((x, i) => xorFromNand1(x, b[i]));
export const xnorFromNand = (a, b) => a.map((x, i) => xnorFromNand1(x, b[i]));

// ---- All 16 two-input gates (truth-table number 0..15; rows a,b = 00,01,10,11) ---------------
export const gate1 = n => (a, b) => (n >> (2 * a + b)) & 1;
export const GATE_CODES = { FALSE: 0, NOR: 1, XOR: 6, NAND: 7, AND: 8, XNOR: 9, OR: 14, TRUE: 15 };
export const gate = name => { const f = gate1(GATE_CODES[name]); return (a, b) => a.map((x, i) => f(x, b[i])); };
export const not = a => a.map(x => 1 - x);
export const buffer = a => a.slice();
export const triState = (a, en) => a.map((x, i) => (en[i] ? x : "Z"));
/** Invertible gates = the only ATO-capable ones: XOR and XNOR. */
export const invertible = n =>
  [0, 1].every(a => new Set([0, 1].map(b => gate1(n)(a, b))).size === 2) &&
  [0, 1].every(b => new Set([0, 1].map(a => gate1(n)(a, b))).size === 2);

// ---- Klein's three tables (Creativity paper p.2) --------------------------------------------
export const OPERATORS = { xnor, xor };
export const table1 = () => [[1, 1], [1, 0], [0, 1], [0, 0]].map(([a, b]) =>
  ({ a, b, xor: xor([a], [b])[0], xnor: xnor([a], [b])[0] }));
export const mod2add = (a, b) => (a + b) % 2;
export const mod2sub = (a, b) => ((a - b) % 2 + 2) % 2;
export const signMul = (a, b) => ((a ? 1 : -1) * (b ? 1 : -1)) > 0 ? 1 : 0;
export const table2 = () => [[1, 1], [1, 0], [0, 1], [0, 0]].map(([a, b]) =>
  ({ a, b, add: mod2add(a, b), sub: mod2sub(a, b), signs: signMul(a, b) }));

export const K4 = ["00", "01", "10", "11"];
export const k4table = (op = "xnor") => K4.map(r => K4.map(c => str(OPERATORS[op](bits(r), bits(c)))));
export const PRINTED_TABLE3 = [["11", "10", "01", "00"], ["10", "11", "00", "01"],
  ["01", "00", "11", "10"], ["00", "01", "10", "11"]];

export function k4Relation(a, b) {
  const d = str(xnor(bits(a), bits(b)));
  return { "11": "same", "10": "flip-second", "01": "flip-first", "00": "flip-both" }[d];
}
