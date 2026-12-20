// v3 "dossier" style (owner's reference, 2026-12-15): dark grainy documentary look, paper year/number tags, archival
// photos in silver tone, blueprint line drawings with a red accent, serif captions with one red keyword.
// One component, driven per beat by props from trend/write.py. Original design; fonts are SIL OFL, icons Tabler (MIT).
import React from "react";
import { AbsoluteFill, Img, interpolate, OffthreadVideo, random, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadSerif } from "@remotion/google-fonts/LibreBaskerville";
import { loadFont as loadType } from "@remotion/google-fonts/SpecialElite";
import { loadFont as loadMono } from "@remotion/google-fonts/IBMPlexMono";
import { useScene, useTimeline } from "../../lib/timeline";
import { DIAGRAMS } from "./diagrams";
import { GEN } from "../../gen";

const serif = loadSerif("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;
const type = loadType("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
const mono = loadMono("normal", { weights: ["400", "600"], subsets: ["latin"] }).fontFamily;

export const INK = "#0f0e0c";
export const PAPER = "#e4dcc7";
export const BONE = "#ece6d8";
export const RED = "#e2453a";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const HEAD = 12; // cold open: beat 1 is already landed at frame 0

type Overlay = { type: "counter" | "height"; value: number; unit: string; prefix?: string };
type Visual = { kind: "photo" | "trace" | "icon" | "diagram" | "mech"; colour?: boolean; mech?: string; src?: string; clip?: string; clip_seconds?: number; standin?: boolean; icon?: string; icon_name?: string; credit?: string;
  subject?: string; motion?: Motion; diagram?: string; params?: Record<string, string>; overlay?: Overlay;
  then?: { src: string; kind?: "photo" | "trace"; motion?: Motion; at_word?: string; label?: string; w?: number; h?: number;
    focus?: { box: number[]; word: string } };
  w?: number; h?: number; focus?: { box: number[]; word: string; label?: string };
  callouts?: { box: number[]; word: string; label: string }[] };
type Motion = "push" | "pull" | "pan-left" | "pan-right" | "tilt-up" | "tilt-down";

/** Edge-detect filter: turns a real photo of the subject into a technical line drawing (bone lines on dark). */
const TraceFilter: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <filter id="dossier-trace" colorInterpolationFilters="sRGB">
      <feColorMatrix type="saturate" values="0" />
      <feConvolveMatrix order="3" kernelMatrix="-1 -1 -1 -1 8 -1 -1 -1 -1" preserveAlpha="true" />
      <feComponentTransfer>
        <feFuncR type="linear" slope="5" intercept="-0.05" />
        <feFuncG type="linear" slope="5" intercept="-0.05" />
        <feFuncB type="linear" slope="5" intercept="-0.05" />
      </feComponentTransfer>
      <feColorMatrix type="matrix" values="0.93 0 0 0 0  0.90 0 0 0 0  0.84 0 0 0 0  0 0 0 1 0" />
    </filter>
  </svg>
);
type Props = { index: number; total: number; year?: string; tag?: string; label?: string; red?: string[]; visual: Visual; seed?: number };

const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9$%~.]/g, "").replace(/\.$/, "");

/** The channel's sepia grade, or the photo's true colours when colour is the point (owner editorial rule 7, 2026-12-20). */
const grade = (colour?: boolean, extra = "") => (colour ? `saturate(1.05) contrast(1.04) ${extra}` : `grayscale(1) sepia(0.22) contrast(1.1) ${extra}`).trim();

/** Film grain + vignette + faint blueprint grid: the dossier ground. */
/** The real photo of what a mechanism cutaway explains, small in the top-right corner of the plate. */
const RealInset: React.FC<{ src: string; colour?: boolean }> = ({ src, colour }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [4, 14], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 60 + 960 - 250 - 18, top: 300 + 18, width: 250, height: 190, opacity: o,
      border: "2px solid rgba(236,230,216,0.6)", background: "#0e0d0b", overflow: "hidden" }}>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: grade(colour) }} />
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, padding: "3px 8px", background: "rgba(14,13,11,0.8)", color: "#ece6d8",
        fontFamily: mono, fontSize: 18, letterSpacing: "0.1em" }}>THE REAL THING</div>
    </div>
  );
};

