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
  // terreno do castelo do império (T-076): o disforme comum estreita demais, e o castelo sairia sempre pequeno. Este é cheio, de canto redondo e beira torta
  const terreiro = (C, R, s) => { const N = M.Ruido(s || 1); return Array.from({ length: 84 }, (_, i) => { const a = i / 84 * Math.PI * 2, c = Math.cos(a), n = Math.sin(a), r = Math.pow(Math.pow(Math.abs(c) / (R * 1.12), 6) + Math.pow(Math.abs(n) / (R * .97), 6), -1 / 6) * (1 + .05 * N(c * 2 + 5, n * 2 + 3)), l = JAN / 2 - 1.2; return [C + M.lim(c * r, -l, l), C + M.lim(n * r, -l, l)]; }); };
  M.cidadeEm = function (cen, d, o, R, tipo, pac) {
    const C = JAN / 2, m = M.mapaDe(cen, d, pac), pts = tipo === 'castelo' && o.imp !== undefined ? terreiro(C, R, o.x) : M.contorno('disforme', C - R * 1.12, C - R, C + R * 1.12, C + R, { semente: o.x }), F = M.distForma(pts), K = new Uint8Array(m.l * m.a * 2), ini = m.pecas;
    for (let j = 0; j < m.a; j++) for (let i = 0; i < m.l; i++) K[(j * m.l + i) * 2] = M.lim(.5 - F((i + .5) / Q, (j + .5) / Q) * .5, 0, 1) * 255; m.masc = K; m.pecas = ini.filter(p => F(p.x, p.y) < -.6 || (pac && pac.por[p.p].chato && F(p.x, p.y) < 0));
    M.semMega = !!o.v; try { const n = M.abreRegiao(m, pac, { pts, forma: 'disforme', lugar: tipo, semente: 'c' + o.x + '.' + o.y, clima: o.c, imp: o.imp === undefined ? -1 : o.imp /* sem o império (T-076), o castelo de sempre */, ...(o.vila ? { vila: o.vila } : {}) }); if (n.larg !== JAN || n.alt !== JAN) throw new Error('saiu da janela'); M.sombreia(n.pecas, pac, o.c, 1); return { m: n, erro: '' }; } catch (e) { m.masc = null; m.pecas = ini; return { m, erro: e.message }; } finally { M.semMega = false; } // o.v: mundo guardado antes da fortaleza nova (js/megatorre.js)
  };
  M.OFICIOS = { ...M.OFICIOS, gera: (pac, o) => M.gera(o, pac), cidade: (pac, ...a) => M.cidadeEm(...a, pac),
    // a cidade grande inteira (js/capitais.js), só em dados: quem pediu veste as respostas (T-081)
    planta: (pac, e) => { const K = M.plantaJa({ ...e, pac, crua: 1 }); if (M.sombreia) M.sombreia(K.pecas, pac, e.clima); return K; } };
});
(function (M) {
  'use strict';
  /* Cada linha é um trabalhador com a sua fila. A da casa atende de tudo, na ordem; a das plantas faz uma cidade por vez, começa pela última pedida (é para lá que a
     pessoa está indo), pula a que ninguém quer mais e vai embora depois de um tempo parada, para não ocupar memória (T-081). */
  function linha(sozinha) {
    let w = null, morto = false, n = 0, nId = 0, dorme = 0; const espera = new Map(), ids = new Map(), CABE = 3, fila = []; // ids: pacotes de peças que o trabalhador conhece. Só os últimos, porque cada folha que entra ou sai da placa faz um novo (T-075)
    const fecha = () => { if (w) w.terminate(); w = null; ids.clear(); }, morre = () => { morto = true; const l = [...espera.values(), ...fila.splice(0)]; espera.clear(); fecha(); l.forEach(v => v.falha()); };
    function abre() {
      const f = "self.window=self;self.M={parte:f=>f(self.M)};\n" + M.fontes.map(f => `(${f})(self.M);`).join('\n') + `
const P={};onmessage=e=>{const{n,s,a,id,pac,fora}=e.data;if(fora)delete P[fora];if(pac){const p=P[id]={...pac,por:{},fam:{}};for(const q of p.lista){p.por[q.id]=q;(p.fam[q.familia]=p.fam[q.familia]||[]).push(q)}}
try{const r=M.OFICIOS[s](P[id],...a),b=new Set(),ve=m=>{if(m)for(const k of['altura','chaoA','chaoB','masc','clima','sombra',...(m.leva||[])])if(m[k]&&m[k].buffer)b.add(m[k].buffer)};ve(r);ve(r.m);if(r.cj)for(const z in r.cj.andares)ve(r.cj.andares[z]);postMessage({n,r},[...b])}catch(x){postMessage({n,x:String(x&&x.stack||x)})}}`;
      const u = URL.createObjectURL(new Blob([f], { type: 'text/javascript' })); w = new Worker(u); w.onerror = e => { console.warn('Obreiro parado: ' + e.message); morre(); };
      w.onmessage = e => { const v = espera.get(e.data.n); espera.delete(e.data.n); if (e.data.x) console.warn('Obreiro: ' + e.data.x); if (v) e.data.x ? v.falha() : v.ok(e.data.r); if (sozinha) proximo(); };
    }
    function manda(v) {
      const k = ++n, { s, pac, a } = v; try {
        if (!w) abre(); let id = ids.get(pac), junto, fora; if (id) { ids.delete(pac); ids.set(pac, id); } else { if (ids.size >= CABE) { const [q, i] = ids.entries().next().value; ids.delete(q); fora = i; } ids.set(pac, id = ++nId); junto = { l: pac.l, a: pac.a, d: pac.d, fino: pac.fino, lista: pac.lista.map(({ minis, img, ...q }) => q) /* a miniatura da paleta é um canvas e não viaja */ }; }
        espera.set(k, v); w.postMessage({ n: k, s, a, id, pac: junto, fora });
      } catch (e) { espera.delete(k); console.warn(e); v.falha(); }
    }
    function proximo() { while (fila.length && !espera.size) { const v = fila.pop(); if (v.quer && !v.quer()) v.ok(null); else manda(v); } clearTimeout(dorme); if (!espera.size) dorme = setTimeout(() => { if (!espera.size) fecha(); }, 20000); }
    // sem: o que fazer se não houver trabalhador; quer: ainda interessa?
    return (s, pac, a, sem, quer) => morto || !pac || !self.Worker ? new Promise(ok => ok(sem())) : new Promise((ok, no) => { const v = { s, pac, a, quer, ok, falha: () => { try { ok(sem()); } catch (e) { no(e); } } }; if (!sozinha) manda(v); else { fila.push(v); if (!espera.size) proximo(); } });
  }
  const casa = linha(0), plantas = linha(1), bairros = matchMedia('(pointer:coarse)').matches ? [linha(1)] : [linha(1), linha(1)]; let vezB = 0;
  /* s: ofício; pac: pacote de peças em uso; a: o que o ofício pede. Devolve uma promessa. */
  M.obreiro = (s, pac, ...a) => casa(s, pac, a, () => M.OFICIOS[s](pac, ...a));
  // um bairro da megalópole contínua (js/semfim.js)
  M.bairroLonge = (e, pac, quer) => bairros[vezB++ % bairros.length]('bairro', pac, [e], () => M.MEGA.bairro(e, pac) || { nada: 1 }, quer);
  // a planta de uma cidade grande. Sem trabalhador, sai em fatias na página, como antes
  M.plantaLonge = (e, quer) => { const { pac, ...o } = e; return plantas('planta', pac, [o], () => M.plantaAos(e, quer).then(c => { if (c && M.sombreia) M.sombreia(c.pecas, pac, e.clima); return c; }), quer).then(K => K && K.leva ? M.vesteCidade(K) : K); };
})(window.M);
