/* EP03 — "Tudo que você não fala vira pedra". Cada plano é uma função; os tempos vêm da narração (tempos.json). */
const W = 1080, H = 1920, OL = '#2C2F45';
const cv = document.getElementById('tela'), g = cv.getContext('2d');
const IMG = {};
const P = (n) => 'personagens/' + n + '.svg';
const LU = (n) => P('lucas/lucas-' + n);
const ZE = (e) => P('figurantes/figurante-05' + (e ? '-' + e : ''));
const CI = (e) => P('dona-cida/dona-cida-' + e);
const MAE = (e) => P('mae/mae-' + e);
const FIG = (n, e) => P('figurantes/figurante-0' + n + (e ? '-' + e : ''));

// ---------------------------------------------------------------- utilidades
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const eio = (k) => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
const back = (k) => { k = clamp(k); const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const seg = (k, a, b) => clamp((k - a) / (b - a));
const rnd = (i) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };

function camera(z, fx = 540, fy = 960, tremor = 0, T = 0) {
  g.translate(W / 2 + Math.sin(T * 83) * tremor, H / 2 + Math.cos(T * 97) * tremor);
  const q = Math.max(z, 1);   // nunca mostra além da borda do quadro
  g.scale(z, z); g.translate(-clamp(fx, W / 2 / q, W - W / 2 / q), -clamp(fy, H / 2 / q, H - H / 2 / q));
}
function cena(fn) { g.save(); fn(); g.restore(); }

const FUNDOS = {};
function fundo(nome, { blur = 5, z = 1.06, dx = 0, dy = 0, filtro = '' } = {}) {
  const chave = nome + blur + filtro;
  if (!FUNDOS[chave]) {
    const c = document.createElement('canvas'); c.width = 1300; c.height = 2300;
    const x = c.getContext('2d'); x.filter = `blur(${blur}px) ${filtro}`.trim();
    x.drawImage(IMG['cenarios/' + nome + '.svg'], -10, -10, 1320, 2340);
    FUNDOS[chave] = c;
  }
  const w = W * z * 1.04, h = H * z * 1.04;
  g.drawImage(FUNDOS[chave], (W - w) / 2 + dx, (H - h) / 2 + dy, w, h);
}

/* personagem: x = centro, y = pés, h = altura do sprite (600×1100, pés em 1050) */
function pers(src, x, y, h, o = {}) {
  const T = o.T || 0, fase = o.fase ?? x * .013;
  const resp = 1 + Math.sin(T * 3.1 + fase) * .008;
  let sx = resp > 1 ? 2 - resp : 1, sy = resp, ang = (o.rot || 0) * Math.PI / 180, px = x, py = y;
  if (o.anda) { py -= Math.abs(Math.sin(T * 9 + fase)) * 18; ang += Math.sin(T * 9 + fase) * .035; }
  if (o.pulo) py -= Math.sin(clamp(o.pulo) * Math.PI) * 60;
  if (o.pisca && ((T + fase) % 2.9) < .12) src = o.pisca;
  const k = h / 1100;
  g.save();
  g.translate(px, py); g.rotate(ang); g.scale((o.flip ? -1 : 1) * sx, sy * (o.achata || 1));
  if (o.blur) g.filter = `blur(${o.blur}px)`;
  if (o.alfa !== undefined) g.globalAlpha = o.alfa;
  g.drawImage(IMG[src], -300 * k, -1050 * k, 600 * k, 1100 * k);
  g.restore();
}

function pedra(x, y, r, palavra = '', o = {}) {
  const s = o.seed ?? Math.round(r);
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  if (o.brilho) { g.shadowColor = '#FFE08A'; g.shadowBlur = o.brilho; }
  const pts = [];
  for (let i = 0; i < 9; i++) { const a = i / 9 * Math.PI * 2, q = .86 + rnd(s + i) * .24; pts.push([Math.cos(a) * r * 1.18 * q, Math.sin(a) * r * .84 * q]); }
  g.beginPath();
  for (let i = 0; i < 9; i++) {
    const a = pts[i], b = pts[(i + 1) % 9], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    if (!i) g.moveTo((pts[8][0] + a[0]) / 2, (pts[8][1] + a[1]) / 2);
    g.quadraticCurveTo(a[0], a[1], m[0], m[1]);
  }
  g.closePath();
  g.fillStyle = ['#A5A1B4', '#928EA3', '#B4AFBF', '#9C98AE'][s % 4]; g.fill();
  g.shadowBlur = 0; g.lineWidth = Math.max(4, r * .055); g.strokeStyle = OL; g.stroke();
  g.beginPath(); g.ellipse(-r * .38, -r * .42, r * .38, r * .13, -.35, 0, 7); g.fillStyle = 'rgba(255,255,255,.38)'; g.fill();
  if (palavra) {
    let f = r * .52; g.font = `800 ${f}px Baloo`;
    const larg = g.measureText(palavra).width; if (larg > r * 1.85) { f *= r * 1.85 / larg; g.font = `800 ${f}px Baloo`; }
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = 'rgba(255,255,255,.55)'; g.fillText(palavra, 0, f * .07 + 3);
    g.fillStyle = OL; g.fillText(palavra, 0, f * .07);
  }
  g.restore();
}

/* montanha de pedras com base em (x, y) */
function monte(x, y, larg, alt, n, r, palavra = '', o = {}) {
  for (let i = 0; i < n; i++) {
    const k = i / n, linha = Math.pow(k, 1.25), meia = larg / 2 * (1 - linha * .86);
    const px = x + (rnd(i + (o.seed || 0)) * 2 - 1) * meia, py = y - linha * alt - rnd(i * 3 + 1) * r * .4;
    const q = r * (.75 + rnd(i * 7) * .55);
    pedra(px, py, q, (o.todas || i % 4 === 0) ? palavra : '', { seed: i + 3, rot: (rnd(i * 5) - .5) * .5 });
  }
}

