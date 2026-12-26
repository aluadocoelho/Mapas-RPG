/* O castelo cresce com o império (T-076). Em node, sem navegador.
   node testes/castelo-cresce.js [cenario] [quantas] [primeira]   castelos do forte à sede do império: dá para andar por todos os andares, toda abertura de fora existe dentro,
                                                       a malha não tem buraco de conta, e do reino pequeno ao grande crescem lote, torres e andares
   node testes/castelo-cresce.js antigos [cenario]     receita sem op.imp sai igual: mapa, andares, malha e medidas, contra testes/dados/castelos-antes.json
   node testes/castelo-cresce.js grava <pasta do código antigo> <cenario>   (feito uma vez, sobre ba8e8ad, antes da T-076; não se regrava) */
const fs = require('fs'), path = require('path'), vm = require('vm'), cr = require('crypto'), modo = process.argv[2], grava = modo === 'grava', antigo = grava || modo === 'antigos', RAIZ = grava ? path.resolve(process.argv[3]) : path.join(__dirname, '..'), ARQ = path.join(__dirname, 'dados', 'castelos-antes.json'); global.window = global; global.self = global; global.matchMedia = () => ({ matches: false });
const carrega = f => vm.runInThisContext(fs.readFileSync(path.join(RAIZ, f), 'utf8'), { filename: f }), CENS = ['dnd', 'cthulhu', 'cyberpunk', 'moderno'];
for (const f of ['base', 'temas', 'climas', 'materiais', 'mapa', 'pinceis', 'emendas', 'geradores', 'lugares', 'reino', 'navios', 'capitais', 'cidades', 'regioes', 'obreiro', 'contorno', 'dentro-casa', 'predios', 'megatorre', 'genese', 'castelo-fora']) carrega('js/' + f + '.js');
const pacDe = cen => { const P = { lista: [], por: {}, fam: {} }; global.PECAS_PACOTE = (n, o) => { P.d = o.densidade; for (const q of o.pecas) P.lista.push({ ...q, lx: q.w / o.densidade, ly: q.h / o.densidade }); }; carrega('pecas/' + cen + '.js'); for (const q of P.lista) { P.por[q.id] = q; (P.fam[q.familia] = P.fam[q.familia] || []).push(q); } return P; };
const md = x => cr.createHash('md5').update(typeof x === 'string' ? x : Buffer.from(x.buffer, x.byteOffset, x.byteLength)).digest('hex').slice(0, 10), limpo = o => JSON.stringify(o, (k, v) => k === 'imp' || k === 'cj' ? undefined : ArrayBuffer.isView(v) ? md(v) : v);
const abre = (m, P) => { m.cj.andares[m.z] = m; for (const q of M.listaAndares(m)) M.abreAndar(m.cj, q.z, P); return m.cj.predios[0]; };

if (antigo) {
  const R = {}, cens = process.argv[grava ? 4 : 3] ? [process.argv[grava ? 4 : 3]] : CENS;
  for (const cen of cens) { const P = pacDe(cen);
    for (const [L, A] of [[40, 30], [56, 42], [88, 64], [42, 36]]) for (const s of ['v1', 'v2']) { const m = M.gera({ cenario: cen, tipo: 'castelo', semente: s, larg: L, alt: A, imp: -1, ajustes: {} }, P), p = abre(m, P); R[`${cen} mapa ${L}x${A} ${s}`] = [limpo(m), limpo(Object.values(m.cj.andares)), JSON.stringify(p), M.fora.malhaDe(p).V, JSON.stringify(M.castelo.medidas(p))].map(md).join(' '); }
    for (const [W, H] of [[13, 11], [24, 20], [40, 34], [70, 52]]) for (const s of ['r1', 'r2']) { const p = M.castelo.receita({ cen, s, W, H, x: 50.5, y: 50.5, g: .4 }); R[`${cen} receita ${W}x${H} ${s}`] = [JSON.stringify(p), M.fora.malhaDe(p).V, JSON.stringify(M.castelo.medidas(p))].map(md).join(' '); } }
  if (grava) { const V = fs.existsSync(ARQ) ? JSON.parse(fs.readFileSync(ARQ, 'utf8')) : {}; if (Object.keys(R).some(k => V[k])) { console.log('já gravado, e não se regrava'); process.exit(1); } fs.writeFileSync(ARQ, JSON.stringify({ ...V, ...R }, null, 1)); console.log('gravado', Object.keys(R).length); process.exit(0); }
  const A = JSON.parse(fs.readFileSync(ARQ, 'utf8')); let f = 0, n = 0; for (const k in A) if (cens.includes(k.split(' ')[0])) { n++; if (A[k] !== R[k]) { f++; console.log('MUDOU ', k); } } console.log(f ? 'FALHAS ' + f : 'TUDO IGUAL', n, 'castelos antigos'); process.exit(f ? 1 : 0);
}

