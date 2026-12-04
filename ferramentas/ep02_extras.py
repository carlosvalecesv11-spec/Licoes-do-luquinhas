"""Desenhos que faltavam pro vídeo animado do EP02, no MESMO traço (importa lucas.py, elenco.py e ep02_assets.py):
- Lucas: sorvete (tomando / surpreso sem o sorvete), piscadinha e olhos fechados pra piscar
- elenco: Dona Cida surpresa e de olhos fechados preocupada, figurantes com outras expressões/poses
- props: sorvete, sorvete caído, "!", balão de fala com coração, folha seca, gato do telhado, xícara, lágrima
- cenas em camadas pra animar: bebê (corpo + bracinho), braço da Dona Cida, cozinha sem a mesa + mesa na frente,
  sala de aula + carteiras na frente
Âncoras das mãos dos sprites novos: assets/ancoras-ep02-extras.json
Rode: python3 ferramentas/ep02_extras.py"""
import os, math, json, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("ep02_assets", os.path.join(AQUI, "ep02_assets.py"))
X = importlib.util.module_from_spec(spec); spec.loader.exec_module(X)
L, E, G, P = X.L, X.E, X.G, X.P
OL, OW, W, H = X.OL, X.OW, X.W, X.H
esc, tubo, svg, salvar = X.esc, X.tubo, X.svg, X.salvar
ANC = {}

# ------------------------------------------------------------------ olhos fechados / piscadinha
def _patch(mod):
    """ensina olhos()/boca() a desenhar '<expr>-fechado' (piscar) e 'piscadinha' (um olho só)"""
    if getattr(mod, "_ep02", False):
        return
    olhos0, boca0 = mod.olhos, mod.boca
    def tampa(l):
        x, y = mod.HX + l * 52, mod.HY + 18
        return (f'<circle cx="{x}" cy="{y}" r="50" fill="{mod.C["pele"]}"/>'
                f'<path d="M{x-30} {y+4} Q{x} {y+20} {x+30} {y+4}" fill="none" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>')
    def piscada(l):
        x, y = mod.HX + l * 52, mod.HY + 18
        return (f'<circle cx="{x}" cy="{y}" r="50" fill="{mod.C["pele"]}"/>'
                f'<path d="M{x-30} {y+8} Q{x} {y-22} {x+30} {y+8}" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>')
    def olhos(expr):
        if expr.endswith("-fechado"):
            base = expr[:-8]
            s = olhos0(base)
            # cobre os olhos abertos e desenha a pálpebra fechada (sobrancelha continua)
            return s + tampa(-1) + tampa(1)
        if expr == "piscadinha":
            return olhos0("alegre") + piscada(1)
        return olhos0(expr)
    def boca(expr):
        if expr.endswith("-fechado"):
            return boca0(expr[:-8])
        if expr == "piscadinha":
            return boca0("feliz")
        return boca0(expr)
    mod.olhos, mod.boca, mod._ep02 = olhos, boca, True

_patch(L)
_patch(E.L)

# ------------------------------------------------------------------ Lucas
SORVETE = dict(casc="#E8B56A", casc_s="#C98F45", bola="#F29BB8", bola_l="#F7C1D3", bola2="#8EE3C8")

