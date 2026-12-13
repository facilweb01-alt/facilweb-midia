"""Reels da Corrida (13/12/2026): GPS + calorias, turma e ranking, plano até a prova.
Usa o mesmo motor e a mesma voz (Azure, Francisca) dos narrados. Sem "sem cartão" no fim.
Uso: python3 gerar_corrida.py [id ...]   (sem id = todos) e depois bash montar.sh <id>
"""
import json, os, sys
import gerar

CORRIDA = "/home/claude/facilweb-midia/nutriforma-videos/2026-12-corrida/midia"
_achar_antigo = gerar.achar


def achar(nome):
    p = os.path.join(CORRIDA, nome)
    return p if os.path.exists(p) else _achar_antigo(nome)


gerar.achar = achar
B, ZAP = gerar.B, gerar.ZAP
gerar.FIM = f'<bookmark mark="fim"/>Nutriforma. {B(150)}Dieta e corrida no mesmo app. {B(200)}Teste grátis por sete dias.'
FIM = {"tipo": "fim", "marca": "fim", "titulo_em": "Dieta", "nota_em": "grátis",
       "titulo": 'Dieta e corrida<br>no <span class="am">mesmo app</span>',
       "sub": "GPS, plano até a prova, ranking com a turma<br>e as calorias somadas no seu dia", "nota": "7 dias grátis"}
LETREIRO = ["CORRIDA NO NUTRIFORMA ", "GPS · PLANO · RANKING ", "CORRIDA NO NUTRIFORMA "]

V = {}

# 1) GPS + calorias na dieta
V["r01-gps-dieta"] = dict(
    ssml=[
        f"Você corre 5 quilômetros {B(50)}e o seu app de dieta {B(50)}nem fica sabendo?",
        f"No Nutriforma agora tem Corrida. {B(100)}Toca em começar {B(50)}e o GPS mede tudo:",
        f"tempo, distância e ritmo, {B(50)}o mapa do percurso {B(50)}e um aviso por voz a cada quilômetro.",
        f"Terminou? {B(100)}As calorias da corrida {B(50)}entram na hora no seu dia.",
        f"E ainda sai um card pronto {B(50)}para postar nos Stories.",
    ],
    letreiro=LETREIRO,
    destaques=["corre", "dieta", "sabendo", "corrida", "GPS", "ritmo", "mapa", "voz", "calorias", "dia", "card", "Stories", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "amigos_8402094.mp4", "ini": 1, "interroga": "sabendo"},
        {"tipo": "fone", "marca": "s2", "src": "gps.mp4", "ini": 0.4, "vel": 1.0, "fundo": "amigos_8402094.mp4",
         "tags": [{"small": "Novo", "txt": "🏃 Corrida", "em": "Corrida", "x": 560, "y": 520, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s3", "src": "gps.mp4", "ini": 8.2, "vel": 1.15, "fundo": "amigos_8402094.mp4",
         "tags": [{"small": "Ao vivo", "txt": "⏱️ tempo e ritmo", "em": "ritmo", "x": 40, "y": 330, "r": -4},
                  {"small": "No mapa", "txt": "📍 o seu percurso", "em": "mapa", "x": 560, "y": 980, "r": 4, "am": True},
                  {"small": "A cada km", "txt": "🔊 aviso por voz", "em": "voz", "x": 40, "y": 1180, "r": -3}]},
        {"tipo": "numero", "marca": "s4", "acima": "🔥 Corrida de 5 km", "de": 0, "ate": 455, "un": "kcal", "abaixo": "somadas no seu dia",
         "nota": "Exemplo: 5 km em 32 min. Varia com o seu peso.", "em": "calorias", "fundo": "amigos_8402094.mp4"},
        {"tipo": "fone", "marca": "s5", "src": "gps.mp4", "ini": 26.5, "vel": 0.5,
         "tags": [{"small": "1 toque", "txt": "📲 Stories", "em": "Stories", "x": 600, "y": 560, "r": 5, "am": True}]},
        FIM,
    ])

# 2) Turma e ranking
V["r02-turma-ranking"] = dict(
    ssml=[
        f"Três amigos, {B(50)}45 quilômetros em dezembro {B(50)}e só um no topo do ranking.",
        f"No Nutriforma você cria um grupo {B(50)}e chama a turma pelo {ZAP}.",
        f"Todo quilômetro conta: {B(80)}GPS do app, {B(50)}relógio {B(50)}ou mandando no {ZAP}.",
        f"E o ranking mostra quem está na frente, {B(50)}na semana e no mês.",
        f"Quem vai ficar com a coroa? {B(100)}Chama a turma.",
    ],
    letreiro=["CORRA COM A TURMA ", "RANKING · DESAFIO ", "CORRA COM A TURMA "],
    destaques=["amigos", "45", "topo", "ranking", "grupo", "turma", "WhatsApp", "conta", "GPS", "relógio", "frente", "coroa", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "amigos_7263153.mp4", "ini": 0.5},
        {"tipo": "fone", "marca": "s2", "src": "tela-grupos.mp4", "ini": 0.6, "vel": 1.0, "fundo": "amigos_7263158.mp4",
         "tags": [{"small": "Convite", "txt": "💬 pelo WhatsApp", "em": "turma", "x": 560, "y": 1300, "r": 4, "am": True}]},
        {"tipo": "grade", "marca": "s3", "cols": 1, "titulo": 'Todo km<br><span class="am">conta</span>', "fundo": "amigos_7263158.mp4", "itens": [
            {"txt": "📍 GPS do app", "em": "GPS"}, {"txt": "⌚ Relógio", "em": "relógio"}, {"txt": "💬 WhatsApp: “corri 5 km”", "em": "mandando"}]},
        {"tipo": "fone", "marca": "s4", "src": "tela-ranking.mp4", "ini": 0.3, "vel": 1.0, "fundo": "amigos_7263158.mp4",
         "tags": [{"small": "Esta semana", "txt": "👑 1º lugar", "em": "frente", "x": 600, "y": 900, "r": 5, "am": True}]},
        {"tipo": "cheia", "marca": "s5", "src": "amigos_7263158.mp4", "ini": 2, "interroga": "coroa"},
        FIM,
    ])

