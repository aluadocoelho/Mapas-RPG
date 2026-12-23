/* A mesa do mundo: junta o que a semente cria com o que a pessoa mudou.
   O mundo nunca fica inteiro na memória. Só as quadras mexidas (16 x 16 quadrados) são guardadas; o resto nasce de novo igual. */
(function (M) {
  'use strict';
  const Q = M.POR_Q, C4 = M.POR_C, W = 1 << 18, LQ = 16, NQ = W / LQ, NA = LQ * Q, N = NA * NA, NC = LQ * C4, JAN = 64, lim = M.lim, volta = x => ((x % W) + W) % W, perto = d => d - Math.round(d / W) * W;
  M.MUNDO_LADO = W;
  M.novoMundo = o => ({ id: o.id || 'w' + Date.now().toString(36) + (Math.random() * 1e6 | 0).toString(36), cenario: o.cenario, semente: String(o.semente), sem: (M.semente(o.semente) & 0x7fffffff) || 7, nome: o.nome || '', luz: { hora: M.TEMAS[o.cenario].luz.hora, nevoa: 0, chuva: 0 }, cam: null, nomes: [], lugares: [], seres: [], portais: [], dentros: [], vistos: {}, tetos: {}, quadras: new Map(), v: 0, ger: 0, antigas: [] });

  // ---------- compactar: canais separados e só as diferenças, como no arquivo de mapa
  const gzip = async (u8, F) => new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new F('gzip'))).arrayBuffer()), TAM = N * 11 + NC * NC * 4;
  const plano = (v, n, p, o, s, k) => { let a = 0; for (let i = 0; i < n; i++) { const x = v[i * p + o]; s[k + i] = x - a; a = x; } }, desplano = (s, k, n, v, p, o) => { let a = 0; for (let i = 0; i < n; i++) { a = (a + s[k + i]) & 255; v[i * p + o] = a; } };
  async function aperta(d) { const T = new Uint8Array(TAM); let p = 0; for (let i = 0; i < N; i++) { const x = (d.h[i] - p) & 65535; p = d.h[i]; T[i] = x & 255; T[N + i] = x >> 8; } for (let c = 0; c < 4; c++) { plano(d.a, N, 4, c, T, N * (2 + c)); plano(d.b, N, 4, c, T, N * (6 + c)); plano(d.c, NC * NC, 4, c, T, N * 11 + NC * NC * c); } if (d.f) plano(d.f, N, 1, 0, T, N * 10); return gzip(T, CompressionStream); }
  async function solta(g) { const T = await gzip(g, DecompressionStream); if (T.length !== TAM) throw new Error('O arquivo parece incompleto.'); const d = { h: new Int16Array(N), a: new Uint8Array(N * 4), b: new Uint8Array(N * 4), c: new Uint8Array(NC * NC * 4), f: null }; let p = 0; for (let i = 0; i < N; i++) d.h[i] = p = (p + (T[i] | T[N + i] << 8)) << 16 >> 16; for (let c = 0; c < 4; c++) { desplano(T, N * (2 + c), N, d.a, 4, c); desplano(T, N * (6 + c), N, d.b, 4, c); desplano(T, N * 11 + NC * NC * c, NC * NC, d.c, 4, c); } const f = new Uint8Array(N); desplano(T, N * 10, N, f, 1, 0); if (f.some(v => v)) d.f = f; return d; }

  // a quadra pode mudar enquanto é compactada: só vale o resultado da versão atual
  async function fecha(q) { while (!q.gz) { const v = q.viva, g = await aperta(v); if (q.viva === v) q.gz = g; } return q.gz; }

  M.Mesa = function (mo, pede, estilo) {
    const eu = { tempos: { cidade: [], junta: [] }, erros: [] }, FOLGA = 4; let doc = null, pac = null, lugares = [], relogio = 0; const cidades = new Map(), plantas = new Map(), ix = new Map(), ALC = 176; let gr = [];
    eu.abre = (d, l) => { doc = d; pac = mo.pecas(); lugares = l; cidades.clear(); plantas.clear(); ix.clear(); gr = lugares.filter(o => o.g); // cidade que a pessoa já mexeu antes de todas terem castelo continua como estava
      if (!d.ger) { d.ger = 2; const qs = [...d.quadras.keys()].map(k => [(k % NQ) * LQ + 8, Math.floor(k / NQ) * LQ + 8]), ds = d.dentros.filter(e => e.andares.length).map(e => [e.x, e.y]); d.antigas = qs.length || ds.length ? gr.filter(o => qs.concat(ds).some(q => Math.hypot(perto(q[0] - o.x), q[1] - o.y) < 130)).map(o => o.x + '.' + o.y) : []; }
      for (const o of lugares) { if (!o.g && gr.some(c => Math.hypot(perto(c.x - o.x), c.y - o.y) < (c.g > 1 ? 172 : 124))) continue; const R = o.g ? ALC : 32; for (let b = Math.floor((o.y - R) / 128); b <= Math.floor((o.y + R) / 128); b++) for (let a = Math.floor((o.x - R) / 128); a <= Math.floor((o.x + R) / 128); a++) { const c = b * 2048 + (a & 2047), v = ix.get(c) || []; if (!v.includes(o)) v.push(o); ix.set(c, v); } } };
    const raioDe = o => o.tipo === 'taverna' ? 13 : o.tipo === 'castelo' ? 25 : o.k === 1 || o.k === 0 ? 20 : 15;

    const mapaDe = d => M.mapaDe(doc.cenario, d, pac);
    // cidade grande: a planta (js/capitais.js) sai de uma vez e fica guardada; cada janela recorta o seu pedaço
    eu.planta = function (o) {
      if (plantas.has(o)) { const c = plantas.get(o); plantas.delete(o); plantas.set(o, c); return c; }
      const d0 = doc, c = (async () => { const t0 = performance.now(), v = await pede({ t: 'arr', o: { x: o.x, y: o.y, g: o.g, k: o.k } }), r = await M.plantaAos({ cen: d0.cenario, sem: M.semente('cidade' + d0.sem + '.' + o.x + '.' + o.y), g: o.g, raio: v.raio, rios: v.rios, vias: v.vias, pac, ...(d0.antigas.includes(o.x + '.' + o.y) ? { palacio: o.k === 0 || o.g > 1 || o.tipo === 'castelo', aperta: false } : { menor: o.k > 0 }) }, () => doc === d0); (eu.tempos.planta = eu.tempos.planta || []).push(performance.now() - t0); return r; })();
      plantas.set(o, c); if (plantas.size > 3) plantas.delete(plantas.keys().next().value); return c;
    };
    eu.grandePerto = (x, y, r) => { let me = null; for (const o of gr) { const d = Math.hypot(perto(o.x - x), o.y - y); if (d < r) { r = d; me = o; } } return me; };
    // vilas em volta, da mais perto para a mais longe, e o mapa de uma delas
    eu.vila = o => cidade(o); eu.vilasPerto = (x, y, r) => { const l = new Set(); for (let b = Math.floor((y - r) / 128); b <= Math.floor((y + r) / 128); b++) for (let a = Math.floor((x - r) / 128); a <= Math.floor((x + r) / 128); a++) for (const o of ix.get(b * 2048 + (a & 2047)) || []) if (!o.g) l.add(o); const d = o => Math.hypot(perto(o.x - x), o.y - y); return [...l].filter(o => d(o) < r + 32).sort((a, b) => d(a) - d(b)); }; Object.defineProperty(eu, 'pac', { get: () => pac });
    // quem vem descendo na direção de uma cidade já encontra a planta pronta
    eu.antecipa = (x, y) => { const o = pac && eu.grandePerto(x, y, 240); if (o && !plantas.has(o)) eu.planta(o); };
    // uma cidade nasce pelo caminho do "Expandir", no meio do mundo que já existe em volta
    async function cidade(o) {
      if (cidades.has(o)) { const c = cidades.get(o); cidades.delete(o); cidades.set(o, c); return c; }
      const d0 = doc, c = (async () => {
        const X0 = o.x - JAN / 2, Y0 = o.y - JAN / 2; let m = null, gasto = 0, ruim = '';
        // rio e estradas podem apertar o lugar: tenta de novo com mais espaço antes de desistir
        for (const [R, tipo] of [[raioDe(o), o.tipo], [Math.min(25, raioDe(o) * 1.35), o.tipo], [25, o.tipo], [18, 'habitado']]) {
          const d = await pede({ t: 'pedaco', X0, Y0, S: JAN }), t0 = performance.now(), r = await M.obreiro('cidade', pac, d0.cenario, d, { x: o.x, y: o.y, c: o.c }, R, tipo); m = r.m; gasto += performance.now() - t0; if (!r.erro) { ruim = tipo === o.tipo ? '' : ruim; break; } ruim = o.n + ' (' + o.tipo + ', raio ' + R.toFixed(0) + '): ' + r.erro;
        }
        if (ruim) eu.erros.push(ruim); m.X0 = X0; m.Y0 = Y0; eu.tempos.cidade.push(gasto); return m;
      })();
      cidades.set(o, c); if (cidades.size > 7) cidades.delete(cidades.keys().next().value); return c;
    }

    // ---------- quadras mexidas
    const chave = (x, y) => Math.floor(y / LQ) * NQ + (Math.floor(x / LQ) & NQ - 1);
    const vivas = new Set(); async function acorda(t) { const q = t[2]; q.uso = ++relogio; if (!q.viva) { const d = await solta(q.gz); if (!q.viva) q.viva = d; } vivas.add(q); t[3] = q.viva; }
    function poda() { if (vivas.size <= 96) return; for (const q of [...vivas].sort((a, b) => a.uso - b.uso)) { if (vivas.size <= 96) break; if (q.gz) { q.viva = null; vivas.delete(q); } else fecha(q); } }
    // copia um retângulo de quadrados de um mapa para outro
    function cola(m, s, ex, ey, x0, y0, x1, y1) { const n = (x1 - x0) * Q; if (n <= 0) return; for (let j = y0 * Q; j < y1 * Q; j++) { const a = j * m.l + x0 * Q, b = (j - ey * Q) * s.l + (x0 - ex) * Q; m.altura.set(s.altura.subarray(b, b + n), a); m.chaoA.set(s.chaoA.subarray(b * 4, (b + n) * 4), a * 4); m.chaoB.set(s.chaoB.subarray(b * 4, (b + n) * 4), a * 4); if (s.masc) for (let i = 0; i < n; i++) m.masc[(a + i) * 2 + 1] = s.masc[(b + i) * 2 + 1]; } const w = (x1 - x0) * C4; for (let j = y0 * C4; j < y1 * C4; j++) { const a = (j * m.larg * C4 + x0 * C4) * 4; if (s.clima) { const b = ((j - ey * C4) * s.larg * C4 + (x0 - ex) * C4) * 4; m.clima.set(s.clima.subarray(b, b + w * 4), a); } else m.clima.fill(0, a, a + w * 4); } }

    // junta semente, cidades e quadras num retângulo de L x A quadrados com o canto em X0, Y0
    eu.junta = async function (X0, Y0, L, A, velho) {
      const d0 = doc, S = L === A && L % 32 ? L : 32, ped = []; for (let y = 0; y < A; y += S) for (let x = 0; x < L; x += S) ped.push(pede({ t: 'pedaco', X0: X0 + x, Y0: Y0 + y, S }).then(d => [x, y, d])); const bs = await Promise.all(ped); if (doc !== d0 || (velho && velho())) return null;
      const ls = new Set(); for (let y = Math.floor((Y0 - 32) / 128); y <= Math.floor((Y0 + A + 32) / 128); y++) for (let x = Math.floor((X0 - 32) / 128); x <= Math.floor((X0 + L + 32) / 128); x++) for (const o of ix.get(y * 2048 + (x & 2047)) || []) if (o.g ? Math.abs(perto(o.x - X0 - L / 2)) < L / 2 + ALC && Math.abs(o.y - Y0 - A / 2) < A / 2 + ALC : Math.abs(perto(o.x - X0 - L / 2)) < (L + JAN) / 2 && Math.abs(o.y - Y0 - A / 2) < (A + JAN) / 2) ls.add(o); const cs = await Promise.all([...ls].filter(o => !o.g).map(cidade)), gs = []; for (const o of ls) if (o.g && pac) { const c = await eu.planta(o); if (!c || doc !== d0 || (velho && velho())) return null; gs.push([c, X0 - o.x + W * Math.round((o.x - X0) / W), Y0 - o.y, o]); }
      for (const [c, x, y] of gs) { let t = performance.now(); for (let j = Math.floor(y / 16); j * 16 < y + A; j++) for (let i = Math.floor(x / 16); i * 16 < x + L; i++) { c.ladrilho(i, j); if (performance.now() - t > 8) { await M.folga(); if (doc !== d0 || (velho && velho())) return null; t = performance.now(); } } }
      const qs = []; if (doc.quadras.size) for (let y = Math.floor(Y0 / LQ) - 2; y <= Math.floor((Y0 + A) / LQ) + 2; y++) for (let x = Math.floor(X0 / LQ) - 2; x <= Math.floor((X0 + L) / LQ) + 2; x++) { const q = doc.quadras.get(y * NQ + (x & NQ - 1)); if (q) qs.push([x * LQ - X0, y * LQ - Y0, q]); } await Promise.all(qs.filter(([x, y]) => x > -LQ && y > -LQ && x < L && y < A).map(acorda)); if (doc !== d0) return null;
      const t0 = performance.now(), m = M.novoMapa({ cenario: doc.cenario, tipo: 'aberto', semente: 'mundo', larg: L, alt: A }); m.semente = doc.semente; m.ox = X0; m.oy = Y0; m.clima = new Uint8Array(L * A * C4 * C4 * 4); m.masc = new Uint8Array(m.l * m.a * 2); for (let i = 0; i < m.masc.length; i += 2) m.masc[i] = 255; m.mundo = doc; m.luz = doc.luz;
      const dq = new Set(qs.map(q => q[2].k)), meu = p => dq.size && dq.has(chave(p[0] + X0, p[1] + Y0)), naC = []; for (const c of cs) naC.push([perto(c.X0 - X0), c.Y0 - Y0, c]); const naCidade = (x, y) => naC.some(([a, b]) => x >= a && y >= b && x < a + JAN && y < b + JAN);
      for (const [x, y, d] of bs) { const s = mapaDe(d); cola(m, s, x, y, x, y, x + S, y + S); for (const p of s.pecas) { const u = p.x + x, w = p.y + y; if (meu([u, w]) || naCidade(u, w) || gs.some(([c, a, b]) => c.manda(u + a, w + b, .7))) continue; if (pac.por[p.p].familia === 'ponte' && m.pecas.some(o => o.p === p.p && Math.hypot(o.x - u, o.y - w) < 3)) continue; m.pecas.push({ ...p, x: u, y: w }); } }
      const vale = (x, y, f) => x > -f && y > -f && x < L + f && y < A + f, naV = (q, f) => Math.max(q.x1, q.x2) > -f && Math.max(q.y1, q.y2) > -f && Math.min(q.x1, q.x2) < L + f && Math.min(q.y1, q.y2) < A + f;
      for (const [c, a, b] of gs) { c.pinta(m, a, b); for (const p of c.lista(a - 8, b - 8, a + L + 8, b + A + 8)) { const x = p.x - a, y = p.y - b; if (!meu([x, y])) m.pecas.push({ ...p, x, y }); } for (const w of c.paredes) { const q = { ...w, x1: w.x1 - a, x2: w.x2 - a, y1: w.y1 - b, y2: w.y2 - b }; if (naV(q, 3) && !meu([(q.x1 + q.x2) / 2, (q.y1 + q.y2) / 2])) m.paredes.push(q); } }
      for (const [ex, ey, c] of naC) { cola(m, c, ex, ey, Math.max(0, ex), Math.max(0, ey), Math.min(L, ex + JAN), Math.min(A, ey + JAN)); for (const p of c.pecas) { const x = p.x + ex, y = p.y + ey; if (vale(x, y, 8) && !meu([x, y])) m.pecas.push({ ...p, x, y }); } for (const w of c.paredes) { const q = { ...w, x1: w.x1 + ex, x2: w.x2 + ex, y1: w.y1 + ey, y2: w.y2 + ey }; if (Math.max(q.x1, q.x2) > -3 && Math.max(q.y1, q.y2) > -3 && Math.min(q.x1, q.x2) < L + 3 && Math.min(q.y1, q.y2) < A + 3 && !meu([(q.x1 + q.x2) / 2, (q.y1 + q.y2) / 2])) m.paredes.push(q); } }
      for (const [ex, ey, q, d] of qs) {
        const x0 = Math.max(0, ex), y0 = Math.max(0, ey), x1 = Math.min(L, ex + LQ), y1 = Math.min(A, ey + LQ); if (d && x1 > x0 && y1 > y0) { const n = (x1 - x0) * Q; for (let j = y0 * Q; j < y1 * Q; j++) { const a = j * m.l + x0 * Q, b = (j - ey * Q) * NA + (x0 - ex) * Q; for (let i = 0; i < n; i++) { m.altura[a + i] = d.h[b + i] / 2000; m.masc[(a + i) * 2 + 1] = d.f ? d.f[b + i] : 0; } m.chaoA.set(d.a.subarray(b * 4, (b + n) * 4), a * 4); m.chaoB.set(d.b.subarray(b * 4, (b + n) * 4), a * 4); } const w = (x1 - x0) * C4; for (let j = y0 * C4; j < y1 * C4; j++) { const b = ((j - ey * C4) * NC + (x0 - ex) * C4) * 4; m.clima.set(d.c.subarray(b, b + w * 4), (j * L * C4 + x0 * C4) * 4); } }
        for (const p of q.pecas) if (vale(p.x + ex, p.y + ey, 8)) m.pecas.push({ ...p, x: p.x + ex, y: p.y + ey }); for (const w of q.paredes) { const r = { ...w, x1: w.x1 + ex, x2: w.x2 + ex, y1: w.y1 + ey, y2: w.y2 + ey }; if (Math.max(r.x1, r.x2) > -3 && Math.max(r.y1, r.y2) > -3 && Math.min(r.x1, r.x2) < L + 3 && Math.min(r.y1, r.y2) < A + 3) m.paredes.push(r); }
      }
      if (L > 40 && M.anotaPredios) { for (const c of cs) M.anotaPredios(doc, c); for (const [c, , , o] of gs) M.anotaPredios(doc, { X0: o.x, Y0: o.y, portais: c.portais, cj: { predios: c.predios.map(p => ({ ...p, x: p.x + o.x, y: p.y + o.y })) } }); M.poeTetos(doc, m); }
      m.nomeDe = doc.nomes.filter(n => vale(perto(n.x - X0), n.y - Y0, 24)); m.nomes = m.nomeDe.map(n => ({ ...n, x: perto(n.x - X0), y: n.y - Y0 })); for (const [c, de] of [['seres', 'sereDe'], ['portais', 'portalDe']]) { m[de] = doc[c].filter(n => vale(perto(n.x - X0), n.y - Y0, 24)); m[c] = m[de].map(n => ({ ...n, x: perto(n.x - X0), y: n.y - Y0 })); } m.v = doc.v; poda(); eu.tempos.junta.push(performance.now() - t0); return m;
    };
    eu.bloco = (bx, by, velho) => eu.junta(bx * 32 - FOLGA, by * 32 - FOLGA, 40, 40, velho);
    eu.pinta = (m, px, op) => { mo.mapa(m, false, true); return mo.retrato({ x: FOLGA, y: FOLGA, z: px, l: 32 * px, a: 32 * px }, op); };

    // ---------- guardar o que mudou. passo: do histórico, com o retângulo e as peças que entraram ou saíram
    eu.grava = function (m, passo) {
      const ks = new Map(), poe = (x, y) => { const i = Math.floor(x / LQ), j = Math.floor(y / LQ); if (i < 0 || j < 0 || (i + 1) * LQ > m.larg || (j + 1) * LQ > m.alt) return null; const k = chave(m.ox + i * LQ, m.oy + j * LQ); let v = ks.get(k); if (!v) ks.set(k, v = { k, i, j, mx: new Uint8Array(256) }); return v; }, marca = (x, y) => { const v = poe(x, y); if (v) v.mx[(Math.floor(y) - v.j * LQ) * LQ + Math.floor(x) - v.i * LQ] = 1; };
      const dx = perto(passo.o[0] - m.ox), dy = passo.o[1] - m.oy; if (passo.r) { const r = passo.r, w = r.x1 - r.x0, a = passo.a, d = passo.d, x0 = r.x0 / Q + dx, y0 = r.y0 / Q + dy; for (let y = 0; y < (r.y1 - r.y0) / Q; y++) for (let x = 0; x < w / Q; x++) { let mu = false; for (let j = 1; j < Q && !mu; j += 3) for (let i = 1; i < Q && !mu; i += 3) { const k = (y * Q + j) * w + x * Q + i; if (Math.abs(a.H[k] - d.H[k]) > .02) mu = true; else for (let c = 0; c < 4; c++) if (Math.abs(a.A[k * 4 + c] - d.A[k * 4 + c]) > 6 || Math.abs(a.B[k * 4 + c] - d.B[k * 4 + c]) > 6) mu = true; } if (mu) marca(x0 + x, y0 + y); else poe(x0 + x, y0 + y); } }
      for (const l of passo.pecas) for (const p of l) { const x = perto(p.x - m.ox), y = p.y - m.oy, q = pac && pac.por[p.p], r = q ? Math.min(6, Math.max(q.lx, q.ly) * p.e / 2 * .7) : 0; for (let b = -Math.floor(r); b <= r; b++) for (let a = -Math.floor(r); a <= r; a++) marca(x + a, y + b); }
      for (const l of passo.paredes) for (const w of l) { const x1 = perto(w.x1 - m.ox), x2 = x1 + w.x2 - w.x1, y1 = w.y1 - m.oy, y2 = w.y2 - m.oy, n = Math.ceil(Math.hypot(x2 - x1, y2 - y1)) || 1; for (let i = 0; i <= n; i++) marca(M.mis(x1, x2, i / n) - .01, M.mis(y1, y2, i / n) - .01); marca((x1 + x2) / 2, (y1 + y2) / 2); }
      doc.v++; const feitas = []; for (const v of ks.values()) {
        const velha = doc.quadras.get(v.k), q = velha || { k: v.k, mexe: new Uint8Array(256) }, X = v.i * LQ, Y = v.j * LQ, d = { h: new Int16Array(N), a: new Uint8Array(N * 4), b: new Uint8Array(N * 4), c: new Uint8Array(NC * NC * 4), f: null }; let f = null;
        for (let j = 0; j < NA; j++) { const a = (Y * Q + j) * m.l + X * Q, b = j * NA; for (let i = 0; i < NA; i++) { d.h[b + i] = Math.round(lim(m.altura[a + i], -16, 16) * 2000); const z = m.masc[(a + i) * 2 + 1]; if (z) { f = f || new Uint8Array(N); f[b + i] = z; } } d.a.set(m.chaoA.subarray(a * 4, (a + NA) * 4), b * 4); d.b.set(m.chaoB.subarray(a * 4, (a + NA) * 4), b * 4); } d.f = f; for (let j = 0; j < NC; j++) { const a = ((Y * C4 + j) * m.larg * C4 + X * C4) * 4; d.c.set(m.clima.subarray(a, a + NC * 4), j * NC * 4); }
        const na = (x, y) => x >= X && y >= Y && x < X + LQ && y < Y + LQ; q.pecas = m.pecas.filter(p => na(p.x, p.y)).map(p => ({ ...p, x: p.x - X, y: p.y - Y })); q.paredes = m.paredes.filter(w => na((w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2)).map(w => ({ ...w, x1: w.x1 - X, x2: w.x2 - X, y1: w.y1 - Y, y2: w.y2 - Y }));
        for (let i = 0; i < 256; i++) if (v.mx[i]) q.mexe[i] = 1; q.viva = d; q.gz = null; q.uso = ++relogio; q.v = doc.v; q.sujo = true; q.tex = false; vivas.add(q); q.cor = corDe(q); doc.quadras.set(v.k, q); feitas.push(q);
      }
      if (passo.nomes[0].length || passo.nomes[1].length) { const s = new Set(m.nomeDe); m.nomeDe = m.nomes.map(n => ({ ...n, x: volta(n.x + m.ox), y: n.y + m.oy })); doc.nomes = doc.nomes.filter(n => !s.has(n)).concat(m.nomeDe); }
      for (const [c, de] of [['seres', 'sereDe'], ['portais', 'portalDe']]) if (passo[c] && (passo[c][0].length || passo[c][1].length)) { const s = new Set(m[de]), ids = new Set(m[c].map(n => n.id)); m[de] = m[c].map(n => ({ ...n, x: volta(n.x + m.ox), y: n.y + m.oy })); doc[c] = doc[c].filter(n => !s.has(n) && !ids.has(n.id)).concat(m[de]); }
      m.v = doc.v; poda(); return feitas;
    };
    // a quadra vista de longe: um ponto de cor por quadrado, só onde a pessoa mexeu
    function corDe(q) {
      const c = estilo(doc.cenario).cor, d = q.viva, o = new Uint8Array(1024), H = (x, y) => d.h[lim(y, 0, NA - 1) * NA + lim(x, 0, NA - 1)] / 2000;
      for (let j = 0; j < LQ; j++) for (let i = 0; i < LQ; i++) { const k = j * LQ + i; if (!q.mexe[k]) continue; const s = [0, 0, 0, 0, 0, 0, 0, 0]; let h = 0; for (let v = 2; v < Q; v += 4) for (let u = 2; u < Q; u += 4) { const z = ((j * Q + v) * NA + i * Q + u) * 4; for (let n = 0; n < 4; n++) { s[n] += d.a[z + n] / 2295; s[n + 4] += d.b[z + n] / 2295; } h += d.h[z / 4] / 18000; }
        const z = ((j * C4) * NC + i * C4) * 4, cl = [0, 1, 2, 3].map(n => d.c[z + n] / 255), a = [...c.campo], mx = (b, t) => { t = lim(t, 0, 1); for (let n = 0; n < 3; n++) a[n] += (b[n] - a[n]) * t; }; mx(c.neve, cl[0]); mx(c.deserto, cl[1]); mx(c.selva, cl[2] * .6); mx(c.cinza, cl[3]); mx(c.mata, s[0] * .55 * (1 - cl[0])); mx(c.via, s[1] * .7); mx(c.areia, s[2] * .9); mx(c.rocha2, s[3] * .9); mx(c.via, s[4]); mx([134, 92, 58], s[5]); mx(c.rocha, s[6]); mx(c.rocha, M.sua(.7, 2.4, h)); mx(cl[3] > .5 ? [214, 92, 34] : c.rio, M.sua(.25, .6, s[7])); const X = i * Q + 6, Y = j * Q + 6, l = lim(1 + ((H(X + 8, Y) - H(X - 8, Y)) * .5 + (H(X, Y + 8) - H(X, Y - 8)) * .62) * .42, .5, 1.45); for (let n = 0; n < 3; n++) o[k * 4 + n] = lim(a[n] * l, 0, 255); o[k * 4 + 3] = 255; }
      const ponto = (x, y, b, t) => { x = Math.floor(x); y = Math.floor(y); if (x < 0 || y < 0 || x >= LQ || y >= LQ) return; const k = (y * LQ + x) * 4; if (!o[k + 3]) return; for (let n = 0; n < 3; n++) o[k + n] += (b[n] - o[k + n]) * t; };
      if (pac) for (const p of q.pecas) { const z = pac.por[p.p]; if (!z) continue; if (z.grupo === 'natureza') { if (Math.min(z.lx, z.ly) * p.e > 1) ponto(p.x, p.y, c.mata, .72); } else if (z.grupo === 'construcoes') { const co = Math.cos(p.g), se = Math.sin(p.g), hx = z.lx * p.e / 2 - .4, hy = z.ly * p.e / 2 - .4; for (let v = -hy; v <= hy; v += .7) for (let u = -hx; u <= hx; u += .7) ponto(p.x + co * u - se * v, p.y + se * u + co * v, doc.cenario === 'moderno' ? [186, 104, 78] : doc.cenario === 'cyberpunk' ? [78, 88, 128] : [128, 66, 42], .85); } }
      for (const w of q.paredes) { const n = Math.ceil(Math.hypot(w.x2 - w.x1, w.y2 - w.y1) * 2) || 1; for (let i = 0; i <= n; i++) ponto(M.mis(w.x1, w.x2, i / n) - .01, M.mis(w.y1, w.y2, i / n) - .01, c.tinta, .5); } return o;
    }

    return eu;
  };

  // ---------- guardar: o cabeçalho é pequeno; as quadras vão uma a uma
  const b64 = u8 => new Promise((ok, no) => { const f = new FileReader(); f.onload = () => ok(String(f.result).split(',')[1] || ''); f.onerror = no; f.readAsDataURL(new Blob([u8])); }), de64 = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  const P3 = v => +v.toFixed(3), pecasDe = l => l.map(o => [o.p, P3(o.x), P3(o.y), P3(o.g), P3(o.e), o.f ? 1 : 0, ...(o.t ? [o.t] : [])]), paredesDe = l => l.map(w => [P3(w.x1), P3(w.y1), P3(w.x2), P3(w.y2), w.t]), num = v => Number.isFinite(+v) ? +v : 0;
  M.cabecaMundo = d => ({ formato: 'mundo-rpg', versao: 1, id: d.id, nome: d.nome || '', cenario: d.cenario, semente: d.semente, luz: d.luz, cam: d.cam, nomes: d.nomes, lugares: d.lugares, seres: d.seres, portais: d.portais, ger: d.ger, antigas: d.antigas, ...(d.veu ? { veu: M.veuDisco(d.veu) } : {}), ...(M.dentrosDisco ? M.dentrosDisco(d) : {}) });
  // uma quadra pronta para guardar: { k, d (compactada), pecas, paredes, mexe, cor }
  M.quadraDisco = async q => ({ k: q.k, d: await fecha(q), pecas: pecasDe(q.pecas), paredes: paredesDe(q.paredes), mexe: q.mexe, cor: q.cor });
  const quadraDe = r => ({ k: num(r.k), gz: r.d, viva: null, pecas: (r.pecas || []).map(o => ({ p: String(o[0]), x: num(o[1]), y: num(o[2]), g: num(o[3]), e: lim(num(o[4]) || 1, .1, 5), f: !!o[5], ...(o[6] ? { t: +o[6] === 2 ? 2 : 1 } : {}) })), paredes: (r.paredes || []).map(w => ({ x1: num(w[0]), y1: num(w[1]), x2: num(w[2]), y2: num(w[3]), t: num(w[4]) })), mexe: new Uint8Array(r.mexe), cor: new Uint8Array(r.cor), uso: 0, v: 0 });
  M.mundoDe = (j, qs) => {
    if (!j || j.formato !== 'mundo-rpg' || !M.TEMAS[j.cenario]) throw new Error('Esse arquivo não é um mapa daqui.'); const d = M.novoMundo({ cenario: j.cenario, semente: j.semente, nome: String(j.nome || ''), id: j.id && String(j.id) }), l = j.luz || {}, c = j.cam; d.luz = { hora: lim(num(l.hora), 0, 24), nevoa: lim(num(l.nevoa), 0, 1), chuva: lim(num(l.chuva), 0, 1) }; d.cam = c && [c.x, c.y, c.z].every(Number.isFinite) ? { x: volta(c.x), y: lim(c.y, 0, W), z: lim(c.z, 0, 16.3), m: c.m ? 1 : 0 } : null;
    d.nomes = (Array.isArray(j.nomes) ? j.nomes : []).slice(0, 5000).filter(q => q && M.LETRA[q.k]).map(q => ({ k: q.k, t: String(q.t || '').slice(0, 60), x: volta(num(q.x)), y: num(q.y), ...(q.e ? { e: lim(num(q.e), .3, 4) } : {}) })); d.lugares = (Array.isArray(j.lugares) ? j.lugares : []).slice(0, 5000).filter(q => q && q.n).map(q => ({ n: String(q.n).slice(0, 60), tipo: String(q.tipo || 'habitado'), k: 2, x: volta(num(q.x)), y: num(q.y), meu: 1 }));
    d.seres = M.limpaSeres(j.seres).map(q => ({ ...q, x: volta(q.x) })); d.portais = M.limpaPortais(j.portais).map(q => ({ ...q, x: volta(q.x) })); d.veu = M.limpaVeu(j.veu); d.ger = j.ger === 2 ? 2 : 0; d.antigas = d.ger && Array.isArray(j.antigas) ? j.antigas.slice(0, 500).map(String) : []; if (M.dentrosDe) M.dentrosDe(d, j);
    for (const r of qs) { const q = quadraDe(r); if (q.k >= 0 && q.k < NQ * NQ && q.gz && q.mexe.length === 256 && q.cor.length === 1024) d.quadras.set(q.k, q); } return d;
  };
  M.empacotaMundo = async d => { if (M.guardaDentros) await M.guardaDentros(d); const quadras = []; for (const q of d.quadras.values()) { const r = await M.quadraDisco(q); quadras.push({ ...r, d: await b64(r.d), mexe: await b64(r.mexe), cor: await b64(r.cor) }); } return { ...M.cabecaMundo(d), quadras }; };
  M.desempacotaMundo = async j => { const d = M.mundoDe({ ...j, id: '' }, (Array.isArray(j.quadras) ? j.quadras : []).map(r => ({ ...r, d: de64(r.d), mexe: de64(r.mexe), cor: de64(r.cor) }))); for (const q of d.quadras.values()) { await solta(q.gz); q.sujo = true; } return d; };
})(window.M);
