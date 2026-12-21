// Blocky 3D look for the daily trend Shorts (owner 2026-12-21: "switch to 3D"). Every scene is data written by
// trend/blocks.py: a place, up to four ready-made models with one action each, labels, arrows and a number.
// Our own models and look; not affiliated with any game.
import React, { useLayoutEffect, useMemo, useRef } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { loadFont } from "@remotion/google-fonts/ArchivoBlack";
import { useScene, useTimeline } from "../../lib/timeline";
import { Anim, clamp, Custom, ease, FLYERS, LIVING, mix, Model, P, rnd, sizeOf, V3 } from "./models";

const FONT = loadFont("normal", { weights: ["400"], subsets: ["latin"] }).fontFamily;
const INK = "#1b130c", GOLD = "#ffd23f";
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]/g, "");

type Actor = { model: string; colour?: string; size: string; at: string; action: string; to?: string; word?: string };
export type BlocksVisual = { kind: "blocks"; setting: string; time: string; camera: string; effect: string; actors: Actor[]; labels?: { actor: number; text: string; word: string }[];
  arrows?: { from: number; to: number; word: string }[]; number?: { value: string; word: string }; models?: Custom[]; subject?: string };

type Place = { sky: [string, string]; ground: string; g2: string; kind: "land" | "water" | "under" | "space" | "room" | "sky"; scatter: string[]; fog: string };
export const PLACES: Record<string, Place> = {
  meadow: { sky: ["#7cc6f2", "#dff3fb"], ground: "#6fb44a", g2: "#82c65a", kind: "land", scatter: ["grass", "flower", "tree", "grass"], fog: "#cfeaf5" },
  forest: { sky: ["#8fc9a0", "#dff2d2"], ground: "#4f8a3c", g2: "#5d9a46", kind: "land", scatter: ["tree", "pine", "grass", "mushroom", "tree"], fog: "#bfe0c0" },
  farm: { sky: ["#7cc6f2", "#fdf1d0"], ground: "#86b84a", g2: "#a5753f", kind: "land", scatter: ["wheat", "wheat", "grass", "barn"], fog: "#e9efd2" },
  desert: { sky: ["#6fb9e8", "#fbe3b5"], ground: "#e0b566", g2: "#d6a553", kind: "land", scatter: ["cactus", "rock", "rock"], fog: "#f3ddb0" },
  snow: { sky: ["#8db8dc", "#eaf4fb"], ground: "#eef5fa", g2: "#dbe8f2", kind: "land", scatter: ["pine", "rock", "pine"], fog: "#dfecf5" },
  ice: { sky: ["#7fb6dc", "#e3f3fb"], ground: "#cfe9f5", g2: "#b6dcee", kind: "land", scatter: ["iceberg", "rock"], fog: "#d6ebf5" },
  mountains: { sky: ["#74b3e2", "#e6f1f7"], ground: "#7f9a62", g2: "#8a8f86", kind: "land", scatter: ["mountain", "mountain", "pine", "rock"], fog: "#d3e4ee" },
  jungle: { sky: ["#7fc7a8", "#e4f5c9"], ground: "#3f7f38", g2: "#4f9444", kind: "land", scatter: ["palm", "tree", "leaf", "grass", "palm"], fog: "#b5dfb8" },
  beach: { sky: ["#5fb8ee", "#e5f7fb"], ground: "#efd79a", g2: "#e8cb85", kind: "land", scatter: ["palm", "rock"], fog: "#dff1f5" },
  city: { sky: ["#7fb7e6", "#eaf2f7"], ground: "#8e949b", g2: "#7d838a", kind: "land", scatter: ["skyscraper", "skyscraper", "house", "tree", "skyscraper"], fog: "#d6e2ea" },
  village: { sky: ["#82c0ea", "#f8ecd2"], ground: "#8fae5c", g2: "#b59a6a", kind: "land", scatter: ["house", "tree", "house", "church"], fog: "#e6e8d4" },
  medieval: { sky: ["#8ab6da", "#f3e8d2"], ground: "#7fa052", g2: "#9a8a6a", kind: "land", scatter: ["castle", "tree", "tower", "house"], fog: "#dde3d6" },
  ancient: { sky: ["#79bde8", "#fbe9c4"], ground: "#d9bd82", g2: "#cdae70", kind: "land", scatter: ["temple", "palm", "rock", "pyramid"], fog: "#f1e2bf" },
  volcano: { sky: ["#5a3a48", "#f0935a"], ground: "#5a4a46", g2: "#6b564f", kind: "land", scatter: ["volcano", "rock", "rock"], fog: "#b06f58" },
  sea: { sky: ["#6dbdf0", "#e2f5fb"], ground: "#2f86c0", g2: "#4a9dd2", kind: "water", scatter: [], fog: "#cbe8f5" },
  underwater: { sky: ["#3fa3cf", "#0f4a72"], ground: "#c9b57a", g2: "#b9a368", kind: "under", scatter: ["rock", "grass", "rock"], fog: "#2a7ba5" },
  sky: { sky: ["#4fa6ea", "#dff2fc"], ground: "#ffffff", g2: "#eef7fd", kind: "sky", scatter: ["cloud", "cloud", "cloud"], fog: "#d8eefa" },
  space: { sky: ["#070a1c", "#1c2350"], ground: "#8d8f98", g2: "#7c7e88", kind: "space", scatter: [], fog: "#10142f" },
  moon_surface: { sky: ["#05070f", "#141a33"], ground: "#a9abb0", g2: "#96989e", kind: "land", scatter: ["rock", "rock"], fog: "#2a2e42" },
  room: { sky: ["#e9d8b8", "#f6ead2"], ground: "#b98a55", g2: "#ab7c48", kind: "room", scatter: [], fog: "#efe0c4" },
  kitchen: { sky: ["#cfe3e6", "#eef6f5"], ground: "#d9d3c4", g2: "#c4bba6", kind: "room", scatter: [], fog: "#e3edec" },
  lab: { sky: ["#c4d6e6", "#eaf1f7"], ground: "#cdd6de", g2: "#bcc7d1", kind: "room", scatter: [], fog: "#dde7ef" },
  workshop: { sky: ["#a8845c", "#d9bb8f"], ground: "#8a6a48", g2: "#7c5e3e", kind: "room", scatter: [], fog: "#c9a87c" },
  museum: { sky: ["#8a3f3f", "#c98a72"], ground: "#d9cdb4", g2: "#c9bb9d", kind: "room", scatter: [], fog: "#c79c88" },
  plain: { sky: ["#f2b84a", "#fbe6b0"], ground: "#f0b545", g2: "#ecae3a", kind: "room", scatter: [], fog: "#f7d88e" },
};
export const SLOTS: Record<string, V3> = {
  left: [-0.85, 0, 0], center: [0, 0, 0], right: [0.85, 0, 0], front_left: [-0.65, 0, 1], front: [0, 0, 1], front_right: [0.65, 0, 1],
  back_left: [-1.45, 0, -2.7], back: [0, 0, -2.9], back_right: [1.45, 0, -2.7], up_left: [-0.85, 1.75, -0.3], up: [0, 1.85, -0.3], up_right: [0.85, 1.75, -0.3],
  off_left: [-4.2, 0, 0], off_right: [4.2, 0, 0],
};
export const SIZES: Record<string, number> = { tiny: 0.45, small: 0.85, medium: 1.22, large: 2, huge: 3.1 };
/** models drawn in the x-y plane: seen side-on; everything else turns its face to the viewer */
const SIDE_ON = new Set(["car", "truck", "bus", "train", "wagon", "tractor", "bicycle", "ship", "sailing_ship", "submarine", "aeroplane", "bridge", "candy_cane", "hammer", "saw", "key", "coin", "gear", "wheel", "magnet",
  "lightning", "snowflake", "flag", "bone", "cannon", "bread", "leaf", "bed", "church", "cheese", "gold_bars", "rainbow", "atom", "cup", "pot", "iceberg", "mountain", "volcano", "cloud", "cactus", "palm", "wheat", "satellite", "test_tube"]);

