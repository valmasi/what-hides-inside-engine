// PILOT A scenes: "How a mechanical watch really works". Generic Swiss-lever movement, drawn in code.
// Motion is slowed and proportions simplified; every such scene is marked illustrative in episode.yml.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { color, font } from "../lib/theme";
import { useCue, useScene } from "../lib/timeline";
import { Balance, brass, EscapeWheel, escapementState, Gear, PalletFork, ruby, spiralPath, steel } from "../lib/mech";
import { BurnedCaptions, Callout, clamp, ease, Eyebrow, KineticTitle, Pill, SceneFrame } from "../lib/ui";

const W = 1920, H = 1080;
const fadeIn = (f: number, at: number, d = 14) => interpolate(f, [at, at + d], [0, 1], clamp);
const mono: React.CSSProperties = { fontFamily: font.mono };
const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", ...style }}>{children}</svg>;
const Label: React.FC<{ x: number; y: number; text: string; at: number; c?: string; size?: number; anchor?: "start" | "middle" | "end" }> = ({ x, y, text, at, c = color.ink, size = 30, anchor = "middle" }) => {
  const f = useCurrentFrame();
  return <text x={x} y={y} fill={c} fontFamily={font.body} fontSize={size} textAnchor={anchor} opacity={fadeIn(f, at)}>{text}</text>;
};
const useT = () => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return f / fps; };

