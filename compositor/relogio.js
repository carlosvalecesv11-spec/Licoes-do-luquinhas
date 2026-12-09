/* EP03: O relógio — planos. [fala, fração, transição, desenho(k, t, T)] */
const PLANOS = [];
const P = (fala, fr, trans, fn) => PLANOS.push([fala, fr, trans, fn]);
/* personagem em close: (cx, cy) = centro da cabeça */
function close(quem, cabeca, s, cx = 540, cy = 800, o = {}) {
  const c = CORPOS[quem];
  boneco(quem, { x: cx, y: cy + (c.perna + c.tronco + 112 * c.hk) * s, s, cabeca, chao: false, relogio: quem === 'lucas' ? 0 : undefined, ...o });
}
const olhar = (T, braco = [55, -10]) => ({ maos: [braco, [-30, 190]], cotovelos: [1, 1] });

// ---------------------------------------------------------------- 1. a regra
P(0, 0, '', (k, t, T) => { cena(() => {
  camera(lerp(1.28, 1.04, eo(k)), 470, 1060, k < .1 ? 20 * (1 - k * 10) : 0, T);
  ceu(['#0C1030', '#2E3478']); brilho(430, 1060, 800, '255,170,70', .35);
  pulso(String(Math.ceil(12 - t * 2.6)).padStart(2, '0'), 'anos pra zerar');
}); vagalumes(12, T, 540, 900, 1100, 1400, .45); });

P(0, .56, 'zoom', (k, t, T) => { cena(() => {
  camera(1 + k * .08, 540, 1100);
  ruaDia(T, -k * 50);
  [['bia', 220, 1.0, '3 anos'], ['pai-crianca', 860, 1.0, '12 dias'], ['lucas', 540, 1.3, '9 anos']].forEach(([q, x, s, txt], i) => {
    const v = eo(seg(k, i * .12, i * .12 + .35));
    boneco(q, { x, y: i === 2 ? 1830 : 1660, s, T, fase: i * 2, relogio: 0, cabeca: piscada(T, 'neutro', i), cabecaGira: -.14 * v, maos: [[lerp(-40, 60, v), lerp(180, -20, v)], [40, 190]], cotovelos: [1, 1] });
    texto(txt, x, (i === 2 ? 1830 : 1660) - 700 * s - 60 - Math.sin(T * 3 + i) * 10, 74, '#FFB84A', back(seg(k, .2 + i * .14, .45 + i * .14)));
  });
}); poeirinha(T, 12); });

P(1, 0, 'whip', (k, t, T) => { const z = k > .52; cena(() => {
  camera(1.05 + k * .1, 470, 1060, z ? 26 * (1 - seg(k, .52, .8)) : 0, T);
  ceu(['#0C1030', '#2E3478']);
  pulso(z ? '0' : String(Math.max(1, Math.ceil(3 - k * 5.8))), z ? '' : 'segundos', { cor: z ? '#FFFFFF' : '#FF6B5A' });
}); if (z) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'saturation'; g.globalAlpha = seg(k, .52, .7); g.fillStyle = '#808080'; g.fillRect(0, 0, W, H); g.restore(); tinta('#FFFFFF', .9 * (1 - seg(k, .52, .66))); } vinhetaF(.6); });

P(2, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.04 + k * .06, 540, 900, 7, T);
  desfocado(() => ruaDia(T));
  const p = { x: 540, y: 2250, s: 2.3, T, chao: false, cabeca: 'bravo', suor: true };
  const puxa = Math.abs(Math.sin(T * 13)) * 40;
  p.maos = [alvo('lucas', p, 0, 590, 1470), alvo('lucas', p, 1, 500 + puxa, 1450 - puxa * .4)]; p.cotovelos = [1, -1];
  lu(p);
  for (let i = 0; i < 3; i++) { g.strokeStyle = OL; g.lineWidth = 11; g.lineCap = 'round'; g.beginPath(); g.moveTo(760, 1120 + i * 70); g.lineTo(850 + puxa, 1090 + i * 95); g.stroke(); }
}); });

P(3, 0, 'zoom', (k, t, T) => { cena(() => {
  const quatro = [['bia', 'bike', '#BFD4EA', 'feliz'], ['pai-crianca', 'urso', '#F2B9B4', 'neutro'], ['lucas', 'dente', '#CDE3AE', 'surpreso'], ['bia', 'bola', '#F4DB9C', 'preocupado']];
  quatro.forEach(([q, ic, cor, cab], i) => {
    const x = (i % 2) * 540, y = Math.floor(i / 2) * 960, v = back(seg(k, i * .14, i * .14 + .22));
    if (v <= 0) return;
    g.save(); g.beginPath(); g.rect(x, y, 540, 960); g.clip();
    ret(x, y, 540, 960, cor, 0, 0); bola(x + 270, y + 640, 260, 260, 'rgba(255,255,255,.35)');
    close(q, cab, 1.35 * (i === 3 ? 1.04 : 1), x + 270, y + 560, { T, fase: i });
    icone(ic, x + 270, y + 190 + Math.sin(T * 4 + i) * 14, 1.15 * v);
    g.restore(); ret(x, y, 540, 960, 'rgba(0,0,0,0)', 0, 14);
  });
}); });

P(3, .6, 'corte', (k, t, T) => { cena(() => {
  camera(1.0 + k * .1, 470, 1060, 0, T, Math.sin(T * 2) * .015);
  ceu(['#131744', '#3A2F6B']);
  pulso('?', 'conta o quê?');
  for (let i = 0; i < 6; i++) texto('?', 130 + i * 170, 420 + Math.sin(T * 3 + i * 2) * 60 + (i % 2) * 130, 110 + (i % 3) * 40, '#FFD23F', back(seg(k, i * .07, i * .07 + .3)), Math.sin(T * 2 + i) * .2);
}); vinhetaF(.5); });

P(4, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(1.0 + k * .12, 540, 1050);
  sala(T, true);
  boneco('homem', { x: 250, y: 1690, s: .95, T: T * .3, cabeca: 'preocupado', cabecaGira: .12, quadril: 70, maos: [[10, 190], [60, 120]] });
  boneco('mulher', { x: 830, y: 1690, s: .95, T: T * .3, cabeca: 'preocupado', cabecaGira: -.12, quadril: 70, maos: [[-60, 120], [-10, 190]] });
  boneco('bia', { x: 540, y: 1640, s: .95, T: T * .3, relogio: 0, cabeca: 'triste', ...olhar(T) });
  mesa(540, 1360, 900); xicara(110, 1360, .6, T * .4); xicara(970, 1360, .6, T * .4 + 2);
  noite('#6C70B0');
  brilho(540, 420, 700, '255,196,110', .4); relogio(540, 330, 90, '2', 'dias', { semBanda: true, cor: '#FF6B5A' });
}); vinhetaF(.65); });

P(5, 0, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.3, eio(k)), 540, 1150);
  parede('#8F86B8', '#857CB0'); chao(1560, '#6E5648');
  ret(250, 300, 580, 1260, '#F7F2E6', 14, 10); ret(300, 360, 480, 1150, '#B98058', 8, 8); ret(350, 430, 380, 420, '#A9704C', 10, 6); ret(350, 920, 380, 520, '#A9704C', 10, 6); bola(720, 940, 28, 28, '#E0B860');
  texto('Banheiro', 540, 640, 60, '#FFF3D6');
  noite('#5C60A0');
  ret(300, 1500, 480, 22, '#FFE2A0', 6, 0); brilho(540, 1530, 420, '255,200,110', .8);
}); vinhetaF(.65); });

P(5, .5, 'flash', (k, t, T) => { cena(() => {
  camera(1.0 + k * .1, 540, 900);
  parede('#BFD9DC', '#B3D0D4'); for (let i = 0; i < 9; i++) for (let j = 0; j < 5; j++) ret(i * 130 - 40, 1150 + j * 130, 122, 122, '#E6F0F0', 10, 4);
  ret(60, 360, 330, 420, '#DCEBF0', 160, 12);
  const p = { x: 560, y: 2080, s: 1.9, T, chao: false, cabeca: 'fechado', inclina: .1, cabecaGira: .14, maoNaFrente: true };
  p.maos = [alvo('mulher', p, 0, 560, 1010), alvo('mulher', p, 1, 700, 1030)]; p.cotovelos = [1, -1];
  boneco('mulher', p);
  lagrima(520, 1050, T, 0, 1.4); lagrima(790, 1040, T, .5, 1.2);
}); noite('#9096C8', .8); vinhetaF(.6); });