function saco(x, y, s, o = {}) {   // x = centro da base, y = chão
  g.save(); g.translate(x, y); g.scale(s, s); g.rotate(o.rot || 0);
  g.lineWidth = 9; g.strokeStyle = OL; g.lineJoin = 'round';
  g.fillStyle = 'rgba(44,47,69,.18)'; g.beginPath(); g.ellipse(0, 4, 300, 34, 0, 0, 7); g.fill();
  [[-90, -430, 82, 'DESCULPA'], [60, -455, 96, ''], [10, -520, 70, 'SAUDADE'], [135, -400, 66, '']].forEach(([a, b, r, p], i) => pedra(a, b, r, p, { seed: i + 11, rot: (i - 1.5) * .15 }));
  g.beginPath(); g.moveTo(-170, -400);
  g.bezierCurveTo(-330, -300, -360, -40, -230, 0); g.lineTo(230, 0);
  g.bezierCurveTo(360, -40, 330, -300, 170, -400);
  g.quadraticCurveTo(0, -355, -170, -400); g.closePath(); g.fillStyle = '#B98A5E'; g.fill(); g.stroke();
  g.strokeStyle = '#9A6E47'; g.lineWidth = 12; g.beginPath(); g.moveTo(-190, -330); g.quadraticCurveTo(0, -280, 190, -330); g.stroke();
  g.lineWidth = 5; g.strokeStyle = 'rgba(122,82,52,.5)';
  for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 70, -260); g.quadraticCurveTo(i * 85, -150, i * 75, -30); g.stroke(); }
  g.strokeStyle = OL; g.lineWidth = 6; g.fillStyle = '#D7AD80';
  g.fillRect(60, -170, 110, 100); g.strokeRect(60, -170, 110, 100);
  if (o.rasgo) {
    const a = o.rasgo; g.beginPath(); g.moveTo(-40, -280);
    const pts = [[10, -230], [-45, -175], [20, -120], [-30, -60], [5, -5]];
    pts.forEach(([px, py]) => g.lineTo(px - 45 * a, py));
    pts.slice().reverse().forEach(([px, py]) => g.lineTo(px + 55 * a, py));
    g.closePath(); g.fillStyle = '#4A3326'; g.fill(); g.lineWidth = 8; g.stroke();
  }
  g.restore();
}

function corda(x1, y1, x2, y2) {
  g.save(); g.lineCap = 'round';
  for (const [c, w] of [[OL, 20], ['#D9B98C', 11]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(x1, y1); g.quadraticCurveTo((x1 + x2) / 2, Math.max(y1, y2) + 40, x2, y2); g.stroke(); }
  g.restore();
}
function mochila(x, y, s) {
  monte(x, y - 40 * s, 190 * s, 150 * s, 9, 48 * s, '', { seed: x });
  g.save(); g.translate(x, y); g.scale(s, s); g.fillStyle = '#8A5E9E'; g.strokeStyle = OL; g.lineWidth = 8;
  g.beginPath(); g.roundRect(-105, -70, 210, 220, 60); g.fill(); g.stroke();
  g.fillStyle = '#A97BBC'; g.beginPath(); g.roundRect(-70, 30, 140, 85, 30); g.fill(); g.stroke(); g.restore();
}

function balaoFala(x, y, txt, k, o = {}) {
  if (k <= 0) return;
  g.save(); g.translate(x, y); g.scale(k, k);
  g.font = '800 70px Baloo'; const w = g.measureText(txt).width + 90;
  g.fillStyle = '#fff'; g.strokeStyle = OL; g.lineWidth = 8; g.lineJoin = 'round';
  g.beginPath(); g.roundRect(-w / 2, -70, w, 140, 66); g.fill(); g.stroke();
  const lado = o.lado || 0;
  g.beginPath(); g.moveTo(lado * 60 - 26, 66); g.lineTo(lado * 100, 122); g.lineTo(lado * 60 + 30, 66); g.fill(); g.stroke();
  g.fillRect(lado * 60 - 22, 56, 48, 12);
  g.fillStyle = OL; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, 0, 8); g.restore();
}

function texto(txt, x, y, tam, cor = '#fff', k = 1) {
  if (k <= 0) return;
  g.save(); g.translate(x, y); g.scale(k, k); g.font = `800 ${tam}px Baloo`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = tam * .16; g.strokeStyle = OL; g.strokeText(txt, 0, 0); g.fillStyle = cor; g.fillText(txt, 0, 0); g.restore();
}
const mais = (x, y, k, txt = '+1 pedra') => { if (k > 0 && k < 1) { g.save(); g.globalAlpha = 1 - seg(k, .7, 1); texto(txt, x, y - eo(k) * 130, 88, '#F7C948', back(k * 3)); g.restore(); } };

