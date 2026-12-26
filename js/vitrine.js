/* A vitrine das lojas (T-086): o retrato de cada mercadoria na lista e, ao tocar, o objeto em 3D para girar na mão. O motor, os modelos e os dados dos
   itens moram num pacote só (modelos/itens.js, montado por oficina/itens.py), que desce quando a primeira loja abre. */
(function (M) {
  'use strict';
  const raiz = s => s.replace(/\s*\([^)]*\)/g, '').trim().toLowerCase(); let vem = null, por = null; const redondo = v => { const p = v / 100, k = p >= 10000 ? 500 : p >= 1000 ? 50 : p >= 200 ? 10 : 5; return Math.max(1, Math.round(p / k)) * k * 100; }; // preço de coisa rara é número redondo, em po
  const I = M.itens = {
    traz: () => vem || (vem = (async () => { const ok = window.CARGA ? await window.CARGA.traz('modelos/itens.js') : await new Promise(r => { const s = document.createElement('script'); s.src = 'modelos/itens.js'; s.onload = () => r(true); s.onerror = () => r(false); document.head.append(s); }); if (ok === false || !M.ITENS_3D) { vem = null; return null; } por = new Map(); I.todos = M.ITENS_3D.concat(M.ITENS_MOLDE || []); for (const q of I.todos) { por.set(q.id, q); if (!q.especial || !por.has(q.cenario + '|' + raiz(q.nome))) por.set(q.cenario + '|' + raiz(q.nome), q); } return M.ITENS_3D; })()),
    // pelo nome que está na lista da loja; o que está entre parênteses (peso, quantidade) não conta
    acha: (cen, nome) => por && (por.get(cen + '|' + raiz(nome)) || null), id: k => por && por.get(k) || null,
    /* o que a loja tem de especial: sai de um sorteio à parte, da posição dela, então a mercadoria e a história de sempre não mudam.
       x é o mesmo de M.comercio; f, o quanto a loja cobra a mais ou a menos */
    especiais: (x, f = 1) => {
      if (!por) return []; const g = x.g || 0, feito = q => !q.molde || !!(M.MAGICOS && M.MAGICOS[q.id]), /* só o que tem modelo próprio vai para a prateleira: o do molde ainda pode sair com a forma trocada */ l = I.todos.filter(q => q.especial && feito(q) && q.cenario === (x.cen || 'dnd') && q.lojas && q.lojas.includes(x.familia) && (q.minimo || 0) <= g && q.preco); if (!l.length) return []; const S = M.Sorte(M.semente(['raro', x.sem, Math.round(x.X * 2), Math.round(x.Y * 2), x.familia].join('/'))); S(); const pr = M.prateleiraDe && M.prateleiraDe(x.cen, x.familia), cheia = x.familia === 'loja_magia', n = pr ? pr[g] : cheia ? [2, 4, 6][g] : [S.chance(.12) ? 1 : 0, S.chance(.5) ? 1 : 0, 1 + S.int(0, 1)][g];
      const pesa = q => ({ comum: 6, incomum: 5, rara: 3, raro: 3, 'muito rara': 1, 'muito raro': 1, lendária: .25, lendário: .25 })[q.raridade] || 2, r = [], sobra = l.slice(); while (r.length < n && sobra.length) { let k = S() * sobra.reduce((a, q) => a + pesa(q), 0), i = 0; while ((k -= pesa(sobra[i])) > 0 && i < sobra.length - 1) i++; const q = sobra.splice(i, 1)[0], v = q.varia ? q.varia(S) : null; r.push({ ...q, ...(v || {}), cobra: q.moeda === 'pc' || !q.moeda ? redondo(q.preco * f * S.entre(.92, 1.1)) : q.moeda === 'eb' ? q.preco : Math.max(1, (v => v >= 1000 ? Math.round(v / 50) * 50 : v >= 100 ? Math.round(v / 5) * 5 : Math.round(v))(q.preco * f * S.entre(.92, 1.1))) }); } return r.sort((a, b) => a.cobra - b.cobra);
    }
  };

  (M.partes = M.partes || []).push(app => {
    let cx = null; const el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
    // ---------- retratos: um motor pequeno, à parte, faz um por vez nas folgas e vai embora quando ninguém pede
    // um motor só, com a sua tela, para os retratos e para o objeto grande: nasce na primeira loja e fica. Enquanto a vitrine está aberta os retratos esperam
    let motorDe = null; const motor = () => { if (motorDe && motorDe.m.perdido) motorDe = null; if (!motorDe) { const cv = el('canvas'), m = M.MotorItem(cv); if (!m) return null; motorDe = { cv, m }; } return motorDe; };
    const prontos = new Map(), fila = []; let andando = false; const chaveDe = it => it.id + (it.p && it.p.ceu ? '|' + it.p.ceu : '');
    function anda() { if (!fila.length) { andando = false; return; } andando = true; if (cx) { setTimeout(anda, 300); return; } const [it, im, la] = fila.shift(); if (!im.isConnected) { anda(); return; } try { const mt = motor(); if (!mt) { fila.length = 0; andando = false; return; } const k = chaveDe(it) + '|' + la; let u = prontos.get(k); if (!u) { u = mt.m.retrato(it, la).toDataURL('image/png'); prontos.set(k, u); if (prontos.size > 220) prontos.delete(prontos.keys().next().value); } im.src = u; im.classList.add('on'); } catch (e) { console.warn('retrato', it.id, e); } setTimeout(anda, 24); }
    const retrato = (it, px) => { const i = el('i'), im = new Image(), la = px * 2; im.alt = ''; i.append(im); const u = prontos.get(chaveDe(it) + '|' + la); if (u) { im.src = u; im.classList.add('on'); } else { fila.push([it, im, la]); if (!andando) { andando = true; requestAnimationFrame(() => requestAnimationFrame(anda)); } } return i; };
    // uma linha da lista: retrato, nome (e o tipo, se for especial) e preço
    const linha = (it, nome, preco, op = {}) => { const b = el('button', 'it'), t = el('b', '', nome); b.type = 'button'; if (op.sub) t.append(el('small', '', op.sub)); b.append(retrato(it, op.sub ? 56 : 40), t, el('dd', '', preco)); b.onclick = () => abre(it, { ...op, preco }); return b; };

    // ---------- a tela cheia
    let mo = null, volta = null, parou = [];
    function fecha() { if (!cx) return; const c = cx, m = mo; cx = mo = null; c.classList.remove('on'); for (const q of parou) q.inert = false; parou = []; app.parado = false; app.pede(); setTimeout(() => { if (m && mo !== m) m.pausa(); c.remove(); }, app.calmo ? 0 : 320); if (volta && volta.isConnected) volta.focus({ preventScroll: true }); volta = null; }
    function abre(it, op = {}) {
      if (cx) fecha(); volta = document.activeElement; const eu = cx = el('section'), mt = motor(), cv = mt ? mt.cv : el('canvas'), nota = el('div', 'nota'), nav = el('nav'), x = el('button', 'x'); eu.id = 'vitrine'; eu.setAttribute('role', 'dialog'); eu.setAttribute('aria-modal', 'true'); eu.setAttribute('aria-label', it.nome); cv.className = ''; cv.setAttribute('aria-label', 'Arraste para girar');
      nota.append(el('h2', '', it.nome)); if (it.tipo) nota.append(el('p', 'tipo', it.tipo)); if (it.dados && it.dados.length) { const dl = el('dl'); for (const [k, v] of it.dados) dl.append(el('dt', '', k), el('dd', '', v)); nota.append(dl); } if (it.resumo) nota.append(el('p', 'fala', it.resumo)); if (op.preco) nota.append(el('p', 'preco', op.preco + (op.loja ? ', em ' + op.loja : '')));
      x.type = 'button'; x.setAttribute('aria-label', 'Fechar'); x.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>'; x.onclick = fecha;
      eu.onkeydown = e => { e.stopPropagation(); if (e.key === 'Escape') fecha(); else if (mo && mo.tecla(e)) e.preventDefault(); else if (e.key === 'Tab') { const l = [...eu.querySelectorAll('button')], a = l[0], b = l[l.length - 1]; if (e.shiftKey && document.activeElement === a) { b.focus(); e.preventDefault(); } else if (!e.shiftKey && document.activeElement === b) { a.focus(); e.preventDefault(); } } };
      eu.append(cv, x, nota, nav); nav.hidden = true; parou = [...document.body.children].filter(q => q.tagName !== 'SCRIPT' && !q.inert); for (const q of parou) q.inert = true; document.body.append(eu); app.parado = true; eu.offsetWidth; eu.classList.add('on'); x.focus({ preventScroll: true });
      // a tela aparece antes, e os programas da placa se preparam no quadro seguinte
      requestAnimationFrame(() => setTimeout(() => {
        if (cx !== eu) return; let inf = null; try { mo = mt && mt.m; if (mo) inf = mo.poe(it, { t: op.t }); } catch (e) { console.error(e); if (mo) mo.pausa(); mo = null; } if (!inf) { fecha(); app.recado('Este aparelho não consegue mostrar o item em 3D.'); return; }
        const bs = inf.vistas.map((t, i) => { const b = el('button', '', t); b.setAttribute('aria-pressed', String(!i)); b.onclick = () => { if (!mo) return; mo.vai(i); bs.forEach(q => q.setAttribute('aria-pressed', String(q === b))); eu.classList.toggle('perto', i > 0); }; return b; }); if (inf.vistas.length > 1) nav.append(...bs);
        if (inf.acende) { const a = el('button', '', inf.acende); a.id = 'acende'; a.setAttribute('aria-pressed', 'false'); a.onclick = () => { if (!mo) return; const v = !mo.acesa; mo.liga(v); a.setAttribute('aria-pressed', String(v)); a.textContent = v ? 'Apagar' : inf.acende; }; if (nav.children.length) nav.append(el('i')); nav.append(a); } nav.hidden = !nav.children.length; if (inf.cor) eu.style.setProperty('--luz', inf.cor); cv.classList.add('on');
      }, 30)); return eu;
    }
    app.vitrine = { abre, fecha, linha, get aberta() { return !!cx; }, get motor() { return mo; }, get retratos() { return prontos.size; } }; return { mapa: fecha };
  });
})(window.M);
