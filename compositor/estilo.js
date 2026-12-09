/* Teste de estilo (~18 s): planos curtos, boneco articulado, luz por cena, legenda palavra por palavra. */
const W = 1080, H = 1920;
const cv = document.getElementById('tela');
let g = cv.getContext('2d');
const IMG = {};
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, k) => a + (b - a) * k;
const eo = (k) => 1 - Math.pow(1 - clamp(k), 3);
const ei = (k) => Math.pow(clamp(k), 3);
const eio = (k) => { k = clamp(k); return k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; };
const back = (k) => { k = clamp(k); const c = 2; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const seg = (k, a, b) => clamp((k - a) / (b - a));
const rnd = (i) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };

function camera(z, fx = 540, fy = 960, tremor = 0, T = 0, gira = 0) {
  g.translate(540 + Math.sin(T * 83) * tremor, 960 + Math.cos(T * 97) * tremor);
  g.rotate(gira); g.scale(z, z); g.translate(-fx, -fy);
}
const cena = (fn) => { g.save(); fn(); g.restore(); };
function ceu(cores) { const gr = g.createLinearGradient(0, 0, 0, 1500); cores.forEach((c, i) => gr.addColorStop(i / (cores.length - 1), c)); g.fillStyle = gr; g.fillRect(-600, -600, 2300, 3100); }
function brilho(x, y, r, cor, a = 1) {
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = a;
  const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, `rgba(${cor},1)`); gr.addColorStop(.35, `rgba(${cor},.35)`); gr.addColorStop(1, `rgba(${cor},0)`);
  g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); g.restore();
}
function forma(cor, pts, borda = true, w = 7) {
  g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fillStyle = cor; g.fill();
  if (borda) { g.strokeStyle = OL; g.lineWidth = w; g.lineJoin = 'round'; g.stroke(); }
}
function ret(x, y, w, h, cor, r = 10, lw = 7) { g.beginPath(); g.roundRect(x, y, w, h, r); g.fillStyle = cor; g.fill(); if (lw) { g.strokeStyle = OL; g.lineWidth = lw; g.stroke(); } }
const bola = (x, y, rx, ry, cor) => { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fillStyle = cor; g.fill(); };

function vagalumes(n, T, x0, y0, ex, ey, a = 1) {
  for (let i = 0; i < n; i++) {
    const x = x0 + (rnd(i) - .5) * ex + Math.sin(T * 1.3 + i) * 34, y = y0 + (rnd(i + 50) - .5) * ey + Math.cos(T * 1.7 + i * 3) * 26 - (T * 18 * rnd(i + 9)) % 60;
    brilho(x, y, 20 + rnd(i + 3) * 22, '255,214,110', a * (.55 + .45 * Math.sin(T * 5 + i * 2)));
  }
}
function folhas(T, n = 5, cor = '#0B0E22') {   // primeiro plano desfocado passando
  g.save(); g.filter = 'blur(9px)';
  for (let i = 0; i < n; i++) {
    const x = ((rnd(i) * 1500 + T * (120 + rnd(i + 4) * 160)) % 1500) - 200, y = rnd(i + 8) * 1900 + Math.sin(T * 2 + i) * 60;
    g.save(); g.translate(x, y); g.rotate(T * (1 + rnd(i)) + i); bola(0, 0, 52, 22, cor); g.restore();
  }
  g.restore();
}
function poeira(x, y, k, n = 16, esp = 460, cor = '205,196,220') {
  if (k <= 0 || k >= 1) return;
  for (let i = 0; i < n; i++) {
    const a = Math.PI + rnd(i) * Math.PI, d = eo(k) * esp * (.35 + rnd(i + 7));
    bola(x + Math.cos(a) * d, y + Math.sin(a) * d * .35, 20 + rnd(i + 2) * 46 * (1 - k * .4), 16 + rnd(i + 2) * 36, `rgba(${cor},${.75 * (1 - k)})`);
  }
}

