// Mechanism kit (owner 2026-12-18: "real moving animation with accuracy and precision to explain something"; the
// visualize skill's method built into the daily pipeline). Each Short's mechanism beat is a small component written by
// Claude for that story (animation/src/gen/), drawn ONLY with these parts, driven by a pure, unit-tested model of
// time and timed to the spoken words. The verified architecture (real layout, proportions, numbers, sources) sits in
// the generated file's header comment.
//
// Drawing space: a 960 x 860 technical plate (the dossier's picture zone, left 60, top 300 on the 1080 x 1920 frame).
// Origin top-left, y down, units = px of that plate. Engineering-drawing conventions: section cuts are hatched, hidden
// edges dashed, the one thing that matters right now is red (forces, current, flow, contact), everything else bone.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";
import { useScene } from "../../lib/timeline";

const mono = loadMono("normal", { weights: ["400", "600"], subsets: ["latin"] }).fontFamily;
export const BONE = "#ece6d8";
export const RED = "#e2453a";
export const STEEL = "#b9c2cc";
export const BRASS = "#d4a64a";
export const COPPER = "#c8794a";
export const DIM = "rgba(236,230,216,0.38)";
export const INK = "#141210";

const clampOpt = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// ---- time ---------------------------------------------------------------------------------------------------------
/** 0..1 progress of x between a and b (clamped); eased if `ease`. */
export const phase = (x: number, a: number, b: number, ease = true): number => {
  if (b <= a) return x >= b ? 1 : 0;
  const p = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return ease ? (p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2) : p;
};
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));

/**
 * The scene clock for a mechanism: t = seconds since the scene started; cue(word) = the second the narrator says
 * that word in this scene (first match, case and punctuation ignored), or `fallback` if it is never said;
 * dur = scene length in seconds.
 */
export const useMech = () => {
  const sc = useScene();
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9']/g, "");
  const cue = (word: string, fallback = 0) => {
    const w = sc.words.find((x) => norm(x.w) === norm(word)) || sc.words.find((x) => norm(x.w).startsWith(norm(word)));
    return w ? w.s : fallback;
  };
  return { t: f / fps, cue, dur: sc.frames / fps, fps };
};

// ---- stage ----------------------------------------------------------------------------------------------------------
/** The technical plate: faint blueprint grid, a title, an optional caption line under it. Children draw in plate px. */
export const MechStage: React.FC<{ title: string; note?: string; children: React.ReactNode }> = ({ title, note, children }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], clampOpt);
  return (
    <svg viewBox="0 0 960 860" width={960} height={860} style={{ position: "absolute", left: 60, top: 300, overflow: "visible", opacity: o }}>
      <defs>
        <pattern id="mk-grid" width="40" height="40" patternUnits="userSpaceOnUse">
          <path d="M 40 0 L 0 0 0 40" fill="none" stroke="rgba(236,230,216,0.06)" strokeWidth={1} />
        </pattern>
        <pattern id="mk-hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="12" stroke="rgba(236,230,216,0.45)" strokeWidth={2} />
        </pattern>
        <pattern id="mk-hatch-red" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
          <line x1="0" y1="0" x2="0" y2="12" stroke="rgba(226,69,58,0.6)" strokeWidth={2} />
        </pattern>
        <marker id="mk-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill={RED} />
        </marker>
        <marker id="mk-arrow-bone" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill={BONE} />
        </marker>
      </defs>
      <rect x={0} y={0} width={960} height={860} fill="rgba(20,18,16,0.82)" stroke="rgba(236,230,216,0.18)" strokeWidth={2} />
      <rect x={0} y={0} width={960} height={860} fill="url(#mk-grid)" />
      <text x={30} y={52} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={32} letterSpacing="0.12em">{title.toUpperCase().slice(0, 40)}</text>
      {note ? <text x={30} y={88} fill={DIM} fontFamily={mono} fontSize={22} letterSpacing="0.08em">{note.toUpperCase().slice(0, 60)}</text> : null}
      {children}
    </svg>
  );
};

// ---- parts ----------------------------------------------------------------------------------------------------------
type Tf = { x?: number; y?: number; rot?: number; ox?: number; oy?: number; scale?: number };
const tf = ({ x = 0, y = 0, rot = 0, ox = 0, oy = 0, scale = 1 }: Tf) =>
  `translate(${x} ${y}) rotate(${rot} ${ox} ${oy}) scale(${scale})`;

/** A solid part. `d` is an SVG path in the part's own coordinates; move/rotate it with x, y, rot (about ox, oy).
 * cut = draw it as a section cut (hatched, as in engineering drawings); hot = this part is the one acting now (red). */
export const Part: React.FC<Tf & { d: string; fill?: string; stroke?: string; cut?: boolean; hot?: boolean; dashed?: boolean; opacity?: number }> = ({
  d, fill, stroke, cut, hot, dashed, opacity = 1, ...t
}) => (
  <g transform={tf(t)} opacity={opacity}>
    <path d={d} fill={fill ?? "rgba(236,230,216,0.10)"} stroke={hot ? RED : stroke ?? BONE} strokeWidth={hot ? 4 : 3}
      strokeDasharray={dashed ? "10 8" : undefined} strokeLinejoin="round" />
    {cut ? <path d={d} fill={hot ? "url(#mk-hatch-red)" : "url(#mk-hatch)"} stroke="none" /> : null}
  </g>
);

