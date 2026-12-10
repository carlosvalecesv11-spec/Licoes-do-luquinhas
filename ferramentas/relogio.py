"""EP03: O relógio — narração de teste, trilha, efeitos e render. Saída em render/ep03-o-relogio/.
    VOZ=/caminho/vits-piper-pt_BR-faber-medium python3 ferramentas/relogio.py audio
    python3 ferramentas/relogio.py folha [de ate]     # quadros pra conferir
    python3 ferramentas/relogio.py video <parte> <de_n> # renderiza um pedaço
    python3 ferramentas/relogio.py juntar <n>
A narração final: salve cada fala no tempo do tempos.json (ou mande o áudio pra reajustar os planos)."""
import asyncio, base64, io, json, os, re, subprocess, sys, wave
import numpy as np, soundfile as sf
from render_episodio import RAIZ, servidor

SAIDA = os.path.join(RAIZ, "render", "ep03-o-relogio"); os.makedirs(SAIDA, exist_ok=True)
SR, FPS = 44100, 30
# (fala, pausa depois)
FALAS = [
    ("Nesse lugar, toda criança tem um relógio que anda pra trás.", .2), ("Quando ele zera, uma coisa acaba pra sempre.", .45),
    ("Ninguém consegue parar.", .15), ("Cada um conta uma coisa diferente, e ninguém avisa o que é.", .4),
    ("Quando um tá chegando no fim, a casa fica quieta.", .25), ("As mães choram no banheiro.", .3),
    ("A Bia, da minha sala, zerou o dela numa terça e ficou dois dias sem falar.", .5),
    ("O meu sempre marcou anos, então eu nem olhava.", .3), ("Minha mãe riscava minha altura na porta.", .15),
    ("Meu pai reclamava das costas.", .2), ("Minha avó, nos fundos, tinha uma gaveta que ninguém mexia.", .5),
    ("E toda noite eu fingia que tinha dormido no sofá, só pra ele me levar pra cama.", .15), ("Ele fingia que acreditava.", .7),
    ("Na segunda de manhã, o meu relógio mostrou seis dias.", .35), ("Minha mãe deixou o copo cair.", .35),
    ("Meu pai olhou, olhou de novo, e saiu sem tomar café.", .35), ("Perguntei se eu ia morrer.", .35),
    ("“Não, filho. Não é você.”", .45), ("Se não era eu… era quem?", .55),
    ("Meu pai ficou estranho.", .15), ("Me ensinou a amarrar a bota.", .1), ("Me ensinou a fritar ovo.", .15),
    ("Parecia alguém deixando instrução.", .45), ("Na quinta, abri a gaveta dele.", .25),
    ("Tinha um papel do hospital: cirurgia, e uma data.", .2), ("O dia depois do meu zero.", .6),
    ("Tentei parar o relógio.", .1), ("Bati com a colher.", .15), ("Botei no congelador, com o braço junto.", .2),
    ("Enrolei com fita.", .15), ("Ele só continuava.", .5), ("Então eu decidi: se eu não dormisse, ele não zerava.", .35),
    ("No domingo à noite, fiquei no sofá com meu pai, de olho bem aberto.", .15), ("Faltavam dez minutos.", .35),
    ("Ele me contava de quando eu cabia num braço só.", .25), ("A voz dele foi ficando longe.", 1.1),
    ("Quando abri o olho, era de manhã.", .35), ("Eu tava na minha cama.", .4), ("E o relógio marcava zero.", 1.1),
    ("Corri pro quarto dele.", .1), ("Cama arrumada. Banheiro vazio.", .15), ("Gritei “pai” até a garganta doer.", .6),
    ("“Na cozinha.”", .45), ("Ele tava sentado, de bolsa no colo, pronto pro hospital.", .25), ("Agarrei a perna dele e não soltei.", .3),
    ("Ele tentou me levantar, fez uma careta e me pôs no chão.", .4), ("O médico ia operar as costas dele.", .15),
    ("Depois disso, nunca mais podia pegar peso.", .45), ("“Então o que acabou, pai?”", .5), ("Ele olhou pro meu pulso.", .45),
    ("“Ontem. Quando eu te levei pra cama.”", .8), ("Foi a última vez que meu pai me carregou no colo.", .25), ("E eu tava dormindo.", 1.1),
    ("Chorei tanto que minha avó veio ver.", .3), ("Abriu a gaveta dela e tirou um relógio pequenininho, de criança.", .45),
    ("“É do seu pai.”", .4), ("Parado no zero há trinta anos.", .6), ("“Foi a última vez que aguentei ele no colo.", .2),
    ("Eu tava com pressa. Botei ele no chão e mandei andar.”", .6), ("Meu pai não sabia.", .4),
    ("Depois deitou a cabeça no colo dela.", .35), ("Daquele tamanho.", 1.1),
    ("A cirurgia deu certo.", .3), ("Quando ele voltou, deitei no sofá e fechei o olho, por costume.", .25),
    ("Ouvi ele parar do meu lado, sem poder fazer nada.", .55), ("Aí levantei, peguei a mão dele,", .15),
    ("e a gente foi andando até o quarto. Bem devagar.", .6), ("Dessa vez, eu prestei atenção.", 1.0),
]
NOITE = [(4, 5), (11, 12), (18, 18), (31, 35), (63, 67)]
DIA = [(6, 10), (13, 17), (19, 30), (36, 41), (43, 50), (53, 56), (59, 62)]
rng = np.random.default_rng(11)

