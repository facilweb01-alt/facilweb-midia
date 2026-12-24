"""Semana 28/12/2026 a 03/01/2027 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Logomarca sistema/logo.png no selo branco em TODAS as peças (via v3.pagina).
- TER 29/12: POS, a mesa paga em 1 minuto (o de 23/12, nunca publicado; véspera do Réveillon).
- QUA 30/12: atalho do delivery na tela inicial (o de 22/12, nunca publicado).
- SÁB 02/01: cliente das festas volta em janeiro? (pontos de fidelidade; o de 26/12 trocado de Natal para festas).
Sem valor de mensalidade. CTA: Comenta QUERO -> teste grátis.

Uso: python3 gerar_semana.py  ->  saida/AAAA-MM-DD/carrossel-slide-NN.jpg e story-N.jpg
"""
import asyncio, importlib.util, os
from playwright.async_api import async_playwright
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def carregar(nome, caminho):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


s21 = carregar("s21", os.path.join(HERE, "..", "2026-12-21", "gerar_semana.py"))
pagina = s21.pagina
OUT = os.path.join(HERE, "saida")


def troca(item, *pares):
    t, c, n = item
    for a, b in pares:
        if a not in c and a not in n:
            raise SystemExit(f"texto não encontrado: {a!r}")
        c, n = c.replace(a, b), n.replace(a, b)
    return (t, c, n)


# ---------------- TER 29/12 · POS (o de 23/12) ----------------
P29 = s21.P23
S29 = [troca(s21.S23[0], ("Semana de festa", "Véspera de Réveillon"))] + s21.S23[1:]

# ---------------- QUA 30/12 · Atalho na tela inicial (o de 22/12) ----------------
P30 = s21.P22
S30 = [troca(s21.S22[0], ("Pergunta de terça", "Pergunta de quarta"))] + s21.S22[1:]

# ---------------- SÁB 02/01 · Cliente das festas volta em janeiro? ----------------
P02 = list(s21.P26)
P02[0] = troca(P02[0], ("Depois do Natal", "Depois das festas"), ("no Natal. Ele", "nas festas. Ele"),
               ("Pedido de 24/12", "Pedido de 31/12"))
P02[1] = troca(P02[1], ("24/12", "31/12"))
P02[2] = troca(P02[2], ("O pedido do Natal", "O pedido das festas"))
P02[3] = troca(P02[3], ("24/12 · R$ 60", "31/12 · R$ 60"))
P02[5] = troca(P02[5], ("Salva pra ligar antes do Réveillon", "Salva pra ligar na 1ª semana do ano"),
               ("O cliente do Natal", "O cliente das festas"))
S02 = list(s21.S26)
S02[0] = troca(S02[0], ("Teve cliente novo<br>no <span class=\"v\">Natal?</span>", "Teve cliente novo<br>nas <span class=\"v\">festas?</span>"))

POSTS = {"2026-12-29": (P29, S29), "2026-12-30": (P30, S30), "2027-01-02": (P02, S02)}


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for data, (slides, stories) in POSTS.items():
            os.makedirs(os.path.join(OUT, data), exist_ok=True)
            itens = [(f"carrossel-slide-{i + 1:02d}.jpg", s, False, i + 1) for i, s in enumerate(slides)]
            itens += [(f"story-{i + 1}.jpg", s, True, None) for i, s in enumerate(stories)]
            for nome, (tema, corpo, nota), st, i in itens:
                pg = await b.new_page(viewport={"width": 1080, "height": 1920 if st else 1350})
                await pg.set_content(pagina(corpo, i, len(slides), tema, st, nota))
                await pg.wait_for_timeout(250)
                tmp = os.path.join(OUT, data, "_t.png")
                await pg.screenshot(path=tmp)
                await pg.close()
                Image.open(tmp).convert("RGB").save(os.path.join(OUT, data, nome), quality=92)
                os.remove(tmp)
        await b.close()


if __name__ == "__main__":
    asyncio.run(main())