/** Rectangle part (x, y = top-left in the part's frame before the transform). */
export const Block: React.FC<Tf & { w: number; h: number; r?: number; fill?: string; stroke?: string; cut?: boolean; hot?: boolean; dashed?: boolean; opacity?: number }> = ({
  w, h, r = 4, ...rest
}) => (
  <Part {...rest} d={`M ${r} 0 H ${w - r} Q ${w} 0 ${w} ${r} V ${h - r} Q ${w} ${h} ${w - r} ${h} H ${r} Q 0 ${h} 0 ${h - r} V ${r} Q 0 0 ${r} 0 Z`} />
);

/** A coil spring drawn between two points; it really stretches and compresses with them. */
export const Spring: React.FC<{ x1: number; y1: number; x2: number; y2: number; coils?: number; width?: number; hot?: boolean; color?: string }> = ({
  x1, y1, x2, y2, coils = 8, width = 40, hot, color,
}) => {
  const L = Math.hypot(x2 - x1, y2 - y1) || 1;
  const ux = (x2 - x1) / L, uy = (y2 - y1) / L, nx = -uy, ny = ux;
  const pts: string[] = [`${x1},${y1}`];
  const n = coils * 2;
  for (let i = 1; i < n; i++) {
    const s = (i / n) * L, side = i % 2 ? 1 : -1;
    pts.push(`${x1 + ux * s + nx * side * width / 2},${y1 + uy * s + ny * side * width / 2}`);
  }
  pts.push(`${x2},${y2}`);
  return <polyline points={pts.join(" ")} fill="none" stroke={hot ? RED : color ?? STEEL} strokeWidth={4} strokeLinejoin="round" />;
};

/** A spur gear: pitch radius r, n teeth, rotation in degrees. Meshing gears: angle2 = -angle1 * n1 / n2. */
export const Gear: React.FC<{ cx: number; cy: number; r: number; n: number; angle: number; hot?: boolean; color?: string }> = ({ cx, cy, r, n, angle, hot, color }) => {
  const h = Math.max(6, r * 0.12), pts: string[] = [], step = (Math.PI * 2) / n;
  for (let i = 0; i < n; i++) {
    const a = i * step;
    for (const [da, rr] of [[-0.5, r - h / 2], [-0.25, r - h / 2], [-0.14, r + h / 2], [0.14, r + h / 2], [0.25, r - h / 2]] as [number, number][])
      pts.push(`${(Math.cos(a + da * step) * rr).toFixed(1)},${(Math.sin(a + da * step) * rr).toFixed(1)}`);
  }
  const c = hot ? RED : color ?? BRASS;
  return (
    <g transform={`translate(${cx} ${cy}) rotate(${angle})`}>
      <path d={`M ${pts.join(" L ")} Z`} fill="rgba(212,166,74,0.16)" stroke={c} strokeWidth={3} />
      <circle r={r * 0.25} fill={INK} stroke={c} strokeWidth={3} />
      <line x1={0} y1={0} x2={r * 0.7} y2={0} stroke={c} strokeWidth={3} opacity={0.8} />
    </g>
  );
};

/** A force or motion arrow from (x1,y1) to (x2,y2), drawn growing with p (0..1). Red = a force acting now. */
export const Arrow: React.FC<{ x1: number; y1: number; x2: number; y2: number; p?: number; color?: "red" | "bone"; width?: number; label?: string }> = ({
  x1, y1, x2, y2, p = 1, color = "red", width = 5, label,
}) => {
  if (p <= 0.01) return null;
  const x = lerp(x1, x2, p), y = lerp(y1, y2, p);
  return (
    <g>
      <line x1={x1} y1={y1} x2={x} y2={y} stroke={color === "red" ? RED : BONE} strokeWidth={width} strokeLinecap="round"
        markerEnd={`url(#${color === "red" ? "mk-arrow" : "mk-arrow-bone"})`} />
      {label ? <text x={x + 12} y={y - 10} fill={color === "red" ? RED : BONE} fontFamily={mono} fontWeight={600} fontSize={26} opacity={p}>{label.toUpperCase()}</text> : null}
    </g>
  );
};

/** Something flowing along a path (current, air, water, light): dots moving at `speed` px/s from second `t0`.
 * on = 0..1 fades the flow in/out (e.g. current only flows once the contacts touch). */
export const Flow: React.FC<{ d: string; length: number; t: number; t0?: number; speed?: number; on?: number; gap?: number; color?: string; r?: number }> = ({
  d, length, t, t0 = 0, speed = 220, on = 1, gap = 46, color = RED, r = 7,
}) => {
  if (on <= 0.01) return null;
  const off = ((t - t0) * speed) % gap;
  return (
    <g opacity={on}>
      <path d={d} fill="none" stroke={color} strokeOpacity={0.25} strokeWidth={3} />
      <path d={d} fill="none" stroke={color} strokeWidth={r * 2} strokeLinecap="round" strokeDasharray={`0.1 ${gap}`}
        strokeDashoffset={-off} pathLength={undefined} style={{ filter: `drop-shadow(0 0 8px ${color})` }} />
      <desc>{`flow length ${length}`}</desc>
    </g>
  );
};

