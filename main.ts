import { createHash } from "node:crypto";
import { mkdir, readFile, stat, writeFile } from "node:fs/promises";
import { join } from "node:path";

const LIMIT = 1024 * 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const src = join(import.meta.dirname, "entry.png");
const dst = join(outDir, "entry.png");

const bytes = await readFile(src);
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
if (bytes.length > LIMIT) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}

await mkdir(outDir, { recursive: true });
await writeFile(dst, bytes);

// Read back what was written and confirm it matches the source exactly.
const written = await readFile(dst);
if (!written.equals(bytes)) {
  throw new Error(`${dst} does not match entry.png after writing`);
}

const digest = createHash("sha256").update(bytes).digest("hex");
const check = await stat(dst);
console.log(`wrote ${dst} (${check.size} bytes, sha256 ${digest})`);
