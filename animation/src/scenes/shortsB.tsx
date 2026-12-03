// PILOT B Shorts (1080x1920). Text stays inside the mobile safe area (top 220, bottom 420 kept clear).
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { color, font, roleColor } from "../lib/theme";
import { useCue } from "../lib/timeline";
import { BurnedCaptions, clamp, ease, FieldWaves, Icon, IconName, KineticTitle, NodeBox, Packet, Pill, SceneFrame, Wire } from "../lib/ui";

const fadeIn = (f: number, at: number, d = 12) => interpolate(f, [at, at + d], [0, 1], clamp);

const Hook: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [70, 90], [1, 0], clamp);
  return <div style={{ position: "absolute", left: 60, right: 60, top: 250, opacity: o }}><KineticTitle text={text} start={2} size={84} /></div>;
};

const VNodes: React.FC<{ items: { t: string; s: string; i: IconName; c: string; at: number }[]; hot?: number }> = ({ items, hot = -1 }) => (
  <>
    {items.slice(0, -1).map((n, i) => <Wire key={i} d={`M 540 ${500 + i * 200 + 75} L 540 ${500 + (i + 1) * 200 - 75}`} start={items[i + 1].at - 6} dur={12} />)}
    {items.map((n, i) => <NodeBox key={i} x={540} y={500 + i * 200} w={800} h={150} title={n.t} sub={n.s} icon={n.i} accent={n.c} start={n.at} active={hot === i ? 1 : 0} />)}
  </>
);

export const ShortTap: React.FC = () => {
  const f = useCurrentFrame();
  const crypt = useCue("crypt", 4), route = useCue("route", 9), ok = useCue("ok", 14), but = useCue("but", 18);
  const items = [
    { t: "Card", s: "powered by the field", i: "card" as IconName, c: color.ember, at: 0 },
    { t: "Terminal", s: "café", i: "terminal" as IconName, c: color.signal, at: crypt },
    { t: "Acquirer", s: "café's payment co.", i: "server" as IconName, c: roleColor.acquirer, at: route },
    { t: "Card network", s: "routes it", i: "globe" as IconName, c: roleColor.network, at: route + 12 },
    { t: "Your bank", s: "decides", i: "bank" as IconName, c: color.green, at: route + 24 },
  ];
  const hot = f >= ok ? 4 : f >= route + 24 ? 4 : f >= route + 12 ? 3 : f >= route ? 2 : f >= crypt ? 1 : 0;
  return (
    <SceneFrame>
      <Hook text="What happens when you tap?" />
      {f < crypt && <FieldWaves x={540} y={760} start={0} radius={330} />}
      {f >= 90 && <VNodes items={items} hot={hot} />}
      {f >= route && <Packet d="M 540 700 L 540 1300" start={route} dur={40} label="request" />}
      {f >= ok && <Packet d="M 540 1300 L 540 700" start={ok} dur={36} label="approved" c={color.green} />}
      {f >= but && <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: fadeIn(f, but) }}><Pill text="money moved: £0.00 (so far)" c={color.ember} size={40} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};

export const ShortHold: React.FC = () => {
  const f = useCurrentFrame();
  const hold = useCue("hold", 3), clear = useCue("clear", 8), settle = useCue("settle", 14), end = useCue("end", 20);
  const bal = interpolate(f, [hold + 10, hold + 40], [250, 245.5], { ...clamp, easing: ease });
  const steps: [string, string, string, number][] = [["Authorised", "a hold: promised", color.signal, 0], ["Cleared", "final details + fees", color.violet, clear], ["Settled", "money moves", color.green, settle]];
  return (
    <SceneFrame>
      <Hook text="Approved isn't paid" />
      <div style={{ position: "absolute", left: 140, top: 420, width: 800, padding: 34, borderRadius: 30, background: color.panel, border: `2px solid ${color.panelEdge}`, opacity: fadeIn(f, 60) }}>
        <div style={{ fontFamily: font.body, fontSize: 32, color: color.dim }}>Available balance</div>
        <div style={{ fontFamily: font.display, fontSize: 92, fontWeight: 700, color: color.ink }}>£{bal.toFixed(2)}</div>
        {f >= hold + 20 && <div style={{ fontFamily: font.mono, fontSize: 32, color: color.ember, opacity: fadeIn(f, hold + 20) }}>Café −£4.50 · PENDING</div>}
      </div>
      {steps.map(([t, s, c, at], i) => f >= Math.max(at, 60) && (
        <div key={t} style={{ position: "absolute", left: 140, top: 800 + i * 160, display: "flex", alignItems: "center", gap: 30, opacity: fadeIn(f, Math.max(at, 60)) }}>
          <div style={{ width: 34, height: 34, borderRadius: 17, background: c, boxShadow: `0 0 26px ${c}` }} />
          <div><div style={{ fontFamily: font.display, fontSize: 58, fontWeight: 700, color: color.ink }}>{t}</div><div style={{ fontFamily: font.body, fontSize: 32, color: color.dim }}>{s}</div></div>
        </div>
      ))}
      {f >= end && <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: fadeIn(f, end) }}><Pill text="approved = promised" c={color.ember} size={40} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};

export const ShortToken: React.FC = () => {
  const f = useCurrentFrame();
  const token = useCue("token", 4), crypt = useCue("crypt", 8), map = useCue("map", 11), lost = useCue("lost", 17);
  return (
    <SceneFrame>
      <Hook text="Your phone hides your card number" />
      <div style={{ position: "absolute", left: 390, top: 420, width: 300, height: 560, borderRadius: 44, background: "#0b1126", border: `3px solid ${f >= lost ? color.faint : "#3a4a7a"}`, opacity: f >= lost ? 0.5 : fadeIn(f, 50) }}>
        <div style={{ margin: "70px 26px 0", height: 140, borderRadius: 14, background: `linear-gradient(135deg, ${color.ember}, #c86e28)` }} />
        {f >= token && <div style={{ fontFamily: font.mono, fontSize: 30, color: roleColor.tsp, textAlign: "center", marginTop: 30, opacity: fadeIn(f, token), textDecoration: f >= lost + 10 ? "line-through" : "none" }}>token •••• 7731</div>}
        {f >= crypt && <div style={{ fontFamily: font.mono, fontSize: 24, color: color.ember, textAlign: "center", marginTop: 16, opacity: fadeIn(f, crypt) }}>+ one-time code</div>}
      </div>
      {f >= map && (
        <>
          <NodeBox x={540} y={1130} w={600} h={120} title="Token service" sub="swaps token for card no." icon="key" accent={roleColor.tsp} start={map} />
          <Packet d="M 540 990 L 540 1060" start={map + 4} dur={20} c={roleColor.tsp} />
        </>
      )}
      {f >= lost + 10 && <div style={{ position: "absolute", left: 0, right: 0, top: 300, textAlign: "center", opacity: fadeIn(f, lost + 10) }}><Pill text="token cancelled · card can keep working" c={color.green} size={34} /></div>}
      <BurnedCaptions y={1440} />
    </SceneFrame>
  );
};
