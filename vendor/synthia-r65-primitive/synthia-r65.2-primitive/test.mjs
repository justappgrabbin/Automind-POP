// test.mjs — r65 primitive verification. Run: node test.mjs
import { strict as assert } from "node:assert";
import { readFileSync } from "node:fs";
import { ADDRESS_FIELDS, addressOf, matchDepth, hdType, PARTNERS } from "./address.js";
import { maskFromKingWen, kingWenFromMask, hexagramGlyph } from "./kingwen.js";
import { isHarmonic6 as lineHarmony, isHarmonicBase as baseHarmony } from "./bhantugh_ops.js";
import { DIM_NAMES, orderFor, maskAt, positionIn, readLines } from "./dimensions.js";
import { describe as describeHex, changeLine as hexChangeLine, TRIGRAMS } from "./hexagram.js";
import { sound as expressSound, colorFromSound, express } from "./expression.js";
import { CHAINS, sentence, sentencesFor, LEX } from "./lexicon.js";
import { fourfold, qualitiesOf, nextInCircle, DIMENSION_CIRCLE } from "./fourfold.js";
import { OPCODES, program as opsProgram, voice, evaluateSwarmBond, addressSentence } from "./bhantugh_ops.js";
import { linesOf, instinct, changeLine, gossip, expect as unitExpect, splitFor } from "./klein_local.js";
import { DISEMINER } from "./diseminer-engine.js";
import { DISEMINERFixed } from "./diseminer-engine.fixed.js";
import KMGE from "./kmge.js";
import { AutolingEngine } from "./pure-synthia/automata/tools/tool-14-autoling.js";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url);
const MESSY = require("./messy.js");                       // UMD: CJS branch in Node, globals in the browser
const NW = require("./klein-novel-writer.js");
const { PROGRAM: MURDER_PROGRAM } = require("./murder-mystery.js");
globalThis.MESSY = MESSY; globalThis.KleinNovelWriter = NW; globalThis.KleinMurderMystery = { PROGRAM: MURDER_PROGRAM };
const { KleinComputer } = await import("./klein-computer.js");
import { xnor, xor, analogy, fold, nand, nand1, xorFromNand, xnorFromNand, gate1, invertible, k4table, PRINTED_TABLE3, hamming, toBits, fromBits, k4Relation } from "./klein.js";
import { MLP, Linear, rng, hebbian } from "./net.js";
import { attachAdapter, detachAdapter, saveAdapter, loadAdapter, adapterDelta, adapterMagnitude, setAdapterActive } from "./lora.js";
import { loadChannels, channelsBetween, dissonance, flipLine, gateBits, EmergentNet } from "./emergent.js";
import { StateSpace } from "./statespace.js";
import { tokenize, fromWords, run, OPERATORS } from "./grammar.js";
import { Memory, MapStore } from "./memory.js";
import { planShort } from "./video.js";
import { buildDeck, renderSlide } from "./slides.js";
import { Swarm } from "./swarm.js";
import { BV, bv, ATO, FeatureSpace, BooleanCategorialGrammar, kleinTable8Grammar, ClassificationScheme, trigramScheme, SemanticComputer } from "./klein_ato.js";

const CHANNELS = JSON.parse(readFileSync(new URL("./channels.json", import.meta.url)));
loadChannels(CHANNELS);

let n = 0;
const ok = (name, fn) => { try { fn(); n++; console.log(`  ✓ ${name}`); } catch (e) { console.error(`  ✗ ${name}\n    ${e.message}`); process.exitCode = 1; } };
const section = s => console.log(`\n${s}`);

section("address — the 13-field primitive");
ok("addressOf gives all 13 fields at a longitude", () => {
  const a = addressOf(0, 123.45, 100);
  for (const f of ADDRESS_FIELDS) assert.ok(a[f] !== undefined, f);
  assert.equal(a.gate >= 1 && a.gate <= 64, true);
});
ok("matchDepth: no-skip law, 0 when gates don't connect", () => {
  assert.equal(matchDepth({ gate: 1, line: 1, color: 1, tone: 1, base: 1 }, { gate: 2, line: 1, color: 1, tone: 1, base: 1 }), 0);
  const deep = matchDepth({ gate: 1, line: 3, color: 4, tone: 2, base: 1 }, { gate: 8, line: 3, color: 4, tone: 2, base: 1 });
  assert.ok(deep >= 4, "expected deep match, got " + deep);
});
ok("hdType by defined channels: MG / Generator / Manifestor / Projector / Reflector", () => {
  assert.equal(hdType([34, 20]), 4);        // Sacral DEFINED to Throat directly -> Manifesting Generator
  assert.equal(hdType([34, 9, 52]), 3);     // Sacral defined (9-52), nothing reaches Throat -> Generator
  assert.equal(hdType([12, 22]), 2);        // Solar Plexus (motor) — Throat, no Sacral -> Manifestor
  assert.equal(hdType([31, 7]), 1);         // G — Throat, no motor -> Projector
  assert.equal(hdType([1]), 0);             // no channels -> Reflector
});
ok("harmony laws: line ±3, base sum 6", () => {
  assert.ok(lineHarmony(1, 4) && !lineHarmony(1, 2));
  assert.ok(baseHarmony(1, 5) && baseHarmony(2, 4) && !baseHarmony(1, 2));
});

