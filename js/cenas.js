/* Cena do mestre (T-087). No mundo, o mestre chega ao lugar da sessão, dá um nome e prepara uma cópia só dele: terreno, casas, andares, fichas e segredos.
   O que muda na cena fica na cena; o mundo em volta continua como estava. As cenas moram no próprio mundo e vão no arquivo dele:
     doc.cenas: [{ id, nome, x, y, cam, quando, j: o mapa empacotado }], doc.cenasSujas: há o que guardar;  m.cena: o id, só na memória, junto de m.mundoVivo (ver megalopole-editor.js) */
(function (M) {
  'use strict';
  const LM = 1 << 18, perto = d => d - Math.round(d / LM) * LM, volta = x => ((x % LM) + LM) % LM, num = (v, d = 0) => Number.isFinite(+v) ? +v : d, txt = (v, n) => String(v === undefined || v === null ? '' : v).slice(0, n), MAX = 40;
  const de = M.mundoDe, emp = M.empacotaMundo, limpa = l => l.filter(c => c && c.j && c.j.formato === 'mapa-rpg').slice(0, MAX).map(c => ({ id: txt(c.id, 24) || M.novoId('n'), nome: txt(c.nome, 60) || 'Cena', x: volta(num(c.x)), y: num(c.y), cam: c.cam && typeof c.cam === 'object' ? { x: volta(num(c.cam.x)), y: num(c.cam.y), z: num(c.cam.z), m: c.cam.m ? 1 : 0 } : null, quando: num(c.quando), j: c.j }));
  /* Cada cena pesa perto de um mega. No navegador elas ficam num registro à parte, junto das quadras do mundo, para o que se guarda a cada
     gesto continuar pequeno; no arquivo vão com o resto. */
  M.empacotaMundo = async d => { const j = await emp(d); if (d.cenas && d.cenas.length) j.cenas = d.cenas; return j; };
  M.mundoDe = (j, qs) => { const r = qs.find(q => q && Array.isArray(q.cenas)), d = de(j, r ? qs.filter(q => q !== r) : qs); if (r) d.cenas = limpa(r.cenas); else if (j && Array.isArray(j.cenas)) { d.cenas = limpa(j.cenas); d.cenasSujas = true; } return d; };
  M.guardaCenas = async d => { if (!d.cenasSujas) return; d.cenasSujas = false; try { await M.guarda.poeQuadras(d.id, [{ k: 'cenas', cenas: d.cenas || [] }]); } catch (e) { d.cenasSujas = true; throw e; } };
  const acha = m => m && m.cena && m.mundoVivo && (m.mundoVivo.cenas || []).find(c => c.id === m.cena) || null;
  M.guardaCena = async (m, mudada) => { const c = acha(m); if (c && (mudada || JSON.stringify(m.luz) !== m.luz0)) { c.j = await M.empacota(m); c.quando = Date.now(); m.mundoVivo.cenasSujas = true; } };

  /* A cópia: a área editável vira um mapa comum, com o canto no mesmo ponto do mundo, para as receitas dos prédios continuarem no lugar */
  M.fazCena = async function (app) {
    const m = app.mapa, doc = m.mundo; if (!doc || app.vista !== 'mesa') return null; const ps = [], prontos = {};
    for (const d of doc.dentros || []) {
      const dx = m.ox + perto(d.x - m.ox) - d.x, cabe = p => { const x = p.x + dx - m.ox, y = p.y - m.oy; return x > 0 && y > 0 && x < m.larg && y < m.alt; }; /* prédio cortado pela beira não entra: sobrava um andar sem chão embaixo */ if (!d.ps.some(cabe)) continue; await M.acordaLugar(doc, d); const meus = d.ps.map(p => ({ ...p, x: p.x + dx, ja: [] })); ps.push(...meus);
      // andar que a pessoa mexeu vai pronto; os outros renascem da receita. Dois prédios mexidos no mesmo nível: o segundo renasce
      if (d.cj) for (const a of Object.values(d.cj.andares)) if (a.z && !prontos[a.z] && !M.andarIntacto(a)) { prontos[a.z] = a; for (const p of meus) p.ja.push(a.z); }
    }
    const n = { ...m, mundo: null, mundoVivo: null, cj: null, semfim: null, tipo: m.semfim ? 'megalopole' : m.tipo, z: 0, veu: null, nome: '' }; for (const k of M.LISTAS) n[k] = m[k].map(o => ({ ...o }));
    // passagem para fora do recorte não leva a lugar nenhum: fica o ponto, sem o par
    const cj = n.cj = { id: M.novoId('c'), nome: '', andares: { 0: n }, predios: ps }; for (const z in prontos) cj.andares[z] = { ...prontos[z], cj };
    const tem = new Set(ps.map(p => p.id)), alem = p => p.la && (p.k === 'escada' || p.k === 'entrada') && !tem.has(p.id.split('.')[0]); n.portais = n.portais.filter(p => !alem(p)).map(p => p.pl || p.par && !p.la && !n.portais.some(o => o.id === p.par) ? { ...p, pl: undefined, par: null } : p); return M.empacota(n);
  };

  (M.partes = M.partes || []).unshift(app => {
    const { el, ico, $ } = app, sec = $('[data-tela=expandir]'), cx = el('div', { id: 'cenas' }); sec.prepend(cx); let indo = false, era = null, volteio = 0;
    const fio = d => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>`, sobeBt = el('button', { id: 'daCena', className: 'subir', hidden: true, title: 'Voltar ao mundo', onclick: () => sai() }); $('#palco').append(sobeBt);
    const doc = () => { const m = app.mapa; return m && (m.mundo || m.cena && m.mundoVivo) || null; }, mestre = () => app.papel !== 'jogador';
    function mostra() { const c = acha(app.mapa), v = !!c && app.vista === 'mapa'; if (v) sobeBt.innerHTML = fio('M10 6 4.500 11.500 10 17M5 11.500h9.500c3 0 5 1.800 5 4.500') + '<b></b>', sobeBt.lastChild.textContent = 'Voltar ao mundo'; sobeBt.hidden = !v; }
    const vai = async (texto, f) => { if (indo || app.ocupado) return false; indo = app.ocupado = true; try { app.espera(texto, true); await f(); return true; } catch (e) { console.error(e); app.recado('A cena não abriu. Nada foi perdido.'); return false; } finally { app.espera(null); app.ocupado = indo = false; mostra(); monta(); } };
    const larga = d => { const l = app.trocas.tras; if (l.length && l[l.length - 1].mundo === d) l.pop(); };
    const abre = (c, V) => vai('Abrindo a cena', async () => { const d = doc(); await app.salvaJa(); const m = await M.desempacota(c.j); m.mundoVivo = d; m.cena = c.id; m.luz0 = JSON.stringify(m.luz); m.nome = c.nome; if (app.mapa.cena) app.trocas.tras.length = 0; await app.assume(m, { enquadra: !V, historia: true }); if (V) app.vaiPara(app.prende({ ...V }), 0); });
    const sai = () => vai('Voltando ao mundo', async () => { const m = app.mapa, c = acha(m), d = m.mundoVivo; await app.salvaJa(); if (c && c.cam) d.cam = { ...c.cam }; larga(d); await app.assumeMundo(d, { historia: true }); });
    async function cria(nome) {
      const d = doc(); if (!d || app.vista !== 'mesa') return; const V = { ...app.V }; if ((d.cenas || []).length >= MAX) { app.recado(`Um mundo guarda até ${MAX} cenas. Apague uma para abrir lugar.`); return; } let c = null;
      const ok = await vai('Preparando a cena', async () => { await app.salvaJa(); app.poeCamMundo(); const cam = app.Mu.guardaCam(), j = await M.fazCena(app); if (!j) throw new Error('sem mesa'); c = { id: M.novoId('n'), nome: txt(nome, 60).trim() || lugar(), x: volta(cam.x), y: cam.y, cam, quando: Date.now(), j }; (d.cenas = d.cenas || []).unshift(c); d.cenasSujas = true; await app.salvaJa(); });
      if (ok && c) { await abre(c, V); app.recado(`Cena pronta: ${c.nome}. O mundo ficou como estava.`); }
    }
    const lugar = () => { const t = (($('#onde') || {}).textContent || '').split(',')[0].trim(); return t.replace(/^.* de /, '') || 'Cena'; };
    function monta() {
      const d = doc(), m = app.mapa; cx.hidden = !d || !mestre(); if (cx.hidden) { cx.replaceChildren(); return; } const c = acha(m), l = [el('h2', { textContent: 'Cenas da sessão' })];
      if (c) { const i = el('input', { value: c.nome, maxLength: 60, autocomplete: 'off' }); i.setAttribute('aria-label', 'Nome da cena'); i.onchange = () => { c.nome = i.value.trim() || c.nome; m.nome = c.nome; d.cenasSujas = true; app.marcaEdicao(); app.salvaLogo(); }; l.push(el('label', { className: 'campo' }, el('span', { textContent: 'Aberta' }), i), el('p', { className: 'nota', textContent: 'O que você muda aqui fica só na cena.' })); }
      else if (app.vista === 'mesa') { const i = el('input', { placeholder: lugar(), maxLength: 60, autocomplete: 'off', id: 'nomeCena' }); i.onkeydown = e => { if (e.key === 'Enter') cria(i.value); }; l.push(el('p', { className: 'nota', textContent: 'Copia o lugar que está na tela, com andares, fichas e segredos. O mundo fica como está.' }), el('label', { className: 'campo' }, el('span', { textContent: 'Nome' }), i, el('button', { textContent: 'Preparar', onclick: e => { e.preventDefault(); cria(i.value); } }))); }
      else l.push(el('p', { className: 'nota', textContent: 'Chegue perto do lugar da sessão para preparar uma cena.' }));
      const o = (d.cenas || []).filter(q => q !== c); if (o.length) l.push(el('div', { className: 'lista' }, ...o.map(q => { const t = el('button', { className: 'tira', title: 'Apagar', 'aria-label': 'Apagar ' + q.nome, html: ico('lixo') }); let k = 0; t.onclick = () => { if (!k) { k = setTimeout(() => { k = 0; t.classList.remove('certeza'); t.innerHTML = ico('lixo'); }, 3000); t.classList.add('certeza'); t.textContent = 'Apagar?'; return; } clearTimeout(k); d.cenas = d.cenas.filter(z => z !== q); d.cenasSujas = true; app.salvaLogo(); monta(); };
        return el('div', {}, el('button', { className: 'ab', onclick: () => abre(q) }, el('span', {}, el('b', { textContent: q.nome }), el('small', { textContent: new Date(q.quando).toLocaleDateString('pt-BR', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) }))), t); }))); cx.replaceChildren(...l);
    }
    M.cenas = { cria, abre, sai, acha: () => acha(app.mapa), lista: () => (doc() || {}).cenas || [] };
    return {
      papel: () => monta(), aba: n => { if (n === 'expandir') monta(); }, mundo: () => { era = app.mapa; mostra(); monta(); },
      // crescer, desfazer e trocar de andar fazem outro mapa: ele continua sendo a cena
      mapa(m) { if (era && era.cena && m && !m.mundo && m !== era && !m.cena && (m.semente === era.semente || m.cj && m.cj === era.cj)) { m.mundoVivo = era.mundoVivo; m.cena = era.cena; m.luz0 = era.luz0; } era = m; mostra(); monta(); },
      sobe() { if (!acha(app.mapa)) return false; const t = performance.now(); if (t - volteio > 1200) { volteio = t; app.recado('Afaste de novo para voltar ao mundo.', null, null, 1600); return true; } if (t - volteio < 90) return true; volteio = 0; sai(); return true; }
    };
  });
})(window.M);
