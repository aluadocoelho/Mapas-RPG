/* Obreiro: gera mapas e vilas fora da tela, para o editor não engasgar.
   O trabalhador recebe o texto dos módulos registrados com M.parte (aberta por arquivo, a página não pode carregar scripts nele).
   Se ele não existir ou falhar, o mesmo serviço é feito aqui, com o mesmo resultado. */
M.parte(function (M) {
  'use strict';
  const Q = M.POR_Q, JAN = 64;
  // dados do mundo viram um mapa do editor
  M.mapaDe = function (cen, d, pac) {
    const m = M.novoMapa({ cenario: cen, tipo: 'aberto', semente: 'mundo', larg: d.S, alt: d.S }); m.ox = d.X0; m.oy = d.Y0; m.altura = d.altura; m.chaoA = d.chaoA; m.chaoB = d.chaoB; m.clima = d.clima; m.sombra = d.sombra || null; if (m.sombra && !m.clima) m.clima = M.novoClima(m, ''); if (!pac) return m;
    for (const [x, y, t, a, b] of d.plantas) { let v = a; const r = () => (v = v * 9301.13 + .2917 + b, v -= Math.floor(v)); r.um = l => l[r() * l.length | 0]; const q = t === 0 ? M.sorteiaFamilia(pac, M.mataEm(m, x, y), r) : t === 1 ? M.sorteiaFamilia(pac, (c => c ? M.CLIMAS[c].mistura({ pedrinhas: 2, arbusto: 1, flores: 1 }) : { pedrinhas: 2, arbusto: 1, flores: 1.4 })(M.climaEm(m, x, y)), r) : M.sorteiaFamilia(pac, { junco: 1, pedrinhas: .4 }, r); if (q) m.pecas.push({ p: q.id, x, y, g: b * 6.283, e: .82 + a * .4, f: b > .5 }); }
    if (d.campo && M.campoPecas) M.campoPecas(m, d.campo, pac); // roças, sítios e vilarejos (T-070)
    const pf = (pac.fam.ponte || [])[0], ff = (pac.fam.faixa || [])[0]; if (pf) for (const [x, y, g, w] of d.pontes) m.pecas.push({ p: pf.id, x, y, g: g + Math.PI / 2, e: Math.min(Math.max(.8, (w * 2 + 1.6) / pf.ly), 3.2), f: false }); if (ff) for (const [x, y, g] of d.faixas) m.pecas.push({ p: ff.id, x, y, g: g + Math.PI / 2, e: 1, f: false });
    return m;
  };
  // uma vila nasce pelo caminho do "Expandir", no meio do mundo que já existe em volta. Se não couber, devolve só o mundo e o motivo
  M.cidadeEm = function (cen, d, o, R, tipo, pac) {
    const C = JAN / 2, m = M.mapaDe(cen, d, pac), pts = M.contorno('disforme', C - R * 1.12, C - R, C + R * 1.12, C + R, { semente: o.x }), F = M.distForma(pts), K = new Uint8Array(m.l * m.a * 2), ini = m.pecas;
    for (let j = 0; j < m.a; j++) for (let i = 0; i < m.l; i++) K[(j * m.l + i) * 2] = M.lim(.5 - F((i + .5) / Q, (j + .5) / Q) * .5, 0, 1) * 255; m.masc = K; m.pecas = ini.filter(p => F(p.x, p.y) < -.6 || (pac && pac.por[p.p].chato && F(p.x, p.y) < 0));
    M.semMega = !!o.v; try { const n = M.abreRegiao(m, pac, { pts, forma: 'disforme', lugar: tipo, semente: 'c' + o.x + '.' + o.y, clima: o.c }); if (n.larg !== JAN || n.alt !== JAN) throw new Error('saiu da janela'); M.sombreia(n.pecas, pac, o.c, 1); return { m: n, erro: '' }; } catch (e) { m.masc = null; m.pecas = ini; return { m, erro: e.message }; } finally { M.semMega = false; } // o.v: mundo guardado antes da fortaleza nova (js/megatorre.js)
  };
  M.OFICIOS = { ...M.OFICIOS, gera: (pac, o) => M.gera(o, pac), cidade: (pac, ...a) => M.cidadeEm(...a, pac) };
});
(function (M) {
  'use strict';
  let w = null, morto = false, n = 0; const espera = new Map(), ids = new Map();
  const morre = () => { morto = true; const l = [...espera.values()]; espera.clear(); if (w) w.terminate(); w = null; l.forEach(v => v.falha()); };
  function abre() {
    const f = "self.window=self;self.M={parte:f=>f(self.M)};\n" + M.fontes.map(f => `(${f})(self.M);`).join('\n') + `
const P={};onmessage=e=>{const{n,s,a,id,pac}=e.data;if(pac){const p=P[id]={...pac,por:{},fam:{}};for(const q of p.lista){p.por[q.id]=q;(p.fam[q.familia]=p.fam[q.familia]||[]).push(q)}}
try{const r=M.OFICIOS[s](P[id],...a),b=new Set(),ve=m=>{if(m)for(const k of['altura','chaoA','chaoB','masc','clima','sombra',...(m.leva||[])])if(m[k]&&m[k].buffer)b.add(m[k].buffer)};ve(r);ve(r.m);if(r.cj)for(const z in r.cj.andares)ve(r.cj.andares[z]);postMessage({n,r},[...b])}catch(x){postMessage({n,x:String(x&&x.stack||x)})}}`;
    const u = URL.createObjectURL(new Blob([f], { type: 'text/javascript' })); w = new Worker(u); w.onerror = e => { console.warn('Obreiro parado: ' + e.message); morre(); }; w.onmessage = e => { const v = espera.get(e.data.n); espera.delete(e.data.n); if (e.data.x) console.warn('Obreiro: ' + e.data.x); if (v) e.data.x ? v.falha() : v.ok(e.data.r); };
  }
  /* s: ofício; pac: pacote de peças em uso; a: o que o ofício pede. Devolve uma promessa. */
  M.obreiro = (s, pac, ...a) => {
    const aqui = () => M.OFICIOS[s](pac, ...a); if (morto || !pac || !self.Worker) return new Promise(ok => ok(aqui()));
    return new Promise((ok, no) => {
      const k = ++n, falha = () => { try { ok(aqui()); } catch (e) { no(e); } };
      try { if (!w) abre(); let id = ids.get(pac), junto; if (!id) { ids.set(pac, id = ids.size + 1); junto = { l: pac.l, a: pac.a, d: pac.d, fino: pac.fino, lista: pac.lista.map(({ minis, img, ...q }) => q) /* a miniatura da paleta é um canvas e não viaja */ }; } espera.set(k, { ok, falha }); w.postMessage({ n: k, s, a, id, pac: junto }); } catch (e) { espera.delete(k); console.warn(e); falha(); }
    });
  };
})(window.M);
