// EP02 — O balão no pulso, montado plano a plano a partir do roteiro.md (v3, 27 planos, 72 s).
// Cada plano é uma função (t = segundo dentro do plano, d = duração, T = segundo do vídeo, post = ajustes da composição)
// que desenha o quadro usando o motor de compositor/planos.html (desenha, pers, balao, camera, fio, numero…).
// Ver um quadro:  npx serve .  →  /compositor/planos.html?ep=ep02-balao-no-pulso&t=12.5   (&play=1 toca)

const P = 'personagens/';
const K = (h) => h / 1100;
function rotaciona([x, y], [ox, oy], graus) {
  const r = graus * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
  return [ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c];
}
function flashEm(t, t0, dur = .08) { if (t >= t0 && t < t0 + dur) pinta('#FFFFFF', 1 - seg(t, t0, t0 + dur) * .3); }
function emCamera(cam, prof, fn) { camera(cam, prof); fn(); }
const balRot = (T, fase = 0, amp = 4) => Math.sin(T * 1.6 + fase) * amp;

// =====================================================================================  ATO 1 — A regra
// 1 · Maternidade: o balão nasce no pulso do bebê com POP; zoom através do balão
function p1(t, d, T) {
  const nasc = .25;
  const ang = Math.sin(t * 6) * 2.5 - 7 * Math.sin(seg(t, .05, .55) * Math.PI);      // bracinho mexendo
  const ombro = [660, 1560], pulso = rotaciona([760, 1110], ombro, ang);
  const c = t < nasc ? 0 : boing(t, nasc, .42, 0, 1.12, 1), rb = balRot(T, 0, 4) + ang * .6;
  const [bx, by] = centroBalao(pulso[0], pulso[1], 1, c || 1, rb);
  let z = lerp(2.4, 1.02, ease.out3(seg(t, 0, .95))), cx = lerp(770, 560, ease.out3(seg(t, 0, .95))), cy = lerp(1080, 900, ease.out3(seg(t, 0, .95)));
  const zt = seg(t, 1.32, d);
  if (zt > 0) { z = lerp(1.02, 16, ease.in3(zt)); cx = lerp(cx, bx, ease.out(seg(t, 1.32, 1.55))); cy = lerp(cy, by, ease.out(seg(t, 1.32, 1.55))); }
  const [sx, sy] = tremida(t, nasc, .25, 10);
  const cam = { z, x: cx, y: cy, sx, sy };
  emCamera(cam, .35, () => fundo('cenarios/maternidade.svg', { blur: 10 }));
  camera(cam, 1);
  desenha('closes/bebe-' + (t > .5 ? 'sorrindo' : 'dormindo') + '.svg', 0, 0, { w: 1080, h: 1920 });
  if (c > 0) {
    brilho(bx, by, 380 * c, .5 * (1 - seg(t, .4, 1.3)));
    balao('coral', 'medio', pulso[0], pulso[1], 1, { cresce: c, rot: rb });
  }
  ctx.save(); ctx.translate(...ombro); ctx.rotate(ang * Math.PI / 180); ctx.translate(-ombro[0], -ombro[1]);
  desenha('closes/bebe-braco.svg', 0, 0, { w: 1080, h: 1920 }); ctx.restore();
  if (t > nasc) {
    const e = boing(t, nasc, .5, .3, 1.15, 1);
    desenha('efeitos/faiscas.svg', bx, by, { w: 820, ax: .5, ay: .5, rot: t * 70, sx: e, sy: e, alpha: 1 - seg(t, .55, 1.3) });
    particulas(t, nasc, bx, by, { n: 18, vel: 700, dur: .9, r: 22 });
    const ep = boing(t, nasc, .25, .2, 1.25, 1);
    desenha('efeitos/pop.svg', bx - 250, by - 300, { w: 330, ax: .5, ay: .5, sx: ep, sy: ep, rot: -12, alpha: 1 - seg(t, .62, .85) });
  }
  semCamera();
  flashEm(t, nasc);
  if (zt > 0) pinta('#F2907E', seg(t, d - .16, d));
}

// 2 · A tela coral vira um balão entre dezenas e a câmera desce até a praça; gente cruzando com balões
const CEU = ['#A9D3EA', '#C6E3F0'];
function p2(t, d, T) {
  const z = lerp(9, 1, ease.out3(seg(t, 0, .45)));
  const y = lerp(-1450, 960, ease.inOut(seg(t, .35, 1.75)));
  const cam = { z, x: 540, y };
  // céu (tela inteira) + balões ao longe
  ctx.save(); semCamera(); const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, CEU[0]); g.addColorStop(1, CEU[1]);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
  emCamera(cam, .55, () => { desenha('efeitos/ceu-de-baloes.svg', 540, -1150, { w: 1080, h: 1920, ax: .5, ay: .5, blur: 3, alpha: .85 });
                             desenha('efeitos/ceu-de-baloes.svg', 540, -2400, { w: 1080, h: 1920, ax: .5, ay: .5, blur: 3, flip: true, alpha: .85 }); });
  camera(cam, 1);
  fundo('cenarios/praca.svg', { blur: 2 });
  desenha('efeitos/ceu-de-baloes.svg', 540, -1300, { w: 1080, h: 1920, ax: .5, ay: .5 });
  desenha('efeitos/ceu-de-baloes.svg', 540, -300, { w: 1080, h: 1920, ax: .5, ay: .5, flip: true });
  // o balão coral da cena anterior, no meio de todos
  balao('coral', 'grande', 540, -1450 + 640 * 1.1, 1.1, { rot: balRot(T, 1, 3) });
  // gente cruzando o quadro com seus balões
  const gente = [
    ['figurantes/figurante-01.svg', 'azul', 'grande', -160, 430, 1720, 820, false, 'e', 1],
    ['figurantes/figurante-04.svg', 'rosa', 'medio', 1250, 760, 1650, 760, true, 'e', 2],
    ['figurantes/figurante-08.svg', 'menta', 'grande', -260, 260, 1900, 960, false, 'd', 3],
  ];
  for (const [src, cor, tm, x0, x1, py, h, flip, lado, sem] of gente) {
    const a = andar(t, .3, d, x0, x1, { quique: 10 });
    const m = mao(src, a.x, py + a.dy, h, lado, { flip, rot: a.rot });
    balao(cor, tm, m[0], m[1], K(h), { fase: sem, incl: -a.rot * 2 });
    pers(src, a.x, py, h, { flip, rot: a.rot, dy: a.dy, sem });
  }
  // balões da frente passando rápido e desfocados (primeiro plano)
  emCamera(cam, 1.6, () => {
    desenha('efeitos/ceu-de-baloes.svg', 540, -700, { w: 1500, h: 2667, ax: .5, ay: .5, blur: 9, flip: true, alpha: .9 });
  });
  semCamera();
  pinta('#F2907E', 1 - seg(t, 0, .2));
}

// 3 · Banco da praça: a senhora de olhos fechados pensa em alguém; o fio de luz sai do peito
const FIO3 = caminho([[420, 1390], [640, 1260], [760, 1010], [990, 820], [1300, 640]]);
function p3(t, d, T) {
  const z = lerp(1, 1.08, ease.out(t / d));
  let x = 540; const pan = seg(t, d - .3, d); x += ease.in(pan) * 500;
  const cam = { z, x, y: 1000 };
  emCamera(cam, .3, () => fundo('cenarios/praca.svg', { blur: 12 }));
  camera(cam, 1);
  const sorri = t > .55;
  pers(sorri ? 'figurantes/figurante-03-parado-feliz.svg' : 'figurantes/figurante-03-fechado.svg', 400, 2350, 2400, { piscar: false, sem: 4, sy: 1 + .01 * Math.sin(t * 3) });
  brilho(420, 1390, 220, seg(t, .15, .5) * (.8 + .2 * Math.sin(t * 12)));
  fio(null, ease.inOut(seg(t, .45, 1.3)), { cache: FIO3, larg: 1.2, sem: 3 });
}

