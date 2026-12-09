"""Desenhos do EP03 — "A cidade onde ninguém podia olhar para o céu" — no MESMO traço do elenco (importa elenco.py/lucas.py):
contorno fino #2C2F45, braços em gomo, mãos redondas, olhos grandes. Fantasia sombria: os cenários saem em tons frios
(azul-escuro, roxo, cinza) e a luz quente fica só nas janelas, na porta de casa e na lembrança da mãe.

- personagens/ep03/: o Lucas (narrador, com a camiseta amarela de sempre), o pai e a mãe, de corpo inteiro e de costas;
  olhar pra cima/pro lado, chorando, olhos fechados (o compositor troca pro "-fechado" pra piscar). Closes = o sprite
  inteiro bem grande (nunca cabeça solta); a âncora "rosto" diz onde fica o rosto em cada sprite.
- cenarios/ep03/: céu do entardecer, cidade em camadas, torre do sino, fachadas com janelas, rua deserta, prédio de 3 andares,
  sala, quarto (com a janela vazada pra ver lá fora), escada, janela de perto
- props/ep03/: sino, ponteiros, poste virado pra baixo, cortina, bilhete, cama/cobertor, mão no vidro, moldura de janela do céu
Âncoras das mãos: assets/ancoras-ep03.json
Rode: python3 ferramentas/ep03_assets.py"""
import os, math, json, importlib.util, random

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("elenco", os.path.join(AQUI, "elenco.py"))
E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
L = E.L
OL, OW = E.OL, E.OW
HX, HY = E.HX, E.HY
ASSETS = os.path.join(AQUI, "..", "assets")
gomo, clara, escura = L.gomo, L.clara, E.escura
ANC = {}

def salvar(rel, body, w, h, vb=None):
    arq = os.path.join(ASSETS, rel); os.makedirs(os.path.dirname(arq), exist_ok=True)
    vb = vb or f"0 0 {w} {h}"
    open(arq, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w}" height="{h}">{body}</svg>\n')

# ------------------------------------------------------------------ olhos com direção do olhar, choro e olhos fechados
OLHAR = {"": (0, 0), "cima": (0, -11), "lado": (11, 0), "lado-e": (-11, 0), "baixo": (0, 9), "cima-lado": (8, -9)}
_olhos0 = L.olhos

def olhos(expr):
    """expr = base[:olhar][+chorando]  — ex.: 'surpreso:cima', 'triste+chorando', 'fechado+chorando'"""
    chorando = expr.endswith("+chorando"); expr = expr.replace("+chorando", "")
    base, _, dir_ = expr.partition(":")
    dx, dy = OLHAR[dir_]
    if base in ("fechado", "sonhando"):
        s = _olhos0("sonhando")
    else:
        s = _olhos0(base)
        if dx or dy:   # move só a íris (círculos coloridos e brilhos), a esclera fica
            import re
            def mover(m):
                tag = m.group(0)
                if 'fill="#fff"' in tag and 'stroke="' + OL in tag:   # esclera
                    return tag
                return re.sub(r'cx="([\d.]+)" cy="([\d.]+)"', lambda q: f'cx="{float(q.group(1))+dx:.1f}" cy="{float(q.group(2))+dy:.1f}"', tag)
            s = re.sub(r'<circle [^>]*/>', mover, s)
    if chorando:   # lágrimas escorrendo dos dois olhos + olho molhado
        for l in (-1, 1):
            x, y = HX + l * 52, HY + 18
            s += (f'<path d="M{x-30} {y+30} Q{x} {y+44} {x+30} {y+30}" fill="none" stroke="#BFE3FF" stroke-width="7" stroke-linecap="round"/>'
                  f'<path d="M{x+l*-18} {y+40} Q{x+l*-26} {y+80} {x+l*-20} {y+118}" fill="none" stroke="#CFEAFF" stroke-width="9" stroke-linecap="round" opacity=".9"/>'
                  f'<path d="M{x+l*-20} {y+112} q-9 18 0 24 q9 -6 0 -24 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="3"/>')
    return s

_boca0 = L.boca
def boca(expr):
    base = expr.replace("+chorando", "").partition(":")[0]
    if base in ("fechado",):
        base = "sonhando"
    if "+chorando" in expr:   # boca tremida de choro
        x, y = HX, HY + 94
        return f'<path d="M{x-22} {y+10} q8 -10 15 -2 q7 -10 14 0 q8 -10 15 2" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    if base == "serio":
        x, y = HX, HY + 94
        return f'<path d="M{x-20} {y+4} L{x+20} {y+4}" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
    return _boca0(base)
L.olhos, L.boca = olhos, boca

CAB0 = E.cabeca
# elenco.cabeca troca algumas expressões; aqui a gente passa a expressão inteira pros olhos/boca
def cabeca(nome, expr):
    p = E.ELENCO[nome]
    base = expr.replace("+chorando", "").partition(":")[0]
    if base == "serio":
        expr_olho = expr.replace("serio", "preocupado")
    else:
        expr_olho = expr
    _cab = CAB0
    # elenco.cabeca chama L.olhos(e) e L.boca(e) com e = expr mapeada; "fechado" vira "sonhando" lá dentro
    s = _cab(p, "neutro")   # base pra pegar rosto/cabelo; depois substitui olhos e boca
    olho_neutro, boca_neutra = olhos("neutro"), _boca0("neutro")
    s = s.replace(olho_neutro, olhos(expr_olho), 1)
    if p.get("bigode") and base not in ("feliz", "alegre", "surpreso"):
        pass
    s = s.replace(boca_neutra, boca(expr if base != "serio" else "serio"), 1)
    if p.get("cilios") and base in ("fechado", "sonhando", "feliz"):   # tira os cílios abertos quando o olho fecha
        import re
        s = re.sub(r'<path d="M[\d.]+ [\d.]+ l-?14 -10 M[\d.]+ [\d.]+ l-?14 -4"[^>]*/>', '', s)
    return s

