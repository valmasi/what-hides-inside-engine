// Thumbnail stills (1280x720). Each shows something that is actually in the video; ≤ 4 words.
import React from "react";
import { AbsoluteFill } from "remotion";
import { color, font } from "./lib/theme";
import { Icon } from "./lib/ui";
import { Particles } from "./scenes/pilotC";
import { Balance, EscapeWheel, Gear, PalletFork, brass, spiralPath, steel } from "./lib/mech";

const Ground: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 60% 40%, #13204a 0%, ${color.ground} 70%)`, overflow: "hidden" }}>{children}</AbsoluteFill>
);
const Big: React.FC<{ children: React.ReactNode; c?: string; size?: number; style?: React.CSSProperties }> = ({ children, c = color.ink, size = 120, style }) => (
  <div style={{ fontFamily: font.display, fontWeight: 700, fontSize: size, lineHeight: 0.95, letterSpacing: "-0.03em", color: c, textShadow: "0 6px 30px rgba(0,0,0,.7)", ...style }}>{children}</div>
);
const CardArt: React.FC<{ x: number; y: number; w: number; rot: number }> = ({ x, y, w, rot }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: w * 0.63, borderRadius: w * 0.05, transform: `rotate(${rot}deg)`,
    background: "linear-gradient(135deg,#ffb347,#c86e28)", boxShadow: "0 30px 60px rgba(0,0,0,.6)" }}>
    <div style={{ position: "absolute", left: w * 0.12, top: w * 0.2, width: w * 0.16, height: w * 0.13, borderRadius: 8, background: "linear-gradient(135deg,#f6e3a1,#c9a44c)" }} />
  </div>
);
const Waves: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <svg style={{ position: "absolute", left: x - 200, top: y - 200 }} width={400} height={400}>
    {[60, 110, 160].map((r, i) => <circle key={r} cx={200} cy={200} r={r} fill="none" stroke={color.signal} strokeWidth={6} opacity={0.8 - i * 0.22} />)}
  </svg>
);

const B1: React.FC = () => (
  <Ground>
    <Waves x={930} y={330} />
    <CardArt x={720} y={200} w={420} rot={-12} />
    <div style={{ position: "absolute", left: 70, top: 150 }}>
      <Big size={140}>TAPPED.</Big>
      <Big size={140} c={color.ember}>NOT PAID.</Big>
    </div>
    <div style={{ position: "absolute", left: 76, bottom: 70, fontFamily: font.mono, fontSize: 34, color: color.signal }}>£0.00 moved… yet</div>
  </Ground>
);

const B2: React.FC = () => {
  const xs = [140, 400, 660, 920, 1160];
  const icons = ["card", "terminal", "server", "globe", "bank"] as const;
  const cs = [color.ember, color.signal, color.violet, "#7aa7ff", color.green];
  return (
    <Ground>
      <svg style={{ position: "absolute", left: 0, top: 0 }} width={1280} height={720}><path d="M 140 470 L 1160 470" stroke={color.signal} strokeWidth={6} strokeDasharray="18 14" /></svg>
      {xs.map((x, i) => (
        <div key={x} style={{ position: "absolute", left: x - 90, top: 380, width: 180, height: 180, borderRadius: 30, background: color.panel, border: `4px solid ${cs[i]}`, display: "flex", alignItems: "center", justifyContent: "center" }}>
          <Icon name={icons[i]} size={110} c={cs[i]} />
        </div>
      ))}
      <div style={{ position: "absolute", left: 70, top: 70 }}><Big size={130}>ONE TAP,</Big><Big size={130} c={color.signal}>FIVE STOPS</Big></div>
    </Ground>
  );
};

const B3: React.FC = () => (
  <Ground>
    <div style={{ position: "absolute", right: 80, top: 120, textAlign: "right" }}>
      <Big size={100} c={color.dim}>£4.50</Big>
      <Big size={250} c={color.ember}>≈1p</Big>
    </div>
    <div style={{ position: "absolute", left: 70, top: 120, display: "flex", alignItems: "center" }}><Icon name="cup" size={300} c={color.ink} sw={2.6} /></div>
    <div style={{ position: "absolute", left: 70, bottom: 70 }}><Big size={96}>WHO GETS IT?</Big></div>
  </Ground>
);


