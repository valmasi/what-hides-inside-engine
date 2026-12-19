// A mechanism cutaway on its own, with estimated word timings: rendered during planning so the independent reviewer
// can check the motion before the real Short is made (trend/mech.py).
import React from "react";
import { AbsoluteFill } from "remotion";
import { SceneProvider, placeholder, SceneTL, Timeline, Word } from "./lib/timeline";
import { Ground } from "./scenes/v3/dossier";
import { GEN } from "./gen";

export type MechPreviewProps = { id: string; seconds: number; words: Word[] };

export const MechPreview: React.FC<MechPreviewProps> = ({ id, seconds, words }) => {
  const scene: SceneTL = { ...placeholder.scenes[0], id, component: "Dossier", frames: Math.round(seconds * 30), seconds, words, cues: {} };
  const tl: Timeline = { ...placeholder, width: 1080, height: 1920, fps: 30, frames: scene.frames, seconds, scenes: [scene] };
  const C = GEN[id];
  return (
    <AbsoluteFill>
      <SceneProvider scene={scene} tl={tl}>
        <Ground />
        {C ? <C /> : null}
      </SceneProvider>
    </AbsoluteFill>
  );
};
