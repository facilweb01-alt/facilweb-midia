"""Editor de reels do Nutriforma (28/11/2026; v3 em 29/11: cena "numero" e imagem parada no celular): pessoas reais (b-roll) + o app num celular.

Uso: python3 editor.py roteiro.json [--previa]
Roteiro:
{
  "saida": "saida/reel-casa.mp4", "musica": "A", "bpm": 124,
  "cenas": [
    {"tipo": "broll", "clip": "broll/raw/casa_4487994.mp4", "ini": 2.0, "beats": 4, "vel": 1.0, "zoom": [1.0, 1.12],
     "texto": ["Treina *em casa*"], "pos": "baixo"},
    {"tipo": "fone", "clip": "gravacoes/casa-cronometro.mp4", "ini": 1.0, "beats": 7, "vel": 1.6,
     "fundo": "broll/raw/casa_9001924.mp4", "fundo_ini": 3.0, "texto": ["Cronômetro guia", "*cada exercício*"], "pos": "topo"},
    {"tipo": "final", "beats": 8, "titulo": ["Treino em casa", "no *Nutriforma*"], "sub": "...", "cta": "7 dias grátis"}
  ]
}
Texto: *palavra* sai na cor de destaque. Nada importante nos 160 px do topo nem nos 300 px de baixo.
"""
import json, math, os, subprocess, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE_TIT = "/home/claude/nutriforma/src/lib/semana/fontes/bricolage-700.ttf"
FONTE_TXT = "/home/claude/nutriforma/src/lib/semana/fontes/bricolage-400.ttf"
COBALTO = (31, 63, 168)
ESCURO = (16, 32, 98)
AGUA = (46, 147, 194)
DESTAQUE = (247, 198, 74)
BRANCO = (255, 255, 255)
LOGO = "/home/claude/nutriforma/public/marca/nutriforma-simbolo.png"