/** A glow: a contact closing, a lamp lighting, heat. k = 0..1 intensity. */
export const Glow: React.FC<{ cx: number; cy: number; r?: number; k: number; color?: string }> = ({ cx, cy, r = 26, k, color = RED }) =>
  k <= 0.01 ? null : (
    <g opacity={k}>
      <circle cx={cx} cy={cy} r={r * 2.2} fill={color} opacity={0.18} />
      <circle cx={cx} cy={cy} r={r} fill={color} opacity={0.55} style={{ filter: `drop-shadow(0 0 ${18 * k}px ${color})` }} />
    </g>
  );

/** A pointer to a part: dot at (x,y), leader to (lx,ly), label. Appears with p (0..1). At most 2 on screen at once. */
export const Callout: React.FC<{ x: number; y: number; lx: number; ly: number; text: string; p?: number; hot?: boolean }> = ({ x, y, lx, ly, text, p = 1, hot }) => {
  if (p <= 0.01) return null;
  const c = hot ? RED : BONE;
  return (
    <g opacity={Math.min(1, p * 1.4)}>
      <circle cx={x} cy={y} r={7} fill={c} />
      <polyline points={`${x},${y} ${lerp(x, lx, p)},${lerp(y, ly, p)}`} fill="none" stroke={c} strokeWidth={3} />
      <text x={lx + (lx >= x ? 10 : -10)} y={ly + 9} textAnchor={lx >= x ? "start" : "end"} fill={c} fontFamily={mono} fontWeight={600}
        fontSize={28} letterSpacing="0.06em" style={{ paintOrder: "stroke", stroke: INK, strokeWidth: 8 }}>{text.toUpperCase().slice(0, 26)}</text>
    </g>
  );
};

/** A dimension line with its value (only values the narrator says). */
export const Dim: React.FC<{ x1: number; y1: number; x2: number; y2: number; text: string; p?: number }> = ({ x1, y1, x2, y2, text, p = 1 }) => {
  if (p <= 0.01) return null;
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
  return (
    <g opacity={p}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke={BONE} strokeWidth={2} markerStart="url(#mk-arrow-bone)" markerEnd="url(#mk-arrow-bone)" />
      <text x={mx + 12} y={my + 8} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={26}
        style={{ paintOrder: "stroke", stroke: INK, strokeWidth: 8 }}>{text.toUpperCase()}</text>
    </g>
  );
};

/** A plain label in plate coordinates. */
export const Text: React.FC<{ x: number; y: number; text: string; size?: number; hot?: boolean; anchor?: "start" | "middle" | "end"; o?: number }> = ({
  x, y, text, size = 28, hot, anchor = "start", o = 1,
}) => (
  <text x={x} y={y} textAnchor={anchor} opacity={o} fill={hot ? RED : BONE} fontFamily={mono} fontWeight={600} fontSize={size}
    letterSpacing="0.06em" style={{ paintOrder: "stroke", stroke: INK, strokeWidth: 8 }}>{text.toUpperCase()}</text>
);

/** A wire / pipe / linkage drawn as a line path (not solid). */
export const Line: React.FC<{ d: string; hot?: boolean; dashed?: boolean; width?: number; color?: string; opacity?: number }> = ({ d, hot, dashed, width = 4, color, opacity = 1 }) => (
  <path d={d} fill="none" stroke={hot ? RED : color ?? BONE} strokeWidth={width} strokeDasharray={dashed ? "10 8" : undefined}
    strokeLinecap="round" strokeLinejoin="round" opacity={opacity} />
);

/** A group moved / rotated as one rigid body. */
export const Rigid: React.FC<Tf & { children: React.ReactNode; opacity?: number }> = ({ children, opacity = 1, ...t }) => (
  <g transform={tf(t)} opacity={opacity}>{children}</g>
);

/** The step ribbon at the bottom of the plate: which stage of the process we are in (1-4 short labels). */
export const Steps: React.FC<{ labels: string[]; active: number }> = ({ labels, active }) => {
  const w = 900 / Math.max(1, labels.length);
  return (
    <g>
      {labels.map((l, i) => (
        <g key={i}>
          <rect x={30 + i * w} y={800} width={w - 12} height={40} rx={6} fill={i === active ? "rgba(226,69,58,0.22)" : "rgba(236,230,216,0.05)"}
            stroke={i === active ? RED : "rgba(236,230,216,0.25)"} strokeWidth={2} />
          <text x={30 + i * w + (w - 12) / 2} y={828} textAnchor="middle" fill={i === active ? RED : DIM} fontFamily={mono} fontWeight={600}
            fontSize={22} letterSpacing="0.06em">{`${i + 1} ${l.toUpperCase().slice(0, 18)}`}</text>
        </g>
      ))}
    </g>
  );
};
