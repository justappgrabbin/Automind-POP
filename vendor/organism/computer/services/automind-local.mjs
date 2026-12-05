export function createAutoMindLocal(port = process.env.SYNTHIA_AUTOMIND_PORT) {
  const number = Number(port);
  if (!Number.isInteger(number) || number < 1 || number > 65535) return null;
  const origin = `http://127.0.0.1:${number}`;

  async function read(path) {
    const response = await fetch(`${origin}${path}`, { signal: AbortSignal.timeout(8000), redirect: 'error' });
    if (!response.ok) throw new Error(`AutoMind returned HTTP ${response.status}`);
    return response.json();
  }

  async function status() {
    try {
      const value = await read('/api/status');
      if (value.product !== 'AutoMind Resonance Network' || value.version !== 'r1.6') return { ready: false };
      return { ready: true, origin, version: value.version, modelReady: value.ideas_model_ready === true };
    } catch {
      return { ready: false };
    }
  }

  return {
    status,
    async residents() {
      if (!(await status()).ready) throw new Error('Local AutoMind r1.6 is unavailable.');
      const { residents } = await read('/api/residents');
      return residents.map(({ id, name }) => ({ id, name }));
    },
    async assistance(residentId) {
      if (typeof residentId !== 'string' || !/^[a-f0-9]{32}$/.test(residentId)) throw new TypeError('Select an AutoMind resident.');
      if (!(await status()).ready) throw new Error('Local AutoMind r1.6 is unavailable.');
      const value = await read(`/api/assistance/${residentId}`);
      if (value.resident_id !== residentId || typeof value.plan?.objective !== 'string') {
        throw new Error('AutoMind returned an invalid assistance plan.');
      }
      return value.plan;
    },
  };
}
