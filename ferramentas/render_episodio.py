"""Renderiza um episódio em MP4 1080×1920.

Uso:
    python3 ferramentas/render_episodio.py ep02-balao-no-pulso            # 30 fps
    python3 ferramentas/render_episodio.py ep02-balao-no-pulso --fps 24
    python3 ferramentas/render_episodio.py ep02-balao-no-pulso --quadros 1.0 12.5 40   # só tira fotos desses segundos (pra conferir)

Dois tipos de episódio:
  - com episodios/<ep>/planos.js  → animação plano a plano (compositor/planos.html), o jeito novo
  - só com episodios/<ep>/cenas.json → montagem simples antiga (compositor/episodio.html)

Som:
  - se existir ferramentas/sons_<epNN>.py (ex.: sons_ep02.py), ele gera os efeitos sonoros + trilha em render/<ep>/sons.wav
  - se existir episodios/<ep>/narracao.(mp3|m4a|wav), a narração entra por cima e os sons abaixam um pouco
  - se existir episodios/<ep>/trilha.(mp3|m4a|wav), entra baixinho no lugar da trilha gerada
Saída: render/<ep>/<ep>.mp4 + legendas.srt (tempos de cada fala, pra gravar a narração no ritmo certo).

Precisa de: python3, playwright (pip install playwright && playwright install chromium) e ffmpeg.
A fonte Baloo 2 (assets/fontes/) precisa estar instalada no sistema pros textos dentro dos SVGs (quadro-negro, POP!)."""
import argparse, asyncio, base64, functools, glob, http.server, os, shutil, subprocess, sys, threading

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CHROME_PADRAO = "/opt/pw-browsers/chromium"

def servidor():
    class Quieto(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k):
            pass
    h = functools.partial(Quieto, directory=RAIZ)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

def srt(falas, caminho):
    def ts(s):
        ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s_, ms = divmod(ms, 1000)
        return f"{h:02d}:{m:02d}:{s_:02d},{ms:03d}"
    with open(caminho, "w") as f:
        for i, c in enumerate(falas, 1):
            f.write(f"{i}\n{ts(c['inicio'])} --> {ts(c['inicio'] + c['duracao'])}\n{c['texto']}\n\n")

def opcoes_chrome(chrome):
    if chrome:
        return {"executable_path": chrome}
    if os.path.exists(CHROME_PADRAO):
        return {"executable_path": CHROME_PADRAO}
    return {}