P(6, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.12, k), 540, 1100);
  escola(T);
  [['pai-crianca', 190, 'feliz'], ['bia', 540, 'triste'], ['lucas', 890, 'preocupado']].forEach(([q, x, cab], i) => {
    boneco(q, { x, y: 1580, s: 1.05, T, fase: i, cabeca: cab, cabecaGira: i === 2 ? -.2 : 0, relogio: 0, maos: [[40, 110], [-40, 110]], cotovelos: [1, -1] });
    carteira(x, 1330, 320);
  });
}); poeirinha(T, 10); });

P(6, .34, 'zoom', (k, t, T) => { cena(() => {
  camera(1.02 + k * .08, 470, 1060, k < .2 ? 18 * (1 - k * 5) : 0, T);
  desfocado(() => escola(T));
  pulso('0', 'terça-feira', { pele: '#8E5A3B', manga: '#8EE3C8', cor: '#FFFFFF' });
}); vinhetaF(.55); });

P(6, .64, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.15, k), 540, 850);
  desfocado(() => escola(T));
  close('bia', 'triste', 2.9, 540, 820, { T: T * .4 });
  calendario(220, 330, 220, k < .5 ? 'QUARTA' : 'QUINTA', k < .5 ? '4' : '5', { rot: -.08 });
  [['bla bla', 840, 330], ['bla!', 880, 560]].forEach(([s, x, y], i) => balao(x, y + Math.sin(T * 5 + i * 2) * 14, s, seg(k, .1 + i * .2, .3 + i * .2), { tam: 48, rabo: 1 }));
}); vinhetaF(.55); });

// ---------------------------------------------------------------- 2. lá em casa
P(7, 0, 'flash', (k, t, T) => { cena(() => {
  camera(lerp(1.04, 1.14, k), 540, 1200);
  sala(T, false);
  const carro = 300 + Math.sin(T * 3.4) * 130;
  const p = { x: 650, y: 1830, s: 1.35, T, quadril: 112, inclina: -.12, cabeca: piscada(T, 'feliz'), pes: [[-150, -8], [60, 0]], joelhos: [-1, -1] };
  p.maos = [alvo('lucas', p, 0, carro + 40, 1650), alvo('lucas', p, 1, 760, 1660)]; p.cotovelos = [1, -1];
  lu(p);
  ret(carro - 90, 1620, 180, 70, '#EF7D6D', 26, 8); ret(carro - 40, 1578, 90, 56, '#BFE3F0', 22, 8); for (const d of [-55, 55]) mao(carro + d, 1694, 28, '#3B3F66');
}); manha(.5); poeirinha(T); });

P(7, .55, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .08, 470, 1060);
  desfocado(() => sala(T, false));
  pulso('8', 'anos');
}); texto('zZz', 780, 560 - k * 60, 120, '#FFFFFF', back(seg(k, .1, .4)), -.15); manha(.4); });

P(8, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.1, 1.22, k), 500, 1050);
  const risca = seg(k, .35, .8);
  portaRiscos(T, 3);
  lu({ x: 420, y: 1690, s: 1.5, T, cabeca: piscada(T, 'feliz') });
  const m = { x: 860, y: 1700, s: 1.35, T, cabeca: 'feliz', inclina: -.12, vira: false };
  m.maos = [alvo('mae', m, 0, 350 + risca * 200, 752 + Math.sin(risca * 20) * 5), [20, 230]]; m.cotovelos = [-1, -1];
  m.objeto = (f) => { gomo(f[0] - 14, f[1] + 4, f[0] - 52, f[1] - 14, 9, '#EF7D6D'); }; m.mao = 0;
  boneco('mae', m);
  if (risca > 0) { ret(350, 745, 200 * risca, 15, '#FFF3D6', 6, 0); }
  texto('8 anos', 640, 650, 70, '#FFD23F', back(seg(k, .75, .95)));
}); manha(.45); poeirinha(T, 10); });

P(9, 0, 'corte', (k, t, T) => { cena(() => {
  const ai = k > .45;
  camera(lerp(1.0, 1.1, k), 540, 1100, ai ? 18 * (1 - seg(k, .45, .8)) : 0, T);
  cozinha(T, false);
  const d = eio(seg(k, .05, .45)) - eio(seg(k, .75, 1)) * .4;
  const p = { x: 470, y: 1800, s: 1.35, T, inclina: .5 * d, quadril: 30 * d, cabeca: ai ? 'triste' : 'preocupado', suor: ai };
  p.maos = [[-90, 90], [40, 250]]; p.cotovelos = [1, 1];
  boneco('pai', p);
  ret(640, 1700, 190, 110, '#C99A6E', 12, 8);
  if (ai) { brilho(300, 1210, 240, '255,80,60', .7); texto('ai!', 250, 760, 150, '#FF6B5A', back(seg(k, .45, .6)), -.18); }
}); manha(.35); });

P(10, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.45, ei(k)), lerp(540, 810, ei(k)), lerp(1100, 1330, ei(k)));
  parede('#D9C2D6', '#D0B6CD'); janela(130, 430, 280, 360, false); quadrinho(700, 560, 180, 230); ret(-700, 1430, 2500, 30, '#B99AB4', 0, 6); chao(1460);
  sofaTras(330, 1560, 520);
  const p = { x: 330, y: 1780, s: 1.12, T, cabeca: piscada(T, 'neutro'), cabecaGira: .06, chao: false };
  const a = Math.sin(T * 9) * 20;
  p.maos = [alvo('avo', p, 0, 290 + a, 1380), alvo('avo', p, 1, 370 - a, 1380)]; p.cotovelos = [1, -1];
  boneco('avo', p);
  sofaFrente(330, 1550, 520);
  bola(330 + a * .3, 1420, 74, 62, '#F29BB8'); g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.arc(330 + a * .3, 1420, 70, 0, 7); g.stroke(); gomo(270, 1370, 400, 1470, 6, '#E0E0EA');
  movelGaveta(830, 1580, .95, seg(k, .55, 1) * (.6 + .4 * Math.sin(T * 7)));
}); manha(.3); poeirinha(T, 12); });

P(11, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.02, 1.16, k), 470, 980);
  sala(T, true);
  sofaTras(540, 1250, 1200);
  ret(110, 800, 520, 380, '#F7F4EE', 150, 9);
  g.save(); g.translate(390, 970); g.rotate(-.5);
  close('lucas', k > .45 && k < .82 ? 'umolho' : 'sonhando', 1.9, 0, 0, { T: T * .5, maos: [[40, 150], [-40, 150]], cotovelos: [1, -1] });
  g.restore();
  manta(600, 1130, 1000, 620);
  mao(350, 1135, 44, '#D9A27C'); mao(560, 1125, 44, '#D9A27C');
  noite('#9A9ED4', .85);
  brilho(780, 560, 760, '255,184,90', .55);
}); vinhetaF(.55); });

P(11, .55, 'corte', (k, t, T) => { cena(() => {
  camera(1.08, 540, 1100);
  sala(T, true); abajur(920, 1620);
  colo(lerp(360, 650, k), 1760, 1.2, T, { anda: true, cabeca: 'feliz' });
  noite('#7A7EC0'); luzAbajur(920, 1620);
}); vinhetaF(.5); });

P(12, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .12, 540, 880);
  ceu(['#171B45', '#3A2F6B']); brilho(760, 560, 700, '255,184,90', .5);
  close('pai', k < .55 ? 'feliz' : 'fechado', 2.3, 640, 640, { T, cabecaGira: -.12 });
  g.save(); g.translate(360, 1060); g.rotate(-.45);
  close('lucas', k > .35 && k < .6 ? 'umolho' : 'sonhando', 1.9, 0, 0, { T, maos: [[40, 150], [-40, 150]], cotovelos: [1, -1] });
  g.restore();
}); vagalumes(10, T, 540, 800, 900, 900, .5); vinhetaF(.55); });

// ---------------------------------------------------------------- 3. seis dias
P(13, 0, 'flash', (k, t, T) => { const para = k > .55; cena(() => {
  camera(lerp(1.0, 1.2, eo(seg(k, .55, .75))), 460, 1070, para ? 28 * (1 - seg(k, .55, .85)) : 0, T);
  ceu(para ? ['#2A1030', '#7A2F4E'] : ['#9FD3EC', '#F2EEDD']);
  pulso(para ? '6' : String(Math.ceil(2900 * Math.pow(1 - k / .55, 2) + 6)), para ? 'DIAS' : 'dias', { cor: para ? '#FF6B5A' : '#FFB84A' });
}); if (para) { tinta('#FF4433', .45 * (1 - seg(k, .55, .75))); vinhetaF(.65); } });

P(13, .74, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.05, 1.28, eo(k * 1.6)), 540, 800);
  desfocado(() => cozinha(T, false));
  close('lucas', 'surpreso', 3.0, 540, 800, { T, maos: [[70, -20], [-30, 160]], cotovelos: [1, -1] });
}); vinhetaF(.45); });

