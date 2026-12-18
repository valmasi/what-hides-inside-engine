// Animated physics diagrams for the dossier format (owner's visual plan, 2026-12-17): mechanisms are shown as moving,
// physically-timed technical drawings, never as a static symbol. Every number drawn here comes from props that the
// pipeline checks against the spoken narration. Drawn inside the picture zone (960 x 860 at left 60, top 300).
import React, { useMemo } from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { getLength, getPointAtLength as rawPoint, getTangentAtLength as rawTangent } from "@remotion/paths";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";
import { loadFont as loadSerif } from "@remotion/google-fonts/LibreBaskerville";
import { spring, useVideoConfig } from "remotion";
import { useScene } from "../../lib/timeline";

const mono = loadMono("normal", { weights: ["400", "600"], subsets: ["latin"] }).fontFamily;
const serifD = loadSerif("normal", { weights: ["700"], subsets: ["latin"] }).fontFamily;
const BONE = "#ece6d8";
const RED = "#e2453a";
const DIM = "rgba(236,230,216,0.35)";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const getPointAtLength = (d: string, l: number) => rawPoint(d, l) ?? { x: 0, y: 0 };
const getTangentAtLength = (d: string, l: number) => rawTangent(d, l) ?? { x: 1, y: 0 };

const Zone: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg viewBox="0 0 960 860" width={960} height={860} style={{ position: "absolute", left: 60, top: 300, overflow: "visible" }}>
    {children}
  </svg>
);

const Label: React.FC<{ x: number; y: number; text: string; color?: string; size?: number; anchor?: "start" | "middle" | "end"; o?: number }> = ({
  x, y, text, color = BONE, size = 40, anchor = "start", o = 1,
}) => (
  <text x={x} y={y} fill={color} opacity={o} fontFamily={mono} fontWeight={600} fontSize={size} letterSpacing="0.12em" textAnchor={anchor}>{text}</text>
);

/** Positions along a track for every frame: a chain-lift climb at constant speed, then free motion under gravity
 *  (speed from energy conservation, v = sqrt(2 g drop)), integrated along the path's arc length. */
function ride(d: string, frames: number, liftEnd: number, peakAt: number) {
  const len = getLength(d);
  const pts: { s: number; v: number }[] = [];
  const yPeak = getPointAtLength(d, peakAt * len).y;
  let s = 0;
  let v = 0;
  const lift = (peakAt * len) / Math.max(1, liftEnd);
  const g = 0.4;
  for (let f = 0; f < frames; f++) {
    if (f < liftEnd) {
      s = Math.min(peakAt * len, s + lift);
      v = lift;
    } else {
      const y = getPointAtLength(d, Math.min(len, s)).y;
      v = Math.sqrt(Math.max(0.6, 2 * g * (y - yPeak)) + 0.5);
      s = Math.min(len, s + v);
    }
    pts.push({ s, v });
  }
  return { len, pts, yPeak };
}

/** Height turns into speed: a train climbs, crests, drops; HEIGHT and SPEED bars trade in real time. */
export const EnergyTrack: React.FC<{ dur: number; fo: number }> = ({ dur, fo }) => {
  const f = useCurrentFrame() + fo;
  const d = "M 30 700 L 140 700 C 220 700 300 200 380 180 C 460 160 520 760 620 760 C 720 760 800 520 930 520";
  const draw = interpolate(f, [0, 20], [0, 1], clamp);
  const { len, pts, yPeak } = useMemo(() => ride(d, Math.max(2, dur), Math.round(dur * 0.38), 0.37), [dur]);
  const k = Math.max(0, Math.min(pts.length - 1, f));
  const p = getPointAtLength(d, pts[k].s);
  const base = 760;
  const height = Math.max(0, Math.min(1, (base - p.y) / (base - yPeak)));
  const vmax = Math.max(...pts.map((x) => x.v));
  const speed = f < Math.round(dur * 0.38) ? 0.08 : Math.min(1, pts[k].v / vmax);
  const bar = (y: number, label: string, val: number, color: string) => (
    <g>
      <Label x={40} y={y - 14} text={label} size={36} />
      <rect x={40} y={y} width={520} height={36} fill="none" stroke={DIM} strokeWidth={3} />
      <rect x={43} y={y + 3} width={514 * val} height={30} fill={color} />
    </g>
  );
  return (
    <Zone>
      <path d={d} fill="none" stroke={BONE} strokeWidth={4} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
      <path d="M 30 790 L 930 790" stroke={DIM} strokeWidth={2} strokeDasharray="8 10" />
      <circle cx={p.x} cy={p.y - 14} r={16} fill={RED} style={{ filter: `drop-shadow(0 0 ${8 + speed * 18}px ${RED})` }} />
      {bar(60, "HEIGHT (POTENTIAL)", height, BONE)}
      {bar(170, "SPEED (KINETIC)", speed, RED)}
    </Zone>
  );
};

