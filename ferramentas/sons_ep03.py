"""Som do EP03 ("A cidade onde ninguém podia olhar para o céu"), sintetizado (sem arquivos de fora) e preso aos tempos das falas
(episodios/ep03-ninguem-olha-o-ceu/tempos.json), então acompanha a narração quando ela entrar.

Ambiente misterioso: drone grave em ré menor que respira, vento, graves surdos; badaladas de sino; relógio; cortinas;
zumbido do poste; portas; passos; três batidas no vidro; rangido; papel e caneta; sussurros distantes e respiração;
caixinha de música na lembrança da mãe; brilho de vidro quando as janelas acendem; batidas abafadas no vidro;
rachaduras e estrondo no fim — e corte seco. A trilha abaixa sozinha embaixo de cada fala (nunca cobre a voz),
some antes das revelações (f23, f35) e quase desaparece na virada.
Uso: python3 ferramentas/sons_ep03.py saida.wav [--duracao 140]   (o render_episodio.py chama sozinho)"""
import argparse, importlib.util, json, os, re, wave
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("sons_ep02", os.path.join(AQUI, "sons_ep02.py"))
S2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(S2)
SR, tt, env, fade, passa_banda, ruido, seno_var = S2.SR, S2.tt, S2.env, S2.fade, S2.passa_banda, S2.ruido, S2.seno_var
RNG = np.random.default_rng(3)
EP = os.path.join(AQUI, "..", "episodios", "ep03-ninguem-olha-o-ceu")
TEMPOS = json.load(open(os.path.join(EP, "tempos.json")))
FALAS = {f["id"]: f["texto"] for f in json.load(open(os.path.join(EP, "falas.json")))}
I = lambda k: TEMPOS[k][0]
Fm = lambda k: TEMPOS[k][1]

def tPal(k, n):    # mesmo cálculo do planos.js: início da palavra n da fala k
    ws = FALAS[k].split(); peso = [len(re.sub(r"[^\wÀ-ú]", "", w)) + 2.5 + (3 if re.search(r"[.,!?…]$", w) else 0) for w in ws]
    return I(k) + (Fm(k) - I(k)) * sum(peso[:n]) / sum(peso)

# ------------------------------------------------------------------ sons
def sino_igreja(d=4.5, f0=196, dist=0.0):
    """badalada grave: parciais inarmônicas de sino de bronze, com batida do badalo"""
    t = tt(d); s = np.zeros(len(t))
    for m, a, r in [(.5, .55, 1.0), (1, 1, .8), (1.19, .5, .55), (1.5, .4, .45), (2.0, .35, .35), (2.52, .25, .25), (3.0, .15, .18), (4.07, .1, .12)]:
        s += a * np.sin(2 * np.pi * f0 * m * t * (1 + .0007 * np.sin(2 * np.pi * 3 * t))) * np.exp(-t / (r * d * .5))
    ataque = passa_banda(ruido(.05), 400, 5000) * env(int(.05 * SR), .0005, .01) * .8
    s[:len(ataque)] += ataque
    s *= np.minimum(1, t / .003) * .5
    if dist:
        s = passa_banda(s, 60, 2600 - 1800 * dist) * (1 - .55 * dist)
    return s

def tique(f=2400, d=.03):
    return passa_banda(ruido(d), f * .6, f * 1.6) * env(int(d * SR), .0005, .006) * .7

def clunk():
    t = tt(.5); return (np.sin(2 * np.pi * 90 * t) * np.exp(-t * 14) + passa_banda(ruido(.5), 200, 1800) * np.exp(-t * 40) * .5) * .8

def cortina_som(d=.6):
    t = tt(d); x = passa_banda(ruido(d), 500, 5000)
    return x * np.sin(np.pi * t / d) ** 1.5 * (.6 + .4 * np.sin(2 * np.pi * 9 * t)) * .22

def zumbido(d):
    t = tt(d); s = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 5)) * .05
    estalo = np.zeros(len(t))
    for k in range(int(d * 3)):
        i = RNG.integers(0, len(t) - 2000); estalo[i:i + 1500] += passa_banda(ruido(1500 / SR), 1500, 6000) * env(1500, .0005, .004) * .25
    return (s + estalo) * np.minimum(1, t / .3) * np.minimum(1, (d - t) / .3)

