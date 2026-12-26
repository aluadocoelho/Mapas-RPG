/* Fortaleza do Cyberpunk: um prédio de corporação, não um castelo (T-066).
   A planta sai de uma receita com op.mega (1 a 4, a forma do prédio). Receita sem op.mega é de mapa antigo e continua com a planta de js/reino.js.
   Medidas em quadrados, no quadro da receita, como no castelo. Por fora: js/castelo-fora.js. */
M.parte(function (M) {
  'use strict';
  const MG = 3, lim = M.lim, X = M.MEGATORRE = {};
  X.FORMAS = ['', 'degraus', 'fenda', 'talude', 'bigorna'];
  X.PE = 4.3; // cada andar em que se entra vale três por fora: os outros dois são técnicos, lacrados
  const NOMES = ['Saguão', 'Triagem', 'Laboratórios', 'Servidores', 'Alojamentos', 'Conselho', 'Diretoria', 'Presidência'];
  const SALAS = [['guarda', 'deposito', 'bar', 'oficina', 'garagem', 'alojamento'], ['guarda', 'descanso', 'deposito', 'bar', 'oficina', 'holo'], ['laboratorio', 'tubos', 'laboratorio', 'servidores', 'tubos', 'oficina'], ['servidores', 'servidores', 'oficina', 'servidores', 'deposito', 'holo'], ['alojamento', 'descanso', 'bar', 'alojamento', 'deposito', 'alojamento'], ['holo', 'gabinete', 'descanso', 'holo', 'servidores', 'gabinete'], ['gabinete', 'suite', 'holo', 'descanso', 'bar', 'gabinete'], ['suite', 'holo', 'descanso', 'suite', 'bar', 'gabinete']];
  // império (T-076): prédio com mais de oito andares ganha nomes novos no meio, sem repetir
  const ALTO = ['Saguão', 'Triagem', 'Laboratórios', 'Ala médica', 'Servidores', 'Treino', 'Alojamentos', 'Arquivo', 'Operações', 'Conselho', 'Jardim alto', 'Diretoria', 'Presidência'], SALAS_ALTO = [0, 1, 2, 2, 3, 1, 4, 3, 5, 5, 4, 6, 7], doAlto = (n, nk) => n < 3 ? n : Math.round(M.mis(2, ALTO.length - 1, (n - 2) / Math.max(1, nk - 3)));
  X.nomes = (nk, sub) => { const r = {}; for (let n = 0; n < nk; n++) r[n] = nk > 8 ? ALTO[doAlto(n, nk)] : NOMES[n < 3 ? n : Math.round(M.mis(2, NOMES.length - 1, (n - 2) / Math.max(1, nk - 3)))]; r[nk] = 'Cobertura'; if (sub > 0) r[-1] = 'Subnível'; if (sub > 1) r[-2] = 'Cofre'; return r; };
  const temaDe = (n, nk) => nk > 8 ? SALAS_ALTO[doAlto(n, nk)] : n < 3 ? n : Math.round(M.mis(2, NOMES.length - 1, (n - 2) / Math.max(1, nk - 3)));

  /* O prédio inteiro: lote, núcleo dos elevadores, e pe(n), os retângulos que o andar n ocupa. Todo andar contém o núcleo e a faixa do corredor. */
  X.planta = p => {
    const { W, H, ex, mega } = p.op, S = M.Sorte(M.semente(p.s + ' megatorre')), X0 = MG, Y0 = MG, X1 = MG + W, Y1 = MG + H, fr = H >= 20 ? Math.round(H * .27) : H >= 13 ? 4 : 2, la = W >= 24 ? Math.max(2, Math.round(W * .09)) : 1;
    /* Império (T-076), com op.imp na receita: a sede sobe e ganha blocos de apoio no lote, ligados ao prédio por uma passarela de vidro em cada andar */
    const imp = p.op.imp, sat = []; let e0 = X0 + la, e1 = X1 - la; if (imp >= .3 && W >= 38 && H >= 26) { const dois = imp >= .6 && W >= 52, um = S.chance(.5); for (const s of [0, 1]) { if (!dois && um !== !!s) continue; const w = lim(Math.round(W * .13), 6, 10), v = lim(Math.round(W * .06), 3, 5), a = S.int(8, 11), b = S.int(9, 13); if (s) e1 = X1 - 2 - w - v; else e0 = X0 + 2 + w + v; sat.push({ s, w, a, b, sobe: S.entre(.35, .6) }); } }
    const B = [e0, Y0 + 1, e1, Y1 - fr], bw = B[2] - B[0], bh = B[3] - B[1], nk = imp !== undefined ? bw < 14 ? 3 + Math.round(imp * 2) : Math.min(5 + Math.round(imp * 8), bw < 22 ? 8 : 13) : bw < 14 ? 3 : bw < 30 ? 6 : 8, pq = bw < 14 || bh < 9, nx = lim(Math.floor(ex) - 2, B[0] + 1, B[2] - 5), ny = lim(Math.round(B[1] + bh * .5) - 3, B[1] + (pq ? 0 : 2), B[3] - 6), N = pq ? [nx, B[1], nx + 4, B[1] + 3] : [nx, ny, nx + 4, ny + 4], cy = N[3], tomba = S.chance(.5) ? 1 : -1;
    // folga de cada lado até o núcleo mais uma sala
    const fo = [N[0] - 3 - B[0], N[1] - (pq ? 0 : 2) - B[1], B[2] - N[2] - 3, B[3] - cy - 4].map(v => Math.max(0, v)), come = (k, l) => { const i = [0, 1, 2, 3].map(j => Math.min(fo[j], Math.round(k * [bw * .5, bh * .42, bw * .5, bh * .42][j] * (l && j % 2 === 0 ? j === (l > 0 ? 0 : 2) ? 1.25 : .7 : 1)))); return [B[0] + i[0], B[1] + i[1], B[2] - i[2], B[3] - i[3]]; };
    const pes = []; for (let n = 0; n <= nk; n++) { const t = Math.min(n, nk - 1) / Math.max(1, nk - 1); let r;
      if (n === 0 || pq) r = [come(0)];
      else if (mega === 1) r = [come(Math.ceil(Math.min(n, nk - 1) / 2) / Math.ceil((nk - 1) / 2) * .72, tomba)];
      else if (mega === 3) r = [come(t * .74)];
      else if (mega === 4) r = [t < .5 ? come(.52) : come(.52 - Math.min(1, (t - .5) / .25) * .40, tomba)];
      else { const c = come(.10), a = Math.max(c[0] + 3, N[0] - 1), d = Math.min(c[2] - 3, N[2] + 1), alto = tomba > 0; r = [[N[0] - 1, N[1], N[2] + 1, cy + 2]]; const f = t > .7; if (!(f && alto)) r.push([c[0], c[1], a, c[3]]); if (!(f && !alto)) r.push([d, c[1] + (fo[1] > 1 ? 1 : 0), c[2], c[3] - (fo[3] > 1 ? 1 : 0)]); }
      pes.push(r); }
    // cada bloco: o retângulo, até que andar vai e a passarela de cada andar, na faixa do corredor
    const apoio = pq ? [] : sat.map(({ s, w, a, b, sobe }) => { const x0 = s ? X1 - 2 - w : X0 + 2, y0 = Math.max(Y0 + 2, cy - a), y1 = Math.min(Y1 - 3, cy + b), ate = lim(Math.round(nk * sobe), 2, nk - 2), pon = [null]; for (let n = 1; n <= ate; n++) { const l = pes[n].filter(r => r[1] < cy + 2 && r[3] > cy); pon.push(s ? [Math.max(...l.map(r => r[2])), cy, x0, cy + 2] : [x0 + w, cy, Math.min(...l.map(r => r[0])), cy + 2]); } return { r: [x0, y0, x0 + w, y1], ate, pon, s }; });
    return { mega: mega, imp, apoio, S, W, H, t: 1, X0, Y0, X1, Y1, I: [X0, Y0, X1, Y1], ex, B, N, cy, nk, pes, pq, tomba, TO: [], red: false, g: null, men: null, kx: B[0], ky: B[1], kw: bw, kh: bh, hx: N[0], hw: 4, d1: 0, tres: false, E: [{ n: 'a', x0: N[0], y0: N[1], x1: N[2], y1: N[3], de: -1, ate: nk }] };
  };
  const dentro = (R, x, y) => R.some(r => x >= r[0] && x < r[2] && y >= r[1] && y < r[3]);
  X.dentro = dentro;

  // o risco de um andar: salas, portas e janelas. O prédio por fora também sai daqui
  X.risca = (p, n, q, S) => {
    const { X0, Y0, X1, Y1, ex, N, cy, nk, pes } = q, pl = M.Planta(p.l, p.a), R = pes[n], T = SALAS[temaDe(n, nk)], e = q.E[0]; let patio = null, saguao = null, salas = [];
    if (n === 0) patio = pl.sala(X0, Y0, X1, Y1, 'patio', { circ: 2.4, piso: 'pedra', borda: 'ameia' });
    else if (n === nk) { const bx = R.reduce((a, r) => [Math.min(a[0], r[0]), Math.min(a[1], r[1]), Math.max(a[2], r[2]), Math.max(a[3], r[3])], [99, 99, 0, 0]); pl.sala(...bx, 'terraco', { circ: 2, borda: 'ameia', se: (x, y) => dentro(R, x, y) }); }
    // onde o prédio recua, o telhado do andar de baixo vira terraço
    if (n > 0 && n < nk && q.imp === undefined) for (const r of pes[n - 1]) for (const f of [[r[0], r[1], r[2], cy], [r[0], cy, r[2], r[3]]]) { let k = 0; for (let y = f[1]; y < f[3]; y++) for (let x = f[0]; x < f[2]; x++) if (!dentro(R, x, y)) k++; if (k >= 6) pl.sala(...f, 'terraco', { circ: .2, borda: 'ameia', se: (x, y) => !dentro(R, x, y) }); }
    // império (T-076): a passarela corta o terraço, então cada pedaço contínuo é um terraço, com a sua porta
    if (n > 0 && n < nk && q.imp !== undefined) { const pon = q.apoio.filter(a => n <= a.ate).map(a => a.pon[n]), sol = new Set(); for (const r of pes[n - 1]) for (let y = r[1]; y < r[3]; y++) for (let x = r[0]; x < r[2]; x++) if (!dentro(R, x, y) && !dentro(pon, x, y)) sol.add(y * 512 + x); for (const c of sol) { const g = [c], b = [512, 512, 0, 0]; sol.delete(c); for (const k of g) { const x = k % 512, y = k / 512 | 0; b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x + 1); b[3] = Math.max(b[3], y + 1); for (const d of [1, -1, 512, -512]) if (sol.delete(k + d)) g.push(k + d); } if (g.length < 5) continue; const v = new Set(g); pl.sala(...b, 'terraco', { circ: .2, borda: 'ameia', se: (x, y) => v.has(y * 512 + x) }); } }
    if (n < nk) {
      const fila = (x0, x1, y0, y1) => { const w = x1 - x0, h = y1 - y0; if (w < 2 || h < 2) return; if (h > 9) { const m = y0 + (h >> 1); fila(x0, x1, y0, m); fila(x0, x1, m, y1); return; } const k = Math.max(1, Math.round(w / S.entre(4.6, 7))), c = [0]; for (let i = 1; i < k; i++) c.push(Math.round(w * i / k + S.entre(-.8, .8))); c.push(w); for (let i = 0; i < k; i++) salas.push(pl.sala(x0 + c[i], y0, x0 + c[i + 1], y1, 'sala')); };
      for (const r of R) { const y0 = Math.max(r[1], cy), y1 = Math.min(r[3], cy + 2), so = (a, b) => { if (r[0] < N[0] && r[2] > N[2]) { fila(r[0], N[0], a, b); fila(N[2], r[2], a, b); } else fila(r[0], r[2], a, b); }; if (r[1] < cy && r[2] - r[0] !== 6) so(r[1], cy); if (r[3] > cy + 2) { if (n === 0 && r[3] - cy - 2 >= 4) { const w = Math.min(6, Math.floor((r[2] - r[0]) / 4) + 1), a = Math.floor(ex) - w, b = Math.floor(ex) + w + 1; saguao = pl.sala(Math.max(r[0], a), cy + 2, Math.min(r[2], b), r[3], 'saguao', { circ: 2.2, salao: true }); fila(r[0], saguao.x0, cy + 2, r[3]); fila(saguao.x1, r[2], cy + 2, r[3]); } else fila(r[0], r[2], cy + 2, r[3]); } pl.sala(r[0], y0, r[2], y1, 'corredor', { circ: 1.6, gr: 'c' }); }
      if (N[1] > q.B[1] && R[0][2] - R[0][0] !== 6) fila(N[0], N[2], R[0][1], N[1]);
      for (const a of q.apoio) if (n < a.ate) { const r = a.r; fila(r[0], r[2], r[1], cy); fila(r[0], r[2], cy + 2, r[3]); pl.sala(r[0], cy, r[2], cy + 2, 'corredor', { circ: 1.6, gr: 'a' + a.s }); }
      const area = s => (s.x1 - s.x0) * (s.y1 - s.y0); salas.sort((a, b) => area(b) - area(a) || a.i - b.i).forEach((s, i) => { s.t = T[i % T.length]; });
    }
    if (n > 0) for (const a of q.apoio) if (n <= a.ate) { if (n === a.ate) pl.sala(...a.r, 'terraco', { circ: 2, borda: 'ameia' }); pl.sala(...a.pon[n], 'corredor', { circ: 1.6, gr: 'p' + a.s, ponte: true }); }
    e.sala = pl.sala(e.x0, e.y0, e.x1, e.y1, 'escadaria', { circ: .8, esc: e }); pl.vao(e.x0 + 2.5, e.y1, false);
    if (n === 0) { const gx = Math.floor(ex); if (saguao) for (const k of [-1, 0, 1]) pl.vao(gx + .5 + k, saguao.y1, false, k ? 3 : 1); else pl.vao(gx + .5, R[0][3], false); for (const k of [-1, 0, 1]) pl.vao(gx + .5 + k, Y1, false, 3); if (q.W >= 24 && Y1 - q.B[3] >= 6) { const s = pl.sala(gx + 3, Y1 - 4, gx + 6, Y1 - 1, 'guarda', { circ: .1, posto: true }); q.posto = s; pl.vao(gx + 3, Y1 - 2.5, true); } }
    if (n === 0) for (const a of q.apoio) pl.vao(a.s ? a.r[0] : a.r[2], cy + .5, true);
    const evita = [0, 1].map(k => [e.x0 + 4 * (k ? .74 : .26), e.y0 + 1.35, 1.2]); pl.liga(S, { extra: n < nk ? 3 : 0, evita }); if (n < nk) pl.janelas(S, .9, (x, y, v, s) => s.t !== 'escadaria' && !s.ponte, 2);
    // o pátio e os terraços são de fora: parede que dá para eles também tem janela
    const fora = s => s && (s.t === 'patio' || s.t === 'terraco'); for (let y = 0; y < p.a; y++) for (let x = 0; x < p.l; x++) for (const v of [0, 1]) { const a = pl.salas[pl.em(x, y)], b = pl.salas[v ? pl.em(x + 1, y) : pl.em(x, y + 1)]; if (!a || !b || fora(a) === fora(b)) continue; const wx = v ? x + 1 : x + .5, wy = v ? y + .5 : y + 1; if ((x + y) % 2 || (fora(a) ? b : a).t === 'escadaria' || (fora(a) ? b : a).ponte || pl.vaos.some(w => Math.hypot(w.x - wx, w.y - wy) < 1.1)) continue; pl.vao(wx, wy, !!v, 2); }
    return { pl, patio, saguao, sala: saguao, ronda: null, px: Math.floor(ex) + .5 };
  };
});
