import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadGrotesk } from "@remotion/google-fonts/SpaceGrotesk";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";

// What Hides Inside: dark "lab at night" ground, one cool signal colour, one warm highlight.
// Fonts: Inter, Space Grotesk, JetBrains Mono (all SIL Open Font Licence 1.1).
const inter = loadInter("normal", { weights: ["400", "500", "600", "700"], subsets: ["latin"] });
const grotesk = loadGrotesk("normal", { weights: ["500", "700"], subsets: ["latin"] });
const mono = loadMono("normal", { weights: ["400", "600"], subsets: ["latin"] });

export const font = {
  body: inter.fontFamily,
  display: grotesk.fontFamily,
  mono: mono.fontFamily,
};

export const color = {
  ground: "#060a16",
  ground2: "#0c1430",
  panel: "rgba(18, 28, 58, 0.82)",
  panelEdge: "rgba(120, 170, 255, 0.22)",
  ink: "#eef2ff",
  dim: "#9aa6c6",
  faint: "#56638a",
  signal: "#5be7f5",   // data, radio, the "invisible"
  ember: "#ffb347",    // money, value, emphasis
  violet: "#a594ff",   // networks, institutions
  green: "#6ee7a8",    // approved / OK
  red: "#ff6b7a",      // declined / warning
};

export const roleColor: Record<string, string> = {
  card: color.ember,
  phone: color.ember,
  terminal: color.signal,
  acquirer: color.violet,
  network: "#7aa7ff",
  issuer: color.green,
  merchant: color.signal,
  tsp: "#ff8fd0",
};