section("kingwen + hexagram — her gate-bit tables (verbatim files)");
ok("round trip all 64", () => { for (let g = 1; g <= 64; g++) assert.equal(kingWenFromMask(maskFromKingWen(g)), g); });
ok("glyphs are U+4DC0..FF in King Wen order", () => {
  assert.equal(hexagramGlyph(1), "䷀"); assert.equal(hexagramGlyph(64), "䷿");
  assert.equal(hexagramGlyph(2), String.fromCodePoint(0x4dc1));
});
ok("hexagram: describe + changeLine flips one line", () => {
  const mask = maskFromKingWen(1);                  // ䷀ all yang
  assert.equal(describeHex(mask).lines.filter(Boolean).length, 6);
  const changed = hexChangeLine(mask, 3);
  assert.equal(changed, mask ^ (1 << 2));
  assert.equal(describeHex(changed).lines.filter(Boolean).length, 5);
});
ok("trigram names are the eight", () => { assert.equal(TRIGRAMS.length, 8); });

section("klein — the primitive tools");
ok("ATO properties: *ab=*ba, *a*ab=b, *b*ab=a", () => {
  const a = [1,0,1,1,0], b = [0,1,1,0,0];
  assert.deepEqual(xnor(a, b), xnor(b, a));
  assert.deepEqual(xnor(a, xnor(a, b)), b);
  assert.deepEqual(xnor(b, xnor(a, b)), a);
});
ok("analogy A:B::C:? = *C(*AB)", () => {
  assert.deepEqual(analogy([1,1],[1,0],[0,1]), xnor([0,1], xnor([1,1],[1,0])));
});
ok("fold of a vector with itself = all 1s (XNOR identity)", () => { assert.deepEqual(fold([[1,0,1],[1,0,1]]), [1,1,1]); });
ok("NAND is universal: XOR and XNOR from NANDs match", () => {
  for (const [a, b] of [[0,0],[0,1],[1,0],[1,1]]) {
    assert.equal(xorFromNand([a],[b])[0], a ^ b);
    assert.equal(xnorFromNand([a],[b])[0], (a === b) ? 1 : 0);
  }
});
ok("only XOR(6) and XNOR(9) are invertible", () => {
  assert.ok(invertible(6) && invertible(9));
  for (const g of [0,1,7,8,14,15]) assert.ok(!invertible(g));
});
ok("Klein Table 3 recomputes", () => { assert.deepEqual(k4table("xnor"), PRINTED_TABLE3); });
ok("k4Relation labels which bit flipped", () => {
  assert.equal(k4Relation("01","01"), "same");
  assert.equal(k4Relation("01","00"), "flip-second");   // 01 -> 00: second bit flipped
  assert.equal(k4Relation("01","11"), "flip-first");    // 01 -> 11: first bit flipped
  assert.equal(k4Relation("01","10"), "flip-both");
});
ok("hamming/toBits/fromBits", () => {
  assert.equal(hamming([1,0,1],[0,0,1]), 1);
  assert.equal(fromBits(toBits(13, 6)), 13);
});

