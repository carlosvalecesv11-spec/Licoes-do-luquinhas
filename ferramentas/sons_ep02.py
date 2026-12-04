"""Trilha e efeitos sonoros do EP02, sintetizados (sem arquivos de som de fora), no tempo dos planos do roteiro.
Trilha leve de caixinha de música + ukulele; efeitos: pop, boing, sininho, whoosh, fiuuu, tic-tac, plim, zíper, pfff,
vento, passarinhos, cochichos, risadas, "aaah" da plateia, aplausos, estouro de confete.
A música para de repente no plano 7 (13,0 s), volta na cozinha, some no silêncio do plano 21 e volta cheia no plano 23.
Uso: python3 ferramentas/sons_ep02.py saida.wav [--duracao 72]   (o render_episodio.py chama sozinho)"""
import argparse, wave
import numpy as np

SR = 44100
RNG = np.random.default_rng(7)

def tt(d):
    return np.arange(int(d * SR)) / SR

def env(n, a=.005, r=.2):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    return e * np.exp(-t / max(r, 1e-4))

def fade(x, i=.005, o=.02):
    n = len(x); a = min(n, int(i * SR)); b = min(n, int(o * SR))
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x

def passa_banda(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x))

def soma(*xs):
    out = np.zeros(max(len(x) for x in xs))
    for x in xs:
        out[:len(x)] += x
    return out

def ruido(d):
    return RNG.standard_normal(int(d * SR))

def seno_var(freq):              # seno com frequência variando (array)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR)

# ------------------------------------------------------------------ efeitos
def pop():
    t = tt(.16)
    corpo = np.sin(2 * np.pi * np.cumsum(np.linspace(320, 70, len(t))) / SR) * env(len(t), .001, .05)
    estalo = passa_banda(ruido(.16), 900, 7000) * env(len(t), .0005, .012) * .6
    return (corpo + estalo[:len(corpo)]) * .9

def boing(f0=210, d=.55, prof=.45):
    t = tt(d)
    f = f0 * (1 + .35 * np.exp(-t * 3)) * (1 + prof * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 5))
    s = seno_var(f) + .3 * seno_var(2 * f)
    return s * env(len(t), .004, d * .45) * .7

def sino(f0=1568, d=1.3, brilho=1.0):
    t = tt(d); s = np.zeros(len(t))
    for k, (m, a, r) in enumerate([(1, 1, .9), (2.76, .45 * brilho, .35), (5.4, .25 * brilho, .18), (8.93, .12 * brilho, .08)]):
        s += a * np.sin(2 * np.pi * f0 * m * t + k) * np.exp(-t / (r * d))
    return s * np.minimum(1, t / .002) * .35

def whoosh(d=.32, lo=300, hi=3000):
    n = int(d * SR); t = np.arange(n) / SR
    x = ruido(d); out = np.zeros(n)
    for i, c in enumerate(np.linspace(lo, hi, 6)):       # banda que sobe
        seg = slice(i * n // 6, (i + 1) * n // 6 + n // 12)
        out[seg] += passa_banda(x, c * .6, c * 1.8)[seg]
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return out * e * 1.1

def fiuuu(d=.8, f0=700, f1=2600):
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    s = seno_var(f) * .5 + seno_var(f * 1.5) * .15
    s *= np.sin(np.pi * t / d) ** .7
    brilho = np.zeros(len(t))
    for k in range(int(d * 14)):
        i = int(RNG.uniform(0, len(t) - 2000)); g = sino(RNG.uniform(2500, 4200), .25) * .5
        brilho[i:i + len(g)] += g[:len(brilho) - i]
    return (s + brilho) * .45

def clique(f=2500, d=.03):
    return passa_banda(ruido(d), f * .7, f * 1.4) * env(int(d * SR), .0005, .005) * .9

def tic_tac(d, por_seg=2.0):
    out = np.zeros(int(d * SR))
    for k in range(int(d * por_seg)):
        c = clique(3000 if k % 2 == 0 else 2100)
        i = int(k / por_seg * SR); out[i:i + len(c)] += c[:len(out) - i]
    return out * .7

def plim():
    return soma(sino(2093, .9, 1.3) * 1.4, sino(3136, .6) * .5)

def tchim():   # "ting" da piscadinha
    return sino(2637, .7, 1.4) * 1.3

def toim():    # mola
    t = tt(.45); f = 520 * (1 - .45 * t / .45) * (1 + .25 * np.sin(2 * np.pi * 22 * t) * np.exp(-t * 6))
    return seno_var(f) * env(len(t), .002, .18) * .7

def plop():
    t = tt(.12); f = 180 + 900 * (t / .12)
    return seno_var(f) * env(len(t), .001, .04) * .8

def ziper():
    d = .38; out = np.zeros(int(d * SR)); pos = 0.0; k = 0
    while pos < d - .01:
        c = clique(3800 + 800 * (k % 3), .012) * .6
        i = int(pos * SR); out[i:i + len(c)] += c[:len(out) - i]
        pos += .022 - .01 * pos / d; k += 1
    return out

def pfff():
    d = .7; t = tt(d); x = ruido(d); out = np.zeros(len(t))
    for i, c in enumerate(np.linspace(1800, 400, 5)):
        seg = slice(i * len(t) // 5, (i + 1) * len(t) // 5)
        out[seg] = passa_banda(x, c * .5, c * 1.5)[seg]
    return out * env(len(t), .02, .3) * .9

def vento(d):
    x = passa_banda(ruido(d), 120, 900); t = tt(d)
    return x * (.5 + .5 * np.sin(2 * np.pi * .7 * t + 1) ** 2) * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4) * .5

def passarinhos(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 5)):
        base = RNG.uniform(2800, 4200)
        for j in range(RNG.integers(2, 4)):
            t = tt(.05); f = base * (1 + .5 * np.sin(np.pi * t / .05))
            c = seno_var(f) * np.sin(np.pi * t / .05) * .25
            i = int((RNG.uniform(0, d - .2) + j * .07) * SR); out[i:i + len(c)] += c[:len(out) - i]
    return out

