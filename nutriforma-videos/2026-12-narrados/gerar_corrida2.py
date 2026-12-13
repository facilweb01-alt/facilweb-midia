"""Reels da Corrida, versão 2 (13/12/2026, pedido do Marcelo): cenas reais de prova e de equipe de corrida
(Pexels), ritmo de dia de prova (largada, chegada, medalha) e o app completo: GPS e plano até a prova,
calorias pela foto do prato, medidas do corpo pelas fotos e treino da academia no WhatsApp.
Pesquisa (Instagram, 13/12): os vídeos mais vistos de Strava, Nike Running e adidas Running mostram dia de
prova (largada/chegada), turma correndo junta e frase curta na tela logo no 1º segundo.
Uso: python3 gerar_corrida2.py [id ...]  e depois  bash montar.sh <id>
"""
import json, os, sys
import gerar
import gerar_corrida  # aplica o achar() com a pasta da Corrida e o fim sem "sem cartão"

HD = "/home/claude/facilweb-midia/nutriforma-videos/2026-12-corrida/broll/hd"
_achar = gerar.achar


def achar(nome):
    p = os.path.join(HD, nome)
    return p if os.path.exists(p) else _achar(nome)


gerar.achar = achar
FIM = {"tipo": "fim", "marca": "fim", "titulo_em": "Corrida", "nota_em": "grátis",
       "titulo": 'Corrida, dieta e treino<br>no <span class="am">mesmo app</span>',
       "sub": "GPS e plano até a prova · calorias pela foto do prato<br>medidas do corpo · treino da academia", "nota": "7 dias grátis"}

PRATO_445 = [
    {"x": 0.44, "y": 0.27, "small": "60 g", "txt": "Milho", "em": 0.5, "tx": 640, "ty": 350, "lx": 20, "ly": 60, "r": 3},
    {"x": 0.49, "y": 0.53, "small": "100 g", "txt": "Carne moída", "em": 0.8, "tx": 80, "ty": 620, "lx": 300, "ly": 60, "r": -3},
    {"x": 0.71, "y": 0.62, "small": "120 g", "txt": "Arroz", "em": 1.1, "tx": 700, "ty": 1060, "lx": 40, "ly": 20, "r": 3},
    {"x": 0.50, "y": 0.50, "small": "Total", "txt": "445 kcal", "em": "calorias", "tx": 330, "ty": 840, "lx": 170, "ly": 0, "r": -2, "am": True}]
PRATO_348 = [
    {"x": 0.52, "y": 0.45, "small": "100 g", "txt": "Carne assada", "em": 0.6, "tx": 560, "ty": 380, "lx": 60, "ly": 60, "r": 3},
    {"x": 0.33, "y": 0.33, "small": "100 g", "txt": "Batata", "em": 0.9, "tx": 90, "ty": 360, "lx": 150, "ly": 60, "r": -3},
    {"x": 0.45, "y": 0.77, "small": "80 g", "txt": "Feijão", "em": 1.2, "tx": 640, "ty": 1080, "lx": 40, "ly": 10, "r": 3},
    {"x": 0.50, "y": 0.55, "small": "Total", "txt": "348 kcal", "em": "348", "tx": 340, "ty": 760, "lx": 170, "ly": 0, "r": -2, "am": True}]

V, FALA = {}, {}

# 1) Da largada à medalha + app completo
V["v2-largada-medalha"] = dict(
    letreiro=["DA LARGADA À MEDALHA ", "CORRIDA · DIETA · TREINO ", "DA LARGADA À MEDALHA "],
    destaques=["largada", "milhares", "chegada", "medalha", "plano", "prova", "GPS", "ritmo", "mapa", "foto", "calorias", "cintura", "gordura", "treino", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "p27441395.mp4", "ini": 1, "zoom": [1.12, 1.0]},
        {"tipo": "fone", "marca": "s2", "src": "plano.mp4", "ini": 0.8, "vel": 1.7, "fundo": "p41596219.mp4",
         "tags": [{"small": "Sua prova", "txt": "🏁 contagem regressiva", "em": "prova", "x": 520, "y": 1250, "r": 4, "am": True}]},
        {"tipo": "fone", "marca": "s3", "src": "gps.mp4", "ini": 8.5, "vel": 1.3, "fundo": "p41596219.mp4",
         "tags": [{"small": "Ao vivo", "txt": "⏱️ ritmo e distância", "em": "ritmo", "x": 40, "y": 330, "r": -4},
                  {"small": "Percurso", "txt": "📍 no mapa", "em": "mapa", "x": 600, "y": 980, "r": 4, "am": True}]},
        {"tipo": "scan", "marca": "s4", "src": "p4929692.jpg", "fundo": "p4929692.jpg", "mira": "foto", "varre": "foto", "varre_dur": 1.0,
         "rotulo": "📸 Foto do almoço", "legenda_y": 1450, "pontos": PRATO_445},
        {"tipo": "medida", "marca": "s5", "titulo": "Suas medidas", "cintura": 90.4, "gmin": 23, "gmax": 29, "em1": "cintura", "em2": "gordura",
         "selo_em": "fotos", "fundo": "corpo-frente-a.mp4", "legenda_y": 1300},
        {"tipo": "cheia", "marca": "s6", "src": "p6120371.mp4", "ini": 0.5},
        FIM,
    ])
