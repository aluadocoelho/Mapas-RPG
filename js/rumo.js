/* Rumo: achar um lugar pelo nome, voltar para onde se estava, guardar favoritos e medir distância. Mora na etiqueta do lugar, em cima do mapa. */
(function (M) {
  'use strict';
  const LM = 1 << 18, perto = d => d - Math.round(d / LM) * LM, limpo = s => String(s).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(), CG = window.CARGA;
  const IC = { lupa: 'M10.500 4a6.500 6.500 0 1 0 .1 0zM15.300 15.300 20 20', volta: 'M10 6 4.500 11.500 10 17M5 11.500h9.500c3 0 5 1.800 5 4.500', astro: 'M12 3.800l2.500 5.200 5.700.8-4.100 4 1 5.700-5.100-2.700-5.100 2.700 1-5.700-4.100-4 5.700-.8z', regua: 'M3.500 15.500 15.500 3.500l5 5-12 12zM7 12l2 2M10 9l3 3M13 6l2 2', x: 'M6 6l12 12M18 6 6 18', mao: 'M8 13V6.500a1.500 1.500 0 0 1 3 0V11V5a1.500 1.500 0 0 1 3 0v6V6.500a1.500 1.500 0 0 1 3 0V14c0 4-2 6.500-5.500 6.500-3 0-4.300-1.500-5.500-4L4.500 13.500c-.7-1.600 1.200-2.500 2.200-1.200z', pinca: 'M5 19l5-5M10 18v-4H6M19 5l-5 5M14 6v4h4', roda: 'M12 3.500c-3 0-5 2-5 5v7c0 3 2 5 5 5s5-2 5-5v-7c0-3-2-5-5-5zM12 7v3.500' }, svg = k => `<svg viewBox="0 0 24 24"><path d="${IC[k]}"/></svg>`;

  (M.partes = M.partes || []).unshift(app => {
    const { el, ico, E, $ } = app, palco = $('#palco'), rumo = $('#rumo'), onde = $('#onde'), bt = (id, k, t, f) => { const b = el('button', { id, className: 'bt', title: t, innerHTML: svg(k), onclick: f }); b.setAttribute('aria-label', t); return b; };
    const chaveDe = () => { const d = app.mapa.mundo; return [d.cenario, d.semente, d.plano || ''].join('|'); }, favs = () => ((CG.le('favoritos') || {})[chaveDe()] || []), poeFavs = l => { const t = CG.le('favoritos') || {}; if (l.length) t[chaveDe()] = l; else delete t[chaveDe()]; CG.poe('favoritos', t); };
    const dp = () => Math.log2(app.Mu.E.dpr), /* a densidade do mundo, que pode não ser a da mesa */ cam = () => { if (app.vista === 'mesa') app.poeCamMundo(); return app.Mu.guardaCam(); }, longeDe = (a, b) => Math.hypot(perto(a.x - b.x), a.y - b.y) * 2 ** Math.max(a.z, b.z) / 2 ** 15.4 * 24 > 900 || Math.abs(a.z - b.z) > 2.6;

    // ---------- trilha: cada parada longe da anterior vira um ponto para voltar
    let trilha = [], ult = null, dono = '', voando = false; const bVolta = bt('volta1', 'volta', 'Voltar ao lugar anterior (B)', () => volta());
    function anota() { if (!app.noMundo() || !app.Mu || !app.pronto || voando || app.gesto || document.hidden) return; const ch = chaveDe(); if (ch !== dono) { dono = ch; trilha = []; ult = null; } const c = cam(); if (ult && Math.hypot(perto(ult.x - c.x), ult.y - c.y) < 1 && Math.abs(ult.z - c.z) < .02) { const a = trilha[trilha.length - 1]; if (!a || longeDe(a, c)) { trilha.push(c); if (trilha.length > 30) trilha.shift(); } } ult = c; mostra(); }
    setInterval(anota, 900);
    async function volta() { if (!app.noMundo() || voando) return false; const c = cam(); let a = trilha[trilha.length - 1]; while (a && !longeDe(a, c)) { trilha.pop(); a = trilha[trilha.length - 1]; } if (!a) { mostra(); return false; } await voa(a.x, a.y, a.z + dp()); mostra(); return true; }
    async function voa(x, y, z) { voando = true; try { if (M.voltaAoChao) M.voltaAoChao(); app.sai(); const u = app.Mu, v = u.voa(x, y, z); /* um toque no meio do caminho para o voo e a promessa dele não volta: aí basta o mundo sossegar */ let r; await Promise.race([v, new Promise(ok => { r = setInterval(() => u.quieto && ok(), 250); })]).finally(() => clearInterval(r)); } finally { voando = false; ult = null; } }

    // ---------- favorito: o lugar que a etiqueta está dizendo
    const aqui = () => { const c = app.Mu.guardaCam(); let b = null, m = 400; for (const o of app.Mu.todos()) { const d = Math.hypot(perto(o.x - c.x), o.y - c.y); if (d < m) { m = d; b = o; } } return b; };
    const bFav = bt('favorita', 'astro', 'Favoritar este lugar', () => { const o = aqui(); if (!o) return; const l = favs(), i = l.findIndex(f => f.x === o.x && f.y === o.y); if (i < 0) l.unshift({ n: o.n, x: o.x, y: o.y, k: o.k, t: o.tipo || '' }); else l.splice(i, 1); poeFavs(l.slice(0, 60)); mostra(); app.recado(i < 0 ? o.n + ' nos favoritos.' : 'Tirado dos favoritos.'); });
    const bBusca = bt('abreBusca', 'lupa', 'Buscar um lugar (/)', () => abre()); rumo.prepend(bVolta, bBusca); rumo.append(bFav); onde.setAttribute('role', 'button'); onde.title = 'Buscar um lugar (/)'; onde.onclick = () => abre();
    function mostra() { const on = app.noMundo() && !!app.Mu; if (!on) return; const c = app.Mu.guardaCam(), a = trilha[trilha.length - 1]; bVolta.hidden = trilha.length < 2 && !(a && longeDe(a, c)); const o = c.z > 9 ? aqui() : null; bFav.hidden = !o; if (o) { const f = favs().some(q => q.x === o.x && q.y === o.y); bFav.setAttribute('aria-pressed', String(f)); bFav.title = (f ? 'Tirar dos favoritos: ' : 'Favoritar: ') + o.n; } }

    // ---------- busca
    let cx = null, lista = [], vez = 0; const icone = o => ico(o.tipo && { castelo: 'l_castelo', taverna: 'l_taverna', subterraneo: 'l_subterraneo', dentro: 'l_dentro', mata: 'floresta', lago: 'agua', navio: 'l_navio' }[o.tipo] || (o.k === 0 ? 'l_castelo' : 'l_habitado')), QUE = o => o.k === 0 ? 'Capital' : o.k === 1 ? 'Cidade' : '';
    function abre() {
      if (!app.noMundo() || !app.Mu) { app.recado('A busca funciona no mundo inteiro.'); return; } if (!cx) {
        const i = el('input', { type: 'text', placeholder: 'Nome do lugar', autocomplete: 'off', spellcheck: false, maxLength: 40 }), x = el('button', { className: 'x', title: 'Fechar', innerHTML: svg('x'), onclick: fecha }), u = el('ul'); i.setAttribute('aria-label', 'Buscar um lugar'); x.setAttribute('aria-label', 'Fechar a busca'); cx = el('div', { id: 'busca', role: 'dialog' }); cx.setAttribute('aria-label', 'Buscar um lugar'); const topo = el('div', { className: 'topo', innerHTML: svg('lupa') }); topo.append(i, x); cx.append(topo, u); palco.append(cx); cx.i = i; cx.u = u; i.oninput = () => enche();
        cx.onkeydown = e => { e.stopPropagation(); if (e.key === 'Escape') fecha(); else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); marca(vez + (e.key === 'ArrowDown' ? 1 : -1)); } else if (e.key === 'Enter' && lista[vez]) { e.preventDefault(); vai(lista[vez].o); } }; cx.addEventListener('wheel', e => e.stopPropagation());
      } cx.inert = false; cx.i.value = ''; enche(); cx.offsetWidth; cx.classList.add('on'); cx.i.focus({ preventScroll: true });
    }
    function fecha() { if (cx) { cx.classList.remove('on'); cx.inert = true; } }
    const marca = v => { if (!lista.length) return; vez = (v + lista.length) % lista.length; lista.forEach((l, i) => l.b.classList.toggle('vez', i === vez)); lista[vez].b.scrollIntoView({ block: 'nearest' }); };
    function enche() {
      const q = limpo(cx.i.value.trim()), c = app.Mu.guardaCam(), T = app.papel === 'jogador' && M.escondido ? app.Mu.todos().filter(o => !M.escondido(app.mapa.mundo, o.x, o.y)) : app.Mu.todos(), d = o => Math.hypot(perto(o.x - c.x), o.y - c.y), gr = []; if (!q) { const f = favs(); if (f.length) gr.push(['Favoritos', f.map(o => ({ ...o, tipo: o.t }))]); gr.push(['Capitais', T.filter(o => o.k === 0).sort((a, b) => d(a) - d(b)).slice(0, 5)], ['Aqui perto', T.filter(o => o.k !== 0).sort((a, b) => d(a) - d(b)).slice(0, 8)]); }
      else { const l = []; for (const o of T) { const n = limpo(o.n), i = n.indexOf(q); if (i >= 0) l.push([i ? n[i - 1] === ' ' ? 1 : 2 : 0, o.k | 0, d(o), o]); } l.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]); if (l.length) gr.push(['', l.slice(0, 40).map(v => v[3])]); }
      lista = []; const u = []; for (const [t, l] of gr) { if (!l.length) continue; if (t) u.push(el('li', { className: 't', textContent: t })); for (const o of l) { const b = el('button', { innerHTML: icone(o), onclick: () => vai(o) }); b.append(el('b', { textContent: o.n }), el('small', { textContent: q && QUE(o) || M.distancia(E, d(o)) })); lista.push({ o, b }); u.push(el('li', {}, b)); } }
      cx.u.replaceChildren(...(u.length ? u : [el('li', { className: 'nada', textContent: 'Nenhum lugar com esse nome neste mundo.' })])); cx.u.scrollTop = 0; vez = 0; if (lista[0]) lista[0].b.classList.add('vez');
    }
    async function vai(o) { fecha(); if (document.activeElement) document.activeElement.blur(); const r = app.area(); await voa(o.x, o.y, app.Mu.zPara(Math.max(app.zMesa() * 1.05, Math.min(24, r.width / 44)))); }

    // ---------- régua
    let mede = false, reta = null; const bMede = el('button', { id: 'medir', title: 'Medir (M)', innerHTML: svg('regua'), onclick: () => liga() }); bMede.setAttribute('aria-label', 'Medir'); bMede.setAttribute('aria-pressed', 'false'); $('#barra').insertBefore(bMede, $('#barra i'));
    function liga(v = !mede) { if (v && app.vista === 'mundo') { app.recado('Chegue perto para medir.'); return; } mede = v; if (!v) reta = null; bMede.setAttribute('aria-pressed', String(v)); palco.style.cursor = v ? 'crosshair' : ''; if (v) app.recado('Arraste de um ponto ao outro.'); app.pedeGuia(); app.pede(); }

    // ---------- primeira visita: como se anda no mapa, uma vez só
    let g = null; function gestos() { if (g || CG.le('gestos')) return; const T = app.toque; g = el('div', { id: 'gestos', innerHTML: `<span>${svg('mao')}${T ? 'Um dedo passeia' : 'Arraste para passear'}</span><span>${svg(T ? 'pinca' : 'roda')}${T ? 'Dois aproximam' : 'Roda aproxima'}</span>` }); const some = () => { if (!g || !g.isConnected) return; CG.poe('gestos', 1); g.classList.remove('on'); setTimeout(() => g.remove(), 400); palco.removeEventListener('wheel', some); }; g.append(el('button', { textContent: 'Certo', onclick: some })); palco.append(g); setTimeout(() => g.classList.add('on'), 900); palco.addEventListener('wheel', some, { passive: true }); setTimeout(some, 14000); }

    M.rumo = { volta, abre, fecha, vai, favs, poeFavs, liga, get trilha() { return trilha; }, get reta() { return reta; } };
    return {
      mapa() { if (mede) liga(false); gestos(); mostra(); }, mundo() { gestos(); mostra(); }, aba() { if (mede) liga(false); },
      tecla(ev) { const k = ev.key.toLowerCase(); if (k === '/' && app.noMundo()) { abre(); return true; } if (k === 'b' && app.noMundo()) { volta(); return true; } if (k === 'm') { liga(); return true; } if (k === 'escape' && mede) { liga(false); return true; } if (k === 'escape' && cx && cx.classList.contains('on')) { fecha(); return true; } return false; },
      comeca(p) { if (!mede) return null; reta = { a: { x: p.x, y: p.y }, b: { x: p.x, y: p.y } }; app.pedeGuia(); app.pede(); return { livre: true, bruto: e => { const q = app.paraMapa(e.clientX, e.clientY); reta.b = { x: q.x, y: q.y }; app.pedeGuia(); app.pede(); }, fim: n => { if (n || Math.hypot(reta.b.x - reta.a.x, reta.b.y - reta.a.y) < .15) reta = null; app.pedeGuia(); app.pede(); } }; },
      desenha(c, d) {
        if (!reta || d.foto) return; const cs = getComputedStyle(document.documentElement), cor = cs.getPropertyValue('--cor').trim(), fundo = cs.getPropertyValue('--fundo').trim(), texto = cs.getPropertyValue('--texto').trim(), [x0, y0] = d.T(reta.a.x, reta.a.y), [x1, y1] = d.T(reta.b.x, reta.b.y), q = Math.hypot(reta.b.x - reta.a.x, reta.b.y - reta.a.y), k = d.k || 1;
        c.save(); c.lineCap = 'round'; for (const [w, s] of [[5, fundo], [2, cor]]) { c.lineWidth = w * k; c.strokeStyle = s; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); } for (const [x, y] of [[x0, y0], [x1, y1]]) { c.beginPath(); c.arc(x, y, 5 * k, 0, 7); c.fillStyle = fundo; c.fill(); c.lineWidth = 2 * k; c.strokeStyle = cor; c.stroke(); }
        const n = q.toLocaleString('pt-BR', { maximumFractionDigits: q < 10 ? 1 : 0 }), t = `${M.distancia(E, q)}  ·  ${n} ${n === '1' ? 'quadrado' : 'quadrados'}`; c.font = `500 ${15 * k}px "Alegreya Sans","Segoe UI",sans-serif`; const w = c.measureText(t).width + 20 * k, hh = 27 * k, X = M.lim((x0 + x1) / 2 - w / 2, 6, c.canvas.width - w - 6), Y = M.lim((y0 + y1) / 2 - hh - 12 * k, 6, c.canvas.height - hh - 6); c.fillStyle = fundo; c.strokeStyle = cor; c.lineWidth = k; c.beginPath(); c.rect(X, Y, w, hh); c.fill(); c.stroke(); c.fillStyle = texto; c.textBaseline = 'middle'; c.fillText(t, X + 10 * k, Y + hh / 2 + k); c.restore();
      }
    };
  });
})(window.M);
