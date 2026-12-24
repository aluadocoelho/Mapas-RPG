/* Depurador das transições. Não faz parte do uso normal: só carrega com ?depura no endereço ou com Ctrl+Shift+D.
   Guarda os últimos 15 s: o estado de cada quadro e uma foto pequena do que estava na tela. Aponta sozinho engasgo, tela lavada,
   névoa de carga à vista e erro. "Salvar" baixa uma imagem com a tira de fotos e os números, para mandar a quem conserta. */
(function (M) {
  'use strict';
  const A = M.app, L = 160, H = 90, DURA = 15000, G = 180 / Math.PI, pc = document.getElementById('palco'), antigo = document.getElementById('antigo'), tela = document.getElementById('tela');
  const Q = [], F = [], AV = []; let ligado = true, ult = 0, foto = 0, lav = null, neb = null;
  const novo = (l, a) => Object.assign(document.createElement('canvas'), { width: l, height: a }), mede = novo(40, 24), mg = mede.getContext('2d', { willReadFrequently: true });
  const estado = () => { const V = A.Vi, m = A.mo, mu = A.Mu; return { v: A.vista, z: A.vista === 'mundo' && mu ? mu.porQ : A.V.z, i: V.C.i * G, g: V.C.g * G, capa: +getComputedStyle(antigo).opacity, espera: V.aguarda, falta: !!(V.motor && V.motor.falta), fila: m.fila ? m.fila() : 0, bruma: A.noMundo() && A.vista === 'mesa' ? m.brumaMedia() : 1 }; };
  // junta o que está empilhado na página: o mapa e, por cima, a imagem que faz a passagem
  function tira(e) {
    const c = novo(L, H), g = c.getContext('2d'), poe = (q, o) => { if (o <= 0 || !q.width) return; g.globalAlpha = o; g.drawImage(q, 0, 0, L, H); };
    g.fillStyle = getComputedStyle(pc).backgroundColor; g.fillRect(0, 0, L, H); if (e.v === 'mundo') poe(A.Mu.flagra(L, H), 1); else poe(tela, +getComputedStyle(tela).opacity); poe(antigo, e.capa);
    mg.drawImage(c, 0, 0, 40, 24); const d = mg.getImageData(4, 2, 32, 20).data; let s = 0, q = 0; const n = d.length / 4; for (let k = 0; k < d.length; k += 4) { const l = d[k] * .3 + d[k + 1] * .59 + d[k + 2] * .11; s += l; q += l * l; } s /= n; return { c, luz: s, con: Math.sqrt(Math.max(0, q / n - s * s)) };
  }
  const avisa = (k, t, txt) => { AV.push({ k, t, txt }); if (AV.length > 60) AV.shift(); lista(); };
  function olha(t, desenhou) {
    const e = estado(); e.t = t; e.d = ult ? t - ult : 0; ult = t; Q.push(e); while (Q.length && t - Q[0].t > DURA) Q.shift(); while (F.length && t - F[0].t > DURA) F.shift();
    if (e.d > 120 && !document.hidden && Q.length > 2) avisa('engasgo', t, `${Math.round(e.d)} ms parado`);
    if (e.bruma < .8 && e.capa < .3) neb = neb || t; else if (neb) { if (t - neb > 250) avisa('nevoa', neb, `névoa de carga à vista por ${Math.round(t - neb)} ms`); neb = null; }
    if (t - foto > (e.v === 'mundo' ? 240 : 60) && (desenhou || e.v === 'mundo')) { foto = t; const f = tira(e); f.t = t; const an = F.slice(-20), ref = an.length ? Math.max(...an.slice(-12).map(q => q.con)) : 0; F.push(f);
      // lavada: o contraste despenca e volta logo depois; mundo com todo o detalhe na tela não conta, é só paisagem calma
      if (!lav && ref > 11 && f.con < Math.min(ref * .4, 8) && !(e.v === 'mundo' && A.Mu.nitido)) lav = { t, ref }; else if (lav && f.con > lav.ref * .6) { if (t - lav.t > 80) avisa('lavada', lav.t, `tela lavada por ${Math.round(t - lav.t)} ms`); lav = null; } else if (lav && t - lav.t > 3000) lav = null; }
  }
  addEventListener('error', e => avisa('erro', performance.now(), String(e.message).slice(0, 120))); addEventListener('unhandledrejection', e => avisa('erro', performance.now(), String(e.reason && e.reason.message || e.reason).slice(0, 120)));

  // ---------- painel
  const css = document.createElement('style'); css.textContent = `#depura{position:absolute;left:14px;bottom:14px;z-index:5;width:min(400px,calc(100% - 28px));background:var(--fundo);border:1px solid var(--linha);border-radius:var(--raio);padding:.7rem .85rem .8rem;font-size:.9rem}
#depura .alto{display:flex;gap:1rem;align-items:baseline}#depura h3{font:var(--peso-t) 1.15rem/1 var(--titulo);flex:1}#depura button{color:var(--calmo);transition:color .2s}#depura button:hover,#depura [aria-pressed=true]{color:var(--cor)}
#depura canvas{position:static;display:block;width:100%;height:56px;margin:.55rem 0 .35rem;touch-action:auto}#depura p{color:var(--calmo);font-variant-numeric:tabular-nums;min-height:1.3em}#depura ol{list-style:none;max-height:120px;overflow:auto;scrollbar-width:thin;margin-top:.35rem;border-top:1px solid var(--linha)}
#depura ol,#depura li{padding:0;margin-left:0}#depura li{padding:.22rem 0;display:flex;gap:.7rem}#depura li time{color:var(--calmo);min-width:4.2em}`; document.head.append(css);
  const cx = document.createElement('section'); cx.id = 'depura'; cx.innerHTML = '<div class="alto"><h3>Depurador</h3><button data-b="grava" aria-pressed="true">Gravando</button><button data-b="salva">Salvar</button><button data-b="fecha">Fechar</button></div><canvas width="800" height="112"></canvas><p></p><ol></ol>'; pc.append(cx); for (const n of ['pointerdown', 'wheel', 'dblclick']) cx.addEventListener(n, e => e.stopPropagation());
  const cg = cx.querySelector('canvas'), g = cg.getContext('2d'), p = cx.querySelector('p'), ol = cx.querySelector('ol'), hora = t => (t / 1000).toFixed(1).replace('.', ',') + ' s';
  function lista() { ol.replaceChildren(...AV.slice(-14).reverse().map(a => { const l = document.createElement('li'), h = document.createElement('time'); h.textContent = hora(a.t); l.append(h, a.txt); return l; })); if (!AV.length) ol.innerHTML = '<li>Nenhum defeito visto até agora.</li>'; }
  // barras: tempo de cada quadro; linha: contraste da imagem; faixa de baixo: em que vista estava
  function grafico() {
    const s = getComputedStyle(cx), cor = s.getPropertyValue('--cor'), li = s.getPropertyValue('--linha'), pe = s.getPropertyValue('--perigo'), ca = s.getPropertyValue('--calmo'), t1 = Q.length ? Q[Q.length - 1].t : 0, X = t => 800 - (t1 - t) / DURA * 800; g.clearRect(0, 0, 800, 112);
    for (const e of Q) { const h = Math.min(92, e.d * .9); g.fillStyle = e.d > 120 ? pe : e.d > 40 ? cor : li; g.fillRect(X(e.t) - 1, 98 - h, 2, h); g.fillStyle = e.v === 'mundo' ? li : e.i > .1 ? cor : ca; g.fillRect(X(e.t) - 1, 104, 2, 6); }
    g.strokeStyle = s.getPropertyValue('--texto'); g.lineWidth = 2; g.beginPath(); F.forEach((f, i) => g[i ? 'lineTo' : 'moveTo'](X(f.t), 96 - Math.min(90, f.con * 1.5))); g.stroke(); g.fillStyle = pe; for (const a of AV) if (t1 - a.t < DURA) g.fillRect(X(a.t) - 2, 0, 4, 10);
    const e = Q[Q.length - 1]; if (e) p.textContent = `${{ mundo: 'mundo', mesa: 'mesa do mundo', mapa: 'mapa' }[e.v]}, zoom ${e.z.toFixed(1).replace('.', ',')}, ${Math.round(e.i)} graus${e.espera ? ', esperando a maquete' : ''}${e.fila ? `, ${e.fila} quadras na fila` : ''}`;
  }
  // tira: até 48 fotos, mais juntas perto de cada defeito
  function folha() { const l = F.slice(), pesa = f => AV.some(a => f.t > a.t - 400 && f.t < a.t + 1400) ? 0 : 1; while (l.length > 48) { let k = -1, m = 1e9; for (let i = 1; i < l.length - 1; i++) { const v = (l[i + 1].t - l[i - 1].t) * (pesa(l[i]) ? 1 : 5); if (v < m) { m = v; k = i; } } l.splice(k, 1); }
    const n = 8, c = novo(n * (L + 6), Math.ceil(l.length / n) * (H + 20) + 40 + AV.slice(-14).length * 16), x = c.getContext('2d'); x.fillStyle = '#16130e'; x.fillRect(0, 0, c.width, c.height); x.font = '12px sans-serif'; l.forEach((f, i) => { const X = i % n * (L + 6), Y = Math.floor(i / n) * (H + 20), e = Q.reduce((a, b) => Math.abs(b.t - f.t) < Math.abs(a.t - f.t) ? b : a); x.drawImage(f.c, X, Y); x.fillStyle = '#efe4ca'; x.fillText(`${hora(f.t)}  z ${e.z.toFixed(1)}  ${Math.round(e.i)}°`, X + 3, Y + H + 14); }); let Y = Math.ceil(l.length / n) * (H + 20) + 16; x.fillText(`${A.mapa.cenario}, semente ${A.mapa.mundo ? A.mapa.mundo.semente : A.mapa.semente}, tela ${innerWidth} x ${innerHeight} x ${devicePixelRatio}`, 6, Y); AV.slice(-14).forEach(a => x.fillText(`${hora(a.t)}  ${a.txt}`, 6, Y += 16)); return c; }
  function salva() { const b = (n, bl) => { const a = document.createElement('a'); a.href = URL.createObjectURL(bl); a.download = n; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }; folha().toBlob(bl => b('depurador-mapas.png', bl)); }
  const grava = v => { ligado = v; const b = cx.querySelector('[data-b=grava]'); b.setAttribute('aria-pressed', v); b.textContent = v ? 'Gravando' : 'Parado'; ult = 0; };
  cx.querySelector('.alto').onclick = e => { const b = e.target.dataset.b; if (b === 'grava') grava(!ligado); if (b === 'salva') salva(); if (b === 'fecha') { cx.hidden = true; cx.style.display = 'none'; grava(false); } };
  let pinta = false, nq = 0; A.partes().push({ quadro(tudo) { if (tudo && ligado) { pinta = true; olha(performance.now(), true); } } });
  requestAnimationFrame(function gira(t) { requestAnimationFrame(gira); if (!ligado) return; if (!pinta && A.vista) olha(performance.now(), false); pinta = false; if (!(++nq % 6)) grafico(); });
  lista(); M.depura = { Q, F, AV, folha, salva, grava, abre() { cx.hidden = false; cx.style.display = ''; grava(true); }, limpa() { Q.length = F.length = AV.length = 0; lav = neb = null; ult = 0; lista(); } };
})(window.M);
