// EP03 — "A cidade onde ninguém podia olhar para o céu", plano a plano (motor: compositor/planos.html).
// Os tempos vêm de tempos.json (uma entrada por fala de falas.json). Sem narração eles são estimados; com narracao.mp3,
// rode  python3 ferramentas/tempos_falas.py ep03-ninguem-olha-o-ceu  e tudo (planos, legendas, sons) acompanha a voz.
// Cada plano começa numa fala (ou numa palavra dela), então nada aqui tem segundo fixo.

const aqui = (f) => new URL(f, import.meta.url);
const TEMPOS = await fetch(aqui('./tempos.json')).then((r) => r.json());
const FALAS = await fetch(aqui('./falas.json')).then((r) => r.json());
const ARQS = await fetch('../assets/ep03-arquivos.json').then((r) => r.json());
const mao_ = new FontFace('Patrick Hand', `url(../assets/fontes/PatrickHand-Regular.ttf)`); document.fonts.add(mao_); await mao_.load();

const I = (id) => TEMPOS[id][0], Fm = (id) => TEMPOS[id][1];
const TXT = Object.fromEntries(FALAS.map((f) => [f.id, f.texto]));
function tPal(id, k) {            // segundo em que a palavra k (0 = primeira) da fala começa — mesma conta da legenda
  const ws = palavrasDe(TXT[id]), peso = ws.map((p) => p.w.replace(/[^\wÀ-ú]/g, '').length + 2.5 + (/[.,!?…]$/.test(p.w) ? 3 : 0));
  const tot = peso.reduce((a, b) => a + b, 0); let acc = I(id);
  for (let i = 0; i < Math.min(k, ws.length); i++) acc += (Fm(id) - I(id)) * peso[i] / tot;
  return acc;
}
const TOTAL_EP = TEMPOS.total;

// ------------------------------------------------------------------ luz e cor
// personagens mantêm as cores de verdade (Lucas sempre de camiseta amarela, bermuda jeans e tênis branco com coral):
// o escuro fica no cenário, nunca "apagando" quem está em cena
const NOITE = 'brightness(0.93) saturate(0.97)';
const PENUMBRA = 'brightness(0.97)';
const CONTRA = 'brightness(0.72) saturate(0.85)';           // contra a luz (só gente pequena/de longe)
const LU = '';                                              // Lucas: sem filtro nenhum
const QUENTE = 'sepia(0.35) saturate(1.15) brightness(1.04)';
const FOTO = 'grayscale(1) sepia(0.55) brightness(0.9) contrast(1.1)';
const P_ = (s) => 'ep03/' + s + '.svg';

function grad(c1, c2, c3) {        // fundo em degradê vertical (tela)
  ctx.save(); semCamera(); const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, c1); if (c3) { g.addColorStop(.6, c2); g.addColorStop(1, c3); } else g.addColorStop(1, c2);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
}
function tinta(cor, a, comp = 'multiply') { if (a <= 0) return; ctx.save(); semCamera(); ctx.globalCompositeOperation = comp; ctx.globalAlpha = clamp(a); ctx.fillStyle = cor; ctx.fillRect(0, 0, W, H); ctx.restore(); }
function sombraBorda(f = .75, cor = '5,6,16') { vinheta(f, cor); }
function luz(x, y, r, a, cor = '255,200,120') { ctx.save(); ctx.globalCompositeOperation = 'lighter'; brilho(x, y, r, a * .6, cor); ctx.restore(); }

// neblina: textura macia pré-desenhada que desliza
let NEB = null;
function neblina(T, y, o = {}) {
  if (!NEB) {
    NEB = document.createElement('canvas'); NEB.width = 2160; NEB.height = 640; const g = NEB.getContext('2d');
    for (let i = 0; i < 90; i++) for (const off of [0, -2160, 2160]) {
      const x = hash(i, 41) * 2160 + off, yy = 220 + hash(i, 42) * 260, r = 110 + hash(i, 43) * 220;
      const gr = g.createRadialGradient(x, yy, 0, x, yy, r); gr.addColorStop(0, 'rgba(176,184,226,.26)'); gr.addColorStop(1, 'rgba(176,184,226,0)');
      g.fillStyle = gr; g.save(); g.translate(x, yy); g.scale(2.2, .55); g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill(); g.restore();
    }
  }
  const esc = o.esc ?? 1, vel = o.vel ?? 26, x0 = o.x ?? -540, larg = 2160 * esc;
  ctx.save(); ctx.globalAlpha *= o.alpha ?? .6;
  const off = ((T * vel) % larg + larg) % larg;
  for (let k = -1; k < 2; k++) ctx.drawImage(NEB, x0 - off + k * larg, y - 320 * esc, larg, 640 * esc);
  ctx.restore();
}
// poeira/partículas flutuando (coordenadas do mundo dentro do retângulo)
function poeira(T, x, y, w, h, o = {}) {
  ctx.save(); const n = o.n ?? 40, cor = o.cor || '210,220,255';
  for (let i = 0; i < n; i++) {
    const vx = (hash(i, 61) - .5) * (o.vx ?? 18), vy = -(o.sobe ?? 10) * (.4 + hash(i, 62));
    const px = x + ((hash(i, 63) * w + T * vx + Math.sin(T * .7 + i) * 14) % w + w) % w;
    const py = y + ((hash(i, 64) * h + T * vy) % h + h) % h;
    const a = (o.alpha ?? .5) * (.35 + .65 * (.5 + .5 * Math.sin(T * 2 + i * 1.7)));
    ctx.fillStyle = `rgba(${cor},${a})`; ctx.beginPath(); ctx.arc(px, py, (o.r ?? 3) * (.5 + hash(i, 65)), 0, 7); ctx.fill();
  }
  ctx.restore();
}
// cone de luz do poste virado pra baixo
function cone(x, y, h, a = 1, o = {}) {
  const t = o.topo ?? 40, b = o.base ?? h * .55;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha *= a;
  const g = ctx.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(255,214,140,.42)'); g.addColorStop(1, 'rgba(255,214,140,.04)');
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - t, y); ctx.lineTo(x + t, y); ctx.lineTo(x + b, y + h); ctx.lineTo(x - b, y + h); ctx.fill();
  ctx.fillStyle = 'rgba(255,214,140,.22)'; ctx.beginPath(); ctx.ellipse(x, y + h, b * 1.05, b * .16, 0, 0, 7); ctx.fill();
  brilho(x, y + 6, 80, .9, '255,226,160');
  ctx.restore();
}
// cortina grossa animada cobrindo [x, x+w] × [y, y+h]. ab: 0 fechada → 1 aberta (franzida no lado 'lado')
function cortina(T, x, y, w, h, ab, o = {}) {
  const n = o.dobras ?? 7, lado = o.lado ?? -1, vento = o.vento ?? 1, cor = o.cor || ['#5E3548', '#6B3E52'];
  const larg = w * (1 - ab * .82), x0 = lado < 0 ? x : x + w - larg;
  ctx.save();
  for (let i = 0; i < n; i++) {
    const a = x0 + larg * i / n, b = x0 + larg * (i + 1) / n;
    const sway = (yy, k) => Math.sin(T * 1.7 * (o.vel ?? 1) + i * .9 + yy * .004 + k) * 14 * vento * ((yy - y) / h) + (o.empurra ?? 0) * ((yy - y) / h) ** 1.5;
    ctx.beginPath(); ctx.moveTo(a, y);
    for (let s = 0; s <= 10; s++) { const yy = y + h * s / 10; ctx.lineTo(a + sway(yy, 0), yy); }
    for (let s = 10; s >= 0; s--) { const yy = y + h * s / 10; ctx.lineTo(b + sway(yy, .6) + (s === 10 ? 4 : 0), yy); }
    ctx.closePath();
    const g = ctx.createLinearGradient(a, 0, b, 0); g.addColorStop(0, cor[i % 2]); g.addColorStop(.5, escuro(cor[i % 2], 1.18)); g.addColorStop(1, escuro(cor[i % 2], .72));
    ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 3; ctx.stroke();
  }
  ctx.fillStyle = '#3A2E2A'; ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 4;
  ctx.fillRect(x - 20, y - 22, w + 40, 26); ctx.strokeRect(x - 20, y - 22, w + 40, 26);
  ctx.restore();
}
function escuro(hex, f) { const c = hex.replace('#', ''); const v = [0, 2, 4].map((i) => clamp(Math.round(parseInt(c.slice(i, i + 2), 16) * f), 0, 255)); return `rgb(${v.join(',')})`; }
// fios de voz: faixas de luz fria e ondulante que vão de a até b
function voz(T, ax, ay, bx, by, o = {}) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  const n = o.n ?? 3, dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L;
  for (let k = 0; k < n; k++) {
    const fase = T * (o.vel ?? 1.2) + k * .37;
    for (const [lw, al] of [[18, .08], [7, .22], [2.5, .7]]) {
      ctx.beginPath();
      for (let s = 0; s <= 40; s++) {
        const u = s / 40, onda = Math.sin(u * 9 - fase * 5 + k) * (o.amp ?? 50) * Math.sin(u * Math.PI);
        const px = ax + dx * u + nx * onda, py = ay + dy * u + ny * onda; s ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
      }
      const g = ctx.createLinearGradient(ax, ay, bx, by), m = ((fase * .5) % 1 + 1) % 1;
      g.addColorStop(0, 'rgba(200,220,255,0)'); g.addColorStop(clamp(m - .25), 'rgba(200,220,255,0)');
      g.addColorStop(m, `rgba(225,235,255,${al * (o.alpha ?? 1)})`); g.addColorStop(clamp(m + .25), 'rgba(200,220,255,0)'); g.addColorStop(1, 'rgba(200,220,255,0)');
      ctx.strokeStyle = g; ctx.lineWidth = lw; ctx.stroke();
    }
  }
  ctx.restore();
}
function ondaSom(T, t0, x, y, o = {}) {   // anel que se espalha (badalada, batida)
  const p = (T - t0) / (o.dur ?? 1.4); if (p < 0 || p > 1) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = `rgba(${o.cor || '230,220,190'},${(1 - p) * (o.alpha ?? .35)})`;
  ctx.lineWidth = (o.larg ?? 10) * (1 - p * .6); ctx.beginPath(); ctx.ellipse(x, y, (o.r ?? 600) * ease.out(p), (o.r ?? 600) * ease.out(p) * (o.achata ?? .6), 0, 0, 7); ctx.stroke(); ctx.restore();
}
// close: o personagem INTEIRO (corpo, pescoço, ombros), grande, com o rosto em (x, y) e a cabeça com altura hc.
// O corpo sai pela parte de baixo da tela. Gira em volta do rosto.
function close(src, x, y, hc, o = {}) {
  const T = o.T ?? TEMPO, sem = o.sem ?? 2; if (!src.includes('/')) src = P_(src);
  const a = (ANC[src] || {}).rosto || [300, 300, 310];
  let s = src; if (o.piscar !== false && piscando(T, sem)) { const f = fechadoDe(src); if (f) s = f; }
  const h = hc * 1100 / a[2], r = respiro(T, sem);
  desenha('personagens/' + s, x, y + Math.sin(T * 1.3 + sem) * hc * .006, { w: 600 * h / 1100, h, ax: a[0] / 600, ay: a[1] / 1100, rot: o.rot, flip: o.flip,
    filtro: o.filtro, blur: o.blur, alpha: o.alpha, sx: (o.sx ?? 1) / Math.sqrt(r), sy: (o.sy ?? 1) * (1 + (r - 1) * .5) });
}
function corvos(T, x, y, o = {}) {        // pássaros escuros cruzando o céu
  ctx.save(); ctx.strokeStyle = o.cor || 'rgba(14,12,26,.85)'; ctx.lineWidth = o.larg ?? 5; ctx.lineCap = 'round';
  for (let i = 0; i < (o.n ?? 5); i++) {
    const px = x + T * (o.vel ?? 120) + hash(i, 71) * 300 - i * 60, py = y + hash(i, 72) * 160 + Math.sin(T * 2 + i) * 10, s = (o.s ?? 22) * (.6 + hash(i, 73) * .6), b = Math.sin(T * 9 + i * 2) * .6;
    ctx.beginPath(); ctx.moveTo(px - s, py - s * b); ctx.quadraticCurveTo(px - s * .4, py - s * .2, px, py); ctx.quadraticCurveTo(px + s * .4, py - s * .2, px + s, py - s * b); ctx.stroke();
  }
  ctx.restore();
}
function tremer(T, t0, dur, px) { const [x, y] = tremida(T, t0, dur, px); return { sx: x, sy: y }; }

