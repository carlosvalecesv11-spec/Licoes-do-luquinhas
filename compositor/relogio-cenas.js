/* EP03: O relógio — cenários, objetos e poses compartilhadas pelos planos. */

// ---------------------------------------------------------------- personagens
const lu = (p) => boneco('lucas', { relogio: 0, ...p });
/* converte um ponto da tela (coordenadas da cena) em alvo de mão relativo ao ombro */
function alvo(quem, p, i, wx, wy) {
  const c = CORPOS[quem], s = p.s || 1, lado = i ? 1 : -1, inc = p.inclina || 0;
  const h = c.tronco - 48, l = lado * (c.tw / 2 - 14);
  const ox = (p.quadrilX || 0) + Math.sin(inc) * h + Math.cos(inc) * l, oy = -c.perna + (p.quadril || 0) - Math.cos(inc) * h + Math.sin(inc) * l;
  return [(wx - p.x) / s * (p.vira ? -1 : 1) - ox, (wy - p.y) / s - oy];
}
function mao(x, y, r, cor) { g.fillStyle = cor; g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.stroke(); }
const piscada = (T, cab, f = 0) => ((T + f) % 3.1) < .12 ? 'fechado' : cab;
function lagrima(x, y, T, f = 0, r = 1) {
  const k = (T * 1.1 + f) % 1;
  g.save(); g.translate(x, y + k * 150 * r); g.globalAlpha = 1 - k * k; g.fillStyle = '#BFE3FF'; g.strokeStyle = OL; g.lineWidth = 5 * r;
  g.beginPath(); g.moveTo(0, -26 * r); g.quadraticCurveTo(22 * r, 10 * r, 0, 18 * r); g.quadraticCurveTo(-22 * r, 10 * r, 0, -26 * r); g.fill(); g.stroke(); g.restore();
}

/* alguém carregando uma criança deitada nos braços. (x,y) = chão do adulto */
function colo(x, y, s, T, o = {}) {
  const adulto = o.adulto || 'pai', crianca = o.crianca || 'lucas', C = CORPOS[adulto];
  const anim = o.anda ? anda(T, 4.2, 44, 28) : {};
  const sobe = o.sobe || 0, cy = y - (C.perna + C.tronco * .42) * s - sobe;
  const base = { x, y, s, T, ...anim, cabeca: o.cabeca || 'feliz', cabecaGira: -.1, chao: o.chao };
  base.maos = [alvo(adulto, base, 0, x - 120 * s, cy + 60 * s), alvo(adulto, base, 1, x + 120 * s, cy + 40 * s)];
  base.cotovelos = [1, -1];
  boneco(adulto, base);
  const sl = s * (o.escala || .82);
  g.save(); g.translate(x + 6 * s, cy); g.rotate(-1.38 + Math.sin(T * 2.2) * .015);
  boneco(crianca, { x: 0, y: 285 * sl, s: sl, T, chao: false, cabeca: o.olho || 'sonhando', relogio: o.relogio, luzRelogio: o.luz,
    pes: [[-34, -6], [50, -30]], joelhos: [1, 1], maos: [[30, 150], [-60, 110]], cotovelos: [1, 1] });
  g.restore();
  for (const [ax, ay, bx, by] of [[-170, 20, -60, 78], [170, 0, 66, 66]]) {
    gomo(x + ax * s, cy + ay * s, x + bx * s, cy + by * s, C.rb[1] * s, C.manga ? C.camisa : C.pele);
    mao(x + bx * s, cy + by * s, (C.rb[1] + 6) * s, C.pele);
  }
}

