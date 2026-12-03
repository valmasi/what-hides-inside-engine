import React from "react";
import { AbsoluteFill, Easing, interpolate, random, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { evolvePath, getLength, getPointAtLength } from "@remotion/paths";
import { color, font } from "./theme";
import { useScene, useTimeline } from "./timeline";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

/** 0..1 progress from frame `start` over `dur` frames, eased. */
export const useProgress = (start: number, dur: number, e = ease) => {
  const f = useCurrentFrame();
  return interpolate(f, [start, start + Math.max(1, dur)], [0, 1], { ...clamp, easing: e });
};
export const useSpring = (start: number, damping = 18, mass = 0.9) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - start, fps, config: { damping, mass, stiffness: 120 } });
};
/** Fade-out over the scene's last `n` frames so scene cuts never pop. */
export const useSceneExit = (n = 12) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const sc = useScene();
  const len = sc.frames || durationInFrames;
  return interpolate(f, [len - n, len], [1, 0], clamp);
};

// ---------------------------------------------------------------- backdrop
export const Backdrop: React.FC<{ hue?: string; density?: number; seed?: string }> = ({ hue = color.signal, density = 70, seed = "bg" }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const dots = Array.from({ length: density }, (_, i) => {
    const x = random(`${seed}x${i}`) * width;
    const y0 = random(`${seed}y${i}`) * height;
    const sp = 0.08 + random(`${seed}s${i}`) * 0.25;
    const y = (y0 - f * sp + height * 10) % height;
    const r = 0.8 + random(`${seed}r${i}`) * 1.8;
    const tw = 0.25 + 0.35 * Math.sin(f / (20 + i % 17) + i);
    return <circle key={i} cx={x} cy={y} r={r} fill={hue} opacity={tw * 0.5} />;
  });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 38%, ${color.ground2} 0%, ${color.ground} 70%)` }}>
      <svg width={width} height={height} style={{ position: "absolute" }}>
        <defs>
          <pattern id="grid" width="80" height="80" patternUnits="userSpaceOnUse">
            <path d="M 80 0 L 0 0 0 80" fill="none" stroke="rgba(120,160,255,0.05)" strokeWidth="1" />
          </pattern>
        </defs>
        <rect width={width} height={height} fill="url(#grid)" />
        {dots}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- typography
export const KineticTitle: React.FC<{ text: string; start?: number; size?: number; color?: string; stagger?: number; weight?: number; align?: "center" | "left"; style?: React.CSSProperties }> = ({
  text, start = 0, size = 96, color: c = color.ink, stagger = 3, weight = 700, align = "center", style,
}) => {
  const f = useCurrentFrame();
  return (
    <div style={{ fontFamily: font.display, fontSize: size, fontWeight: weight, color: c, letterSpacing: "-0.025em", lineHeight: 1.06, textAlign: align, ...style }}>
      {text.split(" ").map((w, i) => {
        const p = interpolate(f, [start + i * stagger, start + i * stagger + 16], [0, 1], { ...clamp, easing: ease });
        return (
          <span key={i} style={{ display: "inline-block", marginRight: "0.26em", opacity: p, transform: `translateY(${(1 - p) * 0.45}em)`, filter: `blur(${(1 - p) * 10}px)` }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const Eyebrow: React.FC<{ text: string; start?: number; c?: string; size?: number }> = ({ text, start = 0, c = color.signal, size = 26 }) => {
  const p = useProgress(start, 18);
  return (
    <div style={{ fontFamily: font.mono, fontSize: size, letterSpacing: "0.22em", textTransform: "uppercase", color: c, opacity: p, transform: `translateX(${(1 - p) * -20}px)` }}>
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- icons (original line art)
export type IconName = "card" | "phone" | "terminal" | "bank" | "globe" | "server" | "lock" | "cup" | "clock" | "doc" | "store" | "chip" | "key" | "check" | "cross" | "watch" | "coin";
export const Icon: React.FC<{ name: IconName; size?: number; c?: string; sw?: number }> = ({ name, size = 64, c = color.ink, sw = 2.2 }) => {
  const p = { fill: "none", stroke: c, strokeWidth: sw, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  const g: Record<IconName, React.ReactNode> = {
    card: (<><rect x="6" y="14" width="52" height="36" rx="5" {...p} /><rect x="13" y="23" width="11" height="9" rx="2" {...p} /><path d="M13 41h18M36 41h8" {...p} /></>),
    phone: (<><rect x="18" y="5" width="28" height="54" rx="6" {...p} /><path d="M28 51h8" {...p} /></>),
    terminal: (<><rect x="14" y="4" width="36" height="56" rx="6" {...p} /><rect x="20" y="10" width="24" height="16" rx="2" {...p} /><path d="M21 34h4M30 34h4M39 34h4M21 41h4M30 41h4M39 41h4M21 48h4M30 48h4M39 48h4" {...p} /></>),
    bank: (<><path d="M6 24 32 9l26 15z" {...p} /><path d="M12 27v20M24 27v20M40 27v20M52 27v20M6 52h52" {...p} /></>),
    globe: (<><circle cx="32" cy="32" r="24" {...p} /><ellipse cx="32" cy="32" rx="10" ry="24" {...p} /><path d="M8 32h48M12 20h40M12 44h40" {...p} /></>),
    server: (<><rect x="10" y="8" width="44" height="14" rx="3" {...p} /><rect x="10" y="25" width="44" height="14" rx="3" {...p} /><rect x="10" y="42" width="44" height="14" rx="3" {...p} /><path d="M17 15h2M17 32h2M17 49h2" {...p} /></>),
    lock: (<><rect x="12" y="28" width="40" height="28" rx="5" {...p} /><path d="M20 28v-8a12 12 0 0 1 24 0v8M32 39v7" {...p} /></>),
    cup: (<><path d="M12 22h32v18a12 12 0 0 1-12 12h-8a12 12 0 0 1-12-12z" {...p} /><path d="M44 27h5a6 6 0 0 1 0 12h-5M20 8c0 4 4 4 4 8M30 8c0 4 4 4 4 8" {...p} /></>),
    clock: (<><circle cx="32" cy="32" r="24" {...p} /><path d="M32 18v14l10 6" {...p} /></>),
    doc: (<><path d="M16 6h22l10 10v42H16z" {...p} /><path d="M38 6v10h10M22 28h20M22 36h20M22 44h14" {...p} /></>),
    store: (<><path d="M8 26 13 10h38l5 16" {...p} /><path d="M8 26h48v4a8 8 0 0 1-16 0 8 8 0 0 1-16 0 8 8 0 0 1-16 0z" {...p} /><path d="M12 36v20h40V36M26 56V44h12v12" {...p} /></>),
    chip: (<><rect x="16" y="16" width="32" height="32" rx="4" {...p} /><path d="M16 28h10M38 28h10M16 38h10M38 38h10M32 16v10M32 38v10" {...p} /></>),
    key: (<><circle cx="20" cy="32" r="10" {...p} /><path d="M30 32h26M48 32v8M54 32v6" {...p} /></>),
    check: (<><circle cx="32" cy="32" r="24" {...p} /><path d="m21 33 8 8 15-17" {...p} /></>),
    cross: (<><circle cx="32" cy="32" r="24" {...p} /><path d="m23 23 18 18M41 23 23 41" {...p} /></>),
    watch: (<><circle cx="32" cy="32" r="15" {...p} /><path d="M24 19 26 6h12l2 13M24 45l2 13h12l2-13M32 24v8l5 3" {...p} /></>),
    coin: (<><ellipse cx="32" cy="22" rx="20" ry="8" {...p} /><path d="M12 22v20c0 4.4 9 8 20 8s20-3.6 20-8V22" {...p} /></>),
  };
  return <svg width={size} height={size} viewBox="0 0 64 64">{g[name]}</svg>;
};

// ---------------------------------------------------------------- diagram primitives
export const NodeBox: React.FC<{ x: number; y: number; w?: number; h?: number; title: string; sub?: string; icon?: IconName; accent?: string; start?: number; active?: number; dim?: boolean }> = ({
  x, y, w = 300, h = 150, title, sub, icon, accent = color.signal, start = 0, active = 0, dim = false,
}) => {
  const s = useSpring(start);
  const glow = active;
  return (
    <div style={{
      position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: 22,
      background: color.panel, border: `2px solid ${glow > 0.01 ? accent : color.panelEdge}`,
      boxShadow: `0 0 ${10 + 50 * glow}px ${accent}${Math.round(30 + 90 * glow).toString(16).padStart(2, "0")}, 0 20px 50px rgba(0,0,0,0.45)`,
      transform: `scale(${0.82 + 0.18 * s})`, opacity: s * (dim ? 0.38 : 1),
      display: "flex", alignItems: "center", gap: 18, padding: "0 24px", boxSizing: "border-box",
    }}>
      {icon && <Icon name={icon} size={Math.min(72, h * 0.5)} c={accent} />}
      <div>
        <div style={{ fontFamily: font.display, fontWeight: 700, fontSize: 34, color: color.ink, lineHeight: 1.05 }}>{title}</div>
        {sub && <div style={{ fontFamily: font.body, fontSize: 21, color: color.dim, marginTop: 6, lineHeight: 1.25 }}>{sub}</div>}
      </div>
    </div>
  );
};

/** A connection drawn on, optionally carrying packets. Coordinates are absolute. */
export const Wire: React.FC<{ d: string; start: number; dur?: number; c?: string; width?: number; dashed?: boolean; opacity?: number }> = ({ d, start, dur = 20, c = color.faint, width = 3, dashed = false, opacity = 1 }) => {
  const p = useProgress(start, dur, easeInOut);
  const { width: W, height: H } = useVideoConfig();
  const ev = evolvePath(p, d);
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <path d={d} fill="none" stroke={c} strokeWidth={width} opacity={opacity} strokeLinecap="round"
        strokeDasharray={dashed && p >= 1 ? "10 12" : ev.strokeDasharray} strokeDashoffset={dashed && p >= 1 ? 0 : ev.strokeDashoffset} />
    </svg>
  );
};

/** A labelled message travelling along a path between frames [start, start+dur]. */
export const Packet: React.FC<{ d: string; start: number; dur?: number; label?: string; c?: string; reverse?: boolean; hold?: boolean }> = ({ d, start, dur = 40, label, c = color.signal, reverse = false, hold = false }) => {
  const f = useCurrentFrame();
  const raw = interpolate(f, [start, start + dur], [0, 1], { ...clamp, easing: easeInOut });
  const visible = f >= start && (hold || f <= start + dur + 8);
  if (!visible) return null;
  const len = getLength(d);
  const t = reverse ? 1 - raw : raw;
  const pt = getPointAtLength(d, len * t) ?? { x: 0, y: 0 };
  const fade = hold ? 1 : interpolate(f, [start + dur, start + dur + 8], [1, 0], clamp);
  const appear = interpolate(f, [start, start + 6], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: pt.x, top: pt.y, transform: "translate(-50%,-50%)", opacity: fade * appear }}>
      <div style={{ width: 22, height: 22, borderRadius: 11, background: c, boxShadow: `0 0 24px 8px ${c}88`, margin: "0 auto" }} />
      {label && (
        <div style={{ position: "absolute", left: "50%", top: -58, transform: "translateX(-50%)", whiteSpace: "nowrap", fontFamily: font.mono, fontSize: 22, color: color.ink, background: "rgba(6,10,22,0.9)", border: `1.5px solid ${c}`, borderRadius: 10, padding: "6px 12px" }}>
          {label}
        </div>
      )}
    </div>
  );
};

export const Callout: React.FC<{ x: number; y: number; text: string; start: number; c?: string; size?: number; maxWidth?: number; align?: "left" | "center" }> = ({ x, y, text, start, c = color.ink, size = 30, maxWidth = 560, align = "left" }) => {
  const p = useProgress(start, 16);
  return (
    <div style={{ position: "absolute", left: x, top: y, maxWidth, transform: `translate(${align === "center" ? "-50%" : "0"}, ${(1 - p) * 14}px)`, opacity: p, fontFamily: font.body, fontSize: size, color: c, lineHeight: 1.3, textAlign: align }}>
      {text}
    </div>
  );
};

export const Pill: React.FC<{ text: string; c?: string; size?: number; style?: React.CSSProperties }> = ({ text, c = color.signal, size = 24, style }) => (
  <span style={{ display: "inline-block", fontFamily: font.mono, fontSize: size, color: c, border: `1.5px solid ${c}`, borderRadius: 999, padding: "6px 16px", background: "rgba(6,10,22,0.6)", ...style }}>{text}</span>
);

// ---------------------------------------------------------------- honesty furniture
export const IllustrativeTag: React.FC<{ text?: string }> = ({ text = "Illustrative · simplified" }) => {
  const sc = useScene();
  const { width } = useVideoConfig();
  if (!sc.illustrative) return null;
  return (
    <div style={{ position: "absolute", right: width > 1200 ? 56 : 40, top: width > 1200 ? 44 : 220, fontFamily: font.mono, fontSize: 20, letterSpacing: "0.12em", textTransform: "uppercase", color: color.ember, border: `1.5px solid ${color.ember}88`, borderRadius: 8, padding: "6px 12px", background: "rgba(6,10,22,0.7)" }}>
      {text}
    </div>
  );
};

export const SourceChip: React.FC = () => {
  const sc = useScene();
  const tl = useTimeline();
  const f = useCurrentFrame();
  const { width } = useVideoConfig();
  const pubs = sc.claims.flatMap((c) => (tl.sources?.[c] || "").split("; ")).map((s) => s.trim()).filter(Boolean);
  const cites = Array.from(new Set(pubs)).slice(0, width > 1200 ? 3 : 2);
  if (!cites.length) return null;
  const o = interpolate(f, [20, 35], [0, 0.85], clamp);
  return (
    <div style={{ position: "absolute", left: width > 1200 ? 56 : 40, bottom: width > 1200 ? 40 : 330, opacity: o, fontFamily: font.body, fontSize: width > 1200 ? 19 : 24, color: color.dim, maxWidth: width * 0.7 }}>
      <span style={{ color: color.faint, fontFamily: font.mono, letterSpacing: "0.1em" }}>SOURCE </span>
      {cites.join(" · ")}
    </div>
  );
};

// ---------------------------------------------------------------- captions (burned in for Shorts only)
export const BurnedCaptions: React.FC<{ y?: number; size?: number }> = ({ y = 1240, size = 64 }) => {
  const sc = useScene();
  const f = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const t = f / fps;
  // group into short phrases of <= 3 words, Shorts style
  const groups: { s: number; e: number; words: typeof sc.words }[] = [];
  let cur: typeof sc.words = [];
  sc.words.forEach((w, i) => {
    cur.push(w);
    const brk = cur.length >= 3 || /[.,!?;:]$/.test(w.w) || i === sc.words.length - 1;
    if (brk) { groups.push({ s: cur[0].s, e: cur[cur.length - 1].e, words: cur }); cur = []; }
  });
  const g = groups.find((g, i) => t >= g.s - 0.05 && t < (groups[i + 1]?.s ?? g.e + 0.6));
  if (!g) return null;
  return (
    <div style={{ position: "absolute", left: 0, width, top: y, textAlign: "center", padding: "0 70px", boxSizing: "border-box" }}>
      {g.words.map((w, i) => {
        const on = t >= w.s - 0.02;
        return (
          <span key={i} style={{ fontFamily: font.display, fontWeight: 700, fontSize: size, color: on ? color.ink : "rgba(238,242,255,0.45)", textShadow: "0 4px 18px rgba(0,0,0,0.85)", marginRight: "0.28em", display: "inline-block", transform: `scale(${on && t < w.e ? 1.06 : 1})` }}>
            {w.w.replace(/[“”"]/g, "")}
          </span>
        );
      })}
    </div>
  );
};

// ---------------------------------------------------------------- data
export const BarChart: React.FC<{ x: number; y: number; w: number; h: number; data: { label: string; value: number; c?: string }[]; start: number; unit?: string; max?: number }> = ({ x, y, w, h, data, start, unit = "", max }) => {
  const f = useCurrentFrame();
  const m = max ?? Math.max(...data.map((d) => d.value));
  const bw = w / data.length;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h }}>
      {data.map((d, i) => {
        const p = interpolate(f, [start + i * 6, start + i * 6 + 26], [0, 1], { ...clamp, easing: ease });
        const bh = (d.value / m) * (h - 70) * p;
        return (
          <div key={i} style={{ position: "absolute", left: i * bw + bw * 0.18, width: bw * 0.64, bottom: 50, height: bh, background: `linear-gradient(180deg, ${d.c ?? color.signal}, ${(d.c ?? color.signal)}55)`, borderRadius: "10px 10px 2px 2px" }}>
            <div style={{ position: "absolute", top: -42, width: "100%", textAlign: "center", fontFamily: font.mono, fontSize: 26, color: color.ink, opacity: p }}>{(d.value * p).toFixed(d.value % 1 ? 1 : 0)}{unit}</div>
            <div style={{ position: "absolute", bottom: -44, width: "100%", textAlign: "center", fontFamily: font.body, fontSize: 22, color: color.dim }}>{d.label}</div>
          </div>
        );
      })}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 48, height: 2, background: color.faint }} />
    </div>
  );
};

export const Counter: React.FC<{ from?: number; to: number; start: number; dur?: number; decimals?: number; prefix?: string; suffix?: string; style?: React.CSSProperties }> = ({ from = 0, to, start, dur = 30, decimals = 0, prefix = "", suffix = "", style }) => {
  const p = useProgress(start, dur);
  return <span style={{ fontVariantNumeric: "tabular-nums", ...style }}>{prefix}{(from + (to - from) * p).toFixed(decimals)}{suffix}</span>;
};

/** Radio field: expanding arcs (used for NFC). */
export const FieldWaves: React.FC<{ x: number; y: number; start: number; c?: string; rings?: number; radius?: number; period?: number }> = ({ x, y, start, c = color.signal, rings = 4, radius = 180, period = 36 }) => {
  const f = useCurrentFrame();
  if (f < start) return null;
  const on = interpolate(f, [start, start + 10], [0, 1], clamp);
  return (
    <svg style={{ position: "absolute", left: x - radius, top: y - radius, overflow: "visible" }} width={radius * 2} height={radius * 2}>
      {Array.from({ length: rings }, (_, i) => {
        const ph = (((f - start) / period + i / rings) % 1 + 1) % 1;
        return <circle key={i} cx={radius} cy={radius} r={radius * ph} fill="none" stroke={c} strokeWidth={3} opacity={on * (1 - ph) * 0.8} />;
      })}
    </svg>
  );
};

export const SceneFrame: React.FC<{ children: React.ReactNode; hue?: string; seed?: string; noExit?: boolean; push?: number }> = ({ children, hue, seed, noExit, push = 0 }) => {
  const exit = useSceneExit();
  const sc = useScene();
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale = 1 + push * interpolate(f, [0, sc.frames || durationInFrames], [0, 1], clamp);
  return (
    <AbsoluteFill>
      <Backdrop hue={hue} seed={seed ?? sc.id} />
      <AbsoluteFill style={{ opacity: noExit ? 1 : exit, transform: push ? `scale(${scale})` : undefined }}>{children}</AbsoluteFill>
      <IllustrativeTag />
      <SourceChip />
    </AbsoluteFill>
  );
};
