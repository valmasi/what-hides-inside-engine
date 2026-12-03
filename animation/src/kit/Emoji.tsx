// 3D emoji art (Fluent, MIT) and animated emoji (Noto Lottie, CC BY 4.0) as friendly, characterful props.
import React, { useEffect, useState } from "react";
import { cancelRender, continueRender, delayRender, Img } from "remotion";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import { fluent, FluentName, noto, NotoName } from "./assets";

export const Fluent: React.FC<{ name: FluentName; size: number; glow?: string; style?: React.CSSProperties }> = ({ name, size, glow, style }) => (
  <Img src={fluent(name)} style={{ width: size, height: size, objectFit: "contain",
    filter: `drop-shadow(0 ${size * 0.08}px ${size * 0.1}px rgba(0,0,0,0.35))${glow ? ` drop-shadow(0 0 ${size * 0.18}px ${glow})` : ""}`, ...style }} />
);

const cache = new Map<string, LottieAnimationData>();

export const Animoji: React.FC<{ name: NotoName; size: number; loop?: boolean; rate?: number; style?: React.CSSProperties }> = ({
  name, size, loop = true, rate = 1, style,
}) => {
  const src = noto(name);
  const [data, setData] = useState<LottieAnimationData | null>(cache.get(src) ?? null);
  const [handle] = useState(() => (cache.has(src) ? null : delayRender(`noto ${name}`)));
  useEffect(() => {
    if (!handle) return;
    fetch(src)
      .then((r) => r.json())
      .then((j) => { cache.set(src, j); setData(j); continueRender(handle); })
      .catch((e) => cancelRender(e));
  }, [handle, src]);
  if (!data) return null;
  return (
    <div style={{ width: size, height: size, filter: `drop-shadow(0 ${size * 0.06}px ${size * 0.08}px rgba(0,0,0,0.3))`, ...style }}>
      <Lottie animationData={data} loop={loop} playbackRate={rate} style={{ width: size, height: size }} />
    </div>
  );
};
