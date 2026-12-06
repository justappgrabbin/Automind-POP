/**
 * Game State Management
 * Deterministic simulation loop for the village.
 */

import { useState, useCallback, useRef, useEffect } from "react";
import type { Agent } from "./agents/agent";
import { createAgent, tickAgent } from "./agents/agent";

export interface GameState {
  agents: Agent[];
  timeOfDay: number;
  day: number;
  selectedAgentId: string | null;
  cameraMode: "orbit" | "follow";
  isPaused: boolean;
  speed: number;
}

export function useGameState() {
  const [agents, setAgents] = useState<Agent[]>(() => {
    // Seed initial village population
    const initial: Agent[] = [];
    const seeds = [
      "alpha-1", "beta-2", "gamma-3", "delta-4", "epsilon-5",
      "zeta-6", "eta-7", "theta-8", "iota-9", "kappa-10",
    ];
    for (let i = 0; i < seeds.length; i++) {
      const angle = (i / seeds.length) * Math.PI * 2;
      const dist = 3 + Math.random() * 8;
      initial.push(
        createAgent(`agent-${i}`, seeds[i], [
          Math.cos(angle) * dist,
          0,
          Math.sin(angle) * dist,
        ])
      );
    }
    return initial;
  });

  const [timeOfDay, setTimeOfDay] = useState(0.25); // Start at morning
  const [day, setDay] = useState(1);
  const [selectedAgentId, setSelectedAgentId] = useState<string | null>(null);
  const [cameraMode, setCameraMode] = useState<"orbit" | "follow">("orbit");
  const [isPaused, setIsPaused] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [, setGossipRound] = useState(0);

  const lastTimeRef = useRef<number>(0);
  const timeAccumRef = useRef<number>(0);
  const gossipAccumRef = useRef<number>(0);

  // Game loop
  useEffect(() => {
    let animId: number;

    const loop = (timestamp: number) => {
      if (lastTimeRef.current === 0) lastTimeRef.current = timestamp;
      const delta = (timestamp - lastTimeRef.current) / 1000;
      lastTimeRef.current = timestamp;

      if (!isPaused) {
        const dt = delta * speed;
        timeAccumRef.current += dt;
        gossipAccumRef.current += dt;

        // Gossip round cycles every 2 seconds (5 rounds total)
        const gossipInterval = 2.0;
        const currentGossipRound = Math.floor(gossipAccumRef.current / gossipInterval) % 5;
        setGossipRound(currentGossipRound);

        // Day cycle: 1 day = 60 seconds real time at 1x speed
        const dayDuration = 60;
        const newTimeOfDay = (timeAccumRef.current % dayDuration) / dayDuration;
        const newDay = Math.floor(timeAccumRef.current / dayDuration) + 1;

        setTimeOfDay(newTimeOfDay);
        setDay(newDay);

        // Tick agents with distributed behavior
        setAgents(prev =>
          prev.map(agent => {
            const nearby = prev
              .filter(a => a.id !== agent.id)
              .filter(a => {
                const dx = a.position[0] - agent.position[0];
                const dz = a.position[2] - agent.position[2];
                return Math.sqrt(dx * dx + dz * dz) < 8;
              });

            return tickAgent(agent, dt, {
              agents: nearby,
              resources: [],
              timeOfDay: newTimeOfDay,
              gossipRound: currentGossipRound,
            });
          })
        );
      }

      animId = requestAnimationFrame(loop);
    };

    animId = requestAnimationFrame(loop);
    return () => cancelAnimationFrame(animId);
  }, [isPaused, speed]);

  const selectAgent = useCallback((id: string | null) => {
    setSelectedAgentId(id);
    if (id) setCameraMode("follow");
  }, []);

  const togglePause = useCallback(() => setIsPaused(p => !p), []);
  const setGameSpeed = useCallback((s: number) => setSpeed(s), []);
  const toggleCamera = useCallback(() => setCameraMode(m => m === "orbit" ? "follow" : "orbit"), []);

  const selectedAgent = agents.find(a => a.id === selectedAgentId) || null;

  return {
    agents,
    timeOfDay,
    day,
    selectedAgentId,
    selectedAgent,
    cameraMode,
    isPaused,
    speed,
    selectAgent,
    togglePause,
    setGameSpeed,
    toggleCamera,
  };
}
