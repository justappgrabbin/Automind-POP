import { useMemo } from "react";
import type { BuildDNA } from "./generative";

/**
 * Generative Building — renders architecture from chart-grown DNA.
 * The bodygraph became the blueprint; this is what it looks like.
 * `completion` (0–1) raises the structure floor by floor.
 */

interface GenerativeBuildingProps {
  dna: BuildDNA;
  completion?: number; // 0–1, fraction of floors raised
}

export function GenerativeBuilding({ dna, completion = 1 }: GenerativeBuildingProps) {
  const floorsToRaise = Math.max(1, Math.ceil(dna.floors * completion));

  const floors = useMemo(() => {
    const items: { y: number; h: number; size: number }[] = [];
    let y = 0;
    let size = 2.2;
    const floorH = 0.8;
    for (let i = 0; i < floorsToRaise; i++) {
      items.push({ y: y + floorH / 2, h: floorH, size });
      y += floorH;
      size *= dna.floorTaper;
    }
    return { items, topY: y, topSize: size };
  }, [dna, floorsToRaise]);

  const geometryFor = (size: number, h: number) => {
    if (dna.footprint === "round") return <cylinderGeometry args={[size / 2, size / 2, h, 12]} />;
    if (dna.footprint === "hex") return <cylinderGeometry args={[size / 2, size / 2, h, 6]} />;
    return <boxGeometry args={[size, h, size]} />;
  };

  // windows: deterministic ring positions per floor
  const windows = useMemo(() => {
    const out: { pos: [number, number, number]; rotY: number }[] = [];
    floors.items.forEach((f, fi) => {
      for (let w = 0; w < dna.windowsPerFloor; w++) {
        const angle = (w / dna.windowsPerFloor) * Math.PI * 2 + (dna.symmetry ? 0 : fi * 0.3);
        const r = f.size / 2 + 0.02;
        out.push({ pos: [Math.cos(angle) * r, f.y, Math.sin(angle) * r], rotY: -angle + Math.PI / 2 });
      }
    });
    return out;
  }, [floors, dna]);

  const ornaments = useMemo(() => {
    const out: { pos: [number, number, number]; s: number }[] = [];
    for (let i = 0; i < dna.ornaments; i++) {
      const angle = (i / Math.max(1, dna.ornaments)) * Math.PI * 2 + 0.7;
      const r = 1.6 + (i % 3) * 0.25;
      out.push({ pos: [Math.cos(angle) * r, 0.15, Math.sin(angle) * r], s: 0.12 + (i % 2) * 0.08 });
    }
    return out;
  }, [dna]);

  return (
    <group scale={dna.scale}>
      {/* foundation */}
      <mesh position={[0, 0.08, 0]} receiveShadow>
        <cylinderGeometry args={[1.8, 1.8, 0.16, dna.footprint === "hex" ? 6 : dna.footprint === "round" ? 16 : 4]} />
        <meshStandardMaterial color={dna.palette.trim} roughness={0.9} />
      </mesh>

      {/* floors rise with completion */}
      {floors.items.map((f, i) => (
        <mesh key={i} position={[0, 0.16 + f.y, 0]} castShadow receiveShadow>
          {geometryFor(f.size, f.h)}
          <meshStandardMaterial
            color={i % 2 === 0 ? dna.palette.wall : dna.palette.trim}
            roughness={0.85}
            transparent={completion < 1}
            opacity={completion < 1 ? 0.9 : 1}
          />
        </mesh>
      ))}

      {/* glowing windows — lit when raised */}
      {windows.map((w, i) => (
        <mesh key={i} position={[w.pos[0], 0.16 + w.pos[1], w.pos[2]]} rotation={[0, w.rotY, 0]}>
          <planeGeometry args={[0.18, 0.24]} />
          <meshStandardMaterial color={dna.palette.glow} emissive={dna.palette.glow} emissiveIntensity={0.6} />
        </mesh>
      ))}

      {/* roof + spire when the build completes */}
      {completion >= 1 && (
        <>
          <mesh position={[0, 0.16 + floors.topY + 0.25, 0]} castShadow>
            <coneGeometry args={[floors.topSize / 1.4, 0.5, dna.footprint === "hex" ? 6 : dna.footprint === "round" ? 12 : 4]} />
            <meshStandardMaterial color={dna.palette.roof} roughness={0.9} />
          </mesh>
          {dna.spire && (
            <mesh position={[0, 0.16 + floors.topY + 0.5 + dna.spireHeight / 2, 0]} castShadow>
              <cylinderGeometry args={[0.03, 0.06, dna.spireHeight, 6]} />
              <meshStandardMaterial color={dna.palette.glow} emissive={dna.palette.glow} emissiveIntensity={0.8} />
            </mesh>
          )}
        </>
      )}

      {/* ornaments scatter */}
      {ornaments.map((o, i) => (
        <mesh key={i} position={o.pos} castShadow>
          <dodecahedronGeometry args={[o.s, 0]} />
          <meshStandardMaterial color={dna.palette.trim} roughness={0.8} />
        </mesh>
      ))}
    </group>
  );
}
