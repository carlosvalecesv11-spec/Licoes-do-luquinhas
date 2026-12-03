"""Assets do Canal 1 — estilo 2D "boneco de papel": cabeça grande, olhos enormes com íris azul,
braços em gomos (tubos com articulação), contorno escuro, cores pastel quentes e cenários chapados.
Rode: python3 ferramentas/gerar_assets.py   → gera tudo em assets/"""
import os, math, random

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
OL = "#2E2A36"   # contorno
OW = 7           # espessura do contorno

P = dict(
    pele1="#F6D2B5", pele2="#E8AE84", pele3="#C7845A", pele4="#8E5A3B",
    azul="#5B8FD9", azulc="#8DB6EC", rosa="#F29BB8", rosac="#F7C1D3", amarelo="#F5C443", amareloc="#F9DB86",
    verde="#7CC48A", verdec="#A9DDB2", laranja="#F39A4A", lilas="#B49BE0", lilasc="#D3C3F0",
    teal="#4FA7A8", vermelho="#E0614E", jeans="#4E6FA8", marromc="#A97A55", cinza="#8F95A3",
    ceu="#BFDCEB", ceu2="#E3F0F4", creme="#F7EEDD", pedra="#D8CFC0", pedra2="#C7BCAA",
    rua="#9AA0B4", calcada="#D9D2C6", telha="#D9573B", noite="#262B52",
)

def svg(body, w=600, h=1100, bg=None, defs=""):
    fundo = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{defs}</defs>{fundo}{body}</svg>\n')

def salvar(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(content)

def esc(cor, f=0.82):
    c = cor.lstrip("#"); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r*f), int(g*f), int(b*f))

def clara(cor, f=0.35):
    c = cor.lstrip("#"); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r+(255-r)*f), int(g+(255-g)*f), int(b+(255-b)*f))