type Cam = { pos: V3; look: V3; fov: number };
const camera = (name: string, k: number, y0: number): Cam => {
  const e = ease(k), l: V3 = [0, 0.5 + y0, 0]; // a little below the action: captions sit under it
  switch (name) {
    case "pull": return { pos: [0.3, 1.9 + y0, mix(6.3, 8.9, e)], look: l, fov: 40 };
    case "orbit": { const a = mix(-0.55, 0.5, k); return { pos: [Math.sin(a) * 8.2, 2.5 + y0, Math.cos(a) * 8.2], look: l, fov: 40 }; }
    case "top": return { pos: [0.2, mix(8.2, 7, e) + y0, 5.2], look: [0, -0.1 + y0, 0.4], fov: 40 };
    case "low": return { pos: [mix(-0.8, 0.6, k), 0.45 + y0, mix(8.2, 7.3, e)], look: [0, 1.0 + y0, 0], fov: 41 };
    case "track_left": return { pos: [mix(1.3, -1.3, e), 1.8 + y0, 8], look: [mix(0.4, -0.4, e), 0.5 + y0, 0], fov: 40 };
    case "track_right": return { pos: [mix(-1.3, 1.3, e), 1.8 + y0, 8], look: [mix(-0.4, 0.4, e), 0.5 + y0, 0], fov: 40 };
    case "close": return { pos: [mix(0.7, 0.1, e), 1.6 + y0, mix(6.9, 6.1, e)], look: [0, 0.45 + y0, 0], fov: 38 };
    default: return { pos: [mix(-0.5, 0.2, k), 2.1 + y0, mix(8.7, 7.2, e)], look: l, fov: 40 }; // push
  }
};
const CamRig: React.FC<{ c: Cam }> = ({ c }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.position.set(...c.pos); cam.fov = c.fov; cam.near = 0.1; cam.far = 90; cam.lookAt(...c.look); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  return null;
};
const project = (c: Cam, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(c.fov, 1080 / 1920, 0.1, 90);
  cam.position.set(...c.pos); cam.lookAt(...c.look); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * 1080, (-v.y * 0.5 + 0.5) * 1920];
};

