/* Novidades: o que entrou em cada versão do site, com as imagens do que vale ver. Quem já usava o mapa recebe um aviso curto na primeira vez que abre a versão nova;
   a lista inteira fica em Ajustes. Versão nova entra no alto de VERSOES, com id novo; as antigas não mudam.
   destaque: [título, texto, imagem em imagens/novidades]. mais: o resto, em uma linha cada. Aqui moram também os créditos e avisos de licença. */
(function (M) {
  'use strict';
  const VERSOES = M.VERSOES = [
    { id: '2026-12-25', n: '5', data: '25 de dezembro de 2026', t: 'A mesa de verdade', d: 'O mapa ganhou mestre, jogadores, tesouros e uma cidade no fundo do mar.', destaque: [
      ['Cidade no fundo do mar', 'De três a seis por planeta de D&D, só em mundo novo. Procure a cúpula embaixo das ondas.', 'mar'],
      ['Mestre e jogador', 'Cada um com a sua tela. O arquivo dos jogadores sai sem nenhum segredo do mestre.', 'castelos'],
      ['Itens que giram na mão', 'Toda mercadoria das lojas abre em 3D, nos quatro cenários.', 'itens'],
      ['Mímicos', 'O móvel parece móvel até o mestre revelar. Um estilo para cada cenário.', 'mimicos'],
      ['Fichas que sobem', 'Plataforma, ponte, muralha e torre. E entram nas casas pela porta.', 'fichas'],
      ['Sem-Fim, sem emenda', 'Do globo até a rua da megalópole, sem cortina no caminho.', 'semfim']],
      mais: ['Baús, objetos escondidos e o que cada monstro deixa cair', 'Cenas que o mestre prepara dentro do mundo', 'Retratos do elenco no acervo de fichas', 'Personagem da ficha de D&D direto no mapa, com vida sincronizada', 'Reinos, castelos e cidades que crescem juntos', 'Sede do reino dentro das capitais de Cthulhu, Cyberpunk e Moderno', 'Mundo já visitado reabre em metade do tempo', 'Botões maiores e sem sobreposição no celular', 'Esta tela de novidades'] },
    { id: '2026-12-24', n: '4', data: '24 de dezembro de 2026', t: 'Cidades vivas', d: 'Cidades grandes e campo nos quatro cenários.', mais: ['Cidades na montanha, na floresta e no céu', 'Campo, sítios e vilarejos entre as cidades', 'Castelos vistos por fora', 'A megalópole Sem-Fim', 'Outros planos e planetas, pelas setas do globo', 'Navios com convés e porão', 'Uso sem internet', 'Telhado que sai sem mudar a casa'] },
    { id: '2026-12-23c', n: '3', data: '23 de dezembro de 2026', t: 'Interface nova', d: 'O mapa com mais espaço na tela.', mais: ['Botões fora do mapa', 'Painel que recolhe', 'Folha que se puxa no celular'] },
    { id: '2026-12-23b', n: '2', data: '23 de dezembro de 2026', t: 'Castelos e prévias', d: 'Toda cidade murada com o seu castelo.', mais: ['Prévias das cidades com as peças de verdade', 'Firefox e Safari'] },
    { id: '2026-12-23', n: '1', data: '23 de dezembro de 2026', t: 'Primeira versão', d: 'Gerador e editor de mapas no navegador, do quarto da taverna ao planeta.', mais: ['D&D, Cthulhu, Cyberpunk e Moderno', 'Vista de cima e inclinada', 'Fichas, pontos de teleporte e névoa'] }
  ];
  if (typeof document === 'undefined') return;
  (M.partes = M.partes || []).push(app => {
    const { el } = app, le = k => { try { return localStorage.getItem(k); } catch (e) { return null; } }, poe = v => { try { localStorage.setItem('mapasNovidades', v); } catch (e) { } }, X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>', nova = VERSOES[0]; let cx = null, volta = null, parou = [];
    function fecha() { if (!cx) return; const c = cx; cx = null; c.classList.remove('on'); for (const q of parou) q.inert = false; parou = []; app.parado = false; app.pede(); setTimeout(() => c.remove(), app.calmo ? 0 : 280); if (volta && volta.isConnected) volta.focus({ preventScroll: true }); volta = null; }
    const figura = ([t, d, im], i) => el('figure', { className: i ? '' : 'maior' }, el('img', { src: `imagens/novidades/${im}.webp`, alt: '', width: i ? 960 : 1200, height: i ? 600 : 750, decoding: 'async' }), el('figcaption', {}, el('h3', { textContent: t }), el('p', { textContent: d })));
    function mostra(v) {
      const c = cx.querySelector('.versao'); cx.querySelectorAll('nav button').forEach(b => b.setAttribute('aria-current', String(b.dataset.v === v.id))); c.replaceChildren(el('p', { className: 'quando', textContent: `Versão ${v.n}, ${v.data}` }), el('h2', { textContent: v.t }), el('p', { className: 'frase', textContent: v.d }), ...(v.destaque ? [el('div', { className: 'figuras' }, ...v.destaque.map(figura))] : []), ...(v.mais ? [...(v.destaque ? [el('h3', { textContent: 'E também' })] : []), el('ul', {}, ...v.mais.map(t => el('li', { textContent: t })))] : [])); c.scrollTop = 0;
      c.classList.remove('vem'); c.offsetWidth; c.classList.add('vem');
    }
    function abre() {
      if (cx) return; poe(nova.id); marca(); volta = document.activeElement; cx = el('section', { id: 'novidades', role: 'dialog' }); cx.setAttribute('aria-modal', 'true'); cx.setAttribute('aria-label', 'Novidades'); const x = el('button', { className: 'x', html: X, onclick: fecha }); x.setAttribute('aria-label', 'Fechar'); const nav = el('nav', {}, el('h1', { textContent: 'Novidades' }), ...VERSOES.map(v => { const b = el('button', { onclick: () => mostra(v) }, el('b', { textContent: v.t }), el('small', { textContent: v.data.replace(' de 2026', '') })); b.dataset.v = v.id; return b; })), corpo = el('div', { className: 'versao', tabIndex: -1 });
      cx.append(nav, corpo, x); cx.onkeydown = e => { e.stopPropagation(); if (e.key === 'Escape') fecha(); }; parou = [...document.body.children].filter(q => q.tagName !== 'SCRIPT' && !q.inert); for (const q of parou) q.inert = true; document.body.append(cx); app.parado = true; mostra(nova); cx.offsetWidth; cx.classList.add('on'); x.focus({ preventScroll: true });
    }
    // um ponto na aba Ajustes até a pessoa olhar
    const aba = document.querySelector('#abas [data-aba=ajustes]'), marca = () => aba && aba.toggleAttribute('data-nova', le('mapasNovidades') !== nova.id);
    // quem chega pela primeira vez não tem versão antiga para comparar: nada de aviso
    const jaUsava = !!(le('mapasNovidades') || Object.keys(window.localStorage || {}).some(k => /prefs|fichas|mapas/.test(k) && !/^mapas(Diag|Sonda|Pede)/.test(k))); if (!jaUsava) poe(nova.id); marca();
    if (le('mapasNovidades') !== nova.id) { const olha = () => { if (!app.pronto || document.querySelector('#recado.on,#gestos.on')) return setTimeout(olha, 900); app.recado(`Versão nova: ${nova.t.toLowerCase()}.`, 'Ver novidades', abre, 14000); }; setTimeout(olha, 2500); }
    app.novidades = { abre, fecha, get aberta() { return !!cx; } };

    // ---------- créditos e avisos, no fim de Ajustes
    const p = t => el('p', { textContent: t }), h = t => el('h3', { textContent: t }), en = t => { const e = p(t); e.lang = 'en'; return e; };
    app.creditos = () => el('div', { className: 'creditos' }, p('Mapas de RPG é um projeto de fã, gratuito, sem ligação com as editoras dos jogos.'),
      h('Cyberpunk'), en('Mapas de RPG is unofficial content provided under the Homebrew Content Policy of R. Talsorian Games and is not approved or endorsed by RTG. This content references materials that are the property of R. Talsorian Games and its licensees.'),
      h('D&D'), en('This work includes material taken from the System Reference Document 5.1 (“SRD 5.1”) by Wizards of the Coast LLC and available at https://dnd.wizards.com/resources/systems-reference-document. The SRD 5.1 is licensed under the Creative Commons Attribution 4.0 International License available at https://creativecommons.org/licenses/by/4.0/legalcode.'), p('Nomes e números foram traduzidos e resumidos.'),
      h('Cthulhu'), p('Lugares, livros e criaturas vêm dos contos em domínio público. Preços de época vêm de catálogos dos anos 1920, também em domínio público.'));
    return { mapa: fecha };
  });
})(window.M);
