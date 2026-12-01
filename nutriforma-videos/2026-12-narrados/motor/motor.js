// Motor dos vídeos narrados do Nutriforma (linha do Piloto 2, aprovada em 29/11/2026).
// Cada vídeo traz window.VOZ (voz.json do Azure) e window.ROT (roteiro). Render: window.quadro(t).
(function () {
const ROT = window.ROT, VOZ = window.VOZ;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lin = (t, a, b) => cl((t - a) / (b - a));
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = x => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); };
const $ = (s, r = document) => r.querySelector(s), set = (el, o) => { for (const k in o) el.style[k] = o[k]; };
const mk = (tag, cls, html, pai) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (pai) pai.appendChild(e); return e; };
function rnd(s) { return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; }
const norm = s => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^a-z0-9.,]/g, "");
const fmt = (n, d = 0) => n.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d }).replace(/,0+$/, "");
const ehVideo = s => /\.(mp4|webm|mov)$/i.test(s);

// ---------- palavras e tempos ----------
const W = VOZ.palavras.map(p => ({ w: p.w.replace(/[.,:?!;]+$/, ""), a: p.a, d: p.d, f: /[.?:!]$/.test(p.w), n: norm(p.w.replace(/[.,:?!;]+$/, "")) }));
const marca = {}; VOZ.marcas.forEach(m => marca[m.nome] = m.t);
const FIMV = VOZ.dur;
const cenas = ROT.cenas.map((c, i) => ({ ...c, i }));
cenas.forEach((c, i) => { c.t0 = c.marca ? marca[c.marca] : (c.t ?? 0); });
cenas.forEach((c, i) => { c.t1 = i < cenas.length - 1 ? cenas[i + 1].t0 : FIMV + 0.6; });
window.TOTAL = FIMV + 0.6;
function em(x, c) { // âncora: número (segundos desde o início da cena), "palavra" ou "palavra#2"
  if (x == null) return c.t0; if (typeof x === "number") return c.t0 + x;
  let [w, k] = String(x).split("#"); k = Number(k || 1); const n = norm(w);
  let achou = 0;
  for (const p of W) { if (p.a >= c.t0 - 0.35 && p.n.startsWith(n)) { achou++; if (achou === k) return p.a; } }
  for (const p of W) if (p.n.startsWith(n)) return p.a;
  console.log("palavra não achada", x); return c.t0;
}
// grupos de legenda (até 3 palavras, quebra em fim de frase ou palavra longa)
const G = []; { let g = [], len = 0; W.forEach((x, i) => { g.push(x); len += x.w.length; if (g.length >= 3 || len > 15 || x.f || i === W.length - 1) { G.push(g); g = []; len = 0; } }); }
const DEST = new Set((ROT.destaques || []).map(norm));

// ---------- fundo vivo ----------
const bg = $("#bg"); const BGS = {};
cenas.forEach(c => { if (c.fundo && !BGS[c.fundo]) { const e = ehVideo(c.fundo) ? mk("video", null, null, bg) : mk("img", null, null, bg); e.src = c.fundo; if (e.tagName === "VIDEO") { e.muted = true; e.preload = "auto"; } BGS[c.fundo] = e; } });
const MB = [{ c: "59,107,255", w: 1000, ax: 300, ay: 420, fx: .21, fy: .17, ox: 200, oy: 300 }, { c: "46,147,194", w: 900, ax: 260, ay: 380, fx: .15, fy: .23, ox: 800, oy: 1300 }, { c: "247,198,74", w: 600, ax: 220, ay: 300, fx: .27, fy: .19, ox: 880, oy: 500 }, { c: "122,77,255", w: 800, ax: 320, ay: 260, fx: .13, fy: .29, ox: 150, oy: 1500 }];
const blobs = MB.map(m => { const b = mk("i", null, null, $("#malha")); set(b, { width: m.w + "px", height: m.w + "px", background: `radial-gradient(circle, rgba(${m.c},.55) 0%, rgba(${m.c},0) 68%)` }); return b; });
const LT = ROT.letreiro || ["NUTRIFORMA ", "DIETA E TREINO ", "NO SEU WHATSAPP "];
["#l1", "#l2", "#l3"].forEach((s, i) => $(s).textContent = LT[i % LT.length].repeat(8));
const pc = $("#part").getContext("2d"); const PR = rnd(991); const PART = Array.from({ length: 46 }, () => ({ x: PR() * 1080, y: PR() * 1920, r: 3 + PR() * 9, v: 30 + PR() * 70, f: PR() * 6, anel: PR() < .35, c: PR() < .25 ? "#f7c64a" : "#ffffff" }));

