// Blocky 3D models: objects from data (props.ts or the script's own blocks), animals and people from proportions.
import React from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { BIRDS, BUGS, FISHES, PEOPLE, QUADS } from "./creatures";
import { OBJECTS } from "./props";

export type V3 = [number, number, number];
export type Block = { shape: "box" | "cylinder" | "wheel" | "ball" | "cone"; x: number; y: number; z: number; sx: number; sy: number; sz: number; colour: string; tilt: number; opacity: number };
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const ease = (x: number) => { const c = clamp(x); return c * c * (3 - 2 * c); };
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const rnd = (i: number) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

const GEO = {
  box: new RoundedBoxGeometry(1, 1, 1, 2, 0.07) as THREE.BufferGeometry,
  cylinder: new THREE.CylinderGeometry(0.5, 0.5, 1, 14) as THREE.BufferGeometry,
  wheel: new THREE.CylinderGeometry(0.5, 0.5, 1, 16).rotateX(Math.PI / 2) as THREE.BufferGeometry,
  ball: new THREE.IcosahedronGeometry(0.5, 2) as THREE.BufferGeometry,
  cone: new THREE.ConeGeometry(0.5, 1, 14) as THREE.BufferGeometry,
};
const mats: Record<string, THREE.MeshStandardMaterial> = {};
const mat = (c: string, op = 1) => (mats[c + op] ??= new THREE.MeshStandardMaterial({ color: c, roughness: 0.62, flatShading: true, transparent: op < 1, opacity: op, depthWrite: op >= 1 }));
export const P: React.FC<{ g?: keyof typeof GEO; p: V3; s: V3; c: string; rz?: number; ry?: number; op?: number }> = ({ g = "box", p, s, c, rz = 0, ry = 0, op = 1 }) => (
  <mesh geometry={GEO[g]} material={mat(c, op)} position={p} scale={s} rotation={[0, ry, rz]} castShadow={op > 0.6} receiveShadow />
);
const Limb: React.FC<{ p: V3; a: number; children: React.ReactNode; ax?: "x" | "z" }> = ({ p, a, children, ax = "z" }) => (
  <group position={p} rotation={ax === "z" ? [0, 0, a] : [a, 0, 0]}>{children}</group>
);
const Eyes: React.FC<{ x: number; y: number; z: number; s: number }> = ({ x, y, z, s }) => (
  <>{[-1, 1].map((k) => <React.Fragment key={k}><P p={[x, y, k * z]} s={[s, s * 1.15, s * 0.6]} c="#17130f" /><P p={[x + s * 0.3, y + s * 0.3, k * (z + s * 0.2)]} s={[s * 0.32, s * 0.32, s * 0.32]} c="#ffffff" /></React.Fragment>)}</>
);

/** t = seconds, go = 0..1 how much the legs/wings move, spd = pace, work = arms busy */
export type Anim = { t: number; go: number; spd: number; work: number; fly: boolean; seed: number };

const parse = (s: string, main: string): Block => {
  const a = s.split(" ");
  const n = a.slice(1, 7).map(Number);
  const shape = ({ b: "box", c: "cylinder", w: "wheel", s: "ball", k: "cone" } as const)[a[0] as "b"];
  return { shape, x: n[0], y: n[1], z: n[2], sx: n[3], sy: n[4], sz: n[5], colour: a[7] === "M" ? main : a[7], tilt: Number(a[8] || 0), opacity: Number(a[9] || 1) };
};
const Blocks: React.FC<{ b: Block[] }> = ({ b }) => <>{b.map((k, i) => <P key={i} g={k.shape} p={[k.x, k.y, k.z]} s={[k.sx, k.sy, k.sz]} c={k.colour} rz={(k.tilt * Math.PI) / 180} op={k.opacity} />)}</>;

