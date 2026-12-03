// Bright-style mechanical and science drawings (plain SVG, original work): gears, mainspring, balance wheel,
// pallet lever, clock face, rulers, spectra, counters and step lists. All sized in 1080x1920 frame pixels.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp } from "./motion";
import { display, YELLOW } from "./Text";

export function gearPath(r: number, teeth: number, depth: number) {
  const n = teeth * 4;
  const pts: string[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const rr = i % 4 < 2 ? r : r - depth;
    pts.push(`${(Math.cos(a) * rr).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`);
  }
  return "M" + pts.join("L") + "Z";
}

/** A shiny brass gear centred on (x, y), rotated `angle` degrees. */
export const Gear: React.FC<{ x: number; y: number; r: number; teeth?: number; angle?: number; color?: [string, string]; hub?: string; glow?: number }> = ({
  x, y, r, teeth = 18, angle = 0, color = ["#ffe39a", "#d39a2c"], hub = "#7a4b12", glow = 0,
}) => {
  const id = `g${Math.round(x)}${Math.round(y)}${Math.round(r)}`;
  return (
    <svg width={r * 2 + 20} height={r * 2 + 20} viewBox={`${-r - 10} ${-r - 10} ${r * 2 + 20} ${r * 2 + 20}`}
      style={{ position: "absolute", left: x - r - 10, top: y - r - 10, overflow: "visible",
        filter: `drop-shadow(0 14px 18px rgba(0,0,0,0.35))${glow ? ` drop-shadow(0 0 ${20 * glow}px ${YELLOW})` : ""}` }}>
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor={color[0]} /><stop offset="1" stopColor={color[1]} />
        </linearGradient>
      </defs>
      <g transform={`rotate(${angle})`}>
        <path d={gearPath(r, teeth, Math.max(8, r * 0.14))} fill={`url(#${id})`} stroke="rgba(90,55,10,0.55)" strokeWidth={3} />
        <circle r={r * 0.62} fill="none" stroke="rgba(120,80,10,0.35)" strokeWidth={r * 0.08} />
        {[0, 1, 2, 3, 4].map((k) => (
          <ellipse key={k} cx={Math.cos((k / 5) * Math.PI * 2) * r * 0.4} cy={Math.sin((k / 5) * Math.PI * 2) * r * 0.4} rx={r * 0.13} ry={r * 0.13}
            fill="rgba(80,45,5,0.35)" />
        ))}
        <circle r={r * 0.16} fill={hub} />
        <circle r={r * 0.07} fill="#ffe8b0" />
      </g>
    </svg>
  );
};

/** Coiled mainspring inside a barrel drum. `wind` 0..1: 0 relaxed (loose, wide), 1 fully wound (tight round the arbor). */
export const Barrel: React.FC<{ x: number; y: number; r: number; wind: number; angle?: number; glow?: number }> = ({ x, y, r, wind, angle = 0, glow = 0 }) => {
  const turns = 6 + 4 * wind;
  const inner = r * 0.16;
  const outer = r * (0.92 - 0.42 * wind);
  const pts: string[] = [];
  const N = 260;
  for (let i = 0; i <= N; i++) {
    const t = i / N;
    const th = t * turns * Math.PI * 2;
    const rr = inner + (outer - inner) * t;
    pts.push(`${(Math.cos(th) * rr).toFixed(1)},${(Math.sin(th) * rr).toFixed(1)}`);
  }
  return (
    <svg width={r * 2 + 40} height={r * 2 + 40} viewBox={`${-r - 20} ${-r - 20} ${r * 2 + 40} ${r * 2 + 40}`}
      style={{ position: "absolute", left: x - r - 20, top: y - r - 20, overflow: "visible", filter: "drop-shadow(0 18px 24px rgba(0,0,0,0.35))" }}>
      <circle r={r} fill="rgba(20,24,60,0.55)" stroke="#ffd36b" strokeWidth={14} />
      <path d={gearPath(r + 16, 40, 12)} fill="none" stroke="#e9b44c" strokeWidth={8} transform={`rotate(${angle})`} />
      <g transform={`rotate(${angle})`}>
        <polyline points={pts.join(" ")} fill="none" stroke="#dfe9ff" strokeWidth={9} strokeLinecap="round"
          style={{ filter: `drop-shadow(0 0 ${6 + 26 * glow}px ${glow > 0.05 ? YELLOW : "#9fd8ff"})` }} />
      </g>
      <circle r={inner * 0.9} fill="#c98b25" stroke="#ffe3a0" strokeWidth={6} />
    </svg>
  );
};

