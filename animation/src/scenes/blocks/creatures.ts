// Animals and people: proportions only, drawn and animated by models.tsx. All face +x.
export type Quad = { L: number; leg: number; B: number; neck: number; head: number; snout: number; c: string; c2: string;
  ear: "up" | "flop" | "round" | "long" | "none"; tail: "thin" | "bushy" | "stub" | "tuft"; horn?: "horns" | "antlers" | "tusks" | "nose";
  mane?: boolean; trunk?: boolean; hump?: boolean; shell?: boolean; spots?: string; stripes?: string };
const q = (L: number, leg: number, B: number, neck: number, head: number, snout: number, c: string, c2: string, ear: Quad["ear"], tail: Quad["tail"], x: Partial<Quad> = {}): Quad =>
  ({ L, leg, B, neck, head, snout, c, c2, ear, tail, ...x });
export const QUADS: Record<string, Quad> = {
  dog: q(1.2, 0.5, 0.5, 0.2, 0.48, 0.25, "#b5793f", "#7a4a25", "flop", "thin"),
  cat: q(1, 0.42, 0.38, 0.12, 0.46, 0.1, "#e08a3a", "#fff1dc", "up", "thin", { stripes: "#b5622a" }),
  wolf: q(1.4, 0.6, 0.5, 0.22, 0.5, 0.3, "#7d8288", "#d6d8da", "up", "bushy"),
  fox: q(1.1, 0.45, 0.4, 0.15, 0.46, 0.28, "#e0702a", "#fff4e6", "up", "bushy"),
  cow: q(1.7, 0.65, 0.85, 0.2, 0.55, 0.3, "#f3f0e8", "#e8b9a8", "flop", "tuft", { horn: "horns", spots: "#2f2a26" }),
  pig: q(1.3, 0.35, 0.7, 0.05, 0.55, 0.18, "#f0a3a8", "#d97f88", "flop", "stub"),
  sheep: q(1.2, 0.4, 0.8, 0.12, 0.42, 0.18, "#f4f1e8", "#3a3532", "flop", "stub"),
  goat: q(1.2, 0.6, 0.5, 0.25, 0.42, 0.2, "#cfc4b2", "#8a7a66", "flop", "stub", { horn: "horns" }),
  horse: q(1.7, 0.95, 0.65, 0.7, 0.46, 0.35, "#8a5230", "#3a241a", "up", "bushy", { mane: true }),
  donkey: q(1.4, 0.75, 0.6, 0.5, 0.48, 0.32, "#8d8a86", "#e2ded6", "long", "tuft"),
  camel: q(1.6, 1.1, 0.7, 0.8, 0.42, 0.3, "#c99a5a", "#a87b42", "round", "tuft", { hump: true }),
  deer: q(1.3, 0.85, 0.5, 0.55, 0.4, 0.26, "#b0713a", "#f3e6d2", "up", "stub", { horn: "antlers" }),
  reindeer: q(1.4, 0.8, 0.6, 0.45, 0.44, 0.28, "#8f7a68", "#efe9e0", "flop", "stub", { horn: "antlers" }),
  giraffe: q(1.4, 1.4, 0.65, 1.9, 0.44, 0.3, "#e6b45a", "#b0713a", "up", "tuft", { spots: "#a8642a" }),
  zebra: q(1.6, 0.85, 0.62, 0.6, 0.46, 0.32, "#f4f2ec", "#2b2826", "up", "tuft", { stripes: "#26231f", mane: true }),
  lion: q(1.6, 0.65, 0.62, 0.2, 0.6, 0.25, "#d9a24a", "#8a4f22", "round", "tuft", { mane: true }),
  tiger: q(1.6, 0.62, 0.6, 0.18, 0.58, 0.24, "#e8862c", "#fff4e2", "round", "thin", { stripes: "#26201c" }),
  leopard: q(1.4, 0.55, 0.5, 0.15, 0.5, 0.2, "#e0ab52", "#fff0d6", "round", "thin", { spots: "#4a3220" }),
  bear: q(1.6, 0.55, 0.85, 0.1, 0.6, 0.24, "#6b452c", "#9a6b45", "round", "stub"),
  polar_bear: q(1.8, 0.6, 0.85, 0.25, 0.55, 0.26, "#f3f1ea", "#dcd8cc", "round", "stub"),
  panda: q(1.4, 0.45, 0.85, 0.05, 0.68, 0.18, "#f7f5ef", "#26231f", "round", "stub"),
  elephant: q(2, 0.9, 1.2, 0.1, 0.85, 0.1, "#8f979e", "#757d84", "flop", "tuft", { trunk: true, horn: "tusks" }),
  mammoth: q(2, 0.9, 1.25, 0.1, 0.9, 0.1, "#6b4227", "#54331e", "flop", "stub", { trunk: true, horn: "tusks" }),
  rhino: q(1.9, 0.55, 1, 0.08, 0.65, 0.4, "#8b8d8c", "#c9c5b8", "up", "thin", { horn: "nose" }),
  hippo: q(1.9, 0.4, 1.05, 0.05, 0.75, 0.4, "#8a7583", "#b896a4", "round", "stub"),
  rabbit: q(0.8, 0.28, 0.5, 0.02, 0.46, 0.1, "#c9b59c", "#ffffff", "long", "stub"),
  mouse: q(0.8, 0.2, 0.42, 0.02, 0.42, 0.16, "#9a9a9e", "#e8b9b9", "round", "thin"),
  squirrel: q(0.8, 0.25, 0.4, 0.05, 0.42, 0.14, "#a8582c", "#f0dcc4", "up", "bushy"),
  hedgehog: q(0.9, 0.15, 0.6, 0, 0.4, 0.2, "#6b533e", "#d9bfa0", "round", "stub"),
  monkey: q(0.9, 0.5, 0.5, 0.12, 0.52, 0.12, "#7a5030", "#e0b98f", "round", "thin"),
  kangaroo: q(1.1, 0.7, 0.6, 0.4, 0.44, 0.24, "#b57a4a", "#e8d2b4", "long", "bushy"),
  crocodile: q(2.4, 0.2, 0.5, 0.05, 0.5, 0.8, "#4f7a3f", "#c9cf9a", "none", "bushy"),
  lizard: q(1.3, 0.18, 0.3, 0.05, 0.34, 0.2, "#5fa84a", "#cfe0a0", "none", "bushy"),
  tortoise: q(1, 0.22, 0.3, 0.12, 0.34, 0.1, "#8fa05a", "#6b5a35", "none", "stub", { shell: true }),
  frog: q(0.8, 0.15, 0.5, 0, 0.6, 0.08, "#55a83f", "#d6e8a4", "none", "stub"),
  dinosaur: q(1.9, 1, 0.9, 0.6, 0.8, 0.5, "#5a8f4a", "#c9d69a", "none", "bushy"),
};

