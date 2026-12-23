/* Base: sorteio com semente, ruído e utilidades. Tudo vive em window.M. */
// M.parte guarda cada módulo de geração, para o trabalhador poder carregar os mesmos (js/obreiro.js)
// Safari antigo não tem OffscreenCanvas: na página, um canvas comum faz o mesmo papel
if (typeof OffscreenCanvas === 'undefined' && typeof document !== 'undefined') window.OffscreenCanvas = function (l, a) { const c = document.createElement('canvas'); c.width = l; c.height = a; return c; };
window.M = { fontes: [], parte: f => { M.fontes.push(f); f(M); } };
M.parte(function (M) {
  'use strict';
  M.POR_Q = 12;                      // amostras de dados por quadrado do mapa
  M.lim = (v, a, b) => v < a ? a : v > b ? b : v;
  M.mis = (a, b, t) => a + (b - a) * t;
  M.sua = (a, b, v) => { const t = M.lim((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  M.hex = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255);

  // texto ou número vira semente de 32 bits
  M.semente = s => { s = String(s); let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; };
  M.Sorte = function (s) {
    let a = (typeof s === 'number' ? s : M.semente(s)) >>> 0;
    const f = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
    f.entre = (x, y) => x + (y - x) * f();
    f.int = (x, y) => Math.floor(x + (y - x + 1) * f());
    f.um = l => l[Math.floor(f() * l.length)];
    f.chance = p => f() < p;
    f.sino = () => (f() + f() + f()) / 1.5 - 1;
    f.mistura = l => { for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(f() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; } return l; };
    return f;
  };

  // ruído de gradiente 2D, de -1 a 1
  M.Ruido = function (s) {
    const r = M.Sorte(s), P = new Uint8Array(512), gx = new Float32Array(256), gy = new Float32Array(256);
    const p = r.mistura([...Array(256).keys()]);
    for (let i = 0; i < 512; i++) P[i] = p[i & 255];
    for (let i = 0; i < 256; i++) { const a = r() * 6.28318; gx[i] = Math.cos(a); gy[i] = Math.sin(a); }
    const n = (x, y) => {
      const ix = Math.floor(x), iy = Math.floor(y), fx = x - ix, fy = y - iy, X = ix & 255, Y = iy & 255;
      const u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
      const a = P[P[X] + Y], b = P[P[X + 1 & 255] + Y], c = P[P[X] + (Y + 1 & 255)], d = P[P[X + 1 & 255] + (Y + 1 & 255)];
      const k = gx[a] * fx + gy[a] * fy, l = gx[b] * (fx - 1) + gy[b] * fy, m = gx[c] * fx + gy[c] * (fy - 1), o = gx[d] * (fx - 1) + gy[d] * (fy - 1);
      return 1.41 * ((k + (l - k) * u) * (1 - v) + (m + (o - m) * u) * v);
    };
    n.fbm = (x, y, oit = 4, g = .5) => { let o = 0, a = 1, t = 0; for (let i = 0; i < oit; i++) { o += a * n(x, y); t += a; a *= g; x = x * 2 + 17.3; y = y * 2 + 9.1; } return o / t; };
    n.crista = (x, y, oit = 4) => { let o = 0, a = 1, t = 0; for (let i = 0; i < oit; i++) { const q = 1 - Math.abs(n(x, y)); o += a * q * q; t += a; a *= .5; x = x * 2 + 31.7; y = y * 2 + 11.9; } return o / t; };
    return n;
  };
  M.distSeg = (px, py, a, b, c, d) => { const x = c - a, y = d - b, q = x * x + y * y, t = q ? M.lim(((px - a) * x + (py - b) * y) / q, 0, 1) : 0; return Math.hypot(px - a - x * t, py - b - y * t); };
  // o menor retângulo que cobre todos
  M.junta = l => l.reduce((a, r) => ({ x0: Math.min(a.x0, r.x0), y0: Math.min(a.y0, r.y0), x1: Math.max(a.x1, r.x1), y1: Math.max(a.y1, r.y1) }));
});
