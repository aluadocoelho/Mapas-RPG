/* Prévia dos lugares do mundo: um retrato leve da cidade ou da vila, visto de cima, com as peças de verdade no lugar certo.
   Fica embaixo dos blocos da mesa. Enquanto eles não chegam, a pessoa já vê telhados, ruas, muralha e castelo. */
(function (M) {
  'use strict';
  const Q = M.POR_Q, C4 = M.POR_C, lim = M.lim, sua = M.sua, NOMES = ['nu', 'mato', 'terra', 'areia', 'pedra', 'estrada', 'piso', 'piso2', 'agua', 'raso', 'neve', 'deserto', 'selva', 'vulcao'];
  const tela = (l, a) => { const c = document.createElement('canvas'); c.width = l; c.height = a; return c; }, chato = (a, b, t) => { t = lim(t, 0, 1); a[0] += (b[0] - a[0]) * t; a[1] += (b[1] - a[1]) * t; a[2] += (b[2] - a[2]) * t; };

  // cor de cada chão e de um telhado debaixo da luz de agora, medida no próprio motor
  M.tintasDe = function (mo, pac, cenario, op) {
    const L = NOMES.length * 4 + 24, m = M.novoMapa({ cenario, tipo: 'aberto', semente: 'tintas', larg: L, alt: 12 }); m.clima = new Uint8Array(L * 12 * C4 * C4 * 4);
    for (let j = 0; j < m.a; j++) for (let i = 0; i < NOMES.length * 4 * Q; i++) { const k = i / Q / 4 | 0, o = (j * m.l + i) * 4; if (k === 1) m.chaoA[o] = 200; else if (k > 1 && k < 5) m.chaoA[o + k - 1] = 255; else if (k > 4 && k < 8) m.chaoB[o + k - 5] = 255; else if (k === 8 || k === 9) m.chaoB[o + 3] = k === 8 ? 255 : 150; }
    for (let j = 0; j < 12 * C4; j++) for (let i = 10 * 4 * C4; i < 14 * 4 * C4; i++) m.clima[(j * L * C4 + i) * 4 + (i / C4 / 4 | 0) - 10] = 255;
    const casa = (pac.fam.casa || pac.fam.cabana || pac.fam.predio || pac.fam.sobrado || [])[0], mata = pac.lista.filter(f => f.grupo === 'natureza' && !f.chato && Math.min(f.lx, f.ly) > 1.5 && Math.max(f.lx, f.ly) < 7 && M.MATA[cenario][f.familia]).sort((a, b) => M.MATA[cenario][b.familia] - M.MATA[cenario][a.familia])[0];
    [casa, mata].forEach((f, i) => { if (f) m.pecas.push({ p: f.id, x: L - 18 + i * 12, y: 6, g: 0, e: 1, f: false }); });
    mo.mapa(m, false, true); const z = 6, r = mo.retrato({ x: 0, y: 0, z, l: L * z, a: 12 * z }, { ...op, grade: 0, beira: 0, veu: null }), media = (b, l, x0, y0, x1, y1) => { const s = [0, 0, 0]; let n = 0; for (let y = y0 | 0; y < y1; y++) for (let x = x0 | 0; x < x1; x++) { const o = (y * l + x) * 4; if (b[o + 3] < 200) continue; n++; for (let c = 0; c < 3; c++) s[c] += b[o + c]; } return n ? s.map(v => v / n) : [128, 128, 128]; }, T = {};
    NOMES.forEach((n, i) => { T[n] = media(r.b, r.l, (i * 4 + 1) * z, 3 * z, (i * 4 + 3) * z, 9 * z); });
    const luzDe = (f, X) => { if (!f) return [1, 1, 1]; const n = 24, c = tela(n, n), g = c.getContext('2d', { willReadFrequently: true }), k = pac.fino.k, a = [0, 0, 0], b = [0, 0, 0]; g.translate(n / 2, n / 2); g.scale(z / pac.d, z / pac.d); g.drawImage(pac.fino.i, f.x * k, f.y * k, f.w * k, f.h * k, -f.w / 2, -f.h / 2, f.w, f.h); const d = g.getImageData(0, 0, n, n).data; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 4, q = ((6 * z - n / 2 + y) * r.l + X * z - n / 2 + x) * 4; if (d[o + 3] < 230) continue; for (let i = 0; i < 3; i++) { a[i] += d[o + i]; b[i] += r.b[q + i]; } } return a.map((v, i) => lim(b[i] / Math.max(v, 1), .04, 1.5)); };
    T.luz = luzDe(casa, L - 18); T.mata = luzDe(mata, L - 6);
    return T;
  };

  // domínios sombrios: a cor do chão e da água deles, na luz que o chão comum mediu
  const sombrio = (T, m) => T.so || (T.so = M.SOMBRA_ORD.map(id => { const K = M.CLIMAS[id], n = M.hex(M.TEMAS[m.cenario].mat[0].c[1]).map(v => v * 255), l = v => M.hex(v).map((x, i) => x * 255 * lim(T.nu[i] / Math.max(n[i], 20), .1, 1.4) * K.luz[i]); return { chao: l(K.mat[0].c[1]), mato: l(K.mat[1].c[1]), agua: M.hex(K.agua[1]).map(v => v * (id === 'lava' ? 255 : 170)) }; }));
  // chão de um mapa do editor num ponto, com as cores medidas
  function chaoDe(T, m, x, y, s) {
    const i = lim(x * Q | 0, 0, m.l - 1), j = lim(y * Q | 0, 0, m.a - 1), o = (j * m.l + i) * 4, A = m.chaoA, B = m.chaoB; s[0] = T.nu[0]; s[1] = T.nu[1]; s[2] = T.nu[2]; chato(s, T.mato, A[o] / 200);
    if (m.clima) { const k = ((y * C4 | 0) * m.larg * C4 + (x * C4 | 0)) * 4; for (let c = 0; c < 4; c++) if (m.clima[k + c]) chato(s, T[NOMES[10 + c]], m.clima[k + c] / 255); }
    let so = null, q = 0; if (m.sombra) { const k = ((y * C4 | 0) * m.larg * C4 + (x * C4 | 0)) * 2; q = m.sombra[k + 1] / 255; if (q > .02) { so = sombrio(T, m)[m.sombra[k]]; chato(s, so.chao, q); chato(s, so.mato, q * A[o] / 200); } }
    chato(s, T.terra, A[o + 1] / 255); chato(s, T.areia, A[o + 2] / 255); chato(s, T.pedra, A[o + 3] / 255); chato(s, T.estrada, B[o] / 255); chato(s, T.piso, B[o + 1] / 255); chato(s, T.piso2, B[o + 2] / 255); const w = B[o + 3] / 255; if (w > .3) { chato(s, T.raso, sua(.38, .5, w)); chato(s, T.agua, sua(.52, .85, w)); if (so) chato(s, so.agua, q * sua(.45, .6, w)); return; }
    const a = lim(i - 5, 0, m.l - 1), b = lim(i + 5, 0, m.l - 1), c = lim(j - 5, 0, m.a - 1), d = lim(j + 5, 0, m.a - 1), h = m.altura, l = lim(1 + ((h[j * m.l + b] - h[j * m.l + a]) * .5 + (h[d * m.l + i] - h[c * m.l + i]) * .62) * .42, .5, 1.4); s[0] *= l; s[1] *= l; s[2] *= l;
  }

  /* o: { T: tintas, pac, z: pixels por quadrado, vive() } e a planta da cidade grande (c) ou o mapa da vila (m).
     Devolve { im, x, y, l }: canto e lado em quadrados, contados do centro do lugar. Trabalha em fatias curtas. */
  M.previaDe = async function ({ T, pac, z, vive, c, m }) {
    let t0 = performance.now(); const folga = async () => { if (performance.now() - t0 < 6) return true; await M.folga(); t0 = performance.now(); return vive(); };
    const cid = c && c.cid, R = c ? Math.min(c.B, c.raio + (cid ? c.fora : 24)) : 32, L = 2 * R, n = Math.round(L * z), im = tela(n, n), g = im.getContext('2d'), s = [0, 0, 0], pal = c && c.pal, faixa = 24, cl = c && c.claro || 1, via = c && (T[c.calca] || T.pedra), calcada = via && (cl > 1 ? via.map(v => v * 1.22) : via), luzC = cl > 1 ? T.luz.map(v => v * cl) : T.luz;
    for (let y0 = 0; y0 < n; y0 += faixa) {
      const h = Math.min(faixa, n - y0), d = g.createImageData(n, h), b = d.data;
      for (let j = 0; j < h; j++) for (let i = 0; i < n; i++) {
        const x = (i + .5) / z - R, y = (y0 + j + .5) / z - R, o = (j * n + i) * 4; let a = 1;
        if (c && c.cor) { a = c.cor(T, chato, x, y, s); if (a <= 0) continue; }
        else if (m) { chaoDe(T, m, x + R, y + R, s); }
        else {
          const mu = c.borda ? c.borda(x, y) : c.muro(x, y); a = sua(-.8, .6, mu); if (cid && a < 1 && mu > -c.fora) a = Math.max(a, sua(.5, -.3, c.quintal(x, y))); if (c.mar && a > 0) a *= sua(-.9, .2, c.mar(x, y)); if (a <= 0) continue; const ag = c.agua(x, y), px = pal ? x - pal.X : 0, py = pal ? y - pal.Y : 0;
          if (pal && px > pal.x0 && px < pal.x1 && py > pal.y0 && py < pal.y1) chaoDe(T, pal.m, px, py, s);
          else { const r = c.rua(x, y), v = Math.sin(x * 1.7 + Math.sin(y * 1.3) * 1.4) * Math.sin(y * 1.9 + x * .4) * .5 + .5; s[0] = T.nu[0]; s[1] = T.nu[1]; s[2] = T.nu[2]; if (cid) { const fo = mu < 0, po = fo ? 1 : lim(c.pobreza(x, y), 0, 1); chato(s, T.mato, .5 * v); chato(s, T.terra, fo ? .8 : .12 + v * .3 + po * .4); if (!fo) { chato(s, calcada, sua(.3, -.25, r) * (c.asfalto ? .94 : c.pedra(x, y))); if (c.asfalto && r < -.4 && !c.praca(x, y)) chato(s, T[c.asfalto] || T.pedra, sua(-.6, -1, r)); if (c.canteiro && c.canteiro(x, y)) chato(s, T.mato, .85); } if (cl > 1) { s[0] *= cl; s[1] *= cl; s[2] *= cl; } } else { chato(s, T.terra, .35 + v * .4); chato(s, T[c.calca] || T.pedra, sua(.3, -.25, r) * .94); } if (ag < .6) { chato(s, T.raso, sua(.6, -.1, ag)); chato(s, T.agua, sua(0, -1.1, ag)); } }
        }
        const gr = 1 + (((i * 73856093 ^ (y0 + j) * 19349663) >>> 7 & 31) - 15.5) * .0035; b[o] = s[0] * gr; b[o + 1] = s[1] * gr; b[o + 2] = s[2] * gr; b[o + 3] = a * 255;
      }
      g.putImageData(d, 0, y0); if (!await folga()) return null;
    }
    // o terreno especial pode pôr o que fica por baixo dele (o vazio entre as ilhas) e, no fim, o que passa por cima
    const TE = c && c.terreno && M.TERRENOS[c.terreno], pTE = async hora => { if (TE && TE.previa) await TE.previa(g, { c, z, R, n, hora }); return !TE || !TE.previa || folga(); }; if (!await pTE('antes')) return null;
    // castelo de longe é o castelo fechado (js/castelo-fora.js): o que está debaixo dele não aparece
    const cast = M.fora ? M.fora.daPrevia(c, m, z, T.luz) : [], naoTapa = (x, y, f) => !cast.some(o => M.fora.dentro(o, x, y, f)); if (cast.length && !await folga()) return null;
    // peças numa folha só, para a sombra e a luz caírem em tudo de uma vez. Na vila o mato vem antes, com a luz dele
    const k = pac.fino.k, dx = m ? 0 : R, temTer = !!(c && c.terreno || m && m.terrenos && m.terrenos.length), alto = p => (pac.por[p.p].altura || 0) * (temTer ? p.e : 1) + (temTer && p.z || 0), porAlto = (a, b) => (pac.por[b.p].chato ? 1 : 0) - (pac.por[a.p].chato ? 1 : 0) || alto(a) - alto(b), todas = (m || c).pecas.filter(p => pac.por[p.p] && naoTapa(p.x, p.y, 0)), verde = p => pac.por[p.p].grupo === 'natureza'; let u = 0;
    const folha = async (lista, luz, muros) => {
      const cv = tela(n, n), q = cv.getContext('2d'); for (const p of lista.sort(porAlto)) { const f = pac.por[p.p], X = (p.x + dx) * z, Y = (p.y + dx) * z, e = z * p.e / pac.d, r = Math.max(f.w, f.h) * e; if (r < 2.2 || X < -r || Y < -r || X > n + r || Y > n + r) continue; const co = Math.cos(p.g) * e, se = Math.sin(p.g) * e, v = p.f ? -1 : 1; const F = f.mega ? pac.miudoM : pac.fino; if (!F) continue; q.setTransform(co * v, se * v, -se, co, X, Y); q.drawImage(F.i, f.x * F.k, f.y * F.k, f.w * F.k, f.h * F.k, -f.w / 2, -f.h / 2, f.w, f.h); if (!(++u & 63) && !await folga()) return false; }
      q.setTransform(z, 0, 0, z, 0, 0); q.lineCap = 'round'; for (const [l, cor] of [[.62, '#3b342c'], [.4, '#8b8174']]) { q.lineWidth = l; q.strokeStyle = cor; q.beginPath(); for (const w of muros) { q.moveTo(w.x1 + dx, w.y1 + dx); q.lineTo(w.x2 + dx, w.y2 + dx); } q.stroke(); } q.setTransform(1, 0, 0, 1, 0, 0);
      const mx = Math.max(...luz, 1), t = tela(n, n), w = t.getContext('2d'); w.drawImage(cv, 0, 0); w.globalCompositeOperation = 'multiply'; w.fillStyle = 'rgb(' + luz.map(v => Math.round(v / mx * 255)) + ')'; w.fillRect(0, 0, n, n); w.globalCompositeOperation = 'destination-in'; w.drawImage(cv, 0, 0); if (mx > 1.02) { const x = q; x.globalCompositeOperation = 'copy'; x.drawImage(t, 0, 0); w.globalCompositeOperation = 'lighter'; w.globalAlpha = mx - 1; w.drawImage(cv, 0, 0); } if (!await folga()) return false;
      g.shadowColor = 'rgba(12,9,14,.5)'; g.shadowBlur = z * .3; g.shadowOffsetX = z * .45; g.shadowOffsetY = z * .55; g.drawImage(t, 0, 0); g.shadowColor = 'transparent'; cv.width = t.width = 1; return folga();
    };
    if (m && !await folha(todas.filter(verde), T.mata, [])) return null; if (!await folha(m ? todas.filter(p => !verde(p)) : todas, luzC, cast.length ? (m || c).paredes.filter(w => naoTapa((w.x1 + w.x2) / 2, (w.y1 + w.y2) / 2, .22)) : (m || c).paredes)) return null;
    for (const o of cast) { g.shadowColor = 'rgba(12,9,14,.55)'; g.shadowBlur = z * .8; g.shadowOffsetX = z * 1.6; g.shadowOffsetY = z * 1.8; g.drawImage(o.im, (o.p.x + dx) * z - o.lado / 2, (o.p.y + dx) * z - o.lado / 2, o.lado, o.lado); g.shadowColor = 'transparent'; g.shadowBlur = g.shadowOffsetX = g.shadowOffsetY = 0; }
    if (!await pTE('depois')) return null;
    if (m) { g.globalCompositeOperation = 'destination-in'; const f = 9 * z; for (const [x, y] of [[1, 0], [0, 1]]) { const gr = g.createLinearGradient(0, 0, x * n, y * n); for (let i = 0; i <= 6; i++) { const v = sua(0, 1, i / 6); gr.addColorStop(i / 6 * f / n, 'rgba(0,0,0,' + v + ')'); gr.addColorStop(1 - i / 6 * f / n, 'rgba(0,0,0,' + v + ')'); } g.fillStyle = gr; g.fillRect(0, 0, n, n); } } // a vila some aos poucos no mato em volta
    return { im, x: -R, y: -R, l: L };
  };
})(window.M);
