import { useMemo, useState } from "react";
import { X, MapPin, Sparkles, User } from "lucide-react";
import { calculateChart } from "../game/hd/chart";
import type { BirthData } from "../game/state";

interface BirthDataFormProps {
  onSpawn: (data: BirthData) => void;
  onCancel: () => void;
}

// A few named places for one-tap coordinates; custom entry always available
const PLACE_PRESETS = [
  { name: "Amsterdam", lat: 52.37, lon: 4.9 },
  { name: "London", lat: 51.5, lon: -0.12 },
  { name: "New York", lat: 40.71, lon: -74.0 },
  { name: "Los Angeles", lat: 34.05, lon: -118.24 },
  { name: "Tokyo", lat: 35.68, lon: 139.69 },
  { name: "Sydney", lat: -33.87, lon: 151.21 },
  { name: "São Paulo", lat: -23.55, lon: -46.63 },
  { name: "Nairobi", lat: -1.29, lon: 36.82 },
];

export function BirthDataForm({ onSpawn, onCancel }: BirthDataFormProps) {
  const [name, setName] = useState("");
  const [dateStr, setDateStr] = useState("1990-06-15");
  const [timeStr, setTimeStr] = useState("12:00");
  const [useLocation, setUseLocation] = useState(false);
  const [latStr, setLatStr] = useState("");
  const [lonStr, setLonStr] = useState("");

  const parsed = useMemo(() => {
    const [y, m, d] = dateStr.split("-").map(Number);
    const [hh, mm] = timeStr.split(":").map(Number);
    if (!y || !m || !d || y < 1800 || y > 2050 || m < 1 || m > 12 || d < 1 || d > 31) return null;
    if (Number.isNaN(hh) || Number.isNaN(mm) || hh > 23 || mm > 59) return null;
    let lat: number | null = null;
    let lon: number | null = null;
    if (useLocation) {
      const la = Number(latStr);
      const lo = Number(lonStr);
      if (latStr === "" || lonStr === "" || Number.isNaN(la) || Number.isNaN(lo)) return null;
      if (la < -90 || la > 90 || lo < -180 || lo > 180) return null;
      lat = la;
      lon = lo;
    }
    return { year: y, month: m, day: d, hour: hh, minute: mm, lat, lon };
  }, [dateStr, timeStr, useLocation, latStr, lonStr]);

  // Live preview of the chart the agent will be seeded from
  const preview = useMemo(() => {
    if (!parsed) return null;
    try {
      return calculateChart(parsed.year, parsed.month, parsed.day, parsed.hour, parsed.minute, parsed.lat, parsed.lon);
    } catch {
      return null;
    }
  }, [parsed]);

  const sunAddr = preview?.being.activations.find(a => a.body === "Sun" && a.side === "personality")?.address;

  const handleSpawn = () => {
    if (!parsed) return;
    onSpawn({
      name: name.trim(),
      year: parsed.year,
      month: parsed.month,
      day: parsed.day,
      hour: parsed.hour,
      minute: parsed.minute,
      lat: parsed.lat,
      lon: parsed.lon,
    });
  };

  return (
    <div className="absolute inset-0 z-50 flex items-end justify-center bg-black/60 backdrop-blur-sm" onClick={onCancel}>
      <div
        className="w-full max-w-md bg-slate-900 border-t border-slate-700 rounded-t-3xl max-h-[88vh] overflow-y-auto"
        onClick={e => e.stopPropagation()}
      >
        {/* Handle + header */}
        <div className="sticky top-0 bg-slate-900 pt-3 pb-2 px-5 border-b border-slate-800 z-10">
          <div className="w-10 h-1 bg-slate-600 rounded-full mx-auto mb-3" />
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="w-5 h-5 text-violet-400" />
              <h3 className="text-white font-semibold text-lg">Birth Data</h3>
            </div>
            <button
              onClick={onCancel}
              className="w-8 h-8 flex items-center justify-center rounded-full hover:bg-slate-700 transition-colors"
            >
              <X className="w-5 h-5 text-slate-400" />
            </button>
          </div>
          <p className="text-slate-500 text-xs mt-1">
            Seed an agent from a real chart — full address, all five dimensions.
          </p>
        </div>

        <div className="p-5 space-y-4">
          {/* Name */}
          <label className="block">
            <span className="text-slate-400 text-xs uppercase tracking-wider flex items-center gap-1">
              <User className="w-3 h-3" /> Name (optional)
            </span>
            <input
              type="text"
              value={name}
              onChange={e => setName(e.target.value)}
              placeholder="Agent name"
              className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-violet-500"
            />
          </label>

          {/* Date + time */}
          <div className="grid grid-cols-2 gap-3">
            <label className="block">
              <span className="text-slate-400 text-xs uppercase tracking-wider">Birth date</span>
              <input
                type="date"
                value={dateStr}
                onChange={e => setDateStr(e.target.value)}
                className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-3 text-white text-sm focus:outline-none focus:border-violet-500"
              />
            </label>
            <label className="block">
              <span className="text-slate-400 text-xs uppercase tracking-wider">Time (UTC)</span>
              <input
                type="time"
                value={timeStr}
                onChange={e => setTimeStr(e.target.value)}
                className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-3 text-white text-sm focus:outline-none focus:border-violet-500"
              />
            </label>
          </div>

          {/* Location toggle */}
          <div className="flex items-center justify-between bg-slate-950 border border-slate-800 rounded-xl px-4 py-3">
            <span className="text-slate-300 text-sm flex items-center gap-2">
              <MapPin className="w-4 h-4 text-teal-400" /> Birth location (houses)
            </span>
            <button
              onClick={() => setUseLocation(v => !v)}
              className={`w-11 h-6 rounded-full transition-colors relative ${useLocation ? "bg-violet-500" : "bg-slate-700"}`}
            >
              <span
                className={`absolute top-0.5 w-5 h-5 bg-white rounded-full transition-transform ${useLocation ? "translate-x-5" : "translate-x-0.5"}`}
              />
            </button>
          </div>

          {useLocation && (
            <div className="space-y-3">
              <div className="flex flex-wrap gap-2">
                {PLACE_PRESETS.map(p => (
                  <button
                    key={p.name}
                    onClick={() => { setLatStr(String(p.lat)); setLonStr(String(p.lon)); }}
                    className={`px-3 py-1.5 rounded-full text-xs border transition-colors ${
                      Number(latStr) === p.lat && Number(lonStr) === p.lon
                        ? "border-teal-400 text-teal-300 bg-teal-400/10"
                        : "border-slate-700 text-slate-400 hover:border-slate-500"
                    }`}
                  >
                    {p.name}
                  </button>
                ))}
              </div>
              <div className="grid grid-cols-2 gap-3">
                <label className="block">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Latitude</span>
                  <input
                    type="number"
                    step="0.01"
                    value={latStr}
                    onChange={e => setLatStr(e.target.value)}
                    placeholder="52.37"
                    className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-3 text-white text-sm focus:outline-none focus:border-teal-500"
                  />
                </label>
                <label className="block">
                  <span className="text-slate-400 text-xs uppercase tracking-wider">Longitude</span>
                  <input
                    type="number"
                    step="0.01"
                    value={lonStr}
                    onChange={e => setLonStr(e.target.value)}
                    placeholder="4.90"
                    className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-3 py-3 text-white text-sm focus:outline-none focus:border-teal-500"
                  />
                </label>
              </div>
            </div>
          )}

          {/* Live chart preview */}
          {preview && (
            <div className="bg-violet-950/40 border border-violet-800/50 rounded-xl p-4">
              <div className="flex items-center justify-between">
                <span className="text-violet-300 font-medium text-sm">{preview.type}</span>
                <span className="text-slate-400 text-xs">{preview.authority} · {preview.profile}</span>
              </div>
              {sunAddr && (
                <p className="text-slate-400 text-xs font-mono mt-2">
                  ☉ {sunAddr.gate}.{sunAddr.line}.{sunAddr.color}.{sunAddr.tone}.{sunAddr.base}
                  {" · "}{sunAddr.degrees}°{String(sunAddr.minutes).padStart(2, "0")}'{String(sunAddr.seconds).padStart(2, "0")}"
                  {sunAddr.house ? ` · H${sunAddr.house}` : ""}
                </p>
              )}
              <p className="text-slate-500 text-[11px] mt-1">
                13 + 13 + 26×3 activations across 5 dimensions
                {preview.houses ? " · Placidus houses" : ""}
              </p>
            </div>
          )}

          {/* Spawn */}
          <button
            onClick={handleSpawn}
            disabled={!parsed}
            className={`w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-[0.98] ${
              parsed
                ? "bg-gradient-to-r from-violet-600 to-cyan-600 text-white shadow-lg shadow-violet-900/40"
                : "bg-slate-800 text-slate-600 cursor-not-allowed"
            }`}
          >
            {parsed ? "Spawn Agent" : "Enter valid birth data"}
          </button>
        </div>
      </div>
    </div>
  );
}
