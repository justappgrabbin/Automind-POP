import { useMemo, useRef, useState } from "react";
import { X, Upload, FileText, Hammer, Store, Link2, Gem } from "lucide-react";
import { digestContent, classifyDigest, type WorkClass } from "../game/universe/ingest";

interface UploadSheetProps {
  onUpload: (name: string, raw: string, override: WorkClass | null) => void;
  onCancel: () => void;
}

const CLASS_META: Record<WorkClass, { label: string; icon: React.ReactNode; hint: string }> = {
  project: { label: "Project", icon: <Hammer className="w-4 h-4" />, hint: "unfinished work — becomes a building that rises as your agent works it" },
  business: { label: "Business", icon: <Store className="w-4 h-4" />, hint: "value for others — becomes a storefront in your universe" },
  connection: { label: "Connection", icon: <Link2 className="w-4 h-4" />, hint: "a person or place — becomes a path outward" },
  artifact: { label: "Artifact", icon: <Gem className="w-4 h-4" />, hint: "knowledge / raw material — becomes a crystal you can draw on" },
};

export function UploadSheet({ onUpload, onCancel }: UploadSheetProps) {
  const [name, setName] = useState("");
  const [raw, setRaw] = useState("");
  const [override, setOverride] = useState<WorkClass | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  // Live classification preview with the rule trace visible
  const analysis = useMemo(() => {
    if (raw.trim().length < 10) return null;
    const digest = digestContent(raw);
    return { digest, result: classifyDigest(digest) };
  }, [raw]);

  const effectiveClass = override ?? analysis?.result.workClass ?? null;

  const handleFile = (f: File) => {
    const reader = new FileReader();
    reader.onload = () => {
      setRaw(String(reader.result ?? ""));
      if (!name) setName(f.name.replace(/\.[^.]+$/, ""));
    };
    reader.readAsText(f);
  };

  return (
    <div className="absolute inset-0 z-50 flex items-end justify-center bg-black/60 backdrop-blur-sm" onClick={onCancel}>
      <div
        className="w-full max-w-md bg-slate-900 border-t border-slate-700 rounded-t-3xl max-h-[88vh] overflow-y-auto"
        onClick={e => e.stopPropagation()}
      >
        <div className="sticky top-0 bg-slate-900 pt-3 pb-2 px-5 border-b border-slate-800 z-10">
          <div className="w-10 h-1 bg-slate-600 rounded-full mx-auto mb-3" />
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Upload className="w-5 h-5 text-cyan-400" />
              <h3 className="text-white font-semibold text-lg">Add to Your Universe</h3>
            </div>
            <button onClick={onCancel} className="w-8 h-8 flex items-center justify-center rounded-full hover:bg-slate-700 transition-colors">
              <X className="w-5 h-5 text-slate-400" />
            </button>
          </div>
          <p className="text-slate-500 text-xs mt-1">
            Whatever you're working on — it becomes a place here.
          </p>
        </div>

        <div className="p-5 space-y-4">
          <label className="block">
            <span className="text-slate-400 text-xs uppercase tracking-wider">Name</span>
            <input
              type="text"
              value={name}
              onChange={e => setName(e.target.value)}
              placeholder="e.g. Pharmasee protocol, ChannelMap spec…"
              className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-cyan-500"
            />
          </label>

          {/* File pick */}
          <button
            onClick={() => fileRef.current?.click()}
            className="w-full py-3 border border-dashed border-slate-600 rounded-xl text-slate-400 text-sm flex items-center justify-center gap-2 hover:border-cyan-500 hover:text-cyan-300 transition-colors"
          >
            <FileText className="w-4 h-4" />
            {raw ? "Replace file" : "Choose a text file (md, txt, csv, json, code)"}
          </button>
          <input
            ref={fileRef}
            type="file"
            accept=".txt,.md,.markdown,.csv,.json,.ts,.tsx,.js,.py,.html,.css,.xml,.yaml,.yml,text/*"
            className="hidden"
            onChange={e => { const f = e.target.files?.[0]; if (f) handleFile(f); }}
          />

          {/* Or paste */}
          <label className="block">
            <span className="text-slate-400 text-xs uppercase tracking-wider">…or paste it</span>
            <textarea
              value={raw}
              onChange={e => setRaw(e.target.value)}
              rows={5}
              placeholder="Paste the thing you're working on"
              className="mt-1 w-full bg-slate-950 border border-slate-700 rounded-xl px-4 py-3 text-white text-sm focus:outline-none focus:border-cyan-500 resize-none"
            />
          </label>

          {/* Classification preview + trace */}
          {analysis && (
            <div className="bg-slate-950 border border-slate-800 rounded-xl p-4 space-y-3">
              <div className="flex items-center gap-2">
                <span className="text-cyan-300">{CLASS_META[(override ?? analysis.result.workClass)].icon}</span>
                <span className="text-white text-sm font-medium">
                  {CLASS_META[(override ?? analysis.result.workClass)].label}
                </span>
                {override && <span className="text-[10px] text-violet-300 border border-violet-700 rounded-full px-2 py-0.5">yours</span>}
              </div>
              <p className="text-slate-500 text-xs">{CLASS_META[(override ?? analysis.result.workClass)].hint}</p>
              <div className="border-t border-slate-800 pt-2">
                <p className="text-slate-600 text-[10px] uppercase tracking-wider mb-1">Why — the rule trace (nothing hidden)</p>
                {analysis.result.trace.map((t, i) => (
                  <p key={i} className="text-slate-500 text-[11px] font-mono leading-snug">· {t}</p>
                ))}
              </div>
              {analysis.digest.topTerms.length > 0 && (
                <p className="text-slate-500 text-[11px]">
                  <span className="text-slate-600">digested terms: </span>
                  {analysis.digest.topTerms.slice(0, 6).map(([t]) => t).join(", ")}
                </p>
              )}
              {/* Override */}
              <div className="flex gap-2 flex-wrap">
                {(Object.keys(CLASS_META) as WorkClass[]).map(c => (
                  <button
                    key={c}
                    onClick={() => setOverride(prev => (prev === c ? null : c))}
                    className={`px-3 py-1.5 rounded-full text-xs border flex items-center gap-1 transition-colors ${
                      effectiveClass === c
                        ? "border-cyan-400 text-cyan-300 bg-cyan-400/10"
                        : "border-slate-700 text-slate-500 hover:border-slate-500"
                    }`}
                  >
                    {CLASS_META[c].icon} {CLASS_META[c].label}
                  </button>
                ))}
              </div>
            </div>
          )}

          <button
            onClick={() => raw.trim().length >= 10 && onUpload(name.trim() || "Untitled work", raw, override)}
            disabled={raw.trim().length < 10}
            className={`w-full py-4 rounded-2xl font-semibold text-sm transition-all active:scale-[0.98] ${
              raw.trim().length >= 10
                ? "bg-gradient-to-r from-cyan-600 to-violet-600 text-white shadow-lg shadow-cyan-900/40"
                : "bg-slate-800 text-slate-600 cursor-not-allowed"
            }`}
          >
            {raw.trim().length >= 10 ? "Materialize" : "Add content first"}
          </button>
        </div>
      </div>
    </div>
  );
}
