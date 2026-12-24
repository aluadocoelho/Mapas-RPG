/* Guardador: deixa o site no navegador para abrir na hora e sem internet. Só cuida dos arquivos do site; mapas e preferências moram em outro lugar e ele não encosta neles.
   Cada arquivo é guardado com a marca do conteúdo (sw-lista.js). Atualizar baixa só o que mudou, e a versão nova espera a pessoa aceitar.
   Se algo der errado: DESLIGA = true publica um guardador que apaga o que guardou e sai de cena; cada pessoa também pode desligar em Ajustes, ou abrir com ?semguarda. */
const DESLIGA = false; importScripts('sw-lista.js');
const L = self.LISTA, TODOS = { ...L.base, ...L.peso }, RAIZ = new URL('./', self.location).href, CX = 'mapas-site', LETRAS = 'mapas-letras', chave = n => RAIZ + n + '?m=' + TODOS[n];
const nomeDe = u => { const s = u.origin + u.pathname; if (!s.startsWith(RAIZ)) return null; const n = s.slice(RAIZ.length) || 'index.html'; return n in TODOS ? n : null; };
const marca = async b => { const u = new Uint8Array(b); let n = 0; const s = new Uint8Array(u.length); for (let i = 0; i < u.length; i++) if (u[i] !== 13) s[n++] = u[i]; return [...new Uint8Array(await crypto.subtle.digest('SHA-1', s.subarray(0, n)))].map(v => v.toString(16).padStart(2, '0')).join('').slice(0, 16); };
// busca na rede e guarda só se o conteúdo é o desta versão. Sem isso, um site publicado pela metade ficaria guardado para sempre
async function busca(n, ped, exige) {
  const r = await fetch(ped || RAIZ + n, exige ? { cache: 'no-cache' } : undefined); if (!r.ok || r.type === 'opaque') { if (exige) throw new Error(n + ' ' + r.status); return r; }
  const c = r.clone(), guarda = (async () => { const b = await c.arrayBuffer(); if (await marca(b) !== TODOS[n]) { if (exige) throw new Error(n + ' não é desta versão'); return; } await (await caches.open(CX)).put(chave(n), new Response(b, { headers: { 'Content-Type': r.headers.get('Content-Type') || 'text/javascript', 'X-Peso': String(b.byteLength) } })); })();
  if (exige) await guarda; else guarda.catch(() => { }); return r;
}
const acha = async n => (await caches.open(CX)).match(chave(n));
self.addEventListener('install', e => e.waitUntil((async () => { if (DESLIGA) return self.skipWaiting(); const l = Object.keys(L.base), q = async () => { for (let n; (n = l.shift());) if (!await acha(n)) await busca(n, null, true); }; await Promise.all([q(), q(), q(), q()]); })()));
self.addEventListener('activate', e => e.waitUntil((async () => {
  if (DESLIGA) { for (const k of [CX, LETRAS]) await caches.delete(k); await self.registration.unregister(); return; }
  const c = await caches.open(CX), fica = new Set(Object.keys(TODOS).map(chave)); for (const r of await c.keys()) if (!fica.has(r.url)) await c.delete(r); await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  if (DESLIGA || e.request.method !== 'GET') return; const u = new URL(e.request.url); if (u.searchParams.has('semguarda')) return;
  // letras: a guardada na hora, e a da rede para a próxima vez
  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) { e.respondWith((async () => { const c = await caches.open(LETRAS), v = await c.match(e.request), r = fetch(e.request).then(r => { if (r.ok || r.type === 'opaque') c.put(e.request, r.clone()).catch(() => { }); return r; }); if (v) { r.catch(() => { }); return v; } return r; })()); return; }
  const n = nomeDe(u); if (!n) return;
  e.respondWith((async () => { try { const v = await acha(n); if (v) return v; } catch (x) { /* guarda com defeito: vai pela rede */ } return busca(n, e.request.mode === 'navigate' ? null : e.request); })());
});
self.addEventListener('message', e => {
  const m = e.data || {}, diz = v => e.ports[0] && e.ports[0].postMessage(v);
  if (m.t === 'assume') self.skipWaiting(); if (m.t === 'versao') diz({ versao: L.versao, data: L.data });
  // guarda pacotes já baixados pela página (vêm do cache comum, sem gastar rede de novo) ou todos, para usar sem internet
  if (m.t === 'guarda') e.waitUntil((async () => { const l = (m.tudo ? Object.keys(L.peso) : m.l || []).filter(n => n in TODOS); let i = 0, falhou = 0; for (const n of l) { try { if (!await acha(n)) await busca(n, null, true); } catch (x) { falhou++; } diz({ i: ++i, de: l.length, falhou }); } diz({ fim: true, falhou }); })());
  if (m.t === 'peso') e.waitUntil((async () => { let s = 0; const c = await caches.open(CX), g = []; for (const n in TODOS) { const r = await c.match(chave(n)); if (r) { s += +r.headers.get('X-Peso') || 0; g.push(n); } } diz({ peso: s, l: g, falta: Object.keys(L.peso).filter(n => !g.includes(n)) }); })());
});
