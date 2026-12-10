"""Narração (voz Piper pt_BR "faber"; pip install piper-tts), trilha de caixinha de música e efeitos do EP03.
Uso: VOZ=/caminho/vits-piper-pt_BR-faber-medium python3 ferramentas/audio_ep03.py
Saída: episodios/ep03-pedras-no-bolso/{narracao.mp3, trilha.mp3, tempos.json}"""
import json, os, subprocess, numpy as np, soundfile as sf
from piper_tts import PiperVoice, SynthesisConfig
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EP = os.path.join(RAIZ, "episodios", "ep03-pedras-no-bolso")
V = os.environ["VOZ"]; SR = 44100
falas = json.load(open(os.path.join(EP, "falas.json")))
tts = PiperVoice.load(V + "/pt_BR-faber-medium.onnx", config_path=V + "/pt_BR-faber-medium.onnx.json")

def voz(txt):
    import wave
    with wave.open("/tmp/v.wav", "wb") as w:
        tts.synthesize_wav(txt.replace("*", ""), w, syn_config=SynthesisConfig(length_scale=1.02))
    sr = sf.info("/tmp/v.wav").samplerate
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/v.wav", "-af",
                    f"asetrate={sr},aresample={SR}", "/tmp/v2.wav"], check=True)
    s, _ = sf.read("/tmp/v2.wav", dtype="float32")
    idx = np.where(np.abs(s) > 0.012)[0]
    return s[max(0, idx[0] - 600): idx[-1] + 1800]

# respiro depois de cada fala (maior antes das viradas)
PAUSA = {0: .35, 3: .45, 7: .45, 8: .5, 11: .35, 15: .5, 18: .8, 19: .5, 21: .6, 22: .7, 23: 1.4, 26: .8, 27: .6, 28: 2.0}
t = 0.15; tempos = []; partes = []
for i, f in enumerate(falas):
    s = voz(f); d = len(s) / SR
    partes.append((t, s)); tempos.append(dict(ini=round(t, 3), fim=round(t + d, 3), texto=f))
    t += d + PAUSA.get(i, .22)
total = t; N = int(total * SR)
narr = np.zeros(N, "float32")
for ini, s in partes:
    a = int(ini * SR); narr[a:a + len(s)] += s[:N - a]
narr *= 0.89 / np.abs(narr).max()

rng = np.random.default_rng(3)
mus = np.zeros(N, "float32")
def poe(buf, quando, s, g):
    a = int(quando * SR)
    if 0 <= a < len(buf):
        s = s[:len(buf) - a]; buf[a:a + len(s)] += s * g
def env(n, k): return np.exp(-np.linspace(0, k, n))
def sino(f, d=1.4):
    x = np.arange(int(d * SR)) / SR
    return (np.sin(2*np.pi*f*x) + .35*np.sin(2*np.pi*2*f*x)*np.exp(-x*5) + .12*np.sin(2*np.pi*4.2*f*x)*np.exp(-x*9)) * np.exp(-x*3.4) * np.minimum(1, x*300)
def hz(n): return 440 * 2 ** ((n - 69) / 12)

# caixinha de música: menor no mistério, maior depois que os dois se desculpam
virada = tempos[22]["ini"]
menor = [[57, 64, 69, 72], [53, 60, 65, 69], [50, 57, 62, 65], [52, 59, 64, 68]]
maior = [[60, 67, 72, 76], [55, 62, 67, 71], [57, 64, 69, 72], [53, 60, 65, 69]]
silencio = [(tempos[18]["fim"], tempos[20]["ini"]), (tempos[21]["fim"], virada + .2)]
q = 0.0; i = 0
while q < total:
    acorde = (maior if q >= virada else menor)[(i // 8) % 4]
    nota = acorde[[0, 1, 2, 3, 2, 1, 2, 3][i % 8]] + 12
    if not any(a <= q < b for a, b in silencio):
        poe(mus, q, sino(hz(nota)), .16)
        if i % 8 == 0: poe(mus, q, sino(hz(acorde[0] - 12), 2.8), .22)
    q += .36 if q >= virada else .42; i += 1

def baque(g=1.0):
    x = np.arange(int(.35*SR))/SR
    return (np.sin(2*np.pi*(90 - 80*x)*x)*np.exp(-x*16) + rng.normal(0, 1, len(x))*np.exp(-x*60)*.35) * g
def pop():
    x = np.arange(int(.12*SR))/SR; return np.sin(2*np.pi*(380 + 4200*x)*x)*np.exp(-x*35)
def chiado(d, sobe=True):
    n = int(d*SR); r = rng.normal(0, 1, n)
    k = 24; r = np.convolve(r, np.ones(k)/k, "same")*3
    j = np.linspace(0, 1, n); return r*np.sin(np.pi*j)**2*(j if sobe else 1)
def rasgo():
    n = int(.6*SR); r = np.diff(rng.normal(0, 1, n+1)); gate = (np.sin(np.linspace(0, 190, n)) > -.2)
    return r*gate*env(n, 3)*.6
def range_porta():
    x = np.arange(int(1.1*SR))/SR; f = 260 + 90*x + 30*np.sin(23*x)
    return np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.sin(np.pi*x/1.1)*(.5+.5*np.sin(55*x))*.25
def brilho(n=9, d=1.6):
    b = np.zeros(int((d+1.2)*SR), "float32")
    for k in range(n): poe(b, k*d/n, sino(hz([84, 88, 91, 96, 93][k % 5]), 1.0), .5)
    return b

fx = np.zeros(N, "float32")
def em(i, frac, s, g):
    t0 = tempos[i]; poe(fx, t0["ini"] + (t0["fim"] - t0["ini"])*frac, s, g)
em(0, .62, pop(), .5); em(0, .92, baque(), .9)
em(1, .45, pop(), .4); em(1, .8, baque(), .7); em(2, .55, baque(), .7); em(2, .85, pop(), .35)
em(4, -.05, chiado(.35), .35); em(6, 0, baque(), .5)
for i in (3, 7, 12, 14, 18, 24, 25): em(i, -.06, chiado(.28), .25)
em(8, .55, rasgo(), .8)
for k in range(9): em(8, .68 + k*.055, baque(.5 + .5*rng.random()), .7)
for k in range(3): em(11, k*.2, baque(), .6)
em(10, .6, sino(hz(88)), .25)
em(19, .72, range_porta(), .5); em(20, .55, chiado(.7), .3); em(20, .7, baque(), .9)
em(22, .72, sino(hz(76), 2.5), .3); em(23, 0, brilho(), .3); em(23, .8, brilho(12, 2.0), .2)
em(24, .75, sino(hz(91)), .25)
for k in range(3): em(26, .45 + k*.14, baque(), .55)
em(26, .98, brilho(), .22); em(28, .95, pop(), .5)

trilha = mus*0.55 + fx*0.6
trilha *= np.minimum(1, np.linspace(total, 0, N) / 1.2)
trilha = np.clip(trilha, -.95, .95)
for nome, s in (("narracao", narr), ("trilha", trilha)):
    sf.write(f"/tmp/{nome}.wav", s, SR)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"/tmp/{nome}.wav", "-b:a", "192k", os.path.join(EP, nome + ".mp3")], check=True)
json.dump(dict(total=round(total, 3), falas=tempos), open(os.path.join(EP, "tempos.json"), "w"), ensure_ascii=False, indent=1)
print("total", total)
