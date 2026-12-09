// v2 Shorts (1080x1920), bright style. Each follows its narration cues; captions sit at y=1330 and the bottom
// 420 px stay clear for the Shorts UI. Layout bands: headline 230-500, art 500-1270, captions 1330-1500.
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { Backdrop, PalName } from "../../kit/Background";
import { CueBeats, Tx, useColdOpen } from "../../kit/Beats";
import { useCue, useScene } from "../../lib/timeline";
import { Animoji, Fluent } from "../../kit/Emoji";
import { FluentName, NotoName } from "../../kit/assets";
import { Balance, Barrel, Bottle, ClockFace, Counter, Escapement, Gear, SizeRuler, Spectrum, Steps } from "../../kit/Mech";
import { Camera, clamp, Float, Pop } from "../../kit/motion";
import { Confetti, Flow, Rings, Sparkles, SpeedLines } from "../../kit/Particles";
import { Captions, Chip, display, Headline, IllustrativeTag, Stamp, YELLOW } from "../../kit/Text";

const W = 1080, H = 1920;

// ---------------------------------------------------------------- shared helpers
const Head: React.FC<{ text: string; at?: number; size?: number; top?: number; out?: number }> = ({ text, at = 3, size = 84, top = 250, out }) => (
  <div style={{ position: "absolute", left: 60, right: 60, top }}><Headline text={text} at={at} size={size} out={out} /></div>
);
const Center: React.FC<{ top: number; children: React.ReactNode }> = ({ top, children }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center" }}>{children}</div>
);
const Icon: React.FC<{ name: FluentName; x: number; y: number; size: number; at?: number; from?: "below" | "above" | "left" | "right" | "zoom";
  rotate?: number; float?: number; glow?: string; seed?: number; out?: number }> = ({ name, x, y, size, at = 0, from = "zoom", rotate = 0, float = 10, glow, seed = 0, out }) => (
  <Pop at={at} from={from} rotate={rotate} out={out} style={{ position: "absolute", left: x - size / 2, top: y - size / 2 }}>
    <Float amp={float} seed={seed}><Fluent name={name} size={size} glow={glow} /></Float>
  </Pop>
);
const Emo: React.FC<{ name: NotoName; x: number; y: number; size?: number; at?: number }> = ({ name, x, y, size = 180, at = 10 }) => (
  <Pop at={at} style={{ position: "absolute", left: x - size / 2, top: y - size / 2 }}><Animoji name={name} size={size} /></Pop>
);
const Bg: React.FC<{ pal: PalName; seed: number; tag?: boolean; children: React.ReactNode }> = ({ pal, seed, tag, children }) => (
  <AbsoluteFill>
    <Backdrop pal={pal} seed={seed} />
    {children}
    {tag && <IllustrativeTag x={40} y={180} />}
  </AbsoluteFill>
);
type B = { cue?: string; tx?: Tx; render: (d: number) => React.ReactNode };
const Short: React.FC<{ beats: B[] }> = ({ beats }) => (
  <AbsoluteFill style={{ background: "#120a2a" }}>
    <CueBeats beats={beats} />
    <Captions y={1330} />
  </AbsoluteFill>
);
const useT = () => useCurrentFrame();

// ================================================================ A-short-spring: where does a watch get its energy?
const SpringHook = () => {
  const f = useT();
  return (
    <Bg pal="night" seed={11}>
      <Camera push={[0, 90, 1.0, 1.06]} shakeAt={[26]}>
        <Icon name="Watch" x={540} y={830} size={520} at={0} />
        <Icon name="Battery" x={330} y={1120} size={200} at={18} from="left" seed={2} />
        <Icon name="Cross mark" x={330} y={1120} size={170} at={26} glow="#ff2e63" float={0} />
        <Center top={1040}><div style={{ marginLeft: 320 }}><Stamp text="NO BATTERY!" at={26} bg="#ff2e63" size={86} rotate={-5} /></div></Center>
      </Camera>
      <Head text="So what *powers* this watch?" />
      <Emo name="thinking" x={880} y={600} size={170} at={34} />
      <Sparkles x={540} y={830} r={360} n={12} color={YELLOW} seed="sh" />
      {f < 0 && null}
    </Bg>
  );
};
const SpringBarrel = () => {
  const f = useT();
  return (
    <Bg pal="grape" seed={12} tag>
      <Camera push={[0, 100, 1.08, 1.0]}>
        <Pop at={0}><Barrel x={540} y={860} r={300} wind={0.45} angle={f * 0.2} /></Pop>
        <Center top={1190}><Chip text="the barrel: a tiny drum" at={18} icon={<Fluent name="Gear" size={56} />} /></Center>
        <Icon name="Sparkles" x={860} y={620} size={150} at={24} />
      </Camera>
      <Head text="A coiled *spring* hides inside" />
    </Bg>
  );
};
const SpringWind = ({ dur }: { dur: number }) => {
  const f = useT();
  const w = interpolate(f, [6, Math.max(30, dur - 12)], [0.15, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 2) });
  return (
    <Bg pal="sunset" seed={13} tag>
      <Camera push={[0, dur, 1.0, 1.1]}>
        <Barrel x={470} y={860} r={280} wind={w} angle={-w * 540} glow={w} />
        {/* the crown */}
        <div style={{ position: "absolute", left: 820, top: 800, width: 120, height: 120, borderRadius: 24, background: "repeating-linear-gradient(90deg,#ffe39a 0 10px,#c98b25 10px 20px)",
          backgroundPositionX: `${f * 6}px`, boxShadow: "0 12px 20px rgba(0,0,0,0.35)", border: "5px solid #fff" }} />
        <div style={{ position: "absolute", left: 760, top: 845, width: 70, height: 30, background: "#c98b25", borderRadius: 8 }} />
        <Icon name="Bow and arrow" x={860} y={600} size={190} at={16} rotate={-20} />
        <Center top={1190}>
          <div style={{ width: 640, height: 44, margin: "0 auto", borderRadius: 22, background: "rgba(255,255,255,0.35)", border: "4px solid #fff", overflow: "hidden" }}>
            <div style={{ width: `${w * 100}%`, height: "100%", background: `linear-gradient(90deg, #ffe14d, #ff2e63)` }} />
          </div>
        </Center>
      </Camera>
      <Head text="Turn the crown: *wind* it up!" />
    </Bg>
  );
};
const SpringRelease = ({ dur }: { dur: number }) => {
  const f = useT();
  const w = interpolate(f, [0, dur], [1, 0.55], clamp);
  const a = f * 1.6;
  return (
    <Bg pal="ocean" seed={14} tag>
      <Camera push={[0, dur, 1.06, 1.0]} drift={6}>
        <Barrel x={330} y={800} r={220} wind={w} angle={a * 0.6} />
        <Gear x={640} y={1010} r={120} teeth={16} angle={-a * 1.6} glow={0.4} />
        <Gear x={830} y={850} r={90} teeth={12} angle={a * 2.4} />
        <Gear x={900} y={1110} r={70} teeth={10} angle={-a * 3.4} />
        <Flow d="M 360 820 C 480 900, 560 960, 640 1010 S 800 880, 830 850 S 880 1050, 900 1110" at={8} n={12} color={YELLOW} size={20} w={W} h={H} />
        <Center top={1200}><Chip text="barrel ➜ gear train" at={14} /></Center>
      </Camera>
      <Head text="Then it slowly *lets go*" />
    </Bg>
  );
};
const SpringReserve = () => {
  const f = useT();
  return (
    <Bg pal="mint" seed={15}>
      <Camera push={[0, 80, 1.1, 1.0]} shakeAt={[10]}>
        <Icon name="Spiral calendar" x={540} y={800} size={380} at={0} />
        <Center top={1000}><Stamp text="≈ 2 DAYS" at={10} bg="#3a7bff" size={150} rotate={-4} /></Center>
        <Center top={1215}><Chip text="on a full wind (many everyday watches)" at={22} size={38} /></Center>
      </Camera>
      <Head text="One full wind lasts…" />
      <Emo name="starstruck" x={870} y={620} size={170} at={18} />
      {f < 0 && null}
    </Bg>
  );
};
const SpringAuto = () => {
  const f = useT();
  const rot = Math.sin(f / 9) * 60;
  return (
    <Bg pal="berry" seed={16} tag>
      <Camera push={[0, 90, 1.0, 1.06]} shakeAt={[44]}>
        <Barrel x={540} y={820} r={230} wind={1} angle={f * 0.4} glow={0.6} />
        {/* self-winding rotor: a half disc swinging */}
        <svg width={600} height={600} style={{ position: "absolute", left: 240, top: 520, overflow: "visible", opacity: 0.85 }}>
          <g transform={`translate(300,300) rotate(${rot})`}>
            <path d="M -270 0 A 270 270 0 0 0 270 0 Z" fill="rgba(255,255,255,0.18)" stroke="#fff" strokeWidth={6} />
          </g>
        </svg>
        <Center top={1090}><Stamp text="CAN'T OVER-WIND!" at={44} bg="#00c271" size={80} rotate={-4} /></Center>
        <Icon name="Check mark button" x={880} y={600} size={170} at={50} />
      </Camera>
      <Head text="Self-winding? It *slips* when full" size={78} />
      <Confetti at={46} x={540} y={900} n={70} seed="sa" />
    </Bg>
  );
};
export const SpringV2: React.FC = () => (
  <Short beats={[
    { render: () => <SpringHook /> },
    { cue: "barrel", tx: "iris", render: () => <SpringBarrel /> },
    { cue: "wind", tx: "push", render: (d) => <SpringWind dur={d} /> },
    { cue: "release", tx: "cube", render: (d) => <SpringRelease dur={d} /> },
    { cue: "reserve", tx: "slide-up", render: () => <SpringReserve /> },
    { cue: "auto", tx: "flip", render: () => <SpringAuto /> },
  ]} />
);