FORMANTES = {"a": (800, 1200, 2500), "o": (500, 850, 2400), "e": (450, 1900, 2600), "u": (350, 700, 2400), "ã": (700, 1100, 2500)}
def voz(vogal, d, f0, glide=0.0, vib=5.0, sopro=.15):
    """vogal cantada simples: trem de pulsos filtrado nos formantes"""
    t = tt(d); f = f0 * (1 + glide * t / d) * (1 + .02 * np.sin(2 * np.pi * vib * t))
    fase = np.cumsum(f) / SR
    pulso = 2 * (fase % 1) - 1                       # serra
    src = pulso + sopro * ruido(d)
    out = np.zeros(len(t))
    for k, F in enumerate(FORMANTES[vogal]):
        out += passa_banda(src, F * .82, F * 1.18) / (k + 1)
    return out * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .06) * .5

def risada(d=1.2, f0=260):
    out = np.zeros(int(d * SR)); pos = RNG.uniform(0, .2)
    while pos < d - .2:
        h = voz("a", .11, f0 * RNG.uniform(.95, 1.1), glide=-.1) * env(int(.11 * SR), .01, .06) * 3
        i = int(pos * SR); out[i:i + len(h)] += h[:len(out) - i]; pos += RNG.uniform(.13, .18)
    return out

def risadas_fundo(d):
    out = np.zeros(int(d * SR))
    for k in range(6):
        r = risada(RNG.uniform(.6, 1.2), RNG.uniform(200, 340)) * .35
        i = int(RNG.uniform(0, d - 1.2) * SR); out[i:i + len(r)] += r[:len(out) - i]
    return out

def plateia_aaah(d=2.6):
    out = np.zeros(int(d * SR)); t = tt(d)
    for k in range(10):
        v = voz("a", d, RNG.uniform(160, 330), glide=RNG.uniform(-.05, .08), vib=RNG.uniform(4, 6), sopro=.4)
        out += v * RNG.uniform(.5, 1)
    return out * np.minimum(1, t / .5) * np.minimum(1, (d - t) / .8) * .25

def aplausos(d):
    out = np.zeros(int(d * SR)); t = np.arange(len(out)) / SR
    for k in range(int(d * 40)):
        c = passa_banda(ruido(.02), 900, 5000) * env(int(.02 * SR), .0005, .004)
        i = int(RNG.uniform(0, d - .03) * SR); out[i:i + len(c)] += c * RNG.uniform(.3, 1)
    return out * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .8) * .45

def cochicho(d=.45):
    t = tt(d); x = passa_banda(ruido(d), 2500, 8000)
    silabas = np.abs(np.sin(2 * np.pi * 7 * t)) ** 2
    return x * silabas * np.sin(np.pi * t / d) * .35