// ----------------------------------------------------------------- a01 cold open
export const ColdBalance: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const nob = useCue("nobattery", 6), q = useCue("question", 10);
  const st = escapementState(t, 0.5, 230); // shown 8x slower than a 4 Hz balance
  return (
    <SceneFrame push={0.06}>
      <Svg>
        <Balance x={960} y={520} r={300} theta={st.theta} />
      </Svg>
      <div style={{ position: "absolute", right: 70, bottom: 70, ...mono, fontSize: 22, color: color.faint }}>slowed ×8 · illustrative</div>
      {f >= nob && <div style={{ position: "absolute", left: 120, top: 150, opacity: fadeIn(f, nob) }}>{["No battery", "No chip", "No software"].map((s, i) => <div key={s} style={{ fontFamily: font.display, fontSize: 54, fontWeight: 700, color: color.ink, opacity: fadeIn(f, nob + i * 12) }}>{s}</div>)}</div>}
      {f >= q && <div style={{ position: "absolute", left: 0, right: 0, bottom: 150 }}><KineticTitle text="So how does it know the time?" start={q} size={70} /></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a03 four jobs (exploded stack)
export const FourJobs: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [useCue("store", 1), useCue("transmit", 2.5), useCue("regulate", 4), useCue("display", 6)];
  const gen = useCue("generic", 8);
  const layers: [string, string, string][] = [["Store", "mainspring + barrel", brass], ["Transmit", "gear train", "#e0b45e"], ["Regulate", "escapement + balance", steel], ["Display", "motion works + hands", color.signal]];
  const spread = interpolate(f, [cues[0], cues[3] + 30], [0, 1], { ...clamp, easing: ease });
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 120, top: 150 }}><KineticTitle text="Four jobs" start={3} size={80} align="left" /></div>
      <div style={{ position: "absolute", left: 640, top: 140, width: 640, height: 800, perspective: 1600 }}>
        {layers.map(([t, sub, c], i) => {
          const y = 300 - spread * (i - 1.5) * 170;
          const on = f >= cues[i];
          return (
            <div key={t} style={{ position: "absolute", left: 70, top: y, width: 500, height: 300, borderRadius: "50%", border: `3px solid ${c}`, background: `${c}${on ? "30" : "10"}`, transform: "rotateX(68deg)", boxShadow: on ? `0 0 40px ${c}66` : "none", opacity: 0.35 + 0.65 * fadeIn(f, cues[i]) }} />
          );
        })}
      </div>
      {layers.map(([t, sub, c], i) => (
        <div key={t} style={{ position: "absolute", left: 1300, top: 690 - (i * 170) * spread - 40, opacity: fadeIn(f, cues[i]) }}>
          <div style={{ fontFamily: font.display, fontSize: 44, fontWeight: 700, color: c }}>{t}</div>
          <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>{sub}</div>
        </div>
      ))}
      {f >= gen && <div style={{ position: "absolute", left: 120, bottom: 110, opacity: fadeIn(f, gen) }}><Pill text="generic movement · slowed · colours added" c={color.ember} /></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a05 mainspring
export const Mainspring: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const barrel = useCue("barrel", 1), spring = useCue("spring", 3), wind = useCue("wind", 6), release = useCue("release", 10), teeth = useCue("teeth", 13);
  const tight = interpolate(f, [wind, wind + 70, release, release + 120], [0.05, 1, 1, 0.55], clamp);
  const barrelRot = f > release ? (f - release) * 0.35 : 0;
  const crownRot = f >= wind && f < wind + 70 ? (f - wind) * 6 : 0;
  return (
    <SceneFrame>
      <Svg>
        <g opacity={fadeIn(f, barrel - 10)}>
          <Gear x={900} y={560} r={300} n={90} rot={barrelRot} c={brass} spokes={0} opacity={fadeIn(f, teeth - 6) * 0.9 + 0.1} />
          <circle cx={900} cy={560} r={278} fill={color.ground} stroke={brass} strokeWidth={4} />
        </g>
        <g transform={`translate(900 560)`} opacity={fadeIn(f, spring)}>
          <path d={spiralPath(9, 40, 260, tight, (t * 0.4 * (f > release ? 1 : 0)))} fill="none" stroke={steel} strokeWidth={5} />
          <circle r={36} fill={color.ground} stroke={steel} strokeWidth={4} />
        </g>
        {/* crown */}
        <g transform={`translate(1450 560)`} opacity={fadeIn(f, wind - 8)}>
          <rect x={-50} y={-70} width={100} height={140} rx={16} fill={`${brass}33`} stroke={brass} strokeWidth={3} />
          {Array.from({ length: 7 }, (_, i) => <line key={i} x1={-50} x2={50} y1={-60 + ((i * 20 + crownRot) % 140)} y2={-60 + ((i * 20 + crownRot) % 140)} stroke={brass} strokeWidth={3} opacity={0.7} />)}
        </g>
      </Svg>
      <Callout x={1340} y={680} text={f < release ? "winding: coils pulled tight" : "relaxing: the barrel turns"} start={wind} size={32} c={f < release ? color.ember : color.green} />
      {f >= teeth && <Callout x={420} y={150} text="teeth on the barrel drive the gear train" start={teeth} size={32} c={brass} />}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a06 power reserve
export const PowerReserve: React.FC = () => {
  const f = useCurrentFrame();
  const res = useCue("reserve", 2), auto = useCue("auto", 9), slip = useCue("slip", 12);
  const hours = interpolate(f, [res, res + 60], [0, 42], { ...clamp, easing: ease });
  const rotor = f >= auto ? Math.sin((f - auto) / 18) * 70 : 0;
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 140, top: 220 }}>
        <Eyebrow text="Power reserve (example)" start={res} c={brass} />
        <div style={{ fontFamily: font.display, fontSize: 150, fontWeight: 700, color: color.ink }}>{hours.toFixed(0)} h</div>
        <div style={{ width: 640, height: 26, borderRadius: 13, border: `2px solid ${brass}`, overflow: "hidden" }}><div style={{ width: `${(hours / 48) * 100}%`, height: "100%", background: brass }} /></div>
        <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim, marginTop: 14, opacity: fadeIn(f, res + 40) }}>one widely used movement: ~42 h · many run about two days</div>
      </div>
      {f >= auto && (
        <Svg>
          <g transform="translate(1380 520)" opacity={fadeIn(f, auto)}>
            <circle r={240} fill="none" stroke={color.panelEdge} strokeWidth={3} />
            <g transform={`rotate(${rotor})`}><path d="M -230 0 A 230 230 0 0 0 230 0 L 120 0 A 120 120 0 0 1 -120 0 Z" fill={`${brass}44`} stroke={brass} strokeWidth={3} /></g>
            <circle r={18} fill={ruby} />
          </g>
          <Label x={1380} y={830} text="swinging weight winds the spring" at={auto} />
        </Svg>
      )}
      {f >= slip && <div style={{ position: "absolute", left: 1180, top: 880, opacity: fadeIn(f, slip) }}><Pill text="full? the spring's end slips — no over-winding" c={color.green} /></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- gear train geometry
type W = { name: string; R: number; p: number; n: number; c: string };
const TRAIN: W[] = [
  { name: "Barrel", R: 170, p: 0, n: 80, c: brass },
  { name: "Centre wheel", R: 130, p: 34, n: 64, c: "#e0b45e" },
  { name: "Third wheel", R: 105, p: 30, n: 60, c: "#e7c27a" },
  { name: "Fourth wheel", R: 95, p: 26, n: 56, c: "#efd193" },
  { name: "Escape wheel", R: 70, p: 22, n: 15, c: steel },
];
const trainPos = () => {
  const pos: { x: number; y: number }[] = [{ x: 260, y: 620 }];
  const dirs = [-0.35, 0.3, -0.3, 0.25];
  for (let i = 1; i < TRAIN.length; i++) {
    const d = TRAIN[i - 1].R + TRAIN[i].p; // wheel i-1 meshes with pinion of wheel i
    const a = dirs[i - 1];
    pos.push({ x: pos[i - 1].x + Math.cos(a) * d, y: pos[i - 1].y + Math.sin(a) * d });
  }
  return pos;
};
const trainSpeeds = (base: number) => {
  const w = [base];
  for (let i = 1; i < TRAIN.length; i++) w.push(-w[i - 1] * (TRAIN[i - 1].R / TRAIN[i].p) * 0.55); // visual ratio, not to scale
  return w;
};
const Train: React.FC<{ appear: number[]; t: number; base?: number; highlight?: number }> = ({ appear, t, base = 3, highlight = -1 }) => {
  const f = useCurrentFrame();
  const pos = trainPos();
  const w = trainSpeeds(base);
  return (
    <Svg>
      {TRAIN.map((g, i) => {
        if (f < appear[i]) return null;
        const o = fadeIn(f, appear[i]);
        const rot = (w[i] * t) % 360;
        return (
          <g key={g.name} opacity={o}>
            {i === TRAIN.length - 1 ? <EscapeWheel x={pos[i].x} y={pos[i].y} r={g.R} rot={rot} /> : <Gear x={pos[i].x} y={pos[i].y} r={g.R} n={g.n} rot={rot} c={g.c} glow={highlight === i} />}
            {g.p > 0 && <Gear x={pos[i].x} y={pos[i].y} r={g.p} n={8} rot={rot} c={g.c} spokes={0} h={8} />}
          </g>
        );
      })}
    </Svg>
  );
};

export const GearTrain: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const c1 = useCue("centre", 3), c2 = useCue("third", 7), c3 = useCue("fourth", 9), c4 = useCue("escape", 13);
  const pos = trainPos();
  const appear = [0, c1 - 6, c2 - 6, c3 - 6, c4 - 6];
  const labels: [string, string][] = [["Barrel", ""], ["Centre wheel", "once an hour · minute hand"], ["Third wheel", ""], ["Fourth wheel", "usually once a minute · seconds"], ["Escape wheel", "odd-shaped teeth"]];
  const hi = f >= c4 ? 4 : f >= c3 ? 3 : f >= c2 ? 2 : f >= c1 ? 1 : 0;
  return (
    <SceneFrame push={0.02}>
      <Train appear={appear} t={t} highlight={hi} />
      {labels.map(([n, s], i) => f >= appear[i] + 6 && (
        <div key={n} style={{ position: "absolute", left: pos[i].x - 160, top: pos[i].y + TRAIN[i].R + 16, width: 320, textAlign: "center", opacity: fadeIn(f, appear[i] + 6) }}>
          <div style={{ fontFamily: font.display, fontSize: 28, fontWeight: 700, color: hi === i ? color.ink : color.dim }}>{n}</div>
          {s && <div style={{ fontFamily: font.body, fontSize: 21, color: color.dim }}>{s}</div>}
        </div>
      ))}
      <div style={{ position: "absolute", right: 70, top: 60, ...mono, fontSize: 22, color: color.faint }}>speeds not to scale</div>
    </SceneFrame>
  );
};

