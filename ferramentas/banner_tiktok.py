"""Banner do TikTok em 3 capas (os 3 vídeos fixados formam uma imagem só).
Cada capa é 1080×1920; a grade do perfil mostra o miolo 3:4 (y 240–1680), então o conteúdo fica ali."""
import importlib.util, subprocess, math, os
AQUI = os.path.dirname(os.path.abspath(__file__))
def mod(nome, arq):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, arq)); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
G = mod("ga", "gerar_assets.py"); P = mod("perfil", "perfil.py")
OL = "#2C2F45"
W, H = 3240, 1920

def texto(x, y, s, txt, fill, rot=0):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="{s}" fill="{fill}" '
            f'stroke="{OL}" stroke-width="{s*0.13:.0f}" paint-order="stroke" stroke-linejoin="round" transform="rotate({rot} {x} {y})">{txt}</text>')

def estrela(x, y, r, rot=12):
    pts = " ".join(f"{x+math.cos(math.pi*(i/5)-math.pi/2)*(r if i%2==0 else r*0.45):.1f},{y+math.sin(math.pi*(i/5)-math.pi/2)*(r if i%2==0 else r*0.45):.1f}" for i in range(10))
    return f'<polygon points="{pts}" fill="#F7C948" stroke="{OL}" stroke-width="7" stroke-linejoin="round" transform="rotate({rot} {x} {y})"/>'

def balao(x, y, cor, rx=95, ry=120, fio_ate=(0, 0)):
    fx, fy = fio_ate
    return (f'<path d="M{x} {y+ry} Q{(x+fx)/2+30:.0f} {(y+ry+fy)/2:.0f} {fx} {fy}" fill="none" stroke="#FFFFFF" stroke-width="5" opacity=".9"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{cor}" stroke="{OL}" stroke-width="7"/>'
            f'<path d="M{x-14} {y+ry-2} L{x+14} {y+ry-2} L{x} {y+ry+20} Z" fill="{cor}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
            f'<ellipse cx="{x-rx*0.38:.0f}" cy="{y-ry*0.42:.0f}" rx="{rx*0.18:.0f}" ry="{ry*0.26:.0f}" fill="#FFFFFF" opacity=".55" transform="rotate(-20 {x-rx*0.38:.0f} {y-ry*0.42:.0f})"/>')