def cabeca_costas(p):
    """cabeça vista de trás: orelhas, nuca e cabelo (p = entrada do ELENCO ou as cores do Lucas)"""
    x, y = HX, HY; c = p["cabelo"]; pele = p["pele"]
    s = "".join(f'<ellipse cx="{x+l*130}" cy="{y+16}" rx="30" ry="38" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>' for l in (-1, 1))
    if p["estilo"] == "longo":
        s += E.cabelo(p, "tras")
    s += (f'<path d="M{x-132} {y-10} Q{x-134} {y-128} {x} {y-130} Q{x+134} {y-128} {x+132} {y-10} '
          f'Q{x+128} {y+96} {x+56} {y+126} Q{x} {y+142} {x-56} {y+126} Q{x-128} {y+96} {x-132} {y-10} Z" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>')
    base = 60 if p["estilo"] != "longo" else 150
    s += (f'<path d="M{x-138} {y+10} Q{x-150} {y-100} {x-90} {y-142} Q{x} {y-184} {x+90} {y-142} Q{x+150} {y-100} {x+138} {y+10} '
          f'Q{x+120} {y+base} {x+60} {y+base+24} Q{x} {y+base+34} {x-60} {y+base+24} Q{x-120} {y+base} {x-138} {y+10} Z" fill="{c}" stroke="{OL}" stroke-width="{OW}"/>')
    s += f'<path d="M{x-60} {y-120} Q{x} {y-150} {x+70} {y-124}" fill="none" stroke="{clara(c,.25)}" stroke-width="10" stroke-linecap="round"/>'
    s += "".join(f'<path d="M{x+dx} {y+base+10} q6 -26 -2 -50" fill="none" stroke="{escura(c,.7)}" stroke-width="5" stroke-linecap="round"/>' for dx in (-50, -10, 30, 64))
    return s

# poses novas (mesmo formato do Lucas: braço esq (a1, a2), braço dir, abertura das pernas, mão aberta)
E.POSES.update({
    "correndo": ((-38, -70), (40, -80), 14, False),
    "bracos-frente": ((150, 18), (150, 18), 3, True),
    "apontando-alto": ((10, -6), (35, 0), 3, True),
})
L.POSES["correndo"] = ((30, -115), (30, -115), 12, False)

def rosto_elenco(nome):
    """centro do rosto no sprite 600×1100 e a altura da cabeça (cabelo ao queixo) — o compositor usa pros closes"""
    p = E.ELENCO[nome]; B = E.CORPOS[p["corpo"]]
    top = 464; quadril = top + B["th"] + 96; sola = quadril + B["perna"] + 59
    k = (B["altura"] + 8 - 302 * B["hk"]) / (sola - 452); pesc = E.PE - (sola - 452) * k
    return [300, round(pesc + 8 + (HY + 18 - 462) * B["hk"], 1), round(324 * B["hk"], 1)]

def sprite(nome, pose, expr, costas=False, inclina=0):
    _cab = E.cabeca
    if costas:
        E.cabeca = lambda p, e: cabeca_costas(E.ELENCO[nome])
    else:
        E.cabeca = lambda p, e: (f'<g transform="rotate({inclina} {HX} {HY+120})">' if inclina else "<g>") + cabeca(nome, expr) + "</g>"
    try:
        body, m = E.sprite(nome, pose, "neutro")
    finally:
        E.cabeca = _cab
    if costas:   # de costas: o braço esquerdo dele fica do lado esquerdo da tela, as mãos trocam
        m = {"e": m["d"], "d": m["e"]}
        body = f'<g transform="translate(600 0) scale(-1 1)">{body}</g>'
    m["rosto"] = rosto_elenco(nome)
    return body, m

# ------------------------------------------------------------------ Lucas (o protagonista, com a roupa de sempre)
C_LUCAS = dict(L.C)    # cores originais (elenco.cabeca mexe em L.C quando desenha os outros)
LUCAS_ROSTO = [300, round(L.PESCOCO_Y + 8 + (HY + 18 - 462) * L.CABECA_K, 1), round(324 * L.CABECA_K, 1)]

def lucas_maos(pose):
    bE, bD, pa, ab = L.POSES[pose]; r = {}
    for lado, (a1, a2), k in ((-1, bE, "e"), (1, bD, "d")):
        ox, oy = L.CX + lado * 112, 516
        r1, r2 = math.radians(a1 * lado), math.radians((a1 + a2) * lado)
        ex, ey = ox + math.sin(r1) * 118, oy + math.cos(r1) * 118; hx, hy = ex + math.sin(r2) * 100, ey + math.cos(r2) * 100
        r[k] = [round(L.CX + (hx - L.CX) * L.CORPO_K, 1), round(1060 - (1060 - hy) * L.CORPO_K, 1)]
    return r

def lucas(pose, expr, inclina=0):
    L.C = dict(C_LUCAS); orig = L.cabeca
    if inclina:
        L.cabeca = lambda e: f'<g transform="rotate({inclina} {HX} {HY+120})">' + orig(e) + "</g>"
    try:
        body = L.lucas(pose, expr)
    finally:
        L.cabeca = orig
    return body, dict(lucas_maos(pose), rosto=LUCAS_ROSTO)

def lucas_costas():
    """o Lucas de costas: mesma camiseta amarela (sem o bolso, que é na frente), bermuda jeans e tênis"""
    L.C = dict(C_LUCAS); C = L.C; CX = L.CX
    bE, bD, pa, _ = L.POSES["parado"]
    bermuda, _, pescoco = L.corpo()
    tronco = (f'<rect x="{CX-128}" y="464" width="256" height="260" rx="86" fill="{C["camisa"]}" stroke="{OL}" stroke-width="{OW}"/>'
              f'<path d="M{CX-86} 492 Q{CX-120} 590 {CX-92} 702" stroke="{C["camisa_s"]}" stroke-width="20" stroke-linecap="round" fill="none" opacity=".7"/>'
              f'<path d="M{CX+94} 504 Q{CX+110} 580 {CX+98} 664" stroke="{C["camisa_l"]}" stroke-width="10" stroke-linecap="round" fill="none"/>'
              f'<path d="M{CX-40} 470 Q{CX} 486 {CX+40} 470" fill="none" stroke="{C["camisa_s"]}" stroke-width="6"/>')
    braco = L.braco(-1, *bE, False) + L.braco(1, *bD, False)
    enc = lambda g: f'<g transform="translate({CX} 1060) scale({L.CORPO_K}) translate({-CX} -1060)">{g}</g>'
    cab = cabeca_costas(dict(cabelo=C["cabelo"], pele=C["pele"], estilo="curto"))
    cab = f'<g transform="translate({CX} {L.PESCOCO_Y+8:.1f}) scale({L.CABECA_K}) translate({-CX} -462)">{cab}</g>'
    sombra = f'<ellipse cx="{CX}" cy="1050" rx="{215*L.CORPO_K:.0f}" ry="16" fill="{OL}" opacity=".15"/>'
    m = lucas_maos("parado"); m = {"e": m["d"], "d": m["e"], "rosto": LUCAS_ROSTO}
    return sombra + enc(L.perna(-1, pa) + L.perna(1, pa) + bermuda + pescoco + tronco + braco) + cab, m