const src = fs.readFileSync(path.join(__dirname, 'andares.py'), 'utf8'), a0 = src.indexOf("FERRAMENTA = r'''") + 17; (0, eval)(src.slice(a0, src.indexOf("'''", a0))); // quem anda é a mesma prova dos andares
let falhas = 0; const QT = +process.argv[3] || 2, K0 = +process.argv[4] || 0, media = l => l.reduce((a, b) => a + b, 0) / l.length;
for (const cen of modo && modo !== 'todos' ? [modo] : CENS) {
  const P = pacDe(cen), ant = []; prova.p = P;
  for (const [nome, L, A, imp] of [['forte', 34, 28, 0], ['castelo', 56, 44, .5], ['sede', 88, 70, 1]]) { const v = [];
    for (let i = K0; i < K0 + QT; i++) {
      const m = M.gera({ cenario: cen, tipo: 'castelo', semente: 'imp' + i, larg: L, alt: A, imp, ajustes: {} }, P), p = abre(m, P), r = prova.anda(m.cj), q = M.CASTELO.planta(p), f = M.fora.malhaDe(p), me = M.castelo.medidas(p), falta = [], volta = JSON.stringify(M.limpaPredios ? (M.limpaPredios([JSON.parse(JSON.stringify(p))]) || [])[0] || p : p);
      for (const u of f.usados) { const em = m.cj.andares[u.n], x = u.x + p.x - p.l / 2 - em.ox, y = u.y + p.y - p.a / 2 - em.oy; if (!em.paredes.some(w => w.t === u.t && Math.hypot((w.x1 + w.x2) / 2 - x, (w.y1 + w.y2) / 2 - y) < .75)) falta.push([u.n, +u.x.toFixed(1), +u.y.toFixed(1), u.t]); }
      let nan = 0; for (const c of f.V) if (!isFinite(c)) nan++; const ruim = r.erro.length || r.ilhas.length || falta.length || nan || Math.abs(f.alto - me.altura) > 8 || JSON.parse(volta).op.imp !== p.op.imp; if (ruim) falhas++;
      const x = [p.op.W * p.op.H, q.mega ? q.apoio.length + 1 : q.TO.length, me.andares]; v.push(x); console.log(ruim ? 'FALHA ' : 'ok    ', cen, nome, 'imp' + i, p.op.W + 'x' + p.op.H, q.mega ? 'blocos ' + x[1] : 'torres ' + x[1] + ', muralhas ' + (q.voltas ? q.voltas.length : 1) + ', alas ' + (q.alas || []).length + ', prédios do pátio ' + ((q.casas || []).length + (q.anexos || []).length), 'andares', r.andares, 'aberturas', f.usados.length, 'triângulos', f.n / 3 | 0, 'alto', f.alto.toFixed(1), ruim ? JSON.stringify([r.erro.slice(0, 4), r.ilhas.slice(0, 6), falta.slice(0, 6), nan, me.altura]) : '');
    } ant.push([0, 1, 2].map(k => media(v.map(x => x[k])))); }
  const sobe = [0, 1, 2].every(k => ant[1][k] >= ant[0][k] && ant[2][k] >= ant[1][k]) && ant[2][0] > ant[0][0] * 3 && ant[2][2] > ant[0][2]; if (!sobe) falhas++; console.log(sobe ? 'ok    ' : 'FALHA ', cen, 'cresce com o império: lote, torres e andares', ant.map(x => x.map(n => +n.toFixed(1)).join('/')).join('  '));
}
console.log(falhas ? 'FALHAS ' + falhas : 'TUDO CERTO'); process.exit(falhas ? 1 : 0);