export const GearRatio: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const big = useCue("big", 1.5), faster = useCue("faster", 4), weaker = useCue("weaker", 6), result = useCue("result", 8);
  const speed = interpolate(f, [faster, faster + 40], [0.2, 1], clamp);
  const force = interpolate(f, [weaker, weaker + 40], [1, 0.25], clamp);
  return (
    <SceneFrame>
      <Svg>
        <Gear x={620} y={560} r={260} n={80} rot={t * 8} c={brass} />
        <Gear x={620 + 260 + 50} y={560} r={50} n={10} rot={-t * 8 * (260 / 50)} c={steel} spokes={0} h={12} />
      </Svg>
      <Callout x={420} y={180} text="big wheel" start={big} size={34} c={brass} />
      <Callout x={860} y={430} text="small pinion" start={big + 15} size={34} c={steel} />
      <div style={{ position: "absolute", left: 1180, top: 360, width: 600 }}>
        {[["speed", speed, color.signal, faster], ["force", force, color.ember, weaker]].map(([n, v, c, at]) => (
          <div key={n as string} style={{ marginBottom: 46, opacity: fadeIn(f, at as number) }}>
            <div style={{ fontFamily: font.body, fontSize: 32, color: color.ink }}>{n as string}</div>
            <div style={{ height: 30, borderRadius: 15, border: `2px solid ${c}`, overflow: "hidden", marginTop: 8 }}><div style={{ width: `${(v as number) * 100}%`, height: "100%", background: c as string }} /></div>
          </div>
        ))}
        {f >= result && <div style={{ fontFamily: font.body, fontSize: 30, color: color.dim, opacity: fadeIn(f, result) }}>slow &amp; strong in → fast &amp; gentle out</div>}
      </div>
    </SceneFrame>
  );
};

