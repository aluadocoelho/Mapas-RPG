/* Prova do planeta, sem navegador.
   node testes/planeta.js guarda      grava a impressão digital dos mundos sem marca (feito uma vez, antes da T-054)
   node testes/planeta.js antigos     mundo sem marca nasce igual ao que nascia
   node testes/planeta.js conta [sementes] [opções]   conta os continentes de cada opção em dezenas de sementes */
const fs = require('fs'), path = require('path'), cr = require('crypto'), aqui = __dirname, ARQ = path.join(aqui, 'planeta-antes.json');
const cria = () => new Function(fs.readFileSync(process.env.GENESE || path.join(aqui, '../js/genese.js'), 'utf8') + ';return GENESE()')();
const soma = (...l) => { const h = cr.createHash('md5'); for (const v of l) h.update(ArrayBuffer.isView(v) ? Buffer.from(v.buffer, v.byteOffset, v.byteLength) : JSON.stringify(v)); return h.digest('hex').slice(0, 12); };
let falhas = 0; const diz = (n, ok, x = '') => { if (!ok) falhas++; console.log((ok ? 'ok    ' : 'FALHA ') + n, x); };
// números do mundo inteiro, da mesa em doze lugares e da pintura fora das regiões geladas
function digital(sem, cen) {
  const G = cria(), D = G.nasce(sem, null, cen), r = { mundo: soma(D.pais, D.beira, D.paises, D.rios, D.vias, D.lugares, D.rotulos, D.vulcoes, D.terra), mesa: [], pintura: [] };
  for (let i = 0; i < 12; i++) { const o = D.lugares[i * 97 % D.lugares.length], b = G.bloco(Math.floor(o.x / 32) + i % 3 * 2, Math.floor(o.y / 32)); r.mesa.push(soma(b.altura, b.chaoA, b.chaoB, b.clima || [], b.plantas, b.pontes, b.faixas)); }
  for (const [z, x, y] of [[2, 1, 1], [2, 2, 2], [4, 3, 6], [4, 9, 8], [6, 20, 30], [6, 41, 33], [9, 200, 250]]) { const la = G.ladrilho(z, x, y), im = la.im || la, n = 256; for (let j = 0; j < n; j++) if (Math.abs(G.latDe((y + (j + .5) / n) * G.W / 2 ** z)) > .95) im.fill(0, j * n * 4, (j + 1) * n * 4); r.pintura.push(soma(im)); } return r; // acima de 54 graus o gelo mudou de desenho
}
const CASOS = [[7, 'dnd'], [12345, 'dnd'], [M('lua-torta-321'), 'dnd'], [7, 'cthulhu'], [99, 'cyberpunk'], [2024, 'moderno']]; function M(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) & 0x7fffffff; }
const o = process.argv[2] || 'antigos';
if (o === 'guarda') { if (fs.existsSync(ARQ)) throw new Error('já existe'); fs.writeFileSync(ARQ, JSON.stringify(Object.fromEntries(CASOS.map(c => [c.join(' '), digital(...c)])), null, 1)); console.log('guardado'); }
if (o === 'antigos') { const a = JSON.parse(fs.readFileSync(ARQ)); for (const c of CASOS) { const d = digital(...c), v = a[c.join(' ')]; diz('mundo ' + c.join(' '), d.mundo === v.mundo, d.mundo); diz('  mesa em 12 lugares', '' + d.mesa === '' + v.mesa); diz('  pintura em 7 ladrilhos', '' + d.pintura === '' + v.pintura, d.pintura.map((p, i) => p === v.pintura[i] ? '=' : 'x').join('')); } }
// pedaços de terra numa grade l x l de Mercator, medidos em parte da esfera; do gelo é o que tem o meio acima de 63 graus
function pedacos(v, l) {
  const c = new Int32Array(l * l).fill(-1), r = [], pe = Array.from({ length: l }, (_, j) => 1 / Math.cosh(Math.PI * (1 - 2 * (j + .5) / l)) ** 2), la = Array.from({ length: l }, (_, j) => Math.atan(Math.sinh(Math.PI * (1 - 2 * (j + .5) / l)))), tot = l * pe.reduce((a, b) => a + b);
  for (let q0 = 0; q0 < l * l; q0++) { if (!v[q0] || c[q0] >= 0) continue; const f = [q0], id = r.length; c[q0] = id; let a = 0, s = 0; for (let k = 0; k < f.length; k++) { const q = f[k], i = q % l, j = q / l | 0; a += pe[j]; s += pe[j] * la[j]; const vai = (x, y) => { if (y < 0 || y >= l) return; const z = y * l + (x + l) % l; if (v[z] && c[z] < 0) { c[z] = id; f.push(z); } }; vai(i + 1, j); vai(i - 1, j); vai(i, j + 1); vai(i, j - 1); if (j === 0 || j === l - 1) for (let x = 0; x < l; x++) vai(x, j); } r.push({ a: a / tot, la: s / a * 180 / Math.PI }); }
  return r.sort((a, b) => b.a - a.a);
}
const MIN = .0035; // menor pedaço que ainda se chama de continente: 0,35% da esfera (a Groenlândia tem 0,4%)
if (o === 'conta') {
  const G = cria(), ns = +process.argv[3] || 24, ops = (process.argv[4] || '1,2,3,4,7,30').split(',').map(Number);
  for (const n of ops) for (const gelo of [true, false]) {
    let certo = 0, erra = [], mi = 1, ilha = 0, terra = 0, g2 = 0; const N = gelo ? ns : Math.ceil(ns / 3); for (let s = 0; s < N; s++) { const sem = 1000 + s * 7919, l = n > 12 ? 512 : 256, p = pedacos(G.terras(sem, { continentes: n, gelo }, l), l), pol = p.filter(q => Math.abs(q.la) > 63), t = p.filter(q => Math.abs(q.la) <= 63), k = t.filter(q => q.a >= MIN), bp = pol.filter(q => q.a >= MIN); if (k.length === n) certo++; else erra.push(sem + ':' + k.length); if (bp.length === (gelo ? 2 : 0)) g2++; else erra.push(sem + ' gelo:' + bp.length); mi = Math.min(mi, k[k.length - 1].a); ilha = Math.max(ilha, (t[k.length] || { a: 0 }).a); terra += p.reduce((a, b) => a + b.a, 0) / N; }
    diz(`${n} continente(s), gelo ${gelo ? 'sim' : 'não'}`, certo === N && g2 === N, `${certo}/${N} certos, polos ${g2}/${N}; terra ${(terra * 100).toFixed(0)}%, menor continente ${(mi * 100).toFixed(2)}%, maior ilha ${(ilha * 100).toFixed(2)}%` + (erra.length ? ' | ' + erra.slice(0, 8).join(' ') : ''));
  }
}
// terras sombrias junto com a forma do planeta: gelo nunca escurece, cada domínio aparece e os nomes não se encostam
if (o === 'sombrios') for (const con of [1, 2, 4, 7, 30]) for (const sem of [7, 42, 90210]) {
  const G = cria(), D = G.nasce(sem, null, 'dnd', { continentes: con, gelo: true, sombrios: ['lava', 'fungos'], ...(process.argv[3] ? { relevo: true } : {}) }), R = D.rotulos.filter(t => t.k === 'continente'), CE = G.W / Math.sqrt(D.pais.length), l = Math.sqrt(D.pais.length); let ruim = 0, esc = 0, tem = new Set();
  if (D.som) for (let q = 0; q < D.som.d.length; q++) if (D.som.w[q] === 255 && D.pais[q] < 255) { tem.add(D.som.d[q]); const la = Math.abs(G.latDe(((q / l | 0) + .5) * CE)); if (la > 1.4) ruim++; esc += Math.cos(la) ** 2; } let tt = 0; for (let q = 0; q < D.pais.length; q++) if (D.pais[q] < 255) tt += Math.cos(G.latDe(((q / l | 0) + .5) * CE)) ** 2; esc /= tt;
  let perto = 1e9; for (const a of R) for (const b of R) if (a !== b) { let dx = Math.abs(a.x - b.x); dx = Math.min(dx, G.W - dx); perto = Math.min(perto, Math.hypot(dx, a.y - b.y) / CE); }
  diz(`${con} continentes, semente ${sem}`, !ruim && tem.size === 2 && esc < .7 && new Set(R.map(t => t.t)).size === R.length, `${tem.size} domínios, ${ruim} casas escuras no polo, ${(esc * 100).toFixed(0)}% da terra escura, nomes a ${perto.toFixed(0)} casas`);
}
process.exit(falhas ? 1 : 0);
