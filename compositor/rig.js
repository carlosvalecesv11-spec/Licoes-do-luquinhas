/* Boneco articulado das Lições do Lucas. Cabeças vêm do gerador do elenco (assets/rig); corpo, braços e
   pernas são desenhados aqui com cotovelo e joelho (alvos de mão e pé), pra o personagem atuar.
   boneco('lucas', {x, y, s, cabeca, inclina, quadril, pes, maos, ...})  — (x,y) = chão entre os pés. */
const OL = '#232640';
const CORPOS = {
  lucas:  { pele: '#D9A27C', camisa: '#F2C45A', calca: '#8FAAD8', tenis: '#F7F4EE', acento: '#EF7D6D', perna: 178, tronco: 190, tw: 196, braco: [104, 98], rb: [34, 24], rp: 31, hk: 1.0, bermuda: true, bolso: true },
  ze:     { pele: '#E8B998', camisa: '#4FA7A8', calca: '#7D7A86', tenis: '#6A4A3C', acento: '#8E6A55', perna: 262, tronco: 250, tw: 226, braco: [140, 128], rb: [36, 25], rp: 36, hk: .96 },
  irma:   { pele: '#F0C7A4', camisa: '#B49BE0', calca: '#F29BB8', tenis: '#9B7BC8', acento: '#F7F4EE', perna: 220, tronco: 240, tw: 210, braco: [132, 118], rb: [32, 22], rp: 30, hk: .96, saia: true, manga: true },
  homem:  { pele: '#A8704C', camisa: '#C97B8E', calca: '#C9B08A', tenis: '#F7F4EE', acento: '#C97B8E', perna: 270, tronco: 260, tw: 220, braco: [145, 130], rb: [36, 24], rp: 36, hk: .95 },
  mulher: { pele: '#8E5A3B', camisa: '#F29BB8', calca: '#3F4A5E', tenis: '#F7F4EE', acento: '#F29BB8', perna: 255, tronco: 245, tw: 204, braco: [140, 122], rb: [32, 22], rp: 32, hk: .95 },
};
CORPOS.zejovem = CORPOS.ze;
Object.assign(CORPOS, {
  pai:  { pele: '#C98B62', camisa: '#5B8FD9', calca: '#5C5A6E', tenis: '#7A4E36', acento: '#A06A48', perna: 275, tronco: 265, tw: 230, braco: [150, 134], rb: [38, 26], rp: 38, hk: .96 },
  mae:  { pele: '#D9A27C', camisa: '#F2907E', calca: '#4E6FA8', tenis: '#F7F4EE', acento: '#F2907E', perna: 258, tronco: 245, tw: 204, braco: [140, 122], rb: [32, 22], rp: 32, hk: .95 },
  avo:  { pele: '#C98B62', camisa: '#6FAE8E', calca: '#8E7BB0', tenis: '#7A4E36', acento: '#F7F4EE', perna: 212, tronco: 232, tw: 212, braco: [130, 116], rb: [33, 23], rp: 30, hk: .96, saia: true, manga: true },
  bia:  { pele: '#8E5A3B', camisa: '#8EE3C8', calca: '#8DB6EC', tenis: '#F7F4EE', acento: '#F29BB8', perna: 176, tronco: 186, tw: 188, braco: [100, 94], rb: [32, 23], rp: 30, hk: 1.0, bermuda: true },
  'pai-crianca': { pele: '#C98B62', camisa: '#5B8FD9', calca: '#5C5A6E', tenis: '#7A4E36', acento: '#A06A48', perna: 150, tronco: 170, tw: 180, braco: [94, 90], rb: [32, 23], rp: 30, hk: 1.0, bermuda: true },
});
for (const [n, pele, camisa, calca, acento] of [['k6', '#C98B62', '#F39A4A', '#7CC48A', '#5B8FD9'], ['k7', '#7A4A30', '#B49BE0', '#8DB6EC', '#F29BB8'], ['k9', '#F2CDB0', '#7CC48A', '#F29BB8', '#B49BE0']])
  CORPOS[n] = Object.assign({}, CORPOS.bia, { pele, camisa, calca, acento });
