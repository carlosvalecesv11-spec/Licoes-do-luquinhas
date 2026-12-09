"""Elenco no MESMO traço do Lucas (ferramentas/lucas.py): contorno fino azul-marinho, manga cobrindo o braço
de cima, antebraço de pele em gomo, mão redonda, rosto oval com queixo, olhos castanhos médios, tênis com detalhe.
Muda só o que diferencia as pessoas: idade/altura, pele, cabelo, roupa, óculos, bigode.
Todos os sprites são 600×1100 com os pés em y≈1050 e NA MESMA ESCALA: adulto fica mais alto que o Lucas.
Rode: python3 ferramentas/elenco.py"""
import os, math, json, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(AQUI, "..", "assets")
spec = importlib.util.spec_from_file_location("lucas_base", os.path.join(AQUI, "lucas.py"))
L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)

OL, OW = L.OL, L.OW
CX, HX, HY = L.CX, L.HX, L.HY
PE = 1050            # onde o solado encosta no chão, em todo sprite
gomo, clara = L.gomo, L.clara

def escura(cor, f=0.85):
    c = cor.lstrip("#"); r, g, b = (int(c[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r*f), int(g*f), int(b*f))

# ---------------------------------------------------------------- tipos de corpo
CORPOS = {   # torso larg/alt, perna, braço (cima, baixo), raios (manga, antebraço, perna), cabeça, altura total
    "crianca": dict(tw=256, th=260, perna=168, b1=118, b2=100, rm=37, ra=23, rp=34, hk=1.06, altura=789),
    "adulto":  dict(tw=250, th=330, perna=250, b1=150, b2=132, rm=35, ra=22, rp=36, hk=0.96, altura=1010),
    "adulta":  dict(tw=232, th=315, perna=238, b1=144, b2=126, rm=33, ra=21, rp=33, hk=0.95, altura=965),
    "idosa":   dict(tw=252, th=300, perna=196, b1=138, b2=120, rm=34, ra=21, rp=31, hk=0.98, altura=900),
    "idoso":   dict(tw=262, th=320, perna=220, b1=146, b2=128, rm=35, ra=22, rp=34, hk=0.96, altura=965),
}

# poses: (braço esq a1, a2), (braço dir), abertura das pernas, mãos abertas — mesmas do Lucas
POSES = dict(L.POSES)

# ---------------------------------------------------------------- elenco
ELENCO = {
    "dona-cida": dict(corpo="idosa", pele="#F0C7A4", cabelo="#C9C4D6", estilo="coque", enfeite="#F29BB8", iris="#6A8FC8",
                      oculos=True, rugas=True, cilios=True, roupa="cardiga", camisa="#B49BE0", baixo="saia", calca="#F29BB8",
                      tenis="#9B7BC8", tenis_cor="#F7F4EE", meia=None),
    "figurante-01": dict(corpo="adulto", pele="#C98B62", cabelo="#2A1E19", estilo="curto", iris="#4A2E1C",
                         roupa="polo", camisa="#7CC48A", baixo="calca", calca="#4E6FA8", tenis="#7A4E36", tenis_cor="#A06A48"),
    "figurante-02": dict(corpo="adulta", pele="#8E5A3B", cabelo="#1F1A1A", estilo="cacheado", iris="#3A2416", cilios=True,
                         roupa="camiseta", camisa="#F29BB8", baixo="calca", calca="#3F4A5E", tenis="#F7F4EE", tenis_cor="#F29BB8"),
    "figurante-03": dict(corpo="idosa", pele="#F2CDB0", cabelo="#E4E0EA", estilo="cachinho", iris="#5A3B2A", cilios=True, rugas=True,
                         roupa="camiseta", camisa="#F2907E", baixo="saia", calca="#8DB6EC", tenis="#C9705A", tenis_cor="#F7F4EE"),
    "figurante-04": dict(corpo="adulta", pele="#7A4A30", cabelo="#1F1A1A", estilo="puffs", iris="#3A2416", cilios=True,
                         roupa="camiseta", camisa="#B49BE0", baixo="calca", calca="#4E6FA8", tenis="#F7F4EE", tenis_cor="#8EE3C8"),
    "figurante-05": dict(corpo="idoso", pele="#E8B998", cabelo="#8F8A96", estilo="careca", iris="#4A3A2A", bigode=True, rugas=True,
                         roupa="polo", camisa="#4FA7A8", baixo="calca", calca="#7D7A86", tenis="#5A4034", tenis_cor="#7A5A48"),
    "figurante-06": dict(corpo="crianca", pele="#C98B62", cabelo="#3A2416", estilo="cacheado", iris="#4A2E1C",
                         roupa="camiseta", camisa="#F39A4A", baixo="bermuda", calca="#7CC48A", tenis="#F7F4EE", tenis_cor="#5B8FD9"),
    "figurante-07": dict(corpo="crianca", pele="#7A4A30", cabelo="#1F1A1A", estilo="puffs", iris="#3A2416", cilios=True,
                         roupa="camiseta", camisa="#8EE3C8", baixo="bermuda", calca="#8DB6EC", tenis="#F7F4EE", tenis_cor="#F29BB8"),
    "figurante-08": dict(corpo="adulto", pele="#A8704C", cabelo="#2A1E19", estilo="curto", iris="#3A2416", barba=True,
                         roupa="camiseta", camisa="#C97B8E", baixo="calca", calca="#C9B08A", tenis="#F7F4EE", tenis_cor="#C97B8E"),
    "figurante-09": dict(corpo="crianca", pele="#F2CDB0", cabelo="#8B5A2B", estilo="rabo", iris="#5A3B2A", cilios=True,
                         roupa="camiseta", camisa="#B49BE0", baixo="saia", calca="#F29BB8", tenis="#F7F4EE", tenis_cor="#B49BE0"),
    # EP03 (a cidade onde ninguém podia olhar pro céu): o menino que narra, o pai e a mãe
    "ep03-menino": dict(corpo="crianca", pele="#E2B08E", cabelo="#3A2A22", estilo="franja", iris="#5A3B2A",
                        roupa="moletom", camisa="#5B6FA6", baixo="calca", calca="#3F4A5E", tenis="#F7F4EE", tenis_cor="#5B6FA6"),
    "ep03-pai": dict(corpo="adulto", pele="#D9A988", cabelo="#3B2E2A", estilo="curto", iris="#4A2E1C", barba=True,
                     roupa="cardiga", camisa="#5E7A78", baixo="calca", calca="#4A4A5E", tenis="#6A4E3E", tenis_cor="#8A6A54"),
    "ep03-mae": dict(corpo="adulta", pele="#EBC0A0", cabelo="#4A2E22", estilo="longo", iris="#5A3B2A", cilios=True,
                     roupa="camiseta", camisa="#D98C8C", baixo="saia", calca="#8A6A9E", tenis="#F7F4EE", tenis_cor="#D98C8C"),
}

# ---------------------------------------------------------------- cabelos (coordenadas da cabeça do Lucas: centro HX,HY)
def cabelo(p, camada):
    """camada 'tras' (atrás do rosto) ou 'frente'"""
    x, y, c, e = HX, HY, p["cabelo"], p["estilo"]
    cl = clara(c, 0.25)
    contorno = f'stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"'
    brilho = f'<path d="M{x-80} {y-118} Q{x-20} {y-146} {x+50} {y-136}" fill="none" stroke="{cl}" stroke-width="10" stroke-linecap="round"/>'
    # capacete básico: topo arredondado com linha da testa
    def capacete(testa=-66, lados=6):
        return (f'<path d="M{x-136} {y+lados} Q{x-150} {y-100} {x-90} {y-140} Q{x} {y-182} {x+90} {y-140} Q{x+150} {y-100} {x+136} {y+lados} '
                f'Q{x+122} {y-24} {x+116} {y-50} Q{x+60} {y+testa-6} {x} {y+testa} Q{x-60} {y+testa-6} {x-116} {y-50} Q{x-122} {y-24} {x-136} {y+lados} Z" '
                f'fill="{c}" {contorno}/>')
    if camada == "tras":
        if e == "coque":
            return (f'<circle cx="{x}" cy="{y-176}" r="58" fill="{c}" {contorno}/>'
                    f'<path d="M{x-30} {y-196} q30 -18 60 0" fill="none" stroke="{cl}" stroke-width="8" stroke-linecap="round"/>')
        if e == "rabo":
            return (f'<path d="M{x+100} {y-110} Q{x+210} {y-80} {x+190} {y+60} Q{x+180} {y+120} {x+150} {y+130} Q{x+170} {y+40} {x+120} {y-40} Z" fill="{c}" {contorno}/>'
                    f'<circle cx="{x+124}" cy="{y-104}" r="16" fill="{p.get("enfeite","#F29BB8")}" stroke="{OL}" stroke-width="4"/>')
        if e == "puffs":
            return "".join(f'<circle cx="{x+l*112}" cy="{y-142}" r="70" fill="{c}" {contorno}/>'
                           f'<circle cx="{x+l*100}" cy="{y-160}" r="22" fill="{cl}" opacity=".7"/>' for l in (-1, 1))
        if e == "cacheado":
            return "".join(f'<circle cx="{x+math.cos(a)*138:.0f}" cy="{y-30+math.sin(a)*130:.0f}" r="46" fill="{c}" {contorno}/>'
                           for a in [math.pi * (0.95 + i * 0.1) for i in range(12)])
        if e == "longo":    # cabelo comprido até os ombros, emoldurando o rosto (o meio fica escondido atrás do queixo)
            return (f'<path d="M{x-120} {y-120} Q{x-186} {y-20} {x-176} {y+130} Q{x-172} {y+196} {x-140} {y+214} Q{x-100} {y+222} {x-70} {y+150} '
                    f'L{x+70} {y+150} Q{x+100} {y+222} {x+140} {y+214} Q{x+172} {y+196} {x+176} {y+130} Q{x+186} {y-20} {x+120} {y-120} Z" fill="{c}" {contorno}/>'
                    f'<path d="M{x-152} {y+10} Q{x-160} {y+120} {x-136} {y+196} M{x+152} {y+10} Q{x+160} {y+120} {x+136} {y+196}" fill="none" stroke="{escura(c,0.75)}" stroke-width="6" stroke-linecap="round"/>')
        return ""
    if e == "lucas":
        return ""
    if e == "careca":   # só os lados, grisalho, topo careca com brilho
        return ("".join(f'<path d="M{x+l*140} {y+20} Q{x+l*150} {y-60} {x+l*108} {y-92} Q{x+l*118} {y-40} {x+l*110} {y+4} Z" fill="{c}" {contorno}/>' for l in (-1, 1))
                + f'<path d="M{x-60} {y-112} Q{x-20} {y-126} {x+20} {y-118}" fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" opacity=".5"/>')
    if e == "curto":
        return (capacete(-70) + f'<path d="M{x-40} {y-72} Q{x-10} {y-104} {x+40} {y-110}" fill="none" stroke="{escura(c,0.6)}" stroke-width="5" stroke-linecap="round"/>' + brilho)
    if e == "cachinho":
        s = capacete(-66, -10)
        s += "".join(f'<circle cx="{x+math.cos(a)*112:.0f}" cy="{y-46+math.sin(a)*104:.0f}" r="30" fill="{c}" {contorno}/>'
                     for a in [math.pi * (1.0 + i * 0.1) for i in range(11)])
        return s + "".join(f'<path d="M{x+dx} {y-118} q10 -12 20 0" fill="none" stroke="{escura(c,0.85)}" stroke-width="5" stroke-linecap="round"/>' for dx in (-70, -20, 30))
    if e == "curto-f":   # curtinho de senhora, ondulado
        s = capacete(-60, 30)
        s += "".join(f'<circle cx="{x+l*128}" cy="{y+6}" r="30" fill="{c}" {contorno}/>' for l in (-1, 1))
        return s + f'<path d="M{x-90} {y-90} q20 -20 40 0 q20 20 40 0 q20 -20 40 0" fill="none" stroke="{escura(c,0.85)}" stroke-width="6" stroke-linecap="round"/>'
    if e == "coque":
        s = capacete(-62)
        s += f'<path d="M{x} {y-160} L{x} {y-70}" stroke="{escura(c,0.85)}" stroke-width="5" stroke-linecap="round"/>'
        s += f'<path d="M{x-70} {y-128} Q{x-40} {y-150} {x-10} {y-146} M{x+20} {y-146} Q{x+60} {y-148} {x+84} {y-120}" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity=".6"/>'
        if p.get("enfeite"):
            s += "".join(f'<circle cx="{x+44+math.cos(a)*14:.0f}" cy="{y-196+math.sin(a)*14:.0f}" r="11" fill="{p["enfeite"]}" stroke="{OL}" stroke-width="3"/>' for a in [k*1.2566 for k in range(5)])
            s += f'<circle cx="{x+44}" cy="{y-196}" r="8" fill="#F7C948" stroke="{OL}" stroke-width="3"/>'
        return s
    if e == "longo":    # risca de lado, mecha caindo na testa
        return (capacete(-58, 40) + f'<path d="M{x+40} {y-166} Q{x-10} {y-100} {x-118} {y-40} Q{x-60} {y-110} {x+40} {y-166} Z" fill="{c}" {contorno}/>'
                + f'<path d="M{x+40} {y-166} Q{x+70} {y-130} {x+96} {y-86}" fill="none" stroke="{escura(c,0.7)}" stroke-width="5" stroke-linecap="round"/>' + brilho)
    if e == "franja":   # franja em mechas pontudas, meio bagunçada
        s = capacete(-44, 4)
        franja = (f'M{x-120} {y-50} L{x-96} {y-12} L{x-74} {y-52} L{x-44} {y-6} L{x-20} {y-50} L{x+10} {y-4} L{x+36} {y-48} L{x+66} {y-10} L{x+84} {y-52} L{x+110} {y-20} L{x+118} {y-60}')
        s += f'<path d="{franja} Q{x} {y-100} {x-120} {y-50} Z" fill="{c}"/>'
        s += f'<path d="{franja}" fill="none" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round" stroke-linecap="round"/>'
        return s + f'<path d="M{x-40} {y-150} q30 -20 70 -4 M{x+70} {y-150} q16 -6 30 6" fill="none" stroke="{cl}" stroke-width="8" stroke-linecap="round"/>'
    if e == "rabo":
        return capacete(-64) + f'<path d="M{x+20} {y-170} Q{x-30} {y-110} {x-100} {y-74}" fill="none" stroke="{escura(c,0.75)}" stroke-width="5" stroke-linecap="round"/>' + brilho
    if e == "puffs":
        return capacete(-64) + f'<path d="M{x} {y-176} L{x} {y-70}" stroke="{escura(c,0.6)}" stroke-width="5"/>'
    if e == "cacheado":
        return "".join(f'<circle cx="{x+math.cos(a)*118:.0f}" cy="{y-40+math.sin(a)*112:.0f}" r="40" fill="{c}" {contorno}/>'
                       for a in [math.pi * (1.02 + i * 0.096) for i in range(11)]) + \
               "".join(f'<circle cx="{x+math.cos(a)*112:.0f}" cy="{y-50+math.sin(a)*106:.0f}" r="12" fill="{cl}" opacity=".6"/>' for a in [math.pi * (1.1 + i * 0.2) for i in range(5)])
    return ""

def cabeca(p, expr):
    """mesma cabeça do Lucas (orelha, rosto, bochecha, olhos, nariz, boca) com o cabelo e os detalhes da pessoa"""
    x, y = HX, HY
    pele = p["pele"]; ps = escura(pele, 0.86)
    L.C = dict(L.C, pele=pele, pele_s=ps, cabelo=p["cabelo"] if p["estilo"] != "careca" else escura(p["cabelo"], 0.7),
               iris=p["iris"], iris_d=escura(p["iris"], 0.5))
    s = cabelo(p, "tras")
    s += "".join(f'<ellipse cx="{x+l*130}" cy="{y+16}" rx="30" ry="38" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
                 f'<path d="M{x+l*128} {y+2} q{l*14} 14 0 32" fill="none" stroke="{ps}" stroke-width="6" stroke-linecap="round"/>' for l in (-1, 1))
    s += (f'<path d="M{x-132} {y-10} Q{x-134} {y-128} {x} {y-130} Q{x+134} {y-128} {x+132} {y-10} '
          f'Q{x+128} {y+96} {x+56} {y+126} Q{x} {y+142} {x-56} {y+126} Q{x-128} {y+96} {x-132} {y-10} Z" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>')
    s += f'<path d="M{x+96} {y-60} Q{x+130} {y+10} {x+110} {y+84} Q{x+86} {y+116} {x+40} {y+130} Q{x+104} {y+96} {x+118} {y+10} Q{x+118} {y-30} {x+96} {y-60} Z" fill="{ps}" opacity=".3"/>'
    if p.get("barba"):
        s += (f'<path d="M{x-126} {y+30} Q{x-120} {y+110} {x-56} {y+130} Q{x} {y+150} {x+56} {y+130} Q{x+120} {y+110} {x+126} {y+30} '
              f'Q{x+100} {y+96} {x} {y+100} Q{x-100} {y+96} {x-126} {y+30} Z" fill="{p["cabelo"]}" opacity=".85" stroke="{OL}" stroke-width="4"/>')
    s += cabelo(p, "frente")
    if p.get("rugas"):
        s += (f'<path d="M{x-118} {y+36} q-6 12 0 22 M{x+118} {y+36} q6 12 0 22 M{x-40} {y-96} q40 -10 80 0" fill="none" stroke="{ps}" stroke-width="5" stroke-linecap="round"/>')
    s += "".join(f'<ellipse cx="{x+l*86}" cy="{y+72}" rx="26" ry="14" fill="{L.C["bochecha"]}" opacity=".35"/>' for l in (-1, 1))
    e = {"fechado": "sonhando", "emocionado": "neutro"}.get(expr, expr)
    olhos = L.olhos(e)
    s += olhos
    if p.get("cilios") and e not in ("feliz", "sonhando"):
        s += "".join(f'<path d="M{x+l*52+l*34} {y-6} l{l*14} -10 M{x+l*52+l*38} {y+6} l{l*14} -4" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>' for l in (-1, 1))
    s += f'<path d="M{x-6} {y+64} Q{x+2} {y+72} {x+10} {y+62}" fill="none" stroke="{ps}" stroke-width="6" stroke-linecap="round"/>'
    if p.get("bigode"):
        s += f'<path d="M{x-46} {y+92} Q{x-24} {y+66} {x} {y+82} Q{x+24} {y+66} {x+46} {y+92} Q{x+20} {y+86} {x} {y+92} Q{x-20} {y+86} {x-46} {y+92} Z" fill="{p["cabelo"]}" stroke="{OL}" stroke-width="4"/>'
    if expr == "emocionado":
        s += L.boca("alegre")
        s += "".join(f'<path d="M{x+l*52-30} {y+46} Q{x+l*52} {y+58} {x+l*52+30} {y+46}" fill="none" stroke="#BFE3FF" stroke-width="7" stroke-linecap="round"/>' for l in (-1, 1))
        tx = x - 70
        s += (f'<path d="M{tx} {y+62} q-14 30 0 40 q14 -10 0 -40 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
              f'<circle cx="{tx-3}" cy="{y+88}" r="4" fill="#FFFFFF"/>'
              f'<path d="M{tx-24} {y+76} l-12 -4 M{tx-22} {y+92} l-14 4" stroke="#FFE38A" stroke-width="4" stroke-linecap="round"/>')
    elif not p.get("bigode") or expr in ("feliz", "alegre", "surpreso"):
        s += L.boca(e)
    if p.get("oculos"):
        s += "".join(f'<circle cx="{x+l*52}" cy="{y+18}" r="50" fill="#FFFFFF" fill-opacity=".12" stroke="{OL}" stroke-width="7"/>' for l in (-1, 1))
        s += (f'<path d="M{x-4} {y+12} q4 -8 8 0" fill="none" stroke="{OL}" stroke-width="7"/>'
              f'<path d="M{x-28} {y-14} l-14 10 M{x+76} {y-14} l-14 10" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity=".7"/>')
    return s

# ---------------------------------------------------------------- corpo
def tenis(fx, fy, lado, cor, acento):
    k, d = 1.35, lado
    P = lambda a, b: f"{fx + a*k*d:.1f} {fy + b*k:.1f}"
    sola = escura(cor, 0.88) if cor != "#F7F4EE" else "#D9D4CA"
    return (f'<path d="M{P(-34, 30)} Q{P(-40, -8)} {P(-14, -14)} L{P(16, -14)} Q{P(34, -12)} {P(40, 4)} Q{P(62, 10)} {P(64, 28)} L{P(64, 34)} L{P(-34, 34)} Z" '
            f'fill="{cor}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
            f'<path d="M{P(36, 6)} Q{P(60, 12)} {P(62, 30)} L{P(38, 30)} Q{P(34, 16)} {P(36, 6)} Z" fill="{escura(cor, 0.92)}"/>'
            f'<path d="M{P(-30, 18)} Q{P(0, 4)} {P(30, 16)}" fill="none" stroke="{acento}" stroke-width="{7*k:.1f}" stroke-linecap="round"/>'
            f'<path d="M{P(-16, -12)} Q{P(0, -4)} {P(14, -12)}" fill="none" stroke="{OL}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M{P(-36, 32)} L{P(66, 32)} Q{P(68, 44)} {P(56, 44)} L{P(-28, 44)} Q{P(-38, 44)} {P(-36, 32)} Z" fill="{sola}" stroke="{OL}" stroke-width="{OW-1}" stroke-linejoin="round"/>')

def mao(x, y, cor, aberta=False, ang=90):
    s = ""
    if aberta:
        a = math.radians(ang)
        for kk in (-0.5, -0.17, 0.17, 0.5):
            s += gomo(x, y, x + math.cos(a + kk) * 46, y + math.sin(a + kk) * 46, 10, cor)
        s += gomo(x, y, x + math.cos(a - 1.3) * 34, y + math.sin(a - 1.3) * 34, 10, cor)
    return s + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="27" fill="{cor}" stroke="{OL}" stroke-width="{OW}"/>'

def braco(p, B, lado, a1, a2, aberta, top):
    ox, oy = CX + lado * (B["tw"] / 2 - 16), top + 52
    r1, r2 = math.radians(a1 * lado), math.radians((a1 + a2) * lado)
    ex, ey = ox + math.sin(r1) * B["b1"], oy + math.cos(r1) * B["b1"]
    hx, hy = ex + math.sin(r2) * B["b2"], ey + math.cos(r2) * B["b2"]
    longa = p["roupa"] in ("cardiga", "moletom")
    ante = p["camisa"] if longa else p["pele"]
    s = gomo(ex, ey, hx, hy, B["ra"] + (4 if longa else 0), ante)
    if longa:   # punho da manga
        s += f'<circle cx="{hx + (ex-hx)*0.16:.1f}" cy="{hy + (ey-hy)*0.16:.1f}" r="{B["ra"]+8}" fill="{escura(p["camisa"],0.9)}" stroke="{OL}" stroke-width="{OW}"/>'
    s += gomo(ox, oy, ex, ey, B["rm"], p["camisa"])
    s += mao(hx, hy, p["pele"], aberta, math.degrees(math.atan2(hy - ey, hx - ex)))
    return s, (hx, hy)

def braco_alvo(p, B, lado, tx, ty, top):
    ox, oy = CX + lado * (B["tw"] / 2 - 16), top + 52
    L1, L2 = B["b1"], B["b2"]
    dx, dy = tx - ox, ty - oy; d = min(math.hypot(dx, dy), L1 + L2 - 1)
    base = math.atan2(dy, dx); kk = math.acos((L1*L1 + d*d - L2*L2) / (2*L1*d))
    ang = base - kk * lado
    ex, ey = ox + math.cos(ang) * L1, oy + math.sin(ang) * L1
    return gomo(ex, ey, tx, ty, B["ra"], p["pele"]) + gomo(ox, oy, ex, ey, B["rm"], p["camisa"]) + mao(tx, ty, p["pele"]), (tx, ty)

def tronco(p, B, top):
    tw, th = B["tw"], B["th"]; c = p["camisa"]; cl, cs = clara(c, 0.4), escura(c, 0.86)
    s = (f'<rect x="{CX-tw/2}" y="{top}" width="{tw}" height="{th}" rx="{tw*0.34:.0f}" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M{CX+tw*0.34:.0f} {top+28} Q{CX+tw*0.47:.0f} {top+th*0.48:.0f} {CX+tw*0.36:.0f} {top+th-22}" stroke="{cs}" stroke-width="20" stroke-linecap="round" fill="none" opacity=".7"/>'
         f'<path d="M{CX-tw*0.37:.0f} {top+40} Q{CX-tw*0.43:.0f} {top+th*0.45:.0f} {CX-tw*0.38:.0f} {top+th*0.77:.0f}" stroke="{cl}" stroke-width="10" stroke-linecap="round" fill="none"/>')
    gola = f'<path d="M{CX-30} {top+8} Q{CX} {top+32} {CX+30} {top+8}" fill="{escura(p["pele"],0.86)}" stroke="{OL}" stroke-width="{OW-1}"/>'
    if p["roupa"] == "polo":
        s += gola + (f'<path d="M{CX-44} {top+2} L{CX-8} {top+30} L{CX-20} {top+50} L{CX-54} {top+20} Z M{CX+44} {top+2} L{CX+8} {top+30} L{CX+20} {top+50} L{CX+54} {top+20} Z" '
                     f'fill="{cl}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
                     + "".join(f'<circle cx="{CX}" cy="{top+44+i*24}" r="5" fill="{cs}"/>' for i in range(2)))
    elif p["roupa"] == "cardiga":
        s += (gola + f'<path d="M{CX-36} {top+10} L{CX} {top+70} L{CX+36} {top+10}" fill="none" stroke="{cs}" stroke-width="6" stroke-linejoin="round"/>'
              f'<path d="M{CX} {top+70} L{CX} {top+th-6}" stroke="{cs}" stroke-width="5"/>'
              + "".join(f'<circle cx="{CX+10}" cy="{top+96+i*48}" r="9" fill="#FFFFFF" stroke="{OL}" stroke-width="3"/>' for i in range(int((th-120)/48))))
    elif p["roupa"] == "moletom":   # capuz atrás do pescoço, cordinhas e bolso canguru
        s += (f'<path d="M{CX-70} {top+6} Q{CX} {top+52} {CX+70} {top+6} Q{CX+64} {top-14} {CX} {top-12} Q{CX-64} {top-14} {CX-70} {top+6} Z" fill="{cs}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
              + gola + "".join(f'<path d="M{CX+l*16} {top+30} L{CX+l*20} {top+96}" stroke="#E8E4DA" stroke-width="6" stroke-linecap="round"/>'
                               f'<circle cx="{CX+l*20}" cy="{top+100}" r="6" fill="#E8E4DA" stroke="{OL}" stroke-width="3"/>' for l in (-1, 1))
              + f'<path d="M{CX-tw*0.3:.0f} {top+th*0.62:.0f} L{CX+tw*0.3:.0f} {top+th*0.62:.0f} L{CX+tw*0.36:.0f} {top+th-28} L{CX-tw*0.36:.0f} {top+th-28} Z" fill="{cs}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
              + f'<path d="M{CX-tw/2+6} {top+th-30} L{CX+tw/2-6} {top+th-30}" stroke="{cs}" stroke-width="10" stroke-linecap="round"/>')
    else:
        s += gola + f'<path d="M{CX-34} {top+6} Q{CX} {top+40} {CX+34} {top+6}" fill="none" stroke="{cl}" stroke-width="5"/>'
    return s

def baixo(p, B, top, quadril, pa):
    """bermuda/calça/saia + pernas + tênis"""
    tw, c = B["tw"], p["calca"]; cl, cs = clara(c, 0.35), escura(c, 0.86)
    yb = top + B["th"] - 48          # cós
    pernas = ""
    for lado in (-1, 1):
        hx = CX + lado * 62
        a = math.radians(pa * lado)
        fx, fy = hx + math.sin(a) * B["perna"], quadril + math.cos(a) * B["perna"]
        cor_perna = c if p["baixo"] == "calca" else p["pele"]
        pernas += gomo(hx, quadril, fx, fy - 18, B["rp"] + (4 if p["baixo"] == "calca" else 0), cor_perna)
        if p["baixo"] == "calca":
            pernas += f'<ellipse cx="{fx:.1f}" cy="{fy-22:.1f}" rx="{B["rp"]+8}" ry="12" fill="{cs}" stroke="{OL}" stroke-width="4"/>'
        pernas += tenis(fx, fy, lado, p["tenis"], p["tenis_cor"])
    if p["baixo"] == "bermuda":
        pano = (f'<path d="M{CX-tw/2+2} {yb} L{CX+tw/2-2} {yb} L{CX+tw/2+16} {quadril+84} Q{CX+tw/2+16} {quadril+96} {CX+tw/2+4} {quadril+96} L{CX+16} {quadril+96} '
                f'L{CX} {quadril-60} L{CX-16} {quadril+96} L{CX-tw/2-4} {quadril+96} Q{CX-tw/2-16} {quadril+96} {CX-tw/2-16} {quadril+84} Z" '
                f'fill="{c}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                f'<path d="M{CX+tw/2-38} {yb+14} L{CX+tw/2-10} {quadril+84}" stroke="{cs}" stroke-width="16" stroke-linecap="round" opacity=".6"/>'
                f'<path d="M{CX-tw/2+20} {yb+24} L{CX-tw/2+6} {quadril+70}" stroke="{cl}" stroke-width="9" stroke-linecap="round"/>')
    elif p["baixo"] == "saia":
        pano = (f'<path d="M{CX-tw/2+4} {yb} L{CX+tw/2-4} {yb} L{CX+tw/2+46} {quadril+120} Q{CX} {quadril+150} {CX-tw/2-46} {quadril+120} Z" '
                f'fill="{c}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                f'<path d="M{CX+tw/2-30} {yb+16} L{CX+tw/2+20} {quadril+110}" stroke="{cs}" stroke-width="18" stroke-linecap="round" opacity=".6"/>'
                f'<path d="M{CX-tw/2+24} {yb+22} L{CX-tw/2-10} {quadril+100}" stroke="{cl}" stroke-width="9" stroke-linecap="round"/>')
    else:   # calça: só o quadril, as pernas são os gomos
        pano = (f'<path d="M{CX-tw/2+2} {yb} L{CX+tw/2-2} {yb} L{CX+tw/2-14} {quadril+30} Q{CX} {quadril+44} {CX-tw/2+14} {quadril+30} Z" '
                f'fill="{c}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
                f'<path d="M{CX-tw/2+6} {yb+12} L{CX+tw/2-6} {yb+12}" stroke="{cs}" stroke-width="5"/>')
    return pernas, pano

def sprite(nome, pose="parado", expr="neutro", corpo_extra=None):
    """devolve (svg_body, âncoras das mãos no sprite)"""
    p = ELENCO[nome]; B = CORPOS[p["corpo"]]
    bE, bD, pa, aberta = POSES[pose]
    top = 464; quadril = top + B["th"] + 96
    sola = quadril + B["perna"] + 59
    k = (B["altura"] + 8 - 302 * B["hk"]) / (sola - 452)
    pernas, pano = baixo(p, B, top, quadril, pa)
    pescoco = f'<rect x="{CX-36}" y="440" width="72" height="44" rx="18" fill="{escura(p["pele"],0.86)}" stroke="{OL}" stroke-width="{OW}"/>'
    corpo = pernas + pano + pescoco + tronco(p, B, top)
    if p["baixo"] == "saia":   # saia por cima do tronco
        corpo = pernas + pescoco + tronco(p, B, top) + pano
    bracoE, mE = braco(p, B, -1, *bE, aberta, top)
    if bD is None:   # mão no queixo (pensando)
        pesc = PE - (sola - 452) * k
        qy = pesc + 8 + (440 - 462) * B["hk"]
        bracoD, mD = braco_alvo(p, B, 1, CX + 22 / k, sola - (PE - qy) / k, top)
    else:
        bracoD, mD = braco(p, B, 1, *bD, aberta, top)
    enc = lambda g: f'<g transform="translate({CX} {PE}) scale({k:.4f}) translate({-CX} {-sola})">{g}</g>'
    pesc = PE - (sola - 452) * k
    cab = cabeca(p, expr)
    if pose == "triste":
        cab = f'<g transform="translate(0 10) rotate(-4 {HX} {HY+130})">{cab}</g>'
    cab = f'<g transform="translate({CX} {pesc+8:.1f}) scale({B["hk"]}) translate({-CX} -462)">{cab}</g>'
    sombra = f'<ellipse cx="{CX}" cy="{PE}" rx="{B["tw"]*0.84*k:.0f}" ry="16" fill="{OL}" opacity=".15"/>'
    if pose == "pensando":
        body = sombra + enc(corpo + bracoE) + cab + enc(bracoD)
    elif pose in ("acenando", "comemorando"):
        body = sombra + enc(corpo) + cab + enc(bracoE + bracoD)
    else:
        body = sombra + enc(corpo + bracoE + bracoD) + cab
    tela = lambda m: [round(CX + (m[0] - CX) * k, 1), round(PE - (sola - m[1]) * k, 1)]
    return body, {"e": tela(mE), "d": tela(mD)}

def svg(body, w=600, h=1100):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'

def pipoca(expr="feliz"):
    """o cachorro do Lucas no mesmo traço (contorno fino, gomos)"""
    c, cc, cs = "#E3A867", "#F3C996", "#C98A4E"
    return (f'<ellipse cx="300" cy="1050" rx="190" ry="16" fill="{OL}" opacity=".15"/>'
            + gomo(170, 840, 100, 720, 20, c)
            + gomo(200, 900, 196, 1010, 26, cs) + gomo(400, 900, 404, 1010, 26, cs)
            + f'<rect x="150" y="780" width="310" height="170" rx="85" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>'
            f'<path d="M190 800 Q300 770 420 800" fill="none" stroke="{cc}" stroke-width="14" stroke-linecap="round"/>'
            + gomo(250, 920, 246, 1020, 26, c) + gomo(350, 920, 354, 1020, 26, c)
            + "".join(f'<ellipse cx="{x}" cy="1030" rx="34" ry="20" fill="{cc}" stroke="{OL}" stroke-width="{OW}"/>' for x in (246, 354))
            + f'<path d="M296 836 Q350 860 404 836" fill="none" stroke="#E0614E" stroke-width="18" stroke-linecap="round"/>'
            f'<circle cx="350" cy="866" r="14" fill="#F7C948" stroke="{OL}" stroke-width="4"/>'
            # cabeça
            f'<path d="M290 660 Q250 600 300 560 L330 640 Z" fill="{cs}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
            f'<circle cx="400" cy="700" r="120" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>'
            f'<path d="M300 640 Q240 700 270 800 Q320 780 320 700 Z" fill="{cs}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
            f'<path d="M500 640 Q560 700 530 800 Q480 780 480 700 Z" fill="{cs}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
            f'<ellipse cx="400" cy="760" rx="70" ry="50" fill="{cc}" stroke="{OL}" stroke-width="{OW}"/>'
            + "".join(f'<circle cx="{x}" cy="690" r="30" fill="#fff" stroke="{OL}" stroke-width="{OW}"/><circle cx="{x+3}" cy="694" r="19" fill="#4A2E1C"/>'
                      f'<circle cx="{x+10}" cy="686" r="7" fill="#fff"/>' for x in (360, 440))
            + f'<ellipse cx="400" cy="738" rx="22" ry="15" fill="{OL}"/>'
            f'<path d="M370 770 Q400 800 430 770" fill="#E97C8A" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>')

# ---------------------------------------------------------------- gerar
SPRITES = {   # arquivo: (personagem, pose, expressão)
    "dona-cida/dona-cida-parado-feliz.svg": ("dona-cida", "parado", "feliz"),
    "dona-cida/dona-cida-parado-preocupado.svg": ("dona-cida", "parado", "preocupado"),
    "dona-cida/dona-cida-acenando-feliz.svg": ("dona-cida", "acenando", "feliz"),
    "dona-cida/dona-cida-triste-triste.svg": ("dona-cida", "triste", "triste"),
    "dona-cida/dona-cida-parado-emocionado.svg": ("dona-cida", "parado", "emocionado"),
    "dona-cida/dona-cida-parado-fechado.svg": ("dona-cida", "parado", "fechado"),
    "dona-cida/dona-cida-acenando-emocionado.svg": ("dona-cida", "acenando", "emocionado"),
}
POSES_FIG = {1: ("parado", "neutro"), 2: ("acenando", "feliz"), 3: ("parado", "surpreso"), 4: ("parado", "feliz"),
             5: ("triste", "triste"), 6: ("parado", "preocupado"), 7: ("comemorando", "feliz"), 8: ("parado", "neutro"), 9: ("parado", "feliz")}
for i, (pose, expr) in POSES_FIG.items():
    SPRITES[f"figurantes/figurante-{i:02d}.svg"] = (f"figurante-{i:02d}", pose, expr)
    SPRITES[f"figurantes/figurante-{i:02d}-fechado.svg"] = (f"figurante-{i:02d}", "parado", "fechado")
SPRITES["figurantes/figurante-02-comemorando.svg"] = ("figurante-02", "comemorando", "surpreso")

def gerar():
    anc = {}
    for d in ("dona-cida", "figurantes"):
        pasta = os.path.join(ASSETS, "personagens", d); os.makedirs(pasta, exist_ok=True)
        for f in os.listdir(pasta):
            os.remove(os.path.join(pasta, f))
    for arq, (nome, pose, expr) in SPRITES.items():
        body, m = sprite(nome, pose, expr)
        open(os.path.join(ASSETS, "personagens", arq), "w").write(svg(body))
        anc[arq] = m
    os.makedirs(os.path.join(ASSETS, "personagens", "pipoca"), exist_ok=True)
    open(os.path.join(ASSETS, "personagens", "pipoca", "pipoca.svg"), "w").write(svg(pipoca(), 700, 1100))
    json.dump(anc, open(os.path.join(ASSETS, "ancoras-elenco.json"), "w"), indent=1)
    return anc

if __name__ == "__main__":
    print(len(gerar()), "sprites")
