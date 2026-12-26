/* Exportar: imagem leve (WebP), imagem sem perda (PNG) e cena em movimento (vídeo WebM).
   O peso aparece antes de baixar: três amostras do mapa são pintadas e comprimidas no tamanho escolhido. */
(function (M) {
  'use strict';
  const MB = b => b < 9.5e5 ? `${Math.max(1, Math.round(b / 1000))} KB` : `${(b / 1e6).toFixed(b < 9.95e6 ? 1 : 0).replace('.', ',')} MB`; M.pesoTexto = MB;
  const blob = (c, t, q) => new Promise((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('memoria')), t, q)), folha = (l, a) => { const c = document.createElement('canvas'); c.width = l; c.height = a; return c; };
  // o Safari não grava WebP: lá a imagem leve sai em JPEG
  const leve = folha(2, 2).toDataURL('image/webp').startsWith('data:image/webp') ? ['image/webp', '.webp', 'WebP', 16383] : ['image/jpeg', '.jpg', 'JPEG', 16384];

  // ---------------------------------------------------------------- arquivo WebM: só o que um vídeo sem som precisa
  M.webm = function (quadros, l, a, codec, dura) {
    const num = v => { const b = []; do { b.unshift(v % 256); v = Math.floor(v / 256); } while (v); return b; }, tam = n => { let k = 1; while (n >= 2 ** (7 * k) - 1) k++; const b = []; for (let i = 0, v = n; i < k; i++) { b.unshift(v % 256); v = Math.floor(v / 256); } b[0] |= 128 >> (k - 1); return b; };
    const enc = new TextEncoder(), junta = p => { let n = 0; for (const q of p) n += q.length; const u = new Uint8Array(n); let i = 0; for (const q of p) { u.set(q, i); i += q.length; } return u; }, el = (id, ...c) => { const d = junta(c.map(q => typeof q === 'number' ? num(q) : typeof q === 'string' ? enc.encode(q) : q)); return junta([num(id), tam(d.length), d]); };
    const f64 = v => { const d = new DataView(new ArrayBuffer(8)); d.setFloat64(0, v); return new Uint8Array(d.buffer); }, info = el(0x1549A966, el(0x2AD7B1, 1e6), el(0x4489, f64(dura)), el(0x4D80, 'mapas'), el(0x5741, 'mapas')), faixa = el(0x1654AE6B, el(0xAE, el(0xD7, 1), el(0x73C5, 1), el(0x9C, 0), el(0x86, codec), el(0x83, 1), el(0xE0, el(0xB0, l), el(0xBA, a))));
    // cada grupo começa num quadro inteiro; o índice no fim deixa pular pelo vídeo
    const grupos = []; for (const q of quadros) { const g = grupos[grupos.length - 1]; if (!g || q.chave || q.t - g.t > 30000) grupos.push({ t: q.t, q: [q] }); else g.q.push(q); }
    const corpo = grupos.map(g => el(0x1F43B675, el(0xE7, g.t), ...g.q.map(q => { const t = q.t - g.t; return el(0xA3, new Uint8Array([129, t >> 8, t & 255, q.chave ? 128 : 0]), q.b); }))); let p = info.length + faixa.length; const guia = el(0x1C53BB6B, ...grupos.map((g, i) => { const c = el(0xBB, el(0xB3, g.t), el(0xB7, el(0xF7, 1), el(0xF1, p))); p += corpo[i].length; return c; }));
    const cab = el(0x1A45DFA3, el(0x4286, 1), el(0x42F7, 1), el(0x42F2, 4), el(0x42F3, 8), el(0x4282, 'webm'), el(0x4287, 4), el(0x4285, 2)), fim = p + guia.length; return new Blob([cab, new Uint8Array(num(0x18538067)), new Uint8Array(tam(fim)), info, faixa, ...corpo, guia], { type: 'video/webm' });
  };
  // o primeiro formato de vídeo que este navegador sabe gravar neste tamanho
  M.gravador = async function (l, a, taxa, fps) { if (typeof VideoEncoder === 'undefined') return null; for (const [codec, nome] of [['vp09.00.51.08', 'V_VP9'], ['vp8', 'V_VP8']]) { const c = { codec, width: l, height: a, bitrate: taxa, framerate: fps, latencyMode: 'quality' }; try { if ((await VideoEncoder.isConfigSupported(c)).supported) return { c, nome }; } catch (e) { } } return null; };

  // ---------------------------------------------------------------- a tela Guardar
  M.Exporta = function (app, { baixa, nomeArq, recorte, nomes, chama }) {
    const { $, E, V, Vi, mo, area, radio, el } = app, eu = {}, SEG = 6, FUNDE = 1, FPS = 24; let vez = 0, tempo = 0; const longe = () => app.vista === 'mundo', solta = () => longe() || Vi.on() || Vi.inclina();
    const temVideo = () => typeof VideoEncoder !== 'undefined' && !longe(), forma = () => E.sai === 'video' && temVideo() ? 'video' : E.sai === 'png' ? 'png' : 'leve', tipo = f => f === 'png' ? ['image/png', undefined, '.png'] : [leve[0], .9, leve[1]];
    // o que muda de um quadro para o outro: água, chuva e névoa
    const temMovimento = () => { const m = app.mapa; if (m.luz.chuva > 0 || m.luz.nevoa > .02 || m.terrenos && m.terrenos.some(t => M.TERRENOS[t.id].mexe)) return true; for (let i = 3; i < m.chaoB.length; i += 4 * 7) if (m.chaoB[i] > 40) return true; return false; };
    const teto = f => f === 'video' ? 8.3e6 : app.toque ? 16.7e6 : 1.2e8, lado = f => f === 'video' ? 4096 : f === 'leve' ? leve[3] : 16384;
    const quadro = () => { const re = recorte(), m = app.mapa; return re || { x: 0, y: 0, l: m.larg, a: m.alt }; }, par = v => Math.max(2, Math.round(v / 2) * 2);
    // tamanho final em pixels
    const medida = f => { if (solta()) { const r = area(), d = app.dpr(), [L, A] = longe() ? [app.Mu.E.L, app.Mu.E.A] : [r.width * d, r.height * d], k = E.vezes || 2, e = Math.min(k, Math.sqrt(teto(f) / (L * A)), lado(f) / Math.max(L, A)); return [L * e, A * e].map(f === 'video' ? par : Math.round); } const q = quadro(); return [q.l * E.px, q.a * E.px].map(f === 'video' ? par : Math.round); };

    // suave: quem chama só acha que algo mudou. Medir o peso redesenha o planeta, e o planeta avisa que mudou: sem esta conferência a conta nunca acabava
    let vista = '';
    eu.monta = suave => {
      const c = longe() ? app.Mu.E : V, v = [longe(), solta(), c.x, c.y, c.z, c.L, c.A, innerWidth, innerHeight].join(); if (suave && v === vista) return; vista = v;
      if (!app.mapa) return; const f = forma(); $('#exportar span').textContent = f === 'video' ? 'Gravar vídeo' : f === 'png' ? 'Baixar PNG' : 'Baixar ' + leve[2];
      radio($('#formatos'), [['leve', 'Leve', 'Imagem ' + leve[2]], ['png', 'Sem perda', 'Imagem PNG'], ...(temVideo() ? [['video', 'Vídeo', 'Vídeo WebM, com a água, a chuva e a névoa se mexendo']] : [])], f, v => { E.sai = v; app.lembra(); eu.monta(); });
      if (solta()) { E.vezes = E.vezes || 2; radio($('#qualidades'), [[1, 'Como está'], [2, 'Dobro'], [3, 'Triplo']], E.vezes, v => { E.vezes = v; texto(); }); }
      else { const q = quadro(), cabe = p => q.l * p * q.a * p <= teto(f) && Math.max(q.l, q.a) * p <= lado(f); let ops = [[30, 'Mínima'], [50, 'Simples'], [70, 'Boa'], [100, 'Ótima'], [140, 'Máxima']].filter(o => cabe(o[0])); if (ops.length > 4 || (ops.length > 1 && f !== 'video')) ops.shift(); if (!ops.length) { const p = Math.max(4, Math.floor(Math.min(Math.sqrt(teto(f) / q.l / q.a), lado(f) / Math.max(q.l, q.a)))); ops = [[p, 'A maior que cabe']]; } if (!ops.some(o => o[0] === E.px)) E.px = (ops.filter(o => o[0] <= 70).pop() || ops[0])[0]; radio($('#qualidades'), ops, E.px, v => { E.px = v; app.lembra(); texto(); }); }
      texto();
    };
    function texto() {
      const f = forma(), [l, a] = medida(f), re = recorte(), diz = peso => { $('#qualTxt').textContent = `${longe() ? 'Sai a vista que está na tela, ' : solta() ? 'Sai a vista inclinada que está na tela, ' : re ? 'Sai a área que está na tela, ' : ''}${l} x ${a} pixels${solta() ? '' : `, ${E.px} por quadrado`}. ${peso || 'Calculando o peso.'}${f === 'video' ? ` São ${SEG} segundos que se repetem sem emenda.${temMovimento() ? '' : ' Neste mapa nada se mexe: ponha chuva ou névoa no Clima.'}` : ''}`; };
      diz(); const minha = ++vez; clearTimeout(tempo); if (f === 'video') { diz(`Uns ${MB(taxa(l, a) * SEG / 8 * 1.15)}.`); return; }
      tempo = setTimeout(async () => { for (let i = 0; i < 60 && (!app.pronto || app.gesto || (longe() && !app.Mu.parado)); i++) await new Promise(r => setTimeout(r, 250)); if (minha !== vez || E.aba !== 'guardar' || !app.pronto) return; try { const p = await estima(f, l, a); if (minha === vez) diz(`Uns ${MB(p)}.`); } catch (e) { console.warn(e); if (minha === vez) diz(' '); } }, mo.nivel > 1 ? 900 : 260);
    }
    const taxa = (l, a) => Math.round(M.lim(l * a * FPS * .085, 1.5e6, 22e6));
    // pinta pedaços pequenos do tamanho final e vê quanto ocupam
    async function estima(f, l, a) {
      const [t, q] = tipo(f); if (solta()) { const c = folha(Math.min(l, 1400), Math.round(a * Math.min(l, 1400) / l)), g = c.getContext('2d'); if (longe()) g.drawImage(await app.Mu.foto(1), 0, 0, c.width, c.height); else { app.desenha(); g.drawImage($('#tela'), 0, 0, c.width, c.height); } return (await blob(c, t, q)).size * Math.pow(l * a / c.width / c.height, longe() ? 1.2 : f === 'png' ? .95 : .72); }
      const Q = quadro(), n = Math.max(2, Math.round(420 / E.px)), w = Math.min(n, Q.l), h = Math.min(n, Q.a); let s = 0, k = 0; for (const [u, v] of [[.5, .5], [.18, .24], [.82, .76], [.24, .8]].slice(0, mo.nivel > 1 ? 2 : 4)) { const c = await mo.exporta(E.px, app.opcoes(), null, { x: Q.x + Math.floor((Q.l - w) * u), y: Q.y + Math.floor((Q.a - h) * v), l: w, a: h }); s += (await blob(c, t, q)).size; k += c.width * c.height; } app.pede(); return s / k * l * a;
    }

    // com a névoa do mestre, sai o que os jogadores veem
    const veu = () => !longe() && app.veu && app.veu.sai, opc = () => ({ ...app.opcoes(), ...(veu() ? app.veu.ops(1) : { veu: 0 }) });
    // fichas, pontos e nomes, por cima do que o motor pintou
    async function porCima(g, L, Q) {
      if (nomes()) { try { await document.fonts.load(M.fonteNomes(app.mapa.cenario)); } catch (e) { } }
      if (veu()) { const e = Vi.on() ? L / area().width : 1, p = L / Q.l, X = x => (x - Q.x) * p, Y = y => (y - Q.y) * p; g.setTransform(e, 0, 0, e, 0, 0); app.veu.paraJogadores(g, Vi.on() ? { T: Vi.regua(), z: V.z, k: e, tomba: true } : { T: (x, y) => [X(x), Y(y)], z: p, k: 1, tomba: false }, g => Vi.on() ? Vi.nomes(g) : M.escreveNomes(g, app.mapa, X, Y, p)); g.setTransform(1, 0, 0, 1, 0, 0); return; }
      if (Vi.on()) { const e = L / area().width; if (nomes()) Vi.nomes(g, e); g.setTransform(e, 0, 0, e, 0, 0); chama('desenha', g, { T: Vi.regua(), z: V.z, k: e, tomba: true, foto: true }); g.setTransform(1, 0, 0, 1, 0, 0); return; }
      const p = L / Q.l, X = x => (x - Q.x) * p, Y = y => (y - Q.y) * p; if (nomes()) M.escreveNomes(g, app.mapa, X, Y, p); chama('desenha', g, { T: (x, y) => [X(x), Y(y)], z: p, k: 1, tomba: false, foto: true });
    }
    eu.imagem = async f => {
      const [t, q, fim] = tipo(f), [l, a] = medida(f); let c; if (longe()) { c = await app.Mu.foto(l / app.Mu.E.L); } else { const Q = quadro(); c = Vi.on() ? await Vi.foto(opc(), l, a, app.avanca) : await mo.exporta(E.px, opc(), app.avanca, Q); await porCima(c.getContext('2d'), c.width, Q); }
      const b = await blob(c, t, q); M.ultimaExportacao = { l: c.width, a: c.height, bytes: b.size, tipo: b.type }; return [b, fim];
    };
    /* O vídeo se repete sem emenda: o primeiro segundo se funde com o que viria depois do último. A tela do mapa vira a mesa de pintura. */
    eu.video = async () => {
      const [l, a] = medida('video'), cfg = await M.gravador(l, a, taxa(l, a), FPS); if (!cfg) throw new Error('video'); const tela = $('#tela'), Q = quadro(), n = SEG * FPS, nf = FUNDE * FPS, c = folha(l, a), g = c.getContext('2d', { alpha: false }), cima = folha(l, a), quadros = []; let erro = null; await porCima(cima.getContext('2d'), l, Q);
      const enc = new VideoEncoder({ output: q => { const b = new Uint8Array(q.byteLength); q.copyTo(b); quadros.push({ t: Math.round(q.timestamp / 1000), chave: q.type === 'key', b }); }, error: e => { erro = e; } }); enc.configure(cfg.c); const l0 = tela.width, a0 = tela.height, op = opc(), sombra = mo.fantasma; app.parado = true; mo.fantasma = null; mo.sujaPecas(); if (mo.termina) mo.termina(); tela.width = l; tela.height = a;
      const pinta = t => { const o = { ...op, tempo: 40 + t, beira: 0, papel: 0, nitido: 1, pincel: null }; if (Vi.on()) Vi.desenha(l / area().width, o); else mo.quadro({ x: Q.x, y: Q.y, z: l / Q.l, l, a }, o); g.drawImage(tela, 0, 0); };
      try { for (let i = 0; i < n; i++) { const t = i / FPS; g.globalAlpha = 1; if (i < nf) { pinta(SEG + t); g.globalAlpha = (i + .5) / nf; } pinta(t); g.globalAlpha = 1; g.drawImage(cima, 0, 0); const q = new VideoFrame(c, { timestamp: Math.round(i * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); enc.encode(q, { keyFrame: i % 72 === 0 }); q.close(); if (erro) throw erro; app.avanca((i + 1) / n * .95); while (enc.encodeQueueSize > 3) await new Promise(r => setTimeout(r, 8)); await new Promise(r => setTimeout(r)); } await enc.flush(); } finally { try { enc.close(); } catch (e) { } tela.width = l0; tela.height = a0; mo.fantasma = sombra; mo.sujaPecas(); app.parado = false; app.pede(); }
      if (erro) throw erro; const b = M.webm(quadros, l, a, cfg.nome, SEG * 1000); M.ultimaExportacao = { l, a, bytes: b.size, tipo: b.type, quadros: quadros.length }; return [b, '.webm'];
    };
    $('#exportar').onclick = async () => {
      if (app.ocupado || !app.mapa) return; const f = forma(); app.ocupado = true; vez++; clearTimeout(tempo); app.solta(); app.espera(f === 'video' ? 'Gravando a cena em movimento' : 'Pintando a imagem final', true); await new Promise(r => setTimeout(r, 60));
      try { const [b, fim] = f === 'video' ? await eu.video() : await eu.imagem(f); baixa(b, nomeArq() + fim); app.recado(`${f === 'video' ? 'Vídeo pronto' : 'Imagem pronta'}, com ${MB(b.size)}.`); } catch (e) { console.error(e); app.recado(f === 'video' ? 'Este navegador não conseguiu gravar o vídeo nesse tamanho. Tente um menor.' : 'Faltou memória para essa qualidade. Tente uma menor.'); }
      app.espera(null); app.ocupado = false; app.pede(); eu.monta();
    };
    return eu;
  };
})(window.M);