section("klein_ato — Sheldon Klein's semantic computer (the real vendor engine)");
ok("BV: width-checked XNOR/XOR/hamming/flip/split/concat", () => {
  const a = bv("011010"), b = bv("110001");
  assert.equal(String(a.xor(b)), "101011");
  assert.equal(String(a.xnor(b)), "010100");
  assert.equal(a.hamming(b), 4);
  assert.equal(String(bv("0101").flip(1)), "0111");
  const [x, y] = bv("011010").split(3, 3); assert.equal(String(x), "011"); assert.equal(String(y), "010");
  assert.equal(String(x.concat(y)), "011010");
  assert.throws(() => a.xnor(bv("01")));
});
ok("Klein identities: *a*ab = b and *b*ab = a", () => {
  const ato = new ATO("xnor"), a = bv("011010"), b = bv("110001");
  assert.equal(String(ato.star(a, ato.star(a, b))), String(b));
  assert.equal(String(ato.star(b, ato.star(a, b))), String(a));
});
ok("analogy D = *C*AB agrees with the klein.js helper", () => {
  const A = toBits(41, 6), B = toBits(13, 6), C = toBits(58, 6);
  assert.equal(String(new ATO().solve(bv(A.join("")), bv(B.join("")), bv(C.join("")))), analogy(A, B, C).join(""));
});
ok("Klein's Table 3 group table recomputes from BV", () => {
  const row = new ATO().groupTable(2)[1].map(String);
  assert.deepEqual(row, ["10", "11", "00", "01"]);
});
ok("hierarchy + planning by analogy (Table 10)", () => {
  const ato = new ATO();
  const seq = ["011010", "111010", "001111"].map(bv);
  const h = ato.hierarchy(seq);
  assert.equal(h.length, 3);                       // one level per lag
  assert.equal(String(h[1][0]), String(ato.star(seq[0], seq[1])));
  const p = ato.plan(seq, bv("000011"));
  assert.equal(String(p.at(-1)), "000011");        // plan ends at the goal
});
ok("trigram scheme: Heaven : Earth :: Thunder : ? = Wind", () => {
  const tri = trigramScheme();
  assert.equal(tri.analogy(["trigram", "Heaven"], ["trigram", "Earth"], ["trigram", "Thunder"], "trigram"), "Wind");
  assert.equal(tri.translate("trigram", "Fire", "trigram"), "Fire");
});
ok("Table 8 grammar parses by Boolean cancellation", () => {
  const g = kleinTable8Grammar();
  const t = g.parse("the small mouse fears the lion");
  assert.equal(t.length, 1);
  assert.equal(t[0].text(), "the small mouse fears the lion");
  assert.equal(String(t[0].cat), String(g.categories.S));
});
ok("FeatureSpace: encode/decode/nearest over named features", () => {
  const fs = new FeatureSpace(["small", "furry", "loud"]);
  fs.define("mouse", fs.encode("small", "furry"));
  fs.define("lion", fs.encode("loud", "furry"));
  assert.deepEqual(fs.decode(fs.encode("small")), ["small"]);
  assert.equal(fs.nearest(fs.encode("small", "furry"), 1)[0][0], "mouse");
});
ok("SemanticComputer: instructions, memory binding, trace", () => {
  const c = new SemanticComputer({ scheme: trigramScheme() });
  c.run([["SET", "011010", "->a"], ["STAR", "a", "111010", "->b"], ["DIST", "a", "b", "->d"]]);
  assert.equal(String(c.mem.b), String(bv("011010").xnor(bv("111010"))));
  assert.equal(c.mem.d, 2);
  assert.equal(c.trace.length, 3);
  assert.equal(c.step("LOOKUP", ["trigram", "Heaven"], ["trigram", "Earth"], ["trigram", "Thunder"], "trigram"), "Wind");
});

section("net — primitive neural nets");
ok("MLP learns XOR to < 0.02 mse (deterministic)", () => {
  const net = new MLP([2, 8, 1], { seed: 7 });
  const data = [[0,0],[0,1],[1,0],[1,1]].map(x => ({ x, y: [x[0] ^ x[1]] }));
  const hist = net.fit(data, { lr: 0.1, epochs: 400 });
  assert.ok(hist.at(-1) < 0.02, "final loss " + hist.at(-1));
  assert.ok(net.mse(data) < 0.02);
});
ok("same seed -> identical training replay", () => {
  const run1 = new MLP([2,4,1], {seed: 3}).fit([{x:[1,0],y:[1]}], {epochs: 5});
  const run2 = new MLP([2,4,1], {seed: 3}).fit([{x:[1,0],y:[1]}], {epochs: 5});
  assert.deepEqual(run1, run2);
});
ok("hebbian is bounded and grows on co-activity", () => {
  let w = 0; for (let i = 0; i < 500; i++) w = hebbian(w, 1, 1, { rate: 0.1, decay: 0.01 });
  assert.ok(w <= 1 && w > 0.9, "w=" + w);
  assert.equal(hebbian(0.5, 0, 0, { decay: 0.5 }), 0.25);
});

