"""Lucas v4 — no traço do vídeo de referência (braços em gomos inflados, contorno fino azul-marinho,
olhos grandes limpos, formas chapadas) com a identidade da imagem do canal (cacheado, camiseta escura,
bermuda bege, slip-on). Rode: python3 ferramentas/lucas.py"""
import os, math

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "personagens", "lucas")
OL, OW = "#2C2F45", 5
C = dict(
    pele="#D9A27C", pele_s="#C08560", bochecha="#E8877C",
    cabelo="#2A1E19", cabelo_l="#4A3830",
    camisa="#F2C45A", camisa_l="#F8DC94", camisa_s="#DCA93E",
    bermuda="#8FAAD8", bermuda_l="#B3C7E8", bermuda_s="#7590C2",
    tenis="#F7F4EE", tenis_s="#DDD8CE", tenis_cor="#EF7D6D", sola="#D9D4CA", cadarco="#EF7D6D",
    iris="#5A3B2A", iris_d="#2B1C14",
)
W, H, CX = 600, 1100, 300
HX, HY = CX, 330

def clara(cor, f=0.4):
    c = cor.lstrip("#"); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r+(255-r)*f), int(g+(255-g)*f), int(b+(255-b)*f))

def gomo(x1, y1, x2, y2, r, cor):
    """tubo inflado com contorno fino e uma faixa de brilho"""
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    o = r * 0.42
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{OL}" stroke-width="{2*r+2*OW}" stroke-linecap="round"/>'
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{cor}" stroke-width="{2*r}" stroke-linecap="round"/>'
            f'<line x1="{x1+nx*o+dx*.15:.1f}" y1="{y1+ny*o+dy*.15:.1f}" x2="{x2+nx*o-dx*.15:.1f}" y2="{y2+ny*o-dy*.15:.1f}" '
            f'stroke="{clara(cor, .45)}" stroke-width="{r*0.32:.1f}" stroke-linecap="round" opacity=".75"/>')

def mao(x, y, aberta=False, ang=90):
    s = ""
    if aberta:
        a = math.radians(ang)
        for k in (-0.5, -0.17, 0.17, 0.5):
            s += gomo(x, y, x + math.cos(a + k) * 46, y + math.sin(a + k) * 46, 10, C["pele"])
        s += gomo(x, y, x + math.cos(a - 1.3) * 34, y + math.sin(a - 1.3) * 34, 10, C["pele"])
    return s + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="27" fill="{C["pele"]}" stroke="{OL}" stroke-width="{OW}"/>'

def manga(ox, oy, ex, ey):
    mx, my = ox + (ex - ox) * 0.62, oy + (ey - oy) * 0.62
    return gomo(ox, oy, mx, my, 32, C["camisa"])

def braco(lado, a1, a2, aberta=False):
    ox, oy = CX + lado * 112, 516
    r1, r2 = math.radians(a1 * lado), math.radians((a1 + a2) * lado)
    ex, ey = ox + math.sin(r1) * 118, oy + math.cos(r1) * 118
    hx, hy = ex + math.sin(r2) * 100, ey + math.cos(r2) * 100
    return (gomo(ex, ey, hx, hy, 23, C["pele"]) + gomo(ox, oy, ex, ey, 37, C["camisa"])
            + mao(hx, hy, aberta, math.degrees(math.atan2(hy - ey, hx - ex))))

def braco_alvo(lado, tx, ty):
    ox, oy = CX + lado * 112, 516
    L1, L2 = 118, 100
    dx, dy = tx - ox, ty - oy; d = min(math.hypot(dx, dy), L1 + L2 - 1)
    base = math.atan2(dy, dx); k = math.acos((L1*L1 + d*d - L2*L2) / (2*L1*d))
    ang = base - k * lado
    ex, ey = ox + math.cos(ang) * L1, oy + math.sin(ang) * L1
    return gomo(ex, ey, tx, ty, 23, C["pele"]) + gomo(ox, oy, ex, ey, 37, C["camisa"]) + mao(tx, ty)