// ================================================================ A-short-tick: what makes a watch tick
const TickHook = () => {
  const f = useT();
  const a = f * 14;
  return (
    <Bg pal="sunset" seed={21}>
      <Camera shakeAt={[8, 20, 32]} push={[0, 60, 1.0, 1.08]}>
        <Gear x={420} y={800} r={190} teeth={20} angle={a} glow={0.5} />
        <Gear x={700} y={1000} r={130} teeth={14} angle={-a * 1.46} />
        <Gear x={760} y={700} r={90} teeth={10} angle={-a * 2.1} />
        <SpeedLines x={540} y={850} at={4} />
        <SpeedLines x={540} y={850} at={26} />
        <Center top={1150}><Stamp text="WHIRRR!" at={12} bg="#ff2e63" size={110} rotate={-6} /></Center>
      </Camera>
      <Head text="Unleashed, the spring would *race*" size={80} />
      <Emo name="mindblown" x={170} y={1080} size={170} at={20} />
    </Bg>
  );
};
const TickLock = () => {
  const f = useT();
  return (
    <Bg pal="night" seed={22} tag>
      <Camera push={[0, 90, 1.08, 1.0]}>
        <Escapement x={520} y={1010} r={190} angle={0} lever={-1} flash={interpolate(f, [30, 40, 60], [0, 1, 0.3], clamp)} />
        <Center top={1210}><Chip text="the escapement" at={10} icon={<Fluent name="Locked" size={56} />} /></Center>
        <Icon name="Gem stone" x={880} y={640} size={150} at={30} />
      </Camera>
      <Head text="Two red *jewels* lock the gears" size={80} />
      <Center top={560}><Stamp text="LOCKED!" at={34} bg="#3a7bff" size={90} rotate={5} /></Center>
    </Bg>
  );
};
const TickSwing = ({ dur }: { dur: number }) => {
  const f = useT();
  const { fps } = useVideoConfig();
  const ph = (f / fps) * Math.PI * 2 * 0.9;
  const bal = Math.sin(ph) * 120;
  const lever = Math.max(-1, Math.min(1, Math.sin(ph) * 3));
  const steps = Math.floor(Math.max(0, f) / (fps / 1.8));
  return (
    <Bg pal="grape" seed={23} tag>
      <Camera push={[0, dur, 1.0, 1.06]} drift={6}>
        <Balance x={540} y={660} r={170} angle={bal} glow={Math.abs(Math.cos(ph))} />
        <Escapement x={540} y={1130} r={150} angle={steps * 12} lever={lever} flash={Math.abs(lever) > 0.95 ? 1 : 0} />
        <Pop at={20} style={{ position: "absolute", left: 760, top: 890 }}><Chip text="PUSH!" bg="#ffe14d" size={50} /></Pop>
      </Camera>
      <Head text="The balance *flicks* the lever" size={80} />
    </Bg>
  );
};
const TickCatch = () => {
  const f = useT();
  const words = [{ t: "LOCK", c: "#3a7bff" }, { t: "PUSH", c: "#ff8a00" }, { t: "CATCH", c: "#ff2e63" }];
  return (
    <Bg pal="ocean" seed={24} tag>
      <Camera shakeAt={[12, 28, 44]}>
        <Escapement x={540} y={980} r={170} angle={Math.floor(f / 16) * 12} lever={Math.floor(f / 16) % 2 ? 1 : -1} flash={(f % 16) < 5 ? 1 : 0} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 1190, display: "flex", justifyContent: "center", gap: 26 }}>
          {words.map((w, i) => <Pop key={w.t} at={10 + i * 16}><Stamp text={w.t} at={10 + i * 16} bg={w.c} size={62} rotate={i % 2 ? 4 : -4} /></Pop>)}
        </div>
      </Camera>
      <Head text="…and the other jewel *catches*" size={80} />
      <Icon name="Repeat button" x={900} y={640} size={140} at={50} />
    </Bg>
  );
};
const TickTick = () => {
  const f = useT();
  return (
    <Bg pal="berry" seed={25}>
      <Camera push={[0, 80, 1.1, 1.0]} shakeAt={[8, 26]}>
        <Icon name="Watch" x={540} y={850} size={440} at={0} />
        <Rings x={540} y={850} at={8} max={560} every={18} color="#fff" width={10} />
        <div style={{ position: "absolute", left: 90, top: 600 }}><Stamp text="TICK!" at={8} bg="#ff2e63" size={110} rotate={-10} /></div>
        <div style={{ position: "absolute", right: 90, top: 1040 }}><Stamp text="TOCK!" at={26} bg="#3a7bff" size={110} rotate={8} /></div>
        <Icon name="Gem stone" x={850} y={620} size={130} at={34} />
      </Camera>
      <Head text="That's the *tick* you hear!" />
      {f < 0 && null}
    </Bg>
  );
};
export const TickV2: React.FC = () => (
  <Short beats={[
    { render: () => <TickHook /> },
    { cue: "lock", tx: "iris", render: () => <TickLock /> },
    { cue: "swing", tx: "push", render: (d) => <TickSwing dur={d} /> },
    { cue: "catch", tx: "cube", render: () => <TickCatch /> },
    { cue: "tick", tx: "flip", render: () => <TickTick /> },
  ]} />
);

