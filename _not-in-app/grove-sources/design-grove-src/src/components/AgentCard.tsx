import type { Agent } from "../game/agents/agent";
import { X, Zap, Heart, Brain, Eye, Users, Compass, Target, Activity, TrendingUp, Globe } from "lucide-react";

interface AgentCardProps {
  agent: Agent;
  onClose: () => void;
  onCustomize?: () => void;
}

const CIRCUIT_COLORS: Record<string, string> = {
  Understanding: "bg-violet-500",
  Knowing: "bg-teal-500",
  Sensing: "bg-amber-500",
  Ego: "bg-red-500",
  Integration: "bg-yellow-500",
  Centering: "bg-purple-500",
};

const CHART_META: Record<string, { icon: React.ReactNode; label: string; dimension: string; color: string }> = {
  individuality: { icon: <Compass className="w-4 h-4" />, label: "Individuality", dimension: "Where", color: "text-violet-400" },
  ego: { icon: <Target className="w-4 h-4" />, label: "Ego", dimension: "Why", color: "text-red-400" },
  being: { icon: <Activity className="w-4 h-4" />, label: "Being", dimension: "When", color: "text-amber-400" },
  evolution: { icon: <TrendingUp className="w-4 h-4" />, label: "Evolution", dimension: "What", color: "text-teal-400" },
  personality: { icon: <Globe className="w-4 h-4" />, label: "Personality", dimension: "Who", color: "text-cyan-400" },
};

