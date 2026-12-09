"""Tempo de cada fala de um episódio → episodios/<ep>/tempos.json  ({"f01": [início, fim], ..., "total": s})

Sem narração: estima pelo ritmo de leitura calma (letras ÷ 12,5 por segundo, + vírgulas) e a pausa de cada fala em falas.json.
Com narração (episodios/<ep>/narracao.mp3/.wav/.m4a): acha os trechos de voz com o silencedetect do ffmpeg e distribui as
falas por eles na ordem (programação dinâmica pela duração esperada de cada fala). Confira o resultado e, se alguma fala
cair errada, corrija o tempos.json na mão — planos.js e sons_<ep>.py só leem esse arquivo.

  python3 ferramentas/tempos_falas.py ep03-ninguem-olha-o-ceu            # usa a narração se existir
  python3 ferramentas/tempos_falas.py ep03-ninguem-olha-o-ceu --estimar  # ignora a narração
"""
import os, sys, json, re, subprocess, glob

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
INICIO = 0.35      # a voz começa logo (sem introdução)
FINAL = 0.9        # depois da última fala: o céu racha e corta seco

def esperado(txt):
    letras = len(re.sub(r"[^\wÀ-ú]", "", txt))
    return letras / 12.5 + 0.15 * txt.count(",") + 0.25

def estimar(falas):
    t, r = INICIO, {}
    for f in falas:
        d = esperado(f["texto"]); r[f["id"]] = [round(t, 2), round(t + d, 2)]; t += d + f["pausa"]
    r["total"] = round(t - falas[-1]["pausa"] + FINAL, 2)
    return r

def trechos_de_voz(arq):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                               capture_output=True, text=True).stdout.strip())
    log = subprocess.run(["ffmpeg", "-i", arq, "-af", "silencedetect=n=-35dB:d=0.22", "-f", "null", "-"], capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    voz, t = [], 0.0
    for a, b in zip(ini, fim + [dur]):
        if a - t > 0.08: voz.append([t, a])
        t = b
    if dur - t > 0.08: voz.append([t, dur])
    return voz, dur

def alinhar(falas, voz):
    m = len(falas)
    while len(voz) < m:   # menos trechos que falas: parte o trecho mais longo no meio
        i = max(range(len(voz)), key=lambda k: voz[k][1] - voz[k][0]); a, b = voz[i]
        voz[i:i + 1] = [[a, (a + b) / 2], [(a + b) / 2, b]]
    n = len(voz); exp = [esperado(f["texto"]) for f in falas]
    k = sum(b - a for a, b in voz) / sum(exp)
    INF = float("inf"); C = [[INF] * (n + 1) for _ in range(m + 1)]; V = [[0] * (n + 1) for _ in range(m + 1)]; C[0][0] = 0
    for j in range(1, m + 1):
        for i in range(j, n - (m - j) + 1):
            for s in range(j - 1, i):
                if C[j - 1][s] == INF: continue
                d = voz[i - 1][1] - voz[s][0]; c = C[j - 1][s] + (d - exp[j - 1] * k) ** 2 / exp[j - 1]
                if c < C[j][i]: C[j][i], V[j][i] = c, s
    r, i = {}, n
    for j in range(m, 0, -1):
        s = V[j][i]; r[falas[j - 1]["id"]] = [round(voz[s][0], 2), round(voz[i - 1][1], 2)]; i = s
    return r

def main():
    ep = sys.argv[1]; pasta = os.path.join(RAIZ, "episodios", ep)
    falas = json.load(open(os.path.join(pasta, "falas.json")))
    narr = [a for a in glob.glob(os.path.join(pasta, "narracao.*"))]
    if narr and "--estimar" not in sys.argv:
        voz, dur = trechos_de_voz(narr[0])
        r = alinhar(falas, voz); r["total"] = round(max(dur, r[falas[-1]["id"]][1] + 0.4) + FINAL - 0.4, 2)
        print(f"narração {os.path.basename(narr[0])}: {len(voz)} trechos de voz → {len(falas)} falas")
    else:
        r = estimar(falas); print("tempos estimados (sem narração)")
    json.dump(r, open(os.path.join(pasta, "tempos.json"), "w"), indent=1)
    print(f"total {r['total']:.1f} s → {os.path.join('episodios', ep, 'tempos.json')}")

if __name__ == "__main__":
    main()
