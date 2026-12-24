/* Os planos de D&D: o mundo mortal e sete outros, cada um um globo com forma, mar, céu e luz próprios.
   Só dados e funções puras. As funções viajam como texto para os trabalhadores: nada de fora dentro delas.
   molda(B, x, y, z, u): B = [terra, serra, calor, umidade]; (x, y, z) é a direção no globo, z para o norte.
   casca(x, y, z, u): quanto o raio cresce ou encolhe ali. pele(a, o, u): a = [r, g, b, alfa]; alfa 0 vaza. */
(function (M) {
  'use strict';
  // ---------- ajudas do céu: rodam só na página. x, y em raios do globo, y para cima
  const lim = (v, a, b) => v < a ? a : v > b ? b : v, mis = (a, b, t) => a + (b - a) * t, sua = (a, b, v) => { const t = lim((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, TAU = Math.PI * 2;
  const acaso = (x, y) => { const v = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return v - Math.floor(v); };
  const ru = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u *= u * (3 - 2 * u); v *= v * (3 - 2 * v); return mis(mis(acaso(i, j), acaso(i + 1, j), u), mis(acaso(i, j + 1), acaso(i + 1, j + 1), u), v); };
  const nuvem = (x, y) => ru(x, y) * .53 + ru(x * 2.1 + 9, y * 2.1 + 4) * .27 + ru(x * 4.3 + 3, y * 4.3 + 7) * .13 + ru(x * 8.7, y * 8.7) * .07;
  // pinta ponto a ponto numa folha q vezes menor e estica: serve para tudo que é macio. f(x, y, d, o) preenche o = [r, g, b, a] de 0 a 1
  function macio(g, L, A, cx, cy, R, q, f) { const l = Math.ceil(L / q), a = Math.ceil(A / q), c = document.createElement('canvas'), o = [0, 0, 0, 1]; c.width = l; c.height = a; const k = c.getContext('2d'), im = k.createImageData(l, a), v = im.data; for (let j = 0, e = 0; j < a; j++) for (let i = 0; i < l; i++, e += 4) { const x = ((i + .5) * q - cx) / R, y = (cy - (j + .5) * q) / R; o[3] = 1; f(x, y, Math.hypot(x, y), o); v[e] = o[0] * 255; v[e + 1] = o[1] * 255; v[e + 2] = o[2] * 255; v[e + 3] = o[3] * 255; } k.putImageData(im, 0, 0); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, l * q, a * q); }
  const cor3 = (o, a, b, t) => { o[0] = mis(a[0], b[0], t); o[1] = mis(a[1], b[1], t); o[2] = mis(a[2], b[2], t); }, soma = (o, a, k) => { o[0] += a[0] * k; o[1] += a[1] * k; o[2] += a[2] * k; };
  // pontos de luz soltos, com brilho em volta
  function lumes(g, L, A, S, n, cores, r0, r1) { for (let i = 0; i < n; i++) { const x = S() * L, y = S() * A, r = mis(r0, r1, S() ** 3), c = cores[S() * cores.length | 0], h = g.createRadialGradient(x, y, 0, x, y, r * 5); h.addColorStop(0, `rgba(${c},.95)`); h.addColorStop(.18, `rgba(${c},.5)`); h.addColorStop(1, `rgba(${c},0)`); g.fillStyle = h; g.fillRect(x - r * 5, y - r * 5, r * 10, r * 10); } }

  // ---------- ajudas da vila (mesa.arranjo): rodam só na página, numa janela de m.larg por m.alt quadrados
  const tem = (pac, l) => l.find(f => pac.fam[f] && pac.fam[f].length);
  // acha até n lugares livres, com folga r, a mais de `longe` quadrados do meio e fora da beira da janela
  function vagas(m, pac, S, n, r, longe, f) { const cx = m.larg / 2, cy = m.alt / 2, R = Math.min(cx, cy) - r - 3; for (let i = 0; i < n * 14 && n > 0; i++) { const a = S() * TAU, d = mis(longe, R, Math.sqrt(S())), x = cx + Math.cos(a) * d, y = cy + Math.sin(a) * d; if (d < R && M.cabe(m, pac, x, y, r, 1)) { f(x, y); n--; } } }
  function poe(m, pac, S, l, x, y, e = 1) { const f = tem(pac, l); if (f) m.pecas.push({ p: pac.fam[f][S() * pac.fam[f].length | 0].id, x, y, g: S() * TAU, e: e * mis(.85, 1.15, S()), f: S() < .5 }); }
  const semeia = (m, pac, S, l, n, r, longe, e) => vagas(m, pac, S, n, r, longe, (x, y) => poe(m, pac, S, l, x, y, e));
  // buraco cheio, com coisas em volta da beira
  function poco(m, pac, S, r, l, n) { vagas(m, pac, S, 1, r + .5, 5, (x, y) => { M.pincel.agua(m, x, y, r, 1); M.pincel.agua(m, x, y, r * .7, 1); for (let i = 0; i < n; i++) { const a = (i + S() * .6) / n * TAU; poe(m, pac, S, l, x + Math.cos(a) * (r + .75), y + Math.sin(a) * (r + .75), .7); } }); }

  /* ---------- a vila de cada plano (mesa.arranjo): roda só na página. O motor levanta a vila de sempre; aqui ela é desmanchada e posta de pé do jeito do lugar.
     A janela tem 64 x 64 quadrados, o centro em 32, e o chão plano. Frente da peça: +y. A ideia da obra é a mesma de js/planos/cthulhu.js. */
  const MATO = 0, TERRA = 1, AREIA = 2, PEDRA = 3, ESTRADA = 4, PISO = 5, LAJE = 6, AGUA = 7, MEIO = 32, H = (a, b) => Math.sqrt(a * a + b * b);
  function obra(m, pac, sem) {
    const Q = M.POR_Q, S = M.Sorte(sem), L = m.l, A = m.chaoA, B = m.chaoB, k = { S, postos: [], chegadas: [] };
    const em = (x, y) => lim(y * Q | 0, 0, m.a - 1) * L + lim(x * Q | 0, 0, L - 1), le = k.le = (c, x, y) => { const i = em(x, y) * 4; return c < 4 ? A[i + c] : B[i + c - 4]; };
    k.h = (x, y) => m.altura[em(x, y)]; k.para = (x, y, a, b) => Math.atan2(x - a, b - y); k.em = (a, r) => [MEIO + Math.cos(a) * r, MEIO + Math.sin(a) * r];
    // f(x, y, i, d) em cada ponto do chão até r quadrados do centro
    k.campo = (r, f) => { const a = Math.max(0, (MEIO - r) * Q | 0), b = Math.min(L, (MEIO + r) * Q | 0); for (let j = a; j < b; j++) for (let i = a; i < b; i++) { const x = (i + .5) / Q, y = (j + .5) / Q, d = H(x - MEIO, y - MEIO); if (d < r) f(x, y, j * L + i, d); } };
    // pinta uma camada; a água apaga o calçamento e o calçamento apaga a água
    k.cobre = (i, c, v) => { if (v <= 0) return; v = v > 1 ? 255 : v * 255; const q = i * 4, t = 1 - Math.min(1, v / 110); if (c < 4) { if (v > A[q + c]) A[q + c] = v; } else if (v > B[q + c - 4]) B[q + c - 4] = v; if (c === AGUA) { for (let n = 0; n < 3; n++) B[q + n] *= t; A[q + PEDRA] *= t; A[q] *= t; } };
    k.seca = (i, v) => { B[i * 4 + 3] *= 1 - lim(v, 0, 1); };
    // rio e mar do mundo encostam na borda da janela: esses ficam
    { const P = 4, n = L / P | 0, v = new Uint8Array(n * n), f = [], ha = i => B[(((i / n | 0) * P + 2) * L + (i % n) * P + 2) * 4 + 3] > 40; for (let i = 0; i < n * n; i++) { const x = i % n, y = i / n | 0; if ((!x || !y || x === n - 1 || y === n - 1) && ha(i)) { v[i] = 1; f.push(i); } } while (f.length) { const i = f.pop(), x = i % n; for (const j of [x ? i - 1 : -1, x < n - 1 ? i + 1 : -1, i - n, i + n]) if (j >= 0 && j < n * n && !v[j] && ha(j)) { v[j] = 1; f.push(j); } } k.doMundo = (x, y) => v[Math.min(n - 1, y * Q / P | 0) * n + Math.min(n - 1, x * Q / P | 0)]; }
    // por onde as estradas do mundo chegam
    { let ant = 0, ini = 0; for (let i = 0; i <= 720; i++) { const a = i / 360 * Math.PI, [x, y] = k.em(a, 24.5), t = le(ESTRADA, x, y) > 120 || le(PEDRA, x, y) > 120; if (t && !ant) ini = a; if (!t && ant && a - ini > .02 && k.chegadas.length < 4) k.chegadas.push((a + ini) / 2); ant = t; } }
    // rios que chegam, por ângulo e meia largura. Água demais é mar ou lago: fica onde está
    k.rios = []; { let ini = -1, tot = 0; const N = 360, v = Array.from({ length: N }, (_, i) => { const [x, y] = k.em(i / N * TAU, 26.5); return le(AGUA, x, y) > 100; }), z = v.indexOf(false); for (let i = 1; i <= N; i++) { const j = (z + i) % N, w = z >= 0 && v[j]; tot += w; if (w && ini < 0) ini = i; if (!w && ini >= 0) { if (i - ini > 2) k.rios.push({ a: (z + (i + ini - 1) / 2) / N * TAU, w: Math.min(4, (i - ini) / N * TAU * 13) }); ini = -1; } } k.mar = z < 0 || tot > 70; const lago = k.doMundo; if (k.mar) k.rios = []; k.doMundo = k.mar ? (x, y) => H(x - MEIO, y - MEIO) > 21 && lago(x, y) : () => 0; } // mar que entrava na vila recua até a beira
    // sai a vila de sempre: casas, ruas, quintais e poça. Fica o mato de fora
    const torto = (x, y) => { const a = Math.atan2(y - MEIO, x - MEIO); return Math.sin(a * 3 + sem % 7) * 2.2 + Math.sin(a * 5 + sem % 11) * 1.4 + Math.sin(x * .9) * .5 + Math.sin(y * .8) * .5; };
    m.pecas = m.pecas.filter(p => { const q = pac.por[p.p], d = H(p.x - MEIO, p.y - MEIO); return q && (q.familia === 'ponte' && k.doMundo(p.x, p.y) || q.grupo === 'natureza' && d + torto(p.x, p.y) > 20); }); m.paredes.length = 0;
    k.campo(27, (x, y, i, d) => { const t = sua(22, 26, d), v = sua(18, 24, d + torto(x, y)), q = i * 4; A[q] *= d > 23 ? Math.max(t, v) : v; for (let n = 1; n < 4; n++) A[q + n] *= t; for (let n = 0; n < 3; n++) B[q + n] *= t; B[q + 3] *= k.mar ? sua(20.8, 22.6, d + Math.sin(Math.atan2(y - MEIO, x - MEIO) * 7) * .4) : sua(24.5, 26.5, d); m.altura[i] *= t; });
    // caminho de largura 2w por uma lista de pontos; alto: a altura do chão embaixo dele
    k.fita = (pts, w, c, { forca = 1, alto } = {}) => { for (let n = 1; n < pts.length; n++) { const [ax, ay] = pts[n - 1], [bx, by] = pts[n], dx = bx - ax, dy = by - ay, q = dx * dx + dy * dy || 1, x0 = Math.max(0, (Math.min(ax, bx) - w - 1) * Q | 0), x1 = Math.min(L, (Math.max(ax, bx) + w + 1) * Q | 0), y0 = Math.max(0, (Math.min(ay, by) - w - 1) * Q | 0), y1 = Math.min(m.a, (Math.max(ay, by) + w + 1) * Q | 0); for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { const x = (i + .5) / Q, y = (j + .5) / Q, t = lim(((x - ax) * dx + (y - ay) * dy) / q, 0, 1), d = H(x - ax - dx * t, y - ay - dy * t), e = j * L + i; if (d >= w + .5) continue; if (alto !== undefined) { const s = sua(w + .35, w + .05, d); m.altura[e] += (alto - m.altura[e]) * s; if (c !== AGUA) k.seca(e, s * 1.4); } if (c === AGUA || B[e * 4 + 3] < 90) k.cobre(e, c, (.5 + (w - d) * (c === AGUA && d < w ? .3 : 1.1)) * forca); } } };
    // peça no chão: não sobe em outra, nem na água, nem em degrau. Devolve false se não coube
    k.poe = (f, x, y, op = {}) => { const l = pac.fam[f] || []; if (!l.length || x < 2 || y < 2 || x > 62 || y > 62) return false; const q = l[op.i === undefined ? S() * l.length | 0 : op.i % l.length], e = op.e || 1, r = H(q.lx, q.ly) * e * (op.aperto || .4), g = op.g === undefined ? S() * TAU : op.g; if (!op.livre) { for (const p of k.postos) if (H(p[0] - x, p[1] - y) < p[2] + r) return false; const c = Math.cos(g), s = Math.sin(g), h = k.h(x, y); if (k.doMundo(x, y)) return false; for (const [u, v] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = x + (c * u * q.lx - s * v * q.ly) * e * .45, b = y + (s * u * q.lx + c * v * q.ly) * e * .45; if (le(AGUA, a, b) > 70 || Math.abs(k.h(a, b) - h) > .3 || h < (op.fundo || -.3) || op.semRua && (le(PEDRA, a, b) > 110 || le(ESTRADA, a, b) > 110 || le(LAJE, a, b) > 110)) return false; } }
      if (!op.chao) k.postos.push([x, y, r]); m.pecas = m.pecas.filter(p => p.novo || H(p.x - x, p.y - y) > r + .7); m.pecas.push({ p: q.id, x, y, g, e, f: false, novo: 1 }); return true; };
    // o rio contorna a vila pela beira e segue; sozinho, acaba num remanso. Onde cruza estrada, ponte
    k.contorna = (ponte = 'ponte') => { const R = 23.4, r = k.rios, gir = a => a - Math.round(a / TAU) * TAU; for (let i = 0; i < r.length; i += 2) { const a = r[i], b = r[i + 1], v = b ? gir(b.a - a.a) : S.chance(.5) ? 1 : -1, n = Math.ceil(Math.abs(v) * 14), l = [k.em(a.a, 27.5)]; for (let j = 0; j <= n; j++) { const u = j / n, f = b ? Math.min(u, 1 - u) : u; l.push(k.em(a.a + v * u, R + 2.6 * (1 - sua(0, .16, f)))); } if (b) l.push(k.em(b.a, 27.5)); for (let j = 1; j < l.length; j++) k.fita([l[j - 1], l[j]], mis(1.5, j < l.length / 2 || !b ? a.w : b.w, 1 - sua(0, Math.min(4, l.length / 2), b ? Math.min(j, l.length - j) : j)), AGUA, { alto: 0 }); if (!b) { const f = l[l.length - 1]; k.fita([f, [f[0] + .01, f[1]]], 2.6, AGUA, { alto: 0 }); } for (const c of k.chegadas) { const q = gir(c - a.a) / v; if (q > .02 && q < .98) { const [x, y] = k.em(c, R); k.poe(ponte, x, y, { g: c + Math.PI / 2, livre: true }); } } } };
    // ou corre reto para dentro até r quadrados do centro
    k.corre = (ate, cx = MEIO, cy = MEIO) => { for (const { a, w } of k.rios) { const [x, y] = k.em(a, 28), l = H(cx - x, cy - y), n = 12, f = l - (typeof ate === 'function' ? ate(Math.atan2(y - cy, x - cx)) : ate), P = u => { const c = Math.sin(u * 3.1) * Math.sin(u * Math.PI) * 1.6; return [x + (cx - x) / l * f * u - (cy - y) / l * c, y + (cy - y) / l * f * u + (cx - x) / l * c]; }; for (let i = 0; i < n; i++) k.fita([P(i / n), P((i + 1) / n)], mis(w, Math.min(w, 1.5), sua(0, .7, i / n)), AGUA); } };
    // tenta as famílias na ordem até uma caber
    k.uma = (fs, x, y, op) => fs.some(f => k.poe(f, x, y, op));
    k.mato = (lista, n, r0, r1, op = {}) => { for (let t = 0; t < n; t++) { const [x, y] = k.em(S() * TAU, Math.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * S())); k.poe(S.um(lista), x, y, { semRua: true, aperto: .34, e: S.entre(.75, 1.2), ...op }); } };
    k.fim = () => { m.pecas = m.pecas.filter(p => p.novo || !((le(AGUA, p.x, p.y) > 90 || Math.abs(k.h(p.x, p.y)) > .3) && !k.doMundo(p.x, p.y))); for (const p of m.pecas) delete p.novo; };
    return k;
  }
  // corta linhas em pedaços curtos com a caixa de cada um: longe da caixa nem se mede. Ponto: [x, y, meia largura]
  const traca = (linhas, folga) => { const P = []; for (const l of linhas) for (let a = 0; a < l.length - 1; a += 5) { const q = l.slice(a, a + 6), X = q.map(v => v[0]), Y = q.map(v => v[1]); P.push([Math.min(...X) - folga, Math.min(...Y) - folga, Math.max(...X) + folga, Math.max(...Y) + folga, q]); } // quanto o ponto está dentro do traço; longe de todos, -folga
    return (x, y) => { let e = -folga; for (const [x0, y0, x1, y1, l] of P) if (x > x0 && x < x1 && y > y0 && y < y1) for (let n = 1; n < l.length; n++) { const A = l[n - 1], B = l[n], dx = B[0] - A[0], dy = B[1] - A[1], t = lim(((x - A[0]) * dx + (y - A[1]) * dy) / (dx * dx + dy * dy), 0, 1), u = x - A[0] - dx * t, v = y - A[1] - dy * t, d = A[2] + (B[2] - A[2]) * t - Math.sqrt(u * u + v * v); if (d > e) e = d; } return e; }; };
  const perto = (l, x, y) => l.reduce((a, q) => H(q[0] - x, q[1] - y) < H(a[0] - x, a[1] - y) ? q : a, l[0]);
  const VILA = {
    // roda em pétalas em volta de um lago, com anel de cogumelos gigantes no meio. Nenhum caminho reto
    fadas(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * TAU, n = S.um([3, 5, 6]), R0 = S.entre(9.6, 10.6), amp = S.entre(1.5, 2.3), giro = S.chance(.5) ? 1 : -1, roda = a => R0 + amp * Math.cos(n * (a - g0)), pts = Array.from({ length: 97 }, (_, i) => k.em(i / 96 * TAU, roda(i / 96 * TAU))), lago = S.entre(2.2, 3.1);
      k.campo(24, (x, y, i, d) => { const a = Math.atan2(y - MEIO, x - MEIO); k.cobre(i, MATO, sua(.15, .95, Math.sin(d * 1.15 - a * giro * 2 + g0) * .8 + Math.sin(x * .8) * .2 + Math.sin(y * .7) * .2) * sua(23, 18, d)); k.cobre(i, AGUA, .5 + (lago * (1 + .2 * Math.cos(n * (a - g0))) - d) * .9); });
      k.contorna(); k.fita(pts, .6, AREIA); for (const a of k.chegadas) { const l = []; for (let t = 0; t <= 14; t++) { const u = t / 14, b = a + giro * .75 * Math.sin(u * Math.PI * .5) * u; l.push(k.em(b, mis(25, roda(b), u))); } k.fita(l, .7, AREIA); }
      const N = 8 + S.int(0, 2); for (let i = 0; i < N; i++) { const [x, y] = k.em(g0 + i / N * TAU, lago + 2.7); k.poe('fungo_gigante', x, y, { aperto: .26, e: S.entre(.72, .95) }); const [u, v] = k.em(g0 + (i + .5) / N * TAU, lago + 1.5); k.poe('cogumelo_luz', u, v, { aperto: .2 }); }
      for (let i = 0, c = 0; i < n * 2 + (n < 5 ? 3 : 0); i++) { const V = n * 2 + (n < 5 ? 3 : 0), a = g0 + (i + .5) / V * TAU + S.sino() * .06, r = roda(a) + S.entre(3.9, 4.8), [x, y] = k.em(a, r), g = k.para(x, y, MEIO, MEIO) + S.sino() * .3; if (k.uma(c % 4 === 1 ? ['casa_fungo', 'cabana_fungo'] : c === 2 ? ['torre_fungo', 'cabana_fungo'] : ['cabana_fungo'], x, y, { g, aperto: .36, semRua: true })) c++; }
      for (let i = 0; i < 97; i++) { const a = i / 96 * TAU; for (const s of [-1, 1]) { const [x, y] = k.em(a, roda(a) + s * 1.35); k.poe('flores', x, y, { aperto: .24, e: 1.35, i: i / 8 | 0 }); } }
      for (let t = 0, c = 0; t < 40 && c < 4; t++) { const [x, y] = k.em(S() * TAU, S.entre(16, 21)); if (k.postos.some(p => H(p[0] - x, p[1] - y) < p[2] + 2.4)) continue; c++; const r = S.entre(1.3, 1.9), q = 7 + (r * 2 | 0); for (let i = 0; i < q; i++) k.poe(i % 3 ? 'cogumelos' : 'fungo_moita', x + Math.cos(i / q * TAU) * r, y + Math.sin(i / q * TAU) * r, { aperto: .16, e: .8 }); k.poe(S.um(['flores', 'fungo_coral', 'cogumelo_luz']), x, y, { aperto: .2 }); }
      k.mato(['flores', 'fungo_moita', 'flores', 'fungo_coral', 'carvalho', 'arbusto', 'flores', 'fungo_gigante'], 120, 6, 24); k.fim();
    },
    // a mesma vila do Mundo Mortal, no mesmo lugar, muito tempo depois
    sombras(m, o, pac, sem) {
      const S = M.Sorte(sem), Q = M.POR_Q, novas = [], poe = (f, x, y, op) => { const l = pac.fam[f]; if (l && l.length) novas.push({ p: l[S() * l.length | 0].id, x, y, g: S() * TAU, e: S.entre(.85, 1.2), f: false, ...op }); };
      const fica = /^(capela|templo|torre|castelo|muralha|portao|ponte|pier|estatua|est_|deus_|poco|fonte|lapide|mausoleu|obelisco|lampiao|cerca)/, some = /^(horta|varal|barraca|banca|feno|canteiro|flores|cogumelos|estandarte|palco|galinh|boneco|banco_rua)/, tomba = /^(carroca|carrocao|barril|caixote|barco)/;
      m.pecas = m.pecas.filter(p => { const q = pac.por[p.p]; if (!q || fica.test(q.familia)) return true; if (some.test(q.familia)) { if (S.chance(.22)) poe(S.um(['ossos', 'espinheiro_negro', 'arvore_seca']), p.x, p.y); return false; } if (tomba.test(q.familia)) { p.g += S.entre(.6, 2.4); return S.chance(.6); }
        if (q.grupo === 'natureza') { if (/^(carvalho|pinheiro|arbusto|sebe)/.test(q.familia)) { if (S.chance(.55)) poe('arvore_seca', p.x, p.y); return S.chance(.12) || false; } return true; }
        if (q.grupo === 'construcoes' && S.chance(.42)) { const n = 3 + (q.lx * q.ly / 5 | 0), c = Math.cos(p.g), s = Math.sin(p.g); for (let i = 0; i < n * 3; i++) { const w = S(), b = S.chance(.5), z = S.chance(.5) ? .42 : -.42, u = (i % 4 ? b ? z : (w - .5) * .84 : (w - .5) * .7) * q.lx, v = (i % 4 ? b ? (w - .5) * .84 : z : (S() - .5) * .7) * q.ly; poe(i % 9 === 8 ? 'pedra' : 'escombros', p.x + c * u - s * v, p.y + s * u + c * v, { e: S.entre(.8, 1.35) }); } M.pincel.chao(m, p.x, p.y, Math.max(q.lx, q.ly) * .55, 'terra', .8); return false; } return true; });
      m.pecas.push(...novas); // o mato tomou as ruas aos pedaços
      for (let j = 0; j < m.a; j++) for (let i = 0; i < m.l; i++) { const x = i / Q, y = j / Q, d = H(x - MEIO, y - MEIO); if (d > 24) continue; const e = (j * m.l + i) * 4, v = sua(-.15, .75, Math.sin(x * .83 + sem % 9) * .5 + Math.sin(y * .71 + x * .3) * .5 + Math.sin(x * 2.3 - y * 1.7) * .3) * sua(24, 20, d); m.chaoB[e] *= 1 - v * .85; m.chaoA[e + 3] *= 1 - v * .7; }
      vagas(m, pac, S, 1, 3.2, 8, (x, y) => { const g = S() * TAU, c = Math.cos(g), s = Math.sin(g); for (let i = -2; i <= 2; i++) for (let j = -1; j <= 1; j++) if (S.chance(.88)) poe('lapide', x + c * i * 1.4 - s * j * 2, y + s * i * 1.4 + c * j * 2, { g: g + S.sino() * .15, e: 1 }); }); semeia(m, pac, S, ['menir_negro'], 2, .9, 6, 1); poe('fogueira', MEIO + S.sino() * 2 + 2, MEIO + S.sino() * 2 + 2, { e: .8 }); // alguém passou a noite aqui
    },
    // quatro degraus de pedra, um canal de lava no pé de cada um, casas em fila e o tribunal no alto
    infernos(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = (k.chegadas.length ? S.um(k.chegadas) + Math.PI : S() * TAU), co = Math.cos(g0), si = Math.sin(g0), bico = S.entre(-.17, .19), em = (u, v) => [MEIO + u * co - v * si, MEIO + u * si + v * co], T = [-9.6, -.2, 9.2], P = 1.45;
      // cada canal acaba numa poça redonda, na beira do degrau
      const poca = T.flatMap(t => [-1, 1].map(s => { let v = 6; while (v < 22 && H(t - 1.05 - v * bico, v) < 19.9) v += .1; return [...em(t - 1.05 - v * bico, s * v), S.entre(1.7, 2.2)]; }));
      k.campo(24.5, (x, y, i, d) => { const u = (x - MEIO) * co + (y - MEIO) * si, v = -(x - MEIO) * si + (y - MEIO) * co, w = u + Math.abs(v) * bico, borda = sua(23.2, 21.6, d); if (d > 23.2) return; let h = 0; for (const t of T) { h += P * sua(-.12, .12, w - t); if (d < 19.9 && Math.abs(v) > 1.7) { const c = .8 - Math.abs(w - t + 1.05); if (c > -.3) { m.altura[i] = 0; k.cobre(i, AGUA, .5 + c * 1.1); } } } for (const [a, b, r] of poca) { const c = r * (1 + .09 * Math.sin(3 * Math.atan2(y - b, x - a) + r * 9)) - H(x - a, y - b); if (c > -.3) k.cobre(i, AGUA, .5 + c * 1.1); else if (c > -1) k.cobre(i, PEDRA, 1.4 * (1 + c)); } m.altura[i] = h * borda - .3 * sua(.35, .6, m.chaoB[i * 4 + 3] / 255) * borda; for (const t of T) if (k.le(AGUA, x, y) < 90) k.cobre(i, PEDRA, (.5 + (.6 - Math.abs(w - t - 1.1)) * 1.1) * borda); if (w > T[2] + .3 && Math.abs(v) < 5.4) k.cobre(i, LAJE, borda); if (Math.sin(x * .9 + y * .3) + Math.sin(y * .8 - x * .2) > .7) k.cobre(i, TERRA, .7 * borda); });
      k.contorna('ponte_pedra'); for (const n of [0, 1, 2, 3]) { const a = n ? T[n - 1] + .3 : -23, b = n < 3 ? T[n] - .2 : 13; k.fita([em(a, 0), em(b, 0)], 1.35, LAJE); } for (const a of k.chegadas) k.fita([k.em(a, 25), perto([em(-20, 0), em(-14, 0)], ...k.em(a, 25))], .9, PEDRA);
      const gd = k.para(...em(0, 0), ...em(-5, 0)); for (const t of T) for (const v of [-.8, .8]) k.poe('escada', ...em(t - .75, v), { g: gd, livre: true, e: 1 });
      // fileiras viradas para quem sobe
      for (const [n, u] of [-15.2, -4.95, 4.45].entries()) for (const s of [-1, 1]) for (const [j, v] of [4.9, 10.4, 15.6].entries()) { const [x, y] = em(u - v * bico, s * v); if (H(x - MEIO, y - MEIO) > 20.2) continue; k.uma(j === 2 || n === 2 && j ? ['torre_lava', 'cabana_lava'] : (n + j) % 2 ? ['cabana_lava'] : ['casa_lava', 'cabana_lava'], x, y, { g: gd - s * Math.atan(bico), aperto: .34 }); }
      for (const u of [10.8, 13.2, 15.6]) for (const s of [-1, 1]) k.poe(u === 13.2 ? 'braseiro' : 'coluna', ...em(u, s * 3.1), { g: gd, aperto: .3, e: u === 13.2 ? 1.2 : 1.35 }); k.poe('trono', ...em(17.6, 0), { g: gd, e: 1.9 }); for (const s of [-1, 1]) { k.poe('estandarte', ...em(17.6, s * 2.3), { g: gd, e: 1.3, aperto: .3 }); k.poe(s > 0 ? 'prisao' : 'torre_lava', ...em(13.8 - 8.6 * bico, s * 8.6), { g: gd, aperto: .36 }); }
      for (const t of T) for (const s of [-1, 1]) k.poe('braseiro', ...em(t + .7, s * 2.1), { aperto: .3 }); for (const t of T) for (let v = -20; v <= 20; v += 5) if (Math.abs(v) > 3) k.poe('estandarte', ...em(t + .55 - Math.abs(v) * bico, v), { g: gd, aperto: .28 });
      k.mato(['basalto', 'fumarola', 'pinheiro_brasa', 'basalto', 'fumarola'], 80, 6, 23, { fundo: -.1 }); k.fim();
    },
    // casas tortas penduradas na beira de um poço sem fundo. Rua não há, só chão pisado e rachaduras
    abismo(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * TAU, [cx, cy] = k.em(g0, S.entre(1, 5)), R = S.entre(7.4, 9.4), f = [S() * TAU, S() * TAU, S() * TAU], raio = a => R * (1 + .15 * Math.sin(2 * a + f[0]) + .1 * Math.sin(3 * a + f[1]) + .04 * Math.sin(8 * a + f[2])), P = a => [cx + Math.cos(a) * raio(a), cy + Math.sin(a) * raio(a)], em = (a, e) => [cx + Math.cos(a) * (raio(a) + e), cy + Math.sin(a) * (raio(a) + e)];
      const fen = [], furos = []; for (let i = 0; i < 6; i++) { let a = g0 + i * 1.05 + S.sino() * .3, [x, y] = em(a, -.6); const l = [[x, y]]; for (let j = 0; j < 7; j++) { a += S.entre(-.75, .75); x += Math.cos(a) * 1.7; y += Math.sin(a) * 1.7; l.push([x, y]); } fen.push(l); }
      const racha = traca(fen.map(l => l.map((q, n) => [...q, .5 * (1 - (n + .5) / l.length)])), 1.5);
      for (let t = 0; t < 60 && furos.length < 4; t++) { const [x, y] = k.em(S() * TAU, S.entre(9, 20)), r = S.entre(1.1, 2.3), a = Math.atan2(y - cy, x - cx); if (H(x - cx, y - cy) > raio(a) + 7 && furos.every(q => H(q[0] - x, q[1] - y) > q[2] + r + 3) && k.rios.every(q => H(x - k.em(q.a, 22)[0], y - k.em(q.a, 22)[1]) > r + 6)) furos.push([x, y, r]); }
      k.campo(24.5, (x, y, i, d) => { if (k.doMundo(x, y)) return; const a = Math.atan2(y - cy, x - cx), e = raio(a) - H(x - cx, y - cy) + Math.sin(x * 2.1 + y) * .14, prat = 1.1 + 1.1 * (.5 + .5 * Math.sin(a * 2 + f[1])); let h = -2.3 * sua(0, .5, e) - 4.6 * sua(prat, prat + .7, e); if (e > prat + .9) k.cobre(i, AGUA, .5 + (e - prat - 1.5) * .7); if (e > 0 && e < prat + 1.2) k.cobre(i, TERRA, .9); for (const [u, v, r] of furos) { const q = r - H(x - u, y - v) + Math.sin(x * 3 + y * 2) * .1; h = Math.min(h, -4.4 * sua(0, .55, q)); if (q > .7) k.cobre(i, AGUA, .5 + (q - .95)); } h = Math.min(h, -1.9 * sua(-.12, .2, racha(x, y))); m.altura[i] = h; k.cobre(i, TERRA, sua(4.6, .6, -e) * (e < 0 ? .75 + .25 * Math.sin(x * 1.3) * Math.sin(y * 1.1) : 0)); });
      k.corre(a => raio(a) - 2.6, cx, cy); for (const a of k.chegadas) { const [x, y] = k.em(a, 25), b = Math.atan2(y - cy, x - cx), l = [[x, y]]; for (let t = 1; t <= 5; t++) { const u = t / 5; l.push([mis(x, em(b, 1.6)[0], u) + S.sino() * 1.1, mis(y, em(b, 1.6)[1], u) + S.sino() * 1.1]); } k.fita(l, .7, TERRA); }
      for (let i = 0, n = 0; i < 34 && n < 15; i++) { const a = g0 + i * 2.4 + S.sino() * .25, [x, y] = em(a, S.entre(2.5, 3.2) + (i > 12 ? S.entre(3, 6.5) : 0)); if (H(x - MEIO, y - MEIO) > 22) continue; if (k.uma(n === 1 ? ['torre_podre', 'cabana_podre'] : n % 4 === 2 ? ['casa_podre', 'cabana_podre'] : S.um([['cabana_podre'], ['cabana_treva'], ['cabana_podre']]), x, y, { g: k.para(x, y, cx, cy) + S.entre(-.75, .75), aperto: .33, e: S.entre(.86, 1.08) })) n++; }
      for (let i = 0; i < 4; i++) { const a = g0 + .6 + i * 1.6 + S.sino() * .3, [x, y] = em(a, -.5); k.poe('prancha', x, y, { g: k.para(x, y, cx, cy) + S.sino() * .2, aperto: .2, livre: true, chao: true }); }
      k.poe('cranio_gigante', ...em(g0 + 2.1, 2.2), { g: k.para(...em(g0 + 2.1, 2.2), cx, cy), e: 1.1 }) || k.poe('cranio_gigante', ...em(g0 + 4.4, 2.4), { e: 1 }); for (let i = 0; i < 30; i++) k.poe(S.um(['ossada', 'ossada', 'espinheiro_negro', 'pedra_negra', 'bolha_podre']), ...em(S() * TAU, S.entre(.7, 1.6)), { aperto: .3, e: S.entre(.7, 1.1) });
      k.mato(['espinheiro_negro', 'arvore_morta', 'ossada', 'arvore_podre', 'estalagmite', 'cogumelo_luz', 'costela', 'bolha_podre'], 90, 6, 23.5); k.fim();
    },
    // três patamares redondos, quatro escadarias, colunas na beira e a água do alto caindo de um para o outro
    celestial(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = k.chegadas.length ? k.chegadas[0] : S() * TAU, R = [S.entre(6, 6.5), S.entre(15.8, 16.4)], P = 1.6, D = [0, 1, 2, 3].map(i => g0 + i * Math.PI / 2), A = S.chance(.5) ? [0, 1, 2, 3] : S.chance(.5) ? [0, 2] : [1, 3], quedas = A.map(i => D[i] + Math.PI / 4), templo = S.chance(.62), gir = a => a - Math.round(a / TAU) * TAU;
      k.campo(24, (x, y, i, d) => { if (k.doMundo(x, y)) return; const a = Math.atan2(y - MEIO, x - MEIO); let h = P * (sua(R[0] + .1, R[0] - .1, d) + sua(R[1] + .1, R[1] - .1, d)), agua = templo ? .55 - Math.abs(d - 4.9) : -9; for (const q of quedas) { const t = gir(a - q); if (Math.abs(t) < 1) { if (d > (templo ? 4.6 : 2) && d < R[1] + 3) agua = Math.max(agua, .55 + .12 * Math.sin(d * 1.7) - Math.abs(Math.sin(t)) * d); agua = Math.max(agua, 2 - H(x - MEIO - Math.cos(q) * (R[1] + 3), y - MEIO - Math.sin(q) * (R[1] + 3))); } }
        if (d < R[0] - .5) k.cobre(i, LAJE, 1); k.cobre(i, LAJE, .5 + (.8 - Math.abs(d - R[0] - 1.5)) * 1.1); k.cobre(i, PEDRA, .5 + (.7 - Math.abs(d - R[1] - 1.5)) * 1.1); if (d > R[0] + 2.5) k.cobre(i, MATO, sua(.2, 1, Math.sin(d * 1.4) + .3 * Math.sin(x)) * sua(22, 17, d) * .8); if (agua > -.5) { k.cobre(i, AGUA, .5 + agua * 1.2); h -= .28 * sua(-.05, .25, agua); } m.altura[i] = h; });
      k.contorna('ponte_pedra'); if (templo) for (const q of D) k.fita([k.em(q, 3), k.em(q, R[0] - .4)], 1.3, LAJE, { alto: P * 2 });
      for (const q of D) { k.fita([k.em(q, R[0] + .4), k.em(q, R[1] - .4)], 1.3, LAJE); k.fita([k.em(q, R[1] + .4), k.em(q, k.chegadas.some(c => Math.abs(gir(c - q)) < .5) ? 24.5 : 20.4)], 1.2, LAJE); const n = [-Math.sin(q), Math.cos(q)]; for (const r of R) for (const s of [-1.6, 0, 1.6]) { const [x, y] = k.em(q, r + .85); k.poe('escada', x + n[0] * s, y + n[1] * s, { g: k.para(x, y, ...k.em(q, 30)), livre: true }); } }
      for (const c of k.chegadas) if (!D.some(q => Math.abs(gir(c - q)) < .5)) { const l = []; const q = D.reduce((a, b) => Math.abs(gir(c - a)) < Math.abs(gir(c - b)) ? a : b); for (let t = 0; t <= 8; t++) l.push(k.em(c - gir(c - q) * t / 8, mis(25, R[1] + 1.5, sua(0, 1, t / 8)))); k.fita(l, .8, PEDRA); }
      k.poe(templo ? S.um(['templo_sol', 'templo_colunas']) : 'fonte_grande', MEIO, MEIO, { g: k.para(MEIO, MEIO, ...k.em(g0, 9)), livre: true, e: templo ? .95 : 1 });
      for (const [r, n] of [[R[0] - .75, 28], [R[1] - .75, 48]]) for (let i = 0; i < n; i++) { const a = g0 + (i + .5) / n * TAU, na = l => l.some(q => Math.abs(gir(a - q)) * r < 2.3); if (!na(D) && !na(quedas)) k.poe('coluna', ...k.em(a, r), { aperto: .3, e: 1.05 }); }
      const casa = (a, r, fs) => { const [x, y] = k.em(a, r); return H(x - MEIO, y - MEIO) < 21.5 && k.uma(fs, x, y, { g: k.para(x, y, MEIO, MEIO), aperto: .35, semRua: true }); };
      for (const [i, q] of D.entries()) for (const s of [-1, 1]) { casa(q + Math.PI / 4 + s * .4, R[0] + 5.4, (i + (s > 0)) % 2 ? ['mansao', 'casa', 'sobrado'] : ['casa', 'sobrado']); casa(q + Math.PI / 4 + s * .36, R[1] + 4.7, S.chance(.75) ? ['casa', 'sobrado'] : ['obelisco']); }
      const deus = S.um(['deus_sol', 'deus_justica', 'deus_saber', 'deus_colheita', 'deus_lua']); for (const q of D) for (const s of [-1, 1]) { const n = [-Math.sin(q), Math.cos(q)], [x, y] = k.em(q, R[1] + 3.2); k.poe(s > 0 ? deus : 'obelisco', x + n[0] * 2.8 * s, y + n[1] * 2.8 * s, { g: k.para(x, y, ...k.em(q, 40)), aperto: .3 }); }
      k.mato(['canteiro', 'flores', 'flores', 'sebe', 'carvalho', 'flores', 'arbusto'], 130, 7.5, 23.5); k.fim();
    },
    // lago por todo lado: cada casa no seu tablado de madeira, ligada às outras por passarelas
    agua(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * TAU, V = S.int(6, 8), N = [[MEIO, MEIO, 3]], ilhas = []; for (let i = 0; i < V; i++) { const [x, y] = k.em(g0 + i / V * TAU + S.sino() * .12, S.entre(10, 14.5)); N.push([x, y, S.entre(3.2, 3.9)]); }
      for (let t = 0; t < 60 && ilhas.length < 7; t++) { const [x, y] = k.em(S() * TAU, S.entre(5, 21)), r = S.entre(1.2, 2.6); if ([...N, ...ilhas].every(q => H(q[0] - x, q[1] - y) > q[2] + r + 1.2)) ilhas.push([x, y, r]); }
      k.campo(26, (x, y, i, d) => { const a = Math.atan2(y - MEIO, x - MEIO), R = 22.6 + Math.sin(a * 3 + g0) * 1.4 + Math.sin(a * 7) * .6; let s = R - d; for (const [u, v, r] of ilhas) { const e = r + Math.sin(x * 1.9 + y) * .2 - H(x - u, y - v); s = Math.min(s, -e); k.cobre(i, AREIA, .5 + e * .8); if (e > .9) k.cobre(i, MATO, (e - .9) * 1.4); } k.cobre(i, AGUA, .5 + s * .45); k.cobre(i, AREIA, sua(1.6, .3, Math.abs(R - d)) * .8); });
      const liga = (a, b, w = .62) => k.fita([a, b], w, PISO, { alto: .32 }); for (let i = 1; i <= V; i++) { liga(N[i], N[i % V + 1]); if (i % 2 || S.chance(.3)) liga(N[0], N[i]); } for (const [x, y, r] of N) k.fita([[x - .01, y], [x + .01, y]], r, PISO, { alto: .32 }); for (const a of k.chegadas.length ? k.chegadas : [g0]) liga(k.em(a, 24.4), perto(N.slice(1), ...k.em(a, 24)), .75);
      k.poe('deus_mar', MEIO, MEIO, { g: g0, e: 1.1 }); for (let i = 0; i < 5; i++) k.poe(S.um(['barril', 'caixote', 'barril']), ...k.em(g0 + i * 1.256, 2.2), { aperto: .3 });
      for (let i = 1; i <= V; i++) { const [x, y] = N[i], a = Math.atan2(y - MEIO, x - MEIO), px = x + Math.cos(a) * .7, py = y + Math.sin(a) * .7; k.uma(i % 3 === 1 ? ['sobrado', 'casebre'] : i % 3 ? ['cabana', 'casebre'] : ['casebre'], px, py, { g: k.para(px, py, MEIO, MEIO), aperto: .33 }); const [bx, by] = [x + Math.cos(a + 1.1) * (N[i][2] + 1.3), y + Math.sin(a + 1.1) * (N[i][2] + 1.3)]; if (k.le(AGUA, bx, by) > 120) k.poe('barco', bx, by, { g: a + 1.1, livre: true }); const [qx, qy] = [x + Math.cos(a) * (N[i][2] + 1.2), y + Math.sin(a) * (N[i][2] + 1.2)]; if (i % 2) k.poe('pier', qx, qy, { g: k.para(qx, qy, MEIO, MEIO), livre: true }); }
      for (const [x, y, r] of ilhas) { k.poe('palmeira', x, y, { aperto: .3 }); for (let i = 0; i < 6; i++) k.poe(S.um(['junco', 'folhagem', 'junco']), x + Math.cos(i) * r * .7, y + Math.sin(i) * r * .7, { aperto: .2, livre: true }); }
      for (let i = 0; i < 150; i++) { const [x, y] = k.em(S() * TAU, S.entre(4, 23)), w = k.le(AGUA, x, y); if (w > 90) k.poe(w > 190 ? 'nenufar' : 'junco', x, y, { livre: true, chao: true, e: S.entre(.7, 1.3) }); } k.mato(['junco', 'folhagem', 'palmeira'], 50, 19, 25); k.fim();
    },
    // pedaços de chão no meio do céu, com ponte de um para o outro e nuvem lá embaixo
    ar(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * TAU, V = S.int(5, 6), N = [[MEIO, MEIO, S.entre(4.2, 5), S() * 7]]; for (let i = 0; i < V; i++) { const [x, y] = k.em(g0 + i / V * TAU + S.sino() * .1, S.entre(12.4, 14.4)); N.push([x, y, S.entre(3.7, 4.6), S() * 7]); } const solta = Array.from({ length: 9 }, () => [...k.em(S() * TAU, S.entre(7, 21)), S.entre(.7, 1.5), S() * 7]).filter(q => N.every(n => H(n[0] - q[0], n[1] - q[1]) > n[2] + q[2] + 1.4));
      const T = N.concat(solta), lasca = ([u, v, r, f], x, y) => { const a = Math.atan2(y - v, x - u) + f, s = TAU / 7, t = Math.abs((a % s + s) % s - s / 2); return r * Math.cos(s / 2) / Math.cos(s / 2 - t) * (1 + .1 * Math.sin(a * 2 + f)) - H(x - u, y - v); };
      k.campo(26, (x, y, i, d) => { const a = Math.atan2(y - MEIO, x - MEIO); let e = d - (22.6 + Math.sin(a * 5 + g0) * .9 + Math.sin(a * 11) * .4); for (const n of T) if (H(x - n[0], y - n[1]) < n[2] * 1.2 + 1.6) e = Math.max(e, lasca(n, x, y)); if (k.doMundo(x, y)) return; const nu = nuvem(x * .13 + g0 * 3, y * .13 + 2) + .12 * (nuvem(x * .7, y * .7) - .5); m.altura[i] = -6.2 * sua(.1, -.55, e); if (e < -.4) { k.cobre(i, AREIA, 1); k.cobre(i, AGUA, Math.min(.5 + (-.75 - e) * .8, .5 + (.47 - nu) * 3.2)); } else k.cobre(i, PEDRA, sua(-.5, .3, e) * (d < 22 ? .55 : 0)); });
      k.corre(20.6); const liga = (a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], l = H(dx, dy), c = a[2] || 0, d = b[2] || 0, t = (c + (l - d)) / 2 / l, x = a[0] + dx * t, y = a[1] + dy * t, g = Math.atan2(dy, dx) + Math.PI / 2; k.fita([a, b], .5, LAJE, { alto: 0 }); k.poe('ponte', x, y, { g, livre: true, e: Math.max(.8, Math.min(1.25, (l - c - d + 1.4) / 5)) }); }; for (let i = 1; i <= V; i++) { liga(N[0], N[i]); if (S.chance(.35)) liga(N[i], N[i % V + 1]); } for (const a of k.chegadas.length ? k.chegadas : [g0]) liga([...k.em(a, 23.6), 0], perto(N.slice(1), ...k.em(a, 24)));
      k.poe(S.um(['moinho', 'templo_colunas', 'moinho']), MEIO, MEIO, { e: .95, aperto: .32, g: g0 }); for (let i = 1; i <= V; i++) { const [x, y, r] = N[i], a = Math.atan2(y - MEIO, x - MEIO), px = x + Math.cos(a) * .9, py = y + Math.sin(a) * .9; k.uma(i % 3 === 0 ? ['torre', 'sobrado'] : i % 3 === 1 ? ['sobrado', 'casebre'] : ['moinho', 'casebre'], px, py, { g: k.para(px, py, MEIO, MEIO), aperto: .33 }); for (let j = 0; j < 7; j++) k.poe(j % 3 ? S.um(['cristal', 'pedrinhas']) : 'estandarte', x + Math.cos(a + 1 + j) * (r - .8), y + Math.sin(a + 1 + j) * (r - .8), { aperto: .3, e: .9 }); } for (const [x, y] of solta) k.poe(S.um(['cristal', 'arbusto', 'pinheiro']), x, y, { aperto: .16, e: .8 }); k.mato(['pinheiro', 'cristal', 'pedra'], 60, 22, 25); k.fim();
    },
    // uma cratera de lava no meio, cinco fatias de chão e as casas entre os braços do fogo
    fogo(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * TAU, V = S.int(4, 6), R = S.entre(3.6, 4.8), gir = a => a - Math.round(a / TAU) * TAU, B = Array.from({ length: V }, (_, i) => g0 + i / V * TAU + S.sino() * .1);
      k.campo(24, (x, y, i, d) => { if (k.doMundo(x, y)) return; const a = Math.atan2(y - MEIO, x - MEIO); let e = R + .4 * Math.sin(a * 5 + g0) - d; for (const b of B) { const t = gir(a - b - Math.sin(d * .35 + b) * .16); if (Math.abs(t) < 1) e = Math.max(e, .85 * sua(21, 12, d) + .15 - Math.abs(Math.sin(t)) * d); } m.altura[i] = .55 * sua(1.1, .1, Math.abs(e + .8)) * sua(22, 18, d) - .5 * sua(0, .5, e); k.cobre(i, AGUA, .5 + e * 1.1); k.cobre(i, TERRA, sua(-3, -.4, e) * .8); });
      k.contorna('ponte_pedra'); const r1 = R + 4.6, l = Array.from({ length: 73 }, (_, i) => k.em(i / 72 * TAU, r1 + .5 * Math.sin(i / 72 * TAU * V + g0))); k.fita(l, .85, PEDRA); for (const b of B) { const c = b + Math.sin(r1 * .35 + b) * .16, [x, y] = k.em(c, r1); k.poe('ponte_pedra', x, y, { g: c, livre: true, e: .95 }); } for (const a of k.chegadas) k.fita([k.em(a, 25), perto(l, ...k.em(a, 25))], .8, PEDRA);
      for (let i = 0; i < V; i++) { const a = (B[i] + (B[i + 1] || B[0] + TAU)) / 2; for (const [t, r, fs] of [[0, r1 + 4.2, ['casa_lava', 'cabana_lava']], [-.32, r1 + 8.6, ['cabana_lava']], [.32, r1 + 8.8, i ? ['cabana_lava'] : ['torre_lava', 'cabana_lava']]]) { const [x, y] = k.em(a + t, r); if (r < 21) k.uma(fs, x, y, { g: k.para(x, y, MEIO, MEIO), aperto: .35, semRua: true }); } k.poe('braseiro', ...k.em(a, R + 2), { e: 1.2 }); }
      k.mato(['basalto', 'fumarola', 'pinheiro_brasa', 'basalto'], 80, 6, 23.5); k.fim();
    },
    // pedreira redonda: a vila desce em degraus até o cristal do fundo
    terra(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = k.chegadas.length ? k.chegadas[0] : S() * TAU, R = [S.entre(5.2, 6.2), S.entre(13, 14)], P = 1.6, V = S.int(3, 4), D = Array.from({ length: V }, (_, i) => g0 + i / V * TAU), lados = S.int(6, 9), gir = a => a - Math.round(a / TAU) * TAU, quina = (a, r) => { const s = TAU / lados, t = Math.abs(((a - g0) % s + s) % s - s / 2); return r * Math.cos(s / 2) / Math.cos(s / 2 - t) * 1.04; };
      k.campo(24, (x, y, i, d) => { if (k.doMundo(x, y)) return; const a = Math.atan2(y - MEIO, x - MEIO), a0 = quina(a, R[0]), a1 = quina(a, R[1]); m.altura[i] = -P * (sua(a0 + .1, a0 - .1, d) + sua(a1 + .1, a1 - .1, d)); k.cobre(i, PEDRA, d < a0 - .2 ? .9 : .5 + (.7 - Math.abs(d - a0 - 1.2)) * 1.1); k.cobre(i, PEDRA, .5 + (.7 - Math.abs(d - a1 - 1.3)) * 1.1); k.cobre(i, TERRA, d < a1 ? .75 : sua(20, 15, d) * .5); });
      k.contorna(); for (const q of D) { const r0 = quina(q, R[0]), r1 = quina(q, R[1]); k.fita([k.em(q, r0 + .3), k.em(q, r1 - .2)], 1, PEDRA); k.fita([k.em(q, r1 + .4), k.em(q, 24.5)], .9, PEDRA); const n = [-Math.sin(q), Math.cos(q)]; for (const r of [r0, r1]) for (const s of [-.8, .8]) { const [x, y] = k.em(q, r - .85); k.poe('escada', x + n[0] * s, y + n[1] * s, { g: k.para(x, y, MEIO, MEIO), livre: true }); } }
      for (let i = 0; i < 9; i++) k.poe('cristal', ...k.em(i * 2.4, i * .34), { e: S.entre(1.5, 2.3), aperto: .22, fundo: -9 }); for (let i = 0; i < V; i++) for (const s of [-1, 0, 1]) { const w = TAU / V, a = g0 + (i + .5) * w + s * w * .29, r = (R[0] + R[1]) / 2 + 1.4, [x, y] = k.em(a, r); k.uma(s ? ['casa', 'casebre'] : ['sobrado', 'casebre'], x, y, { g: k.para(x, y, MEIO, MEIO), aperto: .34, fundo: -9 }); const [u, v] = k.em(a + .1, R[1] + 5.4); k.uma(s ? ['casebre'] : ['armazem', 'casebre'], u, v, { g: k.para(u, v, MEIO, MEIO), aperto: .34, semRua: true }); }
      const [gx, gy] = k.em(g0 + .5, R[1] + 2.6); k.poe('guindaste', gx, gy, { g: k.para(gx, gy, MEIO, MEIO) }); k.mato(['cristal', 'pedra', 'estalagmite', 'pedrinhas', 'pedra'], 110, 6, 23.5, { fundo: -9 }); k.fim();
    },
    // a vila mora em cima de uma espinha: o dorso é a rua, as costelas saem para os lados e em volta acabou o chão
    astral(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = k.chegadas.length ? k.chegadas[0] : S() * TAU, R = S.entre(24, 38) * (S.chance(.5) ? 1 : -1), co = Math.cos(g0), si = Math.sin(g0), P = (u, v) => { const t = u / R, r = R - v; return [Math.sin(t) * r, R - Math.cos(t) * r]; }, em = (u, v) => { const [a, b] = P(u, v), c = b - 121 / R / 2; return [MEIO + a * co - c * si, MEIO + a * si + c * co]; }, giro = u => g0 + u / R, larg = u => 3.3 * sua(-24, -9, u) * sua(27, 14, u) + .75 + .45 * Math.cos(u * 1.571) * sua(20, 14, Math.abs(u)), F = [-13, -8.6, -4.2, .2, 4.6, 9, 13.4].map((u, i) => ({ u, l: 12.6 * Math.sin((i + 1.3) / 8.4 * Math.PI) + S.entre(-1, 1) })), osso = [];
      for (const { u, l } of F) for (const s of [-1, 1]) { const c = []; for (let t = 0; t <= 8; t++) { const w = t / 8; c.push([...em(u - 3.4 * w * w, s * (2.4 + (l - 2.4) * w)), .95 - .6 * w]); } osso.push(c); } const dorso = []; for (let u = -27; u <= 27; u += .75) dorso.push([...em(u, 0), larg(u)]);
      const dist = traca([dorso, ...osso], 1.8);
      const soltas = Array.from({ length: 12 }, () => [...k.em(S() * TAU, S.entre(10, 21)), S.entre(.6, 1.5)]);
      k.campo(26, (x, y, i, d) => { if (k.doMundo(x, y)) return; const a = Math.atan2(y - MEIO, x - MEIO), fora = d - (22.8 + Math.sin(a * 4 + g0) * 1.1 + Math.sin(a * 9) * .5), e0 = dist(x, y) + Math.sin(x * 2.3 + y * 1.1) * .07; let e = Math.max(e0, fora); for (const [u, v, r] of soltas) if (r - H(x - u, y - v) > -1.6) e = Math.max(e, r + .12 * Math.sin(Math.atan2(y - v, x - u) * 3 + u) + .07 * Math.sin(Math.atan2(y - v, x - u) * 7 + v) - H(x - u, y - v)); m.altura[i] = -7 * sua(.08, -.7, e) + (e0 > 0 && fora < 0 ? .3 * sua(0, .9, e0) : 0); if (e < -.6) k.cobre(i, AGUA, .5 + (-.85 - e) * .8); if (e0 > 0) k.cobre(i, AREIA, sua(0, .5, e0)); });
      k.corre(20.6); k.fita(dorso.filter((_, i) => i > 2 && i < 70), .7, PEDRA); for (const a of k.chegadas.slice(1)) { const [x, y] = k.em(a, 19.6); if (dorso.some(q => H(q[0] - x, q[1] - y) < 5)) continue; k.fita([k.em(a, 25), k.em(a, 20)], .8, PEDRA, { alto: 0 }); k.poe('ponte_partida', x, y, { g: k.para(x, y, MEIO, MEIO), livre: true }); } if (k.chegadas.length < 2) { const [x, y] = em(24, 0); k.poe('ponte_partida', x, y, { g: giro(24) + Math.PI / 2, livre: true }); }
      const casas = ['cabana_osso', 'casa_abismo', 'cabana_abismo', 'torre_osso', 'casa_osso', 'cabana_osso']; F.forEach(({ u }, i) => { for (const s of [-1, 1]) if ((i + (s > 0)) % 2 || S.chance(.35)) { const [x, y] = em(u + 2.1, s * 2.9); k.fita([[x - .01, y], [x + .01, y]], 2.7, AREIA, { alto: .3 }); k.uma([casas[(i + (s > 0) * 3) % 6], 'cabana_osso'], x, y, { g: k.para(x, y, ...em(u + 2.1, 0)), aperto: .33 }) || k.poe('cabana_osso', ...em(u + 2.1, s * 3.1), { aperto: .3 }); } });
      for (const c of osso) for (const n of [5, 7]) k.poe(n === 7 ? 'cristal_vazio' : 'ossada', c[n][0], c[n][1], { aperto: .14, e: .8, livre: true }); k.poe('cranio_gigante', ...em(-19.4, 0), { g: giro(-19.4) - Math.PI / 2, e: 1.1, livre: true }); for (const [x, y, r] of soltas) if (r > .9 && k.h(x, y) > -.5) k.poe(S.um(['lasca_abismo', 'ilha_solta', 'cristal_vazio']), x, y, { aperto: .2, e: .75 });
      for (let i = 0; i < 90; i++) { const [x, y] = k.em(S() * TAU, S.entre(3, 22)); if (k.h(x, y) < -6.5 && k.le(AGUA, x, y) > 150) k.poe('cristal_vazio', x, y, { livre: true, chao: true, e: S.entre(.16, .42) }); } // estrelas lá embaixo
      k.mato(['cristal_vazio', 'arvore_osso', 'lasca_abismo', 'ossada'], 70, 3, 25); k.fim();
    }
  };
  // cada vila dos Elementos é de um só: o do lugar (neve = ar, deserto = terra, selva = água, vulcão = fogo), e ele toma o chão dela inteiro
  VILA.elementais = (m, o, pac, sem) => {
    const n = [0, 0, 0, 0], K = m.clima, l = K ? Math.round(Math.sqrt(K.length / 4)) : 0; for (let i = 0; i < l * l * 4; i++) n[i & 3] += K[i]; let q = M.CLIMA_ORD.indexOf(o.c); if (q < 0) q = n.indexOf(Math.max(...n));
    for (let j = 0; j < l; j++) for (let i = 0; i < l; i++) { const t = sua(27, 23, H((i + .5) / l * m.larg - MEIO, (j + .5) / l * m.alt - MEIO) + Math.sin(i * .31) * .8 + Math.sin(j * .27) * .8); if (t > 0) for (let c = 0, e = (j * l + i) * 4; c < 4; c++) K[e + c] += ((c === q ? 255 : 0) - K[e + c]) * t; }
    VILA[['ar', 'terra', 'agua', 'fogo'][q]](m, o, pac, sem);
  };

  // a flor do plano das fadas: três voltas de pétalas com nervuras
  function flor(g, cx, cy, R) {
    const V = [[9, 2.12, .52, .37, ['#3a1454', '#8a2f86'], '#c46cc4'], [7, 1.78, .60, .1, ['#5a1a62', '#d8588f'], '#ff9cc4'], [5, 1.5, .80, .52, ['#7a2a70', '#ffb29a'], '#ffe0cc']];
    for (const [n, alt, larg, giro, co, fio] of V) for (let i = 0; i < n; i++) { g.save(); g.translate(cx, cy); g.rotate(giro + i / n * TAU + .05 * Math.sin(i * 7)); const h = R * alt * (1 + .06 * Math.sin(i * 5 + n)), w = R * larg; const d = g.createLinearGradient(0, -R * .7, 0, -h); d.addColorStop(0, co[0]); d.addColorStop(1, co[1]); g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(-w * 1.1, -h * .45, -w * .86, -h * .80, 0, -h); g.bezierCurveTo(w * .86, -h * .80, w * 1.1, -h * .45, 0, 0); g.shadowColor = 'rgba(16,4,30,.75)'; g.shadowBlur = R * .09; g.fillStyle = d; g.fill(); g.shadowBlur = 0; g.lineWidth = Math.max(1, R * .006); g.strokeStyle = fio; g.stroke(); g.save(); g.clip(); g.globalAlpha = .34; g.lineWidth = Math.max(.8, R * .004); for (let k = -4; k <= 4; k++) { g.beginPath(); g.moveTo(0, -R * .5); g.quadraticCurveTo(k * w * .26, -h * .62, k * w * .17, -h * (1 - Math.abs(k) * .035)); g.stroke(); } g.restore(); g.restore(); }
  }
  // o aro de ferro dos infernos, em chapas com cravos; metade passa atrás do globo e metade na frente
  function aro(g, cx, cy, R, frente) {
    const N = 26, s = Math.sin(.2), c = Math.cos(.2), P = (a, r, h = 0) => { const x = Math.cos(a) * r * R, y = Math.sin(a) * r * R * .27 - h * R; return [cx + x * c + y * s, cy - x * s + y * c]; }, forma = (l, cor) => { g.beginPath(); l.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.closePath(); g.fillStyle = cor; g.fill(); g.stroke(); }; g.lineJoin = 'round'; g.lineWidth = Math.max(1, R * .005); g.strokeStyle = 'rgba(14,4,4,.95)';
    for (let k = 0; k < N; k++) { const i = frente ? k : N - 1 - k, a = i / N * TAU, b = (i + .93) / N * TAU, m = (a + b) / 2; if (Math.sin(m) > 0 !== frente || [4, 15, 16, 23].includes(i)) continue; const l = .5 + .5 * Math.cos(m + 2.4), t = frente ? 1 : .5, q = (v, w, z) => `rgb(${(v + 74 * l) * t | 0},${(w + 34 * l) * t | 0},${(z + 24 * l) * t | 0})`, e = .055, d = (b - a) * .2;
      if (!(i % 2)) forma([P(m - d, 1.62, -e), P(m, 1.62 + (i % 4 ? .16 : .3)), P(m + d, 1.62, -e), P(m + d, 1.62, e), P(m - d, 1.62, e)], q(70, 40, 38)); // cravo
      forma([P(a, 1.44, e), P(b, 1.44, e), P(b, 1.64, e), P(a, 1.64, e)], q(58, 38, 40)); const r = frente ? 1.64 : 1.44; forma([P(a, r, e), P(b, r, e), P(b, r, -e), P(a, r, -e)], frente ? q(44, 24, 24) : q(150, 60, 24)); g.save(); g.lineWidth = Math.max(1.4, R * .013); g.strokeStyle = `rgba(255,${120 + 60 * l | 0},40,${frente ? .95 : .7})`; g.beginPath(); g.moveTo(...P(a, 1.44, e)); g.lineTo(...P(b, 1.44, e)); g.stroke(); g.restore(); }
  }
  // uma lasca de planeta: polígono torto com um lado no claro e uma quebra no meio
  function lasca(g, x, y, r, S, claro, brilho) { const n = 5 + (S() * 3 | 0), a0 = S() * 7, l = Array.from({ length: n }, (_, i) => { const a = a0 + (i + (S() - .5) * .7) / n * TAU, k = r * (.6 + .5 * S()); return [x + Math.cos(a) * k, y + Math.sin(a) * k * .8]; }), mx = x + r * (S() - .5) * .3, my = y + r * (S() - .5) * .3; for (let i = 0; i < n; i++) { const p = l[i], q = l[(i + 1) % n], v = lim(.5 - ((p[0] + q[0]) / 2 - x) / r * .45 - ((p[1] + q[1]) / 2 - y) / r * .55, 0, 1) * claro; g.fillStyle = g.strokeStyle = `rgb(${24 + 116 * v | 0},${14 + 72 * v | 0},${34 + 112 * v | 0})`; g.lineWidth = .6; g.beginPath(); g.moveTo(mx, my); g.lineTo(...p); g.lineTo(...q); g.closePath(); g.fill(); g.stroke(); } if (brilho) { g.lineWidth = Math.max(.8, r * .06); g.strokeStyle = `rgba(206,240,60,${brilho})`; g.beginPath(); g.moveTo(...l[0]); g.lineTo(...l[1]); g.lineTo(...l[2]); g.stroke(); } }

  M.PLANOS = M.PLANOS || {};
  M.PLANOS.dnd = [
    { id: 'base', nome: 'Mundo Mortal', frase: 'Onde toda história começa, e para onde quase todas querem voltar.', vida: { ar: 'de sempre', gravidade: 'a de sempre', lei: 'cada reino tem a sua, e todas têm preço' } },

    // ---------- fadas: cinco continentes em pétala, um para cada corte, dentro de uma flor aberta
    {
      id: 'fadas', nome: 'Plano das Fadas', frase: 'Dance uma noite e volte cem anos depois.',
      vida: { ar: 'doce, com pólen que faz rir', gravidade: 'puxa um pouco para o lado da música', lei: 'promessa feita é promessa cobrada' },
      povo: 'Cortes das estações, sátiros, dríades, cavaleiros de libélula e bruxas que cobram em lembranças.',
      jogo: 'O tempo corre torto, promessa vale mais que espada e ninguém aqui diz o próprio nome.',
      cor: { campo: '#5fae8c', campo2: '#e79ac0', mata: '#1f6f73', selva: '#5b3a92', rocha: '#7d6bb0', rocha2: '#d9c3f2', areia: '#ffe3c4', neve: '#eaf3ff', gelo: '#b9dcff', deserto: '#e8995f', deserto2: '#c9577a', cinza: '#5b4a78', papel: '#f3c3dc', mar1: '#b7f0de', mar2: '#5b8fd8', mar3: '#3b2f8c', tinta: '#2b1450', rio: '#8fe6e0', via: '#f2d6a0', divisa: '#ffffff', paises: ['#f08fb8', '#74c69a', '#ffc37a', '#8fb0f5', '#b98be0'] },
      forma: {
        serra: .5, relevo: .7, gelo: false,
        molda(B, x, y, z, u) {
          const s0 = Math.abs(u.sem) % 997 / 997, lo = Math.atan2(y, x), c = Math.sqrt(1 - z * z), g = lo + z * (s0 * 2.6 - 1.3) + s0 * 6.2832 + .5 * u.n3(x * 1.4 + 5, y * 1.4, z * 1.4), pet = 1 - Math.abs(Math.sin(g * 2.5)) * .95, n = u.nf(x + 3, y + 9, z + 4, 2.2, 4);
          const g0 = -.17 + .36 * pet * u.sua(.1, .5, c) + .22 * u.sua(.93, .985, Math.abs(z)); B[0] = g0 + n * .2 * (.12 + .88 * u.sua(-.13, .03, g0)); B[1] *= .55; B[0] += .09 * u.lim(B[0] / .05, -1, 1); // costa firme: cruza o nível do mar depressa, sem migalha de ilha
          // cada pétala é uma estação: primavera, verão fundo, outono, inverno e o crepúsculo
          const q = ((Math.round(g / 1.2566) % 5) + 5) % 5;
          const w = u.sua(.12, .5, pet); B[2] = u.mis(.5, [.5, .7, .52, .12, .46][q], w) + .1 * n; B[3] = u.mis(.5, [.6, .8, .2, .5, .5][q], w) + .15 * n;
        },
        casca(x, y, z, u) { const s0 = Math.abs(u.sem) % 997 / 997, c = 1 - z * z, g = Math.atan2(y, x) + z * (s0 * 2.6 - 1.3) + s0 * 6.2832 + .5 * u.n3(x * 1.4 + 5, y * 1.4, z * 1.4); return 1 + .075 * c * Math.cos(g * 5) - .07 * Math.pow(Math.abs(z), 6); }
      },
      pele(a, o, u) { // de longe, cada pétala tem a cor da sua estação; de perto, a cor é a do chão da mesa
        const t = .72 * (1 - u.sua(7, 10.5, o.zoom)); if (o.L <= 0 || t <= 0) return; const s0 = Math.abs(u.sem) % 997 / 997, g = Math.atan2(o.y, o.x) + o.z * (s0 * 2.6 - 1.3) + s0 * 6.2832 + .5 * u.n3(o.x * 1.4 + 5, o.y * 1.4, o.z * 1.4), q = ((Math.round(g / 1.2566) % 5) + 5) % 5, c = [[244, 138, 186], [58, 178, 120], [247, 164, 72], [214, 234, 255], [146, 104, 214]][q], l = (a[0] + a[1] + a[2]) / 400, k = 1 - .3 * o.S; for (let i = 0; i < 3; i++) a[i] = u.mis(a[i], c[i] * u.lim(l, .55, 1.2) * k, t);
      },
      ceu: {
        fundo: ['#24103a', '#0a1a26'], ar: 0, luz: [-.4, .7, .8], sombra: .42, estrelas: .5,
        luas: [{ x: -1.72, y: -.92, r: .15, cor: '#ffd9ec', fase: .2, aura: 1 }, { x: 1.86, y: -.66, r: .09, cor: '#b8f5e0', fase: .3, aura: 1 }, { x: 1.62, y: -1.02, r: .05, cor: '#ffe9b0', fase: .1, aura: 1 }],
        tela(g, L, A, cx, cy, R, S) { macio(g, L, A, cx, cy, R, 4, (x, y, d, o) => { cor3(o, [.17, .06, .28], [.03, .12, .19], sua(-1.6, 1.6, y + .4 * x)); soma(o, [.5, .16, .42], Math.exp(-Math.max(d - 1.3, 0) * 1.6) * .3 * nuvem(x * 2, y * 2)); }); flor(g, cx, cy, R); const h = g.createRadialGradient(cx, cy, R * .8, cx, cy, R * 1.5); h.addColorStop(0, 'rgba(40,8,60,.85)'); h.addColorStop(1, 'rgba(40,8,60,0)'); g.fillStyle = h; g.fillRect(0, 0, L, A); lumes(g, L, A, S, 90, ['255,238,160', '255,190,226', '170,255,224'], .7, 3.4); }
      },
      letra: { papel: 'rgba(255,236,248,.86)', tinta: '#3a1454', cont: '#fff0fb', mar: '#e6fff6', ponto: '#fff4fb', forte: '#d8407f', bar: '#ffcf6a' }, foco: [0, 0.35],
      luz: { hora: 17.4, nevoa: .06 },
      som: [[['Ti', 'Nim', 'Lua', 'Fia', 'Per', 'Oli', 'Sil', 'Mel', 'Brí', 'Ama'], ['rilim', 'véu', 'lume', 'flor', 'sussurro', 'orvalho', 'dança', 'mel', 'lis', 'riso']], [['Ae', 'Io', 'Ily', 'Eli', 'Ny', 'Ysa', 'Oe', 'Ulu', 'Ari', 'Ela'], ['wen', 'riel', 'thil', 'nwe', 'lora', 'ssë', 'mira', 'dril', 'viel', 'nor']]],
      gov: ['Corte de ', 'Corte de ', 'Ronda de ', 'Jardim de ', 'Trono de '], bares: ['do Cogumelo Falante', 'da Hora Errada', 'do Sapo de Coroa', 'da Dança sem Fim', 'do Chifre de Mel', 'da Promessa', 'do Vagalume', 'do Nome Perdido', 'da Lua no Copo', 'dos Três Pedidos'],
      terras: ['Pétala Maior', 'Pétala Torta', 'O Riso', 'Pétala que Dorme', 'Pétala Prometida', 'Ilha do Quase', 'Anel dos Cogumelos', 'Pedra que Canta', 'Meia-Noite', 'O Espinheiro'], mares: ['Mar de Orvalho', 'Lago do Espelho', 'Mar que Suspira', 'Baía dos Véus', 'Mar das Canções', 'Mar de Leite e Lua', 'Estreito do Beijo', 'Mar dos Barcos de Folha', 'Mar do Quase'],
      mesa: { ambiente(T, U, u) { return [1 - u.sua(.2, .28, T), 0, 0, 0]; }, chao: 'relva azulada com flores', tema: { climas: 0.6, mat: { 0: ['#3f7a62', '#64a17c', '#9ccb98', '#f0a8d0'], 1: ['#2a4f5c', '#457a80', '#7fae9e', '#d79ad8'], 2: ['#5a3a5c', '#87587f', '#b684a0', '#e0c0d0'], 3: ['#dcae98', '#f2cdb4', '#fff0d8', '#c898a8'], 5: ['#a58a6a', '#d0b48a', '#f0dcae', '#e8b0c8'], 8: ['#574a86', '#8a78b8', '#c8b4ea', '#5fae9c'] }, agua: ['#a7ecd8', '#4f86cf', '#2d2a7c'], espuma: '#fff0fb', nevoaCor: '#e6c2ea', sol: ['#ffc9d8', 2.2], ceu: ['#a58fe0', .85], lua: ['#c2a8ff', 1.2], arte: { sombra: '#3a1f6a', brilho: '#ffd9f0', sat: 1.0 }, peca: { cor: ['#5a2a86', '#ff9ed0'], forca: .4, borda: ['#ffd0ec', .25] } }, troca: { casa: 'casa_fungo', sobrado: 'casa_fungo', armazem: 'casa_fungo', casebre: 'cabana_fungo', cabana: 'cabana_fungo', torre: 'torre_fungo', pinheiro: 'fungo_gigante', toco: 'fungo_moita' },
        // anéis de cogumelo, e flor grande por toda parte
        matas: { carvalho: 2, cogumelos: 2, cogumelo_luz: 1.8, flores: 6, folhagem: 1.2, arbusto: 1.4, templo_bosque: 0 } },
      especial: 'flor'
    },

    // ---------- sombras: o mesmo mapa do mundo mortal, em ruínas, sob um eclipse que não acaba
    {
      id: 'sombras', nome: 'Plano das Sombras', frase: 'A sua cidade também existe aqui. Só que ninguém respondeu.',
      vida: { ar: 'frio e parado, sem cheiro', gravidade: 'pesa mais a cada noite', lei: 'quem fala alto é ouvido por algo' },
      povo: 'Mortos sem pressa, corvos que contam segredos, nobres presos no próprio castelo e gente que esqueceu a cor.',
      jogo: 'O mapa é o do mundo mortal: quem conhece a estrada lá conhece aqui. Luz dura metade e descanso não alivia.',
      semente: 'base',
      cor: { campo: '#5c6166', campo2: '#726f6b', mata: '#2e3237', selva: '#1f2a2c', rocha: '#34363c', rocha2: '#7b7e85', areia: '#77756f', neve: '#a9b0b8', gelo: '#7f8993', deserto: '#6b655c', deserto2: '#524c47', cinza: '#26242a', papel: '#5a5e66', mar1: '#30353d', mar2: '#15181e', mar3: '#08090d', tinta: '#040507', rio: '#1c2026', via: '#7a756c', divisa: '#c8ccd6', paises: ['#565a62', '#4b4a55', '#5e5a55', '#454f52', '#65626b'] },
      ceu: {
        fundo: ['#0e0f13', '#050507'], ar: '#1c1e24', luz: [.2, .5, .6], sombra: .36, estrelas: .15,
        // a coroa do eclipse, atrás
        tela(g, L, A, cx, cy, R) { macio(g, L, A, cx, cy, R, 2, (x, y, d, o) => { const a = Math.atan2(y, x), e = Math.max(d - 1, 0), r = .5 + .5 * Math.sin(a * 5 + 2.6 * Math.sin(a * 3 + 1)), s = .5 + .5 * Math.sin(a * 23 + 3 * Math.sin(a * 5)); cor3(o, [.062, .066, .080], [.018, .019, .026], sua(.9, 2.4, d)); soma(o, [.93, .95, 1], Math.exp(-e * 24) * 1.1 + Math.exp(-e * (4.6 - 2.9 * r)) * (.13 + .30 * r * (.55 + .45 * s))); soma(o, [.7, .76, .95], Math.exp(-e * 1.5) * .07); }); },
        // e o planeta se desfazendo em fumaça de um lado
        frente(g, L, A, cx, cy, R) { macio(g, L, A, cx, cy, R, 3, (x, y, d, o) => { const l = x * .783 - y * .622, t = Math.abs(x * .622 + y * .783), q = nuvem(l * 1.3 + 3, (x * .622 + y * .783) * 3.2 + 8); o[0] = .055 + .06 * q; o[1] = .058 + .06 * q; o[2] = .075 + .07 * q; o[3] = sua(.30, 1.25, l) * sua(1.1 + .5 * q, .25, t) * sua(.34, .62, q) * sua(3.3, 1.3, l) * .97; }); }
      },
      letra: { papel: 'rgba(10,11,15,.8)', tinta: '#dfe3ec', cont: '#f2f4fa', mar: '#9aa3b2', ponto: '#c9ced8', forte: '#8d95a6', bar: '#6f7684' },
      luz: { hora: 17.8, nevoa: .22 },
      // sílaba por sílaba na mesma ordem de SOM_DND: Valdória vira Vuldorme, e quem joga reconhece
      som: [[['Vul', 'Mur', 'Tur', 'Ul', 'Brum', 'Fel', 'Gol', 'Lur', 'Ruv', 'Sul'], ['dorme', 'morto', 'garra', 'tumba', 'vão', 'dor', 'alma', 'burgo Morto', 'ossa', 'mudo']], [['So', 'Qo', 'Zoh', 'Mor', 'Tor', 'Os', 'Noh', 'Kho', 'Bo', 'Jol'], ['ruim', 'dor', 'muda', 'run', 'zul', 'hudi', 'luto', 'sor', 'boh', 'qund']], [['Skur', 'Vun', 'Hru', 'Olf', 'Jur', 'Nur', 'Hol', 'Bjur', 'Stui', 'Thur'], ['heim Vazia', 'vuk', 'fjord Seco', 'gurd', 'dul', 'stud', 'hulm', 'murk', 'nus', 'lund']], [['Uta', 'Co', 'Jo', 'Pura', 'Ora', 'Goa', 'To', 'Mbu', 'Obi', 'Po'], ['pum', 'tunga', 'rubra', 'guaçu Seco', 'murim', 'numa', 'juba', 'tumba', 'ruí', 'coma']], [['Lus', 'Ul', 'Mun', 'Cur', 'Bul', 'Fun', 'Muu', 'Vila ', 'Sur', 'Ul'], ['bara', 'muda', 'sonda', 'tejo', 'rosa Seca', 'velha', 'seca', 'rus', 'perda', 'quinta']]],
      gov: ['Restos de ', 'Restos de ', 'Luto de ', 'Domínio de ', 'Trono Vazio de ', 'Silêncio de '], bares: ['do Javali Sem Olhos', 'da Lua Apagada', 'do Corvo Calado', 'da Âncora no Fundo', 'do Gole Frio', 'da Cova Rasa', 'do Dragão de Ossos', 'da Viúva de Pé', 'do Barril Seco', 'da Rosa de Papel'],
      terras: ['Aldória Morta', 'Mirânia Calada', 'Vésperas', 'Tamurá de Cinza', 'Orsênia Vazia', 'Kaldur', 'A Costa Muda', 'Terra Sem Sinos', 'Umbral', 'O Resto'], mares: ['Mar de Breu', 'Mar Parado', 'Oceano sem Eco', 'Mar dos Esquecidos', 'Mar do Último Barco', 'Mar Mudo', 'Mar de Cinza', 'Mar de Vidro Negro', 'Mar do Fim'],
      mesa: { ambiente(T, U, u) { return [1 - u.sua(.2, .28, T), 0, 0, 0]; }, chao: 'capim morto e terra fria', tema: { climas: 0.75, mat: { 0: ['#2c2e30', '#43464a', '#63666a', '#8a877e'], 1: ['#1c1f22', '#303438', '#4c5054', '#6b6a62'], 2: ['#232226', '#38363b', '#54515a', '#77747c'], 3: ['#55534f', '#74716b', '#94918a', '#3c3a38'], 5: ['#3a3836', '#54514d', '#716d68', '#7a776f'], 8: ['#1f2024', '#3a3c42', '#6a6d76', '#33383a'] }, agua: ['#3a4048', '#191d24', '#08090d'], espuma: '#8f979f', nevoaCor: '#7d828c', sol: ['#d4dcec', 2.3], ceu: ['#7f8aa4', 1.05], lua: ['#b4c0dc', 1.6], arte: { sombra: '#10121c', brilho: '#dfe6f5', sat: .34, contraste: 1.14, vinheta: .5 } }, troca: { horta: 'espinheiro_negro', varal: '', barraca: '', feno: '', banca_frutas: '', banca_peixe: '', banca_panos: '', banca_ceramica: '', banca_especiarias: '', banca_paes: '', arvore_queimada: 'arvore_maldita' },
        matas: { arvore_seca: 5, arvore_queimada: 1.2, tronco: .6, lapide: .35, pedra: .8, ossos: .25 } },
      especial: 'eclipse'
    },

    // ---------- infernos: nove degraus separados por fossos de lava, do portão ao gelo do fundo
    {
      id: 'infernos', nome: 'Os Nove Infernos', frase: 'Descer é fácil: em cada degrau há um contrato esperando a sua assinatura.',
      vida: { ar: 'enxofre e papel queimado', gravidade: 'puxa sempre para o degrau de baixo', lei: 'o que está assinado vale' },
      povo: 'Diabos de farda, escrivães, legiões em marcha, almas em fila e mercadores que compram o que você ainda vai ser.',
      jogo: 'Tudo tem lei e preço. Só se passa de um degrau ao outro pelos portões, e cada degrau tem o seu senhor e o seu clima.',
      cor: { campo: '#6e3327', campo2: '#87472c', mata: '#3a1714', selva: '#4a4a1e', rocha: '#2f2023', rocha2: '#8c5a48', areia: '#b5643a', neve: '#b9d3dc', gelo: '#7fb0c4', deserto: '#a8481f', deserto2: '#74261a', cinza: '#2c2022', papel: '#8a3a26', mar1: '#ffd257', mar2: '#ff7a1a', mar3: '#b81f08', tinta: '#170505', rio: '#ff8a24', via: '#c98a5a', divisa: '#ffb347', paises: ['#8a2f22', '#5e2a2a', '#9a4a26', '#6b3a30', '#7a1f1c'] },
      forma: {
        serra: 1.4, relevo: 1.3, gelo: false,
        molda(B, x, y, z, u) {
          const la = Math.asin(u.lim(z, -1, 1)), n = u.nf(x + 5, y + 2, z + 8, 3, 4), v = (.5 - la / 2.94) * 9 + .12 * u.n3(x * 2.4 + 7, y * 2.4, z * 2.4), t = u.lim(v, 0, 8.999), k = Math.floor(t), f = t - k, m = Math.min(f, 1 - f), ponte = u.sua(.36, .46, u.n3(x * 2.6 + 31, y * 2.6, z * .7));
          B[0] = -.075 + .2 * u.sua(.045, .15, m) + .05 * n + ponte * .13 * (1 - u.sua(.04, .14, m)); if (v < .06 || v > 8.94) B[0] = .1;
          B[1] = u.sua(.62, .84, f) * (1 - u.sua(.88, .97, f)) * (.75 + .5 * n) * (1 - ponte) + B[1] * .25;
          B[2] = [.5, .75, .5, .74, .5, .72, .5, .08, .5][k] + .05 * n; B[3] = [.4, .2, .45, .75, .4, .22, .35, .5, .3][k] + .05 * n;
        },
        casca(x, y, z, u) { const la = Math.asin(u.lim(z, -1, 1)), t = u.lim((.5 - la / 2.94) * 9, 0, 9), k = Math.floor(t), f = t - k, s = k + u.sua(.86, 1, f); return 1.13 - .012 * s - .0062 * s * s; }
      },
      pele(a, o, u) { // de longe cada degrau tem a sua cor; a borda do fosso fica acesa
        const w = .62 * (1 - u.sua(7, 10.5, o.zoom)); if (o.L > 0 && w > 0) { const k = u.lim(Math.floor((.5 - Math.asin(u.lim(o.z, -1, 1)) / 2.94) * 9 + .12 * u.n3(o.x * 2.4 + 7, o.y * 2.4, o.z * 2.4)), 0, 8), c = [[150, 92, 74], [196, 92, 40], [92, 40, 46], [96, 104, 44], [128, 38, 26], [214, 132, 60], [74, 52, 60], [168, 206, 220], [196, 30, 18]][k], l = (a[0] + a[1] + a[2]) / 190; for (let i = 0; i < 3; i++) a[i] = u.mis(a[i], c[i] * u.lim(l, .4, 1.35), w); }
        if (o.L > 0 && o.L < .03) { const t = 1 - o.L / .03; a[0] = u.mis(a[0], 255, t * .55); a[1] = u.mis(a[1], 120, t * .5); a[2] = u.mis(a[2], 30, t * .5); }
      },
      ceu: {
        fundo: ['#2a0a06', '#0c0305'], ar: 0, luz: [-.45, .5, .8], sombra: .5, estrelas: 0,
        tela(g, L, A, cx, cy, R, S) { macio(g, L, A, cx, cy, R, 4, (x, y, d, o) => { cor3(o, [.40, .07, .02], [.05, .012, .02], sua(-1.7, 1.2, y)); const q = nuvem(x * 1.2 + 3, y * 2.6), k = .55 + .85 * q; o[0] *= k; o[1] *= k; o[2] *= k; soma(o, [1, .32, .05], Math.pow(Math.max(0, -y - .5), 1.5) * .34 * q + Math.exp(-d * d * .9) * .42); }); lumes(g, L, A, S, 110, ['255,150,60', '255,96,30', '255,210,120'], .6, 2.4); aro(g, cx, cy, R, false); },
        frente(g, L, A, cx, cy, R) { aro(g, cx, cy, R, true); }
      },
      letra: { papel: 'rgba(26,6,4,.84)', tinta: '#ffd9a8', cont: '#ffe9c4', mar: '#ffe2a0', ponto: '#f2c48a', forte: '#ff5a1f', bar: '#ffb347' }, foco: [0.6, 0.12],
      luz: { hora: 17.6, nevoa: .08 },
      som: [[['Dra', 'Mal', 'Bar', 'Ge', 'Ster', 'Var', 'Mor', 'Naz', 'Fla', 'Cor'], ['gorath', 'dito', 'zul', 'dena', 'ferro', 'gros', 'vex', 'tarok', 'brasa', 'nax']], [['Porta ', 'Nona ', 'Forja ', 'Torre ', 'Fosso ', 'Praça ', 'Ponte ', 'Vala '], ['do Selo', 'da Dívida', 'de Bronze', 'do Juro', 'da Pena', 'do Açoite', 'da Cláusula', 'do Carrasco']]],
      gov: ['Degrau de ', 'Arquiducado de ', 'Legião de ', 'Tribunal de ', 'Cadeia de '], bares: ['do Contrato', 'da Alma Fiada', 'do Último Selo', 'do Chifre Polido', 'da Tinta Vermelha', 'do Juro Baixo', 'da Corrente', 'do Bom Conselho', 'da Cinza Quente', 'do Fiador'],
      terras: ['Os Nove Degraus', 'A Escadaria', 'O Portão', 'Pedra Partida', 'A Marcha', 'Cláusula', 'O Cadafalso', 'Terra Penhorada', 'O Selo', 'A Sentença'], mares: ['Primeiro Fosso', 'Fosso do Bronze', 'Rio de Brasa', 'Fosso das Correntes', 'Quinto Fosso', 'Fosso do Carrasco', 'Fosso da Dívida', 'Fosso Azul', 'Último Fosso'],
      mesa: { ambiente(T, U) { return T < .26 ? [1, 0, 0, 0] : T > .64 && U < .5 ? [0, 0, 0, 1] : [0, 0, 0, .75]; }, chao: 'cinza, ferro e lava', tema: { mat: { 0: ['#3a1a16', '#5c2a20', '#84432c', '#b5713a'], 1: ['#2a1210', '#46201a', '#6a3826', '#8a8a34'], 2: ['#30150f', '#52281c', '#7a4430', '#a08070'], 3: ['#7a3a20', '#a05430', '#c87a4a', '#5a2a1c'], 5: ['#4a2c20', '#6e4632', '#98694c', '#b09080'], 8: ['#1e1416', '#3c2a2c', '#6c4a44', '#a84a22'] }, nevoaCor: '#7a3a2a', sol: ['#ffb482', 2.7], ceu: ['#b0685a', 1.1], lua: ['#ff9a72', 1.6], arte: { sombra: '#2a0a10', brilho: '#ffc08a', sat: .98, contraste: 1.06, vinheta: .4 } }, troca: { horta: '', varal: '', barraca: '', feno: '', banca_frutas: '', banca_peixe: '', banca_panos: '', banca_ceramica: '', banca_especiarias: '', banca_paes: '', banca_armas: 'banca_sombria', banca_pocoes: 'banca_sombria', casa: 'casa_lava', sobrado: 'casa_lava', armazem: 'casa_lava', mansao: 'casa_lava', casebre: 'cabana_lava', cabana: 'cabana_lava', torre: 'torre_lava', arvore_queimada: 'pinheiro_brasa', arvore_seca: 'pinheiro_brasa', pedra_negra: 'basalto', pedra: 'basalto' },
        matas: { arvore_queimada: 3, pedra_negra: 2, ossos: .5, estalagmite: .6 } },
      especial: 'degraus'
    },

    // ---------- abismo: um mundo roído, cheio de poços, que continua se partindo
    {
      id: 'abismo', nome: 'O Abismo', frase: 'Não tem fundo. Tem gente que ainda está caindo.',
      vida: { ar: 'azedo, com gosto de moeda', gravidade: 'muda de lado perto dos poços', lei: 'não há' },
      povo: 'Demônios sem dono, cultos que mudam de deus toda semana e coisas que nasceram dentro dos poços.',
      jogo: 'Nada fica no lugar: a passagem de ontem hoje é um buraco. Não há lei, só quem é maior.',
      cor: { campo: '#5a3357', campo2: '#7c4a52', mata: '#2b1838', selva: '#3e5a1f', rocha: '#241a2c', rocha2: '#8f6a94', areia: '#8f7f4a', neve: '#cbb6c9', gelo: '#8f9a5a', deserto: '#8a4a4a', deserto2: '#5a2a3c', cinza: '#221824', papel: '#6a3f63', mar1: '#d6f03c', mar2: '#6f9a12', mar3: '#141c08', tinta: '#0b0510', rio: '#b4d42a', via: '#a98a78', divisa: '#e04bd0', paises: ['#6b2f5e', '#4a2a55', '#7a3a4a', '#3f2f4f', '#5e3a3a'] },
      forma: {
        serra: 1.6, relevo: 1.8, gelo: false,
        molda(B, x, y, z, u) {
          // poços redondos de todo tamanho, sorteados uma vez por mundo: [direção, 2 / raio²]
          let l = u.guarda.pocos; if (!l) { l = u.guarda.pocos = []; let a = (u.sem ^ 0x2f6b) >>> 0; const r = () => { a = (Math.imul(a, 1664525) + 1013904223) >>> 0; return a / 4294967296; }; for (let i = 0; i < 120; i++) { const h = r() * 2 - 1, t = r() * 6.28319, c = Math.sqrt(1 - h * h), R = i < 22 ? .2 + .2 * r() : .035 + .1 * r() * r(); l.push(c * Math.cos(t), c * Math.sin(t), h, 2 / R / R); } }
          const n = u.nf(x + 6, y + 6, z + 1, 2.6, 4); let p = 9; for (let i = 0; i < l.length; i += 4) { const d = (1 - l[i] * x - l[i + 1] * y - l[i + 2] * z) * l[i + 3]; if (d < p) p = d; } p = Math.sqrt(Math.max(0, p));
          B[0] = .13 + .16 * n - .55 * (1 - u.sua(.35, 1.06, p + n * .16)); B[1] = Math.max(B[1] * .7, (1 - u.sua(0, .22, Math.abs(p - 1.16))) * (.7 + .5 * n)); B[2] = .56 + .2 * n; B[3] = .5 + .5 * u.n3(x * 1.6 + 50, y * 1.6, z * 1.6);
        },
        casca(x, y, z, u) { const a = u.n3(x * 1.5 + 21, y * 1.5 + 4, z * 1.5 + 9), b = u.n3(x * 3.4 + 2, y * 3.4 + 31, z * 3.4); return 1 + .30 * a + .13 * b - .26 * u.sua(.12, .42, u.n3(x * 1.9 + 60, y * 1.9, z * 1.9 + 13)); }
      },
      pele(a, o, u) { // o fundo do poço some no escuro; a beira brilha
        if (o.L <= 0) { const t = u.sua(.05, .3, -o.L); a[0] = u.mis(a[0], 6, t); a[1] = u.mis(a[1], 4, t); a[2] = u.mis(a[2], 10, t); }
      },
      ceu: {
        fundo: ['#1c0a22', '#07040b'], ar: 0, luz: [-.55, .5, .7], sombra: .74, estrelas: .3,
        tela(g, L, A, cx, cy, R, S) { macio(g, L, A, cx, cy, R, 4, (x, y, d, o) => { const q = nuvem(x * 1.1 + 5, y * 1.1), v = nuvem(x * 1.5 + 20, y * 1.5 + 3); cor3(o, [.03, .012, .045], [.24, .06, .27], sua(.36, .72, q)); soma(o, [.42, .6, .05], sua(.55, .8, v) * .32 * Math.exp(-Math.max(d - 1, 0) * .7) + Math.exp(-d * d * 1.1) * .22); }); for (let i = 0; i < 90; i++) { const a = S() * TAU, d = 1.15 + S() * 1.5; lasca(g, cx + Math.cos(a) * d * R, cy + Math.sin(a) * d * R, R * (.012 + .05 * S() ** 3), S, .5, 0); } },
        // as lascas grandes giram com o planeta
        preso(g, o) { const S = M.Sorte(o.sem), l = []; for (let i = 0; i < 64; i++) { const p = o.poe(S() * TAU - Math.PI, (S() - .5) * 2.4, 1.16 + .5 * S() * S()); l.push([p[0], p[1], p[2], .022 + .10 * S() ** 3, S() * 1e6 | 0]); } l.sort((a, b) => a[2] - b[2]); for (const [x, y, z, r, s] of l) { if (z < 0 && Math.hypot(x - o.x, y - o.y) < o.r * 1.02) continue; lasca(g, x, y, r * o.r * (1 + .25 * z), M.Sorte(s), .62 + .38 * lim(z + .5, 0, 1), .5); } }
      },
      letra: { papel: 'rgba(14,5,20,.84)', tinta: '#efd9f2', cont: '#f6e6ff', mar: '#e6ff9a', ponto: '#d9c4de', forte: '#e04bd0', bar: '#c8ea3c' }, foco: [1.2, 0.15],
      luz: { hora: 18.2, nevoa: .1 },
      som: [[['Gr', 'Zor', 'Or', 'Nhee', 'Dre', 'Bufo', 'Kr', 'Gu', 'Vh', 'Ab'], ['axxa', 'oth', 'cuz', 'nuk', 'orr', 'mur', 'ilech', 'zagh', 'ruum', 'raxas']], [['Boca ', 'Goela ', 'Dente ', 'Poço ', 'Tripa ', 'Osso ', 'Unha ', 'Praga '], ['que Ri', 'Aberta', 'do Avesso', 'sem Nome', 'da Mãe', 'Podre', 'que Anda', 'do Grito']]],
      gov: ['Bando de ', 'Fome de ', 'Ninho de ', 'Horda de ', 'Culto de '], bares: ['da Goela', 'do Olho a Mais', 'da Língua Solta', 'do Balde de Dentes', 'da Mosca Gorda', 'do Que Sobrou', 'da Ferida', 'do Grito Bom', 'da Tripa', 'do Outro Lado'],
      terras: ['A Mordida', 'Carniçal', 'O Roído', 'Mil Bocas', 'Casca', 'O Que Range', 'Ferida Aberta', 'Fungal', 'O Avesso', 'Queda Longa'], mares: ['O Primeiro Poço', 'Poço das Vozes', 'Goela Verde', 'Poço Sem Data', 'O Engole', 'Poço da Mãe', 'Bílis', 'Poço Torto', 'O Último a Cair'],
      mesa: { ambiente() { return [0, 0, 0, 0]; }, chao: 'carne seca, pedra e bílis', tema: { mat: { 0: ['#3a2240', '#593a5e', '#80597c', '#8f7f5a'], 1: ['#2a1638', '#46264f', '#6c3f6a', '#8fa83a'], 2: ['#3a1f2a', '#5c3340', '#85505a', '#a07a80'], 3: ['#6a5f38', '#8f8350', '#b5a970', '#4a4028'], 5: ['#4a343c', '#6e525a', '#96767a', '#a8a070'], 8: ['#1a1222', '#3a2a44', '#76587c', '#7f9a2a'] }, agua: ['#dcff2a', '#5a8a08', '#050308'], espuma: '#f4ff9a', nevoaCor: '#8a6a86', sol: ['#e8bcd4', 2.2], ceu: ['#7a5a96', .8], lua: ['#c8a2d8', 1.5], arte: { sombra: '#1c0a28', brilho: '#e6ff9a', sat: .84, contraste: 1.12, vinheta: .44 }, peca: { cor: ['#1a0a26', '#b48aa6'], forca: .42, borda: ['#c8f03c', .16] } }, troca: { horta: '', varal: '', barraca: '', feno: '', banca_frutas: '', banca_peixe: '', banca_panos: '', banca_ceramica: '', banca_especiarias: '', banca_paes: '', banca_armas: 'banca_sombria', banca_pocoes: 'banca_sombria', casa: 'casa_podre', sobrado: 'casa_treva', armazem: 'casa_podre', mansao: 'casa_treva', casebre: 'cabana_podre', cabana: 'cabana_treva', torre: 'torre_podre', arvore_queimada: 'arvore_podre', arvore_seca: 'arvore_maldita', carvalho: 'arvore_podre', pinheiro: 'arvore_maldita' },
        // os poços do globo continuam na mesa: um grande e vários pequenos, com ossos na beira
        matas: { arvore_queimada: 2, cogumelo_luz: 1.4, ossos: 1, pedra_negra: 1.4, estalagmite: 1.4, cogumelos: 1 } },
      especial: 'roído'
    },

    // ---------- celestial: uma montanha do tamanho de um mundo, sete patamares acima de um mar de nuvens
    {
      id: 'celestial', nome: 'O Monte Celeste', frase: 'Sete patamares. No último, ninguém pergunta quem você foi.',
      vida: { ar: 'leve, com cheiro de chuva', gravidade: 'menor a cada patamar', lei: 'ninguém mente em voz alta' },
      povo: 'Anjos de guarda, heróis aposentados, ordens de cavalaria e peregrinos que sobem há gerações.',
      jogo: 'Subir muda quem sobe: cada patamar cobra uma virtude. Aqui a mentira faz barulho.',
      cor: { campo: '#dcd392', campo2: '#f4dc98', mata: '#a3b276', selva: '#7fae8c', rocha: '#cbb994', rocha2: '#fffaf0', areia: '#fff0c8', neve: '#ffffff', gelo: '#eef6ff', deserto: '#f2d58c', deserto2: '#e3b866', cinza: '#b8a88c', papel: '#fff3d0', mar1: '#ffffff', mar2: '#dcebf7', mar3: '#9fc3e6', tinta: '#a07a34', rio: '#8fc6ee', via: '#e8bf5a', divisa: '#d19a2a', paises: ['#f5dfa0', '#e8e0b8', '#f0cfa0', '#dfe6c0', '#f7e8c8'] },
      forma: {
        serra: 1.2, relevo: 1.4, gelo: true,
        molda(B, x, y, z, u) {
          const n = u.nf(x + 1, y + 7, z + 3, 2.4, 5), g = .34 * u.n3(x * 1.7 + 9, y * 1.7, z * 1.2), t = (Math.asin(u.lim(z, -1, 1)) + .3) / 1.75 * 7 + g * 1.5, f = t - Math.floor(t);
          // embaixo do equador, ilhas soltas nas nuvens; acima, patamares cortados por vales que descem
          const alto = u.sua(-.32, .02, z + g * .5), vale = u.sua(.0, .16, Math.abs(u.n3(x * 2.2 + 17, y * 2.2, z * .8 + 5)));
          B[0] = u.mis(-.1 + .55 * n, -.035 + .2 * vale + .12 * n, alto); B[1] = u.lim(alto * u.sua(.68, .88, f) * (1 - u.sua(.93, 1, f)) * vale * (.7 + n) + .8 * u.sua(.8, .97, z) + .25 * n * alto, 0, 1);
          B[2] = .57 - .46 * u.sua(.7, .93, z) + .1 * n; B[3] = .5 + .6 * n;
        },
        casca(x, y, z, u) { const la = Math.asin(u.lim(z, -1, 1)), g = .34 * u.n3(x * 1.7 + 9, y * 1.7, z * 1.2), t = (la + .3) / 1.75 * 7 + g * 1.5, k = Math.floor(t), s = (k + u.sua(.62, 1, t - k) - g * 1.5) / 7 * 1.75 - .3, a = u.lim(u.mis(la, s, .62 * u.sua(-.3, .05, z)), -1.6, 1.57); return .93 - .17 * u.sua(.0, .85, a) + .5 * Math.pow(u.lim(a / 1.57, 0, 1), 5) - .1 * u.sua(-.1, -1.3, la) + .05 * u.n3(x * 3, y * 3, z * 3); }
      },
      pele(a, o, u) { // nuvem no lugar do mar
        if (o.L <= 0) { const n = u.nf(o.x + 8, o.y, o.z * 1.8, 4, 4), t = u.sua(-.25, .4, n); a[0] = u.mis(176, 255, t); a[1] = u.mis(204, 252, t); a[2] = u.mis(236, 246, t); }
      },
      ceu: {
        fundo: ['#c9b78f', '#5a7fa8'], ar: '#ffe7ad', luz: [-.25, .9, .6], sombra: .36, estrelas: 0,
        tela(g, L, A, cx, cy, R) { macio(g, L, A, cx, cy, R, 3, (x, y, d, o) => { cor3(o, [.95, .82, .62], [.24, .42, .68], sua(-1.4, 1.6, y)); const a = Math.atan2(x, y - 1.3), r = Math.hypot(x, y - 1.3), l = .5 + .5 * Math.sin(a * 14 + 1.5 * Math.sin(a * 5)); soma(o, [1, .88, .58], Math.exp(-r * 3.4) * .6 + Math.exp(-r * .9) * .3 * l); const q = sua(.52, .8, nuvem(x * .9 + 3, y * 2.6 + 5)) * .5; cor3(o, o.slice(0, 3), [1, .97, .92], q); });
          // três círculos de ouro, riscados como um astrolábio
          g.strokeStyle = '#fff3c4'; for (const [r, w, n, t] of [[1.42, .006, 72, .035], [1.64, .013, 12, .085], [1.9, .005, 144, .025]]) { g.lineWidth = Math.max(1, R * w); g.beginPath(); g.arc(cx, cy, r * R, 0, 7); g.stroke(); g.lineWidth = Math.max(1, R * w * .7); g.beginPath(); for (let i = 0; i < n; i++) { const a = i / n * TAU, k = i % 6 ? 1 : 1.7; g.moveTo(cx + Math.cos(a) * r * R, cy + Math.sin(a) * r * R); g.lineTo(cx + Math.cos(a) * (r + t * k) * R, cy + Math.sin(a) * (r + t * k) * R); } g.stroke(); } for (let i = 0; i < 7; i++) { const a = -Math.PI / 2 + (i - 3) * .42; g.beginPath(); g.arc(cx + Math.cos(a) * 1.64 * R, cy + Math.sin(a) * 1.64 * R, R * (i === 3 ? .055 : .034), 0, 7); g.fillStyle = '#fffbe6'; g.fill(); g.stroke(); } },
        // o mar de nuvens cobre os pés da montanha
        frente(g, L, A, cx, cy, R) { macio(g, L, A, cx, cy, R, 3, (x, y, d, o) => { const q = nuvem(x * 1.2 + 7, y * 2.4 + 2), b = y + .70 - (q - .5) * .75 - .07 * x * x, m = sua(.10, -.10, b); cor3(o, [.66, .76, .90], [1, .975, .92], lim(sua(-.6, .08, b) * .65 + (q - .3) * .8, 0, 1)); o[3] = m * .97; }); }
      },
      letra: { papel: 'rgba(255,251,238,.9)', tinta: '#6a4a14', cont: '#7a5410', mar: '#4a78a8', ponto: '#fffdf4', forte: '#d19a2a', bar: '#f2cf6a' }, foco: [.4, .22],
      luz: { hora: 9.4, nevoa: .05 },
      som: [[['Auri', 'Sera', 'Lúmi', 'Cele', 'Glo', 'Vera', 'Ange', 'Clari', 'Hosa', 'Sola'], ['fiel', 'nis', 'ra', 'mar', 'riel', 'lis', 'dor', 'na', 'thea', 'lux']], [['Santo ', 'Alto ', 'Bom ', 'Claro ', 'Monte ', 'Sino '], ['Voto', 'Degrau', 'Amparo', 'Escudo', 'Repouso', 'Clarim', 'Perdão', 'Farol']]],
      gov: ['Ordem de ', 'Patamar de ', 'Coro de ', 'Vigília de ', 'Santuário de '], bares: ['do Peregrino', 'da Asa Dobrada', 'do Pão Repartido', 'do Primeiro Degrau', 'da Lança Quieta', 'do Bom Sono', 'da Vela Longa', 'do Sino de Prata', 'da Sandália Gasta', 'do Vinho Claro'],
      terras: ['A Subida', 'Patamar do Escudo', 'Campos do Repouso', 'Ilhas de Baixo', 'A Escadaria', 'O Coro', 'Jardim do Voto', 'Arquipélago da Dúvida', 'Porta de Prata', 'O Cume'], mares: ['Mar de Nuvens', 'Mar da Primeira Luz', 'Baía dos Sinos', 'Mar do Perdão', 'Mar Branco', 'Mar da Vigília', 'Mar Sem Fundo', 'Mar da Manhã', 'Mar das Asas'],
      mesa: { ambiente(T, U, u) { return [1 - u.sua(.2, .28, T), 0, 0, 0]; }, chao: 'relva dourada e pedra clara', tema: { climas: 0.6, mat: { 0: ['#7f8f4a', '#a3ab62', '#c9c782', '#f6e6a8'], 1: ['#5f7f48', '#839c5e', '#adb97c', '#f0dc98'], 2: ['#a8905c', '#c8b07a', '#e8d4a0', '#ffffff'], 3: ['#e0cc9c', '#f4e4bc', '#fff8e0', '#c8b080'], 4: ['#c8bca0', '#e4dac2', '#fbf5e6', '#a08c60'], 5: ['#c8a85c', '#e0c47c', '#f4e0a4', '#fff4d0'], 8: ['#a89878', '#d0c2a2', '#f6eeda', '#c8a850'] }, agua: ['#d8f0ff', '#8cc4ec', '#4f8fc8'], espuma: '#ffffff', nevoaCor: '#fff4dc', sol: ['#fff0c8', 2.15], ceu: ['#c4d8f5', .95], lua: ['#cfe0ff', 1.2], arte: { sombra: '#6a5a8a', brilho: '#fff2c8', sat: 1.02, contraste: 1, vinheta: .12 }, peca: { cor: ['#7a6a4a', '#fff8e4'], forca: .6, borda: ['#ffe9a8', .2] } },
        matas: { carvalho: 2.5, arbusto: 2, flores: 2.4, sebe: .3, pinheiro: 1, coluna: .12 } },
      especial: 'montanha'
    },

    // ---------- elementais: os quatro planos encostados um no outro, cada lado do globo de uma matéria
    {
      id: 'elementais', nome: 'Encontro dos Elementos', frase: 'Quatro mundos disputam o mesmo planeta, e a fronteira anda todo dia.',
      vida: { ar: 'muda na fronteira: fumaça, sal, poeira ou vento', gravidade: 'pesa na terra, quase some no ar', lei: 'quem chega paga pedágio à corte do lado' },
      povo: 'Gênios de quatro cortes, ferreiros de fogo vivo, povos da pedra, baleias de vento e portos onde tudo se troca.',
      jogo: 'Atravessar a fronteira troca o clima, os inimigos e o que mata você: calor, fundo, queda ou peso.',
      cor: { campo: '#5f9a78', campo2: '#a8b868', mata: '#2a6a4a', selva: '#3f6a2a', rocha: '#6a5038', rocha2: '#c09a68', areia: '#e8d8a0', neve: '#f4f8fb', gelo: '#cfe2ee', deserto: '#d8dfe6', deserto2: '#a8b6c6', cinza: '#4a2018', papel: '#d8c8a0', mar1: '#5fe0e0', mar2: '#1a7fc0', mar3: '#0a2f7a', tinta: '#1a1420', rio: '#3fb0e0', via: '#d8b070', divisa: '#ffffff', paises: ['#c87a4a', '#6aa08a', '#a8a070', '#8a9ab8', '#b89060'] },
      forma: {
        serra: 1.5, relevo: 1.5, gelo: false,
        molda(B, x, y, z, u) {
          const w = u.nf(x + 2, y + 5, z + 9, 1.8, 3) * .35, n = u.nf(x + 12, y, z + 3, 2.6, 4), v = [[.943, 0, -.333], [-.471, .816, -.333], [-.471, -.816, -.333], [0, 0, 1]].map((c, i) => c[0] * x + c[1] * y + c[2] * z + w * (i & 1 ? 1 : -1)), m = Math.max(...v), k = v.indexOf(m); let s = -9; v.forEach((q, i) => { if (i !== k && q > s) s = q; }); const f = u.sua(0, .16, m - s);
          // 0 fogo, 1 água, 2 terra, 3 ar
          const L = [.1 + .3 * n, -.12 + .55 * n, .15 + .12 * n, -.05 + .6 * n][k], S = [.36 + .8 * n, .1, .46 + .9 * n, .2 + .6 * n][k];
          B[0] = u.mis(-.03 + .3 * n, L, f); B[1] = u.lim(u.mis(B[1] * .4, S, f), 0, 1) * u.sua(0, .1, B[0]); B[2] = u.mis(.5, [.77, .48, .6, .24][k], f); B[3] = u.mis(.5, [.36, .62, .55, .45][k], f); // calor e umidade perto do que o gerador acha habitável: os quatro lados têm vila
        },
        casca(x, y, z, u) { const w = u.nf(x + 2, y + 5, z + 9, 1.8, 3) * .35, f = .943 * x - .333 * z - w, t = -.471 * x - .816 * y - .333 * z - w, a = z + w, g = -.471 * x + .816 * y - .333 * z + w; return 1 + .16 * u.sua(.45, .95, t) + .13 * u.sua(.4, .95, a) + .07 * u.sua(.4, .9, f) * (1 + 2 * u.n3(x * 5, y * 5, z * 5)) - .1 * u.sua(.4, .9, g); }
      },
      pele(a, o, u) {
        const q = u.sua(.65, .73, o.T), g = 1 - u.sua(.27, .35, o.T);
        if (o.L <= 0) { const d = u.sua(0, .16, -o.L); a[0] = u.mis(a[0], 255 - 70 * d, q); a[1] = u.mis(a[1], 190 - 150 * d, q); a[2] = u.mis(a[2], 60 - 45 * d, q); a[3] = 255 * (1 - g * u.sua(0, .02, -o.L)); } // no fogo o mar é lava; no ar não há mar: vaza
        else if (q > 0) { a[0] = u.mis(a[0], a[0] * .55 + 70, q * .7); a[1] *= 1 - .4 * q; a[2] *= 1 - .5 * q; }
      },
      ceu: {
        fundo: ['#101018', '#050509'], ar: '#8fa3b8', luz: [-.5, .62, .75], sombra: .56, estrelas: .8,
        // quatro correntes em espiral, uma de cada elemento
        tela(g, L, A, cx, cy, R) { const C1 = [[.74, .12, .02], [.02, .15, .44], [.20, .13, .08], [.44, .52, .62]], C2 = [[1, .80, .28], [.38, .88, .96], [.66, .50, .28], [.97, .99, 1]]; macio(g, L, A, cx, cy, R, 2, (x, y, d, o) => { const gg = (Math.atan2(y, x) + 1.5 * Math.log(Math.max(d, .4))) / (TAU / 4) + 8, k = Math.floor(gg) % 4, f = Math.abs(gg % 1 - .5), n = nuvem(x * 2.2 + k * 9 + 5 + y * .8, y * 2.2 + 5 - x * .8), m = sua(.42, .10, f + (n - .5) * .5) * sua(2.3, 1.15, d + .5 * (n - .5)); cor3(o, [.055, .055, .085], [.02, .02, .04], sua(1, 2.4, d)); const t = k === 2 ? Math.round(n * 7) / 7 : n, u = sua(.25, .75, t); o[0] = mis(o[0], mis(C1[k][0], C2[k][0], u), m); o[1] = mis(o[1], mis(C1[k][1], C2[k][1], u), m); o[2] = mis(o[2], mis(C1[k][2], C2[k][2], u), m); o[3] = sua(0, .02, m) * .9 + .1; }); }
      },
      letra: { papel: 'rgba(20,18,28,.8)', tinta: '#f6f0e4', cont: '#ffffff', mar: '#d8f6ff', ponto: '#f4ecd8', forte: '#ff8a4a', bar: '#ffd27a' }, foco: [1.05, .42],
      luz: { hora: 14, nevoa: 0 },
      som: [[['Igni', 'Bra', 'Fúl', 'Cin', 'Ard', 'Pir'], ['zar', 'sa', 'gora', 'dur', 'ente', 'rax']], [['Ma', 'Un', 'Cor', 'Abi', 'Nau', 'Lir'], ['réa', 'dina', 'aluna', 'ssal', 'tar', 'mar']], [['Gra', 'Bas', 'Mon', 'Tor', 'Quar', 'Pe'], ['nito', 'alto', 'tarok', 'rão', 'tzal', 'dromo']], [['Zé', 'Bru', 'Al', 'Si', 'Ven', 'Aé'], ['firo', 'ma', 'ísio', 'roco', 'tânia', 'ria']]],
      gov: ['Corte de ', 'Sultanato de ', 'Maré de ', 'Clã de ', 'Bafo de '], bares: ['da Brasa Mansa', 'do Copo Fundo', 'da Pedra Quente', 'do Vento Encanado', 'do Gênio Preso', 'da Garrafa Aberta', 'dos Quatro Ventos', 'do Vapor', 'da Lama Boa', 'do Raio Manso'],
      terras: ['Terra em Disputa', 'A Fronteira', 'Costa do Vapor', 'O Quinhão', 'Quarto Lado', 'Ilha do Acordo', 'Divisa Velha', 'Meio-Termo', 'A Passagem', 'O Empate'], mares: ['Mar Inteiro', 'Mar do Vapor', 'Mar em Brasa', 'O Redemoinho', 'Fundo Azul', 'Mar da Lama', 'Mar de Sal Vivo', 'Queda do Céu', 'Mar das Pérolas'],
      mesa: { ambiente(T, U, u) { const v = u.sua(.66, .71, T), n = 1 - u.sua(.3, .36, T); return [n, u.sua(.525, .56, T) * (1 - v), (1 - u.sua(.525, .56, T)) * (1 - n), v]; }, chao: 'muda com o lado do globo', tema: {
        climas: {
          neve: { mat: { 0: ['#6f9aa8', '#93bcc4', '#bcdcd8', '#e6f0d4'], 1: ['#54808c', '#7aa8a8', '#a8ccb8', '#e8ecc0'], 3: ['#c4d4ec', '#e6eef8', '#ffffff', '#ffffff'] }, agua: ['#a8d8fa', '#5c9fe0', '#2f6cc0'], espuma: '#ffffff', cobre: [.22, '#eef4fa'] },
          deserto: { mat: { 0: ['#4a3020', '#7a5232', '#ab7a48', '#d9ab6c'] }, agua: ['#c8a878', '#8a6238', '#4a3018'], espuma: '#e8d0a0' },
          selva: { mat: { 0: ['#1f5450', '#37786e', '#6fa898', '#c4dcb0'] }, agua: ['#8ff4e8', '#1f9cc8', '#0a3f86'], espuma: '#f0ffff' },
          vulcao: { mat: { 0: ['#2a0f0c', '#561d12', '#8a3418', '#e2761f'] } }
        }, agua: ['#5fdce0', '#1a7fc0', '#0a2f6a'], arte: { sat: 1, contraste: 1.06 } },
        // cada vila puxa para o seu elemento: neve = ar, deserto = terra, selva = água, vulcão = fogo
        matas: { carvalho: 3, pinheiro: 2, palmeira: 1, pedra: 1.4, cristal: .5, arbusto: 2 } },
      especial: 'quatro lados'
    },

    // ---------- astral: um mundo oco. Só sobrou a casca, em ilhas, em volta de uma luz pequena
    {
      id: 'astral', nome: 'O Mar Astral', frase: 'As ilhas são deuses mortos. Os vivos moram nas costelas.',
      vida: { ar: 'não é preciso respirar', gravidade: 'cada um escolhe para que lado cai', lei: 'não acordar os deuses mortos' },
      povo: 'Piratas de navio voador, monges sem corpo, deuses esquecidos e viajantes presos por um fio de prata.',
      jogo: 'Ninguém tem fome nem envelhece. Entre as ilhas não há mar nem chão: só se vai de navio ou de pensamento.',
      cor: { campo: '#8f8fb8', campo2: '#c4b8c8', mata: '#4a5590', selva: '#5a4a90', rocha: '#77748c', rocha2: '#efeaf5', areia: '#e6dcd0', neve: '#ffffff', gelo: '#d6e0ff', deserto: '#cbbcc0', deserto2: '#9a8aa8', cinza: '#4a4660', papel: '#b8b0d8', mar1: '#3a3870', mar2: '#1a1840', mar3: '#08081a', tinta: '#0c0a24', rio: '#a8c4ff', via: '#e0d0b0', divisa: '#fff0a8', paises: ['#9a90c8', '#7f9ac8', '#b8a0b8', '#a8a8d8', '#8a80a8'] },
      forma: {
        serra: 1, relevo: 1.6, gelo: false,
        molda(B, x, y, z, u) {
          const n = u.nf(x + 4, y + 4, z + 11, 2, 5), q = Math.abs(u.n3(x * 1.55 + 40, y * 1.55, z * 1.55)), arco = Math.abs(u.n3(x * 1.1 + 70, y * 1.1 + 8, z * 1.1));
          // costelas compridas e pedaços soltos entre elas
          B[0] = Math.max(.13 - q * 1.5 + n * .22, .1 - arco * 2.2 + n * .3, n * .8 - .2); B[0] = B[0] > 0 ? B[0] : B[0] * 1.4; B[1] = u.sua(.05, .17, B[0]) * (.55 + n); B[2] = .5 + .2 * n; B[3] = .42 + .4 * u.n3(x * 2 + 90, y * 2, z * 2);
        },
        casca(x, y, z, u) { return 1 + .17 * u.n3(x * 1.3 + 13, y * 1.3, z * 1.3 + 3) + .05 * u.n3(x * 4, y * 4 + 9, z * 4); }
      },
      pele(a, o, u) { // fora das ilhas não há nada; na beira, uma linha de luz
        const L = o.L; if (L <= 0) { const t = u.sua(-.012, 0, L); a[0] = 225; a[1] = 220; a[2] = 255; a[3] = 255 * t * .8; } else { const t = 1 - u.sua(0, .012, L); a[0] = u.mis(a[0], 240, t * .7); a[1] = u.mis(a[1], 232, t * .7); a[2] = u.mis(a[2], 255, t * .7); }
      },
      ceu: {
        fundo: ['#14123a', '#04040f'], ar: 0, luz: [-.5, .62, .75], sombra: .5, estrelas: 1,
        tela(g, L, A, cx, cy, R, S) { macio(g, L, A, cx, cy, R, 3, (x, y, d, o) => { const wx = x + .5 * ru(x * 1.1 + 3, y * 1.1), wy = y + .5 * ru(x * 1.1 + 17, y * 1.1 + 5), q = nuvem(wx * 1.5, wy * 1.5), b = Math.exp(-Math.pow((x * .45 + y * .9) * .8 + .9 * (q - .5), 2) * 2.6); cor3(o, [.018, .018, .058], [.34, .25, .60], sua(.3, .75, q) * b); soma(o, [.6, .7, 1], Math.pow(q * b, 3) * 1.5); soma(o, [1, .92, .76], Math.exp(-d * d * 70) * 1.6 + Math.exp(-d * 4.2) * .75); }); lumes(g, L, A, S, 420, ['255,240,214', '200,214,255', '255,255,255'], .3, 1.3); }
      },
      letra: { papel: 'rgba(5,3,20,.97)', tinta: '#fff4cc', cont: '#fff6d8', mar: '#b8b4ec', ponto: '#f2eeff', forte: '#ffd98a', bar: '#a8c4ff' }, foco: [0.3, 0.2],
      vaza: true, luz: { hora: 22.5, nevoa: 0, dentro: .7 },
      som: [[['Ossa ', 'Costela ', 'Fio ', 'Vértebra ', 'Mão ', 'Coroa ', 'Olho ', 'Porto '], ['de Prata', 'do Sono', 'sem Culto', 'de Ninguém', 'do Sexto Deus', 'Quieta', 'à Deriva', 'do Eco']], [['Ghal', 'Xar', 'Zen', 'Ily', 'Tu', 'Vla', 'Qui', 'Sha'], ['zar', 'imon', 'thra', 'nath', 'rak', 'kith', 'lun', 'ara']]],
      gov: ['Deriva de ', 'Frota de ', 'Mosteiro de ', 'Memória de '], bares: ['do Fio de Prata', 'da Âncora no Nada', 'do Deus Aposentado', 'da Hora Parada', 'do Casco Virado', 'do Pensamento Lento', 'da Estrela Coada', 'do Último Fiel', 'da Vela Solar', 'do Cometa'],
      terras: ['A Costela', 'Crânio do Primeiro', 'A Mão Aberta', 'Espinha Longa', 'Ilha do Culto Perdido', 'Dentes', 'O Dormente', 'Coroa Partida', 'Ombro', 'A Queixada'], mares: ['O Nada', 'Mar de Prata', 'Corrente do Sono', 'Rota dos Piratas', 'O Silêncio', 'Mar dos Nomes', 'Passagem do Cometa', 'Mar de Dentro', 'O Longe'],
      mesa: { ambiente() { return [0, 0, 0, 0]; }, chao: 'osso, pó prateado e céu embaixo', tema: { mat: { 0: ['#5a5a86', '#8080ac', '#aeaed2', '#e8e0f4'], 1: ['#3c4280', '#5c64a4', '#8a90c8', '#d4c8f0'], 2: ['#5c5672', '#847c9a', '#b0a8c4', '#e4dcec'], 3: ['#b8b0bc', '#d8d0d8', '#f4ecf0', '#9088a0'], 5: ['#8a8094', '#aca2b4', '#d0c6d4', '#f0e8f0'], 8: ['#4c4a66', '#86829e', '#d6d0e4', '#6a70b0'] }, agua: ['#4a4890', '#1a1848', '#04040f'], espuma: '#e6e0ff', nevoaCor: '#6a64a8', sol: ['#ece6ff', 2], ceu: ['#8f8cb8', .9], lua: ['#d6d2f0', 1.6], arte: { sombra: '#14103a', brilho: '#f0e8ff', sat: .62, contraste: 1.08, vinheta: .36 }, peca: { cor: ['#2c2858', '#dcd8f8'], forca: .4, borda: ['#c8b8ff', .3] } }, troca: { horta: '', varal: '', barraca: '', feno: '', banca_frutas: '', banca_peixe: '', banca_panos: '', banca_ceramica: '', banca_especiarias: '', banca_paes: '', banca_armas: 'banca_sombria', banca_pocoes: 'banca_sombria', casa: 'casa_abismo', sobrado: 'casa_osso', armazem: 'casa_abismo', mansao: 'casa_osso', casebre: 'cabana_osso', cabana: 'cabana_abismo', torre: 'torre_osso', carvalho: 'arvore_osso', pinheiro: 'arvore_osso', arvore_seca: 'arvore_osso', pedra: 'lasca_abismo', ossos: 'ossada', cristal: 'cristal_vazio' },
        matas: { cristal: 2, ossos: 1.2, pedra: 1.6, estalagmite: .8, arvore_seca: .8, obelisco: .1 } },
      especial: 'oco'
    }
  ];
  // casa de pouso à beira da estrada fica como o motor faz; vila ganha a planta do plano
  for (const p of M.PLANOS.dnd) if (VILA[p.id]) { p.mesa.sombrios = p.id !== 'celestial'; p.mesa.arranjo = (m, o, pac, sem) => { if (o.tipo === 'habitado') VILA[p.id](m, o, pac, sem); }; }
})(window.M);