def banner():
    cx, cy = 1620, 960
    raios = "".join(f'<path d="M{cx} {cy} L{cx+math.cos(a)*3000:.0f} {cy+math.sin(a)*3000:.0f} L{cx+math.cos(a+0.09)*3000:.0f} {cy+math.sin(a+0.09)*3000:.0f} Z" fill="#FFFFFF" opacity=".10"/>'
                    for a in [i * math.pi / 14 for i in range(28)])
    fundo = (f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3F7FCB"/><stop offset="1" stop-color="#8CC2EA"/></linearGradient>'
             f'<radialGradient id="foco" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#2F5FA6" stop-opacity=".55"/><stop offset="1" stop-color="#2F5FA6" stop-opacity="0"/></radialGradient></defs>'
             f'<rect width="{W}" height="{H}" fill="url(#bg)"/>{raios}'
             f'<ellipse cx="{cx}" cy="{cy}" rx="620" ry="560" fill="url(#foco)"/>')
    nuvens = f'{G.nuvem(330, 330, 1.4)}{G.nuvem(1300, 300, 0.9)}{G.nuvem(1980, 380, 1.0)}{G.nuvem(2950, 300, 1.2)}'
    casas, x = "", -60
    for i, (w, h, c) in enumerate([(420, 420, "#F2D27A"), (380, 500, "#A9C6E8"), (400, 400, "#F4B8A8"), (360, 460, "#D3C3F0"),
                                   (420, 420, "#B8E0C8"), (380, 500, "#F2D27A"), (400, 420, "#A9C6E8"), (440, 460, "#F4B8A8"), (400, 440, "#D3C3F0")]):
        casas += G.predio(x, 1760, w, h, c, telhado=(i % 3 != 2), andares=2, persiana=["#7CC48A", "#F29BB8", "#4FA7A8"][i % 3], porta=(i % 2 == 0))
        x += w + 10
    chao = f'<rect x="0" y="1760" width="{W}" height="160" fill="#D9D2C6"/>'
    desfoque = f'<defs><filter id="blur" x="-2%" y="-2%" width="104%" height="104%"><feGaussianBlur stdDeviation="7"/></filter></defs>'
    sombra = ('<defs><filter id="sombra" x="-20%" y="-20%" width="140%" height="140%">'
              '<feGaussianBlur in="SourceAlpha" stdDeviation="16"/><feOffset dy="12" result="b"/>'
              '<feFlood flood-color="#14284D" flood-opacity=".55"/><feComposite in2="b" operator="in"/>'
              '<feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    nome = lambda y, sz, txt, cor: (f'<text x="1620" y="{y}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" '
                                    f'font-size="{sz}" fill="{cor}" letter-spacing="4">{txt}</text>')
    # letreiro: placa roxa pendurada, com moldura e lampadinhas, letras amarelas (estilo placa de loja dos vídeos)
    px, py, pw, ph = 1620, 990, 900, 760
    lamp = ""
    n_h, n_v = 9, 7
    for i in range(n_h):
        for yy in (py - ph/2 + 34, py + ph/2 - 34):
            lamp += f'<circle cx="{px - pw/2 + 60 + i*(pw-120)/(n_h-1):.0f}" cy="{yy:.0f}" r="15" fill="#FFF1B8" stroke="{OL}" stroke-width="4"/>'
    for j in range(1, n_v - 1):
        for xx in (px - pw/2 + 34, px + pw/2 - 34):
            lamp += f'<circle cx="{xx:.0f}" cy="{py - ph/2 + 34 + j*(ph-68)/(n_v-1):.0f}" r="15" fill="#FFF1B8" stroke="{OL}" stroke-width="4"/>'
    letreiro = (sombra +
        f'<g filter="url(#sombra)">'
        f'<path d="M{px-300} 300 L{px-260} {py-ph/2} M{px+300} 300 L{px+260} {py-ph/2}" stroke="{OL}" stroke-width="10" stroke-linecap="round"/>'
        f'<circle cx="{px-300}" cy="300" r="14" fill="#8E95A6" stroke="{OL}" stroke-width="5"/><circle cx="{px+300}" cy="300" r="14" fill="#8E95A6" stroke="{OL}" stroke-width="5"/>'
        f'<rect x="{px-pw/2}" y="{py-ph/2}" width="{pw}" height="{ph}" rx="60" fill="#F7C948" stroke="{OL}" stroke-width="10"/>'
        f'<rect x="{px-pw/2+66}" y="{py-ph/2+66}" width="{pw-132}" height="{ph-132}" rx="34" fill="#7B5BC4" stroke="{OL}" stroke-width="8"/>'
        f'<rect x="{px-pw/2+66}" y="{py-ph/2+66}" width="{pw-132}" height="{(ph-132)/2}" rx="34" fill="#8C6DD3" opacity=".7"/>'
        f'{lamp}</g>'
        f'<text x="{px}" y="{py-60}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="210" fill="#FFFFFF" letter-spacing="3">Lições</text>'
        f'<text x="{px}" y="{py+190}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="165" fill="#F7C948" letter-spacing="2">do Lucas</text>')
    meio = letreiro
    # capa da esquerda: Lucas grandão fazendo ✌️ (mão virada pro nome)
    lucas = f'<g transform="translate(470 1470) scale(2.0) translate(-300 -720)">{P.t.lucas("paz", "alegre") + P.mao_paz()}</g>'
    # capa da direita: cacho de balões pastel
    nx, ny = 2700, 1560
    baloes = "".join(balao(x, y, c, fio_ate=(nx, ny)) for x, y, c in
                     [(2520, 760, "#F2907E"), (2740, 640, "#F7C948"), (2930, 800, "#8EE3C8"), (2620, 980, "#B49BE0"), (2860, 1020, "#8DB6EC")])
    brilhos = "".join(f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -30 Q4 -4 30 0 Q4 4 0 30 Q-4 4 -30 0 Q-4 -4 0 -30 Z" fill="#FFF6D6"/></g>'
                      for x, y, s in [(1200, 600, 1.4), (2060, 620, 1.2), (1230, 1420, 1.0), (2040, 1400, 1.3), (2380, 1300, 0.9), (3100, 1180, 1.0)])
    vinheta = ('<defs><radialGradient id="vg" cx=".5" cy=".5" r=".8"><stop offset=".6" stop-color="#1A1530" stop-opacity="0"/>'
               '<stop offset="1" stop-color="#1A1530" stop-opacity=".22"/></radialGradient></defs>'
               f'<rect width="{W}" height="{H}" fill="url(#vg)"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'{desfoque}{fundo}<g filter="url(#blur)">{nuvens}{casas}{chao}</g>{brilhos}{baloes}{meio}{lucas}{vinheta}</svg>')

if __name__ == "__main__":
    d = os.path.join(AQUI, "..", "assets", "banner-tiktok"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "banner-completo.svg"); open(p, "w").write(banner())
    png = p.replace(".svg", ".png")
    subprocess.run(["rsvg-convert", "-w", str(W), p, "-o", png], check=True)
    for i, nome in enumerate(["1-esquerda", "2-meio", "3-direita"]):
        capa = os.path.join(d, f"capa-{nome}.png")
        subprocess.run(["convert", png, "-crop", f"1080x1920+{i*1080}+0", "+repage", capa], check=True)
        # vídeo de 3 s com a capa parada (pra postar e a capa ficar exatamente essa imagem)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", capa, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                        "-t", "3", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-shortest",
                        capa.replace(".png", ".mp4")], check=True)
    print("ok")