function vagalumes(n, T, k, x0 = 540, y0 = 1400, esp = 500) {
  g.save(); g.globalCompositeOperation = 'lighter';
  for (let i = 0; i < n; i++) {
    const a = clamp(k * 1.6 - rnd(i) * .6); if (a <= 0) continue;
    const x = x0 + (rnd(i * 2 + 1) - .5) * esp * 2 * (.4 + a) + Math.sin(T * 1.7 + i) * 30;
    const y = y0 + (rnd(i * 3 + 2) - .5) * 300 - eo(a) * (300 + rnd(i * 5) * 800) - T % 100 * 4 * rnd(i);
    const r = 7 + rnd(i * 11) * 9, pul = .7 + .3 * Math.sin(T * 6 + i * 2);
    const gr = g.createRadialGradient(x, y, 0, x, y, r * 6);
    gr.addColorStop(0, `rgba(255,245,180,${pul})`); gr.addColorStop(.18, `rgba(255,214,90,${.55 * pul})`); gr.addColorStop(1, 'rgba(255,200,60,0)');
    g.fillStyle = gr; g.fillRect(x - r * 6, y - r * 6, r * 12, r * 12);
  }
  g.restore();
}
function tinta(cor, a, modo = 'source-over') { g.save(); g.globalCompositeOperation = modo; g.globalAlpha = a; g.fillStyle = cor; g.fillRect(-300, -300, W + 600, H + 600); g.restore(); }
function vinheta(a) {
  const gr = g.createRadialGradient(540, 960, 380, 540, 960, 1150); gr.addColorStop(0, 'rgba(20,18,45,0)'); gr.addColorStop(1, `rgba(20,18,45,${a})`);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
}
function raios(T, c1 = '#3B2F6B', c2 = '#4C3D82') {
  g.fillStyle = c1; g.fillRect(0, 0, W, H); g.fillStyle = c2;
  for (let i = 0; i < 12; i++) { const a = i / 12 * 7 + T * .15; g.beginPath(); g.moveTo(540, 900); g.arc(540, 900, 1500, a, a + .25); g.fill(); }
}

function ret(x, y, w, h, cor, r = 12) { g.fillStyle = cor; g.strokeStyle = OL; g.lineWidth = 7; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); g.stroke(); }

/* casa lilás da Dona Cida com a porta; aberta 0..1; dentro() desenha o que está no vão */
function casa(aberta, dentro) {
  const ceu = g.createLinearGradient(0, 0, 0, 900); ceu.addColorStop(0, '#9CCBE3'); ceu.addColorStop(1, '#E3F0F4');
  g.fillStyle = ceu; g.fillRect(-200, -200, 1480, 2320);
  ret(40, 330, 1000, 1260, '#D4C3F0', 6);
  g.fillStyle = '#D9583B'; g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.moveTo(-30, 350); g.lineTo(540, 60); g.lineTo(1110, 350); g.closePath(); g.fill(); g.stroke();
  for (const x of [90, 830]) { ret(x, 620, 160, 260, '#5C6E94'); ret(x - 20, 880, 200, 34, '#F7F4EE', 8); }
  ret(-100, 1580, 1280, 110, '#DAD4C9', 4); ret(-100, 1690, 1280, 330, '#999FB2', 4);
  const X = 285, Y = 600, L = 510, A = 980;
  ret(X - 30, Y - 30, L + 60, A + 30, '#F7F4EE');
  g.save(); g.beginPath(); g.rect(X, Y, L, A); g.clip();
  g.fillStyle = '#F2D6A8'; g.fillRect(X, Y, L, A); g.fillStyle = '#C9A57A'; g.fillRect(X, Y + A - 110, L, 110);
  if (dentro) dentro();
  g.restore();
  const w = L * (1 - aberta * .93);
  ret(X, Y, w, A, '#A0694A', 4);
  if (w > 120) { ret(X + w * .14, Y + 80, w * .72, 330, '#8C5A3E'); ret(X + w * .14, Y + 500, w * .72, 380, '#8C5A3E'); g.fillStyle = '#F2C45A'; g.beginPath(); g.arc(X + w - 55, Y + 500, 22, 0, 7); g.fill(); g.stroke(); }
}

function cozinha() {
  g.fillStyle = '#F6DDBA'; g.fillRect(-200, -200, 1480, 2320);
  g.fillStyle = '#F1D0A5'; for (let x = 20; x < 1080; x += 160) g.fillRect(x, 0, 70, 1180);
  ret(110, 380, 400, 430, '#27306B'); g.fillStyle = '#FCEFC0'; g.beginPath(); g.arc(380, 510, 56, 0, 7); g.fill(); g.fillStyle = '#27306B'; g.beginPath(); g.arc(405, 492, 50, 0, 7); g.fill();
  g.fillStyle = '#F7F4EE'; g.fillRect(300, 380, 18, 430); g.fillRect(110, 585, 400, 18); ret(90, 805, 440, 36, '#F7F4EE', 8);
  ret(760, 520, 300, 1100, '#E8EEF2', 30); g.beginPath(); g.moveTo(760, 860); g.lineTo(1060, 860); g.stroke(); ret(795, 920, 24, 190, '#9AA7B5');
  g.strokeStyle = OL; g.beginPath(); g.moveTo(640, -20); g.lineTo(640, 250); g.stroke(); g.fillStyle = '#F2907E'; g.beginPath(); g.moveTo(560, 340); g.quadraticCurveTo(640, 200, 720, 340); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = '#C69A72'; g.fillRect(-200, 1620, 1480, 500);
  g.strokeStyle = '#AD815B'; g.lineWidth = 5; for (let y = 1700; y < 1920; y += 90) { g.beginPath(); g.moveTo(-200, y); g.lineTo(1280, y); g.stroke(); }
}

function parede(T) {   // telão "vinte anos"
  g.fillStyle = '#23274A'; g.fillRect(0, 0, W, H);
}