def sorvete(x, y, k=1.0, rot=0):
    """casquinha com a ponta em (x, y), bolas pra cima"""
    s = (f'<path d="M{-34} {-120} L{34} {-120} L0 0 Z" fill="{SORVETE["casc"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M-24 -96 L14 -20 M-4 -112 L24 -60 M24 -96 L-14 -20 M4 -112 L-24 -60" stroke="{SORVETE["casc_s"]}" stroke-width="4"/>'
         f'<circle cx="0" cy="-150" r="44" fill="{SORVETE["bola2"]}" stroke="{OL}" stroke-width="{OW}"/>'
         f'<circle cx="2" cy="-208" r="40" fill="{SORVETE["bola"]}" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M-40 -136 q6 20 14 4 q8 22 16 2 q10 20 18 0 q8 16 16 -2" fill="{SORVETE["bola2"]}" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
         f'<ellipse cx="-14" cy="-222" rx="10" ry="14" fill="{SORVETE["bola_l"]}" transform="rotate(-25 -14 -222)"/>'
         f'<ellipse cx="-16" cy="-164" rx="9" ry="12" fill="#FFFFFF" opacity=".55"/>'
         f'<path d="M-8 -250 q8 -18 16 -4" fill="none" stroke="{esc(SORVETE["bola"],0.8)}" stroke-width="6" stroke-linecap="round"/>')
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({k})">{s}</g>'

def lucas_sorvete(expr, com_sorvete=True):
    """Lucas com o braço direito dobrado segurando a casquinha perto da boca"""
    bE = L.POSES["parado"][0]
    bermuda, tronco, pescoco = L.corpo()
    sombra = f'<ellipse cx="{L.CX}" cy="1050" rx="{215*L.CORPO_K:.0f}" ry="16" fill="{OL}" opacity=".15"/>'
    cab = f'<g transform="translate({L.CX} {L.PESCOCO_Y+8:.1f}) scale({L.CABECA_K}) translate({-L.CX} -462)">{L.cabeca(expr)}</g>'
    bracoE = L.braco(-1, *bE, False)
    tela = (L.CX + 122, 650)                         # mão na tela (sprite 600×1100)
    corpo_k = L.CORPO_K
    alvo = (L.CX + (tela[0] - L.CX) / corpo_k, 1060 - (1060 - tela[1]) / corpo_k)
    bracoD = L.braco_alvo(1, *alvo)
    enc = lambda g: f'<g transform="translate({L.CX} 1060) scale({corpo_k}) translate({-L.CX} -1060)">{g}</g>'
    base = L.perna(-1, 3) + L.perna(1, 3) + bermuda + pescoco + tronco
    casq = sorvete(tela[0] - 6, tela[1] + 10, 0.85, -14) if com_sorvete else ""
    mao_frente = f'<circle cx="{tela[0]}" cy="{tela[1]}" r="{27*corpo_k:.1f}" fill="{L.C["pele"]}" stroke="{OL}" stroke-width="{OW}"/>'
    corpo = sombra + enc(base + bracoE) + cab + enc(bracoD) + casq + (mao_frente if com_sorvete else "")
    ANC[f"lucas/lucas-sorvete-{expr}.svg"] = {"e": [197.3, 798.3], "d": [round(tela[0], 1), round(tela[1], 1)]}
    return corpo

def lucas_sprites():
    feitos = []
    js = open(os.path.join(AQUI, "..", "compositor", "ancoras.js")).read()
    base = json.loads(js.split("=", 1)[1].strip().rstrip(";"))
    for pose, expr in [("parado", "neutro-fechado"), ("parado", "surpreso-fechado"), ("parado", "preocupado-fechado"),
                       ("pensando", "preocupado-fechado"), ("parado", "piscadinha"),
                       ("parado", "alegre"), ("parado", "alegre-fechado"), ("acenando", "alegre"), ("acenando", "alegre-fechado")]:
        nome = f"lucas/lucas-{pose}-{expr}.svg"
        feitos.append(salvar("personagens/" + nome, L.svg(L.lucas(pose, expr))))
        ANC[nome] = next((v for k, v in base.items() if k.startswith(f"lucas/lucas-{pose}-")), {"e": [197.3, 798.3], "d": [402.7, 798.3]})
    feitos.append(salvar("personagens/lucas/lucas-sorvete-feliz.svg", L.svg(lucas_sorvete("feliz"))))
    feitos.append(salvar("personagens/lucas/lucas-sorvete-neutro.svg", L.svg(lucas_sorvete("neutro"))))
    feitos.append(salvar("personagens/lucas/lucas-sorvete-neutro-fechado.svg", L.svg(lucas_sorvete("neutro-fechado"))))
    feitos.append(salvar("personagens/lucas/lucas-sorvete-surpreso.svg", L.svg(lucas_sorvete("surpreso", False))))
    return feitos

