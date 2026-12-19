// VERIFIED_ARCHITECTURE (worked example for the generator; not a published claim)
// Subject: a standard one-way wall light switch (rocker type), side section.
// Layout: rocker pivots on a centre pin; a spring-loaded plunger under the rocker rides over the pivot ("over-centre"),
// snapping a moving contact arm onto a fixed contact; closed contacts complete the live wire to the lamp.
// Canonical facts used: over-centre spring action gives a fast, positive snap independent of finger speed; the
// moving contact is a copper-alloy arm; the switch breaks the live conductor.
// Cue words (from the narration): "press" (finger pushes the rocker), "snaps" (plunger passes centre, contacts close),
// "flows" (current reaches the lamp).

/** Pure model: everything the picture shows is a function of time t (s) and the spoken cue times. */
export function model(t: number, cues: Record<string, number>): Record<string, number> {
  const press = cues["press"] ?? 0.6;
  const snap = cues["snaps"] ?? press + 0.9;
  const flows = cues["flows"] ?? snap + 0.5;
  const smooth = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x));
  // the finger moves the rocker slowly up to the centre point...
  const push = smooth((t - press) / Math.max(0.2, snap - press));
  // ...then the spring takes over: past centre the rocker snaps the rest of the way in 0.12 s
  const snapP = smooth((t - snap) / 0.12);
  const rocker = -12 + 12 * push * 0.95 + 12 * snapP * 1.05; // degrees: -12 (off) .. +12 (on), slow then fast
  const contact = snapP; // 0 open .. 1 closed (moving arm on the fixed contact)
  const gapMm = 3 * (1 - contact); // contact gap in mm (illustrative: drawn, never spoken)
  const current = smooth((t - Math.max(flows, snap + 0.1)) / 0.3) * contact; // flows only when closed
  return { rocker, contact, gapMm, current, push };
}
