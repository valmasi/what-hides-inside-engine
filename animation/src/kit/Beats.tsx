// Cue-driven beats with real transitions (cube, iris, push-cut, slide, wipe, flip, clock-wipe), kept in sync with
// the narration: each beat i+1 starts exactly at its cue, and the transition plays over its first T frames.
import React from "react";
import { useVideoConfig } from "remotion";
import { linearTiming, springTiming, TransitionPresentation, TransitionSeries } from "@remotion/transitions";
import { cube } from "@remotion/transitions/cube";
import { iris } from "@remotion/transitions/iris";
import { pushCut } from "@remotion/transitions/push-cut";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { flip } from "@remotion/transitions/flip";
import { clockWipe } from "@remotion/transitions/clock-wipe";
import { useScene } from "../lib/timeline";

export type Tx = "cube" | "iris" | "push" | "slide-up" | "slide-left" | "wipe" | "flip" | "clock" | "cut";

const T = 14;

function presentation(tx: Tx, width: number, height: number): TransitionPresentation<any> {
  switch (tx) {
    case "cube": return cube({ direction: "from-right" });
    case "iris": return iris({ width, height });
    case "push": return pushCut({ flashColor: "#ffffff", flashOpacity: 0.6 });
    case "slide-up": return slide({ direction: "from-bottom" });
    case "slide-left": return slide({ direction: "from-right" });
    case "wipe": return wipe({ direction: "from-top-left" });
    case "flip": return flip({ direction: "from-right" });
    case "clock": return clockWipe({ width, height });
    default: return pushCut({ flashOpacity: 0 });
  }
}

export type Beat = { cue?: string; at?: number; tx?: Tx; render: (localFrames: number) => React.ReactNode };

/** beats[0] starts at frame 0; every later beat starts at its narration cue (or `at` frames as a fallback). */
export const CueBeats: React.FC<{ beats: Beat[] }> = ({ beats }) => {
  const sc = useScene();
  const { fps, width, height } = useVideoConfig();
  const total = sc.frames;
  const starts = beats.map((b, i) => {
    if (i === 0) return 0;
    const c = b.cue ? sc.cues[b.cue] : undefined;
    return Math.round(c !== undefined ? c * fps : b.at ?? (total * i) / beats.length);
  });
  // keep strictly increasing and at least T+6 frames apart
  for (let i = 1; i < starts.length; i++) starts[i] = Math.max(starts[i], starts[i - 1] + T + 6);
  const items: React.ReactNode[] = [];
  beats.forEach((b, i) => {
    const end = i + 1 < beats.length ? starts[i + 1] : total;
    const dur = Math.max(1, end - starts[i] + (i + 1 < beats.length ? T : 0));
    items.push(
      <TransitionSeries.Sequence key={`s${i}`} durationInFrames={dur}>
        {b.render(dur)}
      </TransitionSeries.Sequence>,
    );
    if (i + 1 < beats.length) {
      const tx = beats[i + 1].tx ?? "push";
      items.push(
        <TransitionSeries.Transition key={`t${i}`} presentation={presentation(tx, width, height)}
          timing={tx === "cube" || tx === "flip" ? springTiming({ config: { damping: 200 }, durationInFrames: T }) : linearTiming({ durationInFrames: T })} />,
      );
    }
  });
  return <TransitionSeries>{items}</TransitionSeries>;
};