// ================================================================ A-short-hands: how the hands move
const HandsHook = () => {
  // optional prop: hook_headline (restates the spoken hook for muted viewers).
  const f = useT();
  const sc = useScene();
  return (
    <Bg pal="ocean" seed={31}>
      <Camera push={[0, 90, 1.0, 1.06]}>
        <ClockFace x={540} y={860} r={320} minute={f * 6} hour={f * 0.5} />
      </Camera>
      <Head text={sc.props?.hook_headline ?? "How do the *hands* move?"} />
      <Emo name="thinking" x={880} y={560} size={170} at={16} />
      <Icon name="Watch" x={180} y={1180} size={170} at={10} />
    </Bg>
  );
};
const HandsHour = ({ dur }: { dur: number }) => {
  const f = useT();
  const a = (f / Math.max(1, dur)) * 360;
  return (
    <Bg pal="grape" seed={32} tag>
      <Camera push={[0, dur, 1.0, 1.06]}>
        <Gear x={540} y={880} r={260} teeth={24} angle={a} glow={0.4} />
        <div style={{ position: "absolute", left: 540 - 14, top: 880 - 300, width: 28, height: 320, borderRadius: 14, background: "#3a7bff",
          transformOrigin: "50% 300px", transform: `rotate(${a}deg)`, boxShadow: "0 0 30px #3a7bff" }} />
        <Center top={1200}><Chip text="1 turn = 1 hour" at={12} icon={<Fluent name="Stopwatch" size={56} />} /></Center>
      </Camera>
      <Head text="One wheel turns *once an hour*" size={80} />
    </Bg>
  );
};
const HandsTube = () => {
  const f = useT();
  const slip = interpolate(f, [40, 70], [0, 160], clamp);
  return (
    <Bg pal="night" seed={33} tag>
      <Camera push={[0, 90, 1.06, 1.0]}>
        <ClockFace x={540} y={860} r={300} minute={90 + slip} hour={60 + slip / 12} hiMinute />
        <Rings x={540} y={860} at={10} max={200} every={20} color="#7df9ff" width={8} />
        <Center top={1200}><Chip text="held by friction" at={14} icon={<Fluent name="Link" size={56} />} /></Center>
        <Icon name="Check mark button" x={880} y={600} size={150} at={60} />
      </Camera>
      <Head text="The minute hand rides on a *tube*" size={78} />
    </Bg>
  );
};
const HandsReduce = ({ dur }: { dur: number }) => {
  const f = useT();
  const a = f * 6;
  return (
    <Bg pal="sunset" seed={34} tag>
      <Camera push={[0, dur, 1.0, 1.06]}>
        <Gear x={360} y={900} r={90} teeth={10} angle={a} />
        <Gear x={650} y={860} r={250} teeth={30} angle={-a / 3} glow={0.3} />
        <Center top={400}><Stamp text="12 : 1" at={10} bg="#ff2e63" size={120} rotate={-5} /></Center>
        <Center top={1200}><Chip text="hour hand: once every 12 hours" at={20} size={40} /></Center>
      </Camera>
    </Bg>
  );
};
const HandsEnd = () => (
  <Bg pal="mint" seed={35}>
    <Camera push={[0, 90, 1.08, 1.0]} shakeAt={[30]}>
      <Icon name="Mantelpiece clock" x={340} y={860} size={330} at={0} />
      <Icon name="Abacus" x={740} y={880} size={320} at={14} />
      <Center top={1120}><Stamp text="COUNT, NOT MEASURE" at={30} bg="#3a7bff" size={70} rotate={-3} /></Center>
    </Camera>
    <Head text="They don't *measure* time. They *count* it!" size={78} />
    <Confetti at={32} x={540} y={900} n={70} seed="he" />
  </Bg>
);
export const HandsV2: React.FC = () => (
  <Short beats={[
    { render: () => <HandsHook /> },
    { cue: "hour", tx: "iris", render: (d) => <HandsHour dur={d} /> },
    { cue: "tube", tx: "push", render: () => <HandsTube /> },
    { cue: "reduce", tx: "cube", render: (d) => <HandsReduce dur={d} /> },
    { cue: "end", tx: "flip", render: () => <HandsEnd /> },
  ]} />
);

// ================================================================ B-short-hold: approved isn't paid
const HoldHook = () => (
  <Bg pal="grape" seed={41}>
    <Camera shakeAt={[8, 40]} push={[0, 80, 1.0, 1.06]}>
      <Icon name="Credit card" x={540} y={700} size={380} at={0} rotate={-12} />
      <Center top={920}><Stamp text="APPROVED!" at={8} bg="#00c271" size={100} rotate={-6} /></Center>
      <Center top={1110}><Stamp text="£0 PAID" at={40} bg="#ff2e63" size={90} rotate={4} /></Center>
    </Camera>
    <Head text="Approved… but *nobody* is paid yet" size={78} />
    <Emo name="eyes" x={880} y={640} size={160} at={44} />
  </Bg>
);
const HoldHold = () => (
  <Bg pal="night" seed={42} tag>
    <Camera push={[0, 90, 1.08, 1.0]}>
      <Icon name="Money bag" x={540} y={860} size={420} at={0} />
      <Icon name="Locked" x={720} y={1000} size={200} at={14} glow="#ffe14d" float={4} />
      <Center top={560}><Stamp text="ON HOLD" at={12} bg="#ff8a00" size={110} rotate={-4} /></Center>
      <Center top={1200}><Chip text="shows as PENDING" at={24} icon={<Fluent name="Hourglass not done" size={56} />} /></Center>
    </Camera>
  </Bg>
);
const HoldClear = ({ dur }: { dur: number }) => {
  const f = useT();
  const t = interpolate(f, [10, Math.min(dur - 6, 90)], [0, 1], clamp);
  return (
    <Bg pal="mint" seed={43} tag>
      <Camera drift={6}>
        <Steps x={150} y={520} gap={230} items={[
          { label: "Café's payment co.", at: 4, icon: <Fluent name="Office building" size={80} /> },
          { label: "Card network", at: 30, icon: <Fluent name="Globe with meridians" size={80} /> },
          { label: "Your bank", at: 56, icon: <Fluent name="Bank" size={80} /> },
        ]} />
        <div style={{ position: "absolute", left: 160 + 14, top: 540 + t * 460 }}><Fluent name="Receipt" size={90} glow="#fff" /></div>
        <Pop at={60} style={{ position: "absolute", left: 640, top: 1180 }}><Chip text="CLEARING" bg="#ffe14d" size={48} /></Pop>
        <Icon name="Spiral calendar" x={900} y={400} size={130} at={18} />
      </Camera>
      <Head text="Later: the *final details*" size={80} top={240} />
    </Bg>
  );
};
const HoldSettle = () => {
  const f = useT();
  return (
    <Bg pal="ocean" seed={44} tag>
      <Camera push={[0, 90, 1.0, 1.05]}>
        <Icon name="Bank" x={250} y={760} size={260} at={0} from="left" />
        <Icon name="Bank" x={830} y={760} size={260} at={6} from="right" seed={3} />
        <Flow d="M 330 760 C 480 640, 600 640, 750 760" at={12} n={8} color={YELLOW} size={22} w={W} h={H} />
        <Icon name="Money with wings" x={540} y={620} size={170} at={14} />
        <Icon name="Hot beverage" x={330} y={1040} size={220} at={30} />
        <Pop at={40} style={{ position: "absolute", left: 470, top: 1005 }}><Chip text="paid, minus fees" size={44} /></Pop>
      </Camera>
      <Head text="*Settlement:* money really moves" size={80} />
      <Center top={1220}><Stamp text="SETTLED" at={24} bg="#00c271" size={70} rotate={-3} /></Center>
      {f < 0 && null}
    </Bg>
  );
};
const HoldWhen = () => (
  <Bg pal="sunset" seed={45}>
    <Camera push={[0, 90, 1.08, 1.0]}>
      <Icon name="Calendar" x={360} y={860} size={300} at={0} />
      <Icon name="Hot beverage" x={760} y={860} size={260} at={10} seed={2} />
      <Center top={1120}><Chip text="next working day… or a few days" at={16} size={42} /></Center>
      <Center top={1210}><Chip text="depends on the café's contract" at={30} size={40} /></Center>
    </Camera>
    <Head text="When does the café get it?" size={80} />
  </Bg>
);
const HoldEnd = () => (
  <Bg pal="berry" seed={46}>
    <Camera shakeAt={[6, 30]}>
      <Center top={620}><Stamp text="APPROVED = PROMISED" at={6} bg="#3a7bff" size={74} rotate={-4} /></Center>
      <Center top={880}><Stamp text="PAID = LATER" at={30} bg="#00c271" size={96} rotate={3} /></Center>
      <Icon name="Hourglass done" x={540} y={1170} size={150} at={36} />
    </Camera>
    <Confetti at={32} x={540} y={900} n={80} seed="he2" />
    <Emo name="wink" x={880} y={420} size={150} at={20} />
  </Bg>
);
export const HoldV2: React.FC = () => (
  <Short beats={[
    { render: () => <HoldHook /> },
    { cue: "hold", tx: "iris", render: () => <HoldHold /> },
    { cue: "clear", tx: "slide-up", render: (d) => <HoldClear dur={d} /> },
    { cue: "settle", tx: "cube", render: () => <HoldSettle /> },
    { cue: "when", tx: "push", render: () => <HoldWhen /> },
    { cue: "end", tx: "flip", render: () => <HoldEnd /> },
  ]} />
);

