# Lições do Lucas — guia pro Claude Code

Canal de animação 2D (TikTok, Reels, Shorts). Cada episódio apresenta **uma cidade com uma regra estranha** ("Nesse lugar, …")
e termina com uma lição. O Lucas é o mascote: menino de camiseta amarela com bolso, bermuda jeans clara e tênis branco com coral.

## Estrutura
- `assets/` — tudo em SVG: `personagens/` (lucas, dona-cida, pipoca, figurantes), `cenarios/`, `efeitos/` (balões, luz/grão), `props/`, `perfil/`, `banner-tiktok/`, `fontes/`.
- `ferramentas/` — geradores em Python (`lucas.py`, `gerar_assets.py`, `efeitos_balao.py`, `perfil.py`, `banner_tiktok.py`, `fundo_perfil_tiktok.py`) e `render_episodio.py`.
- `compositor/episodio.html` — monta o vídeo a partir de `episodios/<ep>/cenas.json`. `compositor/ancoras.js` diz onde fica a mão de cada personagem (pra prender balão no pulso).
- `episodios/<ep>/` — `cenas.json` (o vídeo), `roteiro.md` (texto da narração), e opcionalmente `narracao.mp3` e `trilha.mp3`.
- `render/` — saída dos vídeos (fica fora do git).

## Comandos
```
pip install playwright && playwright install chromium     # 1ª vez (precisa também de ffmpeg)
python3 ferramentas/render_episodio.py ep02-balao-no-pulso # gera render/ep02-balao-no-pulso/ep02-balao-no-pulso.mp4
python3 ferramentas/lucas.py                               # redesenha o Lucas (todas as poses/expressões)
python3 ferramentas/gerar_assets.py                        # redesenha cenários, figurantes, Dona Cida, logo
python3 ferramentas/efeitos_balao.py                       # balões + ancoras.js (rode depois de mexer em personagens)
npx serve .   →  /compositor/episodio.html?ep=ep02-balao-no-pulso&t=10   # ver um quadro no navegador
```

## Narração
- Quando o usuário mandar um áudio de narração, salve como `episodios/<ep>/narracao.mp3` e renderize de novo.
- Se a narração não bater com as cenas, ajuste `"duracao"` de cada cena no `cenas.json` (em segundos) usando os tempos reais da fala
  (dá pra medir com `ffmpeg -i narracao.mp3 -af silencedetect=n=-35dB:d=0.4 -f null -`). Sem `"duracao"`, a cena dura palavras ÷ 2,6 + 0,7 s.

## Formato do `cenas.json`
Cada cena: `fundo` (nome de `assets/cenarios`), `desfoque`, `texto` (narração; `*palavra*` fica amarela na legenda), `zoom` [início, fim], `foco`,
`licao` (texto grande no centro, usado no final) e `itens`, desenhados na ordem:
- `{"tipo":"pers","id":"lu","src":"lucas/lucas-parado-feliz.svg","x":540,"y":1790,"h":1000}` — x = centro, y = pés, h = altura (tela 1080×1920)
- `{"tipo":"balao","de":"lu","mao":"e","cor":"coral","tam":"medio","crescer":[1,1.4]}` — cores: coral, amarelo, menta, lilas, azul, rosa; tamanhos: murcho, pequeno, medio, grande, gigante. Coloque antes do personagem pra ficar atrás dele.
- `{"tipo":"prop","src":"props/bolsa.svg","x":640,"y":1540,"w":280}` — x = centro, y = topo

## Referência de ritmo e efeitos
`referencias/` tem os vídeos de referência do usuário. O padrão é: imagem nova a cada 1–2 s, close em objeto, lupa de detalhe,
números flutuando (+1, +100), brilho/partículas, punch-in no rosto, primeiro plano desfocado, whip pan, tela dividida, time-lapse.
`episodios/<ep>/roteiro.md` traz o roteiro plano a plano com o efeito de cada plano. O `cenas.json` do EP02 é da versão antiga e
não segue esse ritmo: o usuário monta os vídeos; use os assets e o roteiro como base.

## Regras de estilo (não mudar sem o usuário pedir)
- Traço do vídeo de referência: contorno fino azul-marinho #2C2F45, braços em gomos, olhos grandes, cores pastel, fundo desfocado.
- Lucas sempre com a mesma roupa (camiseta amarela #F2C45A). Ninguém mais no elenco usa amarelo.
- Toda história começa com "Nesse lugar," e a estrela é a cidade, não o Lucas.
- Legenda: 1 a 3 palavras por vez, Baloo 2 ExtraBold, palavra-chave em amarelo. Vídeos de 60 a 75 s.
- **Repositório público:** nunca adicionar fotos reais do Lucas ou da família.