// ---------------------------------------------------------------- o relógio
function relogio(x, y, r, grande, pequeno = '', o = {}) {
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  const banda = o.banda || '#3B3F66';
  if (!o.semBanda) { ret(-r * .52, -r * 1.7, r * 1.04, r * 3.4, banda, r * .3, r * .05); for (let i = 0; i < 3; i++) bola(0, r * (1.18 + i * .18), r * .045, r * .045, '#20233F'); }
  ret(-r * 1.08, -r, r * 2.16, r * 2, '#C9C4D6', r * .46, r * .06);
  ret(r * 1.06, -r * .22, r * .16, r * .44, '#C9C4D6', r * .06, r * .045);
  ret(-r * .86, -r * .78, r * 1.72, r * 1.56, '#14162F', r * .3, r * .045);
  const cor = o.cor || '#FFB84A';
  g.textAlign = 'center'; g.textBaseline = 'middle';
  let tam = r * (pequeno ? .74 : .95); g.font = `700 ${tam}px Pop`;
  const w = g.measureText(grande).width; if (w > r * 1.5) { tam *= r * 1.5 / w; g.font = `700 ${tam}px Pop`; }
  g.shadowColor = cor; g.shadowBlur = r * .18; g.fillStyle = cor; g.fillText(grande, 0, pequeno ? -r * .14 : r * .03);
  if (pequeno) { g.font = `700 ${r * .25}px Pop`; const l = g.measureText(pequeno).width; if (l > r * 1.5) g.font = `700 ${r * .25 * r * 1.5 / l}px Pop`; g.fillText(pequeno, 0, r * .42); }
  g.shadowBlur = 0;
  g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = r * .09; g.lineCap = 'round'; g.beginPath(); g.moveTo(-r * .72, -r * .42); g.quadraticCurveTo(-r * .72, -r * .66, -r * .46, -r * .66); g.stroke();
  g.restore();
}
/* close: antebraço atravessando a tela com o relógio */
function pulso(grande, pequeno, o = {}) {
  const pele = o.pele || '#D9A27C', manga = o.manga || '#F2C45A';
  gomo(-300, 1330, 640, 1050, 150, pele);
  gomo(-420, 1370, -40, 1255, 205, manga);
  gomo(640, 1050, 830, 985, 120, pele);
  mao(900, 960, 165, pele);
  for (let i = 0; i < 4; i++) gomo(930 + i * 6, 850 + i * 74, 1080, 850 + i * 76, 36, pele);
  gomo(830, 860, 760, 790, 50, pele);
  if (o.antes) o.antes();
  relogio(430, 1090, o.r || 250, grande, pequeno, { rot: -.29, cor: o.cor });
}
const hms = (seg) => { seg = Math.max(0, Math.ceil(seg)); const m = Math.floor(seg / 60); return String(m).padStart(2, '0') + ':' + String(seg % 60).padStart(2, '0'); };

