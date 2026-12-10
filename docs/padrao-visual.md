# Padrão visual e de ritmo — vale pra TODO episódio

Medido nos 2 vídeos de referência (floresta 2:18, videogame 2:50) e comparado com o EP03. Leia junto com
`guia-de-historia.md` (roteiro) e `guia-de-animacao.md` (câmera e transições).

## Duração e fala
- Alvo: **2:00 a 2:30**. As referências falam **3,3 a 3,6 palavras por segundo** (com pausas): 2:30 ≈ 480–500 palavras.
  Se o narrador for mais lento (3,0/s), 480 palavras viram 2:40. Prefira **430–480 palavras**.
- Cortes: as referências têm **um plano novo a cada ~3 s** (46 cortes em 2:18, 53 em 2:50). Dentro do plano sempre
  acontece algo (anda, luz muda, objeto se move). Não cortar a cada 1,5 s só pra "ter corte": plano de 2–3,5 s, com ação.

## Proporção de planos (conferir na folha de contato antes de renderizar)
- **≥ 40% planos abertos**: personagem com até 1/3 da altura da tela e o mundo visível (rua cheia, casa por fora, sala inteira).
- **≤ 25% closes de rosto**, nunca 2 seguidos. Closes de objeto (relógio, papel, gaveta) contam à parte.
- **Todo lugar novo abre com um plano aberto** (casa por fora, rua, sala inteira) antes de qualquer close.
- A **cidade aparece ao longo do vídeo**, não só no começo: a estrela é a cidade, não o Lucas.

## A regra tem que ser lida sem narração
- Quem sofre a regra carrega **etiqueta flutuante** (`etiqueta()` em `compositor/mundo.js`): número/ícone sobre a cabeça,
  vermelha e pulsando quando está perto do fim. Todo plano aberto com gente de fundo usa.
- Closes de objeto da regra (relógio no pulso) servem pra emoção e virada, não pra explicar.

## Luz e profundidade
- **Noite = escuridão com fontes de luz** (`escuridao()`): abajur, janela, lanterna, porta aberta. Nunca um filtro azul por cima de tudo.
- Cones e raios de luz (`cone()`), vaga-lumes e poeira no ar. Dia: luz quente entrando pela janela (`manha()`).
- Primeiro plano desfocado (planta, móvel, folhas) em planos abertos de interior e exterior (`planta()`).
- Alternar dia e noite; quebra de padrão a cada ~10 s (lugar, cor ou ritmo).

## Elenco
- Cada personagem tem **uma marca de silhueta** que se vê de longe (óculos, barba, rabo, coque, puffs) e **uma cor de roupa só dele**.
  Pai e filho não podem ter a mesma cabeça. Ninguém além do Lucas usa amarelo. O Lucas não tem tufo no cabelo.
- Crianças de fundo diferentes entre si: `bia`, `k6`, `k7`, `k9`, `pai-crianca`. Adultos: `homem`, `mulher`, `ze`, `irma`, `pai`, `mae`, `avo`.
- **Personagem recorrente**: o cachorro Pipoca (`cachorro()`) aparece nas cenas de casa; reage ao que acontece.
- Máximo 1 close de rosto por personagem por ato.

## Virada e final
- A virada ganha **tempo**: plano aberto + silêncio (0,5–1 s) antes, e um plano a mais depois pra bater.
- **Fechamento**: último plano **aberto, calmo, sem texto**, 2–3 s, câmera recuando devagar (casa por fora, luz acesa).
  A lição fica na última fala + nessa imagem; só vira texto grande se o roteiro pedir.
- Mixagem: voz em primeiro; efeitos e trilha abaixam quando fala (ducking) e a trilha some antes da virada.

## Checklist antes de entregar
1. Folha de contato: conta abertos / médios / closes (meta acima).
2. Nenhum personagem de silhueta parecida com outro na mesma cena.
3. Planos abertos com gente de fundo têm etiqueta da regra.
4. Noites têm fonte de luz visível.
5. Último plano é aberto e calmo.
6. Duração dentro de 2:00–2:30 com a velocidade de fala medida (não estimada).
