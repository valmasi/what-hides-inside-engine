// v2 Short (1080x1920): "What happens when you tap your card?" Bright, fast, characterful.
// Beats follow the narration cues: nobat, field, crypt, route, ok, but.
// Safe area: headline from y=230, captions at y=1330; bottom 420 px kept clear for the Shorts UI.
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { Trail } from "@remotion/motion-blur";
import { Backdrop } from "../../kit/Background";
import { CueBeats } from "../../kit/Beats";
import { Card3D } from "../../kit/Card3D";
import { Animoji, Fluent } from "../../kit/Emoji";
import { Camera, clamp, Float, Pop, usePop } from "../../kit/motion";
import { Confetti, Flow, Rings, Sparkles, SpeedLines } from "../../kit/Particles";
import { Captions, Chip, display, Headline, IllustrativeTag, Stamp, YELLOW } from "../../kit/Text";

const W = 1080, H = 1920;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);

/** Stylised generic card terminal (no real brand). */
const Terminal: React.FC<{ x: number; y: number; scale?: number; screen?: string; lit?: boolean }> = ({ x, y, scale = 1, screen = "TAP", lit = false }) => (
  <div style={{ position: "absolute", left: x - 170 * scale, top: y - 230 * scale, width: 340 * scale, height: 460 * scale, borderRadius: 48 * scale,
    background: "linear-gradient(160deg, #2a2f4a, #11142a)", boxShadow: "0 30px 60px rgba(0,0,0,0.45), inset 0 2px 0 rgba(255,255,255,0.15)" }}>
    <div style={{ margin: `${40 * scale}px ${34 * scale}px 0`, height: 150 * scale, borderRadius: 22 * scale, display: "flex", alignItems: "center", justifyContent: "center",
      background: lit ? "linear-gradient(160deg, #2ee59d, #00b36b)" : "linear-gradient(160deg, #6fd6ff, #3a7bff)",
      fontFamily: display, fontWeight: 900, fontSize: 64 * scale, color: "#fff", textShadow: "0 3px 0 rgba(0,0,0,0.25)" }}>{screen}</div>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 14 * scale, margin: `${30 * scale}px ${44 * scale}px` }}>
      {Array.from({ length: 9 }, (_, i) => <div key={i} style={{ height: 44 * scale, borderRadius: 12 * scale, background: "rgba(255,255,255,0.14)" }} />)}
    </div>
  </div>
);

// ---------------------------------------------------------------- beats
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const hit = 34;
  const p = interpolate(f, [0, hit], [0, 1], { ...clamp, easing: ease });
  const bounce = f > hit ? Math.exp(-(f - hit) / 6) * Math.sin((f - hit) / 2) * 0.15 : 0;
  return (
    <AbsoluteFill>
      <Backdrop pal="grape" seed={1} />
      <Camera shakeAt={[hit]} push={[0, 120, 1.0, 1.08]}>
        <Terminal x={540} y={1180} lit={f > hit + 4} screen={f > hit + 4 ? "OK" : "TAP"} />
        <Rings x={540} y={1060} at={hit} max={520} color="#9ff7ff" />
        <Card3D width={W} height={H} pose={{ rx: -0.5 + 0.35 * p + bounce, ry: -2.6 * (1 - p) + 0.25, rz: 0.4 * (1 - p), y: 3.2 - 2.9 * p, z: 1.2 - 0.6 * p, scale: 0.56 }} />
        <SpeedLines x={540} y={1000} at={hit} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 820, textAlign: "center" }}>
          <Stamp text="BEEP!" at={hit + 2} bg="#00c271" size={130} rotate={-6} />
        </div>
        <Confetti at={hit + 2} x={540} y={900} n={80} />
      </Camera>
      <div style={{ position: "absolute", left: 50, right: 50, top: 250 }}>
        <Headline text="Tap. Beep. But what just *happened?*" at={4} size={92} stagger={3} />
      </div>
      <Pop at={hit + 14} style={{ position: "absolute", right: 70, top: 560 }}><Animoji name="thinking" size={190} /></Pop>
    </AbsoluteFill>
  );
};

const NoBattery: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Backdrop pal="sunset" seed={2} />
      <Camera push={[0, 90, 1.08, 1.0]} shakeAt={[16]}>
        <Pop at={0} style={{ position: "absolute", left: 290, top: 520 }}>
          <Float amp={16} seed={1}><Fluent name="Battery" size={500} /></Float>
        </Pop>
        <Pop at={14} from="zoom" rotate={-30} style={{ position: "absolute", left: 470, top: 560 }}>
          <Fluent name="Cross mark" size={360} glow="#ff2e63" />
        </Pop>
        <div style={{ position: "absolute", left: 0, right: 0, top: 1070, textAlign: "center" }}>
          <Stamp text="NO BATTERY?!" at={16} bg="#ff2e63" size={104} rotate={4} />
        </div>
      </Camera>
      <Pop at={24} style={{ position: "absolute", left: 70, top: 300 }}><Animoji name="wow" size={200} /></Pop>
      <Sparkles x={540} y={760} r={420} n={12} color={YELLOW} seed="nb" />
    </AbsoluteFill>
  );
};