# ------------------------------------------------------------------ elenco (Dona Cida e figurantes)
EXTRAS_ELENCO = {
    "dona-cida/dona-cida-parado-surpreso.svg": ("dona-cida", "parado", "surpreso"),
    "dona-cida/dona-cida-parado-preocupado-fechado.svg": ("dona-cida", "parado", "preocupado-fechado"),
    "dona-cida/dona-cida-triste-triste-fechado.svg": ("dona-cida", "triste", "triste-fechado"),
    "dona-cida/dona-cida-parado-emocionado-fechado.svg": ("dona-cida", "parado", "fechado"),
    "dona-cida/dona-cida-acenando-feliz-fechado.svg": ("dona-cida", "acenando", "feliz"),
    "figurantes/figurante-01-parado-feliz.svg": ("figurante-01", "parado", "feliz"),
    "figurantes/figurante-03-parado-feliz.svg": ("figurante-03", "parado", "feliz"),
    "figurantes/figurante-08-parado-feliz.svg": ("figurante-08", "parado", "feliz"),
    "figurantes/figurante-04-parado-surpreso.svg": ("figurante-04", "parado", "surpreso"),
    "figurantes/figurante-04-parado-neutro.svg": ("figurante-04", "parado", "neutro"),
    "figurantes/figurante-09-parado-surpreso.svg": ("figurante-09", "parado", "surpreso"),
    "figurantes/figurante-06-parado-feliz.svg": ("figurante-06", "parado", "feliz"),
    "figurantes/figurante-06-parado-surpreso.svg": ("figurante-06", "parado", "surpreso"),
    "figurantes/figurante-07-parado-feliz.svg": ("figurante-07", "parado", "feliz"),
    "figurantes/figurante-07-parado-surpreso.svg": ("figurante-07", "parado", "surpreso"),
    "figurantes/figurante-01-comemorando-feliz.svg": ("figurante-01", "comemorando", "feliz"),
    "figurantes/figurante-04-comemorando-feliz.svg": ("figurante-04", "comemorando", "feliz"),
    "figurantes/figurante-08-comemorando-feliz.svg": ("figurante-08", "comemorando", "feliz"),
    "figurantes/figurante-06-comemorando-feliz.svg": ("figurante-06", "comemorando", "feliz"),
    "figurantes/figurante-09-comemorando-feliz.svg": ("figurante-09", "comemorando", "feliz"),
    "figurantes/figurante-03-acenando-feliz.svg": ("figurante-03", "acenando", "feliz"),
    "figurantes/figurante-05-parado-feliz.svg": ("figurante-05", "parado", "feliz"),
    "figurantes/figurante-02-parado-feliz.svg": ("figurante-02", "parado", "feliz"),
}

def elenco_sprites():
    feitos = []
    for arq, (nome, pose, expr) in EXTRAS_ELENCO.items():
        body, m = E.sprite(nome, pose, expr)
        feitos.append(salvar("personagens/" + arq, E.svg(body)))
        ANC[arq] = m
    return feitos

# ------------------------------------------------------------------ props
def prop_sorvete():
    return svg(sorvete(100, 290, 1.0), 200, 300)