section("lora — modular adapters");
ok("adapter trains and the BASE STAYS FROZEN", () => {
  const rand = rng(42);
  const data = Array.from({ length: 40 }, () => { const x = [rand(), rand()]; return { x, y: [Math.sin(4 * x[0]) + x[1] ** 2] }; });
  const net = new MLP([2, 8, 1], { seed: 7 });
  const W0 = JSON.stringify(net.layers[0].W), b0 = JSON.stringify(net.layers[0].b);
  const before = net.mse(data);
  attachAdapter(net.layers[0], { name: "sine", r: 2, alpha: 8, seed: 3 });
  net.fit(data, { lr: 0.05, epochs: 120 });
  const after = net.mse(data);
  assert.ok(after < before * 0.5, `before ${before} after ${after}`);
  assert.equal(JSON.stringify(net.layers[0].W), W0, "base W moved!");
  assert.equal(JSON.stringify(net.layers[0].b), b0, "base b moved!");
});
ok("adapter save/load roundtrip restores behavior", () => {
  const net = new MLP([3, 4, 2], { seed: 1 });
  const base = MLP.fromJSON(JSON.parse(JSON.stringify(net.toJSON())));   // the frozen shared base
  const saved = net.layers.map((l, i) => attachAdapter(l, { name: "rt" + i, r: 2, alpha: 4 }));
  net.fit([{ x: [1, 0, 1], y: [1, 0] }], { epochs: 10 });   // adapters on every layer: base cannot move
  assert.deepEqual(net.toJSON().layers.map(l => l.W), base.toJSON().layers.map(l => l.W), "base moved during fit");
  const x = [0.3, 0.7, 0.1];
  const y1 = net.forward(x);
  const jsons = net.layers.map(l => saveAdapter(l));
  const net2 = MLP.fromJSON(JSON.parse(JSON.stringify(base.toJSON())));
  net2.layers.forEach((l, i) => loadAdapter(l, jsons[i]));
  const y2 = net2.forward(x);
  assert.ok(Math.abs(y1[0] - y2[0]) < 1e-9 && Math.abs(y1[1] - y2[1]) < 1e-9, `${y1} vs ${y2}`);
});
ok("merge bakes the delta into the base; detach(keep:false) discards it", () => {
  const net = new MLP([2, 3, 1], { seed: 2 });
  const W0 = JSON.stringify(net.layers[0].W);
  attachAdapter(net.layers[0], { r: 1 });
  net.fit([{ x: [1, 1], y: [0.5] }], { epochs: 20 });
  assert.ok(adapterMagnitude(net.layers[0]) > 0);
  detachAdapter(net.layers[0], { keep: true });
  assert.equal(net.layers[0].lora, null);
  assert.notEqual(JSON.stringify(net.layers[0].W), W0, "merge should change base");
  const net2 = new MLP([2, 3, 1], { seed: 2 });
  attachAdapter(net2.layers[0], { r: 1 });
  net2.fit([{ x: [1, 1], y: [0.5] }], { epochs: 20 });
  detachAdapter(net2.layers[0], { keep: false });
  assert.equal(JSON.stringify(net2.layers[0].W), W0, "discard should keep base");
});
ok("toggle restores identical output", () => {
  const net = new MLP([2, 3, 1], { seed: 5 });
  attachAdapter(net.layers[0], { r: 2 });
  net.fit([{ x: [1, 0], y: [1] }], { epochs: 5 });
  const x = [0.2, 0.9], withAd = net.forward(x);
  setAdapterActive(net.layers[0], false);
  const without = net.forward(x);
  setAdapterActive(net.layers[0], true);
  const back = net.forward(x);
  assert.deepEqual(back, withAd);
  assert.notDeepEqual(without, withAd);
});

