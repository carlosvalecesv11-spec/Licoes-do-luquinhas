"""Imagem de fundo do perfil do TikTok (recurso novo atrás do nome/foto). Proporção 2:1 (1080×540), exportado em 2160×1080.
O app sobrepõe o nome (embaixo à esquerda), a foto (embaixo à direita) e botões nos cantos de cima,
e esmaece a parte de baixo — por isso o letreiro fica no alto e no centro."""
import importlib.util, subprocess, math, os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("b", os.path.join(AQUI, "banner_tiktok.py")); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
G, OL = B.G, B.OL
W, H = 2160, 1080

def fundo_perfil():
    cx, cy = 1080, 380
    raios = "".join(f'<path d="M{cx} {cy} L{cx+math.cos(a)*2600:.0f} {cy+math.sin(a)*2600:.0f} L{cx+math.cos(a+0.09)*2600:.0f} {cy+math.sin(a+0.09)*2600:.0f} Z" fill="#FFFFFF" opacity=".10"/>'
                    for a in [i * math.pi / 14 for i in range(28)])
    fundo = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F7FCB"/><stop offset="1" stop-color="#9ACBEE"/></linearGradient>'
             f'<radialGradient id="foco" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#2F5FA6" stop-opacity=".5"/><stop offset="1" stop-color="#2F5FA6" stop-opacity="0"/></radialGradient>'
             f'<filter id="blur" x="-2%" y="-2%" width="104%" height="104%"><feGaussianBlur stdDeviation="6"/></filter></defs>'
             f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{raios}<ellipse cx="{cx}" cy="{cy}" rx="620" ry="420" fill="url(#foco)"/>')
    nuvens = f'{G.nuvem(420, 230, 1.2)}{G.nuvem(1700, 200, 1.0)}{G.nuvem(1500, 520, 0.7)}{G.nuvem(620, 560, 0.8)}'
    casas, x = "", -40
    for i, (w, h, c) in enumerate([(380, 360, "#F2D27A"), (340, 420, "#A9C6E8"), (360, 340, "#F4B8A8"), (320, 400, "#D3C3F0"),
                                   (380, 360, "#B8E0C8"), (340, 420, "#F2D27A"), (380, 380, "#A9C6E8")]):
        casas += G.predio(x, 1080, w, h, c, telhado=(i % 3 != 2), andares=2, persiana=["#7CC48A", "#F29BB8", "#4FA7A8"][i % 3], porta=False)
        x += w + 10
    baloes = "".join(B.balao(x, y, c, 70, 88, fio_ate=(1850, 760)) for x, y, c in
                     [(1720, 360, "#F2907E"), (1880, 280, "#F7C948"), (2020, 400, "#8EE3C8"), (1800, 520, "#B49BE0")])
    # letreiro reaproveitado do banner, reduzido e centralizado no alto
    src = open(os.path.join(AQUI, "..", "assets", "banner-tiktok", "banner-completo.svg")).read()
    ini = src.index('<defs><filter id="sombra"')
    fim = src.index('do Lucas</text>') + len('do Lucas</text>')
    letreiro = src[ini:fim]
    letreiro = f'<g transform="translate({cx} 400) scale(0.62) translate(-1620 -990)">{letreiro}</g>'
    brilhos = "".join(f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -30 Q4 -4 30 0 Q4 4 0 30 Q-4 4 -30 0 Q-4 -4 0 -30 Z" fill="#FFF6D6"/></g>'
                      for x, y, s in [(700, 380, 1.1), (1460, 300, 1.0), (760, 700, 0.8), (1400, 700, 0.9)])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'{fundo}<g filter="url(#blur)">{nuvens}{casas}</g>{brilhos}{baloes}{letreiro}</svg>')

if __name__ == "__main__":
    d = os.path.join(AQUI, "..", "assets", "banner-tiktok"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "fundo-do-perfil.svg"); open(p, "w").write(fundo_perfil())
    subprocess.run(["rsvg-convert", "-w", str(W), p, "-o", p.replace(".svg", ".png")], check=True)
    print("ok")
