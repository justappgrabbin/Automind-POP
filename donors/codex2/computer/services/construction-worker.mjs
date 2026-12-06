import { mkdir, mkdtemp, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { spawn } from 'node:child_process';
import { digest, safePath } from './project-research.mjs';
let executionQueue = Promise.resolve();
const KEY = 'computer.construction';
// Runs on the device itself (phone or computer) — no Docker. Each job gets a
// throwaway copy of the files, a clean environment with no credentials or proxy
// settings, a memory cap and a hard 60-second kill; the copy is deleted afterwards.
// Unlike the earlier Docker runner it cannot cut network access (a phone app has no
// root to do that); the result records the isolation that actually applied.
const RUN_ENV = () => ({ PATH: process.env.PATH || '/usr/local/bin:/usr/bin:/bin', HOME: '', LANG: 'C.UTF-8', CI: '1', NODE_OPTIONS: '--max-old-space-size=256' });
const ISOLATION = 'local-process/disposable-copy/clean-env/node-permission-fs-jail/memory-capped/60s-kill (network not blocked)';
// Node's permission model confines file reads/writes to the job folder (plus Node's own install for npm).
const NODE_PREFIX = dirname(dirname(process.execPath));
const jail = dir => `--permission --allow-fs-read=${dir}/* --allow-fs-read=${dir} --allow-fs-read=${NODE_PREFIX}/* --allow-fs-write=${dir}/* --allow-fs-write=${dir} --allow-child-process --max-old-space-size=256`;
const children = new Map();
function runShell(command, cwd, env, timeoutMs, jobId) {
  return new Promise(resolve => {
    const child = spawn('sh', ['-c', command], { cwd, env, detached: true, stdio: ['ignore', 'pipe', 'pipe'] });
    if (jobId) children.set(jobId, child.pid);
    let stdout = '', stderr = '', killed = false;
    const cap = (a, d) => (a + d).slice(-250000);
    child.stdout.on('data', d => { stdout = cap(stdout, d); });
    child.stderr.on('data', d => { stderr = cap(stderr, d); });
    const timer = setTimeout(() => { killed = true; try { process.kill(-child.pid, 'SIGKILL'); } catch {} }, timeoutMs);
    child.on('close', code => { clearTimeout(timer); resolve({ code, stdout, stderr, killed }); });
    child.on('error', error => { clearTimeout(timer); resolve({ code: null, stdout, stderr: stderr + String(error.message), killed }); });
  });
}
export class LocalProjectRunner {
  async cancel(jobId) { const pid = children.get(jobId); if (pid) { try { process.kill(-pid, 'SIGKILL'); } catch {} children.delete(jobId); } }
  async available() { return { available: true, runtime: 'local', isolation: ISOLATION }; }
  run(files, jobId, options) {
    const result = executionQueue.then(() => this.executeFiles(files, jobId, options));
    executionQueue = result.catch(() => {});
    return result;
  }
  async executeFiles(files, jobId, { command = 'npm run build && npm test', checks = ['npm run build', 'npm test'] } = {}) {
    const directory = await mkdtemp(join(tmpdir(), 'synthia-job-'));
    try {
      for (const file of files) {
        const target = join(directory, safePath(file.path));
        await mkdir(dirname(target), { recursive: true }); await writeFile(target, file.content);
      }
      const env = { ...RUN_ENV(), HOME: directory, TMPDIR: directory, NODE_OPTIONS: jail(directory) };
      const startedAt = Date.now();
      const out = await runShell(command, directory, env, 60000, jobId);
      const finishedAt = Date.now();
      if (out.code === 0 && !out.killed) return { ok: true, exitCode: 0, stdout: out.stdout, stderr: out.stderr, startedAt, finishedAt, checks, runtime: 'local', isolation: ISOLATION, scope: 'Declared commands exited zero; not a proof of arbitrary application behavior' };
      return { ok: false, exitCode: out.code, stdout: out.stdout, stderr: out.stderr, error: out.killed ? 'Timed out after 60 seconds' : `Command exited ${out.code}`, timedOut: out.killed, startedAt, finishedAt, checks, runtime: 'local', isolation: ISOLATION };
    } finally {
      children.delete(jobId);
      await rm(directory, { recursive: true, force: true });
    }
  }
}

/** Bounded PR44 checkpoint/receipt pattern on resident state, PR72-style
 * explicit proposal/approval and contained changes. No second job database. */
export class ConstructionWorker {
  constructor(computer, { runner = new LocalProjectRunner() } = {}) { this.computer = computer; this.runner = runner; this.pending = Promise.resolve(); }
  data() { return this.computer.state.get(KEY, { jobs: {}, events: [], approvals: [], artifacts: {} }); }
  async save(data, type, jobId, detail = {}) {
    data.events.push({ id: crypto.randomUUID(), at: Date.now(), type, jobId, ...detail });
    await this.computer.state.set(KEY, data, { source: 'construction-worker' });
    this.computer.bus.emit(type, { jobId, ...detail });
  }
  serialize(fn) { const result = this.pending.then(fn, fn); this.pending = result.catch(() => {}); return result; }
  boot() {
    return this.serialize(async () => {
      const data = this.data();
      for (const job of Object.values(data.jobs)) if (job.status === 'RUNNING') {
        await this.runner.cancel?.(job.id);
        job.status = 'INTERRUPTED'; job.reason = 'Execution outcome unknown; no automatic retry. Inspect evidence and submit a new approved plan.';
        await this.save(data, 'worker:interrupted', job.id, { reason: job.reason });
      }
      this.computer.processRegistry.register('bounded-construction', { run: ({ input }) => this.run(input.id) }, { replace: true });
      return this;
    });
  }
  propose({ projectId, goal, changes, requestKey }) {
    return this.serialize(async () => {
      if (typeof goal !== 'string' || goal.length < 3 || goal.length > 2000 || typeof requestKey !== 'string' || requestKey.length < 8 || requestKey.length > 200)
        throw new TypeError('Goal and idempotency key (8..200 characters) required');
      if (!Array.isArray(changes) || changes.length > 8) throw new TypeError('At most eight bounded changes');
      let total = 0; const seen = new Set();
      const patch = changes.map(change => {
        const path = safePath(change.path);
        if (seen.has(path) || typeof change.content !== 'string' || change.content.length > 200000) throw new TypeError('Invalid or duplicate change');
        total += change.content.length; seen.add(path); return { path, content: change.content };
      });
      if (total > 500000) throw new RangeError('Changes exceed 500 KB');
      const snapshot = this.computer.projects.snapshot(projectId);
      const files = snapshot.files.map(file => ({ path: safePath(file.path), content: file.content }));
      const sourceDigest = digest(JSON.stringify(files));
      const id = digest(requestKey), data = this.data();
      const spec = { projectId, goal, changes: patch, sourceDigest };
      if (data.jobs[id]) {
        if (JSON.stringify(data.jobs[id].spec) !== JSON.stringify(spec)) throw new TypeError('Idempotency key conflicts with another plan/source revision');
        return data.jobs[id];
      }
      const report = this.computer.state.get(`computer.research.reports.${projectId}`);
      if (!report) throw new TypeError('Inspect project before proposing construction');
      const job = { id, spec, files, evidence: { reportId: report.id, digest: report.digest, unresolved: report.unresolved, dependencies: report.dependencies },
        status: 'PROPOSED', attempts: 0, maxAttempts: 1, at: Date.now(), plan: ['Retain immutable project snapshot', 'Apply listed changes in isolated copy', 'Execute npm run build and npm test without network', 'Export source and actual verification receipt'] };
      data.jobs[id] = job; await this.save(data, 'worker:proposed', id); return job;
    });
  }
  approve(id, { decision, planDigest }) {
    return this.serialize(async () => {
      const data = this.data(), job = data.jobs[id];
      if (!job || job.status !== 'PROPOSED' || !['approve', 'deny'].includes(decision) || planDigest !== digest(JSON.stringify(job.spec)))
        throw new TypeError('Approval must match the inspectable current proposal');
      data.approvals.push({ id: crypto.randomUUID(), jobId: id, decision, planDigest, at: Date.now(), scope: 'One isolated local build/test; no publish, network, spending or source overwrite' });
      job.status = decision === 'approve' ? 'APPROVED' : 'DENIED';
      await this.save(data, 'worker:approval', id, { decision }); return job;
    });
  }
  run(id) {
    return this.serialize(async () => {
      let data = this.data(), job = data.jobs[id];
      if (!job || job.status !== 'APPROVED' || job.attempts >= job.maxAttempts) throw new TypeError('An unused explicit approval is required; unsafe retries are refused');
      const available = await this.runner.available();
      if (!available.available) { job.blocker = available; await this.save(data, 'worker:blocked', id, available); return job; }
      const files = new Map(job.files.map(file => [file.path, file]));
      for (const change of job.spec.changes) files.set(change.path, change);
      const candidate = [...files.values()];
      let manifest;
      try { manifest = JSON.parse(files.get('package.json')?.content); } catch { throw new TypeError('A valid package.json is required'); }
      if (!manifest.scripts?.build || !manifest.scripts?.test) throw new TypeError('Project must declare real build and test commands; worker does not invent successful checks');
      job.status = 'RUNNING'; job.attempts++; await this.save(data, 'worker:started', id);
      let result;
      try { result = await this.runner.run(candidate, id); }
      catch (error) { result = { ok: false, checks: ['runner failed'], error: error.message }; }
      // Serialize all state mutations, so a completed receipt cannot overwrite proposals.
      data = this.data(); job = data.jobs[id];
      const receipt = { id: crypto.randomUUID(), jobId: id, ...result, digest: digest(JSON.stringify(candidate)), at: Date.now(),
        inputDigest: job.spec.sourceDigest, sourceProjectId: job.spec.projectId, approval: data.approvals.find(approval => approval.jobId === id && approval.decision === 'approve') };
      job.receipt = receipt; job.status = receipt.ok ? 'VERIFIED' : 'FAILED_VERIFICATION';
      if (receipt.ok) {
        const artifact = { id, kind: 'verified-source-bundle', name: `${job.spec.projectId}-verified.json`, files: candidate, receipt,
          limitation: 'Source bundle and command evidence; generated build outputs are not exported from the container' };
        const admitted = await this.computer.intake.ingest({ name: artifact.name, text: JSON.stringify(artifact), type: 'application/json', source: 'bounded-construction', tags: ['verified-source-bundle', id] });
        data.artifacts[id] = { artifactId: admitted.id, name: artifact.name, kind: artifact.kind, receiptId: receipt.id };
      }
      const capabilityId = `build:${id}`;
      await this.computer.contextual.register({ id: capabilityId, source: { projectId: job.spec.projectId, jobId: id, version: receipt.inputDigest }, digest: receipt.digest,
        related: [`project:${job.spec.projectId}`], evidence: [receipt], outputs: receipt.ok ? ['verified-source-bundle'] : [], environment: ['runtime:node'],
        outstandingWork: receipt.ok ? [] : ['Inspect actual diagnostics; prepare a new bounded plan and approval'] });
      await this.computer.contextual.review(capabilityId, { eligible: true, evidence: { approval: receipt.approval, scope: 'Approved isolated commands only; no host execution' } });
      await this.computer.contextual.verify(capabilityId, receipt);
      await this.save(data, 'worker:finished', id, { status: job.status, receiptId: receipt.id }); return job;
    });
  }
  snapshot() { const data = this.data(); return { ...data, jobs: Object.values(data.jobs).map(job => ({ ...job, planDigest: digest(JSON.stringify(job.spec)) })) }; }
  artifact(id) {
    const reference = this.data().artifacts[id];
    const record = reference && this.computer.artifacts.get(reference.artifactId);
    const file = record && this.computer.vfs.read(record.path);
    return file ? JSON.parse(file.content) : null;
  }
}