// ================================================================ B-short-token: your phone doesn't send your card number
const HEX = "0123456789ABCDEF";
const Scramble: React.FC<{ code: string; lock: number; size?: number }> = ({ code, lock, size = 60 }) => {
  const f = useT();
  const shown = code.split("").map((ch, i) => (ch === " " ? " " : f >= lock + i * 1.5 ? ch : HEX[Math.floor(random(`t${i}-${Math.floor(f / 2)}`) * 16)])).join("");
  return <div style={{ fontFamily: "monospace", fontWeight: 900, fontSize: size, color: f >= lock + code.length * 1.5 ? YELLOW : "#fff", letterSpacing: "0.06em",
    textShadow: "0 0 24px rgba(0,255,255,0.6), 0 6px 0 rgba(0,0,0,0.35)", textAlign: "center" }}>{shown}</div>;
};
const TokenHook = () => (
  <Bg pal="grape" seed={51}>
    <Camera shakeAt={[30]} push={[0, 80, 1.0, 1.06]}>
      <Icon name="Mobile phone" x={540} y={820} size={440} at={0} />
      <Rings x={540} y={820} at={6} max={420} every={16} color="#9ff7ff" />
      <Center top={1060}><Stamp text="STAND-IN!" at={30} bg="#ff8a00" size={110} rotate={-5} /></Center>
    </Camera>
    <Head text="Your phone keeps your *card number* secret" size={76} />
    <Emo name="wink" x={170} y={620} size={160} at={34} />
  </Bg>
);
const TokenToken = () => (
  <Bg pal="night" seed={52} tag>
    <Camera push={[0, 100, 1.08, 1.0]}>
      <Icon name="Mobile phone" x={380} y={820} size={360} at={0} />
      <Icon name="Shield" x={720} y={760} size={240} at={12} glow="#7df9ff" />
      <Icon name="Key" x={760} y={980} size={150} at={22} rotate={20} />
      <Center top={1100}><Chip text="token: made for this one device" at={16} size={42} /></Center>
      <Center top={1190}><Chip text="iPhone: kept in a security chip (Apple)" at={36} size={36} /></Center>
    </Camera>
    <Head text="It holds a *token*" />
  </Bg>
);
const TokenCrypt = () => (
  <Bg pal="ocean" seed={53}>
    <Camera push={[0, 60, 1.1, 1.0]} shakeAt={[50]}>
      <Icon name="Locked with key" x={540} y={760} size={330} at={0} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 1000 }}><Scramble code="9C41 E07B 55D2" lock={24} /></div>
      <Center top={1110}><Chip text="+ a one-time code, every payment" at={50} size={42} /></Center>
    </Camera>
    <Head text="Plus a *fresh code* each time" size={80} />
  </Bg>
);
const TokenMap = ({ dur }: { dur: number }) => {
  const f = useT();
  const t = interpolate(f, [8, Math.min(dur - 8, 80)], [0, 1], clamp);
  return (
    <Bg pal="mint" seed={54} tag>
      <Camera drift={6}>
        <Steps x={150} y={520} gap={230} items={[
          { label: "Token", at: 2, icon: <Fluent name="Mobile phone" size={80} /> },
          { label: "Token service", at: 26, icon: <Fluent name="Gear" size={80} />, color: "#3a7bff" },
          { label: "Real number", at: 50, icon: <Fluent name="Credit card" size={80} />, color: "#ff8a00" },
        ]} />
        <div style={{ position: "absolute", left: 174, top: 540 + t * 460 }}><Fluent name="Envelope" size={90} glow="#fff" /></div>
        <Icon name="Bank" x={900} y={1100} size={170} at={56} />
        <Pop at={60} style={{ position: "absolute", left: 560, top: 1210 }}><Chip text="just for your bank" size={42} /></Pop>
      </Camera>
      <Head text="Swapped back *only for your bank*" size={78} top={240} />
    </Bg>
  );
};
const TokenLost = () => (
  <Bg pal="berry" seed={55}>
    <Camera shakeAt={[16, 44]}>
      <Icon name="Mobile phone off" x={330} y={800} size={300} at={0} />
      <Center top={980}><div style={{ marginRight: 400 }}><Stamp text="CANCELLED" at={16} bg="#ff2e63" size={64} rotate={-6} /></div></Center>
      <Icon name="Credit card" x={770} y={800} size={300} at={30} seed={2} />
      <Icon name="Check mark button" x={880} y={1010} size={150} at={44} />
    </Camera>
    <Head text="Lost phone? Cancel the *token*" size={80} />
    <Center top={1200}><Chip text="your card keeps working" at={46} size={44} /></Center>
    <Confetti at={44} x={760} y={900} n={60} seed="tl" />
  </Bg>
);
export const TokenV2: React.FC = () => (
  <Short beats={[
    { render: () => <TokenHook /> },
    { cue: "token", tx: "iris", render: () => <TokenToken /> },
    { cue: "crypt", tx: "cube", render: () => <TokenCrypt /> },
    { cue: "map", tx: "slide-up", render: (d) => <TokenMap dur={d} /> },
    { cue: "lost", tx: "flip", render: () => <TokenLost /> },
  ]} />
);

