// Deterministic particle effects: confetti bursts, sparkles, radio rings, speed lines, energy flow.
import React from "react";
import { interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { getLength, getPointAtLength } from "@remotion/paths";
import { clamp } from "./motion";

const CONFETTI = ["#ffd23f", "#ff4f8b", "#3fd0ff", "#7cff6b", "#ffffff", "#b388ff"];

export const Confetti: React.FC<{ at: number; x: number; y: number; n?: number; power?: number; seed?: string }> = ({ at, x, y, n = 70, power = 1, seed = "c" }) => {
  const f = useCurrentFrame() - at;
  if (f < 0 || f > 75) return null;
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const a = random(`${seed}a${i}`) * Math.PI * 2;
        const v = (14 + random(`${seed}v${i}`) * 26) * power;
        const px = x + Math.cos(a) * v * f * 0.9;
        const py = y + Math.sin(a) * v * f * 0.9 - 8 * f + 0.55 * f * f;
        const rot = random(`${seed}r${i}`) * 720 * (f / 30);
        const w = 12 + random(`${seed}w${i}`) * 14;
        return (
          <div key={i} style={{ position: "absolute", left: px, top: py, width: w, height: w * 0.45, borderRadius: 3,
            background: CONFETTI[i % CONFETTI.length], transform: `rotate(${rot}deg)`, opacity: interpolate(f, [50, 75], [1, 0], clamp) }} />
        );
      })}
    </>
  );
};

export const Sparkles: React.FC<{ x: number; y: number; r: number; n?: number; color?: string; seed?: string }> = ({ x, y, r, n = 14, color = "#fff", seed = "s" }) => {
  const f = useCurrentFrame();
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const a = random(`${seed}a${i}`) * Math.PI * 2, d = r * (0.4 + 0.6 * random(`${seed}d${i}`));
        const ph = (f / 30) * (1.5 + random(`${seed}p${i}`) * 2) + i;
        const s = Math.max(0, Math.sin(ph)) * (16 + random(`${seed}s${i}`) * 22);
        return (
          <svg key={i} width={s * 2} height={s * 2} style={{ position: "absolute", left: x + Math.cos(a) * d - s, top: y + Math.sin(a) * d - s }} viewBox="-10 -10 20 20">
            <path d="M0,-10 C1,-2 2,-1 10,0 C2,1 1,2 0,10 C-1,2 -2,1 -10,0 C-2,-1 -1,-2 0,-10Z" fill={color} />
          </svg>
        );
      })}
    </>
  );
};

/** Expanding glowing rings (radio / field / ping). */
export const Rings: React.FC<{ x: number; y: number; at?: number; max?: number; every?: number; color?: string; width?: number }> = ({
  x, y, at = 0, max = 420, every = 18, color = "#7df9ff", width = 10,
}) => {
  const f = useCurrentFrame() - at;
  if (f < 0) return null;
  const rings = [];
  for (let k = 0; k < 6; k++) {
    const age = (f - k * every) % (every * 6);
    if (f - k * every < 0) continue;
    const p = age / (every * 6);
    const r = 40 + p * max;
    rings.push(
      <div key={k} style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, borderRadius: "50%",
        border: `${width * (1 - p) + 2}px solid ${color}`, opacity: (1 - p) * 0.9, boxShadow: `0 0 ${30 * (1 - p)}px ${color}` }} />,
    );
  }
  return <>{rings}</>;
};

/** Glowing dots flowing along an SVG path (energy, data, money). */
export const Flow: React.FC<{ d: string; at?: number; n?: number; color?: string; speed?: number; size?: number; w: number; h: number }> = ({
  d, at = 0, n = 8, color = "#ffe35a", speed = 1, size = 16, w, h,
}) => {
  const f = useCurrentFrame() - at;
  const { fps } = useVideoConfig();
  if (f < 0) return null;
  const len = getLength(d);
  const grow = interpolate(f, [0, 12], [0, 1], clamp);
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <path d={d} stroke={color} strokeOpacity={0.3} strokeWidth={size * 0.7} fill="none" strokeLinecap="round"
        strokeDasharray={len} strokeDashoffset={len * (1 - grow)} />
      {Array.from({ length: n }, (_, i) => {
        const t = ((f / fps) * 0.7 * speed + i / n) % 1;
        const pt = getPointAtLength(d, t * len);
        return <circle key={i} cx={pt.x} cy={pt.y} r={size / 2} fill={color} opacity={grow} style={{ filter: `drop-shadow(0 0 10px ${color})` }} />;
      })}
    </svg>
  );
};

/** Comic speed lines radiating from a point (hook moments). */
export const SpeedLines: React.FC<{ x: number; y: number; at?: number; color?: string }> = ({ x, y, at = 0, color = "rgba(255,255,255,0.55)" }) => {
  const f = useCurrentFrame() - at;
  if (f < 0 || f > 24) return null;
  const o = interpolate(f, [0, 4, 18, 24], [0, 1, 1, 0], clamp);
  return (
    <svg width={2400} height={2400} style={{ position: "absolute", left: x - 1200, top: y - 1200, opacity: o }}>
      {Array.from({ length: 28 }, (_, i) => {
        const a = (i / 28) * Math.PI * 2 + random(`sl${i}`) * 0.1;
        const r0 = 260 + random(`sl0${i}`) * 120 + f * 12, r1 = r0 + 160 + random(`sl1${i}`) * 220;
        return <line key={i} x1={1200 + Math.cos(a) * r0} y1={1200 + Math.sin(a) * r0} x2={1200 + Math.cos(a) * r1} y2={1200 + Math.sin(a) * r1} stroke={color} strokeWidth={8} strokeLinecap="round" />;
      })}
    </svg>
  );
};
