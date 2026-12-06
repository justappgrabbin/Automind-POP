import { useMemo } from "react";
import type { WorkItem } from "../universe/ingest";
import { workSitePosition } from "../state";
import type { BuildDNA } from "./generative";
import { GenerativeBuilding } from "./GenerativeBuilding";

/**
 * You-N-I-Verse work structures.
 * Each upload materializes as a distinct geometry:
 *   project    → construction site that rises as completion advances
 *   business   → storefront with a lit sign
 *   connection → arch/path anchor pointing outward
 *   artifact   → crystal of reference material
 */

interface StructureProps {
  item: WorkItem;
  index: number;
  isSelected: boolean;
  onClick: () => void;
  dna?: BuildDNA; // chart-grown blueprint — when present, the structure is grown, not placed
}

const CLASS_COLORS: Record<string, string> = {
  project: "#d4a574",   // amber timber
  business: "#5a9e9e",  // teal storefront
  connection: "#8b7cb3", // violet link
  artifact: "#7c6fae",  // lavender crystal
};

function ProjectSite({ completion, color }: { completion: number; color: string }) {
  // Frame height grows with completion: scaffold first, walls fill in
  const frameH = 2.4;
  const wallH = 0.3 + completion * 2.1;
  const done = completion >= 1;
  return (
    <group>
      {/* Foundation */}
      <mesh position={[0, 0.1, 0]} receiveShadow>
        <boxGeometry args={[2.4, 0.2, 2.4]} />
        <meshStandardMaterial color="#6b6b6b" roughness={0.9} />
      </mesh>
      {/* Walls rise with completion */}
      <mesh position={[0, 0.2 + wallH / 2, 0]} castShadow>
        <boxGeometry args={[2, wallH, 2]} />
        <meshStandardMaterial color={color} roughness={0.85} transparent opacity={done ? 1 : 0.85} />
      </mesh>
      {!done && (
        <>
          {/* Scaffold poles */}
          {[[-1.1, -1.1], [1.1, -1.1], [-1.1, 1.1], [1.1, 1.1]].map(([x, z], i) => (
            <mesh key={i} position={[x, frameH / 2, z]}>
              <cylinderGeometry args={[0.04, 0.04, frameH, 6]} />
              <meshStandardMaterial color="#9a9a9a" />
            </mesh>
          ))}
          {/* Crane arm hint */}
          <mesh position={[0, frameH + 0.05, 0]} rotation={[0, 0, 0]}>
            <boxGeometry args={[2.6, 0.06, 0.06]} />
            <meshStandardMaterial color="#b0b0b0" />
          </mesh>
        </>
      )}
      {done && (
        /* Roof caps a finished project */
        <mesh position={[0, wallH + 0.55, 0]} castShadow rotation={[0, Math.PI / 4, 0]}>
          <coneGeometry args={[1.5, 1.1, 4]} />
          <meshStandardMaterial color="#5c3a1e" roughness={0.9} />
        </mesh>
      )}
    </group>
  );
}

function BusinessFront({ color }: { color: string }) {
  return (
    <group>
      <mesh position={[0, 1, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.6, 2, 1.8]} />
        <meshStandardMaterial color={color} roughness={0.8} />
      </mesh>
      {/* Awning */}
      <mesh position={[0, 1.5, 1.05]} rotation={[0.35, 0, 0]}>
        <boxGeometry args={[2.8, 0.08, 0.7]} />
        <meshStandardMaterial color="#e8c547" roughness={0.7} />
      </mesh>
      {/* Lit sign — businesses interface with the world */}
      <mesh position={[0, 2.25, 0.95]}>
        <boxGeometry args={[1.8, 0.4, 0.1]} />
        <meshStandardMaterial color="#1a1a2e" emissive="#22d3ee" emissiveIntensity={0.7} />
      </mesh>
      {/* Door */}
      <mesh position={[0, 0.6, 0.91]}>
        <boxGeometry args={[0.5, 1.1, 0.05]} />
        <meshStandardMaterial color="#2d2d44" roughness={0.6} />
      </mesh>
    </group>
  );
}

function ConnectionArch({ color }: { color: string }) {
  return (
    <group>
      {/* Two posts + span: a path that leads somewhere else */}
      {[-0.8, 0.8].map((x, i) => (
        <mesh key={i} position={[x, 1, 0]} castShadow>
          <cylinderGeometry args={[0.09, 0.11, 2, 8]} />
          <meshStandardMaterial color={color} roughness={0.7} />
        </mesh>
      ))}
      <mesh position={[0, 2.05, 0]}>
        <boxGeometry args={[1.9, 0.15, 0.15]} />
        <meshStandardMaterial color={color} roughness={0.7} />
      </mesh>
      {/* Signal beam pointing outward — direction of the link */}
      <mesh position={[0, 2.6, 0]} rotation={[0, 0, Math.PI / 2]}>
        <coneGeometry args={[0.06, 1.2, 6]} />
        <meshStandardMaterial color="#a78bfa" emissive="#8b5cf6" emissiveIntensity={0.9} transparent opacity={0.7} />
      </mesh>
    </group>
  );
}

function ArtifactCrystal({ color }: { color: string }) {
  return (
    <group>
      <mesh position={[0, 0.15, 0]} receiveShadow>
        <cylinderGeometry args={[0.6, 0.7, 0.3, 6]} />
        <meshStandardMaterial color="#4a4a5a" roughness={0.9} />
      </mesh>
      <mesh position={[0, 0.9, 0]} castShadow rotation={[0, Math.PI / 6, 0]}>
        <octahedronGeometry args={[0.55]} />
        <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.35} roughness={0.2} metalness={0.3} />
      </mesh>
    </group>
  );
}

export function WorkStructure({ item, index, isSelected, onClick, dna }: StructureProps) {
  const position = useMemo(() => workSitePosition(index), [index]);
  const color = CLASS_COLORS[item.workClass] ?? "#888888";

  return (
    <group position={position} onClick={e => { e.stopPropagation(); onClick(); }}>
      {dna ? (
        <GenerativeBuilding dna={dna} completion={item.workClass === "project" ? Math.max(0.15, item.completion) : 1} />
      ) : (
        <>
          {item.workClass === "project" && <ProjectSite completion={item.completion} color={color} />}
          {item.workClass === "business" && <BusinessFront color={color} />}
          {item.workClass === "connection" && <ConnectionArch color={color} />}
          {item.workClass === "artifact" && <ArtifactCrystal color={color} />}
        </>
      )}
      {/* Selection ring */}
      {isSelected && (
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 0]}>
          <ringGeometry args={[1.6, 1.8, 32]} />
          <meshBasicMaterial color="#22d3ee" transparent opacity={0.8} />
        </mesh>
      )}
    </group>
  );
}