/** Over a crest riders feel lighter, in a dip heavier: a force arrow on the car grows in the dip and nearly vanishes
 *  over the crest (car lifts slightly). Words only, no invented g-numbers. */
export const ForceCrest: React.FC<{ dur: number; fo: number }> = ({ dur, fo }) => {
  const f = useCurrentFrame() + fo;
  const d = "M 20 380 C 140 380 180 700 300 700 C 420 700 470 250 580 250 C 690 250 760 640 940 640";
  const len = useMemo(() => getLength(d), []);
  const t = interpolate(f, [8, dur - 6], [0.04, 0.96], clamp);
  const p = getPointAtLength(d, t * len);
  const tan = getTangentAtLength(d, t * len);
  const ang = (Math.atan2(tan.y, tan.x) * 180) / Math.PI;
  const dipK = Math.exp(-Math.pow((t - 0.31) / 0.08, 2));
  const crestK = Math.exp(-Math.pow((t - 0.6) / 0.07, 2));
  const arrow = 40 + 170 * dipK - 34 * crestK;
  const lift = 10 * crestK;
  const draw = interpolate(f, [0, 18], [0, 1], clamp);
  return (
    <Zone>
      <path d={d} fill="none" stroke={BONE} strokeWidth={4} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
      <g transform={`translate(${p.x} ${p.y - 26 - lift}) rotate(${ang})`}>
        <rect x={-42} y={-20} width={84} height={34} rx={6} fill="none" stroke={BONE} strokeWidth={4} />
        <circle cx={-24} cy={18} r={7} fill={BONE} /><circle cx={24} cy={18} r={7} fill={BONE} />
      </g>
      <line x1={p.x} y1={p.y - 26 - lift} x2={p.x} y2={p.y - 26 - lift + Math.max(6, arrow)} stroke={RED} strokeWidth={8} strokeLinecap="round" />
      <path d={`M ${p.x - 16} ${p.y - 26 - lift + Math.max(6, arrow) - 18} L ${p.x} ${p.y - 26 - lift + Math.max(6, arrow) + 4} L ${p.x + 16} ${p.y - 26 - lift + Math.max(6, arrow) - 18}`}
        fill="none" stroke={RED} strokeWidth={8} strokeLinejoin="round" />
      <Label x={300} y={800} text="HEAVIER" anchor="middle" color={RED} o={dipK} size={54} />
      <Label x={580} y={170} text="WEIGHTLESS" anchor="middle" color={RED} o={crestK} size={54} />
      <Label x={40} y={60} text="FORCE ON THE RIDER" size={36} o={0.8} />
    </Zone>
  );
};

/** Contactless magnetic brake: a metal fin slides through the gap between two magnets; currents swirl inside the fin
 *  and slow it (drag proportional to speed: exponential slow-down) until it stops. Nothing touches. */
