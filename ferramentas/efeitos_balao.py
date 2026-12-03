"""Efeitos do EP02 (O balão no pulso): balões presos no pulso em 5 tamanhos e 6 cores,
bolsa da Dona Cida e balão de pensamento. Também gera compositor/ancoras.js com a posição
das mãos de cada personagem (pra prender o fio do balão no pulso certo).
Rode: python3 ferramentas/efeitos_balao.py"""
import os, math, json, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, "..", "assets")
OL = "#2C2F45"

CORES = {  # cor, brilho, sombra
    "coral":   ("#F2907E", "#F8B9AC", "#D9705F"),
    "amarelo": ("#F7C948", "#FBE08C", "#DDAA2A"),
    "menta":   ("#8EE3C8", "#BDF0DF", "#62C4A6"),
    "lilas":   ("#B49BE0", "#D3C3F0", "#937AC6"),
    "azul":    ("#8DB6EC", "#BCD5F5", "#6A97D6"),
    "rosa":    ("#F29BB8", "#F8C3D5", "#D97898"),
}
# raio do balão e altura do centro acima da mão (em unidades do sprite: personagem = 1100 de altura)
TAMANHOS = {"murcho": (42, 150), "pequeno": (70, 560), "medio": (110, 640), "grande": (160, 720), "gigante": (215, 800)}
VW, VH = 520, 1100   # o fio termina em (260, 1100) = ponto que vai no pulso

def balao(cor, tam):
    c, cl, cs = CORES[cor]
    r, alt = TAMANHOS[tam]
    cx, cy = 260, VH - alt
    if tam == "murcho":
        # bexiga murcha, enrugada, caída pro lado, fio frouxo
        corpo = (f'<path d="M{cx-34} {cy-20} Q{cx-50} {cy-70} {cx-10} {cy-64} Q{cx+30} {cy-80} {cx+40} {cy-36} Q{cx+56} {cy+6} {cx+20} {cy+30} '
                 f'Q{cx-8} {cy+48} {cx-26} {cy+24} Q{cx-48} {cy+8} {cx-34} {cy-20} Z" fill="{c}" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
                 f'<path d="M{cx-18} {cy-30} q14 10 6 26 M{cx+14} {cy-44} q-6 18 8 30" fill="none" stroke="{cs}" stroke-width="5" stroke-linecap="round"/>'
                 f'<path d="M{cx+6} {cy+36} L{cx+20} {cy+56} L{cx-6} {cy+52} Z" fill="{c}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>')
        fio = f'<path d="M{cx+8} {cy+56} C{cx+70} {cy+140} {cx-70} {cy+200} {cx} {VH}" fill="none" stroke="#FFFFFF" stroke-width="5"/>'
        fio = f'<path d="M{cx+8} {cy+56} C{cx+70} {cy+140} {cx-70} {cy+200} {cx} {VH}" fill="none" stroke="{OL}" stroke-width="9" opacity=".25"/>' + fio
        return svg(fio + corpo)
    ry = r * 1.18
    corpo = (f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{ry:.0f}" fill="{c}" stroke="{OL}" stroke-width="6"/>'
             f'<path d="M{cx+r*0.5:.0f} {cy-ry*0.6:.0f} Q{cx+r*0.95:.0f} {cy:.0f} {cx+r*0.55:.0f} {cy+ry*0.7:.0f}" fill="none" stroke="{cs}" stroke-width="{max(8, r*0.18):.0f}" stroke-linecap="round" opacity=".6"/>'
             f'<ellipse cx="{cx-r*0.38:.0f}" cy="{cy-ry*0.42:.0f}" rx="{r*0.17:.0f}" ry="{ry*0.26:.0f}" fill="#FFFFFF" opacity=".6" transform="rotate(-22 {cx-r*0.38:.0f} {cy-ry*0.42:.0f})"/>'
             f'<path d="M{cx-12} {cy+ry-3:.0f} L{cx+12} {cy+ry-3:.0f} L{cx} {cy+ry+18:.0f} Z" fill="{c}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>')
    y0 = cy + ry + 18
    fio = (f'<path d="M{cx} {y0:.0f} C{cx+26} {y0+(VH-y0)*0.33:.0f} {cx-26} {y0+(VH-y0)*0.66:.0f} {cx} {VH}" fill="none" stroke="{OL}" stroke-width="9" opacity=".25"/>'
           f'<path d="M{cx} {y0:.0f} C{cx+26} {y0+(VH-y0)*0.33:.0f} {cx-26} {y0+(VH-y0)*0.66:.0f} {cx} {VH}" fill="none" stroke="#FFFFFF" stroke-width="5"/>')
    return svg(fio + corpo)

def svg(body, w=VW, h=VH):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'

