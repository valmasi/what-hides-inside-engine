// Worked example for the mechanism generator: a wall light switch, side section, timed to the narration.
import React from "react";
import { Arrow, Block, Callout, Flow, Glow, Line, MechStage, Part, phase, Rigid, Spring, Steps, Text, useMech } from "../scenes/v3/mechkit";
import { model } from "./toggle.model";

export default function Mech() {
  const { t, cue } = useMech();
  const s = model(t, { press: cue("press", 0.6), snaps: cue("snaps", 1.5), flows: cue("flows", 2.2) });
  const pinX = 480, pinY = 330;
  // plunger tip follows the rocker: it sits under the rocker, offset from the pin
  const a = (s.rocker * Math.PI) / 180;
  const tipX = pinX + Math.sin(a) * 120, tipY = pinY + 150;
  // moving contact arm pivots at its left end; the plunger tip pushes its free end down when on
  const armAngle = -6 + 10 * s.contact;
  const stage = s.current > 0.5 ? 3 : s.contact > 0.5 ? 2 : s.push > 0.05 ? 1 : 0;
  return (
    <MechStage title="Inside a light switch" note="side section">
      {/* housing (section cut) */}
      <Part cut d="M 200 200 H 760 V 640 H 200 Z M 230 230 V 610 H 730 V 230 Z" fill="rgba(236,230,216,0.05)" />
      {/* rocker on its pin */}
      <Rigid rot={s.rocker} ox={pinX} oy={pinY}>
        <Part d={`M ${pinX - 210} ${pinY - 60} Q ${pinX} ${pinY - 110} ${pinX + 210} ${pinY - 60} L ${pinX + 190} ${pinY - 20} L ${pinX - 190} ${pinY - 20} Z`} hot={s.push > 0.05 && s.contact < 0.5} />
      </Rigid>
      <circle cx={pinX} cy={pinY} r={12} fill="#141210" stroke="#ece6d8" strokeWidth={3} />
      {/* over-centre spring + plunger */}
      <Spring x1={pinX} y1={pinY + 20} x2={tipX} y2={tipY - 30} coils={7} width={30} hot={s.contact > 0 && s.contact < 1} />
      <Block x={tipX - 14} y={tipY - 30} w={28} h={40} fill="rgba(185,194,204,0.25)" />
      {/* fixed contact + moving arm */}
      <Block x={560} y={520} w={110} h={24} fill="rgba(200,121,74,0.35)" stroke="#c8794a" />
      <Rigid rot={armAngle} ox={300} oy={480}>
        <Part d="M 300 474 H 620 V 490 H 300 Z" fill="rgba(200,121,74,0.35)" stroke="#c8794a" hot={s.contact > 0.5} />
      </Rigid>
      <Glow cx={600} cy={516} r={16} k={s.contact * (1 - s.current * 0.5)} />
      {/* live wire through the closed contacts to the lamp */}
      <Line d="M 120 480 H 300" />
      <Line d="M 670 532 H 860 V 300" />
      <Flow d="M 120 480 H 300 L 610 512 L 670 532 H 860 V 300" length={1000} t={t} on={s.current} />
      <Glow cx={860} cy={260} r={34} k={s.current} color="#f0c85a" />
      <Text x={860} y={200} text="lamp" anchor="middle" o={0.8} />
      {/* finger force at the press */}
      <Arrow x1={pinX + 170} y1={150} x2={pinX + 150} y2={240} p={phase(t, cue("press", 0.6) - 0.2, cue("press", 0.6) + 0.2) * (1 - s.contact)} label="push" />
      <Callout x={tipX} y={tipY - 10} lx={tipX - 220} ly={tipY + 40} text="spring plunger" p={phase(t, cue("press", 0.6), cue("press", 0.6) + 0.4)} />
      <Callout x={610} y={516} lx={760} ly={690} text="contacts close" hot p={s.contact} />
      <Steps labels={["off", "push", "snap", "current"]} active={stage} />
    </MechStage>
  );
}