def planos():
    js = open(os.path.join(RAIZ, "compositor", "relogio.js"), encoding="utf-8").read()
    return [(int(a), float(b), c) for a, b, c in re.findall(r"^P\((\d+), ([\d.]+), '(\w*)'", js, re.M)]

# ---------------------------------------------------------------- sons
X = lambda d: np.arange(int(d * SR)) / SR
def suave(r, k): return np.convolve(r, np.ones(k) / k, "same")
def ruido(n): return rng.normal(0, 1, n)
def chiado(n): return np.diff(rng.normal(0, 1, n + 1))
def whoosh(d=.35):
    x = X(d); return suave(ruido(len(x)), 14) * np.sin(np.pi * x / d) ** 2 * 1.8
def boom(d=.8):
    x = X(d); return np.tanh(2.2 * np.sin(2 * np.pi * (70 * x - 22 * x * x)) * np.exp(-x * 6)) + suave(ruido(len(x)), 5) * np.exp(-x * 22) * .8
def toc(d=.16):
    x = X(d); return np.sin(2 * np.pi * 150 * x) * np.exp(-x * 40) + suave(ruido(len(x)), 4) * np.exp(-x * 60) * .6
def tique(f=2100):
    x = X(.05); return np.sin(2 * np.pi * f * x) * np.exp(-x * 140) + chiado(len(x)) * np.exp(-x * 200) * .35
def pop():
    x = X(.13); return np.sin(2 * np.pi * (330 * x + 2600 * x * x)) * np.exp(-x * 28)
def sino(f, d=1.4):
    x = X(d); return (np.sin(2 * np.pi * f * x) + .4 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x * 6)) * np.exp(-x * 3.5) * np.minimum(1, x * 400)
def piano(f, d=2.2):
    x = X(d); s = sum(a * np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1.6 + h * .9)) for h, a in ((1, 1), (2, .35), (3, .16), (4, .07)))
    return s * np.minimum(1, x * 250) * np.minimum(1, (d - x) * 8)
def pad(fs, d):
    x = X(d); s = sum(np.sin(2 * np.pi * f * x) + .5 * np.sin(2 * np.pi * f * 1.004 * x) + .15 * np.sin(2 * np.pi * 2 * f * x) for f in fs) / len(fs)
    return s * np.minimum(1, x / .8) * np.minimum(1, (d - x) / .8).clip(0)
def estala(d=.1):
    x = X(d); return chiado(len(x)) * np.exp(-x * 80)
def vidro(d=.9):
    s = chiado(int(d * SR)) * np.exp(-X(d) * 14) * .9
    for _ in range(16):
        f = rng.uniform(2200, 6500); q = int(rng.uniform(0, .35) * SR); p = sino(f, .35) * .25; p = p[:len(s) - q]; s[q:q + len(p)] += p
    return s
def rasgo(d=.3):
    x = X(d); return chiado(len(x)) * (np.sin(2 * np.pi * 60 * x) > -.2) * np.sin(np.pi * x / d) * .8
def fritura(d):
    x = X(d); r = chiado(len(x)); return r * (.18 + (rng.random(len(x)) > .996) * 2.5) * np.minimum(1, x * 8) * np.minimum(1, (d - x) * 8)