// ================================================================ C-short-what: what counts as a microplastic
const Specks: React.FC<{ x: number; y: number; r: number; n: number; size: number; seed: string; color?: string }> = ({ x, y, r, n, size, seed, color = "#fff" }) => {
  const f = useT();
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const a = random(`${seed}a${i}`) * Math.PI * 2, d = Math.sqrt(random(`${seed}d${i}`)) * r;
        const px = x + Math.cos(a) * d + Math.sin(f / 20 + i) * 6, py = y + Math.sin(a) * d + Math.cos(f / 23 + i) * 6;
        const s = size * (0.5 + random(`${seed}s${i}`));
        return <div key={i} style={{ position: "absolute", left: px - s / 2, top: py - s / 2, width: s, height: s, borderRadius: s * 0.3,
          background: color, transform: `rotate(${i * 37 + f}deg)`, boxShadow: `0 0 ${s}px rgba(255,255,255,0.6)` }} />;
      })}
    </>
  );
};
const WhatHook = () => {
  // optional props: hook_headline (restates the spoken hook). Optional cues keep the long hook beat moving every ~2 s:
  // [[who]] (a second ruler swings in + "?!" emoji: whose ruler?), [[mm]] (the "UNDER 5 MM" stamp lands on the words).
  const sc = useScene();
  const cold = useColdOpen();
  const mm = useCue("mm", 1.0) + cold;
  const whoCue = useCue("who") + cold;
  const who = sc.cues["who"] !== undefined ? whoCue : -1;
  return (
    <Bg pal="ocean" seed={61}>
      <Camera push={[0, 90, 1.0, 1.06]} shakeAt={who >= 0 ? [who, mm] : [mm]}>
        <Icon name="Straight ruler" x={540} y={760} size={360} at={0} rotate={-20} />
        {who >= 0 && <Icon name="Straight ruler" x={820} y={600} size={230} at={who} from="right" rotate={70} seed={3} />}
        {who >= 0 && <Emo name="thinking" x={250} y={560} size={160} at={who + 8} />}
        <Center top={980}><Stamp text="UNDER 5 MM" at={mm} bg="#ff2e63" size={100} rotate={-4} /></Center>
        <Icon name="Droplet" x={190} y={1150} size={160} at={14} />
      </Camera>
      <Head text={sc.props?.hook_headline ?? "What *counts* as a microplastic?"} size={80} />
    </Bg>
  );
};
const WhatSmall = () => {
  const f = useT();
  const z = interpolate(f, [0, 60], [1, 2.2], clamp);
  return (
    <Bg pal="night" seed={62} tag>
      <Camera drift={6}>
        <Icon name="Microscope" x={230} y={1090} size={240} at={0} />
        <div style={{ position: "absolute", left: 360, top: 520, width: 600, height: 600, borderRadius: 300, overflow: "hidden", border: "10px solid #fff",
          background: "radial-gradient(circle, #1b3a8a, #0b1640)", boxShadow: "0 0 60px rgba(125,249,255,0.6)" }}>
          <div style={{ position: "absolute", inset: 0, transform: `scale(${z})` }}>
            <Specks x={300} y={300} r={240} n={34} size={18} seed="ws" color="#b8f3ff" />
          </div>
        </div>
      </Camera>
      <Head text="Many are *thousandths* of a mm" size={80} />
    </Bg>
  );
};
const WhatNano = () => (
  <Bg pal="grape" seed={63} tag>
    <Camera push={[0, 90, 1.08, 1.0]}>
      <SizeRuler y={880} marks={[{ at: -6, label: "nano: below ~1 µm", color: "#ff2e63", frame: 10, up: true }]} />
      <Specks x={760} y={1150} r={120} n={40} size={6} seed="wn" />
      <Center top={1180}><div style={{ marginRight: 300 }}><Chip text="some draw the line lower" at={30} size={40} /></div></Center>
    </Camera>
    <Head text="The tiniest: *nanoplastics*" />
    <Emo name="wow" x={880} y={620} size={150} at={18} />
  </Bg>
);
const WhatRulers = ({ dur }: { dur: number }) => {
  // optional cues [[ca]], [[eu]], [[same]] time the marks, chips and stamp to the voice (beat-local frames); without
  // them the v2 fixed timings apply. Camera punch-ins on each keep this long beat changing every few seconds.
  const sc = useScene();
  const { fps } = useVideoConfig();
  const at = (name: string, fallback: number) =>
    sc.cues[name] !== undefined && sc.cues["rulers"] !== undefined ? Math.max(0, Math.round((sc.cues[name] - sc.cues["rulers"]) * fps)) : fallback;
  const ca = at("ca", 30), eu = at("eu", 70), same = at("same", Math.round(dur * 0.75));
  return (
    <Bg pal="sunset" seed={64} tag>
      <Camera push={[0, dur, 1.0, 1.04]} shakeAt={[ca, eu, same]}>
        <SizeRuler y={850} fill={1} marks={[
          { at: -9, label: "1 nm", color: "#3a7bff", frame: ca, up: true },
          { at: -4.7, label: "20 µm", color: "#ff2e63", frame: eu, up: false },
        ]} />
        <Center top={990}><Chip text="California → down to 1 nm" at={ca} size={50} bg="#cfe0ff" /></Center>
        <Center top={1085}><Chip text="EU method → from 20 µm" at={eu} size={50} bg="#ffd0dc" /></Center>
        <Center top={1185}><Stamp text="DIFFERENT RULERS!" at={same} bg="#00c271" size={70} rotate={-4} /></Center>
      </Camera>
      <Head text="There's *no single ruler*" />
    </Bg>
  );
};
const WhatEnd = () => (
  <Bg pal="mint" seed={65}>
    <Camera push={[0, 90, 1.08, 1.0]}>
      <Icon name="Magnifying glass tilted left" x={420} y={840} size={360} at={0} />
      <Icon name="Exclamation question mark" x={760} y={800} size={260} at={14} />
    </Camera>
    <Head text="Always ask: counted down to *what size?*" size={78} />
    <Sparkles x={540} y={840} r={380} n={14} color={YELLOW} seed="we" />
  </Bg>
);
export const WhatV2: React.FC = () => (
  <Short beats={[
    { render: () => <WhatHook /> },
    { cue: "small", tx: "iris", render: () => <WhatSmall /> },
    { cue: "nano", tx: "push", render: () => <WhatNano /> },
    { cue: "rulers", tx: "cube", render: (d) => <WhatRulers dur={d} /> },
    { cue: "end", tx: "flip", render: () => <WhatEnd /> },
  ]} />
);

