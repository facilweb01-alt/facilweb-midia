"""Semana 14 a 20/12/2026 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Logomarca sistema/logo.png no selo branco em TODAS as peças (via v3.pagina).
- TER 15/12: cupom de Natal (pacote de 12/12, que nunca foi aprovado nem publicado; segue em tempo: "antes do dia 20").
- QUI 17/12: NOVO · atalho do delivery na tela inicial do cliente + dashboard (telas reais da conta teste).
- SÁB 19/12: frete grátis acima de R$ 70 (pacote de 08/12, nunca publicado; "dezembro lotou").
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


s07 = carregar("s07", os.path.join(HERE, "..", "2026-12-07", "gerar_semana.py"))
v3 = s07.v3
_foto_ant = v3.FOTO


def FOTO(n):
    p = os.path.join(HERE, "fotos", n + ".jpg")
    return v3.b64(p, "image/jpeg") if os.path.exists(p) else _foto_ant(n)


v3.FOTO = FOTO
texto, cupom, chat, jan, card, pagina = v3.texto, v3.cupom, v3.chat, v3.jan, v3.card, v3.pagina
cta, lista = s07.cta, s07.lista
OUT = os.path.join(HERE, "saida")


def troca(item, a, b):
    t, c, n = item
    return (t, c.replace(a, b), n)


# ---------------- TER 15/12 · Cupom de Natal (reaproveitado de 12/12) ----------------
P15 = s07.P12
S15 = [troca(s07.S12[0], "Pergunta de sábado", "Pergunta de terça")] + s07.S12[1:]

# ---------------- QUI 17/12 · Seu delivery na tela inicial (NOVO) ----------------
DEMO = "Tela real da conta de demonstração."
P17 = [
    ("escuro", texto("Quinta, 19h40", 'Você perde pedido<br>de <span class="v">R$ 60</span> pro app<br>porque seu link<br>some no WhatsApp?', "", 82, 200)
     + chat(230, 760, 620, [("", "me manda o link de novo?", "19:40"), ("", "deixa, pedi no app", "19:46")], titulo="Cliente", badge="pediu no app", rot=3), "Cena de exemplo."),
    ("", texto("O que está em jogo", 'O app tá a<br><span class="l">1 toque</span>.<br>O seu link, não.', "Pra pedir de você, ele rola a conversa atrás do link. Pra pedir no app, é só tocar no ícone.", 80)
     + cupom(240, 760, 600, "TELA DO CLIENTE", "exemplo · quinta, 19h40", [("App de delivery", "1 toque"), ("Seu cardápio", "procurar link", "neg"), "-", ("Pedido foi pra", "o app", "neg")], -3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>Seu delivery na<br><span class="v">tela inicial</span>', "Quem abre o seu cardápio digital vê o aviso: Adicionar nosso delivery à tela inicial.", 76, 210)
     + jan("crop_atalho", 70, 760, 940, 418, -2, "Tela real", 620, -40, pos="center"), ""),
    ("", texto("Na próxima fome", 'O seu ícone<br>do lado dos <span class="m">outros apps</span>', "", 82)
     + cupom(240, 600, 600, "TELA DO CLIENTE", "exemplo · com o atalho", [("App de delivery", "1 toque"), ("Seu delivery", "1 toque", "pos"), "-", ("Pedido caiu", "no seu painel", "pos"), ("Comissão", "zero", "pos")], 2), "Cena de exemplo."),
    ("", texto("", '<div class="num">02</div><br>Você vê quem<br><span class="v">adicionou</span>', "No dashboard: quantos clientes puseram o atalho e os pedidos que vieram pelo link, Instagram e Facebook.", 72, 200)
     + jan("crop_dash", 90, 800, 900, 382, 2, "Tela real", 40, -40), DEMO),
    ("", texto("Salva pra lembrar", 'Seu delivery<br>a <span class="m">1 toque</span>', "", 84)
     + lista(["Cliente abre o seu cardápio digital", "Toca em adicionar à tela inicial", "Na próxima fome, pede direto com você"]), ""),
    cta("e a gente libera o teste grátis pra você ver o atalho no seu cardápio."),
]
S17 = [
    ("escuro", texto("Pergunta de quinta", 'Seu cliente pede<br>o <span class="v">link de novo?</span>', "Acontece no seu delivery?", 90)
     + chat(200, 960, 680, [("", "me manda o link de novo?", "19:40"), ("", "deixa, pedi no app", "19:46")], titulo="Cliente", badge="pediu no app", rot=-2), ""),
    ("", texto("No cardápio Fácil Web", 'Seu delivery na<br><span class="v">tela inicial</span>', "O cliente toca uma vez e o ícone fica no celular.", 90)
     + jan("crop_atalho", 50, 960, 980, 436, -2, "Tela real", 640, -40, pos="center"), ""),
    ("", texto("Post novo no perfil", 'O passo a passo<br>tá <span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 92)
     + jan("crop_dash", 70, 980, 940, 400, 2), ""),
]

# ---------------- SÁB 19/12 · Frete grátis (reaproveitado de 08/12) ----------------
P19 = s07.P08
S19 = [troca(s07.S08[0], "Pergunta de terça", "Pergunta de sábado")] + s07.S08[1:]

POSTS = {"2026-12-15": (P15, S15), "2026-12-17": (P17, S17), "2026-12-19": (P19, S19)}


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