CORPOS['avo-jovem'] = Object.assign({}, CORPOS.avo, { camisa: '#6FAE8E', perna: 255, tronco: 245, manga: false });

const mistura = (cor, alvo, f) => {
  const n = (c, i) => parseInt(c.slice(1 + i * 2, 3 + i * 2), 16);
  return 'rgb(' + [0, 1, 2].map((i) => Math.round(n(cor, i) + (n(alvo, i) - n(cor, i)) * f)).join(',') + ')';
};

function gomo(ax, ay, bx, by, r, cor) {
  g.lineCap = 'round';
  g.strokeStyle = OL; g.lineWidth = 2 * r + 15; g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
  g.strokeStyle = cor; g.lineWidth = 2 * r; g.stroke();
  const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy) || 1; let nx = -dy / L, ny = dx / L;
  if (nx > 0) { nx = -nx; ny = -ny; }
  g.strokeStyle = mistura(cor, '#ffffff', .45); g.lineWidth = r * .34; g.beginPath();
  g.moveTo(ax + nx * r * .45 + dx * .16, ay + ny * r * .45 + dy * .16); g.lineTo(ax + nx * r * .45 + dx * .8, ay + ny * r * .45 + dy * .8); g.stroke();
}

/* cinemática inversa de 2 ossos: devolve [cotovelo, ponta] */
function ik(a, b, l1, l2, lado) {
  const dx = b[0] - a[0], dy = b[1] - a[1], d0 = Math.hypot(dx, dy) || 1;
  const d = Math.max(Math.abs(l1 - l2) + 1, Math.min(d0, l1 + l2 - .5)), ang = Math.atan2(dy, dx);
  const k = Math.acos((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d));
  const m = [a[0] + Math.cos(ang + k * lado) * l1, a[1] + Math.sin(ang + k * lado) * l1];
  return [m, [a[0] + Math.cos(ang) * d, a[1] + Math.sin(ang) * d]];
}

function sapato(c, x, y, lado) {
  g.save(); g.translate(x, y); g.scale(lado, 1); g.lineJoin = 'round';
  g.fillStyle = c.tenis; g.strokeStyle = OL; g.lineWidth = 8;
  g.beginPath(); g.moveTo(-36, -4); g.quadraticCurveTo(-42, -52, -4, -52); g.lineTo(18, -48); g.quadraticCurveTo(70, -34, 66, -4); g.closePath(); g.fill(); g.stroke();
  g.strokeStyle = c.acento; g.lineWidth = 9; g.lineCap = 'round'; g.beginPath(); g.moveTo(-26, -18); g.quadraticCurveTo(6, -36, 36, -18); g.stroke();
  g.fillStyle = '#E4DFD5'; g.strokeStyle = OL; g.lineWidth = 7; g.beginPath(); g.roundRect(-40, -8, 110, 16, 8); g.fill(); g.stroke();
  g.restore();
}