// ---------------------------------------------------------------- luz
function noite(cor = '#5C63A8', a = 1) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'multiply'; g.globalAlpha = a; g.fillStyle = cor; g.fillRect(0, 0, W, H); g.restore(); }
function manha(a = .5) { g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'lighter'; const gr = g.createLinearGradient(0, 0, 900, 1400); gr.addColorStop(0, `rgba(255,214,150,${a * .55})`); gr.addColorStop(1, 'rgba(255,214,150,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore(); }
function poeirinha(T, n = 16, cor = '255,236,190') { for (let i = 0; i < n; i++) brilho((rnd(i) * 1100 + T * 12 * (rnd(i + 1) - .4)) % 1100, (rnd(i + 20) * 1500 + T * 22 * rnd(i + 2)) % 1500, 9 + rnd(i + 3) * 12, cor, .35 + .25 * Math.sin(T * 3 + i)); }
function riscos(T, a = .5) { g.save(); g.globalAlpha = a; for (let i = 0; i < 22; i++) { const y = rnd(i) * 1900, x = ((rnd(i + 5) * 1600 - T * 3400) % 1600 + 1600) % 1600 - 250; ret(x, y, 150 + rnd(i + 2) * 260, 7, '#FFFFFF', 4, 0); } g.restore(); }
/* pálpebras da câmera: a = 0 aberto, 1 fechado */
function palpebras(a) {
  if (a <= 0) return;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#05060F';
  const h = 1060 * clamp(a);
  g.beginPath(); g.moveTo(-50, -50); g.lineTo(1130, -50); g.lineTo(1130, h - 130); g.quadraticCurveTo(540, h + 150 * (1 - a), -50, h - 130); g.fill();
  g.beginPath(); g.moveTo(-50, 1970); g.lineTo(1130, 1970); g.lineTo(1130, 1920 - h + 130); g.quadraticCurveTo(540, 1920 - h - 150 * (1 - a), -50, 1920 - h + 130); g.fill();
  g.restore();
}

// ---------------------------------------------------------------- cenários
function janela(x, y, w, h, escuro) {
  ret(x - 18, y - 18, w + 36, h + 36, '#F7F2E6', 12, 8);
  const gr = g.createLinearGradient(0, y, 0, y + h); (escuro ? ['#101640', '#3A3F7A'] : ['#9FD3EC', '#F2EEDD']).forEach((c, i) => gr.addColorStop(i, c));
  ret(x, y, w, h, gr, 4, 6);
  if (escuro) { bola(x + w * .7, y + h * .24, w * .13, w * .13, '#F4F0D8'); for (let i = 0; i < 9; i++) bola(x + rnd(i) * w, y + rnd(i + 9) * h, 3, 3, '#FFFFFF'); }
  else for (const [a, b, r] of [[.3, .3, .13], [.45, .33, .1], [.2, .34, .09]]) bola(x + a * w, y + b * h, r * w, r * w * .7, '#FFFFFF');
  ret(x + w / 2 - 6, y, 12, h, '#F7F2E6', 2, 4); ret(x, y + h / 2 - 6, w, 12, '#F7F2E6', 2, 4);
}
function chao(y, cor = '#B98A5E') { ret(-700, y, 2500, 2200 - y + 200, cor, 0, 8); for (let i = 0; i < 6; i++) ret(-700, y + 70 + i * 90, 2500, 5, 'rgba(60,36,30,.22)', 0, 0); for (let i = -4; i < 14; i++) ret(i * 170 + (i % 3) * 40, y + 8 + (((i % 4) + 4) % 4) * 90, 5, 70, 'rgba(60,36,30,.22)', 0, 0); }
function parede(cor, listra) { ret(-700, -600, 2500, 2800, cor, 0, 0); for (let x = -640; x < 1700; x += 150) ret(x, -600, 52, 2800, listra, 0, 0); }
function quadrinho(x, y, w, h, cor = '#8FB8D8') { ret(x, y, w, h, '#7A4D36', 10, 8); ret(x + 18, y + 18, w - 36, h - 36, '#F4E6C8', 6, 5); bola(x + w / 2, y + h * .42, w * .14, w * .14, '#D9A27C'); forma(cor, [[x + w * .24, y + h - 20], [x + w * .36, y + h * .58], [x + w * .64, y + h * .58], [x + w * .76, y + h - 20]], true, 5); }
function sala(T, escuro) {
  parede('#EBD3B4', '#E4C8A5'); janela(110, 430, 330, 420, escuro); quadrinho(640, 470, 190, 240); quadrinho(870, 560, 140, 180, '#F29BB8');
  ret(-700, 1370, 2500, 40, '#C9A57E', 0, 6); chao(1400);
  bola(540, 1700, 520, 110, '#C97B8E'); bola(540, 1700, 400, 78, '#E0A0AC');
}
function abajur(x, y) { ret(x - 8, y - 330, 16, 330, '#3B3F66', 6, 5); bola(x, y, 70, 20, '#3B3F66'); forma('#FFE2A0', [[x - 56, y - 430], [x + 56, y - 430], [x + 96, y - 310], [x - 96, y - 310]]); }
function luzAbajur(x, y, a = 1) { brilho(x, y - 340, 620, '255,184,90', .55 * a); brilho(x, y - 360, 170, '255,220,150', .8 * a); }
function sofaTras(x, y, w) { ret(x - w / 2, y - 330, w, 400, '#4FA7A8', 90, 9); ret(x - w / 2 + 40, y - 295, w / 2 - 56, 280, '#5DB6B5', 60, 6); ret(x + 16, y - 295, w / 2 - 56, 280, '#5DB6B5', 60, 6); }
function sofaFrente(x, y, w) {
  ret(x - w / 2 - 10, y, w + 20, 190, '#3F8F92', 46, 9); ret(x - w / 2 + 30, y - 6, w - 60, 62, '#5DB6B5', 28, 7);
  for (const l of [-1, 1]) ret(x + l * (w / 2) - 70, y - 120, 140, 300, '#4FA7A8', 64, 9);
  for (const l of [-1, 1]) ret(x + l * (w / 2 - 80) - 18, y + 186, 36, 46, '#6A4A3C', 8, 6);
}
function manta(x, y, w, h, cor = '#B49BE0') {
  g.beginPath(); g.moveTo(x - w / 2, y); g.quadraticCurveTo(x - w / 4, y - 40, x, y - 4); g.quadraticCurveTo(x + w / 4, y + 30, x + w / 2, y - 18); g.lineTo(x + w / 2 + 16, y + h); g.quadraticCurveTo(x, y + h + 30, x - w / 2 - 16, y + h); g.closePath();
  g.fillStyle = cor; g.fill(); g.strokeStyle = OL; g.lineWidth = 8; g.stroke();
  g.strokeStyle = mistura(cor.startsWith('#') ? cor : '#B49BE0', '#ffffff', .4); g.lineWidth = 12; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(x + i * w / 6, y + 30); g.quadraticCurveTo(x + i * w / 6 + 20, y + h / 2, x + i * w / 6, y + h - 20); g.stroke(); }
}
function cozinha(T, escuro) {
  parede('#CFE6DA', '#C3DED1');
  for (let i = 0; i < 24; i++) for (let j = 0; j < 4; j++) ret(-400 + i * 90, 930 + j * 90, 84, 84, (i + j) % 2 ? '#F2F6EE' : '#E2EEE4', 8, 3);
  janela(150, 400, 320, 350, escuro);
  ret(520, 380, 260, 330, '#E8B08A', 14, 8); ret(540, 400, 100, 290, '#F0C0A0', 8, 5); ret(660, 400, 100, 290, '#F0C0A0', 8, 5); bola(630, 560, 12, 12, OL); bola(670, 560, 12, 12, OL);
  ret(850, 560, 330, 960, '#F7F4EE', 40, 9); ret(850, 880, 330, 10, OL, 2, 0); ret(884, 760, 24, 96, '#C9C4D6', 10, 5); ret(884, 920, 24, 130, '#C9C4D6', 10, 5);
  ret(-300, 1250, 1130, 56, '#8E6A55', 12, 8); ret(-300, 1306, 1130, 214, '#E8B08A', 6, 8); for (let i = 0; i < 5; i++) { ret(-280 + i * 220, 1330, 190, 166, '#F0C0A0', 12, 5); bola(-120 + i * 220, 1370, 11, 11, OL); }
  chao(1520, '#A9805C');
}
function mesa(x, y, w) { for (const l of [-1, 1]) ret(x + l * (w / 2 - 50) - 22, y + 30, 44, 330, '#7A4D36', 10, 7); ret(x - w / 2, y, w, 56, '#B98A5E', 22, 9); ret(x - w / 2 + 20, y + 12, w - 40, 10, 'rgba(255,255,255,.3)', 4, 0); }
function xicara(x, y, s, T) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.strokeStyle = OL; g.lineWidth = 12; g.beginPath(); g.arc(62, -55, 34, -1.4, 1.4); g.stroke();
  ret(-62, -112, 124, 112, '#EF7D6D', 22, 8); bola(0, -108, 56, 13, '#6A3B2A');
  g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 11; g.lineCap = 'round';
  for (let i = -1; i <= 1; i++) { g.beginPath(); const f = T * 2 + i; g.moveTo(i * 30, -135); g.bezierCurveTo(i * 30 + Math.sin(f) * 34, -190, i * 30 - Math.sin(f) * 34, -230, i * 30 + Math.sin(f + 1) * 20, -280); g.stroke(); }
  g.restore();
}
function copo(x, y, rot, s = 1) { g.save(); g.translate(x, y); g.rotate(rot); g.scale(s, s); forma('rgba(205,235,248,.85)', [[-80, -130], [80, -130], [60, 130], [-60, 130]], true, 9); forma('rgba(120,185,235,.75)', [[-68, -40], [68, -40], [58, 118], [-58, 118]], false); ret(-52, -100, 16, 190, 'rgba(255,255,255,.6)', 8, 0); g.restore(); }
function quarto(T, escuro) {
  parede('#C9C6EA', '#BFBBE4'); janela(660, 400, 300, 380, escuro); quadrinho(150, 520, 180, 230, '#7CC48A');
  ret(-700, 1400, 2500, 34, '#A9A2D0', 0, 6); chao(1430, '#A9805C');
}
function cama(x, y, w, arrumada = true) {
  ret(x - w / 2 - 40, y - 330, 70, 470, '#8A5A40', 26, 9); ret(x + w / 2 - 30, y - 170, 70, 310, '#8A5A40', 26, 9);
  ret(x - w / 2, y - 60, w, 130, '#F7F4EE', 34, 9);
  ret(x - w / 2 + 30, y - 120, 210, 90, '#FFFFFF', 44, 8);
  if (arrumada) { ret(x - w / 2 + 260, y - 74, w - 270, 150, '#7FA8D8', 30, 9); ret(x - w / 2 + 260, y - 74, 54, 150, '#A9C4E8', 20, 7); }
}
function portaRiscos(T, ate) {
  parede('#EBD3B4', '#E4C8A5'); chao(1680);
  ret(250, 180, 620, 1500, '#A9704C', 18, 10); ret(290, 220, 540, 1460, '#B98058', 10, 7);
  bola(780, 1010, 30, 30, '#E0B860');
  [['4 anos', 1420], ['5 anos', 1285], ['6 anos', 1140], ['7 anos', 1000]].forEach(([n, y], i) => {
    if (i < ate) { ret(300, y, 150, 14, '#FFF3D6', 6, 0); g.font = '700 46px Pop'; g.textAlign = 'left'; g.fillStyle = '#FFF3D6'; g.fillText(n, 300, y - 18); }
  });
}
function gavetaFundo(aberta, conteudo) {
  ret(-700, -600, 2500, 3100, '#8A5A40', 0, 0); for (let i = 0; i < 14; i++) ret(-300, i * 160, 1700, 6, 'rgba(60,36,30,.3)', 0, 0);
  ret(90, 420, 900, 330, '#A9704C', 24, 10); ret(440, 560, 200, 46, '#E0B860', 20, 7);
  const dy = aberta * 520;
  ret(90, 790, 900, 140 + dy, '#3A241C', 24, 10);
  if (aberta > .05) { g.save(); g.beginPath(); g.rect(110, 810, 860, 100 + dy); g.clip(); ret(110, 810, 860, 620, '#7A5A48', 0, 0); ret(150, 850, 780, 540, '#8E6A55', 30, 6); if (conteudo) conteudo(); g.restore(); }
  ret(70, 900 + dy, 940, 260, '#B98058', 26, 10); ret(440, 1000 + dy, 200, 46, '#E0B860', 20, 7);
}
function movelGaveta(x, y, s, luz = 0) {
  g.save(); g.translate(x, y); g.scale(s, s);
  ret(-170, -430, 340, 430, '#A9704C', 20, 9);
  for (let i = 0; i < 3; i++) { ret(-145, -405 + i * 130, 290, 112, '#B98058', 12, 7); ret(-40, -362 + i * 130, 80, 24, '#E0B860', 10, 5); }
  ret(-190, -455, 380, 40, '#8A5A40', 14, 8);
  if (luz) { ret(-148, -292, 296, 9, '#FFE9A8', 4, 0); brilho(0, -288, 190, '255,214,120', luz); }
  g.restore();
}
function escola(T) {
  parede('#F0DDBD', '#EAD3AE');
  ret(110, 330, 860, 520, '#8A5A40', 14, 9); ret(140, 360, 800, 460, '#3F6A58', 8, 6);
  g.font = '700 74px Pop'; g.fillStyle = '#E9F1E4'; g.textAlign = 'left'; g.fillText('2 + 2 = 4', 220, 500); g.fillText('A B C D', 520, 700);
  chao(1480, '#A9805C');
}
function carteira(x, y, w = 380) { for (const l of [-1, 1]) ret(x + l * (w / 2 - 34) - 14, y + 30, 28, 230, '#6A6E8E', 8, 6); ret(x - w / 2, y, w, 46, '#C99A6E', 16, 8); }
function bota(x, y, s, laco) {
  g.save(); g.translate(x, y); g.scale(s, s);
  g.beginPath(); g.moveTo(-210, -420); g.lineTo(40, -420); g.lineTo(60, -190); g.quadraticCurveTo(300, -160, 310, -20); g.lineTo(-220, -20); g.closePath(); g.fillStyle = '#9A6B4E'; g.fill(); g.strokeStyle = OL; g.lineWidth = 12; g.stroke();
  ret(-235, -40, 570, 70, '#4A332A', 30, 10); ret(-225, -450, 280, 60, '#7A4E36', 24, 9);
  g.strokeStyle = '#F4E0B8'; g.lineWidth = 22; g.lineCap = 'round';
  for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(-90, -360 + i * 62); g.lineTo(34 + i * 6, -330 + i * 62); g.moveTo(34 + i * 6, -360 + i * 62); g.lineTo(-90, -330 + i * 62); g.stroke(); }
  const l = eo(laco);
  if (l > 0) for (const d of [-1, 1]) { g.beginPath(); g.moveTo(-26, -372); g.bezierCurveTo(-26 + d * 200 * l, -520 * l - 372 * (1 - l), -26 + d * 260 * l, -300, -26, -372); g.stroke(); g.beginPath(); g.moveTo(-26, -372); g.quadraticCurveTo(-26 + d * 90, -330, -26 + d * 130 * l, -372 + 160 * l); g.stroke(); }
  else for (const d of [-1, 1]) { g.beginPath(); g.moveTo(-26, -360); g.quadraticCurveTo(d * 240, -420, d * 300, -200); g.stroke(); }
  g.restore();
}
function bolsa(x, y, s) { g.save(); g.translate(x, y); g.scale(s, s); g.strokeStyle = OL; g.lineWidth = 34; g.beginPath(); g.arc(0, -120, 90, Math.PI, 0); g.stroke(); g.strokeStyle = '#6A4A3C'; g.lineWidth = 18; g.stroke(); ret(-170, -130, 340, 190, '#8E5A3B', 60, 9); ret(-170, -60, 340, 24, '#6A4A3C', 6, 5); ret(-30, -76, 60, 56, '#E0B860', 12, 6); g.restore(); }
function calendario(x, y, w, dia, num, o = {}) {
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  ret(-w / 2, -w * .6, w, w * 1.2, '#FFFFFF', 30, 9); ret(-w / 2, -w * .6, w, w * .32, o.cor || '#EF7D6D', 30, 9);
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${w * .17}px Pop`; g.fillStyle = '#FFFFFF'; g.fillText(dia, 0, -w * .44);
  g.font = `700 ${w * .5}px Pop`; g.fillStyle = OL; g.fillText(num, 0, w * .14);
  g.restore();
}
function circulo(x, y, rx, ry, k, cor = '#E0433A') { if (k <= 0) return; g.strokeStyle = cor; g.lineWidth = 18; g.lineCap = 'round'; g.beginPath(); g.ellipse(x, y, rx, ry, -.08, -2, -2 + 6.5 * clamp(k)); g.stroke(); }
function balao(x, y, txt, k, o = {}) {
  if (k <= 0) return;
  g.save(); g.translate(x, y); g.scale(back(k), back(k));
  g.font = `700 ${o.tam || 66}px Pop`; const w = g.measureText(txt).width + 90, h = (o.tam || 66) + 80, d = o.rabo ?? -1;
  ret(-w / 2, -h / 2, w, h, '#FFFFFF', h / 2, 9); forma('#FFFFFF', [[d * w * .18, h / 2 - 5], [d * w * .34, h / 2 + 70], [d * w * .02, h / 2 - 5]], true, 9); ret(Math.min(d * w * .18, d * w * .02), h / 2 - 16, w * .16, 14, '#FFFFFF', 2, 0);
  g.fillStyle = OL; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 4); g.restore();
}
function icone(nome, x, y, s) {
  g.save(); g.translate(x, y); g.scale(s, s);
  bola(0, 0, 100, 100, '#FFF6E2'); g.strokeStyle = OL; g.lineWidth = 9; g.beginPath(); g.arc(0, 0, 100, 0, 7); g.stroke();
  if (nome === 'bike') { for (const d of [-40, 40]) { g.beginPath(); g.arc(d, 18, 32, 0, 7); g.stroke(); } g.strokeStyle = '#EF7D6D'; g.lineWidth = 11; g.beginPath(); g.moveTo(-40, 18); g.lineTo(-8, -26); g.lineTo(24, -26); g.lineTo(0, 18); g.lineTo(-40, 18); g.moveTo(24, -26); g.lineTo(40, 18); g.moveTo(24, -26); g.lineTo(20, -46); g.lineTo(40, -48); g.stroke(); }
  if (nome === 'urso') { for (const d of [-36, 36]) { bola(d, -36, 22, 22, '#B98058'); } bola(0, 0, 52, 50, '#B98058'); bola(0, 18, 26, 20, '#F0C7A4'); for (const d of [-18, 18]) bola(d, -10, 7, 8, OL); bola(0, 10, 9, 7, OL); }
  if (nome === 'dente') { g.beginPath(); g.moveTo(-42, -30); g.quadraticCurveTo(-30, -58, 0, -40); g.quadraticCurveTo(30, -58, 42, -30); g.quadraticCurveTo(52, 8, 28, 56); g.quadraticCurveTo(14, 66, 8, 22); g.quadraticCurveTo(0, 8, -8, 22); g.quadraticCurveTo(-14, 66, -28, 56); g.quadraticCurveTo(-52, 8, -42, -30); g.fillStyle = '#FFFFFF'; g.fill(); g.stroke(); }
  if (nome === 'bola') { bola(0, 0, 54, 54, '#5B8FD9'); g.beginPath(); g.arc(0, 0, 54, 0, 7); g.stroke(); g.beginPath(); g.moveTo(-54, 0); g.quadraticCurveTo(0, -26, 54, 0); g.moveTo(0, -54); g.quadraticCurveTo(-26, 0, 0, 54); g.stroke(); }
  if (nome === 'bota') bota(-4, 52, .22, 1);
  if (nome === 'ovo') { bola(0, 4, 66, 52, '#FFFFFF'); bola(6, 2, 26, 26, '#F7B733'); }
  if (nome === 'chave') { g.lineWidth = 16; g.beginPath(); g.arc(-28, 0, 24, 0, 7); g.moveTo(-4, 0); g.lineTo(60, 0); g.moveTo(40, 0); g.lineTo(40, 26); g.moveTo(58, 0); g.lineTo(58, 22); g.stroke(); }
  g.restore();
}
