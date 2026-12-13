"""2 reels SÓ de corrida (13/12/2026, pedido do Marcelo depois de aprovar os 3 da v2): sem dieta nem medidas.
c3-ritmo-km: GPS ao vivo, voz a cada km, parciais, card dos Stories, evolução.
c3-rumo-prova: plano até a prova, treino do dia no WhatsApp, registro por mensagem, relógio, calendário de provas.
Uso: python3 gerar_corrida3.py [id ...]  e depois  bash montar.sh <id>
"""
import json, os, sys
import gerar
import gerar_corrida2  # achar() com as pastas da Corrida e das cenas de prova (Pexels)

FIM = {"tipo": "fim", "marca": "fim", "titulo_em": "corrida", "nota_em": "grátis",
       "titulo": 'Sua corrida<br>no <span class="am">Nutriforma</span>',
       "sub": "GPS com mapa e voz · plano até a prova<br>treino do dia no WhatsApp · relógio", "nota": "7 dias grátis"}
FIMF = [("Nutriforma.", "Nutriforma."), ("A sua corrida, do primeiro treino até a prova.", "A sua corrida, do primeiro treino até a prova."), ("Teste grátis por sete dias.", "Teste grátis por 7 dias.")]

V, FALA = {}, {}

V["c3-ritmo-km"] = dict(
    letreiro=["KM A KM ", "GPS · MAPA · VOZ ", "KM A KM "],
    destaques=["ritmo", "quilômetro", "começar", "GPS", "tempo", "distância", "mapa", "voz", "parciais", "card", "Stories", "recordes", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "p41596226.mp4", "ini": 2, "interroga": "quilômetro"},
        {"tipo": "fone", "marca": "s2", "src": "gps.mp4", "ini": 0.5, "vel": 1.0, "fundo": "p34970829.mp4",
         "tags": [{"small": "1 toque", "txt": "▶ Começar corrida", "em": "começar", "x": 520, "y": 1250, "r": 4, "am": True}]},
        {"tipo": "fone", "marca": "s3", "src": "gps.mp4", "ini": 8.0, "vel": 1.4, "fundo": "p34970829.mp4",
         "tags": [{"small": "Ao vivo", "txt": "⏱️ tempo e ritmo", "em": "tempo", "x": 40, "y": 330, "r": -4},
                  {"small": "Percurso", "txt": "📍 no mapa", "em": "mapa", "x": 600, "y": 980, "r": 4, "am": True}]},
        {"tipo": "cheia", "marca": "s4", "src": "p34970829.mp4", "ini": 3,
         "tags": [{"small": "🔊 No fone", "txt": "“1 quilômetro. Ritmo: 5 e 42”", "em": "voz", "x": 60, "y": 520, "r": -3, "am": True}]},
        {"tipo": "fone", "marca": "s5", "src": "gps.mp4", "ini": 21.5, "vel": 0.7, "fundo": "p34970829.mp4",
         "tags": [{"small": "Parciais", "txt": "⚡ Km 1 · 5:42", "em": "parciais", "x": 560, "y": 900, "r": 4, "am": True}]},
        {"tipo": "fone", "marca": "s6", "src": "gps.mp4", "ini": 27.0, "vel": 0.5,
         "tags": [{"small": "1 toque", "txt": "📲 Stories", "em": "Stories", "x": 600, "y": 560, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s7", "src": "evolucao-corrida.png", "fundo": "p41596226.mp4",
         "tags": [{"small": "Recorde", "txt": "⚡ melhor ritmo", "em": "recordes", "x": 560, "y": 1180, "r": 4, "am": True}]},
        FIM,
    ])
FALA["c3-ritmo-km"] = [
    [("Você sabe qual foi o seu ritmo em cada quilômetro?", "Você sabe qual foi o seu ritmo em cada quilômetro?")],
    [("No Nutriforma, você toca em começar, e o gê pê ésse mede tudo.", "No Nutriforma, você toca em começar e o GPS mede tudo.")],
    [("Tempo, distância e ritmo ao vivo, com o mapa do percurso.", "Tempo, distância e ritmo ao vivo, com o mapa do percurso.")],
    [("E a cada quilômetro, uma voz avisa o seu tempo e o seu ritmo.", "E a cada quilômetro, uma voz avisa o seu tempo e o seu ritmo.")],
    [("No fim, as parciais de cada quilômetro.", "No fim, as parciais de cada quilômetro.")],
    [("E um card com o desenho do percurso, pronto para os stóris.", "E um card com o desenho do percurso, pronto para os Stories.")],
    [("Semana a semana, os seus quilômetros e os seus recordes.", "Semana a semana, os seus quilômetros e os seus recordes.")],
]

V["c3-rumo-prova"] = dict(
    letreiro=["RUMO À PROVA ", "5 · 10 · 15 KM ", "RUMO À PROVA "],
    destaques=["10", "treino", "amanhã", "6", "perguntas", "prova", "plano", "contagem", "WhatsApp", "corri", "relógio", "Garmin", "calendário", "próxima", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "p37811795.mp4", "ini": 1, "interroga": "amanhã"},
        {"tipo": "fone", "marca": "s2", "src": "plano.mp4", "ini": 0.8, "vel": 1.7, "fundo": "p37737708.mp4",
         "tags": [{"small": "1 minuto", "txt": "6 perguntas", "em": "perguntas", "x": 560, "y": 1250, "r": 4, "am": True}]},
        {"tipo": "fone", "marca": "s3", "src": "tela-corrida.mp4", "ini": 0.2, "vel": 1.0, "fundo": "p37737708.mp4",
         "tags": [{"small": "Sua prova", "txt": "🏁 faltam 42 dias", "em": "contagem", "x": 560, "y": 560, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s4", "src": "chat-corridadia.mp4", "ini": 0.8, "vel": 1.0, "fundo": "p37737708.mp4",
         "tags": [{"small": "06:00", "txt": "Treino do dia", "em": "WhatsApp", "x": 560, "y": 520, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s5", "src": "chat-corridadia.mp4", "ini": 7.0, "vel": 1.0,
         "tags": [{"small": "Você", "txt": "corri 5 km em 32 min", "em": "corri", "x": 60, "y": 1190, "r": -3}]},
        {"tipo": "fone", "marca": "s6", "src": "relogio.png", "fundo": "p38575795.mp4",
         "tags": [{"small": "Relógio", "txt": "⌚ entra sozinha", "em": "sozinha", "x": 560, "y": 600, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s7", "src": "provas.png", "fundo": "p38575795.mp4",
         "tags": [{"small": "Perto de você", "txt": "🏁 próximas provas", "em": "calendário", "x": 420, "y": 1250, "r": 4, "am": True}]},
        {"tipo": "cheia", "marca": "s8", "src": "p38575795.mp4", "ini": 1},
        FIM,
    ])
FALA["c3-rumo-prova"] = [
    [("Você quer correr dez quilômetros, mas não sabe o treino de amanhã?", "Você quer correr 10 km mas não sabe o treino de amanhã?")],
    [("Responde seis perguntas: o seu nível, a distância, os dias e a data da prova.", "Responde 6 perguntas: o seu nível, a distância, os dias e a data da prova.")],
    [("O plano sai semana a semana, com contagem regressiva.", "O plano sai semana a semana, com contagem regressiva.")],
    [("Às seis da manhã, o treino do dia chega no seu uótsap.", "Às 6 da manhã o treino do dia chega no seu WhatsApp.")],
    [("Correu? Manda: corri cinco quilômetros em trinta e dois minutos.", "Correu? Manda: corri 5 km em 32 minutos.")],
    [("Tem relógio Garmin? A corrida entra sozinha.", "Tem relógio Garmin? A corrida entra sozinha.")],
    [("E o calendário de provas, para escolher a próxima.", "E o calendário de provas, para escolher a próxima.")],
    [("Bora pra largada?", "Bora pra largada?")],
]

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
        cfg["ssml"] = [" ".join(f for f, _ in t) for t in FALA[vid]]
        gerar.preparar(vid, cfg)
