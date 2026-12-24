/* Pincéis: cada função mexe nos dados do mapa e devolve o retângulo tocado, em amostras. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q;
  const area = (m, x, y, r) => ({ x0: Math.max(0, Math.floor((x - r) * Q)), y0: Math.max(0, Math.floor((y - r) * Q)), x1: Math.min(m.l, Math.ceil((x + r) * Q) + 1), y1: Math.min(m.a, Math.ceil((y + r) * Q) + 1) });
  function cada(m, x, y, r, f) { const R = area(m, x, y, r); for (let j = R.y0; j < R.y1; j++) for (let i = R.x0; i < R.x1; i++) { const d = Math.hypot((i + .5) / Q - x, (j + .5) / Q - y) / r; if (d < 1) f(j * m.l + i, d, i, j); } return R; }
  const P = M.pincel = {};
  P.area = area; P.cada = cada;

  // montanha: soma altura; quanto mais tempo no lugar, mais alta
  // o contorno treme com um ruído fixo do mapa, para o morro não nascer redondo
  const rug = {}; const trem = (m, i, j) => { const n = rug.s === m.semNum ? rug.n : (rug.s = m.semNum, rug.n = M.Ruido(m.semNum + 77)); return 1 + .62 * n.fbm((i / Q + m.ox) * .34, (j / Q + m.oy) * .34, 3); };
  P.sobe = (m, x, y, r, f) => cada(m, x, y, r * 1.12, (k, d0, i, j) => { const d = d0 * 1.12 * trem(m, i, j); if (d >= 1) return; const c = (1 - d * d); const s = c * c * f; const h = m.altura[k]; m.altura[k] = h + s * Math.max(0, 1 - h / 6.5); const a = k * 4 + 3; if (m.chaoB[a]) m.chaoB[a] = Math.max(0, m.chaoB[a] - s * 420); });
  P.desce = (m, x, y, r, f) => cada(m, x, y, r, (k, d) => { const c = (1 - d * d); m.altura[k] = Math.max(-1.6, m.altura[k] - c * c * f); });
  P.alisa = (m, x, y, r, f) => {
    const R = area(m, x, y, r), w = R.x1 - R.x0, h = R.y1 - R.y0; if (w < 3 || h < 3) return R; const c = new Float32Array(w * h), n = 3;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { let s = 0, q = 0; for (let v = -n; v <= n; v += n) for (let u = -n; u <= n; u += n) { const X = i + R.x0 + u, Y = j + R.y0 + v; if (X < 0 || Y < 0 || X >= m.l || Y >= m.a) continue; s += m.altura[Y * m.l + X]; q++; } c[j * w + i] = s / q; }
    return cada(m, x, y, r, (k, d, i, j) => { m.altura[k] += (c[(j - R.y0) * w + i - R.x0] - m.altura[k]) * Math.min(1, (1 - d * d) * f); });
  };
  P.nivela = (m, x, y, r, alvo, f) => cada(m, x, y, r, (k, d) => { m.altura[k] += (alvo - m.altura[k]) * Math.min(1, M.sua(1, .55, d) * f); });

  // chão: a camada nova cobre as outras; borda em rampa para o corte sair limpo
  const CANAIS = Object.entries(M.CANAL);
  P.chao = (m, x, y, r, canal, f = 1, pele = 0) => { const PE = pele ? M.peleLe(m) : canal === 'agua' ? null : m.pele;
    const R2 = r + .35; return cada(m, x, y, R2, (k, d) => {
      const v = M.lim(.5 + (r - d * R2) * 1.8, 0, 1) * f; if (v <= 0) return; const q = k * 4; if (PE && v > (pele && !(PE[k] & 127) ? .04 : .5)) PE[k] = pele;
      for (const [nome, [arr, o]] of CANAIS) { const a = m[arr], z = q + o; if (nome === canal) { if (v * 255 > a[z]) a[z] = v * 255; } else if (a[z]) { const t = Math.min(a[z], (1 - v) * 255); a[z] = t; } }
      if (canal === 'agua') { const g = Math.min(1, v * 1.2); if (m.altura[k] > 0) m.altura[k] *= 1 - g * .5; } });
  };
  // poça: água rasa por cima de qualquer chão, com a beira torta. Pintar o chão de novo seca
  P.poca = (m, x, y, r) => { const PE = M.peleLe(m); return cada(m, x, y, r * 1.2, (k, d, i, j) => { if (d * 1.2 * trem(m, i * 1.7, j * 1.7) < 1) PE[k] |= M.POCA; }); };
  P.agua = (m, x, y, r, f = 1) => { // funda no meio: cada passada aprofunda
    const R2 = r + .5; return cada(m, x, y, R2, (k, d) => { const q = k * 4, dd = d * R2; const v = .5 + (r - dd) * M.lim(.5 / r, .10, .6) * (.4 + f); const t = v < .5 ? M.lim(.5 + (r - dd) * 1.1, 0, .5) : Math.min(1, v); if (t * 255 > m.chaoB[q + 3]) m.chaoB[q + 3] = t * 255; const s = M.lim(.5 + (r - dd) * 1.6, 0, 1); m.chaoB[q] = Math.min(m.chaoB[q], (1 - s) * 255); m.chaoB[q + 1] = Math.min(m.chaoB[q + 1], (1 - s) * 255); m.chaoB[q + 2] = Math.min(m.chaoB[q + 2], (1 - s) * 255); if (m.altura[k] > 0) m.altura[k] *= 1 - s * .6; else m.altura[k] *= 1 - s * .3; });
  };

  // ---------- peças
  M.raioPeca = q => Math.max(.25, Math.min(q.lx, q.ly) * .5);
  // retângulo girado da peça contém o ponto?
  M.naPeca = (q, o, x, y, folga = 0) => { const c = Math.cos(o.g), s = Math.sin(o.g), dx = x - o.x, dy = y - o.y, u = Math.abs(c * dx + s * dy), v = Math.abs(-s * dx + c * dy); return u <= q.lx * o.e / 2 * .94 + folga && v <= q.ly * o.e / 2 * .94 + folga; };
  // t na peça: 1 telhado levantado, 2 telhado posto com o interior guardado embaixo. Aqui fica só o que se vê
  M.aVista = (m, pac) => { const c = [], L = M.fora ? M.fora.some(m, m.pecas) : m.pecas; let t = false; for (const o of L) if (o.t) { t = true; if (o.t === 2 && pac && pac.por[o.p]) c.push(o); } if (!t) return L; return L.filter(o => o.t !== 1 && (o.t === 2 || !c.some(h => Math.abs(h.x - o.x) < 8 * h.e && Math.abs(h.y - o.y) < 8 * h.e && M.naPeca(pac.por[h.p], h, o.x, o.y)))); };
  /* O mapa como se vê: telhado posto esconde também as paredes que guarda embaixo. A folga existe porque o lado de dentro dos mapas antigos passa da casa.
     Parede que também é de uma casa aberta encostada continua à vista */
  M.sobTeto = (m, pac, x, y) => !!pac && m.pecas.some(o => o.t === 2 && pac.por[o.p] && M.naPeca(pac.por[o.p], o, x, y));
  const SOB = new WeakMap();
  M.semTetos = (m, pac) => {
    if (!m || !pac || !m.pecas.some(o => o.t === 2)) return m; const de = t => m.pecas.filter(o => o.t === t && pac.por[o.p] && M.tipoDeCasa(m.cenario, pac.por[o.p])), F = de(2); if (!F.length) return m; const A = de(1), ch = m.paredes.length + '|' + [...F, ...A].map(o => o.t + ',' + o.p + ',' + o.x + ',' + o.y + ',' + o.g + ',' + o.e).join(';'), g = SOB.get(m.paredes); if (g && g.m === m && g.ch === ch) return g.r;
    const sob = (L, x, y, f) => L.some(o => Math.abs(o.x - x) < 9 * o.e && Math.abs(o.y - y) < 9 * o.e && M.naPeca(pac.por[o.p], o, x, y, f)), r = Object.create(m, { paredes: { value: m.paredes.filter(w => { const x = (w.x1 + w.x2) / 2, y = (w.y1 + w.y2) / 2; return !sob(F, x, y, .62) || sob(A, x, y, .1); }) } }); SOB.set(m.paredes, { m, ch, r }); return r;
  };
  M.pecaEm = (m, pac, x, y, folga = .08) => { let me = null, mh = -1; for (const o of M.aVista(m, pac)) { const q = pac.por[o.p]; if (!q || !M.naPeca(q, o, x, y, folga)) continue; const h = (q.chato ? 0 : 1) * 10 - q.lx * q.ly * o.e * .05; if (h >= mh) { mh = h; me = o; } } return me; };
  P.tiraPecas = (m, pac, x, y, r, filtro) => { const n = m.pecas.length; m.pecas = m.pecas.filter(o => { const q = pac && pac.por[o.p]; if (q && filtro && !filtro(q, o)) return true; return Math.hypot(o.x - x, o.y - y) > r + (q ? Math.min(q.lx, q.ly) * o.e * .28 : 0) && !(q && M.naPeca(q, o, x, y)); }); return m.pecas.length !== n; };
  // sorteia peça de uma lista de famílias com peso: {carvalho:4, arbusto:1}
  M.sorteiaFamilia = (pac, mistura, r) => { const l = Object.entries(mistura).filter(([f]) => pac.fam[f]); if (!l.length) return null; let t = r() * l.reduce((a, b) => a + b[1], 0); for (const [f, w] of l) if ((t -= w) <= 0) return r.um(pac.fam[f]); return r.um(pac.fam[l[0][0]]); };
  M.MATA = {
    dnd: { carvalho: 5, pinheiro: 3, arbusto: 2.2, flores: .5, toco: .15, tronco: .15 }, cthulhu: { arvore_torta: 4, arvore_seca: 2.4, pinheiro: 1.8, arbusto: 2, tronco: .3 },
    cyberpunk: { arvore_seca: 3, arbusto: 2, sucata: 1, palmeira: 1.6 }, moderno: { arvore: 5, pinheiro: 1.3, arbusto: 2.4, flores: .6 }
  };
  P.floresta = (m, pac, x, y, r, dens, S) => {
    if (!pac) return false; const mi = m.tipo === 'reino' ? .32 : 1, n = Math.ceil(r * r * 3.14 * (.5 + dens * 1.2) * (mi < 1 ? 5 : 1)); let pos = false; // no reino a mata é miniatura
    for (let i = 0; i < n; i++) {
      const a = S() * 6.283, d = Math.sqrt(S()) * r, X = x + Math.cos(a) * d, Y = y + Math.sin(a) * d; if (X < .3 || Y < .3 || X > m.larg - .3 || Y > m.alt - .3) continue;
      const q = M.sorteiaFamilia(pac, M.mataEm(m, X, Y), S); if (!q) return pos; const e = S.entre(.78, 1.15) * mi; if (!M.cabe(m, pac, X, Y, M.raioPeca(q) * e, 1.15 - dens * .5)) continue;
      m.pecas.push({ p: q.id, x: X, y: Y, g: S() * 6.283, e, f: S.chance(.5) }); pos = true;
    } return pos;
  };
  M.cabe = (m, pac, x, y, r, aperto = .8, evita = true) => {
    if (m.masc && !M.aberto(m, x, y)) return false;
    if (evita && (M.canalEm(m, 'agua', x, y) > .42 || M.canalEm(m, 'estrada', x, y) > .3 || M.canalEm(m, 'pedra', x, y) > .4 || M.canalEm(m, 'piso', x, y) > .2 || M.canalEm(m, 'piso2', x, y) > .2)) return false;
    for (const o of m.pecas) { const q = pac.por[o.p]; if (!q || q.chato) continue; const R = Math.max(q.lx, q.ly) * o.e / 2; const d = Math.hypot(o.x - x, o.y - y); if (d > R * 1.42 + r) continue; if (q.grupo === 'natureza' && Math.abs(q.lx - q.ly) < 1) { if (d < (M.raioPeca(q) * o.e + r) * aperto) return false; } else if (M.naPeca(q, o, x, y, r * .8)) return false; }
    for (const w of m.paredes) if (M.distSeg(x, y, w.x1, w.y1, w.x2, w.y2) < r * .8 + .1) return false; return true;
  };

  // ---------- paredes: retas ficam em pedaços de 1 quadrado, para portas e apagar por trecho
  const igual = (a, b) => (Math.abs(a.x1 - b.x1) + Math.abs(a.y1 - b.y1) + Math.abs(a.x2 - b.x2) + Math.abs(a.y2 - b.y2) < .01) || (Math.abs(a.x1 - b.x2) + Math.abs(a.y1 - b.y2) + Math.abs(a.x2 - b.x1) + Math.abs(a.y2 - b.y1) < .01);
  // mat: material (js/materiais.js). Riscar por cima de uma parede pronta troca o material dela; sem mat, ela fica como está
  const veste = (w, mat) => { const n = { ...w }; if (mat) n.m = mat; else delete n.m; return n; };
  P.parede = (m, x1, y1, x2, y2, t = 0, mat) => { const l = Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1)); if (l < .01) return; const reta = x1 === x2 || y1 === y2, n = reta ? Math.max(1, Math.round(l)) : 1; for (let i = 0; i < n; i++) { const w = { x1: M.mis(x1, x2, i / n), y1: M.mis(y1, y2, i / n), x2: M.mis(x1, x2, (i + 1) / n), y2: M.mis(y1, y2, (i + 1) / n), t }; if (mat) w.m = mat; const k = m.paredes.findIndex(o => igual(o, w)); if (k < 0) m.paredes.push(w); else if (mat !== undefined && (m.paredes[k].m | 0) !== mat) m.paredes[k] = veste(m.paredes[k], mat); } };
  P.redonda = (m, cx, cy, r, mat) => { const n = Math.max(12, Math.round(r * 6.283 / 1)); let px = cx + r, py = cy; for (let i = 1; i <= n; i++) { const a = i / n * 6.283185, x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r; m.paredes.push({ x1: px, y1: py, x2: x, y2: y, t: 0, ...(mat ? { m: mat } : {}) }); px = x; py = y; } };
  P.paredeEm = (m, x, y, r = .5) => { let b = null, d = r; for (const w of m.paredes) { const q = M.distSeg(x, y, w.x1, w.y1, w.x2, w.y2); if (q < d) { d = q; b = w; } } return b; };
  P.trocaParede = (m, w, t, vid) => { const i = m.paredes.indexOf(w); if (i < 0) return; const n = m.paredes[i] = { ...w, t }; delete n.v; if (t === 2 && vid) n.v = vid; };
  P.vesteParede = (m, w, mat) => { const i = m.paredes.indexOf(w); if (i >= 0) m.paredes[i] = veste(w, mat); };
  P.tiraParedes = (m, x, y, r) => { const n = m.paredes.length; m.paredes = m.paredes.filter(w => M.distSeg(x, y, w.x1, w.y1, w.x2, w.y2) > r); return n !== m.paredes.length; };
  // enche um retângulo ou disco com uma camada, com borda seca
  P.enche = (m, x0, y0, x1, y1, canal, redondo, pele = 0) => { const PE = pele ? M.peleLe(m) : m.pele;
    const R = { x0: Math.max(0, Math.floor((x0 - .5) * Q)), y0: Math.max(0, Math.floor((y0 - .5) * Q)), x1: Math.min(m.l, Math.ceil((x1 + .5) * Q)), y1: Math.min(m.a, Math.ceil((y1 + .5) * Q)) }, cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, rx = (x1 - x0) / 2, ry = (y1 - y0) / 2;
    for (let j = R.y0; j < R.y1; j++) for (let i = R.x0; i < R.x1; i++) { const x = (i + .5) / Q, y = (j + .5) / Q; const d = redondo ? rx - Math.hypot(x - cx, y - cy) : Math.min(rx - Math.abs(x - cx), ry - Math.abs(y - cy)); const v = M.lim(.5 + d * 5, 0, 1); if (v <= 0) continue; const q = (j * m.l + i) * 4; for (const [n, [arr, o]] of CANAIS) { const z = q + o, a = m[arr]; if (n === canal) a[z] = Math.max(a[z], v * 255); else a[z] = Math.min(a[z], (1 - v) * 255); } const k = j * m.l + i; m.altura[k] *= 1 - v; if (PE && v > (pele && !(PE[k] & 127) ? .04 : .5)) PE[k] = pele; }
    return R;
  };
});
