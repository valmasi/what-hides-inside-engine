// PILOT C scenes: "The invisible plastic in your drinking water". Particle shapes, colours and counts are
// illustrative unless a study is named on screen. Numbers on screen always carry their study and method.
import React from "react";
import { interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { color, font } from "../lib/theme";
import { useCue, useScene } from "../lib/timeline";
import { BurnedCaptions, Callout, clamp, ease, Eyebrow, Icon, KineticTitle, Pill, SceneFrame } from "../lib/ui";

const fadeIn = (f: number, at: number, d = 14) => interpolate(f, [at, at + d], [0, 1], clamp);
const mono: React.CSSProperties = { fontFamily: font.mono };
const PAL = ["#5be7f5", "#ffb347", "#a594ff", "#6ee7a8", "#ff8fd0", "#eef2ff"];

/** Deterministic microplastic-like particles inside a box. kinds: fragment, fibre, bead. */
export const Particles: React.FC<{ n: number; x: number; y: number; w: number; h: number; seed: string; scale?: number; appear?: number; drift?: number; tint?: string; opacity?: number }> = ({ n, x, y, w, h, seed, scale = 1, appear = 0, drift = 0.3, tint, opacity = 1 }) => {
  const f = useCurrentFrame();
  return (
    <svg style={{ position: "absolute", left: x, top: y, overflow: "visible" }} width={w} height={h}>
      {Array.from({ length: n }, (_, i) => {
        const px = random(`${seed}x${i}`) * w;
        const py = (random(`${seed}y${i}`) * h + f * drift * (0.4 + random(`${seed}v${i}`))) % h;
        const s = (3 + random(`${seed}s${i}`) * 9) * scale;
        const kind = random(`${seed}k${i}`);
        const c = tint ?? PAL[Math.floor(random(`${seed}c${i}`) * PAL.length)];
        const rot = random(`${seed}r${i}`) * 360 + f * 0.5;
        const o = opacity * fadeIn(f, appear + (i % 20));
        if (kind < 0.25) return <path key={i} d={`M ${-s * 2} 0 Q 0 ${s} ${s * 2} 0`} stroke={c} strokeWidth={Math.max(1.5, s * 0.25)} fill="none" transform={`translate(${px} ${py}) rotate(${rot})`} opacity={o} />;
        if (kind < 0.45) return <circle key={i} cx={px} cy={py} r={s * 0.6} fill={c} opacity={o} />;
        return <polygon key={i} points={`${-s},${-s * 0.4} ${s * 0.3},${-s} ${s},${s * 0.2} ${-s * 0.2},${s}`} fill={c} opacity={o} transform={`translate(${px} ${py}) rotate(${rot})`} />;
      })}
    </svg>
  );
};

const Glass: React.FC<{ x: number; y: number; w?: number; h?: number }> = ({ x, y, w = 360, h = 520 }) => (
  <svg style={{ position: "absolute", left: x, top: y, overflow: "visible" }} width={w} height={h}>
    <path d={`M 0 0 L ${w * 0.1} ${h} L ${w * 0.9} ${h} L ${w} 0`} fill="rgba(91,231,245,0.08)" stroke={color.signal} strokeWidth={4} />
    <path d={`M ${w * 0.02} ${h * 0.12} L ${w * 0.98} ${h * 0.12}`} stroke={color.signal} strokeWidth={2} opacity={0.6} />
  </svg>
);

// ------------------------------------------------------------- c01
export const ColdGlass: React.FC = () => {
  const f = useCurrentFrame();
  const n1 = useCue("n1", 3), n2 = useCue("n2", 9), gap = useCue("gap", 15), both = useCue("both", 18);
  return (
    <SceneFrame push={0.05}>
      <Glass x={180} y={300} />
      <Particles n={40} x={210} y={370} w={300} h={430} seed="cold" appear={0} drift={0.2} opacity={0.8} />
      {f >= n1 && (
        <div style={{ position: "absolute", left: 700, top: 230, opacity: fadeIn(f, n1) }}>
          <div style={{ ...mono, fontSize: 24, color: color.dim }}>UK treatment works, treated water · particles ≥ 25 µm</div>
          <div style={{ fontFamily: font.display, fontSize: 90, fontWeight: 700, color: color.signal }}>~0.0001 <span style={{ fontSize: 44 }}>per litre</span></div>
        </div>
      )}
      {f >= n2 && (
        <div style={{ position: "absolute", left: 700, top: 470, opacity: fadeIn(f, n2) }}>
          <div style={{ ...mono, fontSize: 24, color: color.dim }}>bottled water, 3 US brands · laser imaging, 2024 (challenged)</div>
          <div style={{ fontFamily: font.display, fontSize: 90, fontWeight: 700, color: color.ember }}>~240,000 <span style={{ fontSize: 44 }}>per litre</span></div>
        </div>
      )}
      {f >= gap && <div style={{ position: "absolute", left: 700, top: 720, opacity: fadeIn(f, gap) }}><Pill text="a gap of more than a billion times" c={color.red} size={34} /></div>}
      {f >= both && <div style={{ position: "absolute", left: 700, top: 820, opacity: fadeIn(f, both) }}><Pill text="different water · different sizes · different methods" c={color.green} size={28} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------- size scale (log)
const SCALE_X0 = 160, SCALE_X1 = 1760;
const logX = (metres: number) => SCALE_X0 + ((Math.log10(5e-3) - Math.log10(metres)) / (Math.log10(5e-3) - Math.log10(1e-9))) * (SCALE_X1 - SCALE_X0);
export const SizeScale: React.FC = () => {
  const f = useCurrentFrame();
  const micro = useCue("micro", 2), small = useCue("small", 7), nano = useCue("nano", 11);
  const ticks: [number, string][] = [[5e-3, "5 mm"], [1e-3, "1 mm"], [1e-4, "100 µm"], [1e-5, "10 µm"], [1e-6, "1 µm"], [1e-7, "100 nm"], [1e-8, "10 nm"], [1e-9, "1 nm"]];
  const zones: [number, number, string, string, number][] = [[5e-3, 1e-6, "microplastics", color.signal, micro], [1e-6, 1e-7, "sub-micron", color.violet, nano], [1e-7, 1e-9, "nanoplastics", "#ff8fd0", nano + 10]];
  const draw = interpolate(f, [0, 30], [0, 1], { ...clamp, easing: ease });
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 160, top: 170 }}><Eyebrow text="size, each step 10× smaller" start={2} /></div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={SCALE_X0} x2={SCALE_X0 + (SCALE_X1 - SCALE_X0) * draw} y1={560} y2={560} stroke={color.faint} strokeWidth={4} />
        {ticks.map(([m, l]) => <g key={l} opacity={fadeIn(f, 10)}><line x1={logX(m)} x2={logX(m)} y1={540} y2={580} stroke={color.dim} strokeWidth={3} /><text x={logX(m)} y={630} fill={color.dim} fontFamily={font.mono} fontSize={26} textAnchor="middle">{l}</text></g>)}
        {zones.map(([a, b, l, c, at]) => f >= at && <g key={l} opacity={fadeIn(f, at)}><rect x={logX(a)} y={470} width={logX(b) - logX(a)} height={60} rx={10} fill={`${c}33`} stroke={c} strokeWidth={2} /><text x={(logX(a) + logX(b)) / 2} y={450} fill={c} fontFamily={font.display} fontSize={34} fontWeight={700} textAnchor="middle">{l}</text></g>)}
        {f >= small && <rect x={logX(1e-4)} y={700} width={logX(1e-6) - logX(1e-4)} height={14} rx={7} fill={color.ember} opacity={fadeIn(f, small)} />}
      </svg>
      {f >= small && <Callout x={logX(1e-4)} y={730} text="most particles: micrometres across" start={small} size={30} c={color.ember} />}
      {f >= nano && <Callout x={logX(1e-7) - 200} y={830} text="too small for most standard identification methods" start={nano + 10} size={28} c={color.dim} />}
      <div style={{ position: "absolute", left: 160, bottom: 60, ...mono, fontSize: 20, color: color.faint }}>bands follow California's 2020 size nomenclature</div>
    </SceneFrame>
  );
};

export const Definitions: React.FC = () => {
  const f = useCurrentFrame();
  const ca = useCue("ca", 3), eu = useCue("eu", 7), why = useCue("why", 11);
  const rows: [string, number, number, string, number][] = [["California drinking-water definition", 5e-3, 1e-9, color.signal, ca], ["EU official measuring method", 5e-3, 2e-5, color.ember, eu]];
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center" }}><KineticTitle text="No single official ruler" start={2} size={72} /></div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        {[[5e-3, "5 mm"], [2e-5, "20 µm"], [1e-6, "1 µm"], [1e-9, "1 nm"]].map(([m, l]) => <text key={l as string} x={logX(m as number)} y={830} fill={color.dim} fontFamily={font.mono} fontSize={26} textAnchor="middle">{l as string}</text>)}
        {rows.map(([l, a, b, c, at], i) => f >= at && (
          <g key={l} opacity={fadeIn(f, at)}>
            <rect x={logX(a)} y={420 + i * 170} width={(logX(b) - logX(a)) * fadeIn(f, at, 30)} height={70} rx={12} fill={`${c}33`} stroke={c} strokeWidth={3} />
            <text x={logX(a)} y={405 + i * 170} fill={c} fontFamily={font.body} fontSize={30}>{l}</text>
          </g>
        ))}
      </svg>
      {f >= why && <div style={{ position: "absolute", left: 0, right: 0, top: 900, textAlign: "center", opacity: fadeIn(f, why) }}><Pill text="choices about what to count" c={color.green} size={30} /></div>}
    </SceneFrame>
  );
};

