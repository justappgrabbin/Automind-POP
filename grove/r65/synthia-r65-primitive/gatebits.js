// gatebits.js — King Wen <-> 6-bit line masks. OEIS A102241; bit 0 = bottom line, bit 5 = top.
// Ported from Synthia v64 (kingwen.js).
export const KW_MASK = [63, 0, 17, 34, 23, 58, 2, 16, 55, 59, 7, 56, 61, 47, 4, 8, 25, 38, 3, 48, 41, 37, 32, 1,
  57, 39, 33, 30, 18, 45, 28, 14, 60, 15, 40, 5, 53, 43, 20, 10, 35, 49, 31, 62, 24, 6, 26, 22, 29, 46, 9, 36, 52,
  11, 13, 44, 54, 27, 50, 19, 51, 12, 21, 42];

const MASK_TO_KW = new Array(64);
KW_MASK.forEach((m, i) => { MASK_TO_KW[m] = i + 1; });

export function kingWenFromMask(mask) { return MASK_TO_KW[mask & 0x3f]; }
export function maskFromKingWen(kw) { return KW_MASK[kw - 1]; }
export function hexagramGlyph(kw) { return String.fromCodePoint(0x4dc0 + kw - 1); }

/** The six lines of a gate as a bottom-to-top bit array, from any address fields present. */
export function bitsOfAddress(addr) {
  const out = [];
  const put = (v, n) => { for (let i = n - 1; i >= 0; i--) out.push((v >>> i) & 1); };
  if (addr.gate) put(maskFromKingWen(addr.gate), 6);
  for (const [k, n] of [["line", 3], ["color", 3], ["tone", 3], ["base", 3], ["degree", 5], ["minute", 6], ["second", 6], ["arc", 7], ["house", 4]])
    if (addr[k] != null) put(+addr[k] || 0, n);
  return out;
}
