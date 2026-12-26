/* Regiões: formas de seleção e abertura de um pedaço novo do mundo ao lado do que já existe. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q, G = 3; // G: pontos por quadrado na conta de distância
  const claro = t => Object.assign(new Error(t), { claro: true });

  // ---------------------------------------------------------------- formas
  M.FORMAS = [['circulo', 'Círculo'], ['triangulo', 'Triângulo'], ['hexagono', 'Hexágono'], ['quadrado', 'Quadrado'], ['disforme', 'Disforme'], ['lapis', 'Lápis']];
  // contorno de uma forma esticada de um canto ao outro; igual = lados iguais
  M.contorno = (forma, x0, y0, x1, y1, op = {}) => {
    if (forma === 'quadrado') { x0 = Math.round(x0); y0 = Math.round(y0); x1 = Math.round(x1); y1 = Math.round(y1); }
    if (op.igual) { const l = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)); x1 = x0 + l * (x1 < x0 ? -1 : 1); y1 = y0 + l * (y1 < y0 ? -1 : 1); }
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, rx = (x1 - x0) / 2, ry = (y1 - y0) / 2, volta = (n, f) => Array.from({ length: n }, (_, i) => f(i / n * Math.PI * 2));
    if (forma === 'quadrado') return [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
    if (forma === 'triangulo') return [[cx, y0], [x1, y1], [x0, y1]];
    if (forma === 'hexagono') return [[x0, cy], [x0 + rx / 2, y0], [x1 - rx / 2, y0], [x1, cy], [x1 - rx / 2, y1], [x0 + rx / 2, y1]];
    if (forma === 'disforme') {
      const N = M.Ruido(op.semente || 1), p = volta(84, a => { const c = Math.cos(a), s = Math.sin(a), r = 1 + .62 * N(c * 1.15 + 9, s * 1.15 + 4) + .16 * N(c * 3.1, s * 3.1 + 7); return [c * r, s * r]; });
      const ex = [0, 1].map(k => [Math.min(...p.map(q => q[k])), Math.max(...p.map(q => q[k]))]), e = (v, k, a, b) => a + (v - ex[k][0]) / (ex[k][1] - ex[k][0]) * (b - a); return p.map(q => [e(q[0], 0, x0, x1), e(q[1], 1, y0, y1)]);
    }
    return volta(72, a => [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]);
  };
  // traço do lápis: tira pontos demais e arredonda as quinas da mão
  M.alisaTraco = pts => { let p = [pts[0]]; for (const q of pts) if (Math.hypot(q[0] - p[p.length - 1][0], q[1] - p[p.length - 1][1]) > .28) p.push(q); if (p.length > 260) { const k = p.length / 260; p = Array.from({ length: 260 }, (_, i) => p[Math.floor(i * k)]); } if (p.length < 4) return p; const r = []; p.forEach((a, i) => { const b = p[(i + 1) % p.length]; r.push([a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25], [a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75]); }); return r; };
  M.caixa = pts => { const b = { x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 }; for (const [x, y] of pts) { b.x0 = Math.min(b.x0, x); b.y0 = Math.min(b.y0, y); b.x1 = Math.max(b.x1, x); b.y1 = Math.max(b.y1, y); } return b; };
  // distância até o contorno: positiva dentro. Volta que se cruza conta como dentro
  M.distForma = pts => (x, y) => { let d = 1e18, v = 0; for (let i = 0, n = pts.length, A = pts[n - 1]; i < n; i++) { const Z = pts[i], ax = A[0], ay = A[1], by = Z[1], ex = Z[0] - ax, ey = by - ay, wx = x - ax, wy = y - ay; let t = (wx * ex + wy * ey) / (ex * ex + ey * ey || 1e-9); t = t < 0 ? 0 : t > 1 ? 1 : t; const px = wx - ex * t, py = wy - ey * t, q = px * px + py * py; if (q < d) d = q; if (ay <= y) { if (by > y && ex * wy - ey * wx > 0) v++; } else if (by <= y && ex * wy - ey * wx < 0) v--; A = Z; } return Math.sqrt(d) * (v ? 1 : -1); };

  // ---------------------------------------------------------------- campo de distâncias numa grade larga, lido com mistura
  function Campo(b, folga) {
    const x0 = Math.floor(b.x0) - folga, y0 = Math.floor(b.y0) - folga, l = (Math.ceil(b.x1) + folga - x0) * G + 1, a = (Math.ceil(b.y1) + folga - y0) * G + 1;
    const c = { x0, y0, l, a, n: l * a, X: i => x0 + (i % l) / G, Y: i => y0 + (i / l | 0) / G, novo: f => { const v = new Float32Array(l * a); if (f) for (let i = 0; i < v.length; i++) v[i] = f(c.X(i), c.Y(i), i); return v; } };
    c.em = (v, x, y) => { const X = M.lim((x - x0) * G, 0, l - 1.001), Y = M.lim((y - y0) * G, 0, a - 1.001), i = X | 0, j = Y | 0, u = X - i, w = Y - j, k = j * l + i; return (v[k] * (1 - u) + v[k + 1] * u) * (1 - w) + (v[k + l] * (1 - u) + v[k + l + 1] * u) * w; };
    return c;
  }
  // para cada ponto fora, a distância e o índice do ponto aceso mais perto
  function perto(c, aceso) {
    const { l, a, n } = c, de = new Int32Array(n).fill(-1), d = new Float32Array(n).fill(1e9); for (let i = 0; i < n; i++) if (aceso[i]) { de[i] = i; d[i] = 0; }
    const ve = (i, j) => { const o = de[j]; if (o < 0) return; const q = Math.hypot((i % l) - (o % l), (i / l | 0) - (o / l | 0)); if (q < d[i]) { d[i] = q; de[i] = o; } };
    for (let y = 0; y < a; y++) { for (let x = 0; x < l; x++) { const i = y * l + x; if (x) ve(i, i - 1); if (y) { ve(i, i - l); if (x) ve(i, i - l - 1); if (x < l - 1) ve(i, i - l + 1); } } for (let x = l - 2; x >= 0; x--) ve(y * l + x, y * l + x + 1); }
    for (let y = a - 1; y >= 0; y--) { for (let x = l - 1; x >= 0; x--) { const i = y * l + x; if (x < l - 1) ve(i, i + 1); if (y < a - 1) { ve(i, i + l); if (x) ve(i, i + l - 1); if (x < l - 1) ve(i, i + l + 1); } } for (let x = 1; x < l; x++) ve(y * l + x, y * l + x - 1); }
    for (let i = 0; i < n; i++) d[i] /= G; return { d, de };
  }

  // ---------------------------------------------------------------- o que cabe na área
  // livre: distância dentro da forma descontando o que já está aberto (a não ser que seja para trocar)
  function estuda(m, pts, sobre) {
    const b = M.caixa(pts), c = Campo(b, 4), F = M.distForma(pts), f = c.novo(F), ab = new Uint8Array(c.n); let junto = 0, area = 0;
    for (let i = 0; i < c.n; i++) if (M.aberto(m, c.X(i), c.Y(i))) { if (f[i] > .15) junto++; if (!(sobre && f[i] > 0)) ab[i] = 1; }
    const v = perto(c, ab), R = new Float32Array(c.n); let raio = -1, px = 0, py = 0; for (let i = 0; i < c.n; i++) { R[i] = Math.min(f[i], ab[i] ? -.2 : v.d[i]); if (R[i] > 0) area++; if (R[i] > raio) { raio = R[i]; px = c.X(i); py = c.Y(i); } }
    return { b, c, F, f, ab, v, R, raio, px, py, area: area / G / G, junto: junto / G / G };
  }
  // maior retângulo de quadrados inteiros dentro da área, com folga
  function retangulo(e, folga, min, LM = 36, AM = 24) {
    const x0 = Math.floor(e.b.x0), y0 = Math.floor(e.b.y0), l = Math.ceil(e.b.x1) - x0, a = Math.ceil(e.b.y1) - y0, h = new Int32Array(l + 1); let me = null, mv = 0;
    const cabe = (x, y) => [[0, 0], [1, 0], [0, 1], [1, 1]].every(([u, v]) => e.c.em(e.R, x + u, y + v) >= folga);
    for (let y = 0; y < a; y++) { for (let x = 0; x < l; x++) h[x] = cabe(x0 + x, y0 + y) ? h[x] + 1 : 0; for (let x = 0; x < l; x++) { let k = h[x]; for (let u = x; u < l && k >= min; u++) { k = Math.min(k, h[u]); const w = u - x + 1; if (k < min || w < min) continue; const v = Math.min(w, LM) * Math.min(k, AM) * Math.min(1, 2.4 * Math.min(w, k) / Math.max(w, k)); if (v > mv) { mv = v; me = [x0 + x, y0 + y - k + 1, x0 + u + 1, y0 + y + 1]; } } } }
    if (!me) return null; const [a0, b0, a1, b1] = me, sx = Math.max(0, a1 - a0 - LM), sy = Math.max(0, b1 - b0 - AM); return [a0 + (sx >> 1), b0 + (sy >> 1), a1 - (sx - (sx >> 1)), b1 - (sy - (sy >> 1))];
  }
  // o prédio deixa livre o lugar por onde rio e estrada entram
  const c_menos = (e, P) => e.R.map((r, i) => { for (const p of P) r = Math.min(r, Math.hypot(e.c.X(i) - p.x - p.dx, e.c.Y(i) - p.y - p.dy) - p.w - 1.2); return r; });
  // prédio e castelo nascem dentro de um retângulo: [folga até a borda, lado mínimo, largura e altura máximas]
  const CAIXA = (cen, l) => l === 'castelo' ? [.9, 12, 66, 50] : l === 'taverna' ? [cen === 'cyberpunk' ? .8 : 1.2, 9, 22, 16] : M.ehCasa(cen, l) ? { cthulhu: [1.2, 10], cyberpunk: [.6, 10], moderno: [1.2, 8] }[cen] : null;
  const casaDe = (m, e, l, P, imp) => { const k = CAIXA(m.cenario, l); if (!k) return null; if (l === 'castelo' && imp >= 0) { const r = P && P.length && retangulo({ ...e, R: c_menos(e, P) }, k[0], 18, k[2], k[3]) || retangulo(e, k[0], 18, k[2], k[3]); if (r) return r; } /* castelo do império (T-076): antes de aceitar uma tira estreita, procura um lote de verdade */ if (P && P.length) { const r = retangulo({ ...e, R: c_menos(e, P) }, ...k); if (r) return r; } return retangulo(e, ...k); };
  // raio mínimo de cada lugar
  const RAIO = { habitado: 5.5, aberto: 4, castelo: 7, mata: 1.4, caminho: 2, lago: 4, navio: 5.5, dentro: 4, taverna: 4.5, subterraneo: 5.5, reino: 5 };
  M.lugares = (m, pts, sobre, pac, clima) => {
    const e = estuda(m, pts, sobre), r = e.raio, cen = m.cenario, reino = m.tipo === 'reino', cabe = id => r >= (id === 'dentro' && cen === 'dnd' ? 5.5 : RAIO[id]) && (!CAIXA(cen, id) || !!casaDe(m, e, id));
    const l = M.TEMAS[cen].tipos.filter(t => (t.id === 'reino') === reino).map(t => { const n = M.nomeLugar(cen, t.id, clima); return { id: t.id, nome: reino ? 'Mais ' + n.nome.toLowerCase() : n.nome, dica: n.dica, cabe: cabe(t.id) }; }); l.push({ id: 'campo', nome: 'Chão limpo', dica: 'Só o terreno, para você pintar', cabe: r >= .7 });
    e.sobre = sobre; const P = r > 0 ? M.pontas(m, e, pac) : [], n = t => P.filter(t).length, segue = [[n(p => p.tipo === 'rio'), 'um rio', 'rios'], [n(p => p.tipo === 'via' && !p.fraca), 'uma estrada', 'estradas'], [Math.min(1, n(p => p.tipo === 'mar')), 'o mar']].filter(q => q[0]).map(q => q[0] > 1 ? q[0] + ' ' + q[2] : q[1]);
    return { lista: l, area: e.area, raio: r, junto: e.junto, segue: segue.length > 1 ? segue.slice(0, -1).join(', ') + ' e ' + segue[segue.length - 1] : segue[0] || '' };
  };
  M.tamanhoDepois = (m, pts) => { const b = M.caixa(pts), e = Math.max(0, Math.ceil(1 - b.x0)), c = Math.max(0, Math.ceil(1 - b.y0)), d = Math.max(0, Math.ceil(b.x1 + 1 - m.larg)), f = Math.max(0, Math.ceil(b.y1 + 1 - m.alt)); return { e, c, d, b: f, larg: m.larg + e + d, alt: m.alt + c + f }; };

  // construção antiga que passava da borda ganha chão embaixo quando a área nova encosta nela
  function sobras(m, pac, e, U) {
    if (!pac) return; const { c, b, f } = e;
    for (const p of m.pecas) {
      const q = pac.por[p.p]; if (!q || q.chato || q.grupo === 'natureza') continue; const hx = q.lx * p.e / 2, hy = q.ly * p.e / 2, r = Math.hypot(hx, hy) + 1; if (p.x + r < b.x0 || p.x - r > b.x1 || p.y + r < b.y0 || p.y - r > b.y1) continue;
      const co = Math.cos(p.g), se = Math.sin(p.g), ix = [], X0 = Math.max(0, Math.floor((p.x - r - c.x0) * G)), X1 = Math.min(c.l - 1, Math.ceil((p.x + r - c.x0) * G)), Y0 = Math.max(0, Math.floor((p.y - r - c.y0) * G)), Y1 = Math.min(c.a - 1, Math.ceil((p.y + r - c.y0) * G)); let toca = false;
      for (let j = Y0; j <= Y1; j++) for (let i = X0; i <= X1; i++) { const k = j * c.l + i, dx = c.X(k) - p.x, dy = c.Y(k) - p.y, d = Math.min(hx + .5 - Math.abs(dx * co + dy * se), hy + .5 - Math.abs(dy * co - dx * se)); if (d < -.7) continue; ix.push([k, d]); if (d > .5 && !e.ab[k] && f[k] > .3) toca = true; }
      if (toca) for (const [k, d] of ix) if (d > U[k]) U[k] = d;
    }
  }
  // buraquinhos cercados por todos os lados entram na área nova, em vez de virar falha no meio do mapa
  function buracos(c, U) {
    const { l, n } = c, vi = new Uint8Array(n), acha = i0 => { const p = [i0], g = []; vi[i0] = 1; let borda = false; while (p.length) { const i = p.pop(), x = i % l; g.push(i); if (x === 0 || x === l - 1 || i < l || i >= n - l) borda = true; for (const j of [x ? i - 1 : -1, x < l - 1 ? i + 1 : -1, i - l, i + l]) if (j >= 0 && j < n && !vi[j] && U[j] <= 0) { vi[j] = 1; p.push(j); } } return borda ? null : g; }; let achou = 0;
    for (let i = 0; i < n; i++) if (!vi[i] && U[i] <= 0) { const g = acha(i); if (g && g.length < 18 * G * G) { achou++; for (const j of g) U[j] = .01; } }
    if (achou) { const d = perto(c, Uint8Array.from(U, q => q > 0 ? 0 : 1)).d; for (let i = 0; i < n; i++) if (U[i] > 0) U[i] = Math.max(U[i], Math.min(2, d[i])); } return achou;
  }

  // ambiente mais comum em volta da área: é o que a região nova herda
  M.climaPerto = (m, pts) => { if (!m.clima) return ''; const n = {}; let b = '', mv = 0; const cx = pts.reduce((a, p) => a + p[0], 0) / pts.length, cy = pts.reduce((a, p) => a + p[1], 0) / pts.length; for (const p of pts) for (const k of [1, 1.12, 1.3]) { const x = cx + (p[0] - cx) * k, y = cy + (p[1] - cy) * k; if (!M.aberto(m, x, y)) continue; const c = M.climaEm(m, x, y); n[c] = (n[c] || 0) + 1; if (n[c] > mv) { mv = n[c]; b = c; } } return mv ? b : m.ambiente; };

  // ---------------------------------------------------------------- abrir
  /* o = {pts, forma, lugar, semente, sobre}. pts em quadrados do mapa m. Devolve um mapa novo; m não muda. */
  const FIO = new Set(['agua', 'estrada', 'pedra', 'piso', 'piso2'].map(c => M.CANAL[c].join('')));
  // para que lado virar: a parte de baixo do lugar olha para o mar, para a estrada ou para o lado livre
  function vira(e, P, casa) { const D = [[0, 1], [-1, 0], [0, -1], [1, 0]], lim = P.filter(p => casa ? p.tipo === 'via' : p.tipo === 'mar').sort((a, b) => (b.boca ? 9 : 0) + b.w - (a.boca ? 9 : 0) - a.w)[0], cx = casa ? (casa[0] + casa[2]) / 2 : e.px, cy = casa ? (casa[1] + casa[3]) / 2 : e.py, rx = casa ? (casa[2] - casa[0]) / 2 : 1, ry = casa ? (casa[3] - casa[1]) / 2 : 1; let b = 0, mv = -1e9; D.forEach((d, k) => { let v; if (lim && !casa && (lim.t0 < -1e8 || lim.t1 > 1e8)) { const s = lim.t1 > 1e8 ? 1 : -1; v = (-lim.ny * d[0] + lim.nx * d[1]) * s; } else if (lim) v = (lim.x - cx) * d[0] / rx + (lim.y - cy) * d[1] / ry; else { v = 0; let t = 0; for (; t < 40 && e.c.em(e.f, cx + d[0] * t, cy + d[1] * t) > 0; t += .5); v = (e.c.em(e.v.d, cx + d[0] * (t + 1), cy + d[1] * (t + 1)) > 4 ? 50 : 0) + (k ? 0 : 6) - t * .2; } if (v > mv + 1e-6) { mv = v; b = k; } }); return b; }
  M.abreRegiao = function (m0, pac, o) {
    const t = M.tamanhoDepois(m0, o.pts), m = M.cresce(m0, t.e, t.c, t.d, t.b), pts = o.pts.map(p => [p[0] + t.e, p[1] + t.c]), e = estuda(m, pts, o.sobre), { c, v, f } = e;
    if (e.area < 2) throw claro('Essa área já está aberta. Marque um pedaço ao lado do mapa.');
    // a forma encosta no vizinho: frestas de até um quadrado e meio se fecham sozinhas
    const K = 3, vd = perto(c, e.ab.map(q => 1 - q)).d, so = c.novo((x, y, i) => e.ab[i] ? vd[i] : -v.d[i]), U = c.novo((x, y, i) => { const a = f[i], b = e.ab[i] ? vd[i] : -v.d[i], h = Math.max(K - Math.abs(a - b), 0) / K; return Math.max(a, b) + h * h * K / 4; }), _ = (sobras(m, pac, e, U), buracos(c, U)), Rg = c.novo((x, y, i) => Math.min(U[i], e.ab[i] ? -.2 : v.d[i]));
    // o lugar nasce num mapa à parte, com o centro no ponto mais largo da área
    const cen = m.cenario, morro = o.lugar === 'subterraneo' && cen === 'dnd' && m.z >= 0 && !M.ehFundo(cen, m.tipo), masm = M.ehFundo(cen, o.lugar) && !morro, predio = M.ehCasa(cen, o.lugar), fechado = masm || predio, quadra = predio || o.lugar === 'castelo', clima = o.clima === undefined ? M.climaPerto(m, pts) : o.clima; e.sobre = o.sobre;
    const boca = M.abreSaida(m, pac, e, masm), pontas = M.pontas(m, e, pac).filter(p => !boca || p.tipo !== 'via' || Math.hypot(p.x - boca.x, p.y - boca.y) > 2.5); if (boca) pontas.push(boca); if ((fechado || quadra) && !pontas.some(p => p.tipo === 'via')) { const p = M.pontaLivre(m, e, masm ? 'terra' : 'pedra'); if (p) pontas.push(p); }
    const casa = quadra ? casaDe(m, e, o.lugar, pontas, o.imp) : null; if (quadra && !casa) throw claro('Não coube aqui. Marque uma área maior.');
    const L = 2 * Math.ceil(Math.max(e.px - e.b.x0, e.b.x1 - e.px, 10) + 2), A = 2 * Math.ceil(Math.max(e.py - e.b.y0, e.b.y1 - e.py, 8) + 2), x0 = Math.round(e.px - L / 2), y0 = Math.round(e.py - A / 2);
    const op = { cenario: m.cenario, tipo: o.lugar, semente: o.semente, larg: L, alt: A, ajustes: o.ajustes, imp: o.imp, morro, clima: masm ? '' : clima, nomesDe: m.nomes, ...(o.vila ? { vila: o.vila } : {}) };
    // porto virado para a água e casa virada para a estrada: o lugar gira em quartos de volta
    const k = (m.cenario === 'cthulhu' && o.lugar === 'habitado') || casa ? vira(e, pontas, casa) : 0, F = M.quadro(k, L, A), W = (u, w) => { const p = F.sai(u, w); return [p[0] + x0, p[1] + y0]; }, lo = (x, y) => F.entra(x - x0, y - y0); op.larg = F.La; op.alt = F.Aa;
    op.pontas = pontas.map(p => { const [x, y] = lo(p.x, p.y), [dx, dy] = F.dir(p.dx, p.dy), [nx, ny] = F.dir(p.nx, p.ny); return { ...p, x, y, dx, dy, nx, ny, pts: p.pts && p.pts.map(q => lo(q[0], q[1])), cel: p.cel && [p.cel[0] - x0, p.cel[1] - y0] }; }); op.velho = (x, y) => { const p = W(x, y); return c.em(v.d, p[0], p[1]); }; op.banho = (x, y) => { const p = W(x, y), s = v.de[M.lim(Math.round((p[1] - c.y0) * G), 0, c.a - 1) * c.l + M.lim(Math.round((p[0] - c.x0) * G), 0, c.l - 1)]; return s >= 0 ? M.canalEm(m, 'agua', c.X(s), c.Y(s)) : 0; }; // banho: quanta água há no pedaço antigo mais próximo
    if (masm) op.pode = (x, y) => [[0, 0], [1, 0], [0, 1], [1, 1]].every(([a, b]) => c.em(Rg, x + x0 + a, y + y0 + b) > .75); if (casa) { const a = lo(casa[0], casa[1]), b = lo(casa[2], casa[3]); op.casa = [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])].map(Math.round); } op.area = (x, y) => { const p = W(x, y); return c.em(Rg, p[0], p[1]); }; op.meio = masm ? [Math.round(e.px) - x0, Math.round(e.py) - y0] : lo(e.px, e.py);
    const T = M.giraMapa(M.gera(op, pac), k), firmes = pontas.filter(p => p.tipo === 'rio' || p.tipo === 'via'), temMar = pontas.some(p => p.tipo === 'mar'), AG = M.CANAL.agua.join('');

    // o vizinho estendido para dentro da área, para o chão e o relevo passarem de um ao outro sem degrau
    const CA = [['altura', 1, 0], ...[0, 1, 2, 3].map(k => ['chaoA', 4, k]), ...[0, 1, 2, 3].map(k => ['chaoB', 4, k])], viz = CA.map(([a, p, k]) => { let q = new Float32Array(c.n); for (let i = 0; i < c.n; i++) { const s = v.de[i]; if (s < 0) continue; const X = M.lim(c.X(s) * Q | 0, 0, m.l - 1), Y = M.lim(c.Y(s) * Q | 0, 0, m.a - 1); q[i] = m[a][(Y * m.l + X) * p + k]; } if (!k) for (let n = 0; n < 2; n++) { const z = q.slice(); for (let i = c.l + 1; i < c.n - c.l - 1; i++) if (!e.ab[i]) z[i] = (q[i] * 2 + q[i - 1] + q[i + 1] + q[i - c.l] + q[i + c.l]) / 6; q = z; } return q; });
    const vf = c.novo((x, y, i) => { const s = v.de[i]; return s < 0 ? 0 : m.masc[((M.lim(c.Y(s) * Q | 0, 0, m.a - 1)) * m.l + M.lim(c.X(s) * Q | 0, 0, m.l - 1)) * 2 + 1]; });
    const N = M.Ruido(M.semente('borda') + 5), solta = !['quadrado'].includes(o.forma) && !fechado, X0 = Math.max(0, (Math.floor(e.b.x0) - 4) * Q), X1 = Math.min(m.l, (Math.ceil(e.b.x1) + 4) * Q), Y0 = Math.max(0, (Math.floor(e.b.y0) - 4) * Q), Y1 = Math.min(m.a, (Math.ceil(e.b.y1) + 4) * Q), velha = m.masc.slice(), eraVelho = (z, x, y) => velha[z * 2] > 127 && !(o.sobre && c.em(f, x, y) > 0);
    // bem na borda, a altura continua da última amostra antiga, sem o arredondamento da grade larga
    const beira = (x, y, dv) => { const s = v.de[Math.round((y - c.y0) * G) * c.l + Math.round((x - c.x0) * G)], g = c.em(viz[0], x, y); if (!(s >= 0)) return g; const sx = c.X(s), sy = c.Y(s), n = Math.ceil(Math.hypot(x - sx, y - sy) * Q); let h = null; for (let r = 1; r < 5 && h === null; r++) for (const [a, b] of [[r, 0], [-r, 0], [0, r], [0, -r]]) { const u = x + a / Q, w = y + b / Q; if (u < 0 || w < 0 || u >= m.larg || w >= m.alt) continue; const z = (w * Q | 0) * m.l + (u * Q | 0); if (eraVelho(z, u, w)) { h = m.altura[z]; break; } } for (let t = 1; t <= n && h === null; t++) { const u = x + (sx - x) * t / n, w = y + (sy - y) * t / n, z = M.lim(w * Q | 0, 0, m.a - 1) * m.l + M.lim(u * Q | 0, 0, m.l - 1); if (eraVelho(z, u, w)) h = m.altura[z]; } return h === null ? g : M.mis(h, g, M.sua(.15, 1, dv)); };
    for (let j = Y0; j < Y1; j++) for (let i = X0; i < X1; i++) {
      const k = j * m.l + i, x = (i + .5) / Q, y = (j + .5) / Q; const den = o.sobre ? c.em(f, x, y) : 0; let u = c.em(U, x, y); if (!(den > 0) && u - c.em(so, x, y) < .02) continue; if (velha[k * 2] > 127 && !(o.sobre && den > 0)) { const w = M.lim(.5 + u * .5, 0, 1) * 255; if (w > m.masc[k * 2]) m.masc[k * 2] = w; continue; } if (solta) u += N.fbm((x + m.ox) * .8, (y + m.oy) * .8, 3) * .5 * M.sua(0, 1.5, c.em(v.d, x, y)); if (u < -1) continue;
      const mv = M.lim(.5 + u * .5, 0, 1) * 255; if (mv > m.masc[k * 2]) m.masc[k * 2] = mv; m.masc[k * 2 + 1] = masm || (predio && x > casa[0] && x < casa[2] && y > casa[1] && y < casa[3]) ? 255 : predio ? 0 : c.em(vf, x, y) * (1 - M.sua(0, 2.2, c.em(v.d, x, y)));
      const a = i - x0 * Q, b = j - y0 * Q, dv = c.em(v.d, x, y), tem = a >= 0 && b >= 0 && a < T.l && b < T.a, z = b * T.l + a, h = M.sua(.1, 3.2, dv), g = dv > 2.2 ? 1 : M.sua(.1, 1.3, dv + N.fbm((x + m.ox) * 1.3 + 40, (y + m.oy) * 1.3, 3) * 1.1);
      // na boca do rio e da estrada vale o traço novo, que já sai na direção certa
      let gf = M.sua(.12, .5, dv); for (const p of firmes) { const d = Math.hypot(x - p.x, y - p.y); if (d < p.w + 3) gf = Math.max(gf, M.sua(p.w + 3, p.w + 1.4, d)); }
      // debaixo do prédio o chão é todo dele: nem mar nem morro do vizinho entram na sala
      const pr = casa ? M.sua(1.5, .4, Math.max(casa[0] - x, x - casa[2], casa[1] - y, y - casa[3])) : 0;
      CA.forEach(([arr, p, q], n) => { const w = !tem ? 0 : pr >= 1 ? 1 : Math.max(pr, n ? temMar && arr + q === AG ? Math.min(gf, M.sua(.1, 6, dv)) : FIO.has(arr + q) ? gf : g : h), novo = tem ? T[arr][z * p + q] : 0; m[arr][k * p + q] = w >= 1 ? novo : M.mis(!n && dv < 1 ? beira(x, y, dv) : c.em(viz[n], x, y), novo, w); });
      // rio e estrada abrem caminho na encosta que vem do vizinho
      const ch = Math.max(m.chaoB[k * 4 + 3], m.chaoB[k * 4] * .9 * M.sua(.2, 3, dv)) / 255; if (ch > .3 && m.altura[k] > 0) m.altura[k] *= 1 - M.sua(.3, .6, ch) * .92;
    }
    // traço antigo que acabava um dedo antes da borda é puxado até ela; é o único retoque fora da área nova
    for (const p of firmes) if (p.curto && !p.boca && !p.nova) { const [arr, i] = M.CANAL[p.canal], a = [p.x - p.dx * .8, p.y - p.dy * .8], b = [p.x + p.dx * .6, p.y + p.dy * .6]; M.pincel.cada(m, p.x, p.y, p.w + 1, (k, _, u, w) => { const d = M.distSeg((u + .5) / Q, (w + .5) / Q, a[0], a[1], b[0], b[1]) - p.w, v = M.lim(.5 - d * 1.2, 0, .8) * 255; if (m.masc[k * 2] < 128 || v < 60) return; if (v > m[arr][k * 4 + i]) m[arr][k * 4 + i] = v; if (m.altura[k] > 0) m.altura[k] *= 1 - M.sua(.3, .6, v / 255) * .92; }); }

    // boca de lugar fechado: o chão chega plano até a porta
    for (const f of T.fios) { if (!masm && !boca) break; const q = f.q.map(p => [p[0] + x0, p[1] + y0]), P0 = masm ? null : boca; if (!masm && f !== T.fios[0]) continue; const b = M.caixa(q), r = f.w + 1.8; for (let j = Math.max(0, (b.y0 - r) * Q | 0); j < Math.min(m.a, (b.y1 + r) * Q); j++) for (let i = Math.max(0, (b.x0 - r) * Q | 0); i < Math.min(m.l, (b.x1 + r) * Q); i++) { const x = (i + .5) / Q, y = (j + .5) / Q, z = j * m.l + i; if (P0 && Math.hypot(x - P0.x, y - P0.y) > 6 || c.em(U, x, y) < -.6 || eraVelho(z, x, y)) continue; let d = 9; for (let s = 1; s < q.length; s++) d = Math.min(d, M.distSeg(x, y, q[s - 1][0], q[s - 1][1], q[s][0], q[s][1])); const w = M.sua(f.w + 1.6, f.w + .15, d); if (w <= 0) continue; m.altura[z] *= 1 - w; if (masm && d < f.w + .2) { const t = M.lim(.5 + (f.w - d) * 3, 0, 1) * 255, n = z * 4 + 1; if (m.chaoB[z * 4 + 2] < 60 && t > m.chaoA[n]) m.chaoA[n] = t; } } }
    // peças: natureza entra pelo centro; o resto só inteiro e sem bater no que já existe
    const den = (x, y) => c.em(Rg, x, y); if (o.sobre) { m.pecas = m.pecas.filter(p => den(p.x, p.y) <= 0); m.paredes = m.paredes.filter(w => den((w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2) <= .1); }
    const jaTem = m.pecas.filter(p => p.x > e.b.x0 - 9 && p.x < e.b.x1 + 9 && p.y > e.b.y0 - 9 && p.y < e.b.y1 + 9);
    for (const p of T.pecas) {
      const q = pac && pac.por[p.p], x = p.x + x0, y = p.y + y0; if (!q) continue; const r = Math.min(q.lx, q.ly) * p.e / 2, nat = q.grupo === 'natureza' && Math.abs(q.lx - q.ly) < 1, co = Math.cos(p.g), se = Math.sin(p.g), hx = q.lx * p.e * .47, hy = q.ly * p.e * .47, cantos = [[-1, -1], [1, -1], [1, 1], [-1, 1], [0, 0], [0, -1], [1, 0], [0, 1], [-1, 0]].map(([a, b]) => [x + co * a * hx - se * b * hy, y + se * a * hx + co * b * hy]);
      let ok = nat ? den(x, y) > r * .62 : cantos.every(z => den(z[0], z[1]) > (q.chato ? .02 : .12));
      if (ok && !q.chato && c.em(v.d, x, y) < Math.max(hx, hy) + 5) ok = !jaTem.some(z => { const w = pac.por[z.p]; if (!w || w.chato || Math.hypot(z.x - x, z.y - y) > Math.hypot(w.lx, w.ly) * z.e / 2 + Math.hypot(hx, hy)) return false; return Math.hypot(z.x - x, z.y - y) < (Math.min(w.lx, w.ly) * z.e / 2 + r) * .8 || cantos.some(a => M.naPeca(w, z, a[0], a[1])); });
      if (ok || p.t) m.pecas.push({ ...p, x, y }); // telhado (t) cobre um prédio que já coube
    }
    for (const w of T.paredes) if (den((w.x1 + w.x2) / 2 + x0, (w.y1 + w.y2) / 2 + y0) > (masm ? -.7 : 0)) m.paredes.push({ ...w, x1: w.x1 + x0, y1: w.y1 + y0, x2: w.x2 + x0, y2: w.y2 + y0 });
    M.juntaAndares(m, T, x0, y0, !!m0.mundo);
    // escadas e entradas vêm junto, com a receita dos outros andares; o nome delas não pode repetir o de um lugar que já existe
    if (T.predios && T.predios.length) { const cj = M.conjunto(m), troca = new Map(); for (const p of T.predios) { let id = p.id, n = 2; while (cj.predios.some(z => z.id === id) || (m0.mundo && M.lugarDe(m0.mundo, id))) id = p.id + '-' + n++; troca.set(p.id, id); cj.predios.push({ ...p, id, x: p.x + x0 + m.ox, y: p.y + y0 + m.oy, b: p.b + m.z, r: (p.r || 0) + m.z, ja: p.ja.map(z => z + m.z) }); } const nv = i => { const k = i.indexOf('.'); return (troca.get(i.slice(0, k)) || i.slice(0, k)) + i.slice(k); }; for (const p of T.portais) m.portais.push({ ...p, id: nv(p.id), par: p.par && nv(p.par), x: p.x + x0, y: p.y + y0, la: p.la && { ...p.la, z: p.la.z + m.z } }); }
    // quem começou por um lugar fechado e abre o mundo lá fora ganha a luz do dia do cenário
    if (M.ehFechado(cen, m.tipo) && !fechado && m0.regioes.every(r => M.ehFechado(cen, r.lugar)) && m.luz.hora === M.horaDe(cen, m.tipo)) m.luz = { ...m.luz, hora: M.TEMAS[cen].luz.hora };
    // nomes: some o que ficou por baixo, entra o que cabe sem bater nos que já existem
    if (o.sobre) m.nomes = m.nomes.filter(q => q.pts || den(q.x, q.y) <= 0); const cx = m.nomes.filter(q => !q.pts).map(q => M.caixaNome(m, q)); for (const q of T.nomes) { const n = { ...q, x: q.x + x0, y: q.y + y0 }; if (q.pts) { n.pts = q.pts.map(p => [p[0] + x0, p[1] + y0]).filter(p => den(p[0], p[1]) > 0); if (n.pts.length > 1) m.nomes.push(n); continue; } const b = M.caixaNome(m, n); if (den(n.x, n.y) > 0 && !cx.some(z => b[0] < z[2] && b[2] > z[0] && b[1] < z[3] && b[3] > z[1])) { m.nomes.push(n); cx.push(b); } }
    // ambiente: a passagem de um para o outro é irregular
    if (clima || m.clima) { const pc = M.POR_C, l = m.larg * pc, v = m.clima || M.novoClima(m, ''), n = v.slice(), k0 = clima ? M.CLIMAS[clima].i : -1, s0 = clima ? M.CLIMAS[clima].s : -1, sv = m.sombra || (s0 >= 0 ? M.novaSombra(m, '') : null), sn = sv && sv.slice(); for (let j = Math.max(0, (Math.floor(e.b.y0) - 3) * pc); j < Math.min(m.alt * pc, (Math.ceil(e.b.y1) + 3) * pc); j++) for (let i = Math.max(0, (Math.floor(e.b.x0) - 3) * pc); i < Math.min(l, (Math.ceil(e.b.x1) + 3) * pc); i++) { const x = (i + .5) / pc, y = (j + .5) / pc; if (c.em(U, x, y) < -1.5 || c.em(Rg, x, y) <= 0 && M.aberto(m0, x - t.e, y - t.c) && !(o.sobre && c.em(f, x, y) > 0)) continue; const s = e.v.de[Math.round((y - c.y0) * G) * c.l + Math.round((x - c.x0) * G)], z = (j * l + i) * 4, w = M.sua(.2, 2.6, c.em(e.v.d, x, y) + N.fbm((x + m.ox) * .5 + 60, (y + m.oy) * .5, 3) * 1.6); let q = z; if (s >= 0) q = (M.lim(c.Y(s) * pc | 0, 0, m.alt * pc - 1) * l + M.lim(c.X(s) * pc | 0, 0, l - 1)) * 4; for (let h = 0; h < 4; h++) n[z + h] = M.mis(v[q + h], h === k0 ? 255 : 0, w); if (sn) { const a = q / 2, b = z / 2, novo = s0 >= 0 && (sv[a] === s0 || w > .5 || !sv[a + 1]); sn[b] = novo ? s0 : sv[a]; sn[b + 1] = novo ? M.mis(sv[a] === s0 ? sv[a + 1] : 0, 255, w) : sv[a + 1] * (1 - w); } } m.clima = n; m.sombra = sn; }
    m.regioes.push({ forma: o.forma, lugar: o.lugar, semente: String(o.semente), ...(morro ? { morro: 1 } : {}), ...(clima ? { clima } : {}), pts: pts.map(p => [+(p[0] + m.ox).toFixed(2), +(p[1] + m.oy).toFixed(2)]) }); return m;
  };
});