def perna(lado, ang=3):
    hx, hy = CX + lado * 62, 820
    a = math.radians(ang * lado)
    fx, fy = hx + math.sin(a) * 168, hy + math.cos(a) * 168
    d = lado
    k = 1.35  # tamanho do tênis
    P = lambda x, y: f"{fx + x*k*d:.1f} {fy + y*k:.1f}"
    tenis = (
        # corpo do tênis (cano baixo, bico arredondado pra fora)
        f'<path d="M{P(-34, 30)} Q{P(-40, -8)} {P(-14, -14)} L{P(16, -14)} Q{P(34, -12)} {P(40, 4)} Q{P(62, 10)} {P(64, 28)} L{P(64, 34)} L{P(-34, 34)} Z" '
        f'fill="{C["tenis"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
        # biqueira
        f'<path d="M{P(36, 6)} Q{P(60, 12)} {P(62, 30)} L{P(38, 30)} Q{P(34, 16)} {P(36, 6)} Z" fill="{C["tenis_s"]}"/>'
        # faixa colorida lateral
        f'<path d="M{P(-30, 18)} Q{P(0, 4)} {P(30, 16)}" fill="none" stroke="{C["tenis_cor"]}" stroke-width="{7*k:.1f}" stroke-linecap="round"/>'
        # boca do tênis + cadarço
        f'<path d="M{P(-16, -12)} Q{P(0, -4)} {P(14, -12)}" fill="none" stroke="{OL}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M{P(14, -6)} l{10*k*d:.1f} {4*k:.1f} M{P(18, 2)} l{10*k*d:.1f} {4*k:.1f}" stroke="{C["cadarco"]}" stroke-width="5" stroke-linecap="round"/>'
        # sola
        f'<path d="M{P(-36, 32)} L{P(66, 32)} Q{P(68, 44)} {P(56, 44)} L{P(-28, 44)} Q{P(-38, 44)} {P(-36, 32)} Z" fill="{C["sola"]}" stroke="{OL}" stroke-width="{OW-1}" stroke-linejoin="round"/>'
    )
    return gomo(hx, hy, fx, fy - 18, 34, C["pele"]) + tenis

def corpo():
    bermuda = (f'<path d="M{CX-126} 676 L{CX+126} 676 L{CX+144} 904 Q{CX+144} 916 {CX+132} 916 L{CX+16} 916 L{CX} 760 L{CX-16} 916 L{CX-132} 916 Q{CX-144} 916 {CX-144} 904 Z" '
               f'fill="{C["bermuda"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
               f'<path d="M{CX+90} 690 L{CX+118} 904" stroke="{C["bermuda_s"]}" stroke-width="16" stroke-linecap="round" opacity=".6"/>'
               f'<path d="M{CX-108} 700 L{CX-122} 890" stroke="{C["bermuda_l"]}" stroke-width="9" stroke-linecap="round"/>'
               f'<path d="M{CX+4} 690 Q{CX+10} 720 {CX+4} 744" fill="none" stroke="{C["bermuda_s"]}" stroke-width="4"/>'
               f'<path d="M{CX-116} 690 Q{CX-90} 720 {CX-62} 690 M{CX+62} 690 Q{CX+90} 720 {CX+116} 690" fill="none" stroke="{C["bermuda_s"]}" stroke-width="4"/>'
               f'<path d="M{CX-142} 894 L{CX-18} 894 M{CX+18} 894 L{CX+142} 894" stroke="{C["bermuda_s"]}" stroke-width="4"/>')
    tronco = (f'<rect x="{CX-128}" y="464" width="256" height="260" rx="86" fill="{C["camisa"]}" stroke="{OL}" stroke-width="{OW}"/>'
              f'<path d="M{CX+86} 492 Q{CX+120} 590 {CX+92} 702" stroke="{C["camisa_s"]}" stroke-width="20" stroke-linecap="round" fill="none" opacity=".7"/>'
              f'<path d="M{CX-94} 504 Q{CX-110} 580 {CX-98} 664" stroke="{C["camisa_l"]}" stroke-width="10" stroke-linecap="round" fill="none"/>'
              # bolso no peito (lado esquerdo dele = direita da tela)
              f'<path d="M{CX+32} 540 L{CX+88} 540 L{CX+88} 594 Q{CX+60} 606 {CX+32} 594 Z" fill="{C["camisa"]}" stroke="{C["camisa_s"]}" stroke-width="4" stroke-linejoin="round"/>'
              f'<path d="M{CX+32} 554 L{CX+88} 554" stroke="{C["camisa_s"]}" stroke-width="3"/>'
              f'<path d="M{CX-30} 472 Q{CX} 496 {CX+30} 472" fill="{C["pele_s"]}" stroke="{OL}" stroke-width="{OW-1}"/>'
              f'<path d="M{CX-34} 470 Q{CX} 504 {CX+34} 470" fill="none" stroke="{C["camisa_l"]}" stroke-width="5"/>')
    pescoco = f'<rect x="{CX-36}" y="440" width="72" height="44" rx="18" fill="{C["pele_s"]}" stroke="{OL}" stroke-width="{OW}"/>'
    return bermuda, tronco, pescoco

