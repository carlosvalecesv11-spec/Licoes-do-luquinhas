/* Base comum das animações: câmera, formas, cenários, legenda, transições. O episódio define PLANOS e chama iniciar(). */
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
  if (window.FIM) window.FIM(T);
  legenda(T);
};

async function iniciar(arqTempos, cabecas) {
  const j = await (await fetch(arqTempos)).json();
  FALAS = j.falas; TOTAL = j.total; window.TOTAL = TOTAL;
  await Promise.all(cabecas.map(async (n) => { const im = new Image(); im.src = '../assets/rig/' + n + '.svg'; await im.decode(); const c = document.createElement('canvas'); c.width = 1440; c.height = 1380; c.getContext('2d').drawImage(im, 0, 0, 1440, 1380); IMG['rig/' + n] = c; }));
  const f = new FontFace('Pop', 'url(../assets/fontes/Poppins-700.woff2)'); await f.load(); document.fonts.add(f);
  preparar();
  window.quadro(parseFloat(new URLSearchParams(location.search).get('t') || '0'));
  window.PRONTO = true;
}