export const Sources: React.FC = () => {
  const f = useCurrentFrame();
  const cues = [useCue("runoff", 2), useCue("waste", 5), useCue("litter", 7), useCue("air", 10)];
  const river = useCue("river", 12);
  const items: [string, string, string][] = [["Run-off", "rain washes plastic off land", "doc"], ["Wastewater", "and sewer overflows", "server"], ["Breakdown", "litter fragments over time", "cross"], ["Air", "particles settle out", "globe"]];
  return (
    <SceneFrame>
      {items.map(([t, s, ic], i) => (
        <div key={t} style={{ position: "absolute", left: 150 + i * 420, top: 300, width: 380, opacity: fadeIn(f, cues[i]), transform: `translateY(${(1 - fadeIn(f, cues[i])) * 30}px)` }}>
          <Icon name={ic as any} size={90} c={PAL[i]} />
          <div style={{ fontFamily: font.display, fontSize: 44, fontWeight: 700, color: color.ink, marginTop: 10 }}>{t}</div>
          <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>{s}</div>
        </div>
      ))}
      {f >= river && (
        <svg width={1920} height={1080} style={{ position: "absolute" }} opacity={fadeIn(f, river)}>
          <path d="M 0 820 C 400 760, 700 900, 1100 820 S 1700 760, 1920 830" fill="none" stroke={color.signal} strokeWidth={40} opacity={0.35} />
        </svg>
      )}
      {f >= river && <Particles n={30} x={0} y={780} w={1920} h={90} seed="river" appear={river} drift={0} opacity={0.9} scale={0.8} />}
      {f >= river && <Callout x={150} y={900} text="rivers, lakes, groundwater → drinking-water sources" start={river} size={30} c={color.signal} maxWidth={1200} />}
    </SceneFrame>
  );
};

