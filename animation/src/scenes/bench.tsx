// Engine benchmark scenes (identical content is rebuilt in HyperFrames: benchmark/hyperframes/build.py).
import React from "react";
import { useCurrentFrame } from "remotion";
import { BarChart, Eyebrow, KineticTitle, NodeBox, Packet, SceneFrame, Wire } from "../lib/ui";
import { color } from "../lib/theme";
import { useCue } from "../lib/timeline";

export const BenchTitle: React.FC = () => {
  const t = useCue("title", 0.6);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 28 }}>
        <Eyebrow text="Engine benchmark · Remotion" start={4} />
        <KineticTitle text="Your card starts a conversation" start={t} size={104} />
      </div>
    </SceneFrame>
  );
};

const P1 = "M 330 560 C 600 420, 760 420, 960 560";
const P2 = "M 960 560 C 1160 700, 1320 700, 1590 560";
const FULL = "M 330 560 C 600 420, 760 420, 960 560 C 1160 700, 1320 700, 1590 560";

export const BenchMap: React.FC = () => {
  const a = useCue("shop", 0.3);
  const b = useCue("network", 2);
  const c = useCue("bank", 3.5);
  const back = useCue("back", 5);
  const f = useCurrentFrame();
  return (
    <SceneFrame>
      <Wire d={P1} start={a} dur={24} />
      <Wire d={P2} start={b} dur={24} />
      <NodeBox x={330} y={560} title="Shop" sub="terminal" icon="terminal" accent={color.signal} start={a - 6} active={f > a ? 1 : 0} />
      <NodeBox x={960} y={560} title="Network" sub="routes the request" icon="globe" accent={color.violet} start={b - 6} active={f > b ? 1 : 0} />
      <NodeBox x={1590} y={560} title="Your bank" sub="decides" icon="bank" accent={color.green} start={c - 6} active={f > c ? 1 : 0} />
      <Packet d={P1} start={a + 10} dur={30} label="request" />
      <Packet d={P2} start={b + 10} dur={30} label="request" />
      <Packet d={FULL} start={back} dur={50} label="approved" c={color.green} reverse />
    </SceneFrame>
  );
};

export const BenchChart: React.FC = () => {
  const s = useCue("chart", 0.4);
  return (
    <SceneFrame>
      <div style={{ position: "absolute", left: 160, top: 110 }}>
        <Eyebrow text="UK contactless limit" start={s} c={color.ember} />
      </div>
      <BarChart x={260} y={230} w={1400} h={680} start={s + 6} unit="" data={[
        { label: "2012", value: 20, c: color.ember },
        { label: "2015", value: 30, c: color.ember },
        { label: "2020", value: 45, c: color.ember },
        { label: "2021", value: 100, c: color.ember },
      ]} />
    </SceneFrame>
  );
};
