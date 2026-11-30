// Prévia: 2 quadros por cena numa folha só. Uso: node prev.mjs <pasta-do-video>
import { createRequire } from "node:module";
import { resolve } from "node:path";
const { chromium } = createRequire("/home/claude/facilweb-midia/kit/video/narrado/")("playwright");
const pasta = resolve(process.argv[2]);
const b = await chromium.launch({ args: ["--allow-file-access-from-files"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on("console", (m) => { if (/não achada|Error/i.test(m.text())) console.log("console:", m.text()); });
p.on("pageerror", (e) => console.log("erro:", e.message));
await p.goto("file://" + pasta + "/video.html");
await p.waitForFunction("window.pronto === true", null, { timeout: 60000 });
const ev = await p.evaluate("window.EVENTOS.cenas"); const total = await p.evaluate("window.TOTAL");
const ts = [];
ev.forEach((c, i) => { const t1 = i < ev.length - 1 ? ev[i + 1].t0 : total; ts.push(c.t0 + Math.min(0.9, (t1 - c.t0) * 0.3), c.t0 + (t1 - c.t0) * 0.85); });
const fotos = [];
for (const t of ts) { await p.evaluate((t) => window.quadro(t), t); fotos.push(await p.screenshot({ type: "jpeg", quality: 70 })); }
// monta a folha no próprio navegador
const html = `<body style="margin:0;background:#222;display:flex;flex-wrap:wrap;width:${Math.min(ts.length, 6) * 270}px">${fotos.map((f) => `<img src="data:image/jpeg;base64,${f.toString("base64")}" style="width:270px;height:480px">`).join("")}</body>`;
const q = await b.newPage({ viewport: { width: Math.min(ts.length, 6) * 270, height: Math.ceil(ts.length / 6) * 480 } });
await q.setContent(html); await q.waitForTimeout(300);
await q.screenshot({ path: pasta + "/previa.jpg", type: "jpeg", quality: 80 });
await b.close();
console.log("previa", pasta.split("/").pop(), ts.map((t) => t.toFixed(1)).join(" "));