const Quadruped: React.FC<{ n: string; c?: string; a: Anim }> = ({ n, c, a }) => {
  const q = QUADS[n], C = c || q.c, { t, go, spd, seed } = a;
  const bob = Math.abs(Math.sin(t * spd * 2)) * 0.05 * go + Math.sin(t * 1.8 + seed) * 0.012;
  const lw = Math.max(0.1, q.B * 0.26), by = q.leg + q.B / 2 + bob, hx = q.L / 2 + q.neck * 0.35, hy = by + q.B * 0.2 + q.neck * 0.85 + q.head * 0.15;
  const nod = Math.sin(t * 1.3 + seed) * 0.05, H = q.head;
  return <group>
    <P p={[0, by, 0]} s={[q.L, q.B, q.B * 0.85]} c={C} />
    {q.shell ? <P g="ball" p={[-0.05, by + 0.12, 0]} s={[q.L * 1.15, 0.85, 0.95]} c={q.c2} /> : null}
    {q.hump ? <P p={[0, by + q.B * 0.6, 0]} s={[q.L * 0.4, q.B * 0.6, q.B * 0.6]} c={q.c2} /> : null}
    {q.stripes ? [0, 1, 2, 3].map((k) => <P key={k} p={[-q.L * 0.36 + k * q.L * 0.24, by + 0.01, 0]} s={[q.L * 0.06, q.B * 1.03, q.B * 0.88]} c={q.stripes!} />) : null}
    {q.spots ? [0, 1, 2, 3, 4, 5].map((k) => <P key={k} p={[(rnd(k + 3) - 0.5) * q.L * 0.8, by + (rnd(k + 9) - 0.4) * q.B * 0.6, (k % 2 ? 1 : -1) * q.B * 0.42]} s={[q.L * 0.18, q.B * 0.26, 0.05]} c={q.spots!} />) : null}
    {[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([fx, fz], k) => (
      <Limb key={k} p={[fx * (q.L / 2 - lw * 0.7), q.leg + bob + 0.05, fz * q.B * 0.28]} a={Math.sin(t * spd * 2 + (fx * fz > 0 ? 0 : Math.PI)) * 0.5 * go}>
        <P p={[0, -q.leg / 2, 0]} s={[lw, q.leg + 0.05, lw]} c={n === "panda" || n === "sheep" ? q.c2 : C} />
      </Limb>
    ))}
    {q.neck > 0.18 ? <P p={[(q.L / 2 + hx) / 2 - 0.05, (by + hy) / 2, 0]} s={[H * 0.62, q.neck + q.B * 0.5, H * 0.55]} c={C} rz={-0.22} /> : null}
    {q.mane ? (n === "lion" ? <P p={[hx - H * 0.12, hy, 0]} s={[H * 0.55, H * 1.6, H * 1.6]} c={q.c2} /> : <P p={[(q.L / 2 + hx) / 2 - H * 0.35, (by + hy) / 2 + 0.1, 0]} s={[H * 0.2, q.neck + q.B * 0.4, H * 0.2]} c={q.c2} rz={-0.22} />) : null}
    <group position={[hx, hy, 0]} rotation={[0, Math.sin(t * 0.9 + seed) * 0.12, nod]}>
      <P p={[H * 0.15, 0, 0]} s={[H, H * 0.9, H * 0.95]} c={C} />
      <P p={[H * 0.65 + q.snout / 2, -H * 0.17, 0]} s={[q.snout + 0.02, H * 0.45, H * 0.55]} c={["dog", "cow", "pig", "deer", "fox", "wolf", "cat", "mouse", "rabbit", "monkey", "panda", "tiger", "lion", "bear", "sheep"].includes(n) && n !== "panda" ? q.c2 : C} />
      {q.trunk ? <P p={[H * 0.85, -H * 0.6, 0]} s={[H * 0.24, H * 1.3, H * 0.26]} c={C} rz={0.12 + Math.sin(t * 1.4 + seed) * 0.12} /> : <P p={[H * 0.66 + q.snout, -H * 0.08, 0]} s={[0.06, H * 0.16, H * 0.24]} c="#26201c" />}
      <Eyes x={H * 0.52} y={H * 0.15} z={H * 0.4} s={H * 0.2} />
      {q.ear !== "none" ? [-1, 1].map((s) => <P key={s} c={n === "panda" ? q.c2 : C} ry={0}
        p={q.ear === "flop" ? [-H * 0.05, q.trunk ? 0 : H * 0.2, s * H * (q.trunk ? 0.75 : 0.55)] : [-H * 0.05, H * (q.ear === "long" ? 0.85 : 0.52), s * H * 0.3]}
        s={q.ear === "flop" ? [H * (q.trunk ? 0.5 : 0.3), H * (q.trunk ? 0.95 : 0.4), H * 0.12] : q.ear === "long" ? [H * 0.14, H * 0.9, H * 0.2] : [H * 0.16, H * 0.3, H * 0.28]} />) : null}
      {q.horn === "horns" ? [-1, 1].map((s) => <P key={s} p={[0, H * 0.6, s * H * 0.36]} s={[H * 0.12, H * 0.4, H * 0.12]} c="#e9dfc8" />) : null}
      {q.horn === "nose" ? <P g="cone" p={[H * 0.6 + q.snout * 0.8, H * 0.32, 0]} s={[0.18, 0.55, 0.18]} c="#e9dfc8" /> : null}
      {q.horn === "tusks" ? [-1, 1].map((s) => <P key={s} p={[H * 0.85, -H * 0.42, s * H * 0.3]} s={[H * 0.6, H * 0.12, H * 0.12]} c="#f7f0dc" rz={0.25} />) : null}
      {q.horn === "antlers" ? [-1, 1].map((s) => <group key={s} position={[0, H * 0.45, s * H * 0.25]}><P p={[-0.05, 0.25, s * 0.08]} s={[0.07, 0.55, 0.07]} c="#7a5a3a" /><P p={[0.08, 0.3, s * 0.1]} s={[0.26, 0.06, 0.06]} c="#7a5a3a" rz={0.5} /><P p={[-0.05, 0.5, s * 0.2]} s={[0.06, 0.06, 0.3]} c="#7a5a3a" /></group>) : null}
    </group>
    <Limb p={[-q.L / 2, by + q.B * 0.25, 0]} a={-0.5 + Math.sin(t * 5 + seed) * 0.18}>
      {q.tail === "stub" ? <P p={[-0.06, 0, 0]} s={[0.16, 0.16, 0.16]} c={n === "rabbit" ? "#ffffff" : C} />
        : q.tail === "bushy" ? <P p={[-q.L * 0.24, -0.02, 0]} s={[q.L * 0.55, q.B * 0.34, q.B * 0.32]} c={n === "horse" ? q.c2 : C} />
          : <><P p={[-q.L * 0.2, 0, 0]} s={[q.L * 0.42, 0.08, 0.08]} c={C} />{q.tail === "tuft" ? <P p={[-q.L * 0.42, 0, 0]} s={[0.16, 0.14, 0.14]} c={q.stripes || q.c2} /> : null}</>}
    </Limb>
  </group>;
};

