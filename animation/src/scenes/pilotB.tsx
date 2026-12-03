// PILOT B scenes: "What really happens when you tap your card".
// Every exact mechanism is drawn deterministically; values shown are the fictional £4.50 example.
import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { color, font, roleColor } from "../lib/theme";
import { useCue, useScene } from "../lib/timeline";
import {
  BarChart, Callout, clamp, ease, Eyebrow, FieldWaves, Icon, IconName, KineticTitle, NodeBox, Packet, Pill,
  SceneFrame, useProgress, useSpring, Wire,
} from "../lib/ui";

const W = 1920;
const fadeIn = (f: number, at: number, d = 14) => interpolate(f, [at, at + d], [0, 1], clamp);
const mono: React.CSSProperties = { fontFamily: font.mono };

// ------------------------------------------------------------------ shared props
const Terminal: React.FC<{ x: number; y: number; screen: React.ReactNode; scale?: number; glow?: number }> = ({ x, y, screen, scale = 1, glow = 0 }) => (
  <div style={{ position: "absolute", left: x - 170 * scale, top: y - 280 * scale, width: 340 * scale, height: 560 * scale, borderRadius: 44 * scale,
    background: "linear-gradient(160deg,#1b2648,#0d1430)", border: `2px solid ${glow ? color.signal : color.panelEdge}`,
    boxShadow: `0 30px 80px rgba(0,0,0,.6), 0 0 ${60 * glow}px ${color.signal}66` }}>
    <div style={{ position: "absolute", left: 30 * scale, top: 40 * scale, width: 280 * scale, height: 190 * scale, borderRadius: 18 * scale, background: "#060a16",
      display: "flex", alignItems: "center", justifyContent: "center", flexDirection: "column", color: color.ink, fontFamily: font.display, textAlign: "center" }}>
      {screen}
    </div>
    <svg style={{ position: "absolute", left: 95 * scale, top: 280 * scale }} width={150 * scale} height={150 * scale} viewBox="0 0 64 64">
      {[10, 18, 26].map((r) => <path key={r} d={`M ${32 - r * 0.6} ${32 - r * 0.8} A ${r} ${r} 0 0 1 ${32 - r * 0.6} ${32 + r * 0.8}`} fill="none" stroke={color.dim} strokeWidth={2.4} transform="rotate(180 32 32)" />)}
    </svg>
  </div>
);

const Card: React.FC<{ x: number; y: number; w?: number; rot?: number; tilt?: number; xray?: number; power?: number; label?: string }> = ({ x, y, w = 420, rot = 0, tilt = 0, xray = 0, power = 0, label }) => {
  const h = w * 0.63;
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, perspective: 1400 }}>
      <div style={{ width: "100%", height: "100%", borderRadius: w * 0.05, transform: `rotateY(${tilt}deg) rotateZ(${rot}deg)`,
        background: `linear-gradient(135deg, rgba(255,179,71,${0.95 - 0.7 * xray}), rgba(200,110,40,${0.95 - 0.7 * xray}))`,
        border: `2px solid ${color.ember}`, boxShadow: "0 25px 60px rgba(0,0,0,.55)", position: "relative", overflow: "hidden" }}>
        {/* antenna coil (revealed in x-ray) */}
        <svg width={w} height={h} style={{ position: "absolute", opacity: xray }}>
          {[0, 1, 2, 3].map((i) => <rect key={i} x={w * 0.06 + i * 9} y={h * 0.09 + i * 9} width={w * 0.88 - i * 18} height={h * 0.82 - i * 18} rx={14} fill="none" stroke={color.signal} strokeWidth={2.5} />)}
          {power > 0 && Array.from({ length: 10 }, (_, i) => {
            const per = 2 * (w * 0.88 + h * 0.82);
            let d = ((f * 9 + i * per / 10) % per);
            const ww = w * 0.88, hh = h * 0.82, x0 = w * 0.06, y0 = h * 0.09;
            let px = x0, py = y0;
            if (d < ww) { px = x0 + d; } else if ((d -= ww) < hh) { px = x0 + ww; py = y0 + d; } else if ((d -= hh) < ww) { px = x0 + ww - d; py = y0 + hh; } else { d -= ww; py = y0 + hh - d; }
            return <circle key={i} cx={px} cy={py} r={6} fill={color.signal} opacity={power} />;
          })}
        </svg>
        <div style={{ position: "absolute", left: w * 0.12, top: h * 0.32, width: w * 0.16, height: h * 0.24, borderRadius: 8,
          background: `linear-gradient(135deg,#f6e3a1,#c9a44c)`, boxShadow: power ? `0 0 ${40 * power}px ${color.signal}` : "none" }} />
        <div style={{ position: "absolute", left: w * 0.12, bottom: h * 0.14, ...mono, fontSize: w * 0.055, color: "rgba(20,10,0,.75)", opacity: 1 - xray }}>•••• •••• •••• 1234</div>
      </div>
      {label && <div style={{ position: "absolute", top: h + 18, width: "100%", textAlign: "center", fontFamily: font.body, fontSize: 26, color: color.dim }}>{label}</div>}
    </div>
  );
};

const Phone: React.FC<{ x: number; y: number; h?: number; children?: React.ReactNode; dim?: boolean }> = ({ x, y, h = 620, children, dim }) => (
  <div style={{ position: "absolute", left: x - h * 0.25, top: y - h / 2, width: h * 0.5, height: h, borderRadius: h * 0.08, background: "#0b1126",
    border: `3px solid ${dim ? color.faint : "#3a4a7a"}`, boxShadow: "0 30px 80px rgba(0,0,0,.6)", opacity: dim ? 0.45 : 1, overflow: "hidden" }}>
    <div style={{ position: "absolute", left: "35%", top: 14, width: "30%", height: 10, borderRadius: 5, background: "#1c2748" }} />
    <div style={{ position: "absolute", inset: "40px 20px 30px 20px" }}>{children}</div>
  </div>
);