/* ---------------------------------------------------------------- the place */
const cube = new THREE.BoxGeometry(1, 1, 1);
const Tiles: React.FC<{ pl: Place; t: number }> = ({ pl, t }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const wavy = pl.kind === "water", cells = useMemo(() => { const o: V3[] = []; for (let x = -10; x <= 10; x++) for (let z = -13; z <= 5; z++) o.push([x * 0.9, 0, z * 0.9]); return o; }, []);
  useLayoutEffect(() => { const c = new THREE.Color(); cells.forEach((_, i) => { c.set(rnd(i) > 0.55 ? pl.g2 : pl.ground).multiplyScalar(0.94 + rnd(i + 7) * 0.12); ref.current!.setColorAt(i, c); }); ref.current!.instanceColor!.needsUpdate = true; }, [cells, pl]);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    cells.forEach(([x, , z], i) => {
      const far = Math.max(0, Math.abs(x) - 3, -z - 4), y = wavy ? Math.sin(x * 1.1 + t * 1.9) * 0.08 + Math.sin(z * 0.9 + t * 1.4) * 0.08 - 0.1 : pl.kind === "room" ? 0 : rnd(i + 20) * 0.05 + (far > 0 ? rnd(i + 30) * Math.min(0.5, far * 0.14) : 0);
      m.makeScale(0.9, 1, 0.9); m.setPosition(x, y - 0.55, z); ref.current!.setMatrixAt(i, m);
    });
    ref.current!.instanceMatrix.needsUpdate = true;
  }, [cells, wavy ? t : 0, pl]); // eslint-disable-line
  return <instancedMesh ref={ref} args={[cube, undefined, cells.length]} receiveShadow frustumCulled={false}><meshStandardMaterial roughness={wavy ? 0.25 : 0.85} transparent={wavy} opacity={wavy ? 0.92 : 1} /></instancedMesh>;
};
const still: Anim = { t: 0, go: 0, spd: 0, work: 0, fly: false, seed: 0 };
const Setting: React.FC<{ pl: Place; t: number; seed: number }> = ({ pl, t, seed }) => {
  const props = useMemo(() => pl.scatter.length ? Array.from({ length: 15 }, (_, i) => {
    const n = pl.scatter[i % pl.scatter.length], k = seed * 31 + i * 5, side = i % 2 ? 1 : -1, z = -3.6 - rnd(k) * 6.5, big = sizeOf(n, []);
    const tall = ["skyscraper", "mountain", "volcano", "castle", "temple", "pyramid", "tower", "church", "barn"].includes(n), H = tall ? 3.4 + rnd(k + 2) * 1.6 : ["tree", "pine", "palm", "house", "iceberg"].includes(n) ? 1.9 + rnd(k + 2) : 0.5 + rnd(k + 2) * 0.35;
    return { n, s: H / big.h, p: [side * (0.9 + rnd(k + 1) * 4.2 + (tall ? 0.7 : 0)), pl.kind === "sky" ? rnd(k + 5) * 6 - 2 : 0, tall ? z - 2.5 : ["grass", "flower", "mushroom", "wheat"].includes(n) ? z + 2.6 : z] as V3, r: rnd(k + 4) * 1.6 - 1.4 };
  }) : [], [pl, seed]);
  return <>
    {pl.kind !== "space" && pl.kind !== "sky" ? <Tiles pl={pl} t={t} /> : null}
    {pl.kind === "room" ? <><P p={[0, 3.4, -5.2]} s={[20, 8, 0.3]} c={pl.sky[0]} /><P p={[0, 0.12, -5]} s={[20, 0.3, 0.2]} c={pl.g2} /></> : null}
    {pl.kind === "space" ? Array.from({ length: 90 }, (_, i) => <P key={i} p={[(rnd(i) - 0.5) * 34, (rnd(i + 200) - 0.4) * 34, -16 - rnd(i + 400) * 8]} s={[0.07 + rnd(i + 9) * 0.08, 0.07 + rnd(i + 9) * 0.08, 0.05]} c="#fffbe0" />) : null}
    {props.map((q, i) => <group key={i} position={[q.p[0] + (pl.kind === "sky" ? Math.sin(t * 0.3 + i) * 0.3 : 0), q.p[1], q.p[2]]} rotation={[0, q.r, 0]} scale={[q.s, q.s, q.s]}><Model n={q.n} a={still} custom={[]} /></group>)}
  </>;
};
const Effect: React.FC<{ e: string; t: number }> = ({ e, t }) => {
  if (!e || e === "none") return null;
  const S: Record<string, { n: number; c: string[]; s: V3; v: number; up: boolean; r: number }> = {
    rain: { n: 110, c: ["#a9d6f2"], s: [0.025, 0.34, 0.025], v: 9, up: false, r: 6 }, snow: { n: 90, c: ["#ffffff"], s: [0.08, 0.08, 0.08], v: 1.1, up: false, r: 6 }, bubbles: { n: 40, c: ["#d5f2fb"], s: [0.1, 0.1, 0.1], v: 1.2, up: true, r: 5 },
    smoke: { n: 34, c: ["#8b8b8b", "#a5a5a5", "#777777"], s: [0.34, 0.34, 0.34], v: 1.3, up: true, r: 1.6 }, sparks: { n: 46, c: ["#ffd23f", "#ff8a1f"], s: [0.06, 0.06, 0.06], v: 3, up: true, r: 2.4 }, dust: { n: 40, c: ["#fff2c4"], s: [0.04, 0.04, 0.04], v: 0.25, up: true, r: 6 },
    leaves: { n: 36, c: ["#d9822b", "#c9502b", "#e0b02b"], s: [0.16, 0.03, 0.12], v: 0.9, up: false, r: 6 }, confetti: { n: 80, c: ["#e2453a", "#ffd23f", "#3a78c9", "#45b06a"], s: [0.09, 0.03, 0.12], v: 1.8, up: false, r: 5 },
  };
  const k = S[e]; if (!k) return null;
  return <>{Array.from({ length: k.n }, (_, i) => { const ph = (rnd(i) * 7 + t * k.v * (0.7 + rnd(i + 3) * 0.6)) % 7, y = k.up ? ph : 7 - ph, g = e === "smoke" ? 0.6 + ph * 0.3 : 1;
    return <P key={i} p={[(rnd(i + 1) - 0.5) * k.r * 1.3 + (e === "rain" ? 0 : Math.sin(t * 1.3 + i) * 0.2), y, (rnd(i + 2) - 0.6) * k.r]} s={[k.s[0] * g, k.s[1] * g, k.s[2] * g]} c={k.c[i % k.c.length]} op={e === "smoke" ? 0.5 * (1 - ph / 7) + 0.05 : e === "bubbles" ? 0.6 : 1} ry={rnd(i) * 3 + (e === "rain" ? 0 : t)} />; })}</>;
};

