// v2 long-film scenes (1920x1080), bright style, driven by data in episode.yml so every scene of a long film can be
// art-directed without a bespoke component. Layout bands: headline 50-190, art 210-800, captions from y=850.
//
// scene props:
//   pal: grape|sunset|ocean|mint|night|berry     head: "Headline with *highlight*"     push: true (slow push-in)
//   beats: [{cue?, tx?, pal?, head?, items: [...]}]   (no beats -> one beat with `items`)
// item kinds (x, y are centres in frame pixels; `at` = frames after the beat starts; omit x to centre text items):
//   {icon: "Fluent name", x, y, s, at, from, glow, rot, float}
//   {emo: "noto name", x, y, s, at}
//   {stamp: "TEXT", x, y, at, bg, size, rot}          {chip: "text", x, y, at, size, bg, icon}
//   {big: "text", x, y, size, at, color}               {counter: 1000, prefix, suffix, x, y, size, at, dur}
//   {fx: confetti|rings|sparkles|speed, x, y, at, n, color, r}
//   {flow: "svg path", at, color, n, size}             {arrow: [x1, y1, x2, y2], at, color}
//   {gear: [x, y, r], teeth, speed, glow}              {barrel: [x, y, r], wind: [from, to], speed}
//   {balance: [x, y, r], amp}                          {escapement: [x, y, r]}
//   {clock: [x, y, r], minuteSpeed, hourSpeed}         {spectrum: [x, y, w, h], at}
//   {steps: [{label, icon, at, color}], x, y, gap}     {bottle: [x, y, h]}
//   {card: {x, y, scale, xray, spin}}                  {ruler: [{at, label, color, frame, up}], y}
//   {bars: [values 0..1], labels: [...], x, y, w, h, at, colors}
//   {code: "7F3A 91C2", y, at, size}
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { Backdrop, PalName } from "../../kit/Background";
import { CueBeats, Tx } from "../../kit/Beats";
import { Card3D } from "../../kit/Card3D";
import { Animoji, Fluent } from "../../kit/Emoji";
import { FluentName, NotoName } from "../../kit/assets";
import { Balance, Barrel, Bottle, ClockFace, Counter, Escapement, Gear, SizeRuler, Spectrum, Steps } from "../../kit/Mech";
import { Camera, clamp, Float, Pop } from "../../kit/motion";
import { Confetti, Flow, Rings, Sparkles, SpeedLines } from "../../kit/Particles";
import { Captions, Chip, display, Headline, IllustrativeTag, Stamp, YELLOW } from "../../kit/Text";
import { useScene } from "../../lib/timeline";

const W = 1920, H = 1080;
type Item = Record<string, any>;
type BeatSpec = { cue?: string; tx?: Tx; pal?: PalName; head?: string; items?: Item[]; push?: boolean };

const HEX = "0123456789ABCDEF";

const Centered: React.FC<{ x?: number; y: number; children: React.ReactNode }> = ({ x, y, children }) =>
  x === undefined ? (
    <div style={{ position: "absolute", left: 0, right: 0, top: y, textAlign: "center" }}>{children}</div>
  ) : (
    <div style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, 0)", whiteSpace: "nowrap" }}>{children}</div>
  );