LUCAS = {   # arquivo: (pose, expressão, inclinação da cabeça)
    "lucas-parado-neutro": ("parado", "neutro", 0), "lucas-parado-preocupado": ("parado", "preocupado:baixo", 0),
    "lucas-parado-surpreso": ("parado", "surpreso", 0), "lucas-parado-surpreso-lado": ("parado", "surpreso:lado", 0),
    "lucas-parado-lado": ("parado", "neutro:lado", 0), "lucas-parado-medo-lado": ("parado", "preocupado:lado-e", 0),
    "lucas-parado-triste": ("parado", "triste", 0), "lucas-parado-feliz": ("parado", "feliz", 0),
    "lucas-parado-cima": ("parado", "surpreso:cima", -7), "lucas-parado-medo-cima": ("parado", "preocupado:cima", -4),
    "lucas-parado-dormindo": ("parado", "fechado", 0), "lucas-correndo": ("correndo", "surpreso:lado", 0),
}

PERS = {   # arquivo: (personagem, pose, expressão, opções)
    "pai-costas": ("ep03-pai", "parado", "neutro", {"costas": True}),
    "mae-costas": ("ep03-mae", "parado", "neutro", {"costas": True}),
    "pai-parado-preocupado": ("ep03-pai", "parado", "preocupado:baixo", {}),
    "pai-parado-preocupado-cima": ("ep03-pai", "parado", "preocupado:cima", {}),
    "pai-parado-neutro": ("ep03-pai", "parado", "serio", {}),
    "pai-parado-cima": ("ep03-pai", "parado", "serio:cima", {"inclina": -4}),
    "pai-parado-fechado": ("ep03-pai", "parado", "fechado", {"inclina": -4}),
    "mae-parado-feliz": ("ep03-mae", "parado", "feliz", {}),
    "mae-acenando-alegre": ("ep03-mae", "acenando", "alegre", {}),
    "mae-parado-chorando": ("ep03-mae", "parado", "triste+chorando", {}),
    "mae-parado-chorando-baixo": ("ep03-mae", "parado", "triste:baixo+chorando", {}),
    "mae-apontando-chorando": ("ep03-mae", "apontando-alto", "triste:baixo+chorando", {}),
}
FECHADO = {  # expressão de olhos fechados pra piscar (mantém choro/inclinação)
    "triste+chorando": "fechado+chorando", "triste:baixo+chorando": "fechado+chorando",
}

def personagens():
    import shutil
    shutil.rmtree(os.path.join(ASSETS, "personagens", "ep03"), ignore_errors=True)
    n = 0
    for arq, (pose, expr, inc) in LUCAS.items():
        for suf, ex in (("", expr), ("-fechado", "fechado")):
            if suf and expr == "fechado": continue
            body, m = lucas(pose, ex, inc)
            salvar(f"personagens/ep03/{arq}{suf}.svg", body, 600, 1100); ANC[f"ep03/{arq}{suf}.svg"] = m; n += 1
    body, m = lucas_costas(); salvar("personagens/ep03/lucas-costas.svg", body, 600, 1100); ANC["ep03/lucas-costas.svg"] = m; n += 1
    for arq, (nome, pose, expr, op) in PERS.items():
        body, m = sprite(nome, pose, expr, **op)
        salvar(f"personagens/ep03/{arq}.svg", body, 600, 1100); ANC[f"ep03/{arq}.svg"] = m; n += 1
        if not op.get("costas") and expr != "fechado":
            fe = FECHADO.get(expr, "fechado")
            body, m = sprite(nome, pose, fe, **op)
            salvar(f"personagens/ep03/{arq}-fechado.svg", body, 600, 1100); ANC[f"ep03/{arq}-fechado.svg"] = m; n += 1
    # rosto dos figurantes (pros closes nas janelas do céu)
    for i in range(1, 10):
        ANC[f"figurantes/figurante-{i:02d}.svg"] = {"rosto": rosto_elenco(f"figurante-{i:02d}")}
    return n

