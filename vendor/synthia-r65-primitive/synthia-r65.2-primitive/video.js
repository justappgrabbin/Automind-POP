// video.js — she makes videos, on the main thread, no workers: canvas.captureStream -> MediaRecorder -> .webm.
// A SHORT is a deterministic plan of scenes (seed -> same short every time). Each scene is driven by a rule:
// a gate's channel text + a grammar trail caption + one motion law. The same renderer draws live and to file,
// so what you preview IS what exports.

import { rng } from "./net.js";
import { run as grammarRun } from "./grammar.js";
import { formatAddress } from "./address.js";

/** Deterministic scene plan. topics seed the captions; gates pick the visuals. */
export function planShort({ seed = 5, seconds = 12, fps = 30, gates = null, channels = null, topic = "a potential becomes the form" } = {}) {
  const rand = rng(seed);
  const sceneCount = Math.max(3, Math.round(seconds / 3));
  const gs = gates ?? Array.from({ length: 64 }, (_, i) => i + 1);
  const scenes = [];
  for (let i = 0; i < sceneCount; i++) {
    const gate = gs[Math.floor(rand() * gs.length)];
    const trail = grammarRun(topic, { at: null }).trail;
    const caption = trail.length ? trail[i % trail.length].what ?? topic : topic;
    const motion = ["orbit", "spiral", "gather", "pulse", "drift"][Math.floor(rand() * 5)];
    const partner = channels ? pickPartner(gate, channels, rand) : null;
    scenes.push({ i, gate, partner, motion, caption, seconds: seconds / sceneCount,
                  hue: Math.floor(rand() * 360), law: ["rigid", "elastic", "fluid"][Math.floor(rand() * 3)] });
  }
  return { seed, seconds, fps, scenes, frames: Math.round(seconds * fps) };
}
function pickPartner(gate, channels, rand) {
  const norm = {};   // normalized ascending key -> info (rule-book keys are not sorted, e.g. "8-1")
  for (const [k, v] of Object.entries(channels)) {
    const [a, b] = k.split("-").map(Number);
    norm[a < b ? `${a}-${b}` : `${b}-${a}`] = v;
  }
  const keys = Object.keys(norm).filter(k => k.split("-").map(Number).includes(gate));
  if (!keys.length) return null;
  const k = keys[Math.floor(rand() * keys.length)];
  const [a, b] = k.split("-").map(Number);
  return { gate: a === gate ? b : a, name: norm[k].name, circuit: norm[k].circuit };
}

/** Draw one frame of a scene. ctx is any 2D context (onscreen canvas or OffscreenCanvas-free frame). Pure. */
export function renderScene(ctx, scene, phase, W, H, swarm = null) {
  const t = phase;   // 0..1 within the scene
  ctx.fillStyle = `hsl(${scene.hue}, 30%, 8%)`;
  ctx.fillRect(0, 0, W, H);
  // the motion law moves the points
  const cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.32;
  const n = 64;
  for (let k = 0; k < n; k++) {
    const ang = (k / n) * Math.PI * 2 + t * Math.PI * 2 * (scene.motion === "orbit" ? 1 : 0.5);
    let r = R * (0.4 + 0.6 * ((k * 2654435761 >>> 0) % 1000) / 1000);
    if (scene.motion === "gather") r = R * (1 - 0.7 * t);
    if (scene.motion === "pulse") r = R * (0.7 + 0.3 * Math.sin(t * Math.PI * 2 * 4 + k));
    if (scene.motion === "spiral") r = R * (0.2 + 0.8 * ((k / n + t) % 1));
    if (scene.motion === "drift") r = R * (0.5 + 0.5 * Math.sin(t * 6 + k * 0.7));
    const x = cx + Math.cos(ang + k * 0.13) * r, y = cy + Math.sin(ang + k * 0.13) * r;
    const hue = (scene.hue + k * 5.625) % 360;
    ctx.fillStyle = `hsl(${hue}, 80%, ${55 + 20 * Math.sin(t * 8 + k)}%)`;
    ctx.beginPath(); ctx.arc(x, y, 2 + 2 * Math.abs(Math.sin(t * 4 + k * 0.3)), 0, Math.PI * 2); ctx.fill();
  }
  if (scene.partner) {
    ctx.strokeStyle = `hsl(${(scene.hue + 180) % 360}, 70%, 60%)`;
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(cx, cy, R * 1.12, t * Math.PI * 2, t * Math.PI * 2 + Math.PI); ctx.stroke();
  }
  // caption bar
  ctx.fillStyle = "rgba(0,0,0,.45)"; ctx.fillRect(0, H - 44, W, 44);
  ctx.fillStyle = "#e6f0ff"; ctx.font = `${Math.max(14, W / 34)}px system-ui`;
  ctx.fillText(`${scene.caption}`, 14, H - 16);
  ctx.fillStyle = "#9fb3d1"; ctx.font = `${Math.max(11, W / 52)}px system-ui`;
  ctx.fillText(`gate ${scene.gate}${scene.partner ? " × " + scene.partner.gate + " " + scene.partner.name : ""} · ${scene.law} · ${scene.motion}`, 14, H - 58);
  if (swarm) {   // the real swarm rides in the corner, live
    ctx.save(); ctx.globalAlpha = 0.5;
    const s = Math.min(W, H) * 0.22;
    for (const u of swarm.units) {
      ctx.fillStyle = `hsl(${scene.hue},60%,${40 + 40 * u.health}%)`;
      ctx.fillRect(W - s - 10 + u.x * s, 10 + u.y * s, 2, 2);
    }
    ctx.restore();
  }
}

/** Main-thread recorder. start(canvas, plan) begins; stop() resolves the webm Blob. */
export class Recorder {
  supported() { return typeof MediaRecorder !== "undefined"; }
  mime() {
    if (!this.supported()) return null;
    return ["video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"].find(m => MediaRecorder.isTypeSupported(m)) ?? null;
  }
  start(canvas, { fps = 30 } = {}) {
    if (!this.supported()) throw new Error("MediaRecorder not available here");
    const mime = this.mime(); if (!mime) throw new Error("no webm codec available here");
    this.stream = canvas.captureStream(fps);
    this.chunks = [];
    this.rec = new MediaRecorder(this.stream, { mimeType: mime, videoBitsPerSecond: 4_000_000 });
    this.rec.ondataavailable = e => e.data.size && this.chunks.push(e.data);
    this.rec.start(250);
    this.mimeType = mime;
    return mime;
  }
  stop() {
    return new Promise(res => {
      this.rec.onstop = () => res(new Blob(this.chunks, { type: this.mimeType ?? "video/webm" }));
      this.rec.stop();
      this.stream?.getTracks().forEach(tr => tr.stop());
    });
  }
}

/** Record a full short: draws each frame synchronously, then exports. Returns {blob, plan}. */
export async function recordShort(canvas, plan, { swarm = null, onFrame = null } = {}) {
  const rec = new Recorder();
  const mime = rec.start(canvas, { fps: plan.fps });
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  let frame = 0;
  await new Promise(done => {
    const tick = () => {
      const t = frame / plan.frames;
      const si = Math.min(plan.scenes.length - 1, Math.floor(t * plan.scenes.length));
      const scene = plan.scenes[si];
      const phase = (t * plan.scenes.length) % 1;
      renderScene(ctx, scene, phase, W, H, swarm);
      onFrame?.(frame, plan.frames);
      frame++;
      if (frame <= plan.frames) requestAnimationFrame(tick); else done();
    };
    tick();
  });
  const blob = await rec.stop();
  return { blob, plan, mime };
}
