"""Narração local com Kokoro (voz pf_dora, pt-BR), reserva quando a voz do Azure não responde.
Gera voz.wav (44,1 kHz) e voz.json no mesmo formato do voz.py: {palavras:[{w,a,d}], marcas:[{nome,t}], dur}.

Uso (por código): from voz_kokoro import narrar
  narrar(cenas, "voz.wav", "voz.json")
  cenas = [("s1", [("texto falado", "texto da legenda"), ...]), ..., ("fim", [...])]
O texto falado pode trocar números e marcas por extenso ("uótsap"); a legenda mostra como se escreve.
Kokoro não devolve o tempo de cada palavra: dentro de cada trecho, as palavras da legenda são
distribuídas pelo tamanho (sílabas aproximadas), entre o início e o fim da fala do trecho.
"""
import json, os, re
import numpy as np
import soundfile as sf

MODELO = "/home/claude/kokoro/kokoro-v1.0.onnx"
VOZES = "/home/claude/kokoro/voices-v1.0.bin"
SR_OUT = 44100
_k = None


def _kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(MODELO, VOZES)
    return _k


def _peso(w):
    v = len(re.findall(r"[aeiouáéíóúâêôãõà]", w.lower()))
    if re.search(r"\d", w):
        v = max(v, 2 * len(re.findall(r"\d", w)))
    return max(1, v) + 0.4


def _apara(s, sr, lim=0.012):
    idx = np.where(np.abs(s) > lim)[0]
    if not len(idx):
        return s, 0
    a = max(0, idx[0] - int(0.02 * sr)); b = min(len(s), idx[-1] + int(0.04 * sr))
    return s[a:b], a


def narrar(cenas, wav, js, voz="pf_dora", velocidade=1.08, pausa_trecho=0.18, pausa_cena=0.32):
    k = _kokoro()
    partes, palavras, marcas, t = [], [], [], 0.0
    sr_k = 24000
    for nome, trechos in cenas:
        marcas.append({"nome": nome, "t": round(t, 6)})
        for i, (fala, legenda) in enumerate(trechos):
            s, sr_k = k.create(fala, voice=voz, speed=velocidade, lang="pt-br")
            s, _ = _apara(np.asarray(s, dtype=np.float32), sr_k)
            dur = len(s) / sr_k
            ws = legenda.split()
            pesos = [_peso(w) for w in ws]; tot = sum(pesos); a = t
            for w, p in zip(ws, pesos):
                d = dur * p / tot
                palavras.append({"w": w, "a": round(a, 6), "d": round(d * 0.92, 6)})
                a += d
            partes.append(s); t += dur
            pz = pausa_trecho if i < len(trechos) - 1 else pausa_cena
            partes.append(np.zeros(int(pz * sr_k), dtype=np.float32)); t += pz
    audio = np.concatenate(partes)
    # reamostra para 44,1 kHz (linear) e normaliza o pico
    n_out = int(len(audio) * SR_OUT / sr_k)
    out = np.interp(np.linspace(0, len(audio) - 1, n_out), np.arange(len(audio)), audio).astype(np.float32)
    out = out / max(1e-6, np.abs(out).max()) * 0.89
    sf.write(wav, out, SR_OUT)
    dur = round(len(out) / SR_OUT, 3)
    json.dump({"palavras": palavras, "marcas": marcas, "dur": dur}, open(js, "w"), ensure_ascii=False, indent=1)
    return dur
