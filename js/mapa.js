/* Modelo do mapa: camadas, desfazer, salvar e abrir. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q;
  // canal de cada camada: [vetor, deslocamento]
  M.CANAL = { mato: ['chaoA', 0], terra: ['chaoA', 1], areia: ['chaoA', 2], pedra: ['chaoA', 3], estrada: ['chaoB', 0], piso: ['chaoB', 1], piso2: ['chaoB', 2], agua: ['chaoB', 3] };
  // castelo pede chão: no mesmo botão de tamanho ele nasce maior que os outros lugares
  M.tamanhoDe = (tipo, k) => { const t = M.TAMANHOS[k]; return tipo === 'castelo' && t[0] < 60 ? [Math.round(t[0] * .71) * 2, Math.round(t[1] * .74) * 2, t[2]] : t; };
  M.TAMANHOS = { p: [28, 20, 'Pequeno'], m: [40, 28, 'Médio'], g: [56, 40, 'Grande'], e: [88, 64, 'Enorme'], i: [144, 112, 'Imenso'] };

  // lugares fechados: cavado na rocha ou dentro de um prédio
  M.ehFundo = (cen, l) => l === 'subterraneo' || (l === 'dentro' && cen === 'dnd'); M.ehCasa = (cen, l) => l === 'taverna' || (l === 'dentro' && cen !== 'dnd'); M.ehFechado = (cen, l) => M.ehFundo(cen, l) || M.ehCasa(cen, l);
  // hora em que o lugar nasce: dentro da terra é sempre noite; o bunker tem luz elétrica
  M.horaDe = (cen, l) => !M.ehFechado(cen, l) ? M.TEMAS[cen].luz.hora : M.ehFundo(cen, l) && cen !== 'moderno' ? Math.max(21, M.TEMAS[cen].dentro.hora) : M.TEMAS[cen].dentro.hora;

  M.novoMapa = function (o) {
    const l = o.larg * Q, a = o.alt * Q, n = l * a;
    return { cenario: o.cenario, tipo: o.tipo || 'aberto', semente: String(o.semente || ''), semNum: M.semente(o.semente || 'vazio'), larg: o.larg, alt: o.alt, l, a, altura: new Float32Array(n), chaoA: new Uint8Array(n * 4), chaoB: new Uint8Array(n * 4), pele: null, paredes: [], pecas: [], luz: { ...M.TEMAS[o.cenario].luz }, ajustes: o.ajustes || {}, ox: 0, oy: 0, masc: null, regioes: [], clima: null, sombra: null, ambiente: '', nomes: [], seres: [], portais: [], z: o.z | 0, andar: o.andar || '', cj: o.cj || null, veu: o.veu || null };
  };

  /* O que existe solto no mapa, em listas. Tudo aqui tem x e y em quadrados (menos os muros) e entra no desfazer, no crescer, no arquivo e no mundo.
     seres: fichas de personagens, monstros e quem mais houver. portais: pontos que levam a outro ponto, até de outro andar.
     cj: o conjunto de andares do qual este mapa faz parte, { id, nome, andares: { 0: mapa, 1: mapa, '-1': mapa } }. Os andares se alinham por ox e oy. */
  M.LISTAS = ['pecas', 'paredes', 'nomes', 'seres', 'portais']; const LI = M.LISTAS;
  M.novoId = p => p + Date.now().toString(36) + (Math.random() * 1e6 | 0).toString(36);
  const num1 = v => Number.isFinite(+v) ? +v : 0, txt = (v, n) => String(v === undefined || v === null ? '' : v).slice(0, n), corOk = c => /^#[0-9a-f]{6}$/i.test(c) ? c : '';
  // só passa o que se conhece: estes dados podem vir de um arquivo de outra pessoa
  // o que há dentro (js/tesouros.js)
  const limpaTe = o => { if (!o || typeof o !== 'object') return null; const t = {}, it = (Array.isArray(o.it) ? o.it : []).slice(0, 40).filter(q => q && q.n).map(q => ({ ...(q.i ? { i: txt(q.i, 60) } : {}), n: txt(q.n, 60), q: M.lim(Math.round(num1(q.q)) || 1, 1, 999) })); if (it.length) t.it = it; if (o.mo) t.mo = txt(o.mo, 60); if (o.tr && typeof o.tr === 'object') t.tr = { cd: M.lim(Math.round(num1(o.tr.cd)), 0, 99) }; if (o.ar) t.ar = txt(o.ar, 200); if (o.mi) t.mi = 1; if (o.ab) t.ab = 1; return t; };
  M.limpaSer = o => { const s = { id: txt(o.id, 40) || M.novoId('s'), k: txt(o.k, 16) || 'outro', n: txt(o.n, 60), x: num1(o.x), y: num1(o.y), t: M.lim(num1(o.t) || 1, .25, 12), s: txt(o.s, 24), c: corOk(o.c), g: num1(o.g), l: /^[ain]$/.test(o.l) ? o.l : 'n' }; if (typeof o.i === 'string' && o.i.length < 3e5 && /^data:image\/(png|jpeg|webp);base64,[a-z0-9+/=]+$/i.test(o.i)) s.i = o.i; if (Array.isArray(o.v)) s.v = [num1(o.v[0]), num1(o.v[1])]; if (o.nota) s.nota = txt(o.nota, 600); if (Array.isArray(o.m)) s.m = o.m.slice(0, 12).map(q => txt(q, 24)); if (o.oc) s.oc = 1; if (o.do) s.do = txt(o.do, 24); /* de que jogador ela é (js/papel.js) */ if (o.al) s.al = 1; /* em cima da pista alta */ if (o.te) { const t = limpaTe(o.te); if (t) s.te = t; } if (o.pf) s.pf = txt(o.pf, 24); if (o.mim) s.mim = txt(o.mim, 24); if (o.fi && /^(dnd|cons)$/.test(o.fi.j)) s.fi = { j: o.fi.j, id: txt(o.fi.id, 40), d: txt(o.fi.d, 90), ...(Array.isArray(o.fi.v) ? { v: [num1(o.fi.v[0]), num1(o.fi.v[1])] } : {}) }; /* de que personagem ela veio (js/personagem.js) */ return s; };
  // l: lado da ficha, aliado (a), inimigo (i) ou neutro (n)
  // f: ponto só de chegada. par: o outro ponto. la: onde ele mora quando não é neste andar, { d: lugar por dentro, z: andar }
  M.limpaPortal = o => ({ id: txt(o.id, 40) || M.novoId('p'), k: txt(o.k, 16) || 'circulo', n: txt(o.n, 60), x: num1(o.x), y: num1(o.y), t: M.lim(num1(o.t) || 1, .25, 12), c: corOk(o.c), g: num1(o.g), par: o.par ? txt(o.par, 40) : null, la: o.la && typeof o.la === 'object' ? { d: txt(o.la.d, 40), z: Math.round(M.lim(num1(o.la.z), -20, 40)) } : null, ...(o.f ? { f: 1 } : {}), ...(o.pl ? { pl: txt(o.pl, 40) } : {}) }); // pl: o plano aonde este ponto leva; par, então, é um ponto de lá
  const limpaL = (l, n, f) => (Array.isArray(l) ? l : []).slice(0, n).filter(q => q && typeof q === 'object').map(f);
  M.limpaSeres = l => limpaL(l, 2000, M.limpaSer); M.limpaPortais = l => limpaL(l, 2000, M.limpaPortal);
  const lerp = (f, m, x, y) => { const X = M.lim(x * Q - .5, 0, m.l - 1.001), Y = M.lim(y * Q - .5, 0, m.a - 1.001), i = X | 0, j = Y | 0, u = X - i, v = Y - j; return (f(j * m.l + i) * (1 - u) + f(j * m.l + i + 1) * u) * (1 - v) + (f((j + 1) * m.l + i) * (1 - u) + f((j + 1) * m.l + i + 1) * u) * v; };
  M.alturaEm = (m, x, y) => lerp(k => m.altura[k], m, x, y);
  M.canalEm = (m, c, x, y) => { const [v, o] = M.CANAL[c]; return lerp(k => m[v][k * 4 + o], m, x, y) / 255; };

  // ---------- crescer
  // ox, oy: onde o canto do vetor está no mundo. masc: o que já foi aberto (0 a 255, borda em 127) e o que é lugar fechado
  M.aberto = (m, x, y) => { if (x < 0 || y < 0 || x >= m.larg || y >= m.alt) return false; return !m.masc || m.masc[((y * Q | 0) * m.l + (x * Q | 0)) * 2] > 127; };
  // devolve um mapa novo com e, c, d, b quadrados a mais à esquerda, em cima, à direita e embaixo; o antigo fica intacto para o desfazer
  M.cresce = function (m, e, c, d, b) {
    const n = M.novoMapa({ ...m, larg: m.larg + e + d, alt: m.alt + c + b }), K = new Uint8Array(n.l * n.a * 2), fim = M.ehFechado(m.cenario, m.tipo) ? 255 : 0;
    Object.assign(n, { ox: m.ox - e, oy: m.oy - c, luz: { ...m.luz }, nome: m.nome, masc: K, regioes: m.regioes.slice(), ambiente: m.ambiente, nomes: (m.nomes || []).map(q => ({ ...q, x: q.x + e, y: q.y + c, ...(q.pts ? { pts: q.pts.map(p => [p[0] + e, p[1] + c]) } : {}) })), seres: m.seres.map(q => ({ ...q, x: q.x + e, y: q.y + c })), portais: m.portais.map(q => ({ ...q, x: q.x + e, y: q.y + c })) });
    if (m.clima) { const c4 = M.POR_C, l0 = m.larg * c4, l1 = n.larg * c4; n.clima = M.novoClima(n, ''); for (let y = 0; y < m.alt * c4; y++) n.clima.set(m.clima.subarray(y * l0 * 4, (y + 1) * l0 * 4), ((y + c * c4) * l1 + e * c4) * 4); if (m.sombra) { n.sombra = M.novaSombra(n, ''); for (let y = 0; y < m.alt * c4; y++) n.sombra.set(m.sombra.subarray(y * l0 * 2, (y + 1) * l0 * 2), ((y + c * c4) * l1 + e * c4) * 2); } }
    for (let y = 0; y < m.a; y++) { const de = y * m.l, pa = (y + c * Q) * n.l + e * Q; n.altura.set(m.altura.subarray(de, de + m.l), pa); n.chaoA.set(m.chaoA.subarray(de * 4, (de + m.l) * 4), pa * 4); n.chaoB.set(m.chaoB.subarray(de * 4, (de + m.l) * 4), pa * 4); if (m.masc) K.set(m.masc.subarray(de * 2, (de + m.l) * 2), pa * 2); }
    if (m.pele) M.colaPele(n, e * Q, c * Q, m.l, m.a, m.pele, m.l, 0, 0);
    if (!m.masc) for (let j = 0, k = 0; j < n.a; j++) for (let i = 0; i < n.l; i++, k += 2) { const x = (i + .5) / Q - e, y = (j + .5) / Q - c, q = Math.min(x, y, m.larg - x, m.alt - y); if (q > -1) { K[k] = M.lim(.5 + q * .5, 0, 1) * 255; if (q > 0) K[k + 1] = fim; } }
    n.pecas = m.pecas.map(o => ({ ...o, x: o.x + e, y: o.y + c })); n.paredes = m.paredes.map(w => ({ ...w, x1: w.x1 + e, y1: w.y1 + c, x2: w.x2 + e, y2: w.y2 + c })); return n;
  };

  // ---------- desfazer: cada gesto guarda só o retângulo que mudou
  M.Historia = function (avisa) {
    let passos = [], pos = 0, ab = null; const eu = {};
    const recorta = (m, r, tudo) => { const w = r.x1 - r.x0, h = r.y1 - r.y0, H = new Float32Array(w * h), A = new Uint8Array(w * h * 4), B = new Uint8Array(w * h * 4); for (let y = 0; y < h; y++) { const k = (y + r.y0) * m.l + r.x0; H.set(m.altura.subarray(k, k + w), y * w); A.set(m.chaoA.subarray(k * 4, (k + w) * 4), y * w * 4); B.set(m.chaoB.subarray(k * 4, (k + w) * 4), y * w * 4); } const s = { H, A, B, P: M.recortaPele(m.pele, m.l, r) }; if (tudo) { const K = s.K = new Uint8Array(w * h), n = Q / M.POR_C, cw = w / n, ch = h / n, C = s.C = new Uint8Array(cw * ch * 4), ml = m.larg * M.POR_C; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) K[y * w + x] = m.masc[((y + r.y0) * m.l + r.x0 + x) * 2 + 1]; for (let y = 0; y < ch; y++) { const k = ((y + r.y0 / n) * ml + r.x0 / n) * 4; C.set(m.clima.subarray(k, k + cw * 4), y * cw * 4); } if (m.sombra) { const S = s.S = new Uint8Array(cw * ch * 2); for (let y = 0; y < ch; y++) { const k = ((y + r.y0 / n) * ml + r.x0 / n) * 2; S.set(m.sombra.subarray(k, k + cw * 2), y * cw * 2); } } } return s; };
    const cola = (m, r, d) => { const w = r.x1 - r.x0, h = r.y1 - r.y0; for (let y = 0; y < h; y++) { const k = (y + r.y0) * m.l + r.x0; m.altura.set(d.H.subarray(y * w, (y + 1) * w), k); m.chaoA.set(d.A.subarray(y * w * 4, (y + 1) * w * 4), k * 4); m.chaoB.set(d.B.subarray(y * w * 4, (y + 1) * w * 4), k * 4); } M.colaPele(m, r.x0, r.y0, w, h, d.P, w, 0, 0); if (d.K) { const n = Q / M.POR_C, cw = w / n, ml = m.larg * M.POR_C; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) m.masc[((y + r.y0) * m.l + r.x0 + x) * 2 + 1] = d.K[y * w + x]; m.clima = m.clima.slice(); for (let y = 0; y < h / n; y++) m.clima.set(d.C.subarray(y * cw * 4, (y + 1) * cw * 4), ((y + r.y0 / n) * ml + r.x0 / n) * 4); if (d.S || m.sombra) { m.sombra = m.sombra ? m.sombra.slice() : M.novaSombra(m, ''); for (let y = 0; y < h / n; y++) { const k = ((y + r.y0 / n) * ml + r.x0 / n) * 2; if (d.S) m.sombra.set(d.S.subarray(y * cw * 2, (y + 1) * cw * 2), k); else m.sombra.fill(0, k, k + cw * 2); } } } };
    eu.abre = m => { ab = { m, H: m.altura.slice(), A: m.chaoA.slice(), B: m.chaoB.slice(), P: m.pele && m.pele.slice(), r: null }; for (const c of LI) { ab[c] = m[c]; m[c] = m[c].slice(); } };
    eu.marca = r => { if (!ab) return; const m = ab.m; r = { x0: M.lim(Math.floor(r.x0), 0, m.l), y0: M.lim(Math.floor(r.y0), 0, m.a), x1: M.lim(Math.ceil(r.x1), 0, m.l), y1: M.lim(Math.ceil(r.y1), 0, m.a) }; const s = ab.r; ab.r = s ? { x0: Math.min(s.x0, r.x0), y0: Math.min(s.y0, r.y0), x1: Math.max(s.x1, r.x1), y1: Math.max(s.y1, r.y1) } : r; };
    eu.antes = () => ab;
    // o que o passo aberto muda fora deste mapa (outros andares, receitas): f(0) desfaz e f(1) refaz
    eu.junta = f => { if (ab) (ab.mais = ab.mais || []).push(f); };
    /* No mundo a área editável anda junto com a pessoa. Por isso o passo guarda onde aconteceu, em quadrados do mundo,
       e só as peças que entraram ou saíram. */
    const LM = 1 << 18, perto = d => d - Math.round(d / LM) * LM, MV = { pecas: (o, x, y) => ({ ...o, x: o.x + x, y: o.y + y }), paredes: (w, x, y) => ({ ...w, x1: w.x1 + x, x2: w.x2 + x, y1: w.y1 + y, y2: w.y2 + y }), nomes: (o, x, y) => ({ ...o, x: o.x + x, y: o.y + y }) }; MV.seres = MV.portais = MV.nomes;
    const igual1 = { pecas: (a, b) => a.p === b.p && Math.abs(a.x - b.x) < 2e-3 && Math.abs(a.y - b.y) < 2e-3 && Math.abs(a.g - b.g) < 2e-3 && Math.abs(a.e - b.e) < 2e-3 && !a.f === !b.f, paredes: (a, b) => a.t === b.t && M.mesmoMuro(a, b) && Math.abs(a.x1 - b.x1) + Math.abs(a.y1 - b.y1) + Math.abs(a.x2 - b.x2) + Math.abs(a.y2 - b.y2) < 5e-3, nomes: (a, b) => a.t === b.t && a.k === b.k && (a.e || 1) === (b.e || 1) && Math.abs(a.x - b.x) + Math.abs(a.y - b.y) < 5e-3 }; igual1.seres = igual1.portais = (a, b) => a.id === b.id;
    const passoMundo = (m, a, d, r, tudo) => { if (r) r = { x0: Math.floor(r.x0 / Q) * Q, y0: Math.floor(r.y0 / Q) * Q, x1: Math.min(m.l, Math.ceil(r.x1 / Q) * Q), y1: Math.min(m.a, Math.ceil(r.y1 / Q) * Q) }; const p = { o: [m.ox, m.oy], r }; if (r) { p.a = recorta(a, r, tudo); p.d = recorta(d, r, tudo); } for (const c in MV) { const A = new Set(a[c]), D = new Set(d[c]), mv = o => MV[c](o, m.ox, m.oy); p[c] = [a[c].filter(o => !D.has(o)).map(mv), d[c].filter(o => !A.has(o)).map(mv)]; } return p; };
    // o que muda de um mapa para outro do mesmo tamanho e no mesmo lugar (um lugar aberto no meio do mundo)
    eu.trocaMundo = (a, d) => { let x0 = a.l, y0 = a.a, x1 = 0, y1 = 0; for (let y = 0; y < a.a; y++) for (let x = 0; x < a.l; x++) { const k = y * a.l + x; let mu = Math.abs(a.altura[k] - d.altura[k]) > 1e-3 || a.masc[k * 2 + 1] !== d.masc[k * 2 + 1]; for (let c = k * 4; c < k * 4 + 4 && !mu; c++) mu = a.chaoA[c] !== d.chaoA[c] || a.chaoB[c] !== d.chaoB[c]; if (!mu && (a.pele || d.pele)) mu = (a.pele ? a.pele[k] : 0) !== (d.pele ? d.pele[k] : 0); if (mu) { if (x < x0) x0 = x; if (x >= x1) x1 = x + 1; if (y < y0) y0 = y; if (y >= y1) y1 = y + 1; } } const p = passoMundo(d, a, d, x1 > x0 ? { x0, y0, x1, y1 } : null, true); guardaPasso(p); avisa && avisa(); return p; };
    // a caixa do próximo passo, em quadrados do mundo: a área editável precisa cobrir isso antes de desfazer
    eu.alcance = k => { const p = k < 0 ? passos[pos - 1] : passos[pos]; if (!p || !p.o) return null; const [ox, oy] = p.o, b = { o: p.o, x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 }, poe = (x, y) => { x = ox + perto(x - ox); b.x0 = Math.min(b.x0, x); b.y0 = Math.min(b.y0, y); b.x1 = Math.max(b.x1, x); b.y1 = Math.max(b.y1, y); }; if (p.r) { poe(ox + p.r.x0 / Q, oy + p.r.y0 / Q); poe(ox + p.r.x1 / Q, oy + p.r.y1 / Q); } for (const c of ['pecas', 'nomes', 'seres', 'portais']) for (const l of p[c]) for (const o of l) poe(o.x, o.y); for (const l of p.paredes) for (const w of l) { poe(w.x1, w.y1); poe(w.x2, w.y2); } return b; };
    const andaMundo = (m, p, k) => { const dx = perto(p.o[0] - m.ox), dy = p.o[1] - m.oy; let r = { x0: 0, y0: 0, x1: 0, y1: 0 }; if (p.r) { r = { x0: p.r.x0 + dx * Q, x1: p.r.x1 + dx * Q, y0: p.r.y0 + dy * Q, y1: p.r.y1 + dy * Q }; cola(m, r, k ? p.d : p.a); } for (const c in MV) { const loc = o => MV[c](o, 0, 0), aqui = o => { const n = loc(o); if (c === 'paredes') { const x = perto(n.x1 - m.ox); n.x2 = x + n.x2 - n.x1; n.x1 = x; n.y1 -= m.oy; n.y2 -= m.oy; } else { n.x = perto(n.x - m.ox); n.y -= m.oy; } return n; }, sai = p[c][k ? 0 : 1].map(aqui), l = m[c].slice(); for (const s of sai) { const i = l.findIndex(o => igual1[c](o, s)); if (i >= 0) l.splice(i, 1); } m[c] = l.concat(p[c][k ? 1 : 0].map(aqui)); } avisa && avisa(); return Object.assign(r, { passo: p, tudo: !!(p.a && p.a.K) }); };
    eu.fecha = () => {
      if (!ab) return false; const m = ab.m, r = ab.r && ab.r.x1 > ab.r.x0 && ab.r.y1 > ab.r.y0 ? ab.r : null; const igual = (a, b) => a.length === b.length && a.every((v, i) => v === b[i]);
      const mudou = r || LI.some(c => !igual(ab[c], m[c])); if (!mudou) { for (const c of LI) m[c] = ab[c]; ab = null; return false; }
      if (m.mundo) { const p = passoMundo(m, { l: m.l, altura: ab.H, chaoA: ab.A, chaoB: ab.B, pele: ab.P, pecas: ab.pecas, paredes: ab.paredes, nomes: ab.nomes, seres: ab.seres, portais: ab.portais }, m, r); p.mais = ab.mais; guardaPasso(p); ab = null; avisa && avisa(); return true; }
      const p = { r, z: m.z, dentro: m.cj && m.cj.mundo ? m.cj.id : null, mais: ab.mais }; for (const c of LI) p[c] = [ab[c], m[c]]; if (r) { const v = { l: m.l, altura: ab.H, chaoA: ab.A, chaoB: ab.B, pele: ab.P }; p.a = recorta(v, r); p.d = recorta(m, r); }
      guardaPasso(p); ab = null; avisa && avisa(); return true;
    };
    const guardaPasso = p => {
      passos.length = pos; passos.push(p); let peso = 0; for (let i = passos.length - 1; i >= 0; i--) { peso += passos[i].t ? passos[i].t[1].l * passos[i].t[1].a * 14 : passos[i].a ? passos[i].a.H.length * 24 : 2000; if ((peso > 2e8 && i < passos.length - 1) || passos.length - i > 80) { passos = passos.slice(i + 1); break; } } pos = passos.length;
    };
    // o mapa inteiro virou outro (uma região nova): os passos de antes continuam valendo no mapa de antes
    eu.troca = (antes, depois) => { const p = { t: [antes, depois] }; guardaPasso(p); avisa && avisa(); return p; };
    /* passo composto: f(1) faz e f(0) desfaz, em quantos mapas precisar. z: o andar onde a pessoa deve estar para ver cada lado, [antes, depois].
       Quem usa é M.mexe (js/seres.js), para levar uma ficha de um andar a outro ou a outro canto do mundo num passo só. */
    eu.faz = (f, z) => { f(1, true); guardaPasso({ f, z }); avisa && avisa(); };
    // andar criado, renomeado ou apagado: antes e depois são { andares, mapa }, e mapa é o que fica na tela
    eu.trocaAndares = (cj, antes, depois) => { guardaPasso({ cj, c: [antes, depois] }); avisa && avisa(); };
    eu.topo = () => passos[pos - 1] || null;
    eu.trocaTopo = depois => { passos[pos - 1].t[1] = depois; passos.length = pos; avisa && avisa(); };
    eu.cancela = () => { if (!ab) return; const m = ab.m; m.altura.set(ab.H); m.chaoA.set(ab.A); m.chaoB.set(ab.B); m.pele = ab.P; for (const c of LI) m[c] = ab[c]; ab = null; };
    const anda = (m, p, k) => { if (p.mais) for (const f of k ? p.mais : p.mais.slice().reverse()) f(k); if (p.f) { p.f(k); avisa && avisa(); return { x0: 0, y0: 0, x1: 0, y1: 0 }; } if (p.o) return andaMundo(m, p, k); if (p.t) { avisa && avisa(); return { mapa: p.t[k] }; } if (p.cj) { p.cj.andares = { ...p.c[k].andares }; for (const z in p.cj.andares) { p.cj.andares[z].cj = p.cj; if (p.c[k].nomes) p.cj.andares[z].andar = p.c[k].nomes[z]; } avisa && avisa(); return { mapa: p.c[k].mapa }; } if (p.r) cola(m, p.r, k ? p.d : p.a); for (const c of LI) m[c] = p[c][k]; avisa && avisa(); return p.r || { x0: 0, y0: 0, x1: 0, y1: 0 }; };
    eu.desfaz = m => pos > 0 ? anda(m, passos[--pos], 0) : null;
    eu.refaz = m => pos < passos.length ? anda(m, passos[pos++], 1) : null;
    // em que andar aconteceu o próximo passo, para ir até lá antes de desfazer
    eu.andar = k => { const p = k < 0 ? passos[pos - 1] : passos[pos]; return !p || p.o || p.cj ? undefined : p.f ? p.z && p.z[k < 0 ? 0 : 1] : p.t ? p.t[0].z : p.z; };
    // algum passo guarda este conjunto de andares por dentro? Então ele não pode ser trocado por uma cópia relida
    eu.segura = cj => passos.some(p => p.f || p.mais || p.cj === cj || p.t && p.t.some(m => m.cj === cj));
    eu.proximo = k => (k < 0 ? passos[pos - 1] : passos[pos]) || null;
    eu.pode = () => [pos > 0, pos < passos.length]; eu.limpa = () => { passos = []; pos = 0; ab = null; avisa && avisa(); };
    return eu;
  };

  // ---------- arquivo
  const paraB64 = u8 => new Promise((ok, no) => { const f = new FileReader(); f.onload = () => ok(String(f.result).split(',')[1] || ''); f.onerror = no; f.readAsDataURL(new Blob([u8])); });
  const deB64 = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  const passa = async (u8, F) => new Uint8Array(await new Response(new Blob([u8]).stream().pipeThrough(new F('gzip'))).arrayBuffer());
  // separa os canais e guarda diferenças: comprime bem melhor
  const plano = (v, n, o) => { const s = new Uint8Array(n); let p = 0; for (let i = 0; i < n; i++) { const x = v[i * 4 + o]; s[i] = x - p; p = x; } return s; };
  const desplano = (s, v, o) => { let p = 0; for (let i = 0; i < s.length; i++) { p = (p + s[i]) & 255; v[i * 4 + o] = p; } };
  const plano2 = (v, n) => { const s = new Uint8Array(n * 2); for (let c = 0; c < 2; c++) { let p = 0; for (let i = 0; i < n; i++) { const x = v[i * 2 + c]; s[c * n + i] = x - p; p = x; } } return s; };
  // um mapa com andares leva todos: o térreo na frente, como sempre foi, e os outros numa lista
  M.empacota = async function (m) {
    const A = m.cj && m.cj.andares, zs = A ? Object.keys(A).map(Number).sort((a, b) => Math.abs(a) - Math.abs(b) || b - a) : [];
    if (zs.length < 2 && !(m.cj && m.cj.id)) return empacota1(m); const j = await empacota1(A[zs[0]]); j.conjunto = { id: m.cj.id, nome: m.cj.nome || '', ...(m.cj.predios && m.cj.predios.length ? { predios: m.cj.predios } : {}) }; j.aberto = m.z; j.andares = []; for (const z of zs.slice(1)) j.andares.push(await empacota1(A[z])); return j;
  };
  M.desempacota = async function (j) {
    const m = await desempacota1(j); if (!j.conjunto) return m; const cj = { id: txt(j.conjunto.id, 40) || M.novoId('c'), nome: txt(j.conjunto.nome, 60), andares: { [m.z]: m }, predios: M.limpaPredios ? M.limpaPredios(j.conjunto.predios) : [] }; m.cj = cj;
    for (const q of (Array.isArray(j.andares) ? j.andares : []).slice(0, 40)) { const n = await desempacota1(q); if (n.cenario !== m.cenario || cj.andares[n.z]) continue; n.cj = cj; cj.andares[n.z] = n; } return cj.andares[j.aberto | 0] || m;
  };
  const empacota1 = async function (m) {
    const n = m.l * m.a, H = new Uint8Array(n * 2); let p = 0; for (let i = 0; i < n; i++) { const x = Math.round(M.lim(m.altura[i], -8, 8) * 2000), d = (x - p) & 65535; p = x; H[i] = d & 255; H[n + i] = d >> 8; }
    const T = new Uint8Array(n * 10); T.set(H); for (let c = 0; c < 4; c++) { T.set(plano(m.chaoA, n, c), n * (2 + c)); T.set(plano(m.chaoB, n, c), n * (6 + c)); }
    return { formato: 'mapa-rpg', versao: 2, nome: m.nome || '', cenario: m.cenario, tipo: m.tipo, semente: m.semente, larg: m.larg, alt: m.alt, luz: m.luz, ajustes: m.ajustes, paredes: m.paredes.map(w => [w.x1, w.y1, w.x2, w.y2, w.t, ...M.discoMuro(w)]), pecas: m.pecas.map(o => [o.p, +o.x.toFixed(3), +o.y.toFixed(3), +o.g.toFixed(3), +o.e.toFixed(3), o.f ? 1 : 0, ...(o.t || o.z ? [o.t || 0] : []), ...(o.z ? [+o.z.toFixed(3)] : [])]), camadas: await paraB64(await passa(T, CompressionStream)), ...(M.temPele(m.pele) ? { pele: await paraB64(await passa(m.pele, CompressionStream)) } : {}), ...(m.nomes.length ? { nomes: m.nomes } : {}), ...(m.seres.length ? { seres: m.seres } : {}), ...(m.portais.length ? { portais: m.portais } : {}), ...(m.veu ? { veu: M.veuDisco(m.veu) } : {}), ...(m.cj ? { z: m.z, andar: m.andar, ox: m.ox, oy: m.oy } : {}), ...(m.clima ? { ambiente: m.ambiente, clima: await paraB64(await passa(m.clima, CompressionStream)) } : {}), ...(m.sombra ? { sombra: await paraB64(await passa(m.sombra, CompressionStream)) } : {}), ...(m.masc ? { ox: m.ox, oy: m.oy, regioes: m.regioes, masc: await paraB64(await passa(plano2(m.masc, n), CompressionStream)) } : {}) };
  };
  const desempacota1 = async function (j) {
    if (!j || j.formato !== 'mapa-rpg' || !M.TEMAS[j.cenario]) throw new Error('Esse arquivo não é um mapa daqui.');
    if (!(Number.isInteger(j.larg) && Number.isInteger(j.alt) && j.larg >= 8 && j.alt >= 8 && Math.max(j.larg, j.alt) <= 400 && j.larg * j.alt <= 4e4)) throw new Error('O tamanho do mapa no arquivo não faz sentido.');
    const m = M.novoMapa(j), n = m.l * m.a, T = await passa(deB64(j.camadas), DecompressionStream); if (T.length !== n * 10) throw new Error('O arquivo parece incompleto.');
    let p = 0; for (let i = 0; i < n; i++) { p = (p + (T[i] | T[n + i] << 8)) << 16 >> 16; m.altura[i] = p / 2000; } for (let c = 0; c < 4; c++) { desplano(T.subarray(n * (2 + c), n * (3 + c)), m.chaoA, c); desplano(T.subarray(n * (6 + c), n * (7 + c)), m.chaoB, c); }
    if (j.masc) { const K = await passa(deB64(j.masc), DecompressionStream); if (K.length !== n * 2) throw new Error('O arquivo parece incompleto.'); m.masc = new Uint8Array(n * 2); for (let c = 0; c < 2; c++) { let q = 0; for (let i = 0; i < n; i++) m.masc[i * 2 + c] = q = (q + K[c * n + i]) & 255; } m.regioes = Array.isArray(j.regioes) ? j.regioes : []; }
    if (j.clima) { const K = await passa(deB64(j.clima), DecompressionStream); if (K.length !== m.larg * m.alt * M.POR_C * M.POR_C * 4) throw new Error('O arquivo parece incompleto.'); m.clima = K; m.ambiente = M.CLIMAS[j.ambiente] ? j.ambiente : ''; }
    if (j.sombra) { const K = await passa(deB64(j.sombra), DecompressionStream); if (K.length !== m.larg * m.alt * M.POR_C * M.POR_C * 2) throw new Error('O arquivo parece incompleto.'); for (let i = 0; i < K.length; i += 2) if (K[i] >= M.SOMBRA_ORD.length) K[i] = K[i + 1] = 0; m.sombra = K; }
    if (j.pele) { const K = await passa(deB64(j.pele), DecompressionStream); if (K.length !== n) throw new Error('O arquivo parece incompleto.'); m.pele = M.limpaPele(K); }
    const N = v => Number.isFinite(+v) ? +v : 0;
    m.nomes = (Array.isArray(j.nomes) ? j.nomes : []).slice(0, 900).filter(q => q && (q.k === 'divisa' ? Array.isArray(q.pts) : M.LETRA[q.k])).map(q => ({ k: q.k, t: String(q.t || '').slice(0, 60), x: N(q.x), y: N(q.y), ...(q.e ? { e: M.lim(N(q.e), .3, 4) } : {}), ...(q.pts ? { pts: q.pts.map(p => [N(p[0]), N(p[1])]) } : {}) }));
    m.seres = M.limpaSeres(j.seres); m.portais = M.limpaPortais(j.portais); m.veu = M.limpaVeu(j.veu); m.z = Math.round(M.lim(N(j.z), -20, 40)); m.andar = txt(j.andar, 40); m.cj = null; m.ox = Math.round(+j.ox) || 0; m.oy = Math.round(+j.oy) || 0;
    m.nome = String(j.nome || ''); m.luz = { hora: N(j.luz && j.luz.hora), nevoa: M.lim(N(j.luz && j.luz.nevoa), 0, 1), chuva: M.lim(N(j.luz && j.luz.chuva), 0, 1) }; m.paredes = (j.paredes || []).map(w => M.limpaMuro({ x1: N(w[0]), y1: N(w[1]), x2: N(w[2]), y2: N(w[3]), t: N(w[4]) }, w[5], w[6])); m.pecas = (j.pecas || []).map(o => ({ p: String(o[0]), x: N(o[1]), y: N(o[2]), g: N(o[3]), e: M.lim(N(o[4]) || 1, .1, 5), f: !!o[5], ...(o[6] ? { t: +o[6] === 2 ? 2 : 1 } : {}), ...(o[7] ? { z: N(o[7]) } : {}) })); return m;
  };

  /* ---------- mundos prontos (T-081): o esqueleto do planeta que este aparelho já calculou. É só atalho: a semente refaz tudo, e quem não tem disco segue sem ele.
     Fica num banco à parte, para não misturar com os mapas da pessoa. A chave leva o texto do gerador: gerador novo não usa mundo velho. */
  const MB = 4; let mb = null, marca = ''; const conta = t => { let h = 0x811c9dc5; for (let i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
  const chaveM = p => { marca = marca || conta(String(GENESE)); return [marca, p.pn ? conta(p.pn) : '', p.k].join('|'); }, abreM = () => mb || (mb = new Promise((ok, no) => { const r = indexedDB.open('mapas-rpg-mundos', 1); r.onupgradeneeded = () => r.result.createObjectStore('mundos', { keyPath: 'id' }); r.onsuccess = () => ok(r.result); r.onerror = r.onblocked = () => no(r.error || new Error('sem disco')); }));
  const pedeM = async (modo, f) => { const b = await abreM(); return new Promise((ok, no) => { const t = b.transaction('mundos', modo), r = f(t.objectStore('mundos')); t.oncomplete = () => ok(r && r.result); t.onerror = t.onabort = () => no(t.error); }); }, ordem = l => { const C = window.CARGA; if (!C) return []; if (l) C.poe('mundos', l); return l || C.le('mundos') || []; };
  M.mundos = {
    async pega(p) { try { const id = chaveM(p), r = await pedeM('readonly', s => s.get(id)); if (!r || !r.D || r.D.sem !== p.sem || !r.D.lugares) return null; ordem([...ordem().filter(k => k !== id), id]); return r.D; } catch (e) { return null; } },
    // os últimos MB ficam; o resto sai, e com ele o que é de um gerador antigo
    async poe(p, D) { try { const id = chaveM(p), l = [...ordem().filter(k => k !== id && k.startsWith(marca)), id].slice(-MB); await pedeM('readwrite', s => { const r = s.put({ id, D }); s.getAllKeys().onsuccess = e => { for (const k of e.target.result) if (!l.includes(k)) s.delete(k); }; return r; }); ordem(l); } catch (e) { /* disco cheio ou proibido: o mundo nasce de novo na próxima vez */ } },
    quantos: () => ordem().length,
    async limpa() { try { await pedeM('readwrite', s => s.clear()); ordem([]); } catch (e) { /* nada guardado */ } }
  };

  // ---------- guarda no navegador (IndexedDB)
  let bd = null;
  const abre = () => bd || (bd = new Promise((ok, no) => { const r = indexedDB.open('mapas-rpg', 2); r.onupgradeneeded = () => { for (const n of ['mapas', 'quadras']) if (!r.result.objectStoreNames.contains(n)) r.result.createObjectStore(n, { keyPath: 'id' }); }; r.onsuccess = () => { r.result.onversionchange = () => { r.result.close(); bd = null; }; ok(r.result); }; r.onerror = () => { bd = null; no(r.error); }; }));
  const pede = async (modo, f, onde = 'mapas') => { const b = await abre(); return new Promise((ok, no) => { const t = b.transaction(onde, modo), r = f(t.objectStore(onde)); t.oncomplete = () => ok(r && r.result); t.onerror = t.onabort = () => no(t.error); }); };
  M.guarda = { poe: x => pede('readwrite', s => s.put(x)), pega: id => pede('readonly', s => s.get(id)), lista: () => pede('readonly', s => s.getAll()), tira: id => pede('readwrite', s => s.delete(id)),
    // quadras do mundo aberto: cada uma é um registro, então guardar custa só o que mudou
    poeQuadras: (w, l) => pede('readwrite', s => { l.forEach(q => s.put({ ...q, id: w + '/' + q.k })); }, 'quadras'), pegaQuadras: w => pede('readonly', s => s.getAll(IDBKeyRange.bound(w + '/', w + '0', false, true)), 'quadras'), soQuadras: w => pede('readwrite', s => { const l = [...new Set([].concat(w).map(String))].sort(); s.delete(IDBKeyRange.upperBound(l[0] + '/', true)); for (let i = 1; i < l.length; i++) if (l[i - 1] + '0' < l[i] + '/') s.delete(IDBKeyRange.bound(l[i - 1] + '0', l[i] + '/', false, true)); s.delete(IDBKeyRange.lowerBound(l[l.length - 1] + '0')); }, 'quadras') };
});