def gaveta(d=.5):
    x = X(d); return suave(ruido(len(x)), 30) * np.sin(np.pi * x / d) * 3 + toc(d) * 0
def risco(d):
    x = X(d); return chiado(len(x)) * (np.sin(2 * np.pi * 9 * x) > 0) * .25
def coracao():
    b = np.zeros(int(.6 * SR))
    for q, g in ((0, 1), (.22, .7)):
        x = X(.2); s = np.sin(2 * np.pi * 55 * x) * np.exp(-x * 20) * g; a = int(q * SR); b[a:a + len(s)] += s
    return b
def passaro():
    x = X(.16); return np.sin(2 * np.pi * (3200 * x + 5200 * x * x)) * np.sin(np.pi * x / .16) ** 2

def audio():
    from piper_tts import PiperVoice, SynthesisConfig
    V = os.environ["VOZ"]
    voz = PiperVoice.load(V + "/pt_BR-faber-medium.onnx", config_path=V + "/pt_BR-faber-medium.onnx.json")
    t, partes, tempos = .15, [], []
    for txt, p in FALAS:
        with wave.open("/tmp/f.wav", "wb") as w:
            voz.synthesize_wav(re.sub("[“”]", "", txt), w, syn_config=SynthesisConfig(length_scale=.86))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "/tmp/f.wav", "-ar", str(SR), "/tmp/f2.wav"], check=True)
        s, _ = sf.read("/tmp/f2.wav", dtype="float32")
        i = np.where(np.abs(s) > .012)[0]; s = s[max(0, i[0] - 400): i[-1] + 1500]
        partes.append((t, s)); tempos.append(dict(ini=round(t, 3), fim=round(t + len(s) / SR, 3), texto=txt)); t += len(s) / SR + p * .72
    tempos.append(dict(ini=round(t, 3), fim=round(t + 3.2, 3), texto="")); total = t + 3.2
    json.dump(dict(total=round(total, 3), falas=tempos), open(os.path.join(SAIDA, "tempos.json"), "w"), ensure_ascii=False)
    N = int(total * SR)
    narr = np.zeros(N)
    for ini, s in partes:
        a = int(ini * SR); narr[a:a + len(s)] += s[:N - a]
    narr *= .9 / np.abs(narr).max()

    PL = planos()
    INI = [0 if i == 0 else tempos[f]["ini"] + (tempos[f]["fim"] - tempos[f]["ini"]) * fr - (.1 if fr == 0 else 0) for i, (f, fr, _) in enumerate(PL)]
    def S(f, n=0, k=0.0):
        """instante k (0–1) do n-ésimo plano da fala f"""
        L = [j for j, p in enumerate(PL) if p[0] == f]
        if not L:  # fala sem plano próprio: usa o tempo da própria fala
            return tempos[f]["ini"] + k * (tempos[f]["fim"] - tempos[f]["ini"])
        i = L[min(n, len(L) - 1)]
        fim = INI[i + 1] if i + 1 < len(INI) else total
        return INI[i] + k * (fim - INI[i])
    def dur(f, n=0): return S(f, n, 1) - S(f, n)

    fx, mus = np.zeros(N), np.zeros(N)
    def poe(q, s, g=1.0, alvo=None):
        alvo = fx if alvo is None else alvo
        a = int(max(0, q) * SR); s = s[:max(0, N - a)]; alvo[a:a + len(s)] += s * g

    # transições
    for q, (_, _, tr) in zip(INI, PL):
        if tr == "whip": poe(q - .16, whoosh(), .55)
        elif tr == "zoom": poe(q - .12, whoosh(.25), .4)
        elif tr == "flash": poe(q - .05, sino(1568, .9), .16); poe(q - .15, whoosh(.3), .35)
        elif tr == "escuro": poe(q, boom(.6), .22)
        elif tr == "corte": poe(q, tique(900), .25)

    # regra
    poe(0, boom(), .6)
    for q in np.arange(.05, S(0, 0, 1), .38): poe(q, tique(), .6)
    for i in range(3): poe(S(0, 1, .2 + i * .14), pop(), .45)
    for i in range(3): poe(S(1, 0, i * .17), tique(1500), .9)
    poe(S(1, 0, .52), boom(1.1), .9); poe(S(1, 0, .52), sino(220, 2), .3)
    for i in range(5): poe(S(2, 0, .1 + i * .18), toc(), .45)
    for i in range(4): poe(S(3, 0, i * .14), pop(), .55)
    for i in range(6): poe(S(3, 0, .6 + i * .07), pop(), .25)
    for q in np.arange(S(4), S(4, 0, 1), 1.0): poe(q, tique(1200), .4)
    for i in range(3): poe(S(5, 0, .2 + i * .3), sino(1900, .2), .12)
    poe(S(6, 1), boom(), .45); poe(S(6, 1, .1), tique(), .6)
    # casa
    poe(S(7), suave(ruido(int(dur(7) * SR)), 60) * 2.5 * np.abs(np.sin(2 * np.pi * .55 * X(dur(7)))), .25)
    poe(S(8, 0, .35), risco(dur(8) * .45), .6)
    poe(S(9, 0, .45), estala(.25), .9); poe(S(9, 0, .45), toc(), .8)
    for i in range(8): poe(S(10) + i * .24, tique(3200), .12)
    for i, f in enumerate((1319, 1568, 2093)): poe(S(10, 0, .58 + i * .1), sino(f), .18)
    for q in np.arange(S(11, 1, .05), S(11, 1, 1), .48): poe(q, toc(), .28)
    # seis dias
    q, k = S(13), 0
    while q < S(13, 0, .55): poe(q, tique(), .55); q += .035 + (k / 40) ** 2 * .12; k += 1
    poe(S(13, 0, .55), boom(1.2), .95); poe(S(13, 0, .7), coracao(), .9)
    poe(S(14, 0, .45), whoosh(.5), .5); poe(S(14, 1, .4), vidro(), .8); poe(S(14, 1, .4), toc(), .7)
    poe(S(15, 2, .68), boom(.5), .8); poe(S(15, 2, .68), estala(.2), .8)
    for i in range(2): poe(S(18, 0, .1 + i * .4), coracao(), .8)
    # aperto
    poe(S(19, 1, .3), risco(.4), .9)
    for i in range(5): poe(S(20, 0, .15 + i * .13), rasgo(.14), .25)
    poe(S(21), fritura(dur(21)), .5); poe(S(21, 0, .45), pop(), .5); poe(S(21, 0, .75), toc(), .45)
    for i in range(3): poe(S(22, 0, .1 + i * .2), pop(), .5)
    poe(S(23, 0, .35), gaveta(.7), .6)
    poe(S(24), rasgo(.2), .3); poe(S(24, 0, .42), boom(.5), .5); poe(S(24, 0, .76), boom(.8), .75)
    poe(S(25, 0, .1), pop(), .6); poe(S(25, 0, .4), boom(.6), .6)
    for n in range(int(dur(27) * 3.4 + .5)):
        q = S(27) + (n + .55) / 3.4
        if q < S(27, 0, 1): poe(q, sino(2400, .25), .4); poe(q, toc(), .7)
    for i in range(10): poe(S(28) + rng.random() * dur(28), sino(rng.uniform(3000, 5200), .3), .08)
    for i in range(6): poe(S(29, 0, i / 7), rasgo(.18), .6)
    for q in np.arange(S(30), S(30, 0, 1), .22): poe(q, tique(), .7)
    # domingo
    for q in np.arange(S(33), S(34), .45): poe(q, tique(), .6)
    poe(S(33, 0, .2), coracao(), .8)
    for i, g in enumerate((.8, .65, .5)): poe(S(35, 0, .2 + i * .3), coracao(), g)
    poe(S(38, 0, .1), sino(196, 3), .5)
    # primeira virada
    for q in np.arange(S(39), S(39, 0, 1), .21): poe(q, toc(), .55)
    for i in range(3): poe(S(40, 1, .2 + i * .3), sino(1700, .18), .2)
    poe(S(41, 0, .15), boom(1.0), .85)
    poe(S(44, 0, .3), toc(.25), .8)
    poe(S(45, 1), estala(.25), .9); poe(S(45, 1), boom(.9), .7); poe(S(45, 2, .75), toc(), .6)
    for i in range(2): poe(S(46, 0, .2 + i * .4), coracao(), .8)
    poe(S(47, 0, .35), boom(.6), .7)
    poe(S(49, 0, .5), sino(330, 2), .3)
    # segunda virada
    poe(S(54, 0, .1), gaveta(.8), .55)
    for i, f in enumerate((1047, 1319, 1568, 2093)): poe(S(54, 1, i * .1), sino(f), .2)
    poe(S(56, 0, .08), sino(523, 2.5), .35)
    poe(S(58, 1, .45), toc(.25), .7)
    for q in np.arange(S(58, 0), S(58, 0, 1), .22): poe(q, toc(), .3)
    for i, f in enumerate((784, 988, 1175, 1568)): poe(S(61, 0, .15 + i * .12), sino(f, 2), .16)
    # final
    for q in np.arange(S(62, 0, .05), S(62, 0, .8), .55): poe(q, toc(), .2)
    for q in np.arange(S(66), S(66, 0, 1), .62): poe(q, toc(.2), .25)
    poe(S(68, 0, .02), gaveta(.5), .4); poe(S(68, 0, .24), pop(), .6); poe(S(68, 0, .24), sino(1047, 2.5), .35)

    # ambiente
    x = np.arange(N) / SR
    def faixa(lista):
        m = np.zeros(N)
        for a, b in lista:
            m[int(tempos[a]["ini"] * SR):int(tempos[b + 1]["ini"] * SR)] = 1
        return suave(m, 4001)
    grilo = np.sin(2 * np.pi * 4300 * x) * (np.sin(2 * np.pi * 26 * x) > .2) * (np.sin(2 * np.pi * 1.6 * x) > .35)
    fx += grilo * faixa(NOITE) * .016
    dia = faixa(DIA)
    for q in np.arange(.5, total - 1, .9):
        if dia[int(q * SR)] > .5 and rng.random() > .45:
            for j in range(rng.integers(1, 4)): poe(q + j * .19, passaro(), .035)
    del grilo

    # trilha: um clima por ato
    def ate(f): return tempos[f]["ini"] - .1
    def arpejo(a, b, notas, passo, g, som=piano):
        for k, q in enumerate(np.arange(a, b - .3, passo)):
            poe(q, som(notas[k % len(notas)]), g, mus)
    def acordes(a, b, seq, cada, g):
        for k, q in enumerate(np.arange(a, b - .5, cada)):
            poe(q, pad(seq[k % len(seq)], min(cada + .8, b - q + .4)), g, mus)
    arpejo(.3, ate(7), [440, 523.3, 659.3, 523.3, 415.3, 523.3, 659.3, 830.6], .46, .11, sino)
    acordes(.1, ate(7), [(110, 164.8), (103.8, 164.8)], 3.7, .10)
    arpejo(ate(7), ate(13), [523.3, 659.3, 784, 659.3, 587.3, 698.5, 880, 698.5], .42, .13)
    acordes(ate(7), ate(13), [(130.8, 196), (146.8, 220), (174.6, 261.6), (130.8, 196)], 3.3, .08)
    acordes(ate(13), ate(32), [(73.4, 110, 146.8), (69.3, 103.8, 138.6), (65.4, 98, 130.8), (69.3, 110, 138.6)], 4.2, .17)
    arpejo(ate(19), ate(32), [293.7, 349.2, 293.7, 277.2], .36, .07)
    arpejo(ate(32), ate(36), [659.3, 784, 880, 784, 659.3, 587.3], .75, .12, sino)
    acordes(ate(39), ate(51), [(110, 130.8, 164.8), (87.3, 130.8, 174.6), (98, 146.8, 196)], 3.6, .13)
    arpejo(ate(39), ate(43), [220, 261.6, 329.6, 261.6], .18, .09)
    for a, b, g in ((ate(51), ate(62), .15), (ate(62), total, .16)):
        seq = [(174.6, 220, 261.6), (130.8, 196, 261.6), (146.8, 220, 293.7), (164.8, 196, 246.9)]
        acordes(a, b, seq, 3.4, g * .6)
        arpejo(a, b, [523.3, 698.5, 880, 783.99, 659.3, 783.99, 523.3, 659.3], .68 if a < ate(62) else .55, g)

    env = np.convolve(np.abs(narr), np.ones(int(.18 * SR)) / int(.18 * SR), "same")
    voz_on = np.clip(env / .05, 0, 1)
    fx = np.clip(fx * .62, -.98, .98) * (1 - .62 * voz_on)
    mus = mus * (1 - .45 * voz_on)
    mix = np.tanh((narr * 1.08 + fx * .75 + mus * .55) * 1.02)
    mix[-int(.6 * SR):] *= np.linspace(1, 0, int(.6 * SR))
    sf.write(os.path.join(SAIDA, "som.wav"), mix, SR)
    print("duração", round(total, 2), "planos", len(PL))