P(14, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.18, eo(k * 2)), 540, 850);
  desfocado(() => cozinha(T, false));
  close('mae', 'surpreso', 2.5, 540, 780, { T, maos: [[30, -40], [60, 200]], cotovelos: [1, -1] });
  const q = ei(seg(k, .4, 1));
  copo(250 - q * 40, 1180 + q * 800, -.3 - q * 2, 1.1);
}); manha(.25); });

P(14, .5, 'corte', (k, t, T) => { cena(() => {
  const q = ei(seg(k, 0, .4)), quebrou = k > .4, v = seg(k, .4, 1);
  camera(1.06, 540, 1100, quebrou ? 30 * (1 - seg(k, .4, .8)) : 0, T);
  ret(-300, -300, 1700, 2500, '#CFE6DA', 0, 0); chao(1150, '#A9805C');
  if (!quebrou) copo(540, lerp(150, 1180, q), q * 3.6, 2.0);
  else {
    g.fillStyle = 'rgba(120,185,235,.7)'; g.beginPath(); g.ellipse(540, 1310, 460 * eo(v), 110 * eo(v), 0, 0, 7); g.fill();
    for (let i = 0; i < 18; i++) {
      const a = -rnd(i) * Math.PI, d = eo(v) * (200 + rnd(i + 3) * 460), x = 540 + Math.cos(a) * d, y = 1290 + Math.sin(a) * d * .8 + v * v * 380 * rnd(i + 5);
      g.save(); g.translate(x, y); g.rotate(v * 8 * (rnd(i) - .5)); forma('rgba(215,240,252,.92)', [[-40 * rnd(i + 1) - 16, 20], [0, -50 - rnd(i + 2) * 40], [34, 26]], true, 7); g.restore();
    }
    texto('CRÁ!', 540, 620, 180, '#FFFFFF', back(seg(k, .4, .55)), -.08);
  }
}); });

P(15, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.02 + k * .1, 540, 950);
  desfocado(() => cozinha(T, false));
  close('pai', k < .6 ? 'preocupado' : 'surpreso', 2.4, 540, 760, { T, cabecaGira: .12, maos: [[60, 200], [-60, 200]], cotovelos: [1, -1] });
  mesa(540, 1230, 1300); xicara(820, 1230, 1.2, T);
}); manha(.3); });

P(15, .32, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 540, 760);
  desfocado(() => cozinha(T, false));
  close('pai', 'surpreso', 4.2, 540, 800, { T });
}); vinhetaF(.55); });

P(15, .62, 'whip', (k, t, T) => { cena(() => {
  camera(1.04 + k * .06, 620, 1100);
  cozinha(T, false);
  const sai = eio(seg(k, 0, .55));
  ret(700, 560, 340, 960, '#5B3B2E', 8, 9); ret(716, 576, 308, 940, '#BFE3F0', 4, 5);
  if (k < .58) boneco('pai', { x: lerp(560, 880, sai), y: 1540 + lerp(110, 0, sai), s: lerp(1.15, .95, sai), T, costas: true, ...anda(T, 8) });
  const fecha = ei(seg(k, .55, .68)); if (fecha > 0) ret(1040 - 340 * fecha, 560, 340 * fecha, 960, '#8A5A40', 6, 9);
  ret(140, 1420, 220, 40, '#8A5A40', 10, 7); ret(150, 1240, 36, 360, '#8A5A40', 10, 7);
  mesa(380, 1360, 620); xicara(440, 1360, 1.1, T);
  if (k > .68) texto('BLAM', 840, 480, 120, '#FFFFFF', back(seg(k, .68, .8)), .1);
}); manha(.3); });

P(16, 0, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.14, k), 540, 850, 0, T, -.035);
  desfocado(() => cozinha(T, false));
  close('lucas', k < .4 ? 'preocupado' : 'triste', 3.1, 540, 900, { T, maos: [[40, 120], [-40, 120]], cotovelos: [1, -1] });
}); vinhetaF(.55); });

P(17, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(lerp(1.02, 1.12, k), 540, 1150);
  cozinha(T, false);
  const f = { x: 360, y: 1800, s: 1.45, T, cabeca: 'neutro' };
  const p = { x: 750, y: 1810, s: 1.3, T, quadril: 105, inclina: -.14, cabeca: piscada(T, 'preocupado'), pes: [[-40, 0], [110, 0]], joelhos: [1, -1] };
  p.maos = [alvo('pai', p, 0, 440, 1340), [-10, 220]]; p.cotovelos = [-1, -1];
  lu({ ...f, cabeca: 'triste', cabecaGira: .1 });
  boneco('pai', p);
}); manha(.25); vinhetaF(.4); });

P(18, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.22, eio(k)), 540, 900);
  ceu(['#0A0D28', '#1C2154']);
  brilho(760, 800, 520, '255,190,110', .55); ret(610, 440, 300, 760, '#FFE2A0', 12, 9);
  boneco('pai', { x: 760, y: 1200, s: .82, T, costas: true, filtro: 'brightness(.18)', ...(k < .6 ? anda(T, 3.5, 30, 20) : {}) });
  close('lucas', 'preocupado', 2.6, 330, 1050, { T });
  texto('?', 340, 450, 260, '#FFD23F', back(seg(k, .55, .8)), -.12);
}); vinhetaF(.7); });

// ---------------------------------------------------------------- 4. o aperto
P(19, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 560, 1100);
  sala(T, false);
  sofaTras(600, 1550, 700);
  const p = { x: 600, y: 1810, s: 1.15, T: T * .5, cabeca: piscada(T, 'preocupado'), cabecaGira: -.08, chao: false };
  p.maos = [alvo('pai', p, 0, 540, 1300), alvo('pai', p, 1, 660, 1300)]; p.cotovelos = [1, -1];
  boneco('pai', p);
  ret(520, 1230, 160, 190, '#7A4D36', 12, 8); ret(538, 1248, 124, 154, '#F4E6C8', 8, 4); bola(600, 1306, 30, 30, '#D9A27C'); ret(566, 1340, 68, 56, '#F2C45A', 18, 5);
  sofaFrente(600, 1540, 700);
  calendario(870, 330, 200, 'SEGUNDA', '6', { rot: .08 });
}); manha(.45); poeirinha(T); });

P(19, .5, 'corte', (k, t, T) => { cena(() => {
  camera(1.05 + k * .1, 540, 1150);
  parede('#EBD3B4', '#E4C8A5'); chao(1320);
  ret(120, 200, 440, 1130, '#8A5A40', 10, 10);
  bota(430, 1420, 1.0, 1); bota(800, 1460, .85, 1);
  ret(650, 420, 340, 300, '#F4E6C8', 14, 8); texto('TRABALHO', 820, 500, 52, '#4E6FA8'); texto('7:00', 820, 620, 80, '#4E6FA8');
  g.strokeStyle = '#E0433A'; g.lineWidth = 28; g.lineCap = 'round'; const x = eo(seg(k, .3, .65)); g.beginPath(); g.moveTo(670, 450); g.lineTo(670 + 300 * x, 450 + 240 * x); g.stroke();
}); manha(.4); });

P(20, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.05 + k * .08, 540, 1000);
  ret(-300, -300, 1700, 2500, '#A9805C', 0, 0); for (let i = 0; i < 16; i++) ret(-300, i * 150, 1700, 7, 'rgba(60,36,30,.3)', 0, 0);
  const l = seg(k, .15, .8);
  bota(520, 1330, 1.8, l);
  const m = Math.sin(T * 10) * 30 * (1 - l);
  for (const [lado, pele, manga, r] of [[-1, '#D9A27C', '#F2C45A', 74], [1, '#C98B62', '#5B8FD9', 100]]) {
    const mx = 475 + lado * lerp(120, 270, l) + m, my = 640 + m * lado;
    gomo(540 + lado * 780, 350, 540 + lado * 560, 470, r * 1.25, manga); gomo(540 + lado * 560, 470, mx, my, r * .8, pele); mao(mx, my, r, pele);
  }
}); manha(.35); });

