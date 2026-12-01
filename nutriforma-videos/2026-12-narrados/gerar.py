"""Prepara os 10 vídeos narrados: pasta, mídia, fundos desfocados, narração (Azure, voz Francisca) e rot.js.
Uso: python3 gerar.py [id ...]   (sem id = todos)
"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(AQUI, "../2026-11-30/gravacoes")
IMG = os.path.join(AQUI, "../2026-11-30/imagens")
R = os.path.join(AQUI, "../2026-11-28/broll/raw")
F = os.path.join(AQUI, "../2026-11-30/trab/chat")
Q = os.path.join(AQUI, "../2026-12-quiz/midia")
VOZ = "/home/claude/facilweb-midia/kit/video/narrado/voz.py"
LIMPA = "/home/claude/facilweb-midia/kit/video/narrado/limpa_voz.py"
FIM = '<bookmark mark="fim"/>Nutriforma. <break time="150ms"/>Dieta e treino no seu <sub alias="uótsap">WhatsApp</sub>. <break time="200ms"/>Teste grátis por sete dias, sem cartão.'
FIM_TREINO = {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis", "titulo": 'Seu treino<br>no seu <span class="am">WhatsApp</span>', "sub": "Treino do dia, cargas e recordes<br>mais a dieta pela foto do prato"}
FIM_PADRAO = {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis"}
ZAP = '<sub alias="uótsap">WhatsApp</sub>'
B = lambda ms: f'<break time="{ms}ms"/>'


def achar(nome):
    for d in (G, IMG, R, F, Q):
        p = os.path.join(d, nome)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(nome)


def desfocar(origem, destino, t=1.0):
    if origem.endswith(".mp4"):
        tmp = destino + ".png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", origem, "-frames:v", "1", tmp], check=True)
        if not os.path.exists(tmp):  # vídeo curto (recorte de 1 s): pega o meio
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.4", "-i", origem, "-frames:v", "1", tmp], check=True)
        origem = tmp
    im = Image.open(origem).convert("RGB")
    im.thumbnail((540, 960))
    im = im.filter(ImageFilter.GaussianBlur(18))
    im.save(destino, quality=85)


V = {}

# ---------------------------------------------------------------- prato
V["n01-tres-coisas"] = dict(
    ssml=[
        f"Uma foto do prato. {B(150)}Três coisas que o Nutriforma faz com ela.",
        f"Um: {B(100)}separa cada alimento e a quantidade. {B(100)}Pão francês, ovo, queijo e café.",
        f"Dois: {B(100)}calcula as calorias e a proteína. {B(100)}352 calorias e 17 gramas de proteína.",
        f"Três: {B(100)}soma o seu dia e mostra quanto ainda cabe. {B(100)}Ainda sobram 1.218 calorias.",
        f"Tudo numa conversa no {ZAP}, {B(50)}sem planilha e sem balança.",
    ],
    letreiro=["UMA FOTO ", "TRÊS COISAS ", "NO SEU WHATSAPP "],
    destaques=["foto", "três", "alimento", "calorias", "proteína", "352", "17", "dia", "cabe", "1.218", "WhatsApp", "planilha", "balança", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "foto_8871205_lento.mp4", "ini": 0},
        {"tipo": "fone", "marca": "s2", "src": "chat-pao.mp4", "ini": 1.6, "vel": 1.0, "topo": {"n": "1", "t": "Separa cada<br>alimento"}, "y": 440, "escala": 0.86, "fundo": "p5591669.jpg",
         "tags": [{"small": "Na foto", "txt": "Pão · Ovo · Queijo · Café", "em": "pão", "x": 40, "y": 1190, "r": -4}]},
        {"tipo": "numero", "marca": "s3", "acima": '<span class="am">2.</span> Calcula tudo', "de": 0, "ate": 352, "un": "kcal", "abaixo": "17 g de proteína", "em": "352", "fundo": "p5591669.jpg"},
        {"tipo": "fone", "marca": "s4", "src": "chat-pao.mp4", "ini": 6.2, "vel": 0.7, "topo": {"n": "3", "t": "Soma o seu dia"}, "y": 440, "escala": 0.86,
         "tags": [{"small": "Hoje", "txt": "352 de 1.570 kcal", "em": "soma", "x": 500, "y": 1190, "r": 4}, {"small": "Ainda cabe", "txt": "1.218 kcal", "em": "1.218", "x": 40, "y": 620, "r": -4, "am": True}]},
        {"tipo": "cheia", "marca": "s5", "src": "celmanha_6380635.mp4", "ini": 1},
        FIM_PADRAO,
    ])

V["n02-dia-inteiro"] = dict(
    ssml=[
        f"POV: {B(100)}você registrou o dia inteiro sem abrir uma planilha.",
        f"Café da manhã: {B(80)}uma foto, 372 calorias. {B(150)}Almoço: {B(80)}424. {B(150)}Jantar: {B(80)}330. {B(200)}E o Nutriforma já somou tudo: {B(80)}1.126 de 1.570 calorias.",
        f"Ainda sobram 444, {B(50)}e você não anotou nada: {B(50)}só mandou a foto no {ZAP}.",
    ],
    letreiro=["SEM PLANILHA ", "O DIA TODO SOMADO ", "SEM PLANILHA "],
    destaques=["POV", "dia", "planilha", "372", "424", "330", "1.126", "1.570", "444", "foto", "WhatsApp", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "celmanha_7986205.mp4", "ini": 1},
        {"tipo": "linha", "marca": "s2", "fundo": "29414984.jpg", "itens": [
            {"hora": "07:20 · Café da manhã", "nome": "Ovos, bacon e pão", "img": "2739268.jpg", "kcal": "372 kcal", "em": "café"},
            {"hora": "12:45 · Almoço", "nome": "Arroz, carne e salada", "img": "p29414984.jpg", "kcal": "424 kcal", "em": "almoço"},
            {"hora": "19:50 · Jantar", "nome": "Quinoa, ovo e legumes", "img": "p1410235.jpg", "kcal": "330 kcal", "em": "jantar"}],
         "total": {"de": 0, "ate": 1126, "max": 1570, "rotulo": "de 1.570 kcal", "em": "1.126"}, "legenda_y": 1470},
        {"tipo": "fone", "marca": "s3", "src": "chat-tres.mp4", "ini": 22.5, "vel": 0.8, "fundo": "p1410235.jpg",
         "tags": [{"small": "Sobram", "txt": "444 kcal", "em": "444", "x": 520, "y": 560, "r": 4, "am": True}, {"small": "Jantar", "txt": "330 kcal", "em": "anotou", "x": 40, "y": 1180, "r": -4}]},
        FIM_PADRAO,
    ])

# ---------------------------------------------------------------- academia
V["a01-treino-chega"] = dict(
    ssml=[
        f"Chegou na academia {B(50)}sem saber o que fazer?",
        f"Com o Nutriforma, {B(50)}o treino do dia chega no seu {ZAP}, {B(50)}no horário que você escolhe.",
        f"Treino A, peito e tríceps: {B(80)}supino reto, supino inclinado, crucifixo e tríceps na polia. {B(80)}Com séries, repetições e foto de cada movimento.",
        f"Terminou? {B(80)}É só mandar: {B(50)}treino feito.",
        f"Ele conta os seus treinos {B(50)}e comemora cada marco.",
    ],
    letreiro=["TREINO DO DIA ", "NO SEU WHATSAPP ", "TREINO DO DIA "],
    destaques=["academia", "fazer", "treino", "WhatsApp", "horário", "supino", "crucifixo", "polia", "foto", "feito", "marco", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "celacad_8551770.mp4", "ini": 1, "interroga": "fazer"},
        {"tipo": "fone", "marca": "s2", "src": "chat-treinodia.mp4", "ini": 1.2, "vel": 1.0, "fundo": "celacad_8553612.mp4",
         "tags": [{"small": "17:00", "txt": "Treino do dia", "em": "horário", "x": 520, "y": 560, "r": 5, "am": True}]},
        {"tipo": "grade", "marca": "s3", "cols": 1, "titulo": 'Treino A<br><span class="am">peito e tríceps</span>', "fundo": "celacad_8553612.mp4", "itens": [
            {"txt": "Supino reto · 4×10", "em": "supino"}, {"txt": "Supino inclinado · 3×12", "em": "supino#2"},
            {"txt": "Crucifixo na máquina · 3×12", "em": "crucifixo"}, {"txt": "Tríceps na polia · 3×15", "em": "polia"}]},
        {"tipo": "fone", "marca": "s4", "src": "chat-treinodia.mp4", "ini": 5.2, "vel": 0.8,
         "tags": [{"small": "Você", "txt": "treino feito 💪", "em": "mandar", "x": 500, "y": 560, "r": 5}]},
        {"tipo": "numero", "marca": "s5", "acima": "🏅 Treinos registrados", "de": 0, "ate": 10, "abaixo": "Constância muda o corpo", "em": "conta"},
        FIM_TREINO,
    ])

V["a02-carga-recorde"] = dict(
    ssml=[
        f"Treina há meses {B(50)}e não sabe se está evoluindo?",
        f"Manda a carga no {ZAP}: {B(80)}carga supino 40, leg 120.",
        f"O Nutriforma anota {B(50)}e avisa quando é recorde: {B(80)}supino de 37,5 para 40 quilos. {B(150)}Leg press de 110 para 120.",
        f"E no app, {B(50)}cada exercício ganha um gráfico com a sua evolução, {B(50)}semana após semana.",
    ],
    letreiro=["CARGA E RECORDE ", "SUA EVOLUÇÃO ", "CARGA E RECORDE "],
    destaques=["evoluindo", "carga", "WhatsApp", "recorde", "40", "gráfico", "evolução", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "acad_6390162.mp4", "ini": 2, "pb": "evoluindo"},
        {"tipo": "fone", "marca": "s2", "src": "chat-cargas.mp4", "ini": 0.6, "vel": 0.9, "fundo": "acad_6390162.mp4",
         "tags": [{"small": "Você", "txt": "carga supino 40, leg 120", "em": "carga#2", "x": 60, "y": 1190, "r": -3}]},
        {"tipo": "numero", "marca": "s3", "acima": "🏆 Recorde no supino", "de": 37.5, "ate": 40, "dec": 1, "un": "kg", "abaixo": "antes: 37,5 kg", "em": "37,5", "conta": 1.3, "fundo": "acad_6390162.mp4"},
        {"tipo": "fone", "marca": "s4", "src": "evolucao.mp4", "ini": 0.5, "vel": 1.0,
         "tags": [{"small": "Cada exercício", "txt": "o seu gráfico de carga", "em": "gráfico", "x": 40, "y": 1190, "r": -3, "am": True}]},
        FIM_TREINO,
    ])

V["a03-academia-predio"] = dict(
    ssml=[
        "Só tem a academia do prédio?",
        f"No Nutriforma, {B(50)}você marca o que tem lá: {B(80)}halteres, {B(50)}banco, {B(50)}esteira, {B(50)}elástico, {B(50)}kettlebell.",
        f"E o treino sai montado só com esses aparelhos, {B(50)}com foto de cada movimento.",
        f"Ele chega no {ZAP} {B(50)}nos dias que você escolher. {B(150)}E se um dia for treinar em casa, {B(50)}é só trocar o local.",
    ],
    letreiro=["ACADEMIA DO PRÉDIO ", "TREINO SOB MEDIDA ", "ACADEMIA DO PRÉDIO "],
    destaques=["prédio", "halteres", "banco", "esteira", "elástico", "kettlebell", "aparelhos", "foto", "WhatsApp", "dias", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "casa_8032667.mp4", "ini": 1, "interroga": "prédio"},
        {"tipo": "grade", "marca": "s2", "titulo": 'O que tem na<br><span class="am">academia do prédio?</span>', "fundo": "casa_8032667.mp4", "itens": [
            {"txt": "Halteres", "em": "halteres"}, {"txt": "Banco", "em": "banco"}, {"txt": "Esteira", "em": "esteira"}, {"txt": "Elástico", "em": "elástico"},
            {"txt": "Kettlebell", "em": "kettlebell"}, {"txt": "Barra e anilhas"}, {"txt": "Polia (cabo)"}, {"txt": "Aparelhos"}]},
        {"tipo": "fone", "marca": "s3", "src": "predio.mp4", "ini": 1.2, "vel": 0.9, "fundo": "casa_8032667.mp4",
         "tags": [{"small": "Treino", "txt": "só com o que tem lá", "em": "montado", "x": 40, "y": 1190, "r": -3, "am": True}]},
        {"tipo": "cheia", "marca": "s4", "src": "agach_8027968.mp4", "ini": 2,
         "tags": [{"small": "Nos seus dias", "txt": "Treino do dia no WhatsApp", "em": "chega", "x": 90, "y": 980, "r": -3}]},
        FIM_TREINO,
    ])

# ---------------------------------------------------------------- card
V["c01-card-semana"] = dict(
    ssml=[
        f"A sua semana inteira {B(50)}num card.",
        f"Dias seguidos registrando, {B(80)}treinos feitos, {B(80)}refeições da semana {B(80)}e o seu maior recorde de carga.",
        f"Um toque no app {B(50)}e ele fica pronto para postar no status ou nos stories.",
        f"E a sua constância vira motivação para continuar. {B(150)}Toda semana, {B(50)}um card novo.",
    ],
    letreiro=["SUA SEMANA ", "NUM CARD ", "SUA SEMANA "],
    destaques=["semana", "card", "dias", "treinos", "refeições", "recorde", "toque", "status", "stories", "constância", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "amigos_8692161.mp4", "ini": 2},
        {"tipo": "fone", "marca": "s2", "src": "card-semana.png", "story": True, "y": 330, "escala": 0.92, "fundo": "amigos_8692161.mp4",
         "tags": [{"txt": "21 dias seguidos", "em": "dias", "x": 30, "y": 560, "r": -5, "am": True}, {"txt": "4 de 4 treinos", "em": "treinos", "x": 600, "y": 800, "r": 4},
                  {"txt": "26 refeições", "em": "refeições", "x": 40, "y": 1040, "r": -3}, {"small": "Recorde", "txt": "50 → 70 kg", "em": "recorde", "x": 600, "y": 1240, "r": 4}]},
        {"tipo": "fone", "marca": "s3", "src": "card.mp4", "ini": 0, "vel": 0.8,
         "tags": [{"small": "Progresso", "txt": "Card da semana", "em": "toque", "x": 520, "y": 560, "r": 4, "am": True}]},
        {"tipo": "cheia", "marca": "s4", "src": "celmanha_6952468.mp4", "ini": 1},
        FIM_PADRAO,
    ])

V["c02-desafio-dezembro"] = dict(
    ssml=[
        "Topa um desafio em dezembro?",
        f"60 refeições registradas {B(80)}e 12 treinos no mês.",
        f"A barra enche a cada foto e a cada treino, {B(50)}direto na tela Hoje do app. {B(150)}E ainda mostra quanto falta por dia até o fim do mês.",
        f"Concluiu? {B(80)}O seu card ganha o selo do desafio de dezembro.",
    ],
    letreiro=["DESAFIO DE DEZEMBRO ", "60 REFEIÇÕES 12 TREINOS ", "DESAFIO DE DEZEMBRO "],
    destaques=["desafio", "dezembro", "60", "12", "barra", "foto", "treino", "selo", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "amigos_8484855.mp4", "ini": 1},
        {"tipo": "barras", "marca": "s2", "titulo": 'Desafio de<br><span class="am">dezembro</span>', "fundo": "amigos_8484855.mp4", "barras": [
            {"rot": "Refeições", "de": 0, "ate": 60, "max": 60, "em": "60"}, {"rot": "Treinos", "de": 0, "ate": 12, "max": 12, "em": "12"}]},
        {"tipo": "fone", "marca": "s3", "src": "desafio.mp4", "ini": 0, "vel": 1.0, "fundo": "amigos_8484855.mp4"},
        {"tipo": "fone", "marca": "s4", "src": "card-desafio.png", "story": True, "y": 330, "escala": 0.92,
         "tags": [{"txt": "✓ Desafio concluído", "em": "selo", "x": 330, "y": 1210, "r": -4, "am": True}]},
        FIM_PADRAO,
    ])

# ---------------------------------------------------------------- calculadora
V["k01-calc-calorias"] = dict(
    ssml=[
        "Quantas calorias você precisa por dia?",
        f"Na calculadora grátis do Nutriforma, {B(50)}você coloca idade, altura, peso {B(50)}e quanto se movimenta.",
        f"Por exemplo: {B(80)}mulher, 32 anos, 1,65 metro, 72 quilos, {B(50)}pouco ativa.",
        f"Para emagrecer: {B(100)}1.570 calorias por dia.",
        f"Depois, {B(50)}é só mandar a foto do prato no {ZAP} {B(50)}e ver quanto ainda cabe no dia.",
    ],
    letreiro=["QUANTAS CALORIAS? ", "CALCULADORA GRÁTIS ", "QUANTAS CALORIAS? "],
    destaques=["calorias", "calculadora", "grátis", "1.570", "emagrecer", "foto", "WhatsApp", "cabe"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "cansada_6689309.mp4", "ini": 3.5, "interroga": "calorias"},
        {"tipo": "fone", "marca": "s2", "src": "calc-calorias.mp4", "ini": 0.3, "vel": 1.2, "fundo": "cansada_6689309.mp4"},
        {"tipo": "grade", "marca": "s3", "titulo": 'Exemplo', "fundo": "cansada_6689309.mp4", "itens": [
            {"txt": "Mulher", "em": "mulher"}, {"txt": "32 anos", "em": "32"}, {"txt": "1,65 m", "em": "1,65"}, {"txt": "72 kg", "em": "72"}, {"txt": "Pouco ativa", "em": "pouco"}]},
        {"tipo": "numero", "marca": "s4", "acima": "Para emagrecer", "de": 0, "ate": 1570, "un": "kcal", "abaixo": "por dia", "nota": "Exemplo: mulher, 32 anos, pouco ativa", "em": "1.570"},
        {"tipo": "fone", "marca": "s5", "src": "chat-almoco.mp4", "ini": 3.6, "vel": 0.8, "fundo": "p8992843.jpg",
         "tags": [{"small": "Hoje", "txt": "742 de 1.570 kcal", "em": "cabe", "x": 40, "y": 1190, "r": -3, "am": True}]},
        FIM_PADRAO,
    ])

V["k02-calc-proteina"] = dict(
    ssml=[
        f"Quanta proteína você precisa {B(50)}para ganhar massa?",
        f"Na calculadora do Nutriforma: {B(80)}homem, 27 anos, 1,78 metro, 75 quilos, {B(50)}treina de três a cinco vezes por semana.",
        f"Resultado: {B(100)}135 gramas de proteína por dia.",
        f"Em 4 refeições, {B(50)}cerca de 34 gramas em cada.",
        f"E a cada foto no {ZAP}, {B(50)}ele mostra quanto ainda falta.",
    ],
    letreiro=["QUANTA PROTEÍNA? ", "GANHAR MASSA ", "QUANTA PROTEÍNA? "],
    destaques=["proteína", "massa", "135", "34", "refeições", "foto", "WhatsApp", "falta", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "acadh_6455075.mp4", "ini": 1},
        {"tipo": "fone", "marca": "s2", "src": "calc-proteina.mp4", "ini": 0.2, "vel": 0.75, "fundo": "acadh_6455075.mp4",
         "tags": [{"txt": "Homem · 27 anos", "em": "homem", "x": 40, "y": 600, "r": -4}, {"txt": "1,78 m · 75 kg", "em": "1,78", "x": 560, "y": 860, "r": 4}, {"txt": "Treina 3 a 5x", "em": "treina", "x": 40, "y": 1180, "r": -3}]},
        {"tipo": "numero", "marca": "s3", "acima": "Proteína por dia", "de": 0, "ate": 135, "un": "g", "abaixo": "para ganhar massa", "nota": "Exemplo: homem, 27 anos, 75 kg", "em": "135", "fundo": "acadh_6455075.mp4"},
        {"tipo": "linha", "marca": "s4", "fundo": "p793770.jpg", "legenda_y": 1470, "itens": [
            {"hora": "Refeição 1", "nome": "Café da manhã", "img": "p793770.jpg", "kcal": "34 g", "em": 0.2},
            {"hora": "Refeição 2", "nome": "Almoço", "img": "p8992843.jpg", "kcal": "34 g", "em": 0.5},
            {"hora": "Refeição 3", "nome": "Lanche", "img": "p5591669.jpg", "kcal": "34 g", "em": 0.8},
            {"hora": "Refeição 4", "nome": "Jantar", "img": "p1410235.jpg", "kcal": "34 g", "em": 1.1}]},
        {"tipo": "fone", "marca": "s5", "src": "chat-tres.mp4", "ini": 16.0, "vel": 0.9, "fundo": "p29414984.jpg",
         "tags": [{"small": "Proteína do dia", "txt": "51 de 115 g", "em": "falta", "x": 40, "y": 1190, "r": -3, "am": True}]},
        FIM_PADRAO,
    ])

# ---------------------------------------------------------------- tabela
V["t01-tabela"] = dict(
    ssml=[
        "Ainda monta a dieta no caderno?",
        f"No Nutriforma, {B(50)}você responde algumas perguntas {B(50)}e recebe a sua tabela nutricional.",
        f"Café, almoço, lanche e jantar, {B(50)}cada um com o seu horário, {B(50)}quanto comer {B(50)}e duas opções de prato.",
        f"Tudo dentro das suas calorias {B(50)}e da sua proteína do dia.",
        f"E ela chega em PDF {B(50)}no seu {ZAP}.",
    ],
    letreiro=["SUA TABELA NUTRICIONAL ", "HORÁRIOS E OPÇÕES ", "SUA TABELA NUTRICIONAL "],
    destaques=["caderno", "tabela", "horário", "quanto", "opções", "calorias", "proteína", "PDF", "WhatsApp", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "acad2_6521488.mp4", "ini": 1, "interroga": "caderno"},
        {"tipo": "fone", "marca": "s2", "src": "meuplano.mp4", "ini": 0.3, "vel": 1.0, "fundo": "acad2_6521488.mp4",
         "tags": [{"small": "Exemplo", "txt": "1.611 kcal · 125 g prot.", "em": "tabela", "x": 40, "y": 1190, "r": -3, "am": True}]},
        {"tipo": "linha", "marca": "s3", "fundo": "p8992843.jpg", "legenda_y": 1470, "itens": [
            {"hora": "7h30", "nome": "Café da manhã", "img": "p793770.jpg", "kcal": "A ou B", "em": "café"},
            {"hora": "12h", "nome": "Almoço", "img": "p8992843.jpg", "kcal": "A ou B", "em": "almoço"},
            {"hora": "16h", "nome": "Lanche", "img": "p5591669.jpg", "kcal": "A ou B", "em": "lanche"},
            {"hora": "20h", "nome": "Jantar", "img": "p1410235.jpg", "kcal": "A ou B", "em": "jantar"}]},
        {"tipo": "numero", "marca": "s4", "acima": "Exemplo de tabela", "de": 0, "ate": 1611, "un": "kcal", "abaixo": "125 g de proteína", "em": "calorias"},
        {"tipo": "fone", "marca": "s5", "src": "meuplano.mp4", "ini": 9.6, "vel": 0.6, "fundo": "acad2_6521488.mp4",
         "tags": [{"small": "No WhatsApp", "txt": "Receber em PDF", "em": "PDF", "x": 520, "y": 560, "r": 4, "am": True}]},
        {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis", "titulo": 'Sua tabela<br><span class="am">no seu WhatsApp</span>', "sub": "Horários, quantidades e opções de prato<br>mais as calorias por foto"},
    ])


V["n03-uma-foto"] = dict(
    ssml=[
        f"Para saber as calorias do almoço, {B(50)}você só precisa disso: {B(100)}uma foto.",
        f"O Nutriforma reconhece cada alimento e estima a quantidade: {B(80)}arroz, {B(50)}carne moída, {B(50)}milho {B(50)}e vinagrete.",
        f"Deu 445 calorias {B(50)}e 32 gramas de proteína.",
        f"Sem buscar alimento por alimento, {B(50)}sem escolher porção. {B(100)}É uma foto e pronto.",
        f"Você manda no {ZAP}, {B(50)}confere e toca em registrar. {B(100)}E o seu dia já soma sozinho.",
    ],
    letreiro=["UMA FOTO ", "CALORIAS NA HORA ", "UMA FOTO "],
    destaques=["calorias", "almoço", "foto", "arroz", "carne", "milho", "vinagrete", "445", "32", "proteína", "porção", "pronto", "WhatsApp", "registrar", "soma", "grátis"],
    flashes=["foto"],
    cenas=[
        {"tipo": "scan", "marca": "s1", "src": "p4929692.jpg", "fundo": "p4929692.jpg", "mira": "foto", "varre": "reconhece", "varre_dur": 1.2, "rotulo": "📸 Foto do almoço", "legenda_y": 1450,
         "pontos": [
            {"x": 0.44, "y": 0.27, "small": "60 g", "txt": "Milho", "em": "milho", "tx": 640, "ty": 350, "lx": 20, "ly": 60, "r": 3},
            {"x": 0.49, "y": 0.53, "small": "100 g", "txt": "Carne moída", "em": "carne", "tx": 80, "ty": 620, "lx": 300, "ly": 60, "r": -3},
            {"x": 0.71, "y": 0.62, "small": "120 g", "txt": "Arroz", "em": "arroz", "tx": 700, "ty": 1060, "lx": 40, "ly": 20, "r": 3},
            {"x": 0.30, "y": 0.67, "small": "70 g", "txt": "Vinagrete", "em": "vinagrete", "tx": 90, "ty": 1100, "lx": 200, "ly": 10, "r": -3}]},
        {"tipo": "numero", "marca": "s3", "acima": "📸 Esse almoço", "de": 0, "ate": 445, "un": "kcal", "abaixo": "32 g de proteína", "em": "445", "fundo": "p4929692.jpg"},
        {"tipo": "corrida", "marca": "s4", "src": "p4929692.jpg", "titulo": 'Anotar na mão<br><span class="am">ou mandar uma foto?</span>',
         "esq": {"rot": "Anotando na mão", "itens": ["arroz", "carne moída", "milho", "vinagrete"], "passo": 0.62},
         "dir": {"rot": "No Nutriforma", "em": "foto", "res": "4 alimentos<br>445 kcal"}},
        {"tipo": "fone", "marca": "s5", "src": "chat-milho.mp4", "ini": 0.4, "vel": 1.2,
         "tags": [{"small": "Hoje", "txt": "797 de 1.570 kcal", "em": "soma", "x": 520, "y": 330, "r": 4, "am": True}]},
        FIM_PADRAO,
    ])


V["n04-corpo-prato"] = dict(
    ssml=[
        f"Veja o seu corpo mudar {B(50)}com duas fotos: {B(80)}uma de frente {B(250)}e outra de lado.",
        f"O próprio celular mede a cintura {B(50)}e estima o percentual de gordura. {B(100)}E as fotos não saem do aparelho.",
        f"A cada nova medida, {B(50)}o gráfico mostra a sua evolução.",
        f"E na comida, {B(50)}é uma foto do prato: {B(80)}arroz, {B(50)}carne moída, {B(50)}milho {B(50)}e vinagrete. {B(100)}445 calorias.",
        f"Você manda no {ZAP}, {B(50)}toca em registrar {B(50)}e o dia soma sozinho.",
    ],
    letreiro=["SEU CORPO ", "SEU PRATO ", "NUMA FOTO "],
    destaques=["corpo", "mudar", "fotos", "frente", "lado", "cintura", "gordura", "aparelho", "gráfico", "evolução", "foto", "prato", "arroz", "carne", "milho", "vinagrete", "445", "WhatsApp", "registrar", "soma", "grátis"],
    cenas=[
        {"tipo": "camcorpo", "marca": "s1", "src": "corpo-frente-a.mp4", "ini": 0.1, "vel": 0.2, "foto1": "frente", "lado": "lado", "foto2": 4.4, "legenda_y": 1450},
        {"tipo": "medida", "marca": "s2", "titulo": "Suas medidas", "cintura": 90.4, "gmin": 23, "gmax": 29, "em1": "cintura", "em2": "gordura", "selo_em": "fotos", "fundo": "corpo-frente-a.mp4", "legenda_y": 1300},
        {"tipo": "fone", "marca": "s3", "src": "tela-corpo.png", "story": True, "y": 330, "escala": 0.92,
         "tags": [{"small": "Cintura", "txt": "caiu 3,6 cm", "em": "gráfico", "x": 560, "y": 600, "r": 4, "am": True}]},
        {"tipo": "scan", "marca": "s4", "src": "p4929692.jpg", "fundo": "p4929692.jpg", "mira": "foto", "varre": "foto", "varre_dur": 1.0, "rotulo": "📸 Foto do almoço", "legenda_y": 1450,
         "pontos": [
            {"x": 0.71, "y": 0.62, "small": "120 g", "txt": "Arroz", "em": "arroz", "tx": 700, "ty": 1060, "lx": 40, "ly": 20, "r": 3},
            {"x": 0.49, "y": 0.53, "small": "100 g", "txt": "Carne moída", "em": "carne", "tx": 80, "ty": 620, "lx": 300, "ly": 60, "r": -3},
            {"x": 0.44, "y": 0.27, "small": "60 g", "txt": "Milho", "em": "milho", "tx": 640, "ty": 350, "lx": 20, "ly": 60, "r": 3},
            {"x": 0.30, "y": 0.67, "small": "70 g", "txt": "Vinagrete", "em": "vinagrete", "tx": 90, "ty": 1100, "lx": 200, "ly": 10, "r": -3},
            {"x": 0.50, "y": 0.50, "small": "Total", "txt": "445 kcal", "em": "445", "tx": 330, "ty": 840, "lx": 170, "ly": 0, "r": -2, "am": True}]},
        {"tipo": "fone", "marca": "s5", "src": "chat-milho.mp4", "ini": 1.3, "vel": 1.2,
         "tags": [{"small": "Hoje", "txt": "797 de 1.570 kcal", "em": "soma", "x": 520, "y": 330, "r": 4, "am": True}]},
        {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis", "sub": "Fotos e medidas do corpo, treino do dia<br>e calorias pela foto do prato"},
    ])

V["n05-tres-funcoes"] = dict(
    ssml=[
        f"O Nutriforma junta três coisas num app só: {B(80)}o seu corpo, {B(50)}o seu treino {B(50)}e o seu prato.",
        f"Um: {B(80)}duas fotos do corpo, {B(50)}de frente {B(250)}e de lado. {B(100)}E o celular mede a cintura e estima o percentual de gordura.",
        f"Dois: {B(80)}o treino do dia chega no seu {ZAP}, {B(50)}com foto de cada movimento. {B(100)}Terminou? {B(50)}Responde: treino feito.",
        f"Três: {B(80)}a foto do prato. {B(80)}Carne, {B(50)}batata, {B(50)}brócolis {B(50)}e feijão: {B(100)}348 calorias {B(50)}e 37 gramas de proteína.",
    ],
    letreiro=["CORPO TREINO PRATO ", "NUM APP SÓ ", "CORPO TREINO PRATO "],
    destaques=["três", "corpo", "treino", "prato", "fotos", "frente", "lado", "cintura", "gordura", "WhatsApp", "foto", "movimento", "feito", "carne", "batata", "brócolis", "feijão", "348", "37", "proteína", "grátis"],
    cenas=[
        {"tipo": "grade", "marca": "s1", "cols": 1, "titulo": 'Três funções<br><span class="am">num app só</span>', "fundo": "acad2_5837806.mp4", "itens": [
            {"txt": "📸 Fotos e medidas do corpo", "em": "corpo"}, {"txt": "🏋️ Treino do dia", "em": "treino"}, {"txt": "🍽️ Calorias pela foto do prato", "em": "prato"}]},
        {"tipo": "camcorpo", "marca": "s2", "src": "corpo-frente-b.mp4", "ini": 0.05, "vel": 0.25, "foto1": "frente", "lado": "lado", "foto2": "celular", "legenda_y": 1450},
        {"tipo": "fone", "marca": "s3", "src": "chat-treinob.mp4", "ini": 0.4, "vel": 0.8, "topo": {"n": "2", "t": "Treino do dia<br>no WhatsApp"}, "y": 470, "escala": 0.86, "fundo": "acad2_5837806.mp4",
         "tags": [{"small": "Você", "txt": "treino feito 💪", "em": "feito", "x": 520, "y": 1180, "r": 4, "am": True}]},
        {"tipo": "scan", "marca": "s4", "src": "p9218614.jpg", "fundo": "p9218614.jpg", "mira": "foto", "varre": "foto", "varre_dur": 1.0, "rotulo": "3. Foto do prato", "legenda_y": 1450,
         "pontos": [
            {"x": 0.52, "y": 0.45, "small": "100 g", "txt": "Carne assada", "em": "carne", "tx": 560, "ty": 380, "lx": 60, "ly": 60, "r": 3},
            {"x": 0.33, "y": 0.33, "small": "100 g", "txt": "Batata", "em": "batata", "tx": 90, "ty": 360, "lx": 150, "ly": 60, "r": -3},
            {"x": 0.20, "y": 0.63, "small": "60 g", "txt": "Brócolis", "em": "brócolis", "tx": 90, "ty": 1080, "lx": 100, "ly": 10, "r": -3},
            {"x": 0.45, "y": 0.77, "small": "80 g", "txt": "Feijão", "em": "feijão", "tx": 640, "ty": 1080, "lx": 40, "ly": 10, "r": 3},
            {"x": 0.50, "y": 0.55, "small": "Total", "txt": "348 kcal", "em": "348", "tx": 340, "ty": 760, "lx": 170, "ly": 0, "r": -2, "am": True}]},
        {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis", "sub": "Fotos e medidas do corpo, treino do dia<br>e calorias pela foto do prato"},
    ])


def preparar(vid, cfg):
    pasta = os.path.join(AQUI, vid)
    os.makedirs(os.path.join(pasta, "midia"), exist_ok=True)
    shutil.copy(os.path.join(AQUI, "motor/base.html"), os.path.join(pasta, "video.html"))
    usados = set()
    for c in cfg["cenas"]:
        for k in ("src",):
            if c.get(k):
                usados.add(c[k]); c[k] = "midia/" + c[k]
        for it in c.get("itens", []):
            if it.get("img"):
                usados.add(it["img"]); it["img"] = "midia/" + it["img"]
        if c.get("fundo"):
            base = os.path.splitext(c["fundo"])[0]
            dest = os.path.join(pasta, "midia", f"bg-{base}.jpg")
            if not os.path.exists(dest):
                desfocar(achar(c["fundo"]), dest, 2.0)
            c["fundo"] = f"midia/bg-{base}.jpg"
    for u in usados:
        d = os.path.join(pasta, "midia", u)
        if not os.path.exists(d):
            shutil.copy(achar(u), d)
    partes = "".join(f'<bookmark mark="s{i+1}"/>{t}{B(250)}\n' for i, t in enumerate(cfg["ssml"]))
    ssml = f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="pt-BR"><voice name="pt-BR-FranciscaNeural"><prosody rate="+8%">\n{partes}{FIM}\n</prosody></voice></speak>\n'
    open(os.path.join(pasta, "voz.ssml"), "w").write(ssml)
    if not os.path.exists(os.path.join(pasta, "voz.json")) or "--voz" in sys.argv:
        subprocess.run([sys.executable, VOZ, "voz.ssml", "voz.wav", "voz.json"], cwd=pasta, check=True)
        subprocess.run([sys.executable, LIMPA, "voz.json"], cwd=pasta, check=True)
    voz = json.load(open(os.path.join(pasta, "voz.json")))
    open(os.path.join(pasta, "voz.js"), "w").write("window.VOZ=" + json.dumps(voz, ensure_ascii=False) + ";")
    rot = {k: v for k, v in cfg.items() if k != "ssml"}
    open(os.path.join(pasta, "rot.js"), "w").write("window.ROT=" + json.dumps(rot, ensure_ascii=False, indent=1) + ";")
    print(vid, round(voz["dur"], 1), "s", [m["nome"] + "@" + str(round(m["t"], 1)) for m in voz["marcas"]])


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(V)
    for vid in ids:
        preparar(vid, json.loads(json.dumps(V[vid])))