/** Balance wheel seen from above, swinging by `angle` degrees. */
export const Balance: React.FC<{ x: number; y: number; r: number; angle: number; glow?: number }> = ({ x, y, r, angle, glow = 0 }) => (
  <svg width={r * 2 + 40} height={r * 2 + 40} viewBox={`${-r - 20} ${-r - 20} ${r * 2 + 40} ${r * 2 + 40}`}
    style={{ position: "absolute", left: x - r - 20, top: y - r - 20, overflow: "visible", filter: `drop-shadow(0 16px 20px rgba(0,0,0,0.35)) drop-shadow(0 0 ${24 * glow}px #7df9ff)` }}>
    {/* hairspring */}
    <path d={Array.from({ length: 120 }, (_, i) => { const t = i / 119; const th = t * 5 * Math.PI * 2 + (angle * Math.PI) / 360; const rr = r * 0.1 + r * 0.32 * t;
      return `${i ? "L" : "M"}${(Math.cos(th) * rr).toFixed(1)},${(Math.sin(th) * rr).toFixed(1)}`; }).join("")} fill="none" stroke="#a9c7ff" strokeWidth={4} />
    <g transform={`rotate(${angle})`}>
      <circle r={r} fill="none" stroke="#ffd36b" strokeWidth={r * 0.13} />
      {[0, 120, 240].map((a) => <rect key={a} x={-r * 0.04} y={-r} width={r * 0.08} height={r} fill="#e9b44c" transform={`rotate(${a})`} />)}
      {Array.from({ length: 12 }, (_, i) => <circle key={i} cx={Math.cos((i / 12) * Math.PI * 2) * r} cy={Math.sin((i / 12) * Math.PI * 2) * r} r={r * 0.05} fill="#fff3c4" />)}
      <circle cx={0} cy={-r * 0.2} r={r * 0.06} fill="#ff2e63" />
    </g>
    <circle r={r * 0.08} fill="#ff2e63" stroke="#fff" strokeWidth={4} />
  </svg>
);