// ---------- construção das cenas ----------
const palco = $("#palco"); const tarefas = [];
async function seek(v, t) { if (!v.duration) return; t = Math.max(0, Math.min(v.duration - 0.04, t)); if (Math.abs(v.currentTime - t) > 0.001) await new Promise(r => { v.onseeked = () => r(); v.currentTime = t; }); }
function midia(src, pai, cls) { const e = ehVideo(src) ? mk("video", cls, null, pai) : mk("img", cls, null, pai); e.src = src; if (e.tagName === "VIDEO") { e.muted = true; e.preload = "auto"; } return e; }
function pop(el, t, a, extra = "") { const k = back(lin(t, a, a + 0.35)); set(el, { display: t >= a ? "block" : "none", opacity: Math.min(1, k * 1.4), transform: `scale(${0.6 + 0.4 * k}) ${extra}` }); }
function tagsDe(c, pai) { return (c.tags || []).map(g => { const e = mk("div", "tag" + (g.am ? " am" : ""), (g.small ? `<small>${g.small}</small>` : "") + g.txt, pai); set(e, { left: g.x + "px", top: g.y + "px", display: "none" }); return { g, e }; }); }
function atualizaTags(L, c, t) { L.forEach(({ g, e }) => { const a = em(g.em, c); const ate = g.ate != null ? em(g.ate, c) : 1e9; if (t >= ate) { e.style.display = "none"; return; } pop(e, t, a, `rotate(${g.r || 0}deg) translateY(${Math.sin((t - a) * 2) * 8}px)`); }); }