export const Ground: React.FC<{ seed?: number }> = ({ seed = 0 }) => {
  const f = useCurrentFrame();
  const g = Math.floor(f / 2) + seed * 31;
  return (
    <AbsoluteFill style={{ background: INK }}>
      <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(236,230,216,0.035) 1px, transparent 1px), linear-gradient(90deg, rgba(236,230,216,0.035) 1px, transparent 1px)",
        backgroundSize: "72px 72px", backgroundPosition: `${(g * 3) % 72}px 0` }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 42%, rgba(70,62,50,0.35) 0%, rgba(15,14,12,0) 55%, rgba(0,0,0,0.75) 100%)" }} />
      {/* film grain: one noise tile made before the render (scripts/prep_frames.py), jumped to a new spot every 2
          frames; drawing fresh SVG noise on every frame was the slowest part of the render */}
      <AbsoluteFill style={{ opacity: 0.13, mixBlendMode: "screen", backgroundImage: `url(${staticFile("grain.png")})`,
        backgroundSize: "512px 512px", backgroundPosition: `${Math.floor(random(`gx${g}`) * 512)}px ${Math.floor(random(`gy${g}`) * 512)}px` }} />
      {/* a few vertical film scratches that flicker */}
      {[0, 1, 2].map((k) => {
        const on = random(`s${g}-${k}`) > 0.72;
        return on ? <div key={k} style={{ position: "absolute", top: 0, bottom: 0, width: 2, left: `${random(`x${g}-${k}`) * 100}%`,
          background: "rgba(236,230,216,0.08)" }} /> : null;
      })}
    </AbsoluteFill>
  );
};

/** Paper label (year stamp / number tag). */
const Paper: React.FC<{ text: string; at: number; size: number; rotate: number; font?: string; hole?: boolean; fo?: number }> = ({ text, at, size, rotate, font = type, hole, fo = 0 }) => {
  const f = useCurrentFrame() + fo;
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 13, stiffness: 170, mass: 0.7 } });
  if (f < at) return null;
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: size * 0.35, padding: `${size * 0.16}px ${size * 0.42}px`,
      background: `linear-gradient(170deg, ${PAPER}, #cfc5ab)`, color: "#191714", fontFamily: font, fontSize: size, fontWeight: 700,
      boxShadow: "0 18px 40px rgba(0,0,0,0.55)", clipPath: hole ? "polygon(14% 0, 100% 0, 100% 100%, 14% 100%, 0 50%)" : undefined,
      paddingLeft: hole ? size * 0.9 : undefined, opacity: Math.min(1, p * 2),
      transform: `translateY(${(1 - p) * -40}px) rotate(${rotate + (1 - p) * 8}deg) scale(${0.85 + 0.15 * p})` }}>
      {hole ? <span style={{ width: size * 0.22, height: size * 0.22, borderRadius: "50%", background: INK, marginLeft: -size * 0.55, marginRight: size * 0.1 }} /> : null}
      {text}
    </div>
  );
};

/** Archival photo: silver tone, slow push-in, soft edges, corner registration marks. */
type Focus = { box: number[]; at: number; w: number; h: number };
type Callout = { box: number[]; at: number; label: string };
const ZW = 960, ZH = 860; // picture zone

/** Zoom/translate that brings a box (fractions of the photo) to the zone centre, for an object-fit: contain photo. */
function focusXform(fc: Focus) {
  const s0 = Math.min(ZW / fc.w, ZH / fc.h);
  const dw = fc.w * s0, dh = fc.h * s0, ox = (ZW - dw) / 2, oy = (ZH - dh) / 2;
  const [x0, y0, x1, y1] = fc.box;
  const cx = ox + ((x0 + x1) / 2) * dw, cy = oy + ((y0 + y1) / 2) * dh;
  const bw = Math.max(20, (x1 - x0) * dw), bh = Math.max(20, (y1 - y0) * dh);
  const Z = Math.max(1.25, Math.min(2.6, 0.62 * Math.min(ZW / bw, ZH / bh)));
  return { Z, tx: -(cx - ZW / 2) * Z, ty: -(cy - ZH / 2) * Z, cx, cy, bw, bh };
}

