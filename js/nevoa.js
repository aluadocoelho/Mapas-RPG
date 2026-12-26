/* Névoa do mestre: cobre o mapa, abre por cômodo, pincel, retângulo ou laço, e mostra aos jogadores, em outra janela, só o que já foi aberto.
   O dado mora em veu, no mapa, no andar ou no mundo: { on, a, x, y, q }. a: como nasce o que ninguém tocou (0 coberto, 1 aberto). x, y: origem.
   q: ladrilhos de 32 x 32 células, um bit por célula, cada célula com meio quadrado. veu nunca muda por dentro depois de um gesto: troca de objeto. */
M.parte(function (M) {
  'use strict';
  const T = 32, B = T * T / 8, txt = u => { let s = ''; for (const v of u) s += String.fromCharCode(v); return btoa(s); };
  M.veuDisco = v => ({ on: v.on ? 1 : 0, a: v.a ? 1 : 0, x: v.x, y: v.y, q: Object.fromEntries(Object.entries(v.q).map(([k, u]) => [k, txt(u)])) });
  M.limpaVeu = j => {
    if (!j || typeof j !== 'object') return null; const n = v => Math.round(+v) || 0, v = { on: j.on ? 1 : 0, a: j.a ? 1 : 0, x: n(j.x), y: n(j.y), q: {} }; let i = 0;
    for (const k in j.q || {}) { if (++i > 6000) break; if (!/^-?\d{1,6},-?\d{1,6}$/.test(k)) continue; try { const s = atob(String(j.q[k]).slice(0, 400)); if (s.length === B) v.q[k] = Uint8Array.from(s, c => c.charCodeAt(0)); } catch (e) { } } return v;
  };
});
(function (M) {
  'use strict';
  const T = 32, B = T * T / 8, SO = .9, LM2 = (1 << 18) * 2, raio = 6;
  const cruza = (ax, ay, bx, by, w) => { const d = (bx - ax) * (w.y2 - w.y1) - (by - ay) * (w.x2 - w.x1); if (Math.abs(d) < 1e-9) return 2; const t = ((w.x1 - ax) * (w.y2 - w.y1) - (w.y1 - ay) * (w.x2 - w.x1)) / d, u = ((w.x1 - ax) * (by - ay) - (w.y1 - ay) * (bx - ax)) / d; return t >= 0 && t <= 1 && u >= -.02 && u <= 1.02 ? t : 2; };
  const tapa = w => w.t === 1 || (!w.t && !(w.m && M.vidroLimpo(w))), alt = (m, x, y) => M.alturaEm(m, x, y);

  /* O que se enxerga de (x, y) até R quadrados: parede, porta fechada e rocha param a vista; janela e porta aberta não.
     Devolve as células, em meios quadrados do mapa. Quem está no vão da porta enxerga os dois lados. */
  M.enxerga = function (m, x, y, R) {
    const pe = m.paredes.filter(w => tapa(w) && M.distSeg(x, y, w.x1, w.y1, w.x2, w.y2) < R + .5 && !(w.t === 1 && M.distSeg(x, y, w.x1, w.y1, w.x2, w.y2) < .8)), N = Math.max(120, Math.round(R * 40)), D = new Float32Array(N), h0 = alt(m, x, y);
    for (let i = 0; i < N; i++) { const a = i / N * 6.283185, c = Math.cos(a), s = Math.sin(a); let d = R; for (const w of pe) { const t = cruza(x, y, x + c * R, y + s * R, w); if (t < 2) d = Math.min(d, t * R); } for (let t = .4; t < d; t += .25) if (alt(m, x + c * t, y + s * t) - h0 > SO) { d = t + .35; break; } D[i] = d; }
    const l = [], X0 = Math.max(0, Math.floor((x - R) * 2)), X1 = Math.min(m.larg * 2 - 1, Math.ceil((x + R) * 2)), Y0 = Math.max(0, Math.floor((y - R) * 2)), Y1 = Math.min(m.alt * 2 - 1, Math.ceil((y + R) * 2));
    for (let j = Y0; j <= Y1; j++) for (let i = X0; i <= X1; i++) { const u = i / 2 + .25 - x, v = j / 2 + .25 - y, d = Math.hypot(u, v); if (d < .8 || d <= D[Math.floor(((Math.atan2(v, u) / 6.283185 + 1) % 1) * N) % N] + .15) l.push([i, j]); } return l;
  };
  // o cômodo em volta de um ponto, até as paredes. Nulo se o lugar é aberto demais para ser cômodo
  M.comodo = function (m, x, y, max = 3200) {
    const L = m.larg * 2, A = m.alt * 2, fe = new Uint8Array(L * A), H = new Map(), h = (i, j) => { const k = j * L + i; let v = H.get(k); if (v === undefined) H.set(k, v = alt(m, i / 2 + .25, j / 2 + .25)); return v; };
    for (const w of m.paredes) { if (w.t === 3) continue; const x0 = Math.max(0, Math.floor(Math.min(w.x1, w.x2) * 2) - 1), x1 = Math.min(L - 1, Math.ceil(Math.max(w.x1, w.x2) * 2)), y0 = Math.max(0, Math.floor(Math.min(w.y1, w.y2) * 2) - 1), y1 = Math.min(A - 1, Math.ceil(Math.max(w.y1, w.y2) * 2)); for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) { const a = i / 2 + .25, b = j / 2 + .25; if (cruza(a, b, a + .5, b, w) < 2) fe[j * L + i] |= 1; if (cruza(a, b, a, b + .5, w) < 2) fe[j * L + i] |= 2; } }
    const i0 = Math.floor(x * 2), j0 = Math.floor(y * 2); if (i0 < 0 || j0 < 0 || i0 >= L || j0 >= A) return null; const h0 = h(i0, j0), vi = new Uint8Array(L * A), l = [[i0, j0]]; vi[j0 * L + i0] = 1;
    for (let q = 0; q < l.length; q++) { if (l.length > max) return null; const [i, j] = l[q]; for (const [a, b, f, k] of [[1, 0, 1, 0], [-1, 0, 1, -1], [0, 1, 2, 0], [0, -1, 2, -L]]) { const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= L || v >= A) return null; const z = v * L + u; if (vi[z] || fe[j * L + i + k] & f || h(u, v) - h0 > SO) continue; vi[z] = 1; l.push([u, v]); } }
    // na rocha, um passo a mais mostra a beira da parede cavada
    if (M.ehFundo(m.cenario, m.tipo)) for (const [i, j] of l.slice()) for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const u = i + a, v = j + b, z = v * L + u; if (u >= 0 && v >= 0 && u < L && v < A && !vi[z] && h(u, v) - h0 > SO) { vi[z] = 1; l.push([u, v]); } } return l;
  };

  // ruído que se repete, para a névoa parecer nuvem e não tinta
  function nuvem(a, b) {
    const N = 256, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), I = g.createImageData(N, N), S = M.Sorte(77), ok = [4, 8, 16, 32].map(n => ({ n, v: Float32Array.from({ length: n * n }, () => S()) })), s = t => t * t * (3 - 2 * t);
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let t = 0, p = .5; for (const { n, v } of ok) { const u = x / N * n, w = y / N * n, i = u | 0, j = w | 0, fx = s(u - i), fy = s(w - j), q = (a, b) => v[(b % n) * n + a % n]; t += p * ((q(i, j) * (1 - fx) + q(i + 1, j) * fx) * (1 - fy) + (q(i, j + 1) * (1 - fx) + q(i + 1, j + 1) * fx) * fy); p *= .5; } t = s(M.lim((t - .28) / .4, 0, 1)); const k = (y * N + x) * 4; for (let z = 0; z < 3; z++) I.data[k + z] = M.mis(a[z], b[z], t) * 255; I.data[k + 3] = 255; } g.putImageData(I, 0, 0); return c;
  }

  (M.partes = M.partes || []).push(app => {
    const { E, V, el, ico, $ } = app, P = { ferr: 'comodo', abre: 1, raio: 2, segue: true, alcance: raio, sai: false, ...(app.guarda('nevoa') || {}) }, lembra = () => app.guarda('nevoa', P), LISO = .34; let F = null;
    const lar = () => M.lar(app), veu = () => { const m = app.mapa; return !m || app.vista === 'mundo' ? null : lar().veu || null; }, ativo = () => { const v = veu(); return !!(v && v.on); }, na = () => E.aba === 'fichas' && app.fichas && app.fichas.mesa === 'nevoa', roda = () => app.noMundo() || !!(app.mapa.cj && app.mapa.cj.janela);
    // célula do mapa de agora para ladrilho e bit
    const casa = (v, m, i, j) => { let I = i + (m.ox - v.x) * 2; const J = j + (m.oy - v.y) * 2; if (roda()) I = ((I % LM2) + LM2) % LM2; return [`${I >> 5},${J >> 5}`, (J & 31) * T + (I & 31)]; };
    const le = (v, m, i, j) => { const [k, b] = casa(v, m, i, j), u = v.q[k]; return u ? u[b >> 3] >> (b & 7) & 1 : v.a; };
    // num andar de cima do mundo, em volta aparece o chão lá embaixo: a névoa cobre também
    const emVolta = m => !!(m.cj && m.cj.janela && m.z);
    M.encoberto = (_, x, y) => { const v = veu(), m = app.mapa; if (!v || !v.on) return false; const i = Math.floor(x * 2), j = Math.floor(y * 2); return i < 0 || j < 0 || i >= m.larg * 2 || j >= m.alt * 2 ? emVolta(m) && !v.a : !le(v, m, i, j); };

    // ---------- mudar: guarda só os bits que viraram, para o desfazer não apagar o que os heróis abriram depois
    function vira(v, m, cel, val) { const L = {}, novos = new Set(); for (const [i, j] of cel) { if (i < 0 || j < 0 || i >= m.larg * 2 || j >= m.alt * 2) continue; const [k, b] = casa(v, m, i, j); let u = v.q[k]; if ((u ? u[b >> 3] >> (b & 7) & 1 : v.a) === val) continue; if (!u) u = v.q[k] = new Uint8Array(B).fill(v.a ? 255 : 0); else if (!novos.has(k)) u = v.q[k] = u.slice(); novos.add(k); u[b >> 3] ^= 1 << (b & 7); (L[k] = L[k] || new Uint8Array(B))[b >> 3] |= 1 << (b & 7); } return L; }
    const vazia = L => { for (const k in L) return false; return true; }, soma = (a, b) => { for (const k in b) if (a[k]) for (let i = 0; i < B; i++) a[k][i] |= b[k][i]; else a[k] = b[k]; return a; }, copia = v => ({ ...v, q: { ...v.q } });
    const poeBits = (onde, L, val) => { const v = copia(onde.veu); for (const k in L) { const u = (v.q[k] || new Uint8Array(B).fill(v.a ? 255 : 0)).slice(); for (let i = 0; i < B; i++) u[i] = val ? u[i] | L[k][i] : u[i] & ~L[k][i]; v.q[k] = u; } onde.veu = v; mexeu(); };
    const passo = f => { const z = app.mapa.z || 0; app.H.faz((k, novo) => { if (!novo || !f.ja) f(k); }, app.noMundo() ? null : [z, z]); app.marcaEdicao(); };
    const mexeu = () => { alvo = null; app.pede(); app.salvaLogo(); };
    function muda(cel, val) { const o = lar(); if (!o.veu) return; const v = copia(o.veu), L = vira(v, app.mapa, cel, val); if (vazia(L)) return; o.veu = v; mexeu(); const f = k => poeBits(o, L, k ? val : 1 - val); f.ja = true; passo(f); }
    function tudo(a) { const o = lar(), de = o.veu, pa = { ...de, a, q: {} }; passo(k => { o.veu = k ? pa : de; mexeu(); }); }
    function liga(on) { const o = lar(), m = app.mapa; o.veu = o.veu ? { ...o.veu, on: on ? 1 : 0 } : { on: 1, a: 0, x: app.noMundo() ? 0 : m.ox, y: app.noMundo() ? 0 : m.oy, q: {} }; if (on && P.segue) for (const s of m.seres) if (heroi(s)) ve(s, s); mexeu(); if (F) F.monta(); }

    // ---------- heróis abrem o que enxergam ao andar. Isso não entra no desfazer: o que foi visto, foi visto
    const heroi = s => s.l === 'a' && !s.oc; let onde = new Map();
    function ve(s, de) { const m = app.mapa, o = lar(), v = copia(o.veu), n = Math.min(24, Math.ceil(Math.hypot(s.x - de.x, s.y - de.y))); let mudou = false; for (let i = n ? 1 : 0; i <= n; i++) { const t = n ? i / n : 1; if (!vazia(vira(v, m, M.enxerga(m, M.mis(de.x, s.x, t), M.mis(de.y, s.y, t), P.alcance), 1))) mudou = true; } if (mudou) { o.veu = v; mexeu(); } }
    function confere() { const m = app.mapa; if (!m) return; const novo = new Map(); if (app.vista !== 'mundo') for (const s of m.seres) if (heroi(s)) { novo.set(s.id, { x: s.x + m.ox, y: s.y + m.oy, m: lar() }); if (!ativo() || !P.segue) continue; const a = onde.get(s.id); if (a && a.m === lar() && Math.abs(a.x - s.x - m.ox) + Math.abs(a.y - s.y - m.oy) < .01) continue; ve(s, a && a.m === lar() && Math.hypot(a.x - s.x - m.ox, a.y - s.y - m.oy) < 24 ? { x: a.x - m.ox, y: a.y - m.oy } : s); } onde = novo; }

    // ---------- a folha: quanto cada célula do mapa está coberta, com a beira macia para fora e a abertura aos poucos
    let alvo = null, vis = null, de = null, t0 = 0, fo = null, sobe = 0, chave = '', nuv = null, nuvDe = '';
    function calcula(v, m) {
      const L = m.larg * 2, A = m.alt * 2, a = new Float32Array(L * A); let kk = '', u = null; for (let j = 0; j < A; j++) for (let i = 0; i < L; i++) { const [k, b] = casa(v, m, i, j); if (k !== kk) { kk = k; u = v.q[k]; } a[j * L + i] = (u ? u[b >> 3] >> (b & 7) & 1 : v.a) ? 0 : 1; }
      const s = a.slice(); for (let j = 0; j < A; j++) for (let i = 0; i < L; i++) { const k = j * L + i; if (a[k]) continue; let t = 0; for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) { const X = i + x, Y = j + y; if (X >= 0 && Y >= 0 && X < L && Y < A) t += a[Y * L + X] * (x && y ? .5 : 1); } if (t) s[k] = Math.min(1, t / 6) * LISO; } return s;
    }
    function folha() {
      const v = veu(), m = app.mapa, ch = `${m.larg},${m.alt},${m.ox},${m.oy},${m.z},${m.cj ? m.cj.id : ''}`; if (alvo === null || ch !== chave) { const n = calcula(v, m); if (vis && ch === chave && !app.calmo) { de = vis.slice(); t0 = performance.now(); } else { vis = n.slice(); de = null; } alvo = n; chave = ch; sobe = 1; }
      if (de) { const t = Math.min(1, (performance.now() - t0) / 360), s = t * t * (3 - 2 * t); for (let i = 0; i < alvo.length; i++) vis[i] = de[i] + (alvo[i] - de[i]) * s; if (t >= 1) de = null; else app.Vi.on() ? app.pede() : app.pedeGuia(); sobe = 1; }
      if (sobe) { sobe = 0; const L = m.larg * 2, A = m.alt * 2; if (!fo || fo.width !== L || fo.height !== A) { fo = document.createElement('canvas'); fo.width = L; fo.height = A; } const g = fo.getContext('2d'), I = g.createImageData(L, A); fo.u = new Uint8Array(L * A); for (let i = 0; i < alvo.length; i++) I.data[i * 4 + 3] = fo.u[i] = vis[i] * 255; g.putImageData(I, 0, 0); fo.n = (fo.n || 0) + 1; } return fo;
    }
    const fundo = () => getComputedStyle(document.documentElement).getPropertyValue('--fundo').trim() || '#14120f', cores = () => { const c = app.mapa.cenario, T = M.TEMAS[c], f = M.hex(fundo()), n = M.hex(T.nevoaCor); return [f.map((v, i) => M.mis(v, n[i], .05) * .8), f.map((v, i) => M.mis(v, n[i], .26))]; };
    const ops = f => { if (!ativo()) return {}; const [a, b] = cores(), q = folha(); if (app.Vi.motor && app.Vi.motor.poeVeu) app.Vi.motor.poeVeu(q.u, q.width, q.height, q.n); return { veu: f, veuA: a, veuB: b }; };
    let ca = null;
    // de cima: a folha esticada vira molde e a nuvem é pintada só dentro dela
    function cobre(g, d, forca) {
      if (!ativo() || d.tomba) return; const m = app.mapa, q = folha(), k = d.k * (g.canvas.width > 2600 ? .35 : .5), W = Math.ceil(g.canvas.width / d.k * k), A = Math.ceil(g.canvas.height / d.k * k); if (!ca) ca = document.createElement('canvas'); if (ca.width !== W || ca.height !== A) { ca.width = W; ca.height = A; } const c = ca.getContext('2d'), [x, y] = d.T(0, 0), z = d.z; c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.clearRect(0, 0, W, A); c.imageSmoothingEnabled = true; c.imageSmoothingQuality = 'high'; c.drawImage(q, x * k, y * k, m.larg * z * k, m.alt * z * k); const lar0 = emVolta(m) && !veu().a; if (lar0) { const X0 = Math.round(x * k), Y0 = Math.round(y * k), X1 = Math.round((x + m.larg * z) * k), Y1 = Math.round((y + m.alt * z) * k); c.fillStyle = '#000'; c.beginPath(); c.rect(0, 0, W, A); c.rect(X0 + 1, Y0 + 1, X1 - X0 - 2, Y1 - Y0 - 2); c.fill('evenodd'); }
      // a beira do desenho esticado perde força: um contorno cheio segura o canto do mapa
      const cor = cores(), ch = m.cenario; if (nuvDe !== ch) { nuv = nuvem(...cor); nuvDe = ch; } const pa = c.createPattern(nuv, 'repeat'), e = z * k * 14 / 256; pa.setTransform(new DOMMatrix([e, 0, 0, e, (x - ((m.ox % 14) + 14) % 14 * z) * k, (y - ((m.oy % 14) + 14) % 14 * z) * k])); c.globalCompositeOperation = 'source-in'; c.fillStyle = pa; c.fillRect(0, 0, W, A);
      // a mesma nuvem maior e virada por cima, para o desenho não se repetir
      const e2 = e * 2.37, p2 = c.createPattern(nuv, 'repeat'); p2.setTransform(new DOMMatrix([e2, 0, 0, e2, x * k - m.ox * z * k, y * k - m.oy * z * k]).rotate(37)); c.globalCompositeOperation = 'source-atop'; c.globalAlpha = .55; c.fillStyle = p2; c.fillRect(0, 0, W, A); c.globalAlpha = 1;
      g.save(); g.globalAlpha = forca; g.imageSmoothingEnabled = true; g.beginPath(); if (lar0) g.rect(0, 0, W / k, A / k); else g.rect(x, y, m.larg * z, m.alt * z); g.clip(); g.drawImage(ca, 0, 0, W / k, A / k); g.restore();
    }
    // pinta por cima do mapa o que os jogadores podem ver: névoa fechada, nomes e fichas do que está aberto
    function paraJogadores(g, d, nomes) { cobre(g, d, 1); const m = app.mapa, n = m.nomes; m.nomes = n.filter(q => q.pts ? q.pts.some(p => !M.encoberto(app, p[0], p[1])) : !M.encoberto(app, q.x, q.y)); try { if (m.nomes.length) nomes(g); } finally { m.nomes = n; } for (const q of app.partes()) if (q.desenha && q !== eu) q.desenha(g, { ...d, foto: true, jogadores: true }); }
    app.veu = { ativo, get sai() { return ativo() && P.sai; }, paraJogadores, ops, P };

    // ---------- a janela dos jogadores: uma página vazia onde este editor pinta
    let jan = null, tj = null, comp = null, copia1 = null, preso = false, tp = 0; const viva = () => { if (jan && jan.closed) { jan = null; preso = false; if (F && na()) setTimeout(() => F.monta()); } return jan; };
    function abreJanela() { if (viva()) { jan.focus(); return; } jan = window.open('', 'mapasJogadores', 'popup,width=1280,height=760'); if (!jan) { app.recado('O navegador barrou a janela. Libere os pop-ups desta página.'); return; } const d = jan.document; d.title = 'Tela dos jogadores'; d.documentElement.style.cssText = 'height:100%'; d.body.replaceChildren(); d.body.style.cssText = 'margin:0;height:100%;overflow:hidden;cursor:none'; tj = d.createElement('canvas'); tj.style.cssText = 'display:block;width:100%;height:100%;object-fit:contain'; d.body.append(tj); d.body.ondblclick = () => d.fullscreenElement ? d.exitFullscreen() : d.documentElement.requestFullscreen(); preso = false; copia1 = null; app.pede(); F.monta(); }
    addEventListener('pagehide', () => { if (jan) jan.close(); });
    const guardaTela = () => { const t = $('#tela'); if (!copia1) copia1 = document.createElement('canvas'); if (copia1.width !== t.width || copia1.height !== t.height) { copia1.width = t.width; copia1.height = t.height; } copia1.getContext('2d').drawImage(t, 0, 0); };
    function mostra(c) { jan.document.body.style.background = fundo(); if (tj.width !== c.width || tj.height !== c.height) { tj.width = c.width; tj.height = c.height; } tj.getContext('2d').drawImage(c, 0, 0); }
    function espelha() {
      if (!copia1 || preso || !viva()) return; const r = app.area(), k = copia1.width / r.width; if (!comp) comp = document.createElement('canvas'); if (comp.width !== copia1.width || comp.height !== copia1.height) { comp.width = copia1.width; comp.height = copia1.height; } const g = comp.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(copia1, 0, 0); g.setTransform(k, 0, 0, k, 0, 0); const X = x => (x - V.x) * V.z, Y = y => (y - V.y) * V.z, tomba = app.Vi.on(), m = app.mapa;
      paraJogadores(g, { T: tomba ? app.Vi.regua() : (x, y) => [X(x), Y(y)], z: V.z, k, tomba }, g => tomba ? app.Vi.nomes(g) : M.escreveNomes(g, m, X, Y, V.z)); g.setTransform(1, 0, 0, 1, 0, 0); mostra(comp);
    }
    // de longe, no planeta, os jogadores veem o mesmo que o mestre
    setInterval(() => { if (viva() && !preso && app.vista === 'mundo' && app.pronto && performance.now() - tp > 180) { tp = performance.now(); try { mostra(app.Mu.flagra()); } catch (e) { } } }, 200);

    // ---------- gestos
    let ob = null, cur = null; const disco = (x, y, r) => { const l = []; for (let j = Math.floor((y - r) * 2); j <= (y + r) * 2; j++) for (let i = Math.floor((x - r) * 2); i <= (x + r) * 2; i++) if (Math.hypot(i / 2 + .25 - x, j / 2 + .25 - y) <= r) l.push([i, j]); return l; };
    const dentroDe = p => { const l = [], x0 = Math.min(...p.map(q => q[0])), x1 = Math.max(...p.map(q => q[0])), y0 = Math.min(...p.map(q => q[1])), y1 = Math.max(...p.map(q => q[1])); for (let j = Math.floor(y0 * 2); j <= y1 * 2; j++) for (let i = Math.floor(x0 * 2); i <= x1 * 2; i++) { const x = i / 2 + .25, y = j / 2 + .25; let d = false; for (let a = 0, b = p.length - 1; a < p.length; b = a++) if (p[a][1] > y !== p[b][1] > y && x < (p[b][0] - p[a][0]) * (y - p[a][1]) / (p[b][1] - p[a][1]) + p[a][0]) d = !d; if (d) l.push([i, j]); } return l; };
    function comeca(p, ev) {
      if (!na() || app.vista === 'mundo' || !ativo()) return null; const val = ev.altKey ? 1 - P.abre : P.abre, m = app.mapa;
      if (P.ferr === 'pincel') { const o = lar(); let u = p, v = copia(o.veu); const L = {}, pinta = q => { const n = Math.max(1, Math.ceil(Math.hypot(q.x - u.x, q.y - u.y) / (P.raio * .5))); v = copia(v); for (let i = 1; i <= n; i++) soma(L, vira(v, m, disco(M.mis(u.x, q.x, i / n), M.mis(u.y, q.y, i / n), P.raio), val)); u = q; cur = q; o.veu = v; alvo = null; app.pede(); }; const a0 = o.veu; pinta(p); return { livre: true, move: pinta, fim: c => { if (c) { o.veu = a0; mexeu(); return; } if (vazia(L)) return; mexeu(); const f = k => poeBits(o, L, k ? val : 1 - val); f.ja = true; passo(f); } }; }
      if (P.ferr === 'ret' || P.ferr === 'laco') { ob = { t: P.ferr, p: [[p.x, p.y]], q: p, val }; return { livre: true, move: q => { ob.q = q; const u = ob.p[ob.p.length - 1]; if (ob.t === 'laco' && Math.hypot(q.x - u[0], q.y - u[1]) > .25) ob.p.push([q.x, q.y]); app.pedeGuia(); }, fim: c => { const o = ob; ob = null; app.pedeGuia(); if (c) return; if (o.t === 'laco') { if (o.p.length > 2) muda(dentroDe(o.p), o.val); return; } const x0 = Math.floor(Math.min(o.p[0][0], o.q.x)), x1 = Math.ceil(Math.max(o.p[0][0], o.q.x)), y0 = Math.floor(Math.min(o.p[0][1], o.q.y)), y1 = Math.ceil(Math.max(o.p[0][1], o.q.y)), l = []; for (let j = y0 * 2; j < y1 * 2; j++) for (let i = x0 * 2; i < x1 * 2; i++) l.push([i, j]); muda(l, o.val); } }; }
      const x = ev.clientX, y = ev.clientY; let foi = false; return { livre: true, bruto: e => { if (!foi && Math.hypot(e.clientX - x, e.clientY - y) > 6) { foi = true; app.passeia(ev); app.gesto.bruto(e); } }, fim: c => { if (c || foi) return; const l = M.comodo(m, p.x, p.y); if (!l) app.recado('Aqui não há paredes em volta: abri só o que se enxerga deste ponto.'); muda(l || M.enxerga(m, p.x, p.y, P.alcance), val); } };
    }
    function desenha(g, d) {
      if (d.foto) return; cobre(g, d, app.papel === 'jogador' ? 1 : .6); if (!na() || !ativo()) return; const cor = app.corDoTema(), risca = f => { g.lineCap = g.lineJoin = 'round'; g.beginPath(); f(); g.strokeStyle = 'rgba(0,0,0,.55)'; g.lineWidth = 5; g.stroke(); g.strokeStyle = cor; g.lineWidth = 2; g.stroke(); }, fio = (l, fecha) => { l.forEach((q, i) => { const [x, y] = d.T(...q); i ? g.lineTo(x, y) : g.moveTo(x, y); }); if (fecha) g.closePath(); };
      if (ob) { const a = ob.p[0], q = ob.q, F = Math.floor, C = Math.ceil; risca(() => ob.t === 'laco' ? fio(ob.p, true) : fio([[F(Math.min(a[0], q.x)), F(Math.min(a[1], q.y))], [C(Math.max(a[0], q.x)), F(Math.min(a[1], q.y))], [C(Math.max(a[0], q.x)), C(Math.max(a[1], q.y))], [F(Math.min(a[0], q.x)), C(Math.max(a[1], q.y))]], true)); }
      else if (P.ferr === 'pincel' && cur && !cur.toque) risca(() => fio(Array.from({ length: 40 }, (_, i) => [cur.x + Math.cos(i * .15708) * P.raio, cur.y + Math.sin(i * .15708) * P.raio]), true));
    }

    // ---------- painel, dentro da aba Fichas
    const bt = (t, f, c = '') => el('button', { textContent: t, className: c, onclick: f });
    app.painelNevoa = () => {
      F = app.fichas; const on = ativo(), chave = F.chave, l = [chave('Névoa sobre este mapa', 'Os jogadores só veem o que você abrir', on, liga)];
      if (on) {
        const fe = el('div', { className: 'grade4', role: 'radiogroup', 'aria-label': 'Como abrir a névoa' }), dica = el('p', { className: 'nota' }), DI = { comodo: 'Toque num cômodo para abrir até as paredes.', pincel: 'Passe por onde quiser.', ret: 'Arraste de um canto ao outro.', laco: 'Contorne a área com o dedo ou o mouse.' }, tam = el('div'); if (!app.toque) DI.comodo += ' Com Alt, faz o contrário.';
        const conta = () => { dica.textContent = DI[P.ferr]; tam.replaceChildren(...(P.ferr === 'pincel' ? [app.linha('Tamanho', P.raio, v => { P.raio = v; app.pedeGuia(); }, lembra, .5, 10, .5)] : [])); };
        app.radio(fe, [['comodo', ico('l_dentro') + 'Cômodo'], ['pincel', ico('pincel') + 'Pincel'], ['ret', ico('quadrado') + 'Retângulo'], ['laco', ico('lapis') + 'Laço']], P.ferr, v => { P.ferr = v; lembra(); conta(); app.pedeGuia(); }); conta();
        l.push(app.trio([[1, 'Abrir'], [0, 'Cobrir']], P.abre, v => { P.abre = v; lembra(); }), fe, dica, tam, el('div', { className: 'dupla' }, bt('Abrir tudo', () => tudo(1), 'fraco'), bt('Cobrir tudo', () => tudo(0), 'fraco')),
          chave('Heróis abrem caminho', 'Aliados abrem o que enxergam', P.segue, v => { P.segue = v; lembra(); if (v) { onde = new Map(); confere(); } }), app.linha('Alcance', P.alcance, v => { P.alcance = v; }, lembra, 2, 20, 1), chave('Névoa na imagem exportada', 'Sai como os jogadores veem', P.sai, v => { P.sai = v; lembra(); }));
      }
      if (innerWidth > 760) l.push(el('h2', { textContent: 'Tela dos jogadores' }), ...(viva() ? [el('p', { className: 'nota', textContent: preso ? 'Parada: você pode passear sem que eles vejam.' : 'Acompanha o que está na sua tela, sem as fichas ocultas e sem o que a névoa cobre.' }), el('div', { className: 'dupla' }, bt(preso ? 'Voltar a acompanhar' : 'Segurar a imagem', () => { preso = !preso; app.pede(); F.monta(); }, 'fraco'), bt('Fechar', () => { jan.close(); viva(); }, 'fraco'))]
        : [el('p', { className: 'nota', textContent: 'Uma janela só para a TV ou o segundo monitor. Dois cliques nela enchem a tela.' }), bt('Abrir a tela dos jogadores', abreJanela, 'fraco')])); return l;
    };

    const eu = { comeca, desenha, paira: p => { if (!na()) return; const c = ativo() && P.ferr !== 'comodo' ? 'crosshair' : ''; if ($('#palco').style.cursor !== c) $('#palco').style.cursor = c; cur = p; if (P.ferr === 'pincel') app.pedeGuia(); return true; }, tecla: () => false, mapa: () => { alvo = null; onde = new Map([...onde].filter(([, o]) => app.mapa && o.m === lar())); confere(); if (na()) setTimeout(() => F && F.monta()); }, mudou: () => { alvo = null; confere(); },
      // antes: na vista inclinada, a imagem dos jogadores sai primeiro, com a névoa fechada; de cima, a tela serve às duas
      antes: f => { if (viva() && !preso && ativo()) { f(ops(1)); guardaTela(); } }, quadro: (novo, inclinada) => { if (!viva() || preso) return; if (novo && !(inclinada && ativo())) guardaTela(); espelha(); }, aba: n => { if (n === 'fichas') F = app.fichas; } };
    // o que muda só nas fichas não passa por aqui: confere depois de cada mexida
    const mexe = M.mexe; M.mexe = (a, ...r) => { const z = mexe(a, ...r); if (a === app) confere(); return z; };
    return eu;
  });
})(window.M);
