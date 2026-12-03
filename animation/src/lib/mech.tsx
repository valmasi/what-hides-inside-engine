// Deterministic watch-mechanism primitives (generic design drawn by the studio; illustrative proportions).
import React from "react";
import { color } from "./theme";

export const brass = "#d9a441";
export const steel = "#aeb9d6";
export const ruby = "#ff4d6d";

/** Gear outline: n teeth, pitch radius r, tooth height h. Rotation in degrees. */
export const gearPath = (n: number, r: number, h: number) => {
  const pts: string[] = [];
  const step = (Math.PI * 2) / n;
  for (let i = 0; i < n; i++) {
    const a = i * step;
    const seq: [number, number][] = [[a - step * 0.5, r - h * 0.5], [a - step * 0.28, r - h * 0.5], [a - step * 0.16, r + h * 0.5], [a + step * 0.16, r + h * 0.5], [a + step * 0.28, r - h * 0.5]];
    for (const [ang, rad] of seq) pts.push(`${(Math.cos(ang) * rad).toFixed(2)},${(Math.sin(ang) * rad).toFixed(2)}`);
  }
  return "M " + pts.join(" L ") + " Z";
};

export const Gear: React.FC<{ x: number; y: number; r: number; n: number; rot: number; c?: string; h?: number; spokes?: number; label?: string; glow?: boolean; opacity?: number }> = ({ x, y, r, n, rot, c = brass, h, spokes = 5, glow, opacity = 1 }) => {
  const th = h ?? Math.max(6, r * 0.09);
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`} opacity={opacity}>
      <path d={gearPath(n, r, th)} fill={c} fillOpacity={0.22} stroke={c} strokeWidth={2.5} style={glow ? { filter: `drop-shadow(0 0 12px ${c})` } : undefined} />
      <circle r={r * 0.72} fill="none" stroke={c} strokeWidth={2} opacity={0.7} />
      {Array.from({ length: spokes }, (_, i) => {
        const a = (i / spokes) * Math.PI * 2;
        return <line key={i} x1={Math.cos(a) * r * 0.18} y1={Math.sin(a) * r * 0.18} x2={Math.cos(a) * r * 0.72} y2={Math.sin(a) * r * 0.72} stroke={c} strokeWidth={Math.max(3, r * 0.05)} opacity={0.8} />;
      })}
      <circle r={r * 0.18} fill={color.ground} stroke={c} strokeWidth={2.5} />
      <circle r={Math.max(3, r * 0.06)} fill={ruby} />
    </g>
  );
};

/** Archimedean spiral for a mainspring / hairspring. tight: 0 relaxed .. 1 fully wound (coils pulled to the arbor). */
export const spiralPath = (turns: number, r0: number, r1: number, tight: number, phase = 0) => {
  const pts: string[] = [];
  const N = Math.round(turns * 60);
  for (let i = 0; i <= N; i++) {
    const u = i / N;
    const outer = r1 * (1 - 0.45 * tight);
    const rr = r0 + (outer - r0) * Math.pow(u, 1 + tight * 1.4);
    const a = u * turns * Math.PI * 2 + phase;
    pts.push(`${(Math.cos(a) * rr).toFixed(1)},${(Math.sin(a) * rr).toFixed(1)}`);
  }
  return "M " + pts.join(" L ");
};

/** Lever escapement state at time t (seconds of *displayed* time). f = displayed oscillation frequency (Hz).
 *  Returns balance angle (deg), fork angle (deg), escape wheel angle (deg), and whether an impulse is happening. */
export const escapementState = (t: number, f: number, amp = 220, teeth = 15) => {
  const theta = amp * Math.sin(2 * Math.PI * f * t);
  const beats = 2 * f * t; // two beats per oscillation, at the balance's centre crossings
  const k = Math.floor(beats + 0.5); // nearest crossing
  const d = beats - k; // -0.5..0.5
  const win = 0.14;
  const x = Math.min(1, Math.max(0, (d + win / 2) / win));
  const q = x * x * (3 - 2 * x);
  const half = 360 / teeth / 2;
  const pos = (n: number) => (((n % 2) + 2) % 2 === 0 ? 1 : -1);
  return {
    theta,
    fork: 9 * (pos(k - 1) + (pos(k) - pos(k - 1)) * q),
    escape: half * (k - 1 + q),
    impulse: Math.abs(d) < win / 2,
    beat: k,
  };
};

/** Escape wheel with club-shaped (asymmetric) teeth. */
export const EscapeWheel: React.FC<{ x: number; y: number; r: number; rot: number; teeth?: number; c?: string }> = ({ x, y, r, rot, teeth = 15, c = steel }) => {
  const pts: string[] = [];
  for (let i = 0; i < teeth; i++) {
    const a = (i / teeth) * Math.PI * 2;
    const st = (Math.PI * 2) / teeth;
    const P = (ang: number, rad: number) => `${(Math.cos(ang) * rad).toFixed(1)},${(Math.sin(ang) * rad).toFixed(1)}`;
    pts.push(P(a, r * 0.78), P(a + st * 0.55, r * 1.0), P(a + st * 0.75, r * 1.0), P(a + st * 0.62, r * 0.78));
  }
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <path d={"M " + pts.join(" L ") + " Z"} fill={c} fillOpacity={0.2} stroke={c} strokeWidth={2.5} />
      {[0, 1, 2, 3].map((i) => <line key={i} x1={0} y1={0} x2={Math.cos((i * Math.PI) / 2) * r * 0.75} y2={Math.sin((i * Math.PI) / 2) * r * 0.75} stroke={c} strokeWidth={5} opacity={0.7} />)}
      <circle r={r * 0.14} fill={color.ground} stroke={c} strokeWidth={2.5} />
      <circle r={5} fill={ruby} />
    </g>
  );
};

/** Pallet fork: pivot at (x,y), pallets towards (px,py) side, fork towards the balance. */
export const PalletFork: React.FC<{ x: number; y: number; rot: number; armL?: number; toBalance?: number; c?: string }> = ({ x, y, rot, armL = 150, toBalance = 260, c = steel }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    {/* anchor arms */}
    <path d={`M 0 0 L ${-armL} ${armL * 0.55} M 0 0 L ${armL} ${armL * 0.55}`} stroke={c} strokeWidth={14} strokeLinecap="round" />
    <rect x={-armL - 9} y={armL * 0.55 - 4} width={18} height={44} rx={3} fill={ruby} transform={`rotate(-12 ${-armL} ${armL * 0.55})`} />
    <rect x={armL - 9} y={armL * 0.55 - 4} width={18} height={44} rx={3} fill={ruby} transform={`rotate(12 ${armL} ${armL * 0.55})`} />
    {/* lever and fork horns */}
    <path d={`M 0 0 L 0 ${-toBalance}`} stroke={c} strokeWidth={12} strokeLinecap="round" />
    <path d={`M -22 ${-toBalance - 26} L -10 ${-toBalance} L 10 ${-toBalance} L 22 ${-toBalance - 26}`} stroke={c} strokeWidth={9} fill="none" strokeLinecap="round" />
    <circle r={14} fill={color.ground} stroke={c} strokeWidth={3} />
  </g>
);

/** Balance wheel + hairspring. theta in degrees. */
export const Balance: React.FC<{ x: number; y: number; r: number; theta: number; spring?: boolean; c?: string }> = ({ x, y, r, theta, spring = true, c = brass }) => (
  <g transform={`translate(${x} ${y})`}>
    {spring && <path d={spiralPath(7, r * 0.1, r * 0.62, 0.2 + 0.12 * Math.sin((theta * Math.PI) / 220), (theta * Math.PI) / 180 * 0.5)} fill="none" stroke={color.signal} strokeWidth={2} opacity={0.85} />}
    <g transform={`rotate(${theta})`}>
      <circle r={r} fill="none" stroke={c} strokeWidth={r * 0.09} />
      {[0, 1, 2].map((i) => <line key={i} x1={0} y1={0} x2={Math.cos((i * 2 * Math.PI) / 3) * r} y2={Math.sin((i * 2 * Math.PI) / 3) * r} stroke={c} strokeWidth={r * 0.05} />)}
      {Array.from({ length: 12 }, (_, i) => <circle key={i} cx={Math.cos((i / 12) * Math.PI * 2) * r} cy={Math.sin((i / 12) * Math.PI * 2) * r} r={r * 0.045} fill={c} />)}
      <circle r={r * 0.16} fill={color.ground} stroke={c} strokeWidth={3} />
      {/* impulse pin on the roller, points down towards the fork */}
      <circle cx={0} cy={r * 0.22} r={r * 0.04} fill={ruby} />
    </g>
  </g>
);
