"""Trilha original (sem direitos) para o quiz: trap-pop 140 BPM, com respiro nos relógios e queda na revelação.
Uso: python3 trilha.py saida.wav duracao "rel1-rev1,rel2-rev2,..." fim
"""
import sys, numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR = 44100; BPM = 140; B = 60 / BPM
rng = np.random.default_rng(11)
out, dur, janelas, fim = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4])
J = [tuple(map(float, j.split("-"))) for j in janelas.split(",") if j]
N = int(SR * dur); L = np.zeros(N); Rr = np.zeros(N)
def sos(kind, f): return butter(2, f, kind, fs=SR, output="sos")
def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    s = sig[: N - i] * g
    L[i:i + len(s)] += s * (1 - max(0, pan)); Rr[i:i + len(s)] += s * (1 + min(0, pan))
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR
    f = 50 + 120 * np.exp(-t * 30); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9) * 1.0
def clap():
    n = int(.25 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    e = np.exp(-t * 22) + .6 * np.exp(-np.maximum(t - .012, 0) * 30) * (t > .012) + .5 * np.exp(-np.maximum(t - .024, 0) * 26) * (t > .024)
    return sosfilt(sos("band", [900, 3500]), x) * e * .5
def hat(open_=False):
    n = int((.18 if open_ else .05) * SR); t = np.arange(n) / SR
    return sosfilt(sos("high", 7000), rng.standard_normal(n)) * np.exp(-t * (18 if open_ else 70)) * .22
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def sub(m, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * nota(m) * t) + .25 * np.sin(4 * np.pi * nota(m) * t)
    return np.tanh(1.6 * s) * np.minimum(1, t / .01) * np.exp(-t * 1.2) * .55
def pluck(m, d=.35):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * nota(m) * t * k + k)) / k for k in (1, 2.01))
    return sosfilt(sos("low", 2600), s) * np.exp(-t * 9) * .09
def riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    x = sosfilt(sos("high", 1500), rng.standard_normal(n)) * (t / d) ** 2 * .12
    return x
def em_janela(t): return any(a <= t < b for a, b in J)
prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (60, [67, 72, 76]), (55, [67, 71, 74])]  # Am F C G
nb = int(dur / B) + 1
for k in range(nb):
    t = k * B; bar = (k // 4) % 4; beat = k % 4
    if t >= fim - .05 and t < fim + 2 * B: continue  # silêncio curto antes da logo
    intro = t < 3.0
    jan = em_janela(t)
    root, chord = prog[bar]
    if not intro and not jan:
        if beat in (0, 2) or (beat == 3 and k % 8 == 7): put(kick(), t, .9)
        if beat in (1, 3): put(clap(), t, .8)
        if beat == 0: put(sub(root - 12, B * 2.2), t)
    if jan:  # relógio: só pulsação de kick abafado e hats acelerando
        put(sosfilt(sos("low", 300), kick()), t, .6)
    # hats em colcheias, rolos em semicolcheias no fim de cada 2 compassos
    for s in range(2):
        th = t + s * B / 2
        put(hat(), th, (.7 if s else .5) * (.5 if intro else 1), pan=.2)
    if k % 8 == 7 and not intro:
        for s in range(4): put(hat(), t + s * B / 4, .5, pan=-.2)
    # pluck da melodia
    if not jan:
        for s, idx in enumerate([0, 1, 2, 1]):
            put(pluck(chord[idx] + (12 if (k // 2) % 2 else 0)), t + s * B / 4 * 2 if s < 2 else t + s * B / 2, .8 if not intro else .5, pan=(-.3 if s % 2 else .3))
for a, b in J: put(riser(b - a), a, 1.0)
x = np.stack([L, Rr], 1)
x[: int(3 * SR)] = sosfilt(sos("low", 1200), x[: int(3 * SR)], axis=0) * 1.3  # intro abafada
fade = int(1.5 * SR); x[-fade:] *= np.linspace(1, 0, fade)[:, None]
x /= np.max(np.abs(x)) + 1e-9; x *= .9
wavfile.write(out, SR, (x * 32767).astype(np.int16))
print("ok", out)