const BirdM: React.FC<{ n: string; c?: string; a: Anim }> = ({ n, c, a }) => {
  const b = BIRDS[n], C = c || b.c, { t, go, spd, fly, seed } = a;
  const flap = fly ? Math.sin(t * 13 + seed) * 0.9 : Math.sin(t * 1.5 + seed) * 0.04, by = b.h + (b.upright ? 0.42 : 0.3) + Math.abs(Math.sin(t * spd * 2)) * 0.04 * go;
  const bs: V3 = b.upright ? [0.55, 0.85, 0.6] : [0.85, 0.5, 0.52], hy = by + bs[1] / 2 + b.neck + 0.14, hx = b.upright ? 0.06 : 0.36;
  return <group>
    <P p={[0, by, 0]} s={bs} c={C} />
    <P p={[bs[0] * 0.3, by - 0.04, 0]} s={[bs[0] * 0.46, bs[1] * 0.8, bs[2] * 0.8]} c={b.c2} />
    {b.neck > 0.12 ? <P p={[hx - 0.04, by + bs[1] / 2 + b.neck / 2 - 0.06, 0]} s={[0.17, b.neck + 0.25, 0.17]} c={n === "ostrich" ? b.c2 : C} /> : null}
    <group position={[hx, hy, 0]} rotation={[0, Math.sin(t * 1.7 + seed) * 0.25, 0]}>
      <P p={[0, 0, 0]} s={[0.4, 0.38, 0.38]} c={n === "ostrich" || n === "eagle" ? b.c2 : C} />
      <P p={[0.2 + b.bill / 2, -0.04, 0]} s={[b.bill + 0.04, 0.12, 0.16]} c={b.beak} />
      {n === "owl" ? <P p={[0.17, 0.02, 0]} s={[0.1, 0.3, 0.36]} c={b.c2} /> : null}
      <Eyes x={n === "owl" ? 0.23 : 0.12} y={0.05} z={n === "owl" ? 0.1 : 0.18} s={0.09} />
      {b.crest ? <><P p={[0, 0.25, 0]} s={[0.26, 0.16, 0.07]} c="#d8392f" /><P p={[0.2, -0.17, 0]} s={[0.07, 0.14, 0.08]} c="#d8392f" /></> : null}
    </group>
    {[-1, 1].map((s) => <Limb key={s} p={[-0.05, by + bs[1] * 0.25, s * bs[2] / 2]} a={s * -flap} ax="x">
      <P p={fly ? [0, 0, s * 0.42] : [-0.04, -bs[1] * 0.25, s * 0.04]} s={fly ? [0.5, 0.07, 0.85] : [bs[0] * 0.6, bs[1] * 0.72, 0.08]} c={n === "parrot" ? b.c2 : C} />
    </Limb>)}
    <P p={[-bs[0] / 2 - 0.1, by + (b.upright ? -0.25 : 0.08), 0]} s={[0.32, 0.08, 0.3]} c={n === "parrot" ? b.c2 : C} rz={b.upright ? 0.8 : -0.25} />
    {[-1, 1].map((s) => <Limb key={s} p={[0, b.h + 0.08, s * 0.14]} a={Math.sin(t * spd * 2 + (s > 0 ? 0 : Math.PI)) * 0.5 * go + (fly ? -0.9 : 0)}>
      <P p={[0, -b.h / 2, 0]} s={[0.06, b.h + 0.1, 0.06]} c={b.legs} /><P p={[0.07, -b.h - 0.04, 0]} s={[0.22, 0.05, 0.16]} c={b.legs} />
    </Limb>)}
  </group>;
};