P(21, 0, 'whip', (k, t, T) => { cena(() => {
  camera(1.02 + k * .08, 480, 1100);
  cozinha(T, false);
  boneco('pai', { x: 800, y: 1800, s: 1.35, T, cabeca: piscada(T, 'neutro'), inclina: -.1, cabecaGira: -.1, maos: [[-120, 90], [30, 240]], cotovelos: [1, -1] });
  ret(270, 1580, 330, 90, '#8A5A40', 14, 8);
  const p = { x: 420, y: 1590, s: 1.2, T, cabeca: 'feliz' };
  const vira = Math.sin(seg(k, .45, .75) * Math.PI);
  p.maos = [[-40, 190], alvo('lucas', p, 1, 560, 1190 - vira * 80)]; p.cotovelos = [1, 1];
  lu(p);
  ret(380, 1245, 520, 46, '#4A4C66', 14, 8);
  ret(520, 1200 - vira * 90, 260, 50, '#3B3F66', 22, 8);
  bola(650, 1190 - vira * 330, 100, 30 + vira * 10, '#FFFFFF'); bola(660, 1180 - vira * 336, 34, 22, '#F7B733');
  for (let i = 0; i < 8; i++) brilho(560 + rnd(i) * 180, 1180 - ((T * 160 + i * 40) % 160), 16, '255,240,200', .7);
}); manha(.35); });

P(22, 0, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 540, 1000);
  desfocado(() => sala(T, false));
  const p = { x: 730, y: 2100, s: 1.9, T, quadril: 60, inclina: -.12, cabeca: 'preocupado', chao: false };
  p.maos = [alvo('pai', p, 0, 470, 1330), [20, 230]]; p.cotovelos = [-1, -1];
  lu({ x: 300, y: 2060, s: 1.85, T, cabeca: piscada(T, 'neutro'), cabecaGira: .14, chao: false });
  boneco('pai', p);
  ['bota', 'ovo', 'chave'].forEach((n, i) => icone(n, 230 + i * 300, 360 + Math.sin(T * 3 + i) * 18, back(seg(k, .1 + i * .2, .35 + i * .2))));
}); manha(.3); vinhetaF(.45); });

P(23, 0, 'escuro', (k, t, T) => { cena(() => {
  const abre = eio(seg(k, .35, .9));
  camera(1.0 + k * .14, 540, 1050);
  gavetaFundo(abre, () => { g.save(); g.translate(540, 1100); g.rotate(-.08); ret(-190, -150, 380, 460, '#FFFFFF', 12, 8); for (let i = 0; i < 5; i++) ret(-140, -60 + i * 56, 280, 18, '#B8B4C8', 8, 0); g.restore(); ret(760, 900, 90, 200, '#5B8FD9', 30, 7); });
  const hy = 990 + abre * 520;
  gomo(1200, hy + 420, 800, hy + 150, 90, '#F2C45A'); gomo(800, hy + 150, 640, hy + 40, 58, '#D9A27C'); mao(620, hy + 20, 78, '#D9A27C');
  noite('#A8A8D8', .7);
  calendario(820, 340, 220, 'QUINTA', '3', { rot: .09 });
}); vinhetaF(.6); });

function papel(foco, marca1, marca2) {
  ret(150, 260, 780, 1100, '#FDFBF4', 18, 10);
  ret(150, 260, 780, 170, '#BFE3F0', 18, 10); ret(210, 300, 90, 90, '#FFFFFF', 14, 6); ret(240, 312, 30, 66, '#E0433A', 4, 0); ret(222, 330, 66, 30, '#E0433A', 4, 0);
  texto('HOSPITAL', 620, 346, 84, '#FFFFFF');
  g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = OL;
  g.font = '700 54px Pop'; g.fillText('Paciente: Marcos', 220, 540);
  for (let i = 0; i < 2; i++) ret(220, 630 + i * 60, 640 - i * 120, 20, '#C9C4D6', 8, 0);
  if (marca1 > 0) ret(210, 800, 660 * marca1, 120, '#FFE066', 14, 0);
  g.font = '700 96px Pop'; g.fillStyle = OL; g.textAlign = 'center'; g.fillText('CIRURGIA', 540, 862);
  g.font = '700 70px Pop'; g.fillText('Segunda, dia 14', 540, 1070);
  for (let i = 0; i < 2; i++) ret(220, 1180 + i * 60, 520 + i * 100, 20, '#C9C4D6', 8, 0);
  circulo(540, 1070, 360, 90, marca2);
}
P(24, 0, 'flash', (k, t, T) => { cena(() => {
  const y = k < .38 ? 540 : k < .72 ? 860 : 1050, z = k < .38 ? 1.35 : k < .72 ? 1.4 : 1.2;
  camera(z + (k % .34) * .12, 540, y + 60, 0, T, -.03);
  ret(-300, -300, 1700, 2500, '#7A5A48', 0, 0);
  papel('', seg(k, .42, .62), seg(k, .76, .95));
  mao(160, 1250, 90, '#D9A27C'); mao(940, 1290, 90, '#D9A27C');
}); noite('#C8C4E0', .6); vinhetaF(.65); });

P(25, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .1, 540, 800);
  ceu(['#1A0F2E', '#4A2448']);
  calendario(310, 800, 380, 'DOMINGO', '13', { rot: -.05, cor: '#4E6FA8' });
  calendario(780, 800, 380, 'SEGUNDA', '14', { rot: .05 });
  texto('zero', 310, 1120, 100, '#FFB84A', back(seg(k, .1, .35))); texto('cirurgia', 780, 1120, 90, '#FF6B5A', back(seg(k, .4, .65)));
  circulo(310, 830, 210, 240, seg(k, .05, .4)); circulo(780, 830, 210, 240, seg(k, .35, .7));
}); vinhetaF(.6); });

P(26, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.05, 1.25, eo(k * 1.5)), 540, 850);
  ceu(['#EF7D6D', '#B8435A']); g.save(); g.translate(540, 820); g.rotate(T * .4); for (let i = 0; i < 16; i++) { g.rotate(6.283 / 16); forma('rgba(255,220,150,.18)', [[0, 0], [1600, -130], [1600, 130]], false); } g.restore();
  close('lucas', 'bravo', 3.0, 540, 850, { T, maos: [[130, 120], [-130, 150]], cotovelos: [1, -1] });
}); vinhetaF(.35); });

P(27, 0, 'corte', (k, t, T) => { const bate = (t * 3.4) % 1, hit = bate > .55; cena(() => {
  camera(1.08, 470, 1060, hit ? 22 : 0, T);
  desfocado(() => cozinha(T, false));
  pulso('5', 'dias');
  const a = hit ? 0 : Math.sin(bate / .55 * Math.PI) * .8;
  g.save(); g.translate(950, 420); g.rotate(.74 - a);
  gomo(-40, 0, -520, 0, 30, '#C9C4D6'); g.fillStyle = '#DAD6E6'; g.strokeStyle = OL; g.lineWidth = 10; g.beginPath(); g.ellipse(-610, 0, 120, 82, 0, 0, 7); g.fill(); g.stroke();
  mao(0, 0, 96, '#D9A27C'); g.restore();
  if (hit) texto('TOC!', 250 + Math.floor(t * 3.4) * 90, 590, 140, '#FFFFFF', 1, -.15);
}); });

P(28, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .1, 540, 1000, 6, T);
  parede('#CFE6DA', '#C3DED1'); chao(1620);
  ret(500, 520, 520, 1120, '#F7F4EE', 44, 10); ret(540, 650, 440, 560, '#BFE3F8', 20, 8);
  for (let i = 0; i < 12; i++) forma('#FFFFFF', [[550 + i * 36, 652], [566 + i * 36, 690 + rnd(i) * 70], [584 + i * 36, 652]], true, 5);
  ret(560, 1110, 210, 90, '#F29BB8', 18, 7); ret(800, 1090, 130, 110, '#7CC48A', 18, 7);
  const p = { x: 440, y: 1760, s: 1.5, T, cabeca: 'preocupado', inclina: .06 };
  p.maos = [[-40, 160], alvo('lucas', p, 1, 720, 1100)]; p.cotovelos = [1, 1];
  lu({ ...p, x: p.x + Math.sin(T * 40) * 4 });
  ret(1010, 600, 190, 660, '#E8E4DC', 30, 9);
  for (let i = 0; i < 14; i++) brilho(620 + rnd(i) * 360, 700 + ((T * 90 + rnd(i + 2) * 500) % 500), 22, '210,238,255', .8);
  texto('brrr', 270, 620, 110, '#BFE3F8', back(seg(k, .35, .55)), Math.sin(T * 30) * .05);
}); noite('#C4DCF8', .55); });

P(29, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.04 + k * .1, 470, 1060);
  desfocado(() => sala(T, false));
  const voltas = Math.floor(k * 7) + 1;
  pulso('4', 'dias');
  for (let i = 0; i < Math.min(voltas, 6); i++) {
    g.save(); g.translate(430 + (rnd(i) - .5) * 190, 1090 + (rnd(i + 4) - .5) * 150); g.rotate(-.29 + 1.57 + (rnd(i + 9) - .5) * 1.1);
    ret(-330, -52, 660, 104, 'rgba(196,196,214,.9)', 8, 7); ret(-300, -30, 600, 14, 'rgba(255,255,255,.55)', 6, 0); g.restore();
  }
  texto('VRRRP', 790, 620 + (voltas % 2) * 30, 100, '#FFFFFF', 1, .12);
}); manha(.3); });

