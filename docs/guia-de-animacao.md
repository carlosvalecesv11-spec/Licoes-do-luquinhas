# Guia de animação — Lições do Lucas

Este é o padrão de TODO vídeo do canal. Ninguém fica parado na frente do cenário: a câmera anda, os personagens
fazem coisas, um interage com o outro e cada troca de plano tem uma transição. Referência de ritmo: `referencias/`.

## Regras de retenção
1. **Gancho nos 2 primeiros segundos:** o vídeo abre já em movimento, no momento mais visual da regra (nunca num cenário parado).
2. **Ritmo calmo (medido no vídeo de referência 2, ver `docs/analise-referencia-2.md`):** plano de 3 a 4 s em média, 5 a 8 s
   nos momentos tristes; fala a ~2,6 palavras por segundo com pausas. O corte só vem quando a história muda de assunto —
   dentro do plano sempre tem movimento (personagem agindo, zoom lento, efeito crescendo). Vídeo de 2 a 2,5 min.
3. **Pergunta aberta:** até 15 s o vídeo cria uma dúvida ("mas tinha a Dona Cida…") que só fecha no final.
4. **Quebra de padrão a cada ~10 s:** muda a cor, o lugar ou o ritmo (silêncio, câmera lenta, tela escura).
5. **Silêncio antes da virada:** 0,5–1 s sem música e com a cor dessaturada antes do momento principal.
6. **Final que pede comentário:** a última fala é uma pergunta e o Lucas olha pra câmera.

## Recursos de história (do vídeo de referência 2)
- **Exemplos engraçados antes do drama:** depois da regra, 2 a 4 situações rápidas do dia a dia mostrando a regra.
- **Plantar e colher:** algo pequeno do começo volta no final com outro sentido.
- **A regra piora/melhora com o tempo:** placas de tempo ("1 SEMANA", "DOMINGO") e o mesmo cenário mudando aos poucos.
- **Investigação:** a criança junta pistas com a `lupa`, uma pista por plano, com placa "PISTA 1".
- **Imaginação/lembrança:** imaginação em nuvem translúcida; lembrança em sépia.
- **Plano aberto com personagem pequeno** = solidão; **close enorme no rosto** = emoção.

## Câmera (aplicar em todos os planos)
- **Push-in:** zoom lento de 1,00 → 1,08 ao longo do plano (padrão de todo plano "parado").
- **Punch-in:** zoom rápido 1,0 → 1,35 em 0,15 s no rosto de quem reage, com leve tremida.
- **Pan:** a câmera atravessa o cenário (telhados, rua) da esquerda pra direita.
- **Parallax:** fundo desfocado anda mais devagar que os personagens (fundo 30%, personagem 100%, primeiro plano 140%).
- **Tremida:** 6–10 px por 0,2 s em impacto (pop, número grande, porta batendo).
- **Câmera lenta:** no momento emocional, tudo a 40% da velocidade.

## Transições (entre um plano e outro)
- **Whip pan:** o plano sai de lado com borrão de movimento forte (0,2 s) e o próximo entra do outro lado.
- **Zoom através:** a câmera entra num objeto (janela, balão, olho) até ele ocupar a tela e vira o próximo plano.
- **Match cut:** o mesmo formato passa de um plano pro outro (balão redondo → lua redonda → relógio).
- **Flash branco:** 2 quadros brancos no momento mágico (balão nascendo, luz acendendo).
- **Escurecer:** fade pro azul-escuro (#151834) só quando o tempo passa (noite, "um mês depois").
- **Corte seco no som:** quando a música para de repente, a imagem corta junto.

## Personagens (os sprites são inteiros, então a vida vem do movimento)
- **Respirar:** escala vertical 1,00 ↔ 1,015 a cada 2 s, sempre.
- **Piscar:** troca pro sprite `-fechado` por 0,12 s a cada 2–4 s (aleatório).
- **Falar / reagir:** troca entre duas expressões (ex.: `feliz` ↔ `surpreso`) no ritmo da fala.
- **Andar:** desliza na horizontal + quica 8 px a cada 0,25 s + inclina ±2°. Sombra no chão acompanha.
- **Virar a cabeça:** espelha o sprite (flip) no meio de um quique.
- **Pulo de susto:** sobe 30 px e volta com squash (escala 1,1 × 0,9 na volta).
- **Entrar em cena:** vem de fora do quadro andando ou pulando, nunca aparece do nada.
- **Interação:** quando dois personagens estão no plano, um olha/vira pro outro, aponta, abraça ou entrega algo.
- **Balão:** balança ±4° preso no pulso, enche com "boing" (escala 0,8 → 1,1 → 1,0) e sobe o braço junto quando é grande.

## Som
Trilha leve de caixinha de música/ukulele + efeitos: pop, boing, plim (ideia), whoosh (whip pan), tic-tac (relógio),
sininho (número subindo), "aaah" de plateia no final. A trilha some antes da virada.

## Legenda
1 a 3 palavras por vez, Baloo 2 ExtraBold branco com contorno, palavra-chave em amarelo #F7C948, entra com pulinho (escala 0,8 → 1).