const FishM: React.FC<{ n: string; c?: string; a: Anim }> = ({ n, c, a }) => {
  const f = FISHES[n], C = c || f.c, w = Math.sin(a.t * (4 + a.spd * 0.6) + a.seed), y = f.H / 2 + 0.15;
  return <group position={[0, y, 0]} rotation={[0, w * 0.06, 0]}>
    <P p={[0, 0, 0]} s={[f.L * 0.62, f.H, f.H * 0.6]} c={C} />
    <P p={[f.L * 0.36, -0.01, 0]} s={[f.L * 0.24, f.H * 0.78, f.H * 0.52]} c={C} />
    <P p={[0.04, -f.H * 0.32, 0]} s={[f.L * 0.7, f.H * 0.36, f.H * 0.56]} c={f.c2} />
    {n === "fish" ? [-0.12, 0.2].map((x) => <P key={x} p={[x, 0.02, 0]} s={[0.12, f.H * 1.03, f.H * 0.63]} c="#ffffff" />) : null}
    <P p={[-0.02, f.H * 0.5 + f.fin * 0.4, 0]} s={[f.L * 0.17, f.fin, 0.07]} c={C} rz={0.4} />
    {[-1, 1].map((s) => <P key={s} p={[f.L * 0.12, -f.H * 0.25, s * f.H * 0.42]} s={[f.L * 0.15, 0.06, f.H * 0.5]} c={C} ry={s * 0.4} />)}
    <group position={[-f.L * 0.33, 0, 0]} rotation={f.tail === "up" ? [0, w * 0.45, 0] : [0, 0, w * 0.35]}>
      <P p={[-f.L * 0.08, 0, 0]} s={[f.L * 0.22, f.H * 0.42, f.H * 0.3]} c={C} />
      <P p={[-f.L * 0.21, 0, 0]} s={f.tail === "up" ? [f.L * 0.11, f.H * 1.05, 0.08] : [f.L * 0.13, 0.08, f.H * 1.15]} c={C} />
    </group>
    <Eyes x={f.L * 0.38} y={f.H * 0.1} z={f.H * 0.25} s={Math.min(0.15, f.H * 0.17)} />
  </group>;
};

