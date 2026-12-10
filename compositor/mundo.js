/* Ferramentas de mundo comuns a todo episódio (ver docs/padrao-visual.md): luz de verdade, etiqueta da regra,
   gente de fundo, cachorro, casa por fora, primeiro plano desfocado. Carregar depois de rig.js e base.js. */

// ---------------------------------------------------------------- luz
const ESC = document.createElement('canvas'); ESC.width = 1080; ESC.height = 1920;
/* noite de verdade: escurece tudo e abre buracos de luz. fontes = [[x, y, raio, força 0–1]] no espaço da cena (dentro de cena()) */
function escuridao(a, fontes, cor = '8,10,40') {
  const m = g.getTransform(), e = ESC.getContext('2d');
  e.setTransform(1, 0, 0, 1, 0, 0); e.globalCompositeOperation = 'source-over'; e.clearRect(0, 0, W, H);
  e.fillStyle = `rgba(${cor},${a})`; e.fillRect(0, 0, W, H);
  e.setTransform(m); e.globalCompositeOperation = 'destination-out';
  for (const [x, y, r, f = 1] of fontes) {
    const gr = e.createRadialGradient(x, y, 0, x, y, r);
    gr.addColorStop(0, `rgba(0,0,0,${f})`); gr.addColorStop(.5, `rgba(0,0,0,${f * .6})`); gr.addColorStop(1, 'rgba(0,0,0,0)');
    e.fillStyle = gr; e.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(ESC, 0, 0); g.restore();
  for (const [x, y, r, f = 1] of fontes) brilho(x, y, r * .8, '255,190,100', .22 * f);
}
/* cone de luz (lanterna, porta aberta, janela): sai de (x,y) na direção ang (rad), com comprimento e abertura */
function cone(x, y, ang, comp, larg, cor = '255,226,150', a = .5) {
  g.save(); g.translate(x, y); g.rotate(ang); g.globalCompositeOperation = 'lighter';
  const gr = g.createLinearGradient(0, 0, comp, 0); gr.addColorStop(0, `rgba(${cor},${a})`); gr.addColorStop(1, `rgba(${cor},0)`);
  g.fillStyle = gr; g.beginPath(); g.moveTo(0, -larg * .08); g.lineTo(comp, -larg); g.lineTo(comp, larg); g.lineTo(0, larg * .08); g.closePath(); g.fill(); g.restore();
}
/* primeiro plano desfocado: folhas de planta nos cantos */
function planta(x, y, s = 1, cor = '#0B1A22') {
  g.save(); g.filter = 'blur(9px)'; g.translate(x, y); g.scale(s, s);
  for (let i = 0; i < 7; i++) { g.save(); g.rotate(-1.2 + i * .4 + Math.sin(performance.now() / 3000 + i) * 0); bola(0, -230, 52, 220, cor); g.restore(); }
  ret(-70, -10, 140, 120, cor, 24, 0); g.restore();
}

const piscada = (T, cab, f = 0) => ((T + f * 1.7) % 3.1) < .12 ? (cab === 'fechado' ? cab : (/^(lucas|pai|mae|avo|bia|k\d|pai-crianca|avo-jovem)$/.test('') ? cab : 'fechado')) : cab;
// ---------------------------------------------------------------- etiqueta da regra
const ALTURA_CABECA = (quem) => { const c = CORPOS[quem]; return c.perna + c.tronco + 112 * c.hk + 215 * c.hk; };
/* pílula flutuante sobre a cabeça: relógio + texto. urgente = vermelha e pulsando */
function etiqueta(x, y, txt, o = {}) {
  const T = o.T ?? performance.now() / 1000, s = o.s ?? 1, urg = o.urgente, cor = urg ? '#FF6B5A' : '#FFB84A';
  g.save(); g.translate(x, y - Math.sin(T * 3 + x) * 6 * s); const p = urg ? 1 + Math.sin(T * 9) * .06 : 1; g.scale(s * p, s * p);
  g.font = '700 40px Pop'; const w = g.measureText(txt).width + 112;
  ret(-w / 2, -34, w, 68, '#14162F', 34, 7);
  g.strokeStyle = cor; g.lineWidth = 6; g.beginPath(); g.arc(-w / 2 + 40, 0, 17, 0, 7); g.stroke();
  g.beginPath(); g.moveTo(-w / 2 + 40, -9); g.lineTo(-w / 2 + 40, 0); g.lineTo(-w / 2 + 49, 5); g.stroke();
  g.fillStyle = cor; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(txt, -w / 2 + 70, 3);
  forma('#14162F', [[-12, 32], [12, 32], [0, 52]], true, 5);
  g.restore();
}

// ---------------------------------------------------------------- gente de fundo
/* lista de {q, x, y, s, v (px/s, negativo = anda pra esquerda), cab, etq, urg, extra} */
function gente(T, lista, o = {}) {
  const ord = lista.slice().sort((a, b) => a.y - b.y), rot = [];
  ord.forEach((p, i) => {
    const vira = (p.v || 0) < 0, x = p.x + (p.v || 0) * T, mov = p.v ? anda(T + i * .7, 5, 38, 24) : {};
    boneco(p.q, { x, y: p.y, s: p.s, T, fase: i * 1.7, vira, ...mov, cabeca: piscada(T, p.cab || 'neutro', i), relogio: p.etq ? 0 : undefined, ...(p.extra || {}) });
    if (p.etq) rot.push([x, p.y - ALTURA_CABECA(p.q) * p.s - 26, p]);
  });
  for (const [x, y, p] of rot) etiqueta(x, y, p.etq, { T, urgente: p.urg, s: o.escalaEtiqueta ?? clamp(.62 + p.s * .5, .7, 1.1) });
}

// ---------------------------------------------------------------- Pipoca
function cachorro(x, y, s, T, modo = 'parado', dir = 1, o = {}) {
  const c = '#E3A867', cc = '#F3C996', cs = '#C98A4E', corre = modo === 'corre';
  g.save(); g.translate(x, y); g.scale(s * dir, s);
  if (!o.semSombra) bola(10, 6, 120, 15, 'rgba(10,10,30,.25)');
  if (modo === 'dorme') {
    const r = Math.sin(T * 2) * 4;
    ret(-120, -86 - r, 250, 96 + r, c, 48, 8); bola(30, -26, 100, 28, cc);
    gomo(-96, -56, -150, -40, 13, cs); bola(150, -52, 62, 56, c); g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.ellipse(150, -52, 62, 56, 0, 0, 7); g.stroke();
    forma(cs, [[110, -96], [88, -52], [130, -60]], true, 7); bola(188, -40, 28, 20, cc); bola(204, -46, 9, 7, OL);
    g.strokeStyle = OL; g.lineWidth = 6; g.lineCap = 'round'; g.beginPath(); g.moveTo(150, -62); g.quadraticCurveTo(166, -52, 182, -62); g.stroke();
    for (let i = 0; i < 2; i++) { const v = (T * .5 + i / 2) % 1; texto('z', 190 + v * 50, -130 - v * 90, 40 + v * 36, '#FFFFFF', Math.sin(v * 3.14), .2); }
    g.restore(); return;
  }
  const pulo = corre ? -Math.abs(Math.sin(T * 12)) * 26 : modo === 'abana' ? -Math.abs(Math.sin(T * 9)) * 6 : 0, f = T * 14;
  g.translate(0, pulo);
  const rabo = Math.sin(T * (modo === 'parado' ? 3 : 15)) * (modo === 'parado' ? 8 : 24);
  gomo(-92, -128, -148, -182 + rabo, 11, cs);
  for (const [lx, ph, cor] of [[-68, 0, cs], [-34, Math.PI, cs]]) { const a = corre ? Math.sin(f + ph) * 28 : 0; gomo(lx, -64, lx + a, -6 - pulo * .0 + (corre ? -Math.max(0, Math.sin(f + ph + 1.5)) * 12 : 0), 15, cor); }
  ret(-104, -168, 214, 112, c, 56, 8); bola(8, -88, 80, 24, cc);
  for (const [lx, ph] of [[48, Math.PI], [82, 0]]) { const a = corre ? Math.sin(f + ph) * 28 : 0; gomo(lx, -64, lx + a, -6 + (corre ? -Math.max(0, Math.sin(f + ph + 1.5)) * 12 : 0), 15, c); }
  const cab = modo === 'olha' ? -.18 : 0;
  g.save(); g.translate(124, -176); g.rotate(cab + Math.sin(T * 2) * .02);
  bola(0, 0, 64, 60, c); g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.ellipse(0, 0, 64, 60, 0, 0, 7); g.stroke();
  forma(cs, [[-30, -48], [-62, -88 + Math.sin(T * 5) * 6], [-8, -62]], true, 7); forma(cs, [[24, -52], [58, -92], [48, -34]], true, 7);
  bola(44, 20, 38, 26, cc); g.strokeStyle = OL; g.lineWidth = 6; g.beginPath(); g.ellipse(44, 20, 38, 26, 0, 0, 7); g.stroke(); bola(70, 12, 12, 9, OL);
  bola(10, -10, 12, 13, '#FFFFFF'); bola(12, -8, 8, 9, '#4A2E1C'); bola(15, -11, 3, 3, '#FFFFFF');
  if (modo !== 'parado') { g.fillStyle = '#E97C8A'; g.beginPath(); g.ellipse(46, 48 + Math.sin(T * 14) * 3, 14, 20, 0, 0, 7); g.fill(); g.strokeStyle = OL; g.lineWidth = 5; g.stroke(); }
  g.restore(); g.restore();
}

// ---------------------------------------------------------------- casa por fora
/* devolve as janelas [{x,y,w,h}] pra pôr etiqueta/gente. luz = [bool, bool, bool] janelas acesas */
function casaFora(T, noite, o = {}) {
  const luz = o.luz || [false, false, false], tom = (c, n) => noite ? mistura(c, '#14183A', n) : c;
  ceu(noite ? ['#0C1030', '#27316B', '#5A4C86'] : ['#9FD3EC', '#CBE8F2', '#F2EEDD']);
  if (noite) { for (let i = 0; i < 46; i++) bola(rnd(i) * 1400 - 150, rnd(i + 46) * 760, 3, 3, `rgba(255,255,255,${.35 + .35 * Math.sin(T * 4 + i)})`); brilho(860, 300, 300, '190,200,255', .5); bola(860, 300, 90, 90, '#F4F0D8'); bola(892, 276, 74, 74, 'rgba(160,170,210,.35)'); }
  else { bola(880, 280, 80, 80, '#FBE29A'); for (const [x, y] of [[200, 280], [640, 420]]) for (const [a, b, r] of [[0, 0, 60], [64, 12, 46], [-62, 16, 42]]) bola((x + a + T * 12) % 1300, y + b, r, r * .7, '#FFFFFF'); }
  casas(1190, noite ? '#2A316A' : '#BFD4EA', noite, 5, .62, 40);
  ret(-700, 1480, 2500, 900, tom('#8FCB86', .55), 0, 6); ret(-700, 1560, 2500, 160, tom('#DCD3C4', .5), 0, 6);
  const X = 150, Wc = 780, Y = 780, Hc = 700;
  ret(X + Wc - 240, Y - 270, 84, 190, tom('#A0553F', .5), 6, 7);
  ret(X, Y, Wc, Hc, tom('#F2B9B4', .5), 6, 9);
  forma(tom('#C9654E', .5), [[X - 46, Y + 4], [X + Wc / 2, Y - 260], [X + Wc + 46, Y + 4]], true, 9);
  const J = [{ x: X + 70, y: Y + 110, w: 190, h: 230 }, { x: X + Wc - 260, y: Y + 110, w: 190, h: 230 }, { x: X + 70, y: Y + 430, w: 190, h: 230 }];
  J.forEach((j, i) => {
    ret(j.x - 16, j.y - 16, j.w + 32, j.h + 32, tom('#F7F2E6', .4), 12, 8);
    ret(j.x, j.y, j.w, j.h, luz[i] ? '#FFD27A' : (noite ? '#1B2150' : '#8FB8D8'), 6, 7);
    if (luz[i]) { brilho(j.x + j.w / 2, j.y + j.h / 2, 280, '255,180,80', .6); cone(j.x + j.w / 2, j.y + j.h, 1.45, 520, 150, '255,200,110', .22); }
    ret(j.x + j.w / 2 - 6, j.y, 12, j.h, tom('#F7F2E6', .4), 2, 4); ret(j.x, j.y + j.h / 2 - 6, j.w, 12, tom('#F7F2E6', .4), 2, 4);
  });
  ret(X + Wc / 2 - 20, Y + 440, 200, 260, tom('#9A6B4E', .5), 10, 9); bola(X + Wc / 2 + 150, Y + 580, 13, 13, '#E0B860');
  if (o.portaLuz) cone(X + Wc / 2 + 80, Y + 700, 1.2, 600, 200, '255,214,130', .3);
  for (let i = -3; i < 16; i++) { ret(i * 100 - 40, 1500, 56, 130, tom('#F7F2E6', .45), 14, 5); }
  ret(-700, 1560, 2500, 14, tom('#F7F2E6', .45), 0, 0);
  arvore(1010, 1520, 1.15);
  ret(X + Wc / 2 - 40, 1500, 240, 400, tom('#DCD3C4', .5), 0, 0);
  return J;
}