function pedra(x, y, r, palavra = '', o = {}) {
  const s = o.seed ?? 3;
  g.save(); g.translate(x, y); g.rotate(o.rot || 0);
  const pts = []; for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283, q = .86 + rnd(s + i) * .24; pts.push([Math.cos(a) * r * 1.18 * q, Math.sin(a) * r * .86 * q]); }
  const caminho = () => { g.beginPath(); g.moveTo((pts[8][0] + pts[0][0]) / 2, (pts[8][1] + pts[0][1]) / 2); for (let i = 0; i < 9; i++) { const a = pts[i], b = pts[(i + 1) % 9]; g.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); } g.closePath(); };
  caminho(); const gr = g.createLinearGradient(-r, -r, r, r); gr.addColorStop(0, o.claro || '#B9B5CC'); gr.addColorStop(1, o.escuro || '#625E7E');
  if (o.brilho) { g.shadowColor = '#FFD56A'; g.shadowBlur = o.brilho; }
  g.fillStyle = gr; g.fill(); g.shadowBlur = 0; g.lineWidth = Math.max(5, r * .055); g.strokeStyle = OL; g.stroke();
  bola(-r * .42, -r * .44, r * .34, r * .11, 'rgba(255,255,255,.4)');
  g.strokeStyle = 'rgba(35,38,64,.35)'; g.lineWidth = r * .03; g.beginPath(); g.moveTo(r * .55, -r * .5); g.lineTo(r * .72, -r * .22); g.lineTo(r * .62, 0); g.stroke();
  if (palavra) {
    let f = r * .52; g.font = `700 ${f}px Pop`; const l = g.measureText(palavra).width; if (l > r * 1.8) { f *= r * 1.8 / l; g.font = `700 ${f}px Pop`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = o.corTexto || OL; g.fillText(palavra, 0, f * .06);
  }
  g.restore();
}
function sacoPedras(x, y, s, rasgo = 0) {
  g.save(); g.translate(x, y); g.scale(s, s);
  bola(0, 6, 300, 34, 'rgba(10,10,30,.35)');
  [[-120, -430, 90], [40, -490, 110], [160, -400, 80], [-20, -420, 96], [-170, -350, 70]].forEach(([a, b, r], i) => pedra(a, b, r, '', { seed: i + 11 }));
  g.beginPath(); g.moveTo(-180, -390); g.bezierCurveTo(-340, -300, -370, -30, -230, 0); g.lineTo(230, 0); g.bezierCurveTo(370, -30, 340, -300, 180, -390); g.quadraticCurveTo(0, -330, -180, -390); g.closePath();
  const gr = g.createLinearGradient(-300, -300, 300, 0); gr.addColorStop(0, '#B98A5E'); gr.addColorStop(1, '#6E4A38'); g.fillStyle = gr; g.fill(); g.strokeStyle = OL; g.lineWidth = 9; g.stroke();
  g.strokeStyle = 'rgba(60,36,30,.5)'; g.lineWidth = 7; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * 66, -300); g.quadraticCurveTo(i * 92, -160, i * 74, -24); g.stroke(); }
  ret(70, -200, 110, 96, '#C79B72', 8, 6);
  if (rasgo) forma('#2A1B18', [[-40, -280], [10 - 60 * rasgo, -220], [-50 - 40 * rasgo, -160], [-10 - 70 * rasgo, -90], [0, -10], [30 + 60 * rasgo, -90], [-10 + 50 * rasgo, -160], [50 + 50 * rasgo, -220]]);
  g.restore();
}

const MINI = document.createElement('canvas'); MINI.width = 270; MINI.height = 480;
function desfocado(fn) {
  const principal = g, m = g.getTransform(), c = MINI.getContext('2d');
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 270, 480); g = c; g.setTransform(m.a / 4, m.b / 4, m.c / 4, m.d / 4, m.e / 4, m.f / 4); fn(); g = principal;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(MINI, 0, 0, W, H); g.restore();
}
function arvore(x, y, s) { ret(x - 18 * s, y - 190 * s, 36 * s, 200 * s, '#8A6248', 8, 6); for (const [a, b, r] of [[-70, -240, 90], [70, -250, 90], [0, -320, 110]]) { bola(x + a * s, y + b * s, r * s, r * s, '#7FBE8A'); g.strokeStyle = OL; g.lineWidth = 6; g.beginPath(); g.arc(x + a * s, y + b * s, r * s, 0, 7); g.stroke(); } }
function ruaDia(T, pan = 0) {
  ceu(['#9FD3EC', '#CBE8F2', '#F2EEDD']);
  bola(880, 270, 80, 80, '#FBE29A');
  for (const [x, y] of [[180, 260], [620, 430]]) for (const [a, b, r] of [[0, 0, 60], [64, 12, 46], [-62, 16, 42]]) bola((x + a + T * 14) % 1300, y + b, r, r * .7, '#FFFFFF');
  const cores = ['#F2B9B4', '#BFD4EA', '#CDE3AE', '#F4DB9C', '#D8C6EC'];
  for (let i = -2; i < 7; i++) {
    const w = 250, x = i * 280 + pan * .6, h = 340 + rnd(i + 11) * 220, y = 1330;
    ret(x, y - h, w, h, cores[(i + 10) % 5], 4, 6); forma('#C9654E', [[x - 26, y - h], [x + w / 2, y - h - 140], [x + w + 26, y - h]], true, 6);
    for (const jx of [x + 30, x + w - 96]) { ret(jx, y - h + 60, 66, 88, '#8FB8D8', 6, 6); ret(jx - 8, y - h + 148, 82, 16, '#F7F2E6', 4, 5); }
    ret(x + w / 2 - 38, y - 150, 76, 150, '#9A6B4E', 8, 6);
  }
  arvore(70 + pan * .8, 1340, 1); arvore(900 + pan * .8, 1340, .85);
  ret(-700, 1330, 2500, 90, '#DCD3C4', 0, 6); ret(-700, 1420, 2500, 900, '#A5A3B0', 0, 6);
  for (let i = -3; i < 9; i++) ret(i * 230 + pan, 1640, 110, 22, '#E9E6DE', 8, 0);
}

