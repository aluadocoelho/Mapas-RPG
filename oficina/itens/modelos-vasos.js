/* Tudo o que é torneado e guarda alguma coisa: frascos, garrafas, jarras, canecas, panelas, baldes, barris e cantis. */
(function (M) {
  'use strict'; const TAU = Math.PI * 2, PI = Math.PI;
  const PERFIS = {
    redondo: [[.001, 0], [.42, .01], [.62, .16], [.70, .42], [.60, .72], [.34, .92], [.2, 1.02], [.18, 1.3], [.25, 1.34], [.25, 1.42], [.18, 1.42]],
    alto: [[.001, 0], [.36, .01], [.40, .06], [.40, 1.05], [.30, 1.22], [.17, 1.32], [.17, 1.6], [.23, 1.63], [.23, 1.71], [.17, 1.71]],
    gota: [[.001, 0], [.3, .02], [.52, .2], [.56, .42], [.42, .74], [.22, 1.08], [.14, 1.36], [.14, 1.6], [.2, 1.63], [.2, 1.7], [.14, 1.7]],
    garrafa: [[.001, .06], [.2, 0], [.33, .0], [.36, .06], [.36, 1.05], [.3, 1.25], [.14, 1.5], [.11, 2], [.16, 2.03], [.16, 2.1], [.11, 2.1]],
    tinteiro: [[.001, 0], [.42, 0], [.48, .06], [.5, .36], [.4, .52], [.2, .58], [.19, .7], [.26, .72], [.26, .8], [.18, .8]],
    perfume: [[.001, 0], [.16, 0], [.2, .06], [.4, .26], [.42, .5], [.24, .78], [.1, .86], [.09, 1.02], [.15, 1.05], [.15, 1.1], [.09, 1.1]],
    ampola: [[.001, 0], [.15, .0], [.21, .08], [.22, .72], [.1, .9], [.09, 1.1], [.14, 1.12], [.14, 1.18], [.09, 1.18]],
    bojo: [[.001, 0], [.3, 0], [.36, .05], [.58, .4], [.56, .8], [.3, 1.12], [.2, 1.2], [.2, 1.34], [.26, 1.38], [.2, 1.38]],
    jarra: [[.001, 0], [.36, 0], [.42, .05], [.64, .5], [.62, .9], [.4, 1.25], [.32, 1.5], [.42, 1.72], [.38, 1.72], [.29, 1.5], [.3, 1.36]],
    caneca: [[.001, 0], [.42, 0], [.45, .04], [.41, .9], [.44, .96], [.38, .96], [.35, .16], [.001, .14]],
    canecao: [[.001, 0], [.46, 0], [.48, .05], [.4, 1.1], [.42, 1.14], [.36, 1.14], [.4, .16], [.001, .14]],
    panela: [[.001, 0], [.4, .02], [.64, .2], [.72, .5], [.64, .8], [.58, .86], [.63, .94], [.56, .94], [.52, .86], [.6, .5], [.001, .22]],
    balde: [[.001, 0], [.48, 0], [.5, .04], [.64, 1.05], [.58, 1.05], [.45, .1], [.001, .1]],
    barril: [[.001, .06], [.44, .06], [.44, 0], [.5, 0], [.6, .35], [.64, .8], [.6, 1.25], [.5, 1.6], [.44, 1.6], [.44, 1.54], [.001, 1.54]],
    cantil: [[.001, 0], [.3, .04], [.58, .38], [.56, .86], [.24, 1.24], [.13, 1.36], [.13, 1.5], [.17, 1.52], [.17, 1.56], [.1, 1.56]],
    tigela: [[.001, 0], [.3, 0], [.34, .05], [.62, .34], [.66, .42], [.6, .42], [.3, .12], [.001, .1]],
    pote: [[.001, 0], [.36, 0], [.42, .06], [.5, .4], [.44, .7], [.36, .78], [.4, .86], [.34, .86], [.32, .76], [.001, .7]]
  };
  M.PERFIS = PERFIS;
  const moldura = g => { g.lineWidth = 3; g.strokeRect(4, 6, 56, 52); }, risca = (g, y0) => { g.lineWidth = 2.5; for (let y = y0; y < 54; y += 7) { g.beginPath(); g.moveTo(12, y); g.lineTo(52 - (y * 7 % 13), y); g.stroke(); } };
  const ROT = {
    rabisco(g) { moldura(g); risca(g, 16); },
    folha(g) { moldura(g); g.beginPath(); g.ellipse(32, 26, 9, 16, .6, 0, TAU); g.fill(); risca(g, 46); },
    gota(g) { moldura(g); g.beginPath(); g.moveTo(32, 10); g.quadraticCurveTo(46, 30, 32, 38); g.quadraticCurveTo(18, 30, 32, 10); g.fill(); risca(g, 46); },
    chama(g) { moldura(g); g.beginPath(); g.moveTo(32, 10); g.quadraticCurveTo(50, 34, 32, 40); g.quadraticCurveTo(16, 34, 26, 22); g.quadraticCurveTo(30, 26, 32, 10); g.fill(); risca(g, 47); },
    xis(g) { moldura(g); g.lineWidth = 6; g.beginPath(); g.moveTo(20, 14); g.lineTo(44, 38); g.moveTo(44, 14); g.lineTo(20, 38); g.stroke(); risca(g, 47); },
    uva(g) { moldura(g); for (const [x, y] of [[26, 18], [38, 18], [32, 27], [20, 27], [44, 27], [26, 36], [38, 36]]) { g.beginPath(); g.arc(x, y, 5, 0, TAU); g.fill(); } risca(g, 47); }
  };
  M.ROTULOS = ROT;
  /* p: { perfil, mat, tinta, n, facetas, achata, liquidoT, liquidoM, nivel, ombro, tampa: 'rolha'|'cera'|'gema'|'tampa', ceraT, cordao, etiqueta, rotulo, rotY, alca: [y0, y1, fora], alcaM, alcaT, bico, arco (alça de balde: tinta), arcoM,
          aros: [y...], arosT, faixas: [[y0, y1, tinta, material]], pes, espuma, boca: [y, tinta], gaiola, alt } */
  M.vaso = (k, p) => {
    const G = typeof p.perfil === 'string' ? PERFIS[p.perfil] : p.perfil || PERFIS.redondo, mat = p.mat || 'vidro', ti = p.tinta || (mat === 'vidro' ? 'vidro' : 'barro'), ach = p.achata || 1, n = p.n || 24; let it = 0; G.forEach((q, i) => { if (q[1] > G[it][1] + 1e-6) it = i; }); const topo = G[it][1], rn = G[G.length - 1][0], raio = y => { for (let i = 1; i <= it; i++) if (G[i][1] >= y) { const a = G[i - 1], b = G[i]; return a[0] + (b[0] - a[0]) * (y - a[1]) / Math.max(1e-6, b[1] - a[1]); } return rn; };
    if (p.liquidoT) { const nv = (p.nivel || .72) * (p.ombro || topo * .62), q = 12; k.peca(p.liquidoM || 'liquido', p.liquidoT).torno([[.001, .05], ...Array.from({ length: q + 1 }, (_, i) => { const y = .05 + (nv - .05) * i / q; return [Math.max(.001, raio(y) * .88), y]; }), [.001, nv + .001]], { n, achata: ach }); }
    if (p.boca) k.peca(p.boca[2] || 'liquido', p.boca[1]).cil(raio(p.boca[0]) * .86, p.boca[0] - .02, p.boca[0], { n, achata: ach });
    k.peca(mat, ti).torno(G, { n, achata: ach, liso: !p.facetas });
    const banda = (y0, y1, m, t, e = 1.03) => k.peca(m, t).torno([[raio(y0) * 1.005, y0 - .012], [raio(y0) * e, y0], [raio((y0 + y1) / 2) * e, (y0 + y1) / 2], [raio(y1) * e, y1], [raio(y1) * 1.005, y1 + .012]], { n, achata: ach });
    for (const y of p.aros || []) banda(y - .05, y + .05, 'metal', p.arosT || 'ferro', 1.045); for (const f of p.faixas || []) banda(f[0], f[1], f[3] || mat, f[2], 1.02);
    if (p.alca) { const [y0, y1, fo] = p.alca, r0 = raio(y0), r1 = raio(y1); k.peca(p.alcaM || mat, p.alcaT || ti).tubo(k.curva([[r1 * .96, y1, 0], [r1 + fo * .7, y1 + .05, 0], [Math.max(r0, r1) + fo, (y0 + y1) / 2 + .1, 0], [r0 + fo * .6, y0 + .04, 0], [r0 * .96, y0, 0]], 16), p.alcaR || .06, { n: 6, achata: 1.3 }); }
    if (p.bico) k.peca(mat, ti).tubo([[-raio(topo) * .8, topo - .16, 0], [-raio(topo) - .12, topo + .03, 0]], t => .13 - .05 * t, { n: 6 });
    if (p.arco) { const R = raio(topo) * 1.02; k.peca(p.arcoM || 'metal', p.arco); k.em({ y: topo - .08, rx: .32 }, () => k.toro(R, .028, { n: 20, m: 5, de: 0, ate: .5, alto: 1.15 })); k.peca('metal', p.arco); for (const s of [1, -1]) k.em({ x: s * R, y: topo - .08, rz: PI / 2 }, () => k.cil(.06, -.04, .04, { n: 6 })); }
    if (p.pes) { k.peca(mat, ti); k.gira(3, () => k.em({ x: raio(.2) * .7, y: .1, rz: -.35 }, () => k.torno([[.001, -.32], [.07, -.3], [.09, 0]], { n: 5, liso: false }))); }
    const t = p.tampa; if (t === 'rolha' || t === 'cera') k.peca('madeira', 'madeiraClara').torno([[.001, topo - .16], [rn * .86, topo - .16], [rn * 1.06, topo + .14], [rn * .95, topo + .19], [.001, topo + .19]], { n: 12, achata: ach });
    if (t === 'cera') { const c = p.ceraT || 'luzVermelha', R = raio(topo) * 1.08; k.peca('organico', c).torno([[R * 1.0, topo - .2], [R * 1.1, topo - .12], [R * 1.08, topo + .04], [rn * 1.2, topo + .2], [rn * .7, topo + .25], [.001, topo + .25]], { n: 12, achata: ach }); k.peca('organico', c); for (const a of [.3, 2.2, 4.4]) k.tubo([[Math.cos(a) * R, topo - .12, Math.sin(a) * R * ach], [Math.cos(a) * raio(topo - .3) * 1.04, topo - .3, Math.sin(a) * raio(topo - .3) * 1.04 * ach], [Math.cos(a) * raio(topo - .44) * 1.05, topo - .4 - a * .03, Math.sin(a) * raio(topo - .44) * 1.05 * ach]], q => .05 + .02 * q, { n: 5 }); }
    if (t === 'gema') { k.peca('metal', p.tampaT || 'ouro').torno([[rn * 1.2, topo - .02], [rn * 1.5, topo + .03], [rn * .8, topo + .1]], { n: 8, liso: false }); k.peca('gema', p.gemaT || 'luzRosa'); k.em({ y: topo + .3 }, () => k.gema(rn * 1.9, { n: 6, alto: rn * 2.6, baixo: rn * 2 })); }
    if (t === 'tampa') { const R = raio(topo); k.peca(p.tampaM || mat, p.tampaT || ti).torno([[R * 1.04, topo - .02], [R * 1.06, topo + .03], [R * .7, topo + .12], [.1, topo + .16], [.07, topo + .24], [.12, topo + .3], [.001, topo + .34]], { n, achata: ach }); }
    if (p.cordao) { k.peca('corda', p.cordao); k.em({ y: topo - .17, rx: PI / 2 }, () => k.toro(raio(topo - .17) * 1.08 + .02, .033, { n: 20, m: 5, alto: ach })); }
    if (p.etiqueta) { const R = raio(topo - .17) * 1.1 * ach; k.peca('corda', p.cordao || 'panoCru').haste([.05, topo - .17, R], [.2, topo - .5, R + .1], .012, { n: 4 }); k.peca('papel', p.etiqueta); k.em({ x: .24, y: topo - .68, z: R + .12, rz: .25, rx: -.2 }, () => k.placa([[-.1, -.16], [.1, -.16], [.1, .1], [0, .2], [-.1, .1]], .015)); }
    if (p.rotulo) { const [y0, y1] = p.rotY || [topo * .18, topo * .5]; k.gravura(64, 64, ROT[p.rotulo] || ROT.rabisco); k.peca('papel', 'papel', { gravura: true }).superficie((s, q) => { const y = y0 + (y1 - y0) * q, a = PI / 2 + (.5 - s) * (p.rotL || 1.5), r = raio(y) * 1.025; return [Math.cos(a) * r, y, Math.sin(a) * r * ach]; }, 12, 4); }
    if (p.espuma) { k.peca('organico', 'papel'); const R = raio(topo) * .8; k.em({ y: topo - .04 }, () => { k.esfera(R, { alto: .5, n: 12, m: 6 }); k.monte(9, R, (i, S) => k.em({ y: .05 }, () => k.esfera(S.entre(.1, .2), { n: 7, m: 5 })), 3); }); k.peca('organico', 'papel').tubo([[R * 1.2, topo - .02, .1], [R * 1.32, topo - .2, .12], [R * 1.3, topo - .42, .12]], q => .09 - .04 * q, { n: 6 }); }
    if (p.gaiola) { k.peca('metal', p.gaiola); for (let i = 0; i < 4; i++) k.tubo(Array.from({ length: 9 }, (_, j) => { const y = topo * .04 + j / 8 * topo * .66, a = i / 4 * TAU + .4, r = raio(y) * 1.03 + .01; return [Math.cos(a) * r, y, Math.sin(a) * r]; }), .028, { n: 4 }); }
    return { raio, topo };
  };
  M.MODELOS.vaso = (k, p) => { M.vaso(k, p); const l = p.liquidoT && /^luz/.test(p.liquidoT) ? p.liquidoT : null; return { rot: p.rot || [.22, -.3, .06], luz: l }; };
  // barril em pé, ou deitado no cavalete com torneira
  M.MODELOS.barril = (k, p) => {
    const corpo = () => { M.vaso(k, { perfil: 'barril', mat: 'madeira', tinta: p.madeiraT || 'madeira', n: 14, facetas: 1, aros: [.14, .5, 1.1, 1.46], arosT: p.arosT || 'ferro' }); M.rebites(k, p.arosT || 'ferro', [.14, .5, 1.1, 1.46].map(y => [0, y, y > .3 && y < 1.3 ? .655 : .57]), .035); };
    if (!p.deitado) { corpo(); k.peca('madeira', 'madeiraEscura'); k.em({ x: .64, y: .8, rz: PI / 2 }, () => k.cil(.07, -.04, .06, { n: 8 })); return { rot: [.25, -.4, .05] }; }
    k.em({ x: .8, rz: PI / 2 }, corpo); for (const x of [-.45, .45]) { k.peca('madeira', 'madeiraEscura'); k.em({ x, ry: PI / 2 }, () => k.placa([[-.7, -.86], [.7, -.86], [.7, -.5], [.5, -.42], [.3, -.56], [0, -.64], [-.3, -.56], [-.5, -.42], [-.7, -.5]], .12, { bisel: .02 })); } k.peca('madeira', 'madeiraEscura'); k.em({ y: -.76 }, () => k.caixa(1.1, .1, .16));
    k.peca('metal', 'latao'); k.em({ x: .78, y: -.3, rz: -PI / 2 }, () => k.torno([[.05, 0], [.06, .2], [.04, .3]], { n: 8 })); k.peca('metal', 'latao').tubo([[1.0, -.3, 0], [1.08, -.3, 0], [1.1, -.46, 0]], .045, { n: 6 }); k.peca('madeira', 'madeiraClara'); k.em({ x: 1, y: -.2 }, () => k.caixa(.06, .16, .16, .02));
    return { rot: [.25, -.6, 0] };
  };
})(window.M = window.M || {});