export type Bird = { h: number; c: string; c2: string; beak: string; neck: number; bill: number; legs: string; upright?: boolean; crest?: boolean };
const b = (h: number, c: string, c2: string, beak: string, neck: number, bill: number, x: Partial<Bird> = {}): Bird => ({ h, c, c2, beak, neck, bill, legs: "#d98a2b", ...x });
export const BIRDS: Record<string, Bird> = {
  chicken: b(0.35, "#f3efe4", "#ffffff", "#e8a02e", 0.2, 0.12, { crest: true }),
  duck: b(0.25, "#f2c230", "#ffe08a", "#f08a24", 0.15, 0.22),
  goose: b(0.35, "#f4f2ec", "#e2dfd6", "#f08a24", 0.6, 0.2),
  penguin: b(0.12, "#26282e", "#f7f7f4", "#f08a24", 0.02, 0.14, { upright: true }),
  owl: b(0.12, "#8a6540", "#d9bd92", "#e8a02e", 0, 0.08, { upright: true }),
  eagle: b(0.3, "#5a3a22", "#f4f1ea", "#e8a02e", 0.12, 0.2),
  parrot: b(0.15, "#d8392f", "#2f6fd8", "#333333", 0.08, 0.14, { upright: true }),
  pigeon: b(0.2, "#8a95a3", "#5f7d78", "#444444", 0.1, 0.1),
  robin: b(0.25, "#7a5a3c", "#e0602c", "#444444", 0.03, 0.08),
  crow: b(0.25, "#222329", "#33343c", "#222222", 0.08, 0.18),
  ostrich: b(1.1, "#2b2a2c", "#f0e9dc", "#d9a06a", 1.1, 0.16, { legs: "#d9b09a" }),
  flamingo: b(1.1, "#f08aa8", "#f7b6c8", "#333333", 0.9, 0.16, { legs: "#f08aa8" }),
};

export type Fish = { L: number; H: number; c: string; c2: string; tail: "up" | "flat"; fin: number };
export const FISHES: Record<string, Fish> = {
  fish: { L: 1.3, H: 0.7, c: "#f08a24", c2: "#ffffff", tail: "up", fin: 0.25 },
  shark: { L: 2.4, H: 0.7, c: "#6f7f8c", c2: "#eef2f4", tail: "up", fin: 0.55 },
  dolphin: { L: 2, H: 0.65, c: "#6c8fae", c2: "#dfe9f0", tail: "flat", fin: 0.4 },
  whale: { L: 3, H: 1.3, c: "#3d5f80", c2: "#cfdde6", tail: "flat", fin: 0.2 },
  salmon: { L: 1.6, H: 0.55, c: "#e0705a", c2: "#c9d2d6", tail: "up", fin: 0.22 },
};