// ================================================================ C-short-detect: finding plastic you can't see
const DetectHook = ({ dur }: { dur: number }) => {
  // optional: hook_headline prop (restates the spoken question hook) shown until the [[filter]] cue, where the
  // "Step one" headline takes over; [[litres]] lands the counter on the spoken number. Without them: v2 behaviour.
  const sc = useScene();
  const cold = useColdOpen();
  const hook = sc.props?.hook_headline as string | undefined;
  const filtCue = useCue("filter") + cold;
  const litresCue = useCue("litres") + cold;
  const filt = hook && sc.cues["filter"] !== undefined ? filtCue : 0;
  const litres = sc.cues["litres"] !== undefined ? litresCue : 10;
  return (
    <Bg pal="ocean" seed={71}>
      <Camera push={[0, dur, 1.0, 1.06]} shakeAt={filt > 0 ? [filt, litres] : []}>
        <Icon name="Water wave" x={540} y={680} size={300} at={0} />
        {hook && <Icon name="Magnifying glass tilted left" x={850} y={560} size={170} at={0} seed={4} out={filt > 0 ? filt : undefined} />}
        {/* filter funnel */}
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          <path d="M 330 840 L 750 840 L 590 1020 L 590 1100 L 490 1100 L 490 1020 Z" fill="rgba(255,255,255,0.25)" stroke="#fff" strokeWidth={8} strokeLinejoin="round" />
          <line x1={360} y1={880} x2={720} y2={880} stroke="#ffe14d" strokeWidth={6} strokeDasharray="10 10" />
        </svg>
        <Flow d="M 540 780 L 540 1180" at={filt + 6} n={10} color="#9fe6ff" size={18} w={W} h={H} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 1130 }}><Counter to={1000} at={litres} dur={40} prefix="≥ " suffix=" litres" size={90} /></div>
      </Camera>
      {filt > 0 && <Head text={hook!} at={0} size={84} out={filt - 8} />}
      <Head text="Step one: filter *loads* of water" size={80} at={filt + 3} />
    </Bg>
  );
};
const DetectLook = () => (
  <Bg pal="night" seed={72} tag>
    <Camera push={[0, 90, 1.06, 1.0]}>
      <Icon name="Microscope" x={200} y={700} size={240} at={0} />
      {["plastic?", "sand?", "cotton?"].map((t, i) => (
        <Pop key={t} at={8 + i * 8} style={{ position: "absolute", left: 360 + i * 230, top: 760 - (i % 2) * 60 }}>
          <div style={{ width: 150, height: 120, borderRadius: "48% 52% 40% 60%", background: "#d9dcef", boxShadow: "0 0 40px rgba(255,255,255,0.4)", margin: "0 auto" }} />
          <div style={{ marginTop: 16, textAlign: "center" }}><Chip text={t} size={36} /></div>
        </Pop>
      ))}
      <Icon name="Flashlight" x={540} y={1130} size={200} at={36} rotate={-30} />
    </Camera>
    <Head text="Under a microscope they *look alike*" size={78} />
  </Bg>
);
const DetectSpec = () => (
  <Bg pal="grape" seed={73} tag>
    <Camera push={[0, 90, 1.0, 1.05]}>
      <Spectrum x={140} y={620} w={800} h={420} at={6} peaks={[[0.18, 0.55, 0.02], [0.42, 0.8, 0.025], [0.47, 0.35, 0.015], [0.72, 0.6, 0.03]]} />
      <Center top={1140}><Chip text="a chemical fingerprint" at={40} icon={<Fluent name="Rainbow" size={56} />} /></Center>
    </Camera>
    <Head text="Each plastic has its own *pattern*" size={80} />
  </Bg>
);
const DetectBlank = () => (
  <Bg pal="sunset" seed={74} tag>
    <Camera push={[0, 90, 1.06, 1.0]}>
      <Icon name="T-shirt" x={300} y={800} size={300} at={0} />
      <Flow d="M 380 760 C 520 700, 640 760, 760 880" at={10} n={9} color="#fff" size={10} w={W} h={H} />
      <Icon name="Test tube" x={790} y={920} size={260} at={18} />
      <Center top={1120}><Stamp text="BLANK SAMPLE" at={26} bg="#3a7bff" size={76} rotate={-4} /></Center>
    </Camera>
    <Head text="Labs shed fibres too!" />
  </Bg>
);
const DetectEnd = () => (
  <Bg pal="mint" seed={75}>
    <Camera push={[0, 80, 1.08, 1.0]} shakeAt={[16]}>
      <Icon name="Potable water" x={540} y={820} size={360} at={0} />
      <Icon name="Check mark button" x={800} y={1000} size={190} at={16} />
    </Camera>
    <Head text="Only *then* do they know what's in it" size={78} />
    <Confetti at={18} x={540} y={900} n={60} seed="de" />
  </Bg>
);
export const DetectV2: React.FC = () => (
  <Short beats={[
    { render: (d) => <DetectHook dur={d} /> },
    { cue: "look", tx: "iris", render: () => <DetectLook /> },
    { cue: "spec", tx: "cube", render: () => <DetectSpec /> },
    { cue: "blank", tx: "push", render: () => <DetectBlank /> },
    { cue: "end", tx: "flip", render: () => <DetectEnd /> },
  ]} />
);

