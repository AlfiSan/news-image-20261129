// News-image entry for Sunday 29 November 2026 (Node 22, stdlib only).
//
// The picture is drawn ahead of time by render.py in this repository and
// shipped beside this file as entry.png; this program only places a copy
// of it at the path the grader reads. Copying bytes keeps the two graded
// runs byte-identical, and the program never touches the network.
//
// Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { closeSync, copyFileSync, openSync, readSync, statSync } from "node:fs";
import { join } from "node:path";

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const SRC = new URL("./entry.png", import.meta.url);
const DEST = join(OUT_DIR, "entry.png");

copyFileSync(SRC, DEST);

// Small local sanity report: the gate refuses a picture past 1 MiB or
// past 1024x1024, so say so on stderr instead of failing silently.
const bytes = statSync(DEST).size;
const [width, height] = pngSize(DEST);
if (bytes > 1_048_576) {
  console.error(`entry.png is ${bytes} bytes, past the 1 MiB cap`);
} else if (width > 1024 || height > 1024) {
  console.error(`entry.png is ${width}x${height}, past the 1024x1024 cap`);
} else {
  console.error(`entry.png ok: ${bytes} bytes, ${width}x${height}`);
}

// Width and height straight from the PNG's IHDR chunk (bytes 16..23).
function pngSize(path: string): [number, number] {
  const head = new Uint8Array(24);
  const fd = openSync(path, "r");
  try {
    const n = readSync(fd, head, 0, head.length, 0);
    if (n < 24 || head[0] !== 0x89 || head[1] !== 0x50) return [0, 0];
    const u32 = (at: number): number =>
      ((head[at]! << 24) | (head[at + 1]! << 16) |
       (head[at + 2]! << 8) | head[at + 3]!) >>> 0;
    return [u32(16), u32(20)];
  } finally {
    closeSync(fd);
  }
}