// ------------------------------------------------------------- catching
export const Sampling: React.FC = () => {
  const f = useCurrentFrame();
  const litres = useCue("litres", 2), filt = useCue("filter", 6), why = useCue("why", 9);
  const L = interpolate(f, [litres, litres + 70], [0, 1000], { ...clamp, easing: ease });
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 160, top: 220 }}>
        <div style={{ ...mono, fontSize: 26, color: color.dim }}>EU method · minimum sample</div>
        <div style={{ fontFamily: font.display, fontSize: 150, fontWeight: 700, color: color.signal }}>{Math.round(L).toLocaleString("en-GB")} L</div>
      </div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={1100} y={250} width={500} height={560} rx={20} fill="rgba(91,231,245,0.08)" stroke={color.signal} strokeWidth={3} />
        {f >= filt && <g opacity={fadeIn(f, filt)}>{[0, 1, 2].map((i) => <line key={i} x1={1110} x2={1590} y1={420 + i * 130} y2={420 + i * 130} stroke={color.dim} strokeWidth={6} strokeDasharray="4 6" />)}</g>}
      </svg>
      <Particles n={16} x={1120} y={270} w={460} h={520} seed="samp" appear={filt} drift={0.6} />
      {f >= why && <Callout x={160} y={520} text="clean drinking water: there may be very few to find" start={why} size={34} maxWidth={820} />}
    </SceneFrame>
  );
};

export const Contamination: React.FC = () => {
  const f = useCurrentFrame();
  const air = useCue("air", 2), clothes = useCue("clothes", 4), kit = useCue("kit", 6), risk = useCue("risk", 8), controls = useCue("controls", 12), blank = useCue("blank", 16);
  return (
    <SceneFrame>
      <Particles n={60} x={0} y={0} w={1920} h={1080} seed="lab" appear={air} drift={0.25} tint={color.ember} opacity={f >= controls ? 0.25 : 0.7} scale={0.9} />
      {[[air, "air"], [clothes, "clothes"], [kit, "plastic kit"]].map(([at, t], i) => f >= (at as number) && <div key={t as string} style={{ position: "absolute", left: 160 + i * 300, top: 200, opacity: fadeIn(f, at as number) }}><Pill text={t as string} c={color.ember} size={30} /></div>)}
      {f >= risk && <div style={{ position: "absolute", left: 160, top: 320, width: 1100 }}><KineticTitle text="Counting plastic you brought in yourself" start={risk} size={60} align="left" /></div>}
      {f >= controls && <div style={{ position: "absolute", left: 160, top: 560, display: "flex", gap: 20, opacity: fadeIn(f, controls) }}>{["glass & metal kit", "cotton lab coats", "filtered air"].map((t) => <Pill key={t} text={t} c={color.green} size={28} />)}</div>}
      {f >= blank && (
        <div style={{ position: "absolute", left: 160, top: 700, display: "flex", gap: 60, alignItems: "center", opacity: fadeIn(f, blank) }}>
          <div style={{ textAlign: "center" }}><div style={{ width: 160, height: 160, borderRadius: 80, border: `3px solid ${color.signal}` }} /><div style={{ fontFamily: font.body, fontSize: 26, color: color.ink, marginTop: 10 }}>sample</div></div>
          <div style={{ textAlign: "center" }}><div style={{ width: 160, height: 160, borderRadius: 80, border: `3px dashed ${color.dim}` }} /><div style={{ fontFamily: font.body, fontSize: 26, color: color.ink, marginTop: 10 }}>blank: clean water, same steps</div></div>
        </div>
      )}
    </SceneFrame>
  );
};