// ------------------------------------------------------------------ cidade, céu e torre
function ceuEntardecer(cam, noite = 0) {
  camera(cam, .35); desenha('cenarios/ep03/ceu-entardecer.svg', 540, -260, { w: 1300, ax: .5, ay: 0 });
  if (noite > 0) { semCamera(); tinta('#1A1C40', noite * .75, 'multiply'); tinta('#0E1024', noite * .25, 'source-over'); }
}
function cidadeCamadas(T, cam, chao, o = {}) {
  camera(cam, .6); desenha('cenarios/ep03/cidade-fundo.svg', 540 + (o.dx ?? 0) * .6, chao - 90, { w: 2900, ax: .5, ay: 1, filtro: 'brightness(0.8)' });
  neblina(T, chao - 260, { alpha: .55, vel: 14 });
  camera(cam, 1); desenha('cenarios/ep03/cidade-meio.svg', 540 + (o.dx ?? 0), chao, { w: o.larg ?? 3000, ax: .5, ay: 1, filtro: o.filtro ?? 'brightness(0.85)' });
  ctx.fillStyle = '#1B1D33'; ctx.fillRect(-3000, chao - 2, 7000, 3000);
}
const RELOGIO = [540, 960];       // centro do relógio na imagem da torre (1080×2260)
function torre(T, x, y, w, o = {}) {   // x,y = topo-centro da torre
  const k = w / 1080; desenha('cenarios/ep03/torre.svg', x, y, { w, ax: .5, ay: 0, filtro: o.filtro });
  const cx = x + (RELOGIO[0] - 540) * k, cy = y + RELOGIO[1] * k;
  if (o.relogio !== false) {
    const min = o.min ?? 0, hora = o.hora ?? 6;
    desenha('props/ep03/ponteiro-hora.svg', cx, cy, { w: 20 * k * 2, h: 120 * k * 2, ax: .5, ay: 220 / 240, rot: (hora % 12 + min / 60) * 30, filtro: o.filtro });
    desenha('props/ep03/ponteiro-minuto.svg', cx, cy, { w: 15 * k * 2, h: 150 * k * 2, ax: .5, ay: 300 / 320, rot: min * 6, filtro: o.filtro });
  }
  if (o.sino !== false) {   // sino no vão (pivô em 540, 400 da imagem)
    desenha('props/ep03/sino.svg', x, y + 400 * k, { w: 260 * k, ax: .5, ay: .04, rot: o.balanco || 0, filtro: o.filtro });
  }
  return { cx, cy, sx: x, sy: y + 520 * k, k };
}
// balanço do sino: cada badalada dá um empurrão que vai morrendo
function balanco(T, toques, amp = 22) {
  let r = 0; for (const t0 of toques) { const p = T - t0 + .25; if (p > 0) r += amp * Math.sin(p * 5.2) * Math.exp(-p * 1.1); } return r;
}
const TOQUES_1 = [0, 1, 2, 3, 4, 5].map((i) => I('f04') + .25 + i * .78);
const TOQUES_2 = [0, 1, 2, 3, 4, 5].map((i) => I('f14') + .3 + i * (I('f15') + .15 - I('f14') - .3) / 5);
const BATIDAS = [0, .42, .84].map((d) => Fm('f07') + .3 + d);

// ------------------------------------------------------------------ o céu de janelas
let GRADE = null, BRILHO = null;
function grade() {
  if (GRADE) return GRADE;
  GRADE = []; let y = -900;
  for (let r = 0; r < 34; r++) {
    const s0 = 300 * Math.pow(.86, r), gap = s0 * 2.25, n = Math.ceil(4200 / gap) | 1;
    for (let c = 0; c < n; c++) {
      const h1 = hash(r * 977 + c, 1), h2 = hash(r * 977 + c, 2), h3 = hash(r * 31 + c, 3), h4 = hash(r * 53 + c, 4), h5 = hash(r * 71 + c, 5);
      if (h4 < .12) continue;                                   // buracos: céu escuro entre as janelas
      const s = s0 * (.72 + h5 * .5);
      const x = 540 + (c - (n - 1) / 2) * gap + (r % 2) * gap * .5 + (h3 - .5) * gap * .55;
      const curva = Math.pow((x - 540) / 1600, 2) * s0 * 3;
      GRADE.push({ x, y: y + curva + (h4 - .5) * s0 * 1.1, s, r, h1, h2, h3, quente: h1 < .72, arco: h5 > .7 });
    }
    y += s0 * 1.85;
  }
  BRILHO = document.createElement('canvas'); BRILHO.width = BRILHO.height = 128; const g = BRILHO.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,214,150,.75)'); gr.addColorStop(.4, 'rgba(255,190,110,.25)'); gr.addColorStop(1, 'rgba(255,190,110,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return GRADE;
}
const HORIZONTE_GRADE = () => grade().reduce((m, w) => Math.max(m, w.y), 0);
// desenha a grade (mundo). o.acesa(w) → 0..1; o.pessoas 0..1; o.bater 0..1 (as silhuetas batem no vidro)
function janelasCeu(T, o = {}) {
  const G = grade(); const pes = o.pessoas ?? 0, bat = o.bater ?? 0;
  ctx.save();
  for (const w of G) {
    const a = o.acesa ? o.acesa(w) : 1; if (a <= .01) continue;
    const s = w.s, h = s * 1.32, tre = bat * (w.h3 < .8 ? 1 : 0) * Math.max(0, Math.sin(T * 14 + w.h2 * 40)) * s * .03;
    const x = w.x + tre, y = w.y;
    const cor = w.quente ? [255, 196 + w.h2 * 30 | 0, 120 + w.h3 * 40 | 0] : [200 + w.h2 * 30 | 0, 214, 255];
    const pisca = .86 + .14 * Math.sin(T * (1 + w.h3 * 2) + w.h1 * 20);
    if (s < 9) { ctx.fillStyle = `rgba(${cor},${a * pisca * .9})`; ctx.fillRect(x - s / 2, y - h / 2, s, h); continue; }
    ctx.globalAlpha = a;
    if (s > 16) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = a * .22 * pisca; ctx.drawImage(BRILHO, x - s * 1.1, y - s * 1.25, s * 2.2, s * 2.5); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = a; }
    const vidro = (m) => { ctx.beginPath(); if (w.arco && s > 20) { ctx.moveTo(x - s / 2 - m, y + h / 2 + m); ctx.lineTo(x - s / 2 - m, y - h / 2 + s / 2); ctx.arc(x, y - h / 2 + s / 2, s / 2 + m, Math.PI, 0); ctx.lineTo(x + s / 2 + m, y + h / 2 + m); ctx.closePath(); } else ctx.rect(x - s / 2 - m, y - h / 2 - m, s + 2 * m, h + 2 * m); };
    ctx.fillStyle = '#17152A'; vidro(s * .09); ctx.fill();
    const g = ctx.createLinearGradient(0, y - h / 2, 0, y + h / 2);
    g.addColorStop(0, `rgba(${cor},${.95 * pisca})`); g.addColorStop(1, `rgba(${cor.map((v) => v * .7 | 0)},${.95 * pisca})`);
    ctx.fillStyle = g; vidro(0); ctx.fill(); ctx.save(); vidro(0); ctx.clip();
    if (pes > 0 && w.h2 < .82 && s > 12) {   // silhueta de alguém atrás do vidro
      ctx.globalAlpha = a * pes * .85; ctx.fillStyle = '#1C1626';
      const bob = bat * Math.sin(T * 9 + w.h1 * 30) * s * .04, hx = x + (w.h3 - .5) * s * .3;
      ctx.beginPath(); ctx.arc(hx, y - h * .08 + bob, s * .2, 0, 7); ctx.fill();
      ctx.beginPath(); ctx.ellipse(hx, y + h * .5, s * .4, h * .34, 0, Math.PI, 0); ctx.fill();
      if (bat > 0 && s > 20) {   // mãos espalmadas no vidro
        for (const l of [-1, 1]) { const up = Math.max(0, Math.sin(T * 12 + w.h2 * 20 + l)) * s * .06; ctx.beginPath(); ctx.arc(hx + l * s * .3, y - h * .02 - up, s * .09, 0, 7); ctx.fill(); }
      }
      ctx.globalAlpha = a;
    }
    if (s > 26) { ctx.fillStyle = '#17152A'; ctx.fillRect(x - s * .04, y - h / 2, s * .08, h); ctx.fillRect(x - s / 2, y - s * .04, s, s * .08); }
    ctx.restore();
  }
  ctx.restore();
}
// janela grande do céu com alguém dentro (coordenadas do mundo, x,y = centro da moldura, w = largura da moldura)
function janelaGrande(T, x, y, w, dentro, o = {}) {
  const k = w / 460, gx = x - w / 2 + 60 * k, gy = y - 300 * k + 50 * k, gw = 340 * k, gh = 480 * k;
  ctx.save(); ctx.globalAlpha *= o.alpha ?? 1;
  luz(x, y, w * 1.1, .55 * (o.luz ?? 1));
  ctx.beginPath(); ctx.rect(gx, gy, gw, gh); ctx.clip();
  const g = ctx.createLinearGradient(0, gy, 0, gy + gh); g.addColorStop(0, o.fundo1 || '#FFE1A6'); g.addColorStop(1, o.fundo2 || '#E8A062');
  ctx.fillStyle = g; ctx.fillRect(gx, gy, gw, gh);
  if (dentro) dentro(gx, gy, gw, gh, k);
  ctx.globalCompositeOperation = 'lighter'; ctx.strokeStyle = 'rgba(255,255,255,.16)'; ctx.lineWidth = 18 * k;   // reflexo no vidro
  ctx.beginPath(); ctx.moveTo(gx + gw * .1, gy + gh * .9); ctx.lineTo(gx + gw * .5, gy + gh * .1); ctx.stroke();
  ctx.lineWidth = 8 * k; ctx.beginPath(); ctx.moveTo(gx + gw * .3, gy + gh * .95); ctx.lineTo(gx + gw * .7, gy + gh * .15); ctx.stroke();
  ctx.restore();
  ctx.save(); ctx.globalAlpha *= o.alpha ?? 1; desenha('props/ep03/janela-ceu.svg', x, y, { w, ax: .5, ay: .5, filtro: o.filtroMoldura }); ctx.restore();
  return { gx, gy, gw, gh, k };
}
// alguém dentro da janela: sprite inteiro posicionado pela cabeça (hx, hy) com cabeça de altura hc
function pessoaNaJanela(src, hx, hy, hc, o = {}) { close(src, hx, hy, hc * 1.05, o); }