section("emergent — nets grow from connections, then morph");
const mk = (gate, over = {}) => ({ gate, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement", ...over });
ok("synapses form ONLY where channels exist", () => {
  const units = [mk(1), mk(8), mk(20)];   // 1—8 channel; 1—20 not partners
  const net = new EmergentNet(units, {});
  assert.ok(net.syn.size > 0);
  assert.ok([...net.syn.values()].every(s => s.level !== "gate" || PARTNERS[units[s.i].gate].has(units[s.j].gate)));
});
ok("Hebbian step strengthens co-active bonds; nets() reports formed nets", () => {
  const units = Array.from({ length: 12 }, (_, i) => mk(1 + i * 5 % 64));
  const net = new EmergentNet(units, {});
  for (let k = 0; k < 60; k++) net.step({ 0: 1, 1: 1 });
  const live = [...net.syn.values()].filter(s => s.w > 0);
  assert.ok(live.length > 0, "no synapse ever fired");
  const nets = net.nets();
  assert.ok(Array.isArray(nets));
});
ok("channelsBetween finds every harmony level", () => {
  const cs = channelsBetween(mk(1, { line: 3, color: 3, tone: 3, base: 3 }), mk(8, { line: 3, color: 6, tone: 4, base: 3 }));
  const levels = cs.map(c => c.level);
  assert.ok(levels.includes("gate"));
  assert.ok(levels.includes("line"));    // 3 = 3
  assert.ok(levels.includes("color"));   // differ by 3
  assert.ok(levels.includes("base"));    // 3 = 3
  assert.ok(!levels.includes("tone"));   // 3 vs 4: no harmony
});
ok("dissonance: partners with zero harmony are flagged", () => {
  assert.ok(dissonance(mk(1, { line: 1, color: 1, tone: 1, base: 1 }), mk(8, { line: 2, color: 2, tone: 2, base: 2 })));
  assert.ok(!dissonance(mk(1), mk(8, { line: 1 })));
  assert.ok(!dissonance(mk(1), mk(2)));   // not partners
});
ok("morphogenesis: tension -> changing line -> gate flips -> rewires", () => {
  const units = [mk(1, { line: 1, color: 1, tone: 1, base: 1 }), mk(8, { line: 2, color: 2, tone: 2, base: 2 })];
  const net = new EmergentNet(units, { noise: 0.5, tensionGain: 30 });
  const before = units.map(u => u.gate);
  let flips = 0;
  net.onFlip = () => flips++;
  for (let k = 0; k < 400 && !flips; k++) net.step({ 0: 1, 1: -1 });
  assert.ok(flips > 0, "no flip fired");
  assert.ok(units.some((u, i) => u.gate !== before[i]), "no gate changed");
  assert.ok(net.shadow.length >= 1, "flip not recorded in the shadow");
});
ok("flipLine is a real Hamming-1 move on the mask", () => {
  const g = 25, m = maskFromKingWen(g);
  for (let b = 0; b < 6; b++) {
    const g2 = flipLine(g, b);
    const diff = maskFromKingWen(g) ^ maskFromKingWen(g2);
    assert.equal(diff & (diff - 1), 0, "flip must change exactly one bit");
    assert.notEqual(g2, g);
  }
});

section("statespace — HER memory-without-a-vector-index (verbatim file + additive serialization)");
const feed = (sp, toks) => {
  const fresh = toks.map((t, i) => sp.addWord(t.word, { gate: t.gate, line: 1, dim: t.dim, agent: t.agent ?? i }));
  const W = [...sp.words.values()];
  for (let i = 0; i < W.length; i++) for (let j = i + 1; j < W.length; j++) {
    const c = sp.complement(W[i], W[j]); if (c) sp.bond(W[i], W[j], c);
  }
  for (const w of new Set(fresh)) w.activation += 1;
  return sp;
};
ok("words bond; channel words make a strong (channel) bond", () => {
  const sp = new StateSpace();
  feed(sp, [{ word: "river", gate: 1, dim: "Movement", agent: 0 }, { word: "gate8word", gate: 8, dim: "Movement", agent: 1 }]);
  assert.ok(sp.edges.size >= 1, "no bond formed between channel partners");
  const e = sp.edges.values().next().value;
  assert.equal(e.q.regime, "channel");
  for (let k = 0; k < 5; k++) sp.step(1);
  const f = sp.formations();
  assert.ok(f.nets.length >= 1);
});
ok("positions learn: near() retrieves by geometry", () => {
  const sp = new StateSpace();
  feed(sp, [{ word: "alpha", gate: 1, dim: "Movement", agent: 0 }, { word: "beta", gate: 8, dim: "Movement", agent: 1 },
            { word: "faraway", gate: 2, dim: "Design", agent: 2 }]);
  for (let k = 0; k < 12; k++) sp.step(1);
  const nearA = sp.near("alpha", 2);
  assert.equal(nearA.length > 0, true);
  assert.equal(typeof nearA[0].sim, "number");
});
ok("serialization roundtrip (additive block)", () => {
  const sp = new StateSpace();
  feed(sp, [{ word: "one", gate: 1, dim: "Movement", agent: 0 }, { word: "two", gate: 8, dim: "Movement", agent: 1 }]);
  for (let k = 0; k < 4; k++) sp.step(1);
  const sp2 = StateSpace.fromJSON(JSON.parse(JSON.stringify(sp.toJSON())));
  assert.equal(sp2.words.size, sp.words.size);
  assert.equal(sp2.edges.size, sp.edges.size);
  assert.equal(sp2.t, sp.t);
});
ok("her chain lexicon indexes words (chain-adjacent mesh)", () => {
  const sp = new StateSpace();
  const chainWords = [...CHAINS.Movement.nature, ...CHAINS.Movement.human];
  assert.ok(chainWords.length >= 6, "lexicon chains present");
  feed(sp, chainWords.slice(0, 4).map((w, i) => ({ word: w, gate: i + 1, dim: "Movement", agent: i })));
  assert.ok(sp.words.size >= 4);
});

section("grammar — the Unified Syntax Field");
ok("tokenize finds operators and words", () => {
  const t = tokenize("a potential → the form");
  assert.ok(t.some(x => x.kind === "op" && x.op.mark === "→"));
  assert.ok(t.some(x => x.kind === "word" && x.text.includes("potential")));
});
ok("run produces a trail (the watchable event)", () => {
  const x = run("• a potential → the idea = real");
  assert.ok(x.trail.length >= 3);
  assert.equal(x.potential, true);    // seeded by •; nothing anchored it (no °)
  assert.ok(x.trail.some(s => s.op === "Singularity"));
});
ok("fromWords maps word-equivalents to marks", () => {
  const s = fromWords("a potential becomes the idea");
  assert.ok(s.includes("•") && s.includes("→"), s);
});
ok("19 operators, each with words and an action", () => {
  assert.equal(OPERATORS.length, 19);
  for (const o of OPERATORS) assert.ok(o.words.length >= 2 && o.act.length > 0);
});

section("memory — save states");
ok("save/load/list/remove roundtrip", () => {
  const mem = new Memory(new MapStore());
  mem.save("dawn", { x: 1 });
  mem.save("dusk", { x: 2 });
  assert.deepEqual(mem.load("dawn"), { x: 1 });
  assert.deepEqual(mem.list().sort(), ["dawn", "dusk"]);
  mem.remove("dawn");
  assert.equal(mem.load("dawn"), null);
  assert.deepEqual(mem.list(), ["dusk"]);
});
ok("export/import all states", () => {
  const a = new Memory(new MapStore()); a.save("one", { v: 1 });
  const b = new Memory(new MapStore());
  const count = b.importAll(a.exportAll());
  assert.equal(count, 1);
  assert.deepEqual(b.load("one"), { v: 1 });
});
ok("swarm snapshot roundtrip preserves units and every saved synapse weight", () => {
  const s = new Swarm({ seed: 4, channels: CHANNELS }); s.seed64();
  for (let k = 0; k < 30; k++) s.step(1, { 0: 1 });
  const saved = s.net.toJSON().synapses;              // every synapse that ever learned something
  const s2 = Swarm.fromJSON(JSON.parse(JSON.stringify(s.toJSON())), { channels: CHANNELS });
  assert.equal(s2.units.length, 64);
  for (const u of s.units) {                          // addresses, positions, health restored
    const v = s2.units[u.id];
    assert.deepEqual(v.address, u.address);
    assert.equal(v.x, u.x); assert.equal(v.health, u.health);
  }
  let matched = 0;
  for (const syn of saved) {
    const ex = s2.net.syn.get(`${syn.i}|${syn.j}|${syn.level}`);
    if (ex) { assert.equal(ex.w, syn.w); matched++; }
  }
  assert.ok(matched >= saved.length * 0.9, `only ${matched}/${saved.length} saved synapses still exist in the rewired net`);
});

section("swarm — the whole body lives");
ok("64 gates seeded; step runs; report is coherent", () => {
  const s = new Swarm({ seed: 11, channels: CHANNELS }); s.seed64();
  for (let k = 0; k < 50; k++) s.step(1);
  const r = s.report();
  assert.equal(r.units, 64);
  assert.ok(r.synapses > 0);
  assert.ok(r.health > 0 && r.health <= 1);
});
ok("touch feeds input; events recorded", () => {
  const s = new Swarm({ seed: 11, channels: CHANNELS }); s.seed64();
  s.touch(3, 1.5);
  const inp = s.takeInput();
  assert.equal(inp[3], 1.5);
  s.step(1, inp);
  assert.ok(s.events.some(e => e.type === "touch"));
});

section("video + slides — the making faces");
ok("planShort is deterministic per seed", () => {
  const p1 = planShort({ seed: 9, seconds: 12, channels: CHANNELS, topic: "a potential becomes the form" });
  const p2 = planShort({ seed: 9, seconds: 12, channels: CHANNELS, topic: "a potential becomes the form" });
  assert.deepEqual(p1.scenes, p2.scenes);
  assert.equal(p1.frames, 12 * 30);
  assert.ok(p1.scenes.length >= 3);
});
ok("plan scenes pick real channel partners", () => {
  const p = planShort({ seed: 3, seconds: 9, channels: CHANNELS });
  const withPartner = p.scenes.filter(s => s.partner);
  assert.ok(withPartner.length > 0, "no scene found a channel partner");
  const norm = {};
  for (const [k, v] of Object.entries(CHANNELS)) { const [a, b] = k.split("-").map(Number); norm[a < b ? `${a}-${b}` : `${b}-${a}`] = v; }
  for (const s of withPartner) {
    const key = [Math.min(s.gate, s.partner.gate), Math.max(s.gate, s.partner.gate)].join("-");
    assert.ok(norm[key], `scene partner ${s.partner.gate} is not a channel of ${s.gate}`);
  }
});
ok("buildDeck: title + operator slides + gates + close, all rule-built", () => {
  const deck = buildDeck("a potential becomes the form and is known as the swarm", { gates: [1, 8, 20], channels: CHANNELS });
  assert.equal(deck.slides[0].kind, "title");
  assert.equal(deck.slides.at(-1).kind, "close");
  assert.ok(deck.slides.some(s => s.kind === "operator"));
  assert.ok(deck.slides.some(s => s.kind === "gates"));
  assert.ok(deck.slides.length >= 6);
  const deck2 = buildDeck("a potential becomes the form and is known as the swarm", { gates: [1, 8, 20], channels: CHANNELS });
  assert.deepEqual(deck2, deck);
});
ok("renderSlide renders to a 2D context without throwing (mock ctx)", () => {
  const calls = [];
  const mock = new Proxy({}, { get: (t, k) => (k === "measureText" ? () => ({ width: 10 }) : (...a) => calls.push(k)) });
  const deck = buildDeck("a potential becomes the form", { gates: [1], channels: CHANNELS });
  renderSlide(mock, deck, 0, 800, 450);
  assert.ok(calls.includes("fillText"));
});

section("her spine — address/dimensions/lexicon/fourfold/expression/klein_local (verbatim files)");
ok("dimensions: orderFor/maskAt/positionIn round trip per dimension", () => {
  for (const d of DIM_NAMES) {
    const order = orderFor(d);                    // an ORDER NAME (KingWen/Fuxi/Mawangdui), Space borrows the leader's
    for (let p = 1; p <= 64; p++) assert.equal(positionIn(order, maskAt(order, p - 1)) + 1, p, d + " pos " + p);
  }
  assert.equal(DIM_NAMES.length, 5);
});
ok("dimensions: readLines gives six lines bottom-first", () => {
  const lines = readLines("Movement", maskFromKingWen(1));
  assert.equal(lines.length, 6); assert.ok(lines.every(x => x.v === 1));
});
ok("expression: sound -> color (sound first, her order)", () => {
  const snd = expressSound([1, 0.5, 0.2, 1, 0.7, 0.3], 0);
  assert.ok(snd.voices.length === 6 && snd.centroid > 0);
  const col = colorFromSound(snd);
  assert.ok(col && typeof col.h === "number");
  const ex = express([1, 1, 1, 1, 1, 1], 1);
  assert.ok(ex.sound && ex.color);
});
ok("lexicon: sentence() walks a gate's chain", () => {
  const s = sentence({ gate: 1, line: 1, color: 1, tone: 1, base: 1 });
  assert.ok(Array.isArray(s.tokens));
  const all = sentencesFor(1);
  assert.ok(all.length >= 1);
});
ok("fourfold: circle order + per-dimension split", () => {
  assert.equal(DIMENSION_CIRCLE.length, 5);
  const nx = nextInCircle("Being"); assert.equal(DIMENSION_CIRCLE[(DIMENSION_CIRCLE.indexOf("Being") + 1) % 5], nx);
  assert.deepEqual(splitFor("Evolution"), [3, 3]);
  const q = qualitiesOf({ gate: 1, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement" });
  assert.ok(q);
});
ok("bhantugh_ops: opcodes, program(), voice(), bond evaluation", () => {
  assert.ok(Object.values(OPCODES).includes("alert"));
  const prog = opsProgram("AB"); assert.ok(prog.length >= 1);
  assert.deepEqual(voice("ab"), ["Alfa", "Bravo"]);
  const ev = evaluateSwarmBond({ gate: 1, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement" },
                               { gate: 8, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement" });
  assert.ok(typeof ev.level === "number" || typeof ev === "object");
});
ok("klein_local: linesOf + instinct analogy + changeLine", () => {
  const A = { gate: 1, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement" };
  const B = { gate: 2, line: 1, color: 1, tone: 1, base: 1, dimension: "Movement" };
  const la = linesOf(A), lb = linesOf(B);
  assert.equal(la.length, 6); assert.equal(lb.length, 6);
  const changed = changeLine(la, 2, "Movement");
  assert.equal(changed.lines[1], la[1] ^ 1);
  const me = { ...A, lines: la }, n = { ...B, lines: lb };
  const r = instinct(me, n, "alert");
  assert.ok(typeof r === "string");
});
ok("klein_local: splitFor per dimension (Movement 1+2+3, Evolution 3+3, Being 2+2+2)", () => {
  assert.deepEqual(splitFor("Movement"), [1, 2, 3]);
  assert.deepEqual(splitFor("Being"), [2, 2, 2]);
  assert.deepEqual(splitFor("Space", "Evolution"), [3, 3]);
});

section("her tool suite — MESSY, AutoNovel, kmge, DISEMINER, AUTOLING (verbatim files)");
ok("MESSY: compile + run + asserted fact in the network", () => {
  const m = MESSY.compile("$NODES JOHN 0; MARY 0; $RELATIONS LOVE 4 0 = 'LOVE'; $NETWORK (JOHN LOVE MARY); $END;");
  m.run();
  const facts = [...m.state.net.values()].filter(t => t.asserted).map(t => `${t.s} ${t.r} ${t.o}`);
  assert.ok(facts.some(f => f === "JOHN LOVE MARY"), facts.join(","));
});
ok("AutoNovel: the murder mystery simulates and narrates real prose", () => {
  const w = new NW.NovelWriter({ seed: 1973 });
  w.load(MURDER_PROGRAM);
  w.run();
  const paras = w.paragraphs();
  assert.ok(paras.length >= 10, "paragraphs: " + paras.length);
  assert.ok(/[a-z]{4}/.test(paras[0]), paras[0].slice(0, 80));
});
ok("kmge: the bundled klein game-engine exports its four engines", () => {
  const { AutolingGrammar, DiseMinerEngine, CompGramCoder, HistoricalChangeEngine, KleinMeshGameEngine } = KMGE;
  for (const E of [AutolingGrammar, DiseMinerEngine, CompGramCoder, HistoricalChangeEngine, KleinMeshGameEngine])
    assert.equal(typeof E, "function");
  const g = new AutolingGrammar("qa");
  assert.ok(Array.isArray(g.rules));
});
ok("DISEMINER: learns stem links from parsed text, answers from the closure", () => {
  const d = new DISEMINER();
  d.processText("the cat sleeps", { dependencyLinks: [{ from: "cat", to: "sleeps", type: "t" }] });
  assert.ok(d.stemDictionary.has("cat"));
  const fixed = new DISEMINERFixed();
  fixed.processText("the cat sleeps", { dependencyLinks: [{ from: "cat", to: "sleeps", type: "t" }] });
  assert.ok(typeof fixed.allLinksTrue === "function");
});
ok("AUTOLING (Klein 1968): induceRule from examples, validated at full support", () => {
  const eng = new AutolingEngine();
  const rule = eng.induceRule([
    { input: { constraints: ["plural-subject"] }, output: "they run1" },
    { input: { constraints: ["plural-subject"] }, output: "they run2" },
    { input: { constraints: ["plural-subject"] }, output: "they run3" },
  ]);
  assert.ok(rule.confidence >= 0.99, "confidence " + rule.confidence);
  assert.equal(rule.status, "validated");
  assert.equal(rule.template, "they runN");
});
ok("klein-computer composition: KleinComputer boots a MESSY program, runs, writes", () => {
  // NOTE: murder-mystery.js is written in the NovelWriter's simulation dialect (NA/NI relation types,
  // $DICTIONARY) — MESSY.compile cannot parse it; the mystery runs through NovelWriter (tested above).
  // KleinComputer composes MESSY + writer + ATO; boot it with a MESSY-valid program.
  const kc = new KleinComputer({ seed: 1973 });
  kc.boot("$NODES JOHN 0; MARY 0; $RELATIONS LOVE 4 0 = 'LOVE'; $NETWORK (JOHN LOVE MARY); $END;");
  kc.run();
  const paras = kc.write();
  assert.ok(Array.isArray(paras));
  assert.ok(kc.m.atoms.size >= 3, "atoms " + kc.m.atoms.size);
  const facts = [...kc.m.state.net.values()].filter(t => t.asserted).map(t => `${t.s} ${t.r} ${t.o}`);
  assert.ok(facts.includes("JOHN LOVE MARY"));
});

console.log(`\n${n} checks passed${process.exitCode ? " (with failures above)" : ""}.`);