const Photo: React.FC<{ src: string; seed: number; dur: number; flash: number; fo: number; hot: number; trace?: boolean; motion?: Motion;
  clip?: string; clipSeconds?: number; focus?: Focus; callouts?: Callout[]; w?: number; h?: number; colour?: boolean }> = ({ src, seed, dur, flash, fo, hot, trace, motion = "push", clip, clipSeconds = 0, focus, callouts = [], w: iw, h: ih, colour }) => {
  const f = useCurrentFrame() + fo;
  const { fps } = useVideoConfig();
  const punch = hot > 0 ? spring({ frame: f - hot, fps, config: { damping: 12, stiffness: 180 } }) : 0;
  // camera move on the real photo (no generated pixels): push / pull / pan / tilt, slow and steady
  const k = interpolate(f, [0, dur], [0, 1], clamp);
  const zoomed = motion === "push" || motion === "pull" ? false : true;
  // gentle moves on a whole (contained) photo, so the subject stays in frame
  // an AI-animated clip already moves: no extra camera move on top of it
  const still = clip || callouts.length > 0; // callouts need a steady picture (gentle push only)
  const z = clip ? 1 + punch * 0.03 : callouts.length ? 1 + 0.05 * k : (motion === "pull" ? 1.1 - 0.1 * k : zoomed ? 1.1 : 1.0 + 0.08 * k) + punch * 0.05;
  const panX = still ? 0 : motion === "pan-right" ? 4 - 8 * k : motion === "pan-left" ? -4 + 8 * k : 0;
  const panY = still ? 0 : motion === "tilt-up" ? -4 + 8 * k : motion === "tilt-down" ? 4 - 8 * k : 0;
  const dx = zoomed || callouts.length ? 0 : (random(`dx${seed}`) - 0.5) * 60;
  const o = interpolate(f, [0, 8], [0, 1], clamp);
  // the camera moves onto the part the narrator names, as it is named (owner 2026-12-18: photos in step with the voice)
  const fx = focus && !clip ? focusXform(focus) : null;
  const q = fx ? spring({ frame: f - focus!.at, fps, config: { damping: 18, stiffness: 90 } }) : 0;
  const baseZ = fx ? 1 + 0.04 * k : z;
  const fz = fx ? baseZ + (fx.Z - baseZ) * q : z;
  const ftx = fx ? fx.tx * q : 0, fty = fx ? fx.ty * q : 0;
  const imgTransform = fx
    ? `translate(${ftx}px, ${fty}px) scale(${fz})`
    : `scale(${z}) translate(${panX}%, ${panY}%) translateX(${interpolate(f, [0, dur], [0, clip ? 0 : dx], clamp)}px)`;
  const bracketO = fx ? interpolate(q, [0.55, 0.9], [0, 1], clamp) : 0;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 300, height: 860, overflow: "hidden", opacity: o,
      WebkitMaskImage: "radial-gradient(ellipse 75% 70% at 50% 50%, #000 55%, transparent 100%)" }}>
      {trace ? <TraceFilter /> : null}
      {/* the whole photo is always visible (contain); a blurred copy fills the edges, so no crop can hide the subject */}
      {/* the dark blurred backdrop is made once before the render (<name>-bg.jpg); a live 28 px blur cost every frame */}
      {/\.jpg$/.test(src) ? (
        <Img src={staticFile(src.replace(/\.jpg$/, "-bg.jpg"))} style={{ position: "absolute", inset: 0, width: "100%", height: "100%",
          objectFit: "cover", transform: "scale(1.15)" }} />
      ) : (
        <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover",
          filter: "grayscale(1) sepia(0.28) blur(28px) brightness(0.32)", transform: "scale(1.15)" }} />
      )}
      <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "contain",
        filter: trace ? `url(#dossier-trace) brightness(${1 + flash * 0.5})` : grade(colour, `brightness(${0.98 + flash * 0.4})`),
        transform: imgTransform }} />
      {fx && bracketO > 0 ? (() => {
        // red corner marks around the named part, drawn where the zoom puts it
        const w = fx.bw * fz, h = fx.bh * fz;
        const cx = ZW / 2 + (fx.cx - ZW / 2) * fz + ftx, cy = ZH / 2 + (fx.cy - ZH / 2) * fz + fty;
        const L = Math.min(48, w / 3, h / 3), x = cx - w / 2, y = cy - h / 2;
        const st = { position: "absolute" as const, width: L, height: L, borderColor: RED, borderStyle: "solid", opacity: bracketO };
        return (<>
          <div style={{ ...st, left: x, top: y, borderWidth: "4px 0 0 4px" }} />
          <div style={{ ...st, left: x + w - L, top: y, borderWidth: "4px 4px 0 0" }} />
          <div style={{ ...st, left: x, top: y + h - L, borderWidth: "0 0 4px 4px" }} />
          <div style={{ ...st, left: x + w - L, top: y + h - L, borderWidth: "0 4px 4px 0" }} />
        </>);
      })() : null}
      {callouts.length && iw && ih ? callouts.map((c, i) => {
        // a red pin on the real part, a leader line and its label, appearing as the narrator names it
        if (f < c.at) return null;
        const p = spring({ frame: f - c.at, fps, config: { damping: 16, stiffness: 150 } });
        const s0 = Math.min(ZW / iw, ZH / ih), dw = iw * s0, dh = ih * s0, ox = (ZW - dw) / 2, oy = (ZH - dh) / 2;
        const px0 = ox + ((c.box[0] + c.box[2]) / 2) * dw, py0 = oy + ((c.box[1] + c.box[3]) / 2) * dh;
        const Zc = fx ? fz : z, tx = fx ? ftx : 0, ty = fx ? fty : 0;
        const px = ZW / 2 + (px0 - ZW / 2) * Zc + tx, py = ZH / 2 + (py0 - ZH / 2) * Zc + ty;
        const right = px < ZW / 2, lx = right ? Math.min(ZW - 40, px + 150) : Math.max(40, px - 150);
        const ly = Math.max(60, Math.min(ZH - 60, py - 90 + i * 8));
        return (
          <svg key={i} width={ZW} height={ZH} style={{ position: "absolute", inset: 0, overflow: "visible", opacity: Math.min(1, p * 1.4) }}>
            <circle cx={px} cy={py} r={10 + 14 * (1 - Math.min(1, p))} fill="none" stroke={RED} strokeWidth={4} />
            <circle cx={px} cy={py} r={6} fill={RED} />
            <polyline points={`${px},${py} ${px + (lx - px) * 0.35 * p},${ly + (py - ly) * (1 - p)} ${px + (lx - px) * p},${ly}`} fill="none" stroke={RED} strokeWidth={3} />
            <text x={lx} y={ly - 12} textAnchor={right ? "start" : "end"} fill={BONE} fontFamily={mono} fontWeight={600} fontSize={30}
              letterSpacing="0.06em" style={{ paintOrder: "stroke", stroke: "rgba(0,0,0,0.85)", strokeWidth: 8 }}>{c.label.toUpperCase().slice(0, 24)}</text>
          </svg>
        );
      }) : null}
      {clip ? (
        <Sequence from={-fo} durationInFrames={Math.max(1, Math.round(clipSeconds * fps) - 2)} layout="none">
          <OffthreadVideo src={staticFile(clip)} muted style={{ position: "absolute", inset: 0, width: "100%", height: "100%",
            objectFit: "contain", filter: grade(colour, `brightness(${0.98 + flash * 0.4})`),
            transform: `scale(${z})` }} />
        </Sequence>
      ) : null}
    </div>
  );
};

