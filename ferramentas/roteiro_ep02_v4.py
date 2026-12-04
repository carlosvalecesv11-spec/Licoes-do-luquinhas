"""Gera episodios/ep02-balao-no-pulso/roteiro.md (v4, ritmo do vídeo de referência 2: planos de 2,5 a 8 s,
fala a ~2,3 palavras/s). Os tempos saem da fala; quando a narração for gravada, ajuste pelos tempos reais.
Rode: python3 ferramentas/roteiro_ep02_v4.py"""
import os

PALAVRAS_POR_S = 2.6

# (ato, onde/assets, câmera, ação, efeito, transição, som, fala, segurar_extra_s)
P = [
 # ---------------- ATO 1: a regra (gancho + regra + exemplos engraçados)
 ("ATO 1 — A regra (gancho e exemplos engraçados)", None),
 ("Close do pulso do bebê (`closes/close-pulso-bebe`), maternidade desfocada",
  "Começa colada no pulso e afasta devagar", "O bebê mexe o bracinho dormindo", "Balão coral nasce com POP, flash branco e faíscas",
  "Corte quando o balão termina de encher", "pop + sininho", "Nesse lugar, todo mundo nasce com um balão preso no pulso.", 0.6),
 ("Praça vista do alto, céu de balões (`praca` + `ceu-de-baloes`)",
  "Desce devagar entre os balões até a praça", "Gente passando com balões de todos os tamanhos (figurantes 01, 04, 08 andando)",
  "Parallax: balões da frente passam desfocados", "Corte", "trilha leve começa",
  "E toda vez que alguém pensa em você, ele enche um pouquinho.", 0.4),
 ("Tela dividida em 2: em cima a mãe (figurante-02) no trabalho olhando a foto do filho; embaixo a sala de aula com o figurante-06",
  "Painéis parados, só o movimento dos personagens", "A mãe sorri pra foto → embaixo o balão do menino dá um puxão e ele levanta a mão sem querer; a turma ri",
  "Fio de luz desce do painel de cima pro de baixo", "Corte", "risadinhas da turma",
  "A mãe lembrou do filho no trabalho? O balão dele dá um puxão no meio da aula.", 0.6),
 ("Festa de aniversário na praça (`cenas/crianca-quase-voando`)",
  "Câmera sobe junto com a criança", "A figurante-07 começa a subir com os balões; a mãe pula e agarra o pé dela; todo mundo ri",
  "Linhas de movimento, confete", "Corte seco quando os pés voltam pro chão", "parabéns ao fundo + 'ôôôpa!'",
  "E no dia do aniversário… tem criança que precisa ser segurada pelo pé.", 1.0),

 # ---------------- ATO 2: a Dona Cida
 ("ATO 2 — A Dona Cida", None),
 ("Esquina vazia (`esquina`), dessaturada",
  "Câmera parada; a música some", "A Dona Cida entra devagar pela direita, olhando pro chão; uma folha seca passa",
  "Só ela tem cor", "Corte", "a trilha para; vento", "Mas tinha a Dona Cida.", 1.2),
 ("Close do pulso no escuro (`closes/close-pulso-dona-cida-noite`)",
  "Push-in lento até a lupa", "O balão murcho pendurado balança fraquinho", "`lupa` entra girando; número `0` cinza",
  "Corte", "pfff de balão vazio", "O balão dela era o mais murcho da cidade.", 1.0),
 ("Praça, Dona Cida com duas crianças (figurantes 06 e 09)",
  "Plano médio, câmera parada", "As crianças apontam pro balão murcho; ela se abaixa, sorri e responde com uma piscadinha",
  "—", "Corte", "risadinha das crianças", "Se uma criança perguntava, ela dizia: \"O meu é tímido.\"", 0.6),
 ("Rua, Dona Cida guardando o balão (`dona-cida-parado-preocupado` + `props/bolsa`)",
  "Primeiro plano desfocado (figurante-05 passando na frente)", "Ela olha pros lados, enfia o balão na bolsa e fecha rápido",
  "—", "Escurecer", "zíper", "E escondia o balão dentro da bolsa.", 0.6),
 ("Cozinha da Dona Cida no domingo (`cozinha-dona-cida`) — mesa com **3 pratos**",
  "Câmera passeia devagar: porta-retratos dos filhos → mesa", "Ela arruma três pratos com cuidado e senta pra esperar",
  "Placa \"DOMINGO\"; ponteiro do relógio andando", "Corte", "tic-tac", "Todo domingo, ela arrumava a mesa pra três. Ela e os dois filhos, que moravam longe.", 1.0),
 ("Mesmo plano, fim de tarde (luz laranja, sombra comprida)",
  "Mesma câmera parada (time-lapse de luz)", "Ela levanta e guarda dois pratos de volta no armário",
  "Luz da janela mudando de amarela pra laranja", "Escurecer lento", "silêncio", "E todo domingo, tirava dois pratos de volta.", 1.5),

 # ---------------- ATO 3: a investigação do Lucas
 ("ATO 3 — O Lucas repara", None),
 ("Rua, Lucas do outro lado tomando sorvete",
  "Punch-in no rosto dele", "Ele para de lamber e fica olhando a Dona Cida passar", "\"!\" em cima da cabeça",
  "Corte", "tóim", "O Lucas foi o primeiro a reparar.", 0.5),
 ("Rua, Lucas seguindo a Dona Cida de longe",
  "Câmera lateral acompanhando os dois andando", "Ela anda; ele vai atrás se escondendo atrás de um poste e de uma árvore",
  "Pegadinhas de desenho no chão", "Corte", "passinhos na ponta do pé (engraçado)", "Ele começou a seguir a Dona Cida pela cidade.", 0.6),
 ("Close: caixa de correio (NOVO) aberta, vazia",
  "Lupa do Lucas entra no quadro", "A mão dela abre a caixa; só tem uma teia de aranha", "`lupa`; placa \"PISTA 1\"",
  "Corte", "rangido da portinha", "Toda manhã ela abria a caixa de correio. Vazia.", 0.6),
 ("Padaria do seu Mário, balcão",
  "Plano médio", "Ela levanta um dedo: um pão só. O Lucas espia pela vitrine.", "`lupa` no saquinho com um pão; placa \"PISTA 2\"",
  "Corte", "sininho da porta", "Na padaria, pedia um pão só.", 0.6),
 ("Noite, casa da Dona Cida vista da rua, janela acesa; telefone (NOVO) na mesinha",
  "Push-in lento até a janela", "Ela sentada olhando o telefone; o Lucas embaixo, de pijama, olhando pra cima",
  "Telefone com a tela apagada; placa \"PISTA 3\"", "Corte", "grilos", "E de noite, ficava na janela olhando pro telefone que não tocava.", 1.2),
 ("Quarto do Lucas (`quarto-noite`), ele sentado na cama",
  "Close lento no rosto dele", "Ele junta as três pistas: elas aparecem flutuando em volta dele (caixa, pão, telefone) e se juntam",
  "Pistas em nuvem translúcida", "Corte", "notas tristes de piano",
  "Aí ele entendeu: ninguém pensava nela. Não por maldade. Só esqueceram.", 1.2),

 # ---------------- ATO 4: a ideia
 ("ATO 4 — A ideia", None),
 ("Quarto, Lucas deitado (`lucas-deitado-sonhando`), relógio na parede",
  "Do relógio desce até ele", "Antes de deitar, a `lampada-ideia` acende em cima dele; depois ele aperta os olhos com força, pensando", "Relógio dá uma volta inteira; brilho no peito dele",
  "O fio de luz sai pela janela e a câmera vai junto", "tic-tac",
  "Fechou os olhos e pensou na Dona Cida. De propósito. Um minuto inteiro.", 0.8),
 ("Telhados à noite (`telhados-noite` + `fio-de-luz-telhados`)",
  "Pan lento da casa do Lucas até a da Dona Cida", "—", "O fio se desenha por cima dos telhados e entra na janela dela",
  "Escurecer", "fiuuu suave", "", 3.0),
 ("Manhã, close do pulso (`closes/close-pulso-dona-cida-manha`)",
  "Câmera parada", "O balão sobe um dedinho", "`+1` pequeno", "Corte", "passarinhos + boing pequeno",
  "De manhã, o balão dela subiu um dedinho.", 0.4),
 ("Cozinha, Dona Cida olhando o balão",
  "Punch-in no rosto", "Ela olha pro balão, olha pros lados, olha pra câmera — não entende", "—", "Corte", "\"hã?\"",
  "Ela olhou pros lados… e não entendeu nada.", 1.0),
 ("Tela dividida em 3 (`split-escola`, `split-cozinha`, `split-janelas`)",
  "Os painéis entram deslizando um de cada vez", "Painel 1: o Lucas cochicha pra figurante-09, que cochicha pro 06. Painéis 2 e 3: cada um conta pro do lado", "—", "Corte", "3 sininhos",
  "O Lucas contou pros amigos. Os amigos, pros pais. Os pais, pros vizinhos.", 0.6),
 ("Cidade vista de cima à noite (`cidade-de-cima` + `fios-de-luz-cidade`)",
  "Câmera bem alta girando devagar", "—", "Os fios aparecem um por um, depois todos juntos, chegando na casa lilás; a casa pulsa",
  "Corte", "coro de sininhos crescendo", "E toda noite, antes de dormir, a cidade inteira pensava nela.", 1.5),

 # ---------------- ATO 5: o balão cresce
 ("ATO 5 — O balão cresce", None),
 ("Rua, Dona Cida tentando enfiar o balão na bolsa",
  "Plano médio", "O balão não cabe; ela empurra, ele escapa e sobe de novo", "Placa \"1 SEMANA\"", "Corte", "boing + risada da rua",
  "Em uma semana, o balão já não cabia mais na bolsa.", 0.8),
 ("Praça, Dona Cida agarrada no poste com o balão gigante",
  "Câmera de baixo pra cima, tremendo", "O balão puxa e os pés dela saem do chão; ela segura firme no poste",
  "Placa \"2 SEMANAS\"; contador `87 → 340`", "Corte", "vento + plateia \"ooh\"",
  "Em duas, ela precisou segurar no poste pra não sair voando.", 0.8),
 ("Praça inteira olhando (figurantes em volta, Lucas no meio)",
  "Recuo lento mostrando a multidão", "Todo mundo olha pra cima; o Lucas leva o dedo à boca pedindo segredo pros amigos",
  "Confete", "Corte", "murmúrio", "A praça inteira parou pra olhar. E ninguém contou pra ela por quê.", 1.0),

 # ---------------- ATO 6: a virada
 ("ATO 6 — A virada", None),
 ("Cozinha à noite, telefone na mesa",
  "Close no telefone, câmera parada", "A Dona Cida, com o balão enorme batendo no teto, olha pro telefone apagado",
  "Tudo dessaturado de novo", "Corte", "silêncio total por 1 s", "Mas tinha uma coisa que o balão não fazia: o telefone tocar.", 1.5),
 ("Praça, alguém (figurante-08) tirando foto com o celular",
  "Zoom dentro da tela do celular", "Na tela: a foto da Dona Cida segurando no poste; aparecem coraçõezinhos e números subindo (`+1 mil`, `+50 mil`)",
  "Foto viajando por um mapa do Brasil com fios de luz", "Corte", "notificações",
  "Até que alguém tirou uma foto dela no poste. E a foto rodou o país.", 0.6),
 ("Longe: apartamento na cidade grande (NOVO), os dois filhos adultos (NOVOS) olhando o celular",
  "Push-in lento nos dois", "Eles veem a foto, se olham, ficam sérios", "Lembrança em **sépia**: os dois pequenos almoçando com a mãe",
  "Corte", "piano", "Lá longe, os dois filhos viram a foto…", 0.6),
 ("Close no filho (NOVO), olhos marejados", "Punch-in lento", "Ele pega o telefone e liga", "—", "Corte seco no primeiro toque",
  "trrrim", "e pensaram: \"Quando foi a última vez que eu liguei?\"", 0.8),
 ("Cozinha da Dona Cida, telefone tocando",
  "Câmera parada", "Ela leva um susto, olha pro telefone, atende com a mão tremendo", "O telefone pula a cada toque",
  "Escurecer", "trrrim alto", "", 2.5),

 # ---------------- ATO 7: o final
 ("ATO 7 — O final", None),
 ("Cozinha no domingo (callback): mesa com 3 pratos e os 3 lugares ocupados",
  "Câmera passeia como no ato 2", "A Dona Cida rindo com os dois filhos; o balão dela enorme no teto", "Placa \"DOMINGO\"; faíscas",
  "Corte", "risadas + trilha volta", "No domingo seguinte, a mesa tava arrumada pra três.", 0.8),
 ("Mesmo plano, fim de tarde", "Parado", "Ninguém levanta pra guardar prato nenhum", "Luz laranja", "Corte", "trilha",
  "E ninguém precisou tirar prato nenhum.", 1.2),
 ("Quarto do Lucas à noite, ele deitado", "Push-in lento",
  "Às 21h o balão dele dá um puxãozinho; ele abre um olho e sorri", "Relógio marcando 21:00; `+1`; fio de luz entrando pela janela vindo da casa da Dona Cida",
  "Escurecer", "boing pequeno", "Agora, toda noite, o balão do Lucas dá um puxãozinho. Sempre no mesmo horário.", 1.2),
 ("Noite com luzes desfocadas (`noite-bokeh`), lição escrita", "Muito lento", "—", "Frases aparecendo uma por vez", "Corte",
  "trilha", "Pensar em alguém não custa nada. Mas pra quem tá sozinho, muda tudo.", 1.5),
 ("Lucas bem perto da câmera com um balão pequeno coral", "Parado", "Ele estende o balão pra câmera", "Boing no fim da frase",
  "Fim", "boing", "Em quem você pensou hoje? Comenta o nome.", 1.5),
]