def prop_sorvete_caido():
    b = (f'<path d="M30 120 Q20 80 70 76 Q90 40 140 60 Q190 30 220 70 Q280 70 270 112 Q250 130 150 128 Q60 132 30 120 Z" '
         f'fill="{SORVETE["bola"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<ellipse cx="110" cy="80" rx="18" ry="9" fill="{SORVETE["bola_l"]}"/>'
         f'<circle cx="240" cy="40" r="10" fill="{SORVETE["bola"]}" stroke="{OL}" stroke-width="4"/><circle cx="40" cy="60" r="8" fill="{SORVETE["bola2"]}" stroke="{OL}" stroke-width="4"/>'
         f'<g transform="translate(170 70) rotate(150)"><path d="M-34 -120 L34 -120 L0 0 Z" fill="{SORVETE["casc"]}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M-24 -96 L14 -20 M24 -96 L-14 -20" stroke="{SORVETE["casc_s"]}" stroke-width="4"/></g>')
    return svg(b, 300, 140)

def prop_exclamacao():
    b = (f'<path d="M50 20 Q80 8 110 20 L96 190 Q80 200 64 190 Z" fill="#F7C948" stroke="{OL}" stroke-width="9" stroke-linejoin="round"/>'
         f'<path d="M62 36 Q70 30 80 32 L74 150" fill="none" stroke="#FFF3C4" stroke-width="9" stroke-linecap="round"/>'
         f'<circle cx="80" cy="250" r="30" fill="#F7C948" stroke="{OL}" stroke-width="9"/>'
         + "".join(f'<path d="M{80+math.cos(a)*110:.0f} {140+math.sin(a)*130:.0f} l{math.cos(a)*30:.0f} {math.sin(a)*30:.0f}" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>'
                   for a in (math.radians(d) for d in (200, 230, 310, 340))))
    return svg(b, 160, 300)

def coracao(x, y, r, cor="#F2907E"):
    return (f'<path d="M{x} {y+r*0.9:.1f} C{x-r*1.6:.1f} {y-r*0.1:.1f} {x-r*0.9:.1f} {y-r*1.2:.1f} {x} {y-r*0.45:.1f} '
            f'C{x+r*0.9:.1f} {y-r*1.2:.1f} {x+r*1.6:.1f} {y-r*0.1:.1f} {x} {y+r*0.9:.1f} Z" fill="{cor}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
            f'<ellipse cx="{x-r*0.55:.1f}" cy="{y-r*0.35:.1f}" rx="{r*0.16:.1f}" ry="{r*0.24:.1f}" fill="#FFFFFF" opacity=".7" transform="rotate(-30 {x-r*0.55:.1f} {y-r*0.35:.1f})"/>')

def prop_balao_fala():
    b = (f'<path d="M150 20 C250 20 290 70 290 120 C290 175 240 215 160 215 C140 215 120 213 104 208 L50 246 L66 192 '
         f'C30 172 10 148 10 120 C10 70 50 20 150 20 Z" fill="#FFFFFF" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M60 70 Q90 40 140 36" fill="none" stroke="#E6EEF7" stroke-width="10" stroke-linecap="round"/>'
         + coracao(150, 118, 58))
    return svg(b, 300, 260)

def prop_folha():
    b = (f'<path d="M20 70 Q40 10 120 20 Q150 24 150 40 Q120 110 50 104 Q24 100 20 70 Z" fill="#D9934A" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
         f'<path d="M24 92 Q80 60 146 34 M60 76 L64 50 M90 62 L104 38 M84 66 L110 82" fill="none" stroke="#A8662C" stroke-width="4" stroke-linecap="round"/>'
         f'<path d="M24 92 L8 110" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>')
    return svg(b, 160, 120)

GATO = "#3A3F66"
def prop_gato_corpo():
    b = (f'<path d="M170 250 Q260 260 240 160 Q228 120 250 90" fill="none" stroke="{OL}" stroke-width="30" stroke-linecap="round"/>'
         f'<path d="M170 250 Q260 260 240 160 Q228 120 250 90" fill="none" stroke="{GATO}" stroke-width="20" stroke-linecap="round"/>'
         f'<path d="M40 260 Q30 130 110 110 Q190 130 180 260 Z" fill="{GATO}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M70 150 Q60 200 70 240" fill="none" stroke="#565C8C" stroke-width="10" stroke-linecap="round"/>'
         + "".join(f'<ellipse cx="{x}" cy="258" rx="24" ry="12" fill="{GATO}" stroke="{OL}" stroke-width="5"/>' for x in (80, 140)))
    return svg(b, 280, 280)

