"""Exporta só as cabeças (do mesmo gerador do elenco) pro boneco articulado: assets/rig/<quem>-<expr>.svg"""
import os, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__))
def mod(n):
    s = importlib.util.spec_from_file_location(n, os.path.join(AQUI, n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
E = mod("elenco"); L = E.L
SAIDA = os.path.join(AQUI, "..", "assets", "rig")
L.OW = E.OW = 8                      # contorno mais grosso, como na referência
LUCAS = dict(L.C)
OL = L.OL; x, y = L.HX, L.HY

def suaviza(svg):
    """olho mais macio e sobrancelha mais marcada"""
    for cor in ("#5A3B2A", "#4A3A2A", "#3A2416", "#4A2E1C", "#6A8FC8"):
        svg = svg.replace(f'fill="{cor}" stroke=', f'fill="{E.clara(cor, .28)}" stroke=')
    return svg.replace('fill="#fff" stroke', 'fill="#F6F1EA" stroke').replace('stroke-width="8" stroke-linecap="round"/></g>', 'stroke-width="15" stroke-linecap="round"/></g>')

def grava(nome, corpo):
    corpo = suaviza(corpo)
    open(os.path.join(SAIDA, nome + ".svg"), "w").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="60 70 480 460" width="960" height="920">{corpo}</svg>')

def costas(pele, cabelo, careca=False, topete=True):
    s = "".join(f'<ellipse cx="{x+l*130}" cy="{y+16}" rx="30" ry="38" fill="{pele}" stroke="{OL}" stroke-width="8"/>' for l in (-1, 1))
    s += (f'<path d="M{x-132} {y-10} Q{x-134} {y-128} {x} {y-130} Q{x+134} {y-128} {x+132} {y-10} Q{x+128} {y+96} {x+56} {y+126} '
          f'Q{x} {y+142} {x-56} {y+126} Q{x-128} {y+96} {x-132} {y-10} Z" fill="{pele if careca else cabelo}" stroke="{OL}" stroke-width="8"/>')
    if careca:
        s += f'<path d="M{x-130} {y+4} Q{x-120} {y+112} {x} {y+120} Q{x+120} {y+112} {x+130} {y+4} Q{x+60} {y+60} {x} {y+56} Q{x-60} {y+60} {x-130} {y+4} Z" fill="{cabelo}" stroke="{OL}" stroke-width="7"/>'
    else:
        tufo = (f'<path d="M{x-6} {y-158} Q{x-16} {y-206} {x+26} {y-214} Q{x+12} {y-188} {x+30} {y-160}" fill="{cabelo}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>') if topete else ""
        s += (f'<path d="M{x-134} {y+10} Q{x-150} {y-96} {x-96} {y-136} Q{x-30} {y-170} {x+50} {y-158} Q{x+132} {y-142} {x+138} {y-30} '
              f'Q{x+120} {y+70} {x+46} {y+92} Q{x} {y+104} {x-46} {y+92} Q{x-122} {y+72} {x-134} {y+10} Z" fill="{cabelo}" stroke="{OL}" stroke-width="8"/>'
              + tufo +
              f'<path d="M{x-80} {y-112} Q{x-20} {y-142} {x+52} {y-130}" fill="none" stroke="{E.clara(cabelo,.2)}" stroke-width="11" stroke-linecap="round"/>')
    return s

for e in ("neutro", "surpreso", "preocupado", "feliz", "sonhando", "triste"):
    L.C = dict(LUCAS)
    # topete: o tufo que faz o Lucas ser reconhecido de longe
    tufo = f'<path d="M{x-14} {y-150} Q{x-30} {y-212} {x+22} {y-222} Q{x+6} {y-192} {x+40} {y-152}" fill="{LUCAS["cabelo"]}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
    grava("lucas-" + e, tufo + L.cabeca(e))
grava("lucas-costas", costas(LUCAS["pele"], LUCAS["cabelo"]))

ze = E.ELENCO["figurante-05"]
jovem = dict(ze, estilo="curto", cabelo="#3A2A22", rugas=False)
irma = dict(E.ELENCO["dona-cida"], cabelo="#4A332A", rugas=False, oculos=False)
for nome, p in (("ze", ze), ("zejovem", jovem), ("irma", irma), ("homem", E.ELENCO["figurante-08"]), ("mulher", E.ELENCO["figurante-02"])):
    for e in ("neutro", "surpreso", "preocupado", "fechado", "emocionado", "bravo"):
        L.C = dict(LUCAS)
        grava(f"{nome}-{e}", E.cabeca(p, e) if p.get("estilo") != "coque" else E.cabelo(p, "tras") + E.cabeca(p, e))
# ---------------- EP03 — o relógio
def lagrimas(x0=52):
    return "".join(f'<path d="M{x+l*x0} {y+52} q-15 32 0 44 q15 -12 0 -44 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="4"/>'
                   f'<path d="M{x+l*(x0+4)} {y+102} q-9 20 0 28 q9 -8 0 -28 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="3"/>' for l in (-1, 1))

L.C = dict(LUCAS)
tufo = f'<path d="M{x-14} {y-150} Q{x-30} {y-212} {x+22} {y-222} Q{x+6} {y-192} {x+40} {y-152}" fill="{LUCAS["cabelo"]}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
grava("lucas-chorando", tufo + L.cabeca("triste") + lagrimas())
grava("lucas-bravo", tufo + L.cabeca("bravo"))
# um olho aberto: metade de uma expressão, metade da outra
fechado, aberto = L.cabeca("sonhando"), L.cabeca("neutro")
grava("lucas-umolho", tufo + fechado + f'<defs><clipPath id="d"><rect x="{x+6}" y="{y-80}" width="108" height="145"/></clipPath></defs><g clip-path="url(#d)">{aberto}</g>')

for nome in ("pai", "pai-crianca", "mae", "avo", "avo-jovem", "bia"):
    p = E.ELENCO[nome]
    for e in ("neutro", "feliz", "surpreso", "preocupado", "fechado", "emocionado", "triste"):
        L.C = dict(LUCAS)
        grava(f"{nome}-{e}", E.cabeca(p, e))
    L.C = dict(LUCAS)
    grava(f"{nome}-chorando", E.cabeca(p, "triste") + lagrimas())
    grava(f"{nome}-costas", E.cabelo(p, "tras") + costas(p["pele"], p["cabelo"], topete=False))

grava("ze-costas", costas(ze["pele"], ze["cabelo"], True))
print(len(os.listdir(SAIDA)), "cabeças")
