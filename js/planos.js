/* Planos: outros globos do mesmo universo. O catálogo de cada cenário mora em js/planos/<cenario>.js, só com dados e funções puras.
   Aqui ficam a leitura do catálogo, a semente de cada plano, o céu em volta do globo e a marca `plano` no mundo salvo.
   Um mundo salvo leva só o id do plano: as funções vêm sempre dos nossos arquivos, nunca de um arquivo aberto pela pessoa. */
(function (M) {
  'use strict';
  M.PLANOS = M.PLANOS || {};
  const BASE = { dnd: 'Mundo Material', cthulhu: 'Mundo desperto', cyberpunk: 'Terra', moderno: 'Plano físico' };
  // todos os planos de um cenário; o primeiro é sempre o mundo de hoje
  M.planosDe = c => { const l = M.PLANOS[c] || []; return l[0] && l[0].id === 'base' ? l : [{ id: 'base', nome: BASE[c] || 'Mundo', frase: '' }, ...l]; };
  M.planoDe = (c, id) => !id || id === 'base' ? null : M.planosDe(c).find(p => p.id === id) || null;
  // o mesmo planeta do outro lado: mesma semente, mesmos lugares
  M.planoSombrio = d => { const p = M.planoDe(d.cenario, d.plano); return !!(p && p.mesa && p.mesa.sombrios); }; // mesa.sombrios: true pede a folha de peças pecas/dnd_sombrios.js
  M.planoIrmao = p => !p || p.id === 'base' || p.semente === 'mesma' || p.semente === 'base';
  M.semPlano = (semente, id, p) => (M.semente(M.planoIrmao(p) ? semente : semente + ' / ' + id) & 0x7fffffff) || 7;

  // o plano em texto, com as funções dele, para o trabalhador (js/genese.js, `plano`)
  const texto = v => {
    if (typeof v === 'function') { const s = String(v); return /^(async\s*)?(function\b|\(|[\w$]+\s*=>)/.test(s) ? '(' + s + ')' : `({${s}})[${JSON.stringify(v.name)}]`; }
    if (Array.isArray(v)) return '[' + v.map(texto).join(',') + ']'; if (v && typeof v === 'object') return '{' + Object.keys(v).filter(k => v[k] !== undefined).map(k => JSON.stringify(k) + ':' + texto(v[k])).join(',') + '}'; return v === undefined ? 'undefined' : JSON.stringify(v);
  };
  const VAI = ['id', 'cor', 'forma', 'som', 'gov', 'bar', 'bares', 'terras', 'mares', 'nomes', 'tons', 'foco', 'vista', 'fio', 'vivo', 'pele', 'tinta', 'capital', 'forte', 'via', 'copa', 'aterro', 'seco', 'grande'], textos = new Map();
  M.planoTexto = p => { if (!p) return null; let t = textos.get(p); if (!t) { const o = {}; for (const k of VAI) o[k] = p[k]; if (p.mesa) o.mesa = { ambiente: p.mesa.ambiente, clima: p.mesa.clima }; textos.set(p, t = '(' + texto(o) + ')'); } return t; };

  // ---------- a mesa do plano: chão, água, luz e plantas trocam enquanto ele está aberto
  M.parte(M => { M.OFICIOS.plano = (pac, cen, mata) => { M.MATA[cen] = mata; return 1; }; }); // o trabalhador das vilas tem a sua própria cópia
  const T0 = {}, MA0 = {}, posto = {};
  M.temaPlano = (mo, p, cen) => {
    const e = p && p.mesa || {}, t = e.tema, k = p ? p.id : ''; if ((posto[cen] || '') === k) return; posto[cen] = k; const a = T0[cen] = T0[cen] || M.TEMAS[cen], ma = MA0[cen] = MA0[cen] || M.MATA[cen];
    if (!t) M.TEMAS[cen] = a; else { const mat = [...a.mat]; for (const i in t.mat || {}) mat[i] = { ...mat[i], ...(Array.isArray(t.mat[i]) ? { c: t.mat[i] } : t.mat[i]) }; M.TEMAS[cen] = { ...a, ...t, mat, arte: { ...a.arte, ...t.arte }, parede: { ...a.parede, ...t.parede } }; }
    const nova = e.matas || ma; if (nova !== M.MATA[cen]) { M.MATA[cen] = nova; const pac = mo.pecas(); if (pac) M.obreiro('plano', pac, cen, nova).catch(() => { }); } mo.outroTema(cen);
  };

  const NADA = new Array(12).fill(0); M.tintaPeca = T => { const q = T.peca; if (!q || !q.cor) return NADA; const b = q.borda || [q.cor[0], 0]; return [...M.hex(q.cor[0]), q.forca || 0, ...M.hex(q.cor[1] || q.cor[0]), 0, ...M.hex(b[0]), b[1] || 0]; };
  // mesa.arranjo(m, o, pac, sem): o plano arruma a vila do seu jeito, uma vez por vila. Cidade grande não passa por aqui
  M.arranjaVila = (m, o, pac, d) => { const p = M.planoDe(d.cenario, d.plano), f = p && p.mesa && p.mesa.arranjo; if (f && pac) try { f(m, o, pac, M.semente('arranjo' + d.sem + '.' + o.x + '.' + o.y)); } catch (e) { console.error(e); } };
  // dois documentos com o mesmo chão, os mesmos lugares e as mesmas construções: só a cor e a luz mudam
  M.mesmaTerra = (a, b) => { if (!a || !b || a === b || a.cenario !== b.cenario || a.sem !== b.sem || JSON.stringify(a.planeta || 0) !== JSON.stringify(b.planeta || 0)) return false; const so = d => { const p = M.planoDe(d.cenario, d.plano); return !p || !(p.forma || p.som || p.gov || p.bares || p.mesa && p.mesa.matas); }; return so(a) && so(b) && (a.antigas || []).join() === (b.antigas || []).join(); };
  /* cor dos climas dentro de um plano (mesa.tema.climas), só cor: o sorteio de peças é o mesmo. Um número de 0 a 1 puxa todos para as
     cores do chão do plano; um objeto muda um por um: { deserto: { mat: { 0: [4 cores] }, agua, espuma, cobre: [quanto, cor] } }; os dois juntos com `todos` */
  const mistura = (a, b, t) => '#' + [1, 3, 5].map(i => Math.round(parseInt(a.substr(i, 2), 16) * (1 - t) + parseInt(b.substr(i, 2), 16) * t).toString(16).padStart(2, '0')).join('');
  M.climaTema = (id, c) => {
    const K = M.CLIMAS[c], T = M.TEMAS[id], q = T && T.climas; if (!q) return K; const e = q[c] || {}, t = M.lim(typeof q === 'number' ? q : +q.todos || 0, 0, 1), base = T.mat[0].c, cor = (l, r) => l.map((v, i) => mistura(v, r[i] || r[r.length - 1], t));
    const mat = K.mat.map((m, i) => ({ ...m, c: cor(m.c, (T.mat[i === 5 ? 0 : i] || T.mat[0]).c || base) })); for (const i in e.mat || {}) if (mat[i]) mat[i] = { ...mat[i], ...(Array.isArray(e.mat[i]) ? { c: e.mat[i] } : e.mat[i]) };
    return { ...K, mat, agua: e.agua || cor(K.agua, T.agua), espuma: e.espuma || mistura(K.espuma, T.espuma, t), cobre: e.cobre || [K.cobre[0], mistura(K.cobre[1], base[2], t)] };
  };
  // mesa.troca: uma família de peça no lugar de outra ('' tira). A escolha depende só do lugar, então é a mesma em qualquer janela
  M.trocaPecas = (m, pac, d) => {
    const p = M.planoDe(d.cenario, d.plano), t = p && p.mesa && p.mesa.troca; if (!t || !pac) return; m.pecas = m.pecas.flatMap(o => { const q = pac.por[o.p], f = q && q.familia; if (!f || !Object.hasOwn(t, f)) return [o]; if (!t[f]) return []; const l = pac.fam[t[f]]; if (!l || !l.length) return [o]; const x = Math.round((m.ox + o.x) * 4) & 1048575, y = Math.round((m.oy + o.y) * 4), h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663)) >>> 7; return [{ ...o, p: l[h % l.length].id }]; });
  };

  // ---------- a marca no documento. Sem marca, o mundo é o de sempre
  const num = (v, a, b, d) => v !== undefined && Number.isFinite(+v) ? M.lim(+v, a, b) : d;
  M.poePlano = (d, id, novo) => {
    const p = M.planoDe(d.cenario, id); if (id && id !== 'base' && !p) d.planoPerdido = String(id).slice(0, 40); if (!p) return d; d.plano = p.id; d.sem = M.semPlano(d.semente, p.id, p);
    if (novo) { const l = p.luz || {}, f = p.forma || {}; d.luz = { hora: num(l.hora, 0, 24, d.luz.hora), nevoa: num(l.nevoa, 0, 1, d.luz.nevoa), chuva: num(l.chuva, 0, 1, d.luz.chuva) }; if (M.limpaPlaneta && !M.planoIrmao(p) && (f.continentes || p.planeta)) d.planeta = M.limpaPlaneta({ ...(f.continentes ? { continentes: f.continentes, gelo: f.gelo !== false } : {}), ...(p.planeta || {}) }); } return d;
  };
  { const novo = M.novoMundo, cabeca = M.cabecaMundo, de = M.mundoDe;
    M.novoMundo = o => M.poePlano(novo(o), o.plano, true);
    M.cabecaMundo = d => { const c = cabeca(d); if (d.plano) c.plano = d.plano; return c; };
    M.mundoDe = (j, qs) => M.poePlano(de(j, qs), typeof (j && j.plano) === 'string' ? j.plano : '', false); }

  // ---------- o céu em volta do globo
  const hex = (h, d) => !h ? d : Array.isArray(h) ? h : [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16) / 255), css = (c, a = 1) => `rgba(${c.map(v => Math.round(v * 255)).join(',')},${a})`;
  // luas e anel saem prontos dos números; `tela` e `frente` pintam o resto em canvas
  function lua(g, q, cx, cy, R) {
    const x = cx + q.x * R, y = cy + q.y * R, r = (q.r || .12) * R, c = hex(q.cor, [.8, .8, .75]), f = q.fase === undefined ? .35 : q.fase; if (q.aura) { const a = g.createRadialGradient(x, y, r * .9, x, y, r * 2.6); a.addColorStop(0, css(c, .34 * q.aura)); a.addColorStop(1, css(c, 0)); g.fillStyle = a; g.fillRect(x - r * 3, y - r * 3, r * 6, r * 6); }
    g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); g.fillStyle = css(c); g.fillRect(x - r, y - r, r * 2, r * 2); const S = M.Sorte(Math.round((q.x + 9) * 977 + (q.y + 9) * 131)); for (let i = 0; i < 9; i++) { const a = S() * 6.283, d = Math.sqrt(S()) * r * .9, k = r * (.08 + S() * .2); g.beginPath(); g.arc(x + Math.cos(a) * d, y + Math.sin(a) * d, k, 0, 7); g.fillStyle = css(c.map(v => v * .72), .5); g.fill(); }
    const s = g.createRadialGradient(x - r * .55, y - r * .6, r * .2, x - r * .3, y - r * .35, r * 1.75); s.addColorStop(0, 'rgba(0,0,0,0)'); s.addColorStop(.45, `rgba(4,4,10,${.25 + f * .3})`); s.addColorStop(1, `rgba(4,4,10,${.75 + f * .25})`); g.fillStyle = s; g.fillRect(x - r, y - r, r * 2, r * 2); g.restore();
  }
  function anel(g, q, cx, cy, R, frente) { const a = q.de || 1.35, b = q.ate || 1.95, k = q.inclina === undefined ? .26 : q.inclina, c = hex(q.cor, [.8, .7, .5]), S = M.Sorte(41); g.save(); g.translate(cx, cy); g.rotate(q.giro === undefined ? -.32 : q.giro); g.beginPath(); g.rect(-R * 4, frente ? 0 : -R * 4, R * 8, R * 4); g.clip(); g.scale(1, k); const n = Math.max(24, Math.round((b - a) * R / 2.2)); for (let i = 0; i < n; i++) { const t = (i + .5) / n, r = (a + (b - a) * t) * R, f = Math.sin(t * Math.PI) ** .5 * (.35 + .65 * S()) * (S() < .12 ? .15 : 1); g.beginPath(); g.arc(0, 0, r, 0, 7); g.lineWidth = (b - a) * R / n * 1.25; g.strokeStyle = css(c.map(v => Math.min(1, v * (.75 + .4 * S()))), f * (q.forca || .8)); g.stroke(); } g.restore(); }
  /* gl e prog são os de js/mundo.js. poe(p, sem) escolhe o plano; fundo e frente desenham antes e depois do globo.
     d: { L, A, Rs: raio do globo na tela, R0: raio com o globo inteiro na tela, m: 0 no mapa aberto e 1 no globo, tri } */
  M.CeuPlano = function (gl, prog) {
    const PC = prog('in vec3 p; void main(){ gl_Position=vec4(p.xy,0.,1.); }', `uniform vec2 uL; uniform float uRs,uM,uK,uEs,uTem,uFr,uSi[64]; uniform vec3 uA,uB,uAr,uLz; uniform sampler2D uT; out vec4 o; float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
      void main(){ vec2 p=gl_FragCoord.xy-uL*.5,uv=vec2(.5+p.x/uK/uL.x,.5-p.y/uK/uL.y); vec4 t=uTem>0.?texture(uT,uv):vec4(0.); if(uFr>0.){ o=vec4(t.rgb*t.a,t.a)*uM; return; }
      float an=(atan(p.y,p.x)/6.2831853+1.)*64.-.5; int i0=int(an); float d=length(p)/uRs/mix(uSi[i0&63],uSi[(i0+1)&63],fract(an)); vec3 c=mix(uA,uB,smoothstep(.2,1.5,length(p)/uL.y*1.5)); vec2 g=floor(gl_FragCoord.xy/26.),f=fract(gl_FragCoord.xy/26.)-.5; float s=h(g); f-=(vec2(h(g+7.),h(g+3.))-.5)*.8; c+=mix(vec3(1.),uAr+.45,.5)*smoothstep(.06*s,.0,length(f))*step(1.-.26*uEs,s)*.8;
      c=mix(c,t.rgb,t.a*uM); vec2 n=p/max(length(p),1.); c+=uAr*exp(-(d>1.?(d-1.)*13.:(1.-d)*9.))*(.34+.5*max(0.,dot(n,normalize(uLz.xy+vec2(.0001)))))*uM; o=vec4(c,1.); }`);
    let P = null, sem = 1, chave = '', T = [null, null], v = null; const eu = {};
    eu.poe = (p, s) => { if (p === P && s === sem) return; P = p; sem = s; chave = ''; if (!p) { v = null; return; } const c = p.ceu || {}, fu = Array.isArray(c.fundo) && typeof c.fundo[0] === 'string' ? c.fundo : [c.fundo, c.fundo], a = hex(fu[0], [.09, .08, .06]), b = fu[0] !== fu[1] ? hex(fu[1]) : a.map(q => q * .5), so = c.sombra === undefined ? .66 : c.sombra, de = (p.luz && p.luz.dentro) || 0; v = { a, b, ar: c.ar === 0 ? [0, 0, 0] : c.ar ? hex(c.ar) : hex(c.halo, [.42, .62, .6]), semAr: c.ar === 0, es: c.estrelas === undefined ? 1 : c.estrelas, luz: c.luz || [-.5, .62, .75], so: [M.mis(1 - so, 1, de), M.mis(.18 + so, .1, de)] }; };
    Object.defineProperty(eu, 'v', { get: () => v });
    // a pintura do céu leva até meio segundo: fica guardada para os últimos planos, e a dos vizinhos é feita antes, com a tela parada
    const feitos = new Map(), nome = (p, s, d) => [p.id, s, d.L, d.A].join();
    function faz(p, s, d) { const k = nome(p, s, d), ja = feitos.get(k); if (ja) { feitos.delete(k); feitos.set(k, ja); return ja; } const T = [null, null], c = p.ceu || {}, luas = c.luas || [], e = Math.min(1, 1600 / Math.max(d.L, d.A)), L = Math.round(d.L * e), A = Math.round(d.A * e), R = d.R0 * e;
      [['tela', q => !q.frente], ['frente', q => q.frente]].forEach(([n, quais], i) => { const ls = luas.filter(quais); if (!c[n] && !ls.length && !c.anel) return; const cv = document.createElement('canvas'); cv.width = L; cv.height = A; const g = cv.getContext('2d'), arte = s => { if (!c[n]) return; g.save(); try { c[n](g, L, A, L / 2, A / 2, R, M.Sorte(s)); } catch (x) { console.error(x); } g.restore(); }; if (!i) arte(s); if (c.anel) anel(g, c.anel, L / 2, A / 2, R, !!i); for (const q of ls) lua(g, q, L / 2, A / 2, R); if (i) arte(s ^ 77);
        const t = T[i] = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, cv); for (const [k2, w] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k2, w); cv.width = 1; });
      feitos.set(k, T); for (const [v, q] of feitos) { if (feitos.size <= 4) break; if (v === k || v === chave) continue; for (const t of q) if (t) gl.deleteTexture(t); feitos.delete(v); } return T; }
    const pinta = d => { const k = nome(P, sem, d); if (k !== chave) { T = faz(P, sem, d); chave = k; } };
    eu.adianta = (p, s, d) => { if (!p || feitos.has(nome(p, s, d))) return false; faz(p, s, d); return true; };
    const passa = (d, fr) => { pinta(d); if (fr && !T[1]) return; const u = PC.u; gl.useProgram(PC.p); gl.bindVertexArray(d.tri); gl.disable(gl.CULL_FACE); if (fr) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); } else gl.disable(gl.BLEND); gl.uniform2f(u.uL, d.L, d.A); gl.uniform1f(u.uRs, d.Rs); gl.uniform1fv(u['uSi[0]'], d.si); gl.uniform1f(u.uM, d.m); gl.uniform1f(u.uK, d.Rs / d.R0); gl.uniform1f(u.uEs, v.es); gl.uniform1f(u.uTem, T[fr] ? 1 : 0); gl.uniform1f(u.uFr, fr); gl.uniform3f(u.uA, ...v.a); gl.uniform3f(u.uB, ...v.b); gl.uniform3f(u.uAr, ...v.ar); gl.uniform3f(u.uLz, ...v.luz); if (T[fr]) gl.bindTexture(gl.TEXTURE_2D, T[fr]); gl.drawArrays(gl.TRIANGLES, 0, 3); };
    eu.fundo = d => passa(d, 0); eu.frente = d => { if (d.m > 0) passa(d, 1); }; return eu;
  };
})(window.M);