/** Blueprint line drawing: the icon draws itself on, then the red keyword moment pulses it red. */
const Drawing: React.FC<{ svg: string; at: number; hot: number; label?: string; dur: number; fo: number }> = ({ svg, at, hot, label, dur, fo }) => {
  const f = useCurrentFrame() + fo;
  const p = interpolate(f, [at, at + 30], [0, 1], clamp);
  const { fps } = useVideoConfig();
  const heat = hot > 0 ? interpolate(f, [hot, hot + 6, hot + 34], [0, 1, 0], clamp) : 0;
  const punch = hot > 0 ? spring({ frame: f - hot, fps, config: { damping: 11, stiffness: 190 } }) : 0;
  const drift = interpolate(f, [0, dur], [0, -18], clamp);
  const zoom = interpolate(f, [0, dur], [0.94, 1.04], clamp) + punch * 0.06 - (hot > 0 ? interpolate(f, [hot + 10, hot + 40], [0, 0.06], clamp) : 0);
  const rot = interpolate(f, [0, dur], [-2.5, 2.5], clamp);
  const stroke = heat > 0.35 ? RED : BONE;
  const scan = interpolate(f, [at, at + 40], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 330, height: 800, display: "flex", alignItems: "center", justifyContent: "center" }}>
      {/* ghost copy, offset like a blueprint underlay */}
      <svg viewBox="0 0 24 24" width={620} height={620} style={{ position: "absolute", overflow: "visible", opacity: 0.22 * p,
        transform: `translate(26px, ${drift + 22}px) scale(${zoom}) rotate(${rot}deg)` }}
        fill="none" stroke={BONE} strokeWidth={0.18} strokeLinecap="round" strokeLinejoin="round" dangerouslySetInnerHTML={{ __html: svg }} />
      {/* scan line sweeping down the drawing as it is drawn */}
      {scan > 0 && scan < 1 ? <div style={{ position: "absolute", left: 160, right: 160, top: 90 + scan * 620, height: 3,
        background: `linear-gradient(90deg, transparent, ${RED}, transparent)`, opacity: 0.8 }} /> : null}
      <svg viewBox="0 0 24 24" width={620} height={620} style={{ overflow: "visible", transform: `translateY(${drift}px) scale(${zoom}) rotate(${rot}deg)`,
        filter: heat > 0.05 ? `drop-shadow(0 0 ${20 * heat}px ${RED})` : "drop-shadow(0 0 10px rgba(236,230,216,0.15))" }}
        fill="none" stroke={stroke} strokeWidth={0.55} strokeLinecap="round" strokeLinejoin="round"
        strokeDasharray={1} strokeDashoffset={1 - p} dangerouslySetInnerHTML={{ __html: svg }} />
      {/* dimension line */}
      <div style={{ position: "absolute", top: 760, left: 230, right: 230, height: 2, background: "rgba(236,230,216,0.5)",
        transform: `scaleX(${interpolate(f, [at + 18, at + 36], [0, 1], clamp)})` }} />
      {label ? <div style={{ position: "absolute", top: 778, width: "100%", textAlign: "center", fontFamily: mono, fontWeight: 600,
        fontSize: 34, letterSpacing: "0.18em", color: "rgba(236,230,216,0.8)", opacity: interpolate(f, [at + 28, at + 38], [0, 1], clamp) }}>{label}</div> : null}
    </div>
  );
};