/* ---------------------------------------------------------------- actors: where each one is at a moment */
type Pose = { p: V3; yaw: number; rz: number; s: number; a: Anim; show: boolean; top: number };
const poseOf = (ac: Actor, i: number, t: number, dur: number, wordAt: (w?: string) => number, v: BlocksVisual, hook: boolean): Pose => {
  const pl = PLACES[v.setting], dim = sizeOf(ac.model, v.models || []), live = LIVING(ac.model), S = SIZES[ac.size] / Math.max(dim.h, dim.w * 0.82);
  const from = SLOTS[ac.at] || SLOTS.center, to = ac.to && SLOTS[ac.to] ? SLOTS[ac.to] : null, w = wordAt(ac.word), A = ac.action;
  const enters = ["appear", "drop", "rise", "grow"].includes(A);
  const t0 = ac.word ? w : enters ? (hook ? -1 : 0.1) : 0, k = t - t0, on = k >= 0;
  const p: V3 = [...from], floats = pl.kind === "space" || pl.kind === "sky" || (pl.kind === "under" && live), flyer = FLYERS(ac.model) && (["fly"].includes(A) || p[1] > 1 || pl.kind === "sky");
  let yaw = live ? (p[0] > 0.3 ? Math.PI + 0.55 : -0.55) : (v.models || []).some((m) => m.name === ac.model) ? -0.5 : SIDE_ON.has(ac.model) ? -0.35 : p[0] > 0.3 ? -1.75 : -1.2, rz = 0, s = S, go = 0, spd = 4.2, work = 0;
  if (to) {
    const span = Math.max(0.6, Math.min(2.6, dur - Math.max(0, t0) - 0.25)), e = A === "run" || A === "fly" || A === "swim" ? clamp(k / span) : ease(k / span);
    p[0] = mix(from[0], to[0], e); p[1] = mix(from[1], to[1], e); p[2] = mix(from[2], to[2], e);
    const dx = to[0] - from[0], dz = to[2] - from[2];
    if (Math.abs(dx) + Math.abs(dz) > 0.2 && !["push_away", "slide"].includes(A) && (live || SIDE_ON.has(ac.model))) yaw = Math.atan2(-dz, dx) - (dx >= 0 ? 0.25 : -0.25);
    if (on && e < 1) go = 1;
  }
  if (["walk", "run", "swim", "fly"].includes(A)) { if (!to && on) go = 1; spd = A === "run" ? 7 : 4.2; } else if (!live) go = 0;
  if (["work", "push", "pull"].includes(A) && on) work = 1;
  if (A === "push" && on) rz = -0.14; if (A === "pull" && on) rz = 0.16;
  if (A === "jump" && on) p[1] += Math.abs(Math.sin(k * 5)) * 0.55;
  if (A === "spin" && on) yaw += k * 2.6;
  if (A === "roll" && on) rz -= k * 2.4;
  if (A === "shake" && on) { p[0] += Math.sin(k * 42) * 0.035; rz += Math.sin(k * 37) * 0.03; }
  if (A === "swing" && on) rz += Math.sin(k * 3.4) * 0.3;
  if (A === "fall_over" && on) rz = -ease(k / 0.7) * 1.45 * (p[0] > 0 ? 1 : -1);
  if (A === "sink" && on) { p[1] -= ease(k / 2.4) * SIZES[ac.size] * 1.15; rz = ease(k / 2.4) * 0.35; }
  if (A === "lift_off" && on) p[1] += Math.pow(Math.max(0, k), 1.8) * 1.5;
  if (A === "appear") s *= on ? 1 + 0.25 * Math.sin(clamp(k / 0.35) * Math.PI) * (1 - clamp(k / 0.35)) : 0.0001;
  if (A === "appear" && on) s *= ease(k / 0.18 + 0.15);
  if (A === "grow") s *= on ? mix(0.12, 1, ease(k / 1.3)) : 0.12;
  if (A === "shrink" && on) s *= mix(1, 0.35, ease(k / 1.3));
  if (A === "vanish" && on) s *= Math.max(0.0001, 1 - ease(k / 0.4));
  if (A === "drop") { const d = clamp(k / 0.55); p[1] += on ? (1 - d * d) * 5 + (d >= 1 ? Math.abs(Math.sin((k - 0.55) * 9)) * 0.25 * Math.exp(-(k - 0.55) * 5) : 0) : 30; }
  if (A === "rise") p[1] -= (1 - ease(on ? k / 1.1 : 0)) * (SIZES[ac.size] + 0.4);
  if (floats) p[1] += 0.35 + Math.sin(t * 1.3 + i * 1.7) * 0.1; if (flyer) p[1] += 0.25 + Math.sin(t * 2.6 + i) * 0.1;
  if (pl.kind === "water" && from[1] === 0) { p[1] += Math.sin(t * 1.5 + i) * 0.07 - (live ? 0.12 : 0.1); rz += Math.sin(t * 1.2 + i) * 0.03; }
  return { p, yaw, rz, s, a: { t: t + i * 0.37, go, spd, work, fly: flyer, seed: i * 1.9 }, show: s > 0.001 && p[1] < 20, top: dim.h * S };
};