# ------------------------------------------------------------------ props
def props():
    n = 0
    # sino de bronze (pendurado pelo topo: âncora em 50%, 6%)
    s = (f'<rect x="170" y="10" width="60" height="40" rx="12" fill="#5A4A3A" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M200 40 Q120 44 112 150 Q106 250 60 300 L340 300 Q294 250 288 150 Q280 44 200 40 Z" fill="#A9864A" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M150 80 Q130 160 120 260" fill="none" stroke="#D8B878" stroke-width="12" stroke-linecap="round" opacity=".8"/>'
         f'<path d="M262 90 Q276 170 296 270" fill="none" stroke="#7A5E32" stroke-width="16" stroke-linecap="round" opacity=".6"/>'
         f'<path d="M64 300 L336 300 Q350 300 346 316 L54 316 Q50 300 64 300 Z" fill="#8A6A3A" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M118 200 L282 200" stroke="#7A5E32" stroke-width="6"/>'
         f'<circle cx="200" cy="330" r="26" fill="#5A4A3A" stroke="{OL}" stroke-width="{OW}"/>')
    salvar("props/ep03/sino.svg", s, 400, 370); n += 1
    # ponteiros do relógio da torre (giram em torno do ponto (20, 220) / (16, 300))
    salvar("props/ep03/ponteiro-hora.svg", f'<path d="M20 230 L6 220 L14 60 L20 40 L26 60 L34 220 Z" fill="#1E2038" stroke="#E8DCC0" stroke-width="3"/><circle cx="20" cy="220" r="14" fill="#1E2038"/>', 40, 240); n += 1
    salvar("props/ep03/ponteiro-minuto.svg", f'<path d="M16 312 L6 300 L12 30 L16 10 L20 30 L26 300 Z" fill="#1E2038" stroke="#E8DCC0" stroke-width="3"/><circle cx="16" cy="300" r="12" fill="#1E2038"/>', 32, 320); n += 1
    # poste virado pra baixo (lâmpada em (300, 270) apontando pro chão)
    s = (f'<path d="M86 1600 L86 260 Q86 120 200 120 Q300 120 300 230" fill="none" stroke="{OL}" stroke-width="40" stroke-linecap="round"/>'
         f'<path d="M86 1600 L86 260 Q86 120 200 120 Q300 120 300 230" fill="none" stroke="#3E4560" stroke-width="30" stroke-linecap="round"/>'
         f'<path d="M76 1590 L76 280" stroke="#5A6380" stroke-width="8" stroke-linecap="round"/>'
         f'<path d="M40 1600 L132 1600 L120 1520 L52 1520 Z" fill="#2E3350" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M240 226 L360 226 L340 280 L260 280 Z" fill="#2E3350" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<ellipse cx="300" cy="282" rx="44" ry="12" fill="#FFE3A0" stroke="{OL}" stroke-width="4"/>')
    salvar("props/ep03/poste-baixo.svg", s, 420, 1620); n += 1
    # bilhete (papel dobrado e um pedaço de fita); o texto o compositor escreve à mão por cima
    s = (f'<path d="M20 30 L560 14 L576 380 L34 398 Z" fill="#EFE6CF" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M22 200 L572 190" stroke="#D8CBAA" stroke-width="4"/>'
         f'<path d="M560 14 L576 380 L548 382 L534 16 Z" fill="#D8CBAA" opacity=".7"/>'
         f'<rect x="230" y="-6" width="130" height="46" fill="#DCD6C2" opacity=".85" transform="rotate(-4 295 17)"/>')
    salvar("props/ep03/bilhete.svg", s, 600, 420, "0 -20 600 420"); n += 1
    # cama vista de lado: cabeceira + colchão + travesseiro; cobertor separado (fica por cima da cabeça do Lucas)
    s = (f'<rect x="20" y="60" width="60" height="420" rx="20" fill="#4A3E5E" stroke="{OL}" stroke-width="{OW}"/>'
         f'<rect x="60" y="300" width="1000" height="120" rx="30" fill="#5E668A" stroke="{OL}" stroke-width="{OW}"/>'
         f'<rect x="60" y="400" width="1000" height="80" rx="16" fill="#3E3554" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M90 250 Q100 210 200 214 Q330 220 340 260 Q344 300 300 306 L120 306 Q80 300 90 250 Z" fill="#C9CCE0" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M130 240 Q200 230 290 246" fill="none" stroke="#E8EAF4" stroke-width="10" stroke-linecap="round"/>')
    salvar("props/ep03/cama.svg", s, 1080, 500); n += 1
    s = (f'<path d="M300 250 Q420 200 620 214 Q900 230 1060 280 L1060 420 L290 420 Q250 330 300 250 Z" fill="#5B6FA6" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M300 250 Q420 200 620 214 Q900 230 1060 280" fill="none" stroke="#8C9CCB" stroke-width="12" stroke-linecap="round"/>'
         f'<path d="M520 230 Q560 320 540 410 M760 236 Q800 320 790 412" fill="none" stroke="#45588A" stroke-width="8" stroke-linecap="round"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="9" fill="#F2E6C8" opacity=".55"/>' for x, y in ((400, 300), (640, 280), (880, 300), (500, 370), (720, 360), (960, 360))))
    salvar("props/ep03/cobertor.svg", s, 1080, 500); n += 1
    # mão aberta encostada no vidro (palma de frente), no traço dos gomos
    pele = E.ELENCO["ep03-mae"]["pele"]
    s = ""
    for ang, comp in ((-112, 150), (-96, 168), (-80, 160), (-64, 136)):
        a = math.radians(ang); s += gomo(200, 260, 200 + math.cos(a) * comp, 260 + math.sin(a) * comp, 26, pele)
    s += gomo(150, 290, 60, 220, 27, pele)
    s += gomo(200, 330, 200, 470, 46, E.ELENCO["ep03-mae"]["pele"])
    s += f'<ellipse cx="200" cy="280" rx="92" ry="98" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
    s += f'<path d="M150 250 Q190 300 250 270" fill="none" stroke="{escura(pele,.86)}" stroke-width="6" stroke-linecap="round"/>'
    s += f'<rect x="140" y="440" width="120" height="60" rx="20" fill="{E.ELENCO["ep03-mae"]["camisa"]}" stroke="{OL}" stroke-width="{OW}"/>'
    salvar("props/ep03/mao-vidro.svg", s, 400, 500); n += 1
    # braço do Lucas puxando a cortina (manga amarela, antebraço de pele, mão redonda)
    c = C_LUCAS
    s = gomo(110, 262, 250, 192, 27, c["pele"]) + gomo(-10, 322, 90, 272, 40, c["camisa"])
    s += "".join(gomo(250, 190, 250 + math.cos(math.radians(a)) * 56, 190 + math.sin(math.radians(a)) * 56, 13, c["pele"]) for a in (-70, -40, -10, 20))
    s += f'<circle cx="250" cy="190" r="40" fill="{c["pele"]}" stroke="{OL}" stroke-width="{OW}"/>'
    salvar("props/ep03/mao-menino.svg", s, 360, 360); n += 1
    # moldura de janela do céu (vidro vazado: o compositor põe a pessoa e a luz atrás)
    s = (f'<path fill-rule="evenodd" d="M0 0 H420 V560 H0 Z M40 40 H380 V520 H40 Z" fill="#3A3458" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M206 40 V520 M40 270 H380" stroke="#3A3458" stroke-width="18"/>'
         f'<path d="M206 40 V520 M40 270 H380" stroke="{OL}" stroke-width="4" fill="none"/>'
         f'<path d="M10 10 H410" stroke="#5A5482" stroke-width="10" stroke-linecap="round"/>'
         f'<rect x="-20" y="556" width="460" height="34" rx="8" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>')
    salvar("props/ep03/janela-ceu.svg", s, 460, 600, "-20 -10 460 600"); n += 1
    return n