def porta_fecha():
    t = tt(.7); return (np.sin(2 * np.pi * 70 * t) * np.exp(-t * 18) * .9 + passa_banda(ruido(.7), 100, 900) * np.exp(-t * 25) * .6) * .8

def passo(peso=1.0, duro=False):
    d = .14; t = tt(d)
    x = passa_banda(ruido(d), 80, 1200 if not duro else 3000) * env(len(t), .002, .03)
    return (x + np.sin(2 * np.pi * 60 * t) * env(len(t), .001, .03) * .6) * .5 * peso

def batida_vidro():
    d = .5; t = tt(d)
    baque = np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) * .9 + passa_banda(ruido(d), 200, 2500) * np.exp(-t * 60) * .7
    vidro = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (8 + k * 3)) for k, f in enumerate((1730, 2480, 3360, 4120))) * .12
    return (baque + vidro) * .9

def rangido(d=.9, f0=180):
    t = tt(d); f = f0 * (1 + .25 * np.sin(2 * np.pi * .7 * t)) * (1 + .03 * RNG.standard_normal(len(t)).cumsum() / np.sqrt(len(t)))
    fase = np.cumsum(f) / SR; trem = (np.sin(2 * np.pi * fase) > .95).astype(float)
    return passa_banda(trem, 300, 3000) * np.sin(np.pi * t / d) * .5

def papel(d=.5):
    t = tt(d); x = passa_banda(ruido(d), 1500, 9000)
    return x * np.abs(np.sin(2 * np.pi * 11 * t)) ** 3 * np.sin(np.pi * t / d) * .18

def caneta(d=.35):
    t = tt(d); x = passa_banda(ruido(d), 2500, 8000)
    return x * (.5 + .5 * np.sin(2 * np.pi * 23 * t) ** 2) * np.sin(np.pi * t / d) * .12

def whoosh(d=.35, sobe=True):
    t = tt(d); x = ruido(d); out = np.zeros(len(t)); n = 8
    for k in range(n):   # varredura de filtro em blocos
        a, b = int(k * len(t) / n), int((k + 1) * len(t) / n); u = (k + .5) / n
        fc = 400 + 3500 * (u if sobe else 1 - u); out[a:b] = passa_banda(x, fc * .5, fc * 2)[a:b]
    return out * np.sin(np.pi * t / d) ** 2 * .5

def sussurro(d=1.4, claro=1.0):
    t = tt(d); x = passa_banda(ruido(d), 900, 6000 * claro)
    silabas = np.abs(np.sin(2 * np.pi * (2.6 + RNG.uniform(-.4, .4)) * t + RNG.uniform(0, 3))) ** 2
    form = passa_banda(x, 700, 1300) * 1.5 + passa_banda(x, 2200, 3200)
    return form * silabas * np.sin(np.pi * t / d) * .3

def respira(d=2.2):
    t = tt(d); x = passa_banda(ruido(d), 300, 2500)
    return x * np.maximum(0, np.sin(np.pi * t / (d * .45))) ** 2 * (t < d * .45) * .14 + x * np.maximum(0, np.sin(np.pi * (t - d * .5) / (d * .5))) ** 2 * (t >= d * .5) * .1

def ting(f=2200, d=2.5):
    t = tt(d); return sum(np.sin(2 * np.pi * f * m * t) * np.exp(-t * (2 + k * 1.5)) * a for k, (m, a) in enumerate(((1, 1), (2.01, .35), (3.03, .2), (5.1, .08)))) * .22

def grave(d=1.0, f=42):
    t = tt(d); return np.sin(2 * np.pi * f * t * (1 - .2 * t / d)) * np.exp(-t * 3 / d) * np.minimum(1, t / .02) * .9

def coracao():
    return np.concatenate([grave(.25, 48) * .8, np.zeros(int(.12 * SR)), grave(.3, 44) * .6])

def racha(d=.6, forte=1.0):
    t = tt(d); out = np.zeros(len(t))
    for k in range(int(30 * forte)):
        i = int(RNG.exponential(.12) * SR)
        if i < len(t) - 800:
            c = passa_banda(ruido(800 / SR), 1500, 9000) * env(800, .0003, .003) * RNG.uniform(.3, 1)
            out[i:i + 800] += c
    return out * .6 + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 6) * .4 * forte