export const Runaway: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const spin = useCue("spin", 2), gate = useCue("gate", 6);
  const runaway = f >= spin && f < gate;
  const tt = runaway ? t + Math.pow((f - spin) / 30, 2) * 4 : t;
  return (
    <SceneFrame>
      <div style={{ filter: runaway ? "blur(1.5px)" : undefined }}>
        <Train appear={[0, 0, 0, 0, 0]} t={f >= gate ? (spin / 30) : tt} base={runaway ? 30 : 3} />
      </div>
      {runaway && <div style={{ position: "absolute", left: 120, top: 120 }}><Pill text="no escapement: energy gone almost at once" c={color.red} size={30} /></div>}
      {f >= gate && <div style={{ position: "absolute", left: 1150, top: 160, opacity: fadeIn(f, gate) }}><KineticTitle text="The escapement" start={gate} size={84} align="left" /><div style={{ fontFamily: font.body, fontSize: 30, color: color.dim }}>lets it move in small, regular steps</div></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a12 escapement (core mechanism)
const EW = { x: 760, y: 700, r: 190 };
const PF = { x: 760, y: 420 };
const BW = { x: 760, y: 125 };
const EscapementRig: React.FC<{ t: number; f0: number; showBalance?: boolean; dimFork?: boolean; glowPallet?: number }> = ({ t, f0, showBalance = true }) => {
  const s = escapementState(t, f0, 200, 15);
  return (
    <Svg>
      <EscapeWheel x={EW.x} y={EW.y} r={EW.r} rot={s.escape} />
      <PalletFork x={PF.x} y={PF.y} rot={s.fork} armL={150} toBalance={250} />
      {showBalance && <Balance x={BW.x + 0} y={BW.y + 0} r={150} theta={s.theta} />}
      {s.impulse && <circle cx={PF.x + (s.fork > 0 ? -150 : 150)} cy={PF.y + 82} r={46} fill="none" stroke={ruby} strokeWidth={4} opacity={0.8} />}
    </Svg>
  );
};

export const Escapement: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const fork = useCue("fork", 1.5), lock = useCue("lock", 4), pin = useCue("pin", 7), unlock = useCue("unlock", 10), impulse = useCue("impulse", 12), cat = useCue("catch", 16);
  // stay locked until the pin cue, then run at a slow, readable rate
  const tt = f < pin ? 0.12 : 0.12 + (t - pin / 30);
  return (
    <SceneFrame push={0.02}>
      <div style={{ position: "absolute", inset: 0, transform: "translate(160px, 0px) scale(0.85)" }}><EscapementRig t={tt} f0={0.25} /></div>
      <div style={{ position: "absolute", left: 1180, top: 160, width: 640 }}>
        {[[fork, "Pallet fork with two jewels (pallets)", steel], [lock, "A pallet locks the escape wheel", ruby], [pin, "The balance's pin flicks the fork", brass], [unlock, "Unlock: the tooth slips free", color.signal], [impulse, "Impulse: tooth pushes pallet → fork → balance", color.green], [cat, "The other pallet catches the next tooth", ruby]].map(([at, txt, c], i) => (
          <div key={i} style={{ display: "flex", gap: 16, alignItems: "center", marginBottom: 22, opacity: f >= (at as number) ? 1 : 0.0, transform: `translateX(${(1 - fadeIn(f, at as number)) * 20}px)` }}>
            <div style={{ width: 16, height: 16, borderRadius: 8, background: c as string }} />
            <div style={{ fontFamily: font.body, fontSize: 30, color: color.ink }}>{txt as string}</div>
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", right: 70, bottom: 60, ...mono, fontSize: 22, color: color.faint }}>slowed ×16 · generic geometry</div>
    </SceneFrame>
  );
};

export const EscapementCycle: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const free = useCue("free", 1), ret = useCue("return", 3), two = useCue("two", 7), tick = useCue("tick", 9);
  const st = escapementState(t, 0.25, 200);
  // plot of balance angle with impulse marks
  const pts = Array.from({ length: 200 }, (_, i) => {
    const tt = t - 8 + (i / 200) * 8;
    return `${1120 + i * 3.6},${560 - 140 * Math.sin(2 * Math.PI * 0.25 * tt)}`;
  }).join(" ");
  return (
    <SceneFrame push={0.02}>
      <div style={{ position: "absolute", inset: 0, transform: "translate(-80px, 40px) scale(0.75)" }}><EscapementRig t={t} f0={0.25} /></div>
      <Svg>
        <line x1={1120} x2={1840} y1={560} y2={560} stroke={color.faint} strokeWidth={2} />
        <polyline points={pts} fill="none" stroke={brass} strokeWidth={4} opacity={fadeIn(f, free)} />
        <text x={1120} y={380} fill={color.dim} fontFamily={font.body} fontSize={26} opacity={fadeIn(f, free)}>balance angle</text>
        {st.impulse && f >= two && <circle cx={1840} cy={560} r={16} fill={color.green} />}
      </Svg>
      {f >= ret && <Callout x={1120} y={760} text="hairspring pulls it back" start={ret} size={30} c={color.signal} />}
      {f >= two && <Callout x={1120} y={820} text="two kicks per full swing (at the centre crossings)" start={two} size={30} c={color.green} />}
      {f >= tick && <div style={{ position: "absolute", left: 1120, top: 900, opacity: fadeIn(f, tick) }}><Pill text="tick: mostly teeth landing on the pallets" c={ruby} size={28} /></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a15 oscillator
export const Oscillator: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const sp = useCue("spring", 2), over = useCue("overshoot", 4), rhythm = useCue("rhythm", 6), set = useCue("set", 8), four = useCue("four", 12);
  const st = escapementState(t, 0.4, 200);
  return (
    <SceneFrame>
      <Svg><Balance x={620} y={560} r={280} theta={f < sp ? 0 : st.theta} /></Svg>
      <div style={{ position: "absolute", left: 1080, top: 200, width: 740 }}>
        <Eyebrow text="Balance + hairspring = oscillator" start={4} c={brass} />
        {f >= set && (
          <div style={{ marginTop: 40, opacity: fadeIn(f, set) }}>
            <div style={{ fontFamily: font.body, fontSize: 32, color: color.ink }}>Rate set mostly by:</div>
            <div style={{ display: "flex", gap: 20, marginTop: 16 }}><Pill text="wheel mass & width (inertia)" c={brass} /><Pill text="spring stiffness" c={color.signal} /></div>
            <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim, marginTop: 14 }}>T ≈ 2π √(I / κ)</div>
          </div>
        )}
        {f >= four && (
          <div style={{ marginTop: 60, opacity: fadeIn(f, four) }}>
            <div style={{ fontFamily: font.display, fontSize: 110, fontWeight: 700, color: color.ink }}>4 Hz</div>
            <div style={{ ...mono, fontSize: 30, color: brass }}>28,800 vibrations / hour</div>
            <div style={{ fontFamily: font.body, fontSize: 24, color: color.dim }}>common in modern movements · shown slowed</div>
          </div>
        )}
      </div>
      {f >= over && f < rhythm + 60 && <Callout x={420} y={900} text="twist → spring pulls back → overshoot → back again" start={over} size={28} c={color.dim} />}
    </SceneFrame>
  );
};

export const Regulator: React.FC = () => {
  const f = useCurrentFrame();
  const idx = useCue("index", 2), faster = useCue("faster", 5), jewels = useCue("jewels", 9);
  const pos = interpolate(f, [faster, faster + 40, faster + 80, faster + 120], [0, 1, -1, 0], clamp);
  return (
    <SceneFrame>
      <Svg>
        <g transform="translate(560 560)">
          <path d={spiralPath(8, 30, 300, 0.25)} fill="none" stroke={color.signal} strokeWidth={4} />
          <g transform={`rotate(${-60 + pos * 18})`} opacity={fadeIn(f, idx)}>
            <line x1={0} y1={0} x2={330} y2={0} stroke={steel} strokeWidth={10} strokeLinecap="round" />
            <circle cx={300} cy={0} r={18} fill="none" stroke={steel} strokeWidth={5} />
          </g>
        </g>
      </Svg>
      {f >= faster && (
        <div style={{ position: "absolute", left: 1000, top: 300, opacity: fadeIn(f, faster) }}>
          <div style={{ fontFamily: font.display, fontSize: 48, fontWeight: 700, color: pos > 0.1 ? color.green : pos < -0.1 ? color.ember : color.ink }}>{pos > 0.1 ? "shorter → faster" : pos < -0.1 ? "longer → slower" : "regulator"}</div>
        </div>
      )}
      {f >= jewels && (
        <div style={{ position: "absolute", left: 1000, top: 520, display: "flex", gap: 22, alignItems: "center", opacity: fadeIn(f, jewels) }}>
          {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{ width: 46, height: 46, borderRadius: 23, background: `radial-gradient(circle at 35% 35%, #ff9fb0, ${ruby} 60%, #8a0f2a)`, boxShadow: `0 0 18px ${ruby}` }} />)}
          <div style={{ fontFamily: font.body, fontSize: 30, color: color.ink, maxWidth: 520 }}>synthetic ruby bearings: hard, smooth, slow to wear</div>
        </div>
      )}
    </SceneFrame>
  );
};

export const Accuracy: React.FC = () => {
  const f = useCurrentFrame();
  const cosc = useCue("cosc", 2), ord = useCue("ordinary", 9);
  const x0 = 260, x1 = 1660, scale = (x1 - x0) / 30; // -15..+15 s/day
  const X = (s: number) => x0 + (s + 15) * scale;
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 260, top: 200 }}><Eyebrow text="seconds per day, slow ← → fast" start={2} /></div>
      <Svg>
        <line x1={x0} x2={x1} y1={540} y2={540} stroke={color.faint} strokeWidth={3} />
        {[-15, -10, -5, 0, 5, 10, 15].map((s) => <g key={s}><line x1={X(s)} x2={X(s)} y1={525} y2={555} stroke={color.faint} strokeWidth={2} /><text x={X(s)} y={600} fill={color.dim} fontFamily={font.mono} fontSize={24} textAnchor="middle">{s > 0 ? `+${s}` : s}</text></g>)}
        {f >= cosc && <rect x={X(-4)} y={480} width={(X(6) - X(-4)) * fadeIn(f, cosc, 25)} height={120} rx={12} fill={`${color.green}33`} stroke={color.green} strokeWidth={3} />}
      </Svg>
      {f >= cosc && <Callout x={X(-4)} y={660} text="certified chronometer: average −4 to +6 s/day (in testing)" start={cosc + 10} size={32} c={color.green} maxWidth={1000} />}
      {f >= ord && <Callout x={X(-4)} y={740} text="not every watch is tested to this standard" start={ord} size={30} c={color.dim} maxWidth={1000} />}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a19 motion works & hands