# ------------------------------------------------------------------ cenários (frios; a luz quente vem das janelas)
NOITE = dict(ceu1="#0E1024", ceu2="#1C1F45", roxo="#3A2E5E", parede="#3B4166", parede2="#2E3354", parede3="#454B74",
             telhado="#2A2440", telhado2="#3A3258", janela="#FFC873", janela2="#F7A85A", cortina="#6B3E52", chao="#262A44")
rnd = random.Random(7)

def janela_fechada(x, y, w, h, luz=True, cor_cort=None):
    """janela com cortina grossa fechada; luz quente vazando pelas bordas"""
    cor_cort = cor_cort or rnd.choice(["#6B3E52", "#4E3F6E", "#5A4A3A", "#3F5560"])
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{"#FFC873" if luz else "#1A1C30"}" stroke="{OL}" stroke-width="{OW}"/>'
    s += f'<rect x="{x+4}" y="{y+4}" width="{w-8}" height="{h-8}" fill="{cor_cort}"/>'
    for i in range(1, 5):
        xx = x + w * i / 5
        s += f'<path d="M{xx:.0f} {y+6} Q{xx+6:.0f} {y+h/2:.0f} {xx:.0f} {y+h-6}" fill="none" stroke="{escura(cor_cort,.75)}" stroke-width="5"/>'
    if luz:
        s += f'<path d="M{x+w/2:.0f} {y+6} L{x+w/2:.0f} {y+h-6}" stroke="#FFC873" stroke-width="3" opacity=".8"/>'
    s += f'<rect x="{x-8}" y="{y+h-4}" width="{w+16}" height="14" rx="4" fill="#2A2E48" stroke="{OL}" stroke-width="4"/>'
    return s

def casa(x, chao, w, h, cor, telhado, andares=2, seed=0, porta=True):
    r = random.Random(seed)
    s = f'<rect x="{x}" y="{chao-h}" width="{w}" height="{h}" fill="{cor}" stroke="{OL}" stroke-width="{OW}"/>'
    s += f'<rect x="{x+w-24}" y="{chao-h+6}" width="18" height="{h-12}" fill="{escura(cor,.85)}"/>'
    s += f'<path d="M{x-20} {chao-h} L{x+w/2} {chao-h-w*0.42:.0f} L{x+w+20} {chao-h} Z" fill="{telhado}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
    if r.random() < .6:
        cx = x + w * (0.25 + r.random() * .5)
        s += f'<rect x="{cx:.0f}" y="{chao-h-w*0.42:.0f}" width="34" height="{w*0.3:.0f}" fill="{escura(cor,.8)}" stroke="{OL}" stroke-width="4"/>'
    jh = (h - 120) / andares
    for a in range(andares):
        y = chao - h + 40 + a * jh
        nj = max(1, int(w / 150))
        for j in range(nj):
            jw = min(90, w / nj - 40); jx = x + (w / nj) * (j + .5) - jw / 2
            if porta and a == andares - 1 and j == nj // 2:
                continue
            s += janela_fechada(round(jx), round(y), round(jw), round(min(jh - 40, 120)), luz=r.random() < .75)
    if porta:
        px = x + w / 2 - 40
        s += f'<rect x="{px:.0f}" y="{chao-150}" width="80" height="150" rx="6" fill="#2A2238" stroke="{OL}" stroke-width="{OW}"/>'
        s += f'<circle cx="{px+64:.0f}" cy="{chao-74}" r="6" fill="#A9864A"/>'
    return s