// ================================================================ C-short-differ: why the numbers differ so much
const DifferHook = ({ dur }: { dur: number }) => {
  // optional (v4): hook_headline prop + [[one]] cue: a "1 vs 240,000" face-off (the spoken hook) holds until [[one]],
  // then the study-one layout plays; [[uk]] lands the British-works chip on the spoken words. Without them: v2/v3.
  const sc = useScene();
  const cold = useColdOpen();
  const hook = sc.props?.hook_headline as string | undefined;
  const oneCue = useCue("one") + cold;
  const ukCue = useCue("uk") + cold;
  const litresCue = useCue("litres") + cold;
  const one = hook && sc.cues["one"] !== undefined ? oneCue : 0;
  const uk = sc.cues["uk"] !== undefined ? ukCue : one + 30;
  const litres = one > 0 && sc.cues["litres"] !== undefined ? litresCue : -1;
  const big = { fontFamily: display, fontWeight: 900, color: "#fff", textAlign: "center" as const, lineHeight: 1, textShadow: "0 8px 0 rgba(0,0,0,0.3)" };
  return (
    <Bg pal="ocean" seed={81}>
      {one > 0 && (
        <Pop at={0} out={one - 6} style={{ position: "absolute", left: 0, top: 0, width: W, height: H }}>
          <Icon name="Potable water" x={270} y={720} size={230} at={0} />
          <Bottle x={810} y={730} h={330} />
          <div style={{ ...big, position: "absolute", left: 40, width: 460, top: 930, fontSize: 130 }}>≈ 1</div>
          <div style={{ ...big, position: "absolute", left: 560, width: 500, top: 950, fontSize: 86, color: YELLOW }}>≈ 240,000</div>
          <div style={{ position: "absolute", left: 40, width: 460, top: 1080, textAlign: "center" }}><Chip text="per 10,000 litres" at={0} size={36} /></div>
          <div style={{ position: "absolute", left: 560, width: 500, top: 1080, textAlign: "center" }}><Chip text="per litre" at={0} size={36} /></div>
          <Center top={760}><Stamp text="VS" at={0} size={90} rotate={-6} /></Center>
          <Emo name="thinking" x={540} y={1260} size={140} at={0} />
        </Pop>
      )}
      <Camera push={[0, Math.max(dur, 120), 1.0, 1.05]} shakeAt={one > 0 ? (litres >= 0 ? [one, litres, uk] : [one, uk]) : []}>
        <Icon name="Potable water" x={540} y={700} size={300} at={one} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 900 }}><Counter to={1} at={one + 8} dur={10} prefix="≈ " size={150} /></div>
        {litres >= 0 ? (
          <>
            <Center top={1080}><Chip text="particle over 25 µm" at={one + 18} size={44} /></Center>
            <div style={{ position: "absolute", left: 0, right: 0, top: 410, textAlign: "center" }}><Stamp text="per 10,000 LITRES" at={litres} size={64} rotate={-4} bg="#3a7bff" /></div>
          </>
        ) : <Center top={1080}><Chip text="particle (over 25 µm) per 10,000 litres" at={one + 18} size={38} /></Center>}
        <Center top={1170}><Chip text="treated water, British works" at={one > 0 ? uk : 30} size={36} bg="#ffe14d" /></Center>
      </Camera>
      {one > 0 && <Head text={hook!} at={0} size={84} out={one - 8} />}
      <Head text="Study one: *almost nothing*" size={80} at={one + 3} />
    </Bg>
  );
};
const DifferBottle = () => (
  <Bg pal="berry" seed={82}>
    <Camera push={[0, 90, 1.08, 1.0]} shakeAt={[40]}>
      <Bottle x={250} y={860} h={460} />
      <div style={{ position: "absolute", left: 380, right: 20, top: 700 }}><Counter to={240000} at={8} dur={34} prefix="≈ " size={104} /></div>
      <div style={{ position: "absolute", left: 380, right: 20, top: 830, textAlign: "center" }}><Chip text="per LITRE" at={30} size={50} /></div>
      <div style={{ position: "absolute", left: 380, right: 20, top: 950, textAlign: "center" }}><Chip text="bottled water, 3 US brands" at={40} size={36} bg="#ffe14d" /></div>
    </Camera>
    <Head text="Study two: *whoa!*" />
    <Emo name="mindblown" x={830} y={1150} size={170} at={42} />
  </Bg>
);
const DifferWhy = ({ dur }: { dur: number }) => {
  // optional (v4) beat-local cues [[limit]] [[nano]] [[blanks]] land the chip, the nano stamp and the blanks chip on the
  // spoken words (with camera punches) so the long beat changes every ~2-3 s. Without them: v2/v3 timings.
  const f = useT();
  const sc = useScene();
  const { fps } = useVideoConfig();
  const at = (name: string, fallback: number) =>
    sc.cues[name] !== undefined && sc.cues["why"] !== undefined ? Math.max(0, Math.round((sc.cues[name] - sc.cues["why"]) * fps)) : fallback;
  const limit = at("limit", 60), nano = at("nano", -1), blanks = at("blanks", Math.round(dur * 0.62));
  const bars = [0.08, 0.16, 0.34, 0.62, 1];
  const labels = ["100 µm", "25 µm", "10 µm", "1 µm", "nano"];
  return (
    <Bg pal="grape" seed={83} tag>
      <Camera push={[0, dur, 1.0, 1.04]} shakeAt={nano >= 0 ? [limit, nano, blanks] : []}>
        <div style={{ position: "absolute", left: 120, top: 560, width: 840, height: 560, display: "flex", alignItems: "flex-end", gap: 30 }}>
          {bars.map((b, i) => {
            const p = interpolate(f, [8 + i * 10, 22 + i * 10], [0, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
            return (
              <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end", height: "100%" }}>
                <div style={{ width: "100%", height: `${b * p * 100}%`, borderRadius: "22px 22px 6px 6px", background: i === 4 ? "#ff2e63" : "#ffe14d",
                  boxShadow: "0 10px 20px rgba(0,0,0,0.3)" }} />
                <div style={{ marginTop: 14, fontFamily: display, fontWeight: 900, fontSize: 30, color: "#fff", whiteSpace: "nowrap" }}>{labels[i]}</div>
              </div>
            );
          })}
        </div>
        <Center top={1180}><Chip text="lower size limit ➜ bigger count" at={limit} size={42} /></Center>
        {nano >= 0 && <div style={{ position: "absolute", left: 760, top: 440 }}><Stamp text="NANO!" at={nano} size={64} rotate={6} /></div>}
        <Icon name="Balance scale" x={nano >= 0 ? 950 : 900} y={nano >= 0 ? 1250 : 480} size={130} at={nano >= 0 ? blanks : Math.round(dur * 0.6)} />
      </Camera>
      <Head text="Smaller bits are *far* more common" size={78} />
      <div style={{ position: "absolute", left: 40, top: 470 }}><Chip text="blanks challenged… and defended" at={blanks} size={34} /></div>
      <Illustrative />
    </Bg>
  );
};
const Illustrative = () => (
  <div style={{ position: "absolute", left: 40, top: 1140 - 0, fontFamily: display, fontSize: 24, color: "rgba(255,255,255,0.8)" }}>shape only, not to scale</div>
);
const DifferEnd = () => {
  // optional (v4) beat-local cue [[loop]]: the spoken loop line gets the "≈1 or ≈240,000?" stamp and a punch.
  const sc = useScene();
  const { fps } = useVideoConfig();
  const loop = sc.cues["loop"] !== undefined && sc.cues["end"] !== undefined ? Math.max(0, Math.round((sc.cues["loop"] - sc.cues["end"]) * fps)) : -1;
  return (
  <Bg pal="mint" seed={84}>
    <Camera push={[0, 80, 1.06, 1.0]} shakeAt={loop >= 0 ? [loop] : []}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 560, display: "flex", flexDirection: "column", alignItems: "center", gap: 40 }}>
        {[{ t: "What water?", i: "Droplet" as const }, { t: "What size?", i: "Straight ruler" as const }, { t: "How counted?", i: "Microscope" as const }].map((q, k) => (
          <Pop key={q.t} at={6 + k * 14} from="right"><Chip text={q.t} size={64} icon={<Fluent name={q.i} size={80} />} /></Pop>
        ))}
      </div>
    </Camera>
    {loop >= 0 && <div style={{ position: "absolute", left: 0, right: 0, top: 1130, textAlign: "center" }}><Stamp text="≈1 or ≈240,000?" at={loop} size={76} rotate={-4} /></div>}
    <Head text="Ask *three* things" />
    <Emo name="lightbulb" x={loop >= 0 ? 950 : 880} y={loop >= 0 ? 1020 : 1160} size={150} at={48} />
  </Bg>
  );
};
export const DifferV2: React.FC = () => (
  <Short beats={[
    { render: (d) => <DifferHook dur={d} /> },
    { cue: "bottle", tx: "push", render: () => <DifferBottle /> },
    { cue: "why", tx: "cube", render: (d) => <DifferWhy dur={d} /> },
    { cue: "end", tx: "flip", render: () => <DifferEnd /> },
  ]} />
);