const B = {
  cheia(c, el) {
    el.classList.add("cheia"); const m = midia(c.src, el); mk("div", "sombra", null, el);
    const q = c.interroga ? mk("div", "interroga", "<b>?</b><b>?</b><b>?</b>", el) : null; const L = tagsDe(c, el);
    return t => {
      const z = c.zoom || [1.18, 1.03]; const k = eo(lin(t, c.t0, c.t0 + 0.5)); const s = z[0] + (z[1] - z[0]) * lin(t, c.t0, c.t1);
      set(m, { transform: `translate(-50%,-50%) scale(${s * (1 + 0.15 * (1 - k))}) rotate(${(1 - k) * -3}deg)` });
      if (c.pb) { const a = em(c.pb, c); m.style.filter = t >= a ? `saturate(${1 - 0.85 * lin(t, a, a + 0.3)})` : "none"; }
      if (m.tagName === "VIDEO") tarefas.push(seek(m, (c.ini || 0) + (t - c.t0) * (c.vel || 1)));
      if (c.revela !== false && c.i > 0) el.style.clipPath = `circle(${eo(lin(t, c.t0, c.t0 + 0.35)) * 150}% at 50% 50%)`;
      if (q) { const a = em(c.interroga, c); [...q.children].forEach((b, i) => { const kk = back(lin(t, a + i * 0.12, a + i * 0.12 + 0.3)); set(b, { transform: `translateY(${(1 - kk) * 80}px) rotate(${(i - 1) * 14 + Math.sin(t * 5 + i) * 5}deg) scale(${Math.max(0, kk)})`, opacity: Math.min(1, Math.max(0, kk)) }); }); }
      atualizaTags(L, c, t);
    };
  },
  cartao(c, el) {
    const ca = mk("div", "cartao", null, el); midia(c.src, ca);
    const chips = (c.chips || []).map(h => { const e = mk("div", "chip", h.txt, el); set(e, { left: h.x + "px", top: h.y + "px" }); return { h, e }; });
    return t => {
      const k = back(lin(t, c.t0, c.t0 + 0.45)); set(ca, { transform: `translateY(${(1 - Math.min(k, 1)) * 600}px) rotate(${-3 + (1 - k) * 10}deg) scale(${0.85 + 0.15 * Math.min(k, 1)})` });
      chips.forEach(({ h, e }) => pop(e, t, em(h.em, c), `rotate(${h.r || 0}deg)`));
    };
  },
  divide(c, el) {
    const A = mk("div", "metade a", `<img src="${c.src}"><div class="rot">${c.a.rot}</div><div class="grande">${c.a.grande || "???"}</div>`, el);
    const Bm = mk("div", "metade b", `<img src="${c.src}"><div class="sombra"></div><div class="rot">${c.b.rot}</div><div class="grande"><span class="num">0</span><span class="un"> ${c.b.un || ""}</span></div>`, el);
    const ln = mk("div", "linhaDiv", null, el); const num = $(".num", Bm);
    return t => {
      const kA = eo(lin(t, c.t0, c.t0 + 0.4)), tb = em(c.b.entra, c), kB = eo(lin(t, tb, tb + 0.4));
      set(A, { transform: `translateX(${(1 - kA) * -1080}px)` }); set(Bm, { transform: `translateX(${(1 - kB) * 1080}px)` }); ln.style.transform = `scaleX(${kB})`;
      const a = em(c.b.em, c); const v = (c.b.de || 0) + (c.b.ate - (c.b.de || 0)) * eo(lin(t, a - 0.1, a + 0.8)); num.textContent = fmt(v, c.b.dec || 0);
      const kn = t >= a + 0.8 ? 1 + 0.08 * Math.exp(-6 * (t - a - 0.8)) * Math.cos((t - a - 0.8) * 18) : 1; num.style.transform = `scale(${kn})`;
      $(".grande", A).style.transform = `rotate(${Math.sin(t * 4) * 4}deg)`;
    };
  },
  fone(c, el) {
    let topo = null; if (c.topo) { topo = mk("div", "topo", `<div class="n">${c.topo.n}</div><div class="t">${c.topo.t}</div>`, el); }
    const f = mk("div", "fone" + (c.story ? " story" : ""), null, el); const tela = mk("div", "tela", null, f); const m = midia(c.src, tela);
    const y0 = c.y ?? (c.topo ? 470 : 380); const L = tagsDe(c, el);
    return t => {
      const k = back(lin(t, c.t0, c.t0 + 0.5)), q = t - c.t0, kk = Math.min(k, 1);
      set(f, { left: (c.x ?? 240) + "px", top: (y0 + (1 - kk) * 900) + "px", transform: `perspective(2000px) rotateY(${-12 + 9 * Math.sin(q * 0.7)}deg) rotateX(${5 - 4 * Math.sin(q * 0.5)}deg) rotateZ(${(1 - kk) * 12}deg) scale(${(c.escala || 1) * (0.9 + 0.1 * kk)})` });
      if (m.tagName === "VIDEO") tarefas.push(seek(m, (c.ini || 0) + Math.max(0, q) * (c.vel || 1)));
      if (topo) { const kt = back(lin(t, c.t0 + 0.05, c.t0 + 0.4)); set($(".n", topo), { transform: `scale(${Math.max(0, kt)}) rotate(${(1 - kt) * -60}deg)` }); set($(".t", topo), { opacity: Math.min(1, Math.max(0, kt)), transform: `translateX(${(1 - kt) * 80}px)` }); }
      atualizaTags(L, c, t);
    };
  },
  numero(c, el) {
    const N = mk("div", "numero", `${c.acima ? `<div class="acima">${c.acima}</div>` : ""}<div class="val"><span class="v">0</span><small> ${c.un || ""}</small></div>${c.abaixo ? `<div class="abaixo">${c.abaixo}</div>` : ""}${c.nota ? `<div class="nota">${c.nota}</div>` : ""}`, el);
    const v = $(".v", N), val = $(".val", N); val.style.whiteSpace = "nowrap";
    if (fmt(c.ate, c.dec || 0).length >= 5) { val.style.fontSize = "230px"; $("small", val).style.fontSize = "90px"; }
    return t => {
      const a = em(c.em, c); const x = (c.de || 0) + (c.ate - (c.de || 0)) * eo(lin(t, a - 0.05, a + (c.conta || 0.9))); v.textContent = fmt(x, c.dec || 0);
      const kin = back(lin(t, c.t0, c.t0 + 0.4)); const ac = $(".acima", N); if (ac) set(ac, { opacity: Math.min(1, Math.max(0, kin)), transform: `translateY(${(1 - kin) * 40}px)` });
      const fimc = a + (c.conta || 0.9); const kn = t >= fimc ? 1 + 0.07 * Math.exp(-6 * (t - fimc)) * Math.cos((t - fimc) * 18) : 0.85 + 0.15 * lin(t, a - 0.2, a); val.style.transform = `scale(${kn})`;
      const ab = $(".abaixo", N); if (ab) { const k2 = back(lin(t, fimc - 0.2, fimc + 0.2)); set(ab, { opacity: Math.min(1, Math.max(0, k2)), transform: `scale(${0.8 + 0.2 * k2})` }); }
      const nt = $(".nota", N); if (nt) { const k3 = eo(lin(t, em(c.nota_em ?? c.em, c) + 0.4, em(c.nota_em ?? c.em, c) + 0.8)); set(nt, { opacity: k3 }); }
    };
  },
  linha(c, el) {
    const its = c.itens.map((it, i) => { const e = mk("div", "item", `<img src="${it.img}"><div><div class="hora">${it.hora}</div><div class="nome">${it.nome}</div></div><div class="kc">${it.kcal}</div>`, el); set(e, { top: (300 + i * 236) + "px" }); return { it, e }; });
    let anel = null; if (c.total) { anel = mk("div", "anel", `<svg viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" fill="none" stroke="#ffffff26" stroke-width="34"/><circle class="arc" cx="200" cy="200" r="170" fill="none" stroke="#f7c64a" stroke-width="34" stroke-linecap="round" transform="rotate(-90 200 200)" stroke-dasharray="1068" stroke-dashoffset="1068"/></svg><div class="c"><b>0</b><span>${c.total.rotulo}</span></div>`, el); anel.style.top = (300 + c.itens.length * 236 + 20) + "px"; }
    return t => {
      its.forEach(({ it, e }, i) => { const a = em(it.em, c); const k = back(lin(t, a, a + 0.4)); set(e, { opacity: Math.min(1, Math.max(0, k)), transform: `translateX(${(1 - Math.min(k, 1)) * (i % 2 ? 900 : -900)}px) rotate(${(i % 2 ? 1.5 : -1.5)}deg)` }); });
      if (anel) { const T = c.total, a = em(T.em, c); const p = eo(lin(t, a, a + 1.1)); const v = (T.de || 0) + (T.ate - (T.de || 0)) * p; $("b", anel).textContent = fmt(v); $(".arc", anel).setAttribute("stroke-dashoffset", (1068 * (1 - v / T.max)).toFixed(1)); const k = back(lin(t, a - 0.3, a + 0.1)); anel.style.transform = `scale(${Math.max(0, k)})`; }
    };
  },
  grade(c, el) {
    const ti = mk("div", "gtitulo", c.titulo, el);
    const cols = c.cols || 2; const its = c.itens.map((it, i) => { const e = mk("div", "gitem", `<i>✓</i>${it.txt}`, el); if (cols === 1) set(e, { left: "60px", width: "960px", top: (540 + i * 170) + "px" }); else set(e, { left: (60 + (i % 2) * 510) + "px", top: (560 + Math.floor(i / 2) * 184) + "px" }); return { it, e, i }; });
    return t => {
      const k = back(lin(t, c.t0, c.t0 + 0.4)); set(ti, { opacity: Math.min(1, Math.max(0, k)), transform: `translateY(${(1 - k) * 40}px)` });
      its.forEach(({ it, e, i }) => { const kin = back(lin(t, c.t0 + 0.15 + i * 0.06, c.t0 + 0.5 + i * 0.06)); const on = it.em && t >= em(it.em, c); e.classList.toggle("on", !!on); const kp = on ? 1 + 0.12 * Math.exp(-7 * (t - em(it.em, c))) : 1; set(e, { opacity: Math.min(1, Math.max(0, kin)), transform: `scale(${Math.max(0, kin) * kp})` }); });
    };
  },
  barras(c, el) {
    const ti = mk("div", "gtitulo", c.titulo, el);
    const bs = c.barras.map((b, i) => { const e = mk("div", "barra", `<div class="l"><span>${b.rot}</span><b class="v">0/${b.max}</b></div><div class="trilho"><div class="enche"></div></div>`, el); e.style.top = (560 + i * 240) + "px"; return { b, e }; });
    let selo = null; if (c.selo) { selo = mk("div", "selo", c.selo.txt, el); selo.style.top = (c.selo.y || 1080) + "px"; }
    return t => {
      const k = back(lin(t, c.t0, c.t0 + 0.4)); set(ti, { opacity: Math.min(1, Math.max(0, k)), transform: `translateY(${(1 - k) * 40}px)` });
      bs.forEach(({ b, e }, i) => { const kin = back(lin(t, c.t0 + 0.2 + i * 0.12, c.t0 + 0.6 + i * 0.12)); const a = em(b.em, c); const v = Math.round((b.de || 0) + (b.ate - (b.de || 0)) * eo(lin(t, a, a + (b.conta || 1.2)))); $(".v", e).textContent = `${v}/${b.max}`; $(".enche", e).style.width = (100 * v / b.max) + "%"; e.classList.toggle("cheia", v >= b.max); set(e, { opacity: Math.min(1, Math.max(0, kin)), transform: `translateX(${(1 - Math.min(kin, 1)) * -900}px)` }); });
      if (selo) { const a = em(c.selo.em, c); const ks = back(lin(t, a, a + 0.4)); set(selo, { display: t >= a ? "block" : "none", transform: `translateX(-50%) rotate(${-4 + (1 - ks) * 20}deg) scale(${Math.max(0, ks)})` }); }
    };
  },
  fim(c, el) {
    const F = $("#fim"); F.innerHTML = `<div class="disco"><img src="../motor/nutriforma-simbolo.png"></div><div class="h">${c.titulo || 'Dieta e treino<br>no seu <span class="am">WhatsApp</span>'}</div><p>${c.sub || "Calorias por foto, treino do dia<br>e a sua tabela nutricional"}</p><div class="nota">${c.nota || "7 dias grátis, sem cartão"}</div>`;
    return t => {
      F.style.display = t >= c.t0 ? "flex" : "none"; if (t < c.t0) return;
      const kd = back(lin(t, c.t0 + 0.05, c.t0 + 0.45)); $(".disco", F).style.transform = `scale(${Math.max(0, kd)}) rotate(${(1 - kd) * -90}deg)`;
      [[".h", em(c.titulo_em, c) - 0.1], ["p", em(c.titulo_em, c) + 0.5], [".nota", em(c.nota_em, c) - 0.15]].forEach(([s, a]) => { const k = back(lin(t, a, a + 0.4)); set($(s, F), { opacity: Math.min(1, Math.max(0, k)), transform: `translateY(${(1 - Math.min(k, 1)) * 40}px) scale(${0.9 + 0.1 * k})` }); });
    };
  },
};