# ---------------------------------------------------------------- vídeo
JPG = "(t) => { window.quadro(t); return document.getElementById('tela').toDataURL('image/jpeg', .9).split(',')[1]; }"

async def abrir(p, porta):
    nav = await p.chromium.launch()
    pg = await nav.new_page(viewport={"width": 1080, "height": 1920})
    erros = []; pg.on("pageerror", lambda e: erros.append(str(e)))
    await pg.goto(f"http://127.0.0.1:{porta}/compositor/relogio.html")
    try:
        await pg.wait_for_function("window.PRONTO===true", timeout=60000)
    except Exception:
        raise SystemExit(f"página não carregou: {erros}")
    return nav, pg

async def folha(p, porta, de, ate):
    from PIL import Image, ImageDraw
    nav, pg = await abrir(p, porta)
    n = await pg.evaluate("INI.length")
    de, ate = max(0, de), min(n, ate)
    ts = await pg.evaluate(f"INI.slice({de},{ate}).flatMap((a, j) => {{ const b = INI[{de}+j+1] ?? TOTAL; return [a + (b-a)*.45, a + (b-a)*.88]; }})")
    F = Image.new("RGB", (8 * 270, ((len(ts) + 7) // 8) * 480)); D = ImageDraw.Draw(F)
    import time; t0 = time.time()
    for i, t in enumerate(ts):
        try:
            F.paste(Image.open(io.BytesIO(base64.b64decode(await pg.evaluate(JPG, t)))).resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
        except Exception as e:
            print("erro no plano", de + i // 2, str(e)[:300])
        D.rectangle([(i % 8) * 270, (i // 8) * 480, (i % 8) * 270 + 44, (i // 8) * 480 + 20], fill="black"); D.text(((i % 8) * 270 + 4, (i // 8) * 480 + 4), str(de + i // 2), fill="white")
    print("seg/quadro", round((time.time() - t0) / len(ts), 3))
    F.save(os.path.join(SAIDA, f"folha{de}.jpg"), quality=86); await nav.close()

async def parte(p, porta, i, n):
    total = json.load(open(os.path.join(SAIDA, "tempos.json")))["total"]
    q = int(total * FPS); a, b = q * i // n, q * (i + 1) // n
    nav, pg = await abrir(p, porta)
    arq = os.path.join(SAIDA, f"p{i:02d}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2600k", "-bufsize", "5200k", "-pix_fmt", "yuv420p", arq], stdin=subprocess.PIPE)
    for f in range(a, b):
        ff.stdin.write(base64.b64decode(await pg.evaluate(JPG, f / FPS)))
    falta = await pg.evaluate("Object.keys(window.FALTA || {})")
    ff.stdin.close(); ff.wait(); await nav.close(); print("parte", i, "ok", b - a, "quadros", "cabeças faltando:", falta)

def juntar(n):
    partes = [os.path.join(SAIDA, f"p{i:02d}.mp4") for i in range(n)]
    lista = os.path.join(SAIDA, "partes.txt"); open(lista, "w").write("".join(f"file '{x}'\n" for x in partes))
    mp4 = os.path.join(SAIDA, "ep03-o-relogio.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", os.path.join(SAIDA, "som.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-c:a", "aac", "-ar", "44100",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    print(mp4)

async def main(modo, args):
    from playwright.async_api import async_playwright
    srv = servidor()
    srv.RequestHandlerClass.func.log_message = lambda *a, **k: None
    async with async_playwright() as p:
        if modo == "folha":
            await folha(p, srv.server_address[1], *(args or [0, 999]))
        else:
            await parte(p, srv.server_address[1], *args)

if __name__ == "__main__":
    m, a = sys.argv[1], [int(v) for v in sys.argv[2:]]
    if m == "audio": audio()
    elif m == "juntar": juntar(*a)
    else: asyncio.run(main(m, a))