/** Data overlays drawn in code (never inside a picture): a counter that lands on the spoken number, or a height scale. */
const DataOverlay: React.FC<{ o: Overlay; dur: number; fo: number }> = ({ o, dur, fo }) => {
  const f = useCurrentFrame() + fo;
  if (o.type === "counter") {
    const v = Math.round(interpolate(f, [dur * 0.1, dur * 0.45], [0, o.value], { ...clamp, easing: (t) => 1 - Math.pow(1 - t, 3) }));
    const landed = v === o.value;
    return (
      <div style={{ position: "absolute", left: 90, top: 1030, fontFamily: mono, fontWeight: 600, color: landed ? RED : BONE,
        fontSize: 64, letterSpacing: "0.06em", textShadow: "0 4px 18px rgba(0,0,0,0.9)" }}>
        {landed && o.prefix ? <span style={{ fontSize: 34, marginRight: 14 }}>{o.prefix.toUpperCase()}</span> : null}
        {v} <span style={{ fontSize: 40 }}>{o.unit.toUpperCase()}</span>
      </div>
    );
  }
  const p = interpolate(f, [dur * 0.15, dur * 0.6], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 70, top: 330, height: 800, width: 120 }}>
      <div style={{ position: "absolute", right: 30, bottom: 0, width: 4, height: `${p * 100}%`,
        backgroundImage: `repeating-linear-gradient(to top, ${RED} 0 14px, transparent 14px 24px)` }} />
      <div style={{ position: "absolute", right: 10, bottom: 0, width: 44, height: 4, background: RED }} />
      {p > 0.98 ? <div style={{ position: "absolute", right: 10, top: -2, width: 44, height: 4, background: RED }} /> : null}
      <div style={{ position: "absolute", right: 0, top: -58, fontFamily: mono, fontWeight: 600, fontSize: 40, color: RED,
        opacity: interpolate(p, [0.9, 1], [0, 1], clamp), whiteSpace: "nowrap", textShadow: "0 4px 18px rgba(0,0,0,0.9)" }}>
        {o.prefix ? o.prefix.toUpperCase() + " " : ""}{o.value} {o.unit.toUpperCase()}
      </div>
    </div>
  );
};

