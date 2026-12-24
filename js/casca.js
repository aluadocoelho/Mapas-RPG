/* A casa aberta na vista inclinada: com o telhado levantado, o corpo da casa continua lá, cortado na altura da parede. Cor, pedra, viga, janela e
   porta de fora são as da própria casa; por dentro ficam as paredes do mapa (js/dentro-casa.js), rentes a ela.
   Só para interior que nasceu do contorno da casa e ainda está inteiro: se a pessoa derrubou as paredes de fora, a casca sai também. */
M.parte(function (M) {
  'use strict';
  const FOLGA = .1;
  // a casa aberta ainda tem as paredes que nasceram do contorno dela? P: as pontas das paredes do mapa, em casas de meio quadrado
  M.cascaInteira = (o, c, pontas) => { const g = Math.cos(o.g), s = Math.sin(o.g); let n = 0; for (const [a, b] of c) { const x = o.x + g * a - s * b, y = o.y + s * a + g * b; let ha = false; for (let j = -1; j < 2 && !ha; j++) for (let i = -1; i < 2 && !ha; i++) { const L = pontas.get((Math.floor(x * 2) + i) + ',' + (Math.floor(y * 2) + j)); if (L) ha = L.some(p => Math.hypot(p[0] - x, p[1] - y) < .12); } if (ha) n++; } return n >= c.length * .8; };
  // dos triângulos da casa, só os da casca: sai o que é de dentro e o telhado que já começa acima da parede
  M.soCasca = (k, n, pos, tri) => { const c = M.encolhe(k.c, FOLGA), R = []; for (let t = 0; t < n; t++) { const [a, b, d] = tri(t), A = pos(a), B = pos(b), C = pos(d); if (Math.min(A[2], B[2], C[2]) >= k.h - .03) continue; const x = (A[0] + B[0] + C[0]) / 3, y = (A[1] + B[1] + C[1]) / 3; if (M.dentroDe(c, x, y)) continue; R.push(a, b, d); } return R; };
  M.CascaInclinada = ({ gl, prog, fontes, usa, poe, CS, dados, modelos, junta, grupo, soltaGrupo, separado }) => {
    const feitas = new Map(); let L = [], chave = null, pronto = false;
    const corta = (n, novo) => { const [vs, fs] = fontes[n], v = vs.replace('void main(){', () => 'out float vAl; void main(){').replace('gl_Position=', () => 'vAl=vP.z-aJ.y; gl_Position='), f = q => q.replace('void main(){', () => 'in float vAl; uniform float uTalho; void main(){ if(vAl>uTalho) discard;'); prog(novo, v, f(fs)); if (fontes[n + 'S']) prog(novo + 'S', v, f(fontes[n + 'S'][1])); };
    const compila = () => { if (pronto) return; pronto = true; corta('modelo', 'modeloC'); corta('pele', 'peleC'); corta('casa', 'casaC'); };
    const indice = (id, faz) => { let f = feitas.get(id); if (f) return f; const I = faz(); f = { n: I.length, b: gl.createBuffer() }; gl.bindVertexArray(null); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, f.b); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW); feitas.set(id, f); return f; };
    function doModelo(o, q, k) {
      const D = dados(), d = []; junta(d, q, o.x, o.y, o.g, o.e, o.f, false, o.z || 0, o); const h = grupo({ q, d }), p = h.p; if (!p) { soltaGrupo(h); return null; }
      const nome = D.cen + (q.img ? '_' + (q.ter || 'sombrios') : ''), f = indice(nome + ' ' + q.id, () => { const mo = modelos[nome], V = new Uint8Array(p.v * 16), I = new Uint16Array(p.t * 3); gl.bindVertexArray(null); for (const [b, de, pa] of [[mo.vb, p.ov * 16, V], [mo.ib, p.oi * 2, I]]) { gl.bindBuffer(gl.COPY_READ_BUFFER, b); gl.getBufferSubData(gl.COPY_READ_BUFFER, de, pa); } gl.bindBuffer(gl.COPY_READ_BUFFER, null); const X = new Uint16Array(V.buffer), P = i => [0, 1, 2].map(e => X[i * 8 + e] / 4095 * p.tam[e] + p.min[e]); return new Uint16Array(M.soCasca(k, p.t, P, t => [I[t * 3], I[t * 3 + 1], I[t * 3 + 2]])); });
      gl.bindVertexArray(h.v); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, f.b); gl.bindBuffer(gl.ARRAY_BUFFER, h.b); gl.bufferData(gl.ARRAY_BUFFER, h.d, gl.STATIC_DRAW); [[4, 4, 0], [5, 4, 16], [6, 3, 32]].forEach(([i, n, de]) => gl.vertexAttribPointer(i, n, gl.FLOAT, false, 44, de)); gl.bindVertexArray(null); return { t: h.t, h, f, o, solta: () => soltaGrupo(h) };
    }
    function daMalha(o, q, k) {
      const D = dados(), r = M.CASAS.cara(D.m, o, q), j = CS.junta(D.m, [{ o, q, chao: separado(o) }]); let m = null; const malha = () => m = m || M.CASAS.malha(r.chave, r.forma), f = indice('malha ' + r.chave, () => { const { v, i } = malha(), X = new Int16Array(v.buffer, v.byteOffset, v.byteLength >> 1); return new Uint32Array(M.soCasca(k, i.length / 3, a => [X[a * 8] / 1024, X[a * 8 + 1] / 1024, X[a * 8 + 2] / 1024], t => [i[t * 3], i[t * 3 + 1], i[t * 3 + 2]])); });
      if (!f.v) { f.v = gl.createBuffer(); gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, f.v); gl.bufferData(gl.ARRAY_BUFFER, malha().v, gl.STATIC_DRAW); }
      const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, f.v); [[0, 3, gl.SHORT, false, 0], [1, 2, gl.BYTE, true, 6], [2, 2, gl.SHORT, false, 8], [3, 4, gl.UNSIGNED_BYTE, false, 12]].forEach(([i, n, t, nm, de]) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, nm, 16, de); }); gl.bindBuffer(gl.ARRAY_BUFFER, j.b); for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(4 + i); gl.vertexAttribPointer(4 + i, 4, gl.FLOAT, false, 64, i * 16); gl.vertexAttribDivisor(4 + i, 1); } gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, f.b); gl.bindVertexArray(null); return { t: 'casa', f, v, o, solta: () => { gl.deleteVertexArray(v); CS.solta(j); } };
    }
    const eu = { get n() { return L.length; } }, larga = () => { L.forEach(c => c.solta()); L = []; }; eu.solta = () => { larga(); chave = null; };
    // chamada quando peças ou paredes mudam. Devolve se a casca mudou
    eu.monta = tudo => {
      const D = dados(), m = D.m, P = D.P, A = P && M.corpoDa ? m.pecas.filter(o => o.t === 1 && P.por[o.p] && M.tipoDeCasa(m.cenario, P.por[o.p])) : []; if (!A.length) { const ha = L.length > 0; larga(); chave = null; return ha; }
      const ch = [CS.ger, m.ox, m.oy, D.sinal && D.sinal.length, ...A.map(o => [o.p, o.x, o.y, o.g, o.e, o.f ? 1 : 0].join())].join('|') + (D.sinal || ''); if (!tudo && ch === chave) return false; larga(); chave = ch; if (feitas.size > 80) { feitas.forEach(f => { gl.deleteBuffer(f.b); if (f.v) gl.deleteBuffer(f.v); }); feitas.clear(); }
      const pontas = new Map(); for (const w of m.paredes) for (const p of [[w.x1, w.y1], [w.x2, w.y2]]) { const k = Math.floor(p[0] * 2) + ',' + Math.floor(p[1] * 2); if (!pontas.has(k)) pontas.set(k, []); pontas.get(k).push(p); }
      for (const o of A) { const q = P.por[o.p], co = M.corpoDa(m, o, q); if (!co || !M.cascaInteira(o, co.c, pontas)) continue; const k = M.contornoDa(m, o, q), c = M.CASAS.nova(m, o, q) ? daMalha(o, q, k) : doModelo(o, q, k); if (c) L.push(c); } if (L.length) compila(); return true;
    };
    // com e geral: os mesmos valores das casas inteiras (js/inclinado.js)
    eu.desenha = (com, geral, s, alto, casa) => {
      let tri = 0, ult = ''; for (const c of L) { const q = dados().P.por[c.o.p]; if (!com.ve(c.o.x, c.o.y, Math.hypot(q.lx, q.ly) / 2 * c.o.e + 1.5)) continue; const n = c.t === 'pele' && s ? 'modeloC' : c.t + 'C'; if (ult !== n) { ult = n; usa(n + s); poe({ ...geral, uTalho: alto, ...(c.t === 'casa' ? casa : c.t === 'pele' && !s ? CS.uni('dnd') : null) }); }
        if (c.t === 'casa') { gl.bindVertexArray(c.v); gl.drawElementsInstanced(gl.TRIANGLES, c.f.n, gl.UNSIGNED_INT, 0, 1); } else { if (c.t === 'pele' && !s) poe(CS.feicao(q)); poe({ uRe: [q.x, q.y, q.w, q.h], uAltura: q.altura, uComum: 1, uMin: c.h.p.min, uTam: c.h.p.tam, uFinca: c.h.finca }); gl.bindVertexArray(c.h.v); gl.drawElementsInstanced(gl.TRIANGLES, c.f.n, gl.UNSIGNED_SHORT, 0, 1); } tri += c.f.n / 3; } return tri;
    };
    return eu;
  };
});