def prop_gato_cabeca():
    b = (f'<path d="M34 70 L30 10 L76 40 Z M146 70 L150 10 L104 40 Z" fill="{GATO}" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<path d="M42 54 L40 24 L62 40 Z M138 54 L140 24 L118 40 Z" fill="#E99AAE"/>'
         f'<ellipse cx="90" cy="80" rx="66" ry="56" fill="{GATO}" stroke="{OL}" stroke-width="{OW}"/>'
         + "".join(f'<ellipse cx="{x}" cy="76" rx="15" ry="18" fill="#F7E07A" stroke="{OL}" stroke-width="4"/><ellipse cx="{x+3}" cy="78" rx="5" ry="13" fill="{OL}"/>'
                   f'<circle cx="{x-4}" cy="70" r="4" fill="#FFFFFF"/>' for x in (64, 116))
         + f'<path d="M84 100 L96 100 L90 108 Z" fill="#E99AAE" stroke="{OL}" stroke-width="3"/>'
         f'<path d="M30 100 L60 104 M30 114 L60 110 M150 100 L120 104 M150 114 L120 110" stroke="#C9CBE6" stroke-width="3" stroke-linecap="round"/>')
    return svg(b, 180, 140)

def prop_xicara():
    b = (f'<ellipse cx="80" cy="150" rx="70" ry="18" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M30 80 L130 80 L120 146 L40 146 Z" fill="{P["lilasc"]}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
         f'<path d="M128 94 q30 4 20 30 q-6 12 -24 10" fill="none" stroke="{OL}" stroke-width="5"/>'
         f'<ellipse cx="80" cy="80" rx="50" ry="10" fill="#8A5A3B" stroke="{OL}" stroke-width="4"/>'
         f'<path d="M60 60 q-12 -22 6 -40 M90 62 q-12 -24 6 -46" fill="none" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" opacity=".85"/>')
    return svg(b, 170, 180)

def prop_lagrima():
    b = (f'<path d="M30 6 Q8 46 10 62 Q12 84 30 84 Q48 84 50 62 Q52 46 30 6 Z" fill="#CFEAFF" stroke="{OL}" stroke-width="4" stroke-linejoin="round"/>'
         f'<ellipse cx="22" cy="58" rx="5" ry="9" fill="#FFFFFF"/>')
    return svg(b, 60, 90)

# ------------------------------------------------------------------ cenas em camadas
def bebe(sorrindo):
    """close-pulso-bebe sem o bracinho (o braço é outra camada, pra mexer)"""
    pele = P["pele2"]
    b = f'<rect x="120" y="1380" width="840" height="700" rx="120" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
    boca = (f'<path d="M388 1364 Q420 1366 452 1364 Q446 1404 420 1406 Q394 1404 388 1364 Z" fill="#8E3B45" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M402 1392 Q420 1382 438 1392 Q420 1402 402 1392 Z" fill="#E97C8A"/>') if sorrindo else \
        f'<path d="M395 1370 Q420 1395 445 1370" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
    olhos = (f'<path d="M330 1300 Q360 1270 390 1300 M450 1300 Q480 1270 510 1300" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>' if sorrindo else
             f'<path d="M330 1290 Q360 1320 390 1290 M450 1290 Q480 1320 510 1290" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>')
    b += (f'<circle cx="420" cy="1290" r="190" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
          f'<path d="M400 1104 q30 -40 60 -10 q-10 -40 30 -40" fill="none" stroke="#6B4329" stroke-width="14" stroke-linecap="round"/>' + olhos +
          f'<ellipse cx="320" cy="1350" rx="34" ry="18" fill="#F08A8A" opacity="{.65 if sorrindo else .45}"/><ellipse cx="520" cy="1350" rx="34" ry="18" fill="#F08A8A" opacity="{.65 if sorrindo else .45}"/>'
          + boca + f'<ellipse cx="236" cy="1300" rx="30" ry="40" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>')
    b += (f'<path d="M100 1560 Q300 1500 540 1530 Q780 1500 980 1560 L980 1960 L100 1960 Z" fill="{P["azulc"]}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M100 1560 Q300 1500 540 1530 Q780 1500 980 1560 L980 1610 Q780 1550 540 1580 Q300 1550 100 1610 Z" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="10" fill="#FFFFFF" opacity=".85"/>' for x in range(170, 960, 110) for y in (1680, 1800, 1900)))
    return svg(b)

