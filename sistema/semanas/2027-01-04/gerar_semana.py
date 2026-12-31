"""Semana 04 a 10/01/2027 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Logomarca sistema/logo.png no selo branco em TODAS as peças (via v3.pagina).
Os três temas nunca foram publicados (pacotes anteriores ficaram sem aprovação):
- TER 05/01: cliente das festas volta em janeiro? (pontos de fidelidade; o de 02/01).
- QUI 07/01: R$ 74 no carrinho e o cliente sumiu? (abandono de carrinho; o de 01/12).
- SÁB 09/01: perde pedido de R$ 62 por causa do frete? (frete grátis acima de R$ 70; o de 08/12, sem "dezembro").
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


s28 = carregar("s28", os.path.join(HERE, "..", "2026-12-28", "gerar_semana.py"))
s23 = carregar("s23", os.path.join(HERE, "..", "2026-11-23", "gerar_semana.py"))
s07 = carregar("s07", os.path.join(HERE, "..", "2026-12-07", "gerar_semana.py"))  # recortes de tela do frete
pagina = s28.pagina
troca = s28.troca
OUT = os.path.join(HERE, "saida")

# ---------------- TER 05/01 · Fidelidade (o de 02/01) ----------------
P05 = s28.P02
S05 = [troca(s28.S02[0], ("Pergunta de sábado", "Pergunta de terça"))] + s28.S02[1:]

# ---------------- QUI 07/01 · Abandono de carrinho (o de 01/12) ----------------
P07 = s23.P26
S07 = s23.S26

# ---------------- SÁB 09/01 · Frete grátis (o de 08/12) ----------------
P09 = list(s07.P08)
P09[4] = troca(P09[4], ("Dezembro lotou?", "Sexta lotou?"))
S09 = [troca(s07.S08[0], ("Pergunta de terça", "Pergunta de sábado"))] + s07.S08[1:]

POSTS = {"2027-01-05": (P05, S05), "2027-01-07": (P07, S07), "2027-01-09": (P09, S09)}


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