// ---------- cenas novas (01/12/2026): visor de câmera que reconhece o prato e corrida "na mão × foto" ----------
B.scan = function (c, el) {
  const V = c.visor || { x: 60, y: 300, w: 960 };
  const vis = mk("div", "visor", null, el); set(vis, { left: V.x + "px", top: V.y + "px", width: V.w + "px", height: V.w + "px" });
  const im = midia(c.src, vis); const lz = mk("div", "laser", null, vis); const brilho = mk("div", "brilhoV", null, vis);
  const cantos = [0, 1, 2, 3].map(i => mk("div", "canto c" + i, null, el));
  const rotulo = c.rotulo ? mk("div", "rotuloV", c.rotulo, el) : null;
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg"); svg.setAttribute("class", "fios"); svg.setAttribute("viewBox", "0 0 1080 1920"); el.appendChild(svg);
  const P = (c.pontos || []).map(p => {
    const px = V.x + p.x * V.w, py = V.y + p.y * V.w;
    const d = mk("div", "ponto", null, el); set(d, { left: (px - 22) + "px", top: (py - 22) + "px" });
    const ln = document.createElementNS("http://www.w3.org/2000/svg", "line"); ln.setAttribute("x1", px); ln.setAttribute("y1", py); svg.appendChild(ln);
    const tg = mk("div", "tag tagScan" + (p.am ? " am" : ""), (p.small ? `<small>${p.small}</small>` : "") + p.txt, el); set(tg, { left: p.tx + "px", top: p.ty + "px" });
    return { p, px, py, d, ln, tg };
  });
  return t => {
    const a = em(c.mira, c), kin = back(lin(t, c.t0, c.t0 + 0.5));
    set(vis, { transform: `scale(${0.85 + 0.15 * Math.min(kin, 1.05)})`, opacity: Math.min(1, Math.max(0, kin * 1.5)) });
    set(im, { transform: `scale(${1.12 - 0.08 * lin(t, c.t0, c.t1)})` });
    // cantos do visor: abertos e soltos até a palavra da foto, depois travam no prato
    const ks = back(lin(t, a - 0.15, a + 0.2)); const folga = 70 * (1 - Math.min(ks, 1)) + 10 * Math.sin(t * 6) * (1 - lin(t, a - 0.2, a));
    [[V.x - 20 - folga, V.y - 20 - folga], [V.x + V.w - 100 + 20 + folga, V.y - 20 - folga], [V.x - 20 - folga, V.y + V.w - 100 + 20 + folga], [V.x + V.w - 100 + 20 + folga, V.y + V.w - 100 + 20 + folga]].forEach(([x, y], i) => set(cantos[i], { left: x + "px", top: y + "px", opacity: Math.min(1, Math.max(0, kin)), borderColor: t >= a ? "#f7c64a" : "#ffffff" }));
    if (rotulo) set(rotulo, { opacity: Math.min(1, Math.max(0, kin)), left: V.x + "px", top: (V.y + V.w + 26) + "px" });
    brilho.style.opacity = t >= a ? 0.9 * Math.exp(-5 * (t - a)) : 0;
    // laser varre o prato depois da foto
    const v0 = em(c.varre ?? 1.0, c), kv = lin(t, v0, v0 + (c.varre_dur || 1.1));
    set(lz, { top: (kv * 100) + "%", opacity: kv > 0 && kv < 1 ? 1 : 0 });
    P.forEach(({ p, px, py, d, ln, tg }) => {
      const b = em(p.em, c), kp = back(lin(t, b - 0.1, b + 0.25)), on = t >= b - 0.1;
      set(d, { display: on ? "block" : "none", transform: `scale(${Math.max(0, kp) * (1 + 0.15 * Math.sin((t - b) * 7))})` });
      const kt = back(lin(t, b, b + 0.35)); set(tg, { display: t >= b ? "block" : "none", opacity: Math.min(1, kt * 1.4), transform: `scale(${0.6 + 0.4 * kt}) rotate(${p.r || 0}deg)` });
      const r = tg.getBoundingClientRect ? null : null; const cx = p.tx + (p.lx ?? 60), cy = p.ty + (p.ly ?? 50); const kl = eo(lin(t, b, b + 0.3));
      ln.setAttribute("x2", px + (cx - px) * kl); ln.setAttribute("y2", py + (cy - py) * kl); ln.style.opacity = on ? 1 : 0;
    });
  };
};
B.corrida = function (c, el) {
  const ti = mk("div", "gtitulo", c.titulo, el);
  const E = mk("div", "pista esq", `<div class="cab">${c.esq.rot}</div><div class="linhas"></div><div class="ampulheta">⏳</div>`, el);
  const D = mk("div", "pista dir", `<div class="cab">${c.dir.rot}</div><div class="fotoD"><img src="${c.src}"></div><div class="ok">✓</div><div class="res">${c.dir.res}</div>`, el);
  const linhas = c.esq.itens.map(x => { const r = mk("div", "busca", `<span class="lupa">🔍</span><span class="txt"></span><span class="cur">|</span><div class="porc">Porção?<b>⌄</b></div>`, $(".linhas", E)); return { x, r }; });
  return t => {
    const k = back(lin(t, c.t0, c.t0 + 0.4)); set(ti, { opacity: Math.min(1, Math.max(0, k)), transform: `translateY(${(1 - k) * 40}px)` });
    const ke = back(lin(t, c.t0 + 0.1, c.t0 + 0.5)), kd = back(lin(t, c.t0 + 0.2, c.t0 + 0.6));
    set(E, { opacity: Math.min(1, Math.max(0, ke)), transform: `translateX(${(1 - Math.min(ke, 1)) * -600}px) rotate(-2deg)` });
    set(D, { opacity: Math.min(1, Math.max(0, kd)), transform: `translateX(${(1 - Math.min(kd, 1)) * 600}px) rotate(2deg)` });
    const passo = c.esq.passo || 0.75; const t0 = c.t0 + 0.45;
    linhas.forEach(({ x, r }, i) => {
      const a = t0 + i * passo, q = lin(t, a, a + passo * 0.6); r.style.display = t >= a ? "flex" : "none";
      $(".txt", r).textContent = x.slice(0, Math.round(q * x.length)); $(".cur", r).style.opacity = q < 1 && Math.sin(t * 20) > 0 ? 1 : 0;
      const kp = back(lin(t, a + passo * 0.6, a + passo * 0.9)); set($(".porc", r), { opacity: Math.min(1, Math.max(0, kp)), transform: `scale(${0.7 + 0.3 * Math.min(kp, 1)})` });
    });
    set($(".ampulheta", E), { transform: `rotate(${Math.floor(t * 1.2) * 180 + 180 * eio((t * 1.2) % 1)}deg)` });
    const f = em(c.dir.em, c), kf = back(lin(t, f - 0.05, f + 0.3)), ko = back(lin(t, f + 0.35, f + 0.65));
    set($(".fotoD", D), { opacity: t >= f - 0.05 ? 1 : 0.15, transform: `scale(${t >= f - 0.05 ? 0.8 + 0.2 * Math.min(kf, 1.1) : 0.8})`, filter: t >= f - 0.05 ? "none" : "grayscale(1) blur(6px)" });
    set($(".ok", D), { transform: `scale(${Math.max(0, ko)}) rotate(${(1 - ko) * -40}deg)` }); set($(".res", D), { opacity: Math.min(1, Math.max(0, ko)), transform: `translateY(${(1 - Math.min(ko, 1)) * 30}px)` });
    $(".brilhoD", D);
  };
};