const BugM: React.FC<{ n: string; c?: string; a: Anim }> = ({ n, c, a }) => {
  const b = BUGS[n], C = c || b.c, { t, go, spd, fly, seed } = a, y = 0.5 + Math.sin(t * 2 + seed) * 0.02, L = b.legs / 2;
  return <group>
    {b.seg === 3 ? <><P p={[0, y, 0]} s={[0.45, 0.32, 0.34]} c={C} /><P p={[-0.52, y, 0]} s={[0.62, 0.44, 0.46]} c={C} /><P p={[-0.25, y - 0.03, 0]} s={[0.16, 0.14, 0.14]} c={b.c2} />
      {b.stripe ? [-0.7, -0.5, -0.3].map((x) => <P key={x} p={[x, y, 0]} s={[0.09, 0.46, 0.48]} c={b.stripe!} />) : null}</>
      : <><P g="ball" p={[-0.25, y + 0.05, 0]} s={[1.05, 0.72, 0.95]} c={C} />{n === "ladybird" ? [[-0.1, 0.22], [-0.45, 0.25], [-0.1, -0.22], [-0.45, -0.25]].map(([x, z], k) => <P key={k} g="ball" p={[x, y + 0.34, z]} s={[0.2, 0.1, 0.2]} c="#1f1c1b" />) : null}
        <P p={[0.18, y, 0]} s={[0.3, 0.34, 0.42]} c={b.c2} /></>}
    <group position={[0.45, y + 0.03, 0]} rotation={[0, Math.sin(t * 1.6 + seed) * 0.15, 0]}>
      <P p={[0.04, 0, 0]} s={[0.36, 0.36, 0.42]} c={b.seg === 3 ? C : b.c2} />
      <Eyes x={0.14} y={0.05} z={0.19} s={0.14} />
      {[-1, 1].map((s) => <React.Fragment key={s}><P p={[0.26, -0.13, s * 0.1]} s={[0.16, 0.06, 0.07]} c={b.c2} />{n !== "spider" ? <P p={[0.3, 0.3 + Math.sin(t * 4 + s) * 0.03, s * 0.14]} s={[0.36, 0.045, 0.045]} c={b.c2} rz={0.6} /> : null}</React.Fragment>)}
    </group>
    {Array.from({ length: L }, (_, k) => [-1, 1].map((s) => {
      const x = 0.18 - (k * 0.42) / (L - 1), sw = Math.sin(t * spd * 3 + k * 2.1 + (s > 0 ? 0 : Math.PI)) * 0.3 * go;
      return <group key={`${k}${s}`} position={[x, y - 0.04, s * 0.14]} rotation={[0, s * (sw + (k - (L - 1) / 2) * 0.45), 0]}>
        <group rotation={[s * -0.45, 0, 0]}><P p={[0, 0, s * 0.24]} s={[0.07, 0.07, 0.5]} c={b.c2} /></group>
        <group position={[0, 0.2, s * 0.44]} rotation={[s * 0.18, 0, 0]}><P p={[0, -0.33, 0]} s={[0.06, 0.7, 0.06]} c={b.c2} /></group>
      </group>;
    }))}
    {b.wings !== "none" ? [-1, 1].map((s) => { const f = (fly || go > 0 ? Math.sin(t * (b.wings === "big" ? 9 : 40) + seed) * 0.7 : 0.1) + 0.35;
      return <group key={s} position={[-0.05, y + 0.18, s * 0.08]} rotation={[s * -f, 0, 0]}>{b.wings === "big"
        ? <><P p={[0.18, 0, s * 0.5]} s={[0.7, 0.04, 0.85]} c={C} /><P p={[-0.35, 0, s * 0.38]} s={[0.5, 0.04, 0.6]} c="#ffd23f" /></>
        : <P p={[-0.2, 0, s * 0.36]} s={[0.36, 0.03, 0.7]} c="#dff1fa" op={0.65} />}</group>; }) : null}
  </group>;
};

