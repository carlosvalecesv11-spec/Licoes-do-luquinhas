"""Prévia do EP02 plano a plano: monta um quadro-chave de cada plano do roteiro com os assets
(cenário, personagens, balões, efeitos e legenda) e salva em png/ep02/planos/ + uma folha geral.
Serve de guia de montagem no CapCut/editor. Rode: python3 ferramentas/previa_ep02.py"""
import os, re, json, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.join(AQUI, "..")
A = os.path.join(RAIZ, "assets")
OUT = os.path.join(RAIZ, "png", "ep02", "planos")
W, H = 1080, 1920
ANC = json.loads(open(os.path.join(RAIZ, "compositor", "ancoras.js")).read().split("=", 1)[1].strip().rstrip(";"))
ANC2 = json.load(open(os.path.join(A, "ancoras-ep02.json")))

def ler(src):
    s = open(os.path.join(A, src)).read()
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    corpo = s[s.index(">", s.index("<svg")) + 1: s.rindex("</svg>")]
    # ids únicos por camada (gradientes/filtros não colidem)
    tag = re.sub(r"\W", "", src)[-18:]
    corpo = re.sub(r'id="([^"]+)"', lambda m: f'id="{tag}{m.group(1)}"', corpo)
    corpo = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{tag}{m.group(1)})', corpo)
    return vb, corpo

class Quadro:
    def __init__(self):
        self.camadas = []; self.defs = ""; self.n = 0
    def img(self, src, x, y, w=None, h=None, blur=0, op=1, flipx=False, flipy=False, sat=None):
        vb, corpo = ler(src)
        if w is None and h is None:
            w, h = vb[2], vb[3]
        elif w is None:
            w = h * vb[2] / vb[3]
        elif h is None:
            h = w * vb[3] / vb[2]
        filt = ""
        if blur or sat is not None:
            self.n += 1; fid = f"f{self.n}"
            fe = f'<feGaussianBlur stdDeviation="{blur}"/>' if blur else ""
            if sat is not None:
                fe += f'<feColorMatrix type="saturate" values="{sat}"/>'
            self.defs += f'<filter id="{fid}" x="-10%" y="-10%" width="120%" height="120%">{fe}</filter>'
            filt = f' filter="url(#{fid})"'
        tr = ""
        if flipx or flipy:
            tr = f' transform="translate({x + (w if flipx else 0):.0f} {y + (h if flipy else 0):.0f}) scale({-1 if flipx else 1} {-1 if flipy else 1}) translate({-x:.0f} {-y:.0f})"'
        self.camadas.append(f'<g{tr} opacity="{op}"{filt}><svg x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" '
                            f'viewBox="{" ".join(str(v) for v in vb)}" preserveAspectRatio="none" overflow="visible">{corpo}</svg></g>')
        return self
    def fundo(self, src, blur=6, sat=None, dx=0, zoom=1.0):
        vb, _ = ler(src)
        h = H * zoom; w = h * vb[2] / vb[3]
        return self.img(src, (W - w) / 2 + dx, (H - h) / 2, w, h, blur=blur, sat=sat)
    def pers(self, src, x, y, h, blur=0, flip=False):
        """x = centro, y = pés, h = altura do sprite (1100 unidades)"""
        k = h / 1100
        self.img("personagens/" + src, x - 300 * k, y - 1072 * k, 600 * k, h, blur=blur, flipx=flip)
        return self
    def balao(self, pulso, cor, tam, k):
        """pulso = ponto na tela; k = escala do balão (1 = personagem de 1100)"""
        hx, hy = pulso
        self.img(f"efeitos/balao/balao-{cor}-{tam}.svg", hx - 260 * k, hy - 1100 * k, 520 * k, 1100 * k,
                 flipy=(tam == "murcho") and False)
        return self
    def balao_pers(self, src, x, y, h, mao, cor, tam, kb=1.0):
        k = h / 1100
        ax, ay = ANC[src][mao]
        self.balao((x - 300 * k + ax * k, y - 1072 * k + ay * k), cor, tam, k * kb)
        return self
    def rect(self, cor, op):
        self.camadas.append(f'<rect width="{W}" height="{H}" fill="{cor}" opacity="{op}"/>'); return self
    def vinheta(self, forte=0.55):
        self.n += 1
        self.defs += (f'<radialGradient id="v{self.n}" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#151834" stop-opacity="0"/>'
                      f'<stop offset="1" stop-color="#151834" stop-opacity="{forte}"/></radialGradient>')
        self.camadas.append(f'<rect width="{W}" height="{H}" fill="url(#v{self.n})"/>'); return self
    def legenda(self, txt, y=1560):
        partes = re.split(r"(\*[^*]+\*)", txt)
        spans = "".join(f'<tspan fill="#F7C948">{p[1:-1]}</tspan>' if p.startswith("*") else f'<tspan>{p}</tspan>' for p in partes if p)
        self.camadas.append(f'<text xml:space="preserve" x="540" y="{y}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="100" '
                            f'fill="#FFFFFF" stroke="#2E2A36" stroke-width="16" paint-order="stroke" stroke-linejoin="round">{spans}</text>')
        return self
    def texto(self, txt, y, tam=84, cor="#FFFFFF"):
        self.camadas.append(f'<text xml:space="preserve" x="540" y="{y}" text-anchor="middle" font-family="&apos;Baloo 2&apos;" font-weight="800" font-size="{tam}" '
                            f'fill="{cor}" stroke="#2E2A36" stroke-width="12" paint-order="stroke" stroke-linejoin="round">{txt}</text>')
        return self
    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{self.defs}</defs>'
                f'<clipPath id="tela"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#tela)">{"".join(self.camadas)}</g></svg>')

