/* Carga: o primeiro arquivo da página, antes de tudo. Pede cedo o que vai fazer falta, conta os bytes de verdade para a tela de espera e cuida do que fica
   guardado no navegador para abrir na hora e sem internet (sw.js). Não depende de nada e nada aqui pode impedir o mapa de abrir. */
window.CARGA = (function () {
  'use strict';
  const d = document, web = /^https?:$/.test(location.protocol), le = k => { try { return JSON.parse(localStorage.getItem('mapas-' + k)); } catch (e) { return null; } }, poe = (k, v) => { try { localStorage.setItem('mapas-' + k, JSON.stringify(v)); } catch (e) { /* sem espaço ou proibido: segue sem lembrar */ } };
  const eu = { web, le, poe, tamanho: {}, usados: new Set() }, CEN = ['dnd', 'cthulhu', 'cyberpunk', 'moderno'], ult = le('abriu') || {}, cen = CEN.includes(ult.cen) ? ult.cen : 'dnd';
  d.documentElement.dataset.tema = cen; // a espera já nasce com as cores do último mapa

  { const v = le('calmo'), de = window.matchMedia; if (v === 0 || v === 1) window.matchMedia = q => /prefers-reduced-motion/.test(q) ? { matches: !!v, media: q, addEventListener() { }, removeEventListener() { } } : de.call(window, q); }

  /* Miniatura antes, folha inteira depois. Só vale a pena na rede e na primeira vez: em disco, ou com o pacote já guardado, a folha inteira chega antes de alguém notar. */
  const cheias = le('cheias') || {}; eu.querLeve = id => web && !cheias[id]; eu.chegou = id => { cheias[id] = 1; poe('cheias', cheias); }; eu.esquece = () => { for (const k in cheias) delete cheias[k]; poe('cheias', {}); };
  const adianta = u => { if (!web) return; const l = d.createElement('link'); l.rel = 'preload'; l.as = 'fetch'; l.crossOrigin = 'anonymous'; l.href = u; d.head.append(l); };
  eu.lembra = (cen, mundo) => poe('abriu', { cen, mundo: !!mundo });
  adianta('pecas/' + cen + (eu.querLeve(cen) && !ult.mundo ? '.leve' : '') + '.js');

  const marca = u => new Promise(ok => { const s = d.createElement('script'); s.src = u; s.onload = () => ok(true); s.onerror = () => ok(false); d.head.append(s); });
  /* Traz um .js e conta quanto já veio. Em arquivo local (dois cliques no index.html) o navegador não deixa ler, então vai pela etiqueta comum e sem conta. */
  eu.traz = async (u, conta) => {
    if (web) eu.usados.add(u); if (!web || !window.ReadableStream) return marca(u); try {
      const r = await fetch(u); if (!r.ok) return false; const total = eu.tamanho[u] || 0, l = r.body.getReader(), p = []; let n = 0; for (;;) { const { done, value } = await l.read(); if (done) break; p.push(value); n += value.length; if (conta && total) conta(Math.min(n, total), total); }
      const b = URL.createObjectURL(new Blob(p, { type: 'text/javascript' })), ok = await marca(b); URL.revokeObjectURL(b); return ok;
    } catch (e) { return marca(u); }
  };

  /* Arredor (T-075): o que está em cena e em volta dela fica na memória; o que saiu é solto. Um relógio só, para o mundo e para quem mais tiver pedaços grandes.
     dono(nome, op): op.itens() lista o que ele tem agora; op.cena(q) diz se está em cena ou no arredor; op.solta(q) larga. Opcionais: op.peso(q) em bytes, op.teto (número ou função; passou dele,
       sai primeiro o que está fora de cena há mais tempo), op.espera (ms fora de cena antes de sair, 3000), op.passo() a cada volta do relógio, e op.antes(q), que guarda o que a
       pessoa mexeu: pode devolver uma promessa, e se ela der falso o pedaço fica.
     pedacos(nome, op): para quem também pede. op.faz(chave, velho) devolve o pedaço (ou promessa dele); velho() diz, no meio do trabalho, que ninguém mais o quer. op.solta(v, chave),
       op.antes(v, chave), op.peso(v), op.chegou(v, chave) e op.vez (quantos por vez, 2). A cada quadro ou passo da câmera: p.cena(em cena, em volta), por ordem de pressa; p.pega(chave). */
  eu.arredor = (() => {
    const donos = new Set(); let rel = 0; const agora = () => performance.now();
    function passa(o) {
      const t = agora(), vivos = new Set(), fora = []; let bytes = 0; if (o.passo) o.passo();
      for (const q of o.itens()) { vivos.add(q); bytes += o.peso(q); if (o.cena(q)) o.visto.set(q, t); else { if (!o.visto.has(q)) o.visto.set(q, t); fora.push(q); } } o.n = vivos.size; o.bytes = bytes; for (const q of o.visto.keys()) if (!vivos.has(q)) o.visto.delete(q);
      fora.sort((a, b) => o.visto.get(a) - o.visto.get(b)); const larga = q => { bytes -= o.peso(q); o.solta(q); o.visto.delete(q); o.soltos++; o.n--; o.bytes = bytes; };
      for (const q of fora) { if (t - o.visto.get(q) <= o.espera && bytes <= (typeof o.teto === 'function' ? o.teto() : o.teto)) break; if (o.indo.has(q)) continue; const p = o.antes && o.antes(q); if (p && p.then) { o.indo.add(q); p.then(ok => { o.indo.delete(q); if (!donos.has(o) || !o.visto.has(q)) return; if (ok === false || o.cena(q)) o.visto.set(q, agora()); else larga(q); }, e => { o.indo.delete(q); o.visto.set(q, agora()); console.warn(e); }); } else if (p === false) o.visto.set(q, t); else larga(q); }
    }
    const cuida = o => { try { passa(o); } catch (e) { console.error(e); } };
    function dono(nome, op) { const o = { nome, espera: 3000, teto: Infinity, peso: () => 0, ...op, visto: new Map(), indo: new Set(), n: 0, bytes: 0, soltos: 0 }; donos.add(o); if (!rel) rel = setInterval(() => { if (!d.hidden) donos.forEach(cuida); }, 1000); return { passa: () => cuida(o), larga() { donos.delete(o); if (op.solta) for (const q of [...o.itens()]) o.solta(q); }, get n() { return o.n; }, get bytes() { return o.bytes; }, get soltos() { return o.soltos; } }; }
    function pedacos(nome, op) {
      const G = new Map(), ruim = new Map(); let perto = new Set(), volta = new Set(), fila = [], indo = 0, vivo = true; const quer = k => vivo && (perto.has(k) || volta.has(k));
      const gira = () => { while (vivo && indo < (op.vez || 2) && fila.length) { const k = fila.shift(); if (G.has(k) || !quer(k)) continue; const q = { k, pronto: false }; G.set(k, q); indo++; Promise.resolve().then(() => op.faz(k, () => !quer(k))).then(v => { if (v === null || v === undefined) { G.delete(k); return; } if (!vivo) { op.solta && op.solta(v, k); return; } q.v = v; q.pronto = true; if (op.chegou) op.chegou(v, k); }, e => { G.delete(k); if (quer(k)) { ruim.set(k, agora()); console.error(e); } }).then(() => { indo--; gira(); }); } };
      const meu = dono(nome, { espera: op.espera === undefined ? 3000 : op.espera, teto: op.teto || Infinity, itens: () => [...G.values()].filter(q => q.pronto), cena: q => quer(q.k), peso: q => op.peso ? op.peso(q.v) : 0, antes: op.antes ? q => op.antes(q.v, q.k) : null, solta: q => { G.delete(q.k); if (op.solta) op.solta(q.v, q.k); } });
      return { cena(p, v = []) { perto = new Set(p); volta = new Set(v); fila = [...perto, ...volta].filter(k => !G.has(k) && !(agora() - ruim.get(k) < 5000)); gira(); return [...perto].every(k => G.has(k) && G.get(k).pronto); }, pega: k => { const q = G.get(k); return q && q.pronto ? q.v : null; }, passa: meu.passa, larga() { vivo = false; fila = []; meu.larga(); G.clear(); }, get pedindo() { return indo; }, get n() { return meu.n; }, get bytes() { return meu.bytes; }, get soltos() { return meu.soltos; } };
    }
    return { dono, pedacos, passa: () => donos.forEach(cuida), get conta() { return [...donos].map(o => ({ nome: o.nome, n: o.n, MB: Math.round(o.bytes / 1e5) / 10, soltos: o.soltos })); } };
  })();

  /* Guardador (sw.js): entra depois que o mapa abriu, para não disputar a rede com ele. Fica desligado se a pessoa quis, ou se abriu com ?semguarda. */
  const pode = web && 'serviceWorker' in navigator && window.isSecureContext, sw = pode && navigator.serviceWorker; eu.podeGuardar = !!pode; let reg = null;
  eu.fala = (m, ouve) => new Promise((ok, no) => { const w = reg && reg.active || sw && sw.controller; if (!w) { no(new Error('sem guardador')); return; } const c = new MessageChannel(); c.port1.onmessage = e => { if (ouve) { ouve(e.data); if (e.data.fim) ok(e.data); } else ok(e.data); }; w.postMessage(m, [c.port2]); if (!ouve) setTimeout(() => no(new Error('sem resposta')), 8000); });
  eu.larga = async () => { if (sw) for (const r of await sw.getRegistrations()) if (r.scope === new URL('./', location.href).href) await r.unregister(); if (window.caches) for (const k of await caches.keys()) if (/^mapas-/.test(k)) await caches.delete(k); eu.esquece(); reg = null; };
  eu.desliga = async () => { poe('semguarda', 1); await eu.larga(); }; eu.ligado = () => !!pode && !le('semguarda');
  // nova(r): há versão nova baixada, esperando. Quem mostra o aviso é a interface
  eu.liga = async nova => {
    if (!pode) return false; poe('semguarda', 0); reg = await sw.register('sw.js', { updateViaCache: 'none' }); const ve = () => { if (reg.waiting && sw.controller) nova && nova(() => { let foi = false; sw.addEventListener('controllerchange', () => { if (!foi) { foi = true; location.reload(); } }); reg.waiting.postMessage({ t: 'assume' }); }); };
    ve(); reg.addEventListener('updatefound', () => { const w = reg.installing; if (w) w.addEventListener('statechange', () => { if (w.state === 'installed') ve(); }); });
    let vez = Date.now(); d.addEventListener('visibilitychange', () => { if (!d.hidden && reg && Date.now() - vez > 36e5) { vez = Date.now(); reg.update().catch(() => { }); } }); // aba aberta há horas também fica sabendo
    reg = await sw.ready; await eu.fala({ t: 'guarda', l: [...eu.usados] }, () => { }).catch(() => { }); return true;
  };
  if (/[?&]semguarda\b/.test(location.search)) eu.desliga().then(() => { history.replaceState(null, '', location.pathname); });
  // um pedaço da página não veio (rede caiu no meio): sem ele nada abre, e a espera ficaria parada para sempre sem dizer por quê
  addEventListener('error', e => { const s = e.target; if (s && s.tagName === 'SCRIPT' && s.src && !s.src.startsWith('blob:') && !/\/pecas\//.test(s.src) && !(window.M && window.M.app)) eu.faltou = true; }, true);
  addEventListener('load', () => { if (!eu.faltou || window.M && window.M.app) return; /* faltou algo que o mapa dispensa: segue */ const t = d.getElementById('esperaTxt'), q = d.getElementById('esperaQuanto'); if (!t || !q) return; t.textContent = 'Parte da página não chegou'; const b = d.createElement('button'); b.textContent = 'Tentar de novo'; b.onclick = () => location.reload(); q.replaceChildren(b); });
  // abriu com o guardador e travou no começo: oferece a saída, em vez de deixar a pessoa presa numa versão com defeito
  if (sw && sw.controller) setTimeout(() => { if (window.M && window.M.app && window.M.app.mapa) return; const t = d.getElementById('esperaQuanto'); if (!t) return; const b = d.createElement('button'); b.textContent = 'Demorou demais? Abrir de novo pela internet'; b.onclick = async () => { await eu.larga(); location.reload(); }; t.replaceChildren(b); }, 20000);
  return eu;
})();