export const EddyBrake: React.FC<{ dur: number; fo: number }> = ({ dur, fo }) => {
  const f = useCurrentFrame() + fo;
  const t0 = 10;
  const tau = Math.max(8, (dur - t0) / 3.2);
  const x0 = -260;
  const xEnd = 330;
  const x = f < t0 ? x0 : xEnd - (xEnd - x0) * Math.exp(-(f - t0) / tau);
  const inGap = interpolate(x, [80, 260], [0, 1], clamp);
  const spin = f * 9;
  const loops = [0, 1, 2].map((k) => (
    <circle key={k} cx={x + 90 + k * 95} cy={430} r={30} fill="none" stroke={RED} strokeWidth={5} strokeDasharray="22 12"
      transform={`rotate(${spin + k * 40} ${x + 90 + k * 95} 430)`} opacity={inGap} />
  ));
  return (
    <Zone>
      <rect x={340} y={220} width={280} height={150} fill="rgba(226,69,58,0.18)" stroke={BONE} strokeWidth={4} />
      <rect x={340} y={490} width={280} height={150} fill="rgba(236,230,216,0.10)" stroke={BONE} strokeWidth={4} />
      <Label x={480} y={310} text="N" anchor="middle" size={76} />
      <Label x={480} y={585} text="S" anchor="middle" size={76} />
      <rect x={x} y={395} width={330} height={70} fill="rgba(236,230,216,0.14)" stroke={BONE} strokeWidth={4} />
      {loops}
      <path d={`M ${x + 40} 380 L ${x - 20} 380`} stroke={RED} strokeWidth={6} opacity={inGap} />
      <path d={`M ${x - 4} 368 L ${x - 22} 380 L ${x - 4} 392`} fill="none" stroke={RED} strokeWidth={6} opacity={inGap} />
      <line x1={650} y1={372} x2={650} y2={393} stroke={DIM} strokeWidth={3} />
      <line x1={650} y1={467} x2={650} y2={488} stroke={DIM} strokeWidth={3} />
      <Label x={672} y={392} text="NO CONTACT" size={36} color={BONE} />
      <Label x={480} y={760} text="EDDY CURRENTS" anchor="middle" size={49} color={RED} o={inGap} />
      <Label x={40} y={60} text="MAGNETIC BRAKE (TOP VIEW)" size={36} o={0.8} />
    </Zone>
  );
};

/** Launch, then gravity: magnetic pulses push the train along a flat track to its launch speed, it climbs a top hat to
 *  its height, then drops. speed / height labels are spoken numbers (checked upstream). */
export const LaunchProfile: React.FC<{ dur: number; fo: number; speed?: string; height?: string }> = ({ dur, fo, speed = "", height = "" }) => {
  const f = useCurrentFrame() + fo;
  const d = "M 30 720 L 400 720 C 470 720 520 160 600 160 C 680 160 700 720 780 720 L 940 720";
  const len = useMemo(() => getLength(d), []);
  const flat = 370;
  const tl = dur * 0.35;
  const s = f < tl ? flat * Math.pow(Math.max(0, f) / tl, 2) : flat + (len - flat) * interpolate(f, [tl, dur - 4], [0, 1], clamp);
  const p = getPointAtLength(d, Math.min(len, s));
  const draw = interpolate(f, [0, 18], [0, 1], clamp);
  const pulses = Array.from({ length: 9 }, (_, k) => 40 + k * 42);
  const launched = f >= tl;
  return (
    <Zone>
      <path d={d} fill="none" stroke={BONE} strokeWidth={4} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
      {pulses.map((px, k) => {
        const on = !launched && Math.abs(px - p.x) < 50;
        return <rect key={k} x={px} y={730} width={26} height={10} fill={on ? RED : DIM} />;
      })}
      <line x1={640} y1={720} x2={640} y2={160} stroke={RED} strokeWidth={3} strokeDasharray="10 10"
        opacity={interpolate(f, [tl, tl + 12], [0, 1], clamp)} />
      {height ? <Label x={660} y={300} text={height.toUpperCase()} size={54} color={RED} o={interpolate(f, [tl + 6, tl + 16], [0, 1], clamp)} /> : null}
      {speed ? <Label x={200} y={660} text={speed.toUpperCase()} anchor="middle" size={59} color={RED} o={interpolate(f, [tl - 8, tl + 4], [0, 1], clamp)} /> : null}
      <circle cx={p.x} cy={p.y - 14} r={16} fill={RED} style={{ filter: `drop-shadow(0 0 16px ${RED})` }} />
      <Label x={40} y={60} text="LAUNCH, THEN GRAVITY" size={36} o={0.8} />
    </Zone>
  );
};

