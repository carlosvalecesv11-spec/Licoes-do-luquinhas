"""Foto de perfil oficial: Lucas fazendo ✌️ (paz e amor), olhando pra câmera."""
import importlib.util, subprocess, math, os
AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("t", os.path.join(AQUI, "lucas.py")); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
C, CX, OL, OW = t.C, t.CX, t.OL, t.OW

BRACO = (100, 60)   # braço direito levantado ao lado do rosto
t.POSES["paz"] = ((8, -8), BRACO, 3, False)

def mao_paz():
    ox, oy = CX + 112, 516
    r1 = math.radians(BRACO[0]); r2 = math.radians(BRACO[0] + BRACO[1])
    ex, ey = ox + math.sin(r1) * 118, oy + math.cos(r1) * 118
    hx, hy = ex + math.sin(r2) * 100, ey + math.cos(r2) * 100
    up = math.atan2(hy - ey, hx - ex)          # direção do antebraço
    s = ""
    for da in (-0.3, 0.3):                   # indicador e médio em V
        a = up + da
        s += t.gomo(hx + math.cos(a) * 8, hy + math.sin(a) * 8, hx + math.cos(a) * 74, hy + math.sin(a) * 74, 12, C["pele"])
    s += f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="30" fill="{C["pele"]}" stroke="{OL}" stroke-width="{OW}"/>'
    s = f'<g transform="translate({hx:.1f} {hy:.1f}) scale(1.35) translate({-hx:.1f} {-hy:.1f})">{s}</g>'
    return f'<g transform="translate({CX} 1060) scale({t.CORPO_K}) translate({-CX} -1060)">{s}</g>'

def nuvem(x, y, k):
    return (f'<g transform="translate({x} {y}) scale({k})"><path d="M-110 30 Q-120 -14 -66 -16 Q-56 -64 0 -60 Q52 -84 82 -36 Q136 -40 126 30 Z" '
            f'fill="#FFFFFF" stroke="#2C2F45" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-70 14 Q0 26 80 14" fill="none" stroke="#DCEAF6" stroke-width="10" stroke-linecap="round"/></g>')

def estrela(x, y, r):
    pts = " ".join(f"{x+math.cos(math.pi*(i/5)-math.pi/2)*(r if i%2==0 else r*0.45):.1f},{y+math.sin(math.pi*(i/5)-math.pi/2)*(r if i%2==0 else r*0.45):.1f}" for i in range(10))
    return (f'<polygon points="{pts}" fill="#F7C948" stroke="#2C2F45" stroke-width="6" stroke-linejoin="round" transform="rotate(12 {x} {y})"/>'
            f'<circle cx="{x-r*0.2:.0f}" cy="{y-r*0.25:.0f}" r="{r*0.15:.0f}" fill="#FFF3C4"/>')

def perfil():
    corpo = t.lucas("paz", "alegre") + mao_paz()
    cx, cy = 540, 540
    raios = "".join(f'<path d="M{cx} {cy} L{cx+math.cos(a)*1100:.0f} {cy+math.sin(a)*1100:.0f} L{cx+math.cos(a+0.11)*1100:.0f} {cy+math.sin(a+0.11)*1100:.0f} Z" fill="#FFFFFF" opacity=".13"/>'
                    for a in [i * math.pi / 11 for i in range(22)])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">'
            f'<defs><radialGradient id="bg" cx="0.5" cy="0.5" r="0.7"><stop offset="0" stop-color="#9ACBEE"/><stop offset="1" stop-color="#4E8BD0"/></radialGradient></defs>'
            f'<rect width="1080" height="1080" fill="url(#bg)"/>{raios}'
            f'{nuvem(250, 230, 1.15)}{nuvem(860, 390, 0.85)}{estrela(820, 190, 78)}'
            f'<g transform="translate(470 1078) scale(2.0) translate(-300 -720)">{corpo}</g></svg>')

if __name__ == "__main__":
    d = os.path.join(AQUI, "..", "assets", "perfil"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "foto-de-perfil.svg"); open(p, "w").write(perfil())
    subprocess.run(["rsvg-convert", "-w", "1080", p, "-o", p.replace(".svg", ".png")], check=True)
    print("ok")