def bolsa():
    return svg(f'''<path d="M150 160 Q260 20 370 160" fill="none" stroke="{OL}" stroke-width="22" stroke-linecap="round"/>
<path d="M150 160 Q260 20 370 160" fill="none" stroke="#9A6B4F" stroke-width="12" stroke-linecap="round"/>
<path d="M110 170 L410 170 L440 400 Q440 430 410 430 L110 430 Q80 430 80 400 Z" fill="#B07C5C" stroke="{OL}" stroke-width="8" stroke-linejoin="round"/>
<path d="M110 170 L410 170 L420 250 Q260 290 100 250 Z" fill="#9A6B4F" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>
<circle cx="260" cy="262" r="16" fill="#F7C948" stroke="{OL}" stroke-width="5"/>
<path d="M120 300 Q130 380 130 410" stroke="#C9977A" stroke-width="12" stroke-linecap="round" fill="none"/>
<path d="M300 175 C320 120 290 80 300 40" fill="none" stroke="#FFFFFF" stroke-width="5"/>''', 520, 460)

def bolha():
    circs = [(260, 230, 200), (110, 260, 120), (410, 260, 120), (190, 110, 120), (340, 110, 120), (260, 360, 130)]
    corpo = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" stroke="{OL}" stroke-width="8"/>' for x, y, r in circs)
    corpo += "".join(f'<circle cx="{x}" cy="{y}" r="{r-4}" fill="#FFFFFF"/>' for x, y, r in circs)
    corpo += f'<circle cx="120" cy="520" r="40" fill="#FFFFFF" stroke="{OL}" stroke-width="7"/><circle cx="60" cy="600" r="22" fill="#FFFFFF" stroke="{OL}" stroke-width="6"/>'
    return svg(corpo, 520, 640)

# ---------- âncoras: onde fica cada mão em cada sprite (coordenadas do sprite 600×1100) ----------
def maos_boneco(pose):
    """personagens do gerar_assets (Dona Cida, figurantes)"""
    spec = importlib.util.spec_from_file_location("ga", os.path.join(AQUI, "gerar_assets.py")); G = importlib.util.module_from_spec(spec); spec.loader.exec_module(G)
    (bE, bD, _, _) = G.POSES[pose]
    cx, pe = 300, 1050
    top = pe - 225 - 230; w = 175; oy = top + 40
    def mao(ox, a1g, a2g):
        a1, a2 = math.radians(a1g), math.radians(a1g + a2g)
        ex, ey = ox + math.sin(a1) * 120, oy + math.cos(a1) * 120
        return [round(ex + math.sin(a2) * 115, 1), round(ey + math.cos(a2) * 115, 1)]
    return {"e": mao(cx - w / 2 + 12, -bE[0], -bE[1]), "d": mao(cx + w / 2 - 12, bD[0], bD[1])}

def maos_lucas(pose):
    spec = importlib.util.spec_from_file_location("lu", os.path.join(AQUI, "lucas.py")); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
    bE, bD, _, _ = L.POSES[pose]
    def mao(lado, a1, a2):
        ox, oy = L.CX + lado * 112, 516
        r1, r2 = math.radians(a1 * lado), math.radians((a1 + a2) * lado)
        ex, ey = ox + math.sin(r1) * 118, oy + math.cos(r1) * 118
        hx, hy = ex + math.sin(r2) * 100, ey + math.cos(r2) * 100
        k = L.CORPO_K
        return [round(L.CX + (hx - L.CX) * k, 1), round(1060 - (1060 - hy) * k, 1)]
    return {"e": mao(-1, *bE), "d": mao(1, *bD) if bD else None}

if __name__ == "__main__":
    d = os.path.join(ASSETS, "efeitos", "balao"); os.makedirs(d, exist_ok=True)
    for cor in CORES:
        for tam in TAMANHOS:
            open(os.path.join(d, f"balao-{cor}-{tam}.svg"), "w").write(balao(cor, tam))
    open(os.path.join(ASSETS, "props", "bolsa.svg"), "w").write(bolsa())
    open(os.path.join(ASSETS, "props", "bolha-pensamento.svg"), "w").write(bolha())
    anc = {}
    for f in os.listdir(os.path.join(ASSETS, "personagens", "lucas")):
        pose = f.replace("lucas-", "").rsplit("-", 1)[0]
        if pose in ("parado", "acenando", "apontando", "comemorando", "triste"):
            anc["lucas/" + f] = maos_lucas(pose)
    for f in os.listdir(os.path.join(ASSETS, "personagens", "dona-cida")):
        anc["dona-cida/" + f] = maos_boneco(f.replace("dona-cida-", "").rsplit("-", 1)[0])
    poses_fig = ["parado", "acenando", "parado", "parado", "triste", "parado", "comemorando", "parado"]
    for i, p in enumerate(poses_fig):
        anc[f"figurantes/figurante-{i+1:02d}.svg"] = maos_boneco(p)
    open(os.path.join(AQUI, "..", "compositor", "ancoras.js"), "w").write("// gerado por ferramentas/efeitos_balao.py\nconst ANCORAS = " + json.dumps(anc, indent=1) + ";\n")
    print("ok", len(anc), "sprites com âncoras")