const Arrow3D: React.FC<{ a: V3; b: V3; k: number }> = ({ a, b, k }) => {
  if (k <= 0) return null;
  const A = new THREE.Vector3(...a), D = new THREE.Vector3(...b).sub(A), L = D.length(); D.normalize();
  const s = Math.min(0.55, L * 0.24), e = L - s, q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), D), len = Math.max(0.15, (e - s) * ease(k)), mid = A.clone().addScaledVector(D, s + len / 2), tip = A.clone().addScaledVector(D, s + len);
  return <><group position={mid} quaternion={q}><P p={[0, 0, 0]} s={[len, 0.13, 0.13]} c={GOLD} /></group><group position={tip} quaternion={q}><group rotation={[0, 0, -Math.PI / 2]}><P g="cone" p={[0, 0, 0]} s={[0.36, 0.42, 0.36]} c={GOLD} /></group></group></>;
};

const Stage: React.FC<{ v: BlocksVisual; t: number; dur: number; wordAt: (w?: string) => number; hook: boolean; seed: number; cam: Cam; poses: Pose[] }> = ({ v, t, wordAt, seed, cam, poses }) => {
  const pl = PLACES[v.setting], night = v.time === "night", dusk = v.time === "sunset", dark = pl.kind === "space" || v.setting === "moon_surface";
  const gl = useMemo(() => ({ antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.12, preserveDrawingBuffer: true }), []);
  const sky = night ? ["#0c1738", "#33507c"] : dusk ? ["#5a4a8a", "#ffb27a"] : pl.sky;
  return <AbsoluteFill style={{ background: `linear-gradient(${sky[0]} 0%, ${sky[1]} 62%, ${pl.fog} 100%)` }}>
    <ThreeCanvas width={1080} height={1920} shadows gl={gl} camera={{ fov: 40, position: [0, 2, 8] }}>
      <CamRig c={cam} />
      <fog attach="fog" args={[night ? "#223a62" : dusk ? "#e79a78" : pl.fog, dark ? 30 : 12, dark ? 80 : 32]} />
      <hemisphereLight args={[night ? "#8fb0e8" : "#ffffff", night ? "#26324a" : "#8f8468", night ? 0.9 : dark ? 0.7 : 1.35]} />
      <directionalLight position={[-4, 8, 6]} intensity={night ? 1.3 : 2.7} color={night ? "#bcd2ff" : dusk ? "#ffc08a" : "#fff3dc"} castShadow shadow-mapSize={[1024, 1024]} shadow-bias={-0.0008} shadow-normalBias={0.04}
        shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={7} shadow-camera-bottom={-6} shadow-camera-near={1} shadow-camera-far={26} />
      <directionalLight position={[5, 3, -5]} intensity={0.9} color="#bfe2ff" />
      <Setting pl={pl} t={t} seed={seed} />
      <Effect e={v.effect} t={t} />
      {v.actors.map((ac, i) => { const o = poses[i]; return o.show ? <group key={i} position={o.p} rotation={[0, o.yaw, 0]}><group rotation={[0, 0, o.rz]} scale={[o.s, o.s, o.s]}><Model n={ac.model} c={ac.colour || undefined} a={o.a} custom={v.models || []} /></group></group> : null; })}
      {(v.arrows || []).map((r, i) => { const a = poses[r.from], b = poses[r.to]; if (!a?.show || !b?.show) return null;
        return <Arrow3D key={i} a={[a.p[0], a.p[1] + a.top * 0.55, a.p[2] + 0.5]} b={[b.p[0], b.p[1] + b.top * 0.55, b.p[2] + 0.5]} k={(t - wordAt(r.word)) / 0.45} />; })}
    </ThreeCanvas>
  </AbsoluteFill>;
};

