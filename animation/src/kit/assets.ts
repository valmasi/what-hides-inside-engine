// Third-party art fetched on the render runner (never committed, never on the owner's laptop) by
// scripts/fetch_kit_assets.py, which reads the names listed here.
//  - Fluent Emoji 3D PNGs: Microsoft, MIT licence (github.com/microsoft/fluentui-emoji, pinned commit).
//  - Noto animated emoji (Lottie JSON): Google, CC BY 4.0 -> credited in every video description.
import { staticFile } from "remotion";

// Fluent folder names (assets/<Name>/3D/<name>_3d.png in the Microsoft repo).
export const FLUENT = [
  "Credit card", "Battery", "High voltage", "Key", "Locked", "Bank", "Globe with meridians", "Shopping bags",
  "Hot beverage", "Money bag", "Hourglass done", "Check mark button", "Cross mark", "Mobile phone", "Satellite antenna",
  "Light bulb", "Magnifying glass tilted left", "Sparkles", "Rocket", "Brain", "Gear", "Watch", "Droplet", "Microscope",
  "Party popper", "Thinking face", "Face with open mouth", "Star-struck", "Smiling face with sunglasses", "Exploding head",
  "Shield", "Electric plug", "Robot", "Counterclockwise arrows button", "Stopwatch", "Receipt", "Office building", "Envelope",
  "Bow and arrow", "Spiral calendar", "Gem stone", "Repeat button", "Mantelpiece clock", "Abacus", "Link", "Hourglass not done", "Calendar", "Money with wings", "Mobile phone off", "Locked with key", "Straight ruler", "Water wave", "Flashlight", "Rainbow", "T-shirt", "Test tube", "Potable water", "Exclamation question mark", "Balance scale",
  "Bar chart", "Coin", "Factory", "Fire", "Identification card", "Input numbers", "Lab coat", "Locked with pen", "Magnet", "Mobile phone with arrow", "Petri dish", "Star", "Thermometer", "Warning", "Wastebasket", "Wind face", "Wrench",
] as const;
export type FluentName = (typeof FLUENT)[number];
export const fluentSlug = (n: string) => n.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
export const fluent = (n: FluentName) => staticFile(`kit/fluent/${fluentSlug(n)}.png`);

// Noto animated emoji by code point.
export const NOTO = {
  thinking: "1f914",
  wow: "1f62e",
  mindblown: "1f92f",
  party: "1f389",
  sparkles: "2728",
  zap: "26a1",
  fire: "1f525",
  check: "2705",
  money: "1f4b8",
  clock: "23f3",
  rocket: "1f680",
  eyes: "1f440",
  wink: "1f609",
  starstruck: "1f929",
  lightbulb: "1f4a1",
  hundred: "1f4af",
} as const;
export type NotoName = keyof typeof NOTO;
export const noto = (n: NotoName) => staticFile(`kit/noto/${NOTO[n]}.json`);
