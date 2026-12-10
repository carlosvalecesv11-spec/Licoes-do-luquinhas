"""Renderiza o EP03 (compositor/ep03.html) com narração + trilha.
    python3 ferramentas/render_ep03.py                 # vídeo inteiro → render/ep03-pedras-no-bolso/
    python3 ferramentas/render_ep03.py --folha         # só uma folha com um quadro de cada plano
Antes: python3 ferramentas/audio_ep03.py (se mudar as falas)."""
import asyncio, base64, io, os, subprocess, sys
from render_episodio import RAIZ, servidor

EP = "ep03-pedras-no-bolso"
FPS = 30
SAIDA = os.path.join(RAIZ, "render", EP)
JPG = "(t) => { window.quadro(t); return document.getElementById('tela').toDataURL('image/jpeg', .92).split(',')[1]; }"

async def abrir(p, porta):
    nav = await p.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
    pg = await nav.new_page(viewport={"width": 1080, "height": 1920})
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    await pg.goto(f"http://127.0.0.1:{porta}/compositor/ep03.html")
    try:
        await pg.wait_for_function("window.PRONTO===true", timeout=90000)
    except Exception:
        raise SystemExit(f"página não carregou: {erros}")
    return nav, pg

async def folha(p, porta):
    from PIL import Image
    nav, pg = await abrir(p, porta)
    tempos = await pg.evaluate("INI.map((a, i) => a + ((INI[i+1] ?? TOTAL) - a) * .85)")
    F = Image.new("RGB", (8 * 270, ((len(tempos) + 7) // 8) * 480))
    for i, t in enumerate(tempos):
        im = Image.open(io.BytesIO(base64.b64decode(await pg.evaluate(JPG, t))))
        F.paste(im.resize((270, 480)), ((i % 8) * 270, (i // 8) * 480))
    F.save(os.path.join(SAIDA, "folha.jpg"), quality=90)
    await nav.close()

async def parte(p, porta, a, b, arq):
    nav, pg = await abrir(p, porta)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", arq], stdin=subprocess.PIPE)
    for i in range(a, b):
        ff.stdin.write(base64.b64decode(await pg.evaluate(JPG, i / FPS)))
    ff.stdin.close(); ff.wait()
    await nav.close()

async def main():
    from playwright.async_api import async_playwright
    os.makedirs(SAIDA, exist_ok=True)
    srv = servidor(); porta = srv.server_address[1]
    async with async_playwright() as p:
        if "--folha" in sys.argv:
            await folha(p, porta); return
        nav, pg = await abrir(p, porta); total = await pg.evaluate("TOTAL"); await nav.close()
        n = int(total * FPS); meio = n // 2
        partes = [os.path.join(SAIDA, f"parte{i}.mp4") for i in (1, 2)]
        await asyncio.gather(parte(p, porta, 0, meio, partes[0]), parte(p, porta, meio, n, partes[1]))
    lista = os.path.join(SAIDA, "partes.txt")
    open(lista, "w").write("".join(f"file '{x}'\n" for x in partes))
    ep = os.path.join(RAIZ, "episodios", EP)
    mp4 = os.path.join(SAIDA, EP + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista,
                    "-i", os.path.join(ep, "narracao.mp3"), "-i", os.path.join(ep, "trilha.mp3"),
                    "-filter_complex", "[2:a]volume=0.5[m];[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4], check=True)
    for x in partes + [lista]:
        os.remove(x)
    print("pronto:", mp4)

if __name__ == "__main__":
    asyncio.run(main())