def estouro_confete():
    s = pop() * 1.4; d = 1.2; out = np.zeros(int(d * SR)); out[:len(s)] += s
    for k in range(60):
        c = clique(RNG.uniform(2000, 6000), .01) * RNG.uniform(.1, .35)
        i = int(RNG.exponential(.25) * SR) + 2000
        if i < len(out) - 500: out[i:i + len(c)] += c[:len(out) - i]
    return out

def ha(f0=210):
    return voz("ã", .38, f0, glide=.45, vib=0, sopro=.2) * 1.3

def oopa():
    return np.concatenate([voz("o", .45, 300, glide=.3), voz("a", .25, 360, glide=-.2)]) * 1.1

def coro_sininhos(d):
    out = np.zeros(int(d * SR)); notas = [1568, 1760, 2093, 2349, 2637, 3136]
    tempos = sorted(RNG.uniform(0, d - .4, int(d * 9)) ** 1.0)
    for k, t0 in enumerate(tempos):
        dens = t0 / d
        if RNG.random() > .25 + .75 * dens: continue
        s = sino(notas[k % len(notas)], .9) * (.25 + .5 * dens)
        i = int(t0 * SR); out[i:i + len(s)] += s[:len(out) - i]
    return out

def pad_subindo(d):
    t = tt(d); f = 196 * (1 + .5 * t / d)
    s = sum(seno_var(f * m) / (k + 1) for k, m in enumerate((1, 1.5, 2, 3)))
    trem = 1 + .5 * np.sin(2 * np.pi * (6 + 10 * t / d) * t)
    return s * trem * (t / d) ** 1.5 * .25

def passo(f=110):
    t = tt(.09)
    return np.sin(2 * np.pi * f * t) * env(len(t), .002, .03) * .5 + passa_banda(ruido(.09), 200, 1500) * env(len(t), .001, .015) * .3

# ------------------------------------------------------------------ trilha
NOTA = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
def hz(nome, oit):
    return 440 * 2 ** ((NOTA[nome] + 12 * (oit - 4) - 9) / 12)
ACORDES = {"C": ["C", "E", "G"], "G": ["G", "B", "D"], "Am": ["A", "C", "E"], "F": ["F", "A", "C"], "Em": ["E", "G", "B"], "Dm": ["D", "F", "A"]}

def caixinha(f, d=1.4):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + .12 * np.sin(2 * np.pi * 5.1 * f * t) * np.exp(-t * 14)
    return s * np.minimum(1, t / .002) * np.exp(-t * 2.6) * .32

def corda(f, d=1.2, brilho=.5):
    """ukulele: Karplus-Strong vetorizado (bloco a bloco)"""
    n = int(d * SR); N = max(2, int(SR / f)); y = np.zeros(n + N + 1)
    y[:N + 1] = RNG.uniform(-1, 1, N + 1) * (1 - brilho) + passa_banda(RNG.uniform(-1, 1, 4096), 200, 6000)[:N + 1] * brilho * 3
    i = N + 1
    while i < n:
        j = min(n, i + N)
        y[i:j] = .497 * (y[i - N:j - N] + y[i - N - 1:j - N - 1])
        i = j
    return y[:n] * .55

def pad(acorde, d, oit=3):
    t = tt(d); s = np.zeros(len(t))
    for k, nome in enumerate(ACORDES[acorde]):
        f = hz(nome, oit + (k == 0 and 0 or 0))
        s += np.sin(2 * np.pi * f * t + k) * .5 + np.sin(2 * np.pi * f * 2.003 * t) * .2
    return s * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4) * .07