const Stamp: React.FC<{ text: string; at: number; c?: string; x: number; y: number; size?: number }> = ({ text, at, c = color.green, x, y, size = 64 }) => {
  const s = useSpring(at, 12, 0.7);
  const f = useCurrentFrame();
  if (f < at) return null;
  return <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) scale(${2 - s}) rotate(-6deg)`, opacity: s, fontFamily: font.display, fontWeight: 700, fontSize: size, color: c, border: `5px solid ${c}`, borderRadius: 16, padding: "6px 26px", letterSpacing: "0.06em" }}>{text}</div>;
};

// ------------------------------------------------------------------ s01
export const ColdOpen: React.FC = () => {
  const f = useCurrentFrame();
  const tap = useCue("tap", 0.4), beep = useCue("beep", 1.2), but = useCue("but", 5), yet = useCue("yet", 9);
  const approach = interpolate(f, [0, tap + 6], [0, 1], { ...clamp, easing: ease });
  const push = interpolate(f, [0, but], [1, 1.08], clamp);
  const dimAll = interpolate(f, [but, but + 20], [1, 0.35], clamp);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${push})`, opacity: dimAll }}>
        <FieldWaves x={1250} y={640} start={0} rings={5} radius={260} />
        <Terminal x={1250} y={560} glow={f > beep ? 1 : 0} screen={f < beep
          ? <><div style={{ fontSize: 30, color: color.dim }}>Flat white</div><div style={{ fontSize: 64, fontWeight: 700 }}>£4.50</div><div style={{ fontSize: 22, color: color.signal }}>Present card</div></>
          : <><Icon name="check" size={74} c={color.green} /><div style={{ fontSize: 40, fontWeight: 700, color: color.green }}>Approved</div></>} />
        <Card x={interpolate(approach, [0, 1], [300, 980])} y={interpolate(approach, [0, 1], [760, 610])} tilt={interpolate(approach, [0, 1], [-35, -8])} rot={interpolate(approach, [0, 1], [-14, -4])} />
      </div>
      {f >= but && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 330, textAlign: "center" }}>
          <div style={{ fontFamily: font.mono, fontSize: 30, letterSpacing: "0.2em", color: color.dim, opacity: fadeIn(f, but) }}>MONEY MOVED BETWEEN BANKS</div>
          <div style={{ fontFamily: font.display, fontWeight: 700, fontSize: 200, color: color.ember, opacity: fadeIn(f, but + 6) }}>£0.00</div>
        </div>
      )}
      {f >= yet && <div style={{ position: "absolute", left: 0, right: 0, top: 690 }}><KineticTitle text="Not yet." start={yet} size={90} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s02
export const TitleCard: React.FC<{ title: string }> = ({ title }) => {
  const t = useCue("title", 2);
  const f = useCurrentFrame();
  const line = useProgress(t + 10, 30);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 34 }}>
        <Eyebrow text="What Hides Inside" start={4} />
        <div style={{ maxWidth: 1500 }}><KineticTitle text={title} start={8} size={110} /></div>
        <div style={{ width: 900 * line, height: 3, background: `linear-gradient(90deg, transparent, ${color.signal}, transparent)` }} />
        <div style={{ fontFamily: font.body, fontSize: 30, color: color.dim, opacity: fadeIn(f, t + 30) }}>One tap, followed all the way through</div>
      </div>
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ cast & journey layout
const ROW_Y = 560;
const XS = [200, 590, 960, 1330, 1720];
const NODES: { title: string; sub: string; icon: IconName; role: string }[] = [
  { title: "You", sub: "debit card", icon: "card", role: "card" },
  { title: "Café", sub: "card terminal", icon: "terminal", role: "terminal" },
  { title: "Acquirer", sub: "café's payment co.", icon: "server", role: "acquirer" },
  { title: "Card network", sub: "e.g. Visa, Mastercard", icon: "globe", role: "network" },
  { title: "Issuer", sub: "your bank", icon: "bank", role: "issuer" },
];
const seg = (i: number, dy = 0) => `M ${XS[i] + 165} ${ROW_Y + dy} L ${XS[i + 1] - 165} ${ROW_Y + dy}`;

export const CastOfFive: React.FC = () => {
  const f = useCurrentFrame();
  const at = [useCue("card", 1), useCue("cafe", 2), useCue("cafe", 2) + 45, useCue("network", 5), useCue("issuer", 7)];
  const price = useCue("price", 9);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 0, right: 0, top: 200, textAlign: "center" }}><KineticTitle text="One tap, five parties" start={4} size={72} /></div>
      {[0, 1, 2, 3].map((i) => <Wire key={i} d={seg(i)} start={at[i + 1]} dur={18} />)}
      {NODES.map((n, i) => <NodeBox key={i} x={XS[i]} y={ROW_Y} w={320} h={170} title={n.title} sub={n.sub} icon={n.icon} accent={roleColor[n.role]} start={at[i]} active={f >= at[i] && f < at[i] + 40 ? 1 : 0} />)}
      {f >= price && (
        <div style={{ position: "absolute", left: 590 - 150, top: 780, width: 300, display: "flex", alignItems: "center", gap: 14, opacity: fadeIn(f, price) }}>
          <Icon name="cup" size={70} c={color.ember} />
          <div><div style={{ fontFamily: font.display, fontSize: 56, fontWeight: 700, color: color.ember }}>£4.50</div><div style={{ fontFamily: font.body, fontSize: 22, color: color.dim }}>flat white (fictional)</div></div>
        </div>
      )}
    </SceneFrame>
  );
};

