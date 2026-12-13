"""Lista de efeitos (biblioteca clipapps-194) para um vídeo narrado, a partir de rot.js e voz.json.
Uso: python3 sfx.py <pasta>  -> imprime JSON para place_sound_effects."""
import json, sys, unicodedata, os, re

IMPACTO, WHOOSH, WHOOSH2, POP, CHIME, SHUTTER, FIM, MSG = "537695b4", "7e0667f4", "3096ff9a", "27ace313", "27545e9d", "772b4527", "4386e5e0", "8ed8ae5b"
pasta = sys.argv[1]
voz = json.load(open(os.path.join(pasta, "voz.json")))
rot = json.loads(re.sub(r"^window\.ROT=|;\s*$", "", open(os.path.join(pasta, "rot.js")).read().strip()))
norm = lambda s: re.sub(r"[^a-z0-9.,]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
W = [(norm(re.sub(r"[.,:?!;]+$", "", p["w"])), p["a"]) for p in voz["palavras"]]
marca = {m["nome"]: m["t"] for m in voz["marcas"]}
cenas = rot["cenas"]
for c in cenas:
    c["t0"] = marca[c["marca"]]


def em(x, c):
    if x is None:
        return c["t0"]
    if isinstance(x, (int, float)):
        return c["t0"] + x
    w, _, k = str(x).partition("#"); k = int(k or 1); n = norm(w); achou = 0
    for p, a in W:
        if a >= c["t0"] - 0.35 and p.startswith(n):
            achou += 1
            if achou == k:
                return a
    return c["t0"]


h = [(IMPACTO, 0.45, "peak", -4, 3)]
for c in cenas:  # 01/12/2026: visor (obturador na foto, pop em cada alimento) e corrida (obturador na foto)
    if c["tipo"] == "scan":
        h.append((SHUTTER, em(c.get("mira"), c), "peak", -4, 3))
        for p in c.get("pontos", []):
            h.append((POP, em(p.get("em"), c), "peak", -6, 1))
    if c["tipo"] == "camcorpo":
        h.append((SHUTTER, em(c.get("foto1"), c), "peak", -4, 3))
        if isinstance(c.get("foto2"), str) or (isinstance(c.get("foto2"), (int, float)) and c["foto2"] < 60):
            h.append((SHUTTER, em(c.get("foto2"), c), "peak", -4, 2))
    if c["tipo"] == "medida":
        for k in ("em1", "em2", "selo_em"):
            h.append((POP, em(c.get(k), c), "peak", -6, 1))
    if c["tipo"] == "camcorpo4":  # 02/12/2026: obturador na 1ª foto (boneco verde + 0,9 s)
        f1 = em(c.get("verde"), c) + 0.9
        h.append((SHUTTER, f1, "peak", -4, 3))
        h.append((CHIME, f1 + 3 * c.get("passo", 0.5) + 0.2, "peak", -6, 2))
    if c["tipo"] == "medida3":
        for k in ("em1", "em3"):
            h.append((POP, em(c.get(k), c), "peak", -6, 1))
        h.append((CHIME, em(c.get("em2"), c) + 0.8, "peak", -6, 2))
    if c["tipo"] == "postura":
        h.append((CHIME, em(c.get("em"), c) + 0.9, "peak", -6, 2))
    if c["tipo"] == "grafico":
        h.append((POP, em(c.get("em"), c) + 1.4, "peak", -5, 2))
        h.append((POP, em(c.get("selo_em"), c), "peak", -6, 1))
    if c["tipo"] == "exfotos":  # 03/12/2026: pop nos cartões e nas séries
        h.append((POP, em(c.get("ser_em"), c), "peak", -6, 1))
    if c["tipo"] == "cronometro":  # 03/12/2026: sino quando vira pausa
        h.append((CHIME, em(c.get("pausa"), c), "peak", -5, 2))
    if c["tipo"] == "corrida":
        h.append((SHUTTER, em(c["dir"].get("em"), c), "peak", -4, 3))
for i, c in enumerate(cenas):
    if i == 0:
        continue
    if c["tipo"] == "fim":
        h.append((FIM, c["t0"], "peak", -3, 3)); continue
    h.append((WHOOSH if i % 2 else WHOOSH2, c["t0"], "peak", -6, 2))
    if c["tipo"] == "numero":
        h.append((CHIME, em(c.get("em"), c) + c.get("conta", 0.9), "peak", -6, 2))
    if c["tipo"] == "barras":
        h.append((CHIME, max(em(b.get("em"), c) + b.get("conta", 1.2) for b in c["barras"]), "peak", -6, 2))
    for g in c.get("tags", [])[:2]:
        h.append((POP, em(g.get("em"), c), "peak", -5, 1))
    for it in c.get("itens", []):
        if it.get("em") is not None:
            h.append((POP, em(it["em"], c), "peak", -6, 1))
h.sort(key=lambda x: x[1])
ok = []
for x in h:
    if ok and x[1] - ok[-1][1] < 0.6:
        if x[4] > ok[-1][4]:
            ok[-1] = x
        continue
    ok.append(x)
lim = int(voz["dur"] / 2.5) + 1
while len(ok) > lim:  # tira primeiro os de menor prioridade
    j = min(range(len(ok)), key=lambda i: (ok[i][4], -i))
    ok.pop(j)
print(json.dumps([{"sound_id": s, "at_ms": int(round(t * 1000)), "anchor": a, "gain_db": g} for s, t, a, g, _ in ok]))
