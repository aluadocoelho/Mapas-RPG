/* Computador simples, sem placa de vídeo ou com placa fraca: aqui mora quem percebe isso e quem alivia o desenho.
   Em vez de pintar a tela inteira a cada quadro, a vista de cima fica guardada numa folha um pouco maior que a tela. Passear só
   desloca a folha; pintar refaz só o pedaço mexido; o que falta chega em fases: borrão do mapa todo, rascunho e versão final.
   O resultado final é o mesmo do motor completo. */
(function (M) {
  'use strict';
  // ---------- que computador é este? 0 = placa boa, 1 = placa simples, 2 = sem placa (o processador desenha)
  M.Aparelho = function (gl) {
    let nome = ''; try { const e = gl.getExtension('WEBGL_debug_renderer_info'); nome = String(gl.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : gl.RENDERER) || ''); } catch (x) { /* navegador que esconde o nome: fica a medida */ }
    const sem = /swiftshader|llvmpipe|softpipe|basic render|software|warp/i.test(nome), boa = /RTX|GTX 1[06]|RX \d{3,4}|Arc\(TM\) [AB]\d|Apple M\d/i.test(nome);
    const fraca = /Intel.*(HD|UHD|GMA) ?Graphics|Intel\(R\) (HD|UHD)|Iris(?!.*Xe)|GeForce (GT |MX|[2-9]\d\dM?\b)|Quadro (K|NVS)|Radeon.*\b(HD|R[2-7])\b|Mali-(4|T|G3|G5)|Adreno.*\b[2-5]\d\d\b|PowerVR/i.test(nome);
    const pouco = !boa && ((navigator.deviceMemory || 8) <= 4 || (navigator.hardwareConcurrency || 8) <= 2);
    return { nome, nivel: sem ? 2 : fraca || pouco ? 1 : 0, sem };
  };

  const V0 = `#version 300 es
uniform vec4 uD,uS; uniform vec2 uT; out vec2 t; void main(){ vec2 c=vec2(gl_VertexID&1,gl_VertexID>>1); t=mix(uS.xy,uS.zw,c); vec2 p=mix(uD.xy,uD.zw,c)/uT*2.-1.; gl_Position=vec4(p.x,-p.y,0.,1.); }`;
  const F0 = `#version 300 es
precision highp float; uniform sampler2D uX; uniform float uA; in vec2 t; out vec4 o; void main(){ o=vec4(texture(uX,t).rgb,uA); }`;
  const LM = 1 << 18, C = 128, F = 256, perto = d => d - Math.round(d / LM) * LM;

  M.Folha = function (mo) {
    const gl = mo.gl, sh = (t, s) => { const x = gl.createShader(t); gl.shaderSource(x, s); gl.compileShader(x); return x; }, p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, V0)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, F0)); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('folha: ' + gl.getProgramInfoLog(p));
    const u = n => gl.getUniformLocation(p, n), U = { D: u('uD'), S: u('uS'), T: u('uT'), X: u('uX'), A: u('uA') }, vao = gl.createVertexArray(), eu = { custo: mo.nivel > 1 ? .4 : .05, feitos: 0, pior: 0, nitida: false, diario: [] };
    const alvo = (l, a) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, l, a); for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v); const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, fb, l, a }; }, solta = d => { if (d) { gl.deleteTexture(d.t); gl.deleteFramebuffer(d.fb); } };
    const vai = d => { gl.bindFramebuffer(gl.FRAMEBUFFER, d ? d.fb : null); gl.viewport(0, 0, d ? d.l : gl.drawingBufferWidth, d ? d.a : gl.drawingBufferHeight); };
    // cola um pedaço da textura; a tela tem o y para baixo e as folhas guardam o y do mapa direto
    function cola(de, D, S, T, alfa = 1, vira) { gl.useProgram(p); gl.bindVertexArray(vao); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, de.t); gl.uniform1i(U.X, 0); gl.uniform4f(U.D, D[0], vira ? T[1] - D[1] : D[1], D[2], vira ? T[1] - D[3] : D[3]); gl.uniform4f(U.S, S[0] / de.l, S[1] / de.a, S[2] / de.l, S[3] / de.a); gl.uniform2f(U.T, T[0], T[1]); gl.uniform1f(U.A, alfa); if (alfa < 1) { gl.enable(gl.BLEND); gl.blendEquation(gl.FUNC_ADD); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); } else gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND); gl.bindVertexArray(null); }

    /* S: a folha. X, Y: canto em pixels do mundo naquele zoom; fase por célula: 0 nada, 1 rascunho, 2 final; velho: mudou e precisa refazer. */
    let tk = -1e9, onde = '', tm = -1e9, S = null, vaga = null, fundo = null, chave = '', vezM = -1, quadroZ = 0, tz = 0, esp = null, vindo = [], sujos = [], PE = new Map(), PA = new Set(), fz = null, papelDe = null; const rts = new Map();
    const novaFolha = (l, a, z, X, Y) => { const nx = Math.ceil(l / C), ny = Math.ceil(a / C), v = vaga && vaga.l === nx * C && vaga.a === ny * C ? vaga : (solta(vaga), alvo(nx * C, ny * C)); vaga = null; return { d: v, z, X, Y, nx, ny, f: new Uint8Array(nx * ny), v: new Uint8Array(nx * ny) }; };
    const temp = (l, a) => { const k = l + 'x' + a; let r = rts.get(k); if (r) rts.delete(k); else r = []; rts.set(k, r); const d = r.pop() || alvo(l, a); if (rts.size > 8) { const [q, w] = rts.entries().next().value; w.forEach(solta); rts.delete(q); } return d; }, devolve = d => { const r = rts.get(d.l + 'x' + d.a); if (r && r.length < 2) r.push(d); else solta(d); };
    eu.larga = () => { if (S) solta(S.d); solta(vaga); if (fundo) solta(fundo.d); vindo.forEach(o => solta(o.d)); rts.forEach(r => r.forEach(solta)); rts.clear(); S = vaga = fundo = null; vindo = []; sujos = []; chave = ''; vezM = -1; };

    // ---------- o que mudou
    const tudo = () => { if (S) S.v.fill(1); sujos = []; if (fundo) fundo.velho = true; };
    eu.refaz = tudo; // as folhas das peças ficaram mais finas: repinta sem esvaziar a tela
    // r em quadrados do mapa. Longe do traço só a sombra comprida muda: isso espera a mão parar (velho = 2)
    function mexeu(r) { const m = mo.atual(); if (!S || !m) return; if (fundo) fundo.velho = true; sujos.push(r); if (sujos.length > 24) sujos = [M.junta(sujos)]; const z = S.z, q = 9, x0 = Math.floor(((r.x0 + m.ox - q) * z - S.X) / C), y0 = Math.floor(((r.y0 + m.oy - q) * z - S.Y) / C), x1 = Math.floor(((r.x1 + m.ox + q) * z - S.X) / C), y1 = Math.floor(((r.y1 + m.oy + q) * z - S.Y) / C); for (let j = Math.max(0, y0); j <= Math.min(S.ny - 1, y1); j++) for (let i = Math.max(0, x0); i <= Math.min(S.nx - 1, x1); i++) if (!S.v[j * S.nx + i]) S.v[j * S.nx + i] = 2; }
    mo.ouve = r => { if (S) mexeu({ x0: r.x0 / M.POR_Q, y0: r.y0 / M.POR_Q, x1: r.x1 / M.POR_Q, y1: r.y1 / M.POR_Q }); };
    // peças e paredes nunca são alteradas no lugar: quem mudou é outro objeto, então basta comparar os conjuntos
    // a única coisa que muda na própria peça é o telhado, que sobe e desce (t)
    const tetos = l => new Map(l.map(o => [o, o.t || 0])); let vezP = -1; function compara(pac) {
      if (vezP === mo.vez.pecas) return; vezP = mo.vez.pecas; const m = mo.atual(), nP = tetos(m.pecas), nW = new Set(m.paredes), l = [], poe = o => { const q = pac && pac.por[o.p], r = q ? Math.hypot(q.lx, q.ly) * o.e * .5 + Math.min(4, q.altura * o.e * 1.4) + (q.emite ? 5 : .3) : 2; l.push({ x0: o.x - r, y0: o.y - r, x1: o.x + r, y1: o.y + r }); }, par = w => l.push({ x0: Math.min(w.x1, w.x2) - 2.5, y0: Math.min(w.y1, w.y2) - 2.5, x1: Math.max(w.x1, w.x2) + 2.5, y1: Math.max(w.y1, w.y2) + 2.5 });
      let n = 0; for (const [o, t] of nP) if (PE.get(o) !== t) { n++; if (l.length < 400) poe(o); } for (const o of PE.keys()) if (!nP.has(o)) { n++; if (l.length < 400) poe(o); } for (const w of nW) if (!PA.has(w)) { n++; if (l.length < 400) par(w); } for (const w of PA) if (!nW.has(w)) { n++; if (l.length < 400) par(w); } PE = nP; PA = nW;
      const g = mo.fantasma; if (g !== fz) { if (fz) poe(fz); if (g) poe(g); fz = g; } if (n > 399) { tudo(); return; } if (l.length) l.length > 12 ? mexeu(M.junta(l)) : l.forEach(mexeu);
    }

    // ---------- trabalho: um pedido de cada vez, e o próximo só depois que o aparelho acabou o anterior
    const ds = [], livre = () => { if (!esp) return true; const s = gl.clientWaitSync(esp.s, 0, 0); if (s === gl.TIMEOUT_EXPIRED) return false; gl.deleteSync(esp.s); const d = performance.now() - esp.t; // parte do tempo é fixa (mostrar a tela, esperar a vez): só o que passa disso depende do tamanho do pedido
      ds.push(d); if (ds.length > 24) ds.shift(); const fixo = ds.length < 3 ? d * .6 : Math.min(...ds); if (esp.px > 4e4) eu.custo = eu.custo * .7 + .3 * M.lim((d - fixo * .8) / esp.px * 1000, .004, 3); eu.pior = Math.max(eu.pior, d); eu.diario.push([esp.que, Math.round(esp.px / 1000), Math.round(d)]); if (eu.diario.length > 200) eu.diario.shift(); esp = null; return true; };
    const marca = (px, que = '') => { esp = { s: gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), t: performance.now(), px, que }; gl.flush(); }, mgDe = z => Math.ceil(Math.min(2.2 * z, 180)), pxDe = (l, a, z) => (l + 2 * mgDe(z)) * (a + 2 * mgDe(z)), ms = px => px * eu.custo / 1000;
    // pinta o retângulo [x0,y0,x1,y1] da folha com 1/e da finura
    function pinta(r, e, op, funde) { const m = mo.atual(), l = r[2] - r[0], a = r[3] - r[1], d = temp(Math.ceil(l / e), Math.ceil(a / e)), z = S.z / e; mo.quadro({ x: (S.X + r[0]) / S.z - m.ox, y: (S.Y + r[1]) / S.z - m.oy, z, l: d.l, a: d.a }, { ...op, pincel: null, nitido: 1, janela: [(S.X + r[0]) / e, (S.Y + r[1]) / e, eu.alt / e] }, d); marca(pxDe(d.l, d.a, z), 'pinta' + e); eu.feitos++; vindo.push({ d, r, e, t0: funde ? performance.now() : -1e9, S }); }
    const cobre = (r, f) => { for (let j = Math.floor(r[1] / C); j * C < r[3]; j++) for (let i = Math.floor(r[0] / C); i * C < r[2]; i++) { S.f[j * S.nx + i] = f; S.v[j * S.nx + i] = 0; } };

    function trabalha(v, op, mexendo, painel) {
      mo.pressa = mexendo && mo.nivel > 1; const m = mo.atual(), z = S.z, nx = S.nx, ny = S.ny, vx = (v.x + m.ox) * z - S.X, vy = (v.y + m.oy) * z - S.Y, teto = mexendo ? 42 : mo.nivel > 1 ? 230 : 60;
      // remendo: só o que a mão acabou de mudar, na hora
      if (sujos.length) { const q = M.junta(sujos), g = 1.2; sujos = []; const r = [Math.max(0, vx - 8, (q.x0 + m.ox - g) * z - S.X), Math.max(0, vy - 8, (q.y0 + m.oy - g) * z - S.Y), Math.min(nx * C, vx + v.l + 8, (q.x1 + m.ox + g) * z - S.X), Math.min(ny * C, vy + v.a + 8, (q.y1 + m.oy + g) * z - S.Y)].map((k, i) => (i < 2 ? Math.floor(k / 16) : Math.ceil(k / 16)) * 16); r[2] = Math.min(r[2], nx * C); r[3] = Math.min(r[3], ny * C); if (r[2] > r[0] && r[3] > r[1]) { const px = pxDe(r[2] - r[0], r[3] - r[1], z), e = ms(px) < 110 ? 1 : ms(px / 4) < 110 ? 2 : 4; pinta(r, e, op, false); if (e > 1) for (let j = Math.floor(r[1] / C); j * C < r[3]; j++) for (let i = Math.floor(r[0] / C); i * C < r[2]; i++) if (!S.v[j * nx + i]) S.v[j * nx + i] = 2; return true; } }
      // o borrão do mapa inteiro, que aparece por baixo de tudo que ainda não chegou
      if (!mexendo || !fundo) if (!fundo || fundo.velho && !mo.cruas() && fundo.t < performance.now() - 900 || fundo.vez !== mo.vez.mapa) { const e = 512 / Math.max(m.larg, m.alt), l = Math.round(m.larg * e), a = Math.round(m.alt * e); if (fundo && (fundo.d.l !== l || fundo.d.a !== a)) { solta(fundo.d); fundo = null; } fundo = { d: fundo ? fundo.d : alvo(l, a), X: m.ox, Y: m.oy, L: m.larg, A: m.alt, vez: mo.vez.mapa, velho: false, t: performance.now() }; mo.quadro({ x: 0, y: 0, z: e, l, a }, { ...op, grade: 0, pincel: null, nitido: 1, janela: [0, 0, eu.alt * e / z] }, fundo.d); marca(pxDe(l, a, e), 'base'); return true; }
      const foco = { x: v.x + v.l / z / 2, y: v.y + v.a / z / 2 }, tela = { x0: v.x - 1, y0: v.y - 1, x1: v.x + v.l / z + 1, y1: v.y + v.a / z + 1 };
      if (mo.adianta()) { marca(0, 'material'); return true; }
      let pr; const remexe = (l, g) => { for (const q of l) { const a = Math.floor(((q.x0 + m.ox - g) * z - S.X) / C), b = Math.floor(((q.y0 + m.oy - g) * z - S.Y) / C), c = Math.floor(((q.x1 + m.ox + g) * z - S.X) / C), d = Math.floor(((q.y1 + m.oy + g) * z - S.Y) / C); for (let j = Math.max(0, b); j <= Math.min(ny - 1, d); j++) for (let i = Math.max(0, a); i <= Math.min(nx - 1, c); i++) if (S.f[j * nx + i] === 2 && !S.v[j * nx + i]) S.v[j * nx + i] = 2; } };
      // sem o relevo de rascunho não há o que pintar. Se a pessoa está mudando a luz, mostra o que tem e acerta as sombras quando ela parar
      if (!(performance.now() - tk < 260 && S.f.some(k => k)) && (pr = mo.prepara(tela, foco))) { marca(0, 'relevo'); /* o que já tinha sido pintado com a sombra antiga volta para a fila */ remexe([pr], pr.B ? 0 : 3); if (fundo) fundo.velho = true; return true; }
      // células que podem ser pintadas: dentro do que existe do mundo, com folga na beira que ainda vai crescer
      const B = 6, X0 = m.mundo ? (m.ox + B) * z - S.X : -1e9, X1 = m.mundo ? (m.ox + m.larg - B) * z - S.X : 1e9, Y0 = m.mundo && m.oy > 0 ? (m.oy + B) * z - S.Y : -1e9, Y1 = m.mundo && m.oy + m.alt < LM ? (m.oy + m.alt - B) * z - S.Y : 1e9, pode = (i, j) => i * C >= X0 && (i + 1) * C <= X1 && j * C >= Y0 && (j + 1) * C <= Y1, ve = (i, j) => (i + 1) * C > vx && i * C < vx + v.l && (j + 1) * C > vy && j * C < vy + v.a, quer = painel;
      const junta = (f, tetoMs, e, r0) => { // a célula certa mais perto do foco, crescendo em retângulo enquanto couber no tempo
        let me = null, md = 1e18; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (f(i, j)) { const d = Math.hypot((i + .5) * C - quer[0], (j + .5) * C - quer[1]); if (d < md) { md = d; me = [i, j]; } } if (!me) return null; let [a, b] = me, c = a + 1, d = b + 1, cresce = true; const conta = (x, y, X, Y) => { let n = 0; for (let j = y; j < Y; j++) for (let i = x; i < X; i++) if (!pode(i, j)) return -1; else if (f(i, j)) n++; return n; };
        while (cresce) { cresce = false; for (const [x, y, X, Y, q] of [[a - 1, b, c, d, [a - 1, b, a, d]], [a, b, c + 1, d, [c, b, c + 1, d]], [a, b - 1, c, d, [a, b - 1, c, b]], [a, b, c, d + 1, [a, d, c, d + 1]]]) { if (x < 0 || y < 0 || X > nx || Y > ny || ms(pxDe((X - x) * C / e, (Y - y) * C / e, z / e)) > tetoMs) continue; const n = conta(...q); if (n * 2 < (q[2] - q[0]) * (q[3] - q[1])) continue; a = x; b = y; c = X; d = Y; cresce = true; } } return [a * C, b * C, c * C, d * C]; };
      const falta = (i, j) => pode(i, j) && (S.v[j * nx + i] === 1 || !S.f[j * nx + i]);
      // rascunho do que está na tela, se a versão final não couber no tempo
      let r = junta((i, j) => ve(i, j) && falta(i, j), teto, 1); if (r) { let n = 0; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) if (ve(i, j) && falta(i, j)) n++; const cel = (r[2] - r[0]) * (r[3] - r[1]) / C / C; if (n > cel * 1.5 || ms(pxDe(r[2] - r[0], r[3] - r[1], z)) > teto * 2) { const e = ms(pxDe(v.l / 3, v.a / 3, z / 3)) < 260 ? 3 : 4; r = junta((i, j) => ve(i, j) && falta(i, j), mexendo ? 60 : 260, e) || r; pinta(r, e, op, true); cobre(r, 1); return true; } pinta(r, 1, op, true); cobre(r, 2); return true; }
      if (mexendo && mo.nivel > 1) return S.f.some((k, q) => k < 2) || S.v.some(k => k);
      if (mexendo) eu.nitida = false;
      // relevo final das quadras, das mais perto para as mais longe; depois a versão final do desenho
      const visto = (i, j) => pode(i, j) && (S.f[j * nx + i] < 2 || S.v[j * nx + i]); const obra = () => { const o = mo.obra(foco, 3, mo.nivel > 1); if (!o) return false; if (o[0] === 3) return true; marca(0, o[0] === 2 ? 'altura' : o[2] ? 'sombra' : 'rede'); if (o[2]) mo.pronta(o[2]); const g = o[0] ? 1 : 0; remexe(o[1], g); return true; };
      const alto = mo.pendente(v.x - 3, v.y - 3, v.x + v.l / z + 3, v.y + v.a / z + 3), emObra = (i, j) => { const x = (S.X + i * C) / z - m.ox, y = (S.Y + j * C) / z - m.oy; return mo.pendente(x - 1, y - 1, x + C / z + 1, y + C / z + 1); },
        // com a rede no processador as montanhas chegam logo: onde elas ainda faltam, o rascunho espera e a célula é pintada uma vez só
        prim = (i, j) => ve(i, j) && pode(i, j) && S.f[j * nx + i] < 2 && !(mo.noProc() && emObra(i, j)), resto = (i, j) => ve(i, j) && visto(i, j);
      // primeiro a tela inteira nítida, com as montanhas ainda em rascunho; depois elas, e por fim só o que elas mudaram
      r = junta(alto ? prim : resto, teto, 1); if (r) { pinta(r, 1, op, true); cobre(r, 2); return true; } if (alto) return obra();
      if (mexendo) return true; eu.nitida = true; if ((pr = mo.prepara(null, foco))) { marca(0, 'relevo fora'); remexe([pr], pr.B ? 0 : 3); fundo.velho = true; return true; } if (obra()) return true;
      r = junta(visto, teto, 1); if (r) { pinta(r, 1, op, false); cobre(r, 2); return true; } return !!fundo && fundo.velho;
    }

    /* v: {x,y,z,l,a} em pixels da tela. mexendo: a mão está no mapa. Devolve se ainda há o que fazer. */
    eu.quadro = (v, op, mexendo, pac, calmo) => {
      const m = mo.atual(), agora = performance.now(), T = [v.l, v.a]; eu.alt = v.a; { const c = (v.x + m.ox) + ' ' + (v.y + m.oy); if (c !== onde) { onde = c; tm = agora; } mexendo = mexendo || agora - tm < 200; } const k = [op.hora, op.nevoa, op.chuva, op.grade, op.gradeForca, op.papel, op.fundo, op.linha, mo.tema, mo.rede].join(); op = { ...op, tempo: 0 };
      if (vezM !== mo.vez.mapa) { const anda = mo.vez.desliza && vezM === mo.vez.mapa - 1; vezM = mo.vez.mapa; if (!anda) { eu.nitida = false; if (S) { solta(S.d); S = null; } if (fundo) { solta(fundo.d); fundo = null; } vindo.forEach(o => devolve(o.d)); vindo = []; } PE = tetos(m.pecas); PA = new Set(m.paredes); vezP = mo.vez.pecas; fz = mo.fantasma; sujos = []; }
      if (k !== chave) { chave = k; tk = agora; tudo(); } compara(pac);
      if (v.z !== quadroZ) { quadroZ = v.z; tz = agora; }
      const W = v.l + 2 * F, H = v.a + 2 * F, vX = (v.x + m.ox) * v.z, vY = (v.y + m.oy) * v.z, nl = Math.ceil(W / C) * C, na = Math.ceil(H / C) * C;
      // zoom novo ou tela de outro tamanho: a folha velha é esticada na nova e serve de base até a nova chegar
      const outra = !S || S.nx * C !== nl || S.ny * C !== na || (S.z !== v.z && agora - tz > (mexendo ? 260 : 90)), longe = S && S.z === v.z && (vX < S.X || vY < S.Y || vX + v.l > S.X + nl || vY + v.a > S.Y + na);
      if (outra || longe) {
        const A = S, X = Math.floor((vX - F) / C) * C, Y = Math.floor((vY - F) / C) * C, n = novaFolha(W, H, v.z, X, Y); vindo.forEach(o => { if (A && o.S === A) assenta(o); devolve(o.d); }); vindo = []; vai(n.d); const c = op.beiraCor || [0, 0, 0]; gl.clearColor(c[0], c[1], c[2], 1); gl.clear(gl.COLOR_BUFFER_BIT); S = n; if (fundo) baseDe(n.d, X, Y, v.z);
        if (A) { const e = v.z / A.z, dx = A.X * e - X, dy = A.Y * e - Y; for (let j = 0; j < A.ny; j++) for (let i = 0; i < A.nx; i++) if (A.f[j * A.nx + i]) { const x = i * C, y = j * C; cola(A.d, [dx + x * e, dy + y * e, dx + (x + C) * e, dy + (y + C) * e], [x, y, x + C, y + C], [n.d.l, n.d.a], 1, true); } if (e === 1 && !(dx % C) && !(dy % C)) for (let j = 0; j < n.ny; j++) for (let i = 0; i < n.nx; i++) { const a = i - dx / C, b = j - dy / C; if (a >= 0 && b >= 0 && a < A.nx && b < A.ny) { n.f[j * n.nx + i] = A.f[b * A.nx + a]; n.v[j * n.nx + i] = A.v[b * A.nx + a]; } } if (vaga) solta(vaga); vaga = A.d; }
      }
      const lv = livre(); let resta = true; if (lv) resta = S.z === v.z ? trabalha(v, op, mexendo, [vX - S.X + v.l / 2, vY - S.Y + v.a / 2]) : true;
      // o que ficou pronto entra devagar por cima e depois passa a fazer parte da folha
      const e = v.z / S.z, ox = e === 1 ? Math.round(S.X - vX) : S.X * e - vX, oy = e === 1 ? Math.round(S.Y - vY) : S.Y * e - vY; vindo = vindo.filter(o => { if (calmo || agora - o.t0 > 220) { assenta(o); devolve(o.d); return false; } return true; });
      vai(null); gl.viewport(0, 0, v.l, v.a); const c = op.beiraCor || [0, 0, 0]; gl.clearColor(c[0], c[1], c[2], 1); gl.clear(gl.COLOR_BUFFER_BIT); if (fundo && (e !== 1 || !lv || resta)) baseDe(null, vX, vY, v.z, T); 
      if (e === 1 && !S.f.includes(0)) cola(S.d, [ox, oy, ox + S.d.l, oy + S.d.a], [0, 0, S.d.l, S.d.a], T); else for (let j = 0; j < S.ny; j++) for (let i = 0; i < S.nx; i++) if (S.f[j * S.nx + i] || !fundo) { let a = i; while (a + 1 < S.nx && S.f[j * S.nx + a + 1]) a++; const x = i * C, y = j * C, X = (a + 1) * C; cola(S.d, [ox + x * e, oy + y * e, ox + X * e, oy + (y + C) * e], [x, y, X, y + C], T); i = a; }
      for (const o of vindo) cola(o.d, [ox + o.r[0] * e, oy + o.r[1] * e, ox + o.r[2] * e, oy + o.r[3] * e], [0, 0, o.d.l, o.d.a], T, Math.min(.999, (agora - o.t0) / 220));
      gl.bindTexture(gl.TEXTURE_2D, null); return resta || vindo.length > 0 || !!esp;
    };
    // na abertura a tela de espera fica até o primeiro desenho existir de verdade
    eu.primeira = async (ms = 20000) => { const t = performance.now(); while (performance.now() - t < ms && !(fundo && !esp)) await new Promise(r => setTimeout(r, 40)); };
    const assenta = o => { if (o.S !== S) return; vai(S.d); cola(o.d, o.r, [0, 0, o.d.l, o.d.a], [S.d.l, S.d.a], 1, true); };
    // o borrão, esticado para onde for preciso
    function baseDe(d, X, Y, z, T) { vai(d); if (!d) gl.viewport(0, 0, T[0], T[1]); const x = (fundo.X * z) - X, y = (fundo.Y * z) - Y; cola(fundo.d, [x, y, x + fundo.L * z, y + fundo.A * z], [0, 0, fundo.d.l, fundo.d.a], d ? [d.l, d.a] : T, 1, !!d); }
    eu.pronta = () => !!S && !esp && !vindo.length && !sujos.length && !S.v.some(k => k) && !mo.fila() && !mo.cruas(); eu.fases = () => S ? { z: S.z, f: [...S.f], v: [...S.v] } : null; return eu;
  };
})(window.M);
