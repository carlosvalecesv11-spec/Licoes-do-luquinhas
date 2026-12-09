# Lições do Lucas — guia pro Claude Code

Canal de animação 2D (TikTok, Reels, Shorts). Cada episódio apresenta **uma cidade com uma regra estranha** ("Nesse lugar, …")
e termina com uma lição. O Lucas é o mascote: menino de camiseta amarela com bolso, bermuda jeans clara e tênis branco com coral.

## Estrutura
- `assets/` — tudo em SVG: `personagens/` (lucas, dona-cida, pipoca, figurantes), `cenarios/`, `efeitos/` (balões, luz/grão), `props/`, `perfil/`, `banner-tiktok/`, `fontes/`.
- `ferramentas/` — geradores em Python (`lucas.py`, `gerar_assets.py`, `efeitos_balao.py`, `perfil.py`, `banner_tiktok.py`, `fundo_perfil_tiktok.py`) e `render_episodio.py`.
- `compositor/planos.html` — motor de animação (canvas): toca `episodios/<ep>/planos.js`, que tem cada plano do roteiro em código
  (câmera, personagens respirando/piscando/andando, efeitos, whip pan, zoom através, flash, escurecer) e a legenda palavra por palavra.
- `compositor/episodio.html` — montagem simples antiga a partir de `episodios/<ep>/cenas.json`. `compositor/ancoras.js` diz onde fica a mão de cada personagem (pra prender balão no pulso).
- `episodios/<ep>/` — `cenas.json` (o vídeo), `roteiro.md` (texto da narração), e opcionalmente `narracao.mp3` e `trilha.mp3`.
- `render/` — saída dos vídeos (fica fora do git).

## Comandos
```
pip install playwright numpy && playwright install chromium   # 1ª vez (precisa também de ffmpeg)
cp assets/fontes/*.ttf ~/.fonts/ && fc-cache -f               # 1ª vez: fonte Baloo 2 no sistema (texto dentro dos SVGs)
python3 ferramentas/render_episodio.py ep02-balao-no-pulso # gera render/ep02-balao-no-pulso/ep02-balao-no-pulso.mp4 (usa planos.js se existir)
python3 ferramentas/render_episodio.py ep02-balao-no-pulso --quadros 4.5 22.6   # só fotos desses segundos, pra conferir
python3 ferramentas/render_episodio.py ep03-ninguem-olha-o-ceu --planos .5      # uma foto do meio de cada plano
python3 ferramentas/ep03_assets.py                         # personagens (Lucas, pai, mãe), cenários escuros e props do EP03
python3 ferramentas/tempos_falas.py ep03-ninguem-olha-o-ceu   # tempos de cada fala (estimados, ou medidos na narracao.mp3)
python3 ferramentas/ep02_extras.py                         # desenhos extras do EP02 (sorvete, "!", balão de fala, gato, piscadas, sala de aula…)
python3 ferramentas/sons_ep02.py saida.wav                 # trilha + efeitos sonoros sintetizados do EP02 (o render chama sozinho)
python3 ferramentas/lucas.py                               # redesenha o Lucas (todas as poses/expressões)
python3 ferramentas/gerar_assets.py                        # redesenha cenários, figurantes, Dona Cida, logo
python3 ferramentas/elenco.py                              # redesenha Dona Cida, figurantes e Pipoca no traço do Lucas
python3 ferramentas/efeitos_balao.py                       # balões + ancoras.js (rode depois de mexer em personagens)
npx serve .   →  /compositor/planos.html?ep=ep02-balao-no-pulso&t=10    # ver um quadro no navegador (&play=1 toca)
```

## Narração
- Quando o usuário mandar um áudio de narração, salve como `episodios/<ep>/narracao.mp3` e renderize de novo
  (os efeitos e a trilha de `ferramentas/sons_ep02.py` entram por baixo, mais baixos).
- No EP02 animado, o tempo de cada plano fica em `PLANOS` (ini/fim) e o de cada fala em `LEGENDAS` no `planos.js`; com a narração,
  ajuste esses tempos (e os do `sons_ep02.py`) pros tempos reais da fala.
- No EP03 (e nos próximos no mesmo esquema) o texto exato fica em `episodios/<ep>/falas.json` e o tempo de cada fala em `tempos.json`.
  `planos.js` e `ferramentas/sons_<ep>.py` só leem `tempos.json`. Com a narração salva, rode
  `python3 ferramentas/tempos_falas.py <ep>` (mede a voz e distribui as falas), confira o `tempos.json` e renderize de novo.
- Se a narração não bater com as cenas, ajuste `"duracao"` de cada cena no `cenas.json` (em segundos) usando os tempos reais da fala
  (dá pra medir com `ffmpeg -i narracao.mp3 -af silencedetect=n=-35dB:d=0.4 -f null -`). Sem `"duracao"`, a cena dura palavras ÷ 2,6 + 0,7 s.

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
Folha com todo mundo: `previews/elenco.jpg`. Nunca desenhe personagem fora desse gerador.
EP03: o protagonista é o próprio Lucas (sempre com a roupa dele, sem filtro escurecendo); `ep03-pai` e `ep03-mae` estão no `ELENCO`. As poses/expressões extras (olhar pra cima/lado, chorando,
de costas, correndo, dormindo) saem de `ferramentas/ep03_assets.py` em `assets/personagens/ep03/`.

## Estilo de suspense (EP03)
Fantasia sombria: cenários frios (azul-escuro, roxo, cinza), luz quente só
nas janelas, na porta de casa e na lembrança da mãe; neblina, poeira, cones de luz e grão de filme desenhados no canvas.
O escuro fica no CENÁRIO: personagens com as cores de verdade (nada de filtro escurecendo/dessaturando). Closes sempre com
o corpo inteiro (`close()` no planos.js, posicionado pela âncora `rosto`), nunca cabeça solta. Lucas em foco no episódio todo.
Legenda karaokê (`CONFIG.legenda = 'karaoke'` no planos.js): bloco branco com contorno preto, palavra falada em amarelo.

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
- Legenda: 1 a 3 palavras por vez, Baloo 2 ExtraBold, palavra-chave em amarelo. Vídeos de 60 a 75 s.
- **Repositório público:** nunca adicionar fotos reais do Lucas ou da família.