const Snake: React.FC<{ c?: string; a: Anim }> = ({ c, a }) => <group>{Array.from({ length: 12 }, (_, i) => {
  const w = Math.sin(a.t * 4 - i * 0.75) * 0.16; return <P key={i} p={[0.95 - i * 0.18, 0.14, w]} s={[0.24, 0.24 - i * 0.008, 0.26 - i * 0.012]} c={i % 3 === 2 ? "#d9c24a" : c || "#5c9a3f"} />; })}
  <Eyes x={1.03} y={0.22} z={0.1 } s={0.07} /></group>;
const Octopus: React.FC<{ c?: string; a: Anim }> = ({ c, a }) => <group><P g="ball" p={[0, 1.15, 0]} s={[0.95, 1.1, 0.95]} c={c || "#b5487a"} /><Eyes x={0.36} y={1.0} z={0.22} s={0.17} />
  {Array.from({ length: 8 }, (_, i) => { const g = (i / 8) * Math.PI * 2; return <group key={i} position={[Math.cos(g) * 0.3, 0.72, Math.sin(g) * 0.3]} rotation={[0, -g, 0]}><group rotation={[0, 0, -0.7 + Math.sin(a.t * 3 + i) * 0.22]}><P p={[0.3, 0, 0]} s={[0.65, 0.16, 0.16]} c={c || "#b5487a"} /><group position={[0.6, 0, 0]} rotation={[0, 0, 0.5 + Math.sin(a.t * 3 + i + 1) * 0.3]}><P p={[0.22, 0, 0]} s={[0.5, 0.11, 0.11]} c={c || "#c9608f"} /></group></group></group>; })}</group>;

