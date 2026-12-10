# Lições do Lucas — guia pro Claude Code

Canal de animação 2D (TikTok, Reels, Shorts). Cada episódio apresenta **uma cidade com uma regra estranha** ("Nesse lugar, …")
e termina com uma lição. O Lucas é o mascote: menino de camiseta amarela com bolso, bermuda jeans clara e tênis branco com coral.

## Estilo atual (v5) — usar este
- **Antes de escrever roteiro:** leia `docs/guia-de-historia.md`.
- **Antes de montar qualquer vídeo:** leia `docs/padrao-visual.md` (proporção de planos abertos, etiqueta da regra, luz, elenco, ritmo, fechamento). Ferramentas prontas em `compositor/mundo.js`.
- **Animação:** boneco articulado em `compositor/rig.js` (cotovelo, joelho, frente e costas); as cabeças saem de
  `python3 ferramentas/cabecas_rig.py` (que usa o gerador do elenco) em `assets/rig/`.
- **Exemplo aprovado:** `compositor/estilo.js` + `ferramentas/teste_estilo.py` (planos de 1–2 s, cenário por plano,
  transições, efeitos sonoros, legenda palavra por palavra em Poppins, acabamento fosco com granulado).
  `VOZ=<pasta da voz piper> python3 ferramentas/teste_estilo.py audio` e depois `... video` → `render/teste-estilo/`.
- **Episódio completo no estilo atual:** EP03 O relógio — `compositor/base.js` (comum), `relogio-cenas.js` (cenários e poses),
  `relogio.js` (planos) e `ferramentas/relogio.py` (`audio`, `folha`, `video <parte> 4`, `juntar 4`). **Rascunho não aprovado** (o usuário disse que ainda falta muito): não usar como referência de qualidade.
- Alternar cena de dia e de noite; deixar planos abertos entre os closes.
- A voz Piper é só de teste (`pip install piper-tts`; modelo `vits-piper-pt_BR-faber-medium` nas releases do
  `k2-fsa/sherpa-onnx`). A narração final o usuário grava por fora.