def bebe_braco():
    pele = P["pele2"]
    b = tubo(660, 1560, 730, 1290, 52, pele) + tubo(730, 1290, 760, 1060, 46, pele)
    b += f'<circle cx="762" cy="1010" r="62" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
    for a in (-2.2, -1.75, -1.3, -0.85):
        b += tubo(762, 1010, 762 + math.cos(a) * 72, 1010 + math.sin(a) * 72, 17, pele)
    b += f'<circle cx="762" cy="1010" r="56" fill="{pele}"/>'
    b += (f'<path d="M708 1100 Q760 1120 812 1100 L812 1132 Q760 1152 708 1132 Z" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="742" y="1104" width="36" height="22" rx="4" fill="{P["azulc"]}" stroke="{OL}" stroke-width="3"/>')
    ANC["closes/bebe-braco.svg"] = {"pulso": [760, 1110], "ombro": [660, 1560]}
    return svg(b)

def braco_dona_cida():
    b = X.braco_close(P["pele1"], P["lilas"], (200, 900), (520, 900), (650, 900), 78)
    b += "".join(f'<circle cx="{500+math.cos(a)*14:.0f}" cy="{900+math.sin(a)*90:.0f}" r="13" fill="{[P["rosa"], P["amarelo"], P["azulc"]][i%3]}" stroke="{OL}" stroke-width="3"/>'
                 for i, a in enumerate([k * math.pi / 7 - math.pi / 2 for k in range(8)]))
    ANC["closes/braco-dona-cida.svg"] = {"pulso": [520, 990], "ombro": [-200, 900]}
    return svg(b)

def cozinha_sem_mesa():
    s = X.cenario_cozinha_dona_cida()
    # refaz a cozinha sem a mesa/xícara (a mesa vira camada da frente)
    mesa = X.mesa_com_toalha(170, 1330, 740)
    i = s.index(mesa[:60])
    return s[:i] + "</svg>\n"

def mesa_cozinha():
    b = X.mesa_com_toalha(170, 1330, 740)
    b += f'<ellipse cx="420" cy="1360" rx="80" ry="22" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
    return svg(b)

def sala_de_aula():
    b = f'<rect width="{W}" height="{H}" fill="#F2E6C8"/>'
    b += "".join(f'<rect x="{x}" y="0" width="45" height="1300" fill="#EFDFBC"/>' for x in range(0, W, 90))
    b += (f'<rect x="80" y="260" width="920" height="460" rx="12" fill="#3F6B57" stroke="#8A5A3B" stroke-width="26"/>'
          f'<rect x="80" y="260" width="920" height="460" rx="12" fill="none" stroke="{OL}" stroke-width="6"/>'
          f'<text x="540" y="520" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="130" fill="#F7F1E6" opacity=".92">Dona Cida</text>'
          + f'<g opacity=".92">{coracao(540, 610, 46, "#F7F1E6")}</g>'
          f'<path d="M150 650 Q200 640 240 655" fill="none" stroke="#F7F1E6" stroke-width="6" opacity=".5"/>'
          f'<rect x="300" y="720" width="480" height="24" rx="8" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="340" y="706" width="60" height="16" rx="4" fill="#FFFFFF" stroke="{OL}" stroke-width="3"/>')
    # relógio e janela
    b += (f'<circle cx="900" cy="140" r="70" fill="#FFFFFF" stroke="{P["vermelho"]}" stroke-width="12"/><circle cx="900" cy="140" r="76" fill="none" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M900 140 L900 96 M900 140 L930 152" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>')
    b += X.janela(90, 60, 240, 150, "dia", None)
    b += f'<rect x="0" y="1300" width="{W}" height="{H-1300}" fill="#CFB89A"/>'
    b += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#BBA282" stroke-width="5"/>' for y in range(1370, H, 90))
    b += f'<rect x="0" y="1286" width="{W}" height="24" fill="#F7F1E6" stroke="{OL}" stroke-width="5"/>'
    return svg(b)

