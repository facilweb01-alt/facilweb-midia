"""Semana 30/11 a 06/12/2026 @facilweb · mesmo padrão visual aprovado em 16/11 (v3).

Reaproveita CSS e componentes de ../2026-11-16/v3/gerar_v3.py (cupom, chat, janela com
tela real do sistema, cartão com foto real do POS, lista) e a logomarca sistema/logo.png
no selo branco em TODAS as peças. Sem valor de mensalidade. CTA: Comenta QUERO -> teste grátis.

O carrossel do abandono de carrinho (01/12) é o de 26/11, que não chegou a ser publicado
(pacote 23-29/11 ficou sem aprovação). Fidelidade (05/12) foi refeita sem Black Friday.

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
texto, cupom, chat, jan, card, pagina, FOTO = v3.texto, v3.cupom, v3.chat, v3.jan, v3.card, v3.pagina, v3.FOTO
cta, lista = s23.cta, s23.lista
OUT = os.path.join(HERE, "saida")

# ---------------- TER 01/12 · Abandono de carrinho (o de 26/11, não publicado) ----------------
P01, S01 = s23.P26, s23.S26

# ---------------- QUI 03/12 · POS: a mesa paga em 1 minuto ----------------
P03 = [
    ("escuro", texto("Dezembro, 22h", 'Seu garçom ainda<br>corre até o <span class="m">caixa?</span>', "A mesa paga em 1 minuto, na maquininha.", 90, 220)
     + card(FOTO("pos_11"), 150, 700, 780, -3, "Gravado com o sistema real", 40, -36, h=520), ""),
    ("", texto("O que está em jogo", 'Mesa de 12 pedindo<br>a conta <span class="l">na mesma hora</span>', "Se toda conta passa pelo caixa, a fila se forma lá e o cliente espera sentado.", 80)
     + cupom(230, 700, 620, "CONTA · MESA 7", "exemplo · confraternização", [("Pessoas", "12"), ("Mesas pedindo a conta", "4"), "-",
             ("Status", "esperando o caixa", "neg")], -3), "Cena de exemplo."),
    ("", texto("", '<div class="num">01</div><br>Escolhe a mesa e<br>abre a <span class="v">comanda</span>', "Tudo na maquininha, sem comanda de papel.", 76, 210)
     + card(FOTO("pos_3"), 150, 760, 780, -2, "Tela real do POS", 40, -36, h=430), ""),
    ("", texto("", '<div class="num">02</div><br>Lança o pedido<br>pelo <span class="v">cardápio</span>', "O mesmo cardápio do seu delivery: você cadastra uma vez só.", 76, 210)
     + card(FOTO("pos_11"), 150, 760, 780, 2, "Tela real do POS", 40, -36, h=430), ""),
    ("", texto("", '<div class="num">03</div><br>Cobra e o comprovante<br><span class="v">sai na mesa</span>', "Débito, crédito ou Pix, e o comprovante impresso ali mesmo.", 72, 210)
     + card(FOTO("pos_17"), 150, 760, 780, -2, "Maquininha PAX A960", 40, -36, h=430), ""),
    ("", texto("Salva pra mostrar pra equipe", 'A mesa paga<br>em <span class="m">1 minuto</span>', "", 84)
     + lista(["Mesa e comanda na maquininha", "Pedido pelo mesmo cardápio do delivery", "Débito, crédito ou Pix com comprovante"]), ""),
    cta("e a gente libera o teste grátis pra você ver a maquininha funcionando no seu salão."),
]
S03 = [
    ("escuro", texto("Mês de confraternização", 'Mesa cheia e todo<br>mundo pedindo a <span class="v">conta?</span>', "Se cada conta passa pelo caixa, vira fila.", 90)
     + card(FOTO("pos_3"), 120, 960, 840, -2, "Sistema real", 40, -36, h=560), ""),
    ("", texto("Com o POS Fácil Web", 'A mesa paga<br><span class="v">na maquininha</span>', "Débito, crédito ou Pix. Comprovante impresso na hora.", 92)
     + card(FOTO("pos_11"), 120, 960, 840, 2, "Sistema real", 40, -36, h=560), ""),
    ("", texto("Post novo no perfil", 'O passo a passo<br>tá <span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 92)
     + card(FOTO("pos_17"), 120, 980, 840, -2, "Sistema real", 40, -36, h=520), ""),
]

# ---------------- SÁB 05/12 · Fidelidade: cliente novo volta? ----------------
EXP = "Exemplo de regra: 1 ponto a cada R$ 20, cada ponto vale R$ 1, mínimo de 5 pontos pra troca. Você define a sua."
P05 = [
    ("verde", texto("Cliente novo", 'Vendeu R$ 60.<br>Ele vai voltar ou<br><span class="v">pedir no app?</span>', "", 92, 220)
     + cupom(300, 830, 560, "EXTRATO DE PONTOS", "exemplo · cliente Ana", [("1º pedido", "R$ 60,00"), ("Pontos ganhos", "+ 3", "pos")], -3), EXP),
    ("", texto("O que está em jogo", 'Cliente de um pedido<br><span class="l">não volta sozinho</span>', "Ele precisa de um motivo pra pedir de novo direto com você, e não no app.", 80)
     + chat(260, 820, 560, [("", "1º pedido · R$ 60", "novembro"), ("", "Dezembro: nenhum pedido", "—")], titulo="Cliente Ana", badge="sumiu", rot=3), ""),
    ("", texto("", '<div class="num">01</div><br>Cada pedido<br>gera <span class="v">pontos</span>', "Você define a regra: 1 ponto a cada R$ 20, por exemplo. Cada ponto vale R$ 1 na troca.", 76, 210)
     + jan("sis_pontos", 90, 780, 900, 400, -2, pos="left top"), ""),
    ("", texto("Na prática", 'Mais um pedido<br>e ela <span class="m">troca</span>', "", 82)
     + cupom(230, 520, 640, "EXTRATO DE PONTOS", "exemplo · cliente Ana", [("1º pedido · R$ 60", "+ 3", "pos"), ("2º pedido · R$ 40", "+ 2", "pos"), "-",
             ("Saldo", "5 pontos", "tot"), ("Vale na troca", "R$ 5,00", "pos")], 2), EXP),
    ("", texto("", '<div class="num">02</div><br>Validade e<br><span class="v">relatório</span>', "Você escolhe a validade dos pontos e vê quem tem ponto pra usar. É a desculpa certa pra chamar o cliente.", 76, 210)
     + jan("sis_pontos", 90, 820, 900, 360, 2, pos="right top"), ""),
    ("", texto("Salva pra configurar", 'Cliente novo<br><span class="m">volta</span>', "", 84)
     + lista(["Liga os pontos de fidelidade", "Define R$ por ponto e validade", "Chama quem tem ponto pra usar"]), ""),
    cta("e a gente libera o teste grátis com os pontos de fidelidade no seu cardápio."),
]
S05 = [
    ("verde", texto("Pergunta de sábado", 'Seu cliente novo<br>vai <span class="v">voltar?</span>', "Responde no direct: SIM, NÃO SEI ou ESPERO QUE SIM.", 88)
     + '<div style="position:absolute;left:80px;right:80px;top:980px;display:grid;gap:30px">' + "".join(
         f'<div style="background:{c};color:{t};border-radius:36px;padding:40px;font-size:52px;font-weight:700;text-align:center;box-shadow:0 20px 40px rgba(0,0,0,.18)">{x}</div>'
         for x, c, t in [("SIM", "#0A3D9E", "#fff"), ("NÃO SEI", "#fff", "#c0392b"), ("ESPERO QUE SIM", "#F7941D", "#fff")]) + "</div>", ""),
    ("", texto("Motivo pra voltar", 'Cada pedido<br>vira <span class="v">ponto</span>', "E o ponto vira desconto no próximo pedido.", 92)
     + jan("sis_pontos", 70, 940, 940, 520, -2), ""),
    ("", texto("Post novo no perfil", 'Pontos de fidelidade<br><span class="v">no feed</span>', "Comenta QUERO no post pra testar grátis.", 88)
     + cupom(240, 1000, 600, "EXTRATO DE PONTOS", "exemplo", [("Saldo", "5 pontos", "tot"), ("Vale na troca", "R$ 5,00", "pos")], 2), ""),
]

POSTS = {"2026-12-01": (P01, S01), "2026-12-03": (P03, S03), "2026-12-05": (P05, S05)}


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