// 4 · Rua: o fio acerta o pulso da moça, susto, o balão faz "boing" e sobe um +1
function p4(t, d, T) {
  const hit = .38, src0 = 'figurantes/figurante-04-parado-neutro.svg';
  const src = t < hit ? src0 : t < .95 ? 'figurantes/figurante-04-parado-surpreso.svg' : 'figurantes/figurante-04.svg';
  const [sx, sy] = tremida(t, hit, .22, 9);
  const cam = { z: lerp(1.02, 1.08, t / d), x: 540, y: 980, sx, sy };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 10 }));
  camera(cam, 1);
  const s = susto(t, hit, 34), h = 1500, x = 560, y = 1900;
  const rot = t > hit ? -2.5 * Math.exp(-(t - hit) * 3) * Math.sin((t - hit) * 12) : 0;
  const m = mao(src0, x, y + s.dy, h, 'e', { rot });
  const grande = t >= hit;
  const c = grande ? boing(t, hit, .42, .8, 1.2, 1.1) : 1;
  const puxa = grande ? -18 * Math.exp(-(t - hit) * 4) : 0;
  balao('lilas', grande ? 'grande' : 'medio', m[0], m[1] + puxa, K(h), { cresce: c, fase: 2 });
  pers(src, x, y, h, { dy: s.dy, sx: s.sx, sy: s.sy, rot, sem: 5 });
  // o fio chega pela esquerda
  const pts = [[-120, 640], [120, 760], [260, 1000], [m[0], m[1]]];
  const pf = ease.out(seg(t, 0, hit));
  if (t < hit + .35) fio(pts, pf, { larg: 1.1, alpha: 1 - seg(t, hit + .1, hit + .35), sem: 4 });
  if (t > hit) { brilho(m[0], m[1], 200, 1 - seg(t, hit, hit + .5)); particulas(t, hit, m[0], m[1], { n: 12, vel: 500, dur: .6 }); }
  const n = sobe(t, hit + .08, 1.1);
  if (n.on) numero('+1', 330, 520 + n.dy, 190, { esc: n.esc, alpha: n.alpha });
}

// 5 · Rua cheia: câmera recua, três amigos andando e conversando com balões gigantes, +250 e +900
function p5(t, d, T) {
  const z = lerp(1.5, 1, ease.out3(seg(t, 0, .55)));
  const cam = { z, x: 540, y: lerp(760, 960, ease.out3(seg(t, 0, .55))) };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 6 }));
  camera(cam, 1);
  const bate = Math.exp(-Math.pow((t - 1.05) / .12, 2));       // os balões batem um no outro
  const grupo = [
    ['figurantes/figurante-01-parado-feliz.svg', 'figurantes/figurante-01.svg', 'azul', 190, false, 6, 8],
    ['figurantes/figurante-03-parado-feliz.svg', 'figurantes/figurante-03.svg', 'coral', 540, t > .8 && t < 1.5, 7, 0],
    ['figurantes/figurante-08-parado-feliz.svg', 'figurantes/figurante-08.svg', 'menta', 890, true, 8, -8],
  ];
  const balaoes = [], corpos = [];
  grupo.forEach(([fala, quieto, cor, x0, flip, sem, inc], i) => {
    const a = andar(t, 0, d, x0 - 40, x0 + 60, { quique: 7, passo: .3 });
    const falando = Math.floor((T + i * .37) / .17) % 3 !== 0 && ((i === 1 && t < 1.2) || (i !== 1 && t > 1.0) || i === 0 && t < .6);
    const src = falando ? fala : (i === 1 ? fala : quieto);
    const m = mao(src, a.x, 1760 + a.dy, 900, 'e', { flip, rot: a.rot });
    balaoes.push(() => balao(cor, 'gigante', m[0], m[1], K(900), { fase: i * 1.7, incl: inc * bate + -a.rot * 2 }));
    corpos.push(() => pers(src, a.x, 1760, 900, { flip, rot: a.rot, dy: a.dy, sem }));
  });
  balaoes.forEach((f) => f()); corpos.forEach((f) => f());
  if (bate > .3) particulas(t, 1.0, 540, 520, { n: 8, vel: 300, dur: .5, sem: 7 });
  semCamera();
  confete(T, { n: 26, vel: 160, alpha: .8 });
  for (const [txt, x, y0, t0] of [['+250', 270, 300, .45], ['+900', 800, 240, .85]]) {
    const n = sobe(t, t0, 1.2); if (n.on) numero(txt, x, y0 + n.dy, 170, { esc: n.esc, alpha: n.alpha });
  }
}

// 6 · Praça: a menina sobe com os balões, a mãe pula e agarra o pé, as duas descem
function p6(t, d, T) {
  const kidH = 820, maeH = 1000, chao = 1720;
  const mae = 'figurantes/figurante-02-comemorando.svg';
  const alcance = (1050 - ((ANC[mae] || {}).e || [0, 300])[1]) * K(maeH);    // da mão ao pé da mãe
  let pk, pm, xm, maeSx = 1, maeSy = 1;
  if (t < 1.0) { pk = lerp(chao, 860, ease.out(seg(t, 0, 1))); pm = chao; xm = lerp(760, 560, ease.inOut(seg(t, .55, 1))); }
  else if (t < 1.14) { pk = 860; const q = seg(t, 1, 1.14); pm = lerp(chao, 860 + alcance, ease.out(q)); xm = 560; maeSy = 1.12; maeSx = .92; }
  else { const q = ease.inOut(seg(t, 1.14, 1.95)); pk = lerp(860, chao - alcance, q); pm = pk + alcance; xm = 560;
         const l = seg(t, 1.95, 2.2); if (l > 0 && l < 1) { maeSy = 1 - .1 * Math.sin(l * Math.PI); maeSx = 1 + .1 * Math.sin(l * Math.PI); } }
  const subindo = t < 1.0;
  const [sx, sy] = tremida(t, 1.12, .2, 9), [sx2, sy2] = tremida(t, 1.95, .2, 8);
  const cam = { z: 1.05, x: 540, y: 960 + (pk - chao) * .45, sx: sx + sx2, sy: sy + sy2 };
  emCamera(cam, .3, () => fundo('cenarios/praca.svg', { blur: 8 }));
  camera(cam, 1);
  const kid = 'figurantes/figurante-07.svg', xk = 540, rk = Math.sin(t * 9) * (pk < chao - 20 ? 5 : 0);
  const me = mao(kid, xk, pk, kidH, 'e', { rot: rk }), md = mao(kid, xk, pk, kidH, 'd', { rot: rk });
  balao('menta', 'gigante', md[0], md[1], K(kidH) * 1.15, { incl: 14, fase: 1 });
  balao('coral', 'gigante', me[0], me[1], K(kidH) * 1.15, { incl: -14, fase: 2 });
  balao('rosa', 'grande', (me[0] + md[0]) / 2, me[1], K(kidH) * 1.2, { incl: 0, fase: 3 });
  if (subindo) linhasMovimento(xk - 160, pk + 20, 320, 260, t, { n: 7, vel: 2.5 });
  pers(kid, xk, pk, kidH, { rot: rk, sem: 9 });
  pers(mae, xm, pm, maeH, { sx: maeSx, sy: maeSy, sem: 10, piscar: false });
  semCamera();
}

