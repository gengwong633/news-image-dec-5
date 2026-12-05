// News-image entry (Node 22, standard library only): this program copies the
// entry.png beside it to /output/entry.png. The image itself is the entry: a
// newspaper front page summing up Saturday 5 December 2026, rendered from
// render.html in this repository with headless Chrome. The gate accepts a
// whole PNG or JPEG of at most 1 MiB and 1024 by 1024 pixels; this program
// copies the file either way, but prints each limit it is past to stderr so
// a local run shows the problem before submission.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, statSync } from 'node:fs';
import { closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const SRC = new URL('./entry.png', import.meta.url);
const LIMITS = { maxBytes: 1048576, maxWidth: 1024, maxHeight: 1024 };

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, join(OUT_DIR, 'entry.png'));

// Say what landed, so a local run shows the copy worked without opening the file.
const landed = statSync(join(OUT_DIR, 'entry.png'));
console.log(`main.ts: wrote entry.png (${landed.size.toLocaleString('en-US')} bytes) to ${OUT_DIR}`);

for (const line of gateProblems(SRC)) console.error(line);

// ---- gate check: the limits from the competition's gate, checked locally ----

/** One line per gate limit the picture at `file` is past; none when it is within them. */
function gateProblems(file: URL): string[] {
  const fd = openSync(file, 'r');
  let size: number;
  let head: Buffer;
  try {
    size = fstatSync(fd).size;
    head = Buffer.alloc(Math.min(size, 4 * 1024 * 1024));
    head = head.subarray(0, readSync(fd, head, 0, head.length, 0));
  } finally {
    closeSync(fd);
  }
  const name = decodeURIComponent(file.pathname.slice(file.pathname.lastIndexOf('/') + 1));
  const dims = imageDims(head);
  const problems: string[] = [];
  if (size > LIMITS.maxBytes) {
    problems.push(`${name} is ${size.toLocaleString('en-US')} bytes (max ${LIMITS.maxBytes.toLocaleString('en-US')})`);
  }
  if (dims === null) {
    problems.push(`${name} is neither a PNG nor a JPEG whose size can be read`);
  } else if (dims.width > LIMITS.maxWidth || dims.height > LIMITS.maxHeight) {
    problems.push(`${name} is ${dims.width}x${dims.height} pixels (max ${LIMITS.maxWidth}x${LIMITS.maxHeight})`);
  }
  if (problems.length === 0) return [];
  const facts = dims === null ? `${size.toLocaleString('en-US')} bytes` : `${size.toLocaleString('en-US')} bytes, ${dims.width}x${dims.height} pixels`;
  return [`main.ts: copied ${name} (${facts}), but the gate refuses it:`, ...problems.map((p) => `  ${p}`)];
}

/** Width and height from a PNG IHDR or a JPEG frame header, or null when neither. */
function imageDims(b: Uint8Array): { width: number; height: number } | null {
  const u16 = (at: number): number => (b[at]! << 8) | b[at + 1]!;
  const u32 = (at: number): number => ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
  const pngMagic = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length >= 24 && pngMagic.every((v, i) => b[i] === v) && String.fromCharCode(...b.subarray(12, 16)) === 'IHDR') {
    return { width: u32(16), height: u32(20) };
  }
  if (b.length < 3 || b[0] !== 0xff || b[1] !== 0xd8 || b[2] !== 0xff) return null;
  // Walk the JPEG segments to the first frame header (SOF0-SOF15 except DHT, JPG, DAC).
  let at = 2;
  while (at + 9 <= b.length && b[at] === 0xff) {
    const marker = b[at + 1]!;
    if (marker === 0xff) at += 1;
    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;
    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: u16(at + 7), height: u16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;
    else at += 2 + u16(at + 2);
  }
  return null;
}