def ease_out(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = min(max(t, 0.0), 1.0)
    c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


# ------------------------------------------------------------------ leitura de vídeo
def ler_clip(caminho, ini, n, vel=1.0):
    """Gera n quadros 1080x1920 (cobrindo a tela) a partir de ini, na velocidade vel."""
    filtro = f"setpts=PTS/{vel},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if caminho.lower().endswith((".png", ".jpg", ".jpeg")):
        filtro = f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0xd6e0f5"
        cmd = ["ffmpeg", "-loglevel", "error", "-loop", "1", "-t", str(n / FPS + 1), "-i", caminho, "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    else:
        cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(ini), "-i", caminho, "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    ultimo = None
    for _ in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            if ultimo is None:
                ultimo = np.zeros((H, W, 3), np.uint8)
            yield ultimo.copy()
            continue
        ultimo = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        yield ultimo
    p.stdout.close()
    p.kill()


def zoom(img, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-3:
        return img
    w, h = int(W / z), int(H / z)
    x0 = int(min(max(cx * W - w / 2, 0), W - w))
    y0 = int(min(max(cy * H - h / 2, 0), H - h))
    return cv2.resize(img[y0:y0 + h, x0:x0 + w], (W, H), interpolation=cv2.INTER_LINEAR)


def gradar(img):
    """Cor dos reels: contraste suave, um pouco mais quente e vinheta."""
    f = img.astype(np.float32)
    f = (f - 128) * 1.06 + 128 + 4
    f[..., 0] *= 1.03
    f[..., 2] *= 0.97
    return np.clip(f, 0, 255).astype(np.uint8)


_VINHETA = None


def vinheta(img, forte=0.35):
    global _VINHETA
    if _VINHETA is None:
        y, x = np.ogrid[:H, :W]
        d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VINHETA = np.clip(1 - forte * (d - 0.55), 0.55, 1)[..., None].astype(np.float32)
    return (img.astype(np.float32) * _VINHETA).astype(np.uint8)


def escurecer_faixa(img, y0, y1, forca=0.55, subir=True):
    """Degradê escuro atrás do texto (legibilidade)."""
    out = img.astype(np.float32)
    alt = y1 - y0
    t = np.linspace(0, 1, alt)[:, None, None]
    if not subir:
        t = t[::-1]
    out[y0:y1] *= 1 - forca * np.clip(t * 1.4, 0, 1)
    return out.astype(np.uint8)


# ------------------------------------------------------------------ desenho (PIL)
def fonte(tam, tit=True):
    return ImageFont.truetype(FONTE_TIT if tit else FONTE_TXT, tam)


def bloco_texto(linhas, tam=104, largura=960, alinhado="centro", sombra=True):
    """PNG RGBA das linhas; *palavra* em destaque (amarelo, com faixa)."""
    # encolhe a fonte até a linha mais larga caber (com folga para a faixa de destaque)
    while tam > 40:
        f = fonte(tam)
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        maior = max(d0.textlength(l.replace("*", ""), font=f) for l in linhas)
        if maior <= largura - 60:
            break
        tam -= 4
    f = fonte(tam)
    esp = int(tam * 1.08)
    img = Image.new("RGBA", (largura, esp * len(linhas) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, linha in enumerate(linhas):
        partes = []
        dest = False
        for pedaco in linha.split("*"):
            if pedaco:
                partes.append((pedaco, dest))
            dest = not dest
        larg = sum(d.textlength(p, font=f) for p, _ in partes)
        x = (largura - larg) / 2 if alinhado == "centro" else 0
        y = 10 + i * esp
        for p, eh in partes:
            lp = d.textlength(p, font=f)
            if eh:
                d.rounded_rectangle((x - 10, y + tam * 0.12, x + lp + 10, y + tam * 1.06), radius=18, fill=DESTAQUE + (255,))
                d.text((x, y), p, font=f, fill=(20, 26, 60, 255))
            else:
                if sombra:
                    d.text((x + 3, y + 5), p, font=f, fill=(0, 0, 0, 110))
                d.text((x, y), p, font=f, fill=BRANCO + (255,))
            x += lp
    bbox = img.getbbox() or (0, 0, 1, 1)
    return img.crop((0, max(0, bbox[1] - 6), largura, bbox[3] + 10))


def colar_rgba(fundo, rgba, x, y, alfa=1.0, escala=1.0):
    if escala != 1.0:
        rgba = rgba.resize((max(1, int(rgba.width * escala)), max(1, int(rgba.height * escala))), Image.LANCZOS)
        x -= (rgba.width - rgba.width / escala) / 2
        y -= (rgba.height - rgba.height / escala) / 2
    x, y = int(x), int(y)
    a = np.asarray(rgba).astype(np.float32)
    h, w = a.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return fundo
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = (sub[..., 3:4] / 255.0) * alfa
    reg = fundo[y0:y1, x0:x1].astype(np.float32)
    fundo[y0:y1, x0:x1] = (reg * (1 - al) + sub[..., :3] * al).astype(np.uint8)
    return fundo


def selo():
    """Selo branco com o símbolo e o nome (sempre visível)."""
    img = Image.new("RGBA", (330, 84), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, 329, 83), radius=42, fill=(255, 255, 255, 235))
    logo = Image.open(LOGO).convert("RGBA").resize((60, 60), Image.LANCZOS)
    img.alpha_composite(logo, (14, 12))
    d.text((86, 18), "nutriforma", font=fonte(38), fill=ESCURO + (255,))
    return img


SELO = None


def moldura_fone(largura=700):
    """Celular: corpo escuro com cantos arredondados; devolve (moldura RGBA, máscara da tela, área da tela)."""
    altura = int(largura * 1920 / 1080) + 44
    borda = 22
    img = Image.new("RGBA", (largura + 2 * borda, altura + 2 * borda), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=86, fill=(18, 20, 28, 255))
    d.rounded_rectangle((3, 3, img.width - 4, img.height - 4), radius=84, outline=(70, 74, 90, 255), width=3)
    tela = (borda, borda, borda + largura, borda + altura)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(tela, radius=66, fill=255)
    return img, mask, tela


def sombra_fone(tam):
    s = Image.new("RGBA", (tam[0] + 160, tam[1] + 160), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((80, 100, 80 + tam[0], 100 + tam[1]), radius=90, fill=(0, 0, 0, 150))
    return s.filter(ImageFilter.GaussianBlur(40))


# ------------------------------------------------------------------ cenas
class Editor:
    def __init__(self, caminho):
        self.base = os.path.dirname(os.path.abspath(caminho))
        self.r = json.load(open(caminho, encoding="utf-8"))
        self.rel = lambda p: p if os.path.isabs(p) else os.path.join(self.base, p)
        self.beat = 60.0 / self.r.get("bpm", 124)
        self.cenas = self.r["cenas"]
        self.voz = None
        if self.r.get("voz"):
            self.voz = json.load(open(self.rel(self.r["voz"]), encoding="utf-8"))
            m = {x["nome"]: x["t"] for x in self.voz["marcas"]}
            fim = self.voz["dur"] + self.r.get("cauda", 1.8)
            ts = [0.0] + [m[f"s{i+1}"] for i in range(1, len(self.cenas))] + [fim]
            fr = [int(round(t * FPS)) for t in ts]
            self.durs = [max(1, fr[i + 1] - fr[i]) for i in range(len(self.cenas))]
            self.legenda = self._grupos(self.voz["palavras"])
        else:
            self.durs = [max(1, int(round(c["beats"] * self.beat * FPS))) for c in self.cenas]
            self.legenda = []
        self.total = sum(self.durs)
        self.chaves = set(w.lower() for w in self.r.get("chaves", []))
        self._cache_leg = {}
        global SELO
        SELO = selo()
        self.fone, self.mask, self.tela = moldura_fone(640)
        self.sombra = sombra_fone(self.fone.size)

    @staticmethod
    def _grupos(pal, maxpal=3):
        g, atual = [], []
        for w in pal:
            atual.append(w)
            if len(atual) >= maxpal or w["w"][-1:] in ".?!,":
                g.append(atual); atual = []
        if atual: g.append(atual)
        return g

    def _img_legenda(self, gi, wi):
        chave = (gi, wi)
        if chave in self._cache_leg: return self._cache_leg[chave]
        palavras = self.legenda[gi]
        tam = 92
        f = fonte(tam)
        d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        txts = [w["w"].replace("uótsap", "WhatsApp") for w in palavras]
        esp = d0.textlength(" ", font=f)
        larg = sum(d0.textlength(t, font=f) for t in txts) + esp * (len(txts) - 1)
        while larg > 980 and tam > 50:
            tam -= 6; f = fonte(tam); esp = d0.textlength(" ", font=f)
            larg = sum(d0.textlength(t, font=f) for t in txts) + esp * (len(txts) - 1)
        img = Image.new("RGBA", (int(larg) + 60, int(tam * 1.5)), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        x = 30
        for k, t in enumerate(txts):
            lw = d0.textlength(t, font=f)
            limpa = t.strip(".,!?").lower()
            if k == wi:
                d.rounded_rectangle((x - 12, tam * 0.16, x + lw + 12, tam * 1.28), radius=20, fill=DESTAQUE + (255,))
                d.text((x, 4), t, font=f, fill=(20, 26, 60, 255))
            else:
                cor = DESTAQUE if limpa in self.chaves else BRANCO
                d.text((x + 3, 9), t, font=f, fill=(0, 0, 0, 150))
                d.text((x, 4), t, font=f, fill=cor + (255,), stroke_width=3, stroke_fill=(0, 0, 0, 120))
            x += lw + esp
        self._cache_leg[chave] = img
        return img

    def por_legenda(self, f, t_abs, topo):
        if not self.legenda: return f
        for gi, g in enumerate(self.legenda):
            ini = g[0]["a"]; prox = self.legenda[gi + 1][0]["a"] if gi + 1 < len(self.legenda) else g[-1]["a"] + g[-1]["d"] + 0.4
            if ini <= t_abs < prox:
                wi = 0
                for k, w in enumerate(g):
                    if t_abs >= w["a"]: wi = k
                img = self._img_legenda(gi, wi)
                k = ease_back((t_abs - ini) / 0.18)
                y = 300 if topo else 1430
                return colar_rgba(f, img, (W - img.width) / 2, y + (1 - k) * 18, min(1, (t_abs - ini) / 0.08), 0.9 + 0.1 * k)
        return f

    def textos(self, c):
        if not c.get("texto"):
            return None
        return bloco_texto(c["texto"], tam=c.get("tam", 104))

    def por_texto(self, quadro, txt, c, t, n):
        if txt is None:
            return quadro
        k = ease_back(t / 0.28)
        alfa = min(1.0, t / 0.18)
        x = (W - txt.width) / 2
        pos = c.get("pos", "baixo")
        if pos == "topo":
            y = 250 + (1 - k) * 40
            quadro = escurecer_faixa(quadro, 0, 760, 0.55, subir=False)
        elif pos == "meio":
            y = (H - txt.height) / 2 - 80 + (1 - k) * 40
        else:
            quadro = escurecer_faixa(quadro, 1000, H, 0.62)
            y = 1610 - txt.height - 40 + (1 - k) * 50
        return colar_rgba(quadro, txt, x, y, alfa, 0.86 + 0.14 * k)

    def cena_broll(self, c, n, i0):
        txt = self.textos(c)
        z0, z1 = c.get("zoom", [1.0, 1.08])
        for k, q in enumerate(ler_clip(self.rel(c["clip"]), c.get("ini", 0), n, c.get("vel", 1.0))):
            t = k / FPS
            f = zoom(q, z0 + (z1 - z0) * (k / max(1, n - 1)), c.get("cx", 0.5), c.get("cy", 0.45))
            f = vinheta(gradar(f))
            if k < 2 and c.get("flash", True):
                f = np.clip(f.astype(np.int16) + (70 if k == 0 else 35), 0, 255).astype(np.uint8)
            f = self.por_texto(f, txt, c, t, n)
            yield f

    def cena_fone(self, c, n, i0):
        txt = self.textos(c)
        fundo = ler_clip(self.rel(c["fundo"]), c.get("fundo_ini", 0), n, c.get("fundo_vel", 1.0)) if c.get("fundo") else None
        app = ler_clip(self.rel(c["clip"]), c.get("ini", 0), n, c.get("vel", 1.0))
        tw, th = self.tela[2] - self.tela[0], self.tela[3] - self.tela[1]
        rot = c.get("rot", -4.0)
        escala_fone = c.get("escala", 1.0)
        for k in range(n):
            t = k / FPS
            if fundo is not None:
                b = next(fundo)
                b = cv2.GaussianBlur(zoom(b, 1.1 + 0.04 * k / n), (0, 0), 18)
                b = (b.astype(np.float32) * 0.55 + np.array(ESCURO, np.float32) * 0.25).astype(np.uint8)
            else:
                b = self._fundo_marca(t)
            a = next(app)
            tela = Image.fromarray(a).resize((tw, th), Image.LANCZOS)
            corpo = self.fone.copy()
            corpo.paste(tela, (self.tela[0], self.tela[1]), self.mask.crop(self.tela).resize((tw, th)))
            ent = ease_out(t / 0.45)
            flut = math.sin(t * 2.2) * 10
            ang = rot * ent + math.sin(t * 1.3) * 0.8
            esc = (0.82 + 0.18 * ent) * escala_fone
            sombra = self.sombra.rotate(ang, resample=Image.BICUBIC, expand=True)
            corpo_r = corpo.rotate(ang, resample=Image.BICUBIC, expand=True)
            cx = W / 2
            cy = c.get("fone_y", 1080) + (1 - ent) * 500 + flut
            b = colar_rgba(b, sombra, cx - sombra.width * esc / 2, cy - sombra.height * esc / 2 + 30, 0.9 * ent, esc)
            b = colar_rgba(b, corpo_r, cx - corpo_r.width / 2, cy - corpo_r.height / 2, 1.0, esc)
            # "lupa": recorte ampliado da tela num momento-chave
            for lp in (c.get("lupas") or ([c["lupa"]] if c.get("lupa") else [])):
              if lp["quando"] <= t < lp.get("ate", 1e9):
                  ka = ease_back((t - lp["quando"]) / 0.3)
                  x0, y0, x1, y1 = lp["recorte"]
                  rec = Image.fromarray(a).crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
                  lw = 900
                  rec = rec.resize((lw, int(rec.height * lw / rec.width)), Image.LANCZOS)
                  card = Image.new("RGBA", (rec.width + 24, rec.height + 24), (255, 255, 255, 255))
                  m = Image.new("L", card.size, 0)
                  ImageDraw.Draw(m).rounded_rectangle((0, 0, card.width - 1, card.height - 1), radius=34, fill=255)
                  card.paste(rec, (12, 12))
                  card.putalpha(m)
                  b = colar_rgba(b, card, (W - card.width) / 2, lp.get("y", 1250), min(1, ka), 0.7 + 0.3 * ka)
            b = self.por_texto(b, txt, c, t, n)
            yield b

    def cena_numero(self, c, n, i0):
        """Número grande que conta (ex.: 1.570 kcal), com linhas acima e uma nota embaixo."""
        fundo = ler_clip(self.rel(c["fundo"]), c.get("fundo_ini", 0), n, c.get("fundo_vel", 1.0)) if c.get("fundo") else None
        acima = bloco_texto(c["acima"], tam=c.get("tam_acima", 84)) if c.get("acima") else None
        abaixo = bloco_texto(c["abaixo"], tam=c.get("tam_abaixo", 76)) if c.get("abaixo") else None
        nota = None
        if c.get("nota"):
            f = fonte(36, tit=False)
            d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            lw = d0.textlength(c["nota"], font=f)
            nota = Image.new("RGBA", (int(lw) + 40, 64), (0, 0, 0, 0))
            dn = ImageDraw.Draw(nota)
            dn.rounded_rectangle((0, 0, nota.width - 1, 63), radius=32, fill=(255, 255, 255, 46))
            dn.text((20, 12), c["nota"], font=f, fill=(255, 255, 255, 235))
        de, ate = c.get("de", 0), c["ate"]
        dur_conta = c.get("conta", 1.1)
        fnum = fonte(c.get("tam_num", 300))
        for k in range(n):
            t = k / FPS
            if fundo is not None:
                b = next(fundo)
                b = cv2.GaussianBlur(zoom(b, 1.08 + 0.05 * k / n), (0, 0), 14)
                b = (b.astype(np.float32) * 0.45 + np.array(ESCURO, np.float32) * 0.35).astype(np.uint8)
            else:
                b = self._fundo_marca(t)
            if acima is not None:
                ka = ease_back(t / 0.3)
                b = colar_rgba(b, acima, (W - acima.width) / 2, 520 + (1 - ka) * 30, min(1, t / 0.18), 0.9 + 0.1 * ka)
            tc = max(0.0, t - 0.25)
            v = de + (ate - de) * ease_out(tc / dur_conta)
            txt = f"{int(round(v)):,}".replace(",", ".") + c.get("sufixo", "")
            im = Image.new("RGBA", (1040, 360), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            lw = d.textlength(txt, font=fnum)
            d.text(((1040 - lw) / 2 + 5, 14), txt, font=fnum, fill=(0, 0, 0, 90))
            d.text(((1040 - lw) / 2, 6), txt, font=fnum, fill=DESTAQUE + (255,))
            pul = 1 + (0.06 * math.sin(min(1, max(0, (tc - dur_conta)) / 0.3) * math.pi) if tc > dur_conta else 0)
            b = colar_rgba(b, im, (W - 1040) / 2, 760, min(1, tc / 0.15) if t > 0.25 else 0, pul)
            if abaixo is not None and tc > dur_conta * 0.6:
                kb = ease_back((tc - dur_conta * 0.6) / 0.3)
                b = colar_rgba(b, abaixo, (W - abaixo.width) / 2, 1130 + (1 - kb) * 30, min(1, (tc - dur_conta * 0.6) / 0.2), 0.9 + 0.1 * kb)
            if nota is not None and tc > dur_conta:
                b = colar_rgba(b, nota, (W - nota.width) / 2, 1440, min(1, (tc - dur_conta) / 0.25))
            yield b

    _FUNDO = None

    def _fundo_marca(self, t):
        if Editor._FUNDO is None:
            yy, xx = np.mgrid[0:H, 0:W]
            g = (yy / H)[..., None]
            Editor._FUNDO = (np.array(COBALTO, np.float32) * (1 - g) + np.array(ESCURO, np.float32) * g)
            Editor._XX, Editor._YY = xx.astype(np.float32), yy.astype(np.float32)
        cx1, cy1 = W * (0.75 + 0.1 * math.sin(t * 0.9)), H * (0.2 + 0.05 * math.cos(t * 0.7))
        cx2, cy2 = W * (0.2 + 0.08 * math.cos(t * 0.6)), H * (0.85 + 0.04 * math.sin(t * 0.8))
        sm = 3  # calcula em baixa resolução (rápido) e amplia
        xx, yy = Editor._XX[::sm, ::sm], Editor._YY[::sm, ::sm]
        b1 = np.exp(-(((xx - cx1) / 380) ** 2 + ((yy - cy1) / 380) ** 2))
        b2 = np.exp(-(((xx - cx2) / 420) ** 2 + ((yy - cy2) / 420) ** 2))
        luz = cv2.resize((b1 * 0.6 + b2 * 0.4).astype(np.float32), (W, H))[..., None]
        return np.clip(Editor._FUNDO + luz * np.array(AGUA, np.float32) * 0.7, 0, 255).astype(np.uint8)

    def cena_final(self, c, n, i0):
        tit = bloco_texto(c["titulo"], tam=c.get("tam", 100))
        sub = None
        if c.get("sub"):
            f = fonte(52, tit=False)
            sub = Image.new("RGBA", (960, 200), (0, 0, 0, 0))
            d = ImageDraw.Draw(sub)
            linhas = c["sub"].split("\n")
            for j, l in enumerate(linhas):
                lw = d.textlength(l, font=f)
                d.text(((960 - lw) / 2, j * 70), l, font=f, fill=(225, 232, 255, 255))
            sub = sub.crop(sub.getbbox() or (0, 0, 1, 1))
        cta = None
        if c.get("cta"):
            f = fonte(56)
            d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            lw = d0.textlength(c["cta"], font=f)
            cta = Image.new("RGBA", (int(lw) + 110, 120), (0, 0, 0, 0))
            d = ImageDraw.Draw(cta)
            d.rounded_rectangle((0, 0, cta.width - 1, 119), radius=60, fill=DESTAQUE + (255,))
            d.text((55, 26), c["cta"], font=f, fill=(20, 26, 60, 255))
        nota = None
        if c.get("nota"):
            f = fonte(40, tit=False)
            d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            lw = d0.textlength(c["nota"], font=f)
            nota = Image.new("RGBA", (int(lw) + 10, 60), (0, 0, 0, 0))
            ImageDraw.Draw(nota).text((5, 4), c["nota"], font=f, fill=(255, 255, 255, 235))
        logo = Image.open(LOGO).convert("RGBA").resize((220, 220), Image.LANCZOS)
        disco = Image.new("RGBA", (270, 270), (0, 0, 0, 0))
        ImageDraw.Draw(disco).ellipse((0, 0, 269, 269), fill=(255, 255, 255, 255))
        disco.alpha_composite(logo, (25, 25))
        yy, xx = np.mgrid[0:H, 0:W]
        g = (yy / H)[..., None]
        base = (np.array(COBALTO) * (1 - g) + np.array(ESCURO) * g).astype(np.float32)
        brilho = np.exp(-(((xx - W * 0.8) / 420) ** 2 + ((yy - H * 0.18) / 420) ** 2))[..., None]
        base = np.clip(base + brilho * np.array(AGUA) * 0.55, 0, 255).astype(np.uint8)
        for k in range(n):
            t = k / FPS
            f = base.copy()
            kd = ease_back(t / 0.35)
            f = colar_rgba(f, disco, (W - disco.width) / 2, 330, min(1, t / 0.2), 0.6 + 0.4 * kd)
            kt = ease_back((t - 0.2) / 0.35)
            if t > 0.2:
                f = colar_rgba(f, tit, (W - tit.width) / 2, 690 + (1 - kt) * 40, min(1, (t - 0.2) / 0.2), 0.88 + 0.12 * kt)
            if sub is not None and t > 0.5:
                f = colar_rgba(f, sub, (W - sub.width) / 2, 720 + tit.height + 40, min(1, (t - 0.5) / 0.25))
            if cta is not None and t > 0.8:
                kc = ease_back((t - 0.8) / 0.35)
                pulso = 1 + 0.035 * math.sin((t - 0.8) * 6)
                f = colar_rgba(f, cta, (W - cta.width) / 2, 1290, min(1, (t - 0.8) / 0.2), (0.7 + 0.3 * kc) * pulso)
            if nota is not None and t > 1.1:
                f = colar_rgba(f, nota, (W - nota.width) / 2, 1450, min(1, (t - 1.1) / 0.25))
            yield f

    def quadros(self, previa=False):
        i0 = 0
        for c, n in zip(self.cenas, self.durs):
            ger = {"broll": self.cena_broll, "fone": self.cena_fone, "final": self.cena_final, "numero": self.cena_numero}[c["tipo"]](c, n, i0)
            for k, f in enumerate(ger):
                i = i0 + k
                if c["tipo"] != "final":
                    if k < 5 and c.get("soco", True) and i0 > 0:
                        f = zoom(f, 1.10 - 0.02 * k)
                    f = self.por_legenda(f, i / FPS, c["tipo"] == "fone" or c.get("legenda_topo", False))
                    f = colar_rgba(f, SELO, 44, 170, 1.0)
                # barra de progresso
                f[150:158, 0:int(W * (i + 1) / self.total)] = DESTAQUE
                if previa:
                    if k in (int(n * 0.15), int(n * 0.6)):
                        yield i, f
                else:
                    yield i, f
            i0 += n

    def render(self, previa=False):
        saida = self.rel(self.r["saida"])
        os.makedirs(os.path.dirname(saida), exist_ok=True)
        if previa:
            ims = [Image.fromarray(f).resize((216, 384)) for _, f in self.quadros(True)]
            cols = 8
            folha = Image.new("RGB", (216 * cols, 384 * ((len(ims) + cols - 1) // cols)), "black")
            for j, im in enumerate(ims):
                folha.paste(im, ((j % cols) * 216, (j // cols) * 384))
            p = os.path.splitext(saida)[0] + "-previa.jpg"
            folha.save(p, quality=85)
            print("prévia:", p)
            return
        mudo = os.path.splitext(saida)[0] + "-mudo.mp4"
        if "--so-audio" in sys.argv and os.path.exists(mudo):
            enc = None
        else:
            enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
        if enc is not None:
            for i, f in self.quadros():
                enc.stdin.write(np.ascontiguousarray(f).tobytes())
                if i % 90 == 0:
                    print(f"{i}/{self.total}", flush=True)
            enc.stdin.close()
            enc.wait()
        dur = self.total / FPS
        mus = self.r.get("musica")
        if mus and self.voz is not None and self.r.get("wav"):
            wav = os.path.splitext(saida)[0] + "-musica.wav"
            t0 = self.r.get("t0") or max(0.6, self.durs[0] / FPS)
            subprocess.run([sys.executable, "/home/claude/facilweb-midia/kit/video/musica.py", mus, wav, f"{dur + 0.5:.2f}", f"{t0:.3f}"], check=True, stdout=subprocess.DEVNULL)
            fc = (f"[1:a]aresample=48000,apad,atrim=0:{dur},volume=1.0,asplit[v][v2];"
                  f"[2:a]aresample=48000,atrim=0:{dur},volume={self.r.get('vol_musica', 0.33)},afade=t=out:st={dur-1.4:.2f}:d=1.4[m];"
                  f"[m][v]sidechaincompress=threshold=0.04:ratio=6:attack=20:release=350[md];"
                  f"[v2][md]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9[a]")
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, "-i", self.rel(self.r["wav"]), "-i", wav, "-filter_complex", fc,
                            "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", saida], check=True)
        elif mus:
            wav = os.path.splitext(saida)[0] + "-musica.wav"
            t0 = self.r.get("t0") or max(0.6, self.durs[0] / FPS)  # a batida entra na 1ª virada
            subprocess.run([sys.executable, "/home/claude/facilweb-midia/kit/video/musica.py", mus, wav, f"{dur + 0.5:.2f}", f"{t0:.3f}"], check=True, stdout=subprocess.DEVNULL)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mudo, "-i", wav, "-filter_complex",
                            f"[1:a]afade=t=out:st={dur - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]", "-map", "0:v", "-map", "[a]",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", saida], check=True)
        else:
            os.replace(mudo, saida)
        capa = os.path.splitext(saida)[0] + "-capa.jpg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(self.r.get("capa_t", 0.6)), "-i", saida, "-frames:v", "1", "-q:v", "3", capa])
        print("pronto:", saida, f"{dur:.1f}s")


if __name__ == "__main__":
    Editor(sys.argv[1]).render("--previa" in sys.argv)