function desenhaBoneco(quem, p) {
  const c = CORPOS[quem], T = p.T || 0;
  const resp = Math.sin(T * 3.2 + (p.fase || 0)) * 4;
  const inc = p.inclina || 0, q = [p.quadrilX || 0, -c.perna + (p.quadril || 0)];
  const up = [Math.sin(inc), -Math.cos(inc)], lat = [Math.cos(inc), Math.sin(inc)];
  const em = (h, l = 0) => [q[0] + up[0] * h + lat[0] * l, q[1] + up[1] * h + lat[1] * l];
  const pes = p.pes || [[-52, 0], [52, 0]], joe = p.joelhos || [1, -1];
  // pernas
  [-1, 1].forEach((lado, i) => {
    const a = [q[0] + lado * 52, q[1] + 6], [m, f] = ik(a, [pes[i][0], pes[i][1] - 30], (c.perna - 34) * .505, (c.perna - 34) * .505, joe[i] * .999);
    const canela = c.bermuda || c.saia ? c.pele : c.calca;
    gomo(m[0], m[1], f[0], f[1], c.rp - 3, canela);
    gomo(a[0], a[1], c.bermuda ? a[0] + (m[0] - a[0]) * .95 : m[0], c.bermuda ? a[1] + (m[1] - a[1]) * .95 : m[1], c.rp + (c.bermuda ? 7 : 0), c.saia ? c.pele : c.calca);
    sapato(c, pes[i][0], pes[i][1], p.costas ? -lado : lado);
  });
  // tronco
  g.save(); g.translate(q[0], q[1]); g.rotate(inc);
  const H = c.tronco + resp, W2 = c.tw / 2;
  g.strokeStyle = OL; g.lineWidth = 8; g.lineJoin = 'round';
  g.fillStyle = c.camisa; g.beginPath(); g.roundRect(-W2, -H, c.tw, H + 6, [86, 86, 40, 40]); g.fill(); g.stroke();
  g.strokeStyle = mistura(c.camisa, '#000000', .16); g.lineWidth = 20; g.lineCap = 'round'; g.beginPath(); g.moveTo(W2 - 30, -H + 50); g.quadraticCurveTo(W2 - 6, -H * .5, W2 - 28, -26); g.stroke();
  g.strokeStyle = mistura(c.camisa, '#ffffff', .5); g.lineWidth = 11; g.beginPath(); g.moveTo(-W2 + 26, -H + 56); g.quadraticCurveTo(-W2 + 10, -H * .5, -W2 + 24, -44); g.stroke();
  if (c.bermuda || c.saia) {
    g.fillStyle = c.calca; g.strokeStyle = OL; g.lineWidth = 8; g.beginPath();
    if (c.saia) { g.moveTo(-W2 + 4, -40); g.lineTo(W2 - 4, -40); g.lineTo(W2 + 46, 130); g.quadraticCurveTo(0, 156, -W2 - 46, 130); }
    else { g.roundRect(-W2 + 3, -46, c.tw - 6, 62, [8, 8, 26, 26]); }
    g.closePath(); g.fill(); g.stroke();
  }
  if (c.bolso && !p.costas) { g.strokeStyle = '#C9962F'; g.lineWidth = 6; g.beginPath(); g.moveTo(22, -H * .66); g.lineTo(70, -H * .66); g.lineTo(70, -H * .42); g.quadraticCurveTo(46, -H * .36, 22, -H * .42); g.closePath(); g.stroke(); }
  g.restore();
  // cabeça (antes dos braços quando a mão vai ao rosto)
  const hk = c.hk * (p.hk || 1), centro = em(c.tronco + resp + 112 * hk);
  const cabeca = () => {
    let nome = p.costas ? (quem === 'zejovem' ? 'ze' : quem) + '-costas' : quem + '-' + (p.cabeca || 'neutro');
    if (nome === 'lucas-fechado') nome = 'lucas-sonhando';
    if (!IMG['rig/' + nome]) { (window.FALTA = window.FALTA || {})[nome] = 1; nome = quem + '-neutro'; }
    g.save(); g.translate(centro[0] + (p.cabecaX || 0), centro[1] + (p.cabecaY || 0)); g.rotate(inc * .35 + (p.cabecaGira || 0));
    g.drawImage(IMG['rig/' + nome], -240 * hk, -260 * hk, 480 * hk, 460 * hk); g.restore();
  };
  const bracos = () => [-1, 1].forEach((lado, i) => {
    const om = em(c.tronco + resp - 48, lado * (c.tw / 2 - 14));
    const alvo = (p.maos && p.maos[i]) || [lado * 40, c.braco[0] + c.braco[1] - 14];
    const cot = (p.cotovelos && p.cotovelos[i]) ?? -lado;
    const [m, f] = ik(om, [om[0] + alvo[0], om[1] + alvo[1]], c.braco[0], c.braco[1], cot * .999);
    gomo(m[0], m[1], f[0], f[1], c.rb[1], c.manga ? c.camisa : c.pele);
    gomo(om[0], om[1], om[0] + (m[0] - om[0]) * (c.manga ? 1 : .92), om[1] + (m[1] - om[1]) * (c.manga ? 1 : .92), c.rb[0], c.camisa);
    if (p.relogio === i) {   // relógio de pulso preso no antebraço
      g.save(); g.translate(m[0] + (f[0] - m[0]) * .66, m[1] + (f[1] - m[1]) * .66); g.rotate(Math.atan2(f[1] - m[1], f[0] - m[0]));
      g.strokeStyle = OL; g.lineWidth = 6; g.fillStyle = '#3B3F66'; g.beginPath(); g.roundRect(-11, -c.rb[1] - 7, 22, 2 * c.rb[1] + 14, 8); g.fill(); g.stroke();
      g.fillStyle = p.luzRelogio || '#FFB84A'; g.beginPath(); g.roundRect(-19, -20, 38, 40, 9); g.fill(); g.stroke(); g.restore();
    }
    if (p.objeto && i === (p.mao ?? 1)) p.objeto(f);
    g.fillStyle = c.pele; g.strokeStyle = OL; g.lineWidth = 8; g.beginPath(); g.arc(f[0], f[1], c.rb[1] + 6, 0, 7); g.fill(); g.stroke();
  });
  if (p.costas || p.maoNaFrente) { bracos(); cabeca(); if (p.maoNaFrente) bracos(); } else { cabeca(); bracos(); }
  if (p.suor) for (let i = 0; i < 3; i++) {
    const k = (T * 1.3 + i * .37) % 1, x = centro[0] + [-150, 148, -122][i] * hk, y = centro[1] + (-70 + i * 22 + k * 80) * hk;
    g.fillStyle = '#9FD4FF'; g.strokeStyle = OL; g.lineWidth = 6; g.globalAlpha = 1 - k * k;
    g.beginPath(); g.moveTo(x, y - 30); g.quadraticCurveTo(x + 26, y + 14, x, y + 20); g.quadraticCurveTo(x - 26, y + 14, x, y - 30); g.fill(); g.stroke(); g.globalAlpha = 1;
  }
}

