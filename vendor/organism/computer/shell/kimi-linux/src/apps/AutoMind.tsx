import { useEffect, useState } from 'react';
import { LoaderCircle, RotateCw } from 'lucide-react';

type Resident = { id: string; name: string };
type AutoMindStatus = { ready: false } | { ready: true; origin: string; version: string };

function PlanIntake() {
  const [residents, setResidents] = useState<Resident[]>([]);
  const [selected, setSelected] = useState('');
  const [message, setMessage] = useState('');
  const [saving, setSaving] = useState(false);

  async function loadResidents() {
    setMessage('');
    try {
      const response = await fetch('/api/automind/residents');
      if (!response.ok) throw new Error('Could not load AutoMind residents.');
      const { residents: list } = await response.json() as { residents: Resident[] };
      setResidents(list);
      setSelected(current => list.some(resident => resident.id === current) ? current : (list[0]?.id ?? ''));
      if (!list.length) setMessage('Create a resident in AutoMind, then reload.');
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Could not load AutoMind residents.');
    }
  }

  async function savePlan() {
    setSaving(true);
    setMessage('');
    try {
      const response = await fetch('/api/automind/import-plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ residentId: selected }),
      });
      if (!response.ok) throw new Error('Could not save the assistance plan.');
      setMessage('Saved to Computer → Projects.');
    } catch (error) {
      setMessage(error instanceof Error ? error.message : 'Could not save the assistance plan.');
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-2 border-b px-3 py-2 text-sm">
      <button className="rounded-md border px-2 py-1" onClick={loadResidents}>Load residents</button>
      {residents.length > 0 && (
        <>
          <select aria-label="AutoMind resident" className="rounded-md border bg-background px-2 py-1" value={selected} onChange={event => setSelected(event.target.value)}>
            {residents.map(resident => <option key={resident.id} value={resident.id}>{resident.name}</option>)}
          </select>
          <button className="rounded-md border px-2 py-1 disabled:opacity-50" disabled={!selected || saving} onClick={savePlan}>
            {saving ? 'Saving plan…' : 'Save plan to Computer'}
          </button>
        </>
      )}
      {message && <span role="status">{message}</span>}
    </div>
  );
}

export default function AutoMind() {
  const [status, setStatus] = useState<AutoMindStatus>();
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/automind/status', { signal: controller.signal })
      .then(async (response) => response.ok ? await response.json() as AutoMindStatus : { ready: false } as const)
      .then((result) => { if (!controller.signal.aborted) setStatus(result); })
      .catch(() => { if (!controller.signal.aborted) setStatus({ ready: false }); });
    return () => controller.abort();
  }, [attempt]);

  if (status?.ready) {
    return (
      <div className="flex h-full min-h-0 flex-col">
        <PlanIntake />
        <iframe title={`AutoMind ${status.version}`} src={status.origin} className="min-h-0 w-full flex-1 border-0 bg-slate-950" />
      </div>
    );
  }

  return (
    <div className="flex h-full flex-col items-center justify-center gap-3 p-6 text-center">
      {status === undefined ? (
        <p role="status" className="flex items-center gap-2"><LoaderCircle className="h-4 w-4 animate-spin" /> Connecting to local AutoMind</p>
      ) : (
        <>
          <p role="status">The local AutoMind service is still unavailable.</p>
          <button className="flex items-center gap-2 rounded-md border px-3 py-2" onClick={() => { setStatus(undefined); setAttempt(value => value + 1); }}>
            <RotateCw className="h-4 w-4" /> Retry connection
          </button>
        </>
      )}
    </div>
  );
}
