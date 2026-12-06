import { X, Hammer, Store, Link2, Gem } from "lucide-react";
import type { WorkItem } from "../game/universe/ingest";

interface StructureCardProps {
  item: WorkItem;
  onClose: () => void;
}

const CLASS_META: Record<string, { label: string; icon: React.ReactNode; color: string }> = {
  project: { label: "Project", icon: <Hammer className="w-4 h-4" />, color: "text-amber-400" },
  business: { label: "Business", icon: <Store className="w-4 h-4" />, color: "text-teal-400" },
  connection: { label: "Connection", icon: <Link2 className="w-4 h-4" />, color: "text-violet-400" },
  artifact: { label: "Artifact", icon: <Gem className="w-4 h-4" />, color: "text-purple-300" },
};

export function StructureCard({ item, onClose }: StructureCardProps) {
  const meta = CLASS_META[item.workClass];
  const pct = Math.round(item.completion * 100);

  return (
    <div className="absolute top-4 left-4 w-72 max-w-[85vw] bg-slate-900/95 backdrop-blur-md border border-slate-700 rounded-2xl shadow-2xl overflow-hidden z-50 max-h-[80vh] overflow-y-auto">
      <div className="flex items-center justify-between p-4 border-b border-slate-700">
        <div className="flex items-center gap-2">
          <span className={meta.color}>{meta.icon}</span>
          <div>
            <h3 className="text-white font-semibold text-sm">{item.name}</h3>
            <p className="text-slate-500 text-[11px]">{meta.label} · day {item.createdDay}{item.overridden ? " · class chosen by you" : ""}</p>
          </div>
        </div>
        <button onClick={onClose} className="w-7 h-7 flex items-center justify-center rounded-full hover:bg-slate-700 transition-colors">
          <X className="w-4 h-4 text-slate-400" />
        </button>
      </div>

      {item.workClass === "project" && (
        <div className="p-4 border-b border-slate-800">
          <div className="flex items-center justify-between text-xs mb-1">
            <span className="text-slate-400">Completion</span>
            <span className="text-amber-300 font-mono">{pct}%</span>
          </div>
          <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-amber-500 to-amber-300 transition-all"
              style={{ width: `${pct}%` }}
            />
          </div>
          <p className="text-slate-500 text-[11px] mt-2">
            {pct >= 100 ? "Finished — standing architecture now." : "Your agent works this when it's at the site. Defined motors in its chart speed the build."}
          </p>
        </div>
      )}

      <div className="p-4 space-y-2">
        <p className="text-slate-600 text-[10px] uppercase tracking-wider">Digest</p>
        <p className="text-slate-400 text-xs">
          {item.digest.wordCount} words · {item.digest.sectionCount} sections
          {item.digest.urls.length > 0 && ` · ${item.digest.urls.length} links`}
          {item.digest.emails.length > 0 && ` · ${item.digest.emails.length} contacts`}
        </p>
        {item.digest.topTerms.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {item.digest.topTerms.slice(0, 8).map(([t, n]) => (
              <span key={t} className="text-[10px] text-slate-400 bg-slate-800 rounded-full px-2 py-0.5">
                {t} <span className="text-slate-600">×{n}</span>
              </span>
            ))}
          </div>
        )}
        {item.digest.entities.length > 0 && (
          <p className="text-slate-500 text-[11px]">
            <span className="text-slate-600">entities: </span>
            {item.digest.entities.join(", ")}
          </p>
        )}
        <div className="border-t border-slate-800 pt-2 mt-1">
          <p className="text-slate-600 text-[10px] uppercase tracking-wider mb-1">Classification trace</p>
          {item.trace.map((t, i) => (
            <p key={i} className="text-slate-500 text-[10px] font-mono leading-snug">· {t}</p>
          ))}
        </div>
      </div>
    </div>
  );
}