const stroke = (w: number): React.CSSProperties => ({ WebkitTextStroke: `${w}px ${INK}`, paintOrder: "stroke fill" } as React.CSSProperties);
const Captions: React.FC<{ red: string[] }> = ({ red }) => {
  const sc = useScene(), t = useCurrentFrame() / useVideoConfig().fps;
  const chunks: { s: number; w: { w: string; s: number }[] }[] = [];
  let cur: { s: number; w: { w: string; s: number }[] } | null = null;
  sc.words.forEach((w, i) => { if (!cur) cur = { s: w.s, w: [] }; cur.w.push(w); if (cur.w.length === 3 || /[.,!?;:]$/.test(w.w) || i === sc.words.length - 1) { chunks.push(cur); cur = null; } });
  const i = chunks.findIndex((c, k) => t >= c.s - 0.05 && (k === chunks.length - 1 || t < chunks[k + 1].s - 0.05));
  if (i < 0) return null;
  const c = chunks[i], reds = new Set(red.flatMap((r) => r.split(" ")).map(norm)), pop = 0.88 + 0.12 * ease((t - c.s + 0.05) / 0.12), long = c.w.reduce((n, w) => n + w.w.length, 0) > 22;
  return <div style={{ position: "absolute", left: 70, right: 130, top: 1250, textAlign: "center", fontFamily: FONT, fontSize: long ? 68 : 80, lineHeight: 1.1, color: "#fff", transform: `scale(${pop})`, ...stroke(16) }}>
    {c.w.map((w, k) => <span key={k} style={{ color: reds.has(norm(w.w)) ? "#ff6a4d" : t >= w.s - 0.05 && t < (c.w[k + 1]?.s ?? 1e9) - 0.05 ? GOLD : "#fff" }}>{w.w.toUpperCase().replace(/[.,;:]$/, "")}{" "}</span>)}
  </div>;
};