// ------------------------------------------------------------- identifying
export const Microscope: React.FC = () => {
  const f = useCurrentFrame();
  const look = useCue("look", 3), need = useCue("need", 8), spectra = useCue("spectra", 11);
  const labels: [number, number, string][] = [[700, 420, "plastic?"], [1000, 560, "sand?"], [1250, 400, "cotton?"]];
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}><circle cx={960} cy={520} r={380} fill="rgba(238,242,255,0.04)" stroke={color.dim} strokeWidth={6} /></svg>
      <Particles n={26} x={640} y={200} w={640} h={640} seed="scope" drift={0} tint="#c9cfe0" scale={1.6} opacity={0.85} />
      {f >= look && labels.map(([x, y, t], i) => <div key={t} style={{ position: "absolute", left: x, top: y, opacity: fadeIn(f, look + i * 10) }}><Pill text={t} c={color.ember} size={26} /></div>)}
      {f >= need && <Callout x={160} y={900} text="ask each particle what it's made of" start={need} size={36} />}
      {f >= spectra && <div style={{ position: "absolute", left: 1400, top: 880, opacity: fadeIn(f, spectra) }}><Pill text="→ spectroscopy" c={color.signal} size={34} /></div>}
    </SceneFrame>
  );
};

const spectrum = (seed: string, peaks: number[]) => Array.from({ length: 300 }, (_, i) => {
  const x = i / 299;
  let y = 0.06 * random(`${seed}${i}`);
  for (const p of peaks) y += Math.exp(-Math.pow((x - p) / 0.012, 2)) * (0.5 + 0.5 * random(`${seed}p${p}`));
  return [x, Math.min(1, y)];
});
export const Spectra: React.FC = () => {
  const f = useCurrentFrame();
  const ftir = useCue("ftir", 5), raman = useCue("raman", 10), limit = useCue("limit", 16), dk = useCue("dk", 19);
  const sample = spectrum("s", [0.18, 0.32, 0.55, 0.62, 0.81]);
  const lib = spectrum("l", [0.18, 0.32, 0.55, 0.62, 0.81]);
  const draw = interpolate(f, [0, 60], [0, 1], clamp);
  const toPts = (arr: number[][], x0: number, y0: number, w: number, h: number) => arr.slice(0, Math.floor(arr.length * draw)).map(([x, y]) => `${x0 + x * w},${y0 + h - y * h}`).join(" ");
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <polyline points={toPts(sample, 160, 200, 900, 260)} fill="none" stroke={color.signal} strokeWidth={4} />
        {f >= ftir && <polyline points={toPts(lib, 160, 520, 900, 260)} fill="none" stroke={color.green} strokeWidth={4} opacity={fadeIn(f, ftir)} />}
      </svg>
      <div style={{ position: "absolute", left: 160, top: 160, ...mono, fontSize: 24, color: color.signal }}>particle's infrared fingerprint (illustrative)</div>
      {f >= ftir && <div style={{ position: "absolute", left: 160, top: 480, ...mono, fontSize: 24, color: color.green, opacity: fadeIn(f, ftir) }}>library match: polymer identified</div>}
      <div style={{ position: "absolute", left: 1180, top: 220, width: 640 }}>
        {f >= raman && <div style={{ opacity: fadeIn(f, raman), marginBottom: 30 }}><div style={{ fontFamily: font.display, fontSize: 40, fontWeight: 700, color: color.ink }}>Raman</div><div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>laser light, slightly shifted in colour · sees smaller particles</div></div>}
        {f >= limit && <div style={{ opacity: fadeIn(f, limit), marginBottom: 30 }}><Pill text="every instrument has a size limit" c={color.ember} size={28} /></div>}
        {f >= dk && <div style={{ opacity: fadeIn(f, dk) }}><div style={{ ...mono, fontSize: 22, color: color.dim }}>Danish drinking-water study (2023)</div><div style={{ fontFamily: font.body, fontSize: 28, color: color.ink }}>infrared limit ≈ 6.6 µm → most 1–50 µm particles would have been missed using it alone</div></div>}
      </div>
    </SceneFrame>
  );
};

