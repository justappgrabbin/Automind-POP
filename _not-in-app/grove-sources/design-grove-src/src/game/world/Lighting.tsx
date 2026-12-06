import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import * as THREE from "three";

interface LightingProps {
  timeOfDay?: number; // 0-1, 0=dawn, 0.5=noon, 1=dusk
}

export function Lighting({ timeOfDay = 0.3 }: LightingProps) {
  const sunRef = useRef<THREE.DirectionalLight>(null);
  const ambientRef = useRef<THREE.AmbientLight>(null);

  useFrame(() => {
    if (sunRef.current) {
      const angle = (timeOfDay - 0.5) * Math.PI;
      sunRef.current.position.set(
        Math.sin(angle) * 20,
        Math.cos(angle) * 20 + 5,
        10
      );
      const intensity = Math.max(0.2, Math.cos(angle) * 1.2);
      sunRef.current.intensity = intensity;

      // Color shift: warm at dawn/dusk, cool at noon
      const t = Math.abs(timeOfDay - 0.5) * 2; // 0 at noon, 1 at dawn/dusk
      const color = new THREE.Color();
      color.lerpColors(
        new THREE.Color("#fff5e6"), // warm
        new THREE.Color("#e6f0ff"), // cool
        1 - t
      );
      sunRef.current.color = color;
    }
    if (ambientRef.current) {
      ambientRef.current.intensity = 0.3 + Math.max(0, Math.cos((timeOfDay - 0.5) * Math.PI)) * 0.3;
    }
  });

  return (
    <>
      <ambientLight ref={ambientRef} color="#b0c4de" intensity={0.4} />
      <directionalLight
        ref={sunRef}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-camera-far={50}
        shadow-camera-left={-20}
        shadow-camera-right={20}
        shadow-camera-top={20}
        shadow-camera-bottom={-20}
      />
      <hemisphereLight
        color="#87ceeb"
        groundColor="#5a7a5a"
        intensity={0.3}
      />
    </>
  );
}