// ---------- cenas novas (01/12/2026): câmera das fotos do corpo (como no app) e cartão das medidas ----------
const SIL_FRENTE = '<ellipse cx="50" cy="22" rx="9" ry="11"/><path d="M41 34 Q50 38 59 34 L74 42 L84 92 L77 94 L68 58 L66 98 L64 188 L54 188 L51 112 L49 112 L46 188 L36 188 L34 98 L32 58 L23 94 L16 92 L26 42 Z"/>';
const SIL_LADO = '<ellipse cx="50" cy="22" rx="9" ry="11"/><path d="M46 34 L56 34 Q62 44 60 60 Q64 78 60 98 L62 188 L50 188 L48 112 L45 188 L38 188 L40 98 Q36 78 40 60 Q38 44 46 34 Z"/>';
B.camcorpo = function (c, el) {
  const P = c.painel || { x: 160, y: 250, w: 760, h: 1150 };
  const cam = mk("div", "cam", null, el); set(cam, { left: P.x + "px", top: P.y + "px", width: P.w + "px", height: P.h + "px" });
  const v = midia(c.src, cam, "camVid");
  const sil = mk("div", "camSil", `<svg viewBox="0 0 100 200"><g fill="none" stroke="white" stroke-opacity="0.85" stroke-width="1.2" stroke-dasharray="3 2">${SIL_FRENTE}</g></svg>`, cam);
  const anel = mk("div", "camAnel", "<i></i><span>Medindo a cintura…</span>", cam);
  const topo = mk("div", "camTopo", "Foto 1 de 2: de frente", cam);
  const pe = mk("div", "camPe", `<p>Ótimo! Fique parado…</p><div class="disparo"></div>`, cam);
  const conta = mk("div", "camConta", "", cam); const brilho = mk("div", "brilhoV", null, cam);
  const th = mk("div", "camThumb", `<div class="tv"></div><b>✓</b>`, el); const thv = midia(c.src, $(".tv", th));
  let modo = "";
  return t => {
    const kin = back(lin(t, c.t0, c.t0 + 0.5)); set(cam, { opacity: Math.min(1, Math.max(0, kin * 1.4)), transform: `scale(${0.88 + 0.12 * Math.min(kin, 1.04)})` });
    const f1 = em(c.foto1, c), ld = em(c.lado, c), f2 = em(c.foto2 ?? 0, c);
    const tv = (c.ini || 0) + (Math.min(t, f1) - c.t0) * (c.vel || 0.3);
    tarefas.push(seek(v, tv)); tarefas.push(seek(thv, (c.ini || 0) + (f1 - c.t0) * (c.vel || 0.3)));
    // contagem 3-2-1 antes da 1ª foto
    const dc = f1 - t; conta.textContent = dc > 0 && dc <= 1.2 ? String(Math.ceil(dc / 0.4)) : "";
    conta.style.transform = `scale(${dc > 0 ? 1.25 - 0.25 * eo((1.2 - dc) % 0.4 / 0.4) : 1})`;
    const novo = t >= ld ? "lado" : "frente";
    if (novo !== modo) { modo = novo; topo.textContent = novo === "lado" ? "Foto 2 de 2: de lado" : "Foto 1 de 2: de frente"; $("g", sil).innerHTML = novo === "lado" ? SIL_LADO : SIL_FRENTE; }
    const kl = eo(lin(t, ld - 0.1, ld + 0.25)); v.style.opacity = 1 - kl; cam.style.background = "#000";
    set(sil, { opacity: 0.9 });
    let fl = 0; [f1, f2].forEach(a => { if (t >= a) fl = Math.max(fl, 0.95 * Math.exp(-6 * (t - a))); }); brilho.style.opacity = fl;
    $("p", pe).textContent = t >= ld ? (t >= f2 ? "Pronto! Medindo no seu celular…" : "Agora de lado. Fique parado…") : (t >= f1 ? "Foto 1 ✓" : "Ótimo! Fique parado…");
    const kt = back(lin(t, f1 + 0.25, f1 + 0.6)); set(th, { display: t >= f1 + 0.25 ? "block" : "none", left: (P.x + P.w - 210) + "px", top: (P.y + 90) + "px", transform: `scale(${Math.max(0, kt)}) rotate(${4 - (1 - kt) * 20}deg)` });
    const ka = lin(t, ld + 0.2, ld + 0.5); set(anel, { opacity: ka, transform: `translate(-50%,-50%) scale(${0.9 + 0.08 * Math.sin(t * 6)})` });
  };
};
B.medida = function (c, el) {
  const C = mk("div", "medCard", `<div class="mt">${c.titulo || "Suas medidas"}</div><div class="mg"><div><small>Cintura</small><b class="v1">0</b><span>cm</span></div><div><small>Gordura (estimativa)</small><b class="v2">0</b><span>%</span></div></div><div class="mn">Estimativa, não é exame</div>`, el);
  const selo = mk("div", "medSelo", c.selo || "🔒 As fotos ficam só no seu celular", el);
  return t => {
    const k = back(lin(t, c.t0, c.t0 + 0.45)); set(C, { opacity: Math.min(1, Math.max(0, k)), transform: `translateY(${(1 - Math.min(k, 1)) * 500}px) rotate(${-2 + (1 - k) * 8}deg)` });
    const a1 = em(c.em1, c), a2 = em(c.em2, c);
    $(".v1", C).textContent = t < a1 - 0.05 ? "–" : fmt(c.cintura * (0.7 + 0.3 * eo(lin(t, a1 - 0.05, a1 + 0.8))), 1);
    const p2 = eo(lin(t, a2 - 0.05, a2 + 0.8)); $(".v2", C).textContent = t < a2 - 0.05 ? "–" : `${Math.round(c.gmin * (0.6 + 0.4 * p2))}–${Math.round(c.gmax * (0.6 + 0.4 * p2))}`;
    const as = em(c.selo_em, c), ks = back(lin(t, as, as + 0.4)); set(selo, { display: t >= as ? "block" : "none", transform: `translateX(-50%) rotate(${-3 + (1 - ks) * 15}deg) scale(${Math.max(0, ks)})` });
  };
};
cenas.forEach(c => { c.el = mk("div", "cena", null, palco); c.up = B[c.tipo](c, c.el); });