def plano(n):
    q = Quadro()
    if n == 1:
        q.fundo("cenarios/praca.svg", 3).img("efeitos/ceu-de-baloes.svg", 0, -200)
        for (s, x, c, t) in [("figurantes/figurante-02.svg", 230, "menta", "grande"), ("figurantes/figurante-07.svg", 830, "rosa", "medio")]:
            q.balao_pers(s, x, 1700, 820, "d" if "02" in s else "e", c, t); q.pers(s, x, 1700, 820)
        q.legenda("*Nesse* lugar,")
    elif n == 2:
        q.fundo("cenarios/maternidade.svg", 10)
        px, py = ANC2["closes/close-pulso-bebe.svg"]["pulso"]
        q.balao((px, py), "coral", "medio", 1.0).img("closes/close-pulso-bebe.svg", 0, 0)
        q.img("efeitos/pop.svg", 80, 200, 300).img("efeitos/faiscas.svg", px - 460, 120, 700, op=.8)
        q.legenda("nasce com um *balão*")
    elif n == 3:
        q.fundo("cenarios/praca.svg", 12).pers("figurantes/figurante-03-fechado.svg", 400, 2350, 2400)
        q.img("efeitos/fio-de-luz.svg", 380, -300).legenda("alguém *pensa* em você")
    elif n == 4:
        q.fundo("cenarios/rua.svg", 10).img("efeitos/fio-de-luz.svg", 0, 0, op=.6, flipx=True)
        q.balao_pers("figurantes/figurante-04.svg", 560, 1900, 1500, "e", "lilas", "grande")
        q.pers("figurantes/figurante-04.svg", 560, 1900, 1500).img("efeitos/numeros/mais-1.svg", 140, 260, 360)
        q.legenda("ele *enche*")
    elif n == 5:
        q.fundo("cenarios/rua.svg", 6)
        for i, (s, x, c) in enumerate([("figurantes/figurante-01.svg", 200, "azul"), ("figurantes/figurante-03.svg", 540, "coral"), ("figurantes/figurante-08.svg", 880, "menta")]):
            q.balao_pers(s, x, 1760, 900, "e", c, "gigante")
        for s, x in [("figurantes/figurante-01.svg", 200), ("figurantes/figurante-03.svg", 540), ("figurantes/figurante-08.svg", 880)]:
            q.pers(s, x, 1760, 900)
        q.img("efeitos/numeros/mais-250.svg", 40, 120, 400).img("efeitos/numeros/mais-900.svg", 600, 60, 440)
        q.legenda("balão *gigante*")
    elif n == 6:
        q.fundo("cenarios/praca.svg", 8).img("personagens/cenas/crianca-quase-voando.svg", 0, 0)
        q.legenda("quase sai *voando*")
    elif n == 7:
        q.fundo("cenarios/esquina.svg", 2, sat=0.15).vinheta(.7).legenda("Mas tinha a *Dona Cida*")
    elif n == 8:
        q.img("closes/close-pulso-dona-cida-noite.svg", 0, 0)
        px, py = ANC2["closes/close-pulso-dona-cida-noite.svg"]["pulso"]
        q.img("efeitos/balao/balao-lilas-murcho.svg", px - 260 * 1.3, py, 520 * 1.3, 1100 * 1.3, flipy=True)
        q.img("efeitos/lupa.svg", px - 330, py - 330, 660).img("efeitos/numeros/0.svg", 660, 360, 300)
        q.legenda("o mais *murcho*")
    elif n == 9:
        q.fundo("cenarios/cozinha-dona-cida.svg", 0, zoom=1.05).vinheta(.4).legenda("Morava *sozinha*")
    elif n == 10:
        q.fundo("cenarios/rua.svg", 10)
        q.pers("dona-cida/dona-cida-parado-preocupado.svg", 540, 1880, 1500)
        q.img("props/bolsa.svg", 520, 1420, 360)
        q.pers("figurantes/figurante-05.svg", 1180, 2600, 2600, blur=14)
        q.legenda("pra ninguém *ver*")
    elif n == 11:
        q.fundo("cenarios/rua.svg", 12).pers("lucas/lucas-parado-surpreso.svg", 540, 3300, 3600)
        q.legenda("Mas o *Lucas* viu.")
    elif n == 12:
        q.fundo("cenarios/rua.svg", 12).pers("lucas/lucas-parado-feliz.svg", 540, 2500, 2400)
        q.img("efeitos/faiscas.svg", 240, 0, 600, op=.8).img("efeitos/lampada-ideia.svg", 380, 80, 320)
        q.legenda("teve uma *ideia*")
    elif n == 13:
        q.img("cenarios/quarto-noite.svg", 0, 0).img("efeitos/relogio.svg", 690, 560, 280)
        q.img("efeitos/relogio-ponteiro-hora.svg", 690, 560, 280).img("efeitos/relogio-ponteiro-minuto.svg", 690, 560, 280)
        q.img("personagens/lucas/lucas-deitado-sonhando.svg", 0, 0).vinheta(.35)
        q.legenda("ele *pensava* nela")
    elif n == 14:
        q.img("cenarios/telhados-noite.svg", -1100, 0).img("efeitos/fio-de-luz-telhados.svg", -1100, 0)
        q.legenda("De *propósito*.")
    elif n == 15:
        q.img("closes/close-pulso-dona-cida-manha.svg", 0, 0)
        px, py = ANC2["closes/close-pulso-dona-cida-manha.svg"]["pulso"]
        q.balao((px, py), "lilas", "pequeno", 1.3).img("closes/close-pulso-dona-cida-manha.svg", 0, 0, op=0)
        q.img("efeitos/numeros/mais-1.svg", 640, 220, 340).img("efeitos/faiscas.svg", 120, 60, 560, op=.6)
        q.legenda("começou a *encher*")
    elif n == 16:
        q.img("cenarios/split-escola.svg", 0, 0).img("cenarios/split-cozinha.svg", 0, 640).img("cenarios/split-janelas.svg", 0, 1280)
        q.camadas.append('<rect x="0" y="634" width="1080" height="12" fill="#FFFFFF"/><rect x="0" y="1274" width="1080" height="12" fill="#FFFFFF"/>')
        q.legenda("pros *vizinhos*", 1240)
    elif n == 17:
        q.img("cenarios/cidade-de-cima.svg", 0, 0).img("efeitos/fios-de-luz-cidade.svg", 0, 0).vinheta(.4)
        q.legenda("a cidade *inteira*", 1820)
    elif n == 18:
        q.img("efeitos/holofote.svg", 0, 0)
        q.rect("#151834", 1).img("efeitos/holofote.svg", 0, 0)
        q.balao((540, 1900), "lilas", "gigante", 1.55).img("efeitos/numeros/340.svg", 240, 140, 600)
        q.legenda("Um mês *depois*,")
    elif n == 19:
        q.fundo("cenarios/praca.svg", 5)
        for s, x in [("figurantes/figurante-06.svg", 140), ("figurantes/figurante-08.svg", 940)]:
            q.pers(s, x, 1560, 640)
        q.balao_pers("dona-cida/dona-cida-acenando-feliz.svg", 540, 1840, 1200, "d", "lilas", "gigante", 1.3)
        q.pers("dona-cida/dona-cida-acenando-feliz.svg", 540, 1840, 1200).img("efeitos/confete.svg", 0, 0)
        q.legenda("o *maior* balão")
    elif n == 20:
        q.fundo("cenarios/praca.svg", 14).img("efeitos/faiscas.svg", 140, 220, 800, op=.5)
        q.pers("dona-cida/dona-cida-parado-emocionado.svg", 540, 3700, 4000)
        q.legenda("nunca contou *por quê*")
    elif n == 21:
        q.img("cenarios/noite-bokeh.svg", 0, 0)
        q.texto("Pensar em alguém", 780, 92).texto("não custa nada.", 880, 92)
        q.texto("Mas pra quem", 1040, 92).texto("tá sozinho,", 1140, 92).texto("muda tudo.", 1260, 110, "#F7C948")
    elif n == 22:
        q.fundo("cenarios/rua.svg", 12).pers("lucas/lucas-parado-feliz.svg", 540, 2700, 2900)
        q.legenda("Comenta o *nome*")
    return q

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    arqs = []
    for n in range(1, 23):
        s = os.path.join(OUT, f"plano-{n:02d}.svg"); p = s.replace(".svg", ".png")
        open(s, "w").write(plano(n).svg())
        subprocess.run(["rsvg-convert", s, "-o", p], check=True); os.remove(s)
        arqs.append(p)
    subprocess.run(["montage", *arqs, "-tile", "6x4", "-geometry", "300x533+6+6", "-background", "#FBF6EC",
                    os.path.join(RAIZ, "previews", "ep02-planos.png")], check=True)
    print("ok")