def estrondo(d=4.0):
    t = tt(d); x = passa_banda(ruido(d), 25, 220)
    return x * np.minimum(1, t / d * 1.4) ** 2 * 1.4

def caixinha(t0, notas, bpm, buf, vol=.25, dist=0.0):
    """caixinha de música meio desafinada (a lembrança)"""
    for k, n in enumerate(notas):
        if n is None: continue
        f = 440 * 2 ** ((n - 69) / 12) * (1 + RNG.uniform(-.006, .006)); d = 1.6; t = tt(d)
        s = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 4.02 * t) * np.exp(-t * 6)) * np.exp(-t * 2.5) * np.minimum(1, t / .002)
        escreve(buf, t0 + k * 60 / bpm, s * vol)

# ------------------------------------------------------------------ trilha
def drone(total, nivel):
    """pad grave em ré menor que respira; nivel(t) dá o volume ao longo do tempo"""
    t = tt(total); s = np.zeros(len(t))
    for f, a in [(36.7, .5), (73.4, .5), (110, .3), (146.8, .18), (174.6, .14), (220, .07), (233.1, .04)]:
        lfo = .6 + .4 * np.sin(2 * np.pi * (.05 + f / 4000) * t + f)
        s += a * lfo * np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * .13 * t))
    ar = passa_banda(ruido(total), 150, 600) * (.5 + .5 * np.sin(2 * np.pi * .07 * t)) * .25
    return (s * .32 + ar) * nivel(t)

def acorde(buf, t0, d, notas, vol=.12, ataque=1.5, brilho=1.0):
    t = tt(d); s = np.zeros(len(t))
    for n in notas:
        f = 440 * 2 ** ((n - 69) / 12)
        for dt in (-.003, .003):
            s += np.sin(2 * np.pi * f * (1 + dt) * t) + .25 * brilho * np.sin(2 * np.pi * 2 * f * (1 + dt) * t)
    s *= np.minimum(1, t / ataque) * np.minimum(1, (d - t) / 1.2) * vol / len(notas)
    escreve(buf, t0, s)

def escreve(buf, t0, som, vol=1.0):
    i = int(t0 * SR)
    if i >= len(buf) or i + len(som) <= 0: return
    a = max(0, -i); som = som[a:]; i = max(0, i)
    n = min(len(som), len(buf) - i); buf[i:i + n] += som[:n] * vol

def reverb(x, seg=2.6, mix=.35):
    n = int(seg * SR); t = np.arange(n) / SR
    ir = RNG.standard_normal(n) * np.exp(-t * 6.9 / seg); ir = passa_banda(ir, 200, 5000); ir /= np.sqrt(np.sum(ir ** 2))
    N = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return x * (1 - mix) + y * mix