// ---------------------------------------------------------------- planos
/* [fala, fração dentro da fala, transição, desenho(k, t, T)]  k = 0..1 no plano, t = segundos no plano */
const PLANOS = [
  // 0 — gancho
  [0, 0, '', (k, t, T) => { cena(() => {
      const cai = seg(k, .7, .88), vira = k > .45;
      camera(lerp(1.35, 1.08, eo(k * 1.6)), 540, 1050, cai >= 1 && k < .97 ? 14 : 0, T);
      fundo('rua');
      pers(FIG(8, k < .5 ? '' : 'fechado'), 540, 1840, 1250, { T, pulo: seg(k, .88, 1) });
      if (!vira) balaoFala(690, 560, 'desculpa…', back(seg(k, .05, .22)), { lado: -1 });
      else pedra(690, lerp(560, 1740, cai * cai), 175 * back(seg(k, .45, .6)), 'DESCULPA', { seed: 2, rot: cai * .5 });
    }); if (k > .45 && k < .52) tinta('#fff', .75); }],
  // 1 — engoliu
  [1, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1 + k * .1, 540, 960, k > .72 && k < .85 ? 12 : 0, T); fundo('praca');
      pers(FIG(2, k < .42 ? '' : 'fechado'), 520, 2050, 1600, { T });
      const e = seg(k, .3, .48);
      balaoFala(lerp(780, 540, e), lerp(440, 800, e), 'desculpa', (1 - e) * back(seg(k, 0, .2)), { lado: -1 });
      const c = seg(k, .55, .78); if (k > .55) pedra(lerp(540, 700, c), lerp(900, 1420, c * c), 105, 'DESCULPA', { seed: 5, rot: c });
      mais(700, 1250, seg(k, .76, 1.15));
    }); }],
  // 2 — saudade
  [2, 0, 'corte', (k, t, T) => { cena(() => {
      camera(1.05 + k * .08, 540, 1100, k > .6 && k < .75 ? 14 : 0, T); fundo('esquina');
      pers(FIG(3, 'fechado'), 480, 1790, 1150, { T });
      monte(790, 1760, 330, 180, 9, 70);
      const c = seg(k, .15, .6); pedra(790, lerp(300, 1500, c * c), 150, 'SAUDADE', { seed: 7, rot: (1 - c) * 2 });
      mais(790, 1250, seg(k, .6, 1.1));
    }); }],
  // 3 — mochilas
  [3, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.04, 540, 960); fundo('rua', { dx: lerp(40, -40, k), z: 1.1 });
      [[1, 80, 1250, 0], [2, 450, 1220, 1], [8, 830, 1270, 2]].forEach(([n, x, h, i]) => {
        const px = x + k * 190; mochila(px - 130, 1790 - h * .43, 1.05);
        pers(FIG(n), px, 1790 + i % 2 * 40, h, { T, anda: true, rot: 8, fase: i * 2 });
      });
    }); }],
  // 4 — Seu Zé
  [4, 0, 'escuro', (k, t, T) => { cena(() => {
      camera(1 + k * .07, 540, 1150); fundo('esquina', { filtro: 'grayscale(.85) brightness(.9)' });
      const x = lerp(1020, 640, k);
      saco(x - 390, 1780, .95); corda(x - 300, 1370, x - 40, 1430);
      pers(ZE(''), x, 1800, 1200, { T, anda: true, rot: 13, achata: .95 });
    }); vinheta(.65); texto('SEU ZÉ', 540, 330, 130, '#F7C948', back(seg(k, .6, .85))); }],
  // 5 — curvado
  [5, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.05, 1.28, eio(k)), 560, 1000); fundo('esquina', { blur: 9, filtro: 'grayscale(.7)' });
      pers(ZE(''), 400, 2480, 2400, { T, rot: 17 });
      pedra(190, 520, 190, 'SAUDADE', { seed: 4, rot: -.25 });
    }); vinheta(.6); }],
  // 6 — saco maior
  [6, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.9, 1, eo(k * 1.2)), lerp(780, 540, eo(k * 1.2)), lerp(1550, 960, eo(k * 1.2))); fundo('rua', { filtro: 'saturate(.6)' });
      saco(420, 1800, 1.75); corda(640, 1300, 840, 1540);
      pers(ZE('preocupado'), 870, 1800, 880, { T, rot: 14 });
    }); }],
  // 7a — desviavam
  [7, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.05, 540, 960); fundo('rua', { filtro: 'saturate(.6)' });
      saco(180, 1760, .8); pers(ZE(''), 520, 1770, 1050, { T, rot: 13 });
      pers(FIG(4), lerp(760, 1180, eo(k * 2)), 1830, 1200, { T, anda: true, flip: true });
      pers(FIG(1), lerp(1250, -250, k), 1890, 1280, { T, anda: true, blur: 3 });
    }); vinheta(.4); }],
  // 7b — ninguém perguntava
  [7, .5, 'corte', (k, t, T) => { cena(() => {
      camera(1 + k * .12, 540, 1200); fundo('rua', { blur: 8, filtro: 'grayscale(.8)' });
      pers(FIG(8, 'fechado'), 110, 1900, 1250, { T, rot: -4 }); pers(FIG(2, 'fechado'), 960, 1900, 1200, { T, rot: 4 });
      pers(ZE('emocionado'), 540, 1830, 1000, { T, rot: 8 });
    }); vinheta(.7); }],
  // 8a — rasgo
  [8, 0, 'corte', (k, t, T) => { cena(() => {
      const r = seg(k, .45, .66);
      camera(lerp(1.1, 1.45, eo(k)), 540, 1400, r > 0 ? 9 : 0, T); fundo('rua');
      saco(540, 1790, 1.5, { rasgo: r, rot: r ? Math.sin(T * 40) * .012 : 0 });
    }); }],
  // 8b — pedras voando
  [8, .66, 'flash', (k, t, T) => { cena(() => {
      camera(1.08, 540, 1100, 22 * (1 - k), T); fundo('rua');
      pers(ZE('surpreso'), 800, 1700, 1050, { T, pulo: k * 1.6 });
      saco(220, 1730, .75, { rasgo: 1, rot: -.2 });
      const pal = ['DESCULPA', 'DESCULPA', '', 'SAUDADE', 'DESCULPA', '', 'TE AMO'];
      for (let i = 0; i < 24; i++) {
        const v = clamp(k * 1.5 - rnd(i) * .25), x = lerp(240, rnd(i * 9) * 1180 - 50, eo(v));
        const chao = 1600 + rnd(i * 4) * 300, y = lerp(1400, chao, v * v) - Math.sin(v * Math.PI) * (300 + rnd(i * 6) * 600);
        pedra(x, y, 55 + rnd(i * 2) * 55, pal[i % 7], { seed: i, rot: v * (rnd(i) - .5) * 9 * (1 - v) });
      }
    }); }],
  // 9 — Lucas ajuda
  [9, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.05 + k * .08, 540, 1200); fundo('rua');
      monte(780, 1800, 560, 240, 22, 72, 'DESCULPA');
      const x = lerp(-150, 390, eo(k * 1.5));
      pers(LU('parado-preocupado'), x, 1850, 1250, { T, anda: k < .65, rot: k > .65 ? Math.sin(seg(k, .65, 1) * Math.PI) * 20 : 0 });
    }); }],
  // 10 — lupa na pedra
  [10, 0, 'corte', (k, t, T) => { cena(() => {
      camera(1, 540, 960); fundo('rua', { blur: 14, filtro: 'brightness(.7)' });
      pedra(540, 900, 330 + k * 50, k > .55 ? 'DESCULPA' : '', { seed: 6, rot: -.08, brilho: k > .55 ? 60 : 0 });
      const e = eo(seg(k, .1, .6)), x = lerp(1200, 540, e), y = lerp(1700, 900, e);
      g.strokeStyle = OL; g.lineWidth = 80; g.lineCap = 'round'; g.beginPath(); g.moveTo(x + 280, y + 280); g.lineTo(x + 500, y + 520); g.stroke();
      g.strokeStyle = '#A0694A'; g.lineWidth = 60; g.stroke();
      g.strokeStyle = OL; g.lineWidth = 62; g.beginPath(); g.arc(x, y, 390, 0, 7); g.stroke(); g.strokeStyle = '#F2C45A'; g.lineWidth = 44; g.stroke();
      g.strokeStyle = 'rgba(255,255,255,.6)'; g.lineWidth = 26; g.beginPath(); g.arc(x, y, 330, 3.5, 4.4); g.stroke();
    }); vinheta(.5); }],
  // 11a-c — desculpa x3
  [11, 0, 'corte', (k, t, T) => { raios(T); cena(() => { camera(1, 540, 960, k < .3 ? 16 : 0, T); pedra(540, 900, 380 * back(k * 2.5), 'DESCULPA', { seed: 8, rot: -.14 }); }); }],
  [11, .18, 'corte', (k, t, T) => { raios(T, '#5A2F55', '#6E3C66'); cena(() => { camera(1, 540, 960, k < .3 ? 16 : 0, T); pedra(540, 900, 400 * back(k * 2.5), 'DESCULPA', { seed: 9, rot: .16 }); }); }],
  [11, .38, 'corte', (k, t, T) => { raios(T, '#2F4A6B', '#3C5C82'); cena(() => { camera(1, 540, 960, k < .3 ? 16 : 0, T); pedra(540, 900, 430 * back(k * 2.5), 'DESCULPA', { seed: 10, rot: -.05 }); }); }],
  [11, .6, 'flash', (k, t, T) => { cena(() => {
      camera(lerp(1.5, 1, eo(k)), 540, 1000); fundo('rua', { blur: 10 });
      for (let i = 0; i < 40; i++) pedra(90 + (i % 5) * 225 + rnd(i) * 40, 150 + Math.floor(i / 5) * 240 + rnd(i * 3) * 50, 112, 'DESCULPA', { seed: i, rot: (rnd(i * 7) - .5) * .6 });
    }); }],
  // 12 — pra quem?
  [12, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.02 + k * .1, 540, 1150); fundo('rua');
      pers(ZE('preocupado'), 760, 1860, 1350, { T, rot: 6, pisca: ZE('fechado') });
      pers(LU('parado-preocupado'), 280, 1870, 1230, { T, rot: 5 });
      pedra(450, 1370, 95, 'DESCULPA', { seed: 3 }); texto('?', 330, 700, 220, '#F7C948', back(seg(k, .2, .5)));
    }); }],
  // 13a — não respondeu
  [13, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.1, 1.25, k), 540, 900); fundo('rua', { blur: 9 });
      pers(ZE(k < .5 ? 'fechado' : 'preocupado'), 540, 2350, 2250, { T, flip: k > .75 });
    }); vinheta(.45); }],
  // 13b — casa da frente
  [13, .52, 'whip', (k, t, T) => { cena(() => { camera(lerp(1, 1.18, eio(k)), 540, 1000); casa(0); }); }],
  // 14 — Dona Cida na janela
  [14, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.05, 1.15, k), 540, 960);
      g.fillStyle = '#D4C3F0'; g.fillRect(-100, -100, 1280, 2120);
      ret(150, 420, 780, 1000, '#F7F4EE', 24);
      g.save(); g.beginPath(); g.rect(190, 460, 700, 920); g.clip(); g.fillStyle = '#4C5A80'; g.fillRect(190, 460, 700, 920);
      pers(CI('triste-triste'), 540, 2230, 1900, { T }); g.restore();
      for (const [x, d] of [[190, 1], [890, -1]]) { g.fillStyle = '#F29BB8'; g.strokeStyle = OL; g.lineWidth = 7; g.beginPath(); g.moveTo(x, 460); g.lineTo(x + d * 210, 460); g.quadraticCurveTo(x + d * 40, 800, x + d * 90, 1380); g.lineTo(x, 1380); g.closePath(); g.fill(); g.stroke(); }
      ret(110, 1400, 860, 70, '#F7F4EE', 18);
    }); texto('DONA CIDA', 540, 260, 110, '#F7C948', back(seg(k, .1, .35))); }],
  // 15 — vinte anos
  [15, 0, 'escuro', (k, t, T) => {
      for (const [lado, src, x] of [[0, ZE('preocupado'), 270], [1, CI('parado-preocupado'), 810]]) {
        g.save(); g.beginPath(); g.rect(lado * 540, 0, 540, H); g.clip();
        fundo(lado ? 'cozinha-dona-cida' : 'quarto-noite', { blur: 6, dx: lado ? 270 : -270, filtro: 'saturate(.5) brightness(.75)' });
        pers(src, x + (lado ? 1 : -1) * k * 30, 2020, 1450, { T, flip: !lado }); g.restore();
      }
      g.fillStyle = OL; g.fillRect(540 - 12 - k * 12, 0, 24 + k * 24, H);
      texto(String(Math.max(1, Math.round(20 * eo(k * 1.4)))), 540, 380, 280, '#F7C948'); texto('anos', 540, 560, 100);
    }],
  // 16 — e se ela não quiser ouvir?
  [16, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.05, 1.2, k), 540, 900); fundo('rua', { blur: 9, filtro: 'saturate(.7)' });
      pers(ZE('emocionado'), 540, 2380, 2300, { T });
    }); vinheta(.4); }],
  // 17 — Lucas responde
  [17, 0, 'corte', (k, t, T) => { cena(() => {
      camera(1.06 + k * .1, 540, 1050); fundo('rua', { blur: 8 });
      pers(LU(k < .45 ? 'parado-neutro' : 'parado-feliz'), 540, 2300, 2150, { T, pulo: seg(k, .45, .65) * .6 });
    }); vagalumes(10, T, seg(k, .45, 1), 540, 1100, 450); }],
  // 18 — puxando o saco
  [18, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.04, 540, 960); fundo('rua', { dx: lerp(50, -50, k), z: 1.12 });
      const x = lerp(-60, 230, k);
      saco(x + 140, 1800, .9); corda(x + 20, 1480, x + 70, 1450); corda(x + 300, 1450, x + 560, 1430);
      pers(ZE('preocupado'), x + 620, 1820, 1160, { T, anda: true, rot: 11 });
      pers(LU('parado-feliz'), x + 400, 1850, 1100, { T, anda: true, rot: 12, fase: 2 });
    }); }],
  // 19 — a porta abre
  [19, 0, 'escuro', (k, t, T) => { cena(() => {
      const a = eio(seg(k, .7, 1)) * .55;
      camera(lerp(1.05, 1.3, k), 540, 1080); casa(a, () => { pers(CI('parado-surpreso'), 660, 1600, 1000, { T }); });
      pers(ZE('preocupado'), 170, 1830, 1000, { T, rot: 7 }); pers(LU('parado-neutro'), 930, 1850, 950, { T });
    }); vinheta(.55); }],
  // 20 — montanha
  [20, 0, 'corte', (k, t, T) => { cena(() => {
      const e = eio(seg(k, .3, .8));
      camera(lerp(2.0, 1.05, e), 540, lerp(930, 1000, e), k > .65 && k < .78 ? 16 : 0, T);
      casa(1, () => { monte(640, 1560, 700, 900, 80, 78, 'DESCULPA'); pers(CI('parado-emocionado'), 520, 1610, 1050, { T }); monte(430, 1580, 300, 90, 9, 60, 'DESCULPA', { seed: 40 }); });
      monte(540, 1760, 800, 200, 24, 76, 'DESCULPA', { seed: 90 });
    }); }],
  // 21 — mesma palavra
  [21, 0, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.35, 1, eo(k)), 540, 900); g.fillStyle = '#6F6A82'; g.fillRect(-200, -200, 1480, 2320);
      monte(540, 1850, 1500, 1750, 150, 118, 'DESCULPA', { todas: true, seed: 5 });
    }); vinheta(.65); }],
  // 22a — os dois
  [22, 0, 'corte', (k, t, T) => {
      for (const [lado, src] of [[0, ZE('emocionado')], [1, CI('parado-emocionado')]]) {
        g.save(); g.beginPath(); g.rect(0, lado * 960, W, 960); g.clip(); fundo(lado ? 'praca' : 'rua', { blur: 9 });
        pers(src, 540, lado ? 2860 : 1850, lado ? 2050 : 2000, { T }); g.restore();
      }
      g.fillStyle = '#fff'; g.fillRect(0, 950, W, 20);
    }],
  // 22b — me desculpa
  [22, .55, 'flash', (k, t, T) => { cena(() => {
      camera(1.05 + k * .1, 540, 1100); fundo('praca');
      pers(ZE('emocionado'), 320, 1840, 1200, { T, rot: lerp(0, 6, eo(k * 2)) }); pers(CI('parado-emocionado'), 750, 1850, 1200, { T, rot: lerp(0, -6, eo(k * 2)) });
      balaoFala(350, 520, 'me desculpa', back(seg(k, 0, .25)), { lado: 1 }); balaoFala(730, 720, 'me desculpa', back(seg(k, .05, .3)), { lado: -1 });
    }); }],
  // 23a — pedras viram vaga-lumes
  [23, 0, 'flash', (k, t, T) => { cena(() => {
      camera(lerp(1.2, 1, eo(k)), 540, 1000); fundo('praca', { filtro: 'brightness(.5) saturate(.8) hue-rotate(15deg)' });
      for (let i = 0; i < 30; i++) {
        const some = seg(k, rnd(i) * .6, rnd(i) * .6 + .25); if (some >= 1) continue;
        g.save(); g.globalAlpha = 1 - some;
        pedra(rnd(i * 3) * 1080, 1560 + rnd(i * 5) * 330 - some * 150, 72, 'DESCULPA', { seed: i, brilho: some * 90 }); g.restore();
      }
      pers(ZE('feliz'), 360, 1810, 1100, { T }); pers(CI('parado-feliz'), 720, 1820, 1100, { T });
    }); vagalumes(70, T, k, 540, 1750, 600); }],
  // 23b — abraço, cidade acesa
  [23, .75, 'flash', (k, t, T) => { cena(() => {
      camera(lerp(1.25, 1, eo(k)), 540, 1100); fundo('morro-entardecer', { blur: 4 });
      pers(ZE('feliz'), 420, 1840, 1250, { T, rot: 7 }); pers(CI('parado-feliz'), 680, 1850, 1250, { T, rot: -7 });
    }); vagalumes(90, T, .5 + k * .5, 540, 1700, 650); }],
  // 24a — quarto
  [24, 0, 'escuro', (k, t, T) => { cena(() => {
      camera(lerp(1, 1.14, eio(k)), 540, 1150); fundo('quarto-noite', { blur: 3 });
      pers(LU('parado-neutro'), 540, 1840, 1250, { T, pisca: LU('parado-sonhando') });
    }); vagalumes(6, T, 1, 300, 1000, 300); }],
  // 24b — pedrinha
  [24, .55, 'flash', (k, t, T) => { cena(() => {
      camera(lerp(1, 1.1, k), 540, 960); fundo('quarto-noite', { blur: 14 });
      pedra(540, 900, 270 * back(k * 2.5), 'TE AMO', { seed: 12, rot: Math.sin(T * 2) * .06, brilho: 80 });
    }); vinheta(.5); }],
  // 25a — cozinha
  [25, 0, 'whip', (k, t, T) => { cena(() => {
      camera(1.02 + k * .08, 540, 1200); cozinha();
      pers(MAE(k < .7 ? 'preocupado' : 'surpreso'), 640, 1820, 1280, { T, pisca: MAE('fechado'), flip: k < .7, pulo: seg(k, .7, .85) * .5 });
      pers(LU('parado-neutro'), lerp(-150, 250, eo(k * 1.8)), 1860, 1100, { T, anda: k < .55 });
    }); }],
  // 25b — te amo
  [25, .62, 'corte', (k, t, T) => { cena(() => {
      camera(1.08 + k * .08, 540, 1000); cozinha();
      pers(LU('parado-feliz'), 540, 2250, 2000, { T });
      balaoFala(560, 470, 'mãe, eu te amo', back(k * 2.5));
    }); }],
  // 26 — abraço
  [26, 0, 'flash', (k, t, T) => { cena(() => {
      camera(1.04 + k * .12, 540, 1150, 0, T); cozinha();
      pers(MAE('emocionado'), 650, 1830, 1330, { T, rot: lerp(0, -9, eo(k * 3)) });
      pers(LU('parado-feliz'), lerp(300, 430, eo(k * 3)), 1850, 1150, { T, rot: 8 });
      for (let i = 0; i < 3; i++) {
        const c = seg(k, .4 + i * .13, .58 + i * .13), some = seg(k, .85, 1); if (!c || some >= 1) continue;
        g.save(); g.globalAlpha = 1 - some; pedra(760 + i * 95 - (i === 2) * 480, lerp(1350, 1790, c * c), 82, ['TE AMO', 'TO CANSADA', 'OBRIGADA'][i], { seed: i + 20, rot: c * (i - 1) * .4 }); g.restore();
      }
    }); vagalumes(30, T, seg(k, .8, 1.4), 600, 1750, 400); }],
  // 27 — lição
  [27, 0, 'escuro', (k, t, T) => { cena(() => { camera(1 + k * .1, 540, 960); fundo('noite-bokeh', { blur: 2 }); }); vagalumes(35, T, 1, 540, 1900, 600);
      ['Tem palavra', 'que só pesa', 'enquanto a gente'].forEach((l, i) => texto(l, 540, 640 + i * 150, 112, '#fff', back(seg(k, i * .17, i * .17 + .2))));
      texto('não fala.', 540, 1130, 160, '#F7C948', back(seg(k, .6, .82))); }],
  // 28 — pergunta
  [28, 0, 'flash', (k, t, T) => { cena(() => {
      camera(1.02 + k * .08, 540, 1100); fundo('rua', { blur: 8 });
      pers(LU(k < .8 ? 'parado-neutro' : 'parado-feliz'), 540, 2150, 1850, { T, pisca: LU('parado-sonhando') });
      pedra(540, 1560 - back(k * 2) * 60, 190, '?', { seed: 14, brilho: 50 });
    }); texto('Comenta aqui 👇', 540, 330, 92, '#F7C948', back(seg(k, .55, .75))); }],
];
const SEM_LEGENDA = new Set([27]);

