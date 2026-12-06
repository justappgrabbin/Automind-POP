import { useRef, useMemo, useEffect, useState } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";
import type { Agent } from "../agents/agent";
import type { FaceAdjustments } from "../../components/FaceCapture";

interface AgentAvatarProps {
  agent: Agent;
  isSelected?: boolean;
  onClick?: () => void;
  faceTextureUrl?: string | null;
  faceAdjustments?: FaceAdjustments;
}

// Attractive humanoid color palette
const SKIN_TONES = ["#f5d5c8", "#e8c4a8", "#d4a373", "#b08968", "#8d6e63", "#5d4037"];
const HAIR_COLORS = ["#2c1810", "#4a3728", "#8b6914", "#b87333", "#d4a574", "#1a1a2e", "#16213e", "#e94560"];
const OUTFIT_COLORS = ["#7c6fae", "#5a9e9e", "#d4a574", "#c44d4d", "#e8c547", "#8b7cb3", "#2d6a4f", "#e76f51"];

function loadTexture(url: string): Promise<THREE.Texture> {
  return new Promise((resolve, reject) => {
    new THREE.TextureLoader().load(url, resolve, undefined, reject);
  });
}

export function AgentAvatar({ agent, isSelected = false, onClick, faceTextureUrl, faceAdjustments }: AgentAvatarProps) {
  const groupRef = useRef<THREE.Group>(null);
  const glowRef = useRef<THREE.Mesh>(null);
  const headRef = useRef<THREE.Mesh>(null);
  const [faceTexture, setFaceTexture] = useState<THREE.Texture | null>(null);

  // Load face texture when URL changes
  useEffect(() => {
    if (!faceTextureUrl) {
      setFaceTexture(null);
      return;
    }
    let cancelled = false;
    loadTexture(faceTextureUrl).then(tex => {
      if (!cancelled) {
        tex.colorSpace = THREE.SRGBColorSpace;
        setFaceTexture(tex);
      }
    }).catch(() => setFaceTexture(null));
    return () => { cancelled = true; };
  }, [faceTextureUrl]);

  // Apply face texture to head with adjustments
  useEffect(() => {
    if (!headRef.current) return;
    const material = headRef.current.material as THREE.MeshStandardMaterial;

    if (faceTexture) {
      const tex = faceTexture.clone();
      tex.needsUpdate = true;
      if (faceAdjustments) {
        tex.offset.set(0.5 + faceAdjustments.offsetX * 0.5, 0.5 + faceAdjustments.offsetY * 0.5);
        tex.repeat.set(faceAdjustments.scale, faceAdjustments.scale);
        tex.center.set(0.5, 0.5);
        tex.rotation = (faceAdjustments.rotation * Math.PI) / 180;
      }
      material.map = tex;
      material.color.set("#ffffff");
      material.needsUpdate = true;
    } else {
      material.map = null;
      material.color.set(appearance.skinTone);
      material.needsUpdate = true;
    }
  }, [faceTexture, faceAdjustments]);

  // Deterministic appearance from seed
  const appearance = useMemo(() => {
    const seed = agent.id + agent.name;
    let hash = 0;
    for (let i = 0; i < seed.length; i++) {
      hash = ((hash << 5) - hash + seed.charCodeAt(i)) | 0;
    }
    const h = Math.abs(hash);
    return {
      skinTone: SKIN_TONES[h % SKIN_TONES.length],
      hairColor: HAIR_COLORS[(h >> 4) % HAIR_COLORS.length],
      outfitColor: OUTFIT_COLORS[(h >> 8) % OUTFIT_COLORS.length],
      height: 1.6 + ((h >> 12) % 40) / 100,
      build: 0.8 + ((h >> 16) % 40) / 100,
    };
  }, [agent.id, agent.name]);

  useFrame(() => {
    if (groupRef.current) {
      const bob = Math.sin(Date.now() * 0.002 + agent.position[0]) * 0.03 * agent.state.energy;
      groupRef.current.position.y = agent.position[1] + bob;
      groupRef.current.position.x = agent.position[0];
      groupRef.current.position.z = agent.position[2];
      groupRef.current.rotation.y = agent.rotation;
    }
    if (glowRef.current) {
      const pulse = 0.9 + Math.sin(Date.now() * 0.002) * 0.1;
      glowRef.current.scale.setScalar(pulse);
      const mat = glowRef.current.material as THREE.MeshBasicMaterial;
      mat.opacity = isSelected ? 0.15 : 0;
    }
  });

  return (
    <group ref={groupRef} onClick={(e) => { e.stopPropagation(); onClick?.(); }}>
      {/* Selection glow — subtle, only when selected */}
      {isSelected && (
        <mesh ref={glowRef} position={[0, 0.9, 0]}>
          <sphereGeometry args={[0.5, 16, 16]} />
          <meshBasicMaterial color="#ffffff" transparent opacity={0.1} />
        </mesh>
      )}

      <group scale={[appearance.build, appearance.height, appearance.build]}>
        {/* Legs */}
        <mesh position={[0, 0.35, 0]} castShadow>
          <capsuleGeometry args={[0.14, 0.5, 4, 8]} />
          <meshStandardMaterial color={appearance.outfitColor} roughness={0.7} />
        </mesh>

        {/* Torso */}
        <mesh position={[0, 0.95, 0]} castShadow>
          <capsuleGeometry args={[0.18, 0.6, 4, 8]} />
          <meshStandardMaterial color={appearance.outfitColor} roughness={0.6} />
        </mesh>

        {/* Chest/Shoulders */}
        <mesh position={[0, 1.35, 0]} castShadow>
          <sphereGeometry args={[0.16, 8, 8]} />
          <meshStandardMaterial color={appearance.skinTone} roughness={0.5} />
        </mesh>

        {/* Neck */}
        <mesh position={[0, 1.48, 0]}>
          <cylinderGeometry args={[0.06, 0.06, 0.12, 8]} />
          <meshStandardMaterial color={appearance.skinTone} roughness={0.5} />
        </mesh>

        {/* Head — with optional face texture */}
        <mesh ref={headRef} position={[0, 1.65, 0]} castShadow>
          <sphereGeometry args={[0.16, 24, 24]} />
          <meshStandardMaterial
            color={faceTexture ? "#ffffff" : appearance.skinTone}
            roughness={0.4}
            map={faceTexture}
          />
        </mesh>

        {/* Hair */}
        {!faceTexture && (
          <mesh position={[0, 1.72, 0]} castShadow>
            <sphereGeometry args={[0.17, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.6]} />
            <meshStandardMaterial color={appearance.hairColor} roughness={0.8} />
          </mesh>
        )}
        {faceTexture && (
          <mesh position={[0, 1.72, -0.02]} castShadow>
            <sphereGeometry args={[0.17, 8, 6, 0, Math.PI * 2, 0, Math.PI * 0.4]} />
            <meshStandardMaterial color={appearance.hairColor} roughness={0.8} transparent opacity={0.9} />
          </mesh>
        )}

        {/* Arms */}
        <mesh position={[0.22, 1.25, 0]} rotation={[0, 0, -0.2]} castShadow>
          <capsuleGeometry args={[0.06, 0.45, 4, 8]} />
          <meshStandardMaterial color={appearance.outfitColor} roughness={0.7} />
        </mesh>
        <mesh position={[-0.22, 1.25, 0]} rotation={[0, 0, 0.2]} castShadow>
          <capsuleGeometry args={[0.06, 0.45, 4, 8]} />
          <meshStandardMaterial color={appearance.outfitColor} roughness={0.7} />
        </mesh>

        {/* Hands */}
        <mesh position={[0.28, 0.9, 0]}>
          <sphereGeometry args={[0.05, 6, 6]} />
          <meshStandardMaterial color={appearance.skinTone} roughness={0.5} />
        </mesh>
        <mesh position={[-0.28, 0.9, 0]}>
          <sphereGeometry args={[0.05, 6, 6]} />
          <meshStandardMaterial color={appearance.skinTone} roughness={0.5} />
        </mesh>
      </group>
    </group>
  );
}