# 3) Plano até a prova + WhatsApp
V["r03-plano-prova"] = dict(
    ssml=[
        f"Você quer correr 10 quilômetros {B(50)}mas não sabe o treino de amanhã?",
        f"Responde 6 perguntas {B(50)}e o Nutriforma monta o seu plano, {B(50)}até o dia da prova.",
        f"Às 6 da manhã {B(50)}o treino chega no seu {ZAP}, {B(50)}com o ritmo {B(50)}e o que comer antes.",
        f"Correu? {B(80)}Manda: {B(50)}corri 5 quilômetros em 32 minutos.",
        f"Ele registra, {B(50)}soma as calorias {B(50)}e segura o plano {B(50)}se o treino pesar.",
    ],
    letreiro=["DO ZERO À PROVA ", "5 · 10 · 15 KM ", "DO ZERO À PROVA "],
    destaques=["10", "treino", "amanhã", "6", "plano", "prova", "WhatsApp", "ritmo", "comer", "corri", "registra", "calorias", "pesar", "grátis"],
    cenas=[
        {"tipo": "cheia", "marca": "s1", "src": "amigos_8691731.mp4", "ini": 1, "interroga": "amanhã"},
        {"tipo": "fone", "marca": "s2", "src": "plano.mp4", "ini": 0.8, "vel": 1.6, "fundo": "amigos_8691731.mp4",
         "tags": [{"small": "Prova", "txt": "🏁 em 42 dias", "em": "prova", "x": 580, "y": 1250, "r": 4, "am": True}]},
        {"tipo": "fone", "marca": "s3", "src": "chat-corridadia.mp4", "ini": 0.8, "vel": 1.0, "fundo": "amigos_8691731.mp4",
         "tags": [{"small": "06:00", "txt": "Treino do dia", "em": "manhã", "x": 560, "y": 520, "r": 5, "am": True}]},
        {"tipo": "fone", "marca": "s4", "src": "chat-corridadia.mp4", "ini": 7.0, "vel": 1.0,
         "tags": [{"small": "Você", "txt": "corri 5 km em 32 min", "em": "corri", "x": 60, "y": 1190, "r": -3}]},
        {"tipo": "fone", "marca": "s5", "src": "chat-corridadia.mp4", "ini": 10.5, "vel": 0.8,
         "tags": [{"small": "Somado no dia", "txt": "🔥 455 kcal", "em": "calorias", "x": 600, "y": 560, "r": 5, "am": True}]},
        FIM,
    ])

