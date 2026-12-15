import React from "react";
import { BenchChart, BenchMap, BenchTitle } from "./bench";
import * as B from "./pilotB";
import * as BS from "./shortsB";
import * as A from "./pilotA";
import * as C from "./pilotC";
import { TapV2 } from "./v2/tap";
import * as V2 from "./v2/shorts";
import * as V2L from "./v2/long";
import { Dossier } from "./v3/dossier";

// Scene registry: episode.yml `component:` names resolve here.
export const registry: Record<string, React.FC<any>> = {
  BenchTitle,
  BenchMap,
  BenchChart,
  ...(B as unknown as Record<string, React.FC<any>>),
  ...(BS as unknown as Record<string, React.FC<any>>),
  ...(A as unknown as Record<string, React.FC<any>>),
  ...(C as unknown as Record<string, React.FC<any>>),
  TapV2,
  ...(V2 as unknown as Record<string, React.FC<any>>),
  ...(V2L as unknown as Record<string, React.FC<any>>),
  Dossier, // v3 dossier format: daily trend Shorts (2026-12-15)
};
