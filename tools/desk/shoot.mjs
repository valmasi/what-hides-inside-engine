// Desk preview (on this PC only): two stills per beat of a desk Short, drawn by the real 3D scenes, so the writer can
// LOOK at every scene before queueing it.   node tools/desk/shoot.mjs <short.json> <out-folder>
// Uses the Remotion install in C:\Users\siral\shorts (no extra download).
import fs from "fs";
import path from "path";
import { createRequire } from "module";
import { fileURLToPath } from "url";
const here = path.dirname(fileURLToPath(import.meta.url)).replaceAll("\\", "/");
const [shortFile, outDir] = process.argv.slice(2);
if (!shortFile || !outDir) { console.error("usage: node tools/desk/shoot.mjs <short.json> <out-folder>"); process.exit(2); }
const NM = process.env.DESK_NODE_MODULES || "C:/Users/siral/shorts/node_modules";
const req = createRequire(NM + "/../package.json");
const load = async (m) => import("file:///" + req.resolve(m).replaceAll("\\", "/"));
const { bundle } = await load("@remotion/bundler");
const { selectComposition, renderStill, openBrowser } = await load("@remotion/renderer");
const short = JSON.parse(fs.readFileSync(shortFile, "utf-8"));
const plan = short.plan, own = Object.fromEntries((plan.models || []).map((m) => [m.name, m]));
const beats = plan.beats.map((b, i) => ({ narration: b.narration, red: b.red || [], claims: b.claims || [],
  visual: { kind: "blocks", ...b.visual, models: [...new Set(b.visual.actors.map((a) => a.model))].filter((n) => own[n]).map((n) => own[n]) } }));
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(here + "/beats.gen.json", JSON.stringify(beats));
const serveUrl = await bundle({ entryPoint: here + "/preview.tsx", outDir: here + "/.bundle", webpackOverride: (c) => ({ ...c,
  resolve: { ...c.resolve, symlinks: false, modules: [NM, "node_modules"], alias: { ...c.resolve?.alias, "@remotion/google-fonts/ArchivoBlack": here + "/font.ts" } } }) });
const o = { chromiumOptions: { gl: "angle" }, timeoutInMilliseconds: 120000 };
const b = await openBrowser("chrome", o);
for (let i = 0; i < beats.length; i++) {
  const inputProps = { i }, composition = await selectComposition({ serveUrl, id: "beat", inputProps, puppeteerInstance: b, ...o });
  for (const [k, f] of [["a", Math.round(composition.durationInFrames * 0.35)], ["b", composition.durationInFrames - 6]])
    await renderStill({ serveUrl, composition, inputProps, puppeteerInstance: b, frame: f, output: `${outDir}/beat${i + 1}${k}.jpg`, imageFormat: "jpeg", jpegQuality: 78, scale: 0.4, ...o });
}
await b.close({ silent: true });
console.log(`stills in ${outDir}: beatNa.jpg (about a third in) and beatNb.jpg (end of the beat)`);
process.exit(0);
