/* O personagem da ficha pronta vira token (T-083). Lê a ficha de D&D 5e e a de Conservação: as guardadas neste navegador, quando o mapa mora no mesmo endereço
   delas, ou o arquivo que a ficha exporta. O mapa só lê: nada é gravado na ficha. A vida que muda lá chega ao token sozinha. */
(function (M) {
  const FONTES = {
    dnd: { nome: 'D&D 5e', lista: 'dndChars', aberta: 'dndSheet', cada: 'dndChar:', pasta: 'Fichas-DnD', site: 'https://aluadocoelho.github.io/Fichas-DnD/', eh: d => 'hitDie' in d && 'hpMax' in d, d: d => [[d.cls, d.level].filter(Boolean).join(' ') || d.race, d.ac ? 'CA ' + d.ac : ''] },
    cons: { nome: 'Conservação', lista: 'rpgChars', aberta: 'rpgSheet', cada: 'rpgChar:', site: 'https://githubussi.github.io/Fichas-CONSERVACAO/', eh: d => !!d.attrs && 'spMax' in d && 'hpMax' in d, d: d => [[d.cls, d.level].filter(Boolean).join(' ')] }
  };
  // sem retrato na ficha, a classe escolhe o desenho
  const SIMBOLO = [[/an[aã]o\b/, 'anao'], [/b[aá]rbar/, 'barbaro'], [/bard/, 'bardo'], [/bruxo|feiticeir|mag[oa]|artífice/, 'mago'], [/cl[eé]rig|paladin/, 'cleriga'], [/ladin|monge/, 'ladino'], [/druid|patrulh|elf/, 'elfa'], [/guerreir/, 'guerreira']];
  const le = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }, num = v => M.lim(Math.round(parseFloat(v) || 0), 0, 9999), foto = v => typeof v === 'string' && /^data:image\/(png|jpeg|webp|gif);base64,/i.test(v) ? v : '';
  /* o que interessa ao mapa, de qualquer uma das duas fichas. Nada reconhecido: null */
  M.lePersonagem = d => {
    if (!d || typeof d !== 'object') return null; const j = Object.keys(FONTES).find(k => FONTES[k].eh(d)); if (!j) return null; const t = `${d.race || ''} ${d.cls || ''}`.toLowerCase(), s = SIMBOLO.find(q => q[0].test(t)), T = num(d.hpMax);
    return { j, id: String(d._charId || '').slice(0, 40), n: String(d.name || '').trim().slice(0, 60) || 'Personagem', s: s ? s[1] : '', v: T ? [Math.min(num(d.hp), 9999), T] : null, d: FONTES[j].d(d).filter(Boolean).join(' · ').slice(0, 90), foto: foto(d.photo) };
  };
  // as fichas guardadas neste navegador. A aberta mora numa chave própria e vale mais que a cópia dela
  M.personagensDaqui = () => {
    const l = []; for (const F of Object.values(FONTES)) { const idx = le(F.lista), ab = le(F.aberta), ids = new Set(((idx && idx.list) || []).map(q => q && q.id).filter(Boolean)); if (ab && ab._charId) ids.add(ab._charId); for (const id of ids) { const p = M.lePersonagem(ab && ab._charId === id ? ab : le(F.cada + id)); if (p && (p.foto || p.n !== 'Personagem')) l.push({ ...p, id }); } if (ab && !ab._charId) { const p = M.lePersonagem(ab); if (p && p.n !== 'Personagem') l.push(p); } } return l;
  };

  (M.partes = M.partes || []).push(app => {
    const F = app.fichas, { el, ico } = app, CORES = ['#a63d2f', '#3d62a8', '#4b6f3c', '#7b4f96', '#b26f2b', '#2f8067', '#99406b'], bt = (i, t, f, c = '') => el('button', { html: (i ? ico(i) : '') + `<span>${t}</span>`, className: c, onclick: f });
    const todas = () => { const m = app.mapa, cj = m && m.cj, l = []; if (!m) return l; for (const k of cj && !app.noMundo() ? Object.values(cj.andares) : [M.lar(app)]) for (const s of k.seres) if (s.fi) l.push([k, s]); return l; }, mesmo = (s, p) => s.fi.j === p.j && (p.id ? s.fi.id === p.id : !s.fi.id && s.n === p.n), noMapa = p => todas().find(([, s]) => mesmo(s, p));
    const reduz = async p => { if (!p.foto) return undefined; try { const [a, b] = p.foto.split(','), t = atob(b), u = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) u[i] = t.charCodeAt(i); return await M.reduzFoto(new Blob([u], { type: a.slice(5, a.indexOf(';')) })); } catch (e) { return undefined; } };
    const liga = p => ({ j: p.j, id: p.id, d: p.d, ...(p.v ? { v: p.v } : {}) }), cor = p => { let h = 0; for (const c of p.id || p.n) h = h * 31 + c.charCodeAt(0) | 0; return CORES[(h >>> 0) % CORES.length]; };
    // vira o que o próximo toque no mapa vai pôr. Quem já está no mapa não ganha irmão gêmeo: a câmera vai até ele
    async function pega(p) {
      const ja = noMapa(p); if (ja) { await M.vaiAte(app, ja[0], ja[1]); F.escolhe(ja[1].id); app.recado(`${ja[1].n} já está no mapa.`); return; }
      const i = await reduz(p); F.sel = F.selP = null; F.arma = { s: { k: 'personagem', n: p.n, s: p.s || F.simboloDe(), t: 1, c: cor(p), l: 'a', ...(i ? { i } : {}), ...(p.v ? { v: p.v.slice() } : {}), fi: liga(p) }, dela: p.j + p.id }; F.monta(true); app.pedeGuia(); app.recado(app.vista === 'mundo' ? `Desça até a mesa e toque onde ${p.n} vai ficar.` : `Toque no mapa para pôr ${p.n}.`);
    }
    async function doArquivo(f) { let d = null; try { d = JSON.parse(await f.text()); } catch (e) { /* não é texto de ficha */ } return M.lePersonagem(d); }
    function escolheArquivo(f) { const i = el('input', { type: 'file', accept: '.json,application/json', id: 'arqFicha', hidden: true }), v = document.querySelector('#arqFicha'); i.onchange = async () => { const p = i.files[0] && await doArquivo(i.files[0]); if (p) f(p); else if (i.files[0]) app.recado('Esse arquivo não é de uma ficha. Na ficha, use Exportar JSON.'); }; if (v) v.replaceWith(i); else document.body.append(i); i.click(); }
    // largar o arquivo da ficha no mapa, ou abrir por Guardar, também serve
    M.abreFicha = async f => { if (!/\.json$/i.test(f.name) || f.size > 6e6) return false; const p = await doArquivo(f); if (!p) return false; app.aba('fichas'); await pega(p); return true; };

    // ---------- no painel: a galeria de quem está neste navegador e o botão do arquivo
    F.daFicha = () => {
      const l = M.personagensDaqui(), ca = el('div', { className: 'catalogo acervo', role: 'radiogroup', 'aria-label': 'Da sua ficha' }, ...l.map(p => { const ja = !!noMapa(p), b = el('button', { role: 'radio', title: [p.d, ja ? 'já está no mapa' : ''].filter(Boolean).join(', '), 'aria-checked': String(!!(F.arma && F.arma.dela === p.j + p.id)), onclick: () => pega(p) }, F.moedaEm({ s: p.s || F.simboloDe(), c: cor(p), l: 'a', t: 1, ...(p.foto ? { i: p.foto } : {}) }, 64), p.n); if (ja) b.classList.add('posto'); return b; }));
      const r = [el('h2', { textContent: 'Da sua ficha' }), ...(l.length ? [ca] : [el('p', { className: 'nota', textContent: 'Traga o personagem pronto, com retrato, nome e vida.' })]), bt('fichas', l.length ? 'Outra ficha, por arquivo' : 'Abrir arquivo da ficha', () => escolheArquivo(pega), 'fraco comicone')]; r.tem = l.length > 0; return r;
    };
    // ---------- no token escolhido: de quem ele é, com o caminho de volta
    F.vinculo = s => {
      if (!s.fi) return []; const fo = FONTES[s.fi.j], aqui = M.personagensDaqui().find(p => mesmo(s, p)), poe = async p => { const i = await reduz(p), a = F.acha(s.id); if (!a) return; F.solta(); const n = { ...a, n: p.n, fi: liga(p) }; if (i) n.i = i; if (p.v) n.v = p.v.slice(); M.mexe(app, [{ m: M.lar(app), a, d: n }]); app.recado(`${p.n} está igual à ficha.`); };
      return [el('div', { className: 'daficha' }, el('p', {}, el('b', { textContent: `Ficha de ${fo.nome}` }), s.fi.d || ''), el('div', { className: 'ligas' }, bt('', aqui ? 'Atualizar pela ficha' : 'Atualizar por arquivo', () => aqui ? poe(M.personagensDaqui().find(p => mesmo(s, p)) || aqui) : escolheArquivo(poe)), el('a', { textContent: 'Abrir a ficha', target: '_blank', rel: 'noopener', href: fo.pasta && location.protocol !== 'file:' && location.hostname === new URL(fo.site).hostname ? `/${fo.pasta}/` : fo.site })))];
    };
    /* a vida que mudou na ficha chega ao token. O token guarda a última vida que leu de lá: assim o dano marcado só no mapa não é apagado
       quando a ficha salva outra coisa. Não conta como passo de desfazer, porque quem mudou foi a ficha */
    let tm = 0; function confere() {
      tm = 0; const l = todas(); if (!l.length) return; const P = M.personagensDaqui(); let n = 0; for (const [m, s] of l) { const p = s.fi.id && P.find(q => mesmo(s, q)); if (!p || !p.v || s.fi.v && s.fi.v[0] === p.v[0] && s.fi.v[1] === p.v[1]) continue; M.mostraMexida(app, m, 'seres', { ...s, v: p.v.slice(), fi: liga(p) }); n++; } if (n) { app.marcaEdicao(); if (app.vista === 'mundo' && app.Mu) app.Mu.acorda(); }
    }
    const logo = () => { if (!tm) tm = setTimeout(confere, 120); }; addEventListener('storage', e => { if (!e.key || /^(dnd|rpg)(Sheet|Chars|Char:)/.test(e.key)) { logo(); if (app.E.aba === 'fichas' && !F.sel && !F.arma) F.monta(); } });
    return { mapa: logo };
  });
})(window.M);