export type Bug = { c: string; c2: string; legs: 6 | 8; wings: "none" | "clear" | "big"; seg: 2 | 3; stripe?: string };
export const BUGS: Record<string, Bug> = {
  ant: { c: "#d9661f", c2: "#a8430f", legs: 6, wings: "none", seg: 3 },
  bee: { c: "#f2b21b", c2: "#3a2a18", legs: 6, wings: "clear", seg: 3, stripe: "#2b2018" },
  wasp: { c: "#f2d21b", c2: "#26201a", legs: 6, wings: "clear", seg: 3, stripe: "#1f1a16" },
  beetle: { c: "#2f6b5a", c2: "#1f2f2a", legs: 6, wings: "none", seg: 2 },
  ladybird: { c: "#d8392f", c2: "#1f1c1b", legs: 6, wings: "none", seg: 2 },
  spider: { c: "#4a3a34", c2: "#2f2521", legs: 8, wings: "none", seg: 2 },
  butterfly: { c: "#f08a24", c2: "#26201c", legs: 6, wings: "big", seg: 3 },
  fly: { c: "#4a5058", c2: "#a33a33", legs: 6, wings: "clear", seg: 3 },
};

export type Person = { top: string; legs: string; hair: string; hat?: "cap" | "hard" | "crown" | "top" | "helmet" | "space" | "chef" | "straw" | "santa" | "hood" | "pharaoh";
  hatC?: string; beard?: string; robe?: boolean; skin?: string };
export const PEOPLE: Record<string, Person> = {
  man: { top: "#3a78c9", legs: "#3b4252", hair: "#4a2f1c" },
  woman: { top: "#c9507a", legs: "#3b3a52", hair: "#6b3a1c" },
  child: { top: "#f2b21b", legs: "#3a78c9", hair: "#8a5a2c" },
  scientist: { top: "#f5f6f7", legs: "#4a5568", hair: "#9a9a9a" },
  doctor: { top: "#dff3f1", legs: "#4a8f8a", hair: "#3a2a1e" },
  worker: { top: "#f08a24", legs: "#35507a", hair: "#3a2a1e", hat: "hard", hatC: "#ffd23f" },
  farmer: { top: "#b5473a", legs: "#3f62a0", hair: "#5a3a20", hat: "straw", hatC: "#e0bd62" },
  chef: { top: "#f7f7f5", legs: "#3a3d45", hair: "#3a2a1e", hat: "chef", hatC: "#ffffff" },
  sailor: { top: "#2f4a80", legs: "#f0ede4", hair: "#6b4423", hat: "cap", hatC: "#f7f7f5" },
  soldier: { top: "#5a6b45", legs: "#46553a", hair: "#3a2a1e", hat: "helmet", hatC: "#4a5a3a" },
  knight: { top: "#aab3bc", legs: "#8a939c", hair: "#777777", hat: "helmet", hatC: "#c3cbd2" },
  king: { top: "#8a2f4a", legs: "#5a1f33", hair: "#6b4423", hat: "crown", hatC: "#e6b422", beard: "#6b4423", robe: true },
  queen: { top: "#6b3a8f", legs: "#4a2766", hair: "#a8642a", hat: "crown", hatC: "#e6b422", robe: true },
  pharaoh: { top: "#f3efe2", legs: "#e0c25a", hair: "#222222", hat: "pharaoh", hatC: "#2f5fb0", robe: true, skin: "#b57a4a" },
  roman: { top: "#f3efe6", legs: "#d9d2c2", hair: "#3a2a1e", robe: true },
  monk: { top: "#7a5a3a", legs: "#6b4d30", hair: "#5a4632", hat: "hood", hatC: "#6b4d30", robe: true },
  victorian: { top: "#33343c", legs: "#4a4b55", hair: "#4a2f1c", hat: "top", hatC: "#1f2026", beard: "#4a2f1c" },
  explorer: { top: "#c2a36a", legs: "#8a7345", hair: "#6b4423", hat: "straw", hatC: "#b8965a" },
  astronaut: { top: "#f3f4f6", legs: "#e6e8eb", hair: "#3a2a1e", hat: "space", hatC: "#ffffff" },
  santa: { top: "#d8392f", legs: "#c22f27", hair: "#ffffff", hat: "santa", hatC: "#d8392f", beard: "#ffffff" },
  viking: { top: "#6b5a45", legs: "#4a3f33", hair: "#c98a3a", hat: "helmet", hatC: "#8d949b", beard: "#c98a3a" },
};
