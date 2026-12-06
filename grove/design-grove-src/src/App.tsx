import { Suspense, useState, useCallback } from "react";
import { Canvas } from "@react-three/fiber";
import { VillageScene } from "./game/world/VillageScene";
import { useGameState } from "./game/state";
import { AgentCard } from "./components/AgentCard";
import { HUD } from "./components/HUD";
import { FaceCapture, type FaceAdjustments } from "./components/FaceCapture";
import { Loader2 } from "lucide-react";

function LoadingScreen() {
  return (
    <div className="absolute inset-0 bg-slate-950 flex flex-col items-center justify-center z-50">
      <Loader2 className="w-10 h-10 text-cyan-400 animate-spin mb-4" />
      <h2 className="text-white text-xl font-semibold">Design Grove</h2>
      <p className="text-slate-400 text-sm mt-2">Initializing deterministic substrate...</p>
    </div>
  );
}

export default function App() {
  const game = useGameState();
  const [isLoaded, setIsLoaded] = useState(false);
  const [showFaceCapture, setShowFaceCapture] = useState(false);
  const [faceTextureUrl, setFaceTextureUrl] = useState<string | null>(null);
  const [faceAdjustments, setFaceAdjustments] = useState<FaceAdjustments>({ offsetX: 0, offsetY: 0, scale: 1, rotation: 0 });

  const handleLoaded = useCallback(() => {
    setIsLoaded(true);
  }, []);

  const handleFaceCaptureComplete = useCallback((url: string, adj: FaceAdjustments) => {
    setFaceTextureUrl(url);
    setFaceAdjustments(adj);
    setShowFaceCapture(false);
  }, []);

  const handleOpenFaceCapture = useCallback(() => {
    setShowFaceCapture(true);
  }, []);

  return (
    <div className="w-full h-screen bg-slate-950 relative overflow-hidden">
      {!isLoaded && <LoadingScreen />}

      <Canvas
        shadows
        camera={{ position: [12, 10, 12], fov: 50 }}
        onCreated={handleLoaded}
        className="touch-none"
      >
        <Suspense fallback={null}>
          <VillageScene
            agents={game.agents}
            timeOfDay={game.timeOfDay}
            selectedAgentId={game.selectedAgentId}
            onSelectAgent={game.selectAgent}
            cameraMode={game.cameraMode}
            faceTextureUrl={faceTextureUrl}
            faceAdjustments={faceAdjustments}
          />
        </Suspense>
      </Canvas>

      <HUD
        timeOfDay={game.timeOfDay}
        day={game.day}
        agentCount={game.agents.length}
        isPaused={game.isPaused}
        speed={game.speed}
        onTogglePause={game.togglePause}
        onSpeedChange={game.setGameSpeed}
        onToggleCamera={game.toggleCamera}
        cameraMode={game.cameraMode}
      />

      {game.selectedAgent && (
        <AgentCard
          agent={game.selectedAgent}
          onClose={() => game.selectAgent(null)}
          onCustomize={handleOpenFaceCapture}
        />
      )}

      {showFaceCapture && (
        <FaceCapture
          onComplete={handleFaceCaptureComplete}
          onCancel={() => setShowFaceCapture(false)}
        />
      )}

      <div className="absolute top-16 left-4 pointer-events-none">
        <h1 className="text-white/20 text-2xl font-bold tracking-tight">Design Grove</h1>
        <p className="text-white/10 text-xs">r2.2 · 4-Chart Humanoid</p>
      </div>
    </div>
  );
}
