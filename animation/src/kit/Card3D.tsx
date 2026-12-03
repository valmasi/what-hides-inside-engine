// A real 3D payment card (three.js via @remotion/three): rounded, bevelled, lit, with chip, contactless mark and an
// "X-ray" mode that fades the plastic to reveal the antenna coil and chip glowing as they are powered.
// Generic design: no bank or card-scheme branding.
import React, { useMemo } from "react";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";

function rounded(w: number, h: number, r: number) {
  const s = new THREE.Shape();
  s.moveTo(-w / 2 + r, -h / 2);
  s.lineTo(w / 2 - r, -h / 2);
  s.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  s.lineTo(w / 2, h / 2 - r);
  s.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  s.lineTo(-w / 2 + r, h / 2);
  s.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  s.lineTo(-w / 2, -h / 2 + r);
  s.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  return s;
}

function faceTexture(c1: string, c2: string) {
  const W = 1024, H = 646;
  const cv = document.createElement("canvas");
  cv.width = W; cv.height = H;
  const g = cv.getContext("2d")!;
  const grad = g.createLinearGradient(0, 0, W, H);
  grad.addColorStop(0, c1); grad.addColorStop(1, c2);
  g.fillStyle = grad; g.fillRect(0, 0, W, H);
  // soft diagonal sheen bands
  g.globalAlpha = 0.12; g.fillStyle = "#fff";
  for (let i = -2; i < 6; i++) { g.beginPath(); g.moveTo(i * 220, 0); g.lineTo(i * 220 + 140, 0); g.lineTo(i * 220 - 260, H); g.lineTo(i * 220 - 400, H); g.fill(); }
  g.globalAlpha = 1;
  // chip
  const cx = 150, cy = 250;
  const cg = g.createLinearGradient(cx, cy, cx + 150, cy + 115);
  cg.addColorStop(0, "#ffe7a3"); cg.addColorStop(1, "#c9962e");
  g.fillStyle = cg; g.beginPath(); g.roundRect(cx, cy, 150, 115, 18); g.fill();
  g.strokeStyle = "rgba(120,80,10,0.6)"; g.lineWidth = 4;
  for (const y of [cy + 38, cy + 77]) { g.beginPath(); g.moveTo(cx, y); g.lineTo(cx + 150, y); g.stroke(); }
  g.beginPath(); g.moveTo(cx + 75, cy); g.lineTo(cx + 75, cy + 115); g.stroke();
  // contactless mark (generic arcs)
  g.strokeStyle = "rgba(255,255,255,0.95)"; g.lineWidth = 12; g.lineCap = "round";
  for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(360, 307, 26 + k * 26, -0.85, 0.85); g.stroke(); }
  // number dots
  g.fillStyle = "rgba(255,255,255,0.9)";
  g.font = "bold 58px monospace";
  g.fillText("••••  ••••  ••••  4821", 120, 500);
  g.font = "600 34px sans-serif"; g.globalAlpha = 0.85;
  g.fillText("WHAT HIDES INSIDE", 120, 570);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function coilLines(w: number, h: number, turns: number) {
  const pts: THREE.Vector3[] = [];
  for (let k = 0; k < turns; k++) {
    const m = 0.08 + k * 0.035;
    const x0 = -w / 2 + m, x1 = w / 2 - m, y0 = -h / 2 + m, y1 = h / 2 - m;
    pts.push(new THREE.Vector3(x0, y0, 0), new THREE.Vector3(x1, y0, 0), new THREE.Vector3(x1, y1, 0), new THREE.Vector3(x0, y1, 0), new THREE.Vector3(x0, y0 + 0.035, 0));
  }
  return new THREE.BufferGeometry().setFromPoints(pts);
}

export type CardPose = { rx: number; ry: number; rz?: number; x?: number; y?: number; z?: number; scale?: number };

export const Card3D: React.FC<{
  width: number; height: number; pose: CardPose; xray?: number; glow?: number; colors?: [string, string];
  style?: React.CSSProperties;
}> = ({ width, height, pose, xray = 0, glow = 0, colors = ["#7b2ff7", "#f107a3"], style }) => {
  const W = 3.37, H = 2.125, R = 0.18;
  const geo = useMemo(() => {
    const g = new THREE.ExtrudeGeometry(rounded(W, H, R), { depth: 0.06, bevelEnabled: true, bevelThickness: 0.025, bevelSize: 0.025, bevelSegments: 4, curveSegments: 16 });
    g.center();
    return g;
  }, []);
  const face = useMemo(() => faceTexture(colors[0], colors[1]), [colors]);
  const faceGeo = useMemo(() => {
    const g = new THREE.ShapeGeometry(rounded(W, H, R), 16);
    // map UVs 0..1 across the card
    const uv = g.attributes.uv as THREE.BufferAttribute, pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) + W / 2) / W, (pos.getY(i) + H / 2) / H);
    return g;
  }, []);
  const coil = useMemo(() => new THREE.Line(coilLines(W, H, 5), new THREE.LineBasicMaterial({ transparent: true })), []);
  const s = pose.scale ?? 1;
  const coilMat = coil.material as THREE.LineBasicMaterial;
  coilMat.color = new THREE.Color("#ffe35a").multiplyScalar(0.4 + 1.6 * glow);
  coilMat.opacity = xray;
  return (
    <ThreeCanvas width={width} height={height} style={{ position: "absolute", left: 0, top: 0, ...style }}
      camera={{ fov: 30, position: [0, 0, 9] }} gl={{ antialias: true, alpha: true, preserveDrawingBuffer: true }}>
      <ambientLight intensity={0.9} />
      <directionalLight position={[3, 4, 6]} intensity={2.2} />
      <pointLight position={[-4, -2, 4]} intensity={30} color="#7df9ff" />
      <group position={[pose.x ?? 0, pose.y ?? 0, pose.z ?? 0]} rotation={[pose.rx, pose.ry, pose.rz ?? 0]} scale={[s, s, s]}>
        <mesh geometry={geo}>
          <meshPhysicalMaterial color={colors[0]} roughness={0.35} metalness={0.2} clearcoat={1} clearcoatRoughness={0.15}
            transparent opacity={1 - 0.8 * xray} />
        </mesh>
        <mesh geometry={faceGeo} position={[0, 0, 0.056]}>
          <meshStandardMaterial map={face} roughness={0.3} metalness={0.1} transparent opacity={1 - 0.85 * xray} />
        </mesh>
        {xray > 0.01 && (
          <group position={[0, 0, 0.0]}>
            <primitive object={coil} />
            <mesh position={[-1.08, 0.08, 0.01]}>
              <boxGeometry args={[0.5, 0.38, 0.03]} />
              <meshStandardMaterial color="#ffd36b" emissive="#ffb300" emissiveIntensity={0.2 + 2.5 * glow} transparent opacity={xray} />
            </mesh>
          </group>
        )}
      </group>
    </ThreeCanvas>
  );
};