export const MassMethod: React.FC = () => {
  const f = useCurrentFrame();
  const heat = useCue("heat", 2), detect = useCue("detect", 4), mass = useCue("mass", 6), thr = useCue("threshold", 9);
  const glow = interpolate(f, [heat, heat + 40], [0, 1], clamp);
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={300} y={380} width={360} height={320} rx={24} fill={`rgba(255,${180 - 120 * glow},71,${0.1 + 0.3 * glow})`} stroke={color.ember} strokeWidth={4} />
        {f >= detect && <path d="M 660 540 L 1000 540" stroke={color.dim} strokeWidth={4} strokeDasharray="10 10" opacity={fadeIn(f, detect)} />}
        {f >= detect && <rect x={1000} y={440} width={300} height={200} rx={20} fill="none" stroke={color.signal} strokeWidth={4} opacity={fadeIn(f, detect)} />}
      </svg>
      {f >= heat && <Callout x={300} y={730} text="heat breaks the plastic down" start={heat} size={30} c={color.ember} />}
      {f >= detect && <Callout x={1000} y={660} text="analyse the fragments" start={detect} size={30} c={color.signal} />}
      {f >= mass && <div style={{ position: "absolute", left: 1400, top: 470, opacity: fadeIn(f, mass) }}><div style={{ fontFamily: font.display, fontSize: 70, fontWeight: 700, color: color.ink }}>mass, µg</div><div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>not a particle count</div></div>}
      {f >= thr && <div style={{ position: "absolute", left: 300, top: 860, opacity: fadeIn(f, thr) }}><Pill text="only above the detection limit" c={color.red} size={30} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------- why numbers differ
export const CountVsMass: React.FC = () => {
  const f = useCurrentFrame();
  const count = useCue("count", 2), thousand = useCue("thousand", 4), smallest = useCue("smallest", 8), cutoff = useCue("cutoff", 11);
  const bars = [40, 90, 180, 360, 720];
  const cut = interpolate(f, [cutoff, cutoff + 60], [1, 4], clamp);
  return (
    <SceneFrame>
      {f >= thousand && (
        <div style={{ position: "absolute", left: 160, top: 220, display: "flex", alignItems: "center", gap: 50, opacity: fadeIn(f, thousand) }}>
          <svg width={260} height={260}><circle cx={130} cy={130} r={110} fill={`${color.ember}55`} stroke={color.ember} strokeWidth={4} /></svg>
          <div style={{ fontFamily: font.display, fontSize: 80, color: color.ink }}>≥</div>
          <div style={{ position: "relative", width: 300, height: 260 }}><Particles n={160} x={0} y={0} w={300} h={260} seed="tiny" drift={0} scale={0.25} tint={color.signal} /></div>
          <div style={{ fontFamily: font.body, fontSize: 28, color: color.dim, width: 340 }}>one larger particle can outweigh a thousand tiny ones (illustrative)</div>
        </div>
      )}
      {f >= smallest && (
        <svg width={1920} height={1080} style={{ position: "absolute" }}>
          {bars.map((b, i) => {
            const counted = i < Math.round(cut) + 1;
            return <g key={i} opacity={fadeIn(f, smallest + i * 5)}><rect x={300 + i * 260} y={950 - b * 0.55} width={180} height={b * 0.55} rx={8} fill={counted ? color.signal : `${color.faint}55`} /><text x={390 + i * 260} y={990} fill={color.dim} fontFamily={font.mono} fontSize={24} textAnchor="middle">{["100 µm", "50 µm", "20 µm", "5 µm", "1 µm"][i]}</text></g>;
          })}
        </svg>
      )}
      {f >= cutoff && <div style={{ position: "absolute", left: 1500, top: 560, opacity: fadeIn(f, cutoff) }}><Pill text="lower the size limit → count shoots up" c={color.ember} size={26} /></div>}
    </SceneFrame>
  );
};

export const CutoffExperiment: React.FC = () => {
  const f = useCurrentFrame();
  const filt = useCue("filter", 2), big = useCue("big", 4), small = useCue("small", 8), same = useCue("same", 12);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 0, right: 0, top: 120, textAlign: "center" }}><Pill text="thought experiment · made-up numbers" c={color.ember} size={26} /></div>
      <svg width={1920} height={1080} style={{ position: "absolute" }}><circle cx={960} cy={560} r={300} fill="rgba(238,242,255,0.03)" stroke={color.dim} strokeWidth={4} opacity={fadeIn(f, Math.min(filt, 6))} /></svg>
      <Particles n={300} x={700} y={300} w={520} h={520} seed="cut" drift={0} scale={0.3} tint={color.signal} appear={Math.min(filt, 6)} opacity={0.6} />
      <Particles n={3} x={760} y={360} w={400} h={400} seed="cutbig" drift={0} scale={3} tint={color.ember} appear={big} />
      {f >= big && <div style={{ position: "absolute", left: 160, top: 440, opacity: fadeIn(f, big) }}><div style={{ ...mono, fontSize: 24, color: color.dim }}>instrument A · &gt; 20 µm</div><div style={{ fontFamily: font.display, fontSize: 120, fontWeight: 700, color: color.ember }}>3</div></div>}
      {f >= small && <div style={{ position: "absolute", left: 1350, top: 440, opacity: fadeIn(f, small) }}><div style={{ ...mono, fontSize: 24, color: color.dim }}>instrument B · &gt; 1 µm</div><div style={{ fontFamily: font.display, fontSize: 120, fontWeight: 700, color: color.signal }}>300</div></div>}
      {f >= same && <div style={{ position: "absolute", left: 0, right: 0, top: 900, textAlign: "center", opacity: fadeIn(f, same) }}><Pill text="same filter · different questions" c={color.green} size={30} /></div>}
    </SceneFrame>
  );
};

