// Living, colourful backgrounds: a two-tone gradient with soft drifting colour blobs, a subtle dot grid and grain.
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { noise2D } from "@remotion/noise";

export type Palette = { a: string; b: string; blobs: string[]; ink?: string };

// Bright, high-contrast palettes (text stays white with a dark shadow on all of them).
export const PAL = {
  grape: { a: "#5b2bd9", b: "#c03ad6", blobs: ["#ff7ad9", "#7c5cff", "#3fd0ff"] },
  sunset: { a: "#ff6a3d", b: "#ffb02e", blobs: ["#ffe066", "#ff3d7f", "#ff8a00"] },
  ocean: { a: "#0b5cff", b: "#00c2d1", blobs: ["#38f9d7", "#5b8cff", "#a6f0ff"] },
  mint: { a: "#00a86b", b: "#2bd9a6", blobs: ["#b8ff6b", "#00e0c6", "#4cff9f"] },
  night: { a: "#141a4a", b: "#2c1a6b", blobs: ["#5b5bff", "#ff4fd8", "#00d4ff"] },
  berry: { a: "#d6245f", b: "#ff5d8f", blobs: ["#ffc2d6", "#ff2e63", "#ffb02e"] },
} satisfies Record<string, Palette>;
export type PalName = keyof typeof PAL;

export const Backdrop: React.FC<{ pal: Palette | PalName; seed?: number; dots?: boolean }> = ({ pal, seed = 0, dots = true }) => {
  const p: Palette = typeof pal === "string" ? PAL[pal] : pal;
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const angle = 160 + noise2D("ang", f * 0.004, seed) * 25;
  return (
    <AbsoluteFill style={{ background: `linear-gradient(${angle}deg, ${p.a}, ${p.b})`, overflow: "hidden" }}>
      {p.blobs.map((c, i) => {
        const x = (0.5 + 0.42 * noise2D("bx" + i, f * 0.006, seed + i)) * width;
        const y = (0.5 + 0.42 * noise2D("by" + i, f * 0.006, seed + i * 3)) * height;
        const r = Math.max(width, height) * (0.38 + 0.08 * i);
        return (
          <div key={i} style={{ position: "absolute", left: x - r / 2, top: y - r / 2, width: r, height: r, borderRadius: "50%",
            background: `radial-gradient(circle, ${c}cc 0%, ${c}00 68%)`, mixBlendMode: "screen" }} />
        );
      })}
      {dots && (
        <AbsoluteFill style={{ opacity: 0.16, backgroundImage: "radial-gradient(rgba(255,255,255,0.9) 2px, transparent 2.5px)",
          backgroundSize: "46px 46px", backgroundPosition: `${(f * 0.6) % 46}px ${(f * 0.9) % 46}px` }} />
      )}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.32) 100%)" }} />
    </AbsoluteFill>
  );
};
