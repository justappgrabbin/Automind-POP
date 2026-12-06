import { FOOD_SOURCES } from "../state";
import type { Flavor } from "../agents/behavior";

/**
 * Garden plots — the village food layer.
 * Six plots, one per flavor class, each visually distinct by crop color.
 */

const FLAVOR_COLORS: Record<Flavor, string> = {
  savory: "#b5651d",  // roasted root
  sweet: "#e86a92",   // berry
  sour: "#a8c256",    // citrus-green
  salty: "#c9c9d4",   // pale mineral
  bitter: "#4a7c3a",  // dark leaf
  umami: "#7a4a2a",   // mushroom earth
};

function Plot({ position, color }: { position: [number, number, number]; color: string }) {
  return (
    <group position={position}>
      {/* Soil bed */}
      <mesh position={[0, 0.08, 0]} receiveShadow>
        <boxGeometry args={[1.4, 0.16, 1.4]} />
        <meshStandardMaterial color="#3d2b1f" roughness={1} />
      </mesh>
      {/* Crop rows */}
      {[-0.45, 0, 0.45].map((x, r) =>
        [-0.45, 0, 0.45].map((z, c) => (
          <mesh key={`${r}-${c}`} position={[x, 0.3, z]} castShadow>
            <sphereGeometry args={[0.14, 8, 6]} />
            <meshStandardMaterial color={color} roughness={0.7} />
          </mesh>
        ))
      )}
      {/* Border stones */}
      {[[-0.75, -0.75], [0.75, -0.75], [-0.75, 0.75], [0.75, 0.75]].map(([x, z], i) => (
        <mesh key={i} position={[x, 0.08, z]}>
          <boxGeometry args={[0.15, 0.16, 0.15]} />
          <meshStandardMaterial color="#7a7a7a" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
}

export function FoodPlots() {
  return (
    <group>
      {FOOD_SOURCES.map(f => (
        <Plot key={f.id} position={f.position} color={FLAVOR_COLORS[f.flavor]} />
      ))}
    </group>
  );
}