// ---------- legenda ----------
const leg = $("#leg");
function legenda(t, c) {
  const gi = G.findIndex((g, i) => t >= g[0].a - 0.05 && (i === G.length - 1 || t < G[i + 1][0].a - 0.05));
  if (gi < 0 || !c || c.tipo === "fim" || c.sem_legenda) { leg.innerHTML = ""; leg.dataset.g = ""; return; }
  const g = G[gi]; if (leg.dataset.g != gi) { leg.innerHTML = g.map(x => `<span>${x.w}</span>`).join(""); leg.dataset.g = gi; }
  const sp = [...leg.children];
  g.forEach((x, j) => { const k = back(lin(t, x.a - 0.04, x.a + 0.16)); const vis = t >= x.a - 0.04; set(sp[j], { opacity: vis ? 1 : 0, transform: `scale(${vis ? 0.75 + 0.25 * Math.min(k, 1.08) : 0.7})`, color: DEST.has(x.n) ? "#f7c64a" : "#fff" }); });
  const u = g[g.length - 1]; const fimg = u.a + u.d + 0.4; leg.style.opacity = gi < G.length - 1 ? 1 : 1 - lin(t, fimg, fimg + 0.2);
  leg.style.top = (c.legenda_y || 1440) + "px"; leg.style.fontSize = (c.legenda_tam || 88) + "px";
}