export const Blocks3D: React.FC<{ index: number; total: number; year?: string; tag?: string; label?: string; red?: string[]; visual: BlocksVisual; seed?: number }> = ({ index, red = [], visual: v, seed = 0 }) => {
  const sc = useScene(), tl = useTimeline(), { fps } = useVideoConfig(), f = useCurrentFrame(), t = f / fps, dur = sc.frames / fps;
  const wordAt = (w?: string) => { const h = w ? sc.words.find((x) => norm(x.w) === norm(w)) : undefined; return h ? Math.max(0, h.s - 0.08) : 0; };
  const poses = v.actors.map((a, i) => poseOf(a, i, t, dur, wordAt, v, index === 0));
  const cam = camera(v.camera, clamp(t / dur), PLACES[v.setting].kind === "space" || PLACES[v.setting].kind === "sky" ? 0.35 : 0);
  const src = sc.claims[0] && tl.sources ? tl.sources[sc.claims[0]] : undefined, nk = v.number?.value ? ease((t - wordAt(v.number.word)) / 0.2) : 0;
  let used = 0;
  return <AbsoluteFill>
    <Stage v={v} t={t} dur={dur} wordAt={wordAt} hook={index === 0} seed={seed} cam={cam} poses={poses} />
    {(v.labels || []).map((l, i) => {
      const o = poses[l.actor], k = ease((t - wordAt(l.word)) / 0.25); if (!o?.show || k <= 0) return null;
      const [x, y] = project(cam, [o.p[0], o.p[1] + o.top * 0.8, o.p[2]]), bx = clamp(x, 110 + l.text.length * 17, 960 - l.text.length * 17), by = clamp(y - 190 - used++ * 20, 380, 1080);
      return <AbsoluteFill key={i} style={{ opacity: k }}>
        <svg width={1080} height={1920}><line x1={x} y1={y} x2={bx} y2={by} stroke="#fff" strokeWidth={6} /><rect x={x - 10} y={y - 10} width={20} height={20} fill={GOLD} stroke={INK} strokeWidth={5} /></svg>
        <div style={{ position: "absolute", left: bx, top: by, transform: `translate(-50%,-50%) scale(${0.7 + 0.3 * k})`, background: GOLD, color: INK, fontFamily: FONT, fontSize: 44, padding: "8px 24px", border: `6px solid ${INK}`, whiteSpace: "nowrap" }}>{l.text.toUpperCase()}</div>
      </AbsoluteFill>; })}
    {nk > 0 ? <div style={{ position: "absolute", top: 250, width: 1080, textAlign: "center", fontFamily: FONT, fontSize: v.number!.value.length > 9 ? 96 : 140, color: GOLD, transform: `scale(${0.8 + 0.2 * nk})`, opacity: nk, ...stroke(18) }}>{v.number!.value.toUpperCase()}</div> : null}
    <Captions red={red} />
    <div style={{ position: "absolute", left: 60, right: 200, top: 168, fontFamily: FONT, fontSize: 24, letterSpacing: "0.03em", color: "#fff", ...stroke(6) }}>ILLUSTRATION{src ? ` · FACTS: ${src.toUpperCase()}` : ""}</div>
    {index > 0 && f < 4 ? <AbsoluteFill style={{ background: "#fff", opacity: 0.32 * (1 - f / 4) }} /> : null}
  </AbsoluteFill>;
};