def olhos(expr):
    s = ""
    for l in (-1, 1):
        x, y = HX + l * 52, HY + 18
        if expr == "feliz":
            s += f'<path d="M{x-28} {y+6} Q{x} {y-24} {x+28} {y+6}" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
            continue
        if expr == "sonhando":   # olhos fechados, calmo (pensando forte em alguém)
            s += f'<path d="M{x-28} {y+2} Q{x} {y+20} {x+28} {y+2}" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
            s += f'<path d="M{x+24} {y+6} l8 6 M{x-24} {y+6} l-8 6" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
            continue
        if expr == "alegre":
            expr_olho = "alegre"
        r = 39 if expr != "surpreso" else 43
        s += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" stroke="{OL}" stroke-width="{OW}"/>'
        ir = 27 if expr != "surpreso" else 20
        iy = y + (6 if expr in ("triste", "preocupado") else 2)
        s += (f'<circle cx="{x}" cy="{iy}" r="{ir}" fill="{C["iris"]}" stroke="{C["iris_d"]}" stroke-width="4"/>'
              f'<circle cx="{x}" cy="{iy}" r="{ir*.48:.1f}" fill="{C["iris_d"]}"/>'
              f'<circle cx="{x+8}" cy="{iy-9}" r="{ir*.3:.1f}" fill="#fff"/><circle cx="{x-7}" cy="{iy+8}" r="3" fill="#fff" opacity=".9"/>')
        lid = {"neutro": 0, "alegre": 0, "surpreso": 0, "triste": 14, "preocupado": 8, "bravo": 12}[expr]
        if lid:
            s += (f'<path d="M{x-r} {y-r+lid+8} Q{x} {y-r+lid-6} {x+r} {y-r+lid+8} L{x+r} {y-r-6} L{x-r} {y-r-6} Z" fill="{C["pele"]}"/>'
                  f'<path d="M{x-r+2} {y-r+lid+8} Q{x} {y-r+lid-6} {x+r-2} {y-r+lid+8}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>')
        else:
            s += f'<path d="M{x-32} {y-r+14} Q{x} {y-r-4} {x+32} {y-r+14}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>'
        # sobrancelha
        dy, inc = {"neutro": (0, 0), "alegre": (-8, 0), "surpreso": (-12, 0), "triste": (4, 14), "preocupado": (2, 14), "bravo": (6, -18)}[expr]
        s += (f'<g transform="rotate({inc*l} {x} {y-60+dy})"><path d="M{x-22} {y-58+dy} Q{x} {y-68+dy} {x+22} {y-58+dy}" fill="none" '
              f'stroke="{C["cabelo"]}" stroke-width="8" stroke-linecap="round"/></g>')
    if expr in ("feliz", "sonhando"):
        for l in (-1, 1):
            x = HX + l * 54
            s += f'<path d="M{x-20} {HY-46} Q{x} {HY-56} {x+20} {HY-46}" fill="none" stroke="{C["cabelo"]}" stroke-width="8" stroke-linecap="round"/>'
    if expr == "triste":
        s += f'<path d="M{HX-64} {HY+66} q-10 22 0 30 q10 -8 0 -30" fill="#CFEAFF" stroke="{OL}" stroke-width="3"/>'
    return s