export const ChapterCard: React.FC<{ n: number; title: string }> = ({ n, title }) => {
  const p = useProgress(0, 24);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", justifyContent: "center", paddingLeft: 260 }}>
        <div style={{ fontFamily: font.mono, fontSize: 180, color: color.signal, opacity: 0.18 + 0.2 * p, lineHeight: 1 }}>{String(n).padStart(2, "0")}</div>
        <div style={{ width: 600 * p, height: 3, background: color.signal, margin: "20px 0 30px" }} />
        <KineticTitle text={title} start={6} size={120} align="left" />
      </div>
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s05
export const NfcField: React.FC = () => {
  const f = useCurrentFrame();
  const coil = useCue("coil", 1.5), field = useCue("field", 4), power = useCue("power", 7), range = useCue("range", 12);
  const xray = interpolate(f, [coil, coil + 20], [0, 0.9], clamp);
  const cardX = interpolate(f, [power - 20, power + 10], [560, 860], { ...clamp, easing: ease });
  const pw = interpolate(f, [power + 12, power + 24], [0, 1], clamp);
  return (
    <SceneFrame>
      <Callout x={120} y={120} text="No battery" start={4} c={color.ember} size={44} />
      <Terminal x={1450} y={560} screen={<div style={{ fontSize: 34 }}>£4.50</div>} />
      {f >= field && (
        <svg width={W} height={1080} style={{ position: "absolute" }}>
          {Array.from({ length: 6 }, (_, i) => {
            const ph = ((f - field) / 40 + i / 6) % 1;
            const rx = 120 + ph * 520, ry = 70 + ph * 300;
            return <ellipse key={i} cx={1300} cy={620} rx={rx} ry={ry} fill="none" stroke={color.signal} strokeWidth={3} opacity={(1 - ph) * 0.7 * fadeIn(f, field)} />;
          })}
        </svg>
      )}
      <Card x={cardX} y={600} w={440} tilt={-6} xray={xray} power={pw} label={f >= coil ? "antenna coil + chip" : undefined} />
      {f >= field && <div style={{ position: "absolute", left: 1330, top: 190, opacity: fadeIn(f, field) }}><Pill text="13.56 MHz field" /></div>}
      {f >= power && <Callout x={560} y={170} text="The field induces a current: enough to power the chip" start={power + 10} size={34} maxWidth={620} />}
      {f >= range && (
        <div style={{ position: "absolute", left: 1085, top: 820, opacity: fadeIn(f, range) }}>
          <svg width={200} height={60}><path d="M 5 30 L 195 30 M 5 15 L 5 45 M 195 15 L 195 45" stroke={color.ember} strokeWidth={3} /></svg>
          <div style={{ ...mono, fontSize: 30, color: color.ember, textAlign: "center", width: 200 }}>≈ 4 cm</div>
          <div style={{ fontFamily: font.body, fontSize: 22, color: color.dim, width: 260, marginLeft: -30, textAlign: "center" }}>max. test distance</div>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s06
const Msg: React.FC<{ y: number; at: number; dir: "toCard" | "toTerminal"; text: string; c?: string }> = ({ y, at, dir, text, c = color.signal }) => {
  const p = useProgress(at, 18);
  const f = useCurrentFrame();
  if (f < at) return null;
  const x0 = dir === "toCard" ? 1440 : 480, x1 = dir === "toCard" ? 480 : 1440;
  const xe = x0 + (x1 - x0) * p;
  return (
    <>
      <svg width={W} height={1080} style={{ position: "absolute" }}>
        <path d={`M ${x0} ${y} L ${xe} ${y}`} stroke={c} strokeWidth={4} />
        {p > 0.95 && <path d={dir === "toCard" ? `M ${x1 + 18} ${y - 12} L ${x1} ${y} L ${x1 + 18} ${y + 12}` : `M ${x1 - 18} ${y - 12} L ${x1} ${y} L ${x1 - 18} ${y + 12}`} stroke={c} strokeWidth={4} fill="none" />}
      </svg>
      <div style={{ position: "absolute", left: 960, top: y - 54, transform: "translateX(-50%)", ...mono, fontSize: 28, color: color.ink, opacity: p, whiteSpace: "nowrap" }}>{text}</div>
    </>
  );
};

export const Handshake: React.FC = () => {
  const sel = useCue("select", 1), det = useCue("details", 4), rnd = useCue("random", 7), cr = useCue("crypt", 9);
  const f = useCurrentFrame();
  return (
    <SceneFrame>
      {[{ x: 480, t: "Card", i: "card" as IconName, c: color.ember }, { x: 1440, t: "Terminal", i: "terminal" as IconName, c: color.signal }].map((s) => (
        <React.Fragment key={s.t}>
          <div style={{ position: "absolute", left: s.x - 100, top: 120, width: 200, textAlign: "center" }}><Icon name={s.i} size={90} c={s.c} /><div style={{ fontFamily: font.display, fontSize: 36, fontWeight: 700, color: color.ink }}>{s.t}</div></div>
          <div style={{ position: "absolute", left: s.x - 1, top: 290, width: 2, height: 700, background: `linear-gradient(${s.c}, transparent)` }} />
        </React.Fragment>
      ))}
      <Msg y={370} at={sel} dir="toCard" text="Which payment apps do you support?" />
      <Msg y={460} at={sel + 30} dir="toTerminal" text="Debit application" c={color.ember} />
      <Msg y={570} at={det} dir="toCard" text="£4.50 · GBP · 02 Dec" />
      <Msg y={670} at={rnd} dir="toCard" text="random number 7F3A 9C21" />
      <Msg y={800} at={cr} dir="toTerminal" text="CRYPTOGRAM 9C1E 44B0 D27A 0F63" c={color.ember} />
      {f > cr + 20 && <div style={{ position: "absolute", left: 960, top: 850, transform: "translateX(-50%)", fontFamily: font.body, fontSize: 24, color: color.dim, opacity: fadeIn(f, cr + 20) }}>values are made up for illustration</div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s07
const hexFor = (n: number) => {
  let s = "";
  let x = (n * 2654435761) >>> 0;
  for (let i = 0; i < 16; i++) { x = (x * 1103515245 + 12345) >>> 0; s += "0123456789ABCDEF"[(x >>> 16) & 15]; if (i % 4 === 3 && i < 15) s += " "; }
  return s;
};
export const Cryptogram: React.FC = () => {
  const f = useCurrentFrame();
  const key = useCue("key", 1.5), inputs = useCue("inputs", 4.5), counter = useCue("counter", 8), seal = useCue("seal", 11), verify = useCue("verify", 14);
  const items = ["£4.50", "GBP", "02 Dec", "7F3A 9C21"];
  const second = f >= seal + 30;
  const ctr = second ? 419 : 418;
  return (
    <SceneFrame>
      {/* chip */}
      <div style={{ position: "absolute", left: 760, top: 340, width: 400, height: 400, borderRadius: 40, border: `3px solid ${color.ember}`, background: "rgba(40,28,10,.55)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 14 }}>
        <Icon name="chip" size={140} c={color.ember} />
        {f >= key && <div style={{ display: "flex", alignItems: "center", gap: 10, opacity: fadeIn(f, key) }}><Icon name="key" size={56} c={color.ember} /><span style={{ fontFamily: font.body, fontSize: 26, color: color.ink }}>secret key, stays inside</span></div>}
      </div>
      {items.map((t, i) => {
        const at = inputs + i * 8;
        const p = useProgress(at, 22);
        return f >= at ? <div key={t} style={{ position: "absolute", left: 140 + p * 430, top: 380 + i * 80, opacity: 1 - p * 0.65, ...mono, fontSize: 32, color: color.signal }}>{t}</div> : null;
      })}
      {f >= counter && (
        <div style={{ position: "absolute", left: 140, top: 720, opacity: fadeIn(f, counter) }}>
          <div style={{ fontFamily: font.body, fontSize: 24, color: color.dim }}>transaction counter</div>
          <div style={{ ...mono, fontSize: 64, color: color.ink }}>#0{ctr}</div>
        </div>
      )}
      {f >= counter + 20 && (
        <div style={{ position: "absolute", left: 1240, top: 470, opacity: fadeIn(f, counter + 20) }}>
          <div style={{ fontFamily: font.body, fontSize: 24, color: color.dim }}>cryptogram {second ? "(next payment)" : ""}</div>
          <div style={{ ...mono, fontSize: 46, color: color.ember, background: "rgba(6,10,22,.8)", border: `2px solid ${color.ember}`, borderRadius: 12, padding: "10px 18px" }}>{hexFor(ctr)}</div>
          {second && <div style={{ ...mono, fontSize: 30, color: color.faint, marginTop: 10, textDecoration: "line-through" }}>{hexFor(418)}</div>}
        </div>
      )}
      {f >= seal && <Callout x={960} y={180} text="Like a wax seal that's different every time" start={seal} size={44} align="center" maxWidth={1400} c={color.ink} />}
      {f >= verify && (
        <div style={{ position: "absolute", left: 1290, top: 720, display: "flex", gap: 16, alignItems: "center", opacity: fadeIn(f, verify) }}>
          <Icon name="bank" size={80} c={color.green} /><Icon name="key" size={56} c={color.green} /><Icon name="check" size={64} c={color.green} />
          <span style={{ fontFamily: font.body, fontSize: 26, color: color.ink }}>bank can check it</span>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s08
export const ReplayAttempt: React.FC = () => {
  const f = useCurrentFrame();
  const copy = useCue("copy", 4), check = useCue("check", 7), caveat = useCue("caveat", 11);
  const stripe = ["DATA 4929…  CVV 123", "DATA 4929…  CVV 123", "DATA 4929…  CVV 123"];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 130, top: 130 }}><Eyebrow text="Magnetic stripe: same every time" c={color.red} /></div>
      {stripe.map((s, i) => <div key={i} style={{ position: "absolute", left: 130, top: 200 + i * 64, ...mono, fontSize: 30, color: color.dim, opacity: fadeIn(f, 6 + i * 6) }}>{s}</div>)}
      <div style={{ position: "absolute", left: 1000, top: 130 }}><Eyebrow text="Contactless chip: new every time" c={color.green} start={10} /></div>
      {[418, 419, 420].map((n, i) => <div key={n} style={{ position: "absolute", left: 1000, top: 200 + i * 64, ...mono, fontSize: 30, color: color.ember, opacity: fadeIn(f, 14 + i * 6) }}>#0{n}  {hexFor(n)}</div>)}
      {f >= copy && (
        <>
          <NodeBox x={420} y={680} w={330} h={140} title="Recorder" sub="copies the tap" icon="doc" accent={color.red} start={copy} />
          <NodeBox x={1500} y={680} w={330} h={140} title="Your bank" sub="checks it" icon="bank" accent={color.green} start={copy} />
          <Wire d="M 590 680 L 1330 680" start={copy + 8} dur={18} c={color.faint} dashed />
          <Packet d="M 590 680 L 1330 680" start={copy + 16} dur={40} label="replayed #0418" c={color.red} />
        </>
      )}
      {f >= check && (
        <div style={{ position: "absolute", left: 1500, top: 790, transform: "translateX(-50%)", textAlign: "center", opacity: fadeIn(f, check) }}>
          <Icon name="cross" size={80} c={color.red} />
          <div style={{ fontFamily: font.body, fontSize: 26, color: color.ink }}>counter already used</div>
        </div>
      )}
      {f >= caveat && (
        <div style={{ position: "absolute", left: 130, top: 860, width: 1000, padding: "18px 24px", borderRadius: 14, border: `1.5px solid ${color.ember}88`, background: "rgba(6,10,22,.8)", opacity: fadeIn(f, caveat) }}>
          <div style={{ fontFamily: font.body, fontSize: 26, color: color.ink }}>Not perfect: researchers have published weaknesses in particular setups. Banks add other checks.</div>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s10 / s12
export const Journey: React.FC<{ phase: "request" | "response" }> = ({ phase }) => {
  const f = useCurrentFrame();
  const req = phase === "request";
  const c1 = useCue(req ? "acq" : "b1", 3), c2 = useCue(req ? "net" : "b2", 5), c3 = useCue(req ? "iss" : "b3", 7);
  const bundle = useCue("bundle", 1), beep = useCue("beep", 9);
  return (
    <SceneFrame>
      {[0, 1, 2, 3].map((i) => <Wire key={i} d={seg(i)} start={0} dur={1} />)}
      {NODES.map((n, i) => {
        const hot = req ? (i === 1 && f < c1) || (i === 2 && f >= c1 && f < c2 + 10) || (i === 3 && f >= c2 && f < c3 + 10) || (i === 4 && f >= c3) : (i === 4 && f < c1) || (i === 3 && f >= c1 && f < c2) || (i === 2 && f >= c2 && f < c3) || (i === 1 && f >= c3);
        return <NodeBox key={i} x={XS[i]} y={ROW_Y} w={320} h={170} title={n.title} sub={n.sub} icon={n.icon} accent={roleColor[n.role]} start={-30} active={hot ? 1 : 0} />;
      })}
      {req ? (
        <>
          <Packet d={seg(1)} start={c1} dur={26} label="auth request" />
          <Packet d={seg(2)} start={c2} dur={26} label="auth request" />
          <Packet d={seg(3)} start={c3} dur={26} label="auth request" />
          {f >= bundle && (
            <div style={{ position: "absolute", left: 420, top: 740, padding: "18px 26px", borderRadius: 16, background: color.panel, border: `1.5px solid ${color.signal}`, opacity: fadeIn(f, bundle), display: "flex", gap: 34 }}>
              {["card no. / token", "£4.50 GBP", "cryptogram", "merchant: café"].map((t, i) => <span key={t} style={{ ...mono, fontSize: 26, color: i === 2 ? color.ember : color.ink, opacity: fadeIn(f, bundle + i * 8) }}>{t}</span>)}
            </div>
          )}
          {f >= c3 && <Callout x={1330 - 160} y={330} text="first digits → which bank" start={c3} size={28} c={color.dim} />}
        </>
      ) : (
        <>
          <Packet d={seg(3)} start={c1} dur={26} label="approved" c={color.green} reverse />
          <Packet d={seg(2)} start={c2} dur={26} label="approved" c={color.green} reverse />
          <Packet d={seg(1)} start={c3} dur={26} label="approved" c={color.green} reverse />
          {f >= beep && <Stamp text="APPROVED" at={beep} x={590} y={360} size={52} />}
        </>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s11
export const IssuerChecks: React.FC = () => {
  const f = useCurrentFrame();
  const cs = [useCue("c1", 1.5), useCue("c2", 3.5), useCue("c3", 6), useCue("c4", 9)];
  const ok = useCue("ok", 12);
  const items = ["Cryptogram genuine?", "Account open, card not reported lost?", "Enough money or credit for £4.50?", "Looks like normal spending?"];
  return (
    <SceneFrame>
      <NodeBox x={330} y={540} w={380} h={200} title="Your bank" sub="issuer's decision system" icon="bank" accent={color.green} start={0} active={1} />
      {items.map((t, i) => (
        <div key={i} style={{ position: "absolute", left: 640, top: 280 + i * 130, display: "flex", alignItems: "center", gap: 26, opacity: fadeIn(f, cs[i]), transform: `translateX(${(1 - fadeIn(f, cs[i])) * 30}px)` }}>
          <div style={{ width: 64 }}>{f >= cs[i] + 18 ? <Icon name="check" size={64} c={color.green} /> : <Icon name="clock" size={64} c={color.dim} />}</div>
          <span style={{ fontFamily: font.body, fontSize: 40, color: color.ink }}>{t}</span>
        </div>
      ))}
      <Stamp text="APPROVED" at={ok} x={1500} y={860} />
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s12b
export const PinPrompt: React.FC = () => {
  const f = useCurrentFrame();
  const count = useCue("count", 3), rule = useCue("rule", 8), now = useCue("now", 13);
  const taps = Math.min(5, Math.floor(interpolate(f, [count, count + 75], [0, 5.99], clamp)));
  const spent = interpolate(f, [count, count + 75], [0, 300], clamp);
  return (
    <SceneFrame>
      <Terminal x={360} y={560} screen={taps >= 5 ? <><div style={{ fontSize: 30, color: color.ember }}>Please</div><div style={{ fontSize: 46, fontWeight: 700 }}>Enter PIN</div></> : <div style={{ fontSize: 40 }}>£4.50</div>} glow={taps >= 5 ? 1 : 0} />
      <div style={{ position: "absolute", left: 760, top: 300 }}>
        <div style={{ fontFamily: font.body, fontSize: 30, color: color.dim }}>contactless payments since you last proved it was you</div>
        <div style={{ display: "flex", gap: 22, marginTop: 22 }}>
          {Array.from({ length: 5 }, (_, i) => <div key={i} style={{ width: 90, height: 90, borderRadius: 45, border: `3px solid ${color.signal}`, background: i < taps ? color.signal : "transparent", boxShadow: i < taps ? `0 0 24px ${color.signal}` : "none" }} />)}
        </div>
        <div style={{ marginTop: 50, fontFamily: font.body, fontSize: 30, color: color.dim }}>running total</div>
        <div style={{ width: 900, height: 34, borderRadius: 17, border: `2px solid ${color.ember}`, marginTop: 14, overflow: "hidden" }}><div style={{ width: `${(spent / 300) * 100}%`, height: "100%", background: color.ember }} /></div>
        <div style={{ ...mono, fontSize: 34, color: color.ember, marginTop: 10 }}>£{spent.toFixed(0)} / £300</div>
      </div>
      {f >= rule && <div style={{ position: "absolute", left: 760, top: 740, width: 1000, opacity: fadeIn(f, rule), fontFamily: font.body, fontSize: 30, color: color.ink, borderLeft: `4px solid ${color.signal}`, paddingLeft: 18 }}>UK rule until March 2026: after at most 5 taps in a row, or £300 in total, the bank checks it's you again</div>}
      {f >= now && <div style={{ position: "absolute", left: 760, top: 860, width: 1000, opacity: fadeIn(f, now), fontFamily: font.body, fontSize: 30, color: color.ink, borderLeft: `4px solid ${color.ember}`, paddingLeft: 18 }}>Since 19 March 2026: banks with strong fraud controls may set their own thresholds</div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s14
export const BalanceHold: React.FC = () => {
  const f = useCurrentFrame();
  const hold = useCue("hold", 2), pending = useCue("pending", 5), promise = useCue("promise", 8), nomove = useCue("nomove", 12);
  const bal = interpolate(f, [hold + 20, hold + 50], [250, 245.5], clamp);
  return (
    <SceneFrame>
      <Phone x={520} y={540}>
        <div style={{ fontFamily: font.body, color: color.dim, fontSize: 24 }}>Available balance</div>
        <div style={{ fontFamily: font.display, fontWeight: 700, color: color.ink, fontSize: 64 }}>£{bal.toFixed(2)}</div>
        <div style={{ height: 2, background: color.panelEdge, margin: "24px 0" }} />
        {f >= pending && (
          <div style={{ opacity: fadeIn(f, pending), display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div><div style={{ fontFamily: font.body, fontSize: 26, color: color.ink }}>Café</div><div style={{ ...mono, fontSize: 20, color: color.ember }}>PENDING</div></div>
            <div style={{ fontFamily: font.display, fontSize: 32, color: color.ink }}>-£4.50</div>
          </div>
        )}
      </Phone>
      {f >= promise && <Callout x={900} y={260} text="A hold is a promise to pay, not a payment" start={promise} size={52} maxWidth={900} />}
      {f >= nomove && (
        <div style={{ position: "absolute", left: 900, top: 560, display: "flex", alignItems: "center", gap: 30, opacity: fadeIn(f, nomove) }}>
          <Icon name="bank" size={110} c={color.green} />
          <svg width={300} height={60}><path d="M 10 30 L 290 30" stroke={color.faint} strokeWidth={4} strokeDasharray="12 12" /></svg>
          <Icon name="store" size={110} c={color.signal} />
          <div style={{ fontFamily: font.display, fontSize: 56, color: color.ember, fontWeight: 700 }}>£0.00 moved</div>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s15
export const DayTimeline: React.FC = () => {
  const f = useCurrentFrame();
  const a = useCue("auth", 2), c = useCue("clear", 5), s = useCue("settle", 7), v = useCue("varies", 9);
  const line = useProgress(0, 30);
  const marks = [
    { x: 300, at: a, t: "Authorisation", sub: "seconds", c: color.signal },
    { x: 960, at: c, t: "Clearing", sub: "later, often in a daily batch", c: color.violet },
    { x: 1600, at: s, t: "Settlement", sub: "money moves: usually within days", c: color.green },
  ];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 200, top: 560, width: 1520 * line, height: 4, background: `linear-gradient(90deg, ${color.signal}, ${color.violet}, ${color.green})` }} />
      {marks.map((m) => f >= m.at && (
        <div key={m.t} style={{ position: "absolute", left: m.x, top: 0, opacity: fadeIn(f, m.at) }}>
          <div style={{ position: "absolute", left: -14, top: 548, width: 28, height: 28, borderRadius: 14, background: m.c, boxShadow: `0 0 30px ${m.c}` }} />
          <div style={{ position: "absolute", left: -250, width: 500, top: 410, textAlign: "center", fontFamily: font.display, fontWeight: 700, fontSize: 50, color: color.ink }}>{m.t}</div>
          <div style={{ position: "absolute", left: -250, width: 500, top: 620, textAlign: "center", fontFamily: font.body, fontSize: 30, color: color.dim }}>{m.sub}</div>
        </div>
      ))}
      {f >= v && <div style={{ position: "absolute", left: 0, right: 0, top: 800, textAlign: "center", opacity: fadeIn(f, v) }}><Pill text="timings vary by scheme, bank and contract" c={color.ember} size={30} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s16
export const ClearingBatch: React.FC = () => {
  const f = useCurrentFrame();
  const batch = useCue("batch", 2), route = useCue("route", 5), fin = useCue("final", 8), fees = useCue("fees", 11), net = useCue("net", 13);
  const rows = Array.from({ length: 9 }, (_, i) => i);
  const fileX = interpolate(f, [route, route + 40], [520, 960], { ...clamp, easing: ease });
  const banks = [300, 560, 820];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 70, top: 110 }}><Eyebrow text="Clearing · later, often in a daily batch" start={4} c={color.violet} /></div>
      {[0, 1, 2, 3].map((i) => <div key={i} style={{ position: "absolute", left: 70, top: 230 + i * 150, opacity: fadeIn(f, 4 + i * 5) }}><Icon name="store" size={84} c={i === 0 ? color.signal : color.faint} /></div>)}
      {f >= batch && (
        <div style={{ position: "absolute", left: fileX - 150, top: 250, width: 300, padding: 18, borderRadius: 14, background: color.panel, border: `2px solid ${color.violet}` }}>
          <div style={{ ...mono, fontSize: 20, color: color.violet, marginBottom: 8 }}>CLEARING FILE</div>
          {rows.map((r) => (
            <div key={r} style={{ display: "flex", justifyContent: "space-between", ...mono, fontSize: 20, color: r === 0 ? color.ember : color.dim, opacity: fadeIn(f, batch + r * 3) }}>
              <span>{r === 0 ? "café" : `merchant ${r + 1}`}</span><span>{f >= fin ? (r === 0 ? "£4.50" : `£${(3 + ((r * 37) % 60)).toFixed(2)}`) : "…"}</span>
              {f >= fees && <span style={{ color: color.violet }}>fee</span>}
            </div>
          ))}
        </div>
      )}
      {f >= route && <NodeBox x={960} y={830} w={330} h={130} title="Card network" icon="globe" accent={roleColor.network} start={route} />}
      {f >= route + 30 && banks.map((y, i) => <NodeBox key={i} x={1600} y={y + 40} w={300} h={120} title={`Issuer ${String.fromCharCode(65 + i)}`} icon="bank" accent={color.green} start={route + 30 + i * 6} />)}
      {f >= route + 30 && f < net && banks.map((y, i) => [0, 1, 2].map((k) => <Packet key={`${i}${k}`} d={`M 1120 ${420} L 1450 ${y + 40}`} start={route + 40 + k * 14 + i * 5} dur={30} c={color.violet} />))}
      {f >= net && (
        <>
          {banks.map((y, i) => <Wire key={i} d={`M 1120 420 L 1450 ${y + 40}`} start={net} dur={14} c={color.green} width={6} />)}
          <Callout x={1300} y={750} text="one net position per bank" start={net + 10} size={34} c={color.green} />
        </>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s17
export const Settlement: React.FC = () => {
  const f = useCurrentFrame();
  const iss = useCue("iss", 1), sch = useCue("scheme", 3), acq = useCue("acq", 5), cafe = useCue("cafe", 7), days = useCue("days", 10);
  const xs = [260, 740, 1200, 1660];
  const ns = [
    { t: "Your bank", s: "issuer", i: "bank" as IconName, c: color.green },
    { t: "Scheme settlement", s: "net positions", i: "globe" as IconName, c: roleColor.network },
    { t: "Acquirer", s: "café's payment co.", i: "server" as IconName, c: color.violet },
    { t: "Café", s: "gets paid", i: "store" as IconName, c: color.signal },
  ];
  const at = [iss, sch, acq, cafe];
  return (
    <SceneFrame>
      {[0, 1, 2].map((i) => <Wire key={i} d={`M ${xs[i] + 170} 500 L ${xs[i + 1] - 170} 500`} start={Math.min(at[i + 1] - 10, 10 + i * 5)} dur={16} />)}
      {ns.map((n, i) => <NodeBox key={i} x={xs[i]} y={500} w={330} h={160} title={n.t} sub={n.s} icon={n.i} accent={n.c} start={Math.min(at[i] - 8, 4 + i * 5)} active={f >= at[i] && f < (at[i + 1] ?? days) ? 1 : 0} />)}
      {[0, 1, 2].map((i) => <Packet key={i} d={`M ${xs[i] + 170} 500 L ${xs[i + 1] - 170} 500`} start={at[i + 1] - 4} dur={26} label="£" c={color.ember} />)}
      {f >= cafe && <Callout x={1500} y={620} text="minus the acquirer's fees" start={cafe + 10} size={28} c={color.dim} />}
      {f >= days && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: fadeIn(f, days) }}>
          <Pill text="next working day … or a few days, depending on contract" c={color.ember} size={30} />
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s18
export const FeeSplit: React.FC = () => {
  const f = useCurrentFrame();
  const ichg = useCue("ichg", 2), cap = useCue("cap", 5), penny = useCue("penny", 12), other = useCue("other", 15);
  const zoom = interpolate(f, [penny, penny + 30], [0, 1], { ...clamp, easing: ease });
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 160, top: 200, ...mono, fontSize: 28, color: color.dim }}>£4.50 by debit card (fictional)</div>
      <div style={{ position: "absolute", left: 160, top: 250, width: 1600, height: 120, borderRadius: 14, background: `linear-gradient(90deg, ${color.signal}cc, ${color.signal}88)`, display: "flex", alignItems: "center", paddingLeft: 30, fontFamily: font.display, fontSize: 42, color: color.ground, fontWeight: 700 }}>
        what the café keeps: most of it
      </div>
      {f >= ichg && <div style={{ position: "absolute", left: 1752, top: 250, width: 8, height: 120, background: color.ember, opacity: fadeIn(f, ichg) }} />}
      {f >= ichg && <Callout x={1300} y={400} text="interchange → your bank" start={ichg} size={30} c={color.ember} />}
      {f >= cap && (
        <div style={{ position: "absolute", left: 160, top: 500, display: "flex", gap: 40, opacity: fadeIn(f, cap) }}>
          {[["Consumer debit", "0.2%", "cap per payment"], ["Consumer credit", "0.3%", "cap per payment"]].map(([a, b, c]) => (
            <div key={a} style={{ padding: "22px 30px", borderRadius: 16, background: color.panel, border: `1.5px solid ${color.panelEdge}`, minWidth: 420 }}>
              <div style={{ fontFamily: font.body, fontSize: 28, color: color.dim }}>{a}</div>
              <div style={{ fontFamily: font.display, fontSize: 88, fontWeight: 700, color: color.ember }}>{b}</div>
              <div style={{ fontFamily: font.body, fontSize: 22, color: color.dim }}>{c} · UK domestic</div>
            </div>
          ))}
        </div>
      )}
      {f >= penny && (
        <div style={{ position: "absolute", left: 1150, top: 520, opacity: zoom, transform: `scale(${0.8 + 0.2 * zoom})` }}>
          <div style={{ fontFamily: font.body, fontSize: 30, color: color.dim }}>0.2% × £4.50</div>
          <div style={{ fontFamily: font.display, fontSize: 130, fontWeight: 700, color: color.ink }}>≈ 1p</div>
        </div>
      )}
      {f >= other && (
        <div style={{ position: "absolute", left: 160, top: 860, display: "flex", gap: 20, opacity: fadeIn(f, other) }}>
          <Pill text="+ scheme fees" c={roleColor.network} /><Pill text="+ acquirer's charges" c={color.violet} /><Pill text="sizes not to scale" c={color.faint} />
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s20
export const Tokenisation: React.FC = () => {
  const f = useCurrentFrame();
  const dan = useCue("dan", 2), token = useCue("token", 4), sec = useCue("secure", 8), crypt = useCue("crypt", 12), map = useCue("map", 14);
  return (
    <SceneFrame>
      <Phone x={300} y={560} h={600}>
        <div style={{ fontFamily: font.body, fontSize: 22, color: color.dim }}>Wallet card</div>
        <div style={{ marginTop: 16, height: 150, borderRadius: 14, background: `linear-gradient(135deg, ${color.ember}, #c86e28)` }} />
        {f >= token && <div style={{ ...mono, fontSize: 24, color: roleColor.tsp, marginTop: 18, opacity: fadeIn(f, token) }}>token •••• 7731</div>}
        {f >= sec && <div style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 18, opacity: fadeIn(f, sec) }}><Icon name="lock" size={40} c={color.green} /><span style={{ fontFamily: font.body, fontSize: 18, color: color.ink }}>kept in a security chip</span></div>}
      </Phone>
      {f >= dan && (
        <div style={{ position: "absolute", left: 560, top: 160, display: "flex", gap: 20, alignItems: "center", opacity: fadeIn(f, dan) }}>
          <div style={{ ...mono, fontSize: 34, color: color.dim, textDecoration: "line-through" }}>real card no. •••• 1234</div>
          <Icon name="cross" size={50} c={color.red} />
          <span style={{ fontFamily: font.body, fontSize: 30, color: color.ink }}>not sent</span>
        </div>
      )}
      {f >= token && <NodeBox x={1000} y={560} w={330} h={160} title="Token service" sub="token ↔ card no." icon="key" accent={roleColor.tsp} start={token} />}
      {f >= crypt && <Packet d="M 460 560 L 830 560" start={crypt} dur={30} label="token + one-time cryptogram" c={roleColor.tsp} />}
      {f >= map && (
        <>
          <Wire d="M 1170 560 L 1470 560" start={map} dur={16} c={color.green} />
          <NodeBox x={1640} y={560} w={330} h={160} title="Your bank" sub="sees real card no." icon="bank" accent={color.green} start={map + 10} />
          <Packet d="M 1170 560 L 1470 560" start={map + 14} dur={26} label="•••• 1234" c={color.green} />
        </>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s21
export const LostPhone: React.FC = () => {
  const f = useCurrentFrame();
  const lost = useCue("lost", 2), card = useCue("card", 5);
  return (
    <SceneFrame>
      <Phone x={600} y={540} h={560} dim={f >= lost}>
        <div style={{ ...mono, fontSize: 24, color: roleColor.tsp, marginTop: 160, textAlign: "center", textDecoration: f >= lost + 12 ? "line-through" : "none" }}>token •••• 7731</div>
      </Phone>
      {f >= lost + 12 && <div style={{ position: "absolute", left: 540, top: 820, opacity: fadeIn(f, lost + 12) }}><Pill text="token cancelled" c={color.red} /></div>}
      <Card x={1340} y={520} w={460} tilt={-4} label={f >= card ? "card number unchanged" : undefined} />
      {f >= card && <div style={{ position: "absolute", left: 1520, top: 330, opacity: fadeIn(f, card) }}><Icon name="check" size={90} c={color.green} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s22
export const LimitChart: React.FC = () => {
  const f = useCurrentFrame();
  const nocap = useCue("nocap", 3), hist = useCue("hist", 7), now = useCue("now", 12);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 120, top: 150, display: "flex", alignItems: "center", gap: 20 }}>
        <Icon name="phone" size={80} c={color.ember} />
        <div><div style={{ fontFamily: font.display, fontSize: 40, fontWeight: 700, color: color.ink }}>Phone wallets</div><div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>verify you every time: face, fingerprint or passcode</div></div>
      </div>
      {f >= nocap && <div style={{ position: "absolute", left: 120, top: 270, opacity: fadeIn(f, nocap) }}><Pill text="not bound by the fixed card limit (UK)" c={color.green} /></div>}
      {f >= hist && (
        <>
          <div style={{ position: "absolute", left: 1000, top: 150 }}><Eyebrow text="UK contactless card limit · selected steps" c={color.ember} start={hist} size={22} /></div>
          <BarChart x={960} y={210} w={860} h={620} start={hist + 4} unit="" max={110} data={[
            { label: "2007", value: 10, c: color.ember }, { label: "2012", value: 20, c: color.ember }, { label: "2015", value: 30, c: color.ember },
            { label: "2020", value: 45, c: color.ember }, { label: "2021", value: 100, c: color.ember },
          ]} />
          <div style={{ position: "absolute", left: 960, top: 880, ...mono, fontSize: 22, color: color.faint, opacity: fadeIn(f, hist + 20) }}>£ per card payment</div>
        </>
      )}
      {f >= now && (
        <div style={{ position: "absolute", left: 120, top: 560, width: 720, padding: "22px 28px", borderRadius: 16, background: color.panel, border: `1.5px solid ${color.signal}`, opacity: fadeIn(f, now) }}>
          <div style={{ ...mono, fontSize: 24, color: color.signal }}>SINCE 19 MARCH 2026</div>
          <div style={{ fontFamily: font.body, fontSize: 30, color: color.ink, marginTop: 8 }}>Banks with strong fraud controls may set their own limits. So far, the big banks have kept £100.</div>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s23
export const Caveats: React.FC = () => {
  const f = useCurrentFrame();
  const vs = [useCue("v1", 1.5), useCue("v2", 3), useCue("v3", 4.5), useCue("v4", 6)];
  const tiles: [string, IconName][] = [["Card scheme", "globe"], ["Wallet", "phone"], ["Country", "clock"], ["Payment type", "doc"]];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 0, right: 0, top: 170, textAlign: "center" }}><KineticTitle text="The typical path, not the only one" start={2} size={70} /></div>
      {tiles.map(([t, ic], i) => (
        <div key={t} style={{ position: "absolute", left: 210 + i * 390, top: 420, width: 330, height: 300, borderRadius: 22, background: color.panel, border: `1.5px solid ${color.panelEdge}`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 20, opacity: fadeIn(f, vs[i]), transform: `translateY(${(1 - fadeIn(f, vs[i])) * 30}px)` }}>
          <Icon name={ic} size={96} c={color.signal} />
          <div style={{ fontFamily: font.display, fontSize: 38, fontWeight: 700, color: color.ink }}>{t}</div>
          <div style={{ fontFamily: font.body, fontSize: 24, color: color.dim }}>varies</div>
        </div>
      ))}
    </SceneFrame>
  );
};

// ------------------------------------------------------------------ s24
export const Recap: React.FC = () => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const sc = useScene();
  const a = useCue("a", 3), b = useCue("b", 6), c = useCue("c", 7.5), end = useCue("end", 9);
  const stages: [string, string, string, number][] = [["Authorise", "seconds", color.signal, a], ["Clear", "later", color.violet, b], ["Settle", "hours to days", color.green, c]];
  const outro = interpolate(f, [(sc.frames || durationInFrames) - 60, (sc.frames || durationInFrames) - 20], [0, 1], clamp);
  return (
    <SceneFrame noExit>
      <div style={{ position: "absolute", left: 0, right: 0, top: 300, display: "flex", justifyContent: "center", gap: 80, opacity: 1 - outro }}>
        {stages.map(([t, s, c, at], i) => (
          <div key={t} style={{ textAlign: "center", opacity: fadeIn(f, at) }}>
            <div style={{ fontFamily: font.mono, fontSize: 26, color: c }}>{`0${i + 1}`}</div>
            <div style={{ fontFamily: font.display, fontSize: 92, fontWeight: 700, color: color.ink }}>{t}</div>
            <div style={{ fontFamily: font.body, fontSize: 32, color: color.dim }}>{s}</div>
          </div>
        ))}
      </div>
      {f >= end && <div style={{ position: "absolute", left: 0, right: 0, top: 640, opacity: 1 - outro }}><KineticTitle text="The tap takes a moment. The money takes its time." start={end} size={58} weight={500} /></div>}
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: outro, gap: 16 }}>
        <svg width={120} height={120} viewBox="0 0 120 120"><circle cx="60" cy="60" r="44" fill="none" stroke={color.signal} strokeWidth="3" /><circle cx="60" cy="60" r="10" fill={color.signal} /><circle cx="60" cy="60" r="26" fill="none" stroke={color.signal} strokeWidth="2" strokeDasharray="4 7" /></svg>
        <div style={{ fontFamily: font.display, fontSize: 64, fontWeight: 700, color: color.ink, letterSpacing: "-0.02em" }}>What Hides Inside</div>
        <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>Sources in the description</div>
      </div>
    </SceneFrame>
  );
};