const ItemView: React.FC<{ it: Item; dur: number; k: number }> = ({ it, dur, k }) => {
  const f = useCurrentFrame();
  const at = it.at ?? 0;
  if (it.icon) {
    const s = it.s ?? 220;
    return (
      <Pop at={at} from={it.from ?? "zoom"} rotate={it.rot ?? 0} out={it.out} style={{ position: "absolute", left: it.x - s / 2, top: it.y - s / 2 }}>
        <Float amp={it.float ?? 10} seed={k}><Fluent name={it.icon as FluentName} size={s} glow={it.glow} /></Float>
      </Pop>
    );
  }
  if (it.emo) {
    const s = it.s ?? 160;
    return <Pop at={at} style={{ position: "absolute", left: it.x - s / 2, top: it.y - s / 2 }}><Animoji name={it.emo as NotoName} size={s} /></Pop>;
  }
  if (it.stamp) return <Centered x={it.x} y={it.y}><Stamp text={it.stamp} at={at} bg={it.bg ?? "#ff2e63"} size={it.size ?? 90} rotate={it.rot ?? -5} /></Centered>;
  if (it.chip)
    return (
      <Centered x={it.x} y={it.y}>
        <Chip text={it.chip} at={at} size={it.size ?? 40} bg={it.bg} icon={it.icon2 ? <Fluent name={it.icon2 as FluentName} size={(it.size ?? 40) * 1.3} /> : undefined} />
      </Centered>
    );
  if (it.big) {
    const p = interpolate(f, [at, at + 10], [0, 1], clamp);
    return (
      <Centered x={it.x} y={it.y}>
        <div style={{ fontFamily: display, fontWeight: 900, fontSize: it.size ?? 120, color: it.color ?? "#fff", opacity: p, transform: `scale(${0.6 + 0.4 * p})`,
          textShadow: "0 8px 0 rgba(0,0,0,0.25), 0 0 40px rgba(255,255,255,0.3)", lineHeight: 1 }}>{it.big}</div>
      </Centered>
    );
  }
  if (it.counter !== undefined)
    return <Centered x={it.x} y={it.y}><Counter to={it.counter} from={it.from ?? 0} at={at} dur={it.dur ?? 30} prefix={it.prefix ?? ""} suffix={it.suffix ?? ""} size={it.size ?? 130} /></Centered>;
  if (it.fx === "confetti") return <Confetti at={at} x={it.x ?? W / 2} y={it.y ?? 400} n={it.n ?? 80} seed={`c${k}`} />;
  if (it.fx === "rings") return <Rings x={it.x} y={it.y} at={at} max={it.r ?? 420} every={it.every ?? 16} color={it.color ?? "#9ff7ff"} width={it.w ?? 10} />;
  if (it.fx === "sparkles") return <Sparkles x={it.x ?? W / 2} y={it.y ?? 480} r={it.r ?? 400} n={it.n ?? 14} color={it.color ?? YELLOW} seed={`s${k}`} />;
  if (it.fx === "speed") return <SpeedLines x={it.x ?? W / 2} y={it.y ?? 480} at={at} />;
  if (it.flow) return <Flow d={it.flow} at={at} n={it.n ?? 10} color={it.color ?? YELLOW} size={it.size ?? 20} w={W} h={H} />;
  if (it.arrow) {
    const [x1, y1, x2, y2] = it.arrow;
    const p = interpolate(f, [at, at + 14], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
    const xe = x1 + (x2 - x1) * p, ye = y1 + (y2 - y1) * p;
    const a = Math.atan2(y2 - y1, x2 - x1);
    return (
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <line x1={x1} y1={y1} x2={xe} y2={ye} stroke={it.color ?? "#fff"} strokeWidth={12} strokeLinecap="round" opacity={p > 0 ? 1 : 0} />
        {p > 0.9 && <path d={`M ${xe} ${ye} l ${-34 * Math.cos(a - 0.5)} ${-34 * Math.sin(a - 0.5)} M ${xe} ${ye} l ${-34 * Math.cos(a + 0.5)} ${-34 * Math.sin(a + 0.5)}`}
          stroke={it.color ?? "#fff"} strokeWidth={12} strokeLinecap="round" />}
      </svg>
    );
  }
  if (it.gear) {
    const [x, y, r] = it.gear;
    return <Pop at={at}><Gear x={x} y={y} r={r} teeth={it.teeth ?? 16} angle={f * (it.speed ?? 1.5)} glow={it.glow ?? 0} /></Pop>;
  }
  if (it.barrel) {
    const [x, y, r] = it.barrel;
    const [w0, w1] = it.wind ?? [0.4, 0.4];
    const w = interpolate(f, [at, Math.max(at + 1, dur - 10)], [w0, w1], clamp);
    return <Pop at={at}><Barrel x={x} y={y} r={r} wind={w} angle={f * (it.speed ?? 0.4)} glow={it.glow ?? (w1 > w0 ? w : 0)} /></Pop>;
  }
  if (it.balance) {
    const [x, y, r] = it.balance;
    const { fps } = { fps: 30 };
    const ph = (f / fps) * Math.PI * 2 * (it.hz ?? 0.9);
    return <Pop at={at}><Balance x={x} y={y} r={r} angle={Math.sin(ph) * (it.amp ?? 120)} glow={Math.abs(Math.cos(ph))} /></Pop>;
  }
  if (it.escapement) {
    const [x, y, r] = it.escapement;
    const step = Math.floor(Math.max(0, f - at) / 16);
    return <Pop at={at}><Escapement x={x} y={y} r={r} angle={step * 12} lever={step % 2 ? 1 : -1} flash={(f - at) % 16 < 5 ? 1 : 0} /></Pop>;
  }
  if (it.clock) {
    const [x, y, r] = it.clock;
    return <Pop at={at}><ClockFace x={x} y={y} r={r} minute={(it.minute0 ?? 0) + f * (it.minuteSpeed ?? 3)} hour={(it.hour0 ?? 300) + f * (it.hourSpeed ?? 0.25)} hiMinute={it.hiMinute} hiHour={it.hiHour} /></Pop>;
  }
  if (it.spectrum) {
    const [x, y, w, h] = it.spectrum;
    return <Spectrum x={x} y={y} w={w} h={h} at={at} color={it.color} peaks={it.peaks ?? [[0.2, 0.5, 0.02], [0.45, 0.8, 0.025], [0.5, 0.35, 0.015], [0.74, 0.6, 0.03]]} />;
  }
  if (it.steps)
    return <Steps x={it.x ?? 300} y={it.y ?? 260} gap={it.gap ?? 150} items={it.steps.map((s: Item) => ({ ...s, icon: s.icon ? <Fluent name={s.icon as FluentName} size={74} /> : undefined }))} />;
  if (it.bottle) { const [x, y, h] = it.bottle; return <Pop at={at}><Bottle x={x} y={y} h={h} /></Pop>; }
  if (it.card) {
    const c = it.card;
    const p = interpolate(f, [at, at + 24], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
    const xr = c.xray ? interpolate(f, [at + (c.xrayAt ?? 10), at + (c.xrayAt ?? 10) + 24], [0, 1], clamp) : 0;
    return <Card3D width={W} height={H} xray={xr} glow={xr * (0.5 + 0.5 * Math.sin(f / 6))}
      pose={{ rx: -0.3 + 0.06 * Math.sin(f / 30), ry: (c.spin ? f / 40 : 0.3 * Math.sin(f / 45)) - 2 * (1 - p), x: c.x ?? 0, y: c.y ?? 0, scale: c.scale ?? 0.9 }} />;
  }
  if (it.ruler) return <div style={{ position: "absolute", left: 420, top: 0, width: 1080 }}><SizeRuler y={it.y ?? 520} marks={it.ruler} minX={-380} maxX={1460} boxW={1000} /></div>;
  if (it.bars) {
    const vals: number[] = it.bars;
    const x = it.x ?? 460, y = it.y ?? 260, w = it.w ?? 1000, h = it.h ?? 460;
    return (
      <div style={{ position: "absolute", left: x, top: y, width: w, height: h, display: "flex", alignItems: "flex-end", gap: 28 }}>
        {vals.map((v, i) => {
          const p = interpolate(f, [at + i * 8, at + 14 + i * 8], [0, 1], { ...clamp, easing: (q) => 1 - Math.pow(1 - q, 3) });
          return (
            <div key={i} style={{ flex: 1, height: "100%", display: "flex", flexDirection: "column", justifyContent: "flex-end", alignItems: "center" }}>
              <div style={{ fontFamily: display, fontWeight: 900, fontSize: 34, color: "#fff", opacity: p, marginBottom: 8, whiteSpace: "nowrap" }}>{it.values?.[i] ?? ""}</div>
              <div style={{ width: "100%", height: `${v * p * 82}%`, borderRadius: "20px 20px 6px 6px", background: it.colors?.[i] ?? YELLOW, boxShadow: "0 10px 20px rgba(0,0,0,0.3)" }} />
              <div style={{ marginTop: 12, fontFamily: display, fontWeight: 800, fontSize: 30, color: "#fff", whiteSpace: "nowrap" }}>{it.labels?.[i] ?? ""}</div>
            </div>
          );
        })}
      </div>
    );
  }
  if (it.code) {
    const code: string = it.code;
    const shown = code.split("").map((ch, i) => (ch === " " ? " " : f >= at + 20 + i * 1.5 ? ch : HEX[Math.floor(random(`L${k}${i}-${Math.floor(f / 2)}`) * 16)])).join("");
    return (
      <Centered x={it.x} y={it.y ?? 600}>
        <div style={{ fontFamily: "monospace", fontWeight: 900, fontSize: it.size ?? 72, color: f >= at + 20 + code.length * 1.5 ? YELLOW : "#fff", letterSpacing: "0.06em",
          textShadow: "0 0 24px rgba(0,255,255,0.6), 0 6px 0 rgba(0,0,0,0.35)", opacity: f >= at ? 1 : 0 }}>{shown}</div>
      </Centered>
    );
  }
  return null;
};

// Long headings shrink to one line instead of running under the ILLUSTRATIVE tag (Poppins Black ~0.6 em per character).
const headSize = (text: string, maxW: number) => Math.round(Math.min(72, maxW / (0.6 * text.replace(/\*/g, "").length)));

const BeatView: React.FC<{ b: BeatSpec; pal: PalName; head?: string; dur: number; seed: number; tag: boolean; push: boolean; start: number }> = ({
  b, pal, head, dur, seed, tag, push, start,
}) => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  // `cue` on an item (or a step) pins it to the moment that word is spoken, relative to this beat's start.
  const when = (x: Item) => (x.cue && sc.cues[x.cue] !== undefined ? Math.round(sc.cues[x.cue] * fps) - start : 0) + (x.at ?? 0);
  const items: Item[] = (b.items ?? []).map((it) => ({ ...it, at: when(it), ...(it.steps ? { steps: it.steps.map((s: Item) => ({ ...s, at: when(s) })) } : {}) }));
  const shakes = items.filter((i) => i.stamp).map((i) => i.at + 1);
  return (
    <AbsoluteFill>
      <Backdrop pal={b.pal ?? pal} seed={seed} />
      <Camera push={push || b.push ? [0, dur, 1.0, 1.05] : undefined} drift={8} shakeAt={shakes}>
        {items.map((it, k) => <ItemView key={k} it={it} dur={dur} k={k + seed * 31} />)}
      </Camera>
      {(b.head ?? head) && <div style={{ position: "absolute", left: tag ? 300 : 80, right: tag ? 300 : 80, top: 50 }}>
        <Headline text={(b.head ?? head)!} at={3} size={headSize((b.head ?? head)!, tag ? 1320 : 1760)} /></div>}
      {tag && <IllustrativeTag x={36} y={36} />}
    </AbsoluteFill>
  );
};

/** Generic data-driven v2 scene for long films. */
export const L2: React.FC<{ pal?: PalName; head?: string; beats?: BeatSpec[]; items?: Item[]; push?: boolean; captions?: boolean }> = ({
  pal = "grape", head, beats, items, push = false, captions = true,
}) => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  const list: BeatSpec[] = beats && beats.length ? beats : [{ items: items ?? [] }];
  const seed = Math.floor(random(sc.id) * 1000);
  const startOf = (b: BeatSpec, i: number) => (i === 0 || !b.cue || sc.cues[b.cue] === undefined ? 0 : Math.round(sc.cues[b.cue] * fps));
  return (
    <AbsoluteFill style={{ background: "#120a2a" }}>
      <CueBeats beats={list.map((b, i) => ({ cue: b.cue, tx: b.tx ?? (["push", "cube", "iris", "slide-left", "flip"] as Tx[])[i % 5],
        render: (d: number) => <BeatView b={b} pal={pal} head={head} dur={d} seed={seed + i} tag={sc.illustrative} push={push} start={startOf(b, i)} /> }))} />
      {captions && <Captions y={858} size={62} />}
    </AbsoluteFill>
  );
};

