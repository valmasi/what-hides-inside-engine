// Type for the v2 style: chunky kinetic headlines, stamps, labels and word-by-word Shorts captions.
import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Poppins";
import { useScene } from "../lib/timeline";
import { clamp } from "./motion";

// Poppins: SIL Open Font Licence 1.1.
const poppins = loadFont("normal", { weights: ["600", "800", "900"], subsets: ["latin"] });
export const display = poppins.fontFamily;
export const YELLOW = "#ffe14d";

const outline = (w: number, c = "rgba(10,10,30,0.9)") =>
  `${w}px ${w}px 0 ${c}, -${w}px ${w}px 0 ${c}, ${w}px -${w}px 0 ${c}, -${w}px -${w}px 0 ${c}, 0 ${w * 2}px ${w * 3}px rgba(0,0,0,0.45)`;

/** Headline whose words spring in one after another; words wrapped in *stars* are highlighted. */
export const Headline: React.FC<{ text: string; at?: number; size?: number; color?: string; hi?: string; stagger?: number; out?: number; align?: "center" | "left" }> = ({
  text, at = 0, size = 96, color = "#fff", hi = YELLOW, stagger = 4, out, align = "center",
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  const o = out === undefined ? 1 : interpolate(f, [out, out + 8], [1, 0], clamp);
  return (
    <div style={{ textAlign: align, lineHeight: 1.08, opacity: o }}>
      {words.map((w, i) => {
        const p = spring({ frame: f - at - i * stagger, fps, config: { damping: 10, stiffness: 200, mass: 0.6 } });
        const isHi = /^\*.*\*[.,!?]*$/.test(w);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: "0.25em", fontFamily: display, fontWeight: 900, fontSize: size,
            color: isHi ? hi : color, textShadow: outline(Math.max(3, size / 22)), opacity: Math.min(1, p * 2),
            transform: `translateY(${(1 - p) * size * 0.8}px) scale(${0.5 + 0.5 * p}) rotate(${(1 - p) * -8}deg)` }}>
            {w.replace(/\*/g, "")}
          </span>
        );
      })}
    </div>
  );
};

/** Big rubber-stamp word ("YES!", "NO BATTERY?!") that slams in with overshoot. */
export const Stamp: React.FC<{ text: string; at: number; color?: string; size?: number; rotate?: number; bg?: string }> = ({
  text, at, color = "#fff", size = 150, rotate = -8, bg = "#ff2e63",
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at) return null;
  const p = spring({ frame: f - at, fps, config: { damping: 8, stiffness: 260, mass: 0.5 } });
  const s = interpolate(p, [0, 1], [3, 1]);
  return (
    <div style={{ display: "inline-block", padding: `${size * 0.12}px ${size * 0.3}px`, background: bg, borderRadius: size * 0.22,
      border: `${size * 0.05}px solid #fff`, boxShadow: `0 ${size * 0.1}px 0 rgba(0,0,0,0.25), 0 ${size * 0.2}px ${size * 0.4}px rgba(0,0,0,0.35)`,
      fontFamily: display, fontWeight: 900, fontSize: size, color, letterSpacing: "-0.02em", opacity: Math.min(1, p * 4),
      transform: `scale(${s}) rotate(${rotate}deg)` }}>
      {text}
    </div>
  );
};

/** Rounded label chip with an optional icon slot. */
export const Chip: React.FC<{ text: string; at?: number; bg?: string; color?: string; size?: number; icon?: React.ReactNode }> = ({
  text, at = 0, bg = "rgba(255,255,255,0.95)", color = "#1a1440", size = 44, icon,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 12, stiffness: 180 } });
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: size * 0.3, padding: `${size * 0.32}px ${size * 0.6}px`, background: bg,
      borderRadius: size, fontFamily: display, fontWeight: 800, fontSize: size, color, whiteSpace: "nowrap", boxShadow: "0 12px 30px rgba(0,0,0,0.25)",
      transform: `scale(${p})`, opacity: Math.min(1, p * 2) }}>
      {icon}
      {text}
    </div>
  );
};

/** Shorts captions: 1-3 words at a time, active word yellow and bouncing, chunky outline. */
export const Captions: React.FC<{ y: number; size?: number }> = ({ y, size = 82 }) => {
  const sc = useScene();
  const f = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = f / fps;
  const groups: { s: number; e: number; words: typeof sc.words }[] = [];
  let cur: typeof sc.words = [];
  sc.words.forEach((w, i) => {
    cur.push(w);
    const brk = cur.length >= 3 || /[.,!?;:]$/.test(w.w) || (sc.words[i + 1] && sc.words[i + 1].s - w.e > 0.25) || i === sc.words.length - 1;
    if (brk) { groups.push({ s: cur[0].s, e: cur[cur.length - 1].e, words: cur }); cur = []; }
  });
  const gi = groups.findIndex((g, i) => t >= g.s - 0.06 && t < (groups[i + 1]?.s ?? g.e + 0.5) - 0.06);
  if (gi < 0) return null;
  const g = groups[gi];
  const pop = spring({ frame: f - Math.round(g.s * fps), fps, config: { damping: 12, stiffness: 260, mass: 0.5 } });
  return (
    <div style={{ position: "absolute", left: 0, width, top: y, textAlign: "center", padding: "0 60px", boxSizing: "border-box",
      transform: `scale(${0.85 + 0.15 * pop})` }}>
      {g.words.map((w, i) => {
        const on = t >= w.s - 0.03 && t < w.e + 0.05;
        const said = t >= w.s - 0.03;
        return (
          <span key={i} style={{ fontFamily: display, fontWeight: 900, fontSize: size, color: on ? YELLOW : said ? "#fff" : "rgba(255,255,255,0.85)",
            textShadow: outline(5), margin: "0 0.21em", display: "inline-block", textTransform: "uppercase",
            transform: `scale(${on ? 1.07 : 1}) translateY(${on ? -6 : 0}px)`, transformOrigin: "50% 60%" }}>
            {w.w.replace(/[“”"]/g, "")}
          </span>
        );
      })}
    </div>
  );
};

/** "Illustrative" tag required on simplified scenes (house rule), restyled for v2. */
export const IllustrativeTag: React.FC<{ x?: number; y?: number }> = ({ x = 40, y = 40 }) => (
  <div style={{ position: "absolute", left: x, top: y, padding: "8px 18px", borderRadius: 30, background: "rgba(0,0,0,0.35)",
    fontFamily: display, fontWeight: 600, fontSize: 26, color: "rgba(255,255,255,0.9)", letterSpacing: "0.04em" }}>
    ILLUSTRATIVE
  </div>
);
