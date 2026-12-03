"""Semana 07 a 13/12/2026 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Reaproveita CSS e componentes de ../2026-11-16/v3/gerar_v3.py e a logomarca sistema/logo.png
no selo branco em TODAS as peças. Telas reais do sistema recortadas em ./fotos (barra de
frete grátis / tempo de entrega, lista de cupons, módulo Posts). Sem valor de mensalidade.
CTA: Comenta QUERO -> teste grátis.

Uso: python3 gerar_semana.py   ->  saida/AAAA-MM-DD/carrossel-slide-NN.jpg e story-N.jpg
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


v3 = carregar("v3", os.path.join(HERE, "..", "2026-11-16", "v3", "gerar_v3.py"))
s23 = carregar("s23", os.path.join(HERE, "..", "2026-11-23", "gerar_semana.py"))

_foto_v3 = v3.FOTO


def FOTO(n):
    p = os.path.join(HERE, "fotos", n + ".jpg")
    return v3.b64(p, "image/jpeg") if os.path.exists(p) else _foto_v3(n)


v3.FOTO = FOTO  # jan() passa a achar os recortes desta semana
texto, cupom, chat, jan, card, pagina = v3.texto, v3.cupom, v3.chat, v3.jan, v3.card, v3.pagina
cta, lista = s23.cta, s23.lista
OUT = os.path.join(HERE, "saida")
EXF = "Exemplo com frete grátis acima de R$ 70. Você define o valor."

# ---------------- TER 08/12 · Frete grátis acima de R$ 70 ----------------
P08 = [
    ("escuro", texto("Taxa de entrega", 'Seu delivery perde<br>pedido de <span class="v">R$ 62</span><br>por causa do frete?', "", 88, 220)
     + cupom(250, 640, 580, "SEU CARRINHO", "exemplo · quinta, 20h", [("Pizza média", "R$ 52,00"), ("Refri lata", "R$ 10,00"), "-",
             ("Subtotal", "R$ 62,00"), ("Entrega", "+ R$ 8,00", "neg"), ("Status", "desistiu", "neg")], -3), "Cena de exemplo."),
    ("", texto("O que está em jogo", 'Ele fecha a aba<br><span class="l">na última tela</span>', "O pedido já estava montado. Faltou um motivo pra não desistir na hora da taxa de entrega.", 80)
     + chat(230, 700, 620, [("", "Vou ver aqui e depois eu peço", "20:07")], titulo="Cliente", badge="sumiu", rot=3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>Frete grátis<br>acima de <span class="v">R$ 70</span>', "Você digita o valor no topo do painel e liga ou desliga quando quiser.", 76, 210)
     + jan("crop_gratis", 190, 800, 700, 133, -2, "Tela real", 470, -40), ""),
    ("", texto("Na prática", 'Faltavam R$ 8.<br>Ele pôs a <span class="m">sobremesa</span>', "", 82)
     + cupom(240, 560, 600, "SEU CARRINHO", "exemplo · quinta, 20h", [("Pizza média", "R$ 52,00"), ("Refri lata", "R$ 10,00"), ("Pudim", "R$ 12,00"), "-",
             ("Subtotal", "R$ 74,00", "tot"), ("Entrega", "grátis", "pos"), ("Status", "pedido feito", "pos")], 2), EXF),
    ("", texto("", '<div class="num">02</div><br>Tempo de entrega<br>e de <span class="v">retirada</span>', "No mesmo lugar. Dezembro lotou? Aumenta o prazo ali, sem avisar cliente por cliente no WhatsApp.", 74, 210)
     + jan("crop_tempo", 160, 860, 760, 127, 2, "Tela real", 40, -40), ""),
    ("", texto("Salva pra configurar", 'O frete vira<br><span class="m">motivo pra pedir</span>', "", 84)
     + lista(["Define o valor do frete grátis", "Liga ou desliga quando quiser", "Ajusta o tempo de entrega e retirada"]), ""),
    cta("e a gente libera o teste grátis pra você ligar o frete grátis no seu cardápio."),
]
S08 = [
    ("escuro", texto("Pergunta de terça", 'O cliente desiste<br>na <span class="v">taxa de entrega?</span>', "Acontece no seu delivery?", 90)
     + cupom(240, 900, 600, "SEU CARRINHO", "exemplo", [("Subtotal", "R$ 62,00"), ("Entrega", "+ R$ 8,00", "neg"), "-", ("Status", "desistiu", "neg")], -3), ""),
    ("", texto("No painel Fácil Web", 'Frete grátis<br><span class="v">acima de R$ 70</span>', "Você escolhe o valor e liga quando quiser.", 92)
     + jan("crop_gratis", 140, 980, 800, 152, -2, "Tela real", 560, -40), ""),
    ("", texto("Post novo no perfil", 'O passo a passo<br>tá <span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 92)
     + cupom(240, 960, 600, "SEU CARRINHO", "exemplo", [("Subtotal", "R$ 74,00", "tot"), ("Entrega", "grátis", "pos"), ("Status", "pedido feito", "pos")], 2), ""),
]

# ---------------- QUI 10/12 · Módulo Posts: o link na própria arte ----------------
P10 = [
    ("escuro", texto("Sexta, 19h", 'Seu restaurante posta<br>a pizza às 19h e<br><span class="v">ninguém acha o link?</span>', "", 84, 220)
     + chat(230, 680, 620, [("", "qual o link?", "19:02"), ("", "onde eu peço?", "19:05"), ("", "tem cardápio?", "19:11")], titulo="Direct", badge="3 não lidas", rot=3), "Cena de exemplo."),
    ("", texto("O que está em jogo", 'Cada pergunta é<br>um pedido <span class="l">esperando</span>', "Enquanto espera a resposta, o cliente abre outro app e pede lá.", 80)
     + cupom(240, 700, 600, "DIRECT · SEXTA", "exemplo", [("Perguntaram o link", "3"), ("Responderam a tempo", "1", "neg"), "-", ("Pedidos perdidos", "2", "neg")], -3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>Módulo <span class="v">Posts</span>', "O sistema monta artes com o print do seu cardápio no celular e o endereço do cardápio escrito embaixo.", 76, 210)
     + jan("crop_posts", 90, 720, 900, 440, -2), ""),
    ("", texto("", '<div class="num">02</div><br>Mudou o cardápio?<br><span class="v">Atualizar Print</span>', "Um clique e a arte acompanha o cardápio novo.", 76, 210)
     + jan("crop_posts_topo", 90, 780, 900, 420, 2, pos="center top"), ""),
    ("", texto("Onde usar", 'Feed, story e<br><span class="m">status do WhatsApp</span>', "Quem vê a arte já sabe onde pedir. O pedido cai no seu delivery próprio, sem comissão.", 76, 210)
     + card(FOTO("crop_post1"), 300, 730, 480, -3, "Arte pronta do sistema", -40, -30, h=500), ""),
    ("", texto("Salva pra postar hoje", 'O link vai<br><span class="m">junto com a foto</span>', "", 84)
     + lista(["Escolhe a arte pronta", "Atualiza o print do cardápio", "Posta e quem vê já sabe onde pedir"]), ""),
    cta("e a gente libera o teste grátis pra você ver as artes com o seu cardápio."),
]
S10 = [
    ("escuro", texto("Acontece com você?", 'Postou a pizza e<br>o direct encheu de<br><span class="v">"qual o link?"</span>', "", 88)
     + chat(200, 980, 680, [("", "qual o link?", "19:02"), ("", "onde eu peço?", "19:05")], titulo="Direct", badge="2 não lidas", rot=-2), ""),
    ("", texto("Módulo Posts", 'Arte pronta com o<br><span class="v">seu cardápio</span>', "Print do cardápio no celular e o endereço embaixo.", 90)
     + card(FOTO("crop_post1"), 260, 900, 560, 2, "Tela real", -40, -30, h=600), ""),
    ("", texto("Post novo no perfil", 'O passo a passo<br>tá <span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 92)
     + jan("crop_posts", 70, 1000, 940, 480, -2), ""),
]

# ---------------- SÁB 12/12 · Cupom de Natal com regra ----------------
EXC = "Exemplo. Você define desconto, pedido mínimo, validade e quantidade."
P12 = [
    ("escuro", texto("Natal no delivery", 'Seu cupom de Natal<br>de <span class="v">10%</span> ainda<br>vale em janeiro?', "", 88, 220)
     + cupom(250, 650, 580, "CUPOM NATAL10", "exemplo · passado no status", [("Desconto", "10%"), ("Pedido mínimo", "não tem", "neg"),
             ("Validade", "não tem", "neg"), ("Usado", "? vezes", "neg")], -3), "Cena de exemplo."),
    ("", texto("O que está em jogo", 'Cupom no print<br><span class="l">não tem controle</span>', "Sem pedido mínimo, sem data pra acabar e sem saber quantas vezes foi usado.", 80)
     + chat(230, 720, 620, [("", "Oi, ainda vale o NATAL10?", "07/01"), ("eu", "Era só até o Natal...", "07/01"), ("", "Mas no print não dizia", "07/01")], titulo="WhatsApp", badge="janeiro", rot=3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>Cria o cupom<br>no <span class="v">painel</span>', "Desconto em R$ ou em %, pedido mínimo, validade e quantidade.", 76, 210)
     + jan("crop_cupons", 90, 780, 900, 380, -2, pos="left top"), ""),
    ("", texto("Um exemplo", 'NATAL10 com<br><span class="m">regra</span>', "", 84)
     + cupom(240, 560, 600, "CUPOM NATAL10", "exemplo", [("Desconto", "10%"), ("Pedido mínimo", "R$ 30,00"), ("Validade", "20 a 25/12"),
             ("Quantidade", "50 primeiros"), "-", ("Status", "ativo", "pos")], 2), EXC),
    ("", texto("", '<div class="num">02</div><br>Vê quantas vezes<br>foi <span class="v">usado</span>', "A coluna Utilizados fica no painel. E tem a opção de cupom para aniversariante.", 76, 210)
     + jan("crop_cupons", 90, 800, 900, 380, 2, pos="right top"), ""),
    ("", texto("Salva pra montar antes do dia 20", 'Desconto com<br><span class="m">começo e fim</span>', "", 84)
     + lista(["Desconto em R$ ou em %", "Pedido mínimo e validade", "Quantidade e uso no painel"]), ""),
    cta("e a gente libera o teste grátis pra você montar o cupom de Natal no seu cardápio."),
]
S12 = [
    ("verde", texto("Pergunta de sábado", 'Vai ter cupom<br>de <span class="v">Natal?</span>', "Responde no direct: SIM, AINDA NÃO SEI ou NÃO.", 92)
     + '<div style="position:absolute;left:80px;right:80px;top:980px;display:grid;gap:30px">' + "".join(
         f'<div style="background:{c};color:{t};border-radius:36px;padding:40px;font-size:52px;font-weight:700;text-align:center;box-shadow:0 20px 40px rgba(0,0,0,.18)">{x}</div>'
         for x, c, t in [("SIM", "#0A3D9E", "#fff"), ("AINDA NÃO SEI", "#fff", "#0A3D9E"), ("NÃO", "#F7941D", "#fff")]) + "</div>", ""),
    ("", texto("No painel Fácil Web", 'Cupom com<br><span class="v">validade e mínimo</span>', "E você vê quantas vezes foi usado.", 90)
     + jan("crop_cupons", 70, 960, 940, 480, -2), ""),
    ("", texto("Post novo no perfil", 'Monte o seu<br><span class="v">antes do dia 20</span>', "Comenta QUERO no post pra testar grátis.", 90)
     + cupom(240, 960, 600, "CUPOM NATAL10", "exemplo", [("Pedido mínimo", "R$ 30,00"), ("Validade", "20 a 25/12"), ("Status", "ativo", "pos")], 2), ""),
]

POSTS = {"2026-12-08": (P08, S08), "2026-12-10": (P10, S10), "2026-12-12": (P12, S12)}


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