const Field: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const glow = interpolate(f, [30, 90], [0, 1], clamp);
  const xray = interpolate(f, [8, 34], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill>
      <Backdrop pal="night" seed={3} />
      <Camera push={[0, dur, 1.0, 1.1]}>
        <Terminal x={540} y={1150} scale={0.5} />
        <Rings x={540} y={1080} at={0} max={620} every={14} color="#7df9ff" width={12} />
        <Flow d="M 540 1040 C 520 980, 560 920, 540 860" at={22} n={10} color="#ffe35a" size={22} w={W} h={H} />
        <Card3D width={W} height={H} pose={{ rx: -0.25 + 0.08 * Math.sin(f / 25), ry: 0.35 * Math.sin(f / 40), y: 0.68, scale: 0.55 }} xray={xray} glow={glow} colors={["#3d5afe", "#00c2ff"]} />
        <Pop at={70} style={{ position: "absolute", left: 800, top: 430 }}><Fluent name="High voltage" size={190} glow="#ffe35a" /></Pop>
        <div style={{ position: "absolute", left: 0, right: 0, top: 930, textAlign: "center" }}>
          <Chip text="invisible radio field" at={14} icon={<Fluent name="Satellite antenna" size={56} />} />
        </div>
      </Camera>
      <div style={{ position: "absolute", left: 60, right: 60, top: 260 }}>
        <Headline text="The *reader* powers the card" at={4} size={84} />
      </div>
      <IllustrativeTag x={40} y={190} />
    </AbsoluteFill>
  );
};