// ---------------------------------------------------------------- cenários
function casas(y, cor, jan, seed, esc = 1, dx = 0) {
  for (let i = -2; i < 8; i++) {
    const w = (190 + rnd(i + seed) * 110) * esc, x = i * 210 * esc + dx, h = (330 + rnd(i + seed + 5) * 260) * esc;
    ret(x, y - h, w, h + 60, cor, 4, 6);
    forma(mistura('#6A3350', '#101433', jan ? .25 : .6), [[x - 26, y - h], [x + w / 2, y - h - 130 * esc], [x + w + 26, y - h]], true, 6);
    for (let j = 0; j < 4; j++) {
      const jx = x + 28 * esc + (j % 2) * (w - 110 * esc), jy = y - h + (60 + Math.floor(j / 2) * 140) * esc;
      if (jan && rnd(i * 9 + j + seed) > .45) { ret(jx, jy, 56 * esc, 74 * esc, '#FFD27A', 6, 5); brilho(jx + 28 * esc, jy + 37 * esc, 100 * esc, '255,180,80', .55); }
      else ret(jx, jy, 56 * esc, 74 * esc, '#1B2150', 6, 5);
    }
  }
}
function poste(x, y, h = 800) {
  ret(x - 11, y - h, 22, h, '#1A1D38', 8, 4); ret(x - 46, y - h - 56, 92, 62, '#FFE2A0', 18, 7);
  g.save(); g.globalCompositeOperation = 'lighter';
  const gr = g.createLinearGradient(0, y - h, 0, y); gr.addColorStop(0, 'rgba(255,210,120,.34)'); gr.addColorStop(1, 'rgba(255,210,120,0)');
  forma(gr, [[x - 36, y - h], [x + 36, y - h], [x + 250, y], [x - 250, y]], false); g.restore();
  brilho(x, y - h - 25, 190, '255,200,100', .8);
}
function ruaNoite(T, pan = 0) {
  ceu(['#0C1030', '#27316B', '#5A4C86']);
  for (let i = 0; i < 40; i++) bola(rnd(i) * 1300 - 100, rnd(i + 40) * 700, 3, 3, `rgba(255,255,255,${.35 + .35 * Math.sin(T * 4 + i)})`);
  brilho(850, 300, 300, '190,200,255', .5); bola(850, 300, 92, 92, '#F4F0D8'); bola(885, 275, 76, 76, 'rgba(160,170,210,.35)');
  casas(1180, '#2A316A', false, 3, .75, pan * .3);
  casas(1330, '#353B78', true, 11, 1, pan * .6);
  ret(-700, 1330, 2500, 90, '#4A4C76', 0, 6); ret(-700, 1420, 2500, 900, '#2A2D55', 0, 6);
  for (let i = 0; i < 90; i++) { const x = ((i % 10) * 160 + (Math.floor(i / 10) % 2) * 80 + pan) - 200, y = 1470 + Math.floor(i / 10) * 66; bola(x, y, 62, 18, 'rgba(120,125,190,.17)'); }
}

