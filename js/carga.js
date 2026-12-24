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
