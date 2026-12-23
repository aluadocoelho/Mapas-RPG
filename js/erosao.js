/* Sem placa de vídeo, a rede que esculpe o relevo roda no processador, em trabalhadores, cada um com uma quadra.
   A conta é a mesma dos sombreadores (neural/erosao.rs) e sai dezenas de vezes mais rápido do que a placa imitada pelo navegador.
   Se algo faltar (navegador antigo, trabalhador barrado), viva() responde não e o motor segue pelo caminho da placa. */
(function (M) {
  'use strict';
  const MG = 24, GUARDA = 160;
  const oficio = () => { let w = null; onmessage = async e => { const { n, b, p, h, a } = e.data; if (b) { try { w = (await WebAssembly.instantiate(b)).instance.exports; const k = w.pesos(p.length); new Float32Array(w.memory.buffer, k, p.length).set(p); postMessage({ pronto: true }); } catch (x) { postMessage({ x: String(x) }); } return; } try { const k = w.altura(h.length); new Float32Array(w.memory.buffer, k, h.length).set(h); const s = w.erosao(...a), l = (a[4] - a[2]) * (a[5] - a[3]), r = new Float32Array(w.memory.buffer, s, l).slice(); postMessage({ n, r }, [r.buffer]); } catch (x) { postMessage({ n, x: String(x) }); } }; };
  let bando = null, morto = false; const feito = new Map(), corre = new Map();
  const morre = q => { if (!morto) console.warn('Rede no processador parada: ' + q); morto = true; (bando || []).forEach(o => o.w.terminate()); bando = []; feito.clear(); corre.clear(); };
  function abre() {
    bando = []; try {
      const bin = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), b = bin(M.EROSAO_WASM), q = new Int16Array(bin(M.PESOS_EROSAO.b).buffer), p = new Float32Array(q.length); let o = 0; for (const [l, c, e] of M.PESOS_EROSAO.f) for (let i = 0; i < l * c; i++) { p[o] = q[o] * e; o++; }
      const u = URL.createObjectURL(new Blob([`(${oficio})()`], { type: 'text/javascript' })), n = Math.max(1, Math.min(6, (navigator.hardwareConcurrency || 4) >> 1));
      for (let i = 0; i < n; i++) { const t = { w: new Worker(u), livre: false }; t.w.onerror = e => morre(e.message); t.w.onmessage = ({ data: d }) => { if (d.x) return morre(d.x); t.livre = true; if (d.pronto) return; const c = corre.get(d.n); corre.delete(d.n); if (!c) return; feito.set(d.n, { r: d.r, soma: c }); if (feito.size > GUARDA) feito.delete(feito.keys().next().value); }; t.w.postMessage({ b, p }); bando.push(t); }
    } catch (e) { morre(e); }
  }
  // a folha de alturas que a quadra r (em pontos do mapa) enxerga, e uma soma para saber se ela mudou
  function folha(H, L, A, r) { const x0 = Math.max(0, r.x0 - MG), y0 = Math.max(0, r.y0 - MG), x1 = Math.min(L, r.x1 + MG), y1 = Math.min(A, r.y1 + MG), l = x1 - x0, h = new Float32Array(l * (y1 - y0)); for (let y = y0; y < y1; y++) h.set(H.subarray(y * L + x0, y * L + x1), (y - y0) * l); const u = new Uint32Array(h.buffer); let s = l; for (let i = 0; i < u.length; i++) s = (Math.imul(s, 31) + u[i]) | 0; return { h, x0, y0, l, a: y1 - y0, soma: `${s}.${x0 - r.x0}.${y0 - r.y0}` }; }
  M.Erosao = {
    viva: () => { if (!bando && !morto) { if (M.EROSAO_WASM && M.PESOS_EROSAO && self.Worker && self.WebAssembly) abre(); else morto = true; } return !morto; },
    vaga: () => bando.some(t => t.livre), corre: k => corre.has(k), tem: k => feito.has(k), larga: k => feito.delete(k), quantos: () => bando ? bando.length : 0,
    // m: { altura, l, a }, r: a quadra, o: posição do canto do mapa no mundo, em pontos
    pede(k, m, r, o, sem) { const t = bando.find(t => t.livre); if (!t) return false; const f = folha(m.altura, m.l, m.a, r); t.livre = false; corre.set(k, f.soma); t.w.postMessage({ n: k, h: f.h, a: [f.l, f.a, r.x0 - f.x0, r.y0 - f.y0, r.x1 - f.x0, r.y1 - f.y0, o[0] + f.x0, o[1] + f.y0, sem] }, [f.h.buffer]); return true; },
    // o resultado, se ainda vale para o relevo de agora
    pega(k, m, r) { const f = feito.get(k); if (!f) return null; if (folha(m.altura, m.l, m.a, r).soma !== f.soma) { feito.delete(k); return null; } return f.r; }
  };
})(window.M);