// ---------------------------------------------------------------- planos
// [fala, fração, transição, desenho(k, t, T)]
const PLANOS = [
  // 1 — close no susto + recuo rápido
  [0, 0, '', (k, t, T) => { cena(() => {
      const r = ei(seg(k, .62, 1));
      camera(lerp(1.06 + k * .08, .6, r), 540, lerp(900, 760, r), 3, T);
      desfocado(() => ruaNoite(T));
      boneco('lucas', { x: 540, y: 2300, s: 3.0, T, cabeca: (t % 1.9) > .85 && (t % 1.9) < .97 ? 'sonhando' : 'surpreso', suor: true, chao: false, halo: 'rgba(255,190,110,.8)',
        maos: [[-20, 150], [80, -30]], cotovelos: [1, 1], cabecaGira: Math.sin(T * 2) * .02 });
    }); folhas(T, 4); }],
  // 2 — a cidade: todo mundo curvado carregando pedra
  [0, .24, 'zoom', (k, t, T) => { cena(() => {
      camera(.94 + k * .1, 540, 1100);
      ruaDia(T, -k * 90);
      [['homem', 1000, -230, 1470, .72, 0], ['mulher', 20, 190, 1530, .8, 1.7], ['ze', 640, -150, 1400, .6, 3]].forEach(([q, x, v, y, s, f]) => {
        const px = x + v * t, dir = v < 0;
        g.save(); g.translate(px - (dir ? -1 : 1) * 130 * s, y - 430 * s); g.scale(s, s);
        [[0, 0, 100], [-60, -80, 74], [50, -90, 66], [-10, -165, 58]].forEach(([a, b, r], i) => pedra(a, b, r, '', { seed: i + 20 })); g.restore();
        const a = anda(T + f, 6, 56, 34);
        boneco(q, { x: px, y, s, T, vira: dir, ...a, inclina: .38, cabeca: 'preocupado', maos: [[30, 200], [-40, -10]], cotovelos: [1, -1], halo: 'rgba(255,190,110,.5)' });
      });
      boneco('lucas', { x: 300, y: 1960, s: 1.15, T, costas: true, cabecaGira: lerp(-.18, .2, eio(k)), });
    }); folhas(T, 5, '#5E8F5A'); }],
  // 3 — engoliu o "desculpa"
  [0, .55, 'whip', (k, t, T) => { cena(() => {
      camera(lerp(1.0, 1.14, k), 540, 1000);
      desfocado(() => ruaDia(T));
      const e = eio(seg(k, .5, .78));
      boneco('homem', { x: 440, y: 2020, s: 1.62, T, chao: false, halo: 'rgba(255,180,100,.85)', cabeca: k < .45 ? 'preocupado' : 'fechado',
        maos: [[-10, 270], [lerp(40, -62, e), lerp(260, -110, e)]], cotovelos: [1, 1], maoNaFrente: k > .62, cabecaGira: -e * .08 });
      const b = back(seg(k, .04, .26)), vira = seg(k, .72, .84);
      if (!vira && b > 0) {
        if (e < .1) { g.strokeStyle = OL; g.lineWidth = 9; g.lineCap = 'round'; for (let n = -1; n <= 1; n++) { g.beginPath(); g.moveTo(560, 700 + n * 50); g.lineTo(615, 690 + n * 75); g.stroke(); } }
        g.save(); g.translate(790, lerp(560, 640, e)); g.scale(b * (1 - e * .25), b * (1 - e * .25)); g.rotate(Math.sin(T * 18) * e * .06);
        ret(-230, -90, 460, 180, '#FFFFFF', 86, 9); forma('#FFFFFF', [[-120, 84], [-190, 170], [-40, 88]], true, 9); ret(-122, 70, 84, 18, '#FFFFFF', 2, 0);
        g.font = '700 74px Pop'; g.fillStyle = OL; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('desculpa…', 0, 6); g.restore();
      } else if (vira) pedra(790, 640, 190 * back(vira), 'DESCULPA', { seed: 2, brilho: 50 * (1 - vira) });
    }); if (k > .72 && k < .8) tinta('#FFFFFF', .85 * (1 - seg(k, .72, .8))); folhas(T, 3, '#5E8F5A'); }],
  // 4 — a pedra bate no chão
  [0, .86, 'corte', (k, t, T) => { cena(() => {
      const q = ei(seg(k, 0, .35)), bate = k > .35;
      camera(1.08, 540, 1100, bate ? 34 * (1 - seg(k, .35, .9)) : 0, T);
      ceu(['#BFE3F0', '#E8F0E4']); ret(-300, 1100, 1700, 1100, '#BCB2A4', 0, 8);
      for (let i = 0; i < 48; i++) ret((i % 6) * 220 - 80 + (Math.floor(i / 6) % 2) * 110, 1120 + Math.floor(i / 6) * 120, 200, 100, '#CFC6B6', 40, 6);
      for (const [x, d] of [[110, -1], [970, 1]]) {
        gomo(x + d * 60, 120, x, 1030, 105, '#C9B08A');
        g.save(); g.translate(x, 1190); g.scale(2.1, 2.1); sapato(CORPOS.homem, 0, 0, d); g.restore();
      }
      if (bate) { g.strokeStyle = OL; g.lineWidth = 12; for (let i = 0; i < 7; i++) { const a = i / 7 * 6.28 + .3, d = 520 * eo(seg(k, .35, .6)); g.beginPath(); g.moveTo(540, 1400); g.lineTo(540 + Math.cos(a) * d * .5 + 30, 1400 + Math.sin(a) * d * .18 - 20); g.lineTo(540 + Math.cos(a) * d, 1400 + Math.sin(a) * d * .34); g.stroke(); } }
      pedra(540, bate ? 1260 : lerp(-300, 1260, q), 260, 'DESCULPA', { seed: 2, rot: bate ? -.06 : q * .5 });
      poeira(540, 1450, seg(k, .35, 1), 22, 620, '232,222,205');
      if (bate) texto('+1 pedra', 750, 900 - 140 * eo(seg(k, .4, 1)), 96, '#FFD23F', back(seg(k, .4, .65)));
    }); }],
  // 5 — de costas, olhando o velho subir o morro
  [1, 0, 'escuro', (k, t, T) => { cena(() => {
      camera(1 + eio(k) * .16, 600, 940);
      ceu(['#3A2A63', '#A9526B', '#F4A261', '#FFD9A0']);
      brilho(680, 860, 700, '255,190,110', .8); bola(680, 860, 270, 270, '#FFE3A8');
      forma('#7A3F63', [[-400, 1300], [0, 1130], [380, 1250], [700, 1160], [1480, 1330], [1480, 2100], [-400, 2100]], false);
      forma('#331C3E', [[-400, 1560], [250, 1380], [560, 1110], [760, 1060], [1000, 1130], [1480, 1000], [1480, 2200], [-400, 2200]], false);
      const x = lerp(620, 700, k), y = lerp(1100, 1070, k);
      sacoPedras(x - 200, y + 30, .52);
      g.strokeStyle = '#160B20'; g.lineWidth = 12; g.beginPath(); g.moveTo(x - 150, y - 190); g.lineTo(x + 20, y - 130); g.stroke();
      const a = anda(T, 4.2, 54, 30);
      boneco('ze', { x, y, s: .62, T, ...a, inclina: .55, cabeca: 'preocupado', maos: [[-150, 120], [-120, 160]], cotovelos: [1, 1], filtro: 'brightness(0.16) saturate(.5)', halo: 'rgba(255,190,120,.9)' });
      boneco('lucas', { x: 235, y: 2010, s: 1.55, T, costas: true, chao: false, halo: 'rgba(255,170,100,.9)', filtro: 'brightness(.5) saturate(.8)' });
    }); vagalumes(8, T, 800, 600, 700, 500, .45); }],
  // 6 — cai de joelhos
  [1, .45, 'corte', (k, t, T) => { cena(() => {
      const c = ei(seg(k, .18, .5)), bateu = k > .5;
      camera(1.05 + k * .08, 540, 1150, bateu ? 30 * (1 - seg(k, .5, .9)) : 0, T, bateu ? -.012 : 0);
      ceu(['#4A2F66', '#B35A6B', '#F4A261']); brilho(900, 700, 600, '255,190,110', .6);
      forma('#5A3157', [[-300, 1500], [400, 1420], [1400, 1520], [1400, 2200], [-300, 2200]], true);
      sacoPedras(250, 1620, 1.1 + .04 * eo(seg(k, .5, .7)));
      g.strokeStyle = OL; g.lineWidth = 22; g.beginPath(); g.moveTo(350, 1200); g.quadraticCurveTo(500, 1300 + c * 200, 680, 1230 + c * 190); g.stroke();
      g.strokeStyle = '#D9B98C'; g.lineWidth = 12; g.stroke();
      boneco('ze', { x: 590, y: 1690, s: 1.15, T, quadril: c * 168, inclina: lerp(.32, .8, c), cabeca: bateu ? 'emocionado' : 'preocupado', suor: true,
        pes: [[-120 - c * 70, -c * 6], [40 + c * 40, 0]], joelhos: [-1, -1], maos: [[lerp(-90, 40, c), lerp(150, 240, c)], [lerp(-60, 90, c), lerp(180, 240, c)]], cotovelos: [1, 1], halo: 'rgba(255,170,100,.8)' });
      poeira(640, 1700, seg(k, .5, 1), 20, 520, '255,214,180');
    }); folhas(T, 4, '#2A1430'); }],
  // 7 — lembrança: a briga e a porta batendo
  [2, 0, 'flash', (k, t, T) => { cena(() => {
      const bate = k > .68;
      camera(lerp(1.14, 1.0, eo(k)), 540, 1050, bate ? 28 * (1 - seg(k, .68, 1)) : 0, T);
      ret(-300, -300, 1700, 2500, '#E8CFA8', 0, 0); for (let x = -200; x < 1300; x += 130) ret(x, -300, 46, 1900, '#DDBF94', 0, 0);
      ret(-300, 1600, 1700, 700, '#A9805C', 0, 8);
      ret(620, 520, 380, 1080, '#5B3B2E', 8, 9);
      ret(100, 520, 250, 300, '#F4E6C8', 8, 9); bola(225, 650, 60, 60, '#B98A5E');
      const sai = eio(seg(k, .22, .62));
      boneco('irma', { x: lerp(650, 860, sai), y: 1620, s: .98, T, ...(sai > 0 && sai < 1 ? anda(T, 9) : {}), cabeca: 'emocionado', inclina: sai * .08, maos: [[30, 80], [-40, 40]], cotovelos: [1, 1] });
      const abre = 1 - ei(seg(k, .6, .68));
      const lw = 360 * (1 - abre * .9); ret(990 - lw, 540, lw, 1060, '#8A5A40', 6, 9); if (lw > 150) { ret(990 - lw + 50, 600, lw - 100, 380, '#7A4D36', 8, 7); bola(990 - lw + 44, 1080, 20, 20, '#E0B860'); }
      boneco('zejovem', { x: 220, y: 1660, s: 1.04, T, cabeca: bate ? 'surpreso' : 'bravo', inclina: bate ? -.06 : .12,
        maos: bate ? [[-30, 230], [60, 120]] : [[-70, 80 + Math.sin(T * 14) * 40], [120, -30 + Math.cos(T * 14) * 40]], cotovelos: [1, 1] });
      if (bate) { g.strokeStyle = OL; g.lineWidth = 12; g.lineCap = 'round'; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(610, 640 + i * 90); g.lineTo(520, 610 + i * 100); g.stroke(); } texto('BAM!', 640, 380, 170, '#FFFFFF', back(seg(k, .68, .82)), -.12); }
    }); sepia(); }],
  // 8 — vinte anos passando
  [2, .55, 'whip', (k, t, T) => {
      ceu(['#171B45', '#3A2F6B', '#5B3F78']);
      cena(() => { g.translate(540, 700); g.rotate(T * .25); for (let i = 0; i < 14; i++) { g.rotate(6.283 / 14); forma('rgba(255,214,140,.10)', [[0, 0], [1500, -150], [1500, 150]], false); } });
      cena(() => {
        g.translate(540, 640); bola(0, 0, 360, 360, '#F4E6C8'); g.strokeStyle = OL; g.lineWidth = 22; g.beginPath(); g.arc(0, 0, 360, 0, 7); g.stroke();
        for (let i = 0; i < 12; i++) { g.save(); g.rotate(i * .5236); ret(-9, -325, 18, 50, OL, 8, 0); g.restore(); }
        for (const [v, l, w] of [[26, 270, 20], [2.2, 180, 32]]) { g.save(); g.rotate(eio(k) * v); ret(-w / 2, -l, w, l + 30, OL, w / 2, 0); g.restore(); }
        bola(0, 0, 30, 30, '#EF7D6D');
      });
      for (let i = 0; i < 12; i++) {
        const v = clamp(k * 2.2 - i * .1); if (v <= 0 || v >= 1) continue;
        g.save(); g.translate(540 + (rnd(i) - .5) * 1500 * v, 640 - 500 * Math.sin(v * 2) + v * v * 1500 * rnd(i + 3)); g.rotate(v * 7 * (rnd(i + 1) - .5)); ret(-90, -110, 180, 220, '#FFFFFF', 14, 8); ret(-90, -110, 180, 60, '#EF7D6D', 14, 8); g.restore();
      }
      const velho = k > .5;
      for (let i = 3; i >= 0; i--) {
        const kk = clamp(k - i * .06), n = Math.floor(kk * 9);
        for (let j = 0; j < n && !i; j++) pedra(380 - (j % 3) * 70 - Math.floor(j / 3) * 10, 1500 - Math.floor(j / 3) * 120, 80, '', { seed: j });
        boneco(kk > .5 ? 'ze' : 'zejovem', { x: 560, y: 1760, s: 1.05, T, inclina: kk * .6, quadril: kk * 40, cabeca: velho ? 'preocupado' : 'neutro', alfa: i ? .16 : 1, chao: !i, maos: [[40, 220], [90, 220]], halo: i ? null : 'rgba(255,200,130,.7)' });
      }
      texto(String(Math.round(lerp(2006, 2026, eo(k * 1.15)))), 540, 210, 190, '#F7C948', 1);
      if (k < .85 && Math.floor(T * 6) % 3) for (const x of [70, 130]) forma('#FFFFFF', [[x, 180], [x + 55, 215], [x, 250]], true, 8);
    }],
  // 9 — a costura estica
  [3, 0, 'escuro', (k, t, T) => { cena(() => {
      camera(lerp(1.0, 1.35, ei(k)), 540, 960, k * 12, T);
      ret(-300, -300, 1700, 2500, '#8A5F42', 0, 0);
      for (let i = -3; i < 40; i++) { g.strokeStyle = i % 2 ? 'rgba(60,36,30,.35)' : 'rgba(230,190,140,.25)'; g.lineWidth = 16; g.beginPath(); g.moveTo(-300, i * 60); g.lineTo(1400, i * 60 + 60); g.stroke(); g.beginPath(); g.moveTo(i * 60, -300); g.lineTo(i * 60 - 60, 2300); g.stroke(); }
      const a = ei(k) * 170 + 24;
      const lado = (s) => { const pts = []; for (let i = 0; i <= 12; i++) { const y = 200 + i * 130; pts.push([540 + s * a * Math.sin(i / 12 * Math.PI) + (i % 2) * 24, y]); } return pts; };
      forma('#2A1B18', [...lado(-1), ...lado(1).reverse()], true, 12);
      pedra(540, 1000, a * 1.1, '', { seed: 4 });
      for (let i = 1; i < 12; i++) {
        const y = 200 + i * 130, e = a * Math.sin(i / 12 * Math.PI) + 40, parte = k > .3 + rnd(i) * .6;
        g.strokeStyle = '#F4E0B8'; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath();
        if (parte) { g.moveTo(540 - e, y); g.quadraticCurveTo(540 - e + 70, y + 20, 540 - e + 50, y + 90); g.moveTo(540 + e, y); g.quadraticCurveTo(540 + e - 60, y - 10, 540 + e - 40, y + 70); }
        else { g.moveTo(540 - e, y - 18); g.lineTo(540 + e, y + 18); }
        g.stroke();
      }
    }); vinhetaF(.75); }],
  // 10 — rasga: pedras na cara da câmera
  [3, .42, 'flash', (k, t, T) => { cena(() => {
      camera(.98, 540, 1100, 46 * (1 - k), T, .02 * (1 - k));
      ruaDia(T); tinta('rgba(255,150,80,.3)', 1);
      sacoPedras(330, 1640, 1.0, 1);
      boneco('ze', { x: 830, y: 1650, s: .95, T, cabeca: 'surpreso', inclina: -.22 * eo(k * 3), pes: [[-90, 0], [90, -Math.sin(seg(k, 0, .5) * 3.14) * 90]], maos: [[-170, -60], [170, -90]], cotovelos: [-1, 1], halo: 'rgba(255,190,110,.6)' });
      const pal = ['DESCULPA', 'DESCULPA', '', 'VOLTA', 'DESCULPA', '', 'SAUDADE'];
      for (let i = 0; i < 19; i++) {
        const v = clamp(k * 1.35 - rnd(i) * .2), perto = i < 5;
        const x = lerp(340, perto ? rnd(i + 3) * 1080 : rnd(i + 5) * 1300 - 110, eo(v));
        const y = lerp(1420, perto ? 700 + rnd(i + 8) * 1200 : 1500 + rnd(i + 2) * 330, v) - Math.sin(v * 3.14) * (350 + rnd(i + 6) * 700);
        if (perto) { pedra(x, y, 60 + v * v * 270, pal[i % 7], { seed: i, rot: v * 4 * (rnd(i) - .5) }); }
        else pedra(x, y, 52 + rnd(i + 1) * 52, pal[i % 7], { seed: i, rot: v * 5 * (rnd(i) - .5) });
      }
      poeira(330, 1650, k, 18, 600);
    }); }],
  // 11 — Lucas ajoelha com lanterna
  [4, 0, 'whip', (k, t, T) => { cena(() => {
      camera(lerp(1.0, 1.22, eio(k)), lerp(540, 600, k), lerp(1100, 1300, k));
      ruaNoite(T);
      for (let i = 0; i < 16; i++) pedra(rnd(i) * 1200 - 60, 1560 + rnd(i + 4) * 280, 50 + rnd(i + 2) * 55, '', { seed: i });
      const d = eio(seg(k, .05, .55)), pega = eio(seg(k, .55, .95));
      const alvo = [lerp(190, 250, d) - pega * 40, lerp(80, 235, d) - pega * 130];
      g.save(); g.globalCompositeOperation = 'lighter';
      const gr = g.createRadialGradient(760, 1640, 20, 760, 1640, 430); gr.addColorStop(0, 'rgba(255,224,150,.55)'); gr.addColorStop(1, 'rgba(255,224,150,0)'); g.fillStyle = gr; bolaRaw(760, 1660, 430, 190); g.restore();
      boneco('lucas', { x: 430, y: 1750, s: 1.5, T, quadril: d * 92, inclina: d * .38, cabeca: k > .7 ? 'surpreso' : 'preocupado',
        pes: [[-130 * d - 40, 0], [70, 0]], joelhos: [-1, -1], maos: [[10 + d * 60, 170], alvo], cotovelos: [1, 1], halo: 'rgba(255,200,120,.75)' });
      pedra(780, 1640 - pega * 150, 100, '', { seed: 9, brilho: 30 + pega * 70 });
    }); vagalumes(14, T, 760, 1400, 500, 600, .8); folhas(T, 3); vinhetaF(.55); }],
  // 12 — o nome aparece na pedra, letra por letra
  [5, 0, 'zoom', (k, t, T) => { cena(() => {
      camera(1.0 + k * .12, 540, 900, 0, T, Math.sin(T * 1.5) * .01);
      ceu(['#0A0D28', '#1C2154']); brilho(540, 900, 900, '255,190,90', .4);
      const dedos = (lado) => { for (let i = 0; i < 4; i++) gomo(540 + lado * 330, 1230 - i * 125, 540 + lado * (505 - i * 12), 1170 - i * 130, 46, '#C79170'); };
      dedos(-1); dedos(1);
      pedra(540, 890, 400, '', { seed: 6, rot: -.05 });
      const letras = 'NAIR', n = Math.floor(seg(k, .12, .82) * 4.999);
      g.font = '700 250px Pop'; g.textAlign = 'center'; g.textBaseline = 'middle';
      let x = 540 - g.measureText(letras).width / 2;
      for (let i = 0; i < 4; i++) {
        const w = g.measureText(letras[i]).width, cx = x + w / 2;
        if (i < n) { g.save(); g.shadowColor = '#FFB640'; g.shadowBlur = 60; g.fillStyle = '#FFE9A8'; g.fillText(letras[i], cx, 900); g.restore(); g.lineWidth = 6; g.strokeStyle = OL; g.strokeText(letras[i], cx, 900); }
        if (i === n - 1) for (let s = 0; s < 9; s++) { const a = rnd(s + i * 9) * 6.28, v = (T * 2.5 + rnd(s)) % 1; brilho(cx + Math.cos(a) * v * 190, 900 + Math.sin(a) * v * 190, 22, '255,226,140', 1 - v); }
        x += w;
      }
      for (const lado of [-1, 1]) {
        gomo(540 + lado * 620, 1980, 540 + lado * 400, 1420, 120, '#F2C45A');
        gomo(540 + lado * 420, 1470, 540 + lado * 360, 1300, 100, '#D9A27C');
        gomo(540 + lado * 370, 1270, 540 + lado * 190, 1150, 62, '#D9A27C');
      }
    }); vagalumes(16, T, 540, 900, 1000, 1000, .55); vinhetaF(.6); }],
  // 13 — o rosto dele + corte pro preto
  [5, .55, 'corte', (k, t, T) => { cena(() => {
      camera(lerp(1.0, 1.3, eo(k * 1.4)), 540, 760);
      ceu(['#0A0D28', '#232A66']);
      boneco('lucas', { x: 540, y: 2420, s: 3.3, T, cabeca: 'surpreso', chao: false, halo: 'rgba(255,190,90,.9)', maos: [[40, 150], [-40, 150]], cotovelos: [1, -1] });
      brilho(540, 1750, 800, '255,200,100', .5);
    }); vinhetaF(.8); }],
];