// ---- general-purpose explainers (owner 2026-12-18: "true photos + animations" in every video) --------------------
type Item = { label: string; value?: string; word?: string };
const nrm = (w: string) => w.toLowerCase().replace(/[^a-z0-9]/g, "");

/** The frame (in the diagram's own clock) at which each item appears: when its word is spoken, else evenly spread. */
function useItemTimes(items: Item[], dur: number, fo: number) {
  const sc = useScene();
  const { fps } = useVideoConfig();
  return items.map((it, k) => {
    const w = it.word ? sc.words.find((x) => nrm(x.w) === nrm(it.word!)) : undefined;
    return w ? Math.round(w.s * fps) + fo : Math.round(8 + (k * (dur * 0.75)) / Math.max(1, items.length));
  });
}

/** Timeline: a line draws down; each year lands with its event as it is spoken; the newest one is red. */
export const TimelineD: React.FC<{ dur: number; fo: number; items?: Item[]; title?: string }> = ({ dur, fo, items = [], title }) => {
  const f = useCurrentFrame() + fo;
  const { fps } = useVideoConfig();
  const its = items.slice(0, 5);
  const at = useItemTimes(its, dur, fo);
  const n = Math.max(1, its.length);
  const y = (k: number) => 130 + (k * 640) / Math.max(1, n - 1 || 1);
  const shown = at.filter((t) => f >= t).length;
  const lineTo = shown ? y(Math.min(n - 1, shown - 1)) : 130;
  return (
    <Zone>
      {title ? <Label x={40} y={60} text={title.toUpperCase()} size={34} o={0.8} /> : null}
      <line x1={190} y1={130} x2={190} y2={130 + 640 * (n > 1 ? 1 : 0)} stroke={DIM} strokeWidth={2} strokeDasharray="6 10" opacity={0.5} />
      <line x1={190} y1={130} x2={190} y2={interpolate(f, [0, 12], [130, lineTo], clamp)} stroke={BONE} strokeWidth={4} />
      {its.map((it, k) => {
        const p = spring({ frame: f - at[k], fps, config: { damping: 14, stiffness: 160 } });
        if (f < at[k]) return (  // waiting: a faint outline, so the whole story is visible from the start
          <g key={k} opacity={interpolate(f, [0, 10], [0, 0.28], clamp)}>
            <circle cx={190} cy={y(k)} r={12} fill="none" stroke={BONE} strokeWidth={3} />
            <text x={160} y={y(k) + 16} textAnchor="end" fill={BONE} fontFamily={serifD} fontWeight={700} fontSize={46}>{it.value || ""}</text>
          </g>
        );
        const hot = k === shown - 1;
        return (
          <g key={k} opacity={Math.min(1, p * 1.5)} transform={`translate(${(1 - p) * -30} 0)`}>
            <circle cx={190} cy={y(k)} r={hot ? 18 : 12} fill={hot ? RED : BONE} />
            <text x={160} y={y(k) + 16} textAnchor="end" fill={hot ? RED : BONE} fontFamily={serifD} fontWeight={700} fontSize={46}>{it.value || ""}</text>
            <text x={230} y={y(k) + 14} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={34} letterSpacing="0.06em">{it.label.toUpperCase().slice(0, 30)}</text>
          </g>
        );
      })}
    </Zone>
  );
};