def trecho(buf, t0, t1, bpm, prog, estilo, vol=1.0):
    """escreve um trecho de música em buf, de t0 a t1 (segundos do vídeo)"""
    bt = 60 / bpm; compasso = 4 * bt; r = np.random.default_rng(int(t0 * 10))
    escala = ["C", "D", "E", "G", "A"]
    k = 0; t = t0
    while t < t1 - .05:
        ac = prog[k % len(prog)]; notas = ACORDES[ac]
        dur = min(compasso, t1 - t)
        if estilo in ("alegre", "final", "ninar_cheio"):          # ukulele: ritmo D-DU-UDU
            for b, forca in [(0, 1), (1, .7), (1.5, .5), (2.5, .6), (3, .8), (3.5, .5)]:
                if b * bt >= dur: break
                for s_, nome in enumerate(["G"] + notas):
                    st = t + b * bt + s_ * .012
                    som = corda(hz(nome, 4 if s_ else 4), .9, .4) * forca * .22
                    escreve(buf, st, som * vol)
        if estilo in ("triste", "ninar", "ninar_cheio", "licao", "final"):
            escreve(buf, t, pad(ac, dur, 3) * vol * (1.4 if estilo == "licao" else 1))
        # caixinha de música: melodia / arpejo
        if estilo == "alegre":
            for b in range(8):
                if b * bt / 2 >= dur or r.random() < .25: continue
                nome = r.choice(notas + escala[:2]); escreve(buf, t + b * bt / 2, caixinha(hz(nome, 6), 1.0) * vol * .9)
        elif estilo in ("ninar", "ninar_cheio"):
            for b, nome in enumerate([notas[0], notas[1], notas[2], notas[1]] * 2):
                if b * bt / 2 < dur: escreve(buf, t + b * bt / 2, caixinha(hz(nome, 5 + (b % 4 == 2)), 1.4) * vol * .8)
        elif estilo == "triste":
            for b, nome in enumerate([notas[2], notas[1], notas[0]]):
                if b * bt * 1.3 < dur: escreve(buf, t + b * bt * 1.3, caixinha(hz(nome, 5), 1.8) * vol * .7)
        elif estilo == "licao":
            for b, nome in enumerate([notas[0], notas[2]]):
                if b * bt * 2 < dur: escreve(buf, t + b * bt * 2, caixinha(hz(nome, 5), 2.2) * vol * .6)
        elif estilo == "final":
            mel = [notas[2], notas[1], notas[0], notas[1], notas[2], notas[2], notas[2], None]
            for b, nome in enumerate(mel):
                if nome and b * bt / 2 < dur: escreve(buf, t + b * bt / 2, caixinha(hz(nome, 6), 1.2) * vol * .8)
        t += compasso; k += 1

