"""Teste de estilo: narração + efeitos + render. Saída em render/teste-estilo/.
    VOZ=/caminho/vits-piper-pt_BR-faber-medium python3 ferramentas/teste_estilo.py audio|folha|video"""
import asyncio, base64, io, json, os, subprocess, sys, wave
import numpy as np, soundfile as sf
from render_episodio import RAIZ, servidor

SAIDA = os.path.join(RAIZ, "render", "teste-estilo"); os.makedirs(SAIDA, exist_ok=True)
SR, FPS = 44100, 30
FALAS = ["Nesse lugar, tudo que você não fala vira pedra.", "Quem guarda muito, não consegue mais andar.",
         "O Seu Zé guardou uma desculpa por vinte anos.", "Ontem, o saco dele rasgou.",
         "E eu li a primeira pedra.", "Tinha o nome da minha avó."]
PAUSA = [.3, .25, .25, .45, .55, .95]
rng = np.random.default_rng(7)

def audio():
    from piper_tts import PiperVoice, SynthesisConfig
    V = os.environ["VOZ"]
    voz = PiperVoice.load(V + "/pt_BR-faber-medium.onnx", config_path=V + "/pt_BR-faber-medium.onnx.json")
    t, partes, tempos = .1, [], []
    for txt, p in zip(FALAS, PAUSA):
        with wave.open("/tmp/f.wav", "wb") as w:
            voz.synthesize_wav(txt, w, syn_config=SynthesisConfig(length_scale=.98))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/f.wav", "-ar", str(SR), "/tmp/f2.wav"], check=True)
        s, _ = sf.read("/tmp/f2.wav", dtype="float32")
        i = np.where(np.abs(s) > .012)[0]; s = s[max(0, i[0] - 400): i[-1] + 1500]
        partes.append((t, s)); tempos.append(dict(ini=round(t, 3), fim=round(t + len(s) / SR, 3), texto=txt)); t += len(s) / SR + p
    total = t; N = int(total * SR)
    json.dump(dict(total=round(total, 3), falas=tempos), open(os.path.join(SAIDA, "tempos.json"), "w"), ensure_ascii=False)
    narr = np.zeros(N)
    for ini, s in partes:
        a = int(ini * SR); narr[a:a + len(s)] += s[:N - a]
    narr *= .9 / np.abs(narr).max()

    fx = np.zeros(N)
    def poe(q, s, g=1.0):
        a = int(max(0, q) * SR); s = s[:max(0, N - a)]; fx[a:a + len(s)] += s * g
    X = lambda d: np.arange(int(d * SR)) / SR
    suave = lambda r, k: np.convolve(r, np.ones(k) / k, "same")
    def whoosh(d=.35):
        x = X(d); j = x / d
        return suave(rng.normal(0, 1, len(x)), 14) * np.sin(np.pi * j) ** 2 * 1.8
    def boom(d=.8):
        x = X(d); return np.tanh(2.2 * np.sin(2 * np.pi * (70 * x - 22 * x * x)) * np.exp(-x * 6)) + suave(rng.normal(0, 1, len(x)), 5) * np.exp(-x * 22) * .8
    def toc(d=.16):
        x = X(d); return np.sin(2 * np.pi * 150 * x) * np.exp(-x * 40) + suave(rng.normal(0, 1, len(x)), 4) * np.exp(-x * 60) * .6
    def pop():
        x = X(.13); return np.sin(2 * np.pi * (330 * x + 2600 * x * x)) * np.exp(-x * 28)
    def sino(f, d=1.4):
        x = X(d); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x * 6)) * np.exp(-x * 3.5) * np.minimum(1, x * 400)
    def rasgo(d=.55):
        x = X(d); r = np.diff(rng.normal(0, 1, len(x) + 1)); return r * (np.sin(2 * np.pi * (38 * x + 20 * x * x)) > -.3) * np.exp(-x * 4) * .8
    def estala(d=.1):
        x = X(d); return np.diff(rng.normal(0, 1, len(x) + 1)) * np.exp(-x * 80)
    def sobe(d):
        x = X(d); j = x / d; return (np.sin(2 * np.pi * (90 * x + 190 * x ** 2 / d)) * .5 + suave(rng.normal(0, 1, len(x)), 8)) * j ** 2.5
    def coracao():
        b = np.zeros(int(.6 * SR))
        for q, g in ((0, 1), (.22, .7)):
            x = X(.2); s = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 20) * g; a = int(q * SR); b[a:a + len(s)] += s
        return b

    def em(i, frac): return tempos[i]["ini"] + (tempos[i]["fim"] - tempos[i]["ini"]) * frac
    d = lambda i: tempos[i]["fim"] - tempos[i]["ini"]
    # cortes (mesmos pontos do compositor)
    for i, fr, g in ((0, .24, .5), (0, .55, .55), (2, .55, .55), (4, 0, .55), (5, 0, .5), (1, 0, .35)):
        poe(em(i, fr) - .16, whoosh(), g)
    # 1 susto
    poe(0, boom(), .55); poe(.05, coracao(), .6); poe(em(0, .15), whoosh(.45), .7)
    # 2 passos arrastados
    for k in range(6): poe(em(0, .26) + k * .27, toc(), .35)
    # 3 balão → pedra
    plano = em(0, .86) - em(0, .55)
    poe(em(0, .55) + plano * .06, pop(), .5); poe(em(0, .55) + plano * .72, sino(660, .8), .35); poe(em(0, .55) + plano * .72, estala(), .8)
    # 4 queda
    fim4 = tempos[1]["ini"] - .1; q4 = em(0, .86); poe(q4 + (fim4 - q4) * .35, boom(1.0), 1.0)
    # 5-6 morro e queda de joelhos
    for k in range(3): poe(em(1, .05) + k * .4, toc(.2), .3)
    q6, f6 = em(1, .45), tempos[2]["ini"] - .1; poe(q6 + (f6 - q6) * .5, boom(.9), .9)
    # 7 briga e porta
    poe(em(2, 0) - .1, sino(990, 1.2), .25)
    q7, f7 = tempos[2]["ini"] - .1, em(2, .55); poe(q7 + (f7 - q7) * .68, boom(.7), 1.0); poe(q7 + (f7 - q7) * .68, estala(.2), .9)
    # 8 relógio acelerando
    q, k = em(2, .57), 0
    while q < tempos[3]["ini"] - .1:
        poe(q, estala(.05), .5); q += max(.05, .17 - k * .012); k += 1
    # 9-10 costura e rasgo
    q9, f9 = tempos[3]["ini"] - .1, em(3, .42); poe(q9, sobe(f9 - q9), .6)
    for k in range(7): poe(q9 + (f9 - q9) * (.3 + k * .1), estala(), .7)
    poe(f9, rasgo(), 1.0); poe(f9, boom(1.0), .9)
    for k in range(16): poe(f9 + .15 + rng.random() * .9, toc(), .3 + rng.random() * .45)
    # 11-13 pedra, nome, rosto
    poe(em(4, .65), sino(880), .3)
    q12, f12 = tempos[5]["ini"] - .1, em(5, .55)
    for k in range(4): poe(q12 + (f12 - q12) * (.12 + (k + 1) * .14), sino([784, 988, 1175, 1568][k], 1.0), .3)
    poe(f12 - .9, sobe(.9), .35); poe(f12, boom(), .6)
    for q in (tempos[5]["fim"] + .05, total - .7): poe(q, coracao(), .9)
    poe(total - .75, boom(1.0), .9)

    # ambiente: grilos de noite, vento no morro, e um grave tenso por baixo
    x = np.arange(N) / SR
    grilo = np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 26 * x) > .2) * (np.sin(2 * np.pi * 1.6 * x) > .35)
    vento = suave(rng.normal(0, 1, N), 220) * (1 + .6 * np.sin(2 * np.pi * .35 * x)) * 4
    drone = sum(np.sin(2 * np.pi * f * x) for f in (55, 55.4, 82.4, 110.2)) / 4
    noite = ((x < tempos[1]["ini"]) | (x > tempos[3]["ini"])) * 1.0
    fx += grilo * noite * .018 + vento * .05 + drone * (.10 + .08 * x / total)
    # notas de caixinha, esparsas e menores
    for k, q in enumerate(np.arange(.3, total - 1, .62)):
        poe(q, sino([440, 523, 659, 523, 415, 523, 659, 831][k % 8]), .07)
    fx = np.clip(fx * .62, -.98, .98); fx[-int(.1 * SR):] *= np.linspace(1, 0, int(.1 * SR))
    # os efeitos abaixam enquanto a voz fala
    env = np.convolve(np.abs(narr), np.ones(int(.18 * SR)) / int(.18 * SR), "same")
    fx *= 1 - .65 * np.clip(env / .05, 0, 1)
    mix = np.tanh((narr * 1.05 + fx * .8) * 1.05)
    sf.write(os.path.join(SAIDA, "som.wav"), mix, SR)
    print("duração", round(total, 2))