/** Escape wheel (hooked teeth) with the pallet lever and its two red jewels. `lever` -1..1 tilts the fork. */
export const Escapement: React.FC<{ x: number; y: number; r: number; angle: number; lever: number; flash?: number }> = ({ x, y, r, angle, lever, flash = 0 }) => {
  const teeth = 15;
  const pts: string[] = [];
  for (let i = 0; i < teeth; i++) {
    const a0 = (i / teeth) * Math.PI * 2;
    const a1 = a0 + (Math.PI * 2) / teeth * 0.75;
    const tip = a0 + (Math.PI * 2) / teeth * 0.15;
    pts.push(`${Math.cos(a0) * r * 0.78},${Math.sin(a0) * r * 0.78}`, `${Math.cos(tip) * r},${Math.sin(tip) * r}`, `${Math.cos(a1) * r * 0.78},${Math.sin(a1) * r * 0.78}`);
  }
  const L = r * 1.5;
  return (
    <svg width={r * 4} height={r * 4} viewBox={`${-r * 1.4} ${-r * 2.6} ${r * 4} ${r * 4}`}
      style={{ position: "absolute", left: x - r * 1.4, top: y - r * 2.6, overflow: "visible", filter: "drop-shadow(0 14px 18px rgba(0,0,0,0.35))" }}>
      <g transform={`rotate(${angle})`}>
        <polygon points={pts.join(" ")} fill="#e8eefc" stroke="#7d8db8" strokeWidth={3} />
        <circle r={r * 0.5} fill="none" stroke="#b9c6e8" strokeWidth={r * 0.1} />
        <circle r={r * 0.12} fill="#7d8db8" />
      </g>
      {/* pallet fork pivots above the wheel */}
      <g transform={`translate(${r * 0.2}, ${-r * 1.55}) rotate(${lever * 9})`}>
        <path d={`M ${-L * 0.55} ${r * 0.55} L 0 0 L ${L * 0.55} ${r * 0.55}`} stroke="#ffd36b" strokeWidth={r * 0.14} fill="none" strokeLinecap="round" />
        <rect x={-r * 0.06} y={-r * 0.9} width={r * 0.12} height={r * 0.9} fill="#ffd36b" rx={r * 0.05} />
        {[-1, 1].map((s) => (
          <rect key={s} x={s * L * 0.55 - r * 0.07} y={r * 0.5} width={r * 0.14} height={r * 0.26} rx={r * 0.03} fill="#ff2e63"
            stroke="#fff" strokeWidth={3} style={{ filter: `drop-shadow(0 0 ${8 + 30 * flash}px #ff2e63)` }} />
        ))}
        <circle r={r * 0.1} fill="#fff" />
      </g>
    </svg>
  );
};

/** Clock face with minute and hour hands (degrees, 0 = 12 o'clock). */
export const ClockFace: React.FC<{ x: number; y: number; r: number; minute: number; hour: number; hiMinute?: boolean; hiHour?: boolean }> = ({
  x, y, r, minute, hour, hiMinute, hiHour,
}) => (
  <svg width={r * 2 + 40} height={r * 2 + 40} viewBox={`${-r - 20} ${-r - 20} ${r * 2 + 40} ${r * 2 + 40}`}
    style={{ position: "absolute", left: x - r - 20, top: y - r - 20, overflow: "visible", filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.35))" }}>
    <circle r={r + 14} fill="#ffd36b" />
    <circle r={r} fill="#fffaf0" />
    {Array.from({ length: 60 }, (_, i) => (
      <rect key={i} x={-3} y={-r + 10} width={i % 5 ? 4 : 10} height={i % 5 ? 16 : 36} fill="#2a2250" transform={`rotate(${i * 6})`} />
    ))}
    <rect x={-14} y={-r * 0.52} width={28} height={r * 0.6} rx={14} fill={hiHour ? "#ff2e63" : "#2a2250"} transform={`rotate(${hour})`} />
    <rect x={-9} y={-r * 0.82} width={18} height={r * 0.9} rx={9} fill={hiMinute ? "#3a7bff" : "#2a2250"} transform={`rotate(${minute})`} />
    <circle r={20} fill="#ff2e63" stroke="#fff" strokeWidth={6} />
  </svg>
);