// ------------------------------------------------------------------ rachaduras de luz
function gerarRachas(semente, x0, y0, n = 9, comp = 2600) {
  const R = []; let id = 0;
  const galho = (x, y, ang, len, t0, larg, nivel) => {
    const pts = [[x, y]]; let a = ang, L = 0; const myId = id++;
    while (L < len) {
      const passo = 30 + hash(myId * 101 + pts.length, semente) * 50; a += (hash(myId * 13 + pts.length, semente + 1) - .5) * .9;
      x += Math.cos(a) * passo; y += Math.sin(a) * passo; L += passo; pts.push([x, y]);
      if (nivel < 3 && hash(myId * 7 + pts.length, semente + 2) < .13) galho(x, y, a + (hash(myId, pts.length) < .5 ? -1 : 1) * (.6 + hash(pts.length, myId) * .6), len * .45, t0 + L / comp * .9, larg * .6, nivel + 1);
    }
    R.push({ pts, t0, len, larg });
  };
  for (let i = 0; i < n; i++) galho(x0, y0, i / n * 6.283 + hash(i, semente) * .5, comp * (.6 + hash(i, semente + 3) * .5), 0, 1, 0);
  return R;
}
function rachas(R, prog, o = {}) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (const g of R) {
    const p = clamp((prog - g.t0) / (g.len / 2600 * 1.2)); if (p <= 0) continue;
    const n = Math.max(2, Math.floor(g.pts.length * p));
    for (const [lw, cor] of [[46, 'rgba(150,200,255,.08)'], [20, 'rgba(190,225,255,.25)'], [8, 'rgba(230,245,255,.75)'], [3, 'rgba(255,255,255,1)']]) {
      ctx.beginPath(); ctx.moveTo(...g.pts[0]); for (let i = 1; i < n; i++) ctx.lineTo(...g.pts[i]);
      ctx.strokeStyle = cor; ctx.lineWidth = lw * g.larg * (o.larg ?? 1); ctx.stroke();
    }
  }
  ctx.restore();
}

// ================================================================== PLANOS
const L = [];
function plano(ini, fn, o = {}) { L.push({ ini, fn, ...o }); }

