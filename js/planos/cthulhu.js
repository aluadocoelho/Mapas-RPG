/* Planos de Cthulhu: os lugares do Mito a que se chega pelas setas ao lado do globo.
   O horror aqui é de escala, geometria e luz errada. Cada plano tem uma forma de terra que nenhum outro tem.

   Só dados e funções puras; o gancho mora em js/planos.js e js/genese.js. `forma.molda` viaja como texto até o trabalhador,
   então não pode usar nada de fora: o que cada mundo sorteia uma vez só fica em u.guarda.
   `ceu.tela` e `ceu.frente` pintam num canvas 2D o que fica atrás e na frente do globo. */
(function (M) {
  'use strict';
  M.PLANOS = M.PLANOS || {};

  // ---------- céu: pincéis que os planos dividem. Cores sempre com seis dígitos
  const TA = Math.PI * 2;
  const brilho = (g, x, y, r, c, a) => { const d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, c); d.addColorStop(1, c + '00'); g.globalAlpha = a; g.fillStyle = d; g.fillRect(x - r, y - r, r * 2, r * 2); g.globalAlpha = 1; };
  const pontos = (g, L, A, s, n, c, t) => { g.fillStyle = c; for (let i = 0; i < n; i++) { const v = s(); g.globalAlpha = .25 + .75 * v; g.beginPath(); g.arc(s() * L, s() * A, t * (.35 + v * v), 0, TA); g.fill(); } g.globalAlpha = 1; };
  // disco com a sombra comendo um lado: serve de lua, de sol morto e de mundo vizinho
  const disco = (g, x, y, r, claro, escuro, ang, corte) => { const X = x + Math.cos(ang) * r * corte, Y = y + Math.sin(ang) * r * corte, d = g.createRadialGradient(X, Y, r * .45, X, Y, r * 1.55); d.addColorStop(0, claro); d.addColorStop(1, escuro); g.fillStyle = d; g.beginPath(); g.arc(x, y, r, 0, TA); g.fill(); };

  // ---------- materiais da mesa, no formato de js/temas.js: tipo do desenho, quatro cores e quatro medidas
  const G = (c, p) => ({ t: 0, c, p }), T = (c, p) => ({ t: 1, c, p }), A = (c, p) => ({ t: 2, c, p }), P = (c, p) => ({ t: 3, c, p }), L = (c, p) => ({ t: 4, c, p }), R = (c, p) => ({ t: 7, c, p }), N = (c, p) => ({ t: 8, c, p }), C = (c, p) => ({ t: 9, c, p });

  M.PLANOS.cthulhu = [
    { id: 'base', nome: 'O Mundo Desperto', frase: 'Costa fria, 1920. Todo mundo aqui dorme mal, e ninguém comenta.' },

    // ------------------------------------------------------------------------------------------------ Terra dos Sonhos
    { id: 'sonhos', nome: 'Terra dos Sonhos', frase: 'Setenta degraus para baixo do sono. Os gatos sabem o caminho de volta; você, não.',
      vida: { ar: 'Doce, com cheiro de papoula.', gravidade: 'A que você lembrar.', lei: 'Quem morre aqui acorda. Quem acorda não volta pelo mesmo degrau.' },
      mora: 'Mercadores de turbante alto, gatos que votam e um povo pálido que nunca olha para a lua.',
      cor: { campo: '#c9a24e', campo2: '#e0bf6c', mata: '#6d4a86', selva: '#573a74', rocha: '#8a6f9c', rocha2: '#cdb6d6', areia: '#f3d9b0', neve: '#fff1f4', papel: '#e3bd7c', mar1: '#f0a58f', mar2: '#b45f86', mar3: '#4b2d66', tinta: '#341a42', divisa: '#8c3a63', polo: '#c77d86', rio: '#c2698a', via: '#f2dca8' },
      tons: ['#d8a648', '#b98ab0', '#e2b765', '#a77c9e', '#cf8f5e', '#c9a9c0'], fio: ['rgba(60,24,70,.45)', '#d98aa0', 'rgba(70,40,40,.4)', '#f6e2b4', '#a85680', '#ecd3a0'],
      // redemoinhos: a costa se enrola como fumaça, e no meio de cada um sobe uma montanha sozinha
      forma: { vulcoes: 0, gente: 1, rios: 1, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let V = u.guarda.sonhos; if (!V) { V = u.guarda.sonhos = []; for (let i = 0; i < 7; i++) { const z = -.75 + 1.5 * (i + .5) / 7, a = i * 2.39996 + n3(i + .4, sem % 97 + .3, 2.7) * 1.6, c = Math.sqrt(1 - z * z); V.push([c * Math.cos(a), c * Math.sin(a), z, (i & 1 ? -1 : 1) * (3.6 + 1.2 * n3(i + .7, 5.1, sem % 89 + .6)), .42 + .1 * (i % 3)]); } }
        let pico = 0; const x0 = x, y0 = y, z0 = z;
        for (const v of V) { const d = x0 * v[0] + y0 * v[1] + z0 * v[2], r = Math.acos(d < -1 ? -1 : d > 1 ? 1 : d), f = Math.exp(-r * r / v[4] / v[4] * 1.6) - .002; if (f <= 0) continue; const a = v[3] * f, c = Math.cos(a), s = Math.sin(a), p = (x * v[0] + y * v[1] + z * v[2]) * (1 - c), nx = x * c + (v[1] * z - v[2] * y) * s + v[0] * p, ny = y * c + (v[2] * x - v[0] * z) * s + v[1] * p, nz = z * c + (v[0] * y - v[1] * x) * s + v[2] * p; x = nx; y = ny; z = nz; pico = Math.max(pico, sua(.1, .012, r)); }
        const L = n3(x * 1.9 + 4.2, y * 1.9 + 1.7, z * 1.9 + 9.1) * .62 + n3(x * 4.3, y * 4.3 + 8.8, z * 4.3) * .16 + n3(x * 9 + 3, y * 9, z * 9) * .06 + .02, g = 1 - Math.abs(n3(x * 3.4 + 20, y * 3.4, z * 3.4)) * 3.2;
        B[0] = Math.max(L * (L > 0 ? 1.7 : 3.4), pico * .3 - .04); B[1] = Math.max(pico, sua(.35, 1, g) * sua(.05, .2, L) * .75); B[2] = .5; B[3] = .5 + n3(x * 2.6, y * 2.6 + 31, z * 2.6) * .6;
      },
        // as montanhas dos deuses furam o contorno do mundo
        casca: function (x, y, z, u) { const { n3, sua, sem } = u; let V = u.guarda.sonhos; if (!V) { V = u.guarda.sonhos = []; for (let i = 0; i < 7; i++) { const z = -.75 + 1.5 * (i + .5) / 7, a = i * 2.39996 + n3(i + .4, sem % 97 + .3, 2.7) * 1.6, c = Math.sqrt(1 - z * z); V.push([c * Math.cos(a), c * Math.sin(a), z, (i & 1 ? -1 : 1) * (3.6 + 1.2 * n3(i + .7, 5.1, sem % 89 + .6)), .42 + .1 * (i % 3)]); } } let h = 0; for (const v of V) { const d = x * v[0] + y * v[1] + z * v[2]; if (d > .97) h = Math.max(h, sua(.2, .02, Math.acos(Math.min(1, d)))); } return 1 + .15 * h * h; } },
      foco: function (u) { const z = -.75 + 1.5 * 4.5 / 7; return [4 * 2.39996 + u.n3(4.4, u.sem % 97 + .3, 2.7) * 1.6 - .35, Math.asin(z) - .12]; },
      letra: { papel: 'rgba(255,236,214,.86)', tinta: '#341a42', cont: '#5a2350', mar: '#fff0e2', ponto: '#fff0dc', forte: '#b03a6c', bar: '#e8b04c' },
      // o mar é feito de véus: faixas largas que acompanham os redemoinhos, sem grão
      pele: function (a, o, u) {
        if (o.L > 0) return; const q = u.n3(o.x * 1.5 + 3, o.y * 1.5, o.z * 1.5 + 7), r = u.n3(o.x * 2.6, o.y * 2.6 + 5, o.z * 2.6), v = .5 + .5 * Math.sin((q * 2.1 + r * .8 + o.z * .9) * 11), f = u.sua(-.35, .35, q + r * .4), c = o.zoom < 4 ? 0 : Math.exp(-Math.pow((o.d + 6) / 2.4, 2)) * .5, e = u.sua(.3, 1, v) * .6; // nada aqui usa a profundidade: ela traz grão fino
        const m = (i, x, y, w, k) => { let n = x + (y - x) * f; n += (w - n) * e; n += (k - n) * c; a[i] = n; }; m(0, 226, 122, 246, 255); m(1, 134, 66, 176, 226); m(2, 142, 116, 160, 206);
      },
      ceu: { fundo: '#2a1747', halo: '#ff9db0', estrelas: .4, luz: [-.55, .35, .75], sombra: .62,
        tela: function (g, L, A, cx, cy, R, s) {
          const d = g.createLinearGradient(0, 0, 0, A); d.addColorStop(0, '#1d1140'); d.addColorStop(.55, '#4d2560'); d.addColorStop(1, '#a34d6b'); g.fillStyle = d; g.fillRect(0, 0, L, A); pontos(g, L, A * .8, s, 260, '#ffe7b0', R * .006);
          const x = cx + R * 1.18, y = cy - R * .62, r = R * .62; brilho(g, x, y, r * 1.9, '#ffd9a8', .35); disco(g, x, y, r, '#fbe3bd', '#8a4a78', 2.6, .5); g.fillStyle = '#d9a98c'; g.globalAlpha = .4; for (let i = 0; i < 9; i++) { const a = s() * TA, q = s() * r * .7; g.beginPath(); g.ellipse(x + Math.cos(a) * q, y + Math.sin(a) * q, r * (.05 + s() * .1), r * (.03 + s() * .07), a, 0, TA); g.fill(); } g.globalAlpha = 1;
          for (let i = 0; i < 7; i++) { const w = L * (.3 + s() * .4), Y = A * (.62 + s() * .36), X = s() * L; g.fillStyle = i % 2 ? '#d9778a' : '#6f3673'; g.globalAlpha = .2; g.beginPath(); g.ellipse(X, Y, w, R * (.03 + s() * .05), 0, 0, TA); g.fill(); } g.globalAlpha = 1;
        } },
      luz: { hora: 18.4, nevoa: .12 },
      som: [[['Ce', 'Tha', 'Ul', 'Ila', 'Ny', 'So', 'Ooth', 'Mna', 'Ky', 'Zar'], ['leth', 'ran', 'nar', 'rion', 'thra', 'nil', 'véa', 'mir', 'dath', 'lúra']], [['Porta ', 'Pátio ', 'Torre ', 'Cais ', 'Fonte ', 'Degrau '], ['do Sétimo Sono', 'de Jaspe', 'das Papoulas', 'dos Gatos', 'de Ônix', 'do Azul Perdido', 'da Vela Branca', 'da Meia-Lua']]],
      gov: ['Domínio ', 'Jardins ', 'Vigília ', 'Coroa '], bar: 'Casa de Chá ', bares: ['do Gato Eleitor', 'da Papoula', 'do Último Bocejo', 'da Escada', 'do Travesseiro de Pedra', 'da Lua Baixa', 'do Mercador Mudo', 'da Porta de Marfim', 'do Meio-Sono', 'da Vela Azul'],
      terras: ['Seis Reinos', 'Planalto Gelado', 'Terra das Papoulas', 'Costa de Jaspe', 'Bosque Encantado', 'Ilhas do Bocejo', 'Terra Quase Lembrada', 'Degraus', 'Vigília'], mares: ['Mar Cerenário', 'Mar do Adormecer', 'Mar de Coral Morno', 'Estreito do Suspiro', 'Mar Meridional', 'Mar das Galés Negras', 'Golfo do Travesseiro', 'Mar Alto', 'Mar que Acorda'],
      mesa: { clima: '', troca: { carro: '', poste: 'cogumelo_luz', lapide: 'cristal' }, chao: 'seara', matas: { arvore_torta: 3, cogumelo_luz: 2, arbusto: 2.4, cristal: .3, folhagem: 1 }, tema: { peca: { cor: ['#5c3f78', '#f8d8cc'], forca: .6 }, neve: 2.6, mat: { 0: G(['#96702c', '#c49a45', '#e8c871', '#c98fb0'], [1.3, .8, .04, .9]), 1: G(['#432a5e', '#6b4788', '#9a72b4', '#f0c070'], [1.2, .9, .08, .9]), 2: T(['#6b3f3c', '#9c6550', '#cf9670', '#e6c0a0'], [.5, .5, 0, 0]), 3: A(['#d8a88a', '#f0cfaa', '#ffe8cc', '#c08a88'], [.12, 0, .7, 0]), 4: P(['#8c7690', '#b6a0b4', '#dccbd4', '#54405c'], [11, .05, .16, 0]), 5: T(['#b08a5c', '#d8b884', '#f2dcae', '#fff0d0'], [.6, .15, 0, 0]), 8: R(['#4e3a62', '#8a7098', '#cbb2cc', '#e8a890'], [.5, 0, 0, 0]), 9: N(['#dcb8d0', '#fbe4ea', '#ffffff', '#ffffff'], [.9, 0, 0, 0]) }, agua: ['#f2b09a', '#b8648a', '#4b2d66'], espuma: '#ffe9d2', nevoaCor: '#e7b7b4', sol: ['#ffd29a', 2.5], ceu: ['#a986c8', .85], lua: ['#e8b6d8', 1], ondas: .7, arte: { tinta: '#341a42', sombra: '#3b1f5c', brilho: '#ffe0a8', sat: 1.08 } } },
      especial: 'redemoinhos' },

    // ------------------------------------------------------------------------------------------------ cidade submersa
    { id: 'submersa', nome: 'O Oceano de R’lyeh', frase: 'Um oceano sem outra margem e uma cidade que não fecha os ângulos. Ele ainda dorme.',
      vida: { ar: 'Água. Respira-se mesmo assim, e é melhor não pensar nisso.', gravidade: 'Puxa para o lado da pedra maior.', lei: 'Nenhuma rua volta ao lugar de onde saiu.' },
      mora: 'O povo fundo nas ruas de baixo, sinos que tocam sozinhos e o dono da casa, que está dormindo.',
      cor: { campo: '#9db884', campo2: '#c6d3a0', mata: '#2f5a48', selva: '#244a40', rocha: '#4a5a52', rocha2: '#9db39a', areia: '#b9c79a', neve: '#dcebcf', papel: '#8fae84', mar1: '#3f9c82', mar2: '#11504f', mar3: '#041c26', tinta: '#02110f', divisa: '#c8e07a', polo: '#06242c', rio: '#2c8a78', via: '#c3cf9e' },
      tons: ['#86a06e', '#6e9478', '#9aad7a', '#5f8a74'], fio: ['rgba(2,20,18,.6)', '#3a9a84', 'rgba(4,20,18,.5)', '#b7c792', '#1f6e66', '#9fb083'],
      // uma cidade em cacos de lado reto, com canais entre eles, e o mar em ondas paradas em volta
      forma: { vulcoes: 0, gente: .2, rios: false, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let K = u.guarda.submersa; if (!K) {
          const la = .16 + .12 * n3(sem % 71 + .3, .4, .8), lo = -.6 + n3(.2, sem % 67 + .4, .9); K = u.guarda.submersa = { c: [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)], e: [-Math.sin(lo), Math.cos(lo), 0], n: [-Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la)],
            h: (a, b, c) => { let v = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(c + sem | 0, 1274126177) | 0; v = Math.imul(v ^ v >>> 13, 1274126177); return ((v ^ v >>> 16) >>> 0) / 4294967296; } };
        }
        const { c, e, n, h } = K, w = x * c[0] + y * c[1] + z * c[2], r = Math.acos(w < -1 ? -1 : w > 1 ? 1 : w), u0 = x * e[0] + y * e[1], v0 = x * n[0] + y * n[1] + z * n[2], q = r / (Math.hypot(u0, v0) || 1e-9), s = u0 * q, t = v0 * q;
        let L = -.17 + .1 * Math.cos(r * 34) * Math.exp(-r * .9) - .08 * sua(.6, 2.6, r) + .05 * n3(x * 3, y * 3, z * 3), S = 0;
        if (r < .95) { // cacos: o polígono de cada ponto sorteado, esticado numa direção que não combina com nada
          const a = s * 6.2 + t * 2.1, b = t * 8.4 - s * 1.3, I = Math.floor(a), J = Math.floor(b); let d1 = 9, d2 = 9, mi = 0, mj = 0, m1 = 0, m2 = 0; for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const X = I + i + .1 + .8 * h(I + i, J + j, 1), Y = J + j + .1 + .8 * h(I + i, J + j, 2), d = Math.hypot(X - a, Y - b); if (d < d1) { d2 = d1; d1 = d; mi = I + i; mj = J + j; m1 = X; m2 = Y; } else if (d < d2) d2 = d; }
          const rc = Math.hypot(m1 / 6.2, m2 / 8.4), bo = d2 - d1 - .1 - rc * .22; if (h(mi, mj, 3) < 1.5 - rc * 2.2) { L = Math.max(L, bo * (bo > 0 ? .3 : 1.7)); const al = h(mi, mj, 4); S = sua(.05, .12, bo) * (al > .5 ? .35 + al * .65 * sua(.7, .1, rc) : .1); }
          const tr = sua(.075, .045, Math.max(Math.abs(s * .8 + t * .5), Math.abs(t * .9 - s * .35))); if (tr > 0) { L = Math.max(L, tr * .2); S = Math.max(S, tr); }
        }
        B[0] = L; B[1] = S; B[2] = .45; B[3] = .42 + .5 * n3(x * 5, y * 5 + 9, z * 5);
      },
        casca: function (x, y, z, u) { const { n3, sua, sem } = u, la = .16 + .12 * n3(sem % 71 + .3, .4, .8), lo = -.6 + n3(.2, sem % 67 + .4, .9), d = x * Math.cos(la) * Math.cos(lo) + y * Math.cos(la) * Math.sin(lo) + z * Math.sin(la), r = Math.acos(d > 1 ? 1 : d < -1 ? -1 : d); return 1 + .05 * sua(.55, .1, r) + .1 * sua(.11, .04, r); } },
      foco: function (u) { return [-.6 + u.n3(.2, u.sem % 67 + .4, .9) + .22, .16 + .12 * u.n3(u.sem % 71 + .3, .4, .8) + .1]; },
      letra: { papel: 'rgba(3,26,30,.8)', tinta: '#e4f6d6', cont: '#d8f0b0', mar: '#8fe0c0', ponto: '#0a3034', forte: '#d8ea6a', bar: '#6fd0a8' },
      ceu: { fundo: '#03171d', halo: '#4fd6a8', estrelas: 0, luz: [.05, .8, .6], sombra: .72,
        tela: function (g, L, A, cx, cy, R, s) {
          const d = g.createLinearGradient(0, 0, 0, A); d.addColorStop(0, '#1c6a62'); d.addColorStop(.35, '#0a3a40'); d.addColorStop(1, '#010a10'); g.fillStyle = d; g.fillRect(0, 0, L, A);
          g.globalCompositeOperation = 'lighter'; for (let i = 0; i < 13; i++) { const x = cx + (s() - .5) * L * 1.1, w = R * (.05 + s() * .22), t = (x - cx) * .55, h = A * (.6 + s() * .5), k = g.createLinearGradient(0, 0, 0, h); k.addColorStop(0, '#8ff0c8'); k.addColorStop(1, '#8ff0c800'); g.fillStyle = k; g.globalAlpha = .05 + s() * .09; g.beginPath(); g.moveTo(x - w * .4, 0); g.lineTo(x + w * .4, 0); g.lineTo(x + t + w, h); g.lineTo(x + t - w, h); g.fill(); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; pontos(g, L, A, s, 150, '#a9e8c8', R * .004);
          // a silhueta que está atrás do mundo e é maior do que ele
          g.fillStyle = '#010b10'; g.globalAlpha = .55; for (let i = 0; i < 9; i++) { const lado = i % 2 ? 1 : -1, b = R * (.1 + s() * .12); let x = cx + lado * R * (.9 + s() * 1.5), y = A + 10; const p = [[x, y]]; for (let k = 1; k <= 22; k++) { x += lado * Math.sin(k * .33 + i * 1.7) * R * .045; y -= A * (.03 + .012 * (i % 3)); p.push([x, y]); } g.beginPath(); p.forEach((q, k) => g[k ? 'lineTo' : 'moveTo'](q[0] - b * (1 - k / 22), q[1])); p.slice().reverse().forEach((q, k) => g.lineTo(q[0] + b * k / 22, q[1])); g.fill(); } g.globalAlpha = 1;
        },
        // os cacos são pequenos demais para o nome de país aparecer de longe: os bairros maiores vão presos ao globo
        preso: function (g, o) {
          const W = 262144, postos = []; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.font = `600 ${15 * o.u}px "IM Fell English SC",Georgia,serif`;
          for (const l of o.lugares) {
            if (l.k > 0 || postos.length > 3) continue; const q = o.poe(l.x / W * 2 * Math.PI - Math.PI, Math.atan(Math.sinh(Math.PI * (1 - 2 * l.y / W))), 1.05); if (q[2] < .35 || postos.some(p => Math.abs(p[1] - q[1]) < 30 * o.u)) continue; postos.push(q);
            const e = q[0] > o.x ? 1 : -1, x = o.x + e * Math.max(Math.abs(q[0] - o.x) + 24 * o.u, o.r * .74); g.textAlign = e > 0 ? 'left' : 'right'; g.strokeStyle = '#d8ea6a'; g.lineWidth = 1.2 * o.u; g.beginPath(); g.arc(q[0], q[1], 3 * o.u, 0, 7); g.moveTo(q[0] + e * 3 * o.u, q[1]); g.lineTo(x - e * 5 * o.u, q[1]); g.stroke(); g.strokeStyle = 'rgba(2,20,24,.85)'; g.lineWidth = 4 * o.u; g.strokeText(l.n, x, q[1]); g.fillStyle = '#e9f7cf'; g.fillText(l.n, x, q[1]);
          }
        } },
      luz: { hora: 13, nevoa: .34 },
      som: [[['R’', 'Y’', 'Cth', 'Glu', 'Vhu', 'Nhg', 'Ph’', 'Hyd'], ['leth', 'anth', 'oggua', 'yhar', 'ulth', 'nagl', 'oth', 'lyei']], [['Rua ', 'Porta ', 'Sino ', 'Ângulo ', 'Escada ', 'Laje '], ['que Dobra', 'sem Lado', 'de Viés', 'do Afogado', 'do Peso', 'Verde', 'que Desce Subindo', 'sem Fim']]],
      gov: ['Bairro ', 'Arco ', 'Fossa '], bar: 'Sino ', bares: ['de Baixo', 'Rachado', 'da Bolha', 'do Afogado', 'que Responde', 'Lento', 'do Fundo', 'das Seis Badaladas', 'Surdo', 'da Maré Parada'],
      terras: ['A Cidade', 'Caco do Norte', 'Laje Errada', 'Os Degraus', 'Arrabalde Afogado', 'Quarto Lado', 'O Que Sobrou', 'Pilar', 'Fundo Raso'], mares: ['Oceano sem Outra Margem', 'Mar do Sono Dele', 'Fossa Quieta', 'Mar em Pé', 'Oceano Repetido', 'Mar dos Sinos', 'Água Antiga', 'Mar Pesado', 'O Mesmo Oceano'],
      mesa: { clima: '', troca: { carro: '', barco: '', redes: '', poste: 'cristal', lapide: 'monolito', poco: 'olho' }, chao: 'limo', matas: { monolito: 1, folhagem: 3, junco: 2, tentaculo: .5, cristal: .4, ovos: .3 }, tema: { peca: { cor: ['#0c2c28', '#86b99c'], forca: .4 }, neve: 2.2, mat: { 0: G(['#47604a', '#7c966c', '#aebf8c', '#3fae8c'], [.9, .6, .03, .5]), 1: G(['#0e3a34', '#1f5e4c', '#46906a', '#9fe0a0'], [1.3, 1, .1, .9]), 2: T(['#1a2c28', '#34504a', '#5c7a6a', '#8aa890'], [.5, .6, 0, 0]), 3: A(['#8a9a74', '#b3c096', '#d6deba', '#5f7a64'], [.16, 0, .6, 0]), 4: P(['#3e5a50', '#648474', '#93ae96', '#12241f'], [7, .04, .2, 0]), 5: P(['#4a6656', '#78967e', '#a8bf9f', '#17302a'], [6, .03, .24, 0]), 8: R(['#16302c', '#3f6256', '#7c9c84', '#2f8f74'], [.8, .1, 0, 0]), 9: R(['#38544a', '#789480', '#c2d4ae', '#66b890'], [.7, .1, 0, 0]) }, agua: ['#1c6a5e', '#083634', '#010b10'], espuma: '#c8f0cc', nevoaCor: '#2f7f74', sol: ['#c8f4dc', 2.2], ceu: ['#5a9a90', .8], lua: ['#8fdcc4', 1], ondas: 1.8, arte: { tinta: '#02110f', sombra: '#02282c', brilho: '#c8ffd8', sat: .95, molhado: .8 } } },
      especial: 'cacos' },

    // ------------------------------------------------------------------------------------------------ borda do sistema
    { id: 'borda', nome: 'Yuggoth', frase: 'O sol daqui é só mais uma estrela. As pontes foram feitas para rios de piche, e não por mãos.',
      vida: { ar: 'Quase nenhum. O frio chega antes da falta dele.', gravidade: 'Leve.', lei: 'Ninguém tira nada dos cilindros sem pedir ao que está dentro.' },
      mora: 'Fungos alados que compram mentes e pagam bem, mineiros sem rosto e vozes guardadas em cilindros.',
      cor: { campo: '#a79fd0', campo2: '#d2cdf0', mata: '#c04a8e', selva: '#8e2f70', rocha: '#4d4670', rocha2: '#a59fd0', areia: '#6d6592', neve: '#e4e2fb', papel: '#a9a2cc', mar1: '#2a1f38', mar2: '#120c1c', mar3: '#040208', tinta: '#07040f', divisa: '#ff6fb4', polo: '#aaa3cf', rio: '#0c0814', via: '#d6d0ee' },
      tons: ['#9a91bf', '#847bab', '#aaa3cf', '#786f9f'], fio: ['rgba(6,3,14,.6)', '#1b1328', 'rgba(20,14,40,.5)', '#cfc8ea', '#0a0612', '#a79fca'],
      // placas de gelo com gretas de piche entre elas: fendas grandes, e fendas menores dentro das placas
      forma: { vulcoes: 0, gente: .55, rios: false, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let greta = u.guarda.borda; if (!greta) {
          const h = (a, b, c) => { let v = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(c, 2147483647) + sem | 0; v = Math.imul(v ^ v >>> 13, 1274126177); return ((v ^ v >>> 16) >>> 0) / 4294967296; }, o = [0, 0];
          greta = u.guarda.borda = (x, y, z, k) => { const I = Math.floor(x), J = Math.floor(y), K = Math.floor(z); let a = 9, b = 9, ia = 0; for (let c = -1; c <= 1; c++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const p = I + i, q = J + j, r = K + c, d = Math.hypot(p + h(p, q, r * 4 + k) - x, q + h(p, q, r * 4 + k + 1) - y, r + h(p, q, r * 4 + k + 2) - z); if (d < a) { b = a; a = d; ia = h(p, q, r * 4 + k + 3); } else if (d < b) b = d; } o[0] = b - a; o[1] = ia; return o; };
        }
        const wx = x + .1 * n3(x * 3 + 9, y * 3, z * 3), wy = y + .1 * n3(x * 3, y * 3 + 9, z * 3), wz = z + .1 * n3(x * 3, y * 3, z * 3 + 9); let q = greta(wx * 2.1 + 40, wy * 2.1 + 40, wz * 2.1 + 40, 0); const g0 = q[0], g1 = q[1]; q = greta(wx * 5.6 + 80, wy * 5.6 + 80, wz * 5.6 + 80, 11); const f0 = q[0], f1 = q[1];
        const larga = .05 + .07 * (n3(x * 1.7, y * 1.7 + 6, z * 1.7) + .5), L = Math.min((g0 - larga) * .5, (f0 - .035 - .05 * sua(.1, .5, n3(x * 2 + 60, y * 2, z * 2))) * .55), beira = sua(.02, .06, L) * sua(.2, .08, L);
        B[0] = Math.max(-.3, L * 1.1); B[1] = beira * (.35 + .6 * g1) + sua(.62, .95, f1) * sua(.06, .16, L) * .9; B[2] = .42; B[3] = .4 + .55 * n3(x * 4.4 + 17, y * 4.4, z * 4.4) + (f1 - .5) * .3;
      },
        // cada placa parou numa altura
        casca: function (x, y, z, u) { const h = (a, b, c) => { let v = Math.imul(a, 374761393) + Math.imul(b, 668265263) + Math.imul(c, 2147483647) + u.sem | 0; v = Math.imul(v ^ v >>> 13, 1274126177); return ((v ^ v >>> 16) >>> 0) / 4294967296; }; x = x * 2.1 + 40; y = y * 2.1 + 40; z = z * 2.1 + 40; const I = Math.floor(x), J = Math.floor(y), K = Math.floor(z); let a = 9, b = 9, ia = 0; for (let c = -1; c <= 1; c++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const p = I + i, q = J + j, r = K + c, d = Math.hypot(p + h(p, q, r * 4) - x, q + h(p, q, r * 4 + 1) - y, r + h(p, q, r * 4 + 2) - z); if (d < a) { b = a; a = d; ia = h(p, q, r * 4 + 3); } else if (d < b) b = d; } return .985 + .075 * (ia - .35) * u.sua(.02, .16, b - a); } },
      foco: [-.5, .25],
      letra: { papel: 'rgba(10,5,24,.82)', tinta: '#ece8ff', cont: '#ffb8dc', mar: '#9d8fd6', ponto: '#140c28', forte: '#ff5fae', bar: '#a79cff' },
      ceu: { fundo: '#020108', halo: '#8a6cff', estrelas: 1, luz: [-.82, .3, .48], sombra: .94,
        tela: function (g, L, A, cx, cy, R, s) {
          g.fillStyle = '#020108'; g.fillRect(0, 0, L, A); g.save(); g.translate(cx, cy); g.rotate(-.5); for (let i = 0; i < 26; i++) brilho(g, (s() - .5) * L * 1.3, (s() - .5) * R * .5, R * (.3 + s() * .5), i % 3 ? '#2b1c55' : '#5a2350', .22); g.restore(); pontos(g, L, A, s, 900, '#d9d4ff', R * .0042); pontos(g, L, A, s, 40, '#ffffff', R * .009);
          const x = cx - R * 1.45, y = cy - R * .5; brilho(g, x, y, R * .3, '#fff2d0', .5); g.fillStyle = '#fffaf0'; g.beginPath(); g.arc(x, y, R * .014, 0, TA); g.fill(); g.strokeStyle = '#fff2d0'; g.lineWidth = R * .003; g.globalAlpha = .6; g.beginPath(); g.moveTo(x - R * .14, y); g.lineTo(x + R * .14, y); g.moveTo(x, y - R * .14); g.lineTo(x, y + R * .14); g.stroke(); g.globalAlpha = 1;
          disco(g, cx + R * 1.3, cy + R * .55, R * .24, '#6f6796', '#020108', 3.3, .75);
        } },
      luz: { hora: 23, nevoa: .04 },
      som: [[['Yug', 'Xa', 'Zhr', 'Ngr', 'Thok', 'Ilq', 'Vuu', 'Kza'], ['goth', 'ith', 'onth', 'kôr', 'tzim', 'azz', 'ril', 'xun']], [['Mina ', 'Ponte ', 'Torre ', 'Jardim ', 'Poço '], ['de Piche', 'sem Janela', 'do Nono Frio', 'dos Cilindros', 'da Voz Guardada', 'de Metal Vivo', 'do Sol Pequeno', 'sem Luz']]],
      gov: ['Colônia ', 'Enxame ', 'Escavação '], bar: 'Câmara ', bares: ['de Zumbido', 'Sem Ar', 'do Cilindro Nove', 'de Espera', 'do Visitante', 'Morna', 'da Troca', 'do Silêncio Alugado', 'Funda', 'do Último Terráqueo'],
      terras: ['Placa de Nith', 'Placa Muda', 'Gelo Violeta', 'Placa do Enxame', 'Jardim de Fungo', 'Placa Alta', 'Noite de Dentro', 'Placa Partida', 'Beira do Sistema'], mares: ['Rio de Piche', 'Greta Mãe', 'Fenda sem Eco', 'Piche Lento', 'Greta do Zumbido', 'Canal Negro', 'Fenda Alada', 'Piche Velho', 'Última Greta'],
      mesa: { clima: '', troca: { carro: '', barco: '', redes: '', poste: 'cristal', lapide: 'estalagmite', poco: 'circulo' }, chao: 'gelo violeta', matas: { cogumelo_luz: 4, cristal: 2, gelo: 1.4, estalagmite: 1.4, monolito: .15 }, tema: { peca: { cor: ['#1c1634', '#8a82bc'], forca: .6 }, neve: 1.8, mat: { 0: N(['#7a72a4', '#a49cd0', '#cfc9f0', '#ffffff'], [.8, 0, 0, 0]), 1: G(['#54184a', '#94307c', '#d85aa4', '#ffb0dc'], [1.1, .9, .1, .9]), 2: T(['#2c2546', '#4c4470', '#756ca0', '#a49ccc'], [.6, .6, 0, 0]), 3: C(['#3a3258', '#5f5688', '#8e86b8', '#1a142c'], [16, .3, 0, 0]), 4: P(['#474070', '#6a6296', '#9890c4', '#1a1430'], [8, .04, .2, 0]), 5: T(['#8a84b0', '#b6b0d8', '#dedaf4', '#f4f2ff'], [.5, .2, 0, 0]), 8: R(['#1c1634', '#443c6c', '#8078b4', '#b04a94'], [.6, 0, 0, 0]), 9: N(['#a49cdc', '#d2cdf8', '#ffffff', '#ffffff'], [1.1, 0, 0, 0]) }, agua: ['#7a68b0', '#140d20', '#030206'], espuma: '#5a4a78', nevoaCor: '#3a2f66', sol: ['#e4e0ff', 1.5], ceu: ['#8d86bc', .75], lua: ['#d6d0ff', 1.45], ondas: .25, arte: { tinta: '#07040f', sombra: '#0a0628', brilho: '#e0d8ff', sat: 1.05, molhado: .6 } } },
      especial: 'placas' },

    // ------------------------------------------------------------------------------------------------ cidade à beira do lago
    { id: 'carcosa', nome: 'Carcosa', frase: 'O céu é claro e as estrelas são negras. Da outra margem do lago, alguém já está de máscara.',
      vida: { ar: 'Parado, de teatro fechado.', gravidade: 'Igual à de casa.', lei: 'Ninguém tira a máscara. Nem quem não usa uma.' },
      mora: 'Uma corte em farrapos que ensaia sempre a mesma peça, músicos sem público e um rei que ninguém convidou.',
      cor: { campo: '#d9bb62', campo2: '#eed990', mata: '#a5792f', selva: '#8a6327', rocha: '#8d7440', rocha2: '#f0e2b0', areia: '#f5ecc8', neve: '#fffbe6', papel: '#ecd68c', mar1: '#4c4636', mar2: '#1b1a1c', mar3: '#060609', tinta: '#1d1508', divisa: '#7a2f1c', polo: '#d9bb62', rio: '#2a2620', via: '#fff4cc' },
      tons: ['#e0c063', '#d2ab4e', '#ead084', '#c69b45'], fio: ['rgba(40,28,8,.5)', '#3a3428', 'rgba(70,50,16,.4)', '#fff3cf', '#1c1a1a', '#e6d59a'],
      // o lago é uma pupila; as serras correm para ele como as fibras de uma íris
      forma: { vulcoes: 0, gente: .9, rios: 1, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let K = u.guarda.carcosa; if (!K) { const la = .1 + .14 * n3(sem % 61 + .3, .7, .2), lo = -.4 + 1.2 * n3(.6, sem % 59 + .4, .1); K = u.guarda.carcosa = [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la), -Math.sin(lo), Math.cos(lo), -Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la)]; }
        const w = x * K[0] + y * K[1] + z * K[2], r = Math.acos(w < -1 ? -1 : w > 1 ? 1 : w), a = x * K[3] + y * K[4], b = x * K[5] + y * K[6] + z * K[7], h = Math.hypot(a, b) || 1e-9, ca = a / h, sa = b / h;
        const f = n3(ca * 7 + 9, sa * 7 + 4, r * .9) + .55 * n3(ca * 16 + 3, sa * 16, r * 1.6 + 7), fi = 1 - Math.abs(f) * 2.3, iris = sua(.4, .52, r) * sua(1.15, .75, r), pu = .4 + .012 * n3(ca * 5, sa * 5, 3) - .05 * sua(.1, .45, f) * sua(.36, .42, r);
        let L = Math.min((r - pu) * 1.1, .16 + .1 * n3(x * 2.2, y * 2.2, z * 2.2)); if (r > .9) L = Math.min(L, .1 + .55 * n3(x * 3.1 + 8, y * 3.1, z * 3.1 + 2) + .5 * sua(1.5, .9, r)); // longe do lago grande há poças do mesmo preto
        const cid = sua(.055, .035, Math.hypot(a - .1, b + .06)); if (r < .4 && cid > 0) L = Math.max(L, cid * .06 - .01); L = Math.min(L, (Math.PI - r - .22) * .5);
        B[0] = L; B[1] = Math.max(sua(.5, .95, fi) * iris * .95, sua(.72, 1, 1 - Math.abs(n3(x * 3.7, y * 3.7 + 40, z * 3.7)) * 2.4) * sua(1, 1.4, r) * .6) * sua(0, .03, L); B[2] = .48; B[3] = .48 + .45 * f * iris + .4 * n3(x * 3 + 70, y * 3, z * 3) * (1 - iris);
      },
        // de lado se vê que o lago é uma lente
        casca: function (x, y, z, u) { const { n3, sua, sem } = u, la = .1 + .14 * n3(sem % 61 + .3, .7, .2), lo = -.4 + 1.2 * n3(.6, sem % 59 + .4, .1), d = x * Math.cos(la) * Math.cos(lo) + y * Math.cos(la) * Math.sin(lo) + z * Math.sin(la), r = Math.acos(d > 1 ? 1 : d < -1 ? -1 : d); return .985 + .1 * sua(.95, .1, r); } },
      foco: function (u) { return [-.4 + 1.2 * u.n3(.6, u.sem % 59 + .4, .1) - .16, .1 + .14 * u.n3(u.sem % 61 + .3, .7, .2) + .1]; },
      letra: { papel: 'rgba(255,248,216,.86)', tinta: '#1d1508', cont: '#5a3a10', mar: '#f0e2b0', ponto: '#fff6d8', forte: '#8a2f1c', bar: '#d9a83a' },
      ceu: { fundo: '#e6d8a4', halo: '#fff7cf', ar: [.3, .27, .16], estrelas: 0, luz: [-.35, .5, .8], sombra: .55,
        tela: function (g, L, A, cx, cy, R, s) {
          const d = g.createRadialGradient(cx - R * .8, cy - R * .7, R * .2, cx, cy, Math.max(L, A) * .75); d.addColorStop(0, '#fff8dc'); d.addColorStop(.45, '#ecdca2'); d.addColorStop(1, '#a98a45'); g.fillStyle = d; g.fillRect(0, 0, L, A);
          g.fillStyle = '#17120a'; for (let i = 0; i < 170; i++) { const x = s() * L, y = s() * A, t = R * (.004 + .016 * s() ** 4); g.globalAlpha = .55 + s() * .45; g.beginPath(); for (let j = 0; j < 8; j++) { const q = j / 4 * Math.PI, u = j % 2 ? t * .35 : t * 1.5; g[j ? 'lineTo' : 'moveTo'](x + Math.cos(q) * u, y + Math.sin(q) * u); } g.fill(); } g.globalAlpha = 1;
          for (const [x, y, r] of [[-1.3, -.55, .13], [-1.02, -.86, .08]]) { brilho(g, cx + R * x, cy + R * y, R * r * 3.4, '#ffffff', .9); g.fillStyle = '#fffef4'; g.beginPath(); g.arc(cx + R * x, cy + R * y, R * r, 0, TA); g.fill(); }
          disco(g, cx + R * 1.2, cy - R * .5, R * .34, '#2a241a', '#0b0908', 2.4, .5);
        },
        // a segunda lua passa na frente das torres, e do mundo
        frente: function (g, L, A, cx, cy, R) { disco(g, cx + R * .86, cy + R * .52, R * .2, '#241f17', '#070605', 2.4, .5); } },
      luz: { hora: 16.6, nevoa: .07 },
      som: [[['Cas', 'Cam', 'Al', 'Has', 'Uoht', 'Tha', 'Nao', 'Yhe'], ['silda', 'illa', 'dones', 'ur', 'tâlia', 'le', 'talba', 'rion']], [['Teatro ', 'Balcão ', 'Baile ', 'Cais ', 'Palco ', 'Camarim '], ['do Segundo Ato', 'das Máscaras', 'em Farrapos', 'do Pálido', 'sem Plateia', 'das Híades', 'do Último Convite', 'Amarelo']]],
      gov: ['Casa ', 'Corte ', 'Dinastia '], bar: 'Café ', bares: ['da Máscara', 'do Intervalo', 'do Ponto Cego', 'das Duas Luas', 'do Farrapo', 'da Última Fila', 'do Prólogo', 'do Rei Atrasado', 'da Cortina', 'do Aplauso'],
      terras: ['Margem de Cá', 'Margem de Lá', 'A Íris', 'Terra das Híades', 'Primeiro Ato', 'Segundo Ato', 'Bastidores', 'Planície do Convite', 'Fim da Peça'], mares: ['Lago Negro', 'Poça do Ensaio', 'Lago Cego', 'Água sem Reflexo', 'Lago da Máscara', 'Poça Fina', 'Lago das Duas Luas', 'Espelho Fosco', 'Lago do Avesso'],
      mesa: { clima: '', troca: { carro: '', poste: 'lampiao' }, chao: 'palha', matas: { arvore_seca: 4, arvore_torta: 1.6, monolito: .25, arbusto: 1.4, ossada: .1 }, tema: { peca: { cor: ['#4a3814', '#f2dfa6'], forca: .5 }, neve: 3.2, mat: { 0: G(['#a8853a', '#d2b05a', '#eed88e', '#fff2c0'], [1.3, .8, .02, .5]), 1: G(['#6e4c18', '#a07628', '#cfa348', '#f2d480'], [1.3, .9, .06, .6]), 2: T(['#6e5426', '#9e7c40', '#cca866', '#e4cc92'], [.5, .5, 0, 0]), 3: A(['#cdb880', '#e8d8a6', '#faf0ce', '#a8925c'], [.12, 0, .6, 0]), 4: P(['#a4946a', '#cdbe92', '#ece2bc', '#5c4e2c'], [11, .05, .16, 0]), 5: T(['#c8b47c', '#e6d6a4', '#fbf2d0', '#fffae8'], [.6, .15, 0, 0]), 8: R(['#5e4a22', '#a08850', '#e0cc92', '#fff0b8'], [.5, 0, 0, 0]), 9: N(['#dccc98', '#f8eec8', '#ffffff', '#ffffff'], [.8, 0, 0, 0]) }, agua: ['#f4e6ae', '#1c1811', '#020203'], espuma: '#e9dcae', nevoaCor: '#f0e2ae', sol: ['#fff0b8', 2.7], ceu: ['#e0cf90', 1], lua: ['#e8d890', 1.1], ondas: .2, arte: { tinta: '#1d1508', sombra: '#3a2a12', brilho: '#fff6cc', sat: .92 } } },
      especial: 'pupila' },

    // ------------------------------------------------------------------------------------------------ deserto
    { id: 'anteriores', nome: 'O Deserto dos Anteriores', frase: 'As ruas têm a largura errada para gente. Quem mapeou isto primeiro usou a sua letra.',
      vida: { ar: 'Seco e muito velho.', gravidade: 'Pesada ao meio-dia.', lei: 'O que se escreve aqui já estava escrito.' },
      mora: 'Caravanas que não acampam nas avenidas, arqueólogos que envelhecem rápido e o vento, que faz perguntas.',
      cor: { campo: '#b5512f', campo2: '#d27a45', mata: '#7a3426', selva: '#64291f', rocha: '#2b2528', rocha2: '#5e5254', areia: '#e8b07a', neve: '#f2dcc0', papel: '#c8693c', mar1: '#f1e6d6', mar2: '#dccbb8', mar3: '#b79f92', tinta: '#2a0f0c', divisa: '#2c2f52', polo: '#b85832', rio: '#e5d6c4', via: '#38302f' },
      tons: ['#c05c34', '#a9482b', '#cf7a48', '#96402b'], fio: ['rgba(60,16,8,.4)', '#ecdfcc', 'rgba(20,8,8,.5)', '#3b3332', '#d9c8b4', '#332c2d'],
      // avenidas de basalto que dão a volta ao mundo em linha reta e se cruzam em praças de muitos anéis
      forma: { vulcoes: 0, gente: .4, rios: false, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let K = u.guarda.anteriores; if (!K) {
          const P = [], V = []; for (let i = 0; i < 9; i++) { const z = -.72 + 1.44 * (i + .5) / 9, a = i * 2.39996 + n3(i + .3, sem % 53 + .2, .6) * 1.2, c = Math.sqrt(1 - z * z); P.push([c * Math.cos(a), c * Math.sin(a), z, .09 + .05 * (i * 7 % 4)]); }
          for (let i = 0; i < 9; i++) for (const k of [2, 3]) { const a = P[i], b = P[(i + k) % 9], q = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], m = Math.hypot(q[0], q[1], q[2]) || 1; V.push([q[0] / m, q[1] / m, q[2] / m, a, b, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]]); } K = u.guarda.anteriores = { P, V };
        }
        let S = 0, dentro = 0; for (const p of K.P) { const d = x * p[0] + y * p[1] + z * p[2], r = Math.acos(d > 1 ? 1 : d < -1 ? -1 : d) / p[3]; if (r < 1.6) { dentro = Math.max(dentro, sua(1.35, 1, r)); S = Math.max(S, sua(.62, .95, Math.cos(r * 19)) * sua(1.12, 1.02, r)); } }
        for (const v of K.V) { const d = Math.abs(x * v[0] + y * v[1] + z * v[2]); if (d > .012) continue; if (x * v[3][0] + y * v[3][1] + z * v[3][2] < v[5] || x * v[4][0] + y * v[4][1] + z * v[4][2] < v[5]) continue; S = Math.max(S, sua(.0085, .005, d) * .9); }
        const du = Math.sin((x * 1.2 + z * 2 + n3(x * 2, y * 2, z * 2) * .5) * 46) * .5 + .5, bac = n3(x * 1.7 + 12, y * 1.7, z * 1.7 + 4) + .3 * n3(x * 5, y * 5 + 3, z * 5);
        let L = .16 - sua(.24, .36, bac) * .34; L = Math.max(L, dentro * .33 - .2, S * .34 - .2); // sem degrau: onde a avenida sai do sal, a beira sobe aos poucos
        B[0] = L; B[1] = S; B[2] = .5; B[3] = .3 + .34 * du * (1 - dentro) + .3 * n3(x * 3, y * 3 + 44, z * 3);
      },
        // as praças são tampas de degraus, altas demais para terem sido feitas do chão
        casca: function (x, y, z, u) { const { n3, sua, sem } = u; let P = u.guarda.pracas; if (!P) { P = u.guarda.pracas = []; for (let i = 0; i < 9; i++) { const z = -.72 + 1.44 * (i + .5) / 9, a = i * 2.39996 + n3(i + .3, sem % 53 + .2, .6) * 1.2, c = Math.sqrt(1 - z * z); P.push([c * Math.cos(a), c * Math.sin(a), z, .09 + .05 * (i * 7 % 4)]); } } let h = 0; for (const p of P) { const d = x * p[0] + y * p[1] + z * p[2]; if (d > .9) { const r = Math.acos(Math.min(1, d)) / p[3]; h = Math.max(h, (sua(1.15, 1, r) + sua(.75, .62, r) + sua(.4, .28, r)) * p[3]); } } return 1 + .16 * h; } },
      foco: function (u) { return [5 * 2.39996 + u.n3(5.3, u.sem % 53 + .2, .6) * 1.2 + .2, Math.asin(-.72 + 1.44 * 5.5 / 9) - .05]; },
      letra: { papel: 'rgba(46,12,10,.9)', tinta: '#fff1dc', cont: '#ffe0b4', mar: '#5a3a34', ponto: '#3a1410', forte: '#8f9ae8', bar: '#f0b060' },
      ceu: { fundo: '#1b1a3a', halo: '#ffb27a', estrelas: .25, luz: [.85, .1, .5], sombra: .85,
        tela: function (g, L, A, cx, cy, R, s) {
          const d = g.createLinearGradient(0, 0, L, A * .4); d.addColorStop(0, '#0f1230'); d.addColorStop(.6, '#33264e'); d.addColorStop(1, '#a8553f'); g.fillStyle = d; g.fillRect(0, 0, L, A); pontos(g, L * .7, A, s, 220, '#f7dcc0', R * .0045);
          const x = cx + R * 1.75, y = cy - R * .1; brilho(g, x, y, R * 1.6, '#ff9a5a', .5); g.fillStyle = '#ffd6a0'; g.beginPath(); g.arc(x, y, R * .52, 0, TA); g.fill();
          // o mesmo sol, em outras horas: o tempo aqui ficou empilhado
          g.strokeStyle = '#ffd6a0'; g.lineWidth = R * .006; for (let i = 1; i < 6; i++) { g.globalAlpha = .55 / i; g.beginPath(); g.arc(x - R * .4 * i, y - R * .22 * i, R * .52 * (1 - i * .1), 0, TA); g.stroke(); } g.globalAlpha = 1;
        } },
      luz: { hora: 7.8, nevoa: .04 },
      som: [[['Pna', 'Yi', 'Iru', 'Nas', 'Ush', 'Koth', 'Zin', 'Ar'], ['kôt', 'thar', 'mem', 'qar', 'rûn', 'ebâ', 'shur', 'tep']], [['Avenida ', 'Praça ', 'Arquivo ', 'Rampa ', 'Poço '], ['Anterior', 'das Estantes', 'sem Degrau', 'dos Cones', 'da Outra Letra', 'do Vento', 'sem Tampa', 'do Século Errado']]],
      gov: ['Escavação ', 'Distrito ', 'Sítio '], bar: 'Tenda ', bares: ['do Cantil', 'do Arqueólogo', 'da Sombra', 'do Relógio Parado', 'das Três Areias', 'do Guia Surdo', 'da Letra', 'do Poente', 'do Camelo Sábio', 'da Vírgula'],
      terras: ['Arquivo Central', 'Terra sem Porta', 'O Grande Vermelho', 'Avenidas de Yith', 'Ruína Alta', 'Terra Medida', 'Terra do Vento', 'Antes', 'Muito Antes'], mares: ['Salar Branco', 'Mar que Houve', 'Salar das Pegadas', 'Fundo Seco', 'Salar do Meio-Dia', 'Espelho de Sal', 'Mar Lembrado', 'Salar Mudo', 'Último Sal'],
      mesa: { clima: '', troca: { poste: 'lampiao', lapide: 'pedra_negra' }, chao: 'areia vermelha', matas: { pedra: 2, monolito: .8, ossada: .3, arvore_seca: .7, pedra_negra: 1.4 }, tema: { peca: { cor: ['#3a2420', '#ecd2b4'], forca: .35 }, neve: 99, mat: { 0: A(['#8e3c22', '#ba5c36', '#de8a54', '#74301e'], [.3, 0, .6, 0]), 1: A(['#7a3220', '#a04a30', '#c87048', '#5e2418'], [.18, 0, .5, 0]), 2: T(['#5c2418', '#8a3e28', '#b8623e', '#d89468'], [.8, .7, 0, 0]), 3: A(['#cc8a58', '#e8b480', '#fad8ac', '#b07044'], [.12, 0, .6, 0]), 4: L(['#262024', '#3e363a', '#5c5254', '#120d10'], [3, 3, .03, 2]), 5: L(['#2a2428', '#443b3e', '#645a5a', '#140f12'], [2, 2, .03, 2]), 8: R(['#151114', '#342c30', '#625658', '#a04a2c'], [.4, 0, 0, 0]), 9: R(['#1c1719', '#3c3337', '#6e6264', '#c06038'], [.4, 0, 0, 0]) }, agua: ['#fbf3e6', '#eadccb', '#cdb8a8'], espuma: '#ffffff', nevoaCor: '#e0a878', sol: ['#ffdfb8', 2.5], ceu: ['#8c84b4', .75], lua: ['#9a90d8', 1], ondas: 0, arte: { tinta: '#2a0f0c', sombra: '#2a1a4a', brilho: '#ffd9a0', sat: 1.05 } } },
      especial: 'avenidas' },

    // ------------------------------------------------------------------------------------------------ corte do caos
    { id: 'corte', nome: 'A Corte do Caos', frase: 'No centro de tudo há uma flauta, e quem a escuta não pensa. Não aplauda.',
      vida: { ar: 'Vibra. Sente-se nos dentes.', gravidade: 'Aponta para o trono.', lei: 'Enquanto a flauta toca, tudo existe.' },
      mora: 'Dançarinos sem forma, flautistas de fôlego infinito, um mensageiro educado demais. E o trono.',
      cor: { campo: '#1d1526', campo2: '#33233f', mata: '#4a1f5e', selva: '#3a184c', rocha: '#0d0912', rocha2: '#6a5480', areia: '#8a5fa8', neve: '#f7d9ff', papel: '#2a1d36', mar1: '#fff3ff', mar2: '#f08be0', mar3: '#6b2bd0', tinta: '#fff0ff', divisa: '#ff4fd0', polo: '#8f4fd6', rio: '#ffd0fa', via: '#b98ad6' },
      tons: ['#241a30', '#1a1222', '#2f2140', '#150e1c'], fio: ['rgba(255,220,255,.35)', '#ffc4f6', 'rgba(10,4,16,.6)', '#a97cc8', '#f6a8ea', '#8f68ae'],
      // três braços de pedra negra caindo em espiral para um poço de luz; o mar é essa luz
      forma: { vulcoes: 0, gente: .35, rios: false, molda: function (B, x, y, z, u) {
        const { n3, sua, sem } = u; let K = u.guarda.corte; if (!K) { const la = .3 + .15 * n3(sem % 47 + .3, .1, .6), lo = .2 + 1.2 * n3(.8, sem % 43 + .4, .5); K = u.guarda.corte = [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la), -Math.sin(lo), Math.cos(lo), -Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la), sem % 2 ? 1 : -1]; }
        const w = x * K[0] + y * K[1] + z * K[2], r0 = Math.acos(w < -1 ? -1 : w > 1 ? 1 : w), r = r0 + .05 * n3(x * 4, y * 4, z * 4), t = Math.atan2(x * K[5] + y * K[6] + z * K[7], x * K[3] + y * K[4]) * K[8], f = 3 * t - 7.5 * Math.log(Math.tan(Math.min(Math.max(r, 0), 3) / 2) + .02), q = n3(x * 7 + 5, y * 7, z * 7) * .7 + n3(x * 15, y * 15 + 5, z * 15) * .35, trono = sua(.036, .02, r0);
        const L = Math.max(Math.min((Math.cos(f) - .12 + q * .85) * .16, (r0 - .13) * .6, (Math.PI - .16 - r0) * .6), trono * .1 - .02 * (r0 < .06 ? 1 : 9));
        B[0] = L; B[1] = Math.max(trono, sua(.55, .98, Math.cos(f + .5) - Math.abs(q) * .8) * sua(.01, .05, L)); B[2] = .45; B[3] = .5 + q * .9;
      },
        // o mundo escorre para dentro: afunda no trono e estica do outro lado
        casca: function (x, y, z, u) { const { n3, sua, sem } = u, la = .3 + .15 * n3(sem % 47 + .3, .1, .6), lo = .2 + 1.2 * n3(.8, sem % 43 + .4, .5), d = x * Math.cos(la) * Math.cos(lo) + y * Math.cos(la) * Math.sin(lo) + z * Math.sin(la), r = Math.acos(d > 1 ? 1 : d < -1 ? -1 : d); return 1 - .2 * Math.exp(-r * r * 5) + .22 * sua(2, 3.14, r); } },
      foco: function (u) { return [.2 + 1.2 * u.n3(.8, u.sem % 43 + .4, .5) - .45, .3 + .15 * u.n3(u.sem % 47 + .3, .1, .6) - .22]; },
      letra: { papel: 'rgba(14,4,24,.84)', tinta: '#ffe8ff', cont: '#ffd0fa', mar: '#3a0a5c', ponto: '#1d0a2e', forte: '#ff4fd0', bar: '#c08aff' },
      ceu: { fundo: '#12041f', halo: '#ff9cf0', estrelas: 0, luz: [.1, .1, 1], sombra: .35,
        tela: function (g, L, A, cx, cy, R, s) {
          const m = Math.hypot(L, A) * .62, d = g.createRadialGradient(cx, cy, R * .9, cx, cy, m); d.addColorStop(0, '#c04ad0'); d.addColorStop(.22, '#5a1f8c'); d.addColorStop(.6, '#1c0a3a'); d.addColorStop(1, '#07020f'); g.fillStyle = d; g.fillRect(0, 0, L, A);
          // o som da flauta, visível: anéis que não são redondos
          g.lineCap = 'round'; for (let i = 0; i < 30; i++) { const r = R * (1.08 + i * i * .0042 + i * .05), am = R * (.006 + i * .0022), o = 3 + (i * 5) % 7, f = s() * TA; g.strokeStyle = i % 4 ? '#e08cf0' : '#fff0c8'; g.globalAlpha = .5 * Math.exp(-i * .075); g.lineWidth = R * (.004 + .006 * s()); g.beginPath(); const a0 = s() * TA, a1 = a0 + TA * (.35 + s() * .6); for (let k = 0; k <= 90; k++) { const a = a0 + (a1 - a0) * k / 90, q = r + am * Math.sin(a * o + f); g[k ? 'lineTo' : 'moveTo'](cx + Math.cos(a) * q, cy + Math.sin(a) * q); } g.stroke(); } g.globalAlpha = 1;
          for (let i = 0; i < 60; i++) { const a = s() * TA, r = R * (1.15 + s() * 1.6), t = R * (.006 + s() * s() * .05); g.fillStyle = '#0a0412'; g.save(); g.translate(cx + Math.cos(a) * r, cy + Math.sin(a) * r); g.rotate(a + .8); g.beginPath(); g.moveTo(-t * 1.6, 0); g.lineTo(-t * .2, -t * .6); g.lineTo(t * 1.4, -t * .1); g.lineTo(t * .3, t * .7); g.fill(); g.restore(); }
        } },
      luz: { hora: 0, nevoa: .1 },
      som: [[['Aza', 'Nyar', 'Dae', 'Mno', 'Ubb', 'Xei', 'Oru', 'Tul'], ['zath', 'lat', 'moloth', 'quá', 'rrah', 'ziz', 'oom', 'thep']], [['Compasso ', 'Trono ', 'Salão ', 'Flauta ', 'Passo '], ['sem Ouvinte', 'do Meio', 'que Repete', 'do Vazio', 'de Ninguém', 'Demente', 'ao Contrário', 'do Primeiro Sopro']]],
      gov: ['Roda ', 'Coro ', 'Séquito '], bar: 'Antessala ', bares: ['do Mensageiro', 'dos Que Esperam', 'sem Relógio', 'da Nota Presa', 'do Fôlego', 'das Mil Formas', 'do Riso', 'dos Convidados', 'do Contratempo', 'da Saída'],
      terras: ['Primeiro Braço', 'Segundo Braço', 'Terceiro Braço', 'Salão de Fora', 'Pista de Dança', 'Coxia do Nada', 'Degrau do Trono', 'Terra que Gira', 'Beira do Som'], mares: ['O Centro', 'Mar Aceso', 'Clarão', 'Mar do Primeiro Sopro', 'Luz sem Fonte', 'Mar que Ouve', 'Clarão de Fora', 'Mar Desperto', 'Contra-Luz'],
      mesa: { clima: '', troca: { carro: '', barco: '', redes: '', poste: 'olho', lapide: 'idolo', poco: 'altar' }, chao: 'pedra negra', matas: { pedra_negra: 3, cristal: 2, monolito: 1, olho: .25, tentaculo: .5, estalagmite: 1.5 }, tema: { peca: { cor: ['#160a22', '#b878dc'], forca: .5 }, neve: 2.4, mat: { 0: C(['#0e0915', '#22182e', '#3c2c4e', '#06030a'], [14, .4, 0, 0]), 1: T(['#260f36', '#47205e', '#743c92', '#c070e0'], [.7, .8, 0, 0]), 2: T(['#160e20', '#2c1e3c', '#4a365e', '#765a94'], [.6, .7, 0, 0]), 3: A(['#6a4488', '#9468b4', '#c49ae0', '#4a2c66'], [.15, 0, .5, 0]), 4: L(['#1a1226', '#30223f', '#4e3a62', '#ff8ae8'], [3, 3, .03, 2]), 5: L(['#3a2650', '#5c4078', '#8a66a8', '#ffb0f0'], [2, 2, .03, 2]), 8: R(['#07040c', '#1c1428', '#4a3a60', '#b04ad0'], [.5, 0, 0, 0]), 9: R(['#140c1e', '#38284c', '#8468a4', '#ff9cf0'], [.5, 0, 0, 0]) }, agua: ['#fff0ff', '#f49be6', '#8a3fe0'], espuma: '#ffffff', nevoaCor: '#b04ac8', sol: ['#ffc8ff', 1.6], ceu: ['#a050d8', 1.2], lua: ['#f0a0ff', 1.6], ondas: 1.2, arte: { tinta: '#05020a', sombra: '#2a0848', brilho: '#ffd0ff', sat: 1.12, molhado: .5 } } },
      especial: 'espiral' }
  ];

  /* ---------- a vila de cada plano. O motor levanta a vila de sempre; aqui ela é desmanchada e posta de pé do jeito do lugar.
     A janela tem 64 x 64 quadrados, com o centro em 32, e o chão é plano. Frente da peça: +y. */
  const MATO = 0, TERRA = 1, AREIA = 2, PEDRA = 3, ESTRADA = 4, PISO = 5, LAJE = 6, AGUA = 7, MEIO = 32, sobe = (a, b, x) => { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); };
  function obra(m, pac, sem, seca) {
    const Q = M.POR_Q, S = M.Sorte(sem), L = m.l, k = { S, postos: [] }, H = Math.hypot, A = m.chaoA, B = m.chaoB, fam = f => pac.fam[f] || [];
    const le = (c, x, y) => { const i = (Math.min(m.a - 1, Math.max(0, y * Q | 0)) * L + Math.min(L - 1, Math.max(0, x * Q | 0))) * 4; return c < 4 ? A[i + c] : B[i + c - 4]; };
    k.le = le;
    k.campo = (r, f) => { const a = Math.max(0, (MEIO - r) * Q | 0), b = Math.min(L, (MEIO + r) * Q | 0); for (let j = a; j < b; j++) for (let i = a; i < b; i++) { const x = (i + .5) / Q, y = (j + .5) / Q; f(x, y, j * L + i, H(x - MEIO, y - MEIO)); } };
    // pinta uma camada; água e calçada apagam o que cobririam por cima
    k.cobre = (i, c, v) => { if (v <= 0) return; v = v > 1 ? 255 : v * 255; const q = i * 4; if (c < 4) { if (v > A[q + c]) A[q + c] = v; } else if (v > B[q + c - 4]) B[q + c - 4] = v; if (c === AGUA) { const t = 1 - Math.min(1, v / 110); for (let n = 0; n < 3; n++) B[q + n] *= t; A[q + PEDRA] *= t; A[q] *= t; } };
    // o rio e o mar do mundo encostam na borda da janela; a poça que a vila cavou, não
    { const P = 4, n = L / P | 0, v = new Uint8Array(n * n), f = [], tem = i => B[(((i / n | 0) * P + 2) * L + (i % n) * P + 2) * 4 + 3] > 40; for (let i = 0; i < n * n; i++) { const x = i % n, y = i / n | 0; if ((!x || !y || x === n - 1 || y === n - 1) && tem(i)) { v[i] = 1; f.push(i); } } while (f.length) { const i = f.pop(), x = i % n; for (const j of [x ? i - 1 : -1, x < n - 1 ? i + 1 : -1, i - n, i + n]) if (j >= 0 && j < n * n && !v[j] && tem(j)) { v[j] = 1; f.push(j); } }
      k.doMundo = (x, y) => v[Math.min(n - 1, y * Q / P | 0) * n + Math.min(n - 1, x * Q / P | 0)]; }
    // tira a vila de sempre: casas, ruas, quintais e poça. As estradas do mundo ficam até a entrada
    const R = 23, torto = (x, y) => { const a = Math.atan2(y - MEIO, x - MEIO); return Math.sin(a * 3 + sem % 7) * 2.4 + Math.sin(a * 5 + sem % 11) * 1.5 + Math.sin(x * .9) * .5 + Math.sin(y * .8) * .5; }; k.chegadas = []; let ant = 0, ini = 0; for (let i = 0; i <= 720; i++) { const a = i / 360 * Math.PI, x = MEIO + Math.cos(a) * (R + 1.5), y = MEIO + Math.sin(a) * (R + 1.5), t = le(ESTRADA, x, y) > 120 || le(PEDRA, x, y) > 120; if (t && !ant) ini = a; if (!t && ant && a - ini > .02 && k.chegadas.length < 4) k.chegadas.push((a + ini) / 2); ant = t; }
    m.pecas = m.pecas.filter(p => { const q = pac.por[p.p], d = H(p.x - MEIO, p.y - MEIO); return q && (q.familia === 'ponte' && k.doMundo(p.x, p.y) || q.grupo === 'natureza' && d + torto(p.x, p.y) > R - 3); }); m.paredes.length = 0;
    k.campo(R + 4, (x, y, i, d) => { const t = sobe(R - 1, R + 3, d), v = sobe(R - 5, R + 1, d + torto(x, y)), q = i * 4; A[q] *= d > R ? Math.max(t, v) : v; A[q + 1] *= t; A[q + 2] *= t; A[q + 3] *= t; for (let n = 0; n < 3; n++) B[q + n] *= t; if (!k.doMundo(x, y)) B[q + 3] *= t; else if (seca) B[q + 3] *= sobe(R - 4, R - 2, d + torto(x, y) * .6); });
    // fita: caminho de largura 2w por uma lista de pontos
    k.fita = (pts, w, c, forca = 1) => { for (let n = 1; n < pts.length; n++) { const [ax, ay] = pts[n - 1], [bx, by] = pts[n], dx = bx - ax, dy = by - ay, q = dx * dx + dy * dy || 1, x0 = Math.max(0, (Math.min(ax, bx) - w - 1) * Q | 0), x1 = Math.min(L, (Math.max(ax, bx) + w + 1) * Q | 0), y0 = Math.max(0, (Math.min(ay, by) - w - 1) * Q | 0), y1 = Math.min(m.a, (Math.max(ay, by) + w + 1) * Q | 0); for (let j = y0; j < y1; j++) for (let i = x0; i < x1; i++) { const x = (i + .5) / Q, y = (j + .5) / Q, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / q)), d = H(x - ax - dx * t, y - ay - dy * t); if (d < w + .5 && (c === AGUA || B[(j * L + i) * 4 + 3] < 90)) k.cobre(j * L + i, c, (.5 + (w - d) * 1.1) * forca); } } };
    const fundo = (x, y) => m.altura[Math.min(m.a - 1, Math.max(0, y * Q | 0)) * L + Math.min(L - 1, Math.max(0, x * Q | 0))];
    k.para = (x, y, tx, ty) => Math.atan2(x - tx, ty - y);
    // peça no chão: não sobe em outra nem na água, e afasta o mato de onde pisa. Devolve false se não coube
    k.poe = (f, x, y, op = {}) => { const l = fam(f); if (!l.length) return false; const q = l[op.i === undefined ? S() * l.length | 0 : op.i % l.length], e = op.e || 1, r = H(q.lx, q.ly) * e * (op.aperto || .4), g = op.g === undefined ? S() * 6.283 : op.g; if (x < 2 || y < 2 || x > 62 || y > 62) return false; if (!op.livre) { for (const p of k.postos) if (H(p[0] - x, p[1] - y) < p[2] + r) return false; const c = Math.cos(g), s = Math.sin(g); for (const [u, v] of [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const a = x + (c * u * q.lx - s * v * q.ly) * e * .45, b = y + (s * u * q.lx + c * v * q.ly) * e * .45; if (le(AGUA, a, b) > 70 || fundo(a, b) < -.2 || op.semRua && (le(PEDRA, a, b) > 110 || le(ESTRADA, a, b) > 110 || le(LAJE, a, b) > 110)) return false; } }
      if (!op.chao) k.postos.push([x, y, r]); m.pecas = m.pecas.filter(p => p.novo || H(p.x - x, p.y - y) > r + .7); m.pecas.push({ p: q.id, x, y, g, e, f: false, novo: 1 }); return true; };
    // enche o resto com as plantas do plano, sem tocar em rua, água nem casa
    k.mato = (lista, n, r0, r1, op = {}) => { for (let t = 0; t < n; t++) { const a = S() * 6.283, d = Math.sqrt(r0 * r0 + (r1 * r1 - r0 * r0) * S()); k.poe(S.um(lista), MEIO + Math.cos(a) * d, MEIO + Math.sin(a) * d, { semRua: true, aperto: .34, e: S.entre(.75, 1.2), ...op }); } };
    k.limpa = () => { m.pecas = m.pecas.filter(p => p.novo || !((le(AGUA, p.x, p.y) > 90 || fundo(p.x, p.y) < -.2) && !k.doMundo(p.x, p.y))); for (const p of m.pecas) delete p.novo; };
    return k;
  }
  const ARRANJO = {
    // jardins em caracol: dois canteiros que se enrolam, poucas casas na beira e um espelho d'água no meio
    sonhos(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * 6.283, sinal = S.chance(.5) ? 1 : -1, P = [0, 1].map(i => { const a = g0 + i * Math.PI, c = [MEIO + Math.cos(a) * 9.5, MEIO + Math.sin(a) * 9.5], pts = []; for (let t = 0; t <= 40; t++) { const u = t / 40, r = 1.6 + u * 8.6, b = a + Math.PI + sinal * (1 - u) * 9.4; pts.push([c[0] + Math.cos(b) * r, c[1] + Math.sin(b) * r]); } return { c, a, pts }; });
      k.campo(24, (x, y, i, d) => { const n = Math.sin(x * .55 + g0) + Math.sin(y * .6 - g0) + Math.sin((x + y) * .33); k.cobre(i, MATO, sobe(.5, 1.6, n) * sobe(23, 19, d)); });
      for (const q of P) { k.campo(24, (x, y, i) => { const d = Math.hypot(x - q.c[0], y - q.c[1]); k.cobre(i, AGUA, .5 + (1.15 - d) * .9); k.cobre(i, MATO, sobe(9.6, 8.6, d) * .9); }); k.fita(q.pts, .75, PEDRA); }
      for (const a of k.chegadas) { const b = [MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], l = P.flatMap(q => q.pts.slice(27)).sort((p, q) => Math.hypot(p[0] - b[0], p[1] - b[1]) - Math.hypot(q[0] - b[0], q[1] - b[1]))[0]; k.fita([b, [(b[0] + l[0]) / 2 + S.sino() * 2, (b[1] + l[1]) / 2 + S.sino() * 2], l], .8, ESTRADA); }
      for (const q of P) for (let i = 0, n = 0; i < 14 && n < 3; i++) { const b = q.a + (i % 7 - 3) * .62 + S.sino() * .2, r = 12.4 + (i > 6 ? 2 : 0), x = q.c[0] + Math.cos(b) * r, y = q.c[1] + Math.sin(b) * r; if (Math.hypot(x - MEIO, y - MEIO) < 25 && k.poe(n === 1 ? 'casarao' : 'casebre', x, y, { g: k.para(x, y, ...q.c), semRua: true })) n++; }
      // canteiros: flores e cogumelos em fila dos dois lados do caracol
      for (const q of P) for (let i = 3; i < 40; i += 1) { const [x, y] = q.pts[i], [u, v] = q.pts[i - 1], l = Math.hypot(x - u, y - v) || 1; for (const s of [1, -1]) k.poe(i % 3 === 0 ? 'cogumelo_luz' : i % 7 === 1 ? 'cristal' : S.um(['folhagem', 'arbusto']), x + (y - v) / l * 1.6 * s, y - (x - u) / l * 1.6 * s, { livre: k.le(PEDRA, x + (y - v) / l * 1.6 * s, y - (x - u) / l * 1.6 * s) < 110 && k.le(AGUA, x + (y - v) / l * 1.6 * s, y - (x - u) / l * 1.6 * s) < 70 && k.le(ESTRADA, x + (y - v) / l * 1.6 * s, y - (x - u) / l * 1.6 * s) < 110, semRua: true, aperto: .2, e: S.entre(.5, .75) }); }
      for (const q of P) { k.poe('nenufar', q.c[0], q.c[1], { livre: true, chao: true, e: .7 }); for (let i = 0; i < 5; i++) k.poe('cristal', q.c[0] + Math.cos(i * 1.257) * 2.2, q.c[1] + Math.sin(i * 1.257) * 2.2, { aperto: .2, e: .5 }); }
      k.mato(['arvore_torta', 'arbusto', 'folhagem', 'cogumelo_luz', 'arvore_torta'], 90, 4, 24); k.limpa();
    },
    // lajes que não se encontram, pedras de pé grandes demais e uma fossa onde haveria um largo
    submersa(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * 6.283, co = Math.cos(g0), si = Math.sin(g0), fossa = S.entre(4, 5.5), larga = S.entre(3.4, 5), F = []; for (let i = 0; i <= 6; i++) { const u = -19 + i * 6.4; F.push([u, (i & 1 ? 1 : -1) * S.entre(.6, 2.8), .4 + larga * Math.sin(Math.PI * i / 6)]); }
      k.campo(25, (x, y, i, d) => { const u = (x - MEIO) * co + (y - MEIO) * si, v = -(x - MEIO) * si + (y - MEIO) * co, n = Math.max(0, Math.min(5, Math.floor((u + 19) / 6.4))), t = Math.max(0, Math.min(1, (u - F[n][0]) / 6.4)), c = F[n][1] + (F[n + 1][1] - F[n][1]) * t, w = F[n][2] + (F[n + 1][2] - F[n][2]) * t, q = w - Math.abs(v - c); if (Math.abs(u) < 19.5) { const e = q + Math.sin(u * 1.9) * .12 + Math.sin(v * 2.7 + u) * .1; m.altura[i] += sobe(-1.3, -.1, e) * sobe(.5, 0, e) * .3 - fossa * sobe(0, 1.5, e); if (e > .9) k.cobre(i, AGUA, .5 + (e - 1.25) * .9); k.cobre(i, TERRA, sobe(-1.6, -.2, e) * .9); } k.cobre(i, MATO, sobe(.7, 1.9, Math.sin(x * .31 + y * .17 + g0) + Math.sin(y * .43 - x * .21) * .8 + Math.sin((x - y) * .83) * .35) * sobe(24, 18, d)); });
      const ruas = []; for (let i = 0; i < 9; i++) { const s = i & 1 ? 1 : -1, u = -15 + i * 3.8 + S.sino(), v = s * S.entre(7.5, 12), a = S.entre(-.9, .9) + (i % 3 ? 0 : 1.5), l = S.entre(3, 5.5), p = (e) => { const U = u + Math.cos(a) * e, V = v + Math.sin(a) * e; return [MEIO + U * co - V * si, MEIO + U * si + V * co]; }; ruas.push([p(-l), p(l), a + g0]); k.fita([p(-l), p(l)], 1.25, PEDRA); }
      for (const a of k.chegadas) k.fita([[MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], [MEIO + Math.cos(a) * 19, MEIO + Math.sin(a) * 19]], 1.1, PEDRA);
      for (const [i, [a, b, g]] of ruas.entries()) { const [x, y] = i % 2 ? a : b, n = [Math.cos(g), Math.sin(g)], z = i % 2 ? -1 : 1; k.poe('monolito', x + n[0] * z * 2.4, y + n[1] * z * 2.4, { g: g + S.entre(.3, 1.1), e: S.entre(2.8, 4.4) }); const s = S.chance(.5) ? 1 : -1, cx = (a[0] + b[0]) / 2 - n[1] * 3.6 * s, cy = (a[1] + b[1]) / 2 + n[0] * 3.6 * s; if (i % 2 === 0) k.poe('cripta', cx, cy, { g: g + (s > 0 ? Math.PI : 0) + S.sino() * .5, e: 1.25, semRua: true }); else k.poe(S.um(['idolo', 'altar', 'olho', 'tentaculo']), cx, cy, { g, e: 1.5, semRua: true }); }
      for (let i = 0; i < 40; i++) { const a = S() * 6.283, d = S.entre(12, 23); k.poe('monolito', MEIO + Math.cos(a) * d, MEIO + Math.sin(a) * d, { e: S.entre(1.1, 2.6), semRua: true, aperto: .6 }); if (i > 22) break; }
      k.mato(['folhagem', 'junco', 'folhagem', 'tentaculo', 'ovos', 'cristal', 'folhagem'], 110, 3, 24); k.limpa();
    },
    // o piche abriu a vila em placas: cada família ficou com a sua, e só pranchas ligam umas às outras
    borda(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * 6.283, N = [[MEIO, MEIO]]; const V = S.int(5, 7); for (let i = 0; i < V; i++) { const a = g0 + i * 6.283 / V + S.sino() * .16, r = S.entre(11.5, 14.5); N.push([MEIO + Math.cos(a) * r, MEIO + Math.sin(a) * r]); } for (let i = 0; i < 9; i++) { const a = g0 + .35 + i * .698; N.push([MEIO + Math.cos(a) * 27, MEIO + Math.sin(a) * 27]); }
      const perto = (x, y) => { let a = 99, b = 99, i = 0, j = 0; for (let n = 0; n < N.length; n++) { const d = Math.hypot(x - N[n][0], y - N[n][1]); if (d < a) { b = a; j = i; a = d; i = n; } else if (d < b) { b = d; j = n; } } return [i, j, (b - a) / 2]; };
      k.campo(26, (x, y, i, d) => { const [a, , b] = perto(x + Math.sin(y * 1.3) * .25, y + Math.sin(x * 1.1) * .25), w = .85 * sobe(26, 20, d), oleo = Math.sin(x * .9 + Math.sin(y * .7) * 2) * Math.sin(y * 1.1 + Math.sin(x * .5) * 2.2); if (!k.doMundo(x, y)) m.altura[i] -= .36 * sobe(-.25, .15, w - b); k.cobre(i, AGUA, Math.min(.5 + (w - b) * 1.6, .6 + .4 * sobe(.75, .2, oleo))); k.cobre(i, a % 3 === 1 ? MATO : a % 3 ? TERRA : AREIA, sobe(w + .5, w + 2.2, b) * sobe(25, 20, d) * (a % 3 === 1 ? .8 : .55) * sobe(-.4, .8, Math.sin(x * .7 + a) + Math.sin(y * .6 + a * 2))); });
      for (let i = 1; i <= V; i++) { const [x, y] = N[i], h = N[i % V + 1]; for (const [z, t] of [[N[0], 1], [h, i % 2]]) if (t) { const cx = (x + z[0]) / 2, cy = (y + z[1]) / 2, g = Math.atan2(z[1] - y, z[0] - x); if (k.doMundo(cx, cy)) continue; k.poe('prancha', cx, cy, { g: g + Math.PI / 2, e: .95, livre: true }); const u = Math.cos(g), v = Math.sin(g); k.fita([[x, y], [cx - u * 1.7, cy - v * 1.7]], .7, PEDRA); k.fita([[cx + u * 1.7, cy + v * 1.7], z], .7, PEDRA); } }
      for (const a of k.chegadas) { const b = [MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], z = N.slice(1, V + 1).sort((p, q) => Math.hypot(p[0] - b[0], p[1] - b[1]) - Math.hypot(q[0] - b[0], q[1] - b[1]))[0]; k.fita([b, z], .8, PEDRA); }
      // no meio, a máquina; em volta, uma casa por placa e a horta de fungos
      k.poe('circulo', MEIO, MEIO, { chao: true, livre: true, e: 1 }); k.poe('caldeira', MEIO, MEIO, { e: 1.35, g: g0 });
      for (let i = 1; i <= V; i++) { const [x, y] = N[i], a = Math.atan2(y - MEIO, x - MEIO), px = x + Math.cos(a) * 2.6, py = y + Math.sin(a) * 2.6; if (i % 3 === 0) { for (let j = 0; j < 12; j++) k.poe(j % 4 ? 'tonel' : 'cristal', x + (j % 4 - 1.5) * 1.9 * Math.cos(a) - ((j >> 2) - 1) * 2 * Math.sin(a), y + (j % 4 - 1.5) * 1.9 * Math.sin(a) + ((j >> 2) - 1) * 2 * Math.cos(a), { g: a, semRua: true, aperto: .3 }); } else k.poe(i % 2 ? 'casebre' : 'galpao', px, py, { g: k.para(px, py, MEIO, MEIO), semRua: true, e: i % 2 ? 1 : .82 }) || k.poe('casebre', px, py, { g: k.para(px, py, MEIO, MEIO) }); for (let j = 0; j < 7; j++) k.poe('cogumelo_luz', x + S.sino() * 4.4, y + S.sino() * 4.4, { semRua: true, aperto: .3, e: S.entre(.6, 1.1) }); }
      k.mato(['cristal', 'gelo', 'estalagmite', 'cogumelo_luz', 'estalagmite'], 80, 5, 24); k.limpa();
    },
    // anfiteatro: a vila inteira é plateia, e o palco é o lago negro
    carcosa(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k; let g0 = S() * 6.283, me = 0; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283; let n = 0; for (let r = 8; r < 30; r += 2) n += k.le(AGUA, MEIO + Math.cos(a) * r, MEIO + Math.sin(a) * r) > 100; if (n > me) { me = n; g0 = a; } }
      const RL = S.entre(9.5, 12.5), c = [MEIO + Math.cos(g0) * (RL + 4), MEIO + Math.sin(g0) * (RL + 4)], em = (a, r) => [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r], v0 = g0 + Math.PI, luas = [[...em(v0 + 1.5, RL * .52), RL * .27], [...em(v0 - 1.25, RL * .6), RL * .15]];
      k.campo(31, (x, y, i, d) => { const r = Math.hypot(x - c[0], y - c[1]) + Math.sin(Math.atan2(y - c[1], x - c[0]) * 5 + g0) * .3; const lua = Math.max(...luas.map(([lx, ly, lr]) => { const q = Math.hypot(x - lx + Math.sin(y * 5.2) * .16, (y - ly) * 1.12), on = Math.sin(y * 5.2 + Math.sin(x * 1.7) * .7); return sobe(lr + .9, lr - .7, q) * (.94 + .06 * on) + .97 * sobe(lr * 1.15, 0, Math.abs(x - lx)) * sobe(lr * 3.4, lr, Math.abs(y - ly)) * sobe(.35, .8, on); })), v = Math.min(1, .5 + (RL - r) * .22); k.cobre(i, AGUA, r < RL - .8 ? v - Math.min(1, lua) * Math.max(0, v - .615) : v); if (r > RL - .5 && r < RL + 2.2) k.cobre(i, AREIA, sobe(RL + 2.2, RL + .9, r)); });
      for (const [r, w] of [[RL + 3.1, .8], [RL + 10.6, .7], [RL + 18, .6]]) { const l = []; for (let t = -14; t <= 14; t++) { const q = em(v0 + t / 14 * (r < 16 ? 1.7 : r < 24 ? 1.15 : .72), r); l.push(q); } k.fita(l, w, PEDRA); }
      for (const t of [-.62, 0, .62]) k.fita([em(v0 + t, RL + 1), em(v0 + t, RL + 18.4)], t ? .55 : .95, PEDRA);
      for (const a of k.chegadas) { const b = [MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], t = Math.atan2(b[1] - c[1], b[0] - c[0]); k.fita([b, em(t, RL + 3.1)], .75, ESTRADA); }
      // o camarote: igreja ou casarão no eixo; as outras casas em fileiras curvas, todas de frente para a água
      const casa = (f, a, r, op) => { const [x, y] = em(a, r); return k.poe(f, x, y, { g: k.para(x, y, ...c), aperto: .36, semRua: true, ...op }); };
      casa('igreja', v0 + .2, RL + 15) || casa('casarao', v0 + .2, RL + 14.6); for (const t of [-1.35, -.95, -.32, .32, .95, 1.35]) casa(Math.abs(t) > 1.2 ? 'casebre' : 'casarao', v0 + t, RL + 6.8); for (const t of [-.82, -.42, .44, .84]) casa('casebre', v0 + t, RL + 14);
      for (let t = -8; t <= 8; t++) casa('lampiao', v0 + t * .2, RL + 1.7, { aperto: .2 });
      const [px, py] = em(v0, RL - 1.6); k.poe('pier', px, py, { g: k.para(px, py, ...c), livre: true }); const [bx, by] = em(v0 + .42, RL - 3); k.poe('bote', bx, by, { g: v0 + .4, livre: true }); const [ix, iy] = em(v0, 3.2); k.poe('idolo', ix, iy, { livre: true, e: 1.6, g: k.para(ix, iy, ...em(v0, 9)) });
      k.mato(['arvore_seca', 'arvore_torta', 'arbusto', 'arvore_seca'], 70, 8, 24); k.limpa(); m.pecas = m.pecas.filter(p => { const d = Math.hypot(p.x - c[0], p.y - c[1]), q = pac.por[p.p]; return d > RL - .4 || !(q.grupo === 'natureza'); });
    },
    // avenida reta de ponta a ponta, praça redonda, casas em anel longe umas das outras, e ossos
    anteriores(m, o, pac, sem) {
      const k = obra(m, pac, sem, true), { S } = k; let g0 = k.chegadas.length ? k.chegadas[0] : S() * 6.283; const co = Math.cos(g0), si = Math.sin(g0), em = (u, v) => [MEIO + u * co - v * si, MEIO + u * si + v * co];
      k.campo(31, (x, y, i) => { const u = Math.abs((x - MEIO) * co + (y - MEIO) * si), v = Math.abs((y - MEIO) * co - (x - MEIO) * si); m.chaoB[i * 4 + 3] *= Math.max(sobe(2.6, 4, v + Math.sin(u * .7) * .5), sobe(29, 31, u)); }); // a avenida atravessa o sal até a terra firme
      k.fita([em(-29, 0), em(29, 0)], 1.7, PEDRA); k.campo(24, (x, y, i, d) => { const r = Math.abs(d - 7); if (k.le(AGUA, x, y) < 90) { k.cobre(i, PEDRA, .5 + (.55 - r) * 1.1); k.cobre(i, PEDRA, .5 + (2.6 - d) * 1.1); k.cobre(i, PEDRA, (.5 + (.3 - Math.abs(d - 16.5)) * 1.1) * .95); } k.cobre(i, AREIA, sobe(6.4, 5.4, d) * .8); k.cobre(i, TERRA, sobe(1.1, 1.8, Math.sin(x * .3 + g0) + Math.sin(y * .37)) * sobe(23, 18, d) * .7); });
      for (const a of k.chegadas.slice(1)) k.fita([[MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], [MEIO + Math.cos(a) * 16.5, MEIO + Math.sin(a) * 16.5]], .8, PEDRA);
      k.poe('monolito', MEIO, MEIO, { e: 2.6, g: g0 }); for (let i = 0; i < 6; i++) { const a = g0 + .52 + i * 1.047; k.poe('pedra_negra', MEIO + Math.cos(a) * 4.6, MEIO + Math.sin(a) * 4.6, { e: 1.1 }); }
      for (const u of [-22, -17.5, -13, 13, 17.5, 22]) for (const s of [-1, 1]) { const [x, y] = em(u, s * 2.9); k.poe('monolito', x, y, { g: g0, i: 0, e: 1.25, aperto: .3 }); }
      const osso = S.int(0, 5), dona = (osso + S.int(1, 5)) % 6; for (let i = 0; i < 6; i++) { const a = g0 + (i < 3 ? .75 : .75 + Math.PI) + (i % 3) * .82, r = 11.6, x = MEIO + Math.cos(a) * r, y = MEIO + Math.sin(a) * r; if (i === osso) { k.poe('ossada', x, y, { e: 2.2, g: a, aperto: .42 }); continue; } if (S.chance(.85)) k.poe(i === dona ? 'casarao' : 'casebre', x, y, { g: k.para(x, y, MEIO, MEIO), semRua: true }); }
      for (let i = 0, n = 0; i < 40 && n < 8; i++) { const a = S() * 6.283, d = S.entre(17.5, 23.5); if (k.poe('ossada', MEIO + Math.cos(a) * d, MEIO + Math.sin(a) * d, { e: S.entre(1, 2), semRua: true, aperto: .44 })) n++; }
      k.mato(['pedra', 'pedra_negra', 'pedrinhas', 'pedra', 'pedrinhas'], 46, 8, 24); k.limpa();
    },
    // a rua cai em espiral até o trono, e entre uma volta e outra o chão acabou
    corte(m, o, pac, sem) {
      const k = obra(m, pac, sem), { S } = k, g0 = S() * 6.283, s = S.chance(.5) ? 1 : -1, passo = S.entre(6.8, 9), fim = (20.4 - 3.2) / passo * 6.283, raio = a => 3.2 + a / 6.283 * passo, em = a => [MEIO + Math.cos(g0 + s * a) * raio(a), MEIO + Math.sin(g0 + s * a) * raio(a)], pts = []; for (let a = 0; a <= fim + 1; a += .12) pts.push(em(a));
      k.campo(25, (x, y, i, d) => { let t = (Math.atan2(y - MEIO, x - MEIO) - g0) * s / 6.283; t -= Math.floor(t); const w = (d - 3.2) / passo - t, f = w - Math.floor(w), vazio = .5 + (Math.min(f - .72, .9 - f) * passo) * 1.3, buraco = Math.sin(Math.floor(w) * 2.4 + t * 23 + g0) * .5 + Math.sin(x * .8) * .25 + Math.sin(y * .7 + g0) * .25; if (d > 5 && w > -.4) { k.cobre(i, AGUA, Math.min(vazio, .5 + (buraco + .32) * 2.2) * sobe(24.5, 21.5, d)); } k.cobre(i, MATO, sobe(.2, .5, f) * sobe(.72, .55, f) * sobe(23, 18, d) * .6); });
      k.fita(pts, 1, LAJE); k.campo(6, (x, y, i, d) => k.cobre(i, LAJE, .5 + (3.6 - d) * 1.1));
      for (const a of k.chegadas) { const b = [MEIO + Math.cos(a) * 25, MEIO + Math.sin(a) * 25], q = pts.filter((p, i) => i > 90).sort((p, r) => Math.hypot(p[0] - b[0], p[1] - b[1]) - Math.hypot(r[0] - b[0], r[1] - b[1]))[0]; k.fita([b, q], .9, LAJE); }
      k.poe('circulo', MEIO, MEIO, { chao: true, livre: true, e: 1.2 }); k.poe('trono', MEIO, MEIO, { e: 1.6, g: k.para(MEIO, MEIO, ...em(1)) });
      // casas só do lado de fora da curva, viradas para o centro; onde não couberem, um olho ou um ídolo
      for (let a = 4.2, n = 0; a < fim + .4; a += 1.05 - a * .028, n++) { const r = raio(a) + 3.1, x = MEIO + Math.cos(g0 + s * a) * r, y = MEIO + Math.sin(g0 + s * a) * r, g = k.para(x, y, MEIO, MEIO); if (n % 3 === 2 || !k.poe(n % 4 ? 'casebre' : 'casarao', x, y, { g, aperto: .36, semRua: true })) { const q = r - .9; k.poe(S.um(['olho', 'idolo', 'monolito']), MEIO + Math.cos(g0 + s * a) * q, MEIO + Math.sin(g0 + s * a) * q, { g, e: 1.3, semRua: true }); } }
      for (let a = 1; a < fim + .4; a += .8) { const r = raio(a) - 1.5, x = MEIO + Math.cos(g0 + s * a) * r, y = MEIO + Math.sin(g0 + s * a) * r; k.poe('velas', x, y, { aperto: .3, e: 1.2 }); }
      k.mato(['pedra_negra', 'cristal', 'estalagmite', 'tentaculo', 'cristal'], 60, 6, 24); k.limpa();
    }
  };
  // dois povos em três falam por sílabas; o terceiro dá ao lugar o nome do que há nele
  for (const p of M.PLANOS.cthulhu) { if (p.som) p.som = [p.som[0], p.som[0], p.som[1]]; const f = ARRANJO[p.id]; if (f) p.mesa.arranjo = (m, o, pac, sem) => { if (o.tipo === 'habitado') f(m, o, pac, sem); }; } // castelo e casa de pouso ficam como o motor os faz
})(window.M);
