import { useMemo } from "react";

interface BuildingProps {
  position: [number, number, number];
  rotation?: number;
  color?: string;
  roofColor?: string;
  scale?: number;
}

export function House({ position, rotation = 0, color = "#c4a77d", roofColor = "#8b4513", scale = 1 }: BuildingProps) {
  return (
    <group position={position} rotation={[0, rotation, 0]} scale={scale}>
      {/* Base */}
      <mesh position={[0, 0.75, 0]} castShadow receiveShadow>
        <boxGeometry args={[2, 1.5, 1.8]} />
        <meshStandardMaterial color={color} roughness={0.85} />
      </mesh>
      {/* Roof */}
      <mesh position={[0, 1.75, 0]} castShadow rotation={[0, Math.PI / 4, 0]}>
        <coneGeometry args={[1.4, 1, 4]} />
        <meshStandardMaterial color={roofColor} roughness={0.9} />
      </mesh>
      {/* Door */}
      <mesh position={[0, 0.5, 0.91]}>
        <boxGeometry args={[0.4, 0.8, 0.05]} />
        <meshStandardMaterial color="#5c4033" roughness={0.9} />
      </mesh>
      {/* Window */}
      <mesh position={[0.5, 0.9, 0.91]}>
        <boxGeometry args={[0.3, 0.3, 0.05]} />
        <meshStandardMaterial color="#87ceeb" roughness={0.3} metalness={0.1} />
      </mesh>
      <mesh position={[-0.5, 0.9, 0.91]}>
        <boxGeometry args={[0.3, 0.3, 0.05]} />
        <meshStandardMaterial color="#87ceeb" roughness={0.3} metalness={0.1} />
      </mesh>
    </group>
  );
}

export function Barn({ position, rotation = 0, color = "#8b6914", scale = 1 }: BuildingProps) {
  return (
    <group position={position} rotation={[0, rotation, 0]} scale={scale}>
      <mesh position={[0, 1, 0]} castShadow receiveShadow>
        <boxGeometry args={[3, 2, 2]} />
        <meshStandardMaterial color={color} roughness={0.9} />
      </mesh>
      {/* Simple gable roof using two rotated boxes */}
      <mesh position={[0, 2.3, 0]} castShadow rotation={[0, 0, Math.PI / 4]}>
        <boxGeometry args={[0.1, 2.2, 2.1]} />
        <meshStandardMaterial color="#5c3a1e" roughness={0.9} />
      </mesh>
      <mesh position={[0, 2.3, 0]} castShadow rotation={[0, 0, -Math.PI / 4]}>
        <boxGeometry args={[0.1, 2.2, 2.1]} />
        <meshStandardMaterial color="#5c3a1e" roughness={0.9} />
      </mesh>
    </group>
  );
}

export function Well({ position }: { position: [number, number, number] }) {
  return (
    <group position={position}>
      <mesh position={[0, 0.4, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[0.5, 0.6, 0.8, 8]} />
        <meshStandardMaterial color="#7a7a7a" roughness={0.9} />
      </mesh>
      <mesh position={[0, 0.9, 0]}>
        <cylinderGeometry args={[0.55, 0.55, 0.05, 8]} />
        <meshStandardMaterial color="#5c3a1e" roughness={0.9} />
      </mesh>
      {/* Roof */}
      <mesh position={[0, 1.6, 0]} castShadow>
        <coneGeometry args={[0.7, 0.6, 4]} />
        <meshStandardMaterial color="#8b4513" roughness={0.9} />
      </mesh>
    </group>
  );
}

export function Village() {
  const houses = useMemo(() => [
    { pos: [0, 0, 0] as [number, number, number], rot: 0, color: "#c4a77d", roof: "#8b4513" },
    { pos: [4, 0, -2] as [number, number, number], rot: 0.3, color: "#d4b896", roof: "#6b3410" },
    { pos: [-3, 0, -3] as [number, number, number], rot: -0.4, color: "#b89a6a", roof: "#5c3a1e" },
    { pos: [2, 0, 3] as [number, number, number], rot: 0.8, color: "#c8b090", roof: "#7a4a2a" },
    { pos: [-4, 0, 2] as [number, number, number], rot: -0.2, color: "#d0c0a0", roof: "#8b4513" },
    { pos: [6, 0, 1] as [number, number, number], rot: 0.5, color: "#b8a078", roof: "#6b3410" },
  ], []);

  return (
    <group>
      {houses.map((h, i) => (
        <House key={i} position={h.pos} rotation={h.rot} color={h.color} roofColor={h.roof} />
      ))}
      <Barn position={[-7, 0, -5]} rotation={0.2} />
      <Well position={[1, 0, 1]} />
    </group>
  );
}