/** Serif captions: the spoken phrase (split at punctuation, max 5 words), red keywords, gentle rise. */
const Caption: React.FC<{ red: string[] }> = ({ red }) => {
  const sc = useScene();
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  const chunks: { s: number; e: number; words: string[] }[] = [];
  let cur: { s: number; e: number; words: string[] } | null = null;
  sc.words.forEach((w, k) => {
    if (!cur) cur = { s: w.s, e: w.e, words: [] };
    cur.words.push(w.w);
    cur.e = w.e;
    // Shorts caption rules (claude-shorts-skills `captions`, adapted): 2-3 words at a time, never cross punctuation,
    // never end on a glue word, never split a negation from its verb or a capitalised name.
    const nextRaw = sc.words[k + 1]?.w || "";
    const next = nextRaw.toLowerCase().replace(/[^a-z']/g, "");
    const here = w.w.toLowerCase().replace(/[^a-z']/g, "");
    const stop = /[.,!?;:]$/.test(w.w);
    const glue = ["the", "a", "an", "of", "to", "in", "on", "at", "by", "for", "with", "from", "and", "or", "its", "their", "his", "her", "our", "your", "this", "that", "into", "than", "as"].includes(here);
    const name = /^[A-Z]/.test(w.w) && /^[A-Z]/.test(nextRaw) && k > 0;
    const keep = !stop && k + 1 < sc.words.length && (["not", "never", "no", "n't"].includes(next) || glue || name) && cur.words.length < 5;
    if (!keep && (stop || cur.words.length >= 3)) { chunks.push(cur); cur = null; }
  });
  if (cur) chunks.push(cur);
  const reds = new Set(red.flatMap((r) => r.split(" ")).map(norm));
  const i = chunks.findIndex((c, k) => t >= c.s - 0.05 && (k === chunks.length - 1 || t < chunks[k + 1].s - 0.05));
  if (i < 0) return null;
  const c = chunks[i];
  const p = spring({ frame: Math.round((t - c.s) * fps), fps, config: { damping: 16, stiffness: 160 } });
  return (
    <div style={{ position: "absolute", left: 80, right: 80, top: 1250, textAlign: "center", fontFamily: serif, fontWeight: 700,
      fontSize: 70, lineHeight: 1.18, color: BONE, textShadow: "0 4px 18px rgba(0,0,0,0.85)", opacity: Math.min(1, p * 1.6),
      transform: `translateY(${(1 - p) * 22}px)` }}>
      {c.words.map((w, k) => (
        <span key={k} style={{ color: reds.has(norm(w)) ? RED : BONE, marginRight: "0.22em", display: "inline-block" }}>{w}</span>
      ))}
    </div>
  );
};

export const Dossier: React.FC<Props> = ({ index, total, year, tag, label, red = [], visual, seed = 0 }) => {
  const sc = useScene();
  const tl = useTimeline();
  const { fps } = useVideoConfig();
  const raw = useCurrentFrame();
  const off = index === 0 ? HEAD : 0;
  const f = raw + off;
  const dur = sc.frames + off;
  // the frame the first red keyword is spoken (drives the drawing pulse), and the number tag's moment
  const reds = new Set(red.flatMap((r) => r.split(" ")).map(norm));
  const hotW = sc.words.find((w) => reds.has(norm(w.w)));
  const hot = hotW ? Math.round(hotW.s * fps) + off : 0;
  const digits = (tag || "").replace(/[^0-9]/g, "");
  const tagW = digits ? sc.words.find((w) => w.w.replace(/[^0-9]/g, "") && digits.startsWith(w.w.replace(/[^0-9]/g, "").slice(0, 2))) : undefined;
  const tagAt = tagW ? Math.max(6, Math.round(tagW.s * fps) - 4) + off : Math.round(dur * 0.35);
  const flash = index > 0 ? interpolate(raw, [0, 5], [1, 0], clamp) : 0;
  const jolt = index > 0 ? interpolate(raw, [0, 7], [1.05, 1], clamp) : 1;
  const cutW = visual.then?.at_word ? sc.words.find((w) => norm(w.w) === norm(visual.then!.at_word!)) : undefined;
  const cutAt = cutW ? Math.round(cutW.s * fps) : -1;
  // focus moments: the frame the named part is spoken (local to the photo being shown)
  const fw = visual.focus?.word ? sc.words.find((w) => norm(w.w) === norm(visual.focus!.word)) : undefined;
  const focus1 = visual.focus && fw && visual.w && visual.h ? { box: visual.focus.box, at: Math.round(fw.s * fps) + off, w: visual.w, h: visual.h } : undefined;
  const fw2 = visual.then?.focus?.word ? sc.words.find((w) => norm(w.w) === norm(visual.then!.focus!.word)) : undefined;
  const focus2 = visual.then?.focus && fw2 && visual.then.w && visual.then.h && cutAt >= 0
    ? { box: visual.then.focus.box, at: Math.round(fw2.s * fps) - cutAt, w: visual.then.w, h: visual.then.h } : undefined;
  const afterCut = cutAt >= 0 && raw >= cutAt && !!visual.then;
  const callouts = (visual.callouts || []).map((c) => {
    const cw = sc.words.find((w) => norm(w.w) === norm(c.word));
    return { box: c.box, label: c.label, at: cw ? Math.round(cw.s * fps) + off : Math.round(dur * 0.4) };
  });
  const shownLabel = afterCut ? (visual.then!.label || label) : focus1 && f >= focus1.at && visual.focus?.label ? visual.focus.label : label;
  const firstClaim = sc.claims[0];
  const src = firstClaim && tl.sources ? tl.sources[firstClaim] : undefined;
  return (
    <AbsoluteFill style={{ transform: `scale(${jolt})` }}>
      <Ground seed={seed} />
      <AbsoluteFill>
        {visual.kind === "mech" && visual.mech && GEN[visual.mech] ? (
          <>
            {/* the precise moving cutaway written for this story (gen/), with the real thing it explains as an inset */}
            {React.createElement(GEN[visual.mech])}
            {visual.src ? <RealInset src={visual.src} colour={visual.colour} /> : null}
          </>
        ) : visual.kind === "diagram" && visual.diagram && DIAGRAMS[visual.diagram] ? (
          <>
            {/* the real photo of what the diagram explains, dimmed behind it (true photo + animation) */}
            {visual.src ? <div style={{ position: "absolute", inset: 0, opacity: 0.32 }}>
              <Photo src={visual.src} seed={seed} dur={dur} flash={0} fo={off} hot={0} motion="push" colour={visual.colour} />
            </div> : null}
            {React.createElement(DIAGRAMS[visual.diagram], { dur, fo: off, ...(visual.params || {}) })}
          </>
        ) : (visual.kind === "photo" || visual.kind === "trace") && visual.src ? (
          <>
            {cutAt >= 0 && raw >= cutAt && visual.then ? (
              <Photo src={visual.then.src} seed={seed + 1} dur={dur - cutAt} flash={interpolate(raw - cutAt, [0, 5], [1, 0], clamp)} fo={-cutAt}
                hot={0} trace={visual.then.kind === "trace"} motion={visual.then.motion} focus={focus2} colour={visual.colour} />
            ) : (
              <Photo src={visual.src} seed={seed} dur={dur} flash={flash} fo={off} hot={hot} trace={visual.kind === "trace"} motion={visual.motion}
                clip={visual.clip} clipSeconds={visual.clip_seconds} focus={focus1} callouts={callouts} w={visual.w} h={visual.h} colour={visual.colour} />
            )}
            {/* the label names what is on screen right now, from the start of each picture */}
            {shownLabel ? <div style={{ position: "absolute", top: 1120, width: "100%", textAlign: "center", fontFamily: mono, fontWeight: 600,
              fontSize: 32, letterSpacing: "0.18em", color: "rgba(236,230,216,0.8)",
              opacity: interpolate(f, [4, 12], [0, 1], clamp) }}>— {shownLabel} —</div> : null}
          </>
        ) : (
          <Drawing svg={visual.icon || ""} at={4} hot={hot} label={label} dur={dur} fo={off} />
        )}
      </AbsoluteFill>
      {/* corner registration marks around the picture zone */}
      {[[60, 290], [1020, 290], [60, 1170], [1020, 1170]].map(([x, y], k) => (
        <div key={k} style={{ position: "absolute", left: x - (k % 2 ? 40 : 0), top: y - (k > 1 ? 40 : 0), width: 40, height: 40,
          borderLeft: k % 2 ? undefined : "2px solid rgba(236,230,216,0.35)", borderRight: k % 2 ? "2px solid rgba(236,230,216,0.35)" : undefined,
          borderTop: k > 1 ? undefined : "2px solid rgba(236,230,216,0.35)", borderBottom: k > 1 ? "2px solid rgba(236,230,216,0.35)" : undefined }} />
      ))}
      {year ? <div style={{ position: "absolute", left: 70, top: 172 }}><Paper text={year} at={2} size={58} rotate={-2} font={serif} fo={off} /></div> : null}
      <div style={{ position: "absolute", right: 70, top: 162, fontFamily: mono, fontSize: 28, letterSpacing: "0.2em", color: "rgba(236,230,216,0.55)" }}>
        FILE {String(index + 1).padStart(2, "0")}/{String(total).padStart(2, "0")}
      </div>
      {tag ? <div style={{ position: "absolute", right: 190, top: 360 }}><Paper text={tag} at={tagAt} size={72} rotate={-7} font={serif} hole fo={off} /></div> : null}
      {sc.illustrative ? <div style={{ position: "absolute", right: 70, top: 215, fontFamily: mono, fontSize: 24, letterSpacing: "0.16em",
        color: "rgba(236,230,216,0.6)" }}>ILLUSTRATIVE</div> : null}
      {visual.overlay ? <DataOverlay o={visual.overlay} dur={dur} fo={off} /> : null}
      <Caption red={red} />
      {src ? <div style={{ position: "absolute", left: 80, right: 180, top: 262, textAlign: "left", fontFamily: mono, fontSize: 22,
        letterSpacing: "0.12em", color: "rgba(236,230,216,0.45)", textTransform: "uppercase" }}>Facts: {src}</div> : null}
      <AbsoluteFill style={{ background: "#fff", opacity: flash * 0.35, mixBlendMode: "overlay" }} />
    </AbsoluteFill>
  );
};

/** 9:16 cover for the trend Shorts: dark dossier ground, hero picture, big serif lines with one red word. */
export const DossierCover: React.FC<{ lines: string[]; red?: string; year?: string; visual?: Visual }> = ({ lines, red = "", year, visual }) => {
  const reds = new Set(red.split(" ").map(norm));
  return (
    <AbsoluteFill style={{ background: INK }}>
      <Ground seed={5} />
      {visual?.kind === "photo" && visual.src ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: 640, height: 1000, overflow: "hidden",
          WebkitMaskImage: "radial-gradient(ellipse 80% 70% at 50% 50%, #000 50%, transparent 100%)" }}>
          <Img src={staticFile(visual.src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: visual.colour ? "contrast(1.1) brightness(0.85)" : "grayscale(1) sepia(0.3) contrast(1.3) brightness(0.8)" }} />
        </div>
      ) : visual?.icon ? (
        <svg viewBox="0 0 24 24" width={760} height={760} style={{ position: "absolute", left: 160, top: 760, overflow: "visible", filter: `drop-shadow(0 0 24px ${RED})` }}
          fill="none" stroke={BONE} strokeWidth={0.5} strokeLinecap="round" strokeLinejoin="round" dangerouslySetInnerHTML={{ __html: visual.icon }} />
      ) : null}
      {year ? <div style={{ position: "absolute", left: 80, top: 150 }}><Paper text={year} at={-30} size={80} rotate={-3} font={serif} /></div> : null}
      <div style={{ position: "absolute", left: 70, right: 70, top: 300, textAlign: "center", fontFamily: serif, fontWeight: 700,
        fontSize: 118, lineHeight: 1.08, color: BONE, textShadow: "0 8px 30px rgba(0,0,0,0.9)" }}>
        {lines.map((l, i) => (
          <div key={i}>{l.split(" ").map((w, k) => (
            <span key={k} style={{ color: reds.has(norm(w)) ? RED : BONE, marginRight: "0.2em" }}>{w}</span>
          ))}</div>
        ))}
      </div>
      <div style={{ position: "absolute", bottom: 120, width: "100%", textAlign: "center", fontFamily: mono, fontSize: 34,
        letterSpacing: "0.3em", color: "rgba(236,230,216,0.6)" }}>WHAT HIDES INSIDE</div>
    </AbsoluteFill>
  );
};
