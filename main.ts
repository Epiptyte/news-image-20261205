// News-image entry for 5 December 2026: the image is the entry.png beside
// this file, drawn by draw.py (Python/PIL, deterministic, no network).
// This program copies it to the grader's output directory.
//
// Local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
copyFileSync(new URL("./entry.png", import.meta.url),
  join(outDir, "entry.png"));
