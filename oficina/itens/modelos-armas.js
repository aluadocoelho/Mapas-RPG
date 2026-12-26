/* Armas de cabo, de haste e de tiro, e as espadas que não são retas. */
(function (M) {
  'use strict'; const TAU = Math.PI * 2, PI = Math.PI, folha = t => Math.pow(Math.sin(PI * (.1 + .9 * t)), .8);
  const rebites = (k, t, l, r = .028) => { k.peca('metal', t); for (const [x, y, z] of l) k.bola(x, y, z, r, { n: 6, m: 4 }); };
  // amarração de corda em volta de um cabo em pé
  const amarra = (k, t, y0, y1, r, v = 5, mat = 'corda') => k.peca(mat, t).tubo(Array.from({ length: v * 10 + 1 }, (_, i) => { const q = i / (v * 10), g = q * v * TAU; return [Math.cos(g) * r, y0 + (y1 - y0) * q, Math.sin(g) * r]; }), r * .24, { n: 4 });
  // cone apontado para (az, inc): az em volta de y, inc a partir de y
  const espinho = (k, az, inc, r0, b, h) => k.em({ ry: az }, () => k.em({ rz: -inc }, () => k.em({ y: r0 }, () => k.torno([[b, 0], [.001, h]], { n: 5, liso: false }))));
  const bolaEspinhos = (k, aco, x, y, z, r) => { k.em({ x, y, z }, () => { k.peca('metal', aco).esfera(r, { n: 12, m: 8 }); k.peca('aco', aco); espinho(k, 0, 0, r * .9, r * .3, r * .8); espinho(k, 0, PI, r * .9, r * .3, r * .8); for (let i = 0; i < 6; i++) espinho(k, i / 6 * TAU, PI / 2, r * .9, r * .3, r * .8); for (let i = 0; i < 4; i++) { espinho(k, (i + .5) / 4 * TAU, PI * .26, r * .9, r * .28, r * .7); espinho(k, (i + .5) / 4 * TAU, PI * .74, r * .9, r * .28, r * .7); } }); };
  M.amarra = amarra; M.rebites = rebites; M.espinho = espinho; M.bolaEspinhos = bolaEspinhos;
  const espelhaX = l => l.map(([x, y]) => [-x, y]), poe = (l, y, s = 1) => l.map(([a, b]) => [a * s, y + b * s]);

  // p: { comp, cabeca: 'lanca'|'azagaia'|'alabarda'|'glaive'|'tridente'|'justa', r, madeiraT, acoT, metalT, fitaT }
  M.MODELOS['arma-haste'] = (k, p) => {
    const c = p.comp || 5, r = p.r || .065, mad = p.madeiraT || 'madeira', aco = p.acoT || 'aco', me = p.metalT || 'ferro', cb = p.cabeca || 'lanca', fita = p.fitaT || 'panoVermelho', Y = c;
    if (cb === 'justa') { // lança de montaria: cone comprido, copo de mão e fita pintada em espiral
      const R = y => y < 1.6 ? .14 : .14 - .11 * (y - 1.6) / (c - 1.6); k.peca('madeira', mad).torno([[.001, 0], [.1, 0], [.13, .45], [.07, .6], [.07, 1.05], [.15, 1.22], [.14, 1.6], [.03, c], [.001, c]], { n: 12 });
      k.peca('metal', me).torno([[.07, 1.08], [.4, 1.2], [.44, 1.26], [.4, 1.3], [.12, 1.44]], { n: 20 }); k.peca('tecido', fita).tubo(Array.from({ length: 91 }, (_, i) => { const t = i / 90, y = 1.62 + (c - 2.05) * t, g = t * 7 * TAU; return [Math.cos(g) * R(y) * 1.02, y, Math.sin(g) * R(y) * 1.02]; }), .04, { n: 4 });
      k.peca('aco', aco).torno([[.001, c - .04], [.07, c - .04], [.08, c + .04], [.035, c + .1], [.001, c + .34]], { n: 8, liso: false }); k.peca('metal', me).torno([[.105, -.02], [.115, .03], [.135, .4], [.12, .46]], { n: 12 });
      return { vistas: [{ n: 'Copo', c: [0, 1.2, 0], h: 2.2, rot: [.2, .5, -.5] }] };
    }
    k.peca('madeira', mad).cil(r, 0, c, { n: 8 }); k.peca('metal', me).torno([[.001, -.24], [r * .8, -.06], [r * 1.3, 0], [r * 1.3, .14], [r, .16]], { n: 8, liso: false });
    k.peca('metal', me).torno([[r * 1.35, Y - .46], [r * 1.5, Y - .42], [r * 1.2, Y], [r * .7, Y + .12], [.001, Y + .12]], { n: 8, liso: false });
    if (cb === 'lanca' || cb === 'azagaia') { const az = cb === 'azagaia'; k.peca('aco', aco); k.em({ y: Y + .08 }, () => k.lamina(p.ponta || (az ? .62 : 1), { larg: p.larg || (az ? .1 : .2), gros: .075, canal: 0, f: folha, n: 24 })); if (az) { amarra(k, 'couro', c * .4, c * .56, r * 1.15, 9); amarra(k, 'panoCru', Y - .62, Y - .5, r * 1.2, 3); } else { amarra(k, fita, Y - .66, Y - .5, r * 1.25, 4, 'tecido'); k.peca('tecido', fita); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU; k.tubo(k.curva([[Math.cos(a) * r, Y - .62, Math.sin(a) * r], [Math.cos(a) * .2, Y - .78, Math.sin(a) * .2], [Math.cos(a) * .16, Y - 1.1, Math.sin(a) * .16]], 6), t => .045 - .03 * t, { n: 4 }); } } }
    else if (cb === 'alabarda') { k.peca('aco', aco).placa(poe([[.04, .06], [.3, .1], [.56, .3], [.68, .14], [.74, -.12], [.72, -.36], [.62, -.6], [.34, -.4], [.04, -.34]], Y - .1), .08, { bisel: .09, fio: true }); k.peca('aco', aco).placa(poe([[-.04, 0], [-.3, .02], [-.56, -.2], [-.52, -.42], [-.4, -.2], [-.26, -.14], [-.04, -.2]], Y - .1), .07, { bisel: .05, fio: true }); k.peca('aco', aco); k.em({ y: Y + .06 }, () => k.lamina(1.1, { larg: .085, gros: .07, canal: 0, ponta: .3, n: 16 })); k.peca('metal', me); for (const s of [1, -1]) k.em({ z: s * r * 1.05, y: Y - .95 }, () => k.caixa(.07, 1, .02)); rebites(k, me, [[0, Y - .6, r * 1.2], [0, Y - .95, r * 1.2], [0, Y - 1.3, r * 1.2], [0, Y - .6, -r * 1.2], [0, Y - .95, -r * 1.2], [0, Y - 1.3, -r * 1.2]]); }
    else if (cb === 'glaive') { k.peca('aco', aco); k.em({ y: Y + .04 }, () => k.lamina(1.7, { larg: .21, gros: .07, umFio: true, curva: -.05, canal: .5, n: 30, f: t => (.62 + .6 * t) * Math.pow(Math.max(0, 1 - Math.pow(Math.max(0, (t - .76) / .24), 1.5)), .9) })); k.peca('aco', aco).placa(poe([[-.1, .25], [-.42, .5], [-.36, .3], [-.3, .16], [-.1, .02]], Y + .1), .06, { bisel: .04, fio: true }); amarra(k, fita, Y - .7, Y - .5, r * 1.25, 5, 'tecido'); }
    else if (cb === 'tridente') { k.peca('aco', aco); k.em({ y: Y + .05 }, () => k.lamina(1.05, { larg: .075, gros: .07, canal: 0, ponta: .55, n: 14 })); for (const s of [1, -1]) { k.peca('aco', aco).tubo(k.curva([[0, Y + .06, 0], [s * .26, Y + .1, 0], [s * .4, Y + .3, 0], [s * .4, Y + .62, 0], [s * .37, Y + .95, 0]], 18), t => .06 - .05 * Math.pow(t, 3), { n: 6, achata: .8 }); k.peca('aco', aco).placa(poe([[s * .36, .9], [s * .2, .6], [s * .34, .68]], Y), .04, { bisel: .02, fio: true }); } k.peca('aco', aco).placa(poe([[.06, 1.02], [.2, .74], [.06, .8]], Y), .04, { bisel: .02, fio: true }); k.peca('metal', me).torno([[r * 1.6, Y - .02], [r * 2, Y + .04], [r * 1.6, Y + .1]], { n: 8, liso: false }); }
    return { vistas: [{ n: 'Ponta', c: [0, Y + .2, 0], h: 2.4, rot: [.15, .4, -.6] }] };
  };

  // p: { comp, tam, cabeca: 'machado'|'martelo'|'malho'|'picareta'|'maca'|'estrela'|'mangual', dupla, bico, madeiraT, acoT, metalT, couroT }
  M.MODELOS['arma-cabo'] = (k, p) => {
    const c = p.comp || 2.4, s = p.tam || 1, mad = p.madeiraT || 'madeira', aco = p.acoT || 'aco', me = p.metalT || 'ferro', cb = p.cabeca || 'machado', y = c - .24 * s;
    k.peca('madeira', mad).torno([[.001, 0], [.085, 0], [.095, .06], [.072, .3], [.066, c * .6], [.078, c], [.001, c]], { n: 8, achata: .82 }); M.punho(k, p.couroT || 'couro', p.fioT || null, .1, Math.min(c * .42, .95), .074, { achata: .85, voltas: 5 }); k.peca('metal', me).torno([[.001, -.07], [.08, -.07], [.11, -.02], [.1, .08], [.08, .1]], { n: 8, liso: false });
    if (cb === 'machado') { const L = [[.06, .16], [.3, .2], [.52, .44], [.66, .3], [.74, .06], [.74, -.2], [.66, -.46], [.52, -.66], [.32, -.3], [.06, -.2]]; k.peca('aco', aco).placa(poe(L, y, s), .1 * s, { bisel: .12 * s, fio: true }); if (p.dupla) k.peca('aco', aco).placa(poe(espelhaX(L), y, s), .1 * s, { bisel: .12 * s, fio: true }); else if (p.bico) k.peca('aco', aco).placa(poe([[-.06, .12], [-.5, .02], [-.06, -.14]], y, s), .09 * s, { bisel: .04, fio: true }); else k.peca('metal', me).em({ x: -.16 * s, y }, () => k.caixa(.16 * s, .22 * s, .2 * s, .03)); k.peca('metal', me); k.em({ y }, () => k.caixa(.22 * s, .42 * s, .24, .04)); rebites(k, me, [[0, y + .1 * s, .13], [0, y - .1 * s, .13], [0, y + .1 * s, -.13], [0, y - .1 * s, -.13]]); }
    else if (cb === 'martelo') { k.peca('metal', aco); k.em({ x: p.bico ? .12 * s : 0, y }, () => k.caixa((p.bico ? .5 : .78) * s, .3 * s, .3 * s, .05 * s)); k.peca('metal', me); for (const d of p.bico ? [1] : [1, -1]) k.em({ x: d * (p.bico ? .4 : .42) * s, y }, () => k.caixa(.1 * s, .36 * s, .36 * s, .04 * s)); if (p.bico) { k.peca('aco', aco).tubo(k.curva([[-.08, y, 0], [-.4 * s, y + .02, 0], [-.74 * s, y - .16 * s, 0]], 10), t => .13 * s * (1 - t * .92), { n: 4, liso: false }); k.peca('aco', aco); k.em({ y: c - .04 }, () => k.torno([[.07, 0], [.001, .42]], { n: 4, liso: false })); } k.peca('metal', me); for (const d of [1, -1]) k.em({ z: d * .075, y: y - .5 * s }, () => k.caixa(.07, .6 * s, .02)); rebites(k, me, [[0, y - .4 * s, .09], [0, y - .7 * s, .09], [0, y - .4 * s, -.09], [0, y - .7 * s, -.09]]); }
    else if (cb === 'malho') { k.peca('metal', aco); k.em({ y, rz: PI / 2 }, () => k.torno([[.001, -.56], [.26, -.56], [.3, -.5], [.3, .5], [.26, .56], [.001, .56]], { n: 8, liso: false })); k.peca('metal', me); for (const d of [1, -1]) k.em({ x: d * .36, y, rz: PI / 2 }, () => k.torno([[.31, -.07], [.33, -.04], [.33, .04], [.31, .07]], { n: 8, liso: false })); k.peca('metal', me); k.em({ y }, () => k.caixa(.2, .66, .2, .03)); rebites(k, me, [[0, y + .2, .31], [0, y - .2, .31], [0, y + .2, -.31], [0, y - .2, -.31]], .04); }
    else if (cb === 'picareta') { k.peca('aco', aco).tubo(k.curva([[.34, y - .02, 0], [0, y + .04, 0], [-.45, y, 0], [-.86, y - .3, 0]], 16), t => t < .25 ? .12 : .12 * (1 - Math.pow((t - .25) / .75, 1.5) * .93), { n: 4, liso: false }); k.peca('metal', me); k.em({ x: .36, y: y - .02 }, () => k.caixa(.12, .3, .3, .04)); k.peca('metal', me); k.em({ y: y + .02 }, () => k.caixa(.22, .36, .22, .04)); rebites(k, me, [[0, y + .1, .12], [0, y - .08, .12], [0, y + .1, -.12], [0, y - .08, -.12]]); }
    else if (cb === 'maca') { k.peca('metal', me).torno([[.09, y - .46], [.12, y - .4], [.1, y - .34], [.1, y + .3], [.13, y + .34], [.001, y + .34]], { n: 8, liso: false }); k.peca('aco', aco); k.gira(7, () => k.placa([[.06, -.34], [.2, -.3], [.36, -.04], [.3, .1], [.16, .28], [.06, .3]], .045, { bisel: .02 }), { y }); k.peca('metal', me); k.em({ y: y + .34 }, () => k.torno([[.1, 0], [.12, .06], [.05, .12], [.07, .18], [.001, .3]], { n: 8, liso: false })); }
    else if (cb === 'clava') { k.peca('madeira', mad).torno([[.07, c * .45], [.2 * s, c * .8], [.25 * s, c], [.17 * s, c + .12], [.001, c + .15]], { n: 9 }); rebites(k, me, Array.from({ length: 8 }, (_, i) => [Math.cos(i * 2.4) * .22 * s, c - .05 - (i % 3) * .14, Math.sin(i * 2.4) * .22 * s]), .045); }
    else if (cb === 'estrela') { k.peca('metal', me).torno([[.09, y - .5], [.12, y - .44], [.1, y - .38], [.1, y - .1]], { n: 8, liso: false }); bolaEspinhos(k, aco, 0, y + .08, 0, .3 * s); }
    else if (cb === 'mangual') { k.peca('metal', me).torno([[.085, c - .22], [.11, c - .18], [.1, c], [.05, c + .06], [.001, c + .06]], { n: 8, liso: false }); k.peca('metal', me); k.em({ y: c + .12, ry: PI / 2 }, () => k.toro(.08, .025, { n: 12, m: 5 })); const pts = k.curva([[0, c + .16, 0], [.16, c + .44, 0], [.44, c + .5, 0], [.68, c + .2, 0], [.76, c - .28, 0]], 20); k.peca('metal', 'acoNegro').corrente(pts, .055); bolaEspinhos(k, aco, .78, c - .6, 0, .27); }
    return { vistas: [{ n: 'Cabeça', c: [0, y, 0], h: 2.2, rot: [.2, .5, -.4] }] };
  };

  // p: { comp, acoT, metalT, couroT }
  M.MODELOS['espada-curva'] = (k, p) => {
    const c = p.comp || 3.1, me = p.metalT || 'latao'; k.peca('aco', p.acoT || 'aco').lamina(c, { larg: .25, gros: .07, umFio: true, curva: -.075, canal: .6, n: 44, f: t => (.78 + .62 * t * t) * Math.pow(Math.max(0, 1 - Math.pow(Math.max(0, (t - .8) / .2), 1.5)), .85) });
    k.peca('metal', me).placa([[-.5, .05], [-.42, .1], [-.12, .08], [0, .3], [.12, .08], [.42, .1], [.5, .05], [.42, -.06], [.12, -.05], [0, -.26], [-.12, -.05], [-.42, -.06]], .14, { bisel: .03 }); k.peca('metal', me); for (const s of [1, -1]) k.bola(s * .5, .03, 0, .075);
    const g = k.curva([[0, -.06, 0], [0, -.5, 0], [.05, -.86, 0], [.2, -1.06, 0]], 14); k.peca('couro', p.couroT || 'couroVinho').tubo(g, t => .1 + .03 * Math.sin(t * PI), { n: 10, achata: .8 }); k.peca('metal', me).tubo([[.17, -1.02, 0], [.26, -1.12, 0], [.36, -1.1, 0]], t => .12 - .05 * t, { n: 8, achata: .8 }); rebites(k, me, [[0, -.3, .09], [.01, -.6, .095], [0, -.3, -.09], [.01, -.6, -.095]], .034);
    return { rot: [0, .42, -.98], vistas: [{ n: 'Punho', c: [0, -.4, 0], h: 2, rot: [.2, .5, -.4] }] };
  };
  // rapieira: lâmina fina, copo, guarda de dedos
  M.MODELOS.rapieira = (k, p) => {
    const c = p.comp || 4.3, me = p.metalT || 'prata'; k.peca('aco', p.acoT || 'aco').lamina(c, { larg: .08, gros: .06, canal: .3, ponta: .86 }); k.peca('metal', me).cil(.075, -.34, .02, { n: 6 });
    k.peca('metal', me).torno([[.07, .04], [.2, .02], [.34, -.07], [.42, -.22], [.44, -.3], [.4, -.3], [.3, -.12], [.07, -.03]], { n: 24 }); k.peca('metal', me).tubo([[-.82, -.34, 0], [-.3, -.32, 0], [.3, -.32, 0], [.82, -.34, 0]], t => .04 + .02 * Math.abs(t * 2 - 1), { n: 6 }); k.peca('metal', me); for (const s of [1, -1]) k.bola(s * .84, -.34, 0, .065);
    M.punho(k, p.couroT || 'couroPreto', me, -1.12, -.36, .075, { voltas: 9 }); k.peca('metal', me).tubo(k.curva([[.46, -.32, 0], [.56, -.62, 0], [.46, -1.02, 0], [.1, -1.2, 0]], 16), .032, { n: 6 }); k.peca('metal', me); k.em({ y: -1.26 }, () => k.esfera(.13, { alto: 1.25, n: 10, m: 8 }));
    return { rot: [0, .42, -.98], vistas: [{ n: 'Copo', c: [0, -.4, 0], h: 2.2, rot: [.3, .6, -.4] }] };
  };
  // foice curta: lâmina em crescente, cabo de madeira
  M.MODELOS.foice = (k, p) => {
    const c = 1.25, R = .78; k.peca('madeira', p.madeiraT || 'madeira').torno([[.001, 0], [.1, 0], [.11, .08], [.085, .3], [.08, c], [.001, c]], { n: 8 }); k.peca('metal', 'ferro').torno([[.09, c - .26], [.1, c - .22], [.1, c + .02], [.06, c + .06], [.001, c + .06]], { n: 8, liso: false });
    k.peca('aco', p.acoT || 'aco'); k.em({ x: R - .02, y: c + .12 }, () => k.anel(R, .15, .03, { n: 40, de: -.1, ate: .5, f: q => .12 + .88 * Math.pow(Math.min(1, q * 1.6), .7) })); amarra(k, 'panoCru', .1, .34, .1, 4);
    return { rot: [.1, .3, -.35], vistas: [{ n: 'Lâmina', c: [.6, c + .5, 0], h: 2, rot: [.2, .4, -.2] }] };
  };

  // p: { alt (meia altura), fundo, recurvo, madeiraT, couroT, chifre }
  M.MODELOS.arco = (k, p) => {
    const h = p.alt || 2.2, d = p.fundo || .55, rc = p.recurvo || 0, X = t => -d * (1 - t * t) - rc * Math.pow(Math.max(0, Math.abs(t) - .62) / .38, 2), pts = Array.from({ length: 41 }, (_, i) => { const t = i / 20 - 1; return [X(t), t * h, 0]; }), xp = X(1);
    k.peca('madeira', p.madeiraT || 'madeira').tubo(pts, t => (.095 - .055 * Math.pow(Math.abs(t * 2 - 1), 1.5)) * (p.gros || 1), { n: 6, achata: .72 }); k.peca('couro', p.couroT || 'couro').tubo(pts.slice(17, 24), .105, { n: 8 }); k.peca('corda', 'panoCru').tubo(pts.slice(17, 19), .115, { n: 6 }); k.peca('corda', 'panoCru').tubo(pts.slice(22, 24), .115, { n: 6 });
    k.peca('corda', 'osso').haste([xp + .02, h * .985, 0], [xp + .02, -h * .985, 0], .014, { n: 4 }); for (const s of [1, -1]) { k.peca(p.chifre ? 'organico' : 'madeira', p.chifre ? 'osso' : 'madeiraEscura').tubo([[xp, s * h * .95, 0], [xp - rc * .1, s * h * 1.02, 0], [xp - .03 - rc * .2, s * h * 1.05, 0]], t => .05 - .02 * t, { n: 6 }); if (rc) for (const q of [.5, .56]) { const t = s * q; k.peca('corda', p.fitaT || 'panoVermelho').tubo([[X(t), t * h, 0], [X(t + .025 * s), (t + .025 * s) * h, 0]], .085, { n: 6 }); } }
    return { rot: [0, .5, -.5], vistas: [{ n: 'Empunhadura', c: [-d, 0, 0], h: 1.8, rot: [0, .6, -.3] }] };
  };
  const flecha = (k, a, b, penaT, op = {}) => { const d = k.uni([b[0] - a[0], b[1] - a[1], b[2] - a[2]]), l = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), inc = Math.acos(d[1]), az = Math.atan2(-d[2], d[0]); k.em({ x: a[0], y: a[1], z: a[2] }, () => k.em({ ry: az }, () => k.em({ rz: -inc }, () => { k.peca('madeira', 'madeiraClara').cil(.022, 0, l, { n: 5 }); if (op.ponta) { k.peca('aco', 'aco'); k.em({ y: l }, () => k.torno([[.05, 0], [.001, .2]], { n: 4, liso: false })); } const y0 = op.ponta ? .04 : l - .42 * (op.e || 1), q = .36 * (op.e || 1); k.peca('organico', penaT); k.gira(op.penas || 3, () => k.placa([[.02, 0], [.11, .06], [.12, q * .8], [.02, q]], .012), { y: y0 }); }))); };
  M.flecha = flecha;
  // p: { tam, estribo, manivela, mao, aco (arco de aço), madeiraT }
  M.MODELOS.besta = (k, p) => {
    const s = p.tam || 1, mad = p.madeiraT || 'madeira', W = 1.15 * s, yp = .85, cai = .42 * s, y0 = p.mao ? -.5 : -1.35;
    k.peca('madeira', mad).tubo([[0, y0, p.mao ? -.02 : -.05], [0, y0 + .3, -.02], [0, -.2, 0], [0, .5, 0], [0, 1, 0]], t => (p.mao ? .1 : .15 - .05 * t), { n: 4, achata: 1.25, liso: false });
    if (p.mao) { k.peca('madeira', mad).tubo([[0, -.36, -.06], [0, -.5, -.3], [0, -.72, -.56]], t => .1 + .02 * t, { n: 6, achata: .8 }); k.peca('metal', 'latao'); k.bola(0, -.74, -.6, .11); }
    const arc = Array.from({ length: 21 }, (_, i) => { const t = i / 10 - 1; return [t * W, yp - cai * t * t, .02]; }); k.peca(p.aco ? 'aco' : 'madeira', p.aco ? 'aco' : 'madeiraEscura').tubo(arc, t => (.075 - .04 * Math.abs(t * 2 - 1)) * (p.aco ? .9 : 1.1), { n: 4, achata: p.aco ? .5 : .8, liso: false });
    k.peca('corda', 'panoCru'); for (const d of [1, -1]) { k.haste([d * W * .97, yp - cai, .02], [0, -.1, .11], .014, { n: 4 }); k.tubo([[d * .1, yp - .06, 0], [d * .14, yp + .06, .1], [d * .1, yp + .12, 0], [d * .06, yp + .02, -.1], [d * .1, yp - .06, 0]], .03, { n: 4 }); }
    k.peca('metal', 'ferro'); k.em({ y: -.1, z: .1, rz: PI / 2 }, () => k.cil(.07, -.08, .08, { n: 8 })); k.peca('metal', 'ferro').tubo([[0, -.16, -.12], [0, -.4, -.2], [0, p.mao ? -.3 : -.85, -.24]], .028, { n: 4 }); flecha(k, [0, -.06, .14], [0, .98, .14], p.penaT || 'panoVermelho', { ponta: 1, penas: 2 });
    if (p.estribo) { k.peca('metal', 'ferro'); k.em({ y: 1 }, () => k.toro(.17, .03, { n: 14, m: 5, de: -.02, ate: .52 })); }
    if (p.manivela) { k.peca('metal', 'ferro'); k.em({ y: y0 + .12, rz: PI / 2 }, () => k.cil(.06, -.34, .34, { n: 6 })); for (const d of [1, -1]) { k.peca('metal', 'ferro').tubo([[d * .34, y0 + .12, 0], [d * .34, y0 + .12 + d * .3, 0], [d * .5, y0 + .12 + d * .3, 0]], .03, { n: 4 }); k.peca('madeira', 'madeiraClara').haste([d * .5, y0 + .12 + d * .3, 0], [d * .72, y0 + .12 + d * .3, 0], .05, { n: 6 }); } k.peca('corda', 'panoCru'); for (const d of [1, -1]) k.haste([d * .1, y0 + .14, .1], [d * .05, -.12, .13], .012, { n: 4 }); }
    return { rot: [-.62, .25, -.55], vistas: [{ n: 'Gatilho', c: [0, -.2, 0], h: 1.6, rot: [-.5, .7, -.2] }] };
  };
  // p: { curto (virotes), n, couroT, penaT }
  M.MODELOS.aljava = (k, p) => {
    const cu = p.curto, H = cu ? 1.15 : 2, co = p.couroT || 'couro', S = k.sorte(p.n || 11), n = p.n || 9;
    for (let i = 0; i < n; i++) { const a = i / n * TAU + S() * .5, d = i ? .16 : 0, x = Math.cos(a) * d, z = Math.sin(a) * d * .6, e = S.entre(-.08, .16); flecha(k, [x * .6, .2, z * .6], [x * 1.5, H + (cu ? .42 : .8) + e, z * 1.5], i % 3 ? p.penaT || 'osso' : p.pena2T || 'panoVermelho', { e: cu ? .7 : 1, penas: cu ? 2 : 3 }); }
    k.peca('couro', co).torno([[.001, 0], [.22, 0], [.27, .08], [.33, H - .08], [.37, H - .04], [.37, H], [.33, H]], { n: 16, achata: cu ? .55 : .72 }); k.peca('couro', 'couroPreto').torno([[.335, H - .24], [.355, H - .22], [.36, H - .12], [.34, H - .1]], { n: 16, achata: cu ? .55 : .72 }); k.peca('couro', 'couroPreto').torno([[.265, .1], [.29, .12], [.3, .3], [.285, .32]], { n: 16, achata: cu ? .55 : .72 });
    k.peca('couro', co).tubo(k.curva([[.34, H - .18, 0], [.62, H - .3, 0], [.72, H * .5, 0], [.5, .3, 0], [.28, .2, 0]], 16), .035, { n: 4, achata: 2.2 }); rebites(k, 'latao', [[.35, H - .18, .05], [.29, .2, .05], [0, H - .17, cu ? .2 : .265], [0, .2, cu ? .16 : .21]], .035);
    if (cu) { k.peca('couro', co).superficie((s, t) => { const a = PI * (.15 + .7 * s); return [Math.cos(a) * .38, H + .02 + .1 * Math.sin(t * PI) - t * .02, -.21 + t * .5 * Math.sin(a) + .0]; }, 8, 4, { dupla: true }); }
    return { rot: [.2, -.5, -.25] };
  };
  // dardo de arremesso
  M.MODELOS.dardo = (k, p) => {
    k.peca('madeira', 'madeira').torno([[.001, 0], [.035, 0], [.05, .5], [.06, 1.2], [.04, 1.5], [.001, 1.5]], { n: 6 }); k.peca('metal', 'ferro').torno([[.062, 1.16], [.1, 1.22], [.1, 1.36], [.05, 1.46], [.001, 1.46]], { n: 8, liso: false }); k.peca('aco', 'aco'); k.em({ y: 1.44 }, () => k.lamina(.6, { larg: .11, gros: .06, canal: 0, f: folha, n: 14 }));
    k.peca('organico', p.penaT || 'panoVermelho'); k.gira(3, () => k.placa([[.03, .02], [.2, .0], [.26, .12], [.22, .46], [.03, .56]], .016), { y: 0 }); amarra(k, 'panoCru', .56, .66, .055, 3); return {};
  };
  // funda: bolsa de couro com dois cordões e uma pedra
  M.MODELOS.funda = (k, p) => {
    k.peca('pedra', 'pedra'); k.em({ y: .16 }, () => k.esfera(.17, { n: 8, m: 6, alto: .8, liso: false })); k.peca('couro', p.couroT || 'couro').superficie((s, t) => { const x = (s - .5) * .9, z = (t - .5) * .5, w = 1 - Math.pow(Math.abs(s - .5) * 2, 2) * .75; return [x, .5 * x * x + .9 * z * z * w + .0, z * w]; }, 12, 6, { dupla: true, grossura: .03 });
    const c1 = k.curva([[.45, .1, 0], [.6, .4, .04], [.4, .95, .06], [.12, 1.4, .02], [.02, 1.7, 0]], 20), c2 = k.curva([[-.45, .1, 0], [-.64, .42, -.04], [-.5, .95, -.06], [-.2, 1.35, -.02], [-.02, 1.6, 0]], 20); k.peca('corda', 'panoCru').tubo(c1, .036, { n: 5 }); k.peca('corda', 'panoCru').tubo(c2, .036, { n: 5 }); k.peca('corda', 'panoCru'); k.em({ x: .02, y: 1.84 }, () => k.toro(.14, .026, { n: 14, m: 5 })); k.peca('corda', 'panoCru'); k.bola(-.02, 1.62, 0, .06); rebites(k, 'latao', [[.4, .1, 0], [-.4, .1, 0]], .04);
    return { rot: [.2, -.3, -.2] };
  };
})(window.M = window.M || {});
