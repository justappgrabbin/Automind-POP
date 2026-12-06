import { Pause, Play, FastForward, Camera, Sun, Moon, Users, Clock } from "lucide-react";

interface HUDProps {
  timeOfDay: number;
  day: number;
  agentCount: number;
  isPaused: boolean;
  speed: number;
  onTogglePause: () => void;
  onSpeedChange: (speed: number) => void;
  onToggleCamera: () => void;
  cameraMode: string;
}

export function HUD({
  timeOfDay,
  day,
  agentCount,
  isPaused,
  speed,
  onTogglePause,
  onSpeedChange,
  onToggleCamera,
  cameraMode,
}: HUDProps) {
  const isDay = timeOfDay > 0.2 && timeOfDay < 0.8;
  const hours = Math.floor(timeOfDay * 24);
  const minutes = Math.floor((timeOfDay * 24 * 60) % 60);

  return (
    <>
      {/* Top bar */}
      <div className="absolute top-0 left-0 right-0 p-3 flex items-center justify-between z-40 pointer-events-none">
        <div className="flex items-center gap-3 pointer-events-auto">
          <div className="bg-slate-900/80 backdrop-blur-md border border-slate-700 rounded-xl px-3 py-2 flex items-center gap-2">
            {isDay ? (
              <Sun className="w-4 h-4 text-yellow-400" />
            ) : (
              <Moon className="w-4 h-4 text-blue-300" />
            )}
            <span className="text-white text-sm font-mono">
              {hours.toString().padStart(2, "0")}:{minutes.toString().padStart(2, "0")}
            </span>
          </div>
          <div className="bg-slate-900/80 backdrop-blur-md border border-slate-700 rounded-xl px-3 py-2 flex items-center gap-2">
            <Clock className="w-4 h-4 text-cyan-400" />
            <span className="text-white text-sm">Day {day}</span>
          </div>
        </div>

        <div className="bg-slate-900/80 backdrop-blur-md border border-slate-700 rounded-xl px-3 py-2 flex items-center gap-2 pointer-events-auto">
          <Users className="w-4 h-4 text-violet-400" />
          <span className="text-white text-sm">{agentCount} Agents</span>
        </div>
      </div>

      {/* Bottom controls - phone-first touch controls */}
      <div className="absolute bottom-0 left-0 right-0 p-4 z-40">
        <div className="flex items-center justify-center gap-3">
          {/* Pause/Play */}
          <button
            onClick={onTogglePause}
            className="w-12 h-12 bg-slate-900/90 backdrop-blur-md border border-slate-600 rounded-full flex items-center justify-center active:scale-95 transition-transform shadow-lg"
          >
            {isPaused ? (
              <Play className="w-5 h-5 text-cyan-400 fill-cyan-400" />
            ) : (
              <Pause className="w-5 h-5 text-cyan-400" />
            )}
          </button>

          {/* Speed controls */}
          <div className="bg-slate-900/90 backdrop-blur-md border border-slate-600 rounded-full flex items-center shadow-lg">
            {[0.5, 1, 2].map(s => (
              <button
                key={s}
                onClick={() => onSpeedChange(s)}
                className={`px-4 py-3 text-sm font-medium transition-colors ${
                  speed === s
                    ? "text-cyan-400"
                    : "text-slate-400 hover:text-white"
                } ${s === 0.5 ? "rounded-l-full" : ""} ${s === 2 ? "rounded-r-full" : ""}`}
              >
                {s === 0.5 ? "0.5x" : s === 1 ? "1x" : "2x"}
              </button>
            ))}
          </div>

          {/* Camera toggle */}
          <button
            onClick={onToggleCamera}
            className="w-12 h-12 bg-slate-900/90 backdrop-blur-md border border-slate-600 rounded-full flex items-center justify-center active:scale-95 transition-transform shadow-lg"
          >
            <Camera className="w-5 h-5 text-violet-400" />
          </button>

          {/* Fast forward */}
          <button
            onClick={() => onSpeedChange(speed === 4 ? 1 : 4)}
            className="w-12 h-12 bg-slate-900/90 backdrop-blur-md border border-slate-600 rounded-full flex items-center justify-center active:scale-95 transition-transform shadow-lg"
          >
            <FastForward className={`w-5 h-5 ${speed === 4 ? "text-cyan-400" : "text-slate-400"}`} />
          </button>
        </div>

        {/* Camera mode indicator */}
        <div className="text-center mt-2">
          <span className="text-xs text-slate-500 uppercase tracking-wider">
            {cameraMode === "follow" ? "Following Agent" : "Free Camera"}
          </span>
        </div>
      </div>
    </>
  );
}