def carteiras():
    b = ""
    for x in (40, 560):
        b += (f'<rect x="{x}" y="1440" width="480" height="56" rx="12" fill="#C9905E" stroke="{OL}" stroke-width="6"/>'
              f'<rect x="{x+30}" y="1496" width="420" height="300" fill="#B07A50" stroke="{OL}" stroke-width="6"/>'
              f'<path d="M{x+30} 1560 L{x+450} 1560" stroke="#9A6842" stroke-width="6"/>'
              f'<rect x="{x+60}" y="1420" width="120" height="24" rx="4" fill="#FFFFFF" stroke="{OL}" stroke-width="4"/>'
              f'<rect x="{x+300}" y="1426" width="90" height="16" rx="6" fill="{P["amarelo"]}" stroke="{OL}" stroke-width="4"/>')
    return svg(b)

def paineis_acordados():
    """os 3 painéis da tela dividida com as pessoas de olhos ABERTOS (no vídeo elas fecham os olhos juntas)"""
    busto0 = X.busto
    X.busto = lambda nome, x, topo, k, pose="parado", expr="fechado": busto0(nome, x, topo, k, pose, "neutro")
    try:
        return X.painel_escola(), X.painel_cozinha(), X.painel_janelas()
    finally:
        X.busto = busto0

# ------------------------------------------------------------------ gerar
def gerar():
    feitos = lucas_sprites() + elenco_sprites()
    S = lambda p, c: feitos.append(salvar(p, c))
    S("props/sorvete.svg", prop_sorvete())
    S("props/sorvete-caido.svg", prop_sorvete_caido())
    S("props/exclamacao.svg", prop_exclamacao())
    S("props/balao-fala-coracao.svg", prop_balao_fala())
    S("props/folha-seca.svg", prop_folha())
    S("props/gato-corpo.svg", prop_gato_corpo())
    S("props/gato-cabeca.svg", prop_gato_cabeca())
    S("props/xicara.svg", prop_xicara())
    S("props/lagrima.svg", prop_lagrima())
    S("closes/bebe-dormindo.svg", bebe(False))
    S("closes/bebe-sorrindo.svg", bebe(True))
    S("closes/bebe-braco.svg", bebe_braco())
    S("closes/braco-dona-cida.svg", braco_dona_cida())
    S("cenarios/cozinha-dona-cida-sem-mesa.svg", cozinha_sem_mesa())
    S("props/mesa-cozinha.svg", mesa_cozinha())
    S("cenarios/sala-de-aula.svg", sala_de_aula())
    S("props/carteiras-escola.svg", carteiras())
    for nome, conteudo in zip(("escola", "cozinha", "janelas"), paineis_acordados()):
        S(f"cenarios/split-{nome}-acordado.svg", conteudo)
    json.dump(ANC, open(os.path.join(X.ASSETS, "ancoras-ep02-extras.json"), "w"), indent=1)
    return feitos

if __name__ == "__main__":
    f = gerar()
    print(len(f), "desenhos")