const HEX = "0123456789ABCDEF";
const Crypto: React.FC = () => {
  const f = useCurrentFrame();
  const lock = 46;
  const code = "7F3A 91C2 0B6E D45A";
  const shown = code.split("").map((ch, i) => (ch === " " ? " " : f >= lock + i * 1.5 ? ch : HEX[Math.floor(random(`h${i}-${Math.floor(f / 2)}`) * 16)])).join("");
  return (
    <AbsoluteFill>
      <Backdrop pal="ocean" seed={4} />
      <Camera push={[0, 60, 1.12, 1.0]} shakeAt={[lock + 26]}>
        <Pop at={0} style={{ position: "absolute", left: 240, top: 470 }}>
          <div style={{ width: 600, height: 460, borderRadius: 70, background: "linear-gradient(140deg, #fff2bd, #e0a93b 60%, #b77a14)",
            boxShadow: "0 40px 80px rgba(0,0,0,0.35), inset 0 6px 0 rgba(255,255,255,0.6)", position: "relative" }}>
            {[150, 300].map((y) => <div key={y} style={{ position: "absolute", left: 0, right: 0, top: y, height: 10, background: "rgba(120,80,10,0.35)" }} />)}
            <div style={{ position: "absolute", top: 0, bottom: 0, left: 295, width: 10, background: "rgba(120,80,10,0.35)" }} />
            <div style={{ position: "absolute", left: 200, top: 150, width: 200, height: 160, borderRadius: 26, background: "rgba(255,255,255,0.25)",
              display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Float amp={6} seed={3}><Fluent name="Key" size={130} /></Float>
            </div>
          </div>
        </Pop>
        <div style={{ position: "absolute", left: 0, right: 0, top: 1000, textAlign: "center", fontFamily: "monospace", fontWeight: 900, fontSize: 60,
          color: f >= lock + 24 ? YELLOW : "#fff", letterSpacing: "0.06em", textShadow: "0 0 24px rgba(0,255,255,0.6), 0 6px 0 rgba(0,0,0,0.35)" }}>{shown}</div>
        <div style={{ position: "absolute", left: 0, right: 0, top: 1120, textAlign: "center" }}>
          <Chip text="one-time code: a cryptogram" at={lock + 26} />
        </div>
      </Camera>
      <div style={{ position: "absolute", left: 60, right: 60, top: 260 }}>
        <Headline text="A fresh *secret code*, every tap" at={2} size={84} />
      </div>
      <Pop at={lock + 30} style={{ position: "absolute", left: 780, top: 400 }}><Fluent name="Locked" size={150} /></Pop>
    </AbsoluteFill>
  );
};

const STOPS = [
  { y: 560, label: "Café's payment company", icon: "Office building" as const },
  { y: 860, label: "Card network", icon: "Globe with meridians" as const },
  { y: 1160, label: "Your bank", icon: "Bank" as const },
];
const Route: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = interpolate(f, [10, Math.min(dur - 10, 3.2 * fps)], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  const py = 360 + t * (1160 - 360);
  return (
    <AbsoluteFill>
      <Backdrop pal="mint" seed={5} />
      <Camera drift={6}>
        <svg width={W} height={H} style={{ position: "absolute" }}>
          <path d="M 300 360 L 300 1160" stroke="rgba(255,255,255,0.45)" strokeWidth={14} strokeDasharray="4 30" strokeLinecap="round" strokeDashoffset={-f * 2} />
        </svg>
        <Pop at={0} from="left" style={{ position: "absolute", left: 140, top: 270 }}><Fluent name="Hot beverage" size={180} /></Pop>
        {STOPS.map((s, i) => (
          <React.Fragment key={s.label}>
            <Pop at={8 + i * 10} from="left" style={{ position: "absolute", left: 140, top: s.y - 90 }}>
              <Float amp={8} seed={i}><Fluent name={s.icon} size={180} glow={t * 800 + 360 >= s.y ? "#ffffff" : undefined} /></Float>
            </Pop>
            <Pop at={14 + i * 10} from="right" style={{ position: "absolute", left: 360, top: s.y - 45 }}>
              <Chip text={s.label} size={42} />
            </Pop>
          </React.Fragment>
        ))}
        <Trail layers={6} lagInFrames={0.8} trailOpacity={0.7}>
          <AbsoluteFill>
            <div style={{ position: "absolute", left: 300 - 46, top: py - 46, width: 92, height: 92, borderRadius: 46, background: YELLOW,
              boxShadow: `0 0 40px ${YELLOW}, 0 0 90px #fff`, display: "flex", alignItems: "center", justifyContent: "center" }}><Fluent name="Envelope" size={70} /></div>
          </AbsoluteFill>
        </Trail>
      </Camera>
      <IllustrativeTag x={40} y={190} />
    </AbsoluteFill>
  );
};

const Yes: React.FC = () => {
  const f = useCurrentFrame();
  const back = interpolate(f, [40, 62], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill>
      <Backdrop pal="berry" seed={6} />
      <Camera shakeAt={[8]} push={[0, 50, 1.15, 1.0]}>
        <Pop at={0} style={{ position: "absolute", left: 310, top: 420 }}><Fluent name="Bank" size={460} /></Pop>
        <div style={{ position: "absolute", left: 0, right: 0, top: 860, textAlign: "center" }}>
          <Stamp text="YES!" at={8} bg="#00c271" size={190} rotate={-7} />
        </div>
        <Pop at={14} rotate={20} style={{ position: "absolute", left: 700, top: 380 }}><Fluent name="Check mark button" size={220} /></Pop>
        <Confetti at={8} x={540} y={760} n={110} power={1.2} seed="yes" />
        <SpeedLines x={540} y={300} at={40} />
        <div style={{ position: "absolute", left: 540 - 50, top: 1200 - back * 1000, width: 100, height: 100, borderRadius: 50, background: "#00e38c",
          boxShadow: "0 0 50px #00e38c", opacity: f >= 40 && back < 1 ? 1 : 0, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: display, fontWeight: 900, fontSize: 44, color: "#fff" }}>OK</div>
      </Camera>
      <Pop at={20} style={{ position: "absolute", left: 60, top: 300 }}><Animoji name="party" size={200} /></Pop>
    </AbsoluteFill>
  );
};

const Twist: React.FC = () => {
  const f = useCurrentFrame();
  const wob = Math.sin(f / 6) * 4;
  return (
    <AbsoluteFill>
      <Backdrop pal="sunset" seed={7} />
      <Camera push={[0, 120, 1.0, 1.08]}>
        <Pop at={2} style={{ position: "absolute", left: 230, top: 560 }}>
          <div style={{ transform: `rotate(${wob}deg)` }}><Fluent name="Money bag" size={420} /></div>
        </Pop>
        <Pop at={16} style={{ position: "absolute", left: 600, top: 760 }}>
          <Float amp={10} seed={4}><Fluent name="Hourglass done" size={240} /></Float>
        </Pop>
        <div style={{ position: "absolute", left: 0, right: 0, top: 1080, textAlign: "center" }}>
          <Chip text="that part comes later" at={40} icon={<Fluent name="Hourglass done" size={56} />} />
        </div>
      </Camera>
      <div style={{ position: "absolute", left: 60, right: 60, top: 260 }}>
        <Headline text="No money has moved *yet!*" at={4} size={92} />
      </div>
      <Pop at={30} style={{ position: "absolute", left: 70, top: 520 }}><Animoji name="eyes" size={170} /></Pop>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- scene
export const TapV2: React.FC = () => {
  const intro = usePop(0);
  return (
    <AbsoluteFill style={{ background: "#120a2a", opacity: Math.min(1, intro * 3) }}>
      <CueBeats beats={[
        { render: () => <Hook /> },
        { cue: "nobat", tx: "push", render: () => <NoBattery /> },
        { cue: "field", tx: "iris", render: (d) => <Field dur={d} /> },
        { cue: "crypt", tx: "cube", render: () => <Crypto /> },
        { cue: "route", tx: "slide-up", render: (d) => <Route dur={d} /> },
        { cue: "ok", tx: "push", render: () => <Yes /> },
        { cue: "but", tx: "flip", render: () => <Twist /> },
      ]} />
      <Captions y={1330} />
    </AbsoluteFill>
  );
};