export const MotionWorks: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const minute = useCue("minute", 2), set = useCue("set", 6), reduce = useCue("reduce", 9), hour = useCue("hour", 12);
  const minAng = t * 36; // shown fast
  return (
    <SceneFrame>
      <Svg>
        {/* dial */}
        <g transform="translate(1340 540)">
          <circle r={330} fill="rgba(238,242,255,0.04)" stroke={color.panelEdge} strokeWidth={3} />
          {Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={-300} x2={0} y2={-270} stroke={color.dim} strokeWidth={6} transform={`rotate(${i * 30})`} />)}
          <line x1={0} y1={0} x2={0} y2={-180} stroke={color.ink} strokeWidth={14} strokeLinecap="round" transform={`rotate(${minAng / 12})`} opacity={fadeIn(f, hour - 10)} />
          <line x1={0} y1={0} x2={0} y2={-270} stroke={color.signal} strokeWidth={8} strokeLinecap="round" transform={`rotate(${minAng})`} opacity={fadeIn(f, minute)} />
          <circle r={16} fill={ruby} />
        </g>
        {/* motion works schematic */}
        <g opacity={fadeIn(f, reduce)}>
          <Gear x={420} y={480} r={60} n={12} rot={minAng} c={color.signal} spokes={0} />
          <Gear x={420 + 60 + 150} y={480} r={150} n={36} rot={-minAng * (60 / 150)} c={brass} />
          <Gear x={630} y={480} r={40} n={10} rot={-minAng * (60 / 150)} c={brass} spokes={0} />
          <Gear x={630 - 40 - 160 + 160} y={760} r={160} n={40} rot={minAng / 12} c="#e7c27a" opacity={0.85} />
        </g>
      </Svg>
      {f >= minute && <Callout x={180} y={180} text="minute hand on the cannon pinion (friction fit)" start={minute} size={30} c={color.signal} maxWidth={700} />}
      {f >= set && <div style={{ position: "absolute", left: 180, top: 280, opacity: fadeIn(f, set) }}><Pill text="so the hands can be set safely" c={color.green} /></div>}
      {f >= reduce && <Callout x={180} y={930} text="motion works: 12 : 1 → hour hand once every 12 hours" start={reduce} size={30} c={brass} maxWidth={900} />}
      <div style={{ position: "absolute", right: 70, top: 60, ...mono, fontSize: 22, color: color.faint }}>hands sped up</div>
    </SceneFrame>
  );
};