// ================================================================ D-short-padlock (trend Short, 2026-W50): the maths lock behind the padlock
// Cues: [[https]] [[stranger]] [[mix]] [[combine]] [[hard]] (optional micro-beat) [[news]] [[pq]] [[end]].
// The key-agreement scenes are a paint-mixing picture of Diffie-Hellman: ILLUSTRATIVE.
const Blob: React.FC<{ x: number; y: number; r: number; color: string; at: number; label?: string }> = ({ x, y, r, color, at, label }) => {
  const f = useT();
  const s = interpolate(f, [at, at + 10], [0, 1], { ...clamp, easing: (t) => 1 - Math.pow(1 - t, 3) });
  const wob = 1 + Math.sin((f - at) / 7) * 0.03;
  return (
    <div style={{ position: "absolute", left: x - r, top: y - r, width: r * 2, height: r * 2, transform: `scale(${s * wob})` }}>
      <div style={{ width: "100%", height: "100%", borderRadius: "46% 54% 50% 50%", background: `radial-gradient(circle at 35% 30%, #fff8, ${color} 45%)`,
        boxShadow: `0 0 40px ${color}`, border: "6px solid #fff" }} />
      {label && <div style={{ position: "absolute", left: -60, right: -60, top: r * 2 + 10, textAlign: "center", fontFamily: display, fontWeight: 900,
        fontSize: 38, color: "#fff", textShadow: "0 4px 0 rgba(0,0,0,0.35)" }}>{label}</div>}
    </div>
  );
};
const Travel: React.FC<{ from: [number, number]; to: [number, number]; at: number; len?: number; children: React.ReactNode }> = ({ from, to, at, len = 24, children }) => {
  const f = useT();
  const t = interpolate(f, [at, at + len], [0, 1], { ...clamp, easing: (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2) });
  if (f < at) return null;
  return <div style={{ position: "absolute", left: from[0] + (to[0] - from[0]) * t, top: from[1] + (to[1] - from[1]) * t - Math.sin(t * Math.PI) * 120 }}>{children}</div>;
};
const PadHook = () => {
  const sc = useScene();
  return (
    <Bg pal="night" seed={81}>
      <Camera push={[0, 90, 1.0, 1.08]} shakeAt={[26]}>
        <Icon name="Locked" x={540} y={800} size={460} at={0} glow="#7df9ff" />
        <Rings x={540} y={800} at={4} max={460} every={18} color="#9ff7ff" />
        <Icon name="Abacus" x={200} y={1100} size={170} at={10} rotate={-12} />
        <Icon name="Input numbers" x={880} y={1080} size={170} at={16} rotate={12} seed={2} />
        <Center top={1070}><Stamp text="MATHS LOCK!" at={26} bg="#ff2e63" size={96} rotate={-4} /></Center>
      </Camera>
      <Head text={sc.props?.hook_headline ?? "This padlock hides a *maths lock*"} size={80} />
    </Bg>
  );
};
const PadHttps = () => (
  <Bg pal="ocean" seed={82}>
    <Camera push={[0, 70, 1.08, 1.0]}>
      <div style={{ position: "absolute", left: 90, right: 90, top: 640, height: 150, borderRadius: 75, background: "#fff", boxShadow: "0 14px 0 rgba(0,0,0,0.25)",
        display: "flex", alignItems: "center", paddingLeft: 40, gap: 26 }}>
        <Pop at={4}><Fluent name="Locked" size={100} /></Pop>
        <div style={{ fontFamily: "monospace", fontWeight: 900, fontSize: 56, color: "#1b2a6b" }}>https://</div>
      </div>
      <Icon name="Globe with meridians" x={800} y={1040} size={250} at={10} />
      <Icon name="Mobile phone" x={280} y={1040} size={250} at={6} seed={3} />
      <Flow d="M 340 1040 C 480 920, 640 920, 760 1040" w={1080} h={1920} at={14} color="#ffe14d" />
      <Center top={1200}><Chip text="encrypted connection" at={18} size={48} /></Center>
    </Camera>
    <Head text="Your connection is *in code*" />
  </Bg>
);
const PadStranger = () => (
  <Bg pal="grape" seed={83}>
    <Camera shakeAt={[30]}>
      <Icon name="Mobile phone" x={230} y={820} size={260} at={0} />
      <Icon name="Globe with meridians" x={850} y={820} size={260} at={4} />
      <Icon name="Key" x={540} y={700} size={200} at={12} rotate={-20} />
      <Emo name="eyes" x={540} y={1060} size={220} at={26} />
      <Center top={1190}><Chip text="anyone could be listening" at={30} size={46} /></Center>
    </Camera>
    <Head text="Agree a *secret key*... in public?" size={78} />
    <Emo name="thinking" x={170} y={1130} size={150} at={36} />
  </Bg>
);
const PadMix = () => (
  <Bg pal="mint" seed={84} tag>
    <Camera push={[0, 90, 1.06, 1.0]}>
      <Blob x={260} y={700} r={110} color="#ff2e63" at={2} label="your secret" />
      <Blob x={820} y={700} r={110} color="#3a7bff" at={8} label="their secret" />
      <Blob x={260} y={1060} r={90} color="#b05cff" at={22} label="public" />
      <Blob x={820} y={1060} r={90} color="#00b3a6" at={28} label="public" />
      <Travel from={[170, 1000]} to={[730, 1000]} at={40}><Fluent name="Envelope" size={100} /></Travel>
      <Travel from={[730, 1000]} to={[170, 1000]} at={46}><Fluent name="Envelope" size={100} /></Travel>
    </Camera>
    <Head text="Keep a secret. *Send only a public mix*" size={74} />
  </Bg>
);
const PadCombine = ({ dur }: { dur: number }) => {
  const sc = useScene();
  const { fps } = useVideoConfig();
  const hard = sc.cues["hard"] !== undefined && sc.cues["combine"] !== undefined ? Math.max(0, Math.round((sc.cues["hard"] - sc.cues["combine"]) * fps)) : Math.round(dur * 0.55);
  return (
    <Bg pal="sunset" seed={85} tag>
      <Camera push={[0, dur, 1.0, 1.05]} shakeAt={[30, hard]}>
        <Blob x={260} y={720} r={120} color="#7a3cff" at={4} label="same key" />
        <Blob x={820} y={720} r={120} color="#7a3cff" at={12} label="same key" />
        <Center top={930}><Stamp text="MATCH!" at={26} bg="#00c271" size={90} rotate={-4} /></Center>
        <Icon name="Locked with key" x={540} y={1150} size={200} at={30} />
        <Icon name="Exploding head" x={540} y={760} size={170} at={hard} />
        <Center top={520}><Chip text="eavesdropper: very hard maths" at={hard + 6} size={40} bg="#ffd0dc" /></Center>
      </Camera>
      <Head text="Both get the *same key*" />
    </Bg>
  );
};
const PadNews = () => {
  // optional cues [[some]] and [[threat]] (beat-local) land the chip and the qualifier stamp on the spoken words.
  const sc = useScene();
  const { fps } = useVideoConfig();
  const at = (name: string, fallback: number) =>
    sc.cues[name] !== undefined && sc.cues["news"] !== undefined ? Math.max(0, Math.round((sc.cues[name] - sc.cues["news"]) * fps)) : fallback;
  const some = at("some", 40), threat = at("threat", 90);
  return (
    <Bg pal="berry" seed={86}>
      <Camera push={[0, 80, 1.06, 1.0]} shakeAt={[20, some, threat]}>
        <Icon name="Robot" x={300} y={800} size={300} at={0} />
        <Icon name="Magnifying glass tilted left" x={760} y={780} size={260} at={10} rotate={-10} />
        <Center top={560}><Chip text="US agencies, 2 Dec 2026" at={8} size={42} /></Center>
        <Center top={1000}><Chip text="some cryptography in use" at={some} size={46} bg="#ffd0dc" /></Center>
        <Center top={1100}><Stamp text="NOT AN IMMEDIATE, WIDESPREAD THREAT" at={threat} bg="#3a7bff" size={40} rotate={-2} /></Center>
        <Icon name="Shield" x={900} y={1000} size={130} at={threat + 4} />
      </Camera>
      <Head text="AI firms found issues in *some* cryptography" size={70} />
    </Bg>
  );
};
const PadPq = () => (
  <Bg pal="night" seed={87}>
    <Camera push={[0, 90, 1.08, 1.0]}>
      <Icon name="Locked" x={330} y={820} size={260} at={0} />
      <Icon name="Shield" x={720} y={800} size={320} at={10} glow="#7df9ff" />
      <Sparkles x={720} y={800} r={220} n={16} />
      <Center top={1060}><Chip text="NIST ML-KEM (2024)" at={18} size={50} /></Center>
      <Center top={1150}><Chip text="built to resist future quantum computers" at={30} size={38} /></Center>
    </Camera>
    <Head text="New maths for the *locks*" />
  </Bg>
);
const PadEnd = () => (
  <Bg pal="grape" seed={88}>
    <Camera shakeAt={[24]}>
      <Icon name="Locked" x={540} y={800} size={440} at={0} glow="#ffe14d" />
      <Rings x={540} y={800} at={2} max={440} every={16} color="#ffe14d" />
      <Center top={1100}><Stamp text="MATHS LOCK!" at={20} bg="#ff2e63" size={96} rotate={-4} /></Center>
    </Camera>
    <Head text="It hides a *maths lock*" />
    <Confetti at={22} x={540} y={800} n={50} seed="pe" />
  </Bg>
);
export const PadlockV2: React.FC = () => (
  <Short beats={[
    { render: () => <PadHook /> },
    { cue: "https", tx: "iris", render: () => <PadHttps /> },
    { cue: "stranger", tx: "slide-up", render: () => <PadStranger /> },
    { cue: "mix", tx: "cube", render: () => <PadMix /> },
    { cue: "combine", tx: "push", render: (d) => <PadCombine dur={d} /> },
    { cue: "news", tx: "flip", render: () => <PadNews /> },
    { cue: "pq", tx: "iris", render: () => <PadPq /> },
    { cue: "end", tx: "cube", render: () => <PadEnd /> },
  ]} />
);
