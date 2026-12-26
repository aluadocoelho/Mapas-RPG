// o sorteio do projeto, copiado de js/base.js para a bancada
(function (M) {
  M.lim = (x, a, b) => Math.max(a, Math.min(b, x));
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
})(window.M = window.M || {});