// ---------- quadro ----------
window.quadro = async function (t) {
  tarefas.length = 0;
  const atual = cenas.find(c => t >= c.t0 && t < c.t1) || cenas[cenas.length - 1];
  // fundo
  for (const k in BGS) { let a = 0; cenas.forEach(c => { if (c.fundo === k) a = Math.max(a, lin(t, c.t0 - 0.25, c.t0 + 0.25) * (1 - lin(t, c.t1 - 0.25, c.t1 + 0.1))); }); const e = BGS[k]; set(e, { opacity: a, transform: `translate(-50%,-50%) scale(${1.05 + 0.05 * Math.sin(t * 0.3)})` }); if (a > 0 && e.tagName === "VIDEO") tarefas.push(seek(e, 2 + t * 0.8)); }
  blobs.forEach((b, i) => { const m = MB[i]; set(b, { left: (m.ox + m.ax * Math.sin(t * m.fx * 2.2 + i) - m.w / 2) + "px", top: (m.oy + m.ay * Math.cos(t * m.fy * 2.2 + i * 2) - m.w / 2) + "px" }); });
  $("#raios").style.transform = `rotate(${t * 6}deg)`;
  [["#l1", 360, -1], ["#l2", 820, 1], ["#l3", 1280, -1]].forEach(([id, y, d]) => set($(id), { top: y + "px", opacity: atual.tipo === "fim" ? 0.9 : 0.55, transform: `rotate(-8deg) translateX(${d * ((t * 140) % 1800) - 900 * (d > 0 ? 1 : 0)}px)` }));
  pc.clearRect(0, 0, 1080, 1920); PART.forEach(p => { const y = ((p.y - p.v * t) % 1920 + 1920) % 1920, x = p.x + Math.sin(t * 0.8 + p.f) * 30; pc.globalAlpha = 0.35 + 0.25 * Math.sin(t * 2 + p.f); pc.strokeStyle = p.c; pc.fillStyle = p.c; pc.lineWidth = 3; pc.beginPath(); pc.arc(x, y, p.r, 0, 7); p.anel ? pc.stroke() : pc.fill(); }); pc.globalAlpha = 1;
  // cenas
  cenas.forEach(c => {
    const on = t >= c.t0 && t < c.t1 + 0.35; if (c.tipo !== "fim") c.el.style.display = on ? "block" : "none";
    if (!on && c.tipo !== "fim") return;
    if (c.tipo !== "fim") { const ko = eio(lin(t, c.t1, c.t1 + 0.35)); set(c.el, { opacity: 1 - ko, transform: ko ? `translateY(${-ko * 140}px) scale(${1 - ko * 0.05})` : "none" }); }
    c.up(t);
  });
  legenda(t, atual);
  set($("#barraP"), { width: (1080 * cl(t / FIMV)) + "px" }); $("#selo").style.opacity = atual.tipo === "fim" ? 1 - lin(t, atual.t0, atual.t0 + 0.3) : 1;
  let fl = 0; cenas.forEach(c => { if (c.i > 0 && t >= c.t0) fl = Math.max(fl, 0.4 * Math.exp(-14 * (t - c.t0))); }); (ROT.flashes || []).forEach(x => { const a = em(x, cenas[0]); if (t >= a) fl = Math.max(fl, 0.45 * Math.exp(-14 * (t - a))); }); $("#flash").style.opacity = fl;
  let sh = 0; [0.02].concat((ROT.tremidas || []).map(x => em(x, cenas[0]))).forEach(a => { if (t >= a) sh += Math.exp(-9 * (t - a)) * Math.sin((t - a) * 70) * 10; }); $("#cena").style.transform = `translate(${sh}px,${sh * 0.6}px)`;
  await Promise.all(tarefas);
};
window.EVENTOS = { cenas: cenas.map(c => ({ tipo: c.tipo, t0: c.t0 })), em: (x) => em(x, cenas[0]) };
const vids = [...document.querySelectorAll("video")];
Promise.all([...document.images].map(i => i.complete ? 1 : new Promise(r => { i.onload = r; i.onerror = r; })).concat(vids.map(v => new Promise(r => { if (v.readyState >= 2) r(); else { v.onloadeddata = r; v.onerror = r; } })))).then(() => { window.pronto = true; });
})();
