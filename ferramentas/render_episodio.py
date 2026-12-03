"""Renderiza um episódio em MP4 1080×1920.

Uso:
    python3 ferramentas/render_episodio.py ep02-balao-no-pulso            # 30 fps
    python3 ferramentas/render_episodio.py ep02-balao-no-pulso --fps 24

Se existir episodios/<ep>/narracao.(mp3|m4a|wav), o áudio entra no vídeo.
Se existir episodios/<ep>/trilha.(mp3|m4a|wav), entra baixinho por baixo da narração.
Saída: render/<ep>/<ep>.mp4 + legendas.srt (tempos de cada fala, pra gravar a narração no ritmo certo).

Precisa de: python3, playwright (pip install playwright && playwright install chromium) e ffmpeg."""
import argparse, asyncio, functools, http.server, os, shutil, subprocess, threading, glob

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

def servidor():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RAIZ)
    h.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

def srt(cenas, caminho):
    def ts(s):
        ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    with open(caminho, "w") as f:
        for i, c in enumerate(cenas, 1):
            f.write(f"{i}\n{ts(c['inicio'])} --> {ts(c['inicio'] + c['duracao'])}\n{c['texto']}\n\n")

async def render(ep, fps, chrome):
    from playwright.async_api import async_playwright
    srv = servidor(); porta = srv.server_address[1]
    saida = os.path.join(RAIZ, "render", ep); quadros = os.path.join(saida, "quadros")
    shutil.rmtree(quadros, ignore_errors=True); os.makedirs(quadros)
    async with async_playwright() as p:
        opts = {"executable_path": chrome} if chrome else {}
        nav = await p.chromium.launch(**opts)
        pg = await nav.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto(f"http://127.0.0.1:{porta}/compositor/episodio.html?ep={ep}&t=0")
        await pg.wait_for_function("window.PRONTO===true", timeout=120000)
        info = await pg.evaluate("window.EP_INFO")
        total = info["total"]; n = int(total * fps)
        print(f"{ep}: {total:.1f} s, {n} quadros")
        tela = pg.locator("#tela")
        inicios = [c["inicio"] for c in info["cenas"]]
        for i in range(n):
            t = i / fps
            await pg.evaluate(f"window.quadro({t})")
            if any(abs(t - x) < 1 / fps for x in inicios):          # cena nova: espera as imagens carregarem
                await pg.evaluate("window.esperarImagens()"); await pg.wait_for_timeout(120)
            await tela.screenshot(path=os.path.join(quadros, f"{i:05d}.jpg"), type="jpeg", quality=92)
            if i % (fps * 5) == 0:
                print(f"  {t:5.1f} s")
        await nav.close()
    srv.shutdown()
    srt(info["cenas"], os.path.join(saida, "legendas.srt"))
    mp4 = os.path.join(saida, f"{ep}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", os.path.join(quadros, "%05d.jpg")]
    pasta = os.path.join(RAIZ, "episodios", ep)
    narr = next(iter(sorted(glob.glob(os.path.join(pasta, "narracao.*")))), None)
    trilha = next(iter(sorted(glob.glob(os.path.join(pasta, "trilha.*")))), None)
    if narr and trilha:
        cmd += ["-i", narr, "-i", trilha, "-filter_complex", "[2:a]volume=0.15[t];[1:a][t]amix=inputs=2:duration=first[a]", "-map", "0:v", "-map", "[a]"]
    elif narr:
        cmd += ["-i", narr, "-map", "0:v", "-map", "1:a"]
    elif trilha:
        cmd += ["-i", trilha, "-map", "0:v", "-map", "1:a", "-af", "volume=0.3"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    shutil.rmtree(quadros, ignore_errors=True)
    print("pronto:", mp4, "(com narração)" if narr else "(sem áudio — coloque narracao.mp3 na pasta do episódio e rode de novo)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH"), help="caminho de um Chrome já instalado (opcional)")
    a = ap.parse_args()
    asyncio.run(render(a.ep, a.fps, a.chrome))