FALA["v2-largada-medalha"] = [
    [("Na largada, milhares de pessoas.", "Na largada, milhares de pessoas."), ("Na chegada, só você e a sua medalha.", "Na chegada, só você e a sua medalha.")],
    [("O Nutriforma monta o seu plano para cinco, dez ou quinze quilômetros, até o dia da prova.", "O Nutriforma monta o seu plano para 5, 10 ou 15 km, até o dia da prova.")],
    [("Cada treino com gê pê ésse: ritmo, distância e o mapa do percurso.", "Cada treino com GPS: ritmo, distância e o mapa do percurso.")],
    [("E a dieta vem junto: uma foto do prato, e as calorias aparecem na hora.", "E a dieta vem junto: uma foto do prato, e as calorias aparecem na hora.")],
    [("Duas fotos do corpo, e o celular mede a sua cintura e estima a gordura.", "Duas fotos do corpo, e o celular mede a sua cintura e estima a gordura.")],
    [("Do primeiro treino até a medalha.", "Do primeiro treino até a medalha.")],
]

# 2) Equipe de corrida
V["v2-equipe-ranking"] = dict(
    letreiro=["SUA EQUIPE DE CORRIDA ", "RANKING · DESAFIO ", "SUA EQUIPE DE CORRIDA "],
    destaques=["equipe", "ranking", "grupo", "turma", "WhatsApp", "km", "GPS", "relógio", "pódio", "semana", "foto", "calorias", "corpo", "evolução", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "p37811796.mp4", "ini": 1},
        {"tipo": "fone", "marca": "s2", "src": "tela-grupos.mp4", "ini": 0.6, "vel": 1.0, "fundo": "p37811798.mp4",
         "tags": [{"small": "Convite", "txt": "💬 pelo WhatsApp", "em": "WhatsApp", "x": 560, "y": 1300, "r": 4, "am": True}]},
        {"tipo": "cheia", "marca": "s3", "src": "p40337142.mp4", "ini": 6,
         "tags": [{"txt": "📍 GPS do app", "em": "GPS", "x": 60, "y": 420, "r": -4},
                  {"txt": "⌚ Relógio", "em": "relógio", "x": 560, "y": 640, "r": 4, "am": True},
                  {"txt": "💬 “corri 5 km”", "em": "mensagem", "x": 120, "y": 900, "r": -3}]},
        {"tipo": "fone", "marca": "s4", "src": "tela-ranking.mp4", "ini": 0.3, "vel": 1.0, "fundo": "p37811798.mp4",
         "tags": [{"small": "Esta semana", "txt": "👑 1º lugar", "em": "pódio", "x": 600, "y": 900, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s5", "src": "chat-almoco.mp4", "ini": 1.0, "vel": 1.0, "fundo": "p37811798.mp4",
         "tags": [{"small": "Foto do prato", "txt": "🔥 calorias na hora", "em": "calorias", "x": 560, "y": 560, "r": 5, "am": True}]},
        {"tipo": "camcorpo", "marca": "s6", "src": "corpo-frente-b.mp4", "ini": 0.05, "vel": 0.25, "foto1": 0.3, "lado": 1.2, "foto2": 2.0, "legenda_y": 1450},
        {"tipo": "cheia", "marca": "s7", "src": "p37811798.mp4", "ini": 0.5},
        FIM,
    ])
FALA["v2-equipe-ranking"] = [
    [("Sua equipe de corrida agora tem rânquin.", "Sua equipe de corrida agora tem ranking.")],
    [("Cria o grupo e chama a turma pelo uótsap.", "Cria o grupo e chama a turma pelo WhatsApp.")],
    [("Todo quilômetro conta: gê pê ésse, relógio, ou uma mensagem no uótsap.", "Todo km conta: GPS, relógio ou uma mensagem no WhatsApp.")],
    [("No pódio, quem correu mais na semana e no mês.", "No pódio, quem correu mais na semana e no mês.")],
    [("E cada um cuida da dieta no mesmo app: foto do prato, e as calorias na hora.", "E cada um cuida da dieta no mesmo app: foto do prato, e as calorias na hora.")],
    [("Duas fotos do corpo, e você acompanha a sua evolução.", "Duas fotos do corpo, e você acompanha a sua evolução.")],
    [("Chama a sua equipe.", "Chama a sua equipe.")],
]

# 3) Corre e come o dobro (humor) + app completo
V["v2-corre-come"] = dict(
    letreiro=["CORRIDA · DIETA · TREINO ", "TUDO NUM APP SÓ ", "CORRIDA · DIETA · TREINO "],
    destaques=["corre", "dobro", "perceber", "455", "calorias", "almoço", "348", "cabe", "academia", "WhatsApp", "cintura", "app", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "p31328825.mp4", "ini": 20, "interroga": "perceber"},
        {"tipo": "numero", "marca": "s2", "acima": "🔥 Corrida de 5 km", "de": 0, "ate": 455, "un": "kcal", "abaixo": "gastas no treino",
         "nota": "Exemplo: 5 km em 32 min. Varia com o seu peso.", "em": "455", "fundo": "p31328825.mp4"},
        {"tipo": "scan", "marca": "s3", "src": "p9218614.jpg", "fundo": "p9218614.jpg", "mira": "foto", "varre": "foto", "varre_dur": 1.0,
         "rotulo": "📸 Foto do almoço", "legenda_y": 1450, "pontos": PRATO_348},
        {"tipo": "fone", "marca": "s4", "src": "chat-treinodia.mp4", "ini": 1.2, "vel": 1.0, "fundo": "acad2_5837806.mp4",
         "tags": [{"small": "17:00", "txt": "🏋️ Treino A", "em": "academia", "x": 560, "y": 560, "r": 5, "am": True}]},
        {"tipo": "medida", "marca": "s5", "titulo": "Suas medidas", "cintura": 90.4, "gmin": 23, "gmax": 29, "em1": "cintura", "em2": 1.6,
         "selo_em": "fotos", "fundo": "corpo-frente-a.mp4", "legenda_y": 1300},
        {"tipo": "fone", "marca": "s6", "src": "tela-corrida.mp4", "ini": 0.2, "vel": 1.0, "fundo": "p31328825.mp4",
         "tags": [{"txt": "🏃 Corrida", "em": "Corrida", "x": 40, "y": 420, "r": -4, "am": True}, {"txt": "📸 Dieta", "em": "dieta", "x": 640, "y": 620, "r": 4},
                  {"txt": "🏋️ Treino", "em": "treino", "x": 40, "y": 1000, "r": -3}, {"txt": "📏 Medidas", "em": "medidas", "x": 620, "y": 1200, "r": 4, "am": True}]},
        FIM,
    ])
