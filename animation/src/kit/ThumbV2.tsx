// v2 thumbnails / Shorts covers: one still per video, data-driven from the private packaging file.
// House rules (docs/growth/PLAYBOOK.md, "Packaging"): 2-5 huge words that restate the hook, one hero object that is
// really in the video, max 3 colours of text, readable at phone-shelf size, nothing the video doesn't pay off.
import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { Backdrop, PalName } from "./Background";
import { Fluent } from "./Emoji";
import { FluentName } from "./assets";
import { display, YELLOW } from "./Text";

export type Hero = { n: FluentName; x: number; y: number; s: number; r?: number; cross?: boolean; glow?: string };
export type Line = string | { t: string; size?: number; color?: string };
export type ThumbSpec = {
  pal: PalName;
  lines: Line[];
  size?: number; // headline font size
  top?: number; // headline block top (px)
  left?: number; // long format: headline block left (px); short format centres it
  width?: number; // headline block width
  align?: "center" | "left";
  tilt?: number;
  heroes?: Hero[];
  stamp?: { t: string; x: number; y: number; bg?: string; s?: number; r?: number };
  chip?: { t: string; x: number; y: number; bg?: string; s?: number };
  brand?: boolean;
};

const INK = "#1a1440";

/** Headline line: *word* turns yellow. Heavy outline + drop shadow so it reads at 1/10 size on any palette. */
const HeadLine: React.FC<{ line: Line; size: number; align: "center" | "left"; maxW: number }> = ({ line, size, align, maxW }) => {
  const l = typeof line === "string" ? { t: line } : line;
  // auto-fit: Poppins Black caps run ~0.72 em per character, so a long line shrinks instead of overflowing.
  const fs = Math.round(Math.min(l.size ?? size, maxW / (0.72 * l.t.replace(/\*/g, "").length + 0.3)));
  return (
    <div style={{ textAlign: align, lineHeight: 1.0, margin: `${fs * 0.04}px 0` }}>
      {l.t.split(" ").map((w, i) => {
        const hi = /^\*.*\*[.,!?]*$/.test(w);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: "0.22em", fontFamily: display, fontWeight: 900, fontSize: fs,
            letterSpacing: "-0.035em", textTransform: "uppercase", color: hi ? YELLOW : l.color ?? "#fff",
            WebkitTextStroke: `${Math.round(fs * 0.11)}px ${INK}`, paintOrder: "stroke fill",
            textShadow: `0 ${fs * 0.07}px 0 ${INK}, 0 ${fs * 0.12}px ${fs * 0.25}px rgba(0,0,0,0.45)` }}>
            {w.replace(/\*/g, "")}
          </span>
        );
      })}
    </div>
  );
};

const StaticStamp: React.FC<{ t: string; bg: string; s: number; r: number }> = ({ t, bg, s, r }) => (
  <div style={{ display: "inline-block", padding: `${s * 0.12}px ${s * 0.3}px`, background: bg, borderRadius: s * 0.22, border: `${s * 0.06}px solid #fff`,
    boxShadow: `0 ${s * 0.1}px 0 rgba(0,0,0,0.25), 0 ${s * 0.2}px ${s * 0.4}px rgba(0,0,0,0.4)`, fontFamily: display, fontWeight: 900, fontSize: s,
    color: "#fff", letterSpacing: "-0.02em", whiteSpace: "nowrap", transform: `rotate(${r}deg)` }}>{t}</div>
);

const At: React.FC<{ x: number; y: number; children: React.ReactNode }> = ({ x, y, children }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)" }}>{children}</div>
);

export const ThumbV2: React.FC<{ spec: ThumbSpec }> = ({ spec }) => {
  const { width, height } = useVideoConfig();
  const portrait = height > width;
  const size = spec.size ?? (portrait ? 165 : 118);
  const align = spec.align ?? (portrait ? "center" : "left");
  const blockW = spec.width ?? (portrait ? width - 100 : width * 0.6);
  const left = spec.left ?? (portrait ? (width - blockW) / 2 : 48);
  const heroes = spec.heroes ?? [];
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Backdrop pal={spec.pal} seed={7} dots />
      {heroes.slice(0, 1).map((h, i) => (
        <div key={`g${i}`} style={{ position: "absolute", left: h.x - h.s * 0.9, top: h.y - h.s * 0.9, width: h.s * 1.8, height: h.s * 1.8, borderRadius: "50%",
          background: "radial-gradient(circle, rgba(255,255,255,0.55) 0%, rgba(255,255,255,0) 65%)" }} />
      ))}
      {heroes.map((h, i) => (
        <At key={i} x={h.x} y={h.y}>
          <div style={{ position: "relative", width: h.s, height: h.s, transform: `rotate(${h.r ?? 0}deg)` }}>
            <Fluent name={h.n} size={h.s} glow={h.glow} />
            {h.cross && <div style={{ position: "absolute", right: -h.s * 0.12, bottom: -h.s * 0.12 }}><Fluent name="Cross mark" size={h.s * 0.55} /></div>}
          </div>
        </At>
      ))}
      {spec.chip && (
        <At x={spec.chip.x} y={spec.chip.y}>
          <div style={{ padding: `${(spec.chip.s ?? 46) * 0.3}px ${(spec.chip.s ?? 46) * 0.6}px`, background: spec.chip.bg ?? "rgba(255,255,255,0.96)",
            borderRadius: 999, fontFamily: display, fontWeight: 800, fontSize: spec.chip.s ?? 46, color: INK, whiteSpace: "nowrap",
            boxShadow: "0 12px 30px rgba(0,0,0,0.3)" }}>{spec.chip.t}</div>
        </At>
      )}
      {spec.stamp && (
        <At x={spec.stamp.x} y={spec.stamp.y}>
          <StaticStamp t={spec.stamp.t} bg={spec.stamp.bg ?? "#ff2e63"} s={spec.stamp.s ?? (portrait ? 110 : 70)} r={spec.stamp.r ?? -8} />
        </At>
      )}
      <div style={{ position: "absolute", left, top: spec.top ?? (portrait ? 150 : 60), width: blockW, transform: `rotate(${spec.tilt ?? -3}deg)` }}>
        {spec.lines.map((l, i) => <HeadLine key={i} line={l} size={size} align={align} maxW={blockW} />)}
      </div>
      {spec.brand !== false && (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: portrait ? 70 : 26, display: "flex", justifyContent: portrait ? "center" : "flex-start",
          paddingLeft: portrait ? 0 : 48 }}>
          <div style={{ padding: "8px 22px", borderRadius: 40, background: "rgba(10,6,30,0.55)", fontFamily: display, fontWeight: 800,
            fontSize: portrait ? 34 : 22, color: "#fff", letterSpacing: "0.08em" }}>WHAT HIDES INSIDE</div>
        </div>
      )}
    </AbsoluteFill>
  );
};