const A1: React.FC = () => (
  <Ground>
    <svg width={1280} height={720} style={{ position: "absolute" }}><Balance x={900} y={360} r={250} theta={18} /></svg>
    <div style={{ position: "absolute", left: 70, top: 170 }}><Big size={130}>NO</Big><Big size={130} c={brass}>BATTERY.</Big></div>
    <div style={{ position: "absolute", left: 76, bottom: 70, fontFamily: font.mono, fontSize: 34, color: color.signal }}>4 swings every second</div>
  </Ground>
);
const A2: React.FC = () => (
  <Ground>
    <svg width={1280} height={720} style={{ position: "absolute" }}>
      <g transform="translate(-40 40) scale(0.9)"><EscapeWheel x={900} y={520} r={190} rot={6} /><PalletFork x={900} y={240} rot={6} armL={150} toBalance={200} /></g>
    </svg>
    <div style={{ position: "absolute", left: 70, top: 150 }}><Big size={120}>WHAT MAKES</Big><Big size={120} c={color.signal}>THE TICK?</Big></div>
  </Ground>
);
const A3: React.FC = () => (
  <Ground>
    <svg width={1280} height={720} style={{ position: "absolute" }}>
      <g transform="translate(900 380)"><circle r={250} fill="none" stroke={brass} strokeWidth={8} /><path d={spiralPath(9, 30, 230, 0.9)} fill="none" stroke={steel} strokeWidth={6} /></g>
      <Gear x={1180} y={120} r={110} n={40} rot={8} c={brass} />
    </svg>
    <div style={{ position: "absolute", left: 70, top: 170 }}><Big size={120}>A SPRING</Big><Big size={120} c={brass}>THAT KEEPS TIME</Big></div>
  </Ground>
);


const C1: React.FC = () => (
  <Ground>
    <div style={{ position: "absolute", left: 70, top: 110 }}>
      <Big size={110} c={color.signal}>0.0001</Big>
      <Big size={70} c={color.dim}>or</Big>
      <Big size={140} c={color.ember}>240,000?</Big>
    </div>
    <div style={{ position: "absolute", left: 76, bottom: 60, fontFamily: font.mono, fontSize: 32, color: color.ink }}>plastic particles per litre</div>
  </Ground>
);
const C2: React.FC = () => (
  <Ground>
    <div style={{ position: "absolute", right: 0, top: 0, width: 640, height: 720 }}><Particles n={90} x={0} y={0} w={640} h={720} seed="thumbc2" drift={0} scale={1.4} /></div>
    <div style={{ position: "absolute", left: 70, top: 200 }}><Big size={130}>PLASTIC</Big><Big size={130} c={color.signal}>IN YOUR</Big><Big size={130} c={color.signal}>WATER?</Big></div>
  </Ground>
);
const C3: React.FC = () => (
  <Ground>
    <div style={{ position: "absolute", left: 70, top: 170 }}><Big size={150}>IT DEPENDS</Big><Big size={150} c={color.ember}>HOW YOU LOOK</Big></div>
    <div style={{ position: "absolute", left: 76, bottom: 70, fontFamily: font.mono, fontSize: 34, color: color.signal }}>5 mm → 20 µm → 1 µm → 1 nm</div>
  </Ground>
);

export const thumbs: Record<string, React.FC> = { B1, B2, B3, A1, A2, A3, C1, C2, C3 };
export const Thumb: React.FC<{ id: string }> = ({ id }) => {
  const T = thumbs[id];
  return T ? <T /> : <AbsoluteFill style={{ background: color.red }} />;
};

// ---------------------------------------------------------------- channel brand stills
const Mark: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 120 120">
    <circle cx="60" cy="60" r="44" fill="none" stroke={color.signal} strokeWidth="3.2" />
    <circle cx="60" cy="60" r="26" fill="none" stroke={color.signal} strokeWidth="2.2" strokeDasharray="4 7" />
    <circle cx="60" cy="60" r="10" fill={color.signal} />
    <circle cx="94" cy="30" r="4" fill={color.ember} />
  </svg>
);
export const ChannelIcon: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, #13204a 0%, ${color.ground} 75%)`, alignItems: "center", justifyContent: "center" }}>
    <Mark size={560} />
  </AbsoluteFill>
);
export const ChannelBanner: React.FC<{ name?: string }> = ({ name = "What Hides Inside" }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, #13204a 0%, ${color.ground} 70%)` }}>
    <div style={{ position: "absolute", left: 0, top: 0, width: 2560, height: 1440 }}>
      <Particles n={160} x={0} y={0} w={2560} h={1440} seed="banner" drift={0} scale={1.2} opacity={0.35} />
    </div>
    {/* everything important inside the 1546x423 safe area, centred */}
    <div style={{ position: "absolute", left: (2560 - 1546) / 2, top: (1440 - 423) / 2, width: 1546, height: 423, display: "flex", alignItems: "center", gap: 50, justifyContent: "center" }}>
      <Mark size={260} />
      <div>
        <div style={{ fontFamily: font.display, fontWeight: 700, fontSize: 120, color: color.ink, letterSpacing: "-0.03em", lineHeight: 1 }}>{name}</div>
        <div style={{ fontFamily: font.body, fontSize: 44, color: color.dim, marginTop: 18 }}>How hidden things really work</div>
      </div>
    </div>
  </AbsoluteFill>
);
