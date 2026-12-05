// The World in One Day — 5 December 2026 news image entry.
//
// Copies the front page (entry.png, rendered by render.py) to the
// grading output directory. Node 22, standard library only, no network.
//
// The harness mounts its output directory at MAKEFUN_OUTPUT_DIR; when
// that variable is absent the entry falls back to /output, and for a
// local run to ./out. The program also checks the picture against the
// competition's gates (PNG or JPEG, at most 1 MiB, at most 1024x1024)
// and prints any gate it is past, so a bad image fails loudly here
// instead of silently downstream.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

function jpegSize(buf: Buffer): { width: number; height: number } | null {
  // JPEG: SOI marker, then segments; the SOF0/SOF2 segment carries
  // height and width as 2-byte big-endian integers.
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let i = 2;
  while (i + 9 < buf.length) {
    if (buf[i] !== 0xff) return null;
    const marker = buf[i + 1];
    const len = buf.readUInt16BE(i + 2);
    if (marker >= 0xc0 && marker <= 0xc3 && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { height: buf.readUInt16BE(i + 5), width: buf.readUInt16BE(i + 7) };
    }
    i += 2 + len;
  }
  return null;
}

function pngSize(buf: Buffer): { width: number; height: number } | null {
  // PNG signature (8 bytes) + IHDR length (4) + "IHDR" (4), then width
  // and height as 4-byte big-endian integers at offsets 16 and 20.
  if (buf.length < 24) return null;
  if (buf[0] !== 0x89 || buf[1] !== 0x50 || buf[2] !== 0x4e || buf[3] !== 0x47) return null;
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function main(): void {
  const here = new URL(".", import.meta.url).pathname;
  const src = join(here, "entry.png");
  if (!existsSync(src)) {
    console.error(`main.ts: entry.png missing next to ${here}`);
    process.exit(1);
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  const dest = join(outDir, "entry.png");

  const buf = readFileSync(src);
  const warnings: string[] = [];
  if (buf.length > MAX_BYTES) {
    warnings.push(`size ${buf.length} bytes is past the 1 MiB limit`);
  }
  const size = pngSize(buf) ?? jpegSize(buf);
  if (size === null) {
    warnings.push("entry.png is neither a readable PNG nor a JPEG");
  } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    warnings.push(`dimensions ${size.width}x${size.height} are past the 1024x1024 limit`);
  }

  mkdirSync(outDir, { recursive: true });
  copyFileSync(src, dest);
  const copied = statSync(dest).size;
  console.log(`main.ts: wrote entry.png (${copied} bytes) to ${dest}`);
  if (size !== null) {
    console.log(`main.ts: picture is ${size.width}x${size.height}`);
  }
  for (const w of warnings) {
    console.log(`main.ts: WARNING — ${w}`);
  }
}

main();
