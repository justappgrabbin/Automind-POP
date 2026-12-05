// Birth place → time zone, offline. Built new (no existing lookup found in the repos, Drive or Supabase, Nov 26).
// Uses the time zone list every browser and Node already carry (Intl), so it needs no server and no data file.
// It finds the zone for a city named in a zone (Los Angeles, Lagos, Kolkata...). A town not named there is
// matched by the user picking its zone; latitude and longitude are not needed by the four charts.
const fold = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[_\-]/g, ' ').replace(/\s+/g, ' ').trim();

export function allZones() {
  const list = typeof Intl.supportedValuesOf === 'function' ? Intl.supportedValuesOf('timeZone') : [];
  return list.includes('UTC') ? list : [...list, 'UTC'];
}

export function describeZone(zone) {
  const parts = zone.split('/');
  return { zone, city: parts.at(-1).replace(/_/g, ' '), region: parts.slice(0, -1).join(' / ').replace(/_/g, ' ') };
}

// Best matches first: exact city, city starts with, city contains, region or zone contains.
export function findPlace(query, limit = 8) {
  const q = fold(query);
  if (!q) return [];
  const words = q.split(/[ ,]+/).filter(Boolean);
  const scored = [];
  for (const zone of allZones()) {
    const { city, region } = describeZone(zone), c = fold(city), r = fold(region), z = fold(zone);
    let score = null;
    if (c === q || words.includes(c)) score = 0;
    else if (c.startsWith(q)) score = 1;
    else if (c.includes(q) || words.some(w => w.length > 2 && c.includes(w))) score = 2;
    else if (r.includes(q) || z.includes(q)) score = 3;
    if (score !== null) scored.push({ score, ...describeZone(zone) });
  }
  return scored.sort((a, b) => a.score - b.score || a.zone.localeCompare(b.zone)).slice(0, limit);
}