// 7 · Whip pan de volta pra rua, passa pela multidão e para na esquina vazia; a cor some no caminho
function p7(t, d, T, post) {
  const p = ease.inOut(seg(t, 0, .6));
  const x = lerp(540, 1750, p);
  const vel = Math.sin(seg(t, 0, .6) * Math.PI);
  post.borrao = [vel * 320, 0];
  post.filtro = `saturate(${lerp(1, .12, seg(t, .1, .55))})`;
  const cam = { z: 1.02, x, y: 980 };
  camera(cam, 1);
  fundo('cenarios/rua.svg', { blur: 5 });
  fundo('cenarios/esquina.svg', { x: 1750, blur: 1 });
  for (const [src, cor, xx, sem] of [['figurantes/figurante-01.svg', 'azul', 140, 1], ['figurantes/figurante-09.svg', 'rosa', 420, 2],
                                      ['figurantes/figurante-05-parado-feliz.svg', 'menta', 700, 3], ['figurantes/figurante-06-parado-feliz.svg', 'amarelo', 950, 4]]) {
    const h = src.includes('05') ? 980 : src.match(/0[69]/) ? 760 : 960;
    const m = mao(src, xx, 1800, h, 'e');
    balao(cor, 'grande', m[0], m[1], K(h), { fase: sem }); pers(src, xx, 1800, h, { sem });
  }
  semCamera(); vinheta(lerp(.2, .75, seg(t, .3, .9)));
}

// 8 · Esquina: tudo cinza, só a Dona Cida tem cor; ela entra devagar olhando pro chão
function p8(t, d, T) {
  const src = 'dona-cida/dona-cida-triste-triste.svg', h = 1150, y = 1470;
  const a = andar(t, 0, 1.55, 1260, 700, { passo: .42, quique: 5, incl: 1.5, ease: ease.out });
  const m = mao(src, a.x, y + a.dy, h, 'd', { flip: true, rot: a.rot });
  let z = lerp(1, 1.04, t / d), cx = 540, cy = 1060;
  const zt = seg(t, 1.5, d);
  if (zt > 0) { z = lerp(1.04, 3.4, ease.in3(zt)); cx = lerp(540, m[0], ease.out(zt)); cy = lerp(1060, m[1] + 120, ease.out(zt)); }
  const cam = { z, x: cx, y: cy };
  emCamera(cam, .5, () => fundo('cenarios/esquina.svg', { blur: 1, filtro: 'grayscale(1) brightness(1.02)' }));
  camera(cam, 1);
  pers(src, a.x, y, h, { flip: true, rot: a.rot, dy: a.dy, sem: 12, piscar: false });
  balao('lilas', 'murcho', m[0], m[1] - 10, K(h) * 1.7, { fase: 1 });
  const fx = lerp(1180, -120, seg(t, .1, 1.9)), fy = 1240 + Math.sin(t * 4) * 70 + t * 60;
  desenha('props/folha-seca.svg', fx, fy, { w: 110, ax: .5, ay: .5, rot: t * 260, filtro: 'grayscale(.4)' });
  semCamera(); vinheta(.75);
}

// 9 · Close do pulso no escuro: a lupa entra girando, balão murcho, o número 0 pisca
function cena9(t, T) {
  desenha('closes/close-pulso-dona-cida-noite.svg', 0, 0, { w: 1080, h: 1920 });
  ctx.save(); ctx.translate(520, 990); ctx.rotate(Math.sin(T * 1.3) * 3 * Math.PI / 180);
  desenha('efeitos/balao/balao-lilas-murcho.svg', 0, 0, { w: 520 * 1.3, h: 1100 * 1.3, ax: .5, ay: 1, flipy: true });
  ctx.restore();
}
function p9(t, d, T) {
  const lc = [560, 1180];
  const pi = seg(t, .82, .97), z = 1 + .2 * ease.out(pi) + .03 * t;
  const [sx, sy] = tremida(t, .82, .2, 8);
  const cam = { z, x: lerp(540, lc[0], pi), y: lerp(960, lc[1] - 120, pi), sx, sy };
  camera(cam, 1); cena9(t, T);
  // lupa entrando girando
  const e = seg(t, .12, .75), lx = lerp(1150, lc[0], ease.out3(e)), ly = lerp(150, lc[1], ease.out3(e));
  const ls = lerp(.35, 1, ease.back(e)), lr = (1 - ease.out3(e)) * 400;
  if (t > .12) {
    ctx.save(); ctx.translate(lx, ly); ctx.beginPath(); ctx.arc(0, 0, 300 * ls, 0, 7); ctx.clip();
    ctx.scale(1.7, 1.7); ctx.translate(-lx, -ly); cena9(t, T); ctx.restore();
    desenha('efeitos/lupa.svg', lx, ly, { w: 720 * ls * .93, ax: .5, ay: .5, rot: lr });
  }
  // número 0 cinza piscando duas vezes
  const vis = (t > .95 && t < 1.2) || (t > 1.35 && t < 1.6) ? 1 : t > 1.6 ? .45 : 0;
  if (vis) numero('0', 820, 520, 230, { cinza: true, alpha: vis, esc: boing(t, .95, .25, .6, 1.15, 1) });
}

// 10 · Cozinha: relógio → porta-retratos → mesa; a Dona Cida serve um café e senta sozinha
function p10(t, d, T) {
  const k1 = ease.inOut(seg(t, 0, .9)), k2 = ease.inOut(seg(t, .8, 1.7));
  let x = lerp(lerp(330, 330, k1), 560, k2), y = lerp(lerp(400, 560, k1), 1150, k2), z = lerp(lerp(1.65, 1.55, k1), 1.28, k2);
  const zt = seg(t, d - .38, d), xic = [660, 1335];
  if (zt > 0) { z = lerp(z, 4.2, ease.in3(zt)); x = lerp(x, xic[0], ease.out(zt)); y = lerp(y, xic[1] - 40, ease.out(zt)); }
  const cam = { z, x, y };
  camera(cam, 1);
  fundo('cenarios/cozinha-dona-cida-sem-mesa.svg', { margem: 1 });
  // relógio de parede com o ponteiro andando
  desenha('efeitos/relogio.svg', 290, 250, { w: 200, ax: .5, ay: .5 });
  desenha('efeitos/relogio-ponteiro-hora.svg', 290, 250, { w: 200, ax: .5, ay: .5, rot: 300 + T * 3 });
  desenha('efeitos/relogio-ponteiro-minuto.svg', 290, 250, { w: 200, ax: .5, ay: .5, rot: 60 + T * 36 });
  // brilho nos porta-retratos
  const br = seg(t, .3, .8) * (1 - seg(t, 2.1, 2.4)) * (.6 + .4 * Math.sin(T * 7));
  brilho(175, 515, 150, br * .7); brilho(380, 500, 170, br * .7);
  if (br > .2) { estrela(110, 440, 16 * br, '#FFF3C4', T * 3); estrela(470, 420, 20 * br, '#FFF3C4', T * 2); }
  // Dona Cida
  const sentada = seg(t, 1.45, 1.75);
  const a = andar(t, .35, 1.3, 1180, 520, { passo: .32, quique: 6, ease: ease.out });
  const olhando = t > 1.85;
  const src = olhando ? 'dona-cida/dona-cida-triste-triste.svg' : 'dona-cida/dona-cida-parado-preocupado.svg';
  ctx.save();
  if (sentada > 0) { ctx.beginPath(); ctx.rect(-500, -500, 2200, 1480 + 500); ctx.clip(); }
  pers(src, a.x, 1700 + 150 * ease.inOut(sentada), 1050, { flip: t < 1.3, dy: a.dy, rot: a.rot + (olhando ? -3 : 0), sem: 13 });
  ctx.restore();
  desenha('props/mesa-cozinha.svg', 0, 0, { w: 1080, h: 1920 });
  if (t > 1.2) { const e = boing(t, 1.2, .3, .3, 1.15, 1); desenha('props/xicara.svg', xic[0], xic[1], { w: 150, ax: .5, ay: 1, sx: e, sy: e }); }
  semCamera(); vinheta(.4);
}

