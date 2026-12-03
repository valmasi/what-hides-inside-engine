import React, { createContext, useContext } from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export type Word = { w: string; s: number; e: number };
export type SceneTL = {
  id: string;
  component: string;
  from: number;
  frames: number;
  seconds: number;
  voice_start: number;
  voice_seconds: number;
  words: Word[];
  cues: Record<string, number>;
  claims: string[];
  illustrative: boolean;
  props: Record<string, any>;
};
export type Timeline = {
  episode: string;
  composition: string;
  kind: "long" | "short";
  fps: number;
  width: number;
  height: number;
  frames: number;
  seconds: number;
  scenes: SceneTL[];
  sources?: Record<string, string>; // claim id -> short citation for the on-screen chip
};

export const placeholder: Timeline = {
  episode: "placeholder",
  composition: "Landscape",
  kind: "long",
  fps: 30,
  width: 1920,
  height: 1080,
  frames: 90,
  seconds: 3,
  scenes: [
    {
      id: "placeholder",
      component: "Placeholder",
      from: 0,
      frames: 90,
      seconds: 3,
      voice_start: 0,
      voice_seconds: 0,
      words: [],
      cues: {},
      claims: [],
      illustrative: false,
      props: {},
    },
  ],
};

const SceneCtx = createContext<SceneTL>(placeholder.scenes[0]);
const TLCtx = createContext<Timeline>(placeholder);
export const SceneProvider: React.FC<{ scene: SceneTL; tl: Timeline; children: React.ReactNode }> = ({ scene, tl, children }) => (
  <TLCtx.Provider value={tl}>
    <SceneCtx.Provider value={scene}>{children}</SceneCtx.Provider>
  </TLCtx.Provider>
);
export const useScene = () => useContext(SceneCtx);
export const useTimeline = () => useContext(TLCtx);

/** Frame (local to the scene) at which a [[cue]] in the narration is spoken. */
export const useCue = (name: string, fallbackSeconds = 0): number => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  const t = sc.cues[name];
  return Math.round((t === undefined ? fallbackSeconds : t) * fps);
};

/** All cue frames, for components that take many. */
export const useCues = (): Record<string, number> => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  return Object.fromEntries(Object.entries(sc.cues).map(([k, v]) => [k, Math.round(v * fps)]));
};

/** Seconds since the scene started. */
export const useSceneTime = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f / fps;
};