// 1 — A regra proibida: céu do entardecer pesado, a câmera desce até a cidade
plano(0, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: 1.02 + .04 * p, x: 540, y: lerp(560, 1700, p) };
  ceuEntardecer(cam, .15 * p);
  camera(cam, .35); corvos(T, -200, 980, { n: 6, vel: 140 });
  camera(cam, .55); ctx.save(); ctx.globalAlpha = .05 + .04 * Math.sin(T * 2); ctx.fillStyle = '#FFE0A0';   // brilhos estranhos atrás das nuvens (quase nada)
  for (let i = 0; i < 9; i++) ctx.fillRect(160 + hash(i, 91) * 760, 300 + hash(i, 92) * 900, 14, 18); ctx.restore();
  cidadeCamadas(T, cam, 2500, { dx: -60 * p });
  camera(cam, 1.2); neblina(T, 2420, { alpha: .7, vel: 30, esc: 1.3 });
  camera(cam); const a = andar(t, .2, 1.7, 120, 600, { quique: 10, incl: 2, ease: ease.out });
  const olha = t > 1.8 && t < 2.45, src = olha ? 'lucas-parado-cima' : t >= 2.45 ? 'lucas-parado-preocupado' : 'lucas-parado-lado';
  luz(a.x, 2050, 500, .35, '255,190,130');
  pers(P_(src), a.x, 2560 + a.dy, 1150, { filtro: LU, sem: 1, rot: a.rot, flip: t < 1.8 });
  semCamera(); sombraBorda(.7);
});
// 2 — relógio da torre chegando às seis
plano(I('f01') + 2.5, (t, d, T) => {
  const p = seg(t, 0, d), virada = d * .55, mm = 59 + (t < virada ? 0 : clamp(boing(t, virada, .35, 0, 1.12, 1)));
  const cam = { z: lerp(1.35, 1.6, ease.out(p)), x: 540, y: lerp(980, 930, p), ...tremer(T, I('f01') + 2.5 + virada, .25, 6) };
  ceuEntardecer({ z: 1, y: 1700 }, .2 + .5 * seg(t, virada, d));
  camera(cam); torre(T, 540, 0, 1080, { min: mm % 60, hora: 5 + Math.floor(mm / 60), filtro: PENUMBRA, balanco: Math.sin(T * 2) * 1.5 });
  camera(cam, 1.3); corvos(T * .8, 200, 700, { n: 3, vel: -160, s: 30 });
  semCamera(); tinta('#1A1C40', .35 * seg(t, virada, d)); sombraBorda(.75);
});
// 3 — cortinas grossas se fechando, uma janela depois da outra
const JAN_F = [[90, 250], [590, 250], [90, 1050], [590, 1050]];
plano(I('f02') - .1, (t, d, T) => {
  const cam = { z: lerp(1.08, 1.0, ease.out(seg(t, 0, d))), x: lerp(560, 520, seg(t, 0, d)), y: 960 };
  camera(cam); desenha('cenarios/ep03/fachadas.svg', 540, 960, { w: 1080 * 1.12, ax: .5, ay: .5, filtro: PENUMBRA });
  const k = 1.12, X = (x) => 540 + (x - 540) * k, Y = (y) => 960 + (y - 960) * k;
  JAN_F.forEach(([x, y], i) => {
    const gx = X(x), gy = Y(y), gw = 400 * k, gh = 580 * k, fecha = ease.inOut(seg(t, .15 + i * .5, .85 + i * .5));
    const g = ctx.createLinearGradient(0, gy, 0, gy + gh); g.addColorStop(0, '#FFD08A'); g.addColorStop(1, '#D98A4E');
    ctx.fillStyle = g; ctx.fillRect(gx, gy, gw, gh);
    ctx.save(); ctx.beginPath(); ctx.rect(gx, gy, gw, gh); ctx.clip();
    ctx.fillStyle = 'rgba(40,24,30,.75)'; const sx = gx + gw * (.3 + .4 * hash(i, 5)); ctx.beginPath(); ctx.arc(sx, gy + gh * .45, 60, 0, 7); ctx.fill();
    ctx.beginPath(); ctx.ellipse(sx, gy + gh * .95, 120, 200, 0, Math.PI, 0); ctx.fill();
    for (const l of [-1, 1]) cortina(T, l < 0 ? gx : gx + gw / 2, gy + 10, gw / 2, gh, 1 - fecha, { lado: l, dobras: 4, vento: .3, cor: [['#5E3548', '#6B3E52'], ['#3F3A66', '#4E4570'], ['#4A3E30', '#5A4A3A'], ['#3F5560', '#4A6470']][i] });
    if (fecha > .05 && fecha < .97) {   // a mão de quem puxa
      ctx.fillStyle = 'rgba(30,20,26,.9)'; const hx = gx + gw / 2 - (1 - fecha) * gw * .41; ctx.beginPath(); ctx.arc(hx, gy + gh * .42, 24, 0, 7); ctx.fill();
      ctx.beginPath(); ctx.arc(gx + gw - (hx - gx), gy + gh * .42, 24, 0, 7); ctx.fill();
    }
    ctx.restore();
    ctx.fillStyle = '#5A5482'; ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 4;
    ctx.fillRect(gx + gw / 2 - 9, gy, 18, gh); ctx.fillRect(gx, gy + gh / 2 - 9, gw, 18);
    if (fecha > .97) luz(gx + gw / 2, gy + gh / 2, 120, .25);
  });
  semCamera(); tinta('#1A1C40', .3);
  camera(cam); pers(P_('lucas-costas'), 760 + Math.sin(T * .9) * 8, 2480, 1500, { filtro: LU, sem: 2, piscar: false, rot: Math.sin(T * 1.1) * 1.2 });
  semCamera(); sombraBorda(.8);
}, { entrada: 'fundir' });
// 4 — os postes virados para baixo
plano(I('f03') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(1.35, 1.0, p), x: lerp(600, 560, p), y: lerp(720, 1080, p) };
  grad('#0B0C1E', '#1C1F45');
  camera(cam, .5); desenha('cenarios/ep03/rua.svg', 540, 1000, { w: 1300, ax: .5, ay: .5, filtro: 'brightness(0.55)', blur: 4 });
  for (const [x, y, k, a] of [[860, 760, .45, .5], [980, 840, .3, .35]]) { desenha('props/ep03/poste-baixo.svg', x, y, { w: 420 * k, ax: 0, ay: 0, filtro: 'brightness(0.5)', blur: 3 }); cone(x + 300 * k, y + 282 * k, 1000 * k, a, { topo: 20, base: 280 * k }); }
  camera(cam); desenha('props/ep03/poste-baixo.svg', 200, 300, { w: 546, ax: 0, ay: 0, filtro: PENUMBRA });
  cone(590, 668, 1250, .95 + .05 * Math.sin(T * 30) * (hash(Math.floor(T * 8), 3) < .15 ? 1 : 0), { topo: 50, base: 470 });
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) { const a = T * (2 + hash(i, 81) * 2) + i, r = 40 + hash(i, 82) * 120; estrela(590 + Math.cos(a) * r, 760 + Math.sin(a * 1.3) * r * .5, 5, 'rgba(255,236,190,.8)'); }
  ctx.restore();
  neblina(T, 1880, { alpha: .6, vel: 20 });
  pers(P_(t < (d * .55) ? 'lucas-parado-cima' : 'lucas-parado-medo-lado'), 610, 1930, 980, { filtro: LU, sem: 3 });
  luz(600, 1500, 380, .3, '255,214,140');
  semCamera(); sombraBorda(.85);
});
// 5 — o sino tocando seis vezes
plano(I('f04') - .1, (t, d, T) => {
  const cam = { z: lerp(2.0, 2.25, seg(t, 0, d)), x: 540, y: 560, rot: -2 + seg(t, 0, d) * 2 };
  const ult = TOQUES_1.filter((x) => x <= T).pop() ?? -9; Object.assign(cam, tremer(T, ult, .18, 5));
  ceuEntardecer({ z: 1, y: 1600 }, .75);
  camera(cam); const tr = torre(T, 540, 0, 1080, { filtro: NOITE, balanco: balanco(T, TOQUES_1), min: 0, hora: 6 });
  for (const t0 of TOQUES_1) { ondaSom(T, t0, 540, 520, { r: 700, alpha: .3 }); particulas(T, t0, 540, 400, { n: 10, vel: 160, grav: 600, dur: 1.2, r: 6, cores: ['#B8AE98', '#8A8270'], sem: Math.round(t0 * 10) }); }
  luz(540, 640, 160, .15);
  semCamera(); sombraBorda(.8);
});
// 6 — todo mundo entrando em casa, de cabeça baixa; as portas se fecham
const ENTRAM = [['figurantes/figurante-01.svg', 120, 300, .0], ['figurantes/figurante-03.svg', 1000, 720, .35], ['figurantes/figurante-08.svg', 180, 980, .7], ['figurantes/figurante-06.svg', 1200, 1250, 1.0]];
plano(tPal('f04', 7), (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: 1.02, x: lerp(560, 760, ease.inOut(p)), y: 960 };
  grad('#151634', '#2A2550', '#3A2E5E');
  camera(cam, .5); desenha('cenarios/ep03/cidade-fundo.svg', 640, 1300, { w: 2600, ax: .5, ay: 1, filtro: 'brightness(0.7)' });
  camera(cam); desenha('cenarios/ep03/cidade-meio.svg', 700, 1600, { w: 2400, ax: .5, ay: 1, filtro: 'brightness(0.75)' });
  ctx.fillStyle = '#20223A'; ctx.fillRect(-800, 1598, 3000, 600);
  ENTRAM.forEach(([src, x0, porta, atraso], i) => {   // cada um anda até a sua porta e some lá dentro
    const t0 = atraso, t1 = atraso + 1.1, a = andar(t, t0, t1, x0, porta, { quique: 6, incl: 1.5 });
    const fecha = seg(t, t1 + .05, t1 + .35), aberta = seg(t, t1 - .5, t1 - .2) * (1 - fecha);
    ctx.fillStyle = `rgba(255,200,120,${.9 * aberta})`; ctx.fillRect(porta - 45, 1440, 90, 160);
    luz(porta, 1520, 220, aberta * .8);
    ctx.fillStyle = '#2A2238'; ctx.fillRect(porta - 45 + 90 * aberta * .9, 1440, 90 * (1 - aberta * .9), 160); ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 5; ctx.strokeRect(porta - 45, 1440, 90, 160);
    if (t < t1 + .05) pers(src, a.x, 1640 + a.dy, 760, { flip: porta < x0, rot: a.rot + 6, filtro: CONTRA, alpha: 1 - seg(t, t1 - .1, t1 + .05), sem: i });
  });
  neblina(T, 1580, { alpha: .5, vel: 22 }); semCamera(); tinta('#1A1C40', .25);
  camera(cam); const vira = t > d * .5;
  pers(P_(vira ? 'lucas-parado-medo-lado' : 'lucas-parado-lado'), 640, 2010, 1080, { filtro: LU, sem: 4, flip: !vira });
  semCamera(); sombraBorda(.8);
});
// 7 — o aviso do pai: a sala com o abajur
plano(I('f05') - .15, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: lerp(1.06, 1.18, ease.out(p)), x: 580, y: 1080 };
  camera(cam, .7); desenha('cenarios/ep03/sala.svg', 540, 960, { w: 1180, ax: .5, ay: .5, filtro: 'brightness(0.62) saturate(0.85)' });
  luz(205 * 1180 / 1080 - 50, 965, 340, .55 + .03 * Math.sin(T * 7));
  luz(300, 1100, 500, .18);
  camera(cam); pers(P_('pai-parado-preocupado'), 400, 1860, 1450, { filtro: PENUMBRA, sem: 3 });
  pers(P_(t > d * .6 ? 'lucas-parado-preocupado' : 'lucas-parado-lado'), 790, 1880, 1450, { filtro: LU, sem: 5, flip: true });
  semCamera(); sombraBorda(.7);
});
// 8 — close no pai: os olhos escapam pro teto e voltam
plano(tPal('f05', 5) - .1, (t, d, T) => {
  const cima = T >= tPal('f05', 6) - .05 && T < tPal('f05', 6) + .9;
  const cam = { z: lerp(1.0, 1.08, seg(t, 0, d)), x: 540, y: 960, rot: lerp(-1, 1, seg(t, 0, d)) };
  camera(cam, .4); desenha('cenarios/ep03/sala.svg', 400, 900, { w: 1700, ax: .5, ay: .5, filtro: 'brightness(0.5)', blur: 14 });
  luz(200, 900, 600, .4);
  semCamera(); tinta('#1A1C40', .15);
  camera(cam); close(cima ? 'pai-parado-preocupado-cima' : 'pai-parado-preocupado', 560, 880, 520, { filtro: PENUMBRA, sem: 4, rot: cima ? -3 : 0 });
  semCamera(); sombraBorda(.8);
});
// 9 — "Eu nunca questionei": o Lucas abaixa a cabeça
plano(I('f06') - .1, (t, d, T) => {
  const acena = Math.max(0, Math.sin(seg(t, .15, 1.2) * Math.PI * 2)) * 30;
  const cam = { z: lerp(1.1, 1.0, ease.out(seg(t, 0, d))), x: 540, y: 960 };
  camera(cam, .4); desenha('cenarios/ep03/sala.svg', 700, 900, { w: 1700, ax: .5, ay: .5, filtro: 'brightness(0.45)', blur: 14 });
  camera(cam); close('lucas-parado-preocupado', 540, 900 + acena, 560, { filtro: LU, sem: 6, rot: acena * .1 });
  semCamera(); sombraBorda(.85);
}, { saida: 'preto' });
// 10 — quarto escuro; três batidas no vidro
const quartoLaFora = (T, cam, k = 1) => {
  grad('#05060E', '#11132C'); camera(cam, .3);
  desenha('cenarios/ep03/cidade-fundo.svg', 760, 1200, { w: 1800 * k, ax: .5, ay: 1, filtro: 'brightness(0.55)' });
  neblina(T, 1100, { alpha: .5, vel: 16, esc: .8 });
};
plano(I('f07') - .25, (t, d, T) => {
  const acorda = T >= BATIDAS[0] + .05, ult = BATIDAS.filter((b) => b <= T).pop() ?? -9;
  const cam = { z: lerp(1.0, 1.1, ease.inOut(seg(t, 0, d))), x: lerp(540, 640, seg(t, 0, d)), y: 980, ...tremer(T, ult, .16, 4) };
  quartoLaFora(T, cam);
  camera(cam); desenha('cenarios/ep03/quarto.svg', 540, 960, { w: 1080, ax: .5, ay: .5, filtro: 'brightness(0.75)' });
  const vib = BATIDAS.reduce((s, b) => s + (T > b && T < b + .25 ? Math.sin((T - b) * 120) * 4 * (1 - (T - b) / .25) : 0), 0);
  ctx.save(); ctx.translate(vib, 0); ctx.strokeStyle = 'rgba(200,215,255,.25)'; ctx.lineWidth = 6; ctx.strokeRect(600, 360, 360, 620); ctx.restore();
  for (const b of BATIDAS) ondaSom(T, b, 780, 560, { r: 260, dur: .7, alpha: .35, achata: 1, cor: '200,215,255', larg: 6 });
  cortina(T, 560, 330, 230, 700, .2, { lado: -1, dobras: 4, vento: .8, cor: ['#3F3A66', '#4E4570'] });
  cortina(T + 1, 790, 330, 230, 700, .2, { lado: 1, dobras: 4, vento: .8, cor: ['#3F3A66', '#4E4570'] });
  const CK = 1.45, cx0 = -60, cy0 = 1060;
  semCamera(); tinta('#141634', .3); camera(cam);
  desenha('props/ep03/cama.svg', cx0, cy0, { w: 1080 * CK, ax: 0, ay: 0, filtro: 'brightness(0.8) saturate(0.9)' });
  const lev = ease.out(seg(T, BATIDAS[2] + .2, BATIDAS[2] + .8));
  close(acorda ? 'lucas-parado-surpreso-lado' : 'lucas-parado-dormindo', cx0 + 230 * CK, cy0 + 200 * CK - lev * 70, 300, { rot: -80 + lev * 28, filtro: LU, piscar: acorda, sem: 7 });
  desenha('props/ep03/cobertor.svg', cx0, cy0, { w: 1080 * CK, ax: 0, ay: 0, filtro: 'brightness(0.8) saturate(0.9)' });
  luz(780, 600, 500, .18, '200,215,255');
  semCamera(); sombraBorda(.85);
}, { entrada: 'preto' });
// 11 — o prédio: a janela dele fica no terceiro andar
plano(I('f08') - .15, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(1.45, .92, p), x: 540, y: lerp(720, 2150, p) };
  grad('#05060E', '#14163A');
  camera(cam, .5); desenha('cenarios/ep03/cidade-fundo.svg', 540, 2700, { w: 3000, ax: .5, ay: 1, filtro: 'brightness(0.5)' });
  camera(cam); desenha('cenarios/ep03/predio.svg', 540, 0, { w: 1080, ax: .5, ay: 0, filtro: 'brightness(0.62) saturate(0.85)' });
  ctx.fillStyle = '#0C0D1C'; ctx.fillRect(390, 510, 300, 380);
  cortina(T, 390, 512, 150, 376, .1, { lado: -1, dobras: 3, vento: .4, cor: ['#3F3A66', '#4E4570'] }); cortina(T, 540, 512, 150, 376, .1, { lado: 1, dobras: 3, vento: .4, cor: ['#3F3A66', '#4E4570'] });
  ctx.fillStyle = '#5A5482'; ctx.fillRect(531, 510, 18, 380);
  ctx.fillStyle = '#16122A'; ctx.fillRect(450, 2450, 180, 370);
  for (const x of [-120, 1180]) { desenha('props/ep03/poste-baixo.svg', x, 1300, { w: 420 * 1.1, ax: x < 0 ? 0 : 1, ay: 0, flip: x > 0, filtro: 'brightness(0.5)' }); }
  cone(-120 + 330, 1300 + 310, 1250, .8, { base: 380 }); cone(1180 - 330, 1610, 1250, .8, { base: 380 });
  neblina(T, 2800, { alpha: .85, vel: 24, esc: 1.4 }); neblina(T + 40, 2500, { alpha: .4, vel: 12 });
  semCamera(); tinta('#141634', .2); sombraBorda(.8);
});
// 12 — a mão abre a cortina: não há ninguém
const janelaPerto = (T, cam, o = {}) => {
  grad('#04050C', '#0E1028');
  camera(cam, .4); desenha('cenarios/ep03/cidade-fundo.svg', 540, 1500, { w: 2400, ax: .5, ay: 1, filtro: 'brightness(0.5)', blur: 2 });
  if (o.torre) { const tr = torre(T, 560, 470, 340, { filtro: 'brightness(0.45)', relogio: false, balanco: o.balanco }); o.torre(tr); }
  neblina(T, 1380, { alpha: .7, vel: 18, esc: 1.1 }); poeira(T, 140, 260, 800, 1280, { n: 25, alpha: .25, sobe: 6 });
  camera(cam); desenha('cenarios/ep03/janela-perto.svg', 540, 960, { w: 1080, ax: .5, ay: .5, filtro: 'brightness(0.72)' });
};
plano(I('f09') - .1, (t, d, T) => {
  const abre = ease.inOut(seg(t, .25, 1.5)), cam = { z: lerp(1.08, 1.0, ease.out(seg(t, 0, d))), x: 540, y: 960 };
  janelaPerto(T, cam);
  cortina(T, 110, 240, 860, 1340, abre, { lado: -1, dobras: 8, vento: .5, cor: ['#3F3A66', '#4E4570'] });
  const mx = 110 + 860 * (1 - abre * .82) - 40;
  desenha('props/ep03/mao-menino.svg', mx + 140, 1250 + Math.sin(T * 3) * 6, { w: 420, ax: .7, ay: .55, rot: -10, flip: true, filtro: LU, alpha: seg(t, 0, .25) });
  semCamera(); sombraBorda(.85);
});
// 13 — o papel grudado no vidro (aproximação lenta)
const BILHETE = { x: 540, y: 1000, w: 460, rot: -4 };
const LINHAS = [['Amanhã,'], ['não', 'deixe', 'sua', 'mãe'], ['olhar', 'para', 'cima.']];
function textoBilhete(T, ate = 99, o = {}) {   // escreve as palavras do bilhete (ate = quantas, com a última se escrevendo)
  ctx.save(); ctx.font = `${o.tam ?? 64}px "Patrick Hand"`; ctx.textBaseline = 'middle'; ctx.fillStyle = o.cor || '#2A2236';
  let k = 0; LINHAS.forEach((linha, li) => {
    const txt = linha.join(' '); let x = -ctx.measureText(txt).width / 2; const y = (li - 1) * (o.tam ?? 64) * 1.15;
    for (const w of linha) {
      const ww = ctx.measureText(w).width, f = clamp(ate - k);
      if (f > 0) { ctx.save(); ctx.beginPath(); ctx.rect(x - 4, y - 60, (ww + 8) * f, 120); ctx.clip(); ctx.fillText(w, x, y + Math.sin(k * 3) * 2); ctx.restore(); }
      x += ww + ctx.measureText(' ').width; k++;
    }
  });
  ctx.restore();
}
function bilhete(T, ate, o = {}) {
  const b = BILHETE, vento = Math.sin(T * 2.3) * 1.2 + Math.sin(T * 5.1) * .5;
  ctx.save(); ctx.translate(b.x, b.y); ctx.rotate((b.rot + vento * .4) * Math.PI / 180);
  desenha('props/ep03/bilhete.svg', 0, 0, { w: b.w, ax: .5, ay: .5, filtro: o.filtro ?? 'brightness(0.78)', sy: 1 + vento * .004 });
  ctx.scale(b.w / 600, b.w / 600); textoBilhete(T, ate, { tam: 56 }); ctx.restore();
}
plano(I('f10') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(1.0, 1.9, p), x: lerp(540, BILHETE.x, p), y: lerp(960, BILHETE.y, p) };
  janelaPerto(T, cam);
  camera(cam); bilhete(T, 9); luz(BILHETE.x, BILHETE.y, 380, .12, '200,215,255');
  semCamera(); tinta('#141634', .2); sombraBorda(.85);
});
// 14 — a frase se escrevendo no papel, no ritmo da fala (sem legenda: o bilhete é a legenda)
plano(I('f12') - .1, (t, d, T) => {
  const ws = palavrasDe(TXT.f12); let ate = 0;
  ws.forEach((w, i) => { const a = tPal('f12', i), b = i + 1 < ws.length ? tPal('f12', i + 1) : Fm('f12'); ate += clamp((T - a) / Math.max(.15, (b - a) * .8)); });
  const cam = { z: lerp(2.2, 2.38, seg(t, 0, d)), x: BILHETE.x + lerp(-12, 12, seg(t, 0, d)), y: BILHETE.y + 10 };
  janelaPerto(T, cam);
  camera(cam); bilhete(T, ate, { filtro: 'brightness(0.85)' });
  semCamera(); tinta('#141634', .15); sombraBorda(.9);
}, { semLegenda: true });
// 15 — o espanto
plano(Fm('f12') + .45, (t, d, T) => {
  const cam = { z: boing(t, 0, .3, 1.0, 1.32, 1.25), x: 540, y: 940, ...tremer(T, I('f12') + 0, 0, 0), ...tremer(T, Fm('f12') + .45, .22, 7) };
  janelaPerto(T, { z: 1.6, x: 540, y: 900 });
  semCamera(); tinta('#0A0B1C', .45);
  camera(cam); close('lucas-parado-surpreso', 540, 880, 560, { filtro: LU, sem: 9 });
  luz(540, 760, 500, .12, '200,215,255'); semCamera(); sombraBorda(.9);
});
// 16 — a lembrança da mãe: luz quente, grão de filme; se desfaz em poeira
plano(I('f13') - .1, (t, d, T) => {
  const p = seg(t, 0, d), some = seg(t, d - 1.3, d), jx = (hash(Math.floor(T * 12), 4) - .5) * 4, jy = (hash(Math.floor(T * 12), 5) - .5) * 4;
  const cam = { z: lerp(1.12, 1.2, p), x: 540 + jx, y: 1000 + jy };
  camera(cam, .5); desenha('cenarios/cozinha-dona-cida-sem-mesa.svg', 540, 960, { w: 1300, ax: .5, ay: .5, filtro: QUENTE, blur: 10 });
  luz(820, 500, 700, .7, '255,190,120');
  camera(cam); pers(P_('mae-acenando-alegre'), 400, 1900, 1550, { filtro: QUENTE, sem: 11, alpha: 1 - some * .9 });
  pers(P_('lucas-parado-feliz'), 790, 1930, 1550, { filtro: QUENTE, sem: 12, flip: true, alpha: 1 - some * .9, dy: -Math.abs(Math.sin(T * 4)) * 12 });
  semCamera();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';       // vazamento de luz
  brilho(1000 + Math.sin(T * .8) * 80, 300, 700, .45, '255,140,80'); brilho(60, 1600 + Math.sin(T) * 60, 600, .3, '255,170,120'); ctx.restore();
  tinta('#F2C79A', .12, 'overlay'); tinta('#B07850', .22, 'multiply');
  if (some > 0) { tinta('#20223A', some * .8, 'multiply'); ctx.save(); camera(cam); poeira(T * 3, 240, 500, 600, 1300, { n: 120, alpha: some * .9, cor: '255,210,160', sobe: 120, r: 4 }); ctx.restore(); }
  vinheta(.85, '40,20,10');
}, { saida: 'preto' });
// 17 — na noite seguinte, esperando o sino; seis badaladas lá longe
plano(I('f14') - .2, (t, d, T) => {
  const cam = { z: lerp(1.0, 1.12, ease.inOut(seg(t, 0, d))), x: 600, y: 900 };
  let sx = 0, sy = 0;
  janelaPerto(T, cam, { balanco: balanco(T, TOQUES_2, 26), torre: (tr) => { sx = tr.sx; sy = tr.sy; for (const t0 of TOQUES_2) ondaSom(T, t0, tr.sx, tr.sy - 40, { r: 900, alpha: .28, dur: 1.8 }); } });
  cortina(T, 110, 240, 220, 1340, 0, { lado: -1, dobras: 3, vento: .4, cor: ['#3F3A66', '#4E4570'] });
  cortina(T, 750, 240, 220, 1340, 0, { lado: 1, dobras: 3, vento: .4, cor: ['#3F3A66', '#4E4570'] });
  semCamera(); tinta('#141634', .2);
  camera(cam); pers(P_('lucas-costas'), 300, 2350, 1500, { filtro: LU, sem: 12, piscar: false, rot: Math.sin(T * .9) * 1 });
  semCamera(); sombraBorda(.85);
}, { entrada: 'preto' });
// 18 — "ouvi uma voz vindo da rua": ele vira o rosto
plano(tPal('f15', 5) - .1, (t, d, T) => {
  const vira = t > .35, cam = { z: lerp(1.0, 1.1, seg(t, 0, d)), x: 540, y: 960 };
  janelaPerto(T, { z: 1.8, x: 700, y: 1100 });
  semCamera(); ctx.filter = 'blur(10px)'; ctx.drawImage(ctx.canvas, 0, 0); ctx.filter = 'none'; tinta('#0A0B1C', .4);
  camera(cam); voz(T, 1200, 1500, 600, 900, { alpha: seg(t, .2, 1), amp: 60 });
  close(vira ? 'lucas-parado-surpreso-lado' : 'lucas-parado-neutro', 500, 880, 540, { filtro: LU, sem: 13, rot: vira ? 4 : 0 });
  semCamera(); sombraBorda(.85);
});
// 19 — "Era ela."
plano(I('f16') - .1, (t, d, T) => {
  const cam = { z: lerp(1.9, 2.15, seg(t, 0, d)), x: 520, y: 980 };
  grad('#06070F', '#121430');
  camera(cam); close('lucas-parado-surpreso', 540, 960, 290, { filtro: LU, sem: 14 });
  const tremeLuz = .5 + .5 * Math.sin(T * 6) * Math.sin(T * 2.3);
  luz(800, 900, 600, .25 + .15 * tremeLuz, '255,200,150');
  semCamera(); sombraBorda(.9);
});
// 20 — "Chamando meu nome": a cortina sopra pra dentro e a voz entra pela janela
plano(I('f17') - .1, (t, d, T) => {
  const cam = { z: lerp(1.1, 1.2, seg(t, 0, d)), x: 540, y: 1000 };
  janelaPerto(T, cam);
  voz(T, 540, 1700, 540, 500, { alpha: 1, amp: 120, n: 4 }); voz(T + 1, 200, 1600, 800, 300, { alpha: .6, amp: 80 });
  cortina(T * 1.6, 110, 240, 260, 1340, 0, { lado: -1, dobras: 3, vento: 2.2, empurra: 90, cor: ['#3F3A66', '#4E4570'] });
  cortina(T * 1.6 + 2, 710, 240, 260, 1340, 0, { lado: 1, dobras: 3, vento: 2.2, empurra: -90, cor: ['#3F3A66', '#4E4570'] });
  semCamera(); tinta('#141634', .2); sombraBorda(.85);
}, { saida: 'whip-baixo' });
// 21 — descendo as escadas correndo
plano(I('f18') - .1, (t, d, T) => {
  const p = seg(t, 0, d), y = lerp(700, 1900, p), cam = { z: 1.15, x: 520, y, rot: -4 };
  camera(cam); desenha('cenarios/ep03/escada.svg', 540, 0, { w: 1080, ax: .5, ay: 0, filtro: 'brightness(0.62)' });
  luz(900, y - 600, 400, .15, '200,215,255');
  const bob = -Math.abs(Math.sin(t * 9)) * 26;
  semCamera(); tinta('#141634', .2); camera(cam);
  pers(P_('lucas-correndo'), 440 + p * 230 + Math.sin(t * 9) * 8, y + 380 + bob, 1050, { filtro: LU, sem: 15, rot: Math.sin(t * 9) * 4 + 6, piscar: false });
  semCamera(); linhasMovimento(0, 0, W, H, T, { cor: 'rgba(200,210,255,.18)', vel: 4, n: 8, comp: 160, larg: 6 });
  sombraBorda(.85);
}, { entrada: 'whip-baixo' });
// 22 — as casas fechadas (travelling pela fileira de casas)
plano(I('f19') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: 1.0, x: lerp(300, 900, p), y: 1080 };
  grad('#05060E', '#0E1028');
  camera(cam, .6); desenha('cenarios/ep03/cidade-fundo.svg', 540, 1250, { w: 3600, ax: .5, ay: 1, filtro: 'brightness(0.45)' });
  camera(cam); desenha('cenarios/ep03/cidade-meio.svg', 600, 1700, { w: 4200, ax: .5, ay: 1, filtro: 'brightness(0.62)' });
  ctx.fillStyle = '#181A30'; ctx.fillRect(-2000, 1696, 5000, 800);
  for (const x of [-200, 700, 1600]) { desenha('props/ep03/poste-baixo.svg', x, 520, { w: 420 * .85, ax: 0, ay: 0, filtro: 'brightness(0.5)' }); cone(x + 300 * .85, 520 + 282 * .85, 1000, .8, { base: 300 }); }
  semCamera(); tinta('#141634', .2);
  camera(cam); const bob = -Math.abs(Math.sin(t * 8)) * 22;
  pers(P_('lucas-correndo'), lerp(80, 1120, p), 1790 + bob, 900, { filtro: LU, sem: 22, rot: Math.sin(t * 8) * 3 + 5, piscar: false });
  camera(cam, 1.4); neblina(T, 1700, { alpha: .7, vel: 30, esc: 1.3 });
  semCamera(); sombraBorda(.85);
}, { entrada: 'fundir' });
// 23 — a rua vazia; ele sozinho no meio
plano(I('f20') - .1, (t, d, T) => {
  const cam = { z: lerp(1.0, 1.12, ease.inOut(seg(t, 0, d))), x: 540, y: 1150 };
  grad('#04050C', '#0C0E24');
  camera(cam); desenha('cenarios/ep03/rua.svg', 540, 960, { w: 1080, ax: .5, ay: .5, filtro: 'brightness(0.6)' });
  for (const [x, y, k, l] of [[60, 640, .55, 1], [1020, 640, .55, -1], [300, 860, .25, 1], [780, 860, .25, -1]]) {
    desenha('props/ep03/poste-baixo.svg', x, y, { w: 420 * k, ax: l > 0 ? 0 : 1, ay: 0, flip: l < 0, filtro: 'brightness(0.5)' });
    cone(x + l * 300 * k, y + 282 * k, (1500 - y) * 1.1, .75, { base: 300 * k + 60, topo: 30 * k });
  }
  neblina(T, 1200, { alpha: .7, vel: 18 });
  semCamera(); tinta('#141634', .2); camera(cam);
  luz(540, 1380, 300, .35, '255,214,140');
  pers(P_(t % 2.2 < 1.1 ? 'lucas-parado-medo-lado' : 'lucas-parado-surpreso-lado'), 540, 1580, 640, { filtro: LU, sem: 16, flip: t % 2.2 >= 1.1 });
  neblina(T + 30, 1640, { alpha: .6, vel: 34, esc: 1.2 });
  semCamera(); sombraBorda(.9);
});
// 24 — "Mas a voz continuava": ele anda devagar, a voz rodeando
plano(I('f21') - .1, (t, d, T) => {
  const cam = { z: 1.0, x: 540, y: 960 };
  camera(cam, .5); grad('#04050C', '#0C0E24'); desenha('cenarios/ep03/rua.svg', 540, 960, { w: 1500, ax: .5, ay: .5, filtro: 'brightness(0.5)', blur: 8 });
  neblina(T, 1300, { alpha: .7 });
  camera(cam); const bob = -Math.abs(Math.sin(t * 3.4)) * 10;
  pers(P_('lucas-parado-surpreso-lado'), 540 + Math.sin(t * 1.7) * 10, 2500 + bob - t * 30, 2300, { filtro: LU, sem: 17, rot: Math.sin(t * 3.4) * 1.5 });
  voz(T, -100, 200, 1180, 900, { alpha: .8, amp: 90 }); voz(T + 2, 1200, 300, 100, 600, { alpha: .5, amp: 60 });
  semCamera(); sombraBorda(.9);
});
// 25 — "Vinha de cima": luz fria caindo no rosto
plano(I('f22') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: lerp(1.0, 1.1, p), x: 540, y: 1000 };
  grad('#04050C', '#0C0E24');
  camera(cam); close('lucas-parado-medo-cima', 540, 960, 580, { filtro: LU, sem: 18 });
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(0, 200, 0, 1300);
  g.addColorStop(0, `rgba(190,210,255,${.35 * p})`); g.addColorStop(1, 'rgba(190,210,255,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 1400); ctx.restore();
  poeira(T, 0, 0, 1080, 1200, { n: 30, alpha: .3 * p, sobe: -30 });
  semCamera(); sombraBorda(.9);
});
// 26 — "Levantei a cabeça." (silêncio): a câmera sobe junto com o olhar
plano(I('f23') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, .2, d)), cam = { z: 1.0, x: 540, y: lerp(960, 640, p) };
  grad('#020308', '#0A0C1E');
  camera(cam); close(p > .25 ? 'lucas-parado-cima' : 'lucas-parado-medo-cima', 540, 980 - p * 60, 520, { filtro: LU, sem: 19, rot: -p * 6 });
  semCamera(); sombraBorda(.9);
});
// 27 — o céu não tinha estrelas (escuro e vazio sobre os telhados)
const telhados = (T, cam, y = 1900) => { camera(cam, 1); desenha('cenarios/ep03/cidade-meio.svg', 540, y, { w: 3200, ax: .5, ay: 1, filtro: 'brightness(0.32) saturate(0.6)' }); ctx.fillStyle = '#0A0B16'; ctx.fillRect(-2000, y - 2, 5000, 2000); neblina(T, y - 120, { alpha: .45, vel: 10 }); };
plano(I('f24') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: 1.0, x: 540, y: lerp(1050, 900, p) };
  grad('#010206', '#05060E', '#0C0E22');
  camera(cam, .2); ctx.save(); for (let i = 0; i < 26; i++) { ctx.fillStyle = `rgba(220,225,255,${.35 * (1 - seg(t, .3 + hash(i, 3) * 1.2, .8 + hash(i, 3) * 1.4))})`; ctx.beginPath(); ctx.arc(hash(i, 1) * 1080, hash(i, 2) * 1300, 2.5, 0, 7); ctx.fill(); } ctx.restore();
  telhados(T, cam);
  camera(cam); luz(540, 1500, 600, .18, '190,210,255');
  pers(P_('lucas-costas'), 560, 2420, 1550, { filtro: LU, sem: 27, piscar: false, rot: Math.sin(T * .8) * .8 });
  semCamera(); sombraBorda(.9);
});
// 28 — "Tinha janelas.": a primeira acende, depois algumas
const CENTRO_CEU = [540, 560];
plano(I('f25') - .1, (t, d, T) => {
  const tj = tPal('f25', 1), cam = { z: 2.4, x: CENTRO_CEU[0], y: CENTRO_CEU[1] + 120 };
  grad('#010206', '#05060E', '#0C0E22');
  camera(cam); janelasCeu(T, { acesa: (w) => { const dd = Math.hypot(w.x - CENTRO_CEU[0], w.y - CENTRO_CEU[1]); if (dd < 60) return seg(T, tj, tj + .12); return dd < 650 ? seg(T, tj + .35 + dd / 900 + w.h1 * .4, tj + .55 + dd / 900 + w.h1 * .4) : 0; } });
  telhados(T, { z: 1, x: 540, y: 900 }, 2050);
  semCamera(); sombraBorda(.85);
});
// 29 — "Milhares delas.": a câmera recua e o céu inteiro acende
plano(I('f26') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(2.4, .62, p), x: 540, y: lerp(CENTRO_CEU[1] + 120, 900, p) };
  grad('#010206', '#05060E', '#0C0E22');
  camera(cam); janelasCeu(T, { acesa: (w) => { const dd = Math.hypot(w.x - CENTRO_CEU[0], w.y - CENTRO_CEU[1]); return seg(T, I('f26') - .4 + dd / 1500 + w.h1 * .25, I('f26') - .2 + dd / 1500 + w.h1 * .25); } });
  camera({ z: lerp(1.3, 1, p), x: 540, y: 900 }, 1); telhados(T, { z: lerp(1.3, 1, p), x: 540, y: 900 }, 2050);
  camera({ z: lerp(1.3, 1, p), x: 540, y: 900 }); luz(540, 1700, 400, .3 * p, '255,214,150');
  pers(P_('lucas-costas'), 540, 2160, 1000, { filtro: LU, sem: 29, piscar: false });
  semCamera(); sombraBorda(.8);
});
// 30 — atrás de cada janela, alguém
plano(I('f27') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: 2.0, x: lerp(180, 900, p), y: 300 };
  grad('#010206', '#05060E');
  camera(cam); janelasCeu(T, { pessoas: seg(t, .2, 1.6) });
  semCamera(); sombraBorda(.85);
});
// 31 — desaparecidos, vizinhos antigos, gente das fotografias
const RETRATOS = [
  ['figurantes/figurante-01.svg', NOITE, '#BFD0F0', '#6A7AA8'], ['figurantes/figurante-07.svg', NOITE, '#BFD0F0', '#6A7AA8'],
  ['figurantes/figurante-03.svg', PENUMBRA, '#FFE1A6', '#E8A062'], ['figurantes/figurante-05.svg', PENUMBRA, '#FFE1A6', '#E8A062'],
  ['figurantes/figurante-08.svg', FOTO, '#E8DCC0', '#A89878'], ['figurantes/figurante-02.svg', FOTO, '#E8DCC0', '#A89878'],
];
plano(I('f28') - .1, (t, d, T) => {
  const a = tPal('f28', 4), b = tPal('f28', 6);   // "vizinhos" e "pessoas que eu só conhecia…"
  const alvo = T < a ? 0 : T < b ? 1 : 2, xs = [300, 1500, 2700];
  const mov = (i) => ease.inOut(seg(T, [I('f28'), a, b][i] - .1, [I('f28'), a, b][i] + .45));
  let x = xs[0]; for (let i = 1; i < 3; i++) x = lerp(x, xs[i], mov(i));
  const cam = { z: 1.0, x: x + 240, y: 960 };
  grad('#010206', '#05060E');
  camera({ z: 1.5, x: 540 + (x - 300) * .15, y: 600 }, 1); janelasCeu(T, { pessoas: 1, acesa: (w) => w.s < 120 ? .55 : 0 });
  camera(cam);
  RETRATOS.forEach(([src, filtro, c1, c2], i) => {
    const jx = xs[i >> 1] + (i % 2) * 480, jy = 960 + (i % 2 ? 60 : -40);
    janelaGrande(T, jx, jy, 440, (gx, gy, gw, gh, k) => {
      pessoaNaJanela(src, jx + Math.sin(T * .8 + i) * 6, gy + gh * .45, gh * .42, { filtro, sem: 20 + i });
      if (i >= 4) { ctx.fillStyle = 'rgba(80,60,40,.25)'; for (let r = 0; r < 6; r++) ctx.fillRect(gx + hash(r, Math.floor(T * 10)) * gw, gy, 2, gh); }   // riscos de foto velha
    }, { fundo1: c1, fundo2: c2, luz: i < 2 ? .4 : 1 });
  });
  semCamera(); sombraBorda(.85);
});
// 32 — "E, em uma delas, minha mãe.": a câmera mergulha numa janela
const JANELA_MAE = [610, 190];
const maeNaJanela = (T, jx, jy, w, src = 'mae-parado-chorando', o = {}) => janelaGrande(T, jx, jy, w, (gx, gy, gw, gh) => {
  pessoaNaJanela(P_(src), jx + (o.dx ?? 0), gy + gh * .42, gh * .44, { filtro: o.filtro ?? 'brightness(0.92) saturate(0.95)', sem: 30, rot: o.rot });
}, { luz: 1.2, ...o });
plano(I('f29') - .1, (t, d, T) => {
  const p = ease.in3(seg(t, 0, d * .92)), cam = { z: lerp(1.1, 7.5, p), x: lerp(540, JANELA_MAE[0], ease.out(seg(t, 0, d * .5))), y: lerp(420, JANELA_MAE[1], ease.out(seg(t, 0, d * .5))) };
  grad('#010206', '#05060E');
  camera(cam); janelasCeu(T, { pessoas: 1, acesa: (w) => (Math.abs(w.x - JANELA_MAE[0]) < w.s && Math.abs(w.y - JANELA_MAE[1]) < w.s ? 0 : 1) });
  maeNaJanela(T, JANELA_MAE[0], JANELA_MAE[1], 120);
  semCamera(); sombraBorda(.8 - p * .3);
});
// 33 — ela estava chorando
plano(I('f30') - .1, (t, d, T) => {
  const cam = { z: lerp(1.0, 1.1, seg(t, 0, d)), x: 540, y: 980 };
  grad('#010206', '#05060E');
  camera({ z: 6, x: JANELA_MAE[0] + 40, y: JANELA_MAE[1] + 30 }, 1); janelasCeu(T, { pessoas: 1 });
  semCamera(); ctx.filter = 'blur(8px)'; ctx.drawImage(ctx.canvas, 0, 0); ctx.filter = 'none';
  camera(cam); janelaGrande(T, 540, 960, 1050, (gx, gy, gw, gh) => {
    close('mae-parado-chorando', 540 + Math.sin(T * 9) * 2, 900, 520, { sem: 31 });
    for (let i = 0; i < 4; i++) { const q = ((T * .7 + i * .25) % 1); ctx.fillStyle = `rgba(207,234,255,${.8 * (1 - q)})`; ctx.beginPath(); ctx.ellipse(540 + (i % 2 ? 1 : -1) * 120, 1080 + q * 380, 9, 14, 0, 0, 7); ctx.fill(); }
  }, { luz: 1.1 });
  semCamera(); sombraBorda(.75);
});
// 34 — apontou desesperadamente para trás de mim
plano(I('f31') - .1, (t, d, T) => {
  const cam = { z: lerp(1.0, 1.06, seg(t, 0, d)), x: 540, y: 980, ...tremer(T, I('f31') + .2, .3, 5) };
  grad('#010206', '#05060E');
  camera({ z: 6, x: JANELA_MAE[0] - 60, y: JANELA_MAE[1] + 60 }, 1); janelasCeu(T, { pessoas: 1 });
  semCamera(); ctx.filter = 'blur(8px)'; ctx.drawImage(ctx.canvas, 0, 0); ctx.filter = 'none';
  camera(cam); janelaGrande(T, 540, 960, 1050, (gx, gy, gw, gh) => {
    const sacode = Math.sin(T * 26) * 1.8 * seg(t, .2, .5);
    pessoaNaJanela(P_('mae-apontando-chorando'), 470, gy + gh * .36, gh * .34, { sem: 32, rot: sacode, filtro: 'brightness(0.95)' });
  }, { luz: 1.1 });
  semCamera(); sombraBorda(.75);
}, { saida: 'whip-baixo' });
// 35 — "Quando me virei": visto lá de cima, ele se vira
plano(I('f32') - .1, (t, d, T) => {
  const vira = T > tPal('f32', 2) - .1, cam = { z: lerp(1.0, 1.1, seg(t, 0, d)), x: 540, y: 1100 };
  grad('#04050C', '#0C0E24');
  camera(cam); desenha('cenarios/ep03/rua.svg', 540, 900, { w: 1300, ax: .5, ay: .5, filtro: 'brightness(0.5)' });
  luz(540, 300, 900, .3, '255,200,140');   // a luz das janelas lá de cima
  neblina(T, 1250, { alpha: .6 });
  pers(P_(vira ? 'lucas-costas' : 'lucas-parado-cima'), 540, 1560, 820, { filtro: LU, sem: 33, piscar: !vira, sx: vira ? boing(T, tPal('f32', 2) - .1, .25, .8, 1.05, 1) : 1 });
  neblina(T + 50, 1550, { alpha: .6, vel: 30 });
  semCamera(); sombraBorda(.9);
}, { entrada: 'whip-baixo', saida: 'whip-direita' });
// 36 — o pai parado na porta de casa (contra a luz de dentro)
const portaCasa = (T, cam, o = {}) => {
  grad('#04050C', '#0C0E24');
  camera(cam, .6); desenha('cenarios/ep03/cidade-fundo.svg', 540, 2560, { w: 3000, ax: .5, ay: 1, filtro: 'brightness(0.45)' });
  camera(cam); desenha('cenarios/ep03/predio.svg', 540, 0, { w: 1080, ax: .5, ay: 0, filtro: 'brightness(0.6) saturate(0.85)' });
  const g = ctx.createLinearGradient(0, 2450, 0, 2820); g.addColorStop(0, '#FFD8A0'); g.addColorStop(1, '#E89A5A'); ctx.fillStyle = g; ctx.fillRect(450, 2450, 180, 370);
  if (o.pai !== false) pers(P_(o.pai || 'pai-parado-neutro'), 540, 2835, 400, { filtro: CONTRA, sem: 34 });
  luz(540, 2640, 520, .85); cone(540, 2830, 200, .6, { topo: 90, base: 260 });
  neblina(T, 2860, { alpha: .8, vel: 20 });
};
plano(tPal('f32', 3) - .05, (t, d, T) => {
  const cam = { z: lerp(1.9, 2.1, seg(t, 0, d)), x: 540, y: 2600 };
  portaCasa(T, cam);
  camera(cam); pers(P_('lucas-costas'), 260, 3200, 900, { filtro: LU, blur: 5, sem: 35, piscar: false });
  semCamera(); sombraBorda(.85);
}, { entrada: 'whip-direita' });
// 37 — "Mas não estava olhando para mim."
plano(I('f33') - .1, (t, d, T) => {
  const cam = { z: lerp(1.0, 1.08, seg(t, 0, d)), x: 540, y: 960 };
  grad('#1A1428', '#3A2638');
  camera(cam, .4); const g = ctx.createRadialGradient(540, 1100, 0, 540, 1100, 900); g.addColorStop(0, 'rgba(255,200,140,.85)'); g.addColorStop(1, 'rgba(255,200,140,0)'); ctx.fillStyle = g; ctx.fillRect(-500, 0, 2100, 2400);
  camera(cam); close('pai-parado-cima', 520, 880, 520, { filtro: PENUMBRA, sem: 36 });
  luz(560, 700, 500, .15, '255,200,140');
  close('lucas-costas', 930, 1420, 560, { filtro: LU, blur: 12, piscar: false });
  semCamera(); sombraBorda(.85);
});
// 38 — "Estava olhando para a minha mãe.": de trás do pai, a câmera sobe até a janela dela
plano(I('f34') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, .2, d)), cam = { z: lerp(1.0, 2.6, p), x: lerp(540, JANELA_MAE[0], p), y: lerp(1500, JANELA_MAE[1] + 20, p) };
  grad('#010206', '#05060E');
  camera(cam); janelasCeu(T, { pessoas: 1, acesa: (w) => (Math.abs(w.x - JANELA_MAE[0]) < w.s && Math.abs(w.y - JANELA_MAE[1]) < w.s ? 0 : .8) });
  maeNaJanela(T, JANELA_MAE[0], JANELA_MAE[1], 120, 'mae-parado-chorando');
  luz(JANELA_MAE[0], JANELA_MAE[1], 300, .5);
  camera({ z: lerp(1, 1.3, p), x: 540, y: lerp(1400, 700, p) }, 1);
  desenha('cenarios/ep03/cidade-meio.svg', 540, 2150, { w: 3000, ax: .5, ay: 1, filtro: 'brightness(0.3)' }); ctx.fillStyle = '#0A0B16'; ctx.fillRect(-2000, 2148, 5000, 2000);
  luz(540, 2000, 300, .7); pers(P_('pai-costas'), 540, 2160, 560, { filtro: CONTRA, piscar: false });
  pers(P_('lucas-costas'), 860, 2420, 760, { filtro: LU, piscar: false });
  semCamera(); sombraBorda(.85);
});
// 39 — "E então percebi uma coisa." (pausa; a música some)
plano(I('f35') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: lerp(1.0, 1.25, ease.inOut(p)), x: 540, y: 980 };
  grad('#04050C', '#0A0B1A');
  camera(cam); close(p > .72 ? 'lucas-parado-surpreso' : 'lucas-parado-neutro', 540, 900, 560, { filtro: LU, sem: 37, piscar: p < .7 });
  luz(540, 500, 700, .1 + .05 * Math.sin(T * 3), '200,215,255');
  semCamera(); sombraBorda(.95);
});
// 40 — todos atrás das janelas batendo no vidro, apontando pra baixo: tentando avisar
plano(I('f36') - .1, (t, d, T) => {
  const p = seg(t, 0, d), cam = { z: lerp(1.6, 1.25, p), x: lerp(400, 700, p), y: lerp(250, 420, p), ...tremer(T, I('f36') + .3, d, 3) };
  grad('#010206', '#05060E');
  camera(cam); janelasCeu(T, { pessoas: 1, bater: seg(t, .1, .6) });
  for (let i = 0; i < 3; i++) {
    const jx = [200, 620, 1010][i], jy = [-40, 120, -10][i];
    janelaGrande(T, jx + Math.sin(T * 20 + i) * 3 * seg(t, .3, .6), jy, 260, (gx, gy, gw, gh) => {
      pessoaNaJanela(['figurantes/figurante-04.svg', 'figurantes/figurante-09.svg', 'figurantes/figurante-05.svg'][i], jx, gy + gh * .4, gh * .4, { filtro: PENUMBRA, sem: 40 + i });
      ctx.fillStyle = '#2C2F45'; for (const l of [-1, 1]) { const up = Math.max(0, Math.sin(T * 13 + i + l)) * 12; ctx.beginPath(); ctx.arc(jx + l * 70, gy + gh * .45 - up, 22, 0, 7); ctx.fill(); }
    });
  }
  semCamera(); sombraBorda(.85);
});
// 41 — "Elas não estavam presas no céu.": do outro lado do vidro é claro e quente; lá embaixo, a cidade escura
plano(I('f37') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(1.15, 1.0, p), x: 540, y: 960 };
  grad('#FFE6B8', '#F2B878', '#D98A5A');
  camera(cam, .6); for (let i = 0; i < 4; i++) desenha('props/ep03/janela-ceu.svg', -260 + i * 540, 1050, { w: 520, ax: .5, ay: .5, filtro: 'sepia(0.4) brightness(1.15)', blur: 6 });
  camera(cam); const gx = 270, gy = 640, gw = 540, gh = 760;
  ctx.save(); ctx.beginPath(); ctx.rect(gx, gy, gw, gh); ctx.clip();       // pela janela: a cidade escura lá embaixo
  ctx.fillStyle = '#05060E'; ctx.fillRect(gx, gy, gw, gh);
  ctx.save(); ctx.translate(540, gy + gh * .62); ctx.scale(.3, .3);
  desenha('cenarios/ep03/cidade-meio.svg', 0, 200, { w: 3000, ax: .5, ay: 1, filtro: 'brightness(0.4)' }); ctx.fillStyle = '#0A0B16'; ctx.fillRect(-1600, 198, 3200, 600);
  ctx.restore(); neblina(T, gy + gh * .62, { alpha: .5, esc: .5 });
  ctx.restore();
  desenha('props/ep03/janela-ceu.svg', 540, 1000, { w: 760, ax: .5, ay: .5, filtro: 'sepia(0.3) brightness(1.2)' });
  pers(P_('mae-costas'), 540, 2350, 1900, { filtro: QUENTE, piscar: false });
  semCamera(); tinta('#FFFFFF', 1 - seg(t, 0, .35), 'source-over'); vinheta(.45, '120,60,20');
});
// 42 — "Nós é que estávamos presos aqui embaixo.": a câmera recua — a cidade inteira está dentro de um globo escuro,
//      e as janelas do "céu" são a casca dele; do lado de fora, claro e quente, gente olhando pra dentro
function globo(T, x, y, r) {
  ctx.save(); ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.clip();
  const g = ctx.createRadialGradient(x, y - r * .3, r * .1, x, y, r); g.addColorStop(0, '#141634'); g.addColorStop(1, '#05060E'); ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2);
  ctx.save(); ctx.translate(x, y + r * .42); const k = r / 1250; ctx.scale(k, k);          // a cidade no fundo do globo
  desenha('cenarios/ep03/cidade-fundo.svg', 0, -60, { w: 2700, ax: .5, ay: 1, filtro: 'brightness(0.5)' });
  desenha('cenarios/ep03/cidade-meio.svg', 0, 0, { w: 2500, ax: .5, ay: 1, filtro: 'brightness(0.5)' });
  ctx.fillStyle = '#0A0B16'; ctx.fillRect(-1400, -2, 2800, 1400);
  for (let i = 0; i < 10; i++) cone(-1000 + i * 220, -520, 520, .5, { topo: 10, base: 70 });
  ctx.restore();
  neblina(T, y + r * .4, { alpha: .5, esc: .6 });
  for (let a = 0; a < 6; a++) {                       // janelas na casca (de dentro elas são o céu)
    const n = 22 - a * 2;
    for (let i = 0; i < n; i++) {
      const ang = Math.PI * (1.08 + .84 * (i + .5) / n), rr = r * (.94 - a * .075), px = x + Math.cos(ang) * rr, py = y + r * .05 + Math.sin(ang) * rr * (1 - a * .04);
      const s = r * .05 * (1 - a * .07), acc = .75 + .25 * Math.sin(T * 2 + i + a);
      ctx.fillStyle = `rgba(255,214,150,${acc})`; ctx.fillRect(px - s / 2, py - s * .65, s, s * 1.3);
      ctx.fillStyle = 'rgba(28,22,38,.9)'; ctx.beginPath(); ctx.arc(px, py - s * .1, s * .2, 0, 7); ctx.fill();
      ctx.beginPath(); ctx.ellipse(px, py + s * .65, s * .38, s * .35, 0, Math.PI, 0); ctx.fill();
    }
  }
  ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter';  // reflexo do vidro
  ctx.strokeStyle = 'rgba(255,240,210,.35)'; ctx.lineWidth = r * .05; ctx.beginPath(); ctx.arc(x, y, r * .86, Math.PI * 1.15, Math.PI * 1.4); ctx.stroke();
  ctx.lineWidth = r * .02; ctx.beginPath(); ctx.arc(x, y, r * .78, Math.PI * 1.45, Math.PI * 1.55); ctx.stroke(); ctx.restore();
  ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = r * .012; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.stroke();
  ctx.fillStyle = '#2A2034'; ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 6;            // base
  ctx.beginPath(); ctx.moveTo(x - r * .78, y + r * .62); ctx.lineTo(x + r * .78, y + r * .62); ctx.lineTo(x + r * .95, y + r * 1.15); ctx.lineTo(x - r * .95, y + r * 1.15); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = '#3A2E44'; ctx.fillRect(x - r * .95, y + r * 1.1, r * 1.9, r * .1);
}
plano(I('f38') - .1, (t, d, T) => {
  const p = ease.inOut(seg(t, 0, d)), cam = { z: lerp(3.4, 1.0, p), x: 540, y: lerp(1060, 1000, p) };
  grad('#FFE6B8', '#F2B878', '#C9784A');
  camera(cam, .35);
  [['figurantes/figurante-01.svg', 120, 1500], [P_('mae-parado-chorando'), 540, 1250], ['figurantes/figurante-03.svg', 960, 1500], ['figurantes/figurante-08.svg', -120, 1900], ['figurantes/figurante-05.svg', 1200, 1900]]
    .forEach(([src, x, y], i) => pers(src, x, y + 900, 2200, { filtro: 'brightness(0.55) sepia(0.4)', blur: 22, sem: 50 + i, alpha: .7 }));
  for (let i = 0; i < 30; i++) luz(hash(i, 5) * 1600 - 260, 100 + hash(i, 6) * 1800, 90, .35);
  camera(cam); globo(T, 540, 1000, 470);
  semCamera(); vinheta(.5, '90,40,10');
});
// 43 — a mão dela encosta no vidro
plano(I('f39') - .1, (t, d, T) => {
  const enc = ease.out(seg(T, tPal('f39', 3), tPal('f39', 5))), cam = { z: lerp(1.0, 1.12, seg(t, 0, d)), x: 540, y: 900 };
  grad('#010206', '#05060E');
  camera(cam); janelaGrande(T, 540, 900, 1150, (gx, gy, gw, gh) => {
    close('mae-parado-chorando', 560, 800, 440, { sem: 60, blur: 2 });
    desenha('props/ep03/mao-vidro.svg', 480, 1360 - enc * 330, { w: 520 * (1 + enc * .12), ax: .5, ay: .55, filtro: 'brightness(0.95)' });
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; brilho(470, 1000, 320 * enc, .45 * enc, '230,240,255'); ctx.restore();   // vidro embaçando em volta da palma
  }, { luz: 1.3 });
  if (enc > .8) { const R = gerarRachas(3, 470, 1000, 5, 500); rachas(R, seg(T, tPal('f39', 5), Fm('f39') + .5) * .4, { larg: .35 }); }
  semCamera(); sombraBorda(.8);
});
// 44 — o pai fecha os olhos
plano(I('f40') - .1, (t, d, T) => {
  const fecha = T > tPal('f40', 2) + .1, cam = { z: lerp(1.0, 1.14, seg(t, 0, d)), x: 540, y: 960 };
  grad('#1A1428', '#2A2034');
  camera(cam); close(fecha ? 'pai-parado-fechado' : 'pai-parado-cima', 540, 900, 540, { filtro: PENUMBRA, sem: 61, piscar: false });
  const pisca = hash(Math.floor(T * 14), 9) < .35 ? 1 : .3;
  luz(540, 300, 900, .25 * pisca * seg(t, .3, d), '210,230,255');
  semCamera(); sombraBorda(.9);
});
// 45 — e o céu inteiro começou a rachar (corte seco no fim)
const RACHAS = gerarRachas(11, JANELA_MAE[0], JANELA_MAE[1], 11, 2600);
plano(I('f41') - .1, (t, d, T) => {
  const p = seg(T, I('f41') + .3, TOTAL_EP), cam = { z: lerp(.9, .82, seg(t, 0, d)), x: 540, y: 820, ...tremer(T, I('f41') + .3, 9, 4 + 14 * p) };
  grad('#010206', '#05060E');
  camera(cam); janelasCeu(T, { pessoas: 1, bater: .6 });
  rachas(RACHAS, p * 1.25);
  luz(JANELA_MAE[0], JANELA_MAE[1], 900 * p + 200, .4 + .5 * p, '220,235,255');
  camera({ z: 1, x: 540, y: 900 }, 1); telhados(T, { z: 1, x: 540, y: 900, sx: cam.sx, sy: cam.sy }, 2050);
  pers(P_('pai-costas'), 700, 2060, 320, { filtro: CONTRA, piscar: false });
  semCamera(); ctx.save(); const tr = tremer(T, I('f41') + .3, 9, 3 + 8 * p); ctx.translate(tr.sx, tr.sy);
  luz(260, 1500, 520, .25 + .35 * p, '220,235,255');
  close('lucas-parado-medo-cima', 270, 1640, 400, { filtro: LU, sem: 45 }); ctx.restore();
  tinta('#DCEBFF', p * p * .25, 'lighter'); sombraBorda(.8);
}, { saida: 'corte' });

// ------------------------------------------------------------------ exporta
L.forEach((p, i) => { p.n = i + 1; p.fim = i + 1 < L.length ? L[i + 1].ini : TOTAL_EP; });
L[0].ini = 0;
export const PLANOS = L;
export const LEGENDAS = FALAS.map((f) => [I(f.id), Fm(f.id), f.texto]);
export const ASSETS = [...ARQS, 'cenarios/cozinha-dona-cida-sem-mesa.svg', ...[1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap((i) => [`personagens/figurantes/figurante-0${i}.svg`, `personagens/figurantes/figurante-0${i}-fechado.svg`])];
export const ANCORAS = ['ancoras-ep03.json'];
export const CONFIG = { legenda: 'karaoke', yLegenda: 1430, tamLegenda: 86, grao: false, graoFilme: .07 };