const PersonM: React.FC<{ n: string; c?: string; a: Anim }> = ({ n, c, a }) => {
  const p = PEOPLE[n], T = c || p.top, S = p.skin || "#e3a877", { t, go, spd, work, seed } = a, k = n === "child" ? 0.78 : 1;
  const bob = Math.abs(Math.sin(t * spd * 2)) * 0.05 * go + Math.sin(t * 1.8 + seed) * 0.012, sw = Math.sin(t * spd * 2) * 0.65 * go, H = p.hatC || "#444444";
  return <group scale={[k, k, k]}><group position={[0, bob, 0]}>
    {p.robe ? <P p={[0, 0.5, 0]} s={[0.52, 1, 0.72]} c={p.legs} /> : [-1, 1].map((s) => <Limb key={s} p={[0, 0.85, s * 0.17]} a={s * sw}><P p={[0, -0.42, 0]} s={[0.3, 0.84, 0.3]} c={p.legs} /><P p={[0.06, -0.78, 0]} s={[0.4, 0.14, 0.3]} c="#2a2522" /></Limb>)}
    <P p={[0, 1.22, 0]} s={[0.42, 0.8, 0.74]} c={T} />
    {n === "scientist" ? <P p={[0.2, 1.3, 0]} s={[0.06, 0.6, 0.16]} c="#3a78c9" /> : null}{n === "santa" || n === "king" ? <P p={[0, 0.92, 0]} s={[0.46, 0.12, 0.78]} c="#26221f" /> : null}{n === "farmer" ? <P p={[0.2, 1.1, 0]} s={[0.06, 0.5, 0.42]} c={p.legs} /> : null}
    {[-1, 1].map((s) => <Limb key={s} p={[0, 1.54, s * 0.48]} a={-s * sw + work * (1.25 + Math.sin(t * 9 + (s > 0 ? 0 : 0.5)) * 0.38) + Math.sin(t * 1.6 + seed + s) * 0.05}><P p={[0, -0.3, 0]} s={[0.24, 0.7, 0.22]} c={T} /><P p={[0, -0.68, 0]} s={[0.22, 0.16, 0.2]} c={n === "astronaut" ? "#d8392f" : S} /></Limb>)}
    <group position={[0, 1.95, 0]} rotation={[0, Math.sin(t * 0.8 + seed) * 0.14, Math.sin(t * 1.5 + seed) * 0.03]}>
      <P p={[0, 0, 0]} s={[0.56, 0.58, 0.58]} c={S} /><Eyes x={0.28} y={0.03} z={0.13} s={0.1} /><P p={[0.29, -0.15, 0]} s={[0.03, 0.05, 0.17]} c="#8a3f30" />
      <P p={[-0.05, 0.27, 0]} s={[0.58, 0.16, 0.62]} c={p.hair} /><P p={[-0.24, 0.04, 0]} s={[0.16, 0.5, 0.62]} c={p.hair} />{n === "woman" || n === "queen" ? <P p={[-0.22, -0.28, 0]} s={[0.18, 0.5, 0.6]} c={p.hair} /> : null}
      {p.beard ? <P p={[0.2, -0.27, 0]} s={[0.26, n === "santa" || n === "viking" ? 0.4 : 0.2, 0.5]} c={p.beard} /> : null}
      {p.hat === "cap" ? <><P p={[0, 0.36, 0]} s={[0.6, 0.2, 0.64]} c={H} /><P p={[0.36, 0.28, 0]} s={[0.24, 0.06, 0.5]} c="#26221f" /></> : null}
      {p.hat === "hard" ? <><P g="ball" p={[0, 0.3, 0]} s={[0.76, 0.6, 0.76]} c={H} /><P p={[0.1, 0.28, 0]} s={[0.86, 0.06, 0.74]} c={H} /></> : null}
      {p.hat === "helmet" ? <><P g="ball" p={[0, 0.22, 0]} s={[0.76, 0.74, 0.76]} c={H} />{n === "viking" ? [-1, 1].map((s) => <P key={s} g="cone" p={[0, 0.5, s * 0.42]} s={[0.15, 0.42, 0.15]} c="#f3ead2" />) : null}</> : null}
      {p.hat === "crown" ? <><P p={[0, 0.38, 0]} s={[0.6, 0.16, 0.6]} c={H} />{[[0.24, 0.22], [0.24, -0.22], [-0.24, 0.22], [-0.24, -0.22], [0.26, 0]].map(([x, z], i) => <P key={i} g="cone" p={[x, 0.54, z]} s={[0.14, 0.24, 0.14]} c={H} />)}</> : null}
      {p.hat === "top" ? <><P p={[0, 0.34, 0]} s={[0.84, 0.06, 0.84]} c={H} /><P p={[0, 0.62, 0]} s={[0.52, 0.54, 0.52]} c={H} /></> : null}
      {p.hat === "straw" ? <><P p={[0, 0.34, 0]} s={[1.1, 0.06, 1.1]} c={H} /><P p={[0, 0.46, 0]} s={[0.56, 0.24, 0.56]} c={H} /></> : null}
      {p.hat === "chef" ? <><P p={[0, 0.42, 0]} s={[0.56, 0.28, 0.56]} c={H} /><P g="ball" p={[0, 0.66, 0]} s={[0.78, 0.4, 0.78]} c={H} /></> : null}
      {p.hat === "santa" ? <><P p={[0, 0.34, 0]} s={[0.66, 0.16, 0.68]} c="#ffffff" /><P g="cone" p={[-0.04, 0.64, 0]} s={[0.56, 0.6, 0.56]} c={H} /><P g="ball" p={[-0.04, 0.96, 0]} s={[0.18, 0.18, 0.18]} c="#ffffff" /></> : null}
      {p.hat === "hood" ? <P p={[-0.08, 0.08, 0]} s={[0.56, 0.78, 0.74]} c={H} /> : null}
      {p.hat === "pharaoh" ? <><P p={[-0.06, 0.3, 0]} s={[0.6, 0.24, 0.72]} c={H} /><P p={[-0.12, -0.1, 0.36]} s={[0.4, 0.66, 0.1]} c="#e6b422" /><P p={[-0.12, -0.1, -0.36]} s={[0.4, 0.66, 0.1]} c="#e6b422" /><P p={[0.26, 0.36, 0]} s={[0.1, 0.2, 0.1]} c="#e6b422" /></> : null}
      {p.hat === "space" ? <P g="ball" p={[0.02, 0.04, 0]} s={[1.02, 1, 1.02]} c="#dff1fa" op={0.32} /> : null}
    </group>
    {n === "astronaut" ? <P p={[-0.34, 1.25, 0]} s={[0.26, 0.8, 0.6]} c="#c9ced4" /> : null}
  </group></group>;
};