// 11 · Rua: espiando por trás de um figurante desfocado, ela esconde o balão murcho na bolsa
function p11(t, d, T) {
  const src = t > 1.6 ? 'dona-cida/dona-cida-parado-feliz.svg' : 'dona-cida/dona-cida-parado-preocupado.svg';
  const x0 = 540, y = 1880, h = 1500;
  const olha = t < 1 ? Math.sin(seg(t, .35, .95) * Math.PI * 2) : 0;
  const x = x0 - olha * 18, rot = -olha * 3;
  const md = mao(src, x, y, h, 'd', { rot }), me = mao(src, x, y, h, 'e', { rot });
  const bolsa = [md[0], md[1] - 30];
  const sq = t > 1.38 ? boing(t, 1.38, .3, .9, 1.05, 1) : 1;
  const ze = seg(t, 0, .42);
  let z = lerp(3, 1.02, ease.out3(ze)) + .04 * t / d, cx = lerp(bolsa[0], 540, ease.out3(ze)), cy = lerp(bolsa[1] + 150, 980, ease.out3(ze));
  const cam = { z, x: cx, y: cy };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 10 }));
  camera(cam, 1);
  pers(src, x, y, h, { rot, sem: 14 });
  // balão murcho: da mão esquerda pra dentro da bolsa
  const g = seg(t, 1.0, 1.36);
  if (g < 1) {
    const bx = lerp(me[0], bolsa[0], ease.inOut(g)), by = lerp(me[1] - 10, bolsa[1] + 40, ease.inOut(g));
    balao('lilas', 'murcho', bx, by, K(h) * lerp(1.5, .5, ease.in(g)), { fase: 2, alpha: 1 - seg(g, .8, 1) });
  }
  desenha('props/bolsa.svg', bolsa[0], bolsa[1], { w: 360, ax: .5, ay: 0, sx: 2 - sq, sy: sq });
  // figurante desfocado passando na frente
  const f = andar(t, 0, d, 1350, -300, { passo: .35, quique: 14 });
  pers('figurantes/figurante-05.svg', f.x, 2650, 2700, { blur: 16, dy: f.dy, rot: f.rot, sem: 15, piscar: false });
}

// 12 · O whip para no Lucas tomando sorvete; punch-in, "!", o sorvete cai
function p12(t, d, T) {
  const vira = .5, h = 1700, x = 540, y = 1900;
  const pi = seg(t, vira, vira + .15);
  const [sx, sy] = tremida(t, vira, .25, 11);
  const cam = { z: 1 + .38 * ease.out(pi) + .02 * t, x: 540, y: lerp(980, 920, pi), sx, sy };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 10, filtro: 'hue-rotate(-12deg)' }));
  camera(cam, 1);
  let src = 'lucas/lucas-sorvete-surpreso.svg';
  if (t < vira) src = Math.floor(t / .16) % 2 ? 'lucas/lucas-sorvete-neutro.svg' : 'lucas/lucas-sorvete-feliz.svg';
  const lambe = t < vira ? Math.sin(t * 20) * 1.5 : 0;
  const s = susto(t, vira, 24);
  pers(src, x, y, h, { rot: lambe, dy: s.dy, sx: s.sx, sy: s.sy, sem: 16, piscar: false });
  // sorvete caindo
  if (t >= vira) {
    const m = mao('lucas/lucas-sorvete-feliz.svg', x, y, h, 'd'), q = t - vira;
    desenha('props/sorvete.svg', m[0] - 8 + q * 120, m[1] + 14 + 2400 * q * q, { w: 200 * .85 * K(h), ax: .5, ay: .96, rot: -14 + q * 260 });
    const e = boing(t, vira + .02, .35, 0, 1.25, 1);
    desenha('props/exclamacao.svg', 760, 640, { w: 120, ax: .5, ay: 1, sx: e, sy: e, rot: Math.sin(t * 25) * 6 * (1 - seg(t, .6, 1.2)) });
    particulas(t, vira, 760, 520, { n: 8, vel: 380, dur: .5, sem: 12 });
  }
}

// 13 · Lucas pensando: mão no queixo, olha pro céu e sorri; a lâmpada acende
function p13(t, d, T) {
  const ideia = .95;
  const cam = { z: lerp(1, 1.07, ease.out(t / d)), x: 540, y: 930 };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 12 }));
  camera(cam, 1);
  const ceu = ease.inOut(seg(t, .3, .7)) * (1 - ease.inOut(seg(t, ideia, ideia + .2)));
  const src = t < ideia ? 'lucas/lucas-pensando-preocupado.svg' : 'lucas/lucas-parado-feliz.svg';
  const s = susto(t, ideia, 18);
  pers(src, 540, 2500 - ceu * 20 + s.dy, 2400, { rot: -3 * ceu, sx: s.sx, sy: s.sy, sem: 17 });
  if (t > ideia) {
    const e = boing(t, ideia, .4, .2, 1.15, 1);
    desenha('efeitos/faiscas.svg', 540, 540, { w: 720, ax: .5, ay: .5, rot: t * 50, sx: e, sy: e, alpha: .9 });
    brilho(540, 520, 330, .6 + .2 * Math.sin(t * 20));
    desenha('efeitos/lampada-ideia.svg', 540, 540, { w: 330, ax: .5, ay: .5, sx: e, sy: e, rot: Math.sin(t * 18) * 4 * (1 - seg(t, ideia, ideia + .5)) });
    particulas(t, ideia, 540, 520, { n: 14, vel: 560, dur: .7, sem: 13 });
  }
}

// =====================================================================================  ATO 3 — A ideia
// 14 · Quarto à noite: relógio girando, desce até o Lucas fazendo força pra pensar; o fio sai pela janela
const FIO14 = caminho([[540, 1470], [760, 1180], [600, 820], [320, 520]]);
function p14(t, d, T) {
  const desce = ease.inOut(seg(t, .15, 1.35));
  let z = lerp(2.1, 1.12, desce), x = lerp(830, 540, desce), y = lerp(700, 1060, desce);
  const zt = seg(t, 2.45, d);
  if (zt > 0) { z = lerp(1.12, 7, ease.in3(zt)); x = lerp(540, 320, ease.out(zt)); y = lerp(1060, 510, ease.out(zt)); }
  camera({ z, x, y }, 1);
  desenha('cenarios/quarto-noite.svg', 0, 0, { w: 1080, h: 1920 });
  const rc = [830, 700];
  desenha('efeitos/relogio.svg', ...rc, { w: 280, ax: .5, ay: .5 });
  desenha('efeitos/relogio-ponteiro-hora.svg', ...rc, { w: 280, ax: .5, ay: .5, rot: t * 30 });
  desenha('efeitos/relogio-ponteiro-minuto.svg', ...rc, { w: 280, ax: .5, ay: .5, rot: t * 360 });
  const r = 1 + .012 * Math.sin(T * 2.6);
  desenha('personagens/lucas/lucas-deitado-sonhando.svg', 540, 1920, { w: 1080, h: 1920, ax: .5, ay: 1, sy: r });
  // fazendo força: tracinhos de esforço do lado da cabeça
  const f = seg(t, .9, 1.2) * (1 - seg(t, 2.4, 2.6));
  if (f > 0) {
    ctx.save(); ctx.strokeStyle = '#FFF3C4'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.globalAlpha = f * (.6 + .4 * Math.sin(T * 22));
    for (const l of [-1, 1]) for (let i = 0; i < 3; i++) {
      const a = (-50 + i * 30) * Math.PI / 180, cx = 540 + l * 230, cy = 1180;
      ctx.beginPath(); ctx.moveTo(cx + l * Math.cos(a) * 20, cy + Math.sin(a) * 40); ctx.lineTo(cx + l * Math.cos(a) * 62, cy + Math.sin(a) * 75); ctx.stroke();
    }
    ctx.restore();
  }
  brilho(540, 1480, 260, seg(t, 1.2, 2.0) * (.7 + .3 * Math.sin(T * 9)));
  fio(null, ease.inOut(seg(t, 1.95, 2.55)), { cache: FIO14, larg: .9, sem: 14 });
  semCamera(); vinheta(.35);
}

