/* O pacote fechado .mundo: um arquivo binário, compacto e conferido, com tudo o que o mapa ou o mundo precisa. O desenho dele está em docs/FORMATO-MUNDO.md.
   Aqui só se empacota e desempacota: o que entra e o que sai é o mesmo objeto de M.empacota e M.empacotaMundo, então quem lê o .mapa lê o .mundo. */
(function (M) {
  'use strict';
  const MARCA = [0x89, 77, 85, 78, 68, 79, 13, 10], VERSAO = 1, TETO = 1 << 30, utf = new TextEncoder(), txt = new TextDecoder('utf-8', { fatal: true }); // 0x89 MUNDO CR LF: se um programa mexeu nas quebras de linha, a assinatura já acusa
  const erro = (t, tipo) => Object.assign(new Error(t), { pacote: tipo });
  let tab = null; const crc = (u8, c = 0) => { if (!tab) { tab = new Uint32Array(256); for (let i = 0; i < 256; i++) { let v = i; for (let k = 0; k < 8; k++) v = v & 1 ? v >>> 1 ^ 0xEDB88320 : v >>> 1; tab[i] = v >>> 0; } } c = ~c; for (let i = 0; i < u8.length; i++) c = tab[(c ^ u8[i]) & 255] ^ c >>> 8; return ~c >>> 0; };
  M.somaPacote = crc;
  const junta = l => { const u = new Uint8Array(l.reduce((s, q) => s + q.length, 0)); let p = 0; for (const q of l) { u.set(q, p); p += q.length; } return u; };
  // teto: um arquivo malfeito não pode inchar até derrubar a página
  async function passa(u8, F, modo, teto = TETO) { const r = new Blob([u8]).stream().pipeThrough(new F(modo)).getReader(), l = []; let n = 0; for (;;) { const { done, value } = await r.read(); if (done) break; n += value.length; if (n > teto) { r.cancel().catch(() => { }); throw erro('Esse arquivo está estragado.', 'soma'); } l.push(value); } return junta(l); }
  const b64 = async u8 => { let s = ''; for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode.apply(null, u8.subarray(i, i + 32768)); return btoa(s); };
  const de64 = s => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };

  /* As camadas do terreno moram no objeto como gzip em base64. No pacote elas saem do texto, são abertas e vão todas juntas numa seção só, comprimida uma vez.
     No lugar de cada uma fica '\0' + o número dela. Texto da pessoa que comece com '\0' ganha '\0s' na frente, para nunca se confundir. */
  async function separa(v, L) {
    if (typeof v === 'string') { if (v[0] === '\0') return '\0s' + v; if (v.length > 40 && v.startsWith('H4sI')) { let u = null; try { u = de64(v); if (await b64(u) !== v) u = null; else u = await passa(u, DecompressionStream, 'gzip'); } catch (e) { u = null; } if (u) { L.push(u); return '\0' + (L.length - 1); } } return v; }
    if (Array.isArray(v)) { const r = []; for (const q of v) r.push(q && typeof q === 'object' || typeof q === 'string' ? await separa(q, L) : q); return r; }
    if (v && typeof v === 'object') { const r = {}; for (const k in v) r[k] = await separa(v[k], L); return r; } return v;
  }
  async function religa(v, L, f = 0) {
    if (f > 60) throw erro('Esse arquivo está estragado.', 'soma');
    if (typeof v === 'string') { if (v[0] !== '\0') return v; if (v[1] === 's') return v.slice(2); const u = L[+v.slice(1)]; if (!u) throw erro('Esse arquivo está estragado.', 'soma'); return b64(await passa(u, CompressionStream, 'gzip')); }
    if (Array.isArray(v)) { for (let i = 0; i < v.length; i++) if (v[i] && typeof v[i] === 'object' || typeof v[i] === 'string') v[i] = await religa(v[i], L, f + 1); return v; }
    if (v && typeof v === 'object') for (const k of Object.keys(v)) v[k] = await religa(v[k], L, f + 1); return v;
  }

  /* o: { mapa: o objeto de M.empacota ou M.empacotaMundo, ficha: { nome, ... } que se lê sem abrir o resto, capa: bytes da imagem, prefs: gosto do mapa } */
  M.fazPacote = async function (o) {
    const L = [], corpo = await separa(o.mapa, L), S = []; const poe = async (nome, u8, aperta) => { const c = aperta ? await passa(u8, CompressionStream, 'deflate-raw') : u8; S.push(c.length < u8.length ? [nome, 1, c, u8.length] : [nome, 0, u8, u8.length]); };
    await poe('FICH', utf.encode(JSON.stringify(o.ficha || {}))); if (o.capa && o.capa.length) await poe('capa', o.capa); if (o.prefs) await poe('pref', utf.encode(JSON.stringify(o.prefs)));
    await poe('MAPA', utf.encode(JSON.stringify({ tam: L.map(u => u.length), mapa: corpo })), true); if (L.length) await poe('DADO', junta(L), true);
    const C = new Uint8Array(12 + S.length * 20 + 4), d = new DataView(C.buffer); C.set(MARCA); C[8] = VERSAO; C[9] = 1; d.setUint16(10, S.length, true); S.forEach(([nome, como, u8, cheio], i) => { const p = 12 + i * 20; C.set(utf.encode(nome), p); C[p + 4] = como; d.setUint32(p + 8, u8.length, true); d.setUint32(p + 12, cheio, true); d.setUint32(p + 16, crc(u8), true); }); d.setUint32(C.length - 4, crc(C.subarray(0, C.length - 4)), true);
    return junta([C, ...S.map(s => s[2])]);
  };
  M.ehPacote = u8 => u8.length > 11 && u8[0] === MARCA[0] && u8[1] === 77 && u8[2] === 85 && u8[3] === 78 && u8[4] === 68 && u8[5] === 79;
  // lê só o índice, a ficha e a capa: basta para mostrar o que há dentro antes de abrir
  M.espiaPacote = async function (u8) {
    if (!M.ehPacote(u8)) throw erro('Esse arquivo não é um mapa daqui.', 'outro'); if (MARCA.some((v, i) => u8[i] !== v)) throw erro('Esse arquivo está estragado.', 'soma'); const d = new DataView(u8.buffer, u8.byteOffset, u8.length);
    if (u8[9] > VERSAO) throw erro('Esse arquivo foi feito numa versão mais nova. Atualize a página para abrir.', 'futuro');
    const n = d.getUint16(10, true), fim = 12 + n * 20; if (!n || n > 64 || u8.length < fim + 4 || crc(u8.subarray(0, fim)) !== d.getUint32(fim, true)) throw erro('Esse arquivo está estragado.', 'soma');
    const S = {}; let p = fim + 4; for (let i = 0; i < n; i++) { const q = 12 + i * 20, nome = String.fromCharCode(u8[q], u8[q + 1], u8[q + 2], u8[q + 3]), t = d.getUint32(q + 8, true), cheio = d.getUint32(q + 12, true); if (p + t > u8.length) throw erro('Esse arquivo está incompleto.', 'soma'); if (cheio > TETO) throw erro('Esse arquivo está estragado.', 'soma'); S[nome] = { como: u8[q + 4], u8: u8.subarray(p, p + t), cheio, soma: d.getUint32(q + 16, true) }; p += t; }
    // seção que esta versão não conhece: em minúscula é enfeite e passa, em maiúscula faz falta
    for (const k in S) if (!['FICH', 'capa', 'pref', 'MAPA', 'DADO'].includes(k) && k[0] === k[0].toUpperCase()) throw erro('Esse arquivo foi feito numa versão mais nova. Atualize a página para abrir.', 'futuro');
    const abre = async k => { const s = S[k]; if (!s) return null; if (crc(s.u8) !== s.soma || s.como > 1) throw erro('Esse arquivo está estragado.', 'soma'); if (!s.como) return s.u8; let r; try { r = await passa(s.u8, DecompressionStream, 'deflate-raw', s.cheio); } catch (e) { throw e.pacote ? e : erro('Esse arquivo está estragado.', 'soma'); } if (r.length !== s.cheio) throw erro('Esse arquivo está estragado.', 'soma'); return r; };
    const json = async k => { const u = await abre(k); if (!u) return null; try { return JSON.parse(txt.decode(u)); } catch (e) { throw erro('Esse arquivo está estragado.', 'soma'); } };
    const leve = async f => { try { return await f(); } catch (e) { return null; } }; // capa e preferências estragadas não impedem de abrir o mapa
    return { versao: u8[8], tamanho: u8.length, ficha: await json('FICH') || {}, capa: await leve(() => abre('capa')), prefs: await leve(() => json('pref')), async abre() {
      const j = await json('MAPA'), D = await abre('DADO') || new Uint8Array(0); if (!j || !j.mapa || !Array.isArray(j.tam)) throw erro('Esse arquivo está estragado.', 'soma'); const L = []; let p = 0; for (const t of j.tam) { if (!(t >= 0) || p + t > D.length) throw erro('Esse arquivo está estragado.', 'soma'); L.push(D.subarray(p, p + t)); p += t; } return religa(j.mapa, L); } };
  };

  // ---------------------------------------------------------------- na tela: salvar, mostrar a capa antes de abrir, arrastar para a janela
  (M.partes = M.partes || []).push(app => {
    const { el, ico, E, $ } = app, palco = $('#palco'), mega = b => b < 1048576 ? Math.max(1, Math.round(b / 1024)) + ' KB' : (b / 1048576).toFixed(1).replace('.', ',') + ' MB', um = (n, a, b) => n === 1 ? '1 ' + a : n.toLocaleString('pt-BR') + ' ' + b;
    // o que há dentro, contado para a capa. Nada que diga quem fez, onde ou em que aparelho
    const ficha = j => { const mundo = j.formato === 'mundo-rpg', docs = mundo ? [j, ...(j.outros || [])] : [j, ...(j.andares || [])], conta = k => docs.reduce((s, d) => s + (Array.isArray(d[k]) ? d[k].length : 0), 0); return { nome: j.nome || '', cenario: j.cenario, tipo: mundo ? 'mundo' : j.tipo, fichas: conta('seres'), ...(mundo ? { planos: docs.length, quadras: conta('quadras') } : { larg: j.larg, alt: j.alt, andares: docs.length }) }; };
    const prefs = () => { const c = M.cfg(E), d = app.noMundo() && app.vista !== undefined; return { grade: E.grade, gradeForca: E.gradeForca, quadrado: c.quadrado, un: c.un, ...(d && M.rumo ? { favoritos: M.rumo.favs() } : {}) }; };
    // a capa é o que mais pesa num mapa pequeno: em WebP, onde o navegador souber fazer
    async function apertaCapa(u) { const im = new Image(); im.src = u; await im.decode(); const c = el('canvas', { width: im.width, height: im.height }); c.getContext('2d').drawImage(im, 0, 0); const b = await new Promise(k => c.toBlob(k, 'image/webp', .35)), v = de64(u.split(',')[1]); return b && b.size < v.length ? new Uint8Array(await b.arrayBuffer()) : v; }
    async function faz(muda) { let j = await app.empacota(); if (muda) j = muda(j); delete j.id; for (const o of j.outros || []) delete o.id; let capa = null; if (!(muda && j.veu && j.veu.on)) /* a capa mostraria o que a névoa cobre */ try { capa = await apertaCapa(app.miniMapa()); } catch (e) { /* sem capa também serve */ } return M.fazPacote({ mapa: j, ficha: ficha(j), capa, prefs: prefs() }); }
    M.pacoteDaqui = faz; const bt = $('#baixarPacote'); bt.onclick = async () => { bt.disabled = true; try { const u = await faz(); app.baixa(new Blob([u], { type: 'application/octet-stream' }), app.nomeArq() + '.mundo'); app.recado(`Arquivo salvo, ${mega(u.length)}.`); } catch (e) { console.error(e); app.recado('O arquivo não saiu. Tente de novo.'); } finally { bt.disabled = false; } };

    let carta = null; const fecha = () => { const c = carta; if (!c) return; carta = null; c.cx.classList.remove('on'); c.cx.inert = true; URL.revokeObjectURL(c.u); setTimeout(() => c.cx.remove(), 260); };
    const limpaPrefs = p => { if (!p || typeof p !== 'object') return; const n = (v, a, b, d) => Number.isFinite(+v) ? M.lim(+v, a, b) : d; E.grade = Math.round(n(p.grade, 0, 2, E.grade)); E.gradeForca = n(p.gradeForca, .08, .9, E.gradeForca); E.cfg = { ...M.cfg(E), quadrado: n(p.quadrado, .1, 100, 1.5), un: p.un === 'pés' ? 'pés' : 'm' }; app.lembra(); };
    async function abre(p) {
      try { const j = await p.abre(), m = await app.desempacota(j); await app.assume(m, { editado: true, enquadra: true }); limpaPrefs(p.prefs); if (app.noMundo() && M.rumo && p.prefs && Array.isArray(p.prefs.favoritos)) M.rumo.poeFavs(p.prefs.favoritos.slice(0, 60).filter(f => f && Number.isFinite(f.x) && Number.isFinite(f.y)).map(f => ({ n: String(f.n || '').slice(0, 60), x: f.x, y: f.y, k: f.k | 0, t: String(f.t || '').slice(0, 20) }))); app.montaClima(); app.pede(); app.recado('Mapa aberto.'); return true; }
      catch (e) { console.error(e); app.recado(e.pacote || /[.]$/.test(e.message) ? e.message : 'Esse arquivo está estragado.', undefined, undefined, 6000); return false; }
    }
    /* Devolve falso se o arquivo não é um pacote: aí quem chamou tenta o .mapa antigo. O mapa que estava aberto continua até a pessoa apertar Abrir. */
    M.abrePacote = async (f, jaAbre) => {
      const u8 = new Uint8Array(await f.arrayBuffer()); if (!M.ehPacote(u8)) return false; let p; try { p = await M.espiaPacote(u8); } catch (e) { app.recado(e.message, undefined, undefined, 6000); return true; } if (jaAbre) { await abre(p); return true; }
      fecha(); const q = p.ficha, T = M.TEMAS[q.cenario], fatos = [T ? T.nome : '', q.tipo === 'mundo' ? 'mundo inteiro' : q.larg ? `${q.larg | 0} por ${q.alt | 0} quadrados` : '', q.planos > 1 ? um(q.planos | 0, 'plano', 'planos') : '', q.andares > 1 ? um(q.andares | 0, 'andar', 'andares') : '', q.fichas ? um(q.fichas | 0, 'ficha', 'fichas') : '', mega(p.tamanho)].filter(Boolean).join(', '), u = p.capa ? URL.createObjectURL(new Blob([p.capa])) : '';
      const sim = el('button', { className: 'forte', textContent: 'Abrir', onclick: () => { fecha(); abre(p); } }), nao = el('button', { className: 'fraco', textContent: 'Agora não', onclick: fecha }), cx = el('div', { id: 'capaPacote', role: 'dialog' }, ...(u ? [el('img', { src: u, alt: '' })] : []), el('div', { className: 'dentro' }, el('h2', { textContent: String(q.nome || f.name.replace(/\.[^.]*$/, '') || 'Mapa').slice(0, 60) }), el('p', { className: 'nota', textContent: fatos }), el('div', { className: 'dupla' }, sim, nao))); cx.setAttribute('aria-label', 'Abrir este mapa?'); cx.onkeydown = e => { if (e.key === 'Escape') { e.stopPropagation(); fecha(); } }; palco.append(cx); carta = { cx, u }; cx.offsetWidth; cx.classList.add('on'); sim.focus({ preventScroll: true }); return true;
    };
    // arrastar um arquivo para a janela mostra onde soltar
    let n = 0; const alvo = el('div', { id: 'solta', innerHTML: `<span>${ico('guardar')}Solte para abrir</span>` }); palco.append(alvo); const temArq = e => e.dataTransfer && [...e.dataTransfer.types].includes('Files');
    addEventListener('dragenter', e => { if (temArq(e)) { n++; alvo.classList.add('on'); } }); addEventListener('dragleave', e => { if (temArq(e) && --n <= 0) { n = 0; alvo.classList.remove('on'); } }); addEventListener('drop', () => { n = 0; alvo.classList.remove('on'); });
    return { tecla(ev) { if (ev.key === 'Escape' && carta) { fecha(); return true; } return false; } };
  });
})(window.M);
