/* Onde se pisa acima do chão: plataforma, passarela, ponte, muralha e o castelo visto por fora.
   O mapa guarda só a altura do terreno; construção é peça por cima dele. Aqui cada peça em que dá para andar diz a forma e a altura do piso,
   e as fichas (js/seres.js) perguntam se há um piso naquele ponto. Uma ficha que está em cima leva al: 1; a altura sai sempre daqui, nada mais é guardado. */
(function (M) {
  'use strict';
  const PASSO = 1.2, CASA = 4, G = .25; // até quanto se sobe andando; casa do índice; passo da grade do castelo
  /* medidas em quadrados, com a peça no tamanho 1, tiradas das malhas: r, piso redondo; ou u e v, meia largura e meio comprimento.
     z: altura do piso. ponta: altura nas duas pontas do comprimento, para ponte arqueada. rampa: altura de um lado e do outro */
  const F = {
    deque: { r: 2.95, z: .17, n: 'a plataforma' }, deque_menor: { r: 1.95, z: .19, n: 'a plataforma' }, terreiro: { r: 3.4, z: .18, n: 'a plataforma' },
    passarela: { u: .66, v: 1.02, z: .12, n: 'a passarela' }, passarela_viva: { u: .72, v: 1.07, z: .17, n: 'a passarela' },
    ponte: { u: .98, v: 2.5, z: .46, ponta: .3, n: 'a ponte' }, ponte_pedra: { u: 1.4, v: 2.02, z: .47, n: 'a ponte' }, ponte_partida: { u: 1, v: 2.5, z: .66, n: 'a ponte' },
    pier: { u: 1, v: 1.5, z: .33, n: 'o cais' }, palco: { u: 1.6, v: 1.25, z: .59, n: 'o palco' }, escadaria: { u: 1.4, v: 1.95, rampa: [1.6, 0], n: 'a escadaria' },
    muralha: { u: 2, v: .55, z: 2, n: 'a muralha' }, muralha_torre: { r: 1.1, z: 2.45, n: 'a torre da muralha' }
  }, DO_CEN = { cyberpunk: { ponte: { u: 1.5, v: 2.5, z: .32, n: 'a ponte' } }, moderno: { ponte: { u: 1.5, v: 2.5, z: .32, n: 'a ponte' } }, sombrios: { passarela: { u: .66, v: 1.5, z: .47, n: 'a passarela' } } };
  const forma = (id, fam, cen, som) => (som && DO_CEN.sombrios[fam]) || (DO_CEN[cen] && DO_CEN[cen][fam]) || F[id] || F[fam] || F[id.replace(/_\d+$/, '')] || null;
  M.pisoDaPeca = forma;

  // o alto de um castelo fechado, visto de cima: uma grade tirada da malha dele, feita na primeira vez que alguém pergunta
  const altos = new WeakMap(), grade = (r, p) => {
    let g = altos.get(r); if (g) return g; const w = Math.ceil(p.l / G), h = Math.ceil(p.a / G), H = new Float32Array(w * h).fill(-99), V = r.V; g = { w, h, H }; altos.set(r, g);
    for (let t = 0; t < V.length; t += 30) {
      if (V[t + 5] < .3) continue; const X = [0, 1, 2].map(i => (V[t + i * 10] + p.l / 2) / G - .5), Y = [0, 1, 2].map(i => (V[t + i * 10 + 1] + p.a / 2) / G - .5), Z = [V[t + 2], V[t + 12], V[t + 22]], D = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2]); if (Math.abs(D) < 1e-7) continue;
      const i0 = Math.max(0, Math.ceil(Math.min(...X))), i1 = Math.min(w - 1, Math.floor(Math.max(...X))), j0 = Math.max(0, Math.ceil(Math.min(...Y))), j1 = Math.min(h - 1, Math.floor(Math.max(...Y)));
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const a = ((Y[1] - Y[2]) * (i - X[2]) + (X[2] - X[1]) * (j - Y[2])) / D, b = ((Y[2] - Y[0]) * (i - X[2]) + (X[0] - X[2]) * (j - Y[2])) / D, c = 1 - a - b; if (a < -.001 || b < -.001 || c < -.001) continue; const z = a * Z[0] + b * Z[1] + c * Z[2], k = j * w + i; if (z > H[k]) H[k] = z; }
    }
    return g;
  };

  M.Pisos = app => {
    let ind = null; const eu = { suja() { ind = null; } }, mega = () => { const m = app.mapa, C = app.megalopole && app.megalopole.Ca; return C && C.pista && m && (m.semfim || m.tipo === 'megalopole') ? C : null; };
    // altura do terreno, com a mesma conta da vista inclinada quando ela está de pé
    const terra = eu.terra = (x, y) => { const m = app.mapa, Vi = app.Vi; x = M.lim(x, 0, m.larg); y = M.lim(y, 0, m.alt); if (Vi.on()) return Vi.motor.chao(x, y); const Q = M.POR_Q, h = m.altura[Math.min(m.a - 1, y * Q | 0) * m.l + Math.min(m.l - 1, x * Q | 0)] || 0; return M.chaoTerreno ? M.chaoTerreno(m, x, y, h) : h; };
    // as peças em que se pisa, por casa de 4 quadrados. Refeito quando o mapa muda
    const indice = () => {
      const m = app.mapa, P = app.mo.pecas(); if (ind && ind.de === m.pecas && ind.n === m.pecas.length && ind.P === P) return ind; ind = { de: m.pecas, n: m.pecas.length, P, l: [], q: new Map(), casas: [] }; if (!P || m.tipo === 'reino') return ind;
      for (const o of m.pecas) { const q = P.por[o.p]; if (q && M.tipoDeCasa(m.cenario, q)) ind.casas.push([o, q, Math.hypot(q.lx, q.ly) * (o.e || 1) / 2]); const f = q && forma(o.p, q.familia, m.cenario, q.img && !q.ter); if (!f) continue; const e = o.e || 1, k = { o, f, e, ez: q.grupo === 'construcoes' && e > 1.2 ? .8 : e, c: Math.cos(o.g || 0), s: Math.sin(o.g || 0), R: (f.r || Math.hypot(f.u, f.v)) * e }; ind.l.push(k);
        for (let j = Math.floor((o.y - k.R) / CASA); j * CASA <= o.y + k.R; j++) for (let i = Math.floor((o.x - k.R) / CASA); i * CASA <= o.x + k.R; i++) { const h = j * 4096 + i; if (!ind.q.has(h)) ind.q.set(h, []); ind.q.get(h).push(k); } }
      return ind;
    };
    // na cidade das copas as casas se recolhem: o piso continua lá, mas ninguém o vê
    const vista = o => { const c = Math.floor((o.g || 0) / 6.2831853); return c === 1 || c >= 5 ? 1 - (M.alturaCopa ? M.alturaCopa[1] : 0) : 1; };
    const na = (k, x, y) => { const dx = x - k.o.x, dy = y - k.o.y; if (dx * dx + dy * dy > k.R * k.R) return null; if (k.f.r) return 0; const u = (k.c * dx + k.s * dy) / k.e, v = (-k.s * dx + k.c * dy) / k.e; return Math.abs(u) <= k.f.u && Math.abs(v) <= k.f.v + .06 ? v / k.f.v : null; };
    const altura = (k, v) => { const f = k.f; return terra(k.o.x, k.o.y) + (k.o.z || 0) + (f.rampa ? M.mis(f.rampa[0], f.rampa[1], M.lim((v + .4) / 1.4, 0, 1)) : f.ponta ? M.mis(f.z, f.ponta, v * v) : f.z) * k.ez; };
    const doCastelo = (o, x, y) => { const u0 = x - o.p.x, v0 = y - o.p.y, u = o.c * u0 + o.s * v0 + o.p.l / 2, v = -o.s * u0 + o.c * v0 + o.p.a / 2; if (u < 0 || v < 0 || u >= o.p.l || v >= o.p.a) return null; const g = grade(o.r, o.p), z = g.H[Math.min(g.h - 1, v / G | 0) * g.w + Math.min(g.w - 1, u / G | 0)]; return z > .6 ? o.z + z : null; };

    /* O piso mais alto neste ponto: { z, a, n }. z: altura na mesma conta do terreno. a: quanto ele aparece agora, de 0 a 1. n: o nome, com artigo. Nada, se ali só há chão */
    eu.em = (x, y) => {
      const m = app.mapa; if (!m) return null; const C = mega(); let me = C ? C.pista(x, y) : null; if (me) me = { ...me, n: 'a pista', pista: 1 };
      for (const k of indice().q.get(Math.floor(y / CASA) * 4096 + Math.floor(x / CASA)) || []) { const v = na(k, x, y); if (v === null) continue; const z = altura(k, v); if (!me || z > me.z) me = { z, a: vista(k.o), n: k.f.n }; }
      for (const o of M.fora && !m.z ? M.fora.lista(m) : []) { const z = doCastelo(o, x, y); if (z !== null && (!me || z > me.z)) me = { z, a: 1, n: 'o castelo' }; }
      return me && me.z > terra(x, y) + .02 ? me : null;
    };
    // o que o olho encontra primeiro na vista inclinada: { x, y, al }. Nada quando é o chão mesmo
    eu.noRaio = (cx, cy) => {
      const [o, d] = app.Vi.raio(cx, cy); if (d[2] > -.02) return null; let me = null; const C = mega(), p = C && C.pistaNoRaio([o, d]); if (p) me = { x: p.x, y: p.y, al: 1, t: p.t };
      for (const k of indice().l) { if (vista(k.o) < .5) continue; const z0 = altura(k, 0); let t = (z0 - o[2]) / d[2], x = o[0] + d[0] * t, y = o[1] + d[1] * t, v = na(k, x, y); if (v === null) continue; if (k.f.ponta || k.f.rampa) { t = (altura(k, v) - o[2]) / d[2]; x = o[0] + d[0] * t; y = o[1] + d[1] * t; if (na(k, x, y) === null) continue; } if (t > 0 && (!me || t < me.t)) me = { x, y, al: 1, t }; }
      const c = M.fora && !app.mapa.z && M.fora.raio(app.mapa, o, d); if (c && (!me || c.t < me.t)) { // no alto do castelo sobe; na parede, fica ao pé dela
        let fora = null; for (let t = c.t - .3, n = 0; n < 900; n++, t += .1) { const x = o[0] + d[0] * t, y = o[1] + d[1] * t, z = o[2] + d[2] * t, h = doCastelo(c.o, x, y); if (h !== null && z <= h + .05) { if (h - z < .7) me = { x, y, al: 1, t }; else if (fora) me = { ...fora, al: 0, t }; break; } if (h === null) fora = { x, y }; if (z < terra(x, y)) break; }
      }
      if (me) { const q = app.paraMapa(cx, cy); if (q && Math.abs(d[0]) + Math.abs(d[1]) > .05) { const t = Math.abs(d[0]) > Math.abs(d[1]) ? (q.x - o[0]) / d[0] : (q.y - o[1]) / d[1]; if (t < me.t - .4 && !eu.em(q.x, q.y)) return null; } } // um morro na frente
      return me;
    };
    // o ponto de piso mais perto de (x, y) na altura z, a menos de r e longe de onde a ficha já está
    eu.perto = (x, y, z, r, de) => { let me = null, md = 1e9; for (let a = 0; a < 16; a++) for (const q of [.25, .5, .75, 1]) { const X = x + Math.cos(a * .3927) * q * r, Y = y + Math.sin(a * .3927) * q * r; if (q * r >= md || de && Math.hypot(X - de.x, Y - de.y) < .45) continue; const p = eu.em(X, Y); if (p && Math.abs(p.z - z) <= PASSO) { me = { x: X, y: Y }; md = q * r; } } return me; };
    /* Onde a ficha pousa de verdade. e: o centro que a grade escolheu; p: onde a mão largou. No alto a grade cede:
       se o centro da casa caiu fora da passarela, a ficha fica no ponto do piso mais perto dele */
    eu.assenta = (e, p, al) => { if (!al) return { x: e.x, y: e.y, al: 0 }; if (eu.em(e.x, e.y)) return { x: e.x, y: e.y, al: 1 }; for (let k = 1; k <= 8; k++) { const x = M.mis(e.x, p.x, k / 8), y = M.mis(e.y, p.y, k / 8); if (eu.em(x, y)) { const j = Math.min(1, (k + 1) / 8), X = M.mis(e.x, p.x, j), Y = M.mis(e.y, p.y, j); return eu.em(X, Y) ? { x: X, y: Y, al: 1 } : { x, y, al: 1 }; } } return { x: e.x, y: e.y, al: 0 }; };
    /* Um passo pelas setas, de a (com a.al) para e. Degrau baixo sobe e desce sozinho; por baixo de plataforma alta passa reto.
       Na beira do alto a ficha para: { para: 1 } */
    eu.passo = (a, e) => {
      const p = eu.em(a.x, a.y), z = a.al && p ? p.z : terra(a.x, a.y), q = eu.em(e.x, e.y); if (q && Math.abs(q.z - z) <= PASSO) return { ...e, al: 1 }; if (!a.al || !p) return { ...e, al: 0 }; if (p.pista || q && q.pista) return { ...e, al: q ? 1 : 0 };
      if (Math.abs(terra(e.x, e.y) - z) <= PASSO) return { ...e, al: 0 }; const v = eu.perto(e.x, e.y, z, .85, a); return v ? { ...v, al: 1 } : { x: a.x, y: a.y, al: 1, para: 1 };
    };
    // a casa de telhado fechado que cobre este ponto: quem está ali está do lado de dentro
    eu.casa = (x, y) => { for (const [o, q, R] of indice().casas) if (o.t !== 1 && !o.z && Math.abs(o.x - x) < R && Math.abs(o.y - y) < R && M.naPeca(q, o, x, y)) return o; return null; };
    eu.alto = (x, y) => { const p = eu.em(x, y); return p && p.z - terra(x, y) > PASSO ? p : null; }; // piso com espaço para alguém embaixo
    return eu;
  };
})(window.M);