# ---------------- peças do boneco ----------------
def tubo(x1, y1, x2, y2, r, cor, brilho=True):
    """gomo: tubo arredondado com contorno e um brilho fino"""
    s = (f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{OL}" stroke-width="{2*r+2*OW}" stroke-linecap="round"/>'
         f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="{cor}" stroke-width="{2*r}" stroke-linecap="round"/>')
    if brilho:
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
        o = r * 0.45
        s += (f'<line x1="{x1+nx*o+dx*0.12:.0f}" y1="{y1+ny*o+dy*0.12:.0f}" x2="{x2+nx*o-dx*0.12:.0f}" y2="{y2+ny*o-dy*0.12:.0f}" '
              f'stroke="{clara(cor, 0.45)}" stroke-width="{r*0.35:.0f}" stroke-linecap="round" opacity="0.8"/>')
    return s

def articulacao(x, y, r, cor):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{cor}" stroke="{OL}" stroke-width="{OW-2}"/>'

def mao(x, y, ang, pele, aberta=False):
    a = math.radians(ang)
    tx, ty = x + math.cos(a + 1.2) * 20, y + math.sin(a + 1.2) * 20
    dedos = ""
    if aberta:
        for k in (-0.5, -0.17, 0.17, 0.5):
            fx, fy = x + math.cos(a + k) * 34, y + math.sin(a + k) * 34
            dedos += tubo(x, y, fx, fy, 8, pele, False)
    return (dedos + f'<ellipse cx="{tx:.0f}" cy="{ty:.0f}" rx="11" ry="9" fill="{pele}" stroke="{OL}" stroke-width="{OW-2}"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="24" fill="{pele}" stroke="{OL}" stroke-width="{OW-1}"/>')

def braco(ox, oy, ang1, ang2, manga, pele, comp=(120, 115), aberta=False):
    """ang em graus a partir do 'pra baixo' (0) — positivo gira pra fora do corpo à direita"""
    a1, a2 = math.radians(ang1), math.radians(ang1 + ang2)
    ex, ey = ox + math.sin(a1) * comp[0], oy + math.cos(a1) * comp[0]
    hx, hy = ex + math.sin(a2) * comp[1], ey + math.cos(a2) * comp[1]
    dir_mao = math.degrees(math.atan2(hy - ey, hx - ex))
    return (tubo(ox, oy, ex, ey, 27, manga) + tubo(ex, ey, hx, hy, 23, manga if ang2 == 0 and False else pele if False else manga)
            + articulacao(ex, ey, 18, esc(manga, 0.9)) + mao(hx, hy, dir_mao, pele, aberta))

def perna(ox, oy, ang, calca, sapato, comp=210):
    a = math.radians(ang)
    fx, fy = ox + math.sin(a) * comp, oy + math.cos(a) * comp
    lado = 1 if ang >= 0 else -1
    return (tubo(ox, oy, fx, fy - 14, 28, calca)
            + f'<path d="M{fx-34*lado:.0f} {fy+14:.0f} Q{fx-38*lado:.0f} {fy-26:.0f} {fx:.0f} {fy-24:.0f} Q{fx+46*lado:.0f} {fy-20:.0f} {fx+52*lado:.0f} {fy+8:.0f} Q{fx+52*lado:.0f} {fy+22:.0f} {fx+34*lado:.0f} {fy+22:.0f} L{fx-26*lado:.0f} {fy+22:.0f} Q{fx-36*lado:.0f} {fy+22:.0f} {fx-34*lado:.0f} {fy+14:.0f} Z" '
               f'fill="{sapato}" stroke="{OL}" stroke-width="{OW-1}" stroke-linejoin="round"/>'
            + f'<rect x="{fx-30:.0f}" y="{fy+12:.0f}" width="62" height="10" rx="5" fill="#F4F1EA" opacity="0.9"/>')

def olhos(expr, cx=0, cy=0, iris="#3F6FC4"):
    out = []
    for lado in (-1, 1):
        x = cx + lado * 50
        ry = 44 if expr != "feliz" else 40
        if expr == "feliz":
            out.append(f'<path d="M{x-32} {cy+6} Q{x} {cy-30} {x+32} {cy+6}" fill="none" stroke="{OL}" stroke-width="{OW+2}" stroke-linecap="round"/>')
            continue
        if expr == "fechado":   # olhos fechados, calmo (pensando em alguém)
            out.append(f'<path d="M{x-32} {cy-2} Q{x} {cy+22} {x+32} {cy-2}" fill="none" stroke="{OL}" stroke-width="{OW+2}" stroke-linecap="round"/>'
                       f'<path d="M{x+lado*30} {cy+2} l{lado*9} 7" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>')
            continue
        out.append(f'<ellipse cx="{x}" cy="{cy}" rx="40" ry="{ry}" fill="#FFFFFF" stroke="{OL}" stroke-width="{OW}"/>')
        py = cy + (6 if expr in ("triste", "preocupado") else (-4 if expr == "emocionado" else 2))
        out.append(f'<circle cx="{x+lado*2}" cy="{py}" r="27" fill="{iris}" stroke="{esc(iris,0.6)}" stroke-width="4"/>')
        out.append(f'<circle cx="{x+lado*2}" cy="{py}" r="15" fill="{esc(iris,0.35)}"/>')
        out.append(f'<circle cx="{x+lado*2+9}" cy="{py-10}" r="8" fill="#FFFFFF"/>')
        out.append(f'<circle cx="{x+lado*2-8}" cy="{py+9}" r="3.5" fill="#FFFFFF" opacity="0.85"/>')
        # pálpebra superior
        if expr in ("triste", "preocupado", "neutro"):
            lid = {"neutro": 0, "triste": 14, "preocupado": 8}[expr]
            if lid:
                out.append(f'<path d="M{x-40} {cy-ry+lid+6} Q{x} {cy-ry-4} {x+40} {cy-ry+lid+6} L{x+40} {cy-ry-6} L{x-40} {cy-ry-6} Z" fill="{OL}" opacity="0.9"/>')
            out.append(f'<path d="M{x-38} {cy-ry+10} Q{x} {cy-ry-8} {x+38} {cy-ry+10}" fill="none" stroke="{OL}" stroke-width="{OW+2}" stroke-linecap="round"/>')
    # sobrancelhas
    sb = {"neutro": (0, 0), "feliz": (-8, 0), "fechado": (-4, 0), "emocionado": (2, 12), "triste": (6, 18), "surpreso": (-16, 0), "preocupado": (4, 14)}[expr]
    for lado in (-1, 1):
        x = cx + lado * 50
        out.append(f'<path d="M{x-24} {cy-66+sb[0]+(sb[1] if lado==1 else -sb[1])*0} Q{x} {cy-78+sb[0]} {x+24} {cy-66+sb[0]}" '
                   f'transform="rotate({lado*-sb[1]*0.8} {x} {cy-70})" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>')
    if expr == "emocionado":   # olhos marejados + lágrima brilhando
        for lado in (-1, 1):
            x = cx + lado * 50
            out.append(f'<path d="M{x-34} {cy+26} Q{x} {cy+38} {x+34} {cy+26}" fill="none" stroke="#BFE3FF" stroke-width="7" stroke-linecap="round" opacity=".9"/>')
        x = cx - 62
        out.append(f'<path d="M{x} {cy+40} q-14 30 0 40 q14 -10 0 -40 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
                   f'<circle cx="{x-3}" cy="{cy+66}" r="4" fill="#FFFFFF"/>'
                   f'<path d="M{x-24} {cy+56} l-12 -4 M{x-22} {cy+70} l-14 4 M{x+18} {cy+60} l12 -4" stroke="#FFE38A" stroke-width="4" stroke-linecap="round"/>')
    return "".join(out)

def boca(expr, cy=72):
    return {
        "neutro": f'<path d="M-16 {cy} Q0 {cy+8} 16 {cy}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>',
        "feliz": f'<path d="M-30 {cy-8} Q0 {cy+34} 30 {cy-8} Q0 {cy+2} -30 {cy-8} Z" fill="#B8434E" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
                 f'<path d="M-14 {cy+12} Q0 {cy+22} 14 {cy+12}" fill="none" stroke="#F08A9A" stroke-width="6" stroke-linecap="round"/>',
        "triste": f'<path d="M-18 {cy+8} Q0 {cy-6} 18 {cy+8}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>',
        "surpreso": f'<ellipse cx="0" cy="{cy+4}" rx="13" ry="17" fill="#B8434E" stroke="{OL}" stroke-width="6"/>',
        "fechado": f'<path d="M-18 {cy} Q0 {cy+14} 18 {cy}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>',
        "emocionado": f'<path d="M-26 {cy-6} Q0 {cy+26} 26 {cy-6} Q0 {cy+2} -26 {cy-6} Z" fill="#B8434E" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>',
        "preocupado": f'<path d="M-18 {cy+4} q9 -8 18 0 q9 8 18 0" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>',
    }[expr]

def cabeca(x, y, expr, pele, cabelo_tras="", cabelo_frente="", extra="", iris="#3F6FC4", oculos=False, rugas=False):
    R = 118
    orelhas = "".join(f'<ellipse cx="{l*R*0.98}" cy="18" rx="24" ry="30" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
                      f'<path d="M{l*R*0.98-l*6} 8 q{l*10} 10 0 22" fill="none" stroke="{esc(pele,0.8)}" stroke-width="5"/>' for l in (-1, 1))
    rosto = (f'<circle cx="0" cy="0" r="{R}" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
             f'<path d="M{-R*0.75} {R*0.35} Q0 {R*1.05} {R*0.75} {R*0.35} Q{R*0.9} {R*0.75} 0 {R*0.98} Q{-R*0.9} {R*0.75} {-R*0.75} {R*0.35} Z" fill="{esc(pele,0.93)}" opacity="0.6"/>')
    bochechas = "".join(f'<ellipse cx="{l*72}" cy="48" rx="22" ry="12" fill="#F08A8A" opacity="0.35"/>' for l in (-1, 1))
    nariz = f'<path d="M-6 30 q8 10 16 0" fill="none" stroke="{esc(pele,0.6)}" stroke-width="6" stroke-linecap="round"/>'
    oc = ""
    if oculos:
        oc = (f'<circle cx="-50" cy="0" r="50" fill="none" stroke="{OL}" stroke-width="7"/><circle cx="50" cy="0" r="50" fill="none" stroke="{OL}" stroke-width="7"/>'
              f'<path d="M-2 -4 q2 -6 4 0" fill="none" stroke="{OL}" stroke-width="7"/>')
    rg = ""
    if rugas:
        rg = (f'<path d="M-96 18 q-6 10 -2 18 M96 18 q6 10 2 18 M-40 -92 q40 -10 80 0" fill="none" stroke="{esc(pele,0.75)}" stroke-width="4" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y})">{cabelo_tras}{orelhas}{rosto}{rg}{bochechas}'
            f'<g transform="translate(0 -6)">{olhos(expr, 0, -8, iris)}</g>{nariz}{boca(expr)}{oc}{cabelo_frente}{extra}</g>')

def torso(cx, top, w, h, cor, gola=None):
    s = (f'<rect x="{cx-w/2}" y="{top}" width="{w}" height="{h}" rx="{w*0.32}" fill="{cor}" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M{cx+w*0.18} {top+14} Q{cx+w*0.42} {top+h*0.5} {cx+w*0.2} {top+h-12}" fill="none" stroke="{esc(cor,0.88)}" stroke-width="{w*0.16:.0f}" stroke-linecap="round" opacity="0.7"/>'
         f'<path d="M{cx-w*0.3} {top+28} Q{cx-w*0.36} {top+h*0.45} {cx-w*0.3} {top+h*0.7}" fill="none" stroke="{clara(cor,0.4)}" stroke-width="12" stroke-linecap="round" opacity="0.7"/>')
    if gola:
        s += f'<path d="M{cx-40} {top+4} Q{cx} {top+40} {cx+40} {top+4}" fill="{gola}" stroke="{OL}" stroke-width="{OW-2}"/>'
    return s

def sombra_chao(cx, y, rx=150):
    return f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="20" fill="#2E2A36" opacity="0.16"/>'

# poses: (braço esq: ombro, cotovelo), (braço dir), (perna esq ang, perna dir ang), mãos abertas?
POSES = {
    "parado":      ((14, -8), (14, -8), (5, 5), False),
    "acenando":    ((14, -8), (150, 25), (5, 5), True),
    "apontando":   ((14, -8), (88, 0), (5, 5), False),
    "comemorando": ((155, 10), (155, 10), (9, 9), True),
    "triste":      ((6, 0), (6, 0), (3, 3), False),
    "andando":     ((28, -25), (-8, 30), (16, -10), False),
    "maos-no-rosto": ((-150, -18), (-150, -18), (5, 5), True),
}

def boneco(pose, expr, pele, camisa, calca, sapato, cabelo_tras="", cabelo_frente="", cx=300, pe=1050,
           iris="#3F6FC4", oculos=False, rugas=False, vestido=None, emblema="", baixo=0):
    (bE, bD, (pE, pD), aberta) = POSES[pose]
    quadril = pe - 225
    top = quadril - 230 + baixo
    w = 175
    pernas = perna(cx - 40, quadril, -pE, calca, sapato) + perna(cx + 40, quadril, pD, calca, sapato)
    saia = ""
    if vestido:
        saia = (f'<path d="M{cx-w/2+6} {quadril-40} L{cx+w/2-6} {quadril-40} L{cx+w/2+34} {quadril+70} Q{cx} {quadril+92} {cx-w/2-34} {quadril+70} Z" '
                f'fill="{vestido}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                f'<path d="M{cx+30} {quadril-30} L{cx+52} {quadril+76}" stroke="{esc(vestido,0.88)}" stroke-width="22" stroke-linecap="round" opacity="0.6"/>')
    ombro_y = top + 40
    bracoE = braco(cx - w/2 + 12, ombro_y, -bE[0], -bE[1], camisa, pele, aberta=aberta)
    bracoD = braco(cx + w/2 - 12, ombro_y, bD[0], bD[1], camisa, pele, aberta=aberta)
    pescoco = f'<rect x="{cx-26}" y="{top-30}" width="52" height="50" rx="20" fill="{esc(pele,0.9)}" stroke="{OL}" stroke-width="{OW}"/>'
    head = cabeca(cx, top - 120 + (14 if expr == "triste" else 0), expr, pele, cabelo_tras, cabelo_frente, iris=iris, oculos=oculos, rugas=rugas)
    braco_atras = ""
    braco_frente = bracoE + bracoD
    if pose == "maos-no-rosto":
        braco_frente = bracoE + bracoD  # mãos sobem até o rosto, desenhadas por cima da cabeça
        return sombra_chao(cx, pe + 22) + pernas + saia + pescoco + torso(cx, top, w, 250, camisa) + emblema + head + braco_frente
    return sombra_chao(cx, pe + 22) + pernas + saia + pescoco + torso(cx, top, w, 250, camisa) + emblema + braco_frente + head

# ---------------- personagens da casa ----------------
def lucas(pose="parado", expr="neutro"):
    pele = P["pele2"]
    cabelo = "#6B4329"
    tras = f'<path d="M-112 -10 Q-120 -110 0 -122 Q120 -110 112 -10 Z" fill="{cabelo}" stroke="{OL}" stroke-width="{OW}"/>'
    # boné laranja virado pra trás + mechas pra frente (marca do Lucas)
    frente = (f'<path d="M-118 -34 Q-110 -138 0 -142 Q112 -138 118 -34 Q60 -56 0 -58 Q-60 -56 -118 -34 Z" fill="{P["laranja"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
              f'<path d="M60 -128 Q140 -126 170 -96 Q150 -78 100 -86 Z" fill="{esc(P["laranja"],0.88)}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
              f'<circle cx="0" cy="-140" r="12" fill="{P["laranja"]}" stroke="{OL}" stroke-width="{OW-2}"/>'
              f'<path d="M-60 -56 l10 -26 l12 22 l12 -28 l12 26 l14 -22 l8 26" fill="{cabelo}" stroke="{OL}" stroke-width="{OW-1}" stroke-linejoin="round"/>'
              f'<path d="M-70 -110 Q0 -130 70 -110" fill="none" stroke="{clara(P["laranja"],0.4)}" stroke-width="10" stroke-linecap="round" opacity="0.8"/>')
    raio = (f'<path d="M296 690 l-26 52 h24 l-16 50 l44 -66 h-26 l18 -36 Z" fill="{P["amarelo"]}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>')
    return boneco(pose, expr, pele, P["azul"], P["jeans"], P["vermelho"], tras, frente, emblema=raio)

def dona_cida(pose="parado", expr="neutro"):
    pele = P["pele1"]
    cab = "#C9C4D6"
    tras = (f'<circle cx="0" cy="-130" r="48" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>'
            f'<path d="M-116 10 Q-124 -112 0 -124 Q124 -112 116 10 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>')
    frente = (f'<path d="M-112 -30 Q-96 -116 0 -120 Q96 -116 112 -30 Q84 -76 30 -70 Q0 -96 -30 -70 Q-84 -76 -112 -30 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
              f'<path d="M-50 -100 q20 -10 40 0 M10 -104 q22 -8 42 4" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity="0.7"/>'
              f'<circle cx="34" cy="-160" r="10" fill="{P["rosa"]}" stroke="{OL}" stroke-width="5"/>')
    return boneco(pose, expr, pele, P["lilas"], P["pele1"], "#8C6BB8", tras, frente, oculos=True, rugas=True, vestido=P["rosa"],
                  iris="#6A8FC8")

def figurante(seed, pose="parado", expr="neutro"):
    """gente da cidade com variação de pele, roupa e cabelo"""
    r = random.Random(seed)
    pele = r.choice([P["pele1"], P["pele2"], P["pele3"], P["pele4"]])
    camisa = r.choice([P["verde"], P["amarelo"], P["teal"], P["rosa"], P["laranja"], P["azulc"], P["lilas"]])
    calca = r.choice(["#5A5560", P["jeans"], "#8A5A44", "#3F4A5E"])
    cab = r.choice(["#2E2320", "#5A3A26", "#8B5A2B", "#1F1A1A"])
    estilo = r.choice(["curto", "coque", "cacheado", "rabo"])
    tras = f'<path d="M-114 0 Q-120 -114 0 -124 Q120 -114 114 0 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>'
    if estilo == "curto":
        frente = f'<path d="M-112 -40 Q-90 -128 0 -128 Q90 -128 112 -40 Q60 -80 0 -76 Q-60 -80 -112 -40 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>'
    elif estilo == "coque":
        tras = f'<circle cx="30" cy="-128" r="40" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>' + tras
        frente = (f'<path d="M-112 -30 Q-96 -124 0 -124 Q96 -124 112 -30 Q60 -86 0 -84 Q-60 -86 -112 -30 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>'
                  f'<circle cx="62" cy="-148" r="9" fill="{r.choice([P["verde"], P["rosa"], P["azulc"]])}" stroke="{OL}" stroke-width="4"/>')
    elif estilo == "cacheado":
        frente = "".join(f'<circle cx="{math.cos(a)*104:.0f}" cy="{-40+math.sin(a)*96:.0f}" r="34" fill="{cab}" stroke="{OL}" stroke-width="{OW-1}"/>'
                         for a in [math.pi * (1.05 + i * 0.11) for i in range(9)])
    else:
        tras = f'<path d="M90 -60 Q170 -20 140 90 Q120 20 80 -10 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>' + tras
        frente = f'<path d="M-112 -30 Q-96 -124 0 -124 Q96 -124 112 -30 Q40 -90 -20 -70 Q-60 -86 -112 -30 Z" fill="{cab}" stroke="{OL}" stroke-width="{OW}"/>'
    return boneco(pose, expr, pele, camisa, calca, r.choice(["#3C3A44", "#7A4E36", "#E8E2D6"]), tras, frente,
                  iris=r.choice(["#3F6FC4", "#5C3B24", "#3E7F67"]))

def pipoca(expr="feliz"):
    c, cc = "#E3A867", "#F3C996"
    olho = lambda x: (f'<circle cx="{x}" cy="-20" r="30" fill="#fff" stroke="{OL}" stroke-width="{OW}"/>'
                      f'<circle cx="{x+3}" cy="-16" r="19" fill="#4A2E1C"/><circle cx="{x+10}" cy="-24" r="7" fill="#fff"/>')
    return f"""{sombra_chao(300, 1072, 190)}
<g transform="translate(300 900)">
  <path d="M-170 -30 Q-250 -90 -230 -150" fill="none" stroke="{OL}" stroke-width="{2*18+2*OW}" stroke-linecap="round"/>
  <path d="M-170 -30 Q-250 -90 -230 -150" fill="none" stroke="{c}" stroke-width="36" stroke-linecap="round"/>
  {tubo(-120, 40, -126, 150, 24, c)}{tubo(-60, 50, -56, 156, 24, c)}{tubo(60, 50, 56, 156, 24, cc)}{tubo(120, 40, 126, 150, 24, cc)}
  <rect x="-190" y="-90" width="360" height="170" rx="85" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>
  <path d="M-120 40 Q0 70 120 40" fill="none" stroke="{cc}" stroke-width="30" stroke-linecap="round"/>
  <g transform="translate(150 -150)">
    <path d="M-90 -60 Q-150 -40 -130 50 Q-100 30 -80 -10 Z" fill="#9A6440" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>
    <path d="M90 -60 Q150 -40 130 50 Q100 30 80 -10 Z" fill="#9A6440" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>
    <circle cx="0" cy="0" r="105" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>
    <ellipse cx="0" cy="50" rx="62" ry="46" fill="{cc}" stroke="{OL}" stroke-width="{OW-2}"/>
    {olho(-40)}{olho(40)}
    <ellipse cx="0" cy="28" rx="20" ry="14" fill="{OL}"/>
    <path d="M-22 58 Q0 78 22 58" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>
    <path d="M-10 66 q10 34 22 0" fill="#F07C8E" stroke="{OL}" stroke-width="5"/>
  </g>
  <path d="M60 -70 Q150 -40 230 -70" fill="none" stroke="{P['vermelho']}" stroke-width="20" stroke-linecap="round"/>
  <circle cx="150" cy="-46" r="16" fill="{P['amarelo']}" stroke="{OL}" stroke-width="5"/>
</g>"""

# ---------------- cenários 1080×1920 ----------------
W, H = 1080, 1920
def janela_sobrado(x, y, w=150, h=190, persiana=None, gente=None):
    p = persiana or P["verde"]
    s = (f'<rect x="{x-w/2-46}" y="{y}" width="44" height="{h}" fill="{p}" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="{x+w/2+2}" y="{y}" width="44" height="{h}" fill="{p}" stroke="{OL}" stroke-width="5"/>')
    for k in range(1, 6):
        s += (f'<line x1="{x-w/2-42}" y1="{y+k*h/6:.0f}" x2="{x-w/2-6}" y2="{y+k*h/6:.0f}" stroke="{esc(p,0.8)}" stroke-width="4"/>'
              f'<line x1="{x+w/2+6}" y1="{y+k*h/6:.0f}" x2="{x+w/2+42}" y2="{y+k*h/6:.0f}" stroke="{esc(p,0.8)}" stroke-width="4"/>')
    s += (f'<rect x="{x-w/2}" y="{y}" width="{w}" height="{h}" fill="#3E4A6B" stroke="{OL}" stroke-width="6"/>'
          f'<rect x="{x-w/2+10}" y="{y+10}" width="{w-20}" height="{h-20}" fill="#5D6E95"/>'
          f'<path d="M{x-w/2+14} {y+h-20} L{x+w/2-50} {y+14}" stroke="#7F90B5" stroke-width="10" opacity="0.6"/>'
          f'<rect x="{x-w/2-14}" y="{y+h-4}" width="{w+28}" height="18" rx="4" fill="{P["creme"]}" stroke="{OL}" stroke-width="5"/>')
    return s

def predio(x, base, w, h, cor, telhado=True, andares=2, persiana=None, porta=True):
    s = f'<rect x="{x}" y="{base-h}" width="{w}" height="{h}" fill="{cor}" stroke="{OL}" stroke-width="6"/>'
    s += f'<rect x="{x+w-26}" y="{base-h+4}" width="22" height="{h-8}" fill="{esc(cor,0.92)}"/>'
    if telhado:
        s += (f'<path d="M{x-24} {base-h} L{x+w/2} {base-h-150} L{x+w+24} {base-h} Z" fill="{P["telha"]}" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
              f'<path d="M{x-24} {base-h} L{x+w+24} {base-h} L{x+w+24} {base-h+16} L{x-24} {base-h+16} Z" fill="{esc(P["telha"],0.8)}" stroke="{OL}" stroke-width="5"/>')
        for k in range(1, 5):
            yy = base - h - 150 + k * 30
            half = (k * 30) / 150 * (w / 2 + 24)
            s += f'<line x1="{x+w/2-half:.0f}" y1="{yy}" x2="{x+w/2+half:.0f}" y2="{yy}" stroke="{esc(P["telha"],0.8)}" stroke-width="4"/>'
    else:
        s += f'<rect x="{x-10}" y="{base-h-24}" width="{w+20}" height="28" fill="{P["creme"]}" stroke="{OL}" stroke-width="5"/>'
    andar_h = (h - 60) / andares
    for a in range(andares):
        yy = base - h + 50 + a * andar_h
        if a == andares - 1 and porta:
            s += (f'<rect x="{x+w*0.22}" y="{base-230}" width="120" height="230" rx="8" fill="#9A6440" stroke="{OL}" stroke-width="6"/>'
                  f'<rect x="{x+w*0.22+16}" y="{base-214}" width="88" height="80" rx="6" fill="{esc("#9A6440",0.85)}"/>'
                  f'<circle cx="{x+w*0.22+100}" cy="{base-110}" r="8" fill="{P["amarelo"]}" stroke="{OL}" stroke-width="3"/>')
            s += janela_sobrado(x + w * 0.72, yy + 10, 110, 150, persiana)
        else:
            for k, xx in enumerate([x + w * 0.28, x + w * 0.72]):
                s += janela_sobrado(xx, yy + 10, 110, 170, persiana)
    return s

def nuvem(x, y, s=1.0):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-120 30 Q-130 -20 -70 -20 Q-60 -70 0 -66 Q50 -90 80 -40 Q140 -44 130 30 Z" '
            f'fill="#FFFFFF" opacity="0.92"/></g>')

def arvore_redonda(x, base, s=1.0, copa=None):
    c = copa or P["verde"]
    return (f'<g transform="translate({x} {base}) scale({s})">'
            f'<path d="M-24 0 L-16 -230 L16 -230 L24 0 Z" fill="#8A5A3B" stroke="{OL}" stroke-width="6"/>'
            f'<path d="M-6 -150 L-60 -220 M8 -180 L54 -240" stroke="{OL}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M-6 -150 L-60 -220 M8 -180 L54 -240" stroke="#8A5A3B" stroke-width="8" stroke-linecap="round"/>'
            + "".join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="{c}" stroke="{OL}" stroke-width="6"/>' for a, b, r in [(-70, -270, 80), (70, -280, 86), (0, -340, 96)])
            + f'<circle cx="-20" cy="-370" r="34" fill="{clara(c,0.35)}" opacity="0.7"/></g>')

def ceu_dia(id_="ceu"):
    return (f'<linearGradient id="{id_}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9CCBE3"/><stop offset="1" stop-color="{P["ceu2"]}"/></linearGradient>')

def pedras(y0, y1, cor=None, cor2=None):
    c1, c2 = cor or P["pedra"], cor2 or P["pedra2"]
    r = random.Random(4)
    s = f'<rect x="0" y="{y0}" width="{W}" height="{y1-y0}" fill="{c2}"/>'
    linha, y = 0, y0 + 6
    while y < y1:
        hh = 26 + (y - y0) * 0.05
        x = -r.randint(0, 40) - (linha % 2) * 30
        while x < W:
            ww = r.randint(50, 80) * (1 + (y - y0) / 900)
            s += f'<rect x="{x+3:.0f}" y="{y:.0f}" width="{ww-6:.0f}" height="{hh-5:.0f}" rx="{hh/3:.0f}" fill="{c1}" stroke="{esc(c2,0.85)}" stroke-width="3"/>'
            x += ww
        y += hh; linha += 1
    return s

def cenario_rua():
    defs = ceu_dia()
    b = f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>' + nuvem(220, 260, 1.1) + nuvem(820, 180, 0.9)
    b += predio(-60, 1300, 520, 760, "#F2D27A", andares=2, persiana=P["verde"])
    b += predio(470, 1300, 420, 860, "#A9C6E8", andares=2, persiana=P["rosa"])
    b += predio(900, 1300, 360, 700, P["lilasc"], telhado=False, andares=2, persiana=P["teal"])
    b += f'<rect x="0" y="1300" width="{W}" height="120" fill="{P["calcada"]}" stroke="{OL}" stroke-width="6"/>'
    b += "".join(f'<line x1="{x}" y1="1300" x2="{x-30}" y2="1420" stroke="{esc(P["calcada"],0.88)}" stroke-width="4"/>' for x in range(60, W + 60, 120))
    b += f'<rect x="0" y="1420" width="{W}" height="26" fill="{esc(P["calcada"],0.8)}" stroke="{OL}" stroke-width="5"/>'
    b += f'<rect x="0" y="1446" width="{W}" height="{H-1446}" fill="{P["rua"]}"/>'
    b += f'<rect x="0" y="1446" width="{W}" height="60" fill="{esc(P["rua"],0.9)}" opacity="0.6"/>'
    return svg(b, W, H, defs=defs)

def cenario_praca():
    defs = ceu_dia()
    b = f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>' + nuvem(160, 200, 0.9) + nuvem(900, 320, 1.2)
    b += predio(-80, 1080, 380, 560, "#F2D27A", andares=2, persiana=P["teal"], porta=False)
    b += predio(780, 1080, 380, 600, "#F4B8A8", andares=2, persiana=P["verde"], porta=False)
    # coreto (bandstand) ao centro
    cx = 540
    b += (f'<path d="M{cx-260} 1080 L{cx+260} 1080 L{cx+240} 1020 L{cx-240} 1020 Z" fill="{P["creme"]}" stroke="{OL}" stroke-width="6"/>'
          + "".join(f'<rect x="{cx+dx-14}" y="780" width="28" height="240" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>' for dx in (-210, -105, 0, 105, 210))
          + f'<path d="M{cx-250} 790 L{cx} 600 L{cx+250} 790 Z" fill="{P["teal"]}" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
          + f'<path d="M{cx-250} 790 Q{cx-187} 830 {cx-125} 790 Q{cx-62} 830 {cx} 790 Q{cx+62} 830 {cx+125} 790 Q{cx+187} 830 {cx+250} 790" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          + f'<circle cx="{cx}" cy="590" r="18" fill="{P["amarelo"]}" stroke="{OL}" stroke-width="5"/>'
          + "".join(f'<rect x="{cx-232+i*30}" y="960" width="10" height="60" fill="#FFFFFF" stroke="{OL}" stroke-width="3"/>' for i in range(16)))
    # varal de luzinhas
    b += f'<path d="M0 640 Q270 760 540 700 Q810 760 1080 640" fill="none" stroke="{OL}" stroke-width="4"/>'
    for i in range(1, 18):
        t = i / 18; x = t * W; y = 640 + math.sin(t * math.pi * 2) * -30 + 90 * math.sin(t * math.pi) * 0.9
        b += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="10" fill="{[P["amarelo"], P["rosa"], P["azulc"], P["verde"]][i%4]}" stroke="{OL}" stroke-width="3"/>'
    b += arvore_redonda(130, 1100, 1.1) + arvore_redonda(960, 1100, 1.15, "#8ACB6E")
    b += pedras(1080, H)
    # poste de relógio
    b += (f'<rect x="870" y="1060" width="24" height="420" fill="#3E5C5A" stroke="{OL}" stroke-width="5"/>'
          f'<circle cx="882" cy="1040" r="70" fill="#F7F4EC" stroke="#3E5C5A" stroke-width="18"/>'
          f'<path d="M882 1040 L882 995 M882 1040 L910 1052" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>')
    return svg(b, W, H, defs=defs)

def cenario_morro_entardecer():
    defs = ('<linearGradient id="tarde" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5B4C9C"/>'
            '<stop offset="0.45" stop-color="#C46A9A"/><stop offset="0.75" stop-color="#F2A26B"/><stop offset="1" stop-color="#F7C98A"/></linearGradient>'
            '<radialGradient id="luz"><stop offset="0" stop-color="#FFE9A8" stop-opacity="1"/><stop offset="1" stop-color="#FFE9A8" stop-opacity="0"/></radialGradient>')
    r = random.Random(9)
    b = f'<rect width="{W}" height="{H}" fill="url(#tarde)"/>'
    cores = ["#3F3D7A", "#4E4A8C", "#5B5799", "#6A62A6"]
    for fila in range(6):
        y = 640 + fila * 130
        b += f'<path d="M0 {y+60} Q540 {y-10} 1080 {y+60} L1080 {H} L0 {H} Z" fill="{esc("#E08A6C", 0.75 + fila*0.04)}"/>'
        x = -20
        while x < W:
            w = r.randint(50, 90) + fila * 8; h = r.randint(60, 110) + fila * 10
            yy = y + 40 - 0.0002 * (x - 540) ** 2 * -1
            c = cores[min(fila, 3)] if fila < 4 else r.choice([P["lilas"], "#E7A07A", P["teal"], "#F2D27A", P["azulc"]])
            b += f'<rect x="{x}" y="{yy-h:.0f}" width="{w}" height="{h}" fill="{c}" stroke="{OL}" stroke-width="{2+fila}"/>'
            b += f'<path d="M{x-4} {yy-h:.0f} L{x+w/2:.0f} {yy-h-w*0.4:.0f} L{x+w+4} {yy-h:.0f} Z" fill="{esc(c,0.8)}" stroke="{OL}" stroke-width="{2+fila}"/>'
            for _ in range(r.randint(1, 3)):
                jx, jy = x + r.randint(8, max(9, w - 22)), yy - h + r.randint(12, max(13, h - 26))
                b += f'<rect x="{jx}" y="{jy:.0f}" width="{10+fila*2}" height="{12+fila*2}" fill="#FFD983"/>'
                if r.random() < 0.5:
                    b += f'<circle cx="{jx+6}" cy="{jy+6:.0f}" r="{18+fila*3}" fill="url(#luz)" opacity="0.55"/>'
            x += w + r.randint(4, 16)
    b += f'<rect x="0" y="1500" width="{W}" height="420" fill="#8E86B8"/>' + pedras(1500, H, "#B3AAD0", "#958CBB")
    return svg(b, W, H, defs=defs)

def cenario_noite_bokeh():
    r = random.Random(3)
    defs = ('<radialGradient id="bk"><stop offset="0" stop-color="#FFE6A8" stop-opacity="0.35"/><stop offset="0.8" stop-color="#FFE6A8" stop-opacity="0.18"/>'
            '<stop offset="1" stop-color="#FFE6A8" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="nf" cx="0.5" cy="0.4" r="0.8"><stop offset="0" stop-color="#2F3566"/><stop offset="1" stop-color="#171A3A"/></radialGradient>')
    b = f'<rect width="{W}" height="{H}" fill="url(#nf)"/>'
    for _ in range(26):
        b += f'<circle cx="{r.randint(0,W)}" cy="{r.randint(0,H)}" r="{r.randint(30,110)}" fill="url(#bk)"/>'
    return svg(b, W, H, defs=defs)

def cenario_quarto():
    b = f'<rect width="{W}" height="{H}" fill="#9FC3D6"/>'
    b += "".join(f'<rect x="{x}" y="0" width="60" height="1300" fill="#AFCFE0"/>' for x in range(0, W, 120))
    b += f'<rect x="0" y="1300" width="{W}" height="{H-1300}" fill="#C99A6E"/>'
    b += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#B4855C" stroke-width="5"/>' for y in range(1360, H, 80))
    b += (f'<rect x="300" y="300" width="480" height="420" rx="10" fill="#F7EEDD" stroke="{OL}" stroke-width="8"/>'
          f'<rect x="324" y="324" width="432" height="372" fill="#F6B57A"/><circle cx="640" cy="480" r="70" fill="#FCE3A0"/>'
          f'<path d="M324 620 Q440 560 540 610 Q640 560 756 620 L756 696 L324 696 Z" fill="#7A6AA8"/>'
          f'<line x1="540" y1="324" x2="540" y2="696" stroke="#F7EEDD" stroke-width="14"/><line x1="324" y1="510" x2="756" y2="510" stroke="#F7EEDD" stroke-width="14"/>'
          f'<path d="M250 260 Q300 520 270 780 L330 780 Q340 500 320 260 Z" fill="{P["rosa"]}" stroke="{OL}" stroke-width="6"/>'
          f'<path d="M830 260 Q780 520 810 780 L750 780 Q740 500 760 260 Z" fill="{P["rosa"]}" stroke="{OL}" stroke-width="6"/>'
          f'<rect x="230" y="246" width="620" height="22" rx="11" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>')
    # cama
    b += (f'<rect x="60" y="1150" width="560" height="300" rx="30" fill="#8A5A3B" stroke="{OL}" stroke-width="8"/>'
          f'<rect x="40" y="1020" width="80" height="430" rx="20" fill="#8A5A3B" stroke="{OL}" stroke-width="8"/>'
          f'<rect x="100" y="1110" width="500" height="160" rx="40" fill="{P["azulc"]}" stroke="{OL}" stroke-width="7"/>'
          f'<rect x="120" y="1060" width="170" height="90" rx="40" fill="#FFFFFF" stroke="{OL}" stroke-width="7"/>')
    # estante
    b += (f'<rect x="820" y="820" width="220" height="560" fill="#A97A55" stroke="{OL}" stroke-width="7"/>'
          + "".join(f'<rect x="830" y="{y}" width="200" height="14" fill="#8A5A3B"/>' for y in (960, 1110, 1260))
          + "".join(f'<rect x="{840+i*34}" y="{y-110}" width="28" height="110" fill="{c}" stroke="{OL}" stroke-width="4"/>'
                    for y, cs in ((960, [P["vermelho"], P["amarelo"], P["teal"], P["lilas"]]), (1110, [P["verde"], P["rosa"], P["azul"]]))
                    for i, c in enumerate(cs)))
    return svg(b, W, H)

# ---------------- efeitos e identidade ----------------
def overlay_luz():
    r = random.Random(12)
    defs = ('<radialGradient id="lk" cx="0.15" cy="0.12" r="0.6"><stop offset="0" stop-color="#FFE7B0" stop-opacity="0.55"/><stop offset="1" stop-color="#FFE7B0" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="pt"><stop offset="0" stop-color="#FFF1C8" stop-opacity="0.55"/><stop offset="0.7" stop-color="#FFF1C8" stop-opacity="0.2"/><stop offset="1" stop-color="#FFF1C8" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="vg" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stop-color="#1A1530" stop-opacity="0"/><stop offset="1" stop-color="#1A1530" stop-opacity="0.45"/></radialGradient>'
            '<filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.45  0 0 0 0 0.4  0 0 0 0.10 0"/></filter>')
    b = f'<rect width="{W}" height="{H}" fill="url(#lk)"/>'
    for _ in range(14):
        b += f'<circle cx="{r.randint(0,W)}" cy="{r.randint(0,900)}" r="{r.randint(18,60)}" fill="url(#pt)"/>'
    b += f'<rect width="{W}" height="{H}" fill="url(#vg)"/><rect width="{W}" height="{H}" filter="url(#gr)"/>'
    return svg(b, W, H, defs=defs)

def logo():
    t = lambda y, s, txt, fill: (f'<text x="540" y="{y}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="{s}" '
                                f'fill="{fill}" stroke="{OL}" stroke-width="16" paint-order="stroke" stroke-linejoin="round">{txt}</text>')
    import importlib.util
    spec = importlib.util.spec_from_file_location("lucas2", os.path.join(os.path.dirname(os.path.abspath(__file__)), "lucas.py"))
    t2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(t2)
    corpo = t2.defs() + t2.lucas("acenando", "feliz")
    return svg(f'<rect width="1080" height="1080" fill="#9CCBE3"/>' + t(180, 104, "Lições", "#FFFFFF") + t(300, 136, "do Lucas", P["amarelo"])
               + f'<g transform="translate(312 240) scale(0.76)">{corpo}</g>', 1080, 1080)

def paleta():
    nomes = ["pele1", "pele2", "pele3", "pele4", "azul", "rosa", "amarelo", "verde", "laranja", "lilas", "teal", "vermelho", "ceu", "telha", "pedra", "noite"]
    out = [f'<text x="800" y="100" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="64" fill="{OL}">Lições do Lucas · paleta</text>']
    for i, n in enumerate(nomes):
        x, y = 60 + (i % 8) * 190, 160 + (i // 8) * 330
        out.append(f'<rect x="{x}" y="{y}" width="160" height="170" rx="20" fill="{P[n]}" stroke="{OL}" stroke-width="6"/>')
        out.append(f'<text x="{x+80}" y="{y+215}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="700" font-size="36" fill="{OL}">{n}</text>')
        out.append(f'<text x="{x+80}" y="{y+255}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-size="28" fill="#777">{P[n]}</text>')
    return svg("".join(out), 1600, 860, "#FBF6EC")

if __name__ == "__main__":
    import shutil
    for d in ("personagens/dona-cida", "personagens/pipoca", "personagens/figurantes", "props", "cenarios", "efeitos"):
        shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
    for f in ("logo.svg", "paleta.svg", "legenda-exemplo.svg"):
        try: os.remove(os.path.join(ROOT, f))
        except FileNotFoundError: pass
    for pose, expr in [("parado", "feliz"), ("parado", "preocupado"), ("acenando", "feliz"), ("triste", "triste")]:
        salvar(f"personagens/dona-cida/dona-cida-{pose}-{expr}.svg", svg(dona_cida(pose, expr)))
    salvar("personagens/pipoca/pipoca.svg", svg(pipoca(), 700, 1100))
    for i, (pose, expr) in enumerate([("parado", "neutro"), ("acenando", "feliz"), ("parado", "surpreso"), ("parado", "feliz"),
                                      ("triste", "triste"), ("parado", "preocupado"), ("comemorando", "feliz"), ("parado", "neutro")]):
        salvar(f"personagens/figurantes/figurante-{i+1:02d}.svg", svg(figurante(100 + i, pose, expr)))
    salvar("cenarios/rua.svg", cenario_rua())
    salvar("cenarios/praca.svg", cenario_praca())
    salvar("cenarios/morro-entardecer.svg", cenario_morro_entardecer())
    salvar("cenarios/noite-bokeh.svg", cenario_noite_bokeh())
    salvar("cenarios/quarto.svg", cenario_quarto())
    salvar("efeitos/luz-grao-vinheta.svg", overlay_luz())
    salvar("logo.svg", logo())
    salvar("paleta.svg", paleta())
    import subprocess, sys  # o Lucas tem gerador próprio (ferramentas/lucas.py)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lucas.py")], check=True)
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "elenco.py")], check=True)