const GRAOS = [0, 1, 2].map((n) => {
  const c = document.createElement('canvas'); c.width = 360; c.height = 640; const x = c.getContext('2d'), d = x.createImageData(360, 640);
  for (let i = 0; i < d.data.length; i += 4) { const v = rnd(i / 4 + n * 99991) * 255; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  x.putImageData(d, 0, 0); return c;
});
function acabamento(T) {
  g.save();
  g.globalAlpha = .07; g.fillStyle = '#C9B8A2'; g.fillRect(0, 0, W, H);
  g.globalCompositeOperation = 'overlay'; g.globalAlpha = .13; g.drawImage(GRAOS[Math.floor(T * 12) % 3], 0, 0, W, H);
  g.restore(); vinhetaF(.34);
  g.save(); g.globalAlpha = .6; g.font = '700 30px Pop'; g.textAlign = 'right'; g.fillStyle = '#FFFFFF'; g.shadowColor = '#000'; g.shadowBlur = 6; g.fillText('Lições do Lucas', 1045, 72); g.restore();
}
function bolaRaw(x, y, rx, ry) { g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 7); g.fill(); }
function tinta(cor, a) { g.save(); g.globalAlpha = clamp(a); g.fillStyle = cor; g.fillRect(-600, -600, 2300, 3100); g.restore(); }
function vinhetaF(a) { const gr = g.createRadialGradient(540, 960, 330, 540, 960, 1150); gr.addColorStop(0, 'rgba(8,8,26,0)'); gr.addColorStop(1, `rgba(8,8,26,${a})`); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
function sepia() { g.save(); g.globalCompositeOperation = 'color'; g.globalAlpha = .8; g.fillStyle = '#9A7650'; g.fillRect(0, 0, W, H); g.restore(); vinhetaF(.65); }
function texto(txt, x, y, tam, cor, k = 1, gira = 0) {
  if (k <= 0) return;
  g.save(); g.translate(x, y); g.rotate(gira); g.scale(k, k); g.font = `700 ${tam}px Pop`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = tam * .15; g.strokeStyle = OL; g.strokeText(txt, 0, 0); g.fillStyle = cor; g.fillText(txt, 0, 0); g.restore();
}

// ---------------------------------------------------------------- tempo, legenda, transições
let FALAS = [], TOTAL = 0, INI = [], LEG = [];
function preparar() {
  INI = PLANOS.map(([f, fr], i) => i === 0 ? 0 : FALAS[f].ini + (FALAS[f].fim - FALAS[f].ini) * fr - (fr === 0 ? .1 : 0));
  FALAS.forEach((f) => {
    const ws = f.texto.split(/\s+/), peso = ws.map((w) => w.length + 2 + (/[.,]$/.test(w) ? 3 : 0)), tot = peso.reduce((a, b) => a + b, 0);
    let acc = 0, bloco = [], letras = 0;
    ws.forEach((w, i) => {
      const a = f.ini + (f.fim - f.ini) * acc / tot; acc += peso[i];
      bloco.push({ w, a }); letras += w.length;
      const prox = ws[i + 1];
      if (!prox || /[.,?!]$/.test(w) || bloco.length === 3 || letras + prox.length > 15) { LEG.push({ a: bloco[0].a, b: f.ini + (f.fim - f.ini) * acc / tot + .1, ws: bloco }); bloco = []; letras = 0; }
    });
  });
}
function legenda(T) {
  let l = null; for (const x of LEG) if (T >= x.a && T < x.b) l = x;
  if (!l) return;
  const frase = l.ws.map((o) => o.w).join(' ');
  let tam = 86; g.font = `700 ${tam}px Pop`; const w = g.measureText(frase).width; if (w > 940) { tam *= 940 / w; g.font = `700 ${tam}px Pop`; }
  g.save(); g.translate(540, 1500); const k = lerp(.82, 1, back((T - l.a) / .15)); g.scale(k, k);
  g.textBaseline = 'middle'; g.textAlign = 'left'; g.lineJoin = 'round';
  let x = -g.measureText(frase).width / 2, ativa = 0; l.ws.forEach((o, i) => { if (T >= o.a) ativa = i; });
  l.ws.forEach((o, i) => {
    g.shadowColor = 'rgba(0,0,0,.5)'; g.shadowBlur = 14; g.shadowOffsetY = 7; g.lineWidth = 15; g.strokeStyle = '#1B1A2E'; g.strokeText(o.w, x, 0); g.shadowColor = 'transparent';
    g.fillStyle = i === ativa ? '#FFD23F' : '#FBF4E4'; g.fillText(o.w, x, 0); x += g.measureText(o.w + ' ').width;
  });
  g.restore();
}

const QUADRO = document.createElement('canvas'); QUADRO.width = W; QUADRO.height = H;
window.quadro = (T) => {
  let i = 0; while (i + 1 < PLANOS.length && T >= INI[i + 1]) i++;
  const [, , trans, fn] = PLANOS[i];
  const fim = i + 1 < PLANOS.length ? INI[i + 1] : TOTAL, t = T - INI[i], k = clamp(t / (fim - INI[i]));
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.filter = 'none'; g.fillStyle = '#0B0D24'; g.fillRect(0, 0, W, H);
  g.save(); fn(k, t, T); g.restore();
  // transições: o quadro pronto é redesenhado com deslize/zoom borrado
  const prox = i + 1 < PLANOS.length ? PLANOS[i + 1][2] : '';
  const entra = (d) => clamp(1 - t / d), sai = (d) => clamp(1 - (fim - T) / d);
  const w = trans === 'whip' ? entra(.18) : prox === 'whip' ? -sai(.14) : 0;
  const z = trans === 'zoom' ? entra(.2) : prox === 'zoom' ? sai(.16) : 0;
  if (w || z) {
    const q = QUADRO.getContext('2d'); q.drawImage(cv, 0, 0); g.save();
    if (w) { const dx = Math.sign(w) * w * w * 800; g.fillStyle = '#0B0D24'; g.fillRect(0, 0, W, H); g.drawImage(QUADRO, dx, 0); for (let n = 1; n <= 6; n++) { g.globalAlpha = .2; g.drawImage(QUADRO, dx + n * 55 * Math.abs(w), 0); g.drawImage(QUADRO, dx - n * 55 * Math.abs(w), 0); } }
    else for (let n = 0; n <= 6; n++) { const e = 1 + z * (.5 + n * .07); g.globalAlpha = n ? .22 : 1; g.drawImage(QUADRO, 540 - 540 * e, 960 - 960 * e, W * e, H * e); }
    g.restore();
  }
  acabamento(T);
  if (trans === 'flash') tinta('#FFFFFF', entra(.24));
  if (trans === 'escuro') tinta('#05060F', entra(.3));
  if (T > TOTAL - .75) { tinta('#05060F', seg(T, TOTAL - .75, TOTAL - .68)); texto('Quem é Nair?', 540, 900, 110, '#FFD23F', back(seg(T, TOTAL - .6, TOTAL - .35))); }
  legenda(T);
};

(async () => {
  const j = await (await fetch('../render/teste-estilo/tempos.json')).json();
  FALAS = j.falas; TOTAL = j.total; window.TOTAL = TOTAL;
  const nomes = ['lucas-neutro', 'lucas-surpreso', 'lucas-preocupado', 'lucas-sonhando', 'lucas-costas', 'ze-costas'];
  for (const q of ['ze', 'zejovem', 'irma', 'homem', 'mulher']) for (const e of ['neutro', 'surpreso', 'preocupado', 'fechado', 'emocionado', 'bravo']) nomes.push(q + '-' + e);
  await Promise.all(nomes.map(async (n) => { const im = new Image(); im.src = '../assets/rig/' + n + '.svg'; await im.decode(); const c = document.createElement('canvas'); c.width = 1440; c.height = 1380; c.getContext('2d').drawImage(im, 0, 0, 1440, 1380); IMG['rig/' + n] = c; }));
  const f = new FontFace('Pop', 'url(../assets/fontes/Poppins-700.woff2)'); await f.load(); document.fonts.add(f);
  preparar();
  window.quadro(parseFloat(new URLSearchParams(location.search).get('t') || '0'));
  window.PRONTO = true;
})();