export type Custom = { name: string; blocks: Block[] };
const bounds = (b: Block[]): { h: number; w: number } => {
  let h = 0.1, w = 0.1;
  b.forEach((k) => { const r = Math.abs(Math.sin((k.tilt * Math.PI) / 180)), q = Math.abs(Math.cos((k.tilt * Math.PI) / 180));
    h = Math.max(h, k.y + (k.sy * q + k.sx * r) / 2); w = Math.max(w, 2 * (Math.abs(k.x) + (k.sx * q + k.sy * r) / 2), 2 * (Math.abs(k.z) + k.sz / 2)); });
  return { h, w };
};
/** natural height and widest side of a model, for fitting it to the shot */
export const sizeOf = (n: string, custom: Custom[]): { h: number; w: number } => {
  const cu = custom.find((c) => c.name === n);
  if (cu) return bounds(cu.blocks);
  if (OBJECTS[n]) return bounds(OBJECTS[n].b.map((s) => parse(s, "#ffffff")));
  if (QUADS[n]) { const q = QUADS[n]; return { h: q.leg + q.B * 0.9 + q.neck * 0.85 + q.head * 0.6 + (q.horn === "antlers" ? 0.55 : 0), w: q.L * 1.3 + q.head + q.snout }; }
  if (BIRDS[n]) return { h: BIRDS[n].h + (BIRDS[n].upright ? 1.15 : 0.85) + BIRDS[n].neck, w: 1.35 };
  if (FISHES[n]) return { h: FISHES[n].H + 0.35 + FISHES[n].fin * 0.6, w: FISHES[n].L };
  if (BUGS[n]) return { h: 1, w: 1.7 };
  if (n === "snake") return { h: 0.4, w: 2.2 };
  if (n === "octopus") return { h: 1.7, w: 2 };
  if (PEOPLE[n]) return { h: n === "child" ? 1.8 : 2.35, w: 1.2 };
  return { h: 1, w: 1 };
};
export const LIVING = (n: string) => !!(QUADS[n] || BIRDS[n] || FISHES[n] || BUGS[n] || PEOPLE[n] || n === "snake" || n === "octopus");
export const FLYERS = (n: string) => !!(BIRDS[n] || (BUGS[n] && BUGS[n].wings !== "none"));
export const ALL_MODELS = [...Object.keys(OBJECTS), ...Object.keys(QUADS), ...Object.keys(BIRDS), ...Object.keys(FISHES), ...Object.keys(BUGS), ...Object.keys(PEOPLE), "snake", "octopus"];

export const Model: React.FC<{ n: string; c?: string; a: Anim; custom: Custom[] }> = ({ n, c, a, custom }) => {
  const cu = custom.find((k) => k.name === n);
  if (cu) return <Blocks b={cu.blocks} />;
  if (OBJECTS[n]) return <Blocks b={OBJECTS[n].b.map((s) => parse(s, c || OBJECTS[n].c))} />;
  if (QUADS[n]) return <Quadruped n={n} c={c} a={a} />;
  if (BIRDS[n]) return <BirdM n={n} c={c} a={a} />;
  if (FISHES[n]) return <FishM n={n} c={c} a={a} />;
  if (BUGS[n]) return <BugM n={n} c={c} a={a} />;
  if (n === "snake") return <Snake c={c} a={a} />;
  if (n === "octopus") return <Octopus c={c} a={a} />;
  if (PEOPLE[n]) return <PersonM n={n} c={c} a={a} />;
  throw new Error(`unknown 3D model ${n}`);
};