/** Steps: how it works, one box per step, each with an arrow, appearing as its word is spoken; the current step is red. */
export const StepsD: React.FC<{ dur: number; fo: number; items?: Item[]; title?: string }> = ({ dur, fo, items = [], title }) => {
  const f = useCurrentFrame() + fo;
  const { fps } = useVideoConfig();
  const its = items.slice(0, 5);
  const at = useItemTimes(its, dur, fo);
  const n = Math.max(1, its.length);
  const gap = 680 / n, bh = Math.min(120, gap - 46);
  const shown = at.filter((t) => f >= t).length;
  return (
    <Zone>
      {title ? <Label x={40} y={60} text={title.toUpperCase()} size={34} o={0.8} /> : null}
      {its.map((it, k) => {
        const top = 110 + k * gap, hot = k === shown - 1;
        if (f < at[k]) return (
          <g key={k} opacity={interpolate(f, [0, 10], [0, 0.25], clamp)}>
            <rect x={120} y={top} width={720} height={bh} rx={10} fill="none" stroke={BONE} strokeWidth={2} strokeDasharray="10 8" />
            <text x={160} y={top + bh / 2 + 14} fill={BONE} fontFamily={serifD} fontWeight={700} fontSize={40}>{k + 1}</text>
          </g>
        );
        const p = spring({ frame: f - at[k], fps, config: { damping: 14, stiffness: 170 } });
        return (
          <g key={k} opacity={Math.min(1, p * 1.5)} transform={`translate(0 ${(1 - p) * 24})`}>
            {k > 0 ? <path d={`M 480 ${top - 44} L 480 ${top - 8} M 464 ${top - 22} L 480 ${top - 6} L 496 ${top - 22}`} stroke={hot ? RED : DIM} strokeWidth={5} fill="none" /> : null}
            <rect x={120} y={top} width={720} height={bh} rx={10} fill="rgba(236,230,216,0.06)" stroke={hot ? RED : BONE} strokeWidth={hot ? 5 : 3} />
            <text x={160} y={top + bh / 2 + 14} fill={hot ? RED : BONE} fontFamily={serifD} fontWeight={700} fontSize={40}>{k + 1}</text>
            <text x={220} y={top + bh / 2 + 12} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={32} letterSpacing="0.04em">{it.label.toUpperCase().slice(0, 30)}</text>
          </g>
        );
      })}
    </Zone>
  );
};

/** Comparison: bars grow to spoken numbers (same unit), each as its word is spoken; the largest is red. */
export const CompareD: React.FC<{ dur: number; fo: number; items?: Item[]; title?: string }> = ({ dur, fo, items = [], title }) => {
  const f = useCurrentFrame() + fo;
  const { fps } = useVideoConfig();
  const its = items.slice(0, 4);
  const at = useItemTimes(its, dur, fo);
  const vals = its.map((it) => parseFloat((it.value || "0").replace(/[^0-9.]/g, "")) || 0);
  const max = Math.max(...vals, 1);
  const n = Math.max(1, its.length);
  const gap = 640 / n;
  return (
    <Zone>
      {title ? <Label x={40} y={60} text={title.toUpperCase()} size={34} o={0.8} /> : null}
      {its.map((it, k) => {
        const top = 140 + k * gap, wmax = 640;
        if (f < at[k]) return (
          <g key={k} opacity={interpolate(f, [0, 10], [0, 0.35], clamp)}>
            <text x={60} y={top} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={32} letterSpacing="0.05em">{it.label.toUpperCase().slice(0, 28)}</text>
            <rect x={60} y={top + 18} width={wmax} height={64} fill="none" stroke={BONE} strokeWidth={2} strokeDasharray="10 8" />
          </g>
        );
        const p = spring({ frame: f - at[k], fps, config: { damping: 18, stiffness: 90 } });
        const w = Math.max(8, (vals[k] / max) * wmax * p);
        const big = vals[k] === max;
        return (
          <g key={k}>
            <text x={60} y={top} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={32} letterSpacing="0.05em">{it.label.toUpperCase().slice(0, 28)}</text>
            <rect x={60} y={top + 18} width={w} height={64} fill={big ? RED : BONE} opacity={big ? 0.95 : 0.8} />
            <text x={60 + w + 18} y={top + 64} fill={big ? RED : BONE} fontFamily={serifD} fontWeight={700} fontSize={44} opacity={p}>{it.value}</text>
          </g>
        );
      })}
    </Zone>
  );
};

export const DIAGRAMS: Record<string, React.FC<any>> = {
  timeline: TimelineD,
  steps: StepsD,
  compare: CompareD,
  energy_track: EnergyTrack,
  force_crest: ForceCrest,
  eddy_brake: EddyBrake,
  launch_profile: LaunchProfile,
};