// 15 · Telhados à noite: pan da casa do Lucas até a da Dona Cida, o fio se desenhando e acendendo janelas
const FIO15P = [[330, 1410], [900, 1000], [1600, 1150], [2300, 950], [2910, 1410]], FIO15 = caminho(FIO15P, 40);
function p15(t, d, T) {
  const px = lerp(560, 2700, ease.inOut(seg(t, .05, 2.45)));
  let z = 1.12, x = px, y = 1060;
  const zt = seg(t, 2.4, d);
  if (zt > 0) { z = lerp(1.12, 3.6, ease.in3(zt)); x = lerp(px, 2910, ease.out(zt)); y = lerp(1060, 1410, ease.out(zt)); }
  const cam = { z, x, y };
  camera(cam, 1);
  desenha('cenarios/telhados-noite.svg', 0, 0, { w: 3240, h: 1920 });
  const prog = clamp((px + 230 - 330) / 2580);
  const ponta = fio(null, prog, { cache: FIO15, larg: 1.15, sem: 15 }) || FIO15P[0];
  // janelas acendendo quando o fio passa
  for (let i = 0; i < 9; i++) {
    const jx = 500 + i * 280, jy = 1180 + hash(i, 41) * 300, passou = (ponta[0] - jx) / 300;
    if (passou > 0) { brilho(jx, jy, 110, clamp(passou) * (1 - clamp((passou - 1.5) / 3)) * .9); estrela(jx, jy, 18 * clamp(passou), '#FFF3C4', T * 2 + i); }
  }
  brilho(2910, 1410, 260, seg(prog, .9, 1) * (.8 + .2 * Math.sin(T * 10)));
  // primeiro plano: telhado escuro com um gato que vira a cabeça seguindo o fio
  emCamera(cam, 1.35, () => {
    ctx.save(); ctx.fillStyle = '#23274F'; ctx.strokeStyle = '#2C2F45'; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.moveTo(1280, 2200); ctx.lineTo(1430, 1720); ctx.lineTo(1930, 1720); ctx.lineTo(2080, 2200); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
    const vira = ponta[0] > 1650;
    desenha('props/gato-corpo.svg', 1680, 1730, { w: 230, ax: .45, ay: .95 });
    desenha('props/gato-cabeca.svg', 1650, 1560, { w: 150, ax: .5, ay: .7, flip: vira, rot: vira ? 8 : -8 });
  });
  semCamera(); vinheta(.35);
}

// 16 · Manhã: o braço dela se espreguiça, o balão sobe um pouquinho e dá um puxão, +1
function p16(t, d, T) {
  const cam = { z: lerp(1, 1.06, t / d), x: 540, y: 900 };
  camera(cam, 1);
  ctx.fillStyle = '#F6E6CF'; ctx.fillRect(-200, -200, 1500, 2400);
  ctx.save(); ctx.fillStyle = '#FFFFFF';
  for (const [x, a] of [[80, .35], [460, .35], [760, .2]]) {
    ctx.globalAlpha = a * (.75 + .25 * Math.sin(T * 1.5 + x));
    ctx.beginPath(); ctx.moveTo(x, -20); ctx.lineTo(x + 160, -20); ctx.lineTo(x + 560, 1940); ctx.lineTo(x + 260, 1940); ctx.fill();
  }
  ctx.restore(); ctx.save(); ctx.globalAlpha = .25; ctx.fillStyle = '#FFE7B5'; ctx.fillRect(-200, -200, 1500, 2400); ctx.restore();
  const puxa = .62;
  const ang = -6 * Math.sin(seg(t, .1, 1.1) * Math.PI) - (t > puxa ? 3.5 * Math.exp(-(t - puxa) * 5) * Math.cos((t - puxa) * 18) : 0);
  const ombro = [-200, 900], pulso = rotaciona([520, 990], ombro, ang);
  const c = t < puxa ? lerp(.75, .82, t / puxa) : boing(t, puxa, .4, .82, 1.12, 1.0);
  const rb = balRot(T, 1, 3);
  balao('lilas', 'pequeno', pulso[0], pulso[1] - (t > puxa ? 10 * Math.exp(-(t - puxa) * 4) : 0), 1.3, { cresce: c, rot: rb });
  ctx.save(); ctx.translate(...ombro); ctx.rotate(ang * Math.PI / 180); ctx.translate(-ombro[0], -ombro[1]);
  desenha('closes/braco-dona-cida.svg', 0, 0, { w: 1080, h: 1920 }); ctx.restore();
  const [bx, by] = centroBalao(pulso[0], pulso[1], 1.3, c, rb);
  if (t > puxa) {
    desenha('efeitos/faiscas.svg', bx, by, { w: 480, ax: .5, ay: .5, rot: t * 40, alpha: .7 * (1 - seg(t, 1.4, 2.2)) });
    particulas(t, puxa, bx, by, { n: 10, vel: 380, dur: .7 });
    const n = sobe(t, puxa + .1, 1.3); if (n.on) numero('+1', bx + 250, by + 120 + n.dy, 190, { esc: n.esc, alpha: n.alpha });
  }
}

// 17 · Punch-in no rosto da Dona Cida: olha pro balão e depois pra câmera, sem entender
function p17(t, d, T) {
  const vira = .4, h = 3300, y = 940 + (1050 - 317) * K(h);
  const pi = seg(t, vira, vira + .15);
  const [sx, sy] = tremida(t, vira, .22, 10);
  const cam = { z: 1 + .3 * ease.out(pi) + .02 * t, x: 540, y: 900, sx, sy };
  emCamera(cam, .3, () => fundo('cenarios/cozinha-dona-cida.svg', { blur: 14, filtro: 'brightness(1.08)' }));
  camera(cam, 1);
  balao('lilas', 'pequeno', 90, 1300, 1.25, { fase: 2, alpha: 1 - pi });
  const src = t < vira ? 'dona-cida/dona-cida-parado-preocupado.svg' : 'dona-cida/dona-cida-parado-surpreso.svg';
  pers(src, 560, y, h, { rot: t < vira ? -4 : 0, sem: 18, piscar: t > vira + .3 });
  if (t > vira) { const e = boing(t, vira, .3, 0, 1.2, 1); textoGrande('?', 900, 420, 220, { esc: e, cor: '#F7C948' }); }
}

// 18 · Escola: o Lucas cochicha pra amiga, que cochicha pro outro, que cochicha pra outra; corações pulando
const SALA = [['lucas/lucas-parado-feliz.svg', null, 150], ['figurantes/figurante-09.svg', 'figurantes/figurante-09-parado-surpreso.svg', 410],
              ['figurantes/figurante-06-parado-feliz.svg', 'figurantes/figurante-06-parado-surpreso.svg', 670],
              ['figurantes/figurante-07-parado-feliz.svg', 'figurantes/figurante-07-parado-surpreso.svg', 930]];
