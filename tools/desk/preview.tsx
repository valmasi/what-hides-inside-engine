import React from "react";
import { Composition, registerRoot } from "remotion";
import { SceneProvider } from "../../animation/src/lib/timeline";
import { Blocks3D } from "../../animation/src/scenes/blocks/Blocks3D";
import beats from "./beats.gen.json";

const B = beats as any[];
const scene = (i: number) => {
  const ws = B[i].narration.split(" ").map((w: string, k: number) => ({ w, s: 0.1 + k * 0.36, e: 0.4 + k * 0.36 }));
  return { id: "b" + i, component: "Blocks3D", from: 0, frames: Math.round((ws.length * 0.36 + 0.5) * 30), seconds: 5, voice_start: 0, voice_seconds: 5,
    words: ws, cues: {}, claims: B[i].claims, illustrative: true, props: {} };
};
const tl: any = { episode: "desk", composition: "desk", kind: "short", fps: 30, width: 1080, height: 1920, frames: 150, seconds: 5, scenes: [], sources: {} };
const Beat: React.FC<{ i: number }> = ({ i }) => <SceneProvider scene={scene(i)} tl={tl}><Blocks3D index={i} total={B.length} red={B[i].red} visual={B[i].visual} seed={i * 7 + 3} /></SceneProvider>;
const C = Composition as any;
registerRoot(() => <C id="beat" component={Beat} defaultProps={{ i: 0 }} calculateMetadata={({ props }: any) => ({ durationInFrames: scene(props.i).frames })}
  durationInFrames={150} fps={30} width={1080} height={1920} />);