# ------------------------------------------------------------------ episódio animado (planos.js)
async def render_planos(ep, fps, chrome, saida, quadros_teste=None, trabalhadores=3, fracao=None):
    from playwright.async_api import async_playwright
    srv = servidor(); porta = srv.server_address[1]
    url = f"http://127.0.0.1:{porta}/compositor/planos.html?ep={ep}&render=1&t=0"
    pasta_q = os.path.join(saida, "quadros"); shutil.rmtree(pasta_q, ignore_errors=True); os.makedirs(pasta_q)
    async with async_playwright() as p:
        nav = await p.chromium.launch(**opcoes_chrome(chrome))
        async def abrir():
            pg = await nav.new_page(viewport={"width": 1080, "height": 1920})
            pg.on("console", lambda m: print("  [navegador]", m.text) if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: print("  [erro na página]", e))
            await pg.goto(url)
            await pg.wait_for_function("window.PRONTO===true", timeout=180000)
            return pg
        pg = await abrir()
        info = await pg.evaluate("window.EP_INFO")
        total = info["total"]
        if fracao is not None:   # uma foto de cada plano, nessa fração da duração dele
            quadros_teste = [round(q["ini"] + fracao * (q["fim"] - q["ini"]), 2) for q in info["planos"]]
        if quadros_teste:
            for t in quadros_teste:
                await pg.evaluate(f"window.quadro({t})")
                b64 = (await pg.evaluate("window.capturar(.9)")).split(",", 1)[1]
                arq = os.path.join(saida, f"quadro-{t:06.2f}.jpg")
                open(arq, "wb").write(base64.b64decode(b64)); print(arq)
            await nav.close(); srv.shutdown(); return info, None
        n = int(round(total * fps))
        print(f"{ep}: {total:.1f} s, {n} quadros, {trabalhadores} páginas em paralelo")
        paginas = [pg] + [await abrir() for _ in range(trabalhadores - 1)]
        feitos = [0]
        async def trabalho(pagina, ids):
            for i in ids:
                await pagina.evaluate(f"window.quadro({i / fps})")
                b64 = (await pagina.evaluate("window.capturar(.93)")).split(",", 1)[1]
                with open(os.path.join(pasta_q, f"{i:05d}.jpg"), "wb") as f:
                    f.write(base64.b64decode(b64))
                feitos[0] += 1
                if feitos[0] % (fps * 5) == 0:
                    print(f"  {feitos[0]}/{n} quadros", flush=True)
        # cada página pega um trecho contínuo (o cache de imagens aproveita melhor)
        tam = -(-n // trabalhadores)
        await asyncio.gather(*[trabalho(pp, range(k * tam, min(n, (k + 1) * tam))) for k, pp in enumerate(paginas)])
        await nav.close()
    srv.shutdown()
    return info, pasta_q

# ------------------------------------------------------------------ episódio simples (cenas.json)
async def render_cenas(ep, fps, chrome, saida):
    from playwright.async_api import async_playwright
    srv = servidor(); porta = srv.server_address[1]
    quadros = os.path.join(saida, "quadros"); shutil.rmtree(quadros, ignore_errors=True); os.makedirs(quadros)
    async with async_playwright() as p:
        nav = await p.chromium.launch(**opcoes_chrome(chrome))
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
            if any(abs(t - x) < 1 / fps for x in inicios):
                await pg.evaluate("window.esperarImagens()"); await pg.wait_for_timeout(120)
            await tela.screenshot(path=os.path.join(quadros, f"{i:05d}.jpg"), type="jpeg", quality=92)
            if i % (fps * 5) == 0:
                print(f"  {t:5.1f} s")
        await nav.close()
    srv.shutdown()
    info["legendas"] = info["cenas"]
    return info, quadros

# ------------------------------------------------------------------ áudio + vídeo
def gerar_sons(ep, saida, total):
    gerador = os.path.join(RAIZ, "ferramentas", f"sons_{ep.split('-')[0]}.py")
    if not os.path.exists(gerador):
        return None
    wav = os.path.join(saida, "sons.wav")
    subprocess.run([sys.executable, gerador, wav, "--duracao", f"{total:.3f}"], check=True)
    return wav

def montar_video(ep, fps, saida, quadros, total):
    pasta = os.path.join(RAIZ, "episodios", ep)
    narr = next(iter(sorted(glob.glob(os.path.join(pasta, "narracao.*")))), None)
    trilha = next(iter(sorted(glob.glob(os.path.join(pasta, "trilha.*")))), None)
    sons = gerar_sons(ep, saida, total)
    mp4 = os.path.join(saida, f"{ep}.mp4")
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", os.path.join(quadros, "%05d.jpg")]
    audios = [a for a in (narr, sons, trilha) if a]
    for a in audios:
        cmd += ["-i", a]
    if audios:
        vol = {narr: 1.0, sons: 0.55 if narr else 1.0, trilha: 0.15 if narr else 0.3}
        partes = "".join(f"[{i+1}:a]volume={vol[a]}[a{i}];" for i, a in enumerate(audios))
        mix = "".join(f"[a{i}]" for i in range(len(audios)))
        cmd += ["-filter_complex", partes + f"{mix}amix=inputs={len(audios)}:duration=longest:normalize=0[a]", "-map", "0:v", "-map", "[a]",
                "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-t", f"{total:.3f}", "-movflags", "+faststart", mp4]
    subprocess.run(cmd, check=True)
    shutil.rmtree(quadros, ignore_errors=True)
    print("pronto:", mp4, "(com narração)" if narr else "(sem narração — coloque narracao.mp3 na pasta do episódio e rode de novo)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ep"); ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH"), help="caminho de um Chrome já instalado (opcional)")
    ap.add_argument("--quadros", type=float, nargs="*", help="só salva fotos desses segundos em render/<ep>/")
    ap.add_argument("--paginas", type=int, default=3, help="quantas páginas do navegador renderizam em paralelo")
    ap.add_argument("--planos", type=float, metavar="FRACAO", help="só salva uma foto de cada plano (0 = início, .5 = meio, 1 = fim)")
    a = ap.parse_args()
    saida = os.path.join(RAIZ, "render", a.ep); os.makedirs(saida, exist_ok=True)
    if os.path.exists(os.path.join(RAIZ, "episodios", a.ep, "planos.js")):
        info, quadros = asyncio.run(render_planos(a.ep, a.fps, a.chrome, saida, a.quadros, a.paginas, a.planos))
    else:
        info, quadros = asyncio.run(render_cenas(a.ep, a.fps, a.chrome, saida))
    if quadros:
        srt(info["legendas"], os.path.join(saida, "legendas.srt"))
        montar_video(a.ep, a.fps, saida, quadros, info["total"])