def boca(expr):
    x, y = HX, HY + 94
    if expr == "alegre":
        expr = "feliz"
    if expr == "sonhando":
        return f'<path d="M{x-16} {y} Q{x} {y+10} {x+16} {y}" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    return {
        "neutro": (f'<path d="M{x-30} {y-6} Q{x} {y+2} {x+30} {y-6} Q{x+24} {y+20} {x} {y+22} Q{x-24} {y+20} {x-30} {y-6} Z" fill="#7E3540" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                   f'<path d="M{x-24} {y-3} Q{x} {y+3} {x+24} {y-3} L{x+21} {y+6} Q{x} {y+10} {x-21} {y+6} Z" fill="#fff"/>'),
        "feliz": (f'<path d="M{x-34} {y-8} Q{x} {y-2} {x+34} {y-8} Q{x+28} {y+30} {x} {y+32} Q{x-28} {y+30} {x-34} {y-8} Z" fill="#8E3B45" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                  f'<path d="M{x-28} {y-5} Q{x} {y+1} {x+28} {y-5} L{x+25} {y+4} Q{x} {y+8} {x-25} {y+4} Z" fill="#fff"/>'
                  f'<path d="M{x-14} {y+22} Q{x} {y+14} {x+14} {y+22} Q{x} {y+30} {x-14} {y+22} Z" fill="#E97C8A"/>'),
        "alegre": None,
        "triste": f'<path d="M{x-18} {y+8} Q{x} {y-6} {x+18} {y+8}" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>',
        "surpreso": f'<ellipse cx="{x}" cy="{y+6}" rx="13" ry="17" fill="#8E3B45" stroke="{OL}" stroke-width="{OW}"/>',
        "preocupado": f'<path d="M{x-20} {y+6} q7 -8 14 0 q7 8 13 0 q7 -8 13 0" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>',
        "bravo": f'<path d="M{x-18} {y+8} Q{x} {y-2} {x+18} {y+8}" fill="none" stroke="{OL}" stroke-width="6" stroke-linecap="round"/>',
    }[expr]

def cabeca(expr):
    x, y = HX, HY
    s = "".join(f'<ellipse cx="{x+l*130}" cy="{y+16}" rx="30" ry="38" fill="{C["pele"]}" stroke="{OL}" stroke-width="{OW}"/>'
                f'<path d="M{x+l*128} {y+2} q{l*14} 14 0 32" fill="none" stroke="{C["pele_s"]}" stroke-width="6" stroke-linecap="round"/>' for l in (-1, 1))
    # rosto um pouco mais comprido, queixo arredondado
    s += (f'<path d="M{x-132} {y-10} Q{x-134} {y-128} {x} {y-130} Q{x+134} {y-128} {x+132} {y-10} '
          f'Q{x+128} {y+96} {x+56} {y+126} Q{x} {y+142} {x-56} {y+126} Q{x-128} {y+96} {x-132} {y-10} Z" fill="{C["pele"]}" stroke="{OL}" stroke-width="{OW}"/>')
    s += f'<path d="M{x+96} {y-60} Q{x+130} {y+10} {x+110} {y+84} Q{x+86} {y+116} {x+40} {y+130} Q{x+104} {y+96} {x+118} {y+10} Q{x+118} {y-30} {x+96} {y-60} Z" fill="{C["pele_s"]}" opacity=".3"/>'
    # cabelo curto escuro: topo arredondado + franja caindo pro lado direito da tela, laterais curtas
    s += (f'<path d="M{x-134} {y+4} Q{x-150} {y-96} {x-96} {y-136} Q{x-30} {y-170} {x+50} {y-158} Q{x+132} {y-142} {x+138} {y-40} L{x+136} {y+2} '
          f'Q{x+122} {y-20} {x+120} {y-46} Q{x+104} {y-40} {x+92} {y-62} '
          f'Q{x+70} {y-48} {x+46} {y-70} Q{x+18} {y-50} {x-6} {y-72} Q{x-30} {y-54} {x-56} {y-74} Q{x-86} {y-60} {x-104} {y-70} '
          f'Q{x-118} {y-40} {x-116} {y-6} Z" fill="{C["cabelo"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>')
    s += f'<path d="M{x-80} {y-118} Q{x-20} {y-146} {x+50} {y-136}" fill="none" stroke="{C["cabelo_l"]}" stroke-width="10" stroke-linecap="round"/>'
    s += f'<path d="M{x-20} {y-104} q20 10 34 32 M{x+40} {y-110} q18 10 26 36" fill="none" stroke="{C["cabelo_l"]}" stroke-width="5" stroke-linecap="round"/>'
    s += "".join(f'<ellipse cx="{x+l*86}" cy="{y+72}" rx="26" ry="14" fill="{C["bochecha"]}" opacity=".35"/>' for l in (-1, 1))
    s += olhos(expr)
    s += f'<path d="M{x-6} {y+64} Q{x+2} {y+72} {x+10} {y+62}" fill="none" stroke="{C["pele_s"]}" stroke-width="6" stroke-linecap="round"/>'
    s += boca(expr)
    return s