def gerar(total):
    n = int(total * SR)
    musica, fx, longe = np.zeros(n), np.zeros(n), np.zeros(n)     # 'longe' passa por reverb grande

    # ---- nível da trilha ao longo do tempo (some antes das revelações, quase desaparece na virada)
    pontos = [(0, .55), (I("f13") - .3, .55), (I("f13"), .25), (Fm("f13") + 1.0, .25), (I("f14"), .5),
              (I("f22"), .6), (I("f23") - .2, .05), (I("f25"), .05), (I("f25") + .3, .55), (I("f26"), 1.0), (I("f27") + 2, .8),
              (I("f34"), .8), (I("f35") - .3, .04), (I("f36") - .2, .04), (I("f36") + .5, .3), (I("f38"), .45),
              (I("f39"), .6), (I("f41"), 1.1), (total - .02, 1.2), (total, 0)]
    xs, ys = zip(*pontos)
    def nivel(t):
        base = np.interp(t, xs, ys)
        fala = np.zeros_like(t)                     # abaixa embaixo de cada fala (a voz manda)
        for k in FALAS:
            a, b = TEMPOS[k]; fala = np.maximum(fala, np.clip(np.minimum((t - a + .25) / .25, (b + .3 - t) / .35), 0, 1))
        return base * (1 - .35 * fala)
    musica += drone(total, nivel)

    # ---- vento: lá fora mais forte, dentro de casa abafado
    tv = tt(total); vento = passa_banda(ruido(total), 120, 1100) * (.5 + .5 * np.sin(2 * np.pi * .09 * tv + 1) ** 2) * (.7 + .3 * np.sin(2 * np.pi * .023 * tv))
    fora = [(0, I("f05") - .3), (I("f08") - .2, I("f09") - .1), (I("f18") + .5, I("f35")), (I("f36"), I("f37")), (I("f40"), total)]
    mask = np.full(n, .25)
    for a, b in fora:
        mask[int(a * SR):int(b * SR)] = 1.0
    mask = np.convolve(mask, np.ones(int(.4 * SR)) / int(.4 * SR), "same")
    fx += vento * mask * .22

    # ---- cena 1–2: corvos longe, relógio, 18h
    p2_ini, p2_fim = I("f01") + 2.5, I("f02") - .1; virada = p2_ini + .55 * (p2_fim - p2_ini)
    for k in range(int((p2_fim - p2_ini) * 2) + 1):
        escreve(fx, p2_ini + k * .5, tique(3000 if k % 2 else 2200), .5)
    escreve(fx, virada, clunk(), .9); escreve(longe, virada, grave(1.6, 40), .8)
    # ---- cortinas fechando
    for i in range(4):
        escreve(fx, I("f02") - .1 + .15 + i * .5, cortina_som(.7), 1.0)
    # ---- poste zumbindo
    escreve(fx, I("f03") - .1, zumbido(I("f04") - I("f03") + .1), 1.0)
    # ---- seis badaladas (perto) e as portas
    for i in range(6):
        escreve(longe, I("f04") + .25 + i * .78, sino_igreja(4.5, 196), .3)
    p6 = tPal("f04", 7)
    for at in (0, .35, .7, 1.0):
        for s in range(4): escreve(fx, p6 + at + s * .27, passo(.5), .6)
        escreve(longe, p6 + at + 1.1 + .1, porta_fecha(), .55)
    # ---- sala: abajur, respiração do pai
    escreve(fx, I("f05") - .15, respira(2.4), .6)
    # ---- quarto: silêncio, cortina, três batidas no vidro, rangido
    escreve(fx, I("f07") - .2, cortina_som(1.6), .5)
    bat = [Fm("f07") + .3 + d for d in (0, .42, .84)]
    for b in bat: escreve(fx, b, batida_vidro(), 1.0); escreve(longe, b, batida_vidro(), .3)
    escreve(fx, bat[2] + .3, rangido(.9, 170), .5)
    # ---- prédio: vento forte e um grave (a altura)
    escreve(longe, I("f08") - .15, grave(2.0, 38), .6)
    # ---- cortina abrindo, papel, caneta escrevendo a frase
    escreve(fx, I("f09") + .15, cortina_som(1.3), 1.0)
    escreve(fx, I("f10"), papel(1.2), .8)
    for k in range(len(FALAS["f12"].split())):
        escreve(fx, tPal("f12", k), caneta(.3), .9)
    escreve(longe, Fm("f12") + .45, grave(1.2, 46), .9); escreve(fx, Fm("f12") + .45, respira(1.0)[:int(.5 * SR)], 1.2)
    # ---- lembrança: caixinha de música quente + projetor
    D, F_, A, Bb, C, E, G = 62, 65, 69, 70, 72, 64, 67
    caixinha(I("f13") - .1, [A, F_, D, E, F_, G, A, None, Bb, A, G, F_], 92, musica, .2)
    acorde(musica, I("f13") - .1, Fm("f13") - I("f13") + 1.3, [50, 57, 62, 65], vol=.12, ataque=.6)
    for k in range(int((Fm("f13") - I("f13") + 1) * 12)):
        escreve(fx, I("f13") + k / 12, tique(5000, .01), .08)
    # ---- noite seguinte: seis badaladas lá longe; a voz
    for i in range(6):
        escreve(longe, I("f14") + .3 + i * (I("f15") + .15 - I("f14") - .3) / 5, sino_igreja(5.0, 185, dist=.6), .45)
    for k, t0 in enumerate([tPal("f15", 5) + .2, I("f16") - .1, I("f17") - .2, I("f17") + .7, I("f18") - .4]):
        escreve(longe, t0, sussurro(1.3 + .3 * (k % 2), .7), .55)
    escreve(fx, I("f16") - .1, respira(1.6), .9)
    # ---- whips, escada correndo
    for tw in (I("f18") - .1, I("f32") - .1, tPal("f32", 3) - .05):
        escreve(fx, tw - .15, whoosh(.32), .8)
    t = I("f18") - .1
    while t < I("f19") - .2:
        escreve(fx, t, passo(.9, True), .9); t += .23
    # ---- rua deserta: postes, passos lentos, sussurros em volta
    escreve(fx, I("f19") - .1, zumbido(2.5) * .6, .7)
    for k in range(4):
        escreve(fx, I("f21") + k * .6, passo(.6), .7)
    for k in range(5):
        escreve(longe, I("f20") + k * .9 + RNG.uniform(0, .3), sussurro(1.2, .6), .4)
    # ---- "Vinha de cima" / "Levantei a cabeça": respiração e silêncio
    escreve(fx, I("f22") - .1, respira(2.0), 1.0)
    escreve(longe, I("f23") + .2, coracao(), .9)
    # ---- o céu: a primeira janela, depois milhares
    tj = tPal("f25", 1)
    escreve(longe, tj, ting(1760, 3.0), 1.0)
    for k in range(14):
        escreve(longe, tj + .4 + k * .08 + RNG.uniform(0, .1), ting(RNG.uniform(1500, 3200), 1.5), .25)
    for k in range(90):
        escreve(longe, I("f26") - .4 + k * .025 + RNG.uniform(0, .2), ting(RNG.uniform(1200, 4200), 1.2), .1)
    acorde(musica, I("f26") - .5, 6.0, [38, 50, 57, 62, 65, 69], vol=.3, ataque=1.4)
    acorde(musica, I("f27"), Fm("f29") - I("f27") + 1, [38, 50, 58, 62, 65], vol=.16, ataque=2)
    # ---- a mãe: vozes abafadas, choro distante (sussurros), batidas no vidro
    escreve(longe, I("f30"), sussurro(2.0, .5), .5)
    for k in range(10):
        escreve(fx, I("f31") + .2 + k * .14, batida_vidro() * .5, .5)
    # ---- o pai na porta: rangido da porta, luz
    escreve(fx, tPal("f32", 3), rangido(1.4, 140), .6)
    acorde(musica, I("f34") - .1, 3.5, [46, 53, 58, 62], vol=.13, ataque=1.0)
    # ---- a virada: silêncio, coração; depois as batidas de todos no vidro
    for k in range(3):
        escreve(longe, I("f35") + .3 + k * .85, coracao(), .8)
    t = I("f36") - .1
    while t < I("f37") - .1:
        for j in range(3): escreve(longe, t + RNG.uniform(0, .25), batida_vidro() * RNG.uniform(.2, .45), .5)
        t += .3
    acorde(musica, I("f37") - .1, Fm("f38") - I("f37") + 1.5, [50, 57, 62, 66, 69], vol=.2, ataque=.4, brilho=1.4)   # o lado claro
    acorde(musica, I("f38") - .1, Fm("f38") - I("f38") + 1.2, [38, 45, 50, 53], vol=.22, ataque=.8)
    # ---- o céu rachando
    escreve(fx, tPal("f39", 4), batida_vidro() * .6, .7); escreve(fx, Fm("f39") - .2, racha(.6, .5), .8)
    escreve(fx, I("f40") + .2, respira(1.8), .7)
    escreve(longe, I("f41") - .4, estrondo(total - I("f41") + .4), .9)
    t = I("f41") + .3
    while t < total - .2:
        escreve(fx, t, racha(.7, 1.0), .9); t += RNG.uniform(.25, .5)

    longe = reverb(longe, 3.2, .55)
    mix = musica * .55 + fx * .85 + longe * .8
    mix = reverb(mix, 1.6, .12)
    mix[int((total - .04) * SR):] = 0                         # corte seco no fim
    ref = np.percentile(np.abs(mix), 99.95) or 1
    return np.tanh(mix / ref * 1.3) * .88

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("saida"); ap.add_argument("--duracao", type=float, default=TEMPOS["total"])
    a = ap.parse_args()
    x = gerar(a.duracao)
    est = np.stack([x, np.concatenate([np.zeros(int(.012 * SR)), x[:-int(.012 * SR)]])], 1)   # um tiquinho de largura estéreo
    with wave.open(a.saida, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(est, -1, 1) * 32767).astype("<i2").tobytes())
    print(a.saida, f"{a.duracao:.1f} s")

if __name__ == "__main__":
    main()
