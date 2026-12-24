/* Cidade, casas e castelo na serra (T-067). Contrato em prototipos/cidades/terreno/GANCHO.md.
   O relevo vem primeiro, e é o do mundo: a encosta sobe para o lado que o mundo sobe e se dobra onde ele se dobra. A cidade lê essa encosta, corta
   patamares onde ela deixa, segura o corte com muro, liga um patamar ao outro com ladeira em ziguezague e escadaria, e encosta as casas no desnível.
   Tudo roda no trabalhador, numa janela com o lugar no meio; em volta dela, um morro mais grosso leva a serra até o chão do mundo. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q, GR = 4, DEG = 1.6, PI = Math.PI, { lim, mis, sua } = M, hip = (a, b) => Math.sqrt(a * a + b * b); // Math.hypot é dez vezes mais lenta
  /* O que cada cenário constrói na encosta. fundo: quanto o patamar cresce, porque casa de 1920 e casa de hoje são mais fundas que a medieval.
     O muro de arrimo, a escadaria e a ladeira são os mesmos em todos: pedra é pedra */
  const VESTE = {
    dnd: { fundo: 0, rico: { mansao: 2, solar_serra: 4, casa_serra: 4 }, medio: { casa_serra: 8, sobrado: 2, solar_serra: .5 }, pobre: { casebre: 7, cabana: 2, casa_serra: 1 }, oficio: { casa_serra: 5, sobrado: 2, casebre: 1.5 },
      lojas: ['taverna', 'estalagem', 'ferraria', 'armeiro', 'boticario', 'loja_magia', 'livraria', 'joalheiro', 'alfaiate', 'padaria', 'acougue', 'banco', 'guilda', 'armazem'], vale: ['estabulo', 'armazem', 'estalagem'], baixa: ['quartel', 'ferraria', 'armazem'], ponta: ['casa_serra_1', 'casa_serra_3', 'casa_serra_5', 'casa_serra_4', 'casebre_1', 'casebre_2'],
      templo: ['templo_sol', 'templo_colunas', 'templo_noite', 'templo_forja'], capela: ['igreja', 'capela'], centro: ['fonte_grande', 'fonte_grande', 'est_rei', 'est_heroi'], bancas: ['banca_frutas', 'banca_peixe', 'banca_panos', 'banca_armas', 'banca_pocoes', 'banca_ceramica', 'banca_especiarias', 'banca_paes'], ponte: 'ponte_pedra', luz: 'lampiao',
      alto: ['banco_rua', 'canteiro', 'arbusto', 'barril', 'banco_rua', 'canteiro'], baixo: ['barril', 'caixote', 'carroca', 'feno', 'lenha', 'banco_rua', 'poco'], quintal: ['barril', 'caixote', 'lenha', 'varal'] },
    cthulhu: { fundo: 1.3, rico: { casarao: 8 }, medio: { casarao: 5, casebre: 3 }, pobre: { casebre: 7, galpao: 2 }, oficio: { casebre: 5, casarao: 2, galpao: 2 }, lojas: ['galpao', 'casarao_3', 'casarao_1'], vale: ['galpao'], baixa: ['galpao'], ponta: ['casebre_1', 'casebre_2'],
      templo: ['igreja'], capela: ['cripta'], centro: ['monolito_1', 'poco', 'idolo'], bancas: [], ponte: 'ponte', luz: 'lampiao', alto: ['lampiao', 'arbusto', 'lapide_1', 'carro_1'], baixo: ['barril', 'caixote', 'carro_1', 'carro_2', 'poco', 'redes'], quintal: ['barril', 'caixote', 'lapide_2', 'lapide_3'] },
    moderno: { fundo: 1.9, rico: { casa: 8 }, medio: { casa: 7, loja: 1 }, pobre: { casa: 5, garagem: 2 }, oficio: { casa: 5, loja: 3 }, lojas: ['loja_1', 'loja_2', 'loja_1', 'loja_2'], vale: ['posto'], baixa: ['celeiro'], ponta: ['garagem', 'casa_1', 'casa_2'],
      templo: [], capela: [], centro: ['mesa_jardim', 'flores_1'], bancas: [], ponte: 'ponte', luz: 'poste', alto: ['banco', 'flores_1', 'arbusto', 'banco', 'carro_2'], baixo: ['carro_1', 'caminhonete', 'lixeira', 'banco', 'flores_2'], quintal: ['mesa_jardim', 'flores_1', 'flores_2', 'cerca_viva'] }
  };
  const BORDA = { arrimo: .40, contraforte: .42, baluarte: .30, escadaria: 1.28, mirante: .55, guincho: .75, cascata: .45, salao: .9, mina: .8 };
  const RUA = 1.2;                                                         // meia largura da rua principal

  // distância exata (em quadrados) até a célula marcada mais próxima
  function longe(l, a, marca) {
    const INF = 1e12, d = new Float64Array(l * a), n = Math.max(l, a), f = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1);
    const um = (o, p, n) => { for (let i = 0; i < n; i++) f[i] = d[o + i * p]; let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF; for (let q = 1; q < n; q++) { let s; for (; ;) { const r = v[k]; s = (f[q] + q * q - f[r] - r * r) / (2 * q - 2 * r); if (s > z[k] || !k) break; k--; } if (s <= z[k]) s = z[k]; k++; v[k] = q; z[k] = s; z[k + 1] = INF; } k = 0; for (let q = 0; q < n; q++) { while (z[k + 1] < q) k++; const r = v[k]; d[o + q * p] = (q - r) * (q - r) + f[r]; } };
    for (let i = 0; i < d.length; i++) d[i] = marca(i) ? 0 : 1e9; for (let x = 0; x < l; x++) um(x, l, a); for (let y = 0; y < a; y++) um(y * l, 1, l); const r = new Float32Array(l * a); for (let i = 0; i < r.length; i++) r[i] = Math.sqrt(d[i]) / GR; return r;
  }
  class Fila { constructor() { this.k = []; this.v = []; } get n() { return this.k.length; } poe(k, v) { const K = this.k, V = this.v; let i = K.length; K.push(k); V.push(v); while (i) { const p = (i - 1) >> 1; if (K[p] <= k) break; K[i] = K[p]; V[i] = V[p]; i = p; } K[i] = k; V[i] = v; } tira() { const K = this.k, V = this.v, r = [K[0], V[0]], k = K.pop(), v = V.pop(), n = K.length; if (n) { let i = 0; for (; ;) { let c = 2 * i + 1; if (c >= n) break; if (c + 1 < n && K[c + 1] < K[c]) c++; if (K[c] >= k) break; K[i] = K[c]; V[i] = V[c]; i = c; } K[i] = k; V[i] = v; } return r; } }
  // caminho mais barato na grade; custo(i) <= 0 não passa
  function trilha(l, a, de, ate, custo) {
    const D = new Float32Array(l * a).fill(1e9), P = new Int32Array(l * a).fill(-1), F = new Fila(); D[de] = 0; F.poe(0, de);
    while (F.n) { const [d, i] = F.tira(); if (d > D[i]) continue; if (i === ate) break; const x = i % l, y = i / l | 0; for (let q = 0; q < 8; q++) { const X = x + [1, -1, 0, 0, 1, 1, -1, -1][q], Y = y + [0, 0, 1, -1, 1, -1, 1, -1][q]; if (X < 0 || Y < 0 || X >= l || Y >= a) continue; const j = Y * l + X, c = custo(j); if (c <= 0) continue; const n = Math.fround(d + c * (q > 3 ? 1.4142 : 1)); if (n < D[j]) { D[j] = n; P[j] = i; F.poe(n, j); } } }
    if (D[ate] > 1e8) return null; const r = []; for (let i = ate; i >= 0; i = P[i]) r.push([(i % l + .5) / GR, ((i / l | 0) + .5) / GR]); return r.reverse();
  }
  const comp = p => { let s = 0; for (let i = 1; i < p.length; i++) s += hip(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s; };
  function passos(p, d) { const L = comp(p), n = Math.max(1, Math.round(L / d)), r = []; let i = 1, s = 0; for (let k = 0; k <= n; k++) { const t = L * k / n; while (i < p.length - 1 && s + hip(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) < t) { s += hip(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); i++; } const e = hip(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]) || 1, u = lim((t - s) / e, 0, 1); r.push([mis(p[i - 1][0], p[i][0], u), mis(p[i - 1][1], p[i][1], u)]); } return r; }
  function amacia(p, v) { for (let k = 0; k < v; k++) p = p.map((q, i) => i && i < p.length - 1 ? [(p[i - 1][0] + 2 * q[0] + p[i + 1][0]) / 4, (p[i - 1][1] + 2 * q[1] + p[i + 1][1]) / 4] : q); return p; }


  // ================= 1. a encosta: o rumo, as dobras e a mata vêm do relevo do mundo; o tamanho dos degraus, do porte e do sorteio
  function encosta(e, pac) {
    const ve = VESTE[e.cen] || VESTE.dnd, fu = ve.fundo, vila = e.porte === 'casas', forte = e.porte === 'castelo', L = vila ? 100 : forte ? 108 : 124, R = L / 2, raio = vila ? 92 : forte ? 104 : 118;
    const m = M.novoMapa({ cenario: e.cen, tipo: 'cidade', semente: 'serra' + e.sem, larg: L, alt: L }), S = M.Sorte(e.sem + 4611), N = M.Ruido(e.sem + 17), LG = L * GR, AG = LG, NG = LG * AG, cx = R, cy = R; N.n = N;
    const falta = new Set(), poe = (p, x, y, g = 0, e = 1, f = false) => { if (!pac.por[p]) { falta.add(p); return null; } const q = { p, x, y, g, e, f }; m.pecas.push(q); return q; }, fam = f => pac.fam[f] ? S.um(pac.fam[f]).id : null, tem = id => !!pac.por[id];
    const K = M.CLIMAS && M.CLIMAS[e.clima], misto = K && K.mistura ? K.mistura({ pinheiro: 3, carvalho: 1 }) : { pinheiro: 3, carvalho: 1 }, arvore = () => { const q = M.sorteiaFamilia(pac, misto, S); return q ? q.id : null; };
    // o plano que melhor acompanha o chão do mundo, e o quanto ele se desvia desse plano, medido em quadrados de encosta
    const V = e.relevo, nV = V.n, mV = (nV - 1) / 2; let sx = 0, sy = 0, s2 = 0, s1_ = 0, sa = 0; for (let j = 0; j < nV; j++) for (let i = 0; i < nV; i++) { const x = (i - mV) * V.p, y = (j - mV) * V.p, w = Math.exp(-(x * x + y * y) / 3200), a = V.A[j * nV + i]; sx += w * x * a; sy += w * y * a; s2 += w * x * x; s1_ += w; sa += w * a; }
    const gx = sx / s2, gy = sy / s2, gg = Math.max(hip(gx, gy), 1e-5), ux = gx / gg, uy = gy / gg, a0 = sa / s1_, dv = new Float32Array(nV * nV); for (let j = 0; j < nV; j++) for (let i = 0; i < nV; i++) dv[j * nV + i] = lim((V.A[j * nV + i] - a0 - gx * (i - mV) * V.p - gy * (j - mV) * V.p) / gg, -40, 40);
    let gm = 0; for (let j = 4; j < nV - 5; j++) for (let i = 4; i < nV - 5; i++) { const q = j * nV + i; gm = Math.max(gm, hip(dv[q + 1] - dv[q], dv[q + nV] - dv[q]) / V.p); } const fd = Math.min(1, .5 / Math.max(gm, .01));
    const naV = (F, x, y) => { const a = lim((x - cx) / V.p + mV, 0, nV - 1.001), b = lim((y - cy) / V.p + mV, 0, nV - 1.001), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * nV + i; return (F[k] * (1 - u) + F[k + 1] * u) * (1 - v) + (F[k + nV] * (1 - u) + F[k + nV + 1] * u) * v; };
    const naReta = (s, t) => [cx + s * ux - t * uy, cy + s * uy + t * ux], desvio = (x, y) => naV(dv, x, y) * fd; let dl = 0; for (let s = -20; s <= 30; s += 10) dl += desvio(...naReta(s, 18)) - desvio(...naReta(s, -18));

    // esqueleto: quantos patamares, onde fica a praça, onde a encosta vira penhasco. A grota abre do lado em que o mundo já afunda
    const lado = Math.abs(dl) > 1 ? -Math.sign(dl) : S.chance(.5) ? 1 : -1, grota = lado * (vila ? S.entre(9, 15) : S.entre(14, 22)), esporao = -lado * (forte ? S.entre(0, 4) : S.entre(4, 13));
    const cabe = vila || !M.castelo ? null : M.castelo.cabe(forte ? 12.2 : 8.6, 1.25, e.cen), rCas = cabe ? cabe.raio * 1.12 + .5 : forte ? 10.5 : 8; // o castelo é o de js/castelo-fora.js; a pedra cresce até caber a muralha com as torres
    const nv = vila ? S.int(3, 4) : forte ? 3 : fu ? S.int(4, 5) : S.int(5, 6), kPraca = forte ? 0 : S.int(1, vila ? 1 : 2), kPenha = !vila && !forte && kPraca + 2 < nv && S.chance(.6) ? S.int(kPraca + 2, nv - 1) : 0;
    const Z = [0], fund = []; for (let k = 1; k < nv; k++) Z.push(Z[k - 1] + (k === kPenha ? 2 : 1) * DEG); for (let k = 0; k < nv; k++) fund.push((k ? fu * 1.8 : fu) + (k === 0 ? (forte ? 15 : 11) : k === kPraca ? S.entre(14.5, 16.5) : k === nv - 1 ? (vila ? 13 : forte ? 37 : 21) : S.entre(10.2, 12.2)));
    const alc = fund.reduce((a, b) => a + b, 0), base = -alc / 2 - (vila ? 1 : 3), C = [base]; for (const f of fund) C.push(C[C.length - 1] + f); // C[k]: onde começa o patamar k; C[nv]: o paredão
    const leito = s => grota + 3.2 * N(s * .07 + 3, 9.5) + 1.3 * N(s * .19, 31.5), meia = vila ? S.entre(20, 25) : forte ? S.entre(19, 23) : S.entre(31, 35), s0 = -Math.sqrt(Math.max(100, (R - 13) ** 2 - grota * grota)), s1 = C[nv] + 3;
    const qDe = (x, y) => { const dx = x - cx, dy = y - cy, s = dx * ux + dy * uy, t = dx * -uy + dy * ux, al = sua(C[1] - 6, C[2], s); let q = s + desvio(x, y) + 2.8 * N.fbm(x / 25, y / 25, 2) + .9 * N(x / 7.5 + 50, y / 7.5); q -= 5.2 * Math.exp(-(((t - leito(lim(s, s0, s1))) / 6.5) ** 2)) * al; q += 5.5 * Math.exp(-(((t - esporao) / 11) ** 2)) * al; return q - 5 * sua(20, 44, Math.abs(t)) * al; };
    const cidDe = (x, y, q) => { const dx = x - cx, dy = y - cy, s = dx * ux + dy * uy, t = dx * -uy + dy * ux; return Math.min(meia + 4.5 * N.fbm(s / 13 + 7, 3.3 + Math.sign(t) * 9, 2) - Math.abs(t) - 5 * sua(C[nv - 1], C[nv], s), R - 11 - hip(dx, dy) + 2 * N(t / 9, s / 9 + 4), s - base + 7); };
    const s_ = new Float32Array(NG), t_ = new Float32Array(NG), cid = new Float32Array(NG); for (let j = 0; j < AG; j++) for (let i = 0; i < LG; i++) { const x = (i + .5) / GR, y = (j + .5) / GR, k = j * LG + i, q = s_[k] = qDe(x, y); t_[k] = (x - cx) * -uy + (y - cy) * ux; cid[k] = cidDe(x, y, q); }
    const G = (A, x, y) => { const a = lim(x * GR - .5, 0, LG - 1.001), b = lim(y * GR - .5, 0, AG - 1.001), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * LG + i; return (A[k] * (1 - u) + A[k + 1] * u) * (1 - v) + (A[k + LG] * (1 - u) + A[k + LG + 1] * u) * v; };

    // o castelo pede o ponto mais defensável: a crista do esporão, no último patamar, isolada por penhasco
    let cas = null; const f0 = forte ? 22 : 6.4, f1 = forte ? 26.5 : 9;
    if (cabe || !vila && pac.por.muralha) { let me = -1; for (let t = esporao - 9; t <= esporao + 9; t += 1) for (let s = C[nv - 1] - 12; s < C[nv] - 2; s += .5) { const [x, y] = naReta(s, t), q = G(s_, x, y); if (q < C[nv - 1] + f0 || q > C[nv - 1] + f1 || G(cid, x, y) < (forte ? rCas - 3 : rCas + .5)) continue; let cai = 0; for (let a = 0; a < 12; a++) { const X = x + Math.cos(a * PI / 6) * 11, Y = y + Math.sin(a * PI / 6) * 11; cai += lim(q - G(s_, X, Y), -4, 12); } const v = 60 + cai - Math.abs(t - esporao) * .6 + Math.abs(t - leito(s)) * .3; if (v > me) { me = v; cas = { x, y, s, t }; } } }
    const forma = (x, y) => { const dx = x - cas.x, dy = y - cas.y; if (dx * dx + dy * dy > 420) return -9; const s = (dx * ux + dy * uy) * (cabe ? 1.05 : 1.16), t = (dx * -uy + dy * ux) * (cabe ? .96 : .9), a = Math.atan2(s, t); return rCas * (1 + (cabe ? .05 : .13) * N(Math.cos(a) * 1.3 + 5, Math.sin(a) * 1.3)) - hip(s, t); };

    // a serra bruta: sobe atrás da cidade e desce até o chão do mundo antes do raio; onde o mundo tem rio, ela abre
    const pR = 4, nR = 2 * Math.ceil(raio / pR) + 3, dA = new Float32Array(nR * nR).fill(99); for (const r of e.rios || []) for (let i = 1; i < r.q.length; i++) { const [ax, ay] = r.q[i - 1], [bx, by] = r.q[i], w = mis(r.a, r.b, i / r.q.length); if (Math.min(Math.abs(ax), Math.abs(bx)) > raio + 30 || Math.min(Math.abs(ay), Math.abs(by)) > raio + 30) continue; for (let k = 0; k < dA.length; k++) dA[k] = Math.min(dA[k], M.distSeg((k % nR - (nR - 1) / 2) * pR, ((k / nR | 0) - (nR - 1) / 2) * pR, ax, ay, bx, by) - w); }
    const aAgua = (x, y) => { const a = lim((x - cx) / pR + (nR - 1) / 2, 0, nR - 1.001), b = lim((y - cy) / pR + (nR - 1) / 2, 0, nR - 1.001), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * nR + i; return (dA[k] * (1 - u) + dA[k + 1] * u) * (1 - v) + (dA[k + nR] * (1 - u) + dA[k + nR + 1] * u) * v; };
    const zPico = Z[nv - 1] + (forte ? 3 : 2) * DEG, r0 = R - 4, r1 = raio - 9;
    const relevo = (q, x, y) => {
      let k = 0, h; while (k < nv && q >= C[k + 1]) k++; if (q < C[1]) h = Z[1] * .55 * sua(C[1] - 5, C[1] + 3, q) ** 2; else if (k < nv) h = mis(Z[k], k + 1 < nv ? Z[k + 1] : Z[k] + 2.4, (q - C[k]) / fund[k]); else h = Z[nv - 1] + 2.4 + (q - C[nv]) * .55;
      const s = sua(C[1] - 2, C[2], q), c = N.crista(x / 24 + 5, y / 24, 3); h += s * (3.4 * c - 1.9 + .9 * N.fbm(x / 9, y / 9, 3)) + .1 * N.fbm(x / 9, y / 9, 3);
      if (q > C[nv] - 1.2) { const d = q - C[nv], alto = Z[nv - 1] + 3.2 + Math.max(0, d) * .34 + sua(0, 9, d) * 4.2 * (N.crista(x / 17 + 3, y / 17, 4) - .42), p = sua(-.9, .55, d + .5 * N.fbm(x * .7, y * .7, 3)) * sua(meia + 26, meia + 2, Math.abs((x - cx) * -uy + (y - cy) * ux)); h = mis(h, Math.max(h, alto), p); }
      const r = hip(x - cx, y - cy) + 5 * N.fbm(x / 30 + 3, y / 30, 2); h *= (1 - sua(r0, r1, r)) * sua(2, 34, aAgua(x, y)); return h > 11 ? 11 + 4 * (1 - Math.exp((11 - h) / 4)) : Math.max(h, -.2);
    };
    const nivelDe = (q, x, y) => { if (cas && forma(x, y) > 0) return nv; let k = 0; while (k < nv - 1 && q >= C[k + 1]) k++; return k; };
    const niv = new Int8Array(NG).fill(-1), bruto = new Float32Array(NG), ing = new Float32Array(NG); for (let k = 0; k < NG; k++) { const x = (k % LG + .5) / GR, y = ((k / LG | 0) + .5) / GR, q = s_[k]; if (cas && forma(x, y) > 0) niv[k] = nv; else if (cid[k] > 0 && q < C[nv]) niv[k] = nivelDe(q, x, y); bruto[k] = relevo(q, x, y); }
    for (let j = 2; j < AG - 2; j++) for (let i = 2; i < LG - 2; i++) { const k = j * LG + i; if (niv[k] < 0 && niv[k - 2] < 0 && niv[k + 2] < 0 && niv[k - 2 * LG] < 0 && niv[k + 2 * LG] < 0) ing[k] = hip(bruto[k + 2] - bruto[k - 2], bruto[k + 2 * LG] - bruto[k - 2 * LG]) * GR / 4; }

    // por onde o mundo chega: a estrada mais baixa vira a entrada; as outras dão a volta. Sem estrada, uma trilha desce para o vale
    const cruza = []; for (const v of e.vias || []) for (let i = 1; i < v.q.length; i++) { const a = v.q[i - 1], b = v.q[i], RR = R - 3, da = hip(...a) - RR, db = hip(...b) - RR; if (da > 0 === db > 0) continue; const u = da / (da - db), p = [cx + mis(a[0], b[0], u), cy + mis(a[1], b[1], u)]; if (!cruza.some(q => hip(q[0] - p[0], q[1] - p[1]) < 5)) cruza.push(p); }
    const baixo = p => (p[0] - cx) * ux + (p[1] - cy) * uy; cruza.sort((a, b) => baixo(a) - baixo(b)); const saida = cruza.length && baixo(cruza[0]) < -8 ? cruza.shift() : naReta(-(R - 5), lado * -6);
    return { m, S, N, pac, poe, fam, tem, falta, arvore, LG, AG, NG, Z: [...Z, zPico], nv, C, fund, s_, t_, cid, niv, G, cas, cabe, forma, rCas, relevo, nivelDe, qDe, leito, naReta, ux, uy, cx, cy, lado, grota, esporao, kPraca, kPenha, base, s0, s1, ing, bruto, ve, fu, neve: e.clima === 'neve', tempo: [], sorte: Float32Array.from({ length: L * L }, () => S()), saida, chegam: cruza, casas: vila, forte, mata: naV(V.F, cx, cy) * .6 + .4, aAgua, R, L, raio, r1 };
  }

  function monta(A) {
    const { m, S, N, pac, poe, fam, tem, falta, LG, AG, NG, Z, nv, C, fund, s_, t_, cid, niv, G, cas, forma, rCas, leito, naReta, ux, uy, cx, cy, lado, grota, esporao, kPraca, kPenha, base, s0, s1, relevo } = A;
    const cel = (x, y) => lim(y * GR | 0, 0, AG - 1) * LG + lim(x * GR | 0, 0, LG - 1), dentro = (x, y, f = .6) => x > f && y > f && x < m.larg - f && y < m.alt - f;
    const sobe = (x, y, e = .6) => { const a = G(s_, x + e, y) - G(s_, x - e, y), b = G(s_, x, y + e) - G(s_, x, y - e), h = hip(a, b) || 1; return [a / h, b / h]; }, paraCima = n => Math.atan2(n[0], -n[1]);
    const gPara = (dx, dy) => Math.atan2(dy, dx) - PI / 2;                 // giro que faz a frente da peça (para baixo na folha) olhar para (dx, dy)

    // ================= 2. a linha de cada corte, em ordem, com a subida sempre do mesmo lado
    function linhas(v, vale) {
      const viz = new Map(), pt = new Map(), W = LG, liga = (a, b) => { for (const [p, q] of [[a, b], [b, a]]) { const l = viz.get(p); l ? l.push(q) : viz.set(p, [q]); } }, corta = (i, j, h) => { const k = j * W + i, z = h ? k + 1 : k + W, a = s_[k] - v, b = s_[z] - v; if (a < 0 === b < 0) return -1; const id = k * 2 + (h ? 0 : 1); if (!pt.has(id)) { const u = a / (a - b); pt.set(id, h ? [(i + .5 + u) / GR, (j + .5) / GR] : [(i + .5) / GR, (j + .5 + u) / GR]); } return id; };
      for (let j = 0; j < AG - 1; j++) for (let i = 0; i < W - 1; i++) { const l = [corta(i, j, 1), corta(i, j + 1, 1), corta(i, j, 0), corta(i + 1, j, 0)].filter(z => z >= 0); if (l.length === 2) liga(l[0], l[1]); else if (l.length === 4) { liga(l[0], l[2]); liga(l[1], l[3]); } }
      const vi = new Set(), r = []; const anda = i => { const p = []; let a = -1; while (i !== undefined && !vi.has(i)) { vi.add(i); p.push(pt.get(i)); const n = viz.get(i).find(q => q !== a && !vi.has(q)); a = i; i = n; } return p; };
      for (const [i, l] of viz) if (l.length === 1 && !vi.has(i)) r.push(anda(i)); for (const i of viz.keys()) if (!vi.has(i)) r.push(anda(i));
      // só o que passa dentro da cidade
      const s = []; for (const p of r) { let c = []; for (const q of p) { if (vale(q[0], q[1])) c.push(q); else { if (c.length > 6) s.push(c); c = []; } } if (c.length > 6) s.push(c); }
      return s.map(p => { p = amacia(passos(p, .25), 6); const a = p[p.length >> 1], b = p[(p.length >> 1) + 1] || p[0], n = sobe(a[0], a[1]), cr = (b[0] - a[0]) * n[1] - (b[1] - a[1]) * n[0]; return cr > 0 ? p.reverse() : p; }).filter(p => comp(p) > 3).sort((a, b) => comp(b) - comp(a));
    }
    const cortes = []; for (let k = 1; k < nv; k++) cortes[k] = linhas(C[k], (x, y) => G(cid, x, y) > .2 && dentro(x, y, .3) && !(cas && forma(x, y) > -.4));
    const paredao = linhas(C[nv], (x, y) => G(cid, x, y) > -1 && dentro(x, y, 1));

    // ================= 3. distâncias na grade e rua principal de cada patamar
    const acima = [], abaixo = []; for (let k = 0; k < nv; k++) { acima[k] = longe(LG, AG, i => niv[i] > k || s_[i] >= C[k + 1]); abaixo[k] = longe(LG, AG, i => niv[i] >= 0 && niv[i] < k); } const fora = longe(LG, AG, i => niv[i] < 0);
    const rio = []; for (let s = s0; s < s1; s += .5) { const p = naReta(s, leito(s)); if (dentro(p[0], p[1], .1)) rio.push(p); }
    const dRio = new Float32Array(NG).fill(99); for (let k = 0; k < NG; k++) { const x = (k % LG + .5) / GR, y = ((k / LG | 0) + .5) / GR, s = (x - cx) * ux + (y - cy) * uy; dRio[k] = Math.min(s < s0 ? hip(s - s0, t_[k] - leito(s0)) : s > s1 ? hip(s - s1, t_[k] - leito(s1)) : Math.abs(t_[k] - leito(s)), hip(s - s0, t_[k] - leito(s0)) - 2.9); } // nasce no paredão e acaba numa lagoa
    const rede = [], ruas = [], alvoU = k => k === nv - 1 ? (A.forte ? 6.6 : 6.6) + A.fu : (k === 0 ? 6 : 5.75) + A.fu;
    const praca = (() => { let me = -1, r = null; for (let i = 0; i < NG; i += 3) if (niv[i] === kPraca && Math.abs(t_[i]) < 13) { const v = Math.min(acima[kPraca][i], (kPraca ? abaixo[kPraca][i] : 9) - .5, dRio[i] - 1.6, 6.4) - Math.abs(t_[i]) * .02 - Math.max(0, Math.abs(t_[i]) - 7) * .1; if (v > me) { me = v; r = { x: (i % LG + .5) / GR, y: ((i / LG | 0) + .5) / GR, t: t_[i] }; } } if (!r) r = { x: cx, y: cy, t: 0 }; r.r = lim(me, 3.6, 5.8); return r; })();
    // o maior pedaço contínuo do patamar: é nele que a rua corre
    const outras = [], maior = (f, qual = 0) => { const v = new Int32Array(NG), lt = []; let n = 0, me = 0; for (let i = 0; i < NG; i++) if (!v[i] && f(i)) { n++; let q = [i], t = 0; v[i] = n; while (q.length) { const j = q.pop(), x = j % LG; t++; for (const z of [x ? j - 1 : -1, x < LG - 1 ? j + 1 : -1, j - LG, j + LG]) if (z >= 0 && z < NG && !v[z] && f(z)) { v[z] = n; q.push(z); } } lt.push([t, n]); } lt.sort((a, b) => b[0] - a[0]); if (!lt[qual] || (qual && lt[qual][0] < 60 * GR * GR)) return null; me = lt[qual][1]; return v.map(z => z === me ? 1 : 0); };
    for (const qual of [0, 1]) for (let k = qual; k < nv; k++) for (const mais of qual ? [0] : [0, -2, 3, -3.6, 6]) { // sem lugar na distância pedida, a rua chega mais perto ou mais longe do muro
      if (!qual && ruas[k]) break; const U = acima[k], B = abaixo[k], al = alvoU(k) + mais, livre = i => niv[i] === k && U[i] > 1.9 && (k === 0 || B[i] > 1.75) && fora[i] > 2.2; let e = -1, d = -1, te = 1e9, td = -1e9; const ilha = maior(livre, qual); if (!ilha) { if (!qual) ruas[k] = null; continue; } for (let i = 0; i < NG; i++) if (ilha[i] && Math.abs(U[i] - al) < 2.5) { if (t_[i] < te) { te = t_[i]; e = i; } if (t_[i] > td) { td = t_[i]; d = i; } } if (e < 0 || e === d || td - te < (qual ? 9 : 3)) { if (!qual) ruas[k] = null; continue; }
      const custo = i => niv[i] !== k || fora[i] < 1.2 ? 0 : 1 + .30 * Math.min(6, Math.abs(U[i] - al)) + (k && B[i] < 1.75 ? (1.75 - B[i]) * 9 : 0) + (U[i] < 1.7 ? (1.7 - U[i]) * 9 : 0) + (k && B[i] < .9 ? 30 : 0);
      let p = trilha(LG, AG, e, d, custo); if (!p) { if (!qual) ruas[k] = null; continue; } p = amacia(passos(amacia(p, 10), .5), 14); const r = { p, k, w: RUA, tipo: 'rua', te: G(t_, ...p[0]), td: G(t_, ...p[p.length - 1]) }; if (qual) { outras.push(r); continue; } ruas[k] = r; rede.push(r);
    }
    const emT = (r, t) => { let me = 0, v = 1e9; r.p.forEach((q, i) => { const d = Math.abs(G(t_, q[0], q[1]) - t); if (d < v) { v = d; me = i; } }); return me; }, tang = (p, i, n = 2) => { const a = p[Math.max(0, i - n)], b = p[Math.min(p.length - 1, i + n)], h = hip(b[0] - a[0], b[1] - a[1]) || 1; return [(b[0] - a[0]) / h, (b[1] - a[1]) / h]; };

    // ================= 4. ladeiras: ora de um lado, ora do outro, para o caminho subir em ziguezague
    const bez = (a, b, c, d, n) => { const r = []; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; r.push([0, 1].map(k => u * u * u * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t * t * t * d[k])); } return r; }, ladeiras = []; let sdA = S.chance(.5) ? 1 : -1;
    for (let k = 1; k < nv; k++) {
      const a = ruas[k - 1], b = ruas[k]; if (!a || !b) continue; const alt = Z[k] - Z[k - 1], alc0 = alt > 2 ? 13 : A.casas ? 7.6 : 8.5; let ok = null;
      for (const [alc, sd] of [1, 1.35, .82].flatMap(f => [[alc0 * f, sdA], [alc0 * f, -sdA]])) { const lim_ = sd > 0 ? Math.min(a.td, b.td) : Math.min(-a.te, -b.te); for (let v = lim_ - .4; v > alc - 12 && !ok; v -= .8) { const ib = emT(b, sd * v), ia = emT(a, sd * (v - alc)), Pa = a.p[ia], Pb = b.p[ib]; let ta = tang(a.p, ia), tb = tang(b.p, ib); if (sd < 0) { ta = ta.map(z => -z); tb = tb.map(z => -z); } const f = alc * .52, p = passos(bez(Pa, [Pa[0] + ta[0] * f, Pa[1] + ta[1] * f], [Pb[0] - tb[0] * f, Pb[1] - tb[1] * f], Pb, 40), .25);
        if (p.every(q => { const i = cel(q[0], q[1]); return dRio[i] > 2.7 && (niv[i] === k || niv[i] === k - 1) && fora[i] > 1.5 && hip(q[0] - praca.x, q[1] - praca.y) > praca.r - 1.5; })) ok = { p, k, sd, w: 1.12, tipo: 'ladeira', alt, z0: Z[k - 1], z1: Z[k], L: comp(p) }; } if (ok) break; }
      if (ok) { ladeiras.push(ok); rede.push(ok); sdA = -ok.sd; }
    }
    // ladeira do castelo: dá a volta na pedra e entra pelo lado mais manso
    const sobeCas = kB => {
      const r = ruas[kB], bom_ = A.forte ? 11 : 8; let me = null; for (const [d0, d1, giros, seco] of [[5, 12, [0, .35, -.35, .7, -.7], 2.4], [2.5, 18, [0, .5, -.5, 1, -1, 1.4, -1.4], 1.7], [1.2, 32, [0, .3, -.3, .8, -.8, 1.3, -1.3], 1]]) if (!me) for (const i of r.p.keys()) { const q = r.p[i], d = hip(q[0] - cas.x, q[1] - cas.y); if (d < rCas + d0 || d > rCas + d1) continue; const an = Math.atan2(q[1] - cas.y, q[0] - cas.x); for (const da of giros) { const a = an + da, b = [cas.x + Math.cos(a) * (rCas - 2.4), cas.y + Math.sin(a) * (rCas - 2.4)], p = passos([q, b], .25), bom = p.every(z => { const c = cel(z[0], z[1]); return niv[c] >= kB && niv[c] <= nv; }) && p.every(z => dRio[cel(z[0], z[1])] > seco), v = Math.abs(d - rCas - bom_) + Math.abs(da); if (bom && (!me || v < me.v)) me = { p, v, a }; } }
      // nenhum lado reto serve (rio ou penhasco no meio): a ladeira procura o caminho andando pelo patamar
      if (!me) { const ok = i => niv[i] >= kB && niv[i] <= nv && dRio[i] > 1.2, alvo = new Set(r.p.map(q => cel(q[0], q[1]))), de = new Map(), f = [], GR = LG / m.larg; for (let j = 0; j < 72; j++) { const a = j * PI / 36, i = cel(cas.x + Math.cos(a) * (rCas - 2.4), cas.y + Math.sin(a) * (rCas - 2.4)); if (ok(i) && !de.has(i)) { de.set(i, -1); f.push(i); } }
        let fim = -1; for (let h = 0; h < f.length && fim < 0; h++) { const i = f[h]; if (alvo.has(i)) { fim = i; break; } for (const d of [1, -1, LG, -LG, LG + 1, LG - 1, 1 - LG, -1 - LG]) { const j = i + d; if (de.has(j) || !ok(j)) continue; de.set(j, i); f.push(j); } }
        if (fim >= 0) { let p = []; for (let i = fim; i >= 0; i = de.get(i)) p.push([(i % LG + .5) / GR, ((i / LG | 0) + .5) / GR]); for (let v = 0; v < 24; v++) p = p.map((q, i) => i && i < p.length - 1 ? [(p[i - 1][0] + q[0] * 2 + p[i + 1][0]) / 4, (p[i - 1][1] + q[1] * 2 + p[i + 1][1]) / 4] : q); const u = p[p.length - 1]; me = { p: passos(p, .25), v: 0, a: Math.atan2(u[1] - cas.y, u[0] - cas.x) }; } }
      if (me) { cas.porta = me.a; const l = { p: me.p, k: nv, w: 1.15, tipo: 'ladeira', alt: Z[nv] - Z[kB], z0: Z[kB], z1: Z[nv], L: comp(me.p), cas: true }; ladeiras.push(l); rede.push(l); }
    };
    if (cas && ruas[nv - 1]) sobeCas(nv - 1);

    // ================= 5. escadarias: um atalho reto entre duas ruas. A primeira sai da praça para o templo
    const escadas = [], longeDe = (x, y, d) => ladeiras.every(l => l.p.every(q => hip(q[0] - x, q[1] - y) > d)) && escadas.every(e => hip(e.x - x, e.y - y) > d + 1), noCorte = (k, t) => { let me = null, v = 1e9; for (const p of cortes[k]) p.forEach((q, i) => { const d = Math.abs(G(t_, q[0], q[1]) - t); if (d < v) { v = d; me = { p, i, x: q[0], y: q[1] }; } }); return me && v < 1 ? me : null; };
    const reto = (c, r = 7) => { const a = tang(c.p, Math.max(0, c.i - r), 3), b = tang(c.p, Math.min(c.p.length - 1, c.i + r), 3); return a[0] * b[0] + a[1] * b[1] > .94 && c.i > 12 && c.i < c.p.length - 12; };
    function abreEscada(k, t, eixo, alvo) {
      const c = noCorte(k, t); if (!c || !reto(c) || dRio[cel(c.x, c.y)] < 4.2 || !longeDe(c.x, c.y, 4.6)) return null; const tg = tang(c.p, c.i, 6), n = [tg[1], -tg[0]], s = sobe(c.x, c.y); if (n[0] * s[0] + n[1] * s[1] < 0) { n[0] *= -1; n[1] *= -1; }
      const pe = [c.x - n[0] * (BORDA.escadaria + 2.05), c.y - n[1] * (BORDA.escadaria + 2.05)], to = [c.x + n[0] * .75, c.y + n[1] * .75]; if (niv[cel(...pe)] !== k - 1 || niv[cel(...to)] !== k) return null;
      const busca = (k, q, dir) => { let me = null, v = 7.5; for (const r of [ruas[k], ...outras.filter(r => r.k === k && (r.liga || r === alvo))]) if (r) for (const z of r.p) { const d = hip(z[0] - q[0], z[1] - q[1]), al = ((z[0] - q[0]) * n[0] + (z[1] - q[1]) * n[1]) * dir; if (d < v && al > -.6) { v = d; me = z; } } return me; }, a = busca(k - 1, pe, -1), b = busca(k, to, 1); if (!a || !b || (alvo && !alvo.p.includes(alvo.k === k ? b : a))) return null;
      const e = { k, x: c.x, y: c.y, n, g: paraCima(n), w: 1.05, tipo: 'escada', p: [a, pe, [c.x, c.y], to, b], eixo }; escadas.push(e); rede.push(e); return e;
    }
    for (let k = 1; k < nv; k++) { if (k === kPenha || !ruas[k] || !ruas[k - 1]) continue; if (k === kPraca + 1) for (const d of [0, .7, -.7, 1.5, -1.5, 2.4, -2.4]) if (abreEscada(k, praca.t + d, true)) break; const n = S.int(1, 2) + (k === kPraca + 1 ? 1 : 0); for (let q = 0; q < 26 && escadas.filter(e => e.k === k).length < n; q++) abreEscada(k, S.entre(-26, 26)); }
    for (const r of outras) { for (let q = 0; q < 60 && !r.liga; q++) { const t = mis(r.te, r.td, S()), k = q % 3 === 2 ? r.k + 1 : r.k; if (k > 0 && k < nv && k !== kPenha && abreEscada(k, t, false, r)) r.liga = true; } if (r.liga) rede.push(r); }
    // rua que não achou por onde subir não existe: sem ela, ninguém mora ali
    for (let k = 1, liga = true; k < nv; k++) { liga = liga && !!ruas[k] && (ladeiras.some(l => l.k === k) || escadas.some(e => e.k === k && ruas[k].p.includes(e.p[4]))); if (liga || !ruas[k]) continue; const r = ruas[k], fora = e => e === r || e.k === k || e.k === k + 1 && e.tipo !== 'rua'; for (const l of [rede, ladeiras, escadas, outras]) for (let i = l.length - 1; i >= 0; i--) if (fora(l[i])) l.splice(i, 1); ruas[k] = null; }
    if (cas && !ladeiras.some(l => l.cas)) { let k = nv - 1; while (k > 0 && !ruas[k]) k--; if (ruas[k]) sobeCas(k); } // sem rua no alto, o castelo desce até a de baixo
    // entrada pelo vale
    { const r = ruas[0]; if (r) { let te = S.entre(-14, 14); for (let q = 0; q < 20 && Math.abs(te - grota) < 6; q++) te = S.entre(-14, 14); const i = r.p[emT(r, te)], fim = A.saida; const p = trilha(LG, AG, cel(...i), cel(...fim), j => s_[j] > C[1] - 3 && cid[j] > -2 ? 0 : 1 + 14 * A.ing[j] ** 2 + .8 * Math.max(0, N.n((j % LG) / 22, (j / LG | 0) / 22)) + (dRio[j] < 2.4 ? 9 : 0)); if (p) { const e = { p: amacia(passos(amacia(p, 10), .5), 20), k: 0, w: .95, tipo: 'rua', estrada: true }; rede.push(e); A.entrada = e; const pista = new Uint8Array(NG), risco = p => { for (const q of passos(p, .2)) for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) pista[cel(q[0] + a / GR, q[1] + b / GR)] = 1; }; risco(e.p);
      // as outras estradas do mundo que chegavam ao centro dão a volta pela encosta até a entrada
      for (const s of A.chegam) { const q = trilha(LG, AG, cel(...s), cel(...A.saida), j => niv[j] > 0 || cid[j] > -1.5 && s_[j] > C[1] - 3 || hip(j % LG / GR - cx, (j / LG | 0) / GR - cy) > cx - 1.5 ? 0 : pista[j] ? .3 : 1 + 14 * A.ing[j] ** 2 + (dRio[j] < 2.4 ? 9 : 0)); if (!q) continue; const c = q.findIndex(z => pista[cel(z[0], z[1])]), p = amacia(passos(amacia(c < 0 ? q : q.slice(0, c + 14), 10), .5), 24); rede.push({ p, k: 0, w: .8, tipo: 'rua', estrada: true, volta: true }); risco(p); } /* chega de lado e segue um pouco junto: a emenda sai em curva */ } } }

    // ================= 6. mirante, guincho e bocas na rocha: lugares pedidos ao corte antes de fechar o muro
    const obras = [];                                                       // {x,y,n,g,meia,peca}
    const livreNoCorte = (c, meia, d) => obras.every(o => hip(o.x - c.x, o.y - c.y) > o.meia + meia + d) && escadas.every(o => hip(o.x - c.x, o.y - c.y) > 1.7 + meia + d) && ladeiras.every(l => l.p.every(q => hip(q[0] - c.x, q[1] - c.y) > meia + d + 1)) && dRio[cel(c.x, c.y)] > meia + d + 1.6;
    function naBeira(id, k, meia, borda, nota, max = 1, d = .6) { if (!tem(id)) return 0; const l = []; for (const p of k === nv ? paredao : cortes[k]) for (let i = 8; i < p.length - 8; i += 2) { const q = p[i], c = { p, i, x: q[0], y: q[1] }; if (!dentro(q[0], q[1], 4) || !reto(c, Math.ceil(meia * 3))) continue; const v = nota(q[0], q[1], c); if (v > -1e3) l.push([v + S() * .5, c]); } l.sort((a, b) => b[0] - a[0]); let n = 0; for (const [, c] of l) { if (n >= max) break; if (!livreNoCorte(c, meia, d)) continue; const tg = tang(c.p, c.i, 5), s = sobe(c.x, c.y), u = [tg[1], -tg[0]]; if (u[0] * s[0] + u[1] * s[1] < 0) { u[0] *= -1; u[1] *= -1; } const o = { id, k, x: c.x, y: c.y, n: u, g: paraCima(u), meia, borda }; obras.push(o); n++; } return n; }
    const curva = (x, y) => { const a = sobe(x, y), e = 5; return (G(s_, x - a[1] * e, y + a[0] * e) + G(s_, x + a[1] * e, y - a[0] * e)) / 2 - G(s_, x, y); };   // negativo: esporão; positivo: grota
    for (let k = 1; k <= nv; k++) if (k === nv || k === kPenha) { naBeira('salao', k, 2.6, BORDA.salao, (x, y) => -Math.abs(Math.abs(G(t_, x, y)) - 8) * .2, k === nv ? 2 : 1); naBeira('mina', k, 1.9, BORDA.mina, (x, y) => Math.abs(G(t_, x, y)) * .2, k === nv ? 1 : S.int(0, 1)); }
    for (let k = 1; k < nv; k++) if (k !== kPenha) { if (obras.filter(o => o.id === 'guincho').length < 2 && (k === 1 || k === kPraca || S.chance(.5))) naBeira('guincho', k, 1.6, BORDA.guincho, (x, y) => -Math.abs(Math.abs(G(t_, x, y)) - 16) * .1, 1); if (k === nv - 1 || k === kPraca || k === nv - 2 && nv > 5) naBeira('mirante', k, 1.9, BORDA.mirante, (x, y) => -curva(x, y) - Math.abs(G(t_, x, y)) * .03, 1, 2.5); }
    const quedas = []; for (let k = 1; k < nv; k++) if (k !== kPenha) { let me = null, v = 1.2; for (const p of cortes[k]) p.forEach((q, i) => { const d = dRio[cel(q[0], q[1])]; if (d < v) { v = d; me = { p, i, x: q[0], y: q[1] }; } }); if (me && tem('cascata')) { const tg = tang(me.p, me.i, 5), s = sobe(me.x, me.y), u = [tg[1], -tg[0]]; if (u[0] * s[0] + u[1] * s[1] < 0) { u[0] *= -1; u[1] *= -1; } const o = { id: 'cascata', k, x: me.x, y: me.y, n: u, g: paraCima(u), meia: 1.35, borda: BORDA.cascata }; obras.push(o); quedas.push(o); } }

    A.tempo.push(Date.now());
    // ================= 7. altura: patamar cortado, ladeira em rampa, e a serra bruta em volta
    const lad = new Uint8Array(m.l * m.a), hz = m.altura, l = m.l, a = m.a, ch = Math.fround, dRua = new Float32Array(l * a).fill(9), qRua = new Uint8Array(l * a);   // distância até a beira da rua; tipo: 1 pedra, 2 terra, 3 ladeira
    const risca = (p, w, tipo, f) => { p = passos(p, 1.5); for (let i = 1; i < p.length; i++) { const [ax, ay] = p[i - 1], [bx, by] = p[i], R = w + 1.8, x0 = Math.max(0, (Math.min(ax, bx) - R) * Q | 0), x1 = Math.min(l - 1, (Math.max(ax, bx) + R) * Q | 0), y0 = Math.max(0, (Math.min(ay, by) - R) * Q | 0), y1 = Math.min(a - 1, (Math.max(ay, by) + R) * Q | 0), q = (bx - ax) ** 2 + (by - ay) ** 2 || 1e-9; for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const X = (x + .5) / Q, Y = (y + .5) / Q, t = lim(((X - ax) * (bx - ax) + (Y - ay) * (by - ay)) / q, 0, 1), d = hip(X - ax - (bx - ax) * t, Y - ay - (by - ay) * t) - w, k = y * l + x; if (d < dRua[k]) { dRua[k] = d; qRua[k] = tipo; } f && f(k, d + w, i - 1 + t); } } };
    for (let y = 0; y < a; y++) for (let x = 0; x < l; x++) {
      const X = (x + .5) / Q, Y = (y + .5) / Q, k = y * l + x; if ((X - cx) ** 2 + (Y - cy) ** 2 > cx * cx) continue; const q = G(s_, X, Y), c = G(cid, X, Y); let z = 0, w = sua(-2.4, 0, c) * (q < C[nv] ? 1 : 0), v;
      if (cas) { const f = forma(X, Y); if (f > -1.1) { const b = Z[A.nivelDe(q, X, Y) === nv ? nv - 1 : A.nivelDe(q, X, Y)]; let kb = 0; while (kb < nv - 1 && q >= C[kb + 1]) kb++; const fi = .35 * N.fbm(X * .9, Y * .9, 3); if (!A.cabe) { hz[k] = mis(Z[kb], Z[nv], sua(-1, .15, f + fi)); continue; } /* a pedra quebra em degraus e saliências: a beira do alto entra e sai, e sobra uma prateleira onde a neve para */ const beira = lim(.3 + 1.5 * N.fbm(X * .5 + 3, Y * .5, 2), -.3, 1.05), meio = lim(.55 + .7 * N(X * .24 + 9, Y * .24), .22, .8); hz[k] = mis(mis(Z[kb], mis(Z[kb], Z[nv], meio), sua(-1, -.35, f + fi)), Z[nv], sua(beira - .5, beira + .1, f + fi * .5)); continue; } }
      let n = 0; while (n < nv - 1 && q >= C[n + 1]) n++; z = Z[n];
      if (kPenha) { const d = q - C[kPenha]; if (d > -1.3 && d < .7) z = mis(Z[kPenha - 1], Z[kPenha], sua(-.95, .25, d + .42 * N.fbm(X * .8 + 9, Y * .8, 3))); }
      if (q > C[nv] - 1.2) w = sua(-2.4, 0, c) * (1 - sua(-.9, .55, q - C[nv] + .5 * N.fbm(X * .7, Y * .7, 3)));
      hz[k] = w >= 1 ? z : mis(G(A.bruto, X, Y), z, w);
    }
    for (const e of rede) if (e.tipo === 'rua') risca(e.p, e.w, e.estrada || e.k === 0 ? 2 : 1);
    for (const e of escadas) { risca(e.p.slice(0, 2), 1.05, 1); risca(e.p.slice(3), 1.05, 1); }
    for (const e of ladeiras) { const P = passos(e.p, .9), n = P.length - 1, D = new Map(); risca(P, e.w, 3, (k, d, i) => { if (d < e.w + .3) lad[k] = 1; if (d > e.w + .45) return; const v = D.get(k); if (!v || d < v[0]) D.set(k, [d, i / n]); }); for (const [k, [d, u]] of D) { const z = mis(e.z0, e.z1, lim((u - .06) / .88, 0, 1)), w = 1 - sua(e.w + .05, e.w + .42, d); hz[k] = mis(hz[k], z, w); } }
    // leito do riacho
    const rasgo = new Float32Array(l * a).fill(9); { const p = passos(rio, .5); for (let i = 1; i < p.length; i++) { const [ax, ay] = p[i - 1], w = 3.2, x0 = Math.max(0, (ax - w) * Q | 0), x1 = Math.min(l - 1, (ax + w) * Q | 0), y0 = Math.max(0, (ay - w) * Q | 0), y1 = Math.min(a - 1, (ay + w) * Q | 0); for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) { const k = y * l + x, d = M.distSeg((x + .5) / Q, (y + .5) / Q, ax, ay, p[i][0], p[i][1]); if (d < rasgo[k]) rasgo[k] = d; } } }

    A.tempo.push(Date.now());
    // ================= 8. ocupação na grade: 1 rua, 2 construção, 3 obra e folga, 4 água, 5 praça
    const oc = new Uint8Array(NG), amostra = (F, i) => F[(((i / LG | 0) + .5) / GR * Q | 0) * l + ((i % LG + .5) / GR * Q | 0)]; for (let i = 0; i < NG; i++) { const d = amostra(dRua, i); if (d < 0) oc[i] = 1; else if (dRio[i] < 1.35) oc[i] = 4; else if (niv[i] >= 0 && niv[i] < nv && Math.abs(amostra(hz, i) - Z[niv[i]]) > .05) oc[i] = 3; if (hip((i % LG + .5) / GR - praca.x, ((i / LG | 0) + .5) / GR - praca.y) < praca.r && oc[i] !== 1) oc[i] = 5; }
    const cels = (x, y, w, h, g, f, solta) => { const c = Math.cos(g), s = Math.sin(g), nx = Math.ceil(w * GR * 1.5), ny = Math.ceil(h * GR * 1.5); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = (i / nx - .5) * w, v = (j / ny - .5) * h, X = x + u * c - v * s, Y = y + u * s + v * c; if (X < .1 || Y < .1 || X > m.larg - .1 || Y > m.alt - .1) { if (solta) continue; return false; } if (f(cel(X, Y)) === false) return false; } return true; };
    const marca = (x, y, w, h, g, v) => cels(x, y, w, h, g, i => { if (!oc[i] || v === 3) oc[i] = v; }, true), cabe = (x, y, w, h, g, k, fU = .42, fL = .95) => cels(x, y, w, h, g, i => oc[i] === 0 && niv[i] === k && acima[k][i] > fU && (k === 0 || abaixo[k][i] > fL) && fora[i] > .4);
    const pousa = (o, dist) => [o.x - o.n[0] * dist, o.y - o.n[1] * dist];
    for (const e of escadas) { const [x, y] = pousa(e, .8); marca(x, y, 3.1, 4.8, e.g, 3); } for (const o of obras) { const [x, y] = pousa(o, 1.3); marca(x, y, o.meia * 2 + .3, 3.6, o.g, 3); }
    // a boca de um salão e a beira do guincho pedem caminho até a rua
    for (const o of obras) if (o.id !== 'cascata' && ruas[Math.min(o.k, nv - 1)]) for (const k of o.id === 'mirante' ? [o.k] : o.id === 'guincho' ? [o.k - 1, o.k] : [o.k - 1]) { if (!ruas[k]) continue; const de = k < o.k ? pousa(o, 1.9) : pousa(o, -.7); let me = null, v = 9; for (const z of ruas[k].p) { const d = hip(z[0] - de[0], z[1] - de[1]); if (d < v) { v = d; me = z; } } if (!me) continue; const b = { p: [de, me], k, w: .85, tipo: 'beco', obra: o }; rede.push(b); risca(b.p, b.w, k === 0 ? 2 : 1); for (const q of passos(b.p, .2)) cels(q[0], q[1], 1.6, 1.6, 0, i => { if (oc[i] !== 3 || k < o.k) oc[i] = oc[i] === 5 ? 5 : 1; }); }

    // ================= 9. muros: trechos emendados pela linha do corte, contraforte na curva, baluarte na quina
    const g1 = paraCima, muros = { arrimo: 0, contraforte: 0, baluarte: 0 };
    for (let k = 1; k < nv; k++) if (k !== kPenha) for (const p0 of cortes[k]) {
      const p = passos(p0, .1), n = p.length, tapa = new Uint8Array(n); for (let i = 0; i < n; i++) { const [x, y] = p[i]; if (escadas.some(e => e.k === k && hip(e.x - x, e.y - y) < 1.42) || obras.some(o => o.k === k && hip(o.x - x, o.y - y) < o.meia - .12) || ladeiras.some(e => (e.k === k || e.cas) && e.p.some(q => hip(q[0] - x, q[1] - y) < e.w + .5)) || (k === kPraca + 1 && 0)) tapa[i] = 1; }
      const nor = i => { const t = tang(p, i, 8), s = sobe(p[i][0], p[i][1]), u = [t[1], -t[0]]; return u[0] * s[0] + u[1] * s[1] < 0 ? [-u[0], -u[1]] : u; }, vira = (i, j) => { const u = nor(i), v = nor(j); return Math.acos(lim(u[0] * v[0] + u[1] * v[1], -1, 1)); }, no = (id, i, b, al = 0) => { if (id === 'baluarte') marca(p[i][0], p[i][1], 2.7, 2.7, 0, 3); const u = nor(i); poe(id, p[i][0] - u[0] * b, p[i][1] - u[1] * b, g1(u) + al, 1); muros[id] = (muros[id] || 0) + 1; };
      let i = 0; while (i < n) {
        while (i < n && tapa[i]) i++; let f = i; while (f < n && !tapa[f]) f++; if (f - i < 5) { i = f; continue; }
        // baluartes nas quinas deste vão
        const qn = []; for (let j = i + 12; j < f - 12; j++) if (vira(j - 12, j + 12) > .62 && (!qn.length || j - qn[qn.length - 1] > 45)) qn.push(j); let u = i, ulti = null; const pontas = [i, f - 1];
        while (u < f - 2) { let passo = 19, id = 'arrimo'; if (f - u < 21) { passo = Math.min(passo, f - 1 - u); } if (passo < 15 || vira(u, Math.min(n - 1, u + 19)) > .30) { passo = Math.min(9.5 | 0, f - 1 - u); id = 'arrimo_curto'; }
          const a_ = p[u], b_ = p[Math.min(n - 1, u + passo)], c_ = p[Math.min(n - 1, u + (passo >> 1))], v = nor(Math.min(n - 1, u + (passo >> 1))), t = [(b_[0] - a_[0]), (b_[1] - a_[1])], h = hip(...t) || 1, w = [t[1] / h, -t[0] / h], uu = w[0] * v[0] + w[1] * v[1] < 0 ? [-w[0], -w[1]] : w; const mx = (a_[0] + b_[0]) / 2 * .4 + c_[0] * .6, my = (a_[1] + b_[1]) / 2 * .4 + c_[1] * .6, pe = id === 'arrimo' ? S.um([1, 1, 1, 2, 2, 3]) : 0;
          poe(id === 'arrimo' ? 'arrimo_' + pe : 'arrimo_curto', mx - uu[0] * BORDA.arrimo, my - uu[1] * BORDA.arrimo, g1(uu), 1); muros.arrimo++; if (ulti && Math.acos(lim(ulti[0] * uu[0] + ulti[1] * uu[1], -1, 1)) > .16 && !qn.some(q => Math.abs(q - u) < 16)) no('contraforte', u, BORDA.contraforte); ulti = uu; u += passo; }
        for (const q of qn) no('baluarte', q, BORDA.baluarte); for (const q of pontas) if (q > 4 && q < n - 5 && !escadas.some(e => hip(e.x - p[q][0], e.y - p[q][1]) < 2.1) && !obras.some(e => hip(e.x - p[q][0], e.y - p[q][1]) < e.meia + .6)) no('contraforte', q, BORDA.contraforte); i = f;
      }
    }
    for (const e of ladeiras) {
      const p = e.p, L = p.length, outro = (x, y) => rede.some(r => r !== e && r.p.some(q => hip(q[0] - x, q[1] - y) < (r.w || 1) + .12)) || escadas.some(o => hip(o.x - x, o.y - y) < 2.6) || (hip(x - praca.x, y - praca.y) < praca.r + .1) || (cas && forma(x, y) > .3);
      for (let i = 5; i < L - 4; i += 4) { const t = tang(p, i, 3), g = Math.atan2(t[1], t[0]) + PI / 2; if (!outro(p[i][0], p[i][1])) poe('soleira', p[i][0], p[i][1], g); }
      for (const sd of [1, -1]) { const b = passos(p.map((q, i) => { const t = tang(p, i, 3); return [q[0] - t[1] * sd * (e.w + .22), q[1] + t[0] * sd * (e.w + .22)]; }), .1); for (let i = 2; i < b.length - 6; i += 9) { const a = b[i], c = b[Math.min(b.length - 1, i + 9)], x = (a[0] + c[0]) / 2, y = (a[1] + c[1]) / 2; if (outro(x, y)) continue; poe('mureta', x, y, Math.atan2(c[1] - a[1], c[0] - a[0])); } }
    }
    for (const e of escadas) { const [x, y] = pousa(e, BORDA.escadaria); poe('escadaria', x, y, e.g); } for (const o of obras) { const [x, y] = pousa(o, o.borda); poe(o.id, x, y, o.g); }
    A.tempo.push(Date.now()); const H_ = { ...A, outras, cel, dentro, sobe, paraCima, gPara, cortes, paredao, acima, abaixo, fora, rio, dRio, rede, ruas, praca, emT, tang, ladeiras, escadas, obras, dRua, qRua, lad, rasgo, oc, cels, marca, lote: cabe, pousa, amostra, hz }, casas = habita(H_); if (H_.receita) M.castelo.poe(m, H_.receita, pac, { h: Z[nv] });
    A.tempo.push(Date.now()); praca.k = kPraca; return { m, oc, casas, rede, praca, entrada: A.entrada, rasgo, ladeiras: ladeiras.length, escadas: escadas.length, obras: obras.map(o => o.id), muros, falta: [...falta] };
  }

  function habita(A) {
    const { m, S, N, pac, poe, fam, tem, LG, AG, NG, Z, nv, C, s_, t_, cid, niv, G, cas, forma, rCas, cabe, leito, naReta, cel, dentro, sobe, gPara, cortes, paredao, acima, abaixo, fora, dRio, rede, ruas, praca, emT, tang, ladeiras, escadas, obras, dRua, qRua, lad, rasgo, oc, cels, marca, lote, amostra, hz, kPraca, kPenha, cx, cy, arvore, ve } = A;
    const casas = [], P = id => pac.por[id], ang = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b)), existe = f => !!pac.fam[f];

    // ---------- casa: encosta a frente na beira da rua, de costas para o muro
    function casa(id, x, y, g, k, o = {}) { const q = P(id), e = o.e || 1; if (!q || !dentro(x, y, 2) || !lote(x, y, q.lx * e * .94, q.ly * e * .94, g, k, o.fU, o.fL)) return null; marca(x, y, q.lx * e * .96, q.ly * e * .96, g, 2); const c = { id, x, y, g, k, e, w: q.lx * e, h: q.ly * e, porta: [x - Math.sin(g) * (q.ly * e / 2 + .15), y + Math.cos(g) * (q.ly * e / 2 + .15)], tipo: o.tipo || 'casa' }; casas.push(c); c.q = poe(id, x, y, g, e, !o.reto && S.chance(.35)); return c; }
    function naRua(r, i, sd, id, k, o = {}) { const q = P(id); if (!q) return null; const p = r.p, n2 = Math.max(1, Math.round(q.lx / 2 / .5)), t = tang(p, i, n2), n = [-t[1] * sd, t[0] * sd]; let rec = 0; for (let j = -n2; j <= n2; j++) { const z = p[lim(i + j, 0, p.length - 1)]; rec = Math.max(rec, (z[0] - p[i][0]) * n[0] + (z[1] - p[i][1]) * n[1]); } if (rec > .9) return null; const d = r.w + .14 + rec + q.ly * (o.e || 1) / 2 + (o.recuo || 0); return casa(id, p[i][0] + n[0] * d, p[i][1] + n[1] * d, gPara(-n[0], -n[1]), k, o); }

    // ---------- castelo: muralha na beira do penhasco, torres nas quinas, menagem no alto
    let forte = null; if (cas && cabe) {
      const porta = cas.porta === undefined ? PI / 2 : cas.porta, p = forte = M.castelo.receita({ cen: m.cenario, s: m.semente, W: cabe.W, H: cabe.H, x: cas.x, y: cas.y, g: gPara(Math.cos(porta), Math.sin(porta)) }), me = M.castelo.medidas(p), por = [me.portao.x, me.portao.y];
      casas.push({ id: 'castelo', x: cas.x, y: cas.y, g: p.g, k: nv, e: 1, w: p.op.W, h: p.op.H, porta: por, tipo: 'castelo' }); marca(cas.x, cas.y, rCas * 2, rCas * 2, 0, 3); rede.push({ p: [[cas.x + Math.cos(porta) * (rCas - 2.4), cas.y + Math.sin(porta) * (rCas - 2.4)], por], k: nv, w: 1.1, tipo: 'beco' });
    } else if (cas) {
      const n = 6, porta = cas.porta === undefined ? PI / 2 : cas.porta, v = [], passo = 2 * PI / n; for (let i = 0; i < n; i++) { const a = i === 0 ? porta + .33 : i === n - 1 ? porta - .33 : porta + .33 + (2 * PI - .66) * i / (n - 1); let R = 5; while (R < 14 && forma(cas.x + Math.cos(a) * R, cas.y + Math.sin(a) * R) > 1.35) R += .1; v.push([cas.x + Math.cos(a) * R, cas.y + Math.sin(a) * R, a]); }
      for (let i = 0; i < n; i++) { const a = v[i], b = v[(i + 1) % n], L = hip(b[0] - a[0], b[1] - a[1]), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], fo = u[1] * (mx - cas.x) - u[0] * (my - cas.y) > 0 ? 1 : -1, g = gPara(u[1] * fo, -u[0] * fo); if (i === n - 1) { poe('portao', mx, my, g, lim(L / 5.44, .7, 1.05)); continue; } const q = Math.max(1, Math.ceil((L - .6) / 3.7)); for (let j = 0; j < q; j++) { const s = q === 1 ? 0 : -(L / 2 - 1.9) + (L - 3.8) * j / (q - 1); poe('muralha', mx + u[0] * s, my + u[1] * s, g, 1); } }
      v.forEach((q, i) => i && i < n - 1 && poe('torre_muro', q[0], q[1], 0, .86));
      const ce = tem('menagem') ? 'menagem' : 'castelo', g = gPara(Math.cos(porta), Math.sin(porta)), q = P(ce); if (q) { const e = tem('menagem') ? 1 : Math.min(1.6, 6.4 / q.lx), rec = tem('menagem') ? .35 : .6; poe(ce, cas.x - Math.cos(porta) * rec, cas.y - Math.sin(porta) * rec, g, e); casas.push({ id: ce, x: cas.x, y: cas.y, g, k: nv, e, w: q.lx * e, h: q.ly * e, porta: [cas.x + Math.cos(porta) * 3.4, cas.y + Math.sin(porta) * 3.4], tipo: 'castelo' }); }
      marca(cas.x, cas.y, rCas * 2, rCas * 2, 0, 3); const lp = [-Math.sin(porta), Math.cos(porta)]; for (const s of [-1, 1]) poe('estandarte_' + (s > 0 ? 1 : 2), cas.x + Math.cos(porta) * 4.2 + lp[0] * s * 1.7, cas.y + Math.sin(porta) * 4.2 + lp[1] * s * 1.7, 0, .9);
      rede.push({ p: [[cas.x + Math.cos(porta) * (rCas - 2.4), cas.y + Math.sin(porta) * (rCas - 2.4)], [cas.x + Math.cos(porta) * 3.4, cas.y + Math.sin(porta) * 3.4]], k: nv, w: 1.1, tipo: 'beco' });
    }
    // ---------- templo, na rua acima da praça, de frente para ela
    const sdSobe = r => { const i = r.p.length >> 1, t = tang(r.p, i, 3), n = [-t[1], t[0]], s = sobe(...r.p[i]); return n[0] * s[0] + n[1] * s[1] > 0 ? 1 : -1; };
    let templo = null; { const l = S.mistura(ve.templo.filter(tem)); for (const e of [1, .88]) for (const id of l) for (let a = 0; a < 48 && !templo; a++) { const an = -PI / 2 + (a % 2 ? 1 : -1) * Math.ceil(a / 2) * PI / 24, q = P(id), R = praca.r + .15 + q.ly * e / 2; templo = casa(id, praca.x + Math.cos(an) * R, praca.y + Math.sin(an) * R, gPara(-Math.cos(an), -Math.sin(an)), kPraca, { tipo: 'templo', reto: true, e }); }
      const l2 = [...l, ...ve.capela.filter(tem)]; for (const e of [1, .84, .7]) for (const k of [kPraca + 1, kPraca, kPraca - 1, kPraca + 2, 0]) { const r = ruas[k]; if (!r || templo) continue; const sd = sdSobe(r), i0 = emT(r, praca.t); for (let d = 0; d < 34 && !templo; d++) for (const i of [i0 + d, i0 - d]) for (const id of l2) if (!templo && r.p[i]) templo = naRua(r, i, sd, id, k, { tipo: 'templo', reto: true, e }) || naRua(r, i, -sd, id, k, { tipo: 'templo', reto: true, e }); } }
    // ---------- praça: chafariz, bancas de feira e as casas de comércio em volta
    const px = praca.x, py = praca.y, cheio = (x, y, r) => m.pecas.some(o => { const q = P(o.p); return q && !q.chato && hip(o.x - x, o.y - y) < r + Math.min(q.lx, q.ly) * o.e * .5; });
    poe(S.um(ve.centro), px, py, 0, 1);
    { const nb = S.int(6, 8), l = S.mistura(ve.bancas.filter(tem)), a0 = S() * 6; if (l.length) for (let i = 0; i < nb; i++) { const a = a0 + i * 2 * PI / nb, R = praca.r - 1.35, x = px + Math.cos(a) * R, y = py + Math.sin(a) * R, c = cel(x, y); if (niv[c] !== kPraca || oc[c] !== 5 || abaixo[kPraca][c] < 1.5) continue; let ruim = false; for (const e of rede) if (e.tipo !== 'rua' || 1) for (const q of e.p) if (hip(q[0] - x, q[1] - y) < 1.35 + e.w * .55) { ruim = true; break; } if (ruim) continue; poe(l[i % l.length], x, y, gPara(-Math.cos(a), -Math.sin(a)), 1); } }
    // ---------- casas por patamar
    const rico = { ...ve.rico }, medio = { ...ve.medio }, pobre = { ...ve.pobre }, oficio = { ...ve.oficio }, loja = ve.lojas.filter(tem), lojas = S.mistura([...loja]), extra = { 0: ve.vale, 1: ve.baixa };
    if (!existe('casa_serra') && ve === VESTE.dnd) for (const l of [rico, medio, pobre, oficio]) { if (l.solar_serra) delete l.solar_serra; l.sobrado = (l.sobrado || 0) + (l.casa_serra || 0); delete l.casa_serra; }
    const maiores = f => (pac.fam[f] || []).slice().sort((a, b) => b.lx - a.lx);
    function fileira(r, sd, k, pesos, esp, corte = 1) {
      let i = 2 + S.int(0, 2); const fim = r.p.length - 2; let seg = 0;
      while (i < fim && seg++ < 900) {
        let c = null; const cand = []; if (esp && esp.length && S.chance(.5)) cand.push(esp[0]); for (let q = 0; q < 3; q++) { const z = M.sorteiaFamilia(pac, pesos, S); z && cand.push(z.id); } if (S.chance(corte)) cand.sort((a, b) => 0);
        for (const id of cand) { const q = P(id); if (!q) continue; const j = i + Math.round(q.lx / 2 / .5); if (j >= fim) continue; c = naRua(r, j, sd, id, k, { tipo: loja.includes(id) || id === 'quartel' ? 'comércio' : pesos === rico ? 'rica' : pesos === pobre ? 'pobre' : 'casa' }); if (c) { if (esp && id === esp[0]) esp.shift(); i = j + Math.round(q.lx / 2 / .5) + (S.chance(.16) ? S.int(2, 3) : S.chance(.5) ? 1 : 0); break; } }
        if (!c) i++;
      }
    }
    // nenhuma rua acaba no nada: a ponta recua até caber uma casa que a feche de frente, ou até a última porta que ela serve
    const outra = (r, x, y, d) => rede.some(e => e !== r && e.p.some(q => hip(q[0] - x, q[1] - y) < d)), pontas = [];
    const encurta = (r, fim, n) => {
      const sai = fim ? r.p.slice(r.p.length - n) : r.p.slice(0, n); r.p = fim ? r.p.slice(0, r.p.length - n) : r.p.slice(n);
      const D = r.w + .9, perto = [], volta = []; for (const e of rede) { const w = e.w || 1; for (const q of e.p) if (sai.some(z => Math.abs(z[0] - q[0]) < D + w + 1 && Math.abs(z[1] - q[1]) < D + w + 1)) perto.push([q[0], q[1], w]); } const fica = (x, y, d) => { for (const q of perto) if ((q[0] - x) ** 2 + (q[1] - y) ** 2 < (q[2] + d) ** 2) return true; return false; };
      for (const [A_, L_, R_, f] of [[oc, LG, LG / m.larg, i => { if (oc[i] === 1) { oc[i] = 0; volta.push(() => { oc[i] = 1; }); } }], [dRua, m.l, Q, i => { const a = dRua[i], b = qRua[i]; if (b || a < 3) { dRua[i] = 9; qRua[i] = 0; volta.push(() => { dRua[i] = a; qRua[i] = b; }); } }]]) { const v = new Set(); for (const q of sai) { for (let y = Math.max(0, (q[1] - D) * R_ | 0); y <= (q[1] + D) * R_; y++) for (let x = Math.max(0, (q[0] - D) * R_ | 0); x <= (q[0] + D) * R_ && x < L_; x++) { const i = y * L_ + x; if (i < A_.length) v.add(i); } } for (const i of v) if (!fica((i % L_ + .5) / R_, ((i / L_ | 0) + .5) / R_, A_ === oc ? .1 : .5)) f(i); }
      return () => volta.forEach(f => f());
    };
    const vias = rede.filter(r => r.tipo === 'rua' && r !== A.entrada);
    for (const r of vias) for (const fim of [0, 1]) {
      const cand = S.mistura(ve.ponta.filter(tem)), o = { r, fim, casa: null }; pontas.push(o); let n = 0;
      for (; n < 18 && r.p.length - n > 22; n++) { const i = fim ? r.p.length - 1 - n : n, q = r.p[i], t0 = tang(r.p, i, 3), t = fim ? t0 : [-t0[0], -t0[1]]; if (outra(r, q[0], q[1], 1.6)) break;
        if (n % 2) continue; const p0 = r.p, desfaz = n ? encurta(r, fim, n) : null; for (const id of cand) { const p = P(id), d = r.w + .12 + p.ly / 2; o.casa = casa(id, q[0] + t[0] * d, q[1] + t[1] * d, gPara(-t[0], -t[1]), r.k, { tipo: r.k ? 'casa' : 'pobre' }); if (o.casa) break; } if (o.casa) break; if (desfaz) { r.p = p0; desfaz(); } }
    }
    // a roda da praça primeiro: comércio de frente para o chafariz
    for (let a = 0, a0 = S() * 6; a < 36; a++) { const an = a0 + a * PI / 18, id = lojas[0]; if (!id) break; const q = P(id), R = praca.r + .12 + q.ly / 2, x = px + Math.cos(an) * R, y = py + Math.sin(an) * R; if (casa(id, x, y, gPara(-Math.cos(an), -Math.sin(an)), kPraca, { tipo: 'comércio' })) { lojas.shift(); a += 2; if (casas.filter(c => c.tipo === 'comércio').length >= 5) break; } }
    // depois as ruas da praça e a logo acima e abaixo, perto do meio: sempre há de três a seis portas de comércio
    for (const e of [1, .88, .78]) for (const k of [kPraca, kPraca - 1, kPraca + 1]) { const r = ruas[k]; if (!r) continue; const sd = sdSobe(r), i0 = emT(r, praca.t); for (let d = 0; d < 40; d += 3) for (const i of [i0 + d, i0 - d]) { if (casas.filter(c => c.tipo === 'comércio').length >= (k === kPraca ? 5 : 6)) break; if (!r.p[i]) continue; for (const s of [sd, -sd]) { const id = lojas.slice(0, 5).find(id => naRua(r, i, s, id, k, { tipo: 'comércio', e })); if (id) { lojas.splice(lojas.indexOf(id), 1); break; } } } }
    for (let k = 0; k < nv; k++) { const r = ruas[k]; if (!r) continue; const sd = sdSobe(r), w = k === 0 ? pobre : k === kPraca ? medio : k < kPraca ? oficio : k === nv - 1 ? rico : k === nv - 2 ? { ...medio, ...(ve === VESTE.dnd ? { mansao: .8 } : {}) } : medio, esp = k === kPraca ? lojas.splice(0, 6) : k === 0 ? extra[0].slice() : k === 1 ? extra[1].slice() : S.chance(.8) ? lojas.splice(0, 1) : null; fileira(r, sd, k, w, esp); fileira(r, -sd, k, w === rico ? medio : w, null); }
    for (const r of A.outras) if (r.liga) for (const sd of [1, -1]) fileira(r, sd, r.k, r.k === nv - 1 ? rico : medio, null);
    if (A.entrada) for (const sd of [1, -1]) fileira(A.entrada, sd, 0, pobre, null);

    for (const { r, fim, casa: c } of pontas) { if (c) continue; let n = 0; const u = i => { const q = r.p[fim ? r.p.length - 1 - i : i]; return outra(r, q[0], q[1], 1.6) || casas.some(c => hip(c.porta[0] - q[0], c.porta[1] - q[1]) < 2.1) || hip(q[0] - px, q[1] - py) < praca.r + 1; }; while (r.p.length - n > 12 && !u(n)) n++; n = Math.max(0, n - 1); if (n) encurta(r, fim, n); }
    // ---------- chão: rua calçada, quintal de terra, mato nas sobras; o resto é o relvado da serra, do jeito que o mundo pinta em volta
    const dCasa = longe(LG, AG, i => oc[i] === 2), dMuro = new Float32Array(NG).fill(9); const l = m.l, a = m.a, CA = m.chaoA, CB = m.chaoB, b8 = v => Math.max(0, Math.min(255, v * 255));
    const GG = G, nn_ = new Float32Array(NG); for (let i = 0; i < NG; i++) nn_[i] = N.fbm((i % LG + .5) / GR / 5 + 40, ((i / LG | 0) + .5) / GR / 5, 3);
    const mt_ = new Float32Array(NG); for (let i = 0; i < NG; i++) if (niv[i] >= 0) mt_[i] = N.fbm((i % LG + .5) / GR / 3.2, ((i / LG | 0) + .5) / GR / 3.2 + 70, 3);
    for (let y = 0; y < a; y++) for (let x = 0; x < l; x++) {
      const X = (x + .5) / Q, Y = (y + .5) / Q, k = y * l + x; if ((X - cx) ** 2 + (Y - cy) ** 2 > cx * cx) continue; const o = k * 4, d = dRua[k], tp = qRua[k], c = GG(cid, X, Y), i = cel(X, Y), n = niv[i], nn = G(nn_, X, Y), dc = dCasa[i];
      const mato = lim((A.mata - .35) * 1.6 + .25 + nn * .5, 0, .92), fo = sua(7, -15, c + nn * 14); // o chão da mata entra na cidade, e o da cidade sai para a mata
      if (n < 0) { const sai_ = lim(1 + c / 15 + nn * .55, 0, 1); CA[o] = b8(A.neve ? mato * (1 - sai_) : Math.max(mis(lim(.2 + nn * .8, 0, .7), mato, fo), .95 * sai_)); /* o capim ou a neve da cidade sai em manchas pela encosta */ CA[o + 1] = b8(lim(nn * 1.6 - .2, 0, .7)); }
      if (n >= 0) { const te = (A.casas ? .8 : 1) * Math.max(.72 - Math.max(0, dc - .2) * .55, .60 - Math.max(0, d) * .5) + nn * .32; CA[o + 1] = b8(lim(te, 0, .9) * sua(-1.5, .6, c)); const den = mis(lim(.36 + G(mt_, X, Y) * .75, 0, .85), mato, fo); CA[o] = b8(A.neve ? den * mis(1, sua(-1, 1.6, c - 2.2 + nn * 5), .8) : Math.max(den, .95 * (1 - sua(0, 9, c + nn * 9)))); /* fora da neve o capim de fora entra pela beira, sem risco no limite */ if (n === nv) { CA[o + 3] = b8(lim(.5 + (forma(X, Y) - .9) * .8, 0, .95)); CA[o + 1] = b8(.8); } }
      if (tp) { const v = lim(.5 - d * 1.5 + (tp === 2 ? nn * .25 : 0), 0, 1); if (tp === 2) { CA[o + 1] = Math.max(CA[o + 1], b8(v * (.86 + nn * .3))); CA[o] = b8(CA[o] / 255 * (1 - v)); CB[o] = Math.max(CB[o], b8(v * lim(.1 + nn * .5, 0, .34))); } else CA[o + 3] = Math.max(CA[o + 3], b8(v)); if (lad[k] || (tp === 1 && d < .1)) CB[o] = Math.max(CB[o], 74); }
      if (n === kPraca) { const e = praca.r - hip(X - px, Y - py), v = lim(.5 + e * 1.6, 0, 1); if (v > .02) CB[o + 2] = Math.max(CB[o + 2], b8(v)); }
      const w = rasgo[k]; if (w < 2.6) { const largo = n >= 1 ? .82 : 1.0 + .25 * N.n(X / 4, Y / 4), v = lim(.5 + (largo - w) * .95, 0, .92); if (v > .02) CB[o + 3] = b8(v); if (n >= 1) { CA[o + 3] = b8(Math.max(CA[o + 3] / 255 * (w < 1.4 ? 0 : 1), lim(.5 + (1.4 - w) * 3, 0, 1) * lim(.5 + (w - .92) * 3, 0, 1))); CA[o] = b8(CA[o] / 255 * sua(.7, 1.6, w)); } else CA[o + 1] = Math.max(CA[o + 1], b8(lim(.5 + (1.3 - w) * 1.2, 0, .8))); }
    }
    // pontes onde a rua cruza a água
    for (const e of rede) if (e.tipo === 'rua') { let me = null, v = 1; e.p.forEach((q, i) => { const d = dRio[cel(q[0], q[1])]; if (d < v) { v = d; me = i; } }); if (me !== null) { const t = tang(e.p, me, 3); poe(ve.ponte, e.p[me][0], e.p[me][1], Math.atan2(t[1], t[0]) + PI / 2, .92); } }

    // ---------- vida: lampiões na beira, bancos nos mirantes, quintal atrás das casas
    const solto = (x, y, r) => { const i = cel(x, y); return dentro(x, y, 1) && oc[i] === 0 && dCasa[i] > r && dRio[i] > 1.5; }, reserva = (x, y, r) => marca(x, y, r * 2, r * 2, 0, 3);
    for (const e of rede) if (e.tipo === 'rua') { const L = e.p.length; for (let i = 6; i < L - 4; i += 13) { const t = tang(e.p, i, 2), q = e.p[i]; for (const sd of [1, -1]) { const s = sobe(...q), n = [-t[1] * sd, t[0] * sd]; if (n[0] * s[0] + n[1] * s[1] > 0) continue; const x = q[0] + n[0] * (e.w + .38), y = q[1] + n[1] * (e.w + .38), k = niv[cel(x, y)]; if (!solto(x, y, .3) || k !== e.k) continue; poe(ve.luz, x, y, 0, 1); reserva(x, y, .3); } } for (let i = 10; i < L - 4; i += S.int(7, 15)) { const t = tang(e.p, i, 2), q = e.p[i], s = sobe(...q); let n = [-t[1], t[0]]; if (n[0] * s[0] + n[1] * s[1] > 0) n = [t[1], -t[0]]; const d = e.w + S.entre(.6, 1.5), x = q[0] + n[0] * d, y = q[1] + n[1] * d, i2 = cel(x, y), k = niv[i2]; if (!solto(x, y, .5) || k !== e.k || (k && abaixo[k][i2] < 1.1)) continue; const id = S.um((k > kPraca ? ve.alto : ve.baixo).map(i => P(i) ? i : fam(i)).filter(Boolean)); if (P(id) && (P(id).ly < 1.6 || dRio[i2] > 3)) { poe(id, x, y, /^banco/.test(id) ? gPara(n[0], n[1]) : S() * 6, 1); reserva(x, y, .7); } } }
    let jardim = 0; for (let q = 0; q < 2600 && jardim < 150; q++) { const i = S.int(0, NG - 1), k = niv[i]; if (k < 0 || k >= nv || oc[i] || acima[k][i] < .8 || (k && abaixo[k][i] < 1.3)) continue; const x = (i % LG + .5) / GR, y = ((i / LG | 0) + .5) / GR; if (!solto(x, y, .55)) continue; const livre = Math.min(dCasa[i], amostra(dRua, i)); const id = livre > 1.5 ? S.um([arvore(), arvore(), 'horta', arvore()]) : S.um([fam('arbusto'), ...ve.quintal, fam('arbusto'), fam('pedra')]); if (!id || !P(id)) continue; const e = P(id).grupo === 'natureza' && livre > 1.5 ? S.entre(.62, .85) : 1; if (!lote(x, y, P(id).lx * e * .7, P(id).ly * e * .7, 0, k, .5, 1.1)) continue; poe(id, x, y, id === 'horta' ? sobeG(x, y) : S() * 6, e); reserva(x, y, Math.min(P(id).lx, P(id).ly) * e * .42); jardim++; }
    function sobeG(x, y) { const s = sobe(x, y); return Math.atan2(s[0], -s[1]); }

    // ---------- a serra em volta: a mata é a do mundo; aqui entra a pedra solta no pé dos penhascos
    for (let q = 0; q < 700; q++) { const x = S.entre(2, m.larg - 2), y = S.entre(2, m.alt - 2), i = cel(x, y); if (niv[i] >= 0 || oc[i] || hip(x - cx, y - cy) > cx - 6 || amostra(dRua, i) < 1.4 || A.ing[i] < .8 || !S.chance(.4)) continue; const id = fam('pedra'); if (id) poe(id, x, y, S() * 6, S.entre(.7, 1.3)); }
    for (const p of [...paredao, ...(kPenha ? cortes[kPenha] : [])]) for (let i = 4; i < p.length; i += S.int(5, 11)) { const s = sobe(...p[i]), d = S.entre(.9, 1.5), x = p[i][0] - s[0] * d, y = p[i][1] - s[1] * d, id = fam('pedra'); if (id && solto(x, y, .5)) poe(id, x, y, S() * 6, S.entre(.5, .95)); }

    if (forte) for (let i = 0; i < 46; i++) { const a = S() * 6.283, d = rCas + S.entre(.9, 2), x = cas.x + Math.cos(a) * d, y = cas.y + Math.sin(a) * d, e = S.entre(.55, 1.25), id = fam('pedra'); if (id && solto(x, y, .35 + e * .3)) poe(id, x, y, S() * 6, e); } // blocos caídos no pé da pedra

    A.receita = forte; return casas;
  }

  // anda a partir da entrada do vale, só pelo que é caminho: v diz onde se chega
  function anda(R) {
    const { m, rede } = R, A = R, G4 = 4, L = m.larg * G4, H = m.alt * G4, chao = new Uint8Array(L * H), marca = (p, w) => { for (let i = 1; i < p.length; i++) { const [ax, ay] = p[i - 1], [bx, by] = p[i]; for (let y = Math.max(0, (Math.min(ay, by) - w) * G4 | 0); y <= Math.min(H - 1, (Math.max(ay, by) + w) * G4); y++) for (let x = Math.max(0, (Math.min(ax, bx) - w) * G4 | 0); x <= Math.min(L - 1, (Math.max(ax, bx) + w) * G4); x++) if (M.distSeg((x + .5) / G4, (y + .5) / G4, ax, ay, bx, by) < w) chao[y * L + x] = 1; } };
    for (const e of rede) marca(e.p, e.w); const pr = A.praca; for (let y = 0; y < H; y++) for (let x = 0; x < L; x++) if (hip((x + .5) / G4 - pr.x, (y + .5) / G4 - pr.y) < pr.r) chao[y * L + x] = 1;
    const de = (A.entrada || rede[0]).p, ini = de[de.length - 1], v = new Uint8Array(L * H), f = [(ini[1] * G4 | 0) * L + (ini[0] * G4 | 0)]; let s0 = f[0]; if (!chao[s0]) { let me = 1e9; for (let i = 0; i < chao.length; i++) if (chao[i]) { const d = hip(i % L - ini[0] * G4, (i / L | 0) - ini[1] * G4); if (d < me) { me = d; s0 = i; } } f[0] = s0; } v[s0] = 1; while (f.length) { const i = f.pop(), x = i % L, y = i / L | 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const X = x + dx, Y = y + dy, j = Y * L + X; if (X < 0 || Y < 0 || X >= L || Y >= H || v[j] || !chao[j]) continue; v[j] = 1; f.push(j); } }
    return { v, chao, L, H, chega: c => { for (let y = -5; y <= 5; y++) for (let x = -5; x <= 5; x++) { const X = (c.porta[0] * G4 | 0) + x, Y = (c.porta[1] * G4 | 0) + y; if (X >= 0 && Y >= 0 && X < L && Y < H && v[Y * L + X] && hip(x, y) <= 4.5) return true; } return false; } };
  }
  // casa a que ninguém chega não fica de pé
  function poda(R) { const w = anda(R), sai = new Set(); R.casas = R.casas.filter(c => { if (c.tipo === 'castelo' || w.chega(c)) return true; sai.add(c.q); return false; }); if (sai.size) R.m.pecas = R.m.pecas.filter(q => !sai.has(q)); return sai.size; }

  /* confere o mapa pronto, sem confiar no que o gerador marcou: usa só as peças, a altura e a rede de caminhos */
  function confere(R) {
    const { m, casas, rede } = R, l = m.l, a = m.a, G4 = 4, { v, chao, L, H, chega } = anda(R), r = { casas: casas.length, semCaminho: 0, sobreRua: 0, sobreCasa: 0, torta: 0, naAgua: 0, fora: 0 };
    r.ruim = []; const alt = (x, y) => m.altura[lim(y * Q | 0, 0, a - 1) * l + lim(x * Q | 0, 0, l - 1)], dono = new Int32Array(L * H).fill(-1); r.trechosSoltos = rede.filter(e => !e.p.some(q => v[lim(q[1] * G4 | 0, 0, H - 1) * L + lim(q[0] * G4 | 0, 0, L - 1)])).length;
    casas.forEach((c, n) => {
      if (!chega(c)) { r.semCaminho++; r.ruim.push(['semCaminho', c.id, +c.x.toFixed(1), +c.y.toFixed(1), c.k]); }
      const g = Math.cos(c.g), s = Math.sin(c.g), w = c.w * .88, h = c.h * .88; let mi = 1e9, ma = -1e9, ru = 0, ca = 0, ag = 0, tot = 0; const nx = Math.ceil(w * 5), ny = Math.ceil(h * 5); for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) { const u = (i / nx - .5) * w, z = (j / ny - .5) * h, x = c.x + u * g - z * s, y = c.y + u * s + z * g; if (x < 0 || y < 0 || x > m.larg || y > m.alt) { r.fora++; return; } const e = alt(x, y), k = (y * G4 | 0) * L + (x * G4 | 0); mi = Math.min(mi, e); ma = Math.max(ma, e); tot++; if (c.tipo !== 'castelo' && chao[k]) ru++; if (dono[k] >= 0 && dono[k] !== n) ca++; dono[k] = n; if (m.chaoB[((y * Q | 0) * l + (x * Q | 0)) * 4 + 3] > 127) ag++; }
      if (ma - mi > .12) { r.torta++; r.ruim.push(['torta', c.id, +c.x.toFixed(1), +c.y.toFixed(1), c.k, +(ma - mi).toFixed(2)]); } if (ru > tot * .03) { r.sobreRua++; r.ruim.push(['rua', c.id, +c.x.toFixed(1), +c.y.toFixed(1), c.k]); } if (ca > tot * .05) { r.sobreCasa++; r.ruim.push(['casa', c.id, +c.x.toFixed(1), +c.y.toFixed(1), c.k, +(ca / tot).toFixed(3)]); } if (ag > 2) r.naAgua++;
    }); return r;
  }


  // ================= o que o mundo recebe: a janela da cidade, o morro em volta e o que a mata tem de deixar livre
  function gera(e, pac) {
    const t0 = Date.now(), A = encosta(e, pac), te = [Date.now() - t0], O = monta(A), saiu = poda(O), { m } = O, { L, R, cx, cy } = A, l = m.l, NN = l * l, pesoC = new Uint8Array(NN), pesoH = new Uint8Array(NN), CB = m.chaoB;
    const lx = A.naReta(A.s0, A.leito(A.s0)); // a lagoa onde o riacho acaba
    for (let j = 0; j < l; j++) for (let i = 0; i < l; i++) { const x = (i + .5) / Q, y = (j + .5) / Q, k = j * l + i, r = hip(x - cx, y - cy); if (r > R - 1) continue; if (r < R - 12) pesoH[k] = pesoC[k] = 255; else { pesoH[k] = 255 * (1 - sua(R - 8, R - 1.2, r)); pesoC[k] = 255 * (1 - sua(R - 9, R - 1.5, r + 2.4 * A.N.fbm(x / 6, y / 6, 2))); }
      let d = hip(x - lx[0], y - lx[1]) - 3.6; if (d > 4) continue; d -= .9 * A.N(x / 3, y / 3); if (d < 2.2) { const v = lim(.5 - d * .8, 0, .95) * 255; if (v > CB[k * 4 + 3]) CB[k * 4 + 3] = v; if (d < .6) CB[k * 4] = 0; m.altura[k] *= sua(-.2, 2, d); } }
    // onde a estrada entra na janela, a do mundo e a da cidade são a mesma: o peso ali não pode sumir com nenhuma das duas
    const p = 2, n = 2 * Math.ceil(A.raio / p) + 1, h = new Float32Array(n * n), w = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const X = (i - (n - 1) / 2) * p, Y = (j - (n - 1) / 2) * p, r = hip(X, Y), k = j * n + i; if (r > A.raio) continue; w[k] = (1 - sua(A.r1 - 14, A.raio - 2, r)) * sua(1, 7, A.aAgua(X + cx, Y + cy)); if (w[k]) h[k] = A.relevo(A.qDe(X + cx, Y + cy), X + cx, Y + cy); }
    const dOc = longe(A.LG, A.AG, i => O.oc[i] !== 0), lv = new Uint8Array(L * L), alt = (x, y) => m.altura[lim(y * Q | 0, 0, l - 1) * l + lim(x * Q | 0, 0, l - 1)]; for (let j = 0; j < L; j++) for (let i = 0; i < L; i++) { let v = 0; if (hip(i + .5 - cx, j + .5 - cy) > R - 2) continue; for (let b = 0; b < 2 && !v; b++) for (let a = 0; a < 2; a++) { const x = i + .25 + a * .5, y = j + .25 + b * .5, k = (y * Q | 0) * l + (x * Q | 0); const c = A.G(A.cid, x, y), livre = A.G(dOc, x, y); if (c > -16 && A.G(A.s_, x, y) < A.C[A.nv] + 1.5 && (livre < 1.5 || A.sorte[j * L + i] < 1.06 - (1 - sua(-16, 10, c)) ** 2) || CB[k * 4] > 40 || CB[k * 4 + 3] > 60 || hip(alt(x + .5, y) - alt(x - .5, y), alt(x, y + .5) - alt(x, y - .5)) > 1.2) { v = 1; break; } } lv[j * L + i] = v; }
    te.push(...A.tempo.map(t => t - t0), Date.now() - t0); const leva = l => (l || []).map(q => ({ ...q, x: q.x - cx, y: q.y - cy })), paredes = m.paredes.map(w => ({ ...w, x1: w.x1 - cx, x2: w.x2 - cx, y1: w.y1 - cy, y2: w.y2 - cy })), predios = leva(m.cj && m.cj.predios), portais = leva(m.portais); const conta = e.confere ? confere(O) : null, pecas = m.pecas; for (const q of pecas) { q.x -= cx; q.y -= cy; }
    return { L, raio: A.raio, altura: m.altura, chaoA: m.chaoA, chaoB: CB, pesoC, pesoH, pecas, paredes, predios, portais, grosso: { n, p, h, w }, livra: { n: L, d: lv }, extra: [A.neve ? -4 : A.Z[A.nv] + 4.6, A.Z[A.nv] + 6, 0, 0],
      nota: { rumo: [A.ux, A.uy], praca: [O.praca.x - cx, O.praca.y - cy], porte: e.porte, niveis: A.nv, casas: O.casas.length, castelo: !!A.cas, ladeiras: O.ladeiras, escadas: O.escadas, obras: O.obras, muros: O.muros, falta: O.falta, saiu, conta, etapas: te.map((t, i) => i ? t - te[i - 1] : t), ms: te[te.length - 1] } };
  }

  /* Trocas de sombreador, só dentro do lugar (G_): 1. chão que chega plano continua plano e o corte do patamar fica no lugar; 2. o que foi pintado no alto
     aparece, em vez de virar rocha por estar acima de 2 quadrados; 3. sombra, lâmpada e névoa valem em qualquer altura. extra.x é onde a neve começa */
  const G_ = 'noLugar(T_MONTANHA,p,14.)', EV = '(12.,90.,gl))*gl*so', LAMP = ['exp(-max(0.,vP.z-1.6)*.8)', 'exp(-max(0.,vL.z-1.6)*.8)'];
  M.novoTerreno({
    id: 'montanha', nome: 'Cidade na serra', folhas: { dnd: 'dnd_montanha', cthulhu: 'dnd_montanha', moderno: 'dnd_montanha' }, raio: o => o.porte === 'casas' ? 92 : o.porte === 'castelo' ? 104 : 118, limpa: o => o.porte === 'casas' ? 104 : 140, gera,
    trocas: {
      motor: {
        altura: [
          ['h+=e*(1.-smoothstep(.2,.7,feito)*.85);', 'float naS=noLugar(T_MONTANHA,a/12.,14.),plano=0.; if(naS>0.){ float mi=1e9,ma=-1e9; for(int k=0;k<12;k++){ float g=float(k)*.5236; vec2 dd=vec2(cos(g),sin(g))*(k%2==0?2.:4.); float z=H(ivec2(floor(a+dd))); mi=min(mi,z); ma=max(ma,z); } float dif=ma-mi; plano=max(1.-smoothstep(.002,.05,dif),smoothstep(.75,1.15,dif))*smoothstep(.02,.1,abs(ma)+abs(mi)); plano=max(plano,smoothstep(.12,.26,feito))*naS; } h+=e*(1.-smoothstep(.2,.7,feito)*.85)*(1.-plano)*mix(1.,mix(.72,.42,smoothstep(6.,13.,h)),naS);'],
          ['h+=m*.10*fbg((a+uO)/7.,4,.55,uSem+9)*(1.-feito*.8);', 'h+=m*.10*fbg((a+uO)/7.,4,.55,uSem+9)*(1.-feito*.8)*(1.-plano);'],
          ['h+=.035*fbg((a+uO)/26.,3,.5,uSem+3)*(1.-feito);', 'h+=.035*fbg((a+uO)/26.,3,.5,uSem+3)*(1.-feito)*(1.-plano);']],
        terreno: [
          ['float nv=uNeve;', `float naS=${G_},nvS=doLugar(T_MONTANHA,p).x; float nv=mix(uNeve,nvS,naS);`],
          ['smoothstep(.34,.62,d)*(1.-feito)', 'mix(smoothstep(.34,.62,d),max(smoothstep(.34,.62,d)*(1.-che*.94),smoothstep(1.,1.6,d)),naS)*(1.-feito)'],
          ['smoothstep(2.1,3.2,h+lar*.8)*.85*(1.-feito)', 'mix(smoothstep(2.1,3.2,h+lar*.8)*.85*(1.-feito),smoothstep(nvS-11.,nvS-5.,h+lar*2.4+(hh-.5)*.8)*.92*(1.-che),naS)'],
          ['smoothstep(.2,3.8,h)); cor=mix(cor,rc,s)', 'smoothstep(.2,mix(3.8,9.,naS),h)); cor=mix(cor,rc,s)'],
          ['t*=1.-feito; if(t>.01)', 't*=1.-feito; t*=1.-che*.8*naS; t*=1.-smoothstep(.70,1.35,decl+lar*.35)*.9*naS; if(t>.01)'],
          ['-.22*min(decl,2.5)', '-mix(.22,.62,naS)*min(decl,2.5)']],
        oclusao: [['if(r>uAlM||', 'if(r>max(uAlM,24.)||']]
      },
      inclinado: {
        chao: [[`mix${EV}*.5;`, `mix${EV}*mix(.5,.07,smoothstep(.6,.85,gl));`]], modelo: [LAMP], erguida: [LAMP],
        final: [['smoothstep(.2,2.4,P.z)*.85', 'smoothstep(.2,7.,P.z)*.97']]
      }
    }
  });
});