// ---------------------------------------------------------------- tempo, transições, legenda
let FALAS = [], TOTAL = 0, INI = [], LEG = [];
function preparar() {
  INI = PLANOS.map(([f, fr]) => f === 0 && fr === 0 ? 0 : FALAS[f].ini + (FALAS[f].fim - FALAS[f].ini) * fr - (fr === 0 ? .08 : 0));
  FALAS.forEach((f, n) => {
    if (SEM_LEGENDA.has(n)) return;
    let am = false;
    const ws = f.texto.split(/\s+/).map((w) => { if (w.startsWith('*')) am = true; const o = { w: w.replace(/\*/g, ''), am }; if (/\*[.,?!:]*$/.test(w)) am = false; return o; });
    const peso = ws.map((o) => o.w.length + 1.5 + (/[.,?!:]$/.test(o.w) ? 5 : 0)), tot = peso.reduce((a, b) => a + b, 0);
    let acc = 0, bloco = [], ini = 0, letras = 0;
    ws.forEach((o, i) => {
      if (!bloco.length) ini = acc / tot;
      bloco.push(o); acc += peso[i]; letras += o.w.length;
      const prox = ws[i + 1];
      if (!prox || /[.,?!:]$/.test(o.w) || bloco.length === 3 || letras + prox.w.length > 15) {
        const d = f.fim - f.ini;
        LEG.push({ a: f.ini + d * ini, b: f.ini + d * acc / tot + .12, ws: bloco }); bloco = []; letras = 0;
      }
    });
  });
}