/** 9:16 cover: the hook scene with the big lines on top. */
export const BlocksCover: React.FC<{ lines: string[]; red?: string; visual: BlocksVisual }> = ({ lines, red = "", visual: v }) => {
  const reds = new Set(red.split(" ").map(norm)), big: BlocksVisual = { ...v, effect: v.effect === "smoke" ? "none" : v.effect };
  const cam = camera("push", 0.6, 0.35), poses = big.actors.map((a, i) => poseOf(a, i, 1.4, 3, () => 0, big, true));
  return <AbsoluteFill><Stage v={big} t={1.4} dur={3} wordAt={() => 0} hook seed={3} cam={cam} poses={poses} />
    <div style={{ position: "absolute", left: 60, right: 60, top: 270, textAlign: "center", fontFamily: FONT, fontSize: Math.max(...lines.map((l) => l.length)) > 13 ? 98 : 122, lineHeight: 1.06, color: "#fff", ...stroke(24) }}>
      {lines.map((l, i) => <div key={i}>{l.split(" ").map((w, k) => <span key={k} style={{ color: reds.has(norm(w)) ? GOLD : "#fff" }}>{w.toUpperCase()} </span>)}</div>)}
    </div>
    <div style={{ position: "absolute", bottom: 130, width: "100%", textAlign: "center", fontFamily: FONT, fontSize: 34, letterSpacing: "0.2em", color: "#fff", ...stroke(8) }}>WHAT HIDES INSIDE</div>
  </AbsoluteFill>;
};