# Fala (Kokoro, voz local) x legenda, por cena. A voz do Azure deu 401 em 13/12: até o Marcelo
# renovar a chave, a narração sai pela voz local (pf_dora).
FIMF = [("Nutriforma.", "Nutriforma."), ("Dieta e corrida no mesmo app.", "Dieta e corrida no mesmo app."), ("Teste grátis por sete dias.", "Teste grátis por 7 dias.")]
FALA = {
    "r01-gps-dieta": [
        [("Você corre cinco quilômetros, e o seu app de dieta nem fica sabendo?", "Você corre 5 km e o seu app de dieta nem fica sabendo?")],
        [("No Nutriforma, agora tem Corrida.", "No Nutriforma agora tem Corrida."), ("Toca em começar, e o gê pê ésse mede tudo:", "Toca em começar e o GPS mede tudo:")],
        [("tempo, distância e ritmo, o mapa do percurso, e um aviso por voz a cada quilômetro.", "tempo, distância e ritmo, o mapa do percurso e um aviso por voz a cada km.")],
        [("Terminou?", "Terminou?"), ("As calorias da corrida entram na hora no seu dia.", "As calorias da corrida entram na hora no seu dia.")],
        [("E ainda sai um card pronto para postar nos stóris.", "E ainda sai um card pronto para postar nos Stories.")],
    ],
    "r02-turma-ranking": [
        [("Três amigos, quarenta e cinco quilômetros em dezembro, e só um no topo do rânquin.", "3 amigos, 45 km em dezembro e só um no topo do ranking.")],
        [("No Nutriforma, você cria um grupo, e chama a turma pelo uótsap.", "No Nutriforma você cria um grupo e chama a turma pelo WhatsApp.")],
        [("Todo quilômetro conta:", "Todo km conta:"), ("gê pê ésse do app, relógio, ou mandando no uótsap.", "GPS do app, relógio ou mandando no WhatsApp.")],
        [("E o rânquin mostra quem está na frente, na semana e no mês.", "E o ranking mostra quem está na frente, na semana e no mês.")],
        [("Quem vai ficar com a coroa?", "Quem vai ficar com a coroa?"), ("Chama a turma.", "Chama a turma.")],
    ],
    "r03-plano-prova": [
        [("Você quer correr dez quilômetros, mas não sabe o treino de amanhã?", "Você quer correr 10 km mas não sabe o treino de amanhã?")],
        [("Responde seis perguntas, e o Nutriforma monta o seu plano, até o dia da prova.", "Responde 6 perguntas e o Nutriforma monta o seu plano, até o dia da prova.")],
        [("Às seis da manhã, o treino chega no seu uótsap, com o ritmo e o que comer antes.", "Às 6 da manhã o treino chega no seu WhatsApp, com o ritmo e o que comer antes.")],
        [("Correu?", "Correu?"), ("Manda: corri cinco quilômetros em trinta e dois minutos.", "Manda: corri 5 km em 32 minutos.")],
        [("Ele registra, soma as calorias, e segura o plano se o treino pesar.", "Ele registra, soma as calorias e segura o plano se o treino pesar.")],
    ],
}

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
        gerar.preparar(vid, json.loads(json.dumps(V[vid])))