export const TwoStudies: React.FC = () => {
  const f = useCurrentFrame();
  const uk = useCue("uk", 2), bottle = useCue("bottle", 12), crit = useCue("crit", 18), lesson = useCue("lesson", 23);
  const Card: React.FC<{ x: number; at: number; c: string; title: string; rows: string[] }> = ({ x, at, c, title, rows }) => (
    <div style={{ position: "absolute", left: x, top: 220, width: 760, padding: 34, borderRadius: 22, background: color.panel, border: `2px solid ${c}`, boxSizing: "border-box", opacity: fadeIn(f, at) }}>
      <div style={{ fontFamily: font.display, fontSize: 40, fontWeight: 700, color: c }}>{title}</div>
      {rows.map((r) => <div key={r} style={{ fontFamily: font.body, fontSize: 27, color: color.ink, marginTop: 14 }}>{r}</div>)}
    </div>
  );
  return (
    <SceneFrame>
      {f >= uk && <Card x={160} at={uk} c={color.signal} title="UK water-industry study" rows={["untreated source: ~4.9 / litre", "treated water at the works: ~0.0001 / litre", "only particles ≥ 25 µm", "removal > 99.9%"]} />}
      {f >= bottle && <Card x={1000} at={bottle} c={color.ember} title="Bottled water, 2024 (PNAS)" rows={["~240,000 / litre, three US brands", "~90% nanoplastic-sized", "new laser imaging (SRS)", "designed to see nanoplastics"]} />}
      {f >= crit && <div style={{ position: "absolute", left: 1000, top: 700, opacity: fadeIn(f, crit) }}><Pill text="critique on blanks · authors replied" c={color.red} size={26} /></div>}
      {f >= lesson && <div style={{ position: "absolute", left: 0, right: 0, top: 830, textAlign: "center", opacity: fadeIn(f, lesson) }}><Pill text="different water · sizes · methods · one result challenged" c={color.green} size={30} /></div>}
    </SceneFrame>
  );
};

// ------------------------------------------------------------- meaning
export const HealthEvidence: React.FC = () => {
  const f = useCurrentFrame();
  const w19 = useCue("who19", 2), w22 = useCue("who22", 9), gap = useCue("gap", 14), honest = useCue("honest", 21);
  return (
    <SceneFrame>
      {[[w19, "WHO 2019", "no evidence of a health risk at current levels, based on limited information"], [w22, "WHO 2022", "data too limited for a proper risk assessment; little evidence of harm in humans"]].map(([at, t, s], i) => f >= (at as number) && (
        <div key={t as string} style={{ position: "absolute", left: 160, top: 200 + i * 220, width: 1500, opacity: fadeIn(f, at as number) }}>
          <div style={{ ...mono, fontSize: 28, color: color.signal }}>{t as string}</div>
          <div style={{ fontFamily: font.body, fontSize: 40, color: color.ink }}>{s as string}</div>
        </div>
      ))}
      {f >= gap && <div style={{ position: "absolute", left: 160, top: 660, opacity: fadeIn(f, gap) }}><Pill text="exposure studies rarely measure < 10 µm · effect studies focus there" c={color.ember} size={28} /></div>}
      {f >= honest && <div style={{ position: "absolute", left: 160, top: 780, width: 1600 }}><KineticTitle text="Little evidence of harm so far, and not enough to rule it out." start={honest} size={52} align="left" weight={500} /></div>}
    </SceneFrame>
  );
};

