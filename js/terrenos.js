/* Terrenos especiais: a cidade que nasce dentro de uma serra, de uma floresta, do mar ou no céu.
   Cada um mora no seu arquivo (js/cidade-<id>.js) e entra aqui com M.novoTerreno({ ... }). Quem escolhe os lugares é a tabela TERRENO, em js/genese.js.
   O contrato inteiro está em prototipos/cidades/terreno/GANCHO.md. Mundo sem a marca doc.planeta.cidades não passa por nada disto. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q, lim = M.lim, PARES = ['altura', 'chaoA', 'chaoB', 'pesoC', 'pesoH'];
  M.TERRENOS = {};
  M.novoTerreno = t => { const o = { nome: t.id, folhas: {}, trocas: {}, raio: () => 90, limpa: l => o.raio(l) + 36, planta: (e, vive) => M.plantaTerreno(o, e, vive), ...t }; M.TERRENOS[t.id] = o; return o; };
  M.terrenoDe = o => (o && o.terreno && M.TERRENOS[o.terreno]) || null;
  // altura do chão que não cabe em m.altura (ilha no céu, fundo do mar): T.chao(m, lugar, x, y, h) recebe a altura comum e devolve a de verdade. Roda por peça e a cada movimento do ponteiro: só leitura de grade pronta
  M.chaoTerreno = (m, x, y, h) => { if (!m.terrenos) return h; for (const l of m.terrenos) { const f = M.TERRENOS[l.id].chao; if (f) h = f(m, l, x, y, h); } return h; };

  // ---------- a conta pesada roda no trabalhador (js/obreiro.js), com a mesma receita dos mapas soltos
  M.OFICIOS = M.OFICIOS || {};
  M.OFICIOS.terreno = (pac, id, e) => { const d = M.TERRENOS[id].gera(e, pac); d.leva = PARES.filter(k => d[k]).concat(d.leva || []); return d; };

  /* A planta comum: recebe o que gera() devolveu e responde como a cidade grande de js/capitais.js responde (pinta, manda, lista...).
     d: { L, altura, chaoA, chaoB, pesoC, pesoH, pecas, ... } numa janela de L x L quadrados com o lugar no meio, Q amostras por quadrado. */
  M.plantaTerreno = async (T, e, vive) => {
    const { pac, ...leve } = e, d = await M.obreiro('terreno', pac, T.id, leve); if (vive && !vive()) return null;
    if (M.trocaPecas && T.arruma) T.arruma(d, e); return M.vestePlanta(T, d, e);
  };
  M.vestePlanta = (T, d, e) => {
    const L = d.L, C = L / 2, l = L * Q, LT = 16, pecas = d.pecas || [], qi = new Map(), g = d.grosso, raio = d.raio || T.raio(e), B = Math.ceil(Math.max(C, g ? g.p * (g.n - 1) / 2 : 0, raio)), i4 = d.livra, chave = (x, y) => Math.floor(y / LT) * 4096 + Math.floor(x / LT);
    for (const p of pecas) { const k = chave(p.x, p.y); if (!qi.has(k)) qi.set(k, []); qi.get(k).push(p); }
    const em = (v, x, y) => { const i = (x + C) * Q | 0, j = (y + C) * Q | 0; return i < 0 || j < 0 || i >= l || j >= l ? 0 : v[j * l + i]; };
    // relevo em volta, mais grosso que o do meio: altura h e peso w numa grade de passo p, contada do centro
    const anel = (x, y, v) => { const a = lim(x / g.p + (g.n - 1) / 2, 0, g.n - 1.001), b = lim(y / g.p + (g.n - 1) / 2, 0, g.n - 1.001), i = a | 0, j = b | 0, u = a - i, w = b - j, k = j * g.n + i; return (v[k] * (1 - u) + v[k + 1] * u) * (1 - w) + (v[k + g.n] * (1 - u) + v[k + g.n + 1] * u) * w; };
    // X, Y: onde fica o canto do mapa m, contado do centro do lugar
    const pinta = (m, X, Y, x0 = 0, y0 = 0, x1 = m.larg, y1 = m.alt) => {
      const a0 = Math.max(x0, Math.ceil(-B - X)), a1 = Math.min(x1, Math.floor(B - X)), b0 = Math.max(y0, Math.ceil(-B - Y)), b1 = Math.min(y1, Math.floor(B - Y)); if (a1 <= a0 || b1 <= b0) return;
      if (g) for (let j = b0 * Q; j < b1 * Q; j++) for (let i = a0 * Q; i < a1 * Q; i++) { const x = X + (i + .5) / Q, y = Y + (j + .5) / Q, w = anel(x, y, g.w); if (w > .002) { const k = j * m.l + i; m.altura[k] = m.altura[k] * (1 - w) + anel(x, y, g.h) * w; } }
      const c0 = Math.max(a0 * Q, Math.round((-C - X) * Q)), c1 = Math.min(a1 * Q, Math.round((C - X) * Q)), d0 = Math.max(b0 * Q, Math.round((-C - Y) * Q)), d1 = Math.min(b1 * Q, Math.round((C - Y) * Q)), ox = Math.round((X + C) * Q), oy = Math.round((Y + C) * Q);
      for (let j = d0; j < d1; j++) for (let i = c0; i < c1; i++) { const k = j * m.l + i, q = (j + oy) * l + i + ox; { let e = 0; const n = c1 - i; while (e < n && d.pesoH[q + e] === 255 && d.pesoC[q + e] === 255) e++; if (e > 7) { m.altura.set(d.altura.subarray(q, q + e), k); m.chaoA.set(d.chaoA.subarray(q * 4, (q + e) * 4), k * 4); m.chaoB.set(d.chaoB.subarray(q * 4, (q + e) * 4), k * 4); i += e - 1; continue; } } /* onde o lugar manda sozinho a linha vai inteira, sem conta */ const h = d.pesoH[q], w = d.pesoC[q], o = k * 4, s = q * 4; if (h === 255) m.altura[k] = d.altura[q]; else if (h) m.altura[k] += (d.altura[q] - m.altura[k]) * h / 255; if (!w) continue; const u = w / 255; for (let c = 0; c < 4; c++) { m.chaoA[o + c] += (d.chaoA[s + c] - m.chaoA[o + c]) * u; m.chaoB[o + c] += (d.chaoB[s + c] - m.chaoB[o + c]) * u; } }
      if (T.pinta) T.pinta(m, X, Y, d, e);
    };
    const manda = (x, y) => { if (!i4) return Math.hypot(x, y) < raio * .9; const i = Math.floor(x + i4.n / 2), j = Math.floor(y + i4.n / 2); return i >= 0 && j >= 0 && i < i4.n && j < i4.n && !!i4.d[j * i4.n + i]; };
    const lista = (x0, y0, x1, y1) => { const r = []; for (let j = Math.floor(y0 / LT); j * LT < y1; j++) for (let i = Math.floor(x0 / LT); i * LT < x1; i++) for (const p of qi.get(j * 4096 + i) || []) if (p.x > x0 && p.y > y0 && p.x < x1 && p.y < y1) r.push(p); return r; };
    const muro = (x, y) => em(d.pesoC, x, y) / 127.5 - 1; // para a prévia de longe: positivo onde o chão é do lugar
    return { g: 1, terreno: T.id, dados: d, B, raio, calca: 'pedra', pecas, paredes: d.paredes || [], predios: d.predios || [], portais: d.portais || [], extra: d.extra || [0, 0, 0, 0], muro, agua: () => 9, rua: () => 9, ladrilho: () => 0, pinta, manda, lista, dentro: (x, y) => muro(x, y) > 0,
      pal: { X: -C, Y: -C, x0: 0, y0: 0, x1: L, y1: L, m: { l, a: l, larg: L, alt: L, altura: d.altura, chaoA: d.chaoA, chaoB: d.chaoB, clima: null, sombra: null } } };
  };

  // ---------- desenho: o mapa que tem um terreno usa uma cópia do sombreador com as trocas daquele terreno. Os outros mapas usam o de sempre, sem uma linha a mais
  const MAX = 4, ORD = () => Object.keys(M.TERRENOS); M.falhasTroca = [];
  const cab = () => ORD().map((id, i) => `#define T_${id.toUpperCase()} ${i}`).join('\n') + `
uniform vec4 uLug[${MAX}],uLux[${MAX}]; // lugar: centro (em quadrados do mapa), raio, qual terreno; uLux: quatro números livres (planta.extra)
float noLugar(int t,vec2 p,float beira){ float w=0.; for(int i=0;i<${MAX};i++){ vec4 L=uLug[i]; if(L.z>0.&&int(L.w+.5)==t) w=max(w,1.-smoothstep(L.z-beira,L.z,length(p-L.xy))); } return w; }
vec4 doLugar(int t,vec2 p){ vec4 r=vec4(0.); float m=1e9; for(int i=0;i<${MAX};i++){ vec4 L=uLug[i]; float d=length(p-L.xy)-L.z; if(L.z>0.&&int(L.w+.5)==t&&d<m){ m=d; r=uLux[i]; } } return r; }
`;
  const poeCab = s => { const i = s.search(/^[^/\n]*\b(uniform|in|out|layout|void main)\b/m), j = s.indexOf('precision'), k = Math.max(0, s.indexOf('\n', j) + 1); return i < 0 ? s : s.slice(0, Math.max(i, k)) + cab() + s.slice(Math.max(i, k)); };
  // qual: 'motor' ou 'inclinado'. Devolve [vs, fs] trocados, ou nada se nenhum terreno mexe neste programa
  M.trocaTerreno = (qual, nome, vs, fs, ids) => {
    let mexeu = false; for (const id of ids) { const t = (M.TERRENOS[id].trocas || {})[qual] || {}, l = t[nome === 'terrenoP' ? 'terreno' : nome.replace(/^(modelo|pele|casa)C(?=S?$)/, '$1')] || []; for (const [de, pa] of l) { mexeu = true; const a = fs.includes(de), b = vs.includes(de); if (a) fs = fs.split(de).join(pa); if (b) vs = vs.split(de).join(pa); if (!a && !b) { const f = `${qual}.${nome} (${id}): ${de.slice(0, 70)}`; if (!M.falhasTroca.includes(f)) { M.falhasTroca.push(f); console.warn('Troca de terreno sem alvo: ' + f); } } } }
    return mexeu ? [vs.includes('uLug') || !/noLugar|doLugar/.test(vs) ? vs : poeCab(vs), poeCab(fs)] : null;
  };
  /* Um gerente por motor. fontes[nome] = [vs, fs]; compila(chave, vs, fs) entra na lista de programas dele */
  M.variantes = (qual, fontes, compila, feita) => {
    const tem = new Map(), eu = {}; const acha = (nome, ids) => { const k = nome + '@' + ids; if (!tem.has(k)) { const f = fontes[nome], r = f && M.trocaTerreno(qual, nome, f[0], f[1], ids); tem.set(k, r ? (compila(k, r[0], r[1]), k) : null); } return tem.get(k); };
    const ids = l => [...new Set(l.map(o => o.id))].filter(i => M.TERRENOS[i]).sort();
    eu.nome = (nome, l) => (l && l.length && acha(nome, ids(l))) || null;
    eu.aquece = id => { if (M.TERRENOS[id]) for (const n in fontes) acha(n, [id]); }; // começa a compilar antes de precisar
    eu.pronta = async (id, teto = 6000) => { if (!feita || !M.TERRENOS[id]) return; for (const t0 = performance.now(); performance.now() - t0 < teto;) { if (Object.keys(fontes).every(n => { const k = tem.get(n + '@' + id); return !k || feita(k); })) return; await new Promise(r => setTimeout(r, 40)); } }; // a placa compila em segundo plano; quem monta o lugar espera aqui, sem travar o voo
    eu.valores = l => { const a = new Float32Array(MAX * 4), b = new Float32Array(MAX * 4), o = ORD(); l.slice(0, MAX).forEach((q, i) => { a.set([q.x, q.y, q.r, o.indexOf(q.id)], i * 4); b.set(q.extra || [0, 0, 0, 0], i * 4); }); return { uLug: a, uLux: b }; };
    return eu;
  };
});
