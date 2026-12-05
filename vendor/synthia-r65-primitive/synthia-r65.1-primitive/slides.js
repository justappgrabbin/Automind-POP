// slides.js — she becomes a PowerPoint. Decks are BUILT BY RULE (not typed by hand):
// the topic sentence runs through the Unified Syntax Field (grammar.js) — every operator becomes a slide,
// its trail the bullets; a title slide comes from the address sentence of the leading gate.
// Slides render to any 2D context, so a deck can present live AND be recorded as a video (video.js).
import { run as grammarRun, fromWords, OPERATORS } from "./grammar.js";
import { formatAddress } from "./address.js";
import { hexagramGlyph } from "./gatebits.js";

/** Build a deck from a topic. Deterministic. */
export function buildDeck(topic, { gates = [], channels = null, maxSlides = 12 } = {}) {
  const expr = grammarRun(fromWords(topic));   // plain words pass through the field's word-equivalents first
  const slides = [];
  slides.push({ kind: "title", title: topic, subtitle: expr.identity ? `“${expr.identity}”` : "a Synthia deck", glyph: gates[0] ? hexagramGlyph(gates[0]) : "䷀" });
  const seen = new Set();
  for (const step of expr.trail) {
    if (slides.length >= maxSlides) break;
    const op = OPERATORS.find(o => o.name === step.op);
    if (!op || seen.has(op.mark)) continue;
    seen.add(op.mark);
    slides.push({ kind: "operator", title: `${op.mark} ${op.name}`, bullets: [op.about, `action: ${op.act}`, `in the room: ${step.what ?? "—"}`], glyph: null });
  }
  if (gates.length) {
    slides.push({ kind: "gates", title: "The gates in the room", bullets: gates.slice(0, 8).map(g => `gate ${g}${gateName(g, channels)}`), glyph: hexagramGlyph(gates[0]) });
  }
  slides.push({ kind: "close", title: "…", subtitle: "to be continued", bullets: ["the swarm keeps moving while you present"], glyph: "…" });
  return { topic, slides, built: "synthia-r65 slides/1" };
}
function gateName(g, channels) {
  if (!channels) return "";
  for (const [k, v] of Object.entries(channels)) if (k.split("-").map(Number).includes(g)) return ` — ${v.name} (${v.circuit ?? "?"})`;
  return "";
}

/** Render slide i to a 2D context (W x H). Present mode and recording use the same function. */
export function renderSlide(ctx, deck, i, W, H, { dark = true } = {}) {
  const s = deck.slides[i];
  ctx.fillStyle = dark ? "#0d0d12" : "#f7f9fc"; ctx.fillRect(0, 0, W, H);
  const fg = dark ? "#e6f0ff" : "#111418", sub = dark ? "#9fb3d1" : "#556";
  ctx.fillStyle = fg;
  ctx.font = `700 ${Math.max(22, W / 18)}px system-ui`;
  wrap(ctx, s.title, 30, H * 0.22, W - 60, Math.max(26, W / 15));
  if (s.subtitle) { ctx.fillStyle = sub; ctx.font = `${Math.max(14, W / 32)}px system-ui`; ctx.fillText(s.subtitle, 30, H * 0.38); }
  if (s.glyph) { ctx.font = `${Math.max(40, W / 8)}px serif`; ctx.fillText(s.glyph, W - Math.max(70, W / 6), H - 40); }
  ctx.fillStyle = fg; ctx.font = `${Math.max(15, W / 30)}px system-ui`;
  let y = H * 0.48;
  for (const b of s.bullets ?? []) { y = wrap(ctx, "• " + b, 34, y, W - 80, Math.max(22, W / 22)); y += 8; }
  ctx.fillStyle = sub; ctx.font = `${Math.max(11, W / 48)}px system-ui`;
  ctx.fillText(`${i + 1} / ${deck.slides.length} · ${deck.built}`, 30, H - 18);
}
function wrap(ctx, text, x, y, maxW, lh) {
  const words = String(text).split(" "); let line = "";
  for (const w of words) {
    const test = line ? line + " " + w : w;
    if (ctx.measureText(test).width > maxW && line) { ctx.fillText(line, x, y); line = w; y += lh; }
    else line = test;
  }
  if (line) ctx.fillText(line, x, y);
  return y + lh;
}