export const Unknowns: React.FC = () => {
  const f = useCurrentFrame();
  const large = useCue("large", 2), small = useCue("small", 8), nano = useCue("nano", 14), research = useCue("research", 18);
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <line x1={160} x2={1760} y1={520} y2={520} stroke={color.faint} strokeWidth={4} />
        {f >= large && <rect x={160} y={480} width={logX(1.5e-4) - 160} height={80} rx={12} fill={`${color.green}33`} stroke={color.green} strokeWidth={3} opacity={fadeIn(f, large)} />}
        {f >= small && <rect x={logX(1.5e-4)} y={480} width={logX(1e-6) - logX(1.5e-4)} height={80} rx={12} fill={`${color.ember}22`} stroke={color.ember} strokeWidth={3} opacity={fadeIn(f, small)} />}
        {f >= nano && <rect x={logX(1e-6)} y={480} width={1760 - logX(1e-6)} height={80} rx={12} fill="none" stroke={color.red} strokeWidth={3} strokeDasharray="10 8" opacity={fadeIn(f, nano)} />}
        <text x={logX(1.5e-4)} y={610} fill={color.dim} fontFamily={font.mono} fontSize={26} textAnchor="middle">150 µm</text>
      </svg>
      {f >= large && <Callout x={170} y={360} text="> 150 µm: unlikely to be absorbed" start={large} size={30} c={color.green} />}
      {f >= small && <Callout x={logX(1.5e-4)} y={650} text="smaller: uptake expected to be limited" start={small} size={30} c={color.ember} />}
      {f >= nano && <Callout x={logX(1e-6)} y={360} text="nanoplastics: least understood" start={nano} size={30} c={color.red} />}
      {f >= research && <div style={{ position: "absolute", left: 0, right: 0, top: 820, textAlign: "center", opacity: fadeIn(f, research) }}><Pill text="WHO: better methods, more research" c={color.signal} size={30} /></div>}
    </SceneFrame>
  );
};

export const Treatment: React.FC = () => {
  const f = useCurrentFrame();
  const remove = useCue("remove", 2), method = useCue("method", 7);
  const cleaned = interpolate(f, [remove, remove + 80], [1, 0.05], clamp);
  return (
    <SceneFrame>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={160} y={300} width={420} height={420} rx={20} fill="rgba(160,140,90,0.15)" stroke={color.dim} strokeWidth={3} />
        <path d="M 600 510 L 760 510" stroke={color.dim} strokeWidth={6} />
        <rect x={780} y={330} width={260} height={360} rx={20} fill="none" stroke={color.signal} strokeWidth={4} />
        <path d="M 1060 510 L 1220 510" stroke={color.dim} strokeWidth={6} />
        <rect x={1240} y={300} width={420} height={420} rx={20} fill="rgba(91,231,245,0.08)" stroke={color.signal} strokeWidth={3} />
      </svg>
      <Particles n={50} x={170} y={310} w={400} h={400} seed="raw" drift={0.2} />
      <Particles n={50} x={1250} y={310} w={400} h={400} seed="tap" drift={0.2} opacity={cleaned} />
      <div style={{ position: "absolute", left: 160, top: 740, fontFamily: font.body, fontSize: 28, color: color.dim }}>source water</div>
      <div style={{ position: "absolute", left: 790, top: 710, fontFamily: font.body, fontSize: 28, color: color.dim }}>treatment</div>
      <div style={{ position: "absolute", left: 1240, top: 740, fontFamily: font.body, fontSize: 28, color: color.dim }}>tap water</div>
      {f >= remove && <div style={{ position: "absolute", left: 160, top: 180, opacity: fadeIn(f, remove) }}><Pill text="removes a large share of countable particles · smallest less studied" c={color.green} size={28} /></div>}
      {f >= method && <div style={{ position: "absolute", left: 160, top: 860, opacity: fadeIn(f, method) }}><Pill text="EU: one official method, so results can be compared" c={color.signal} size={28} /></div>}
    </SceneFrame>
  );
};

export const RecapC: React.FC = () => {
  const f = useCurrentFrame();
  const sc = useScene();
  const { durationInFrames } = useVideoConfig();
  const prob = useCue("prob", 2), how = useCue("how", 4), end = useCue("end", 9);
  const outro = interpolate(f, [(sc.frames || durationInFrames) - 60, (sc.frames || durationInFrames) - 20], [0, 1], clamp);
  return (
    <SceneFrame noExit>
      <div style={{ opacity: 1 - outro }}>
        <Glass x={160} y={280} />
        <Particles n={12} x={190} y={350} w={300} h={430} seed="end" drift={0.15} opacity={0.8} />
        {f >= how && <div style={{ position: "absolute", left: 700, top: 260, display: "flex", flexDirection: "column", gap: 24 }}>{["What water?", "What size?", "How was it counted?"].map((q, i) => <div key={q} style={{ fontFamily: font.display, fontSize: 64, fontWeight: 700, color: color.ink, opacity: fadeIn(f, how + i * 20) }}>{q}</div>)}</div>}
        {f >= end && <div style={{ position: "absolute", left: 700, top: 720, width: 1100 }}><KineticTitle text="A number, with its method attached." start={end + 60} size={56} align="left" weight={500} /></div>}
        {f >= prob && <div style={{ position: "absolute", left: 160, top: 850, opacity: fadeIn(f, prob) }}><Pill text="studies disagree · depends what you count" c={color.signal} size={26} /></div>}
      </div>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", opacity: outro, gap: 16 }}>
        <svg width={120} height={120} viewBox="0 0 120 120"><circle cx="60" cy="60" r="44" fill="none" stroke={color.signal} strokeWidth="3" /><circle cx="60" cy="60" r="10" fill={color.signal} /><circle cx="60" cy="60" r="26" fill="none" stroke={color.signal} strokeWidth="2" strokeDasharray="4 7" /></svg>
        <div style={{ fontFamily: font.display, fontSize: 64, fontWeight: 700, color: color.ink }}>What Hides Inside</div>
        <div style={{ fontFamily: font.body, fontSize: 26, color: color.dim }}>Sources in the description</div>
      </div>
    </SceneFrame>
  );
};