function legenda(T) {
  let l = null; for (const x of LEG) if (T >= x.a && T < x.b) l = x;
  if (!l) return;
  let tam = 98; g.font = `800 ${tam}px Baloo`;
  const frase = l.ws.map((o) => o.w).join(' ');
  if (g.measureText(frase).width > 980) { tam *= 980 / g.measureText(frase).width; g.font = `800 ${tam}px Baloo`; }
  const k = lerp(.8, 1, back((T - l.a) / .16));
  g.save(); g.translate(540, 1520); g.scale(k, k); g.textBaseline = 'middle'; g.textAlign = 'left'; g.lineJoin = 'round';
  let x = -g.measureText(frase).width / 2;
  for (const o of l.ws) {
    g.lineWidth = 18; g.strokeStyle = '#2E2A36'; g.strokeText(o.w, x, 0); g.fillStyle = o.am ? '#F7C948' : '#fff'; g.fillText(o.w, x, 0);
    x += g.measureText(o.w + ' ').width;
  }
  g.restore();
}

window.quadro = (T) => {
  let i = 0; while (i + 1 < PLANOS.length && T >= INI[i + 1]) i++;
  const [, , trans, fn] = PLANOS[i];
  const fim = i + 1 < PLANOS.length ? INI[i + 1] : TOTAL, t = T - INI[i], k = clamp(t / (fim - INI[i]));
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = '#151834'; g.fillRect(0, 0, W, H);
  g.save();
  if (trans === 'whip' && t < .2) g.translate(Math.pow(1 - t / .2, 2) * 700, 0);
  const saindo = i + 1 < PLANOS.length && PLANOS[i + 1][2] === 'whip' && fim - T < .14;
  if (saindo) g.translate(-Math.pow(1 - (fim - T) / .14, 2) * 700, 0);
  fn(k, t, T);
  g.restore();
  if ((trans === 'whip' && t < .14) || saindo) { g.save(); for (let n = 1; n <= 4; n++) { g.globalAlpha = .28; g.drawImage(cv, n * 45, 0); g.drawImage(cv, -n * 45, 0); } g.restore(); }
  g.save(); g.globalCompositeOperation = 'screen'; g.globalAlpha = .45; g.drawImage(IMG.fx, 0, 0, W, H); g.restore();
  vinheta(.28);
  if (trans === 'flash' && t < .22) tinta('#fff', 1 - t / .22);
  if (trans === 'escuro' && t < .35) tinta('#151834', 1 - t / .35);
  g.save(); g.globalAlpha = .55; g.font = '800 34px Baloo'; g.textAlign = 'right'; g.fillStyle = '#fff'; g.shadowColor = '#000'; g.shadowBlur = 8; g.fillText('Lições do Lucas', 1045, 70); g.restore();
  legenda(T);
};

