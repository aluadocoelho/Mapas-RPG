/* A vista: de cima ou inclinada. Aqui moram a câmera, os botões e os gestos; quem desenha é js/inclinado.js.
   O enquadramento V continua sendo o mesmo da vista de cima (canto e pixels por quadrado): a câmera olha para o meio dele. */
(function (M) {
  'use strict';
  const G = Math.PI / 180, LADO = { g: 32 * G, i: 47 * G }, MAX = 68 * G, volta = a => Math.atan2(Math.sin(a), Math.cos(a));
  M.Vista = function (o) {
    const { mo, tela, V, area, pede, calmo } = o, eu = { quer: false, pausa: false }, C = { g: 0, i: 0 }, A = { g: 0, i: 0 }, $ = s => document.querySelector(s), cx = $('#olhar'); let In = null, an = null, muro = null, ult = { ...LADO }, indo = null;
    const mapa = () => o.mapa(), FOV = i => M.mis(.8, 24, M.sua(0, 32 * G, i)) * G, mist = () => M.lim(Math.max(C.i / (3 * G), Math.abs(volta(C.g)) / (2 * G)), 0, 1);
    const script = u => window.CARGA ? CARGA.traz(u) : new Promise(ok => { const s = document.createElement('script'); s.src = u; s.onload = () => ok(true); s.onerror = () => ok(false); document.head.append(s); }), PAC = {}; window.MODELOS_PACOTE = (id, p) => { PAC[id] = p; };

    // ligada: a tela mostra a maquete, nem que seja a caminho de deitar
    eu.on = () => !!In && !!In.dados() && !!mapa() && o.vista() !== 'mundo' && (C.i > .0005 || Math.abs(C.g) > .0005);
    eu.inclina = () => eu.quer && !eu.pausa;
    // a câmera só desce quando o que vai aparecer já está pronto por baixo: até lá ela fica deitada (inclinação quase zero, que já desenha a maquete)
    let aguarda = null; eu.pronta = () => !!In && !!In.dados() && !In.falta && !mo.obras(); Object.defineProperty(eu, 'aguarda', { get: () => !!aguarda });
    const visao = k => { const r = area(), cx = V.x + r.width / V.z / 2, cy = V.y + r.height / V.z / 2; return { x: cx, y: cy, h: In && In.alvoH && C.i > 0 ? In.alvoH(cx, cy) * M.sua(0, .35, C.i) : 0, z: V.z * k, g: C.g, i: C.i, fov: FOV(C.i) }; }, cam = () => { const r = area(); return In.camera(visao(1), r.width, r.height); };
    const centro = (x, y, z = V.z) => { const r = area(); V.z = z; V.x = x - r.width / z / 2; V.y = y - r.height / z / 2; };
    const plano = (c, x, y, h = 0) => { const [p, d] = c.raio(x, y), t = (h - p[2]) / Math.min(d[2], -.03); return [p[0] + d[0] * t, p[1] + d[1] * t]; };

    // ---------- carregar: só na primeira vez que alguém inclina
    const temCastelo = () => { const m = mapa(); return !!(m && M.fora && (m.mundo || m.mundoVivo || M.fora.lista(m).length)); };
    eu.prepara = async cen => { if (!In) In = M.Inclinado(mo, tela); if (temCastelo()) In.comCastelo(); /* com os outros, e não sozinho no primeiro desenho (T-081) */ const l = [In.pronto(p => o.avanca(.15 + p * .85))]; if (!In.modelos[cen]) l.push((async () => { if (!PAC[cen]) await script('modelos/' + cen + '.js'); if (PAC[cen]) { await In.carregaModelos(cen, PAC[cen]); PAC[cen] = null; } })()); if (temSom(cen)) l.push((async () => { const id = cen + '_sombrios'; if (!PAC[id]) await script('modelos/' + id + '.js'); if (PAC[id]) await In.carregaModelos(id, PAC[id]); else In.modelos[id] = { por: {} }; PAC[id] = null; })()); for (const t of terrenosDe(cen)) l.push(eu.modeloTerreno(cen, t)); await Promise.all(l); };
    // a folha de um terreno especial traz as suas malhas; só pesa para quem já inclinou
    eu.modeloTerreno = async (cen, ter) => { const id = cen + '_' + ter, T = M.TERRENOS[ter], f = T ? T.folhas[cen] : id; if (!In || In.modelos[id] || !f) return; if (T) { In.aqueceTerreno(ter); await In.terrenoPronto(ter); } if (!PAC[f]) await script('modelos/' + f + '.js'); if (PAC[f]) await In.carregaModelos(id, PAC[f]); else In.modelos[id] = { por: {} }; PAC[f] = null; };
    eu.largaTerreno = (cen, ter) => { if (In) In.largaModelos(cen + '_' + ter); }; eu.esquece = () => { if (In && !eu.on()) In.esquece(); };
    const terrenosDe = cen => { const P = mo.pecas(); return ((P && P.partes) || []).filter(p => p.ter).map(p => p.ter); };
    const temSom = cen => { const P = mo.pecas(); return !!(P && P.soma && In && !In.modelos[cen + '_sombrios']); }; // as peças dos domínios sombrios têm pacote de modelos próprio
    async function vai(liga) {
      if (indo) return; if (liga && !o.consente(() => vai(true))) return; const cen = mapa().cenario; if (liga && (!In || !In.modelos[cen] || temSom(cen))) { indo = true; mostra(true); o.espera('Levantando paredes e telhados'); try { await eu.prepara(cen); } catch (e) { console.error(e); indo = null; o.espera(null); mostra(); o.recado('Este aparelho não consegue inclinar o mapa.'); return; } indo = null; o.espera(null); }
      eu.quer = liga; mostra(); o.lembra(liga); segue();
    }
    // leva a câmera para onde ela deve estar agora
    function segue(ms = 620) { const d = eu.inclina() ? { ...ult } : { g: 0, i: 0 }; C.g = volta(C.g); if (d.i && In && o.vista() !== 'mundo') { mo.tema = mapa().cenario; In.sinc(); } anima(d, ms); o.mudou(); }
    function anima(d, ms) { Object.assign(A, d); aguarda = null; if (o.vista() === 'mundo') { C.g = C.i = 0; an = null; return; } if (d.i && C.i < .0005) { an = null; C.i = .0006; aguarda = { ms, t0: performance.now() }; } else parte(ms); mostra(); pede(); }
    const parte = ms => { an = { de: { ...C }, t0: performance.now(), ms: calmo ? 1 : ms }; };
    eu.passo = t => { let f = false; if (aguarda) { if (o.livre() && (eu.pronta() || t - aguarda.t0 > 2600)) { const { ms } = aguarda; aguarda = null; parte(ms); } f = true; } if (an) { const k = M.lim((t - an.t0) / an.ms, 0, 1), e = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; C.g = M.mis(an.de.g, A.g, e); C.i = M.mis(an.de.i, A.i, e); mostra(); if (k >= 1) { an = null; C.g = A.g = volta(A.g); if (C.i < .0005 && Math.abs(C.g) < .0005) { C.i = C.g = 0; o.chegou(); } } f = true; }
      if (muro) { const k = Math.min(1, (t - muro.t0) / (calmo ? 1 : 320)); In.corte = M.mis(muro.de, muro.pa, k * k * (3 - 2 * k)); if (k >= 1) muro = null; f = true; } return f || (eu.on() && In.falta); };
    eu.troca = () => vai(!eu.quer); eu.para = liga => { if (liga !== eu.quer) vai(liga); };
    // enquanto a pessoa abre terreno novo o mapa deita, e depois volta
    eu.deita = s => { if (eu.pausa === s) return; eu.pausa = s; if (eu.quer) segue(420); mostra(); };
    // no mundo, de longe, é sempre de cima; ao chegar na mesa a câmera desce de novo
    eu.chega = () => { C.g = C.i = 0; an = aguarda = null; if (eu.inclina()) segue(760); mostra(); }; eu.larga = () => { C.g = C.i = 0; an = aguarda = null; mostra(); };

    // ---------- desenho
    eu.desenha = (k, op) => In.quadro(visao(k), { ...op, solto: !!op.mundo }, mist());
    eu.foto = (op, L, Al, passo) => { const r = area(), v = visao(L / r.width); return In.foto(v, { ...op, solto: !!op.mundo }, L, Al, passo); };
    // de quadrado do mapa para a tela, em cima do chão
    eu.ponto = (x, y, h, c = cam()) => { const m = mapa(), z = h === undefined ? In.chao(M.lim(x, 0, m.larg), M.lim(y, 0, m.alt)) : h; return c.proj([x, y, z]); };
    eu.giro = () => C.g;
    eu.raio = (x, y) => { const r = area(); return cam().raio(x - r.left, y - r.top); };
    eu.regua = () => { const c = cam(); return (x, y, h) => eu.ponto(x, y, h, c); };
    eu.chao = (x, y) => { const r = area(), c = cam(), p = In.aponta(c, x - r.left, y - r.top); if (p) return { x: p[0], y: p[1] }; const q = plano(c, x - r.left, y - r.top); return { x: q[0], y: q[1] }; };
    // muro debaixo do cursor: procura do alto para o pé, porque o de cima está mais perto do olho
    eu.muroEm = (x, y, f) => { const r = area(), c = cam(), al = M.TEMAS[mapa().cenario].parede.alt * In.corte, p = eu.chao(x, y), b = In.chao(M.lim(p.x, 0, mapa().larg), M.lim(p.y, 0, mapa().alt)); for (let k = 8; k >= 0; k--) { const q = plano(c, x - r.left, y - r.top, b + al * k / 8), w = M.pincel.paredeEm(mapa(), q[0], q[1], f * .45); if (w) return { x: q[0], y: q[1] }; } return p; };
    // peça debaixo do cursor: a caixa dela em pé, a mais próxima do olho
    eu.pecaEm = (x, y) => { const r = area(), pac = o.pac(), c = cam(), [p, d] = c.raio(x - r.left, y - r.top); let me = null, mt = 1e9, chata = null; for (const q of mapa().pecas) { const s = pac.por[q.p]; if (!s) continue; const h0 = In.chao(M.lim(q.x, 0, mapa().larg), M.lim(q.y, 0, mapa().alt)), cg = Math.cos(q.g), sg = Math.sin(q.g), lo = v => [cg * v[0] + sg * v[1], -sg * v[0] + cg * v[1], v[2]], P = lo([p[0] - q.x, p[1] - q.y, p[2] - h0]), D = lo(d), H = s.chato ? .12 : s.altura * q.e, redonda = s.grupo === 'natureza' && !s.chato ? .8 : 1, B = [[-s.lx / 2, s.lx / 2], [-s.ly / 2, s.ly / 2]].map(b => b.map(z => z * q.e * redonda)).concat([[0, H]]); let a = 0, b = 1e9; for (let k = 0; k < 3; k++) { const u = (B[k][0] - P[k]) / (D[k] || 1e-9), w = (B[k][1] - P[k]) / (D[k] || 1e-9); a = Math.max(a, Math.min(u, w)); b = Math.min(b, Math.max(u, w)); } if (a > b) continue; if (s.chato) { chata = q; continue; } if (a < mt) { mt = a; me = q; } } return me || chata; };

    // nomes em pé, sempre de frente
    const lugar = (q, P) => { const a = P(q.x, q.y), b = P(q.x, q.y, 0), c = cam(); return { x: a[0], y: a[1], z: c.d * V.z / Math.max(1, b[2]) }; };
    eu.nomes = (g, k = 1, P = eu.regua()) => { const m = mapa(), tira = m.nomes.filter(q => q.pts), pe = m.nomes.filter(q => !q.pts).map(q => ({ q, l: lugar(q, P) })).sort((a, b) => a.l.y - b.l.y); for (const q of tira) { const L = q.pts.map(p => P(M.lim(p[0], 0, m.larg), M.lim(p[1], 0, m.alt))); let i = 0; M.escreveNomes(g, { ...m, nomes: [{ ...q, pts: L.map((_, i) => [i, i]) }] }, i => L[i][0] * k, i => L[i][1] * k, V.z * k); }
      // dois nomes no mesmo lugar da tela: fica o maior. Editando nomes, aparecem todos
      if (!o.todos()) { const cx = [], fica = new Set(); for (const e of pe.slice().sort((a, b) => b.l.z * M.LETRA[b.q.k].t - a.l.z * M.LETRA[a.q.k].t)) { const b = M.caixaNome(m, e.q), k = [(b[0] - e.q.x) * e.l.z + e.l.x, (b[1] - e.q.y) * .8 * e.l.z + e.l.y, (b[2] - e.q.x) * e.l.z + e.l.x, (b[3] - e.q.y) * .8 * e.l.z + e.l.y]; if (cx.some(q => k[0] < q[2] && k[2] > q[0] && k[1] < q[3] && k[3] > q[1])) continue; cx.push(k); fica.add(e); } for (let i = pe.length - 1; i >= 0; i--) if (!fica.has(pe[i])) pe.splice(i, 1); }
      for (const { q, l } of pe) M.escreveNomes(g, { ...m, nomes: [q] }, () => l.x * k, () => l.y * k, l.z * k); };
    eu.caixaNome = q => { const b = M.caixaNome(mapa(), q), l = lugar(q, eu.regua()); return [l.x + (b[0] - q.x) * l.z, l.y + (b[1] - q.y) * l.z, l.x + (b[2] - q.x) * l.z, l.y + (b[3] - q.y) * l.z]; };
    eu.nomeEm = (x, y, f) => { const r = area(), l = mapa().nomes; x -= r.left; y -= r.top; for (let i = l.length - 1; i >= 0; i--) { if (l[i].pts || !M.LETRA[l[i].k]) continue; const b = eu.caixaNome(l[i]); if (x > b[0] - f && x < b[2] + f && y > b[1] - f && y < b[3] + f) return l[i]; } return null; };

    // ---------- gestos
    eu.passeia = (ev, gira) => { const r = area(), c = cam(), x = ev.clientX - r.left, y = ev.clientY - r.top, v = { ...V }, g0 = C.g, i0 = C.i, p = plano(c, x, y); an = null; return { passeio: true, v, bruto: e => { const X = e.clientX - r.left, Y = e.clientY - r.top; if (gira) { C.g = A.g = g0 - (X - x) * .0065; C.i = A.i = M.lim(i0 - (Y - y) * .0055, 6 * G, MAX); ult = { g: volta(C.g), i: C.i }; mostra(); } else { const q = plano(c, X, Y); V.x = v.x + p[0] - q[0]; V.y = v.y + p[1] - q[1]; o.prende(); } pede(); } }; };
    eu.pinca = (dedos, longe) => { const r = area(), c = cam(), v = { ...V }, g0 = C.g, le = () => [...dedos.values()].map(e => [e.clientX - r.left, e.clientY - r.top]), meio = l => [(l[0][0] + l[1][0]) / 2, (l[0][1] + l[1][1]) / 2], dist = l => Math.hypot(l[0][0] - l[1][0], l[0][1] - l[1][1]), ang = l => Math.atan2(l[1][1] - l[0][1], l[1][0] - l[0][0]), l0 = le(), p = plano(c, ...meio(l0)); an = null; let solto = false;
      return { pinca: true, v, bruto: () => { const l = le(); if (l.length < 2) return; const z = v.z * dist(l) / Math.max(20, dist(l0)); if (longe(z)) return; const w = r.width / v.z / 2, h = r.height / v.z / 2, q = plano(c, ...meio(l)); let t = volta(ang(l) - ang(l0)); if (!solto && Math.abs(t) < .12) t = 0; else { if (!solto) solto = t; t -= Math.sign(solto) * .12; } const zz = o.limZ(z), e = v.z / zz, a = (q[0] - v.x - w) * e, b = (q[1] - v.y - h) * e, ct = Math.cos(-t), st = Math.sin(-t); centro(p[0] - a * ct + b * st, p[1] - a * st - b * ct, zz); C.g = A.g = g0 - t; ult.g = volta(C.g); mostra(); o.prende(); pede(); } }; };
    // aproxima mantendo debaixo do cursor o mesmo ponto do chão
    eu.aproxima = (z, x, y) => { const r = area(), p = plano(cam(), x - r.left, y - r.top), k = 1 - V.z / z, a = V.x + r.width / V.z / 2, b = V.y + r.height / V.z / 2, u = a + (p[0] - a) * k, w = b + (p[1] - b) * k; return { z, x: u - r.width / z / 2, y: w - r.height / z / 2 }; };
    // enquadra a maquete toda: mede os cantos na tela e corrige zoom e centro
    eu.inteiro = () => { const m = mapa(), r = area(), l = r.width, h = r.height, D = In.dados(), q = { x: m.larg / 2, y: m.alt / 2, z: Math.min(l / (m.larg + 1), h / (m.alt + 1)) }, T = eu.inclina() ? ult : { g: 0, i: 0 }; for (let k = 0; k < 8; k++) { const c = In.camera({ ...q, h: 0, ...T, fov: FOV(T.i) }, l, h), P = []; for (const x of [0, m.larg]) for (const y of [0, m.alt]) for (const z of [-(D ? D.fundo : 1), 1.6]) P.push(c.proj([x, y, z])); const X = P.map(p => p[0]), Y = P.map(p => p[1]), x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y), dx = ((x0 + x1) / 2 - l / 2) / q.z, dy = ((y0 + y1) / 2 - h * .5) / q.z / Math.max(.3, Math.cos(T.i)), cg = Math.cos(T.g), sg = Math.sin(T.g); q.x += cg * dx - sg * dy; q.y += sg * dx + cg * dy; q.z *= Math.min(l * .95 / (x1 - x0), h * .92 / (y1 - y0)); } return { z: q.z, x: q.x - l / q.z / 2, y: q.y - h / q.z / 2 }; };
    eu.gira = s => { if (!eu.inclina()) return; const g = (Math.round(A.g / (45 * G) + s * .51)) * 45 * G; ult.g = volta(g); anima({ g, i: ult.i }, 380); };

    // ---------- botões
    function mostra(espera) {
      const l = espera || eu.quer, ab = l && !eu.pausa && o.vista() !== 'mundo'; cx.querySelectorAll('[data-v]').forEach(b => { b.setAttribute('aria-checked', String((b.dataset.v === 'lado') === !!l)); b.disabled = eu.pausa; }); cx.classList.toggle('aberto', !!ab); cx.querySelector('.mais').inert = !ab;
      const i = $('#incl'), gr = Math.round((ab ? A.i || ult.i : ult.i) / G); i.value = gr; i.style.setProperty('--v', (gr - i.min) / (i.max - i.min) * 100 + '%'); $('#norte svg').style.transform = `rotate(${-(eu.on() ? C.g : 0) / G}deg)`;
    }
    cx.querySelectorAll('[data-v]').forEach(b => { b.onclick = () => eu.para(b.dataset.v === 'lado'); }); $('#giraE').onclick = () => eu.gira(-1); $('#giraD').onclick = () => eu.gira(1); $('#norte').onclick = () => { ult.g = 0; anima({ g: 0, i: ult.i }, 420); };
    $('#incl').oninput = e => { an = aguarda = null; C.i = A.i = ult.i = e.target.value * G; C.g = A.g = volta(A.g); mostra(); pede(); };
    $('#muros').onclick = () => { const b = $('#muros'), c = b.getAttribute('aria-pressed') !== 'true'; b.setAttribute('aria-pressed', String(c)); b.title = c ? 'Levantar as paredes' : 'Cortar as paredes para ver dentro'; muro = { de: In.corte, pa: c ? .3 : 1, t0: performance.now() }; pede(); };
    eu.atualiza = () => { $('#muros').hidden = !mapa() || !mapa().paredes.length; mostra(); if (mapa() && In && eu.inclina() && o.vista() !== 'mundo' && !C.i && !an) segue(700); }; Object.defineProperty(eu, 'motor', { get: () => In }); eu.C = C; eu.A = A; return eu;
  };
})(window.M);