P(30, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.2 + k * .2, 540, 900, 4, T);
  ret(-300, -300, 1700, 2500, '#B8B8CC', 0, 0);
  for (let i = 0; i < 9; i++) { g.save(); g.translate(540, i * 240 - 100); g.rotate((rnd(i) - .5) * .7); ret(-800, -90, 1600, 180, i % 2 ? '#C6C6DA' : '#ACACC2', 6, 7); g.restore(); }
  brilho(540, 900, 520, '255,184,90', .7 + .3 * Math.sin(T * 8));
  forma('#14162F', [[250, 760], [520, 690], [840, 800], [790, 1080], [520, 1020], [290, 1100]], true, 12);
  const s = 59 - Math.floor(t * 6);
  g.font = '700 120px Pop'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#FFB84A'; g.fillText('3d 11:' + String(s).padStart(2, '0'), 545, 890);
}); vinhetaF(.6); });

P(31, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.2, k), 540, 850);
  sala(T, true);
  const p = { x: 540, y: 850 + (178 + 190 + 112) * 3, s: 3, T, chao: false, cabeca: 'surpreso', maoNaFrente: true };
  if (k > .4) { p.maos = [alvo('lucas', p, 0, 300, 770), alvo('lucas', p, 1, 780, 770)]; p.cotovelos = [-1, 1]; }
  lu(p);
  noite('#8488C8');
  brilho(880, 500, 600, '255,184,90', .45);
}); vinhetaF(.65); });

function sofaNoite(T, o = {}) {
  sala(T, true); abajur(990, 1620);
  sofaTras(480, 1500, 840);
  boneco('pai', { x: 620, y: 1770, s: 1.08, T, chao: false, cabeca: piscada(T, o.pai || 'feliz', 1), cabecaGira: -.14, maos: o.maosPai || [[-150, 60], [20, 200]], cotovelos: [1, -1] });
  lu({ x: 360, y: 1690, s: 1.08, T, chao: false, cabeca: o.lucas || 'surpreso', cabecaGira: o.gira ?? .08, maos: [[20, 170], [-20, 170]], cotovelos: [1, -1] });
  sofaFrente(480, 1490, 840);
  manta(480, 1475, 600, 250);
  noite('#7A7EC0'); luzAbajur(990, 1620);
}
P(32, 0, 'whip', (k, t, T) => { cena(() => { camera(lerp(.98, 1.14, k), 500, 1150); sofaNoite(T); }); vinhetaF(.55); });

P(33, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.05 + k * .12, 470, 1060);
  ceu(['#0A0D28', '#232A66']); brilho(430, 1060, 700, '255,120,80', .3 + .25 * Math.max(0, Math.sin(T * 6.28)));
  pulso(hms(600 - t * 4), 'faltam', { cor: '#FF6B5A' });
}); vinhetaF(.65); });

P(34, 0, 'flash', (k, t, T) => { cena(() => {
  camera(lerp(1.12, 1.0, eo(k)), 540, 950);
  sala(T, false);
  const p = { x: 540, y: 1900, s: 1.75, T, cabeca: 'feliz', cabecaGira: -.14, chao: false };
  const bal = Math.sin(T * 2.4) * 20;
  p.maos = [alvo('pai', p, 0, 440 + bal, 1080), alvo('pai', p, 1, 720, 1300)]; p.cotovelos = [1, 1];
  boneco('pai', p);
  g.save(); g.translate(430 + bal, 1000); g.rotate(-.3);
  bola(40, 70, 190, 130, '#BFE3F0'); g.strokeStyle = OL; g.lineWidth = 9; g.beginPath(); g.ellipse(40, 70, 190, 130, 0, 0, 7); g.stroke();
  close('lucas', 'sonhando', .85, -90, 0, { T, filtro: undefined, maos: [[40, 100], [-40, 100]] });
  bola(80, 110, 170, 100, '#BFE3F0'); g.beginPath(); g.ellipse(80, 110, 170, 100, 0, .2, 3.4); g.stroke(); g.restore();
  gomo(250 + bal, 1210, 470 + bal, 1140, 45, '#C98B62'); mao(480 + bal, 1135, 54, '#C98B62');
}); sepia(); poeirinha(T, 14); });

P(35, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 540, 850, 0, T, k * .06);
  desfocado(() => { sala(T, true); close('pai', 'feliz', 2.4, 580, 720, { T, cabecaGira: -.18 }); });
  noite('#8488C8'); brilho(900, 500, 700, '255,184,90', .45);
}); const pisca = Math.max(0, Math.sin(seg(k, .1, .45) * Math.PI)) * .55; palpebras(Math.max(pisca, ei(seg(k, .52, 1)))); });

// ---------------------------------------------------------------- 5. zero
P(36, 0, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.15, 1.0, eo(k)), 540, 900);
  parede('#C9C6EA', '#BFBBE4'); chao(1500, '#A9805C');
  janela(230, 420, 620, 720, false); brilho(760, 600, 560, '255,226,150', .75);
  const v = Math.sin(T * 2) * 24;
  for (const d of [-1, 1]) {
    g.beginPath(); g.moveTo(540 + d * 420, 360); g.lineTo(540 + d * 270, 360); g.bezierCurveTo(540 + d * 250, 700, 540 + d * 360 + v, 860, 540 + d * 330 + v, 1220); g.lineTo(540 + d * 450, 1220); g.closePath();
    g.fillStyle = '#F29BB8'; g.fill(); g.strokeStyle = OL; g.lineWidth = 8; g.stroke();
  }
  ret(80, 330, 920, 30, '#8A5A40', 12, 7);
}); manha(.6); poeirinha(T, 20); palpebras(1 - eio(seg(k, .1, .7))); });

P(37, 0, 'corte', (k, t, T) => { cena(() => {
  const s = eio(seg(k, .35, .75));
  camera(lerp(1.0, 1.12, k), 500, 1200);
  quarto(T, false);
  cama(520, 1480, 820, false);
  g.save(); g.translate(lerp(560, 470, s), 1390); g.rotate(-1.5 * (1 - s));
  lu({ x: 0, y: 190, s: 1.1, T, chao: false, cabeca: s > .6 ? 'surpreso' : s < .2 ? 'sonhando' : 'neutro', maos: [[20, 170], [-20, 170]], cotovelos: [1, -1] });
  g.restore();
  manta(640, 1420, 600, 180, '#7FA8D8');
}); manha(.7); poeirinha(T); });

P(38, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .24, 440, 1080);
  ret(-300, -300, 1700, 2500, '#E9E4F4', 0, 0);
  pulso(seg(k, .12, 1) > 0 ? '0' : '', '', { cor: '#FFFFFF' });
}); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'saturation'; g.globalAlpha = .85; g.fillStyle = '#808080'; g.fillRect(0, 0, W, H); g.restore(); vinhetaF(.55); });

// ---------------------------------------------------------------- 6. primeira virada
P(39, 0, 'whip', (k, t, T) => { cena(() => {
  camera(1.1, 540, 1150, 9, T, .045);
  parede('#EBD3B4', '#E4C8A5'); chao(1500);
  for (let i = 0; i < 6; i++) { const x = ((i * 460 - t * 1500) % 2760 + 2760) % 2760 - 560; ret(x, 520, 270, 980, '#A9704C', 10, 9); bola(x + 220, 1020, 20, 20, '#E0B860'); }
  lu({ x: 520, y: 1750, s: 1.5, T, ...anda(T, 15, 120, 90), inclina: .22, cabeca: 'surpreso', maos: [[-110 * Math.sin(T * 15), 100], [110 * Math.sin(T * 15), 100]], cotovelos: [1, 1] });
  poeira(380, 1760, (t * 2.4) % 1, 10, 300);
}); riscos(T, .35); manha(.3); });

P(40, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.0 + k * .12, 540, 1150);
  quarto(T, false); cama(540, 1480, 800, true);
}); manha(.45); poeirinha(T, 14); });

P(40, .5, 'whip', (k, t, T) => { cena(() => {
  camera(1.02 + k * .1, 540, 900);
  parede('#BFD9DC', '#B3D0D4'); chao(1480, '#C9D8D8');
  ret(180, 330, 400, 520, '#DCEBF0', 190, 14); g.strokeStyle = 'rgba(255,255,255,.8)'; g.lineWidth = 26; g.beginPath(); g.moveTo(270, 500); g.lineTo(380, 430); g.stroke();
  ret(160, 980, 440, 120, '#FFFFFF', 50, 9); ret(320, 1100, 120, 380, '#FFFFFF', 20, 9); ret(360, 900, 40, 90, '#C9C4D6', 14, 6);
  ret(700, 620, 200, 480, '#7FA8D8', 30, 9); ret(680, 610, 240, 30, '#C9C4D6', 12, 6);
  const gota = (T * 1.4) % 1; bola(380, 990 + gota * 60, 9, 13, '#8FB8D8');
}); manha(.3); });

