import { useState } from "react";
import { X, Wand2 } from "lucide-react";
import { morphWorld, PRESET_INTENTS, type ThemeParams } from "../game/universe/morph";

interface MorphSheetProps {
  current: ThemeParams;
  onMorph: (intent: string) => void;
  onCancel: () => void;
}

export function MorphSheet({ current, onMorph, onCancel }: MorphSheetProps) {
  const [intent, setIntent] = useState("");
  const [preview, setPreview] = useState<ThemeParams | null>(null);

  const showPreview = (text: string) => {
    setIntent(text);
    setPreview(text.trim() ? morphWorld(text) : null);
  };

  const shown = preview ?? current;

  return (
    <div className="absolute inset-0 z-50 flex items-end justify-center bg-black/50" onClick={onCancel}>
      <div
        className="w-full max-w-md bg-slate-900 rounded-t-3xl p-5 pb-8 border-t border-violet-500/30"
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between mb-1">
          <h2 className="text-white text-lg font-semibold flex items-center gap-2">
            <Wand2 className="w-5 h-5 text-cyan-400" />
            Morph the world
          </h2>
          <button onClick={onCancel} className="p-2 text-slate-400 active:text-white">
            <X className="w-5 h-5" />
          </button>
        </div>
        <p className="text-slate-400 text-xs mb-4">
          Say what this place should be. Same words, same world — every time.
        </p>

        <input
          value={intent}
          onChange={e => showPreview(e.target.value)}
          placeholder="e.g. neon forest at midnight"
          className="w-full bg-slate-800 text-white rounded-xl px-4 py-3 text-sm border border-slate-700 focus:border-cyan-500 focus:outline-none mb-3"
          autoFocus
        />

        <div className="flex flex-wrap gap-2 mb-4">
          {PRESET_INTENTS.map(p => (
            <button
              key={p}
              onClick={() => showPreview(p)}
              className={`px-3 py-1.5 rounded-full text-xs border transition-colors ${
                intent === p
                  ? "bg-cyan-600/30 border-cyan-500 text-cyan-200"
                  : "bg-slate-800 border-slate-700 text-slate-300 active:bg-slate-700"
              }`}
            >
              {p}
            </button>
          ))}
        </div>

        {/* live preview swatch */}
        <div className="flex items-center gap-3 mb-4 bg-slate-800/60 rounded-xl p-3">
          <div
            className="w-12 h-12 rounded-lg border border-white/10"
            style={{ background: `linear-gradient(${shown.sky} 40%, ${shown.ground})` }}
          />
          <div>
            <p className="text-white text-sm font-medium">{shown.label}</p>
            <p className="text-slate-400 text-xs">
              {shown.treeCount} {shown.treeShape === "blob" ? "broadleaf" : "pine"} trees · {shown.rockCount} rocks
            </p>
          </div>
        </div>

        <button
          onClick={() => intent.trim() && onMorph(intent)}
          disabled={!intent.trim()}
          className="w-full py-3 rounded-xl bg-gradient-to-r from-violet-600 to-cyan-600 text-white font-semibold disabled:opacity-40 active:scale-98 transition-transform"
        >
          Become this world
        </button>
      </div>
    </div>
  );
}