/** Big counting number. */
export const Counter: React.FC<{ to: number; from?: number; at?: number; dur?: number; prefix?: string; suffix?: string; size?: number; color?: string }> = ({
  to, from = 0, at = 0, dur = 30, prefix = "", suffix = "", size = 160, color = "#fff",
}) => {
  const f = useCurrentFrame();
  const v = interpolate(f, [at, at + dur], [from, to], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
  return (
    <div style={{ fontFamily: display, fontWeight: 900, fontSize: size, color, lineHeight: 1, textAlign: "center",
      textShadow: "0 8px 0 rgba(0,0,0,0.25), 0 0 40px rgba(255,255,255,0.35)", opacity: f >= at ? 1 : 0 }}>
      {Math.round(v) === Math.round(to) ? prefix : ""}{Math.round(v).toLocaleString("en-GB")}{Math.round(v) === Math.round(to) ? suffix : ""}
    </div>
  );
};

/** Log-scale size ruler from 5 mm down to 1 nm, with labelled markers that slide in. */
// minX/maxX: where labels may sit (svg x; the default keeps them inside a 1080-wide Short); boxW: label box width;
// lift: raise (up) or lower (down) one label to clear a neighbour.
export const SizeRuler: React.FC<{ y: number; marks: { at: number; label: string; color: string; frame: number; up?: boolean; lift?: number }[]; fill?: number;
  minX?: number; maxX?: number; boxW?: number }> = ({ y, marks, fill = 1, minX = 0, maxX = 1080, boxW = 580 }) => {
  const f = useCurrentFrame();
  // log10 metres: 5 mm = -2.3, 1 nm = -9
  const x0 = 110, x1 = 970;
  const X = (logm: number) => x0 + ((-2.3 - logm) / (9 - 2.3)) * (x1 - x0);
  const ticks = [{ l: -2.3, t: "5 mm" }, { l: -3, t: "1 mm" }, { l: -4, t: "100 µm" }, { l: -5, t: "10 µm" }, { l: -6, t: "1 µm" }, { l: -7, t: "100 nm" }, { l: -8, t: "10 nm" }, { l: -9, t: "1 nm" }];
  const w = interpolate(fill, [0, 1], [0, x1 - x0]);
  return (
    <svg width={1080} height={420} style={{ position: "absolute", left: 0, top: y - 210, overflow: "visible" }}>
      <rect x={x0 - 20} y={166} width={x1 - x0 + 40} height={92} rx={24} fill="rgba(255,255,255,0.95)" style={{ filter: "drop-shadow(0 12px 20px rgba(0,0,0,0.3))" }} />
      <rect x={x0} y={232} width={w} height={10} rx={5} fill="#3a7bff" />
      {ticks.map((t) => (
        <g key={t.t}>
          <rect x={X(t.l) - 2} y={176} width={4} height={34} fill="#1a1440" />
          <text x={X(t.l)} y={232} textAnchor="middle" fontFamily={display} fontWeight={800} fontSize={25} fill="#1a1440">{t.t}</text>
        </g>
      ))}
      {marks.map((m, i) => {
        const p = interpolate(f, [m.frame, m.frame + 14], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
        const up = m.up ?? i % 2 === 0;
        const yy = up ? 150 - (m.lift ?? 0) : 270 + (m.lift ?? 0);
        return (
          <g key={i} opacity={p} transform={`translate(0, ${(1 - p) * (up ? -40 : 40)})`}>
            <path d={`M ${X(m.at)} ${up ? 168 : 252} L ${X(m.at)} ${yy}`} stroke={m.color} strokeWidth={8} strokeLinecap="round" />
            <circle cx={X(m.at)} cy={up ? 168 : 252} r={12} fill={m.color} stroke="#fff" strokeWidth={4} />
            <foreignObject x={Math.min(Math.max(X(m.at) - boxW / 2, minX), maxX - boxW)} y={up ? yy - 96 : yy + 6} width={boxW} height={96}>
              <div style={{ display: "flex", justifyContent: "center" }}>
                <div style={{ background: m.color, color: "#fff", fontFamily: display, fontWeight: 900, fontSize: 40, padding: "8px 24px", borderRadius: 40,
                  whiteSpace: "nowrap", boxShadow: "0 8px 18px rgba(0,0,0,0.3)" }}>{m.label}</div>
              </div>
            </foreignObject>
          </g>
        );
      })}
    </svg>
  );
};

/** Animated "spectrum" trace: a light-absorption fingerprint drawn left to right. */
export const Spectrum: React.FC<{ x: number; y: number; w: number; h: number; at?: number; color?: string; peaks: [number, number, number][] }> = ({
  x, y, w, h, at = 0, color = "#ffe14d", peaks,
}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [at, at + 40], [0, 1], clamp);
  const N = 200;
  const pts: string[] = [];
  for (let i = 0; i <= N * p; i++) {
    const t = i / N;
    let v = 0.08 + 0.03 * Math.sin(t * 40);
    for (const [c, a, wd] of peaks) v += a * Math.exp(-((t - c) ** 2) / (2 * wd * wd));
    pts.push(`${(t * w).toFixed(1)},${(h - v * h).toFixed(1)}`);
  }
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: x, top: y, overflow: "visible" }}>
      <rect x={-24} y={-24} width={w + 48} height={h + 48} rx={30} fill="rgba(10,20,60,0.55)" stroke="rgba(255,255,255,0.4)" strokeWidth={3} />
      {Array.from({ length: 6 }, (_, i) => <line key={i} x1={0} x2={w} y1={(h / 6) * i} y2={(h / 6) * i} stroke="rgba(255,255,255,0.12)" strokeWidth={2} />)}
      <polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round"
        style={{ filter: `drop-shadow(0 0 14px ${color})` }} />
    </svg>
  );
};