export const Assembled: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const cues = [useCue("spring", 1), useCue("gears", 2.5), useCue("gate", 4), useCue("heart", 6), useCue("hands", 8)];
  const words = ["The spring pushes", "Gears pass it on", "Escapement holds back", "Balance keeps time", "Hands count steps"];
  return (
    <SceneFrame push={0.03}>
      <div style={{ position: "absolute", inset: 0, transform: "translate(-120px, 40px) scale(0.92)" }}><Train appear={[0, 0, 0, 0, 0]} t={t} /></div>
      <div style={{ position: "absolute", left: 1360, top: 220 }}>
        {words.map((w, i) => <div key={w} style={{ fontFamily: font.display, fontSize: 42, fontWeight: 700, color: f >= cues[i] ? color.ink : color.faint, marginBottom: 26, opacity: 0.3 + 0.7 * fadeIn(f, cues[i]) }}>{`0${i + 1}  ${w}`}</div>)}
      </div>
    </SceneFrame>
  );
};

export const RecapA: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const sc = useScene();
  const { durationInFrames } = useVideoConfig();
  const count = useCue("count", 3), end = useCue("end", 8);
  const st = escapementState(t, 0.5, 220);
  const outro = interpolate(f, [(sc.frames || durationInFrames) - 60, (sc.frames || durationInFrames) - 20], [0, 1], clamp);
  return (
    <SceneFrame noExit>
      <div style={{ opacity: 1 - outro }}>
        <Svg><Balance x={480} y={540} r={230} theta={st.theta} /></Svg>
        {f >= count && <div style={{ position: "absolute", left: 880, top: 330, opacity: fadeIn(f, count) }}><div style={{ fontFamily: font.display, fontSize: 120, fontWeight: 700, color: color.ink }}>691,200</div><div style={{ fontFamily: font.body, fontSize: 32, color: color.dim }}>beats a day at 8 beats per second</div></div>}
        {f >= end && <div style={{ position: "absolute", left: 880, top: 640, width: 900 }}><KineticTitle text="Just a spring, some wheels, and a very patient heartbeat." start={end} size={48} weight={500} align="left" /></div>}
      </div>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: outro, gap: 16 }}>
        <svg width={120} height={120} viewBox="0 0 120 120"><circle cx="60" cy="60" r="44" fill="none" stroke={color.signal} strokeWidth="3" /><circle cx="60" cy="60" r="10" fill={color.signal} /><circle cx="60" cy="60" r="26" fill="none" stroke={color.signal} strokeWidth="2" strokeDasharray="4 7" /></svg>
        <div style={{ fontFamily: font.display, fontSize: 64, fontWeight: 700, color: color.ink }}>What Hides Inside</div>
        <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>Sources in the description</div>
      </div>
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- Shorts (portrait)
export const ShortSpring: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const wind = useCue("wind", 3), rel = useCue("release", 9), res = useCue("reserve", 14);
  const tight = interpolate(f, [wind, wind + 60, rel, rel + 100], [0.05, 1, 1, 0.5], clamp);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 60, right: 60, top: 250, opacity: interpolate(f, [70, 90], [1, 0], clamp) }}><KineticTitle text="Where a watch keeps its energy" start={2} size={80} /></div>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <Gear x={540} y={820} r={340} n={96} rot={f > rel ? (f - rel) * 0.25 : 0} c={brass} spokes={0} />
        <Gear x={540 + 340 + 70} y={820 - 0} r={70} n={20} rot={f > rel ? -(f - rel) * 0.25 * (340 / 70) : 0} c={steel} opacity={fadeIn(f, rel)} />
        <g transform="translate(540 820)">
          <circle r={318} fill={color.ground} stroke={brass} strokeWidth={6} />
          <path d={spiralPath(9, 40, 300, tight, f > rel ? t * 0.5 : 0)} fill="none" stroke={steel} strokeWidth={6} />
          <circle r={36} fill={color.ground} stroke={steel} strokeWidth={4} />
        </g>
      </svg>
      {f >= res && <div style={{ position: "absolute", left: 0, right: 0, top: 1210, textAlign: "center", opacity: fadeIn(f, res) }}><Pill text="many movements: about two days" c={brass} size={38} /></div>}
      <BurnedCaptionsLocal />
    </SceneFrame>
  );
};