P(41, 0, 'zoom', (k, t, T) => { const grita = k > .15; cena(() => {
  camera(lerp(1.0, 1.25, eo(k)), 540, 900, grita ? 17 : 0, T);
  ceu(['#F4A261', '#B8435A']); riscos(T, .18);
  close('lucas', 'chorando', 3.0, 540, 940, { T, suor: true, maos: [[70, -20], [-70, -20]], cotovelos: [1, -1] });
  g.fillStyle = '#7E3540'; g.strokeStyle = OL; g.lineWidth = 14; g.beginPath(); g.ellipse(542, 1180, 80, 66 + Math.sin(T * 28) * 8, 0, 0, 7); g.fill(); g.stroke();
}); texto('PAI!', 540, 330, 250, '#FFD23F', back(seg(k, .15, .35)), Math.sin(T * 24) * .04); vinhetaF(.45); });

P(42, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.0 + k * .08, 540, 1000);
  parede('#8F86B8', '#857CB0'); chao(1500, '#6E5648');
  brilho(760, 1000, 560, '255,214,130', .75); ret(640, 420, 360, 1080, '#FFE2A0', 12, 10);
  lu({ x: 260, y: 1720, s: 1.25, T, costas: true });
}); balao(700, 560, 'Na cozinha.', seg(k, .05, .4), { tam: 62, rabo: 1 }); vinhetaF(.5); });

function paiSentado(T, o = {}) {
  ret(380, 1480, 320, 46, '#8A5A40', 14, 8); for (const x of [400, 650]) ret(x, 1520, 30, 220, '#8A5A40', 8, 7); ret(380, 1060, 40, 440, '#8A5A40', 12, 8);
  const p = { x: 560, y: 1760, s: 1.22, T, quadril: 80, cabeca: piscada(T, o.cabeca || 'preocupado'), chao: false, pes: [[-80, 0], [80, 0]], joelhos: [-1, 1] };
  p.maos = [alvo('pai', p, 0, 480, 1400), alvo('pai', p, 1, 640, 1400)]; p.cotovelos = [1, -1];
  boneco('pai', p);
  bolsa(560, 1430, 1.0);
}
P(43, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(.98, 1.14, k), 540, 1150);
  cozinha(T, false); paiSentado(T, { cabeca: 'neutro' });
}); manha(.55); poeirinha(T, 12); });

P(44, 0, 'corte', (k, t, T) => { cena(() => {
  const v = eo(k * 2.2);
  camera(1.1 + k * .1, 540, 1250, k < .3 ? 16 * (1 - k * 3) : 0, T);
  cozinha(T, false);
  for (const x of [430, 650]) { gomo(x, 100, x, 1640, 105, '#5C5A6E'); g.save(); g.translate(x, 1730); g.scale(2.1, 2.1); sapato(CORPOS.pai, 0, 0, x < 540 ? -1 : 1); g.restore(); }
  const p = { x: lerp(-100, 290, v), y: 1820, s: 1.5, T, quadril: 60, inclina: .25, cabeca: 'chorando', pes: [[-110, 0], [60, 0]], joelhos: [-1, -1] };
  if (v > .6) { p.maos = [alvo('lucas', p, 0, 560, 1360), alvo('lucas', p, 1, 540, 1180)]; p.cotovelos = [1, -1]; }
  lu(p);
}); manha(.3); vinhetaF(.4); });

function levanta(T, h, cab, o = {}) {
  const p = { x: 720, y: 1810, s: 1.4, T, inclina: o.inc || 0, quadril: o.quad || 0, cabeca: cab, suor: o.suor };
  const lx = 330, ly = 1800 - h;
  p.maos = [alvo('pai', p, 0, lx + 70, ly - 270), alvo('pai', p, 1, lx + 130, ly - 230)]; p.cotovelos = [1, 1];
  lu({ x: lx, y: ly, s: 1.2, T, chao: h < 10, cabeca: o.lucas || 'triste', pes: h > 20 ? [[-34, 0], [40, -24]] : undefined });
  boneco('pai', p);
}
P(45, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.04, 500, 1100, 0, T);
  cozinha(T, false); levanta(T, eio(k / .36) * 190, 'neutro', { quad: 60 * (1 - eio(k / .36)), inc: -.25 * (1 - k) });
}); manha(.3); });
P(45, .36, 'flash', (k, t, T) => { cena(() => {
  camera(1.08 + k * .08, 540, 1000, 26 * (1 - k), T);
  cozinha(T, false); levanta(T, 190 + Math.sin(T * 40) * 4, 'triste', { inc: -.12, suor: true, lucas: 'surpreso' });
  brilho(720, 1260, 300, '255,70,50', .75);
}); texto('ai…', 800, 430, 140, '#FF6B5A', back(seg(k, 0, .3)), .15); vinhetaF(.55); });
P(45, .68, 'corte', (k, t, T) => { cena(() => {
  camera(1.06, 500, 1150);
  cozinha(T, false); levanta(T, 190 * (1 - eio(k * 1.4)), 'triste', { quad: 80 * eio(k * 1.4), inc: -.22 * eio(k), suor: true });
}); manha(.3); });

P(46, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.02 + k * .1, 540, 950);
  ceu(['#0A1238', '#1D3470']);
  for (let i = 0; i < 20; i++) { ret(-100, i * 100, 1300, 3, 'rgba(140,190,255,.16)', 0, 0); ret(i * 100 - 200, -100, 3, 2200, 'rgba(140,190,255,.16)', 0, 0); }
  boneco('pai', { x: 540, y: 2050, s: 2.1, T, costas: true, chao: false, filtro: 'brightness(.55) sepia(1) hue-rotate(175deg) saturate(2)' });
  for (let i = 0; i < 8; i++) { const y = 800 + i * 74, dor = i === 5 || i === 6; ret(496, y, 88, 54, dor ? '#FF6B5A' : '#DDEBFF', 20, 7); if (dor) brilho(540, y + 27, 150, '255,90,60', .55 + .45 * Math.sin(T * 9)); }
  circulo(540, 1200, 190, 120, seg(k, .25, .7));
}); vinhetaF(.55); });

P(47, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.0 + k * .08, 540, 1100);
  sala(T, false);
  boneco('pai', { x: 280, y: 1780, s: 1.35, T, cabeca: 'triste', cabecaGira: .18, inclina: .05 });
  ret(610, 1360, 360, 330, '#C99A6E', 20, 9); ret(610, 1470, 360, 40, '#E8CFA8', 4, 5); texto('PESADO', 790, 1590, 56, '#7A4D36');
  const x = back(seg(k, .35, .6));
  g.save(); g.translate(790, 1500); g.scale(x, x); g.strokeStyle = OL; g.lineWidth = 80; g.lineCap = 'round'; const cruz = () => { g.beginPath(); g.moveTo(-170, -170); g.lineTo(170, 170); g.moveTo(170, -170); g.lineTo(-170, 170); g.stroke(); }; if (x > 0) { cruz(); g.strokeStyle = '#E0433A'; g.lineWidth = 52; cruz(); } g.restore();
}); manha(.3); });

P(48, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.12, k), 540, 850);
  desfocado(() => cozinha(T, false));
  close('lucas', 'chorando', 3.0, 540, 900, { T: T * .6, cabecaGira: -.08 });
}); manha(.25); vinhetaF(.5); });

P(49, 0, 'corte', (k, t, T) => { cena(() => {
  if (k < .5) { camera(1.05 + k * .16, 540, 760); desfocado(() => cozinha(T, false)); close('pai', 'triste', 3.4, 540, 760, { T: T * .5, cabecaGira: .1 }); }
  else { camera(1.0 + (k - .5) * .3, 450, 1060); desfocado(() => cozinha(T, false)); pulso('0', '', { cor: '#FFFFFF' }); }
}); vinhetaF(.55); });

P(50, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.14, k), 540, 800);
  desfocado(() => cozinha(T, false));
  close('pai', k < .35 ? 'triste' : 'emocionado', 2.9, 540, 800, { T: T * .6 });
}); manha(.45); vinhetaF(.5); });

function corredorNoite(T) { parede('#8F86B8', '#857CB0'); chao(1560, '#6E5648'); janela(100, 520, 240, 340, true); brilho(900, 900, 560, '255,200,120', .6); ret(740, 520, 330, 1040, '#FFE2A0', 12, 10); }
P(51, 0, 'flash', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.18, k), 560, 1150);
  corredorNoite(T);
  colo(lerp(330, 600, k), 1790, 1.28, T * .8, { anda: true, cabeca: 'feliz', relogio: 0, luz: '#FFFFFF' });
  noite('#9A9AD0', .75);
}); sepia(); poeirinha(T, 16); });

