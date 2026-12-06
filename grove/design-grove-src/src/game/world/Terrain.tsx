import { useRef, useMemo } from "react";
import * as THREE from "three";

export function Terrain({ size = 60 }: { size?: number }) {
  const meshRef = useRef<THREE.Mesh>(null);

  const geometry = useMemo(() => {
    const geo = new THREE.PlaneGeometry(size, size, 32, 32);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      // Gentle rolling hills
      const z = Math.sin(x * 0.1) * 0.5 + Math.cos(y * 0.1) * 0.5 + Math.sin(x * 0.3 + y * 0.2) * 0.2;
      pos.setZ(i, z);
    }
    geo.computeVertexNormals();
    return geo;
  }, [size]);

  return (
    <mesh ref={meshRef} geometry={geometry} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <meshStandardMaterial color="#5a7a5a" roughness={0.9} />
    </mesh>
  );
}

export function Trees({ count = 30, range = 25 }: { count?: number; range?: number }) {
  const trees = useMemo(() => {
    const items: { x: number; z: number; scale: number; color: string }[] = [];
    const colors = ["#3d6b3d", "#4a7a4a", "#2f5f2f", "#5a8a5a"];
    for (let i = 0; i < count; i++) {
      const angle = (i / count) * Math.PI * 2 + Math.random() * 0.5;
      const dist = 5 + Math.random() * (range - 5);
      items.push({
        x: Math.cos(angle) * dist,
        z: Math.sin(angle) * dist,
        scale: 0.8 + Math.random() * 0.6,
        color: colors[Math.floor(Math.random() * colors.length)],
      });
    }
    return items;
  }, [count, range]);

  return (
    <group>
      {trees.map((t, i) => (
        <group key={i} position={[t.x, 0, t.z]} scale={t.scale}>
          {/* Trunk */}
          <mesh position={[0, 0.5, 0]} castShadow>
            <cylinderGeometry args={[0.1, 0.15, 1, 6]} />
            <meshStandardMaterial color="#5c4033" roughness={0.95} />
          </mesh>
          {/* Foliage */}
          <mesh position={[0, 1.5, 0]} castShadow>
            <coneGeometry args={[0.6, 1.5, 6]} />
            <meshStandardMaterial color={t.color} roughness={0.8} />
          </mesh>
          <mesh position={[0, 2.2, 0]} castShadow>
            <coneGeometry args={[0.4, 1.2, 6]} />
            <meshStandardMaterial color={t.color} roughness={0.8} />
          </mesh>
        </group>
      ))}
    </group>
  );
}

export function Rocks({ count = 15 }: { count?: number }) {
  const rocks = useMemo(() => {
    const items: { x: number; z: number; scale: number; rot: number }[] = [];
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const dist = 3 + Math.random() * 22;
      items.push({
        x: Math.cos(angle) * dist,
        z: Math.sin(angle) * dist,
        scale: 0.3 + Math.random() * 0.5,
        rot: Math.random() * Math.PI,
      });
    }
    return items;
  }, [count]);

  return (
    <group>
      {rocks.map((r, i) => (
        <mesh key={i} position={[r.x, 0.2, r.z]} rotation={[0, r.rot, 0]} scale={r.scale} castShadow receiveShadow>
          <dodecahedronGeometry args={[0.4, 0]} />
          <meshStandardMaterial color="#7a7a7a" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
}