/** Vertical step list that lights up one by one at given frames. */
export const Steps: React.FC<{ x: number; y: number; gap?: number; items: { label: string; at: number; icon?: React.ReactNode; color?: string }[]; active?: number }> = ({
  x, y, gap = 190, items, active,
}) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <>
      <div style={{ position: "absolute", left: x + 56, top: y + 60, width: 10, height: gap * (items.length - 1), borderRadius: 5, background: "rgba(255,255,255,0.35)" }} />
      {items.map((it, i) => {
        const p = interpolate(f, [it.at, it.at + 0.4 * fps], [0, 1], clamp);
        const on = active === undefined ? f >= it.at : i === active;
        return (
          <div key={i} style={{ position: "absolute", left: x, top: y + i * gap, display: "flex", alignItems: "center", gap: 28, opacity: 0.35 + 0.65 * p,
            transform: `translateX(${(1 - p) * 60}px) scale(${on ? 1.04 : 0.96})` }}>
            <div style={{ width: 122, height: 122, borderRadius: 61, background: on ? it.color ?? "#00c271" : "rgba(255,255,255,0.25)", display: "flex",
              alignItems: "center", justifyContent: "center", boxShadow: on ? `0 0 40px ${it.color ?? "#00c271"}` : "none", border: "6px solid #fff" }}>{it.icon}</div>
            <div style={{ fontFamily: display, fontWeight: 900, fontSize: 56, color: "#fff", textShadow: "0 5px 0 rgba(0,0,0,0.3)", whiteSpace: "nowrap" }}>{it.label}</div>
          </div>
        );
      })}
    </>
  );
};

/** Simple plastic water bottle (original drawing). */
export const Bottle: React.FC<{ x: number; y: number; h: number; fill?: number }> = ({ x, y, h, fill = 0.7 }) => {
  const w = h * 0.38;
  return (
    <svg width={w} height={h} viewBox="0 0 100 260" style={{ position: "absolute", left: x - w / 2, top: y - h / 2, overflow: "visible", filter: "drop-shadow(0 18px 24px rgba(0,0,0,0.35))" }}>
      <defs>
        <clipPath id="bt"><path d="M38 0 H62 V22 Q62 34 76 44 Q96 58 96 84 V246 Q96 260 82 260 H18 Q4 260 4 246 V84 Q4 58 24 44 Q38 34 38 22 Z" /></clipPath>
      </defs>
      <path d="M38 0 H62 V22 Q62 34 76 44 Q96 58 96 84 V246 Q96 260 82 260 H18 Q4 260 4 246 V84 Q4 58 24 44 Q38 34 38 22 Z" fill="rgba(200,235,255,0.55)" stroke="#fff" strokeWidth={4} />
      <rect x={0} y={260 - 230 * fill} width={100} height={260} fill="rgba(60,160,255,0.65)" clipPath="url(#bt)" />
      <rect x={34} y={-14} width={32} height={20} rx={4} fill="#3a7bff" />
      <rect x={4} y={120} width={92} height={56} fill="rgba(255,255,255,0.9)" />
      <rect x={16} y={140} width={68} height={8} rx={4} fill="#3a7bff" />
    </svg>
  );
};