export function AgentCard({ agent, onClose, onCustomize }: AgentCardProps) {
  const { chart, state } = agent;
  const traits = state.traits;

  const charts = [
    { key: "individuality", data: chart.individuality },
    { key: "ego", data: chart.ego },
    { key: "being", data: chart.being },
    { key: "evolution", data: chart.evolution },
    { key: "personality", data: chart.personality },
  ];

  return (
    <div className="absolute top-4 right-4 w-80 max-w-[90vw] bg-slate-900/95 backdrop-blur-md border border-slate-700 rounded-2xl shadow-2xl overflow-hidden z-50 max-h-[85vh] overflow-y-auto">
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-slate-700">
        <div className="flex items-center gap-3">
          <div
            className="w-10 h-10 rounded-full flex items-center justify-center text-white font-bold"
            style={{ backgroundColor: agent.color }}
          >
            {agent.name[0]}
          </div>
          <div>
            <h3 className="text-white font-semibold text-lg">{agent.name}</h3>
            <p className="text-slate-400 text-xs">{chart.type} · {chart.authority}</p>
          </div>
        </div>
        <button
          onClick={onClose}
          className="w-8 h-8 flex items-center justify-center rounded-full hover:bg-slate-700 transition-colors"
        >
          <X className="w-5 h-5 text-slate-400" />
        </button>
      </div>

      {/* 4-Charts + Personality */}
      <div className="p-4 border-b border-slate-700">
        <h4 className="text-slate-300 text-sm font-medium mb-3">Chart System</h4>
        <div className="space-y-2">
          {charts.map(({ key, data }) => {
            const meta = CHART_META[key];
            return (
              <div key={key} className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2">
                  <span className={meta.color}>{meta.icon}</span>
                  <span className="text-slate-300">{meta.label}</span>
                  <span className="text-slate-500 text-xs">{meta.dimension}</span>
                </div>
                <div className="text-right">
                  <span className="text-slate-400 text-xs">{data.gates.length} gates</span>
                  <span className="text-slate-600 text-xs mx-1">·</span>
                  <span className="text-slate-400 text-xs">{data.definedChannels.length} ch</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Personality Bodygraph */}
      <div className="p-4 border-b border-slate-700">
        <h4 className="text-slate-300 text-sm font-medium mb-3">Personality Bodygraph</h4>
        <div className="grid grid-cols-3 gap-2">
          {chart.personality.centers.map(center => (
            <div
              key={center.name}
              className={`p-2 rounded-lg text-center text-xs ${
                center.defined
                  ? `${CIRCUIT_COLORS[center.name] || "bg-slate-600"} text-white`
                  : "bg-slate-800 text-slate-500 border border-slate-700"
              }`}
            >
              <div className="font-semibold">{center.name}</div>
              <div className="opacity-75">{center.gates.length} gates</div>
            </div>
          ))}
        </div>
      </div>

      {/* 4-Chart Traits */}
      <div className="p-4 border-b border-slate-700 space-y-3">
        <h4 className="text-slate-300 text-sm font-medium">4-Dimensional Traits</h4>
        <TraitBar label="Individuality" value={traits.individualityDrive} icon={<Compass className="w-4 h-4" />} color="text-violet-400" />
        <TraitBar label="Ego Will" value={traits.egoWill} icon={<Target className="w-4 h-4" />} color="text-red-400" />
        <TraitBar label="Being Presence" value={traits.beingPresence} icon={<Activity className="w-4 h-4" />} color="text-amber-400" />
        <TraitBar label="Evolution Growth" value={traits.evolutionGrowth} icon={<TrendingUp className="w-4 h-4" />} color="text-teal-400" />
      </div>

      {/* Core Traits */}
      <div className="p-4 border-b border-slate-700 space-y-3">
        <h4 className="text-slate-300 text-sm font-medium">Personality Traits</h4>
        <TraitBar label="Energy" value={traits.energyLevel} icon={<Zap className="w-4 h-4" />} color="text-yellow-400" />
        <TraitBar label="Emotion" value={traits.emotionalDepth} icon={<Heart className="w-4 h-4" />} color="text-orange-400" />
        <TraitBar label="Intuition" value={traits.intuitionStrength} icon={<Eye className="w-4 h-4" />} color="text-green-400" />
        <TraitBar label="Willpower" value={traits.willpower} icon={<Brain className="w-4 h-4" />} color="text-red-400" />
        <TraitBar label="Social" value={traits.socialOrientation} icon={<Users className="w-4 h-4" />} color="text-blue-400" />
      </div>

      {/* Strategy & Authority */}
      <div className="p-4 border-b border-slate-700 space-y-3">
        <div>
          <span className="text-slate-400 text-xs uppercase tracking-wider">Strategy</span>
          <p className="text-slate-200 text-sm mt-1">{traits.strategy}</p>
        </div>
        <div>
          <span className="text-slate-400 text-xs uppercase tracking-wider">Authority</span>
          <p className="text-slate-200 text-sm mt-1">{traits.decisionStyle}</p>
        </div>
        <div>
          <span className="text-slate-400 text-xs uppercase tracking-wider">Profile</span>
          <p className="text-slate-200 text-sm mt-1">{traits.rolePattern}</p>
        </div>
      </div>

      {/* Current State */}
      <div className="p-4 space-y-2">
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Action</span>
          <span className="text-cyan-400 capitalize">{state.currentAction}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Energy</span>
          <span className={state.energy > 0.5 ? "text-green-400" : "text-red-400"}>
            {Math.round(state.energy * 100)}%
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Mood</span>
          <span className={state.mood > 0 ? "text-green-400" : state.mood < 0 ? "text-red-400" : "text-slate-400"}>
            {state.mood > 0.2 ? "Good" : state.mood < -0.2 ? "Low" : "Neutral"}
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Stress</span>
          <span className={state.stress < 0.3 ? "text-green-400" : state.stress < 0.6 ? "text-yellow-400" : "text-red-400"}>
            {Math.round(state.stress * 100)}%
          </span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Channels</span>
          <span className="text-violet-400">{chart.definedChannels.length}</span>
        </div>
        <div className="flex justify-between text-sm">
          <span className="text-slate-400">Definition</span>
          <span className="text-slate-200 capitalize">{chart.definition}</span>
        </div>
      </div>

      {/* Customize button */}
      {onCustomize && (
        <div className="p-4 border-t border-slate-700">
          <button
            onClick={onCustomize}
            className="w-full py-3 bg-violet-600 hover:bg-violet-500 text-white rounded-xl font-medium transition-colors"
          >
            Customize Appearance
          </button>
        </div>
      )}
    </div>
  );
}

function TraitBar({ label, value, icon, color }: { label: string; value: number; icon: React.ReactNode; color: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className={`${color} w-5 flex justify-center`}>{icon}</div>
      <div className="flex-1">
        <div className="flex justify-between text-xs mb-1">
          <span className="text-slate-400">{label}</span>
          <span className="text-slate-300">{Math.round(value * 100)}%</span>
        </div>
        <div className="h-1.5 bg-slate-700 rounded-full overflow-hidden">
          <div
            className="h-full bg-gradient-to-r from-cyan-500 to-violet-500 rounded-full transition-all"
            style={{ width: `${value * 100}%` }}
          />
        </div>
      </div>
    </div>
  );
}