JPG = "(t) => { window.quadro(t); return document.getElementById('tela').toDataURL('image/jpeg', .92).split(',')[1]; }"

async def abrir(p, porta):
    nav = await p.chromium.launch()
    pg = await nav.new_page(viewport={"width": 1080, "height": 1920})
    erros = []; pg.on("pageerror", lambda e: erros.append(str(e)))
    await pg.goto(f"http://127.0.0.1:{porta}/compositor/estilo.html")
    try:
        await pg.wait_for_function("window.PRONTO===true", timeout=60000)
    except Exception:
        raise SystemExit(f"página não carregou: {erros}")
    return nav, pg

async def folha(p, porta):
    from PIL import Image
    nav, pg = await abrir(p, porta)
    ts = await pg.evaluate("INI.flatMap((a, i) => { const b = INI[i+1] ?? TOTAL - .8; return [a + (b-a)*.4, a + (b-a)*.85]; })")
    F = Image.new("RGB", (6 * 360, ((len(ts) + 5) // 6) * 640))
    for i, t in enumerate(ts):
        F.paste(Image.open(io.BytesIO(base64.b64decode(await pg.evaluate(JPG, t)))).resize((360, 640)), ((i % 6) * 360, (i // 6) * 640))
    F.save(os.path.join(SAIDA, "folha.jpg"), quality=88); await nav.close()

async def parte(p, porta, a, b, arq):
    nav, pg = await abrir(p, porta)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-tune", "grain", "-maxrate", "7M", "-bufsize", "14M", "-pix_fmt", "yuv420p", arq], stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(base64.b64decode(await pg.evaluate(JPG, i / FPS)))
    ff.stdin.close(); ff.wait(); await nav.close()

async def video(p, porta):
    total = json.load(open(os.path.join(SAIDA, "tempos.json")))["total"]
    n = int(total * FPS); partes = [os.path.join(SAIDA, f"p{i}.mp4") for i in (0, 1)]
    await asyncio.gather(parte(p, porta, 0, n // 2, partes[0]), parte(p, porta, n // 2, n, partes[1]))
    lista = os.path.join(SAIDA, "partes.txt"); open(lista, "w").write("".join(f"file '{x}'\n" for x in partes))
    mp4 = os.path.join(SAIDA, "teste-de-estilo.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", os.path.join(SAIDA, "som.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-ar", "44100",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    for x in partes + [lista]:
        os.remove(x)
    print(mp4)

async def main(modo):
    from playwright.async_api import async_playwright
    srv = servidor()
    async with async_playwright() as p:
        await (folha if modo == "folha" else video)(p, srv.server_address[1])

if __name__ == "__main__":
    audio() if sys.argv[1] == "audio" else asyncio.run(main(sys.argv[1]))