P(52, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .1, 540, 900);
  ceu(['#2A1F3E', '#5A4262']); brilho(540, 800, 700, '255,200,130', .55);
  g.save(); g.translate(560, 960); g.rotate(-.5); close('lucas', 'sonhando', 3.0, 0, 0, { T: T * .5, maos: [[50, 100], [-50, 100]], cotovelos: [1, -1] }); g.restore();
  gomo(-100, 1420, 420, 1330, 110, '#C98B62'); mao(450, 1320, 130, '#C98B62');
  for (let i = 0; i < 3; i++) { const v = (T * .5 + i / 3) % 1; texto('z', 760 + v * 130, 720 - v * 380, 60 + v * 80, '#FFFFFF', Math.sin(v * 3.14), .2); }
}); sepia(); });

// ---------------------------------------------------------------- 7. segunda virada
P(53, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.1, 1.0, k), 540, 1100);
  quarto(T, false);
  ret(730, 560, 300, 870, '#FFE9C0', 10, 9);
  const e = eio(seg(k, .35, .85));
  if (e > 0) boneco('avo', { x: lerp(990, 800, e), y: 1620, s: 1.15, T, ...(e < 1 ? anda(T, 5, 40, 24) : {}), cabeca: 'preocupado', cabecaGira: -.12 });
  lu({ x: 330, y: 1780, s: 1.4, T, quadril: 96, inclina: .12, cabeca: 'chorando', pes: [[-120, 0], [100, 0]], joelhos: [-1, 1], maos: [[70, 40], [-70, 40]], cotovelos: [1, -1] });
  lagrima(270, 1240, T, 0, 1.2); lagrima(450, 1250, T, .5, 1.2);
}); manha(.35); vinhetaF(.45); });

P(54, 0, 'whip', (k, t, T) => { cena(() => {
  const abre = eio(seg(k, .1, .8));
  camera(1.0 + k * .16, 540, 1080);
  gavetaFundo(abre, () => { relogio(540, 1100, 110, '0', '', { cor: '#FFFFFF', rot: -.2 }); ret(180, 900, 180, 220, '#F4E6C8', 10, 6); });
  const hy = 990 + abre * 520;
  gomo(-150, hy + 420, 260, hy + 160, 92, '#6FAE8E'); gomo(260, hy + 160, 430, hy + 40, 56, '#C98B62'); mao(460, hy + 24, 78, '#C98B62');
  brilho(540, 1100, 460, '255,220,140', abre * .5);
}); vinhetaF(.55); });

function palma(grande, T, o = {}) {
  gomo(540, 2200, 540, 1450, 170, '#6FAE8E');
  gomo(540, 1480, 540, 1250, 125, '#C98B62');
  for (let i = 0; i < 4; i++) gomo(350 + i * 126, 1120, 330 + i * 140, 780 + Math.abs(i - 1.4) * 56, 56, '#C98B62');
  gomo(320, 1260, 130, 1010, 66, '#C98B62');
  mao(540, 1150, 270, '#C98B62');
  relogio(555, 1080, o.r || 165, grande, '', { cor: '#FFFFFF', rot: -.14 });
}
P(54, .52, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .12, 540, 1050);
  desfocado(() => quarto(T, false));
  palma('0', T);
  for (let i = 0; i < 8; i++) { const a = i / 8 * 6.28 + T; brilho(555 + Math.cos(a) * 280, 1080 + Math.sin(a) * 250, 26, '255,230,160', .5 + .5 * Math.sin(T * 5 + i)); }
}); vinhetaF(.55); });

P(55, 0, 'corte', (k, t, T) => { cena(() => {
  camera(lerp(1.02, 1.12, k), 540, 850);
  desfocado(() => quarto(T, false));
  close('avo', k < .55 ? 'neutro' : 'emocionado', 2.7, 540, 800, { T, cabecaGira: -.08 });
}); manha(.4); vinhetaF(.45); });

P(56, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(1.1 + k * .2, 540, 920);
  ceu(['#1A1430', '#4A3860']); brilho(540, 920, 650, '255,214,140', .4);
  relogio(540, 920, 270, '0', '', { cor: '#FFFFFF' });
}); texto(Math.round(lerp(1, 30, eo(k * 1.6))) + ' anos', 540, 340, 140, '#FFD23F', back(seg(k, .08, .3))); poeirinha(T, 26); vinhetaF(.65); });

P(57, 0, 'flash', (k, t, T) => { cena(() => {
  camera(lerp(1.18, 1.02, eo(k)), 540, 1150);
  ruaDia(T);
  colo(540, 1780, 1.38, T * .8, { adulto: 'avo-jovem', crianca: 'pai-crianca', olho: 'feliz', cabeca: 'neutro', escala: .86, relogio: 0, luz: '#FFFFFF' });
}); sepia(); poeirinha(T, 14); });

P(58, 0, 'corte', (k, t, T) => { cena(() => {
  camera(1.08, 540, 1150, 5, T);
  ruaDia(T, -t * 220);
  colo(540, 1780, 1.25, T * 1.6, { adulto: 'avo-jovem', crianca: 'pai-crianca', olho: 'neutro', cabeca: 'preocupado', anda: true });
}); riscos(T, .16); sepia(); texto('atrasada!', 790, 470, 86, '#FFFFFF', back(seg(k, .1, .35)), .12); });

P(58, .36, 'corte', (k, t, T) => { cena(() => {
  const d = eio(seg(k, 0, .45));
  camera(1.1, 540, 1200, k > .45 ? 14 * (1 - seg(k, .45, .7)) : 0, T);
  ruaDia(T, -300);
  const a = { x: 650, y: 1800, s: 1.3, T, inclina: -.32 * d, quadril: 60 * d, cabeca: 'preocupado' };
  const cy = lerp(1420, 1800, d);
  a.maos = [alvo('avo-jovem', a, 0, 400, cy - 280), [40, 220]]; a.cotovelos = [-1, -1];
  boneco('pai-crianca', { x: 340, y: cy, s: 1.25, T, chao: d > .95, relogio: 0, luzRelogio: '#FFFFFF', cabeca: d > .9 ? 'surpreso' : 'neutro', maos: d > .9 ? undefined : [[-60, -20], [60, 40]] });
  boneco('avo-jovem', a);
  poeira(340, 1810, seg(k, .45, .9), 12, 280, '232,222,205');
}); sepia(); });

P(58, .72, 'zoom', (k, t, T) => { cena(() => {
  camera(1.0 + k * .12, 480, 1200);
  ruaDia(T, -340);
  boneco('avo-jovem', { x: lerp(700, 900, k), y: 1500, s: .82, T, costas: true, ...anda(T, 8) });
  boneco('pai-crianca', { x: 300, y: 1830, s: 1.55, T, relogio: 0, luzRelogio: '#FFFFFF', cabeca: 'triste', maos: [[10, 150], [60, -40]], cotovelos: [1, 1], cabecaGira: .1 });
}); sepia(); });

P(59, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 540, 850);
  desfocado(() => quarto(T, false));
  if (k < .55) close('pai', k < .25 ? 'neutro' : 'surpreso', 2.9, 540, 800, { T });
  else close('avo', 'emocionado', 2.7, 540, 820, { T: T * .5 });
}); manha(.35); vinhetaF(.55); });

function colinho(T, quem, o = {}) {
  quarto(T, false);
  sofaTras(600, 1380, 640);
  const a = { x: 600, y: 1620, s: 1.3, T: T * .6, chao: false, cabeca: o.avo || 'fechado', cabecaGira: -.2 };
  const carinho = Math.sin(T * 3) * 30;
  a.maos = [alvo('avo', a, 0, 500 + carinho, 1240 + carinho * .3), alvo('avo', a, 1, 660, 1360)]; a.cotovelos = [-1, 1];
  boneco('avo', a);
  sofaFrente(600, 1370, 640);
  manta(590, 1370, 470, 190, '#8E7BB0');
  const s = o.s || 1.25, c = CORPOS[quem];
  boneco(quem, { x: o.x || 250, y: 1800, s, T: T * .5, quadril: c.perna - 60, inclina: o.inc || .62, cabeca: o.cabeca || 'chorando', cabecaGira: .42, alfa: o.alfa,
    pes: [[-170, 0], [-60, 0]], joelhos: [-1, -1], maos: [[60, 150], [80, 90]], cotovelos: [1, 1], relogio: undefined });
  mao(500 + carinho, 1240 + carinho * .3, 42, '#C98B62');
}
P(60, 0, 'whip', (k, t, T) => { cena(() => {
  camera(lerp(.98, 1.2, eio(k)), 520, 1220);
  colinho(T, 'pai', { s: 1.2, x: 270 });
}); manha(.55); poeirinha(T, 18); vinhetaF(.4); });