def md():
    t = 0.0; n = 0; linhas = []
    total_pal = 0
    corpo = []
    for item in P:
        if item[1] is None:
            corpo.append(f"\n### {item[0]}\n"); continue
        onde, cam, acao, efeito, trans, som, fala, extra = item
        pal = len(fala.split()); total_pal += pal
        dur = max(2.5, pal / PALAVRAS_POR_S + 0.2 + extra * 0.5)
        n += 1
        corpo.append(f"**{n} · {t:.1f}–{t+dur:.1f} s ({dur:.1f} s) · {onde}**  \n"
                     f"🎥 {cam} · 🎭 {acao} · ✨ {efeito} · ➡️ {trans} · 🔊 {som}  \n"
                     f"🗣️ {fala if fala else '(sem fala — só imagem e som)'}\n")
        t += dur
    cab = f"""# EP02 — O balão no pulso (v4, ritmo do vídeo de referência 2)

**Regra:** todo mundo tem um balão no pulso que enche quando alguém pensa na pessoa.
**Lição:** pensar em alguém não custa nada, mas pra quem tá sozinho muda tudo.
**Duração:** ~{int(t//60)} min {int(t%60):02d} s · {n} planos · {total_pal} palavras (fala calma, ~2,6 palavras por segundo).

Ritmo (ver `docs/analise-referencia-2.md`): **plano médio de 3 a 4 s, momentos tristes de 5 a 8 s**. O movimento vem de dentro do
plano (personagem agindo, zoom lento, efeito crescendo), não de cortes. Seguir também `docs/guia-de-animacao.md`
(respirar, piscar, legenda com pulinho, transições).

**Plantar e colher:** a mesa pra três (atos 2 e 7), "o meu é tímido" (ato 2) × balão gigante (ato 5),
o fio de luz do Lucas (ato 4) × o fio voltando pro Lucas (ato 7), o telefone que não toca (atos 3 e 6).

**Desenhos novos (gerar no traço do Lucas com `ferramentas/elenco.py` e `ferramentas/ep02_assets.py`):** seu Mário (padeiro),
os dois filhos adultos da Dona Cida, padaria (fachada e balcão), caixa de correio, telefone, apartamento da cidade grande, sorvete,
placas de tempo ("DOMINGO", "1 SEMANA", "2 SEMANAS", "PISTA 1/2/3"), mapa do Brasil, balõezinhos de fala.

Cada plano: tempo · lugar/assets — 🎥 câmera · 🎭 ação · ✨ efeito · ➡️ transição · 🔊 som — 🗣️ fala.
"""
    rodape = "\n---\n**Legenda do post:** Nessa cidade, dá pra ver quem tá sendo lembrado 🎈 #liçõesdolucas #nesselugar #animação\n"
    return cab + "".join(corpo) + rodape

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "episodios", "ep02-balao-no-pulso", "roteiro.md")
    open(out, "w").write(md())
    print(open(out).read()[:600])