export const ShortTick: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const run = useCue("lock", 4);
  const tt = f < run ? 0.12 : 0.12 + (t - run / 30);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 60, right: 60, top: 250, opacity: interpolate(f, [70, 90], [1, 0], clamp) }}><KineticTitle text="What makes a watch tick?" start={2} size={84} /></div>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transform: "translate(-220px, 440px) scale(1)", transformOrigin: "0 0" }}><EscapementRig t={tt} f0={0.25} /></div>
      <BurnedCaptionsLocal />
    </SceneFrame>
  );
};

export const ShortHands: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const red = useCue("reduce", 8);
  const minAng = t * 40;
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 60, right: 60, top: 250, opacity: interpolate(f, [70, 90], [1, 0], clamp) }}><KineticTitle text="How the hands know where to go" start={2} size={78} /></div>
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        <g transform="translate(540 820)">
          <circle r={360} fill="rgba(238,242,255,0.04)" stroke={color.panelEdge} strokeWidth={3} />
          {Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={-330} x2={0} y2={-295} stroke={color.dim} strokeWidth={7} transform={`rotate(${i * 30})`} />)}
          <line x1={0} y1={0} x2={0} y2={-200} stroke={color.ink} strokeWidth={16} strokeLinecap="round" transform={`rotate(${minAng / 12})`} />
          <line x1={0} y1={0} x2={0} y2={-300} stroke={color.signal} strokeWidth={9} strokeLinecap="round" transform={`rotate(${minAng})`} />
          <circle r={18} fill={ruby} />
        </g>
      </svg>
      {f >= red && <div style={{ position: "absolute", left: 0, right: 0, top: 1230, textAlign: "center", opacity: fadeIn(f, red) }}><Pill text="12 : 1 · hands sped up" c={brass} size={38} /></div>}
      <BurnedCaptionsLocal />
    </SceneFrame>
  );
};

const BurnedCaptionsLocal: React.FC = () => <BurnedCaptions y={1440} />;

