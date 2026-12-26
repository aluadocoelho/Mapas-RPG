/* Armazém e ferragem: sacos, mochilas, rolos, cordas, luz, tenda, panos e as peças de ferro. */
(function (M) {
  'use strict'; const TAU = Math.PI * 2, PI = Math.PI;
  const usa = (k, forma, p, t) => k.em(t || {}, () => M.MODELOS[forma](k, p || {})); M.usa = usa; // um modelo dentro de outro
  // rolo deitado ao longo de x, com duas tiras
  const rolo = (k, m, t, r, L, tira, op = {}) => { k.peca(m, t, { gravura: !!op.gravura }); k.em({ rz: PI / 2 }, () => k.torno([[.001, -L], [r * .5, -L], [r * .9, -L + .02], [r, -L + .08], [r, L - .08], [r * .9, L - .02], [r * .5, L], [.001, L]], { n: 14 })); k.peca(m, op.miolo || t); for (const s of [1, -1]) k.em({ x: s * L, rz: PI / 2 }, () => k.em({ rx: 0 }, () => k.tubo(Array.from({ length: 25 }, (_, i) => { const a = i / 24 * TAU * 2.2, q = r * .82 * (1 - i / 30); return [Math.cos(a) * q, s * -.015, Math.sin(a) * q]; }), .02, { n: 4 }))); if (tira) for (const s of [1, -1]) { k.peca('couro', tira); k.em({ x: s * L * .5, ry: PI / 2 }, () => k.toro(r * 1.03, .035, { n: 18, m: 4, achata: 1.8 })); k.peca('metal', 'latao'); k.em({ x: s * L * .5, z: r * 1.04, y: r * .2 }, () => k.caixa(.13, .13, .04, .01)); } };
  const espiral = (k, t, R, r, v, op = {}) => { const S = k.sorte(op.s || 3), J = Array.from({ length: v + 2 }, () => S.entre(-.06, .06)); k.peca(op.m || 'corda', t).tubo(Array.from({ length: v * 18 + 1 }, (_, i) => { const q = i / 18, a = q * TAU, j = Math.floor(q), f = q - j, w = R * (1 + J[j] + (J[j + 1] - J[j]) * f) + (op.cone || 0) * q; return [Math.cos(a) * w, q * r * (op.passo || 1.7), Math.sin(a) * w]; }), r, { n: 5 }); };
  M.rolo = rolo; M.espiral = espiral;

  /* p: { tinta, aberto, conteudoT, conteudoM, graos (tinta), grao: 'bola'|'gema'|'fio', cordaT, remendo, etiqueta, e (largura), marca } */
  M.MODELOS.saco = (k, p) => {
    const ti = p.tinta || 'panoCru', w = p.e || 1, ab = p.aberto, G = ab ? [[.001, 0], [.5, .02], [.7, .3], [.72, .7], [.66, 1], [.7, 1.1], [.62, 1.1], [.6, .96]] : [[.001, 0], [.5, .02], [.7, .3], [.72, .7], [.56, 1.04], [.26, 1.2], [.24, 1.26], [.4, 1.42], [.46, 1.5], [.3, 1.44], [.001, 1.36]], S = k.sorte(p.s || 2);
    if (p.marca) k.gravura(64, 64, g => { g.lineWidth = 4; g.strokeRect(14, 18, 36, 30); g.beginPath(); g.arc(32, 33, 8, 0, TAU); g.fill(); });
    k.peca('tecido', ti, { gravura: !!p.marca }).superficie((s, t) => { const x = t * (G.length - 1), i = Math.min(G.length - 2, Math.floor(x)), f = x - i, r = G[i][0] + (G[i + 1][0] - G[i][0]) * f, y = G[i][1] + (G[i + 1][1] - G[i][1]) * f, a = s * TAU + PI / 2, lu = 1 + .06 * Math.sin(a * 3 + y * 4) * Math.sin(Math.min(1, y) * PI); return [Math.cos(a) * r * lu * w, y, -Math.sin(a) * r * lu * w * .86]; }, 22, (G.length - 1) * 3, { uv: (s, t) => [(s - .5) * 3 + .5, t * 1.8 - .1] });
    if (ab) { k.peca(p.conteudoM || 'organico', p.conteudoT || 'papel'); k.em({ y: .9, ex: w, ez: .86 }, () => k.esfera(.62, { alto: .42, n: 16, m: 8 })); if (p.graos) { k.peca(p.graoM || 'organico', p.graos); k.em({ y: 1.1 }, () => k.monte(p.nGraos || 16, .5 * w, (i, R, h) => k.em({ y: h * .12 - .03 }, () => p.grao === 'gema' ? k.gema(.07, { n: 5 }) : p.grao === 'fio' ? k.haste([0, 0, 0], [.16, .03, 0], .016, { n: 4 }) : k.esfera(.06, { n: 6, m: 4 })), 5)); } }
    else { k.peca('corda', p.cordaT || 'madeira'); k.em({ y: 1.23, rx: PI / 2 }, () => k.toro(.27 * w, .04, { n: 16, m: 5 })); k.peca('corda', p.cordaT || 'madeira').tubo(k.curva([[.24 * w, 1.23, .1], [.5 * w, 1.1, .2], [.56 * w, .86, .26]], 8), .03, { n: 4 }); }
    if (p.remendo) { k.peca('tecido', p.remendo); k.em({ x: -.3 * w, y: .5, z: .58, ry: -.45, rz: .2 }, () => k.caixa(.3, .26, .03)); } if (p.etiqueta) { k.peca('papel', p.etiqueta); k.em({ x: .6 * w, y: .8, z: .3, rz: -.3, ry: .9 }, () => k.placa([[-.1, -.16], [.1, -.16], [.1, .1], [0, .2], [-.1, .1]], .015)); }
    return { rot: [.3, -.4, 0] };
  };
  /* p: { tinta, tiraT, extras: ['rolo', 'tocha', 'corda', 'panela', 'alaude', 'frasco', 'mascara', 'pa'], roloT } */
  M.MODELOS.mochila = (k, p) => {
    const ti = p.tinta || 'couro', tr = p.tiraT || 'couroPreto', X = p.extras || [], tem = n => X.includes(n);
    k.peca('couro', ti).torno([[.001, 0], [.6, 0], [.7, .1], [.74, 1.15], [.62, 1.48], [.001, 1.56]], { n: 18, achata: .62 });
    k.peca('couro', p.abaT || ti).superficie((s, t) => { const a = PI * (.08 + .84 * s), r = .76 - .1 * t * t; return [Math.cos(a) * r * (1 - .2 * (1 - t) * (1 - t)), 1.56 - .04 * (1 - t) - t * .86 + .06 * Math.sin(t * PI), Math.sin(a) * r * .65 * Math.min(1, .25 + t * 2.4)]; }, 14, 8, { dupla: true, grossura: .03 });
    for (const s of [1, -1]) { k.peca('couro', tr).tubo(Array.from({ length: 9 }, (_, i) => { const t = i / 8; return [s * .26, 1.5 - t * 1.15, .1 + .4 * Math.min(1, .25 + t * 2.4) * (1 - .02 * t) + .04]; }), .045, { n: 4, achata: .4 }); k.peca('metal', 'latao'); k.em({ x: s * .26, y: .62, z: .5 }, () => k.caixa(.16, .14, .05, .015)); k.peca('couro', p.bolsoT || ti); k.em({ x: s * .74, y: .42 }, () => k.caixa(.24, .6, .44, .08)); k.peca('couro', tr).tubo(k.curva([[s * .3, 1.45, -.36], [s * .38, 1.2, -.62], [s * .4, .6, -.66], [s * .36, .12, -.4]], 12), .05, { n: 4, achata: .4 }); }
    k.peca('couro', tr).tubo(k.curva([[-.16, 1.56, -.1], [-.1, 1.76, -.12], [.1, 1.76, -.12], [.16, 1.56, -.1]], 8), .035, { n: 5 });
    if (tem('rolo')) k.em({ y: 1.82, z: 0 }, () => rolo(k, 'tecido', p.roloT || 'panoVerde', .27, .78, tr));
    if (tem('tocha')) usa(k, 'tocha', { apagada: 1 }, { x: -.92, y: .1, z: -.05, rz: .12, e: .62 }); if (tem('pa')) { k.peca('madeira', 'madeira').haste([.95, .1, -.1], [.9, 2.1, -.1], .045); k.peca('aco', 'ferro'); k.em({ x: .9, y: 2.1, z: -.1 }, () => k.placa([[-.2, 0], [.2, 0], [.22, .4], [0, .62], [-.22, .4]], .04, { bisel: .03 })); }
    if (tem('corda')) k.em({ x: .92, y: .5, z: .12, rz: PI / 2, ry: .2 }, () => { espiral(k, 'panoCru', .3, .05, 4); }); if (tem('panela')) usa(k, 'vaso', { perfil: 'panela', mat: 'metal', tinta: 'acoNegro', arco: 'ferro' }, { x: -.2, y: .05, z: -.8, e: .5, rx: -.2 });
    if (tem('alaude')) usa(k, 'alaude', {}, { x: .1, y: .2, z: -.62, e: .72, rz: -.3 }); if (tem('frasco')) usa(k, 'frasco', { liquidoT: 'luzVerde' }, { x: -.92, y: .12, z: .1, e: .36 }); if (tem('vela')) usa(k, 'vela', {}, { x: -.95, y: .1, z: .1, e: .6 }); if (tem('amuleto')) usa(k, 'amuleto', { forma: 'sol', metalT: 'ouro', cordao: 1, correnteT: 'ouro' }, { x: 0, y: .1, z: .56, e: .42 }); if (tem('incenso')) usa(k, 'vaso', { perfil: 'pote', mat: 'metal', tinta: 'latao', tampa: 'tampa' }, { x: .95, y: .1, z: .2, e: .55 }); if (tem('mascara')) usa(k, 'mascara', {}, { x: -.9, y: .9, z: .2, e: .5, ry: -.9 });
    return { rot: [.25, -.5, 0] };
  };
  // p: { tinta, tiraT, padrao, almofada }: saco de dormir enrolado; cobertor dobrado (dobras: n)
  M.MODELOS.rolo = (k, p) => {
    if (p.padrao) k.gravura(128, 128, M.PADROES[p.padrao]);
    if (p.dobras) { for (let i = 0; i < p.dobras; i++) { k.peca('tecido', i % 2 ? p.tinta2 || p.tinta : p.tinta, { gravura: false }); k.em({ y: i * .2, ry: (i % 2 ? .05 : -.03) }, () => k.caixa(1.7 - i * .04, .2, 1.2, .09)); } k.peca('tecido', p.barra || 'panoCru'); for (let i = 0; i < 12; i++) k.haste([-.78 + i * .14, .02, .6], [-.78 + i * .14 + .02, -.08, .74], .022, { n: 4 }); k.peca('corda', 'madeira'); k.em({ y: p.dobras * .1 - .1, x: .3, ry: PI / 2 }, () => k.toro(.64, .03, { n: 4, m: 4, alto: p.dobras * .175 })); return { rot: [.5, -.6, 0] }; }
    rolo(k, 'tecido', p.tinta || 'panoVerde', .46, .95, p.tiraT || 'couro', { miolo: p.miolo || 'panoCru' }); if (p.almofada) { k.peca('tecido', p.almofada); k.em({ y: .5, ex: 1.5, ey: .5, ez: .8, rz: .08 }, () => k.esfera(.42, { n: 12, m: 8 })); }
    return { rot: [.35, -.55, 0] };
  };
  // p: { tinta, r, voltas, borla, gancho, m }: rolo de corda amarrado
  M.MODELOS.corda = (k, p) => {
    const r = p.r || .075, v = p.voltas || 5, t = p.tinta || 'madeiraClara', H = v * r * 1.7; espiral(k, t, .72, r, v, { m: p.m }); espiral(k, t, .6, r, v, { m: p.m, s: 9 });
    for (const a of [.6, 3.7]) { k.peca(p.m || 'corda', p.lacoT || t); k.em({ x: Math.cos(a) * .66, z: Math.sin(a) * .66, y: H / 2, ry: -a }, () => k.toro(.16, r * .8, { n: 12, m: 5, alto: (H / 2 + r) / .16 })); }
    k.peca(p.m || 'corda', t).tubo(k.curva([[.72, H, 0], [.9, H + .1, .3], [.8, H * .4, .7], [.9, .02, .9], [1.0, .02, .95]], 16), r, { n: 5 }); if (p.borla) { k.peca('tecido', p.borla); k.em({ x: 1.0, y: .02, z: .95, rz: -PI / 2 }, () => k.torno([[.06, 0], [.1, .05], [.12, .3], [.001, .32]], { n: 8 })); }
    if (p.gancho) { k.peca('metal', 'ferro'); k.em({ x: 1.02, y: .1, z: .95, rz: -1.1, e: 1.5 }, () => { k.cil(.05, 0, .5, { n: 6 }); k.em({ y: .0 }, () => k.toro(.1, .03, { n: 10, m: 4 })); for (let i = 0; i < 3; i++) k.em({ y: .5, ry: i / 3 * TAU }, () => k.tubo(k.curva([[0, 0, 0], [.2, .16, 0], [.34, .02, 0], [.3, -.16, 0]], 10), q => .05 - .03 * q, { n: 5 })); }); k.peca('aco', 'ferro'); for (let i = 0; i < 3; i++) k.em({ x: -.25 + i * .16, y: .05, z: -.1 + i * .1, rz: PI / 2 + .2 * i, ry: .5 }, () => { k.torno([[.001, 0], [.035, .06], [.06, .5], [.001, .5]], { n: 4, liso: false }); k.em({ y: .56 }, () => k.toro(.07, .02, { n: 8, m: 4 })); }); }
    return { rot: [.6, -.4, 0] };
  };
  // tocha acesa (ou apagada, na mochila)
  M.MODELOS.tocha = (k, p) => {
    k.peca('madeira', 'madeira').torno([[.001, 0], [.07, 0], [.09, 1.5], [.11, 2.2], [.001, 2.2]], { n: 7, liso: false }); k.peca('tecido', 'couroPreto').torno([[.11, 1.85], [.2, 1.95], [.24, 2.3], [.2, 2.6], [.1, 2.7], [.001, 2.7]], { n: 9 }); M.amarra(k, 'panoCru', 1.9, 2.5, .24, 3); M.amarra(k, 'couro', .15, .7, .085, 6, 'couro');
    if (p.apagada) return {}; k.em({ y: 2.5 }, () => k.chama(1.25, { movel: 1 })); return { luz: 'luzFogo', rot: [.1, -.3, -.3], moveis: [{ pivo: [0, 2.5, 0], gira: t => [Math.sin(t * 6.1) * .07, t * 1.3, Math.sin(t * 4.7) * .09] }] };
  };
  M.MODELOS.vela = (k, p) => {
    k.peca('metal', 'latao').torno([[.001, 0], [.5, 0], [.62, .1], [.56, .12], [.44, .04], [.18, .06], [.2, .2], [.001, .2]], { n: 18 }); k.peca('metal', 'latao'); k.em({ x: .7, y: .1 }, () => k.toro(.14, .03, { n: 12, m: 5 }));
    k.peca('organico', 'cera').torno([[.17, .1], [.17, 1.2], [.15, 1.3], [.1, 1.26], [.001, 1.22]], { n: 12 }); k.peca('organico', 'cera'); for (const [a, l] of [[.4, .5], [2.6, .8], [4.4, .35]]) k.tubo([[Math.cos(a) * .15, 1.3, Math.sin(a) * .15], [Math.cos(a) * .19, 1.2, Math.sin(a) * .19], [Math.cos(a) * .19, 1.26 - l, Math.sin(a) * .19]], q => .04 + .02 * q, { n: 5 }); k.peca('corda', 'couroPreto').haste([0, 1.22, 0], [.01, 1.36, 0], .015, { n: 4 });
    k.em({ y: 1.33 }, () => k.chama(.5, { movel: 1 })); return { luz: 'luzAmarela', rot: [.25, -.4, 0], moveis: [{ pivo: [0, 1.33, 0], gira: t => [Math.sin(t * 5.3) * .06, t, Math.sin(t * 4.1) * .08] }] };
  };
  M.MODELOS.lanterna = (k, p) => {
    const me = p.metalT || 'latao'; k.peca('metal', me).torno([[.001, 0], [.5, 0], [.54, .06], [.5, .2], [.42, .24], [.001, .24]], { n: 8, liso: false }); k.peca('organico', 'cera').cil(.1, .24, .5, { n: 8 }); k.em({ y: .5 }, () => k.chama(.5, { movel: 1 }));
    k.peca('vidro', 'vidro').torno([[.4, .24], [.4, 1.2]], { n: 8, liso: false }); k.peca('metal', me); k.gira(4, () => k.em({ x: .41 * Math.cos(PI / 8), z: 0 }, () => k.caixa(.05, 2, .07)), { y: .72, e: .5, ry: PI / 8 }); k.peca('metal', me); k.em({ y: .72, ry: PI / 8 + PI / 4 * 3 }, () => k.torno([[.43, -.46], [.43, .46]], { n: 8, liso: false, de: 0, ate: .42 }));
    k.peca('metal', me).torno([[.5, 1.2], [.54, 1.24], [.3, 1.56], [.2, 1.6], [.22, 1.7], [.001, 1.76]], { n: 8, liso: false }); k.peca('metal', 'ferro'); k.em({ y: 1.9 }, () => k.toro(.17, .03, { n: 14, m: 5 })); k.peca('tecido', 'panoPreto'); for (let i = 0; i < 4; i++) k.em({ ry: i / 4 * TAU + PI / 8, y: 1.42 }, () => k.em({ x: .42, rz: .62 }, () => k.caixa(.02, .12, .1)));
    return { luz: 'luzAmarela', rot: [.2, -.25, 0], moveis: [{ pivo: [0, .5, 0], gira: t => [Math.sin(t * 5.3) * .06, t, Math.sin(t * 4.1) * .08] }] };
  };
  // pederneira: caixinha de isca, pedra e fuzil
  M.MODELOS.pederneira = (k, p) => {
    k.peca('metal', 'latao'); k.em({ y: .15 }, () => k.caixa(1.3, .3, .9, .05)); k.peca('tecido', 'panoPreto'); k.em({ y: .3 }, () => k.caixa(1.16, .02, .76)); k.peca('metal', 'latao'); k.em({ y: .52, z: -.62, rx: -1 }, () => k.caixa(1.3, .06, .9, .03));
    k.peca('pelo', 'madeiraClara'); k.em({ x: -.3, y: .32, ey: .5 }, () => k.esfera(.28, { n: 9, m: 5, liso: false })); k.peca('pedra', 'pedra'); k.em({ x: .3, y: .42, z: .1, rz: .5 }, () => k.gema(.2, { n: 5, alto: .12, baixo: .1 })); k.peca('aco', 'ferro'); k.em({ x: .1, y: .36, z: 0, rx: PI / 2 + .2 }, () => k.anel(.3, .05, .04, { n: 20, de: .1, ate: .9, f: q => .5 + .5 * Math.sin(q * PI) })); k.peca('luz', 'luzFogo'); for (const [x, y, z] of [[.5, .62, .2], [.62, .74, .12], [.44, .8, .3]]) k.em({ x, y, z }, () => k.estrela(.06, .02, .02));
    return { rot: [.5, -.5, 0], luz: 'luzFogo' };
  };
  // tenda para dois
  M.MODELOS.tenda = (k, p) => {
    const ti = p.tinta || 'panoCru', H = 1.5, W = 1.25, Z = 1.3; for (const s of [1, -1]) k.peca('tecido', ti).superficie((u, t) => { const x = s * (u * W + .0), y = H * (1 - u) - .12 * Math.sin(u * PI) * Math.sin(t * PI); return [x, y, (s > 0 ? 1 - t : t) * 2 * Z - Z]; }, 8, 8, { dupla: true, grossura: .025 });
    k.peca('tecido', ti).tri([-W, 0, -Z], [W, 0, -Z], [0, H, -Z]).tri([W, 0, -Z + .01], [-W, 0, -Z + .01], [0, H, -Z + .01]); k.peca('tecido', p.abaT || 'madeiraClara').tri([-W, 0, Z], [-.1, 0, Z], [0, H, Z]).tri([-.1, 0, Z - .01], [-W, 0, Z - .01], [0, H, Z - .01]); k.peca('tecido', p.abaT || 'madeiraClara').superficie((u, t) => [W * (1 - .3 * u) * (1 - t) + .0, H * t, Z + .3 * u * (1 - t) * Math.sin(u * 2.5)], 4, 6, { dupla: true });
    k.peca('tecido', 'panoPreto').tri([-.1, 0, Z - .3], [W * .8, 0, Z - .3], [0, H * .96, Z - .3]); k.peca('madeira', 'madeira'); for (const z of [Z, -Z]) k.haste([0, 0, z], [0, H + .25, z], .04); k.peca('corda', 'madeiraClara'); for (const z of [Z, -Z]) k.haste([0, H + .12, z], [0, 0, z + Math.sign(z) * .9], .016, { n: 4 }); k.peca('madeira', 'madeiraEscura'); for (const z of [Z, -Z]) { k.haste([0, -.05, z + Math.sign(z) * .86], [0, .18, z + Math.sign(z) * .96], .035); for (const s of [1, -1]) k.haste([s * W, -.05, z * .9], [s * (W + .1), .15, z * .9], .035); }
    if (p.remendo) { k.peca('tecido', p.remendo); k.em({ x: .62, y: .8, z: -.3, rz: -.88 }, () => k.caixa(.03, .3, .34)); }
    return { rot: [.3, -.65, 0] };
  };
  // peça de pano enrolada na tábua, com a ponta solta. p: { tinta, padrao, fitaT, outra }
  M.MODELOS.pano = (k, p) => {
    if (p.padrao) k.gravura(128, 128, M.PADROES[p.padrao]); const um = (t, y, ry) => k.em({ y, ry }, () => { k.peca('tecido', t, { gravura: !!p.padrao }); k.em({ rz: PI / 2 }, () => k.torno([[.001, -.9], [.3, -.9], [.34, -.86], [.34, .86], [.3, .9], [.001, .9]], { n: 14, achata: 1.5 })); k.peca('madeira', 'madeiraClara'); k.em({ rz: PI / 2 }, () => k.cil(.1, -1, 1, { n: 6, achata: 3 })); });
    um(p.tinta || 'panoRoxo', .22, 0); if (p.outra) um(p.outra, .64, .25); k.peca(p.brilho ? 'couro' : 'tecido', p.tinta || 'panoRoxo', { gravura: !!p.padrao }).superficie((s, t) => [(s - .5) * 1.7, .2 * (1 - t) * (1 - t) + .04 * Math.sin(s * 9 + t * 5) * t, .48 + t * 1.1 + .05 * Math.sin(s * 7)], 12, 8, { dupla: true, grossura: .02 });
    k.peca('tecido', p.fitaT || 'ouro'); k.em({ x: .45, y: .22, ry: PI / 2 }, () => k.toro(.36, .03, { n: 16, m: 4, achata: 2.5, alto: .98 })); return { rot: [.5, -.6, 0] };
  };

  // ---------- ferragem
  M.MODELOS['pe-de-cabra'] = (k, p) => { k.peca('metal', p.tinta || 'ferro').tubo([[.06, 0, 0], [0, .2, 0], [0, 2.6, 0], ...k.curva([[0, 2.6, 0], [.05, 2.95, 0], [.3, 3.12, 0], [.52, 2.95, 0], [.56, 2.7, 0]], 12)], t => t > .97 ? .03 : .075, { n: 6, liso: false }); k.peca('aco', 'aco'); k.em({ x: .03, y: .1, rz: -.28 }, () => k.caixa(.16, .34, .05, .02)); k.peca('tecido', 'panoVermelho').cil(.08, 1.1, 1.9, { n: 6, liso: false }); return {}; };
  const chave = (k, me, t) => k.em(t, () => { k.peca('metal', me).cil(.035, 0, .7, { n: 6 }); k.peca('metal', me); k.em({ y: .86 }, () => k.toro(.17, .04, { n: 14, m: 5 })); k.peca('metal', me).placa([[.03, .02], [.22, .02], [.22, .1], [.14, .1], [.14, .16], [.22, .16], [.22, .24], [.03, .24]], .05); }); M.chave = chave;
  M.MODELOS.fechadura = (k, p) => {
    const me = p.metalT || 'latao'; k.gravura(64, 64, g => { g.beginPath(); g.arc(32, 26, 8, 0, TAU); g.fill(); g.fillRect(28, 28, 8, 22); g.lineWidth = 3; g.strokeRect(6, 6, 52, 52); });
    k.peca('metal', me, { gravura: true }).superficie((s, t) => [(s - .5) * 1.1, t * 1.0, .206], 2, 2); k.peca('metal', me); k.em({ y: .5 }, () => k.caixa(1.2, 1.04, .4, .08)); k.peca('metal', 'ferro'); k.em({ y: 1.0 }, () => k.toro(.36, .075, { n: 20, m: 7, de: 0, ate: .5, alto: 1.3 })); M.rebites(k, 'ferro', [[-.5, .1, .21], [.5, .1, .21], [-.5, .9, .21], [.5, .9, .21]], .045);
    k.peca('metal', 'ferro'); k.em({ x: .95, y: .3 }, () => k.toro(.2, .025, { n: 14, m: 4 })); chave(k, 'ferro', { x: 1.0, y: .12, rz: PI + .5, e: .9 }); return { rot: [.15, -.4, 0] };
  };
  M.MODELOS.algemas = (k, p) => {
    for (const s of [1, -1]) { k.peca('metal', 'ferro'); k.em({ x: s * .75, y: 0, rz: s * .2 }, () => { k.toro(.42, .075, { n: 24, m: 6, achata: 1.8 }); k.em({ y: .44 }, () => k.caixa(.26, .2, .3, .04)); k.em({ y: -.44 }, () => k.cil(.06, -.02, .02, { n: 6 })); }); M.rebites(k, 'acoNegro', [[s * .66, .46, .16], [s * .84, -.44, .14]], .045); }
    k.peca('metal', 'acoNegro').corrente(k.curva([[-.66, .56, 0], [-.4, 1.05, 0], [0, 1.2, 0], [.4, 1.05, 0], [.66, .56, 0]], 16), .06); chave(k, 'latao', { x: 0, y: -.5, rz: PI / 2 + .3, e: .7 }); return { rot: [.2, -.3, 0] };
  };
  M.MODELOS.corrente = (k, p) => {
    k.peca('metal', p.tinta || 'ferro'); for (let j = 0; j < 3; j++) k.corrente(Array.from({ length: 25 }, (_, i) => { const a = i / 24 * TAU + j, R = .8 - j * .2; return [Math.cos(a) * R + j * .08, j * .2 + .05, Math.sin(a) * R]; }), .11); k.peca('metal', p.tinta || 'ferro').corrente(k.curva([[.5, .4, 0], [.2, .7, .3], [-.3, .5, .6], [-.6, .12, 1.0], [-1.1, .06, 1.1]], 14), .11);
    k.peca('metal', 'acoNegro'); k.em({ x: -1.28, y: .08, z: 1.1, rx: PI / 2 }, () => k.toro(.2, .05, { n: 12, m: 5 })); return { rot: [.6, -.4, 0] };
  };
  M.MODELOS.pitons = (k, p) => {
    for (let i = 0; i < 6; i++) { const a = (i - 2.5) * .2; k.em({ rz: -a, z: (i % 2) * .08 - .04 }, () => { k.peca('aco', i % 3 ? 'ferro' : 'aco').torno([[.001, -.9], [.05, -.75], [.09, .5], [.11, .56], [.001, .58]], { n: 4, liso: false }); k.peca('metal', 'ferro'); k.em({ y: .7 }, () => k.toro(.12, .035, { n: 10, m: 4 })); }); }
    M.amarra(k, 'madeiraClara', -.12, .12, .3, 3); k.peca('corda', 'madeiraClara').tubo(k.curva([[.3, 0, 0], [.5, -.2, .1], [.45, -.5, .1]], 6), .035, { n: 4 }); return { rot: [.15, -.3, .2] };
  };
  // freio e rédea pendurados
  M.MODELOS.freio = (k, p) => {
    const co = p.couroT || 'couro', tira = (pts, n = 16) => k.peca('couro', co).tubo(k.curva(pts, n), .1, { n: 4, achata: .5 });
    k.peca('metal', 'ferro').tubo([[-.5, 0, 0], [-.05, .04, 0]], .07, { n: 6 }); k.peca('metal', 'ferro').tubo([[.05, .04, 0], [.5, 0, 0]], .07, { n: 6 }); k.peca('metal', 'ferro'); k.em({ y: .04, ry: PI / 2 }, () => k.toro(.06, .025, { n: 8, m: 4 })); for (const s of [1, -1]) { k.peca('metal', 'latao'); k.em({ x: s * .62, ry: PI / 2 + s * .3 }, () => k.toro(.2, .05, { n: 14, m: 5 })); }
    tira([[-.62, .16, 0], [-.66, .9, .06], [-.4, 1.7, .04], [0, 1.95, 0], [.4, 1.7, .04], [.66, .9, .06], [.62, .16, 0]], 24); tira([[-.6, 1.25, .08], [-.3, 1.36, .3], [.3, 1.36, .3], [.6, 1.25, .08]]); tira([[-.66, .62, .06], [-.34, .56, .34], [.34, .56, .34], [.66, .62, .06]]); tira([[-.62, -.16, 0], [-.74, -.6, .1], [-.3, -1.0, .2], [.3, -1.0, .2], [.74, -.6, .1], [.62, -.16, 0]], 24);
    M.rebites(k, 'latao', [[-.62, 1.24, .12], [.62, 1.24, .12], [-.66, .62, .1], [.66, .62, .1], [0, 1.97, .05]], .05); return { rot: [.1, -.4, 0] };
  };
  // bigorna no toco, com martelo e tenaz
  M.MODELOS.bigorna = (k, p) => {
    k.peca('madeira', 'madeiraEscura').cil(.6, 0, .7, { n: 10, liso: false }); k.peca('metal', 'ferro').cil(.62, .1, .2, { n: 10, liso: false }); k.peca('metal', p.tinta || 'acoNegro').placa([[-.5, .7], [.5, .7], [.36, .86], [.24, 1.1], [.4, 1.26], [.95, 1.32], [1.5, 1.5], [.95, 1.56], [-.8, 1.56], [-.8, 1.3], [-.3, 1.24], [-.24, 1.1], [-.36, .86]], .62, { bisel: .06 });
    M.usa(k, 'arma-cabo', { cabeca: 'martelo', comp: 1.6, tam: .8 }, { x: -.3, y: 1.74, z: .1, rz: PI / 2 + .0, rx: .0, e: .62, ry: .3 }); k.peca('metal', 'ferro'); for (const s of [1, -1]) k.tubo(k.curva([[.9, 0, .5 + s * .1], [.86, .6, .56 + s * .04], [.84, .9, .58 - s * .06], [.84, 1.25, .58 + s * .03]], 10), .035, { n: 5 }); return { rot: [.3, -.5, 0] };
  };
})(window.M = window.M || {});