POSES = {
    "parado":      ((8, -8), (8, -8), 3, False),
    "acenando":    ((10, -6), (150, 30), 3, True),
    "apontando":   ((10, -6), (85, 4), 3, False),
    "comemorando": ((155, 12), (155, 12), 6, True),
    "triste":      ((4, 0), (4, 0), 2, False),
    "pensando":    ((10, -6), None, 3, False),
}

CORPO_K = 0.80   # corpo menor (criança)
CABECA_K = 1.06  # cabeça um pouco maior
PESCOCO_Y = 1060 - (1060 - 452) * CORPO_K   # onde o pescoço termina depois de encolher o corpo

def lucas(pose="parado", expr="neutro"):
    bE, bD, pa, aberta = POSES[pose]
    bermuda, tronco, pescoco = corpo()
    sombra = f'<ellipse cx="{CX}" cy="1050" rx="{215*CORPO_K:.0f}" ry="16" fill="{OL}" opacity=".15"/>'
    cab = cabeca(expr)
    if pose == "triste":
        cab = f'<g transform="translate(0 10) rotate(-4 {HX} {HY+130})">{cab}</g>'
    # cabeça reposicionada: o queixo encaixa no pescoço do corpo menor
    cab = f'<g transform="translate({CX} {PESCOCO_Y+8:.1f}) scale({CABECA_K}) translate({-CX} -462)">{cab}</g>'
    bracoE = braco(-1, *bE, aberta and pose != "acenando-perfil")
    if bD is None:  # mão no queixo: alvo convertido pro espaço do corpo encolhido
        qy = PESCOCO_Y + 8 + (440 - 462) * CABECA_K
        bracoD = braco_alvo(1, CX + 22 / CORPO_K, 1060 - (1060 - qy) / CORPO_K)
    else:
        bracoD = braco(1, *bD, aberta)
    enc = lambda g: f'<g transform="translate({CX} 1060) scale({CORPO_K}) translate({-CX} -1060)">{g}</g>'
    base = perna(-1, pa) + perna(1, pa) + bermuda + pescoco + tronco
    if pose == "pensando":
        return sombra + enc(base + bracoE) + cab + enc(bracoD)
    if pose in ("acenando", "comemorando"):
        return sombra + enc(base) + cab + enc(bracoE + bracoD)
    return sombra + enc(base + bracoE + bracoD) + cab

def svg(body, w=W, h=H):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'

def defs():
    return ""

def folha_modelo():
    poses = [("parado", "neutro"), ("acenando", "feliz"), ("apontando", "surpreso"), ("comemorando", "feliz"), ("pensando", "preocupado"), ("triste", "triste")]
    corpos = "".join(f'<g transform="translate({i*560-20} 60)">{lucas(p, e)}</g>' for i, (p, e) in enumerate(poses))
    exprs = ["neutro", "feliz", "surpreso", "triste", "preocupado", "bravo"]
    cabecas = "".join(f'<g transform="translate({i*560+280} 1460) scale(1.25) translate({-HX} {-HY})">{cabeca(e)}</g>'
                      f'<text x="{i*560+280}" y="1720" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="44" fill="{OL}">{e}</text>' for i, e in enumerate(exprs))
    titulo = f'<text x="1680" y="80" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="72" fill="{OL}">Lucas · folha de modelo</text>'
    return svg(f'<rect width="3360" height="1780" fill="#FBF6EC"/>' + titulo + corpos + cabecas, 3360, 1780)

if __name__ == "__main__":
    import shutil
    shutil.rmtree(ROOT, ignore_errors=True); os.makedirs(ROOT)
    for pose, expr in [("parado", "neutro"), ("parado", "feliz"), ("parado", "surpreso"), ("parado", "preocupado"), ("parado", "bravo"),
                       ("acenando", "feliz"), ("apontando", "surpreso"), ("comemorando", "feliz"), ("pensando", "preocupado"), ("triste", "triste"), ("parado", "sonhando")]:
        open(os.path.join(ROOT, f"lucas-{pose}-{expr}.svg"), "w").write(svg(lucas(pose, expr)))
    open(os.path.join(ROOT, "..", "..", "lucas-folha-de-modelo.svg"), "w").write(folha_modelo())
    print("ok")