def escreve(buf, t0, som, pan=0.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(som) <= 0: return
    if i < 0: som = som[-i:]; i = 0
    n = min(len(som), len(buf) - i)
    l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    buf[i:i + n, 0] += som[:n] * l * 1.41; buf[i:i + n, 1] += som[:n] * r * 1.41

def corte(buf, t0, t1, rampa=.03):     # silêncio seco entre t0 e t1
    a, b = int(t0 * SR), int(t1 * SR); buf[a:b] = 0
    n = int(rampa * SR); buf[max(0, a - n):a] *= np.linspace(1, 0, min(n, a))[:, None]

# ------------------------------------------------------------------ montagem
def gerar(total):
    musica = np.zeros((int((total + 2) * SR), 2)); fx = np.zeros_like(musica)
    # ---- trilha
    trecho(musica, 0.0, 13.0, 104, ["C", "G", "Am", "F"], "alegre", 1.0)
    corte(musica, 13.0, 17.2)                                     # plano 7: a música para de repente
    trecho(musica, 17.2, 23.4, 70, ["Am", "F", "C", "G"], "triste", .9)
    trecho(musica, 23.4, 25.0, 70, ["F", "G"], "ninar", .8)
    trecho(musica, 25.0, 35.0, 84, ["C", "Am", "F", "G"], "ninar", .9)
    trecho(musica, 35.0, 43.0, 96, ["F", "G", "Em", "Am"], "ninar_cheio", .9)
    corte(musica, 43.0, 47.0)                                     # silêncio antes da virada
    trecho(musica, 47.0, 51.0, 96, ["C", "G", "Am", "F"], "final", 1.0)
    trecho(musica, 51.0, 56.0, 84, ["F", "C", "Dm", "G"], "ninar", .85)
    trecho(musica, 56.0, 64.0, 66, ["Am", "F", "C", "G"], "licao", .9)
    trecho(musica, 64.0, total - .2, 96, ["C", "G", "Am", "F"], "final", .8)
    escreve(musica, total - 2.2, sum(caixinha(hz(n, 5), 2.4) for n in ["C", "E", "G"]) * .8)
    f = int((total - 1.0) * SR); musica[f:] *= np.linspace(1, 0, len(musica) - f)[:, None] ** 2
    corte(musica, 43.0, 47.0)
    # ---- efeitos
    E = lambda t0, som, v=1.0, pan=0.0: escreve(fx, t0, som * v, pan)
    E(0.25, pop(), 1.2); E(0.29, sino(2093, 1.2), .9)                                  # 1
    E(1.55, whoosh(.3, 600, 4000), .5); E(2.0, whoosh(.6, 300, 1200), .35)              # 2
    E(3.86, whoosh(.3), .9, .5)                                                          # whip
    E(4.42, fiuuu(.9), .9, .3)                                                           # 3
    E(5.46, whoosh(.3), .9, .5)
    E(5.62, fiuuu(.35, 1500, 2600), .6, -.4); E(5.98, boing(230), 1.0); E(6.06, sino(2349, 1.1), .9)   # 4
    E(7.2, risadas_fundo(2.2), .7); E(7.66, sino(1760, 1.0), .7, -.4); E(8.06, sino(2637, 1.0), .7, .4); E(8.22, boing(160, .4, .3), .5)
    E(9.25, whoosh(.32, 500, 3500), .9)
    E(9.6, risada(.8, 380), .5, .2); E(10.45, oopa(), .9); E(10.5, passo(90), 1.0); E(11.33, passo(80), 1.2)  # 6
    E(11.58, whoosh(.55, 300, 2500), .9, .4)                                             # 7
    E(13.0, vento(2.2), .9)                                                              # 8
    for k in range(4): E(13.05 + k * .42, passo(140), .35)
    E(14.6, whoosh(.4, 200, 900), .4)
    E(15.12, whoosh(.5, 800, 2500), .35); E(15.75, pfff(), 1.0)                          # 9
    E(15.95, clique(1200, .04), .5); E(16.35, clique(1200, .04), .5)
    E(17.2, tic_tac(2.4, 2), .8); E(18.4, sino(3520, .4), .4)                           # 10
    E(20.98, ziper(), 1.0); E(21.86, whoosh(.3), .9, -.5)                                # 11
    E(22.5, toim(), 1.0); E(22.85, plop(), 1.0)                                          # 12
    E(24.35, plim(), 1.0)                                                                # 13
    E(25.0, tic_tac(2.5, 7), .7); E(26.95, fiuuu(.7, 600, 2000), .8); E(27.5, whoosh(.5, 300, 2000), .5)   # 14
    E(28.0, fiuuu(2.8, 500, 1400), .8)                                                   # 15
    E(31.0, passarinhos(2.4), .7); E(31.62, boing(330, .35, .3), .7); E(31.72, sino(2349, 1.0), .7)   # 16
    E(33.78, whoosh(.18, 1000, 4000), .5); E(33.85, ha(), 1.0); E(34.86, whoosh(.3), .9, .5)   # 17
    for k, t0 in enumerate([35.12, 35.72, 36.32]):                                       # 18
        E(t0, cochicho(), .9, -.5 + .5 * k); E(t0 + .3, pop() * .5, .5)
    for k, t0 in enumerate([37.22, 37.44, 37.66]): E(t0, sino([1568, 2093, 2637][k], 1.1), .9, [-.5, .5, -.5][k])   # 19
    E(38.7, fiuuu(1.2, 700, 2600), .8); E(39.62, whoosh(.4, 400, 3000), .7)
    E(40.0, coro_sininhos(3.0), 1.0)                                                     # 20
    E(44.2, pad_subindo(2.8), 1.0)                                                       # 22
    for t0 in [44.35, 44.95, 45.5, 46.05, 46.3, 46.5, 46.65, 46.78, 46.88]: E(t0, sino(2093 * (1 + (t0 - 44) * .08), .7), .8)
    E(47.0, estouro_confete(), 1.0)                                                      # 23
    E(47.1, plateia_aaah(2.8), 1.0); E(47.6, aplausos(3.2), .9)
    E(54.75, tchim(), 1.0)                                                               # 25
    E(61.9, sino(2637, 1.6), .6); E(61.95, sino(3136, 1.6), .4)                         # 26
    E(65.0, whoosh(.5, 300, 1200), .25); E(69.1, boing(250), 1.0); E(69.15, sino(2093, 1.0), .6)   # 27
    mix = musica * .5 + fx * .8
    mix = mix[:int(total * SR)]
    ref = np.percentile(np.abs(mix), 99.95) or 1          # limitador suave: nada estoura, o resto sobe
    mix = np.tanh(mix / ref * 1.4)
    return mix * .89

def salvar(caminho, x):
    x = np.clip(x, -1, 1); dados = (x * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(dados.tobytes())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("saida"); ap.add_argument("--duracao", type=float, default=72.0)
    a = ap.parse_args()
    salvar(a.saida, gerar(a.duracao))
    print("sons:", a.saida)