/* desenha num buffer e aplica luz (filtro), contraluz (halo) e desfoque no personagem inteiro de uma vez */
const BUF = document.createElement('canvas'); BUF.width = 1080; BUF.height = 1920;
function boneco(quem, p) {
  const principal = g, m = g.getTransform();
  const b = BUF.getContext('2d'); b.setTransform(1, 0, 0, 1, 0, 0); b.clearRect(0, 0, 1080, 1920);
  g = b; g.setTransform(m); g.translate(p.x, p.y); g.scale((p.s || 1) * (p.vira ? -1 : 1), p.s || 1);
  if (p.chao !== false) { g.fillStyle = 'rgba(10,10,30,.28)'; g.beginPath(); g.ellipse(0, 4, 170, 22, 0, 0, 7); g.fill(); }
  desenhaBoneco(quem, p);
  g = principal;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0);
  if (p.filtro) g.filter = p.filtro;
  if (p.alfa !== undefined) g.globalAlpha = p.alfa;
  g.drawImage(BUF, 0, 0); g.restore();
}

/* ciclo de caminhada: pés, mãos e quique */
function anda(T, vel = 7, passo = 70, alto = 46) {
  const f = T * vel, pe = (o) => [Math.cos(f + o) * passo, -Math.max(0, Math.sin(f + o)) * alto];
  const a = pe(0), b = pe(Math.PI);
  return { pes: [[a[0] - 26, a[1]], [b[0] + 26, b[1]]], quadril: Math.abs(Math.sin(f)) * 14 - 8 };
}
