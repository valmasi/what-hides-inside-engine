// Motion primitives for the v2 "bright" style: springy entrances, idle float, impact shake, a living camera.
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { noise2D } from "@remotion/noise";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** 0 -> 1 spring starting at `at` (frames). Bouncy by default. */
export const usePop = (at = 0, cfg: { damping?: number; stiffness?: number; mass?: number } = {}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - at, fps, config: { damping: cfg.damping ?? 11, stiffness: cfg.stiffness ?? 170, mass: cfg.mass ?? 0.7 } });
};

/** Entrance: scale + rise + rotate settle, with an optional exit at `out`. */
export const Pop: React.FC<{
  at?: number; out?: number; from?: "below" | "above" | "left" | "right" | "zoom"; dist?: number; rotate?: number;
  style?: React.CSSProperties; children: React.ReactNode;
}> = ({ at = 0, out, from = "zoom", dist = 260, rotate = 0, style, children }) => {
  const f = useCurrentFrame();
  const p = usePop(at);
  const q = out === undefined ? 0 : interpolate(f, [out, out + 10], [0, 1], clamp);
  const k = 1 - p;
  const dx = from === "left" ? -dist * k : from === "right" ? dist * k : 0;
  const dy = from === "below" ? dist * k : from === "above" ? -dist * k : 0;
  const s = (from === "zoom" ? p : 0.6 + 0.4 * p) * (1 - 0.6 * q);
  return (
    <div style={{ ...style, opacity: Math.min(1, p * 3) * (1 - q),
      transform: `${style?.transform ?? ""} translate(${dx}px, ${dy + q * 60}px) scale(${s}) rotate(${rotate * k}deg)` }}>
      {children}
    </div>
  );
};

/** Gentle idle bob so nothing on screen is ever frozen. */
export const Float: React.FC<{ amp?: number; speed?: number; seed?: number; tilt?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  amp = 14, speed = 1, seed = 0, tilt = 3, children, style,
}) => {
  const f = useCurrentFrame();
  const t = (f / 30) * speed;
  const y = Math.sin(t * 2 + seed) * amp;
  const r = Math.sin(t * 1.3 + seed * 2) * tilt;
  return <div style={{ ...style, transform: `${style?.transform ?? ""} translateY(${y}px) rotate(${r}deg)` }}>{children}</div>;
};

/** Short impact shake starting at `at`. */
export const useShake = (at: number, strength = 18, frames = 14) => {
  const f = useCurrentFrame();
  const d = f - at;
  if (d < 0 || d > frames) return { x: 0, y: 0 };
  const k = (1 - d / frames) * strength;
  return { x: noise2D("sx", d * 0.9, at) * k, y: noise2D("sy", d * 0.9, at) * k };
};

/** Handheld-feel camera: slow drift + optional push-in keyed to frames. Wrap a whole beat with it. */
export const Camera: React.FC<{ push?: [number, number, number, number]; drift?: number; shakeAt?: number[]; children: React.ReactNode }> = ({
  push, drift = 10, shakeAt = [], children,
}) => {
  const f = useCurrentFrame();
  const z = push ? interpolate(f, [push[0], push[1]], [push[2], push[3]], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }) : 1;
  const dx = noise2D("cx", f * 0.012, 1) * drift;
  const dy = noise2D("cy", f * 0.012, 2) * drift;
  let sx = 0, sy = 0;
  for (const s of shakeAt) {
    const d = f - s;
    if (d >= 0 && d < 14) {
      const k = (1 - d / 14) * 16;
      sx += noise2D("kx", d, s) * k;
      sy += noise2D("ky", d, s) * k;
    }
  }
  return (
    <div style={{ position: "absolute", inset: 0, transform: `translate(${dx + sx}px, ${dy + sy}px) scale(${z})`, transformOrigin: "50% 45%" }}>
      {children}
    </div>
  );
};