// ----------------------------------------------------------------- a13b beats arithmetic
export const BeatMath: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const swing = useCue("swing", 2), per = useCue("per", 6), eight = useCue("eight", 8), hour = useCue("hour", 11), total = useCue("total", 13);
  const st = escapementState(t, 0.25, 200);
  const rows: [number, string][] = [[per, "1 full swing = 2 beats"], [eight, "4 swings / s × 2 = 8 beats / s"], [hour, "8 × 3,600 s ="]];
  return (
    <SceneFrame push={0.02}>
      <div style={{ position: "absolute", inset: 0, transform: "translate(-260px, 40px) scale(0.75)" }}><EscapementRig t={t} f0={0.25} /></div>
      {f >= swing && st.impulse && <div style={{ position: "absolute", left: 640, top: 140 }}><Pill text="beat" c={color.green} size={30} /></div>}
      <div style={{ position: "absolute", left: 1000, top: 250 }}>
        {rows.map(([at, txt]) => <div key={txt} style={{ fontFamily: font.mono, fontSize: 44, color: color.ink, marginBottom: 30, opacity: fadeIn(f, at) }}>{txt}</div>)}
        {f >= total && <div style={{ fontFamily: font.display, fontSize: 120, fontWeight: 700, color: brass, opacity: fadeIn(f, total) }}>28,800 / h</div>}
      </div>
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a17b drift factors
export const DriftFactors: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [useCue("temp", 2), useCue("pos", 6), useCue("mag", 9)];
  const test = useCue("test", 13);
  const tiles: [string, string, string][] = [["Temperature", "spring stiffness and wheel size change", color.ember], ["Position", "gravity pulls differently", color.signal], ["Magnetism", "steel hairspring coils can cling", ruby]];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center" }}><KineticTitle text="Why watches drift" start={3} size={76} /></div>
      {tiles.map(([t, s, c], i) => (
        <div key={t} style={{ position: "absolute", left: 180 + i * 540, top: 360, width: 480, height: 320, borderRadius: 24, background: color.panel, border: `2px solid ${c}`, padding: 34, boxSizing: "border-box", opacity: fadeIn(f, cues[i]), transform: `translateY(${(1 - fadeIn(f, cues[i])) * 30}px)` }}>
          <div style={{ fontFamily: font.display, fontSize: 50, fontWeight: 700, color: c }}>{t}</div>
          <div style={{ fontFamily: font.body, fontSize: 30, color: color.ink, marginTop: 18 }}>{s}</div>
        </div>
      ))}
      {f >= test && <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: fadeIn(f, test) }}><Pill text="chronometer tests: several positions · different temperatures · many days" c={color.green} size={30} /></div>}
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a13c history
export const LeverHistory: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const today = useCue("today", 5);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", inset: 0, transform: "translate(420px, 60px) scale(0.7)", opacity: 0.5 }}><EscapementRig t={t} f0={0.25} /></div>
      <div style={{ position: "absolute", left: 160, top: 260 }}>
        <Eyebrow text="Lever escapement" start={4} c={brass} />
        <div style={{ fontFamily: font.display, fontSize: 170, fontWeight: 700, color: color.ink, opacity: fadeIn(f, 6) }}>1750s</div>
        <div style={{ fontFamily: font.body, fontSize: 36, color: color.dim, opacity: fadeIn(f, 14) }}>Thomas Mudge, English watchmaker</div>
        {f >= today && <div style={{ marginTop: 40, opacity: fadeIn(f, today) }}><Pill text="still in the vast majority of mechanical watches" c={color.green} size={30} /></div>}
      </div>
    </SceneFrame>
  );
};

// ----------------------------------------------------------------- a15b isochronism
export const Isochronism: React.FC = () => {
  const f = useCurrentFrame();
  const t = useT();
  const weaker = useCue("weaker", 2), same = useCue("same", 6), name = useCue("name", 11);
  const amp = interpolate(f, [weaker, weaker + 90], [1, 0.55], clamp);
  const wave = (A: number, y0: number) => Array.from({ length: 240 }, (_, i) => { const x = i / 239; return `${160 + x * 1600},${y0 - A * 120 * Math.sin(2 * Math.PI * (x * 4 - t * 0.25))}`; }).join(" ");
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <polyline points={wave(1, 380)} fill="none" stroke={brass} strokeWidth={5} opacity={0.35 + 0.65 * (1 - fadeIn(f, same))} />
        <polyline points={wave(amp, f >= same ? 380 : 700)} fill="none" stroke={color.signal} strokeWidth={5} opacity={fadeIn(f, weaker)} />
        {f >= same && [0, 1, 2, 3, 4].map((i) => <line key={i} x1={160 + i * 400} x2={160 + i * 400} y1={220} y2={540} stroke={color.green} strokeWidth={2} strokeDasharray="6 8" opacity={fadeIn(f, same)} />)}
      </svg>
      <Callout x={160} y={130} text="big swing (fully wound) vs smaller swing (running down)" start={weaker} size={30} c={color.dim} maxWidth={1400} />
      {f >= same && <Callout x={160} y={640} text="same rhythm: the peaks still line up" start={same} size={36} c={color.green} />}
      {f >= name && <div style={{ position: "absolute", left: 160, top: 760 }}><KineticTitle text="Isochronism" start={name} size={90} align="left" /></div>}
    </SceneFrame>
  );
};
