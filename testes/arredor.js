/* Prova do arredor (js/carga.js, T-075): pedaço fora de cena é solto, o que voltou fica, o mexido é guardado antes, pedido velho é cancelado e o teto vale.
   Uso: node testes/arredor.js. Sem navegador: o documento e o relógio são de mentira. */
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm'); let T = 0, ruins = 0, bate = null; const ve = (n, ok, x = '') => { console.log((ok ? 'certo  ' : 'RUIM   ') + n, x); if (!ok) ruins++; };
const nada = () => { }, no = () => ({ dataset: {}, append: nada, addEventListener: nada }), d = { hidden: false, documentElement: no(), head: no(), createElement: no, addEventListener: nada, getElementById: () => null };
const caixa = { document: d, location: { protocol: 'file:', search: '', href: '' }, localStorage: { getItem: () => null, setItem: nada }, navigator: {}, performance: { now: () => T }, setInterval: f => { bate = f; return 1; }, setTimeout: nada, addEventListener: nada, console, URL, Map, Set, Promise }; caixa.window = caixa;
caixa.matchMedia = () => ({ matches: false }); vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../js/carga.js'), 'utf8'), caixa); const A = caixa.CARGA.arredor;
const respira = () => new Promise(ok => setImmediate(ok)), anda = async s => { for (let i = 0; i < s; i++) { T += 1000; bate(); await respira(); } };
(async () => {
  const soltos = [], feitos = [], guardados = [], velhos = []; let trava = null;
  const P = A.pedacos('prova', { vez: 2, espera: 3000, peso: () => 10, faz: async (k, velho) => { feitos.push(k); if (k === 'lento') { await new Promise(ok => { trava = ok; }); if (velho()) { velhos.push(k); return null; } } return { k, mexido: 0 }; }, antes: async v => { if (v.mexido === 1) guardados.push(v.k); return v.mexido !== 2; }, solta: (v, k) => soltos.push(k) });
  P.cena(['a', 'b'], ['c']); await respira(); await respira(); ve('traz o que está em cena e em volta', P.n === 0 && P.pega('a') && P.pega('b') && P.pega('c'), feitos.join()); ve('cena pronta', P.cena(['a', 'b'], ['c']));
  await anda(2); ve('não pede de novo o que já tem', feitos.length === 3 && P.n === 3 && P.bytes === 30, `${P.n} pedaços, ${P.bytes} bytes`);
  P.pega('b').mexido = 1; P.cena(['a']); await anda(2); ve('espera um pouco antes de soltar', !soltos.length); P.cena(['a', 'c']); await anda(3); await respira(); ve('solta o que saiu e poupa o que voltou', soltos.join() === 'b' && P.pega('c'), soltos.join()); ve('o mexido foi guardado antes', guardados.join() === 'b');
  P.pega('c').mexido = 2; P.cena(['a']); await anda(9); ve('sem conseguir guardar, não solta', !!P.pega('c')); P.pega('c').mexido = 0; await anda(5); ve('e solta quando consegue', !P.pega('c'));
  P.cena(['lento', 'x']); await respira(); P.cena(['a']); trava(); await respira(); await respira(); ve('pedido que saiu de cena se cancela no meio', velhos.join() === 'lento' && !P.pega('lento'));
  const n0 = feitos.length; P.cena(['f1', 'f2', 'f3', 'f4']); P.cena(['a']); for (let i = 0; i < 4; i++) await respira(); ve('quem ainda esperava a vez nem começa', feitos.length - n0 <= 2, feitos.slice(n0).join());
  const L = Array.from({ length: 8 }, (_, i) => ({ i })), sai = []; let cena = L; const D = A.dono('teto', { espera: 60000, teto: 50, itens: () => L.filter(q => !q.fora), peso: () => 10, cena: q => cena.includes(q), solta: q => { q.fora = 1; sai.push(q.i); } });
  await anda(1); ve('em cena nada sai, nem acima do teto', !sai.length && D.bytes === 80); cena = L.slice(4); await anda(1); ve('acima do teto sai o que está fora, e só até caber', sai.join() === '0,1,2' && D.bytes === 50, sai.join());
  P.larga(); ve('largar solta tudo', P.n === 0 || !P.pega('a')); ve('a conta aparece', A.conta.some(o => o.nome === 'teto' && o.soltos === 3), JSON.stringify(A.conta)); console.log(ruins ? 'FALHAS: ' + ruins : 'TUDO CERTO'); process.exit(ruins ? 1 : 0);
})();