function p18(t, d, T) {
  const cam = { z: 1.06, x: lerp(490, 590, ease.inOut(t / d)), y: 1010 };
  camera(cam, 1);
  fundo('cenarios/sala-de-aula.svg', { margem: 1.06, blur: 2 });
  const passos = [.12, .72, 1.32], dur = .6, pe = 1720, h = 840, cabecaY = pe - (1050 - 420) * K(h);
  const baloes = [];
  SALA.forEach(([feliz, surpreso, x], i) => {
    let rot = 0, dx = 0, src = feliz, dy = 0, sxx = 1, syy = 1;
    const fala = passos[i];                    // este cochicha pro próximo
    if (fala != null && t > fala && t < fala + dur) { const q = Math.sin(seg(t, fala, fala + dur) * Math.PI); rot = 9 * q; dx = 30 * q; }
    const ouve = passos[i - 1];                // este ouve o anterior
    if (ouve != null && t > ouve + .32 && t < ouve + .32 + .5 && surpreso) {
      src = surpreso; const s = susto(t, ouve + .32, 22); dy = s.dy; sxx = s.sx; syy = s.sy;
    }
    pers(src, x + dx, pe, h, { rot, dy, sx: sxx, sy: syy, sem: 20 + i });
    if (fala != null && i < 3 && t > fala + .05) {
      const q = seg(t, fala + .05, fala + .45), x1 = SALA[i + 1][2];
      const bx = lerp(x + 80, x1 - 10, ease.inOut(q)), by = cabecaY - 150 - Math.sin(q * Math.PI) * 120;
      const e = boing(t, fala + .05, .3, .2, 1.15, 1) * (1 - seg(t, fala + .55, fala + .7));
      if (e > 0) baloes.push([bx, by, e, q]);
    }
  });
  desenha('props/carteiras-escola.svg', 540, 960, { w: 1080 * 1.06, h: 1920 * 1.06, ax: .5, ay: .5 });
  for (const [bx, by, e, q] of baloes) desenha('props/balao-fala-coracao.svg', bx, by, { w: 190, ax: .3, ay: .95, sx: e, sy: e, rot: Math.sin(q * 9) * 6 });
  semCamera();
}

// 19 · Tela dividida em 3: os painéis entram, as pessoas fecham os olhos juntas e sorriem, os fios sobem
function p19(t, d, T, post) {
  ctx.fillStyle = '#FBF6EC'; ctx.fillRect(0, 0, W, H);
  const sobe = ease.in(seg(t, d - .42, d));
  post.borrao = [0, -sobe * 260];
  ctx.translate(0, sobe * 1400);
  const fecha = seg(t, 1.25, 1.37);
  const paineis = ['escola', 'cozinha', 'janelas'];
  paineis.forEach((nome, i) => {
    const e = seg(t, i * .22, i * .22 + .34), lado = i % 2 ? 1 : -1;
    const x = lado * (1 - ease.back(e)) * 1100, y = i * 640;
    ctx.save(); ctx.beginPath(); ctx.rect(x, y, 1080, 640); ctx.clip();
    const zz = 1 + .04 * t / d;
    ctx.translate(x + 540, y + 320); ctx.scale(zz, zz); ctx.translate(-540, -320);
    desenha(`cenarios/split-${nome}-acordado.svg`, 0, 0, { w: 1080, h: 640 });
    if (fecha > 0) desenha(`cenarios/split-${nome}.svg`, 0, 0, { w: 1080, h: 640, alpha: fecha });
    ctx.restore();
  });
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(0, 634, 1080, 12); ctx.fillRect(0, 1274, 1080, 12);
  if (t > 1.4) paineis.forEach((_, i) => {
    const pts = [[540 + (i - 1) * 260, i * 640 + 360], [540 + (i - 1) * 330, i * 640 - 60], [540 + (i - 1) * 120, -400 - i * 300]];
    brilho(pts[0][0], pts[0][1], 150, seg(t, 1.4, 1.6));
    fio(pts, ease.inOut(seg(t, 1.45 + i * .12, 2.3 + i * .12)), { larg: .9, sem: 30 + i });
  });
}

// 20 · Cidade vista de cima: fios chegando de toda parte na casa lilás, que pulsa
const CASA = [680, 1420];
const FIOS20 = Array.from({ length: 22 }, (_, i) => {
  const a = hash(i, 51) * 6.283, dd = 650 + 650 * hash(i, 52);
  const x0 = CASA[0] + Math.cos(a) * dd, y0 = CASA[1] + Math.sin(a) * dd * 1.25;
  const mx = (x0 + CASA[0]) / 2 + (hash(i, 53) - .5) * 360, my = (y0 + CASA[1]) / 2 + (hash(i, 54) - .5) * 360;
  return caminho([[x0, y0], [mx, my], CASA], 20);
});
function p20(t, d, T) {
  let z = 1.3 + .05 * t, x = 600, y = 1150, rot = lerp(-3, 4, t / d);
  const zt = seg(t, 2.3, d);
  if (zt > 0) { z = lerp(z, 9, ease.in3(zt)); x = lerp(600, CASA[0], ease.out(zt)); y = lerp(1150, CASA[1], ease.out(zt)); }
  camera({ z, x, y, rot }, 1);
  desenha('cenarios/cidade-de-cima.svg', 0, 0, { w: 1080, h: 1920 });
  let chegaram = 0;
  FIOS20.forEach((f, i) => {
    const t0 = i < 6 ? .05 + i * .24 : 1.5 + (i - 6) * .025, p = ease.inOut(seg(t, t0, t0 + .55));
    if (p > 0) fio(null, p, { cache: f, larg: .75, sem: 50 + i }); if (p >= 1) chegaram++;
  });
  const pulso = .5 + .5 * Math.sin(T * 9);
  brilho(...CASA, 180 + chegaram * 14 + 40 * pulso, .45 + chegaram * .025);
  semCamera(); vinheta(.4);
}

// 21 · Silêncio: tela azul-escura com o holofote, nada se mexe
function p21(t, d, T) { noite(); holofote(.9); }

// 22 · O balão enchendo de baixo pra cima, contador 1 → 12 → 87 → 340, tremendo cada vez mais; zoom através
const CONTA = [[.15, 1], [.75, 12], [1.3, 87], [1.85, 340]];
function p22(t, d, T) {
  const p = seg(t, 0, 2.5), trem = 2 + 16 * ease.in(p);
  noite(); holofote(1);
  const k = lerp(1.05, 2.9, ease.in(seg(t, .1, 2.6)));
  const sx = Math.sin(t * 77) * trem, sy = Math.cos(t * 61) * trem;
  camera({ z: 1, x: 540, y: 960, sx, sy }, 1);
  balao('lilas', 'gigante', 540, 2050, k, { rot: Math.sin(t * 5) * 2 });
  const [bx, by] = centroBalao(540, 2050, k);
  brilho(bx, by, 500 * k / 1.5, .25 + .2 * p);
  semCamera();
  let atual = 0, prev = 0, t0 = 0;
  for (const [tt, v] of CONTA) if (t >= tt) { prev = atual; atual = v; t0 = tt; }
  if (atual) {
    const q = seg(t, t0, t0 + .22), mostra = Math.round(lerp(prev, atual, ease.out(q)));
    const [ix, iy] = tremida(t, t0, .18, 12);
    numero(String(mostra), 540 + ix, 330 + iy, 230 + Math.log10(atual + 1) * 20, { esc: boing(t, t0, .28, .7, 1.2, 1) });
  }
  pinta('#B49BE0', seg(t, 2.35, d));
}

