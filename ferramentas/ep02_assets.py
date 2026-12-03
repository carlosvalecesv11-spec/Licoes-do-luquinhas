"""Assets do EP02 — O balão no pulso (versão plano a plano, no ritmo dos vídeos de referência).
Gera cenários novos, closes, poses, efeitos e números em assets/ e os PNGs em png/ep02/.
Rode: python3 ferramentas/ep02_assets.py"""
import os, math, random, json, subprocess, importlib.util

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
ASSETS = os.path.join(RAIZ, "assets")

def _mod(nome):
    spec = importlib.util.spec_from_file_location(nome, os.path.join(AQUI, nome + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

G = _mod("gerar_assets")      # Dona Cida, figurantes, prédios, árvores
L = _mod("lucas")             # Lucas
P, esc, clara = G.P, G.esc, G.clara
OL, OW = "#2C2F45", 6
W, H = 1080, 1920
FONTE = "font-family=\"&apos;Baloo 2&apos;\" font-weight=\"800\""
ANCORAS = {}   # ponto do pulso (onde prende o fio do balão) em cada close

def svg(body, w=W, h=H, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{defs}</defs>{body}</svg>\n')

def salvar(path, content):
    full = os.path.join(ASSETS, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(content)
    return path

def tubo(x1, y1, x2, y2, r, cor):
    return L.gomo(x1, y1, x2, y2, r, cor)

def brilho_def(id_, cor="#FFE38A"):
    return (f'<radialGradient id="{id_}"><stop offset="0" stop-color="{cor}" stop-opacity=".95"/>'
            f'<stop offset=".35" stop-color="{cor}" stop-opacity=".45"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient>')

def estrela(x, y, r, cor="#FFE38A", rot=0):
    pts = []
    for i in range(8):
        a = math.radians(rot + i * 45); rr = r if i % 2 == 0 else r * 0.32
        pts.append(f"{x + math.cos(a) * rr:.1f},{y + math.sin(a) * rr:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{cor}"/>'

# ======================================================================= CENÁRIOS
def parede_listrada(c1, c2, y1, larg=70):
    return (f'<rect width="{W}" height="{y1}" fill="{c1}"/>'
            + "".join(f'<rect x="{x}" y="0" width="{larg/2}" height="{y1}" fill="{c2}"/>' for x in range(0, W, larg)))

def piso_tacos(y0, c1="#D9A877", c2="#C69264"):
    s = f'<rect x="0" y="{y0}" width="{W}" height="{H-y0}" fill="{c1}"/>'
    for i, y in enumerate(range(y0, H, 70)):
        s += f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{c2}" stroke-width="5"/>'
        for x in range((i % 2) * 120, W, 240):
            s += f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+70}" stroke="{c2}" stroke-width="4"/>'
    return s + f'<rect x="0" y="{y0-24}" width="{W}" height="30" fill="#F7F1E6" stroke="{OL}" stroke-width="5"/>'

def janela(x, y, w, h, ceu="dia", cortina=P["rosa"]):
    if ceu == "dia":
        vidro = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#BFE0F0"/>'
                 + G.nuvem(x + w * 0.3, y + h * 0.3, 0.45) + G.nuvem(x + w * 0.75, y + h * 0.55, 0.35))
    else:
        vidro = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#26306A"/>'
                 f'<circle cx="{x+w*0.7}" cy="{y+h*0.3}" r="{w*0.12}" fill="#FCEFC2"/><circle cx="{x+w*0.74}" cy="{y+h*0.27}" r="{w*0.1}" fill="#26306A"/>'
                 + "".join(estrela(x + w * a, y + h * b, 9, "#FCEFC2") for a, b in ((.2, .2), (.35, .55), (.15, .7), (.55, .75), (.85, .65))))
    s = (vidro + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="#F7F1E6" stroke-width="22"/>'
         f'<rect x="{x-11}" y="{y-11}" width="{w+22}" height="{h+22}" fill="none" stroke="{OL}" stroke-width="6"/>'
         f'<line x1="{x+w/2}" y1="{y}" x2="{x+w/2}" y2="{y+h}" stroke="#F7F1E6" stroke-width="14"/>'
         f'<line x1="{x}" y1="{y+h/2}" x2="{x+w}" y2="{y+h/2}" stroke="#F7F1E6" stroke-width="14"/>'
         f'<rect x="{x-30}" y="{y+h+8}" width="{w+60}" height="22" rx="8" fill="#F7F1E6" stroke="{OL}" stroke-width="5"/>')
    if cortina:
        for l in (0, 1):
            cx = x - 40 if l == 0 else x + w + 40
            d = 1 if l == 0 else -1
            s += (f'<path d="M{cx-34*d} {y-40} L{cx+60*d} {y-40} Q{cx+20*d} {y+h*0.5} {cx+44*d} {y+h+40} L{cx-34*d} {y+h+40} Z" '
                  f'fill="{cortina}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
                  f'<path d="M{cx} {y-30} Q{cx-8*d} {y+h*0.5} {cx+4*d} {y+h+30}" fill="none" stroke="{esc(cortina,0.85)}" stroke-width="8"/>')
        s += f'<rect x="{x-90}" y="{y-56}" width="{w+180}" height="20" rx="10" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
    return s

def quadro_parede(x, y, w, h, conteudo, moldura="#C9905E"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{moldura}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x+12}" y="{y+12}" width="{w-24}" height="{h-24}" fill="#F4EAD6"/>' + conteudo)

def rostinho(x, y, r, pele, cabelo, feliz=True):
    boca = (f'<path d="M{x-r*.35} {y+r*.3} Q{x} {y+r*.62} {x+r*.35} {y+r*.3}" fill="none" stroke="{OL}" stroke-width="3" stroke-linecap="round"/>'
            if feliz else "")
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{pele}" stroke="{OL}" stroke-width="3"/>'
            f'<path d="M{x-r} {y-r*.1} Q{x-r} {y-r*1.15} {x} {y-r*1.1} Q{x+r} {y-r*1.15} {x+r} {y-r*.1} Q{x+r*.4} {y-r*.6} {x-r} {y-r*.1} Z" fill="{cabelo}" stroke="{OL}" stroke-width="3"/>'
            f'<circle cx="{x-r*.35}" cy="{y+r*.05}" r="{r*.13}" fill="{OL}"/><circle cx="{x+r*.35}" cy="{y+r*.05}" r="{r*.13}" fill="{OL}"/>' + boca)

def berco(x, y, w, h):
    s = (f'<rect x="{x}" y="{y+h-60}" width="{w}" height="60" rx="14" fill="#F7F1E6" stroke="{OL}" stroke-width="6"/>'
         f'<rect x="{x-20}" y="{y-40}" width="40" height="{h+70}" rx="16" fill="#F7F1E6" stroke="{OL}" stroke-width="6"/>'
         f'<rect x="{x+w-20}" y="{y-40}" width="40" height="{h+70}" rx="16" fill="#F7F1E6" stroke="{OL}" stroke-width="6"/>'
         f'<rect x="{x}" y="{y-10}" width="{w}" height="26" rx="12" fill="#F7F1E6" stroke="{OL}" stroke-width="6"/>')
    for k in range(1, 9):
        xx = x + k * w / 9
        s += f'<rect x="{xx-9:.0f}" y="{y+14}" width="18" height="{h-74}" rx="9" fill="#FFFFFF" stroke="{OL}" stroke-width="4"/>'
    return s

def cenario_maternidade():
    b = parede_listrada("#CFE9E0", "#C2E1D6", 1340)
    b += janela(330, 260, 420, 420, "dia", "#F6C9A8")
    # quadrinho da cegonha / coração
    b += quadro_parede(70, 360, 170, 200, f'<path d="M155 440 q-30 -40 -50 0 q-20 40 50 70 q70 -30 50 -70 q-20 -40 -50 0 Z" fill="{P["rosa"]}" stroke="{OL}" stroke-width="4"/>')
    b += quadro_parede(850, 380, 160, 160, f'<circle cx="930" cy="460" r="44" fill="{P["amareloc"]}" stroke="{OL}" stroke-width="4"/>' + estrela(930, 460, 26, "#FFFFFF"))
    # mobile de bichinhos
    b += (f'<line x1="540" y1="0" x2="540" y2="820" stroke="{OL}" stroke-width="4"/>'
          f'<path d="M400 820 Q540 780 680 820" fill="none" stroke="{OL}" stroke-width="6"/>'
          + "".join(f'<line x1="{x}" y1="{820 if x in (400,680) else 800}" x2="{x}" y2="{900+i%2*40}" stroke="{OL}" stroke-width="3"/>'
                    f'<circle cx="{x}" cy="{930+i%2*40}" r="30" fill="{c}" stroke="{OL}" stroke-width="5"/>'
                    for i, (x, c) in enumerate([(400, P["azulc"]), (493, P["amareloc"]), (587, P["rosac"]), (680, P["verdec"])])))
    b += piso_tacos(1340, "#E3D3BE", "#CDBBA2")
    b += berco(170, 1120, 740, 420)
    b += (f'<path d="M190 1420 Q540 1360 890 1420 L890 1520 L190 1520 Z" fill="{P["azulc"]}" stroke="{OL}" stroke-width="6"/>'
          + "".join(f'<circle cx="{x}" cy="{1460+(x//60)%2*20}" r="8" fill="#FFFFFF" opacity=".8"/>' for x in range(230, 880, 70)))
    return svg(b)

def cenario_esquina():
    defs = G.ceu_dia()
    b = f'<rect width="{W}" height="{H}" fill="url(#ceu)"/>' + G.nuvem(820, 260, 1.0)
    b += G.predio(-120, 1340, 600, 900, "#E9C9A0", andares=2, persiana="#9CB59A")
    b += G.predio(560, 1340, 300, 640, "#BFC7DC", telhado=False, andares=2, persiana="#C9A0A8", porta=False)
    b += G.arvore_redonda(980, 1340, 1.05, "#9CC79A")
    b += f'<rect x="0" y="1340" width="{W}" height="140" fill="{P["calcada"]}" stroke="{OL}" stroke-width="6"/>'
    b += "".join(f'<line x1="{x}" y1="1340" x2="{x-34}" y2="1480" stroke="{esc(P["calcada"],0.88)}" stroke-width="4"/>' for x in range(60, W + 60, 130))
    b += f'<rect x="0" y="1480" width="{W}" height="26" fill="{esc(P["calcada"],0.8)}" stroke="{OL}" stroke-width="5"/>'
    b += f'<rect x="0" y="1506" width="{W}" height="{H-1506}" fill="{P["rua"]}"/>'
    b += "".join(f'<rect x="{x}" y="1700" width="120" height="22" rx="8" fill="#F7F1E6" opacity=".8"/>' for x in range(30, W, 260))
    # poste
    b += (f'<rect x="760" y="760" width="26" height="740" fill="#3E5C5A" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M773 770 Q773 700 840 700" fill="none" stroke="#3E5C5A" stroke-width="16" stroke-linecap="round"/>'
          f'<path d="M810 700 L880 700 L860 760 L830 760 Z" fill="#F7E2A0" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
          f'<rect x="740" y="1480" width="66" height="26" rx="6" fill="#3E5C5A" stroke="{OL}" stroke-width="5"/>')
    # banco vazio
    b += (f'<rect x="120" y="1360" width="380" height="34" rx="12" fill="#B07A50" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="120" y="1300" width="380" height="30" rx="12" fill="#B07A50" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="150" y="1394" width="20" height="70" fill="#3E5C5A" stroke="{OL}" stroke-width="4"/><rect x="450" y="1394" width="20" height="70" fill="#3E5C5A" stroke="{OL}" stroke-width="4"/>')
    return svg(b, defs=defs)

def mesa_com_toalha(x, y, w):
    s = (f'<rect x="{x+30}" y="{y+120}" width="26" height="300" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
         f'<rect x="{x+w-56}" y="{y+120}" width="26" height="300" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
         f'<path d="M{x-20} {y} L{x+w+20} {y} L{x+w+40} {y+150} L{x-40} {y+150} Z" fill="#FFFFFF" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>')
    for i in range(10):
        for j in range(3):
            if (i + j) % 2 == 0:
                x0 = x - 20 + i * (w + 40) / 10 - j * 6
                s += f'<rect x="{x0:.0f}" y="{y+j*50}" width="{(w+40)/10+4:.0f}" height="50" fill="{P["rosac"]}" opacity=".9"/>'
    return s + f'<path d="M{x-20} {y} L{x+w+20} {y} L{x+w+40} {y+150} L{x-40} {y+150} Z" fill="none" stroke="{OL}" stroke-width="6" stroke-linejoin="round"/>'

def cadeira(x, y, cor="#B07A50"):
    return (f'<rect x="{x}" y="{y}" width="26" height="380" rx="8" fill="{cor}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x+150}" y="{y}" width="26" height="380" rx="8" fill="{cor}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x}" y="{y+20}" width="176" height="30" rx="8" fill="{cor}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x}" y="{y+90}" width="176" height="26" rx="8" fill="{cor}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x-14}" y="{y+200}" width="204" height="34" rx="10" fill="{esc(cor,0.9)}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x+6}" y="{y+234}" width="22" height="200" fill="{cor}" stroke="{OL}" stroke-width="5"/>'
            f'<rect x="{x+148}" y="{y+234}" width="22" height="200" fill="{cor}" stroke="{OL}" stroke-width="5"/>')

def cenario_cozinha_dona_cida():
    b = f'<rect width="{W}" height="1360" fill="#E7DDF0"/>'
    for i, y in enumerate(range(40, 1360, 110)):     # papel de parede florzinha
        for x in range((i % 2) * 90, W, 180):
            b += f'<circle cx="{x}" cy="{y}" r="9" fill="#D3C3E6"/>' + "".join(
                f'<circle cx="{x+math.cos(a)*14:.0f}" cy="{y+math.sin(a)*14:.0f}" r="7" fill="#DCCFEC"/>' for a in (0, 1.57, 3.14, 4.71))
    b += f'<rect x="0" y="980" width="{W}" height="380" fill="#F3EEE4"/>'   # azulejo meia parede
    b += "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#DCD3C4" stroke-width="4"/>' for y in range(980, 1360, 76))
    b += "".join(f'<line x1="{x}" y1="980" x2="{x}" y2="1360" stroke="#DCD3C4" stroke-width="4"/>' for x in range(0, W, 76))
    b += f'<rect x="0" y="968" width="{W}" height="22" fill="#C9B9DC" stroke="{OL}" stroke-width="4"/>'
    b += janela(620, 240, 330, 380, "dia", "#F4B8C8")
    # prateleira com porta-retratos dos filhos
    b += f'<rect x="70" y="600" width="430" height="24" rx="6" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
    b += quadro_parede(100, 430, 150, 170, rostinho(175, 515, 42, P["pele1"], "#5A3A26"), "#D9A26B")
    b += quadro_parede(290, 400, 180, 200, rostinho(345, 500, 34, P["pele1"], "#2E2320") + rostinho(415, 510, 34, P["pele2"], "#8B5A2B"), "#B98BD0")
    # relógio de parede
    b += (f'<circle cx="290" cy="250" r="90" fill="#FFFFFF" stroke="#B98BD0" stroke-width="16"/><circle cx="290" cy="250" r="98" fill="none" stroke="{OL}" stroke-width="5"/>'
          + "".join(f'<circle cx="{290+math.cos(a)*70:.0f}" cy="{250+math.sin(a)*70:.0f}" r="5" fill="{OL}"/>' for a in [i * math.pi / 6 for i in range(12)])
          + f'<path d="M290 250 L290 196 M290 250 L326 266" stroke="{OL}" stroke-width="8" stroke-linecap="round"/>')
    b += piso_tacos(1360, "#CFB89A", "#BBA282")
    b += cadeira(400, 1080, "#B98BD0")
    b += mesa_com_toalha(170, 1330, 740)
    # uma xícara e um prato só
    b += (f'<ellipse cx="420" cy="1360" rx="80" ry="22" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M600 1300 L690 1300 L680 1360 L610 1360 Z" fill="{P["lilasc"]}" stroke="{OL}" stroke-width="5" stroke-linejoin="round"/>'
          f'<path d="M688 1314 q26 4 18 26 q-6 10 -20 8" fill="none" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M630 1280 q-10 -20 6 -36 M656 1282 q-10 -22 6 -40" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity=".8"/>')
    return svg(b)

def cama_grande(y, cobertor="#F2B8A0"):
    s = (f'<rect x="40" y="{y-300}" width="1000" height="380" rx="40" fill="#8A5A3B" stroke="{OL}" stroke-width="7"/>'
         f'<rect x="70" y="{y-270}" width="940" height="60" rx="20" fill="#A0704A"/>'
         f'<rect x="150" y="{y-150}" width="780" height="200" rx="70" fill="#FFFFFF" stroke="{OL}" stroke-width="6"/>'
         f'<path d="M200 {y-80} Q540 {y-130} 880 {y-80}" fill="none" stroke="#E6E1EE" stroke-width="10"/>')
    return s

def cobertor(y, cor="#F2B8A0"):
    s = (f'<path d="M-20 {y+40} Q200 {y-10} 540 {y+10} Q880 {y-10} 1100 {y+40} L1100 {H} L-20 {H} Z" fill="{cor}" stroke="{OL}" stroke-width="7"/>'
         f'<path d="M-20 {y+40} Q200 {y-10} 540 {y+10} Q880 {y-10} 1100 {y+40} L1100 {y+110} Q880 {y+70} 540 {y+90} Q200 {y+70} -20 {y+110} Z" fill="#FFFFFF" stroke="{OL}" stroke-width="6"/>')
    for i in range(6):            # xadrez
        for j in range(5):
            if (i + j) % 2 == 0:
                s += f'<rect x="{i*190-20}" y="{y+140+j*150}" width="190" height="150" fill="{esc(cor,0.92)}"/>'
    return s

def cenario_quarto_noite():
    b = parede_listrada("#3E4C82", "#46558E", 1920, 90)
    b += janela(140, 300, 360, 420, "noite", "#7E6BB0")
    b += (f'<rect x="700" y="420" width="280" height="22" rx="6" fill="#6B4A36" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="720" y="330" width="40" height="90" fill="{P["vermelho"]}" stroke="{OL}" stroke-width="4"/>'
          f'<rect x="766" y="350" width="40" height="70" fill="{P["teal"]}" stroke="{OL}" stroke-width="4"/>'
          f'<circle cx="890" cy="380" r="40" fill="{P["laranja"]}" stroke="{OL}" stroke-width="5"/>'
          f'<path d="M854 370 Q890 350 926 370 M890 340 L890 420" fill="none" stroke="{OL}" stroke-width="4"/>')
    b += cama_grande(1500)
    return svg(b)

def lucas_deitado():
    """Lucas dormindo/pensando de olhos fechados, cabeça no travesseiro e cobertor xadrez até o peito"""
    cab = f'<g transform="translate(540 1225) scale(1.3) translate({-L.HX} {-L.HY})">{L.cabeca("sonhando")}</g>'
    bracos = (f'<g transform="translate(0 0)">{L.gomo(330, 1560, 450, 1500, 34, L.C["camisa"])}{L.gomo(450, 1500, 540, 1540, 26, L.C["pele"])}'
              f'<circle cx="545" cy="1545" r="32" fill="{L.C["pele"]}" stroke="{OL}" stroke-width="5"/></g>')
    ombros = f'<rect x="300" y="1410" width="480" height="300" rx="110" fill="{L.C["camisa"]}" stroke="{OL}" stroke-width="5"/>'
    return svg(ombros + cab + cobertor(1520) + bracos)

def cenario_telhados_noite():
    """panorâmica 3240×1920: da janela do Lucas (esquerda) até a casa da Dona Cida (direita)"""
    LW = 3240
    r = random.Random(21)
    defs = ('<linearGradient id="cn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E2452"/><stop offset=".7" stop-color="#3B3F7A"/>'
            '<stop offset="1" stop-color="#6A5C98"/></linearGradient>' + brilho_def("jl", "#FFD983"))
    b = f'<rect width="{LW}" height="{H}" fill="url(#cn)"/>'
    b += "".join(estrela(r.randint(0, LW), r.randint(40, 700), r.randint(5, 12), "#FCEFC2") for _ in range(70))
    b += f'<circle cx="1700" cy="300" r="110" fill="#FCEFC2"/><circle cx="1740" cy="270" r="96" fill="url(#cn)"/>'
    for fila, (base, esc_) in enumerate([(1050, 0.55), (1300, 0.75), (1600, 1.0)]):
        x = -40
        cores = ["#4B4E8A", "#5A5C9A", "#6B67A8"] if fila < 2 else ["#7E6BB0", "#5D7AB0", "#B07A8E", "#6E9AA6", "#B09A6E"]
        while x < LW:
            w = int(r.randint(180, 300) * esc_); h = int(r.randint(160, 300) * esc_)
            c = r.choice(cores)
            b += f'<rect x="{x}" y="{base-h}" width="{w}" height="{h+400}" fill="{c}" stroke="{OL}" stroke-width="{3+fila*2}"/>'
            b += (f'<path d="M{x-14} {base-h} L{x+w/2:.0f} {base-h-w*0.42:.0f} L{x+w+14} {base-h} Z" fill="{esc(P["telha"],0.55+fila*0.15)}" '
                  f'stroke="{OL}" stroke-width="{3+fila*2}" stroke-linejoin="round"/>')
            for _ in range(r.randint(1, 3)):
                jx = x + r.randint(14, max(15, w - 60)); jy = base - h + r.randint(30, max(31, h - 70))
                jw = int(34 * esc_ + 10)
                acesa = r.random() < 0.6
                b += f'<rect x="{jx}" y="{jy}" width="{jw}" height="{int(jw*1.2)}" fill="{"#FFD983" if acesa else "#2B2F5C"}" stroke="{OL}" stroke-width="3"/>'
                if acesa:
                    b += f'<circle cx="{jx+jw/2:.0f}" cy="{jy+jw*0.6:.0f}" r="{jw*1.6:.0f}" fill="url(#jl)" opacity=".5"/>'
            x += w + r.randint(10, 40)
    # casa do Lucas (esquerda) e casa da Dona Cida (direita), em destaque
    def casa(x, cor, jan):
        return (f'<rect x="{x}" y="1250" width="420" height="700" fill="{cor}" stroke="{OL}" stroke-width="7"/>'
                f'<path d="M{x-30} 1250 L{x+210} 1040 L{x+450} 1250 Z" fill="{P["telha"]}" stroke="{OL}" stroke-width="7" stroke-linejoin="round"/>'
                f'<rect x="{x+300}" y="1060" width="50" height="110" fill="#8A5A3B" stroke="{OL}" stroke-width="5"/>'
                f'<circle cx="{x+jan[0]+60}" cy="{jan[1]+70}" r="180" fill="url(#jl)"/>'
                f'<rect x="{x+jan[0]}" y="{jan[1]}" width="120" height="140" fill="#FFD983" stroke="{OL}" stroke-width="6"/>'
                f'<path d="M{x+jan[0]+60} {jan[1]} L{x+jan[0]+60} {jan[1]+140} M{x+jan[0]} {jan[1]+70} L{x+jan[0]+120} {jan[1]+70}" stroke="#F7F1E6" stroke-width="10"/>')
    b += casa(120, "#5D7AB0", (150, 1340)) + casa(2700, "#B98BD0", (150, 1340))
    ANCORAS["cenarios/telhados-noite.svg"] = {"janela_lucas": [330, 1410], "janela_dona_cida": [2910, 1410]}
    return svg(b, LW, H, defs)

def fio_de_luz_path(pts):
    """curva suave passando por todos os pontos (Catmull-Rom → Bézier)"""
    p = [pts[0]] + list(pts) + [pts[-1]]
    d = f"M{pts[0][0]} {pts[0][1]}"
    for i in range(1, len(p) - 2):
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p[i - 1], p[i], p[i + 1], p[i + 2]
        d += (f" C{x1+(x2-x0)/6:.0f} {y1+(y2-y0)/6:.0f} {x2-(x3-x1)/6:.0f} {y2-(y3-y1)/6:.0f} {x2} {y2}")
    return d

def fio_de_luz_svg(pts, w, h, extra=""):
    d = fio_de_luz_path(pts)
    defs = ('<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="14"/></filter>')
    corpo = (f'<path d="{d}" fill="none" stroke="#FFD983" stroke-width="40" stroke-linecap="round" opacity=".7" filter="url(#gl)"/>'
             f'<path d="{d}" fill="none" stroke="#FFE9A8" stroke-width="12" stroke-linecap="round"/>'
             f'<path d="{d}" fill="none" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>')
    r = random.Random(5)
    for (x, y) in pts:
        corpo += estrela(x + r.randint(-30, 30), y - r.randint(20, 60), 16, "#FFF3C4", r.randint(0, 45))
    return svg(corpo + extra, w, h, defs)

def cidade_de_cima():
    """a cidade vista de cima: quarteirões, telhados, árvores e a praça com o coreto"""
    r = random.Random(8)
    b = f'<rect width="{W}" height="{H}" fill="#9CB59A"/>'
    ruas_v = [0, 260, 540, 820, 1080]; ruas_h = [0, 300, 620, 940, 1260, 1580, 1920]
    for x in ruas_v:
        b += f'<rect x="{x-34}" y="0" width="68" height="{H}" fill="#A9AEC0" stroke="{OL}" stroke-width="4"/>'
    for y in ruas_h:
        b += f'<rect x="0" y="{y-34}" width="{W}" height="68" fill="#A9AEC0" stroke="{OL}" stroke-width="4"/>'
    for x in ruas_v:
        b += "".join(f'<rect x="{x-4}" y="{y}" width="8" height="40" fill="#F7F1E6"/>' for y in range(20, H, 90))
    for y in ruas_h:
        b += "".join(f'<rect x="{x}" y="{y-4}" width="40" height="8" fill="#F7F1E6"/>' for x in range(20, W, 90))
    cores = ["#F2D27A", "#A9C6E8", "#F4B8A8", "#D3C3F0", "#A9DDB2", "#F2B880"]
    for i in range(len(ruas_v) - 1):
        for j in range(len(ruas_h) - 1):
            x0, x1 = ruas_v[i] + 40, ruas_v[i + 1] - 40
            y0, y1 = ruas_h[j] + 40, ruas_h[j + 1] - 40
            if (i, j) == (1, 2):   # praça
                cx, cy = (x0 + x1) / 2 + 140, (y0 + y1) / 2
                b += (f'<rect x="{x0}" y="{y0}" width="{x1-x0+280+80}" height="{y1-y0}" rx="20" fill="#B5D6A8" stroke="{OL}" stroke-width="5"/>'
                      f'<circle cx="{cx}" cy="{cy}" r="120" fill="{P["pedra"]}" stroke="{OL}" stroke-width="5"/>'
                      f'<polygon points="{",".join(f"{cx+math.cos(a)*80:.0f},{cy+math.sin(a)*80:.0f}" for a in [k*math.pi/4 for k in range(8)])}" fill="{P["teal"]}" stroke="{OL}" stroke-width="5"/>'
                      f'<circle cx="{cx}" cy="{cy}" r="14" fill="{P["amarelo"]}" stroke="{OL}" stroke-width="4"/>'
                      + "".join(f'<circle cx="{cx+math.cos(a)*210:.0f}" cy="{cy+math.sin(a)*170:.0f}" r="46" fill="#7CC48A" stroke="{OL}" stroke-width="5"/>'
                                f'<circle cx="{cx+math.cos(a)*210-12:.0f}" cy="{cy+math.sin(a)*170-12:.0f}" r="16" fill="#A9DDB2"/>' for a in [k * math.pi / 3 + 0.5 for k in range(6)]))
                continue
            if (i, j) == (2, 2):
                continue
            # casas: telhado de duas águas visto de cima
            yy = y0
            while yy < y1 - 60:
                hh = r.randint(90, 130)
                xx = x0
                while xx < x1 - 60:
                    ww = min(r.randint(80, 120), x1 - xx)
                    t = r.choice(["#D9573B", "#D9573B", "#C96A4E", "#E08A5C", "#7E8FC0", "#6FA58C", "#B9865A"])
                    b += (f'<rect x="{xx}" y="{yy}" width="{ww-8}" height="{hh-8}" fill="{esc(t, 0.85)}" stroke="{OL}" stroke-width="4"/>'
                          f'<rect x="{xx}" y="{yy}" width="{ww-8}" height="{(hh-8)/2:.0f}" fill="{clara(t,0.2)}" stroke="{OL}" stroke-width="4"/>')
                    if r.random() < 0.5:
                        b += f'<circle cx="{xx+ww/2:.0f}" cy="{yy+hh-6:.0f}" r="20" fill="#7CC48A" stroke="{OL}" stroke-width="4"/>'
                    xx += ww
                yy += hh
    # a casa da Dona Cida (lilás) marcada
    alvo = (680, 1420)
    b += (f'<rect x="{alvo[0]-60}" y="{alvo[1]-55}" width="120" height="110" fill="#B98BD0" stroke="{OL}" stroke-width="6"/>'
          f'<rect x="{alvo[0]-60}" y="{alvo[1]-55}" width="120" height="55" fill="#D3C3F0" stroke="{OL}" stroke-width="6"/>')
    ANCORAS["cenarios/cidade-de-cima.svg"] = {"casa_dona_cida": list(alvo)}
    return svg(b)

def fios_cidade():
    alvo = (680, 1420)
    r = random.Random(13)
    defs = '<filter id="gl" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>' + brilho_def("bg")
    b = ""
    for k in range(26):
        a = r.uniform(0, 2 * math.pi); d = r.uniform(500, 1100)
        x0, y0 = alvo[0] + math.cos(a) * d, alvo[1] + math.sin(a) * d * 1.2
        mx, my = (x0 + alvo[0]) / 2 + r.uniform(-200, 200), (y0 + alvo[1]) / 2 + r.uniform(-200, 200)
        path = f"M{x0:.0f} {y0:.0f} Q{mx:.0f} {my:.0f} {alvo[0]} {alvo[1]}"
        b += (f'<path d="{path}" fill="none" stroke="#FFD983" stroke-width="24" opacity=".6" filter="url(#gl)"/>'
              f'<path d="{path}" fill="none" stroke="#FFF3C4" stroke-width="7" stroke-linecap="round"/>'
              f'<circle cx="{x0:.0f}" cy="{y0:.0f}" r="14" fill="#FFF3C4" stroke="#FFD983" stroke-width="4"/>')
    b += f'<circle cx="{alvo[0]}" cy="{alvo[1]}" r="230" fill="url(#bg)"/>'
    b += "".join(estrela(alvo[0] + math.cos(a) * 120, alvo[1] + math.sin(a) * 120, 22, "#FFF3C4", 20) for a in [k * math.pi / 3 for k in range(6)])
    return svg(b, defs=defs)

# ---- tela dividida (3 painéis de 1080×640, pessoas de olhos fechados pensando na Dona Cida)
def busto(fn, x, topo, k):
    """desenha um sprite de personagem (600×1100) escalado, com o alto da cabeça em (x, topo)"""
    return f'<g transform="translate({x - 300*k:.0f} {topo - 320*k:.0f}) scale({k})">{fn}</g>'

def painel_escola():
    b = f'<rect width="{W}" height="640" fill="#F2E6C8"/>'
    b += (f'<rect x="140" y="50" width="800" height="300" rx="10" fill="#3F6B57" stroke="#8A5A3B" stroke-width="22"/>'
          f'<rect x="140" y="50" width="800" height="300" rx="10" fill="none" stroke="{OL}" stroke-width="5"/>'
          f'<text x="540" y="230" text-anchor="middle" {FONTE} font-size="110" fill="#F7F1E6" opacity=".9">Dona Cida ♥</text>')
    for i, seed in enumerate((102, 106, 104)):
        b += busto(G.figurante(seed, "parado", "fechado"), 230 + i * 310, 300, 0.62)
    for i in range(3):
        b += (f'<rect x="{120+i*310}" y="500" width="220" height="40" rx="8" fill="#C9905E" stroke="{OL}" stroke-width="5"/>'
              f'<rect x="{140+i*310}" y="540" width="180" height="100" fill="#B07A50" stroke="{OL}" stroke-width="5"/>')
    return svg(b, W, 640)

def painel_cozinha():
    b = f'<rect width="{W}" height="640" fill="#F6D9B8"/>'
    b += "".join(f'<rect x="{x}" y="0" width="60" height="640" fill="#F1CFA8"/>' for x in range(0, W, 120))
    b += janela(400, 60, 280, 230, "noite", None)
    b += busto(G.figurante(205, "parado", "fechado"), 270, 170, 0.66) + busto(G.figurante(212, "parado", "fechado"), 810, 170, 0.66)
    b += (f'<rect x="60" y="470" width="960" height="40" rx="10" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="60" y="510" width="960" height="130" fill="{P["azulc"]}" stroke="{OL}" stroke-width="5"/>'
          f'<ellipse cx="540" cy="470" rx="90" ry="20" fill="#FFFFFF" stroke="{OL}" stroke-width="4"/>')
    return svg(b, W, 640)

def painel_janelas():
    b = f'<rect width="{W}" height="640" fill="#F4B8A8"/>'
    b += f'<rect x="0" y="0" width="{W}" height="640" fill="none" stroke="{OL}" stroke-width="6"/>'
    for i, seed in enumerate((303, 309, 301)):
        x = 90 + i * 330
        b += f'<rect x="{x}" y="90" width="240" height="420" fill="#3E4A6B" stroke="{OL}" stroke-width="6"/><rect x="{x+10}" y="100" width="220" height="400" fill="#FFE3A0"/>'
        b += f'<svg x="{x}" y="90" width="240" height="420" viewBox="{x} 90 240 420">{busto(G.figurante(seed, "parado", "fechado"), x + 120, 150, 0.62)}</svg>'
        b += (f'<rect x="{x-46}" y="90" width="44" height="420" fill="{P["verde"]}" stroke="{OL}" stroke-width="5"/>'
              f'<rect x="{x+242}" y="90" width="44" height="420" fill="{P["verde"]}" stroke="{OL}" stroke-width="5"/>'
              f'<rect x="{x-20}" y="500" width="280" height="30" rx="6" fill="{P["creme"]}" stroke="{OL}" stroke-width="5"/>'
              + "".join(f'<circle cx="{x+30+k*45}" cy="490" r="18" fill="{[P["rosa"], P["amarelo"], P["lilas"]][k%3]}" stroke="{OL}" stroke-width="4"/>' for k in range(5)))
    return svg(b, W, 640)

# ======================================================================= CLOSES E POSES
def holofote_def():
    return ('<linearGradient id="hf" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6D8" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#FFF6D8" stop-opacity=".05"/></linearGradient>'
            '<radialGradient id="nf" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="#2F3566"/><stop offset="1" stop-color="#151834"/></radialGradient>')

def close_pulso_bebe():
    """bebê no berço, bracinho pra cima com a pulseira do hospital — o balão nasce no pulso"""
    pele = P["pele2"]
    b = ""
    # bebê deitado (visto de frente), enrolado na mantinha
    b += (f'<ellipse cx="540" cy="1640" rx="330" ry="260" fill="{P["azulc"]}" stroke="{OL}" stroke-width="{OW}"/>'
          f'<path d="M260 1560 Q540 1440 820 1560" fill="none" stroke="#FFFFFF" stroke-width="26" stroke-linecap="round" opacity=".7"/>')
    # cabeça
    b += (f'<circle cx="420" cy="1290" r="190" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
          f'<path d="M400 1104 q30 -40 60 -10 q-10 -40 30 -40" fill="none" stroke="#6B4329" stroke-width="14" stroke-linecap="round"/>'
          f'<path d="M330 1290 Q360 1320 390 1290 M450 1290 Q480 1320 510 1290" fill="none" stroke="{OL}" stroke-width="9" stroke-linecap="round"/>'
          f'<ellipse cx="320" cy="1350" rx="34" ry="18" fill="#F08A8A" opacity=".45"/><ellipse cx="520" cy="1350" rx="34" ry="18" fill="#F08A8A" opacity=".45"/>'
          f'<path d="M395 1370 Q420 1395 445 1370" fill="none" stroke="{OL}" stroke-width="7" stroke-linecap="round"/>'
          f'<ellipse cx="236" cy="1300" rx="30" ry="40" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>')
    # bracinho gordinho subindo pra direita
    b += tubo(640, 1520, 730, 1290, 52, pele) + tubo(730, 1290, 760, 1060, 46, pele)
    b += f'<circle cx="762" cy="1010" r="62" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
    for a in (-2.2, -1.75, -1.3, -0.85):
        b += tubo(762, 1010, 762 + math.cos(a) * 72, 1010 + math.sin(a) * 72, 17, pele)
    b += f'<circle cx="762" cy="1010" r="56" fill="{pele}"/>'
    # pulseira do hospital
    b += (f'<path d="M708 1100 Q760 1120 812 1100 L812 1132 Q760 1152 708 1132 Z" fill="#FFFFFF" stroke="{OL}" stroke-width="5"/>'
          f'<rect x="742" y="1104" width="36" height="22" rx="4" fill="{P["azulc"]}" stroke="{OL}" stroke-width="3"/>')
    ANCORAS["closes/close-pulso-bebe.svg"] = {"pulso": [760, 1110]}
    return svg(b)

def braco_close(pele, manga_cor, punho, pulso, mao_xy, raio=70):
    """antebraço gigante entrando pela esquerda (mesmo traço dos gomos)"""
    (mx, my), (px, py), (hx, hy) = punho, pulso, mao_xy
    s = tubo(-200, my, mx, my, raio + 18, manga_cor)
    s += f'<ellipse cx="{mx}" cy="{my}" rx="{raio*0.5:.0f}" ry="{raio+22}" fill="{esc(manga_cor,0.85)}" stroke="{OL}" stroke-width="{OW}"/>'
    s += tubo(mx + 10, my, hx - 40, hy, raio, pele)
    # mão aberta
    s += f'<ellipse cx="{hx}" cy="{hy}" rx="{raio*1.25:.0f}" ry="{raio*1.15:.0f}" fill="{pele}" stroke="{OL}" stroke-width="{OW}"/>'
    for k, a in enumerate((-0.55, -0.18, 0.18, 0.55)):
        L_ = raio * (1.6 if k in (1, 2) else 1.4)
        s += tubo(hx + raio * 0.6, hy + math.sin(a) * raio * 0.9, hx + raio * 0.6 + L_, hy + math.sin(a) * raio * 1.2, raio * 0.26, pele)
    s += tubo(hx - raio * 0.2, hy - raio * 0.9, hx + raio * 0.6, hy - raio * 1.7, raio * 0.28, pele)
    s += f'<ellipse cx="{hx}" cy="{hy}" rx="{raio*1.18:.0f}" ry="{raio*1.08:.0f}" fill="{pele}"/>'
    s += f'<path d="M{hx-raio*0.3:.0f} {hy+raio*0.5:.0f} q{raio*0.3:.0f} {raio*0.2:.0f} {raio*0.6:.0f} 0" fill="none" stroke="{esc(pele,0.8)}" stroke-width="6" stroke-linecap="round"/>'
    return s

def close_pulso_dona_cida(fundo="noite"):
    defs = holofote_def()
    if fundo == "noite":   # no escuro com o holofote, igual o "numerozinho" da referência
        b = (f'<rect width="{W}" height="{H}" fill="url(#nf)"/>'
             f'<path d="M760 -40 L980 -40 L1180 1400 L360 1400 Z" fill="url(#hf)"/>'
             f'<ellipse cx="770" cy="1400" rx="410" ry="60" fill="#FFF6D8" opacity=".12"/>')
    else:                  # manhã, luz da janela
        b = (f'<rect width="{W}" height="{H}" fill="#F6E6CF"/>'
             + "".join(f'<path d="M{x} -20 L{x+160} -20 L{x+560} {H} L{x+260} {H} Z" fill="#FFFFFF" opacity=".35"/>' for x in (80, 460))
             + f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFE7B5" opacity=".25"/>')
    b += braco_close(P["pele1"], P["lilas"], (200, 900), (520, 900), (650, 900), 78)
    # pulseirinha de miçanga (marca da Dona Cida)
    b += "".join(f'<circle cx="{500+math.cos(a)*14:.0f}" cy="{900+math.sin(a)*90:.0f}" r="13" fill="{[P["rosa"], P["amarelo"], P["azulc"]][i%3]}" stroke="{OL}" stroke-width="3"/>'
                 for i, a in enumerate([k * math.pi / 7 - math.pi / 2 for k in range(8)]))
    ANCORAS[f"closes/close-pulso-dona-cida-{fundo}.svg"] = {"pulso": [520, 990]}
    return svg(b, defs=defs)

def poses_novas():
    out = {}
    out["personagens/dona-cida/dona-cida-parado-emocionado.svg"] = svg(G.dona_cida("parado", "emocionado"), 600, 1100)
    out["personagens/dona-cida/dona-cida-parado-fechado.svg"] = svg(G.dona_cida("parado", "fechado"), 600, 1100)
    out["personagens/dona-cida/dona-cida-acenando-emocionado.svg"] = svg(G.dona_cida("acenando", "emocionado"), 600, 1100)
    for i, seed in enumerate(range(100, 108)):
        pose = ["parado", "acenando", "parado", "parado", "triste", "parado", "comemorando", "parado"][i]
        out[f"personagens/figurantes/figurante-{i+1:02d}-fechado.svg"] = svg(G.figurante(seed, "parado", "fechado"), 600, 1100)
    out["personagens/lucas/lucas-deitado-sonhando.svg"] = lucas_deitado()
    return out

def crianca_quase_voando():
    """criança subindo com 3 balões gigantes e a mãe segurando pelo pé (sprite 1080×1920, transparente)"""
    bal = lambda cor, x, y, r: (f'<path d="M{x} {y+r*1.18:.0f} C{x+30} {y+r*1.18+120:.0f} {x-30} {y+r*1.18+260:.0f} 540 {720}" fill="none" stroke="#FFFFFF" stroke-width="5"/>'
                                f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*1.18:.0f}" fill="{cor}" stroke="{OL}" stroke-width="6"/>'
                                f'<ellipse cx="{x-r*0.38:.0f}" cy="{y-r*0.4:.0f}" rx="{r*0.17:.0f}" ry="{r*0.26:.0f}" fill="#FFFFFF" opacity=".6" transform="rotate(-22 {x-r*0.38:.0f} {y-r*0.4:.0f})"/>')
    b = bal("#F2907E", 330, 250, 190) + bal("#8EE3C8", 750, 230, 200) + bal("#F29BB8", 550, 130, 160)
    # criança de braços pra cima (pose comemorando), mãos em (144,415)/(456,415) no sprite
    k = 0.8
    kx, ky = 540 - 300 * k, 720 - 415 * k
    b += f'<g transform="translate({kx:.0f} {ky:.0f}) scale({k})">{G.figurante(106, "comemorando", "feliz")}</g>'
    pe_y = ky + 1060 * k
    # mãe embaixo, braços pra cima segurando o pé
    km = 0.98
    mx, my = 540 - 300 * km, pe_y - 415 * km - 10
    b += f'<g transform="translate({mx:.0f} {my:.0f}) scale({km})">{G.figurante(215, "comemorando", "surpreso")}</g>'
    # linhas de movimento
    b += "".join(f'<path d="M{x} {y} l0 60" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" opacity=".8"/>' for x, y in ((330, 900), (750, 930), (360, 1080), (720, 1060)))
    return svg(b)

# ======================================================================= EFEITOS
def lampada():
    defs = brilho_def("lb", "#FFE38A")
    b = (f'<circle cx="250" cy="230" r="230" fill="url(#lb)"/>'
         + "".join(f'<path d="M{250+math.cos(a)*170:.0f} {230+math.sin(a)*170:.0f} L{250+math.cos(a)*225:.0f} {230+math.sin(a)*225:.0f}" stroke="#F7C948" stroke-width="16" stroke-linecap="round"/>'
                   for a in [math.radians(d) for d in (-170, -135, -90, -45, -10, 200, 340)])
         + f'<path d="M250 80 C350 80 400 160 380 240 C368 290 320 310 318 370 L182 370 C180 310 132 290 120 240 C100 160 150 80 250 80 Z" fill="#FFE38A" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M170 170 Q190 120 240 110" fill="none" stroke="#FFFFFF" stroke-width="16" stroke-linecap="round" opacity=".8"/>'
         f'<path d="M210 370 L220 300 L250 330 L280 300 L290 370" fill="none" stroke="#DDAA2A" stroke-width="6"/>'
         f'<rect x="180" y="370" width="140" height="70" rx="16" fill="#B8BCC8" stroke="{OL}" stroke-width="{OW}"/>'
         f'<path d="M184 395 L316 395 M184 418 L316 418" stroke="{OL}" stroke-width="4"/>'
         f'<path d="M210 440 Q250 480 290 440 Z" fill="#8F95A3" stroke="{OL}" stroke-width="5"/>')
    return svg(b, 500, 500, defs)

def faiscas():
    defs = brilho_def("fb", "#FFE38A")
    r = random.Random(2)
    b = f'<circle cx="400" cy="400" r="380" fill="url(#fb)"/>'
    for k in range(14):
        a = k * 2 * math.pi / 14
        b += f'<path d="M{400+math.cos(a)*120:.0f} {400+math.sin(a)*120:.0f} L{400+math.cos(a)*330:.0f} {400+math.sin(a)*330:.0f}" stroke="#FFF3C4" stroke-width="{r.choice([6,10])}" stroke-linecap="round" opacity=".9"/>'
    for _ in range(16):
        a = r.uniform(0, 6.28); d = r.uniform(140, 360)
        b += estrela(400 + math.cos(a) * d, 400 + math.sin(a) * d, r.randint(14, 30), r.choice(["#FFF3C4", "#F7C948", "#FFFFFF"]), r.randint(0, 45))
    return svg(b, 800, 800, defs)

def estouro_pop():
    pts = []
    for k in range(24):
        a = k * math.pi / 12; rr = 300 if k % 2 == 0 else 190
        pts.append(f"{350+math.cos(a)*rr:.0f},{350+math.sin(a)*rr:.0f}")
    b = (f'<polygon points="{" ".join(pts)}" fill="#FFFFFF" stroke="{OL}" stroke-width="{OW}" stroke-linejoin="round"/>'
         f'<text x="350" y="400" text-anchor="middle" {FONTE} font-size="150" fill="#F2907E" stroke="{OL}" stroke-width="8" paint-order="stroke">POP!</text>')
    return svg(b, 700, 700)

def numero(txt, tam=220):
    """número dourado com contorno escuro e brilho, como o +1 / 54.300 da referência"""
    w = int(tam * 0.62 * len(txt) + tam * 0.6); h = int(tam * 1.5)
    defs = ('<linearGradient id="ng" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A0"/><stop offset=".55" stop-color="#F7C948"/>'
            '<stop offset="1" stop-color="#E09A2A"/></linearGradient>' + brilho_def("nb", "#FFE38A"))
    t = f'x="{w/2:.0f}" y="{h*0.68:.0f}" text-anchor="middle" {FONTE} font-size="{tam}"'
    b = (f'<ellipse cx="{w/2:.0f}" cy="{h/2:.0f}" rx="{w*0.55:.0f}" ry="{h*0.55:.0f}" fill="url(#nb)" opacity=".7"/>'
         f'<text {t} fill="none" stroke="{OL}" stroke-width="{tam*0.12:.0f}" stroke-linejoin="round">{txt}</text>'
         f'<text {t} fill="url(#ng)">{txt}</text>')
    return svg(b, w, h, defs)

def lupa():
    """anel de lupa: o centro fica vazado pra mostrar o detalhe ampliado por baixo"""
    b = (f'<circle cx="360" cy="360" r="300" fill="#FFFFFF" fill-opacity=".08"/>'
         f'<path d="M150 230 Q200 130 320 100" fill="none" stroke="#FFFFFF" stroke-width="26" stroke-linecap="round" opacity=".55"/>'
         f'<circle cx="360" cy="360" r="318" fill="none" stroke="{OL}" stroke-width="58"/>'
         f'<circle cx="360" cy="360" r="318" fill="none" stroke="#F7C948" stroke-width="40"/>'
         f'<circle cx="360" cy="360" r="318" fill="none" stroke="#FFE9A0" stroke-width="10" stroke-dasharray="160 900" transform="rotate(200 360 360)"/>')
    return svg(b, 720, 720)

def holofote():
    defs = holofote_def()
    b = (f'<path d="M420 -40 L660 -40 L960 1700 L120 1700 Z" fill="url(#hf)"/>'
         f'<ellipse cx="540" cy="1700" rx="440" ry="70" fill="#FFF6D8" opacity=".25"/>')
    return svg(b, defs=defs)

def confete():
    r = random.Random(30)
    cores = [P["rosa"], P["amarelo"], P["azulc"], P["verde"], P["lilas"], "#F2907E"]
    b = ""
    for _ in range(140):
        x, y = r.randint(0, W), r.randint(0, H); c = r.choice(cores); a = r.randint(0, 180)
        if r.random() < 0.6:
            b += f'<rect x="{x}" y="{y}" width="{r.randint(16,28)}" height="{r.randint(8,14)}" rx="3" fill="{c}" transform="rotate({a} {x} {y})"/>'
        else:
            b += f'<path d="M{x} {y} q12 -14 24 0 t24 0" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round" transform="rotate({a} {x} {y})"/>'
    return svg(b)

def ceu_de_baloes():
    r = random.Random(41)
    cores = [("#F2907E", "#D9705F"), ("#F7C948", "#DDAA2A"), ("#8EE3C8", "#62C4A6"), ("#B49BE0", "#937AC6"), ("#8DB6EC", "#6A97D6"), ("#F29BB8", "#D97898")]
    b = ""
    itens = sorted([(r.randint(40, W - 40), r.randint(60, 1300), r.randint(40, 120)) for _ in range(34)], key=lambda t: t[2])
    for x, y, rr in itens:
        c, cs = r.choice(cores); ry = rr * 1.18
        b += (f'<path d="M{x} {y+ry:.0f} C{x+20} {y+ry+200:.0f} {x-20} {y+ry+400:.0f} {x+r.randint(-40,40)} {y+ry+700:.0f}" fill="none" stroke="#FFFFFF" stroke-width="3" opacity=".8"/>'
              f'<ellipse cx="{x}" cy="{y}" rx="{rr}" ry="{ry:.0f}" fill="{c}" stroke="{OL}" stroke-width="{max(3, rr//18)}"/>'
              f'<path d="M{x+rr*0.5:.0f} {y-ry*0.55:.0f} Q{x+rr*0.95:.0f} {y} {x+rr*0.55:.0f} {y+ry*0.65:.0f}" fill="none" stroke="{cs}" stroke-width="{rr*0.18:.0f}" stroke-linecap="round" opacity=".6"/>'
              f'<ellipse cx="{x-rr*0.38:.0f}" cy="{y-ry*0.42:.0f}" rx="{rr*0.17:.0f}" ry="{ry*0.26:.0f}" fill="#FFFFFF" opacity=".6"/>')
    return svg(b)

def relogio():
    face = (f'<circle cx="250" cy="250" r="230" fill="#FFFFFF" stroke="#7E6BB0" stroke-width="30"/>'
            f'<circle cx="250" cy="250" r="246" fill="none" stroke="{OL}" stroke-width="{OW}"/>'
            + "".join(f'<rect x="244" y="44" width="12" height="{40 if i%3==0 else 22}" rx="6" fill="{OL}" transform="rotate({i*30} 250 250)"/>' for i in range(12))
            + f'<circle cx="250" cy="250" r="16" fill="{OL}"/>')
    hora = f'<rect x="238" y="120" width="24" height="150" rx="12" fill="{OL}"/>'
    minuto = f'<rect x="242" y="60" width="16" height="210" rx="8" fill="{P["vermelho"]}" stroke="{OL}" stroke-width="3"/>'
    return svg(face, 500, 500), svg(hora, 500, 500), svg(minuto, 500, 500)

# ======================================================================= GERAR
def gerar():
    feitos = []
    S = lambda p, c: feitos.append(salvar(p, c))
    S("cenarios/maternidade.svg", cenario_maternidade())
    S("cenarios/esquina.svg", cenario_esquina())
    S("cenarios/cozinha-dona-cida.svg", cenario_cozinha_dona_cida())
    S("cenarios/quarto-noite.svg", cenario_quarto_noite())
    S("cenarios/telhados-noite.svg", cenario_telhados_noite())
    S("cenarios/cidade-de-cima.svg", cidade_de_cima())
    S("cenarios/split-escola.svg", painel_escola())
    S("cenarios/split-cozinha.svg", painel_cozinha())
    S("cenarios/split-janelas.svg", painel_janelas())
    S("closes/close-pulso-bebe.svg", close_pulso_bebe())
    S("closes/close-pulso-dona-cida-noite.svg", close_pulso_dona_cida("noite"))
    S("closes/close-pulso-dona-cida-manha.svg", close_pulso_dona_cida("manha"))
    for p, c in poses_novas().items():
        S(p, c)
    S("personagens/cenas/crianca-quase-voando.svg", crianca_quase_voando())
    S("efeitos/lampada-ideia.svg", lampada())
    S("efeitos/faiscas.svg", faiscas())
    S("efeitos/pop.svg", estouro_pop())
    S("efeitos/lupa.svg", lupa())
    S("efeitos/holofote.svg", holofote())
    S("efeitos/confete.svg", confete())
    S("efeitos/ceu-de-baloes.svg", ceu_de_baloes())
    face, hora, minuto = relogio()
    S("efeitos/relogio.svg", face); S("efeitos/relogio-ponteiro-hora.svg", hora); S("efeitos/relogio-ponteiro-minuto.svg", minuto)
    S("efeitos/fio-de-luz.svg", fio_de_luz_svg([(160, 1560), (420, 1250), (380, 900), (700, 700), (1000, 380)], W, H))
    S("efeitos/fio-de-luz-telhados.svg", fio_de_luz_svg([(330, 1410), (900, 1000), (1600, 1150), (2300, 950), (2910, 1410)], 3240, H))
    S("efeitos/fios-de-luz-cidade.svg", fios_cidade())
    for n in ("+1", "+250", "+900", "0", "1", "12", "87", "340"):
        nome = n.replace("+", "mais-")
        S(f"efeitos/numeros/{nome}.svg", numero(n))
    json.dump(ANCORAS, open(os.path.join(ASSETS, "ancoras-ep02.json"), "w"), indent=1)
    return feitos

def exportar_png(feitos):
    for p in feitos:
        src = os.path.join(ASSETS, p)
        dst = os.path.join(RAIZ, "png", "ep02", p.replace(".svg", ".png"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["rsvg-convert", src, "-o", dst], check=True)

if __name__ == "__main__":
    f = gerar()
    exportar_png(f)
    print(len(f), "assets")
