/* Mudar uma construção de lugar com tudo o que ela tem dentro: chão, paredes, móveis, escadas, fichas e os outros andares.
   Vale na mão (arrastar e girar), na cópia e na borracha, no mapa solto e no mundo. O passo do desfazer leva junto o que está fora do mapa da tela. */
(function (M) {
  'use strict';
  const Q = M.POR_Q, PI = Math.PI, LM = 1 << 18, pertoM = d => d - Math.round(d / LM) * LM, volta = x => ((x % LM) + LM) % LM, AR = ['altura', 'chaoA', 'chaoB'], LI = M.LISTAS, meio = w => [(w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2], de = (c, o) => c === 'paredes' ? meio(o) : [o.x, o.y];

  // o que é a construção o: a receita dela, se tiver outros andares, e em(x, y, folga), que diz se um ponto está debaixo do telhado
  function quem(m, o, pac) {
    const q = o && pac && pac.por[o.p]; if (!q || !o.t || !M.tipoDeCasa(m.cenario, q)) return null; const doc = m.mundo, l = [];
    for (const e of m.portais) { if (!e.la || !M.naPeca(q, o, e.x, e.y, .6)) continue; const k = e.id.split('.')[0], d = doc && M.lugarDe(doc, k), p = (doc ? d ? (d.cj ? d.cj.predios : d.ps) : [] : m.cj ? m.cj.predios : []).find(p => p.id === k); if (p && (p.f === 'casa' || p.f === 'taverna')) l.push([p, d]); }
    const [p, d] = l.sort((a, b) => Math.hypot(pertoM(a[0].x - m.ox) - o.x, a[0].y - m.oy - o.y) - Math.hypot(pertoM(b[0].x - m.ox) - o.x, b[0].y - m.oy - o.y))[0] || []; let em, R;
    if (p && p.f === 'taverna') { const c = Math.cos(p.g), s = Math.sin(p.g), w = p.op.W / 2, h = p.op.H / 2, X = pertoM(p.x - m.ox), Y = p.y - m.oy; R = Math.hypot(w, h) + Math.hypot(X - o.x, Y - o.y); em = (x, y, f = 0) => { const dx = x - X, dy = y - Y; return Math.abs(c * dx + s * dy) < w + f && Math.abs(-s * dx + c * dy) < h + f; }; }
    else { const G = M.molde(pac, q, o.e, o.f); if (!G) return null; const c = Math.cos(o.g), s = Math.sin(o.g); R = Math.hypot(G.w, G.h) / 4; const co = M.corpoDa && M.corpoDa(m, o, q); em = (x, y, f = 0) => { const dx = x - o.x, dy = y - o.y; if (co && (M.dentroDe(co.c, c * dx + s * dy, -s * dx + c * dy) || M.daBeira(co.c, c * dx + s * dy, -s * dx + c * dy) < f)) return true; const u = (c * dx + s * dy) * 2 + G.w / 2, v = (-s * dx + c * dy) * 2 + G.h / 2; return G.redonda ? Math.hypot(u - (G.x0 + G.x1) / 2, v - (G.y0 + G.y1) / 2) < Math.min(G.x1 - G.x0, G.y1 - G.y0) / 2 + f * 2 : G.rs.some(z => u > z.x0 - f * 2 && u < z.x1 + f * 2 && v > z.y0 - f * 2 && v < z.y1 + f * 2); }; }
    return { p, d, em, R: Math.ceil(R + 1) };
  }

  // copia para um mapa à parte o que está dentro de em. x, y: em volta de onde; o canto fica em quadrado inteiro, para a mudança reta não borrar nada
  function copia(m, em, x, y, R, fora) {
    const X = Math.floor(x) - R, Y = Math.floor(y) - R, n = 2 * R + 1, T = { x: X + n / 2, y: Y + n / 2, larg: n, alt: n, l: n * Q, a: n * Q, altura: new Float32Array(n * Q * n * Q), chaoA: new Uint8Array(n * Q * n * Q * 4), chaoB: new Uint8Array(n * Q * n * Q * 4) };
    for (let j = 0; j < T.a; j++) { const b = j + Y * Q; if (b < 0 || b >= m.a) continue; for (let i = 0; i < T.l; i++) { const a = i + X * Q; if (a < 0 || a >= m.l || !em((a + .5) / Q, (b + .5) / Q)) continue; const k = b * m.l + a, t = j * T.l + i; if (m.z < 0 && m.altura[k] > .9) continue; T.altura[t] = m.altura[k]; if (m.pele && m.pele[k]) M.peleLe(T)[t] = m.pele[k]; for (let c = 0; c < 4; c++) { T.chaoA[t * 4 + c] = m.chaoA[k * 4 + c]; T.chaoB[t * 4 + c] = m.chaoB[k * 4 + c]; } } }
    for (const c of LI) { const f = c === 'paredes' ? .08 : 0; T[c] = m[c].filter(o => !fora.includes(o) && !(c === 'nomes' && o.pts) && em(...de(c, o), f)); } T.de = new Set(LI.flatMap(c => T[c])); for (const c of LI) T[c] = T[c].map(o => c === 'paredes' ? { ...o, x1: o.x1 - X, x2: o.x2 - X, y1: o.y1 - Y, y2: o.y2 - Y } : { ...o, x: o.x - X, y: o.y - Y }); return T;
  }
  // tira do mapa o que foi copiado; no lugar fica o chão que há em volta
  function tira(m, em, x, y, R, T) {
    for (const c of LI) m[c] = m[c].filter(o => !T.de.has(o)); const x0 = Math.max(0, Math.floor((x - R - 1) * Q)), y0 = Math.max(0, Math.floor((y - R - 1) * Q)), x1 = Math.min(m.l, Math.ceil((x + R + 1) * Q)), y1 = Math.min(m.a, Math.ceil((y + R + 1) * Q)), A = m.chaoA, B = m.chaoB, furo = [], beira = [[], [], []];
    for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { const u = (i + .5) / Q, v = (j + .5) / Q, k = j * m.l + i; if (em(u, v, .2)) furo.push(i, j, k); else if (!((i + j * 2) % 5) && em(u, v, 1.1)) { const q = k * 4, feito = Math.max(A[q + 3], B[q], B[q + 1], B[q + 2]), n = m.z < 0 ? m.altura[k] > .9 ? 0 : 2 : B[q + 3] > 60 ? 2 : feito > 60 ? 1 : 0; beira[n].push(i, j, k); } }
    const n = beira[0].length + beira[1].length + beira[2].length, F = m.z > 0 ? [] : beira[0].length > n * .15 ? beira[0] : beira[0].length + beira[1].length > n * .15 ? beira[0].concat(beira[1]) : n ? [].concat(...beira) : [];
    for (let h = 0; h < furo.length; h += 3) { const i = furo[h], j = furo[h + 1], k = furo[h + 2]; let p = 0, H = 0; const v = [0, 0, 0, 0, 0, 0, 0, 0]; for (let b = 0; b < F.length; b += 3) { const dx = F[b] - i, dy = F[b + 1] - j, d = dx * dx + dy * dy, w = 1 / (d * d), q = F[b + 2] * 4; p += w; H += m.altura[F[b + 2]] * w; for (let c = 0; c < 4; c++) { v[c] += A[q + c] * w; v[c + 4] += B[q + c] * w; } } if (!p) { p = 1; if (m.z < 0) { H = 1.8; v[3] = 180; } else if (!m.z) v[0] = 255; } m.altura[k] = H / p; if (m.pele) m.pele[k] = 0; for (let c = 0; c < 4; c++) { A[k * 4 + c] = Math.round(v[c] / p); B[k * 4 + c] = Math.round(v[c + 4] / p); } }
    return { x0, y0, x1, y1 };
  }

  // onde a construção não pode ficar
  function barra(m, n, C, pac) {
    const { em, R } = quemEm(C, n), outras = m.pecas.filter(c => { const q = pac.por[c.p]; return c !== n && q && q.grupo === 'construcoes' && !q.chato && Math.hypot(c.x - n.x, c.y - n.y) < R + Math.hypot(q.lx, q.ly) * c.e / 2; }); for (let y = n.y - R; y <= n.y + R; y += .4) for (let x = n.x - R; x <= n.x + R; x += .4) { if (!em(x, y)) continue; if (x < .3 || y < .3 || x > m.larg - .3 || y > m.alt - .3) return 'Aí ela sairia do mapa.'; if (!M.aberto(m, x, y)) return 'Esse pedaço ainda não foi aberto.'; if (M.canalEm(m, 'agua', x, y) > .42) return 'Aqui é água.'; if (outras.some(c => M.naPeca(pac.por[c.p], c, x, y, -.35))) return 'Já existe uma construção aí.'; }
    return m.paredes.some(w => em(...meio(w), -.1)) ? 'Aí já tem parede.' : '';
  }
  // o mesmo contorno, com a peça noutro lugar
  const quemEm = (C, n) => { const g = n.g - C.o.g, c = Math.cos(g), s = Math.sin(g); return { R: C.R, em: (x, y, f) => { const dx = x - n.x, dy = y - n.y; return C.em(C.o.x + c * dx + s * dy, C.o.y - s * dx + c * dy, f); } }; };

  // levanta a construção do chão. o: a peça; o que ela tem dentro sai do mapa e espera em C
  function pega(app, o) { const m = app.mapa, pac = app.pac, q = quem(m, o, pac); if (!q) return null; if (q.d && !q.d.cj && q.d.andares.length) { M.acordaLugar(m.mundo, q.d); return { dorme: true }; } const T = copia(m, q.em, o.x, o.y, q.R, [o]); return { ...q, m, o, T, faixa: tira(m, q.em, o.x, o.y, q.R, T) }; }
  const marca = (app, r) => { app.H.marca(r); app.mo.suja(r); };

  /* Os outros andares e a receita. n: a peça no lugar novo, ou nada se ela foi apagada; id: nome da receita, quando é uma cópia; novo: fazer os andares de novo, porque a casa mudou de tamanho.
     Faz e devolve a função que desfaz e refaz. */
  function andares(app, C, n, id, novo) {
    const { m, o, p, d } = C, pac = app.pac, desce = []; if (!p) return { desce }; const doc = m.mundo, g = n ? n.g - o.g : 0, c = Math.cos(g), s = Math.sin(g), vai = (x, y) => [n.x + c * (x - o.x) - s * (y - o.y), n.y + s * (x - o.x) + c * (y - o.y)]; let p2 = null;
    if (n) { const [x, y] = vai(pertoM(p.x - m.ox), p.y - m.oy); p2 = { ...p, x: p.x + x - pertoM(p.x - m.ox), y: y + m.oy, g: (p.g + g) % (2 * PI), id: id || p.id, ja: p.ja.slice() }; if (novo) { const r = M.receitaCasa(m, n, pac); Object.assign(p2, { l: r.l, a: r.a, op: r.op, nomes: r.nomes, ja: [p.b] }); } }
    const reto = Math.abs(g) < 1e-6 && Math.abs(n ? (n.x - o.x) % 1 : 0) < 1e-6 && Math.abs(n ? (n.y - o.y) % 1 : 0) < 1e-6;
    if (!doc) {
      const cj = m.cj, foto = () => ({ andares: { ...cj.andares }, predios: cj.predios.map(q => ({ ...q })) }), antes = foto(), A = { ...cj.andares };
      for (const z of p.ja) { const N = cj.andares[z]; if (z === p.b || !N) continue; const dx = m.ox - N.ox, dy = m.oy - N.oy, em = (x, y, f) => C.em(x - dx, y - dy, f), T = copia(N, em, o.x + dx, o.y + dy, C.R, []); let K = N; const abre = () => { if (K === N) { K = { ...N }; for (const a of AR) K[a] = N[a].slice(); K.pele = N.pele && N.pele.slice(); for (const a of LI) K[a] = N[a].slice(); } };
        if (!id) { abre(); tira(K, em, o.x + dx, o.y + dy, C.R, T); } if (id || novo || !n) { if (!id) desce.push(...T.seres.map(e => ({ ...e, x: e.x + T.x - T.larg / 2 - dx, y: e.y + T.y - T.alt / 2 - dy }))); T.seres = []; } if (id) troca(T, p.id, id);
        if (n && !novo) { abre(); const [x, y] = vai(T.x - dx, T.y - dy); K = cabe(K, M.caixaPredio(p2)); M.carimba(K, T, x + m.ox - K.ox, y + m.oy - K.oy, g); }
        // andar que só existia por causa dela vai junto
        const vazio = !n && LI.every(a => !K[a].length) && !K.chaoB.some(v => v > 20) && (z > 0 || !K.altura.some(v => v < .9)); if (vazio) delete A[z]; else { A[z] = K; K.cj = cj; } }
      cj.andares = A; cj.predios = cj.predios.flatMap(q => q !== p ? [q] : id ? [p, p2] : p2 ? [p2] : []); if (p2 && !Object.keys(p2.nomes).length) cj.predios = cj.predios.filter(q => q !== p2); const depois = foto(); return { desce, mais: k => { const F = k ? depois : antes; cj.andares = { ...F.andares }; cj.predios = F.predios.map(q => ({ ...q })); for (const q of Object.values(cj.andares)) q.cj = cj; } };
    }
    // no mundo cada lugar tem os andares só dele: os que ninguém mexeu renascem da receita, os outros vão inteiros
    const foto = d => ({ x: d.x, y: d.y, ps: d.ps.map(q => ({ ...q })), andares: d.andares, cj: d.cj, vivos: d.cj && { ...d.cj.andares }, predios: d.cj && d.cj.predios.map(q => ({ ...q })) }), poe = (d, F) => { Object.assign(d, { x: F.x, y: F.y, ps: F.ps.map(q => ({ ...q })), andares: F.andares, cj: F.cj }); if (d.cj) { d.cj.andares = { ...F.vivos }; d.cj.predios = F.predios.map(q => ({ ...q })); } };
    const antes = foto(d), cj = d.cj; if (!n) { if (cj) for (const N of Object.values(cj.andares)) desce.push(...N.seres.map(e => ({ ...e, x: e.x + pertoM(N.ox - m.ox), y: e.y + N.oy - m.oy }))); doc.dentros = doc.dentros.filter(q => q !== d); return { desce, mais: k => { doc.dentros = doc.dentros.filter(q => q !== d); if (!k) { poe(d, antes); doc.dentros.push(d); } } }; }
    const D = id ? { id, andares: [], cj: null } : d, mudos = cj && !novo ? Object.values(cj.andares).filter(N => !M.andarIntacto(N)) : []; if (novo && cj) for (const N of Object.values(cj.andares)) desce.push(...N.seres.map(e => ({ ...e, x: e.x + pertoM(N.ox - m.ox), y: e.y + N.oy - m.oy })));
    p2.ja = [p.b, ...mudos.map(N => N.z)]; D.x = volta(p2.x); D.y = p2.y; D.ps = [{ ...p2, x: volta(p2.x), ja: p2.ja.slice() }]; D.andares = [];
    if (mudos.length) { const J = { id: D.id, nome: '', andares: {}, predios: [p2], mundo: doc, janela: m }; for (const N of mudos) { let K; if (reto) { const dx = Math.round(n.x - o.x), dy = Math.round(n.y - o.y); K = { ...N, ox: N.ox + dx, oy: N.oy + dy, veu: N.veu && { ...N.veu, x: N.veu.x + dx, y: N.veu.y + dy } }; if (id) for (const a of AR) K[a] = N[a].slice(); K.pele = N.pele && N.pele.slice(); for (const a of LI) K[a] = N[a].map(e => ({ ...e })); }
      else { const X = pertoM(N.ox - m.ox), Y = N.oy - m.oy, R = Math.ceil(Math.max(N.larg, N.alt) / 2) + 1, T = copia(N, () => true, N.larg / 2, N.alt / 2, R, []), k = M.quadroDe(J), [x, y] = vai(T.x + X, T.y + Y); const w = Math.abs(c) * N.larg / 2 + Math.abs(s) * N.alt / 2, h = Math.abs(s) * N.larg / 2 + Math.abs(c) * N.alt / 2, x0 = Math.min(k.ox, Math.floor(x + m.ox - w)), y0 = Math.min(k.oy, Math.floor(y + m.oy - h)); K = M.andarVazio(J, N.z, { ...k, ox: x0, oy: y0, larg: Math.max(k.ox + k.larg, Math.ceil(x + m.ox + w)) - x0, alt: Math.max(k.oy + k.alt, Math.ceil(y + m.oy + h)) - y0 }); /* girada, a névoa do mestre fecha de novo: melhor cobrir do que mostrar o que ninguém viu */ Object.assign(K, { andar: N.andar, luz: N.luz, tipo: N.tipo, veu: N.veu && { ...N.veu, a: 0, x: K.ox, y: K.oy, q: {} } }); if (N.z > 0 && !T.chaoB.some(v => v)) K.altura.fill(0); M.carimba(K, T, x + m.ox - K.ox, y + m.oy - K.oy, g); }
      if (id) { K.seres = []; troca(K, p.id, id); } K.cj = J; K.berco = K.guardado = null; J.andares[N.z] = K; } D.cj = J; } else D.cj = null;
    if (id) doc.dentros.push(D); const depois = foto(D); return { desce, mais: id ? k => { doc.dentros = doc.dentros.filter(q => q !== D); if (k) { poe(D, depois); doc.dentros.push(D); } } : k => poe(d, k ? depois : antes) };
  }
  // o andar cresce se a casa foi parar fora dele
  function cabe(K, c) { const e = Math.max(0, K.ox - c.x0), ci = Math.max(0, K.oy - c.y0), d = Math.max(0, c.x1 - K.ox - K.larg), b = Math.max(0, c.y1 - K.oy - K.alt); if (!(e + ci + d + b)) return K; const N = M.cresce(K, e, ci, d, b); N.z = K.z; N.andar = K.andar; if (K.z > 0) N.masc = null; else { N.masc.fill(255); for (let j = 0, k = 0; j < N.a; j++) for (let i = 0; i < N.l; i++, k++) if (i < e * Q || j < ci * Q || i >= N.l - d * Q || j >= N.a - b * Q) { N.altura[k] = 1.8; N.chaoA[k * 4 + 3] = 180; } } return N; }
  // na cópia, escadas e portais ganham nome novo; o que levava para fora dela fica solto
  function troca(T, a, b) { const nm = new Map(); for (const o of T.portais) nm.set(o.id, o.id.startsWith(a + '.') ? b + o.id.slice(a.length) : M.novoId('p')); T.portais = T.portais.map(o => ({ ...o, id: nm.get(o.id), par: !o.par ? o.par : o.par.startsWith(a + '.') ? b + o.par.slice(a.length) : nm.get(o.par) || null })); for (const o of T.seres) o.id = M.novoId('s'); }

  // põe a construção em n. Devolve o recado, se não der
  function larga(app, C, n, id) {
    const { m, o, T, p } = C, pac = app.pac, novo = n.e !== o.e || n.f !== o.f, g = n.g - o.g, c = Math.cos(g), s = Math.sin(g); let D = C;
    if (novo) { if (p && p.f !== 'casa' || !M.receitaCasa(m, n, pac)) return 'Com esse interior ela não muda de tamanho.'; D = { ...quem(m, { ...n, t: 1 }, pac), o: n }; }
    const nao = barra(m, n, D, pac); if (nao) return nao; const A = andares(app, C, n, id, novo), { em } = quemEm(D, n); let F;
    m.pecas = m.pecas.filter(e => { const q = pac.por[e.p]; return e === n || !q || q.grupo !== 'natureza' || !em(e.x, e.y, .3); });
    if (novo) { const r = M.receitaCasa(m, n, pac); if (p) Object.assign(r, { id: p.id, s: p.s }); else Object.assign(r, { nomes: {}, op: { ...r.op, k: 1, sb: 0 } }); F = M.carimba(m, M.PREDIOS.casa.faz(r, 0, pac), n.x, n.y, n.g); m.seres.push(...T.seres.map(e => ({ ...e, x: e.x + T.x - T.larg / 2, y: e.y + T.y - T.alt / 2 }))); }
    else { if (id) { T.seres = []; troca(T, p ? p.id : '-', id); } F = M.carimba(m, T, n.x + c * (T.x - o.x) - s * (T.y - o.y), n.y + s * (T.x - o.x) + c * (T.y - o.y), g); }
    m.seres.push(...A.desce); marca(app, F); if (A.mais) app.H.junta(A.mais); return '';
  }

  // ---------- para a tela. Tudo aqui acontece com o passo do desfazer já aberto
  // na mão: a peça vai de telhado posto, mesmo que estivesse aberta. fim(peça) assenta e devolve a que ficou
  M.pegaCasa = (app, o) => {
    const m = app.mapa, C = pega(app, o); if (!C) return null; const troca1 = (a, b) => { const i = m.pecas.indexOf(a); if (i >= 0) m.pecas[i] = b; app.mo.sujaPecas(); return b; }; if (C.dorme) return { o, fim: () => { app.H.cancela(); app.mo.sujaPecas(); app.recado('Só um instante: os andares ainda estão acordando.'); return o; } };
    marca(app, C.faixa); return { o: troca1(o, { ...o, t: 2 }), fim(a) { if (a.x === o.x && a.y === o.y && a.g === o.g && a.e === o.e && a.f === o.f) { app.H.cancela(); app.mo.suja(C.faixa); app.mo.sujaPecas(); return o; } const n = troca1(a, { ...a, t: o.t }), nao = larga(app, C, n); if (nao) { app.H.cancela(); app.mo.suja(null); app.mo.sujaPecas(); app.recado(nao + ' A construção voltou para onde estava.'); return o; } if (m.mundo) M.marcaTeto(m, n); app.mo.sujaPecas(); return n; } };
  };
  // cópia ao lado, no primeiro lugar que couber. Devolve a peça nova, nulo se não é construção com interior ou falso se não coube
  M.copiaCasa = (app, o) => {
    const m = app.mapa, q = quem(m, o, app.pac); if (!q) return null; if (q.d && !q.d.cj && q.d.andares.length) { M.acordaLugar(m.mundo, q.d); app.recado('Só um instante: os andares ainda estão acordando.'); return false; } const C = { ...q, m, o }, L = []; for (let r = 2; r < q.R * 2 + 10; r++) for (let i = 0; i < 16; i++) L.push([Math.round(Math.cos(i * PI / 8) * r), Math.round(Math.sin(i * PI / 8) * r)]);
    for (const [x, y] of L) { const n = { ...o, x: o.x + x, y: o.y + y }; if (barra(m, n, C, app.pac)) continue; C.T = copia(m, q.em, o.x, o.y, q.R, [o]); m.pecas.push(n); if (larga(app, C, n, 'h' + M.novoId(''))) break; if (m.mundo) M.marcaTeto(m, n); app.mo.sujaPecas(); return n; } app.recado('Não há lugar livre aqui perto para a cópia.'); return false;
  };
  // leva embora a construção inteira. Quem estava dentro fica, no chão
  M.apagaCasa = (app, o) => { const m = app.mapa, C = pega(app, o); if (!C) return false; if (C.dorme) { app.recado('Só um instante: os andares ainda estão acordando.'); return true; } const { T } = C, A = andares(app, C, null); m.pecas = m.pecas.filter(e => e !== o); m.seres = m.seres.concat(T.seres.map(e => ({ ...e, x: e.x + T.x - T.larg / 2, y: e.y + T.y - T.alt / 2 })), A.desce); marca(app, C.faixa); if (A.mais) app.H.junta(A.mais); app.mo.sujaPecas(); return true; };
  // a borracha passou aqui: construção com interior sai inteira
  M.varreCasas = (app, x, y, r) => { for (const o of app.mapa.pecas.slice()) { const q = app.pac && o.t === 2 && app.pac.por[o.p]; if (q && (Math.hypot(o.x - x, o.y - y) <= r + Math.min(q.lx, q.ly) * o.e * .28 || M.naPeca(q, o, x, y))) M.apagaCasa(app, o); } };
})(window.M);