FALA["v2-corre-come"] = [
    [("Você corre cinco quilômetros, e depois come o dobro sem perceber?", "Você corre 5 km e depois come o dobro sem perceber?")],
    [("No Nutriforma, a corrida mostra: quatrocentas e cinquenta e cinco calorias gastas.", "No Nutriforma, a corrida mostra: 455 calorias gastas.")],
    [("Aí você manda a foto do almoço:", "Aí você manda a foto do almoço:"), ("trezentas e quarenta e oito calorias. Cabe no seu dia.", "348 calorias. Cabe no seu dia.")],
    [("No dia sem corrida, o treino da academia chega no uótsap.", "No dia sem corrida, o treino da academia chega no WhatsApp.")],
    [("E duas fotos por mês mostram a cintura caindo.", "E duas fotos por mês mostram a cintura caindo.")],
    [("Corrida, dieta, treino e medidas, num app só.", "Corrida, dieta, treino e medidas, num app só.")],
]

FIMF = [("Nutriforma.", "Nutriforma."), ("Corrida, dieta e treino no mesmo app.", "Corrida, dieta e treino no mesmo app."), ("Teste grátis por sete dias.", "Teste grátis por 7 dias.")]

if __name__ == "__main__":
    sys.path.insert(0, "/home/claude/facilweb-midia/kit/video/narrado")
    from voz_kokoro import narrar
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(V)
    for vid in ids:
        pasta = os.path.join(gerar.AQUI, vid)
        os.makedirs(pasta, exist_ok=True)
        if not os.path.exists(os.path.join(pasta, "voz.json")) or "--voz" in sys.argv:
            cenas = [(f"s{i+1}", t) for i, t in enumerate(FALA[vid])] + [("fim", FIMF)]
            print(vid, "voz local:", narrar(cenas, os.path.join(pasta, "voz.wav"), os.path.join(pasta, "voz.json")), "s")
        cfg = json.loads(json.dumps(V[vid]))
        cfg["ssml"] = [" ".join(f for f, _ in t) for t in FALA[vid]]  # só para o voz.ssml de registro
        gerar.preparar(vid, cfg)