// ---------------------------------------------------------------- carregamento
(async () => {
  const j = await (await fetch('../episodios/ep03-pedras-no-bolso/tempos.json')).json();
  FALAS = j.falas; TOTAL = j.total; window.TOTAL = TOTAL;
  const nomes = ['praca', 'rua', 'esquina', 'quarto-noite', 'noite-bokeh', 'morro-entardecer', 'cozinha-dona-cida'].map((n) => 'cenarios/' + n + '.svg');
  const lu = ['parado-neutro', 'parado-feliz', 'parado-preocupado', 'parado-sonhando'].map(LU);
  const ze = ['', 'fechado', 'feliz', 'surpreso', 'preocupado', 'emocionado'].map(ZE);
  const ci = ['parado-surpreso', 'parado-feliz', 'parado-preocupado', 'parado-emocionado', 'triste-triste'].map(CI);
  const mae = ['preocupado', 'surpreso', 'fechado', 'emocionado'].map(MAE);
  const figs = [[1], [2], [2, 'fechado'], [3, 'fechado'], [4], [7, 'fechado'], [8], [8, 'fechado']].map((a) => FIG(...a));
  const carrega = async (chave, url, w, h) => {
    const im = new Image(); im.src = url; await im.decode();
    const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(im, 0, 0, w, h); IMG[chave] = c;
  };
  await Promise.all([
    ...nomes.map((n) => carrega(n, '../assets/' + n, 1300, 2311)),
    ...[...lu, ...ze, ...ci, ...mae, ...figs].map((n) => carrega(n, '../assets/' + n, 1200, 2200)),
    carrega('fx', '../assets/efeitos/luz-grao-vinheta.svg', 1080, 1920),
    document.fonts.load('800 90px Baloo'),
  ]);
  preparar();
  window.quadro(parseFloat(new URLSearchParams(location.search).get('t') || '0'));
  window.PRONTO = true;
})();
