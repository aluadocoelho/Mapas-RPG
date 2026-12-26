/* Ajustes: a última aba do painel. O mapa continua à vista do lado, então cada escolha se vê na hora.
   O que muda o desenho mora em E.cfg e é lido por interface.js (opcoes, dpr) e pelo CSS (data-contraste, data-calmo, --letra). */
(function (M) {
  'use strict';
  const CG = window.CARGA, raiz = document.documentElement, PADRAO = { letra: 1, contraste: 0, calmo: -1, clima: 1, sombra: 1, quadrado: 1.5, un: 'm', roda: 1, inverte: 0 };
  M.cfg = E => ({ ...PADRAO, ...(E.cfg || {}) });
  M.poeCfg = E => { const c = M.cfg(E), sis = matchMedia('(prefers-reduced-motion:reduce)').matches; raiz.style.setProperty('--letra', c.letra); raiz.toggleAttribute('data-contraste', !!c.contraste); raiz.toggleAttribute('data-calmo', c.calmo < 0 ? sis : !!c.calmo); return c; };
  // distância em palavras: 1 quadrado vale o que a mesa combinou
  const num = (v, n = 1) => v.toLocaleString('pt-BR', { maximumFractionDigits: n }); M.distancia = (E, q) => { const c = M.cfg(E), v = q * c.quadrado, grande = c.un === 'm' ? 1000 : 5280; return v >= grande ? num(v / grande) + (c.un === 'm' ? ' km' : ' mi') : num(v, v < 10 ? 1 : 0) + ' ' + c.un; };
  const MEDIDAS = [['1.5 m', '1,5 m'], ['5 pés', '5 pés'], ['1 m', '1 m'], ['2 m', '2 m']], mega = b => b < 1048576 ? num(b / 1024, 0) + ' KB' : num(b / 1048576, b < 1e7 ? 1 : 0) + ' MB';
  const TECLAS = [['Mapa', [['arrastar', 'Passear'], ['roda', 'Aproximar'], ['0', 'Mapa inteiro'], ['V', 'De cima ou inclinado'], ['Q E', 'Girar'], ['G', 'Grade'], ['M', 'Medir']]], ['Mundo', [['/', 'Buscar um lugar'], ['B', 'Voltar ao lugar anterior'], ['PgUp PgDn', 'Trocar de andar']]], ['Pintar', [['espaço', 'Segurar para passear'], ['[ ]', 'Tamanho do pincel'], ['R', 'Girar a peça'], ['Del', 'Apagar'], ['Ctrl Z', 'Desfazer'], ['Ctrl Y', 'Refazer']]], ['Painel', [['P', 'Recolher'], ['Ctrl S', 'Guardar'], [',', 'Ajustes']]]];

  (M.partes = M.partes || []).push(app => {
    const { el, ico, radio, linha, E, $, mo } = app, tela = $('[data-tela=ajustes]'), muda = (k, v) => { E.cfg = { ...M.cfg(E), [k]: v }; M.poeCfg(E); app.lembra(); app.pede(); if (app.redesenha) app.redesenha(); };
    const h = t => el('h2', { textContent: t }), nota = t => el('p', { className: 'nota', textContent: t }), trio = (rot, ops, val, f) => { const g = el('div', { className: 'trio', role: 'radiogroup', 'aria-label': rot }); radio(g, ops, val, f); return g; }, rotulo = (t, x) => el('div', { className: 'par' }, el('span', { textContent: t }), x);
    const chave = (t, s, v, f) => { const i = el('input', { type: 'checkbox' }); i.checked = v; i.onchange = () => f(i.checked); return el('label', { className: 'chave' }, i, el('i'), el('span', {}, t, ...(s ? [el('small', { textContent: s })] : []))); };
    const bloco = (t, ...f) => el('details', { className: 'bloco' }, el('summary', {}, el('span', { textContent: t })), ...f);

    // o que já existia na aba Clima (grade, desempenho, extras) veio para cá com os mesmos nomes
    const grades = $('#grades'), forca = $('#gradeForca').closest('.linha'), mov = $('#chaveMov'), rede = $('#chaveRede'), desemp = $('#desemp'), dTxt = $('#desempTxt'), antigos = [...$('[data-tela=clima]').querySelectorAll('h2')].filter(x => /Grade|Extras|Desempenho/.test(x.textContent));
    antigos.forEach(x => x.remove());

    const espaco = el('div', { className: 'espaco' }); let vez = 0;
    async function montaEspaco() {
      const v = ++vez, e = navigator.storage && navigator.storage.estimate ? await navigator.storage.estimate().catch(() => null) : null, firme = navigator.storage && navigator.storage.persisted ? await navigator.storage.persisted().catch(() => false) : false; let s = null; if (CG.ligado()) s = await CG.fala({ t: 'peso' }).catch(() => null);
      let meus = 0, q = 0; try { const l = (await M.guarda.lista()).filter(x => x.id !== 'ultimo'); q = l.length; for (const x of l) meus += new Blob([JSON.stringify(x.mapa), x.mini || '']).size; } catch (x) { /* navegador sem IndexedDB: fica zero */ } if (v !== vez) return;
      const linhas = [[q === 1 ? '1 mapa guardado' : q + ' mapas guardados', mega(meus)], ...(s ? [['Site, para abrir sem internet', mega(s.peso)]] : []), ...(M.mundos && M.mundos.quantos() ? [['Mundos já calculados, para reabrir rápido', String(M.mundos.quantos())]] : [])], d = el('dl', {}, ...linhas.map(([a, b]) => el('div', {}, el('dt', { textContent: a }), el('dd', { textContent: b }))));
      const bs = []; if (M.mundos && M.mundos.quantos()) { const b = el('button', { className: 'fraco', textContent: 'Limpar os mundos calculados' }); b.onclick = async () => { await M.mundos.limpa(); app.recado('Limpo. O próximo mundo demora um pouco mais para abrir.'); montaEspaco(); }; bs.push(b); } if (s && s.falta.length) { const t = s.falta.reduce((a, n) => a + (CG.tamanho[n] || 0), 0), b = el('button', { className: 'fraco', textContent: `Guardar todos os cenários (${mega(t)})` }); b.onclick = async () => { b.disabled = true; const r = await CG.fala({ t: 'guarda', tudo: true }, m => { if (m.de) b.textContent = `Guardando ${m.i} de ${m.de}`; }).catch(() => ({ falhou: 1 })); if (!r.falhou) for (const c in M.TEMAS) CG.chegou(c); app.recado(r.falhou ? 'Parte não veio. Tente de novo com internet.' : 'Pronto: tudo abre sem internet.'); montaEspaco(); }; bs.push(b); }
      if (s) { const b = el('button', { className: 'fraco', textContent: 'Limpar só o site guardado' }); b.onclick = async () => { await CG.larga(); await CG.liga(M.app.versaoNova).catch(() => { }); app.recado('Limpo. Seus mapas continuam aqui.'); montaEspaco(); }; bs.push(b); }
      if (navigator.storage && navigator.storage.persist && !firme && CG.web) { const b = el('button', { className: 'fraco', textContent: 'Nunca apagar meus mapas' }); b.onclick = async () => { const ok = await navigator.storage.persist().catch(() => false); app.recado(ok ? 'Combinado: o navegador não apaga seus mapas sozinho.' : 'O navegador não deixou agora. Salve um arquivo dos mapas importantes.'); montaEspaco(); }; bs.push(b); }
      const uso = CG.podeGuardar ? chave('Abrir sem internet', 'Guarda o site neste navegador', CG.ligado(), async on => { if (on) await CG.liga(M.app.versaoNova).catch(() => app.recado('O navegador não deixou.')); else await CG.desliga(); montaEspaco(); }) : nota('Aberto direto do disco: já funciona sem internet.');
      const livre = e && e.quota ? nota(`${firme ? 'O navegador prometeu não apagar nada. ' : ''}Ainda cabem ${num((e.quota - e.usage) / 1073741824, 0)} GB.`) : ''; espaco.replaceChildren(d, uso, el('div', { className: 'pilha' }, ...bs), livre);
    }

    function monta() {
      const c = M.cfg(E), so = document.querySelector('link[href*=ajustes]'), abertos = new Set([...tela.querySelectorAll('details[open] summary')].map(s => s.textContent)); void so;
      const sobre = el('p', { className: 'nota', textContent: 'Mapas de RPG' }); if (CG.ligado()) CG.fala({ t: 'versao' }).then(v => { sobre.textContent = `Mapas de RPG, versão ${v.versao} de ${v.data.split('-').reverse().join('/')}`; }).catch(() => { });
      tela.replaceChildren(...(app.trocaPapel ? [app.trocaPapel()] : []), ...(app.novidades ? [el('button', { className: 'fraco', textContent: 'Novidades desta versão', onclick: app.novidades.abre })] : []),
        h('Imagem'), desemp, dTxt, chave('Sombras', '', !!c.sombra, v => muda('sombra', +v)), chave('Névoa e chuva', 'Só na tela. O clima do mapa continua guardado', !!c.clima, v => muda('clima', +v)), mov, rede,
        h('Grade'), grades, forca, rotulo('Cada quadrado vale', trio('Medida do quadrado', MEDIDAS, num(c.quadrado) .replace(',', '.') + ' ' + c.un, v => { const [q, un] = v.split(' '); E.cfg = { ...M.cfg(E), quadrado: +q, un }; muda('un', un); })),
        h('Leitura'), rotulo('Letra', trio('Tamanho da letra', [[.9, 'Miúda'], [1, 'Normal'], [1.14, 'Grande'], [1.3, 'Maior']], c.letra, v => muda('letra', v))), rotulo('Movimento', trio('Movimento', [[-1, 'Do sistema'], [0, 'Completo'], [1, 'Pouco']], c.calmo, v => { CG.poe('calmo', v); muda('calmo', v); app.recado('Os voos do mundo seguem isto na próxima abertura.'); })), chave('Contraste forte', '', !!c.contraste, v => muda('contraste', +v)),
        h('Câmera'), linha('Zoom da roda', c.roda, v => { E.cfg = { ...M.cfg(E), roda: v }; }, v => muda('roda', v), .4, 2.4, .1), chave('Inverter a roda', '', !!c.inverte, v => muda('inverte', +v)),
        bloco('Teclas', ...TECLAS.map(([t, l]) => el('div', { className: 'teclas' }, el('h3', { textContent: t }), el('dl', {}, ...l.map(([k, d]) => el('div', {}, el('dt', {}, ...k.split(' ').map(q => el('kbd', { textContent: q }))), el('dd', { textContent: d }))))))),
        bloco('Espaço e internet', espaco), bloco('Guardar e exportar', nota('Imagem, vídeo e arquivo do mapa ficam na aba Guardar.'), el('button', { className: 'fraco', textContent: 'Ir para Guardar', onclick: () => app.aba('guardar') })), ...(app.creditos ? [bloco('Créditos e avisos', app.creditos())] : []), sobre);
      for (const d of tela.querySelectorAll('details')) { if (abertos.has(d.firstChild.textContent)) d.open = true; d.addEventListener('toggle', () => { if (d.open && d.contains(espaco)) montaEspaco(); }); }
    }
    monta(); return { aba(k) { if (k === 'ajustes') monta(); }, tecla(ev) { if (ev.key === ',') { app.aba('ajustes'); return true; } } };
  });
})(window.M);
