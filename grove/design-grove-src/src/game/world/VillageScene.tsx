import { useRef, useCallback } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import * as THREE from "three";
import type { Agent } from "../agents/agent";
import type { FaceAdjustments } from "../../components/FaceCapture";
import { Terrain, Trees, Rocks } from "./Terrain";
import { Village } from "./Buildings";
import { AgentAvatar } from "./AgentAvatar";
import { Lighting } from "./Lighting";

interface VillageSceneProps {
  agents: Agent[];
  timeOfDay: number;
  selectedAgentId: string | null;
  onSelectAgent: (id: string | null) => void;
  cameraMode: "orbit" | "follow";
  faceTextureUrl?: string | null;
  faceAdjustments?: FaceAdjustments;
}

export function VillageScene({
  agents,
  timeOfDay,
  selectedAgentId,
  onSelectAgent,
  cameraMode,
  faceTextureUrl,
  faceAdjustments,
}: VillageSceneProps) {
  const controlsRef = useRef<any>(null);
  const { camera } = useThree();

  useFrame(() => {
    if (cameraMode === "follow" && selectedAgentId) {
      const agent = agents.find(a => a.id === selectedAgentId);
      if (agent) {
        const target = new THREE.Vector3(agent.position[0], agent.position[1] + 2, agent.position[2]);
        camera.position.lerp(target.clone().add(new THREE.Vector3(0, 4, 6)), 0.05);
        camera.lookAt(target);
      }
    }
  });

  const handleBackgroundClick = useCallback(() => {
    onSelectAgent(null);
  }, [onSelectAgent]);

  return (
    <>
      <Lighting timeOfDay={timeOfDay} />

      {cameraMode === "orbit" && (
        <OrbitControls
          ref={controlsRef}
          maxPolarAngle={Math.PI / 2.2}
          minDistance={5}
          maxDistance={40}
          enablePan={true}
          target={[0, 0, 0]}
        />
      )}

      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.1, 0]} onClick={handleBackgroundClick}>
        <planeGeometry args={[100, 100]} />
        <meshBasicMaterial transparent opacity={0} />
      </mesh>

      <Terrain size={60} />
      <Trees count={40} range={25} />
      <Rocks count={20} />
      <Village />

      {agents.map(agent => (
        <AgentAvatar
          key={agent.id}
          agent={agent}
          isSelected={agent.id === selectedAgentId}
          onClick={() => onSelectAgent(agent.id === selectedAgentId ? null : agent.id)}
          faceTextureUrl={agent.id === selectedAgentId ? faceTextureUrl : null}
          faceAdjustments={faceAdjustments}
        />
      ))}

      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.05, 0]} receiveShadow>
        <planeGeometry args={[60, 60]} />
        <shadowMaterial opacity={0.3} />
      </mesh>
    </>
  );
}