def ceu_entardecer():
    s = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14132E"/><stop offset=".45" stop-color="#3A2E5E"/>'
         '<stop offset=".75" stop-color="#7A4A6E"/><stop offset=".92" stop-color="#C77A6A"/><stop offset="1" stop-color="#E8A070"/></linearGradient>'
         '<radialGradient id="sol" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFE0A8"/><stop offset=".4" stop-color="#F7A870" stop-opacity=".6"/><stop offset="1" stop-color="#F7A870" stop-opacity="0"/></radialGradient></defs>'
         '<rect width="1080" height="2400" fill="url(#g)"/><circle cx="700" cy="2330" r="300" fill="url(#sol)"/>')
    r = random.Random(3)
    for i in range(16):   # nuvens pesadas em faixas
        y = 300 + i * 130 + r.random() * 60; x = r.random() * 1080; w = 400 + r.random() * 500
        cor = ["#2A2650", "#3A2E5E", "#4E3A68", "#5E4470", "#7A5274"][min(4, i // 4)]
        s += f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w/2:.0f}" ry="{36+r.random()*30:.0f}" fill="{cor}" opacity=".85"/>'
        s += f'<ellipse cx="{x+60:.0f}" cy="{y-14:.0f}" rx="{w/3:.0f}" ry="{22+r.random()*16:.0f}" fill="{clara(cor,.12)}" opacity=".7"/>'
    return s

def cidade(camada, w=2160, h=1100, seed=1):
    """silhueta da cidade em camadas (fundo / meio / frente), chão em y=h; topo transparente"""
    r = random.Random(seed); s = ""
    if camada == "fundo":
        x = -40
        while x < w:
            cw = 120 + r.random() * 140; ch = 300 + r.random() * 360
            s += f'<rect x="{x:.0f}" y="{h-ch:.0f}" width="{cw:.0f}" height="{ch:.0f}" fill="#262446"/>'
            s += f'<path d="M{x-10:.0f} {h-ch:.0f} L{x+cw/2:.0f} {h-ch-cw*0.4:.0f} L{x+cw+10:.0f} {h-ch:.0f} Z" fill="#221F3E"/>'
            for j in range(int(ch / 90)):
                if r.random() < .45:
                    s += f'<rect x="{x+cw*.3:.0f}" y="{h-ch+40+j*90:.0f}" width="26" height="36" fill="#E8A060" opacity=".55"/>'
            x += cw + r.random() * 20
        return s
    if camada == "meio":
        x = -60
        while x < w:
            cw = 200 + r.random() * 120; ch = 380 + r.random() * 260
            cor = r.choice([NOITE["parede"], NOITE["parede2"], "#45406A", "#3A4A6A"])
            s += casa(round(x), h, round(cw), round(ch), cor, r.choice([NOITE["telhado"], NOITE["telhado2"]]), 2 if ch > 480 else 1, seed=r.randint(0, 999), porta=True)
            x += cw + 10 + r.random() * 30
        return s
    return s

def torre():
    """torre do sino com relógio (sem ponteiros: o compositor gira os ponteiros). Relógio em (540, 760) r=150; vão do sino em (540, 330)"""
    s = (f'<rect x="330" y="560" width="420" height="1500" fill="#4A4670" stroke="{OL}" stroke-width="{OW}"/>'
         f'<rect x="700" y="566" width="44" height="1490" fill="#3A3660"/>'
         + "".join(f'<path d="M330 {y} H750" stroke="#3E3A62" stroke-width="5"/>' for y in range(640, 2060, 80))
         + f'<path d="M300 140 L540 -160 L780 140 Z" fill="{NOITE["telhado"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<rect x="300" y="140" width="480" height="420" fill="#56527C" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M380 560 L380 260 Q380 180 540 180 Q700 180 700 260 L700 560 Z" fill="#14132A" stroke="{OL}" stroke-width="{OW}"/>'
         f'<rect x="290" y="540" width="500" height="40" fill="#3E3A62" stroke="{OL}" stroke-width="{OW}"/>'
         f'<circle cx="540" cy="760" r="170" fill="#3E3A62" stroke="{OL}" stroke-width="{OW}"/>'
         f'<circle cx="540" cy="760" r="150" fill="#E8DCC0" stroke="{OL}" stroke-width="{OW}"/>'
         f'<circle cx="540" cy="760" r="150" fill="#C9B88A" opacity=".25"/>')
    for i in range(12):
        a = math.radians(i * 30); x1, y1 = 540 + math.sin(a) * 128, 760 - math.cos(a) * 128; x2, y2 = 540 + math.sin(a) * 146, 760 - math.cos(a) * 146
        s += f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" stroke="#1E2038" stroke-width="{10 if i % 3 == 0 else 5}"/>'
    s += f'<rect x="440" y="1600" width="200" height="460" rx="90" fill="#2A2238" stroke="{OL}" stroke-width="{OW}"/>'
    return s

def fachadas():
    """fileira de 3 janelas grandes (de perto) pra animar as cortinas se fechando; vidro vazado em cada uma"""
    s = f'<rect width="1080" height="1920" fill="{NOITE["parede"]}"/>'
    s += "".join(f'<path d="M0 {y} H1080" stroke="#343A5E" stroke-width="6"/>' for y in range(60, 1920, 120))
    s += "".join(f'<path d="M{(x + (y // 120) % 2 * 90) % 1080} {y} v120" stroke="#343A5E" stroke-width="6"/>' for y in range(60, 1920, 120) for x in range(0, 1080, 180))
    for (x, y) in ((90, 250), (590, 250), (90, 1050), (590, 1050)):
        s += (f'<path fill-rule="evenodd" d="M{x-30} {y-30} h460 v640 h-460 Z M{x} {y} h400 v580 h-400 Z" fill="#5A5482" stroke="{OL}" stroke-width="{OW}"/>'
              f'<path d="M{x+200} {y} v580 M{x} {y+290} h400" stroke="#5A5482" stroke-width="16"/>'
              f'<rect x="{x-50}" y="{y+600}" width="500" height="40" rx="8" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>')
    return s

def rua():
    """rua deserta em perspectiva (ponto de fuga em 540, 980). Chão de pedras, calçadas, casas dos dois lados"""
    s = f'<rect width="1080" height="1920" fill="none"/>'
    # chão
    s += f'<path d="M-200 1920 L470 980 L610 980 L1280 1920 Z" fill="#2C3050" stroke="{OL}" stroke-width="{OW}"/>'
    s += f'<path d="M-600 1920 L380 980 L470 980 L-200 1920 Z M1280 1920 L610 980 L700 980 L1680 1920 Z" fill="#3A3F62" stroke="{OL}" stroke-width="{OW}"/>'
    for i in range(1, 16):   # fileiras de paralelepípedo
        t = (i / 16) ** 1.8; y = 980 + (1920 - 980) * t; xl = 470 + (-200 - 470) * t; xr = 610 + (1280 - 610) * t
        s += f'<path d="M{xl:.0f} {y:.0f} L{xr:.0f} {y:.0f}" stroke="#363B5E" stroke-width="{2+6*t:.0f}"/>'
    for i in range(-6, 7):
        s += f'<path d="M{540+i*14} 980 L{540+i*150} 1920" stroke="#363B5E" stroke-width="4"/>'
    # casas laterais em perspectiva
    for lado in (-1, 1):
        for k in range(5):
            t0, t1 = .05 + k * .2, .05 + (k + 1) * .2
            def P(t, alt):   # ponto na fachada: t = profundidade (0 longe → 1 perto), alt = altura em px no perto
                x = 540 + lado * (90 + (900 - 90) * t ** 1.6)
                base = 980 + (1700 - 980) * t ** 1.6
                return x, base - alt * (0.12 + 0.88 * t ** 1.6)
            a0, a1 = P(t0, 0), P(t1, 0); b0, b1 = P(t0, 900 + k * 40), P(t1, 900 + k * 40)
            cor = [NOITE["parede"], NOITE["parede2"], "#45406A", "#3A4A6A", "#4A4670"][(k + (lado > 0)) % 5]
            s += f'<path d="M{a0[0]:.0f} {a0[1]:.0f} L{a1[0]:.0f} {a1[1]:.0f} L{b1[0]:.0f} {b1[1]:.0f} L{b0[0]:.0f} {b0[1]:.0f} Z" fill="{cor}" stroke="{OL}" stroke-width="{OW}"/>'
            for fy in (.25, .6):   # duas janelas fechadas por casa
                for fx in (.3, .7):
                    q = [P(t0 + (t1 - t0) * (fx + dx), (900 + k * 40) * (fy + dy)) for dx, dy in ((-.1, 0), (.1, 0), (.1, .2), (-.1, .2))]
                    pts = " ".join(f"{x:.0f},{y:.0f}" for x, y in q)
                    s += f'<polygon points="{pts}" fill="{rnd.choice(["#6B3E52", "#4E3F6E", "#5A4A3A"])}" stroke="{OL}" stroke-width="3"/>'
                    c = [(q[0][0] + q[1][0]) / 2, (q[0][1] + q[1][1]) / 2, (q[2][0] + q[3][0]) / 2, (q[2][1] + q[3][1]) / 2]
                    s += f'<line x1="{c[0]:.0f}" y1="{c[1]:.0f}" x2="{c[2]:.0f}" y2="{c[3]:.0f}" stroke="#FFC873" stroke-width="2" opacity=".7"/>'
            d = [P(t0 + (t1 - t0) * fx, alt) for fx, alt in ((.45, 0), (.6, 0), (.6, 220), (.45, 220))]
            s += f'<polygon points="{" ".join(f"{x:.0f},{y:.0f}" for x, y in d)}" fill="#221C30" stroke="{OL}" stroke-width="3"/>'
    return s

def predio():
    """sobrado estreito de 3 andares (1080×3000). Janela do quarto (3º andar) em (540, 700) 300×380; porta de casa em (540, 2620)"""
    s = f'<rect x="140" y="260" width="800" height="2560" fill="{NOITE["parede3"]}" stroke="{OL}" stroke-width="{OW}"/>'
    s += f'<rect x="880" y="266" width="54" height="2548" fill="#3A4068"/>'
    s += "".join(f'<path d="M140 {y} H940" stroke="#3E4468" stroke-width="5"/>' for y in range(340, 2820, 90))
    s += f'<path d="M100 260 L540 40 L980 260 Z" fill="{NOITE["telhado"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
    s += f'<rect x="100" y="1040" width="880" height="30" fill="#353A5E" stroke="{OL}" stroke-width="{OW}"/><rect x="100" y="1840" width="880" height="30" fill="#353A5E" stroke="{OL}" stroke-width="{OW}"/>'
    # 3º andar: a janela do quarto (vidro vazado), as outras com cortina
    s += (f'<path fill-rule="evenodd" d="M370 490 h340 v420 h-340 Z M390 510 h300 v380 h-300 Z" fill="#5A5482" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="350" y="900" width="380" height="30" rx="6" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>')
    for y in (1300, 2080):
        for x in (230, 640):
            s += janela_fechada(x, y, 210, 300, luz=(x, y) != (640, 2080))
    s += janela_fechada(230, 560, 120, 260, luz=False) + janela_fechada(730, 560, 120, 260, luz=False)
    # porta de casa (o vão é vazado pra luz de dentro aparecer)
    s += (f'<path fill-rule="evenodd" d="M420 2420 h240 v400 h-240 Z M450 2450 h180 v370 h-180 Z" fill="#3A3054" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="400" y="2400" width="280" height="30" rx="6" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="380" y="2820" width="320" height="40" fill="#3A3F62" stroke="{OL}" stroke-width="{OW}"/>')
    s += f'<rect x="-200" y="2860" width="1480" height="200" fill="#2C3050" stroke="{OL}" stroke-width="{OW}"/>'
    return s

def sala():
    """sala de casa à noite, abajur aceso (luz quente fraca), cortina grossa fechada"""
    s = f'<rect width="1080" height="1920" fill="#2E3354"/>'
    s += f'<rect y="1400" width="1080" height="520" fill="#3A2E44"/>' + "".join(f'<path d="M0 {y} H1080" stroke="#33283C" stroke-width="4"/>' for y in range(1440, 1920, 60))
    s += f'<rect y="1380" width="1080" height="30" fill="#2A2238" stroke="{OL}" stroke-width="{OW}"/>'
    s += "".join(f'<path d="M{x} 0 V1380" stroke="#343A5E" stroke-width="18"/>' for x in range(60, 1080, 140))
    # janela com cortina fechada
    s += f'<rect x="580" y="300" width="400" height="760" fill="#1A1C30" stroke="{OL}" stroke-width="{OW}"/>'
    for i in range(7):
        x = 580 + i * 58
        s += f'<path d="M{x} 290 Q{x+30} 700 {x+6} 1080 L{x+64} 1080 Q{x+80} 700 {x+58} 290 Z" fill="{["#6B3E52", "#5E3548"][i % 2]}" stroke="{OL}" stroke-width="3"/>'
    s += f'<rect x="560" y="270" width="440" height="34" rx="10" fill="#4A3A2E" stroke="{OL}" stroke-width="{OW}"/>'
    # quadro na parede (foto de família: os três, desenhados simples)
    s += f'<rect x="120" y="420" width="300" height="240" fill="#6A5038" stroke="{OL}" stroke-width="{OW}"/><rect x="140" y="440" width="260" height="200" fill="#E8D4B0"/>'
    for (x, cor, h) in ((200, "#5E7A78", 150), (270, "#D98C8C", 140), (340, "#5B6FA6", 100)):
        s += f'<circle cx="{x}" cy="{640-h}" r="24" fill="#EBC0A0" stroke="{OL}" stroke-width="3"/><rect x="{x-26}" y="{640-h+20}" width="52" height="{h-20}" rx="18" fill="{cor}" stroke="{OL}" stroke-width="3"/>'
    # abajur + mesinha
    s += (f'<rect x="80" y="1180" width="260" height="30" rx="8" fill="#4A3A2E" stroke="{OL}" stroke-width="{OW}"/><rect x="110" y="1210" width="24" height="190" fill="#4A3A2E" stroke="{OL}" stroke-width="4"/>'
          f'<rect x="286" y="1210" width="24" height="190" fill="#4A3A2E" stroke="{OL}" stroke-width="4"/>'
          f'<rect x="196" y="1020" width="18" height="160" fill="#8A7A5A" stroke="{OL}" stroke-width="4"/>'
          f'<path d="M130 1030 L280 1030 L250 900 L160 900 Z" fill="#F2C98A" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>')
    # sofá
    s += (f'<rect x="380" y="1160" width="660" height="260" rx="60" fill="#4E4570" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="360" y="1260" width="700" height="180" rx="50" fill="#5A5180" stroke="{OL}" stroke-width="{OW}"/>')
    return s

def quarto():
    """quarto do Lucas no escuro; janela grande à direita com o vidro vazado (x 600–960, y 360–980)"""
    s = f'<path fill-rule="evenodd" d="M0 0 H1080 V1920 H0 Z M600 360 H960 V980 H600 Z" fill="#262A4A"/>'
    s += "".join(f'<path d="M{x} 0 V1440" stroke="#2C3052" stroke-width="22"/>' for x in range(40, 600, 110))
    s += f'<rect y="1440" width="1080" height="480" fill="#1E2038"/>' + "".join(f'<path d="M0 {y} H1080" stroke="#24263F" stroke-width="5"/>' for y in range(1480, 1920, 70))
    s += f'<rect y="1424" width="1080" height="24" fill="#191A30" stroke="{OL}" stroke-width="{OW}"/>'
    s += (f'<path fill-rule="evenodd" d="M570 330 H990 V1010 H570 Z M600 360 H960 V980 H600 Z" fill="#3A3458" stroke="{OL}" stroke-width="{OW}"/>'
          f'<path d="M780 360 V980 M600 670 H960" stroke="#3A3458" stroke-width="16"/>'
          f'<rect x="550" y="1000" width="460" height="36" rx="8" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="540" y="290" width="480" height="26" rx="10" fill="#3A2E2A" stroke="{OL}" stroke-width="{OW}"/>')
    # prateleira com brinquedos e foto da mãe
    s += (f'<rect x="60" y="560" width="380" height="22" rx="6" fill="#3A2E2A" stroke="{OL}" stroke-width="{OW}"/>'
          f'<rect x="90" y="440" width="100" height="120" fill="#4A3A2E" stroke="{OL}" stroke-width="4"/><rect x="104" y="454" width="72" height="92" fill="#8A7A6A"/>'
          f'<circle cx="140" cy="492" r="18" fill="#EBC0A0" stroke="{OL}" stroke-width="3"/><path d="M118 474 Q140 450 162 474 L166 530 L114 530 Z" fill="#4A2E22" opacity=".9"/><circle cx="140" cy="494" r="16" fill="#EBC0A0"/>'
          f'<rect x="230" y="490" width="70" height="70" rx="8" fill="#5E4470" stroke="{OL}" stroke-width="4"/><circle cx="360" cy="528" r="32" fill="#4E6FA8" stroke="{OL}" stroke-width="4"/>')
    return s

def escada():
    """escada interna descendo (vista de cima, em diagonal), 1080×2600; a câmera desce junto"""
    s = f'<rect width="1080" height="2600" fill="#24284A"/>'
    s += "".join(f'<path d="M{x} 0 V2600" stroke="#2A2E52" stroke-width="20"/>' for x in range(30, 1080, 120))
    for i in range(26):
        y = 60 + i * 96; x = 120 + i * 18
        s += f'<path d="M{x} {y} H{x+760} L{x+778} {y+96} H{x+18} Z" fill="{["#4A3E5E", "#3E3454"][i % 2]}" stroke="{OL}" stroke-width="{OW}"/>'
        s += f'<path d="M{x} {y} H{x+760}" stroke="#6A5E86" stroke-width="8"/>'
    s += f'<path d="M80 0 L560 2600" stroke="{OL}" stroke-width="30"/><path d="M80 0 L560 2600" stroke="#5A4A3A" stroke-width="20"/>'
    for i in range(0, 26, 2):
        y = 60 + i * 96; x = 80 + (560 - 80) * y / 2600
        s += f'<path d="M{x:.0f} {y} v-140" stroke="#5A4A3A" stroke-width="10"/>'
    return s

def janela_perto():
    """a janela do quarto bem de perto, de dentro: moldura com vidro vazado (x 140–940, y 260–1540)"""
    s = (f'<path fill-rule="evenodd" d="M0 0 H1080 V1920 H0 Z M140 260 H940 V1540 H140 Z" fill="#262A4A"/>'
         f'<path fill-rule="evenodd" d="M90 210 H990 V1590 H90 Z M140 260 H940 V1540 H140 Z" fill="#3A3458" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M540 260 V1540" stroke="#3A3458" stroke-width="30"/><path d="M540 260 V1540" stroke="{OL}" stroke-width="4"/>'
         f'<rect x="60" y="1580" width="960" height="70" rx="12" fill="#2E2948" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M110 230 H970" stroke="#5A5482" stroke-width="12" stroke-linecap="round"/>')
    return s

def cenarios():
    n = 0
    salvar("cenarios/ep03/ceu-entardecer.svg", ceu_entardecer(), 1080, 2400); n += 1
    for c in ("fundo", "meio"):
        salvar(f"cenarios/ep03/cidade-{c}.svg", cidade(c, seed={"fundo": 4, "meio": 9}[c]), 2160, 1100); n += 1
    salvar("cenarios/ep03/torre.svg", torre(), 1080, 2260, "0 -200 1080 2260"); n += 1
    salvar("cenarios/ep03/fachadas.svg", fachadas(), 1080, 1920); n += 1
    salvar("cenarios/ep03/rua.svg", rua(), 1080, 1920); n += 1
    salvar("cenarios/ep03/predio.svg", predio(), 1080, 3060); n += 1
    salvar("cenarios/ep03/sala.svg", sala(), 1080, 1920); n += 1
    salvar("cenarios/ep03/quarto.svg", quarto(), 1080, 1920); n += 1
    salvar("cenarios/ep03/escada.svg", escada(), 1080, 2600); n += 1
    salvar("cenarios/ep03/janela-perto.svg", janela_perto(), 1080, 1920); n += 1
    return n

if __name__ == "__main__":
    n = personagens() + props() + cenarios()
    json.dump(ANC, open(os.path.join(ASSETS, "ancoras-ep03.json"), "w"), indent=1)
    lista = sorted(os.path.relpath(os.path.join(d, f), ASSETS) for pasta in ("personagens/ep03", "cenarios/ep03", "props/ep03")
                   for d, _, fs in os.walk(os.path.join(ASSETS, pasta)) for f in fs if f.endswith(".svg"))
    json.dump(lista, open(os.path.join(ASSETS, "ep03-arquivos.json"), "w"), indent=0)
    print(n, "desenhos")
