// Renderiza uma página HTML animada (window.quadro(t), window.TOTAL) em PNGs e junta num MP4 mudo.
// Uso: node render.mjs pagina.html saida.mp4 [--previa t1,t2,...] [--de s --ate s]
import { createRequire } from "node:module";
import { mkdirSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
const { chromium } = createRequire("/home/claude/facilweb-midia/kit/video/narrado/")("playwright");
const args = process.argv.slice(2);
const [pag, saida] = args;
const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const b = await chromium.launch({ args: ["--allow-file-access-from-files", "--autoplay-policy=no-user-gesture-required"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.goto("file://" + resolve(pag));
await p.waitForFunction("window.pronto === true", null, { timeout: 60000 });
await p.evaluate("document.fonts.ready");
const total = await p.evaluate("window.TOTAL");
const prev = opt("--previa");
if (prev) {
  const ts = prev.split(",").map(Number);
  const q = saida.replace(/\.(mp4|jpg)$/, "");
  mkdirSync(q, { recursive: true });
  for (const t of ts) { await p.evaluate((t) => window.quadro(t), t); await p.screenshot({ path: `${q}/t${t.toFixed(2)}.png` }); }
  await b.close();
  console.log("previa ok", ts.length);
  process.exit(0);
}
const q = `/tmp/rq_${process.pid}`; rmSync(q, { recursive: true, force: true }); mkdirSync(q, { recursive: true });
const de = Number(opt("--de") ?? 0), ate = Number(opt("--ate") ?? total);
const n0 = Math.round(de * 30), n1 = Math.round(ate * 30);
for (let i = n0; i < n1; i++) {
  await p.evaluate((t) => window.quadro(t), i / 30);
  await p.screenshot({ path: `${q}/f${String(i - n0).padStart(5, "0")}.jpg`, type: "jpeg", quality: 92 });
  if (i % 60 === 0) console.log("quadro", i, "/", n1);
}
await b.close();
execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", "30", "-i", `${q}/f%05d.jpg`, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", saida]);
rmSync(q, { recursive: true, force: true });
console.log("ok", saida, n1 - n0, "quadros");