P(61, 0, 'corte', (k, t, T) => {
  const m = eio(seg(k, .12, .62));
  cena(() => { camera(1.2 + k * .06, 520, 1220); colinho(T, 'pai', { s: 1.2, x: 270 }); });
  if (m > 0) { const q = QUADRO.getContext('2d'); cena(() => { camera(1.2 + k * .06, 520, 1220); colinho(T, 'pai-crianca', { s: 1.45, x: 285, inc: .55 }); sepia(); }); q.clearRect(0, 0, W, H); q.drawImage(cv, 0, 0); cena(() => { camera(1.2 + k * .06, 520, 1220); colinho(T, 'pai', { s: 1.2, x: 270 }); }); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = m; g.drawImage(QUADRO, 0, 0); g.restore(); }
  manha(.5); poeirinha(T, 20); vinhetaF(.45);
});

// ---------------------------------------------------------------- 8. o final
P(62, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.1, k), 540, 1150);
  sala(T, false);
  boneco('mae', { x: 860, y: 1700, s: 1.05, T, cabeca: 'feliz', maos: [[-60, 60], [20, 220]], cotovelos: [1, -1] });
  boneco('pai', { x: lerp(180, 420, eo(k)), y: 1770, s: 1.18, T, ...(k < .8 ? anda(T, 3, 34, 18) : {}), cabeca: 'feliz', inclina: .05 });
  lu({ x: 680, y: 1850, s: 1.05, T, quadril: -Math.abs(Math.sin(T * 7)) * 36, cabeca: 'feliz', maos: [[-80, -60], [80, -60]], cotovelos: [-1, 1] });
  bolsa(lerp(180, 420, eo(k)) - 150, 1700, .65);
}); manha(.6); poeirinha(T, 18); });

P(63, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.05, 1.22, k), 450, 1140);
  sala(T, true); abajur(990, 1620);
  sofaTras(500, 1440, 880);
  ret(110, 1120, 380, 300, '#F7F4EE', 120, 9);
  g.save(); g.beginPath(); g.rect(-600, -600, 2300, 2060); g.clip(); g.save(); g.translate(310, 1220); g.rotate(-.45);
  close('lucas', k < .55 ? 'neutro' : 'sonhando', 1.25, 0, 0, { T: T * .5, maos: [[30, 160], [-30, 160]], cotovelos: [1, -1] });
  g.restore(); g.restore();
  sofaFrente(500, 1440, 880);
  manta(590, 1350, 640, 230);
  noite('#9A9ED4', .85); luzAbajur(990, 1620);
}); vinhetaF(.55); });

P(64, 0, 'corte', (k, t, T) => { cena(() => {
  if (k < .42) {
    camera(1.1, 540, 1200);
    sala(T, true);
    const e = eo(k / .3);
    for (const [x, d] of [[430, -1], [650, 1]]) { const px = x + (1 - e) * 400; gomo(px, -200, px, 1480, 110, '#5C5A6E'); g.save(); g.translate(px, 1580); g.scale(2.2, 2.2); sapato(CORPOS.pai, 0, 0, d); g.restore(); }
  } else {
    camera(1.02 + (k - .42) * .2, 540, 900);
    sala(T, true);
    const d = eio(seg(k, .55, .95));
    boneco('pai', { x: 540, y: 2150, s: 2.0, T: T * .5, chao: false, cabeca: k > .75 ? 'triste' : 'preocupado', cabecaGira: .14,
      maos: [[lerp(70, -20, d), lerp(90, 255, d)], [lerp(-70, 20, d), lerp(90, 255, d)]], cotovelos: [1, -1] });
  }
  noite('#9A9ED4', .8); brilho(900, 600, 750, '255,184,90', .55);
}); vinhetaF(.6); });

P(65, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.12, k), 540, 1000);
  sala(T, true);
  if (k < .45) {
    close('lucas', k < .15 ? 'sonhando' : 'neutro', 3.0, 540, 900, { T });
  } else {
    const v = eio(seg(k, .45, .8));
    gomo(1350, 450, 800, 830, 190, '#5B8FD9'); gomo(800, 830, 620, 960, 105, '#C98B62'); mao(560, 1000, 165, '#C98B62');
    for (let i = 0; i < 3; i++) gomo(500 + i * 50, 1080 + i * 6, 420 + i * 70, 1200 + i * 10, 40, '#C98B62');
    const x = lerp(60, 450, v), y = lerp(1560, 1110, v);
    gomo(-350, y + 560, x - 240, y + 160, 125, '#F2C45A'); gomo(x - 240, y + 160, x - 30, y + 20, 70, '#D9A27C'); mao(x, y, 100, '#D9A27C');
    for (let i = 0; i < 2; i++) gomo(x + 20, y - 40 + i * 56, x + 120, y - 60 + i * 60, 30, '#D9A27C');
    if (v > .9) brilho(500, 1060, 380, '255,214,130', .6);
  }
  noite('#9A9AD8', .8); brilho(940, 520, 700, '255,184,90', .45);
}); vinhetaF(.55); });

function indo(T, k, o = {}) {
  corredorNoite(T);
  const x = lerp(o.x0 || 400, o.x1 || 640, k), y = lerp(1830, 1700, k), s = lerp(1.3, 1.05, k);
  const passo = anda(T, 3.2, 36, 22);
  const a = { x: x + 120 * s, y, s: s * 1.02, T, ...passo, costas: true }, l = { x: x - 130 * s, y, s, T, ...anda(T + .3, 3.8, 36, 24), costas: true };
  const mx = x - 15 * s, my = y - 300 * s;
  a.maos = [alvo('pai', a, 0, mx, my), [20, 270]]; a.cotovelos = [-1, -1];
  l.maos = [[-30, 180], alvo('lucas', l, 1, mx, my)]; l.cotovelos = [1, 1]; l.relogio = undefined;
  boneco('pai', a); boneco('lucas', l);
}
P(66, 0, 'escuro', (k, t, T) => { cena(() => { camera(1.04, 560, 1150); indo(T, k * .75); noite('#9A9AD0', .7); brilho(900, 1000, 600, '255,196,110', .35); }); poeirinha(T, 18); vinhetaF(.55); });

P(67, 0, 'zoom', (k, t, T) => { cena(() => {
  camera(lerp(1.0, 1.2, eio(k)), 540, 860);
  ceu(['#2A1F4A', '#6A4262']); brilho(880, 500, 800, '255,196,110', .6);
  close('pai', 'feliz', 2.0, 730, 560, { T: T * .6, cabecaGira: -.1 });
  close('lucas', k > .45 && k < .52 ? 'sonhando' : 'neutro', 2.7, 410, 1020, { T, cabecaGira: -.14 });
}); vagalumes(12, T, 540, 900, 1000, 1100, .55); vinhetaF(.5); });

// surpresa no fim: os dois relógios guardados na gaveta da avó
P(68, 0, 'escuro', (k, t, T) => { cena(() => {
  camera(lerp(1.12, 1.26, k), 540, 1150);
  const v = back(seg(k, .22, .5));
  gavetaFundo(1, () => {
    relogio(400, 1130, 105, '0', '', { cor: '#FFFFFF', rot: -.16 });
    if (v > 0) { g.save(); g.translate(690, 1140); g.scale(v, v); relogio(0, 0, 105, '0', '', { cor: '#FFB84A', rot: .14 }); g.restore(); }
  });
  noite('#8C88C0', .75);
  brilho(540, 1130, 520, '255,214,140', .45);
}); poeirinha(T, 20); vinhetaF(.7); texto('O relógio', 540, 400, 120, '#FFD23F', back(seg(k, .5, .75))); });

const NOMES = ['lucas-neutro', 'lucas-surpreso', 'lucas-preocupado', 'lucas-sonhando', 'lucas-feliz', 'lucas-triste', 'lucas-chorando', 'lucas-bravo', 'lucas-umolho', 'lucas-costas'];
for (const q of ['pai', 'pai-crianca', 'mae', 'avo', 'avo-jovem', 'bia']) for (const e of ['neutro', 'feliz', 'surpreso', 'preocupado', 'fechado', 'emocionado', 'triste', 'chorando', 'costas']) NOMES.push(q + '-' + e);
for (const q of ['homem', 'mulher']) for (const e of ['preocupado', 'fechado']) NOMES.push(q + '-' + e);
iniciar('../render/ep03-o-relogio/tempos.json', NOMES);