/** Chapter card: big number + title with a burst. */
export const Chapter2: React.FC<{ n: number; title: string; pal?: PalName; icon?: string }> = ({ n, title, pal = "night", icon }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill>
      <Backdrop pal={pal} seed={n * 7} />
      <Camera push={[0, 4 * fps, 1.08, 1.0]} shakeAt={[6]}>
        <Rings x={W / 2} y={470} at={4} max={700} every={20} color="rgba(255,255,255,0.6)" width={8} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 230, textAlign: "center" }}>
          <Stamp text={`CHAPTER ${n}`} at={4} bg="#ff2e63" size={70} rotate={-4} />
        </div>
        <div style={{ position: "absolute", left: 120, right: 120, top: 420 }}><Headline text={title} at={10} size={130} /></div>
        {icon && <Pop at={18} style={{ position: "absolute", left: W / 2 - 110, top: 720 }}><Float><Fluent name={icon as FluentName} size={220} /></Float></Pop>}
        <Sparkles x={W / 2} y={520} r={700} n={18} color={YELLOW} seed={`ch${n}`} />
      </Camera>
      {f < 0 && null}
    </AbsoluteFill>
  );
};

/** Title card: film title with confetti and hero icons. */
export const Title2: React.FC<{ title: string; icons?: string[]; pal?: PalName }> = ({ title, icons = [], pal = "grape" }) => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  const t = Math.round((sc.cues["title"] ?? 0) * fps);
  return (
    <AbsoluteFill>
      <Backdrop pal={pal} seed={3} />
      <Camera push={[0, sc.frames, 1.0, 1.06]} shakeAt={[t]}>
        {icons.map((n, i) => (
          <Pop key={n} at={8 + i * 10} style={{ position: "absolute", left: 300 + i * ((W - 600) / Math.max(1, icons.length - 1)) - 110, top: 200 + (i % 2) * 90 }}>
            <Float seed={i}><Fluent name={n as FluentName} size={220} /></Float>
          </Pop>
        ))}
        <div style={{ position: "absolute", left: 100, right: 100, top: 560 }}><Headline text={title} at={t} size={104} stagger={3} /></div>
        <Confetti at={t} x={W / 2} y={560} n={110} seed="title" />
      </Camera>
      <Captions y={858} size={62} />
    </AbsoluteFill>
  );
};