- `compositor/episodio.html`, `cenas.json` e os sprites parados são o estilo antigo.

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
python3 ferramentas/elenco.py                              # redesenha Dona Cida, figurantes e Pipoca no traço do Lucas
python3 ferramentas/efeitos_balao.py                       # balões + ancoras.js (rode depois de mexer em personagens)
npx serve .   →  /compositor/episodio.html?ep=ep02-balao-no-pulso&t=10   # ver um quadro no navegador
```

## Narração
- Quando o usuário mandar um áudio de narração, salve como `episodios/<ep>/narracao.mp3` e renderize de novo.
- Se a narração não bater com as cenas, ajuste `"duracao"` de cada cena no `cenas.json` (em segundos) usando os tempos reais da fala
  (dá pra medir com `ffmpeg -i narracao.mp3 -af silencedetect=n=-35dB:d=0.4 -f null -`). Sem `"duracao"`, a cena dura palavras ÷ 2,6 + 0,7 s (estilo antigo; no estilo atual a referência é ≈ 3,3 palavras/s).

## Formato do `cenas.json`
Cada cena: `fundo` (nome de `assets/cenarios`), `desfoque`, `texto` (narração; `*palavra*` fica amarela na legenda), `zoom` [início, fim], `foco`,
`licao` (texto grande no centro, usado no final) e `itens`, desenhados na ordem:
- `{"tipo":"pers","id":"lu","src":"lucas/lucas-parado-feliz.svg","x":540,"y":1790,"h":1000}` — x = centro, y = pés, h = altura (tela 1080×1920)
- `{"tipo":"balao","de":"lu","mao":"e","cor":"coral","tam":"medio","crescer":[1,1.4]}` — cores: coral, amarelo, menta, lilas, azul, rosa; tamanhos: murcho, pequeno, medio, grande, gigante. Coloque antes do personagem pra ficar atrás dele.
- `{"tipo":"prop","src":"props/bolsa.svg","x":640,"y":1540,"w":280}` — x = centro, y = topo

## Como animar (OBRIGATÓRIO)
Leia `docs/guia-de-animacao.md` antes de montar qualquer vídeo. Nenhum personagem fica parado na frente do cenário:
câmera sempre em movimento, personagens respirando/piscando/andando/reagindo e interagindo, transição em toda troca de plano.
O roteiro de cada episódio (`episodios/<ep>/roteiro.md`) diz, plano a plano, a câmera, a ação, o efeito, a transição e o som.

## Referência de ritmo e efeitos
`referencias/` tem os vídeos de referência do usuário. O padrão é: imagem nova a cada 1–2 s, close em objeto, lupa de detalhe,
números flutuando (+1, +100), brilho/partículas, punch-in no rosto, primeiro plano desfocado, whip pan, tela dividida, time-lapse.
`episodios/<ep>/roteiro.md` traz o roteiro plano a plano com o efeito de cada plano. O `cenas.json` do EP02 é da versão antiga e
não segue esse ritmo: o usuário monta os vídeos; use os assets e o roteiro como base.

## Elenco
Todo mundo é desenhado com as MESMAS peças do Lucas (`ferramentas/elenco.py` importa `lucas.py`): contorno fino #2C2F45,
manga cobrindo o braço de cima, antebraço em gomo, mão redonda, rosto oval, olhos castanhos médios, tênis com detalhe.
Muda só idade/altura (crianca, adulto, adulta, idosa, idoso — todos na mesma escala, adulto é mais alto que o Lucas),
pele, cabelo, roupa e acessórios. Pra criar alguém novo, adicione uma entrada em `ELENCO` e o arquivo em `SPRITES`.
Folha com todo mundo: `previews/elenco.jpg`. Cabeças sempre saem desse gerador; no estilo atual o corpo é desenhado por `compositor/rig.js`.

## Assets do EP02 por plano (v2)
`python3 ferramentas/ep02_assets.py` gera tudo (SVG em `assets/`, PNG pronto pro editor em `png/ep02/`).
`python3 ferramentas/previa_ep02.py` monta um quadro de cada plano em `png/ep02/planos/` e a folha `previews/ep02-planos.png`.
Pontos do pulso nos closes (pra prender o balão): `assets/ancoras-ep02.json`.

| Plano | Cenário | Personagem / close | Efeitos |
|---|---|---|---|
| 1 | praca | figurantes com balão | ceu-de-baloes |
| 2 | maternidade (desfocada) | closes/close-pulso-bebe | balão, pop, faiscas |
| 3 | praca | figurante-03-fechado | fio-de-luz |
| 4 | rua | figurante-04 + balão | numeros/mais-1 |
| 5 | rua | figurantes 01/03/08 + balão gigante | mais-250, mais-900 |
| 6 | praca | cenas/crianca-quase-voando | — |
| 7 | esquina (dessaturada) | — | vinheta |
| 8 | — | closes/close-pulso-dona-cida-noite + balão murcho | lupa, numeros/0 |
| 9 | cozinha-dona-cida | — | — |
| 10 | rua | dona-cida-parado-preocupado + props/bolsa | figurante desfocado na frente |
| 11 | rua | lucas-parado-surpreso (punch-in) | — |
| 12 | rua | lucas-parado-feliz | lampada-ideia, faiscas |
| 13 | quarto-noite | lucas-deitado-sonhando | relogio + ponteiros girando |
| 14 | telhados-noite (panorâmica 3240 px, câmera da esquerda pra direita) | — | fio-de-luz-telhados |
| 15 | — | closes/close-pulso-dona-cida-manha + balão pequeno | mais-1, faiscas |
| 16 | split-escola / split-cozinha / split-janelas (empilhados) | já com as pessoas de olhos fechados | — |
| 17 | cidade-de-cima | — | fios-de-luz-cidade |
| 18 | fundo escuro | balão gigante | holofote, números 1 → 12 → 87 → 340 |
| 19 | praca | dona-cida-acenando-feliz + balão gigante | confete |
| 20 | praca (desfocada) | dona-cida-parado-emocionado (close) | faiscas |
| 21 | noite-bokeh | — | lição escrita |
| 22 | rua | lucas-parado-feliz (close) | — |

## Regras de estilo (não mudar sem o usuário pedir)
- Traço do vídeo de referência: contorno fino azul-marinho #2C2F45, braços em gomos, olhos grandes, cores pastel, fundo desfocado.
- Lucas sempre com a mesma roupa (camiseta amarela #F2C45A). Ninguém mais no elenco usa amarelo.
- Toda história começa com "Nesse lugar," e a estrela é a cidade, não o Lucas.
- Legenda: até 3 palavras por vez, Poppins Bold, o amarelo anda junto com a fala. Vídeos de 2:00 a 2:30 (≈ 430–480 palavras; fala de referência ≈ 3,3 palavras/s).
- **Repositório público:** nunca adicionar fotos reais do Lucas ou da família.
