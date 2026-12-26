/* Mestre ou jogador (T-085). A pessoa entra como um dos dois, e a tela muda com ela: o mestre vê e muda tudo; o jogador vê o que foi aberto e mexe no que é dele.
   O papel mora no aparelho. O arquivo que o mestre salva para os jogadores sai sem os segredos e abre sempre como jogador, seja quem for que o abra.
   Sem servidor isto organiza a mesa, não tranca nada: quem tem o arquivo do mestre tem os segredos. */
(function (M) {
  'use strict';
  // ---------- o arquivo dos jogadores: nada de ficha oculta, anotação, vida de inimigo, ponto secreto nem do que a névoa cobre
  const LM2 = (1 << 18) * 2, tapado = (v, o, x, y) => { if (!v || !v.on) return false; const mundo = o.formato === 'mundo-rpg'; let I = Math.floor((x + (mundo ? 0 : (o.ox === undefined ? v.x : o.ox) - v.x)) * 2); const J = Math.floor((y + (mundo ? 0 : (o.oy === undefined ? v.y : o.oy) - v.y)) * 2); if (mundo) I = ((I % LM2) + LM2) % LM2; const q = v.q && v.q[`${I >> 5},${J >> 5}`]; if (q === undefined) return !v.a; const b = (J & 31) * 32 + (I & 31); return !((typeof q === 'string' ? atob(q).charCodeAt(b >> 3) : q[b >> 3]) >> (b & 7) & 1); };
  // para quem joga, lugar coberto não tem nome nem na busca
  M.escondido = (doc, x, y) => tapado(doc.veu, { formato: 'mundo-rpg' }, x, y);
  M.semSegredos = (j, op = {}) => {
    const anda = o => {
      if (Array.isArray(o)) return o.map(q => q && typeof q === 'object' ? anda(q) : q); const r = {}; for (const k in o) r[k] = o[k] && typeof o[k] === 'object' && !(ArrayBuffer.isView(o[k])) ? anda(o[k]) : o[k];
      if (Array.isArray(o.seres)) r.seres = o.seres.filter(s => !s.oc && (s.l === 'a' || !tapado(o.veu, o, s.x, s.y))).map(s => { const q = { ...s }; delete q.nota; if (q.l !== 'a') delete q.v; if (q.te) { if (q.te.ab) q.te = { ...(q.te.it ? { it: q.te.it } : {}), ...(q.te.mo ? { mo: q.te.mo } : {}), ab: 1 }; else delete q.te; } return q; });
      if (Array.isArray(o.portais)) r.portais = o.portais.filter(p => /^(escada|entrada)$/.test(p.k) || op.pontos && p.k !== 'secreta' && !tapado(o.veu, o, p.x, p.y));
      if (Array.isArray(o.nomes) && o.veu) r.nomes = o.nomes.filter(n => n.pts || !tapado(o.veu, o, n.x, n.y)); return r;
    }; const r = anda({ ...j, cenas: undefined }); delete r.cenas; r.jog = 1; return r;
  };
  // a marca `jog` atravessa salvar e abrir, no mapa solto e no mundo
  const veste = (nome, f) => { const v = M[nome]; if (v) M[nome] = f(v); };
  veste('empacota', v => async m => { const j = await v(m); if (m.jog) j.jog = 1; return j; }); veste('desempacota', v => async j => { const m = await v(j); if (j && j.jog) { m.jog = 1; if (m.cj) for (const n of Object.values(m.cj.andares)) n.jog = 1; } return m; });
  veste('cabecaMundo', v => d => ({ ...v(d), ...(d.jog ? { jog: 1 } : {}) })); veste('mundoDe', v => (j, q) => { const d = v(j, q); if (j && j.jog) d.jog = 1; return d; });

  (M.partes = M.partes || []).push(app => {
    const { el, ico, $ } = app, G = app.guarda('papel') || {}, eu = G.eu || Math.random().toString(36).slice(2, 10), grava = () => app.guarda('papel', { ...G, eu }); let papel = G.papel || 'mestre';
    const preso = () => { const m = app.mapa; return !!(m && (m.jog || m.mundo && m.mundo.jog || m.mundoVivo && m.mundoVivo.jog)); }; Object.defineProperty(app, 'papel', { get: () => preso() ? 'jogador' : papel }); app.eu = eu; app.jogador = () => app.papel === 'jogador';
    // é meu quem eu pus, quem eu disse que sou eu, e quem veio de uma ficha deste navegador
    let minhas = null, tm = 0; const fichas = () => { const t = performance.now(); if (!minhas || t - tm > 4000) { tm = t; minhas = new Set(M.personagensDaqui ? M.personagensDaqui().filter(p => p.id).map(p => p.j + p.id) : []); } return minhas; }; app.meu = s => !app.jogador() || s.do === eu || !!(s.fi && s.fi.id && fichas().has(s.fi.j + s.fi.id));

    const chip = el('button', { id: 'papel', type: 'button', title: 'Trocar entre mestre e jogador', onclick: () => entrada() }), IC = { mestre: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.500 12c5-7.500 14-7.500 19 0-5 7.500-14 7.500-19 0zM12 9a3 3 0 1 0 .1 0"/></svg>', jogador: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21c-5-2-8-6-8-11V5.500c3.200 0 5.700-.9 8-2.500 2.300 1.600 4.800 2.500 8 2.500V10c0 5-3 9-8 11z"/></svg>' }; $('#painel header').append(chip); let era = '';
    function veste() { const p = app.papel; if (p === era) return; era = p; document.body.dataset.papel = p; chip.innerHTML = IC[p] + `<span>${p === 'mestre' ? 'Mestre' : 'Jogador'}</span>`; chip.title = preso() ? 'Esta mesa veio para os jogadores' : 'Trocar entre mestre e jogador'; if (p === 'jogador') { const F = app.fichas; F.mesa = 'fichas'; F.arma = null; F.sel = null; if (!/^(fichas|ajustes)$/.test(app.E.aba)) app.aba('fichas'); } if (app.fichas.monta) app.fichas.monta(true); for (const q of app.partes() || []) if (q.papel) q.papel(p); app.pede(); if (app.vista === 'mundo' && app.Mu) app.Mu.acorda(); }
    const poe = p => { papel = G.papel = p; grava(); if (p === 'mestre' && preso()) app.recado('Esta mesa veio para os jogadores. Abra um mapa seu para voltar a ser o mestre.'); veste(); };

    // no celular o alto do painel não aparece: a troca mora também em Ajustes
    app.trocaPapel = () => { const n = el('p', { className: 'nota', textContent: preso() ? 'Esta mesa veio do mestre: aqui você é jogador. Abra um mapa seu para voltar a ser o mestre.' : app.papel === 'mestre' ? 'Você vê e muda tudo.' : 'Você vê o que o mestre revelou e mexe no seu personagem.' }); return el('div', { className: 'papeis' }, el('h2', { textContent: 'Nesta mesa eu sou' }), app.trio([['mestre', 'Mestre'], ['jogador', 'Jogador']], app.papel, v => { if (v !== app.papel) poe(v); }), n); };

    // ---------- a entrada: dois lados da mesa, com o mapa aparecendo por trás
    const DES = { mestre: '<svg viewBox="0 0 120 120" aria-hidden="true"><path d="M60 96C48 86 30 83 14 86V38c16-3 34 0 46 10 12-10 30-13 46-10v48c-16-3-34 0-46 10zM60 48v48"/><path d="M36 26c7-9 15-13 24-13s17 4 24 13c-7 9-15 13-24 13s-17-4-24-13z"/><path d="M60 19a7 7 0 1 0 .1 0zM24 54c8-1 17 1 24 5M24 64c8-1 17 1 24 5M24 74c6 0 12 0 18 3M96 54c-8-1-17 1-24 5M96 64c-8-1-17 1-24 5"/></svg>', jogador: '<svg viewBox="0 0 120 120" aria-hidden="true"><path d="M60 104C38 95 26 78 26 54V34c13 0 24-4 34-11 10 7 21 11 34 11v20c0 24-12 41-34 50z"/><path d="M60 6l6 9v55h-12V15zM42 70h36M42 70c-3 0-5 2-5 5M78 70c3 0 5 2 5 5M56 70v16h8V70M60 86a5 5 0 1 0 .1 0M60 20v44"/></svg>' };
    let tela = null; function entrada() {
      if (tela) return; const de = document.activeElement; tela = el('section', { id: 'entrada' }); tela.setAttribute('role', 'dialog'); tela.setAttribute('aria-modal', 'true'); tela.setAttribute('aria-label', 'Como você entra na mesa'); const parou = [...document.body.children].filter(q => q.tagName !== 'SCRIPT' && !q.inert);
      const lado = (p, t, s) => { const b = el('button', { type: 'button', className: p, html: `${DES[p]}<b>${t}</b><span>${s}</span>` }); b.onclick = () => sai(p); return b; }, sai = p => { if (!tela) return; const t = tela; tela = null; for (const q of parou) q.inert = false; t.classList.remove('on'); setTimeout(() => t.remove(), app.calmo ? 0 : 320); if (p) poe(p); if (de && de.isConnected) de.focus({ preventScroll: true }); };
      tela.append(lado('mestre', 'Mestre', 'Cria o mundo, prepara a sessão e guarda os segredos.'), lado('jogador', 'Jogador', 'Entra com o seu personagem e vê o que já foi descoberto.')); tela.onkeydown = e => { e.stopPropagation(); if (e.key === 'Escape' && G.papel) sai(); if (/^Arrow/.test(e.key) || e.key === 'Tab') { const l = [...tela.querySelectorAll('button')], i = l.indexOf(document.activeElement); l[(i + 1) % 2].focus(); e.preventDefault(); } };
      for (const q of parou) q.inert = true; document.body.append(tela); tela.offsetWidth; tela.classList.add('on'); tela.querySelector('.' + papel).focus({ preventScroll: true });
    }
    app.entrada = entrada; // na primeira visita ela aparece sozinha; roteiro de prova não é gente, a não ser que peça (?entrada)
    if (!G.papel && (!navigator.webdriver || /[?#&]entrada\b/.test(location.href))) { const vai = () => { if (app.pronto && app.mapa) { if (!G.papel && !preso()) entrada(); } else setTimeout(vai, 200); }; setTimeout(vai, 200); }

    // ---------- o painel do jogador, na aba Fichas
    const bt = (i, t, f, c = '') => el('button', { html: (i ? ico(i) : '') + `<span>${t}</span>`, className: c, onclick: f });
    app.painelJogador = () => {
      const F = app.fichas, m = app.mapa, meus = [], livres = []; for (const s of M.lar(app).seres) { if (s.oc) continue; if (app.meu(s)) meus.push(s); else if (s.l === 'a' && s.k === 'personagem' && !s.do) livres.push(s); }
      const linha = (s, f, t) => el('button', { onclick: f }, F.moedaEm(s, 34), el('b', { textContent: s.n || 'Sem nome' }), el('small', { textContent: t })), l = [];
      if (meus.length) l.push(el('h2', { textContent: meus.length > 1 ? 'Meus personagens' : 'Meu personagem' }), el('div', { className: 'elenco' }, ...meus.map(s => linha(s, async () => { await M.vaiAte(app, M.lar(app), s); F.escolhe(s.id); }, s.v && s.v[1] ? `${s.v[0]}/${s.v[1]}` : ''))));
      if (livres.length) l.push(el('h2', { textContent: 'Qual deles é você?' }), el('div', { className: 'elenco' }, ...livres.map(s => linha(s, () => { M.mexe(app, [{ m: M.lar(app), a: s, d: { ...s, do: eu } }]); F.escolhe(s.id); app.recado(`${s.n} é seu.`); }, 'Sou eu'))));
      if (app.noMundo() && app.vista !== 'mesa') l.push(...app.longe('pôr o seu personagem')); else if (F.daFicha) l.push(...F.daFicha());
      l.push(el('h2', { textContent: 'Mesa' }), el('p', { className: 'nota', textContent: preso() ? 'Você vê o que o mestre já revelou.' : 'Abra o arquivo que o mestre mandou para entrar na mesa dele.' }), bt('', preso() ? 'Abrir uma versão mais nova' : 'Abrir a mesa do mestre', () => $('#abrir').click(), preso() ? 'fraco' : 'forte')); return l;
    };

    // ---------- Guardar: o arquivo para os jogadores
    { const d = $('#baixarPacote').closest('.dupla'), b = el('button', { className: 'fraco', id: 'baixarJogadores', textContent: 'Salvar para os jogadores' }); b.onclick = async () => { b.disabled = true; try { const u = await M.pacoteDaqui(j => M.semSegredos(j, { pontos: app.fichas.P.pontos })); app.baixa(new Blob([u], { type: 'application/octet-stream' }), app.nomeArq() + '-jogadores.mundo'); app.recado('Arquivo dos jogadores salvo, sem os segredos.'); } catch (e) { console.error(e); app.recado('O arquivo não saiu. Tente de novo.'); } finally { b.disabled = false; } }; d.after(b, el('p', { className: 'nota', textContent: 'O dos jogadores vai sem fichas ocultas, anotações, vida dos inimigos e o que a névoa cobre. Abre sempre como jogador.' })); }
    return { mapa: veste };
  });
})(window.M);