// =====================================================================================  ATO 4 — A virada
// 23 · Praça: confete revela a Dona Cida atravessando com o maior balão; todos abrem caminho e aplaudem
function p23(t, d, T) {
  const cam = { z: lerp(1.16, 1, ease.out(t / d)), x: 540, y: 900 };
  emCamera(cam, .4, () => fundo('cenarios/praca.svg', { blur: 4 }));
  camera(cam, 1);
  const lados = [['figurantes/figurante-01-comemorando-feliz.svg', 300, 140, 690], ['figurantes/figurante-04-comemorando-feliz.svg', 120, -30, 660],
                 ['figurantes/figurante-08-comemorando-feliz.svg', 760, 930, 700], ['figurantes/figurante-03-acenando-feliz.svg', 960, 1110, 620]];
  lados.forEach(([src, x0, x1, h], i) => {
    const x = lerp(x0, x1, ease.inOut(seg(t, .1, 1.4))), dy = -Math.abs(Math.sin(T * 7 + i * 1.3)) * 12;
    pers(src, x, 1560, h, { dy, sem: 30 + i, flip: i % 2 === 0 });
  });
  const src = 'dona-cida/dona-cida-acenando-feliz.svg', h = 1020;
  const a = andar(t, 0, d, 330, 600, { passo: .5, quique: 12, incl: 1.5 });
  const sobe = -Math.abs(Math.sin((t / .5) * Math.PI)) * 16;
  const m = mao(src, a.x, 1800 + a.dy + sobe, h, 'd', { rot: a.rot });
  balao('lilas', 'gigante', m[0], m[1], K(h) * 1.5, { fase: 1, incl: 4 });
  pers(src, a.x, 1800, h, { dy: a.dy + sobe, rot: a.rot, sem: 31 });
  const pula = -Math.abs(Math.sin(T * 4.2)) * 140;
  pers('figurantes/figurante-06-comemorando-feliz.svg', a.x + 280, 1860, 700, { dy: pula, sem: 32, sy: pula > -10 ? .94 : 1.03 });
  semCamera();
  confete(T, { n: 110, vel: 150 });
  explosaoConfete(t, 0, 540, 880);
  pinta('#B49BE0', 1 - seg(t, 0, .28));
}

// 24 · Close da Dona Cida emocionada, lágrima brilhante; rack focus revela o Lucas na multidão
function p24(t, d, T) {
  const rack = ease.inOut(seg(t, 1.9, 2.6));
  const cam = { z: lerp(1, 1.06, t / d), x: 540, y: 960 };
  emCamera(cam, .5, () => {
    fundo('cenarios/praca.svg', { blur: lerp(14, 2, rack) });
    for (const [src, x, h, sem] of [['figurantes/figurante-03.svg', 300, 700, 41], ['figurantes/figurante-01.svg', 960, 760, 42],
                                     ['lucas/lucas-parado-feliz.svg', 700, 600, 43], ['figurantes/figurante-08.svg', 470, 740, 44]]) {
      pers(src, x, 1640, h, { blur: lerp(12, 0, rack), sem, dy: -Math.abs(Math.sin(T * 6 + sem)) * 8 });
    }
  });
  camera(cam, 1);
  desenha('efeitos/faiscas.svg', 540, 700, { w: 900, ax: .5, ay: .5, rot: T * 15, alpha: .45 * (1 - rack) });
  const h = 4000, y = 3700, k = K(h), x = 540 - rack * 380;
  pers('dona-cida/dona-cida-parado-emocionado.svg', x, y, h, { blur: rack * 14, sem: 45, alpha: 1 - rack * .25 });
  // lágrima brilhante descendo
  const lq = seg(t, .4, 1.8);
  if (lq > 0 && lq < 1 && rack < .5) {
    const lx = x + (231 - 300) * k, ly = y - (1050 - 385) * k + ease.in(lq) * 330;
    desenha('props/lagrima.svg', lx, ly, { w: 70, ax: .5, ay: .3, alpha: 1 - seg(lq, .85, 1) });
    estrela(lx + 20, ly - 10, 18 * (.6 + .4 * Math.sin(T * 14)), '#FFFFFF', T * 4);
  }
}

// 25 · Punch-in no Lucas na multidão: olha pra câmera e dá uma piscadinha
function p25(t, d, T) {
  const pi = seg(t, .08, .23);
  const [sx, sy] = tremida(t, .08, .2, 9);
  const cam = { z: 1 + .3 * ease.out(pi) + .03 * t, x: 540, y: 940, sx, sy };
  emCamera(cam, .3, () => fundo('cenarios/praca.svg', { blur: 10 }));
  camera(cam, 1);
  const pisca = t > .75 && t < 1.25;
  pers(pisca ? 'lucas/lucas-parado-piscadinha.svg' : t < .35 ? 'lucas/lucas-parado-feliz.svg' : 'lucas/lucas-parado-alegre.svg', 540, 2050, 2000, { sem: 46, piscar: false });
  if (pisca) { const e = boing(t, .75, .3, 0, 1.2, 1); estrela(780, 760, 46 * e, '#FFF3C4', T * 3); particulas(t, .75, 780, 760, { n: 8, vel: 300, dur: .5 }); }
  emCamera(cam, 1.5, () => {
    pers('figurantes/figurante-01.svg', -80, 2500, 2100, { blur: 14, sem: 47, piscar: false });
    pers('figurantes/figurante-04.svg', 1180, 2500, 2000, { blur: 14, sem: 48, piscar: false, flip: true });
  });
}

// 26 · Lição na noite com bokeh, frase por frase
const LICAO = [['Pensar em alguém', 760, 96, .3], ['não custa nada.', 864, 96, 1.6], ['Mas pra quem', 1080, 96, 3.8], ['tá sozinho,', 1184, 96, 4.8],
               ['muda tudo.', 1340, 128, 5.9]];
function p26(t, d, T) {
  camera({ z: lerp(1.04, 1.12, t / d), x: 540 + 30 * Math.sin(t * .4), y: 960 - 20 * t }, 1);
  fundo('cenarios/noite-bokeh.svg', { margem: 1.15 });
  emCamera({ z: lerp(1.04, 1.2, t / d), x: 540 - 40 * t, y: 960 }, 1, () => fundo('cenarios/noite-bokeh.svg', { margem: 1.4, blur: 6, alpha: .35 }));
  semCamera();
  for (const [txt, y, tm, t0] of LICAO) if (t > t0) {
    const e = boing(t, t0, .35, .8, 1.06, 1), amarelo = txt === 'muda tudo.';
    if (amarelo) { brilho(540, y - 40, 420, .35 + .1 * Math.sin(T * 5)); desenha('efeitos/faiscas.svg', 540, y - 40, { w: 760, ax: .5, ay: .5, rot: T * 20, alpha: .5 * seg(t, t0, t0 + .4) }); }
    textoGrande(txt, 540, y, tm, { esc: e, alpha: seg(t, t0, t0 + .2), cor: amarelo ? '#F7C948' : '#FFFFFF' });
    if (amarelo) particulas(t, t0, 540, y - 40, { n: 14, vel: 520, dur: .9, sem: 26 });
  }
}

// 27 · O Lucas bem perto da câmera, estende o balão pra quem está assistindo; "boing" no fim da frase
function p27(t, d, T) {
  const cam = { z: lerp(1, 1.1, ease.inOut(t / d)), x: 560, y: 900 };
  emCamera(cam, .3, () => fundo('cenarios/rua.svg', { blur: 12 }));
  camera(cam, 1);
  const src = 'lucas/lucas-acenando-alegre.svg', h = 2000, x = 470, y = 2150;
  const estende = ease.inOut(seg(t, .4, 2.2));
  const acena = t > 3.0 && t < 4.6 ? Math.sin((t - 3) * 14) * 2.5 * Math.sin(seg(t, 3, 4.6) * Math.PI) : 0;   // "comenta o nome"
  const rot = -2 * estende + acena;
  const m = mao(src, x, y, h, 'd', { rot });
  const c = lerp(1, 1.3, estende) * (t > 5.1 ? boing(t, 5.1, .4, .85, 1.18, 1) : 1);
  const rb = -14 * estende + balRot(T, 2, 3);
  balao('coral', 'medio', m[0], m[1], 1, { cresce: c, rot: rb });
  pers(src, x, y, h, { sem: 50, rot });
  const [bx, by] = centroBalao(m[0], m[1], 1, c, rb);
  if (t > 5.1) { particulas(t, 5.1, bx, by, { n: 12, vel: 460, dur: .7 }); brilho(bx, by, 260, .5 * (1 - seg(t, 5.1, 6.2))); }
}