// ------------------------------------------------------------- Shorts (portrait)
const Hook: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  return <div style={{ position: "absolute", left: 60, right: 60, top: 250, opacity: interpolate(f, [70, 90], [1, 0], clamp) }}><KineticTitle text={text} start={2} size={80} /></div>;
};
export const ShortScale: React.FC = () => {
  const f = useCurrentFrame();
  const small = useCue("small", 5), nano = useCue("nano", 8), rulers = useCue("rulers", 12);
  const items: [string, string, number][] = [["< 5 mm", "microplastic", 0], ["µm", "most of them", small], ["< 1 µm", "nanoplastics", nano]];
  return (
    <SceneFrame>
      <Hook text="What counts as a microplastic?" />
      {items.map(([a, b, at], i) => f >= Math.max(at, 70) && (
        <div key={a} style={{ position: "absolute", left: 120, top: 480 + i * 200, opacity: fadeIn(f, Math.max(at, 70)) }}>
          <div style={{ fontFamily: font.display, fontSize: 96, fontWeight: 700, color: PAL[i] }}>{a}</div>
          <div style={{ fontFamily: font.body, fontSize: 36, color: color.dim }}>{b}</div>
        </div>
      ))}
      {f >= rulers && <div style={{ position: "absolute", left: 0, right: 0, top: 1150, textAlign: "center", opacity: fadeIn(f, rulers) }}><Pill text="California: from 1 nm · EU method: from 20 µm" c={color.ember} size={30} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};
export const ShortDetect: React.FC = () => {
  const f = useCurrentFrame();
  const look = useCue("look", 6), spec = useCue("spec", 10), blank = useCue("blank", 14);
  return (
    <SceneFrame>
      <Hook text="How do you find plastic you can't see?" />
      {f >= 70 && f < look && <div style={{ position: "absolute", left: 0, right: 0, top: 600, textAlign: "center", fontFamily: font.display, fontSize: 130, fontWeight: 700, color: color.signal }}>1,000 L</div>}
      {f >= look && <Particles n={42} x={160} y={460} w={760} h={640} seed="sd" drift={0.15} tint={f >= spec ? undefined : "#c9cfe0"} scale={2.4} opacity={0.9} />}
      {f >= spec && <div style={{ position: "absolute", left: 0, right: 0, top: 760, textAlign: "center", opacity: fadeIn(f, spec) }}><Pill text="chemical fingerprint → polymer" c={color.signal} size={38} /></div>}
      {f >= blank && <div style={{ position: "absolute", left: 0, right: 0, top: 1180, textAlign: "center", opacity: fadeIn(f, blank) }}><Pill text="blank samples measure lab contamination" c={color.ember} size={32} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};
export const ShortDiffer: React.FC = () => {
  const f = useCurrentFrame();
  const bottle = useCue("bottle", 5), why = useCue("why", 9), end = useCue("end", 18);
  return (
    <SceneFrame>
      <Hook text="Why microplastic studies disagree" />
      {f >= 70 && <div style={{ position: "absolute", left: 100, top: 480, opacity: fadeIn(f, 70) }}><div style={{ ...mono, fontSize: 28, color: color.dim }}>UK treated water (≥ 25 µm)</div><div style={{ fontFamily: font.display, fontSize: 100, fontWeight: 700, color: color.signal }}>~0.0001/L</div></div>}
      {f >= bottle && <div style={{ position: "absolute", left: 100, top: 720, opacity: fadeIn(f, bottle) }}><div style={{ ...mono, fontSize: 28, color: color.dim }}>bottled, 2024 (challenged)</div><div style={{ fontFamily: font.display, fontSize: 100, fontWeight: 700, color: color.ember }}>~240,000/L</div></div>}
      {f >= why && <div style={{ position: "absolute", left: 0, right: 0, top: 1000, textAlign: "center", opacity: fadeIn(f, why) }}><Pill text="smaller size limit → bigger count" c={color.green} size={34} /></div>}
      {f >= end && <div style={{ position: "absolute", left: 0, right: 0, top: 1140, textAlign: "center", opacity: fadeIn(f, end) }}><Pill text="ask: what water, what size, what method?" c={color.signal} size={30} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};
