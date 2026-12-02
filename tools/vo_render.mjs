// Render every script line with tiny-voca-latam (es-419) on CPU. SPDX-License-Identifier: MIT
// Usage: TINY_VOCA_RENDER=/path/to/tiny-voca-latam/tools/render.mjs node vo_render.mjs FILM_DIR [n,n,...]
// Reads FILM_DIR/script.json (uses tts_input when present, else say), writes FILM_DIR/vo/raw-NN-SPK.wav at speed 1.15.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { pathToFileURL } from "node:url";
const R = process.env.TINY_VOCA_RENDER;
if (!R) { console.error("set TINY_VOCA_RENDER to tiny-voca-latam/tools/render.mjs (https://github.com/LutheranInstitute/tiny-voca-latam)"); process.exit(2); }
const { renderer } = await import(pathToFileURL(R).href);
const D = process.argv[2] || ".";
const raw = JSON.parse(readFileSync(`${D}/script.json`));
const S = Array.isArray(raw) ? raw : raw.lines;
const only = process.argv[3] ? process.argv[3].split(",").map(Number) : null;
const speed = Number(process.env.VO_SPEED || 1.15);
mkdirSync(`${D}/vo`, { recursive: true });
const r = await renderer();
for (const l of S) { if (only && !only.includes(l.n)) continue;
  for (const spk of l.spk.split("+")) {
    const { audio, bytes } = await r.render(l.tts_input || l.say, spk, "es-419", speed);
    writeFileSync(`${D}/vo/raw-${String(l.n).padStart(2, "0")}-${spk}.wav`, bytes);
    console.log(l.n, spk, (audio.length / r.config.sample_rate).toFixed(2)); } }
