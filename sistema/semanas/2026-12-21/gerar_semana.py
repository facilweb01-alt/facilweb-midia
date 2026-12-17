"""Semana 21 a 27/12/2026 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Logomarca sistema/logo.png no selo branco em TODAS as peças (via v3.pagina).
- TER 22/12: atalho do delivery na tela inicial (o de 17/12, nunca publicado).
- QUA 23/12: POS, a mesa paga em 1 minuto (o de 03/12, nunca publicado; ajustado pro fim de ano).
- SÁB 26/12: NOVO · cliente que pediu no Natal volta em janeiro? (pontos de fidelidade).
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


s14 = carregar("s14", os.path.join(HERE, "..", "2026-12-14", "gerar_semana.py"))
s30 = carregar("s30", os.path.join(HERE, "..", "2026-11-30", "gerar_semana.py"))
v3 = s14.v3
texto, cupom, chat, jan, card, pagina, FOTO = v3.texto, v3.cupom, v3.chat, v3.jan, v3.card, v3.pagina, v3.FOTO
cta, lista = s14.cta, s14.lista
OUT = os.path.join(HERE, "saida")


def troca(item, a, b):
    t, c, n = item
    return (t, c.replace(a, b), n)


# ---------------- TER 22/12 · Atalho na tela inicial (o de 17/12) ----------------
P22 = s14.P17
S22 = [troca(s14.S17[0], "Pergunta de quinta", "Pergunta de terça")] + s14.S17[1:]

# ---------------- QUA 23/12 · POS (o de 03/12) ----------------
P23 = [troca(troca(troca(s30.P03[0], "Dezembro, 22h", "Fim de ano, 22h"), 'Seu garçom ainda<br>corre até o <span class="m">caixa?</span>', 'Seu garçom ainda<br>corre até o caixa<br>com <span class="m">4 mesas</span><br>pedindo a conta?'), "A mesa paga em 1 minuto, na maquininha.", "")] + s30.P03[1:5] + [
    troca(s30.P03[5], "Salva pra mostrar pra equipe", "Salva pra mostrar antes do Réveillon")] + s30.P03[6:]
S23 = [troca(s30.S03[0], "Mês de confraternização", "Semana de festa")] + s30.S03[1:]

# ---------------- SÁB 26/12 · NOVO: cliente do Natal volta em janeiro? ----------------
EXP = "Exemplo de regra: 1 ponto a cada R$ 20, cada ponto vale R$ 1, mínimo de 5 pontos pra troca. Você define a sua."
P26 = [
    ("verde", texto("Depois do Natal", 'Você vendeu <span class="v">R$ 60</span><br>pra um cliente novo<br>no Natal. Ele<br>vai voltar?', "", 86, 220)
     + cupom(300, 830, 560, "EXTRATO DE PONTOS", "exemplo · cliente Ana", [("Pedido de 24/12", "R$ 60,00"), ("Pontos ganhos", "+ 3", "pos")], -3), EXP),
    ("", texto("O que está em jogo", 'Janeiro esfria e<br><span class="l">ele esquece você</span>', "Sem um motivo pra pedir de novo, o próximo pedido dele vai pro app.", 80)
     + chat(260, 820, 560, [("", "1º pedido · R$ 60", "24/12"), ("", "Janeiro: nenhum pedido", "—")], titulo="Cliente Ana", badge="sumiu", rot=3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>O pedido do Natal<br>já vira <span class="v">ponto</span>', "Você define a regra: 1 ponto a cada R$ 20, por exemplo. Cada ponto vale R$ 1 na troca.", 74, 210)
     + jan("sis_pontos", 90, 780, 900, 400, -2, pos="left top"), ""),
    ("", texto("Em janeiro", 'Mais um pedido<br>e ela <span class="m">troca</span>', "", 82)
     + cupom(230, 520, 640, "EXTRATO DE PONTOS", "exemplo · cliente Ana", [("24/12 · R$ 60", "+ 3", "pos"), ("Janeiro · R$ 40", "+ 2", "pos"), "-",
             ("Saldo", "5 pontos", "tot"), ("Vale na troca", "R$ 5,00", "pos")], 2), EXP),
    ("", texto("", '<div class="num">02</div><br>Validade e<br><span class="v">relatório</span>', "Você escolhe a validade e vê quem tem ponto parado. É o motivo pra chamar o cliente em janeiro.", 74, 210)
     + jan("sis_pontos", 90, 820, 900, 360, 2, pos="right top"), ""),
    ("", texto("Salva pra ligar antes do Réveillon", 'O cliente do Natal<br><span class="m">volta</span>', "", 82)
     + lista(["Liga os pontos de fidelidade", "Define R$ por ponto e validade", "Em janeiro, chama quem tem ponto"]), ""),
    cta("e a gente libera o teste grátis com os pontos de fidelidade no seu cardápio."),
]
S26 = [
    ("verde", texto("Pergunta de sábado", 'Teve cliente novo<br>no <span class="v">Natal?</span>', "Responde no direct: MUITO, ALGUNS ou NENHUM.", 88)
     + '<div style="position:absolute;left:80px;right:80px;top:980px;display:grid;gap:30px">' + "".join(
         f'<div style="background:{c};color:{t};border-radius:36px;padding:40px;font-size:52px;font-weight:700;text-align:center;box-shadow:0 20px 40px rgba(0,0,0,.18)">{x}</div>'
         for x, c, t in [("MUITO", "#0A3D9E", "#fff"), ("ALGUNS", "#fff", "#0A3D9E"), ("NENHUM", "#F7941D", "#fff")]) + "</div>", ""),
    ("", texto("Motivo pra voltar", 'Cada pedido<br>vira <span class="v">ponto</span>', "E o ponto vira desconto no pedido de janeiro.", 92)
     + jan("sis_pontos", 70, 940, 940, 520, -2), ""),
    ("", texto("Post novo no perfil", 'Pontos de fidelidade<br><span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 88)
     + cupom(240, 1000, 600, "EXTRATO DE PONTOS", "exemplo", [("Saldo", "5 pontos", "tot"), ("Vale na troca", "R$ 5,00", "pos")], 2), ""),
]

POSTS = {"2026-12-22": (P22, S22), "2026-12-23": (P23, S23), "2026-12-26": (P26, S26)}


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
