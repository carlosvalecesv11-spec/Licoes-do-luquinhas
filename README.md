# Lições do Lucas

Histórias curtas narradas, em animação 2D chapada: bonecos de cabeça grande e olhos enormes,
braços em gomos, contorno escuro, cores pastel quentes, fundo desfocado e legenda palavra por palavra.

## Estilo atual

Boneco articulado, um cenário por frase, corte a cada 1–2 s, efeitos sonoros e legenda palavra por palavra.
Código: `compositor/rig.js` + `compositor/estilo.js`. História: [`docs/guia-de-historia.md`](docs/guia-de-historia.md).
O que está abaixo sobre cenas paradas é a versão antiga.

## Estrutura

```
assets/
  personagens/lucas/        Lucas v2 em 10 poses/expressões (gerador próprio: ferramentas/lucas.py)
  lucas-folha-de-modelo.svg folha de modelo do Lucas (poses + 6 expressões)
  personagens/dona-cida/    vizinha (4 variações)
  personagens/pipoca/       cachorro caramelo
  personagens/figurantes/   8 moradores da cidade (pele, roupa e cabelo variados) para cenas com multidão
  cenarios/                 rua, praça (coreto), morro ao entardecer, quarto, noite com bokeh — 1080×1920
  efeitos/                  luz quente + partículas + grão + vinheta (camada por cima de tudo)
  fontes/                   Baloo 2 (legenda) — licença OFL
  logo.svg · paleta.svg
png/                        os mesmos assets em PNG (personagens com fundo transparente)
compositor/cena.html        monta a cena: fundo desfocado + personagens + efeitos + legenda (zoom lento)
previews/                   exemplos de cenas montadas e o elenco
ferramentas/gerar_assets.py gera todos os SVG (python3 ferramentas/gerar_assets.py)
```

## Montar uma cena

```
npx serve .     # na raiz
# http://localhost:3000/compositor/cena.html?p=rua   (rua | praca | noite | morro | quarto)
```
Cena nova: copie um preset em `cena.html` (fundo, desfoque, legenda e lista de personagens com x, y dos pés, altura e desfoque).
Vídeo: chame `window.quadro(t)` com t de 0 a 1 em cada quadro (30 fps), capture `#tela` e junte com ffmpeg.

## Regras de estilo

- Personagem principal nítido e grande (metade de baixo da tela); fundo sempre desfocado (4–7 px).
- Figurantes ao fundo menores e levemente desfocados (2–3 px) para dar profundidade.
- Close emocional = fundo "noite-bokeh" + personagem cortado no peito.
- Legenda: Baloo 2 ExtraBold, branca com contorno escuro; palavra-chave em amarelo; 1–3 palavras por vez, a ~80% da altura.
- Câmera: zoom lento contínuo (100% → 108%) em cada cena, corte seco entre cenas.
- Fixos: elenco e paleta. Variam: cenário, figurantes, objetos e a história.

## Elenco

**Lucas** — camiseta amarela com bolso, bermuda jeans clara, tênis branco com coral.
**Dona Cida** — cabelo grisalho em coque, óculos redondos, casaco lilás e saia rosa.
**Pipoca** — cachorro caramelo de coleira vermelha.

## Identidade do Lucas (fixa em todos os episódios)

- Cor oficial: camiseta amarela #F2C45A (com bolso no peito) + bermuda jeans claro #8FAAD8 + tênis branco com detalhe coral.
- Ninguém mais no elenco usa amarelo: é o que faz o público achar ele na hora.
- Foto de perfil: assets/perfil/foto-de-perfil.png (quadrada) e foto-de-perfil-redonda.png — Lucas fazendo ✌️ (gerador: ferramentas/perfil.py).

## Banner do TikTok (3 vídeos fixados)

assets/banner-tiktok/: banner-completo.png + capa-1-esquerda / capa-2-meio / capa-3-direita (.png e .mp4 de 3 s).
Gerador: ferramentas/banner_tiktok.py. O conteúdo fica no miolo 3:4 de cada capa, que é o que a grade do perfil mostra.
- Fundo do perfil (recurso novo do TikTok, atrás do nome e da foto): assets/banner-tiktok/fundo-do-perfil.png, 2:1 (gerador: ferramentas/fundo_perfil_tiktok.py).

## Episódios

`episodios/<ep>/cenas.json` monta o vídeo; `python3 ferramentas/render_episodio.py <ep>` gera o MP4. Veja CLAUDE.md para os detalhes.
- EP02 — O balão no pulso (`episodios/ep02-balao-no-pulso`)