// =====================================================================================  linha do tempo
export const PLANOS = [
  { n: 1, ini: 0.0, fim: 1.8, fn: p1 },
  { n: 2, ini: 1.8, fim: 4.0, fn: p2, saida: 'whip-direita' },
  { n: 3, ini: 4.0, fim: 5.6, fn: p3, entrada: 'whip-direita', saida: 'whip-direita' },
  { n: 4, ini: 5.6, fim: 7.2, fn: p4, entrada: 'whip-direita' },
  { n: 5, ini: 7.2, fim: 9.4, fn: p5, saida: 'whip-cima' },
  { n: 6, ini: 9.4, fim: 11.6, fn: p6, entrada: 'whip-cima' },
  { n: 7, ini: 11.6, fim: 13.0, fn: p7 },
  { n: 8, ini: 13.0, fim: 15.0, fn: p8 },
  { n: 9, ini: 15.0, fim: 17.2, fn: p9, saida: 'escurecer' },
  { n: 10, ini: 17.2, fim: 19.6, fn: p10, entrada: 'escurecer' },
  { n: 11, ini: 19.6, fim: 22.0, fn: p11, saida: 'whip-esquerda' },
  { n: 12, ini: 22.0, fim: 23.4, fn: p12, entrada: 'whip-esquerda' },
  { n: 13, ini: 23.4, fim: 25.0, fn: p13, saida: 'flash' },
  { n: 14, ini: 25.0, fim: 28.0, fn: p14, entrada: 'flash' },
  { n: 15, ini: 28.0, fim: 31.0, fn: p15, saida: 'escurecer' },
  { n: 16, ini: 31.0, fim: 33.4, fn: p16, entrada: 'escurecer' },
  { n: 17, ini: 33.4, fim: 35.0, fn: p17, saida: 'whip-direita' },
  { n: 18, ini: 35.0, fim: 37.2, fn: p18, entrada: 'whip-direita' },
  { n: 19, ini: 37.2, fim: 40.0, fn: p19 },
  { n: 20, ini: 40.0, fim: 43.0, fn: p20, saida: 'escurecer' },
  { n: 21, ini: 43.0, fim: 44.2, fn: p21 },
  { n: 22, ini: 44.2, fim: 47.0, fn: p22 },
  { n: 23, ini: 47.0, fim: 51.0, fn: p23 },
  { n: 24, ini: 51.0, fim: 54.0, fn: p24 },
  { n: 25, ini: 54.0, fim: 56.0, fn: p25, saida: 'escurecer' },
  { n: 26, ini: 56.0, fim: 64.0, fn: p26, entrada: 'escurecer', saida: 'escurecer', semLegenda: true },
  { n: 27, ini: 64.0, fim: 72.0, fn: p27, entrada: 'escurecer', saida: 'fim' },
];

// Legenda palavra por palavra (sem narração ainda: cada fala ocupa o tempo do seu plano no roteiro).
// [início, fim, texto] — *palavra* fica amarela.
export const LEGENDAS = [
  [0.15, 3.35, '*Nesse lugar*, todo mundo nasce com um *balão* preso no *pulso*.'],
  [3.4, 4.3, 'E ele *enche*…'],
  [4.35, 6.3, '…toda vez que alguém *pensa* em você.'],
  [7.3, 9.35, 'Gente muito *querida* anda com balão *gigante*.'],
  [9.5, 11.5, 'Tem criança que quase sai *voando*.'],
  [11.75, 12.95, 'Mas tinha a *Dona Cida*.'],
  [15.2, 17.1, 'O balão mais *murcho* da cidade.'],
  [17.35, 19.5, 'Morava *sozinha*. Os filhos, *longe*.'],
  [19.7, 21.9, 'Ela escondia o balão na *bolsa*, pra ninguém *ver*.'],
  [22.15, 23.3, 'Mas o *Lucas* viu.'],
  [23.5, 24.9, 'E teve uma *ideia*.'],
  [25.1, 27.95, 'Toda noite, antes de dormir, ele *pensava* nela. Um minuto *inteiro*.'],
  [28.4, 29.6, 'De *propósito*.'],
  [31.1, 33.25, 'O balão dela começou a *encher*.'],
  [35.1, 36.6, 'Ele contou pros *amigos*.'],
  [37.3, 39.9, 'Os amigos, pros *pais*. Os pais, pros *vizinhos*.'],
  [40.1, 42.85, 'E a cidade *inteira* começou a pensar nela.'],
  [43.1, 44.15, 'Um mês *depois*…'],
  [47.2, 50.85, '…a Dona Cida atravessou a praça com o *maior balão* de todos.'],
  [51.2, 53.8, 'E ninguém nunca contou pra ela *por quê*.'],
  [56.3, 59.4, 'Pensar em alguém não custa nada.'],
  [59.8, 63.4, 'Mas pra quem tá sozinho, *muda tudo*.'],
  [64.4, 66.9, 'Em quem você *pensou* hoje?'],
  [67.2, 69.0, 'Comenta o *nome*.'],
];

const LUCAS = ['parado-feliz', 'parado-surpreso', 'pensando-preocupado', 'pensando-preocupado-fechado', 'parado-piscadinha', 'acenando-feliz', 'parado-alegre', 'parado-alegre-fechado', 'acenando-alegre', 'acenando-alegre-fechado',
               'sorvete-feliz', 'sorvete-neutro', 'sorvete-surpreso', 'deitado-sonhando'].map((s) => `${P}lucas/lucas-${s}.svg`);
const CIDA = ['parado-preocupado', 'parado-preocupado-fechado', 'parado-feliz', 'parado-fechado', 'parado-surpreso', 'triste-triste', 'acenando-feliz',
              'parado-emocionado'].map((s) => `${P}dona-cida/dona-cida-${s}.svg`);
const FIG = [];
for (let i = 1; i <= 9; i++) FIG.push(`figurantes/figurante-0${i}.svg`, `figurantes/figurante-0${i}-fechado.svg`);
FIG.push(...['01-parado-feliz', '03-parado-feliz', '08-parado-feliz', '04-parado-surpreso', '04-parado-neutro', '09-parado-surpreso', '06-parado-feliz',
             '06-parado-surpreso', '07-parado-feliz', '07-parado-surpreso', '01-comemorando-feliz', '04-comemorando-feliz', '08-comemorando-feliz',
             '06-comemorando-feliz', '03-acenando-feliz', '05-parado-feliz', '02-comemorando'].map((s) => `figurantes/figurante-${s}.svg`));
const BALOES = [];
for (const c of ['coral', 'amarelo', 'menta', 'lilas', 'azul', 'rosa']) for (const t of ['murcho', 'pequeno', 'medio', 'grande', 'gigante']) BALOES.push(`efeitos/balao/balao-${c}-${t}.svg`);
export const ASSETS = [
  ...LUCAS, ...CIDA, ...FIG.map((f) => P + f), ...BALOES,
  ...['maternidade', 'praca', 'rua', 'esquina', 'cozinha-dona-cida', 'cozinha-dona-cida-sem-mesa', 'quarto-noite', 'telhados-noite', 'cidade-de-cima',
      'noite-bokeh', 'sala-de-aula', 'split-escola', 'split-cozinha', 'split-janelas', 'split-escola-acordado', 'split-cozinha-acordado',
      'split-janelas-acordado'].map((c) => `cenarios/${c}.svg`),
  ...['close-pulso-dona-cida-noite', 'bebe-dormindo', 'bebe-sorrindo', 'bebe-braco', 'braco-dona-cida'].map((c) => `closes/${c}.svg`),
  ...['ceu-de-baloes', 'faiscas', 'pop', 'lupa', 'lampada-ideia', 'relogio', 'relogio-ponteiro-hora', 'relogio-ponteiro-minuto'].map((e) => `efeitos/${e}.svg`),
  ...['bolsa', 'sorvete', 'exclamacao', 'balao-fala-coracao', 'folha-seca', 'gato-corpo', 'gato-cabeca', 'xicara', 'lagrima', 'mesa-cozinha',
      'carteiras-escola'].map((p) => `props/${p}.svg`),
];
