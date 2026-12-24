/* Os planos do mundo moderno, na ordem das setas. É uma volta: do físico, para um lado se passa pela memória e pelo limiar,
   para o outro pelo reflexo e pelo sono, e os dois caminhos chegam ao espiritual, o ponto mais fundo.
   `molda`, `casca`, `pele` e `tinta` viajam como texto até o trabalhador: não podem usar nada de fora delas. As de `ceu` rodam na página. */
(function (M) {
  'use strict';
  M.PLANOS = M.PLANOS || {};
  M.PLANOS.moderno = [
    { id: 'base', nome: 'Plano físico', frase: 'O mundo de sempre, com conta para pagar e pão na chapa.', mora: ['gente', 'bichos', 'quem ainda não reparou nos outros planos'] },

    // Tudo o que já foi demolido continua de pé. Mesma semente, mas o mar voltou para onde estava antes: as terras se juntam quase numa só.
    {
      id: 'memoria', nome: 'Memória das Cidades', frase: 'O cinema que virou estacionamento ainda passa filme às oito.', semente: 'mesma',
      mora: ['porteiros de prédios que já caíram', 'bondes sem trilho', 'crianças que hoje são avós', 'o cobrador, que troca lembrança por passagem'],
      cor: { campo: '#cda06a', campo2: '#e0bd86', mata: '#93693f', selva: '#7f5a38', rocha: '#8f5f48', rocha2: '#bd8a6e', areia: '#f2deb3', neve: '#f4e6c8', gelo: '#e9d3a6', deserto: '#dcab6c', deserto2: '#bb7a4e', cinza: '#5d4236', papel: '#f3e2bd', mar1: '#a8573d', mar2: '#7a3428', mar3: '#4b1d1c', tinta: '#4a2417', divisa: '#8f3b2a' },
      tons: ['#d8a266', '#c98a5a', '#e2bd86', '#b9805a', '#d9ab78', '#c79a70', '#e6c897', '#b87a50', '#d2946a', '#caa27a'],
      fio: ['rgba(74,30,20,.5)', '#a8573d', 'rgba(60,28,16,.6)', '#fbeecb', '#8a4231', '#d8b988'],
      letras: { papel: 'rgba(250,236,204,.86)', tinta: '#3a1c12', cont: '#5a2a1a', mar: '#f6d9b4', ponto: '#fbeecb', forte: '#a8371f', bar: '#d9a24a' },
      forma: { mar: -.62, serra: .55, gelo: false, relevo: .9, rios: .7 },
      ceu: {
        fundo: ['#c98a58', '#4a2417'], ar: '#ffd9a0', estrelas: 0, luz: [-.75, .3, .6], sombra: .6,
        // sol baixo e a poeira riscada, como foto guardada em gaveta
        tela: (g, L, A, x, y, R, S) => { const d = g.createRadialGradient(x - R * 1.15, y - R * .35, 0, x - R * 1.15, y - R * .35, R * 2.2); d.addColorStop(0, 'rgba(255,232,186,.95)'); d.addColorStop(.12, 'rgba(255,214,150,.75)'); d.addColorStop(1, 'rgba(255,190,120,0)'); g.fillStyle = d; g.fillRect(0, 0, L, A); for (let i = 0; i < 150; i++) { const a = S() * L, b = S() * A, r = .5 + S() * 1.4; g.fillStyle = `rgba(255,240,210,${.1 + S() * .3})`; g.fillRect(a, b, r, r); } g.lineWidth = .7; for (let i = 0; i < 12; i++) { const a = S() * L; g.strokeStyle = `rgba(255,236,200,${.05 + S() * .13})`; g.beginPath(); g.moveTo(a, 0); g.lineTo(a + (S() - .5) * 9, A); g.stroke(); } },
        // caixa d'água, chaminé, sobrado, torre em degraus e galpão: um conjunto por cidade
        preso: (g, o) => { const l = (o.lugares || []).filter(q => q.k < 1 || q.k < 2 && (q.x + q.y) % 5 < 3).map(q => { const lo = q.x / 262144 * 6.28318 - 3.14159, la = Math.atan(Math.sinh(3.14159 * (1 - q.y / 131072))); return [q, lo, la, o.poe(lo, la, 1)]; }).filter(q => q[3][2] > -.1 && q[3][2] < .62).sort((a, b) => a[3][2] - b[3][2]); for (const [q, lo, la, p] of l) { const t = o.poe(lo, la, 1.1), an = Math.atan2(t[1] - p[1], t[0] - p[0]) + 1.5708, e = Math.hypot(t[0] - p[0], t[1] - p[1]) / (o.r * .1), s = o.r * (q.k ? .042 : .07), n = q.k ? 2 : 4; let r = (q.x * 31 + q.y * 17) % 9973; const S = () => (r = (r * 171 + 11213) % 53125) / 53125; g.save(); g.translate(p[0], p[1]); g.rotate(an); g.scale(1, Math.max(.35, Math.min(1, e))); g.globalAlpha *= Math.max(0, Math.min(1, (.62 - p[2]) * 4)); for (let i = 0; i < n; i++) { const x = (i - (n - 1) / 2) * s * .62, w = s * (.4 + S() * .22), h = s * Math.min(1.35, (.6 + S() * .8) * (i === 1 ? 1.3 : 1)), k = S() * 5 | 0; g.fillStyle = ['#4a2417', '#5b3020', '#6b3a26'][S() * 3 | 0]; g.beginPath(); if (k === 0) { g.rect(x - w * .4, -h * .92, w * .8, h * .3); g.moveTo(x - w * .5, -h * .92); g.lineTo(x, -h * 1.12); g.lineTo(x + w * .5, -h * .92); g.rect(x - w * .36, -h * .64, w * .12, h * .66); g.rect(x + w * .24, -h * .64, w * .12, h * .66); } else if (k === 1) { g.moveTo(x - w * .2, 0); g.lineTo(x - w * .12, -h * 1.15); g.lineTo(x + w * .12, -h * 1.15); g.lineTo(x + w * .2, 0); } else if (k === 2) { g.moveTo(x - w / 2, 0); g.lineTo(x - w / 2, -h * .7); g.lineTo(x, -h * .98); g.lineTo(x + w / 2, -h * .7); g.lineTo(x + w / 2, 0); } else if (k === 3) { g.rect(x - w / 2, -h * .8, w, h * .82); g.rect(x - w * .34, -h * 1.1, w * .68, h * .32); g.rect(x - w * .16, -h * 1.34, w * .32, h * .26); g.rect(x - w * .03, -h * 1.44, w * .06, h * .12); } else { g.moveTo(x - w * .7, 0); g.lineTo(x - w * .7, -h * .5); for (let j = 0; j < 3; j++) { g.lineTo(x - w * .7 + j * w * .47, -h * .72); g.lineTo(x - w * .7 + (j + 1) * w * .47, -h * .5); } g.lineTo(x + w * .71, 0); } g.fill(); if (k > 1 && o.r > 150) { g.fillStyle = 'rgba(255,222,150,.9)'; for (let j = 0; j < 4; j++) if (S() < .6) g.fillRect(x - w * .28 + (j % 2) * w * .36, -h * (.3 + (j >> 1) * .22), w * .15, h * .09); } } g.restore(); } }
      },
      luz: { hora: 17.4, nevoa: .12, dentro: .25 },
      gov: ['Bairro Antigo de ', 'Comarca de ', 'Freguesia de ', 'Linha de '],
      som: [[['Rua ', 'Largo ', 'Beco ', 'Praça ', 'Ladeira ', 'Vila ', 'Estação ', 'Cais ', 'Alto ', 'Porto '], ['do Bonde', 'das Lavadeiras', 'do Lampião', 'de Dona Rosa', 'do Relógio', 'da Fábrica', 'do Coreto', 'das Tamareiras', 'do Circo', 'da Balança']], [['Mata', 'Aro', 'Santa ', 'Vil', 'Bela', 'Cam', 'Ouro', 'Per', 'Mar', 'Bom'], ['douro', 'ropa', 'lina', 'garça', 'ventura', 'polina', 'riana', 'dizes', 'bará', 'fim']]],
      bares: ['do Fiado', 'Dois Irmãos', 'da Matinê', 'do Último Bonde', 'da Vitrola', 'do Ponto Final', 'da Garoa', 'do Telégrafo', 'Império', 'da Ficha'],
      terras: ['Terra de Antes', 'Velha Lembrança', 'O Que Havia', 'Ontem', 'Chão de Avó', 'Terra do Retrato', 'Outrora', 'Antigamente', 'Já Foi', 'Era Uma Vez'], mares: ['Mar que Voltou', 'Golfo da Saudade', 'Lago do Aterro', 'Mar de Antes', 'Baía Tapada', 'Mar do Retrato', 'Água Funda', 'Mar das Cartas', 'Lago da Vila Alagada'],
      tinta: (g, o) => { if (o.z > 10.5) return; g.globalCompositeOperation = 'multiply'; for (const q of o.lugares) { const c = [['96, 42, 28', .8], ['104, 50, 32', .66], ['104, 50, 32', .42]][q.k]; if (!c || o.z < 3 && q.k > 1) continue; const r = Math.max([4600, 1900, 460][q.k] / o.p, [3.6, 2, .8][q.k] * o.n / 256); let dx = q.x - o.x0 - o.n * o.p / 2; dx -= Math.round(dx / o.W) * o.W; const x = dx / o.p + o.n / 2, y = (q.y - o.y0) / o.p; if (x < -r || y < -r || x > o.n + r || y > o.n + r) continue; const d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, `rgba(${c[0]},${c[1]})`); d.addColorStop(.22, `rgba(${c[0]},${c[1] * .42})`); d.addColorStop(1, `rgba(${c[0]},0)`); g.fillStyle = d; g.fillRect(x - r, y - r, r * 2, r * 2); } }, // a mancha de cidade velha em volta de cada lugar
      mesa: {
        matas: { arvore: 3, arvore_queimada: .5, arbusto: 1.6, flores: .5 },
        tema: {
          peca: { cor: ['#3a2212', '#f0d6a4'], forca: .62, borda: ['#fff0cc', .15] }, // capim seco, calçada de pedra portuguesa e rua de paralelepípedo
          mat: { 0: ['#9a7440', '#bb9356', '#d8b478', '#e6cf98'], 1: ['#7d5c34', '#a07c48', '#c49e62', '#d8bb80'], 2: ['#6b432c', '#8f6040', '#b38460', '#c9a888'], 3: ['#c9a878', '#e2c698', '#f6e2ba', '#a98a62'], 4: { t: 3, c: ['#b89c78', '#d9c3a0', '#f0e0c2', '#6e4c36'], p: [9, .06, .16, 0] }, 5: { t: 3, c: ['#6a4a3a', '#8c6852', '#ac8a70', '#3e261c'], p: [7, .06, .2, 0] }, 8: ['#6e4a3a', '#a07660', '#d0a88c', '#8a6a42'] },
          agua: ['#c08a62', '#8a4a36', '#4b1d1c'], espuma: '#f6dfb8', nevoaCor: '#e2bf8e', sol: ['#ffc98c', 2.2], ceu: ['#d9a68a', .8], lua: ['#c98f6a', .9], arte: { tinta: '#3a1c12', sombra: '#5a2a22', brilho: '#ffe3b0', sat: .74, grao: .05, vinheta: .3 }
        }
      },
      // o leito do mar antigo aparece em degraus, como marca de água numa parede
      pele: (a, o, u) => { if (o.L <= 0) return; const v = u.sua(.24, .02, o.L) * .5; a[0] += (238 - a[0]) * v; a[1] += (205 - a[1]) * v; a[2] += (150 - a[2]) * v; const e = Math.abs(((o.L / .045) % 1) - .5) * 2, w = (1 - u.sua(0, .16, e)) * u.sua(.3, .2, o.L) * .3; a[0] += (122 - a[0]) * w; a[1] += (62 - a[1]) * w; a[2] += (40 - a[2]) * w; }
    },

    // A beira. Não tem costa: tem lugar onde a bruma deixa de esconder o chão, e só as serras aparecem.
    {
      id: 'limiar', nome: 'O Limiar', frase: 'Uma sala de espera do tamanho do mundo, e a senha chamada nunca é a sua.',
      mora: ['quem não terminou a viagem', 'barqueiros sem barco', 'cães que esperam o dono', 'o faroleiro, que acende a luz mesmo sem ninguém pedir'],
      rotulos: { continente: false }, // aqui o nome é de quem espera, e o do continente ficava solto em cima da bruma
      cor: { campo: '#4f574a', campo2: '#5d6152', mata: '#2f3830', selva: '#2a342d', rocha: '#232625', rocha2: '#4a4e49', areia: '#7c8073', neve: '#a9aea2', gelo: '#9aa096', deserto: '#66654f', deserto2: '#544f40', cinza: '#232423', papel: '#a4a894', mar1: '#a9ad9c', mar2: '#9a9f8e', mar3: '#868c7d', tinta: '#a3a896', divisa: '#c98a2e' },
      tons: ['#59614f', '#4c5447', '#666a55', '#535c55', '#5f6249', '#49524b', '#6b6d5b', '#565f4e', '#50564c', '#616653'],
      fio: ['rgba(20,24,20,.4)', '#8f9584', 'rgba(20,20,16,.5)', '#d9a24a', '#8f9584', '#77735c'],
      letras: { papel: 'rgba(206,210,192,.8)', tinta: '#1c211b', cont: '#1f251e', mar: '#39403a', ponto: '#d8dcc9', forte: '#c98a2e', bar: '#c98a2e' },
      forma: { mar: .1, serra: 1.7, relevo: 1.5, gelo: false, vulcoes: 0, gente: .6, rios: .5 },
      ceu: {
        fundo: ['#7f8678', '#2a2f29'], ar: '#c9cfba', estrelas: 0, luz: [-.2, .8, .5], sombra: .75,
        // o facho do farol, por trás
        tela: (g, L, A, x, y, R) => { g.translate(x + R * .62, y - R * .98); g.globalCompositeOperation = 'lighter'; for (const [a, c] of [[-.28, .5], [2.86, .3]]) { const d = g.createRadialGradient(0, 0, 0, 0, 0, R * 2.4); d.addColorStop(0, `rgba(255,206,120,${c})`); d.addColorStop(1, 'rgba(255,190,100,0)'); g.fillStyle = d; g.beginPath(); g.moveTo(0, 0); g.arc(0, 0, R * 2.4, a - .075, a + .075); g.fill(); } g.globalCompositeOperation = 'source-over'; g.rotate(.56); g.fillStyle = '#1d221d'; g.beginPath(); g.moveTo(-R * .036, R * .2); g.lineTo(-R * .02, 0); g.lineTo(R * .02, 0); g.lineTo(R * .036, R * .2); g.fill(); g.fillRect(-R * .03, -R * .006, R * .06, R * .012); g.fillRect(-R * .02, -R * .05, R * .04, R * .008); g.fillStyle = '#ffdc96'; g.fillRect(-R * .014, -R * .042, R * .028, R * .036); },
        // bancos de bruma na frente: a metade de baixo do planeta não chega a aparecer
        frente: (g, L, A, x, y, R, S) => { for (let i = 0; i < 6; i++) { const b = y + R * (.06 + i * .19), f = S() * 9, c = [176 - i * 9, 182 - i * 9, 165 - i * 9], h = R * .16, d = g.createLinearGradient(0, b - h, 0, b + R * .5); d.addColorStop(0, `rgba(${c},0)`); d.addColorStop(.28, `rgba(${c},${.34 + i * .12})`); d.addColorStop(1, `rgba(${c},${Math.min(1, .5 + i * .13)})`); g.fillStyle = d; g.beginPath(); g.moveTo(0, A); for (let k = 0; k <= 60; k++) { const q = k / 60; g.lineTo(q * L, b - h * .5 + Math.sin(q * 7 + f) * R * .05 + Math.sin(q * 17 + f * 2.3) * R * .022 + Math.sin(q * 41 + f) * R * .008); } g.lineTo(L, A); g.fill(); } }
      },
      luz: { hora: 6.8, nevoa: .3, dentro: .45 },
      gov: ['Vigília de ', 'Espera de ', 'Passagem de ', 'Margem de '],
      som: [[['Des', 'Quase', 'Entre', 'Sem', 'Tar', 'Ador', 'Mei', 'Lon', 'Som', 'Cala'], ['vão', 'porto', 'volta', 'lume', 'dia', 'mecida', 'ponte', 'jura', 'breira', 'gem']], [['Porto ', 'Barra ', 'Ponta ', 'Marco ', 'Pedra ', 'Banco ', 'Farol ', 'Cancela ', 'Curva ', 'Passo '], ['Último', 'da Senha', 'do Aceno', 'Cego', 'da Demora', 'do Cão', 'Mudo', 'da Fila', 'do Lenço', 'Sem Nome']]],
      bares: ['da Espera', 'do Próximo', 'da Senha 9', 'do Café Frio', 'do Barqueiro', 'da Luz Acesa', 'da Mala Pronta', 'do Quase', 'da Plataforma', 'do Até Já'],
      terras: ['A Beira', 'Serra do Aceno', 'Terra de Ninguém Ainda', 'Costa Apagada', 'O Corredor', 'Alto da Demora', 'Ossatura', 'A Escada', 'Chão Raso', 'Degrau'], mares: ['A Bruma', 'Bruma Funda', 'O Branco', 'Bruma dos Barcos', 'Bruma Parada', 'O Sem Fundo', 'Bruma do Farol', 'Véu Baixo', 'Bruma Velha'],
      tinta: (g, o) => { if (o.z > 10.5) return; g.globalCompositeOperation = 'lighter'; for (const q of o.lugares) { const c = [['255, 186, 84', .9], ['240, 172, 76', .5], 0][q.k]; if (!c || o.z < 3 && q.k > 1) continue; const r = Math.max([2600, 800, 0][q.k] / o.p, [3.6, 2, .8][q.k] * o.n / 256); let dx = q.x - o.x0 - o.n * o.p / 2; dx -= Math.round(dx / o.W) * o.W; const x = dx / o.p + o.n / 2, y = (q.y - o.y0) / o.p; if (x < -r || y < -r || x > o.n + r || y > o.n + r) continue; const d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, `rgba(${c[0]},${c[1]})`); d.addColorStop(.22, `rgba(${c[0]},${c[1] * .42})`); d.addColorStop(1, `rgba(${c[0]},0)`); g.fillStyle = d; g.fillRect(x - r, y - r, r * 2, r * 2); } }, // um farol por cidade
      mesa: {
        matas: { arvore_queimada: 3, pinheiro: .6, pedrinhas: 1, arbusto: .3 },
        tema: {
          peca: { cor: ['#2c3634', '#c4cec6'], forca: .6, borda: ['#dfe8e0', .2] }, mat: { 0: { t: 1, c: ['#434a40', '#59604f', '#737967', '#8b8f7c'], p: [.6, .5, 0, 0] }, 1: ['#2f382f', '#475044', '#626b59', '#7d8468'], 2: ['#33322c', '#4c4a40', '#67645a', '#7f7c70'], 3: ['#7c8073', '#989c8c', '#b4b8a6', '#66695c'], 4: ['#6a6e64', '#82867a', '#9a9e90', '#454941'], 5: ['#2c302d', '#3b403b', '#4e534c', '#22261f'], 8: ['#262a28', '#454a45', '#6a6f67', '#4c5a44'] },
          agua: ['#b4b9a8', '#8f9584', '#5f665b'], espuma: '#d2d6c6', nevoaCor: '#a9ae9b', sol: ['#e6dfc2', 1.35], ceu: ['#aab29f', .95], lua: ['#97a08c', .8], arte: { tinta: '#1c211b', sombra: '#2c332b', brilho: '#ffd488', sat: .55, contraste: .98, grao: .03, vinheta: .34 }
        }
      },
      pele: (a, o, u) => { const b = 5 * o.x, n = u.nf(b + 3, 5 * o.y, 7 * o.z, 1, 4), f = u.nf(4 * o.x + n * .8, 4 * o.y + 9, 11 * o.z + n, 1, 3), t = o.L <= 0 ? 1 : u.sua(.13, 0, o.L + n * .09 + o.S * .06), k = 1 + f * .3; for (let i = 0; i < 3; i++) a[i] += ([170, 175, 158][i] * k - a[i]) * t; }
    },

    // O mesmo planeta visto do outro lado, como negativo de foto: o mar é a luz e a terra é a sombra. O que brilha é onde mora alguém.
    // Sem `forma`, `som`, `gov` nem `bares`, de propósito: qualquer um deles mudaria as cidades de lugar ou de nome.
    {
      id: 'espiritual', nome: 'Plano espiritual', frase: 'As mesmas cidades, acesas por todo mundo que já morou nelas.', semente: 'mesma',
      mora: ['os antigos moradores, na mesma janela', 'guardiões de nascente, de esquina e de árvore velha', 'gente viva que está dormindo e não sabe', 'aquilo que se alimenta de cidade sem luz'],
      cor: { campo: '#2b2458', campo2: '#362c66', mata: '#1b2a52', selva: '#163050', rocha: '#4a3b86', rocha2: '#a99be0', areia: '#6f66b4', neve: '#6d68b8', gelo: '#e8efff', deserto: '#43285c', deserto2: '#552f63', cinza: '#160f2e', papel: '#cfc6f2', mar1: '#fffaf0', mar2: '#f3ead9', mar3: '#c9cdf0', tinta: '#fffdf2', divisa: '#8f7ff0' },
      tons: ['#3a2c78', '#2a3a78', '#4a2f7a', '#24447a', '#55357f', '#33308a', '#43407e', '#2c2a68', '#5a3a78', '#27356c'],
      fio: ['rgba(200,214,255,.35)', '#eaf2ff', 'rgba(255,190,90,.30)', '#ffd98a', '#e4ecfb', '#e8c27c'],
      letras: { papel: 'rgba(24,18,56,.86)', tinta: '#fff6dc', cont: '#ffe7ae', mar: '#2c2470', marBorda: 'rgba(255,250,236,.8)', ponto: '#fff3cf', forte: '#ff9e3d', bar: '#ffd98a' },
      ceu: {
        fundo: ['#1b1546', '#05040f'], ar: '#ffe9b8', estrelas: 1.4, sombra: .5,
        // véus que se abrem em leque atrás do planeta
        tela: (g, L, A, x, y, R, S) => { g.translate(x, y); g.globalCompositeOperation = 'lighter'; g.filter = `blur(${R * .035}px)`; for (let i = 0; i < 26; i++) { const a = -1.571 + (S() - .5) * 4.4, w = .02 + S() * .07, h = R * (1.3 + S() * 1.1), d = g.createRadialGradient(0, 0, R * .9, 0, 0, h), c = S() < .55 ? '255,226,160' : '150,140,255'; d.addColorStop(0, `rgba(${c},.20)`); d.addColorStop(1, `rgba(${c},0)`); g.fillStyle = d; g.beginPath(); g.moveTo(Math.cos(a - w) * R * .8, Math.sin(a - w) * R * .8); g.lineTo(Math.cos(a - w * 2.4) * h, Math.sin(a - w * 2.4) * h); g.lineTo(Math.cos(a + w * 2.4) * h, Math.sin(a + w * 2.4) * h); g.lineTo(Math.cos(a + w) * R * .8, Math.sin(a + w) * R * .8); g.fill(); } },
        // de cada cidade sobe um fio de luz, mais alto quanto maior ela é
        preso: (g, o) => { g.globalCompositeOperation = 'lighter'; g.lineCap = 'round'; for (const q of o.lugares || []) { if (q.k > 1) continue; const lo = q.x / 262144 * 6.28318 - 3.14159, la = Math.atan(Math.sinh(3.14159 * (1 - q.y / 131072))), h = (q.k ? .05 : .2) + ((q.x * 7 + q.y * 13) % 97) / 97 * (q.k ? .07 : .16), a = o.poe(lo, la, 1), b = o.poe(lo, la, 1 + h); if (a[2] < -.12) continue; const v = q.k ? .5 : .95, d = g.createLinearGradient(a[0], a[1], b[0], b[1]); d.addColorStop(0, `rgba(255,222,150,${v})`); d.addColorStop(.4, `rgba(255,214,150,${v * .45})`); d.addColorStop(1, 'rgba(190,176,255,0)'); g.strokeStyle = d; g.lineWidth = (q.k ? .9 : 1.9) * o.u; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); } }
      },
      luz: { hora: 21, nevoa: .1, dentro: .85 },
      terras: ['América do Outro Lado', 'Atlântida Acesa', 'A Lemúria', 'Austral dos Antigos', 'Boreal Serena', 'Meridiana Funda', 'Pangeia Primeira', 'Antares', 'Além-Mar', 'A Celeste'], mares: ['Mar de Luz', 'Oceano Claro', 'Mar dos Que Partiram', 'Mar do Fôlego', 'Oceano Brando', 'Mar de Dentro', 'Mar do Canto', 'Golfo da Alva', 'Mar das Velas'],
      tinta: (g, o) => { if (o.z > 10.5) return; g.globalCompositeOperation = 'lighter'; for (const q of o.lugares) { const c = [['255, 224, 150', .95], ['255, 196, 104', .8], ['255, 206, 130', .5]][q.k]; if (!c || o.z < 3 && q.k > 1) continue; const r = Math.max([5200, 2100, 620][q.k] / o.p, [3.6, 2, .8][q.k] * o.n / 256); let dx = q.x - o.x0 - o.n * o.p / 2; dx -= Math.round(dx / o.W) * o.W; const x = dx / o.p + o.n / 2, y = (q.y - o.y0) / o.p; if (x < -r || y < -r || x > o.n + r || y > o.n + r) continue; const d = g.createRadialGradient(x, y, 0, x, y, r); d.addColorStop(0, `rgba(${c[0]},${c[1]})`); d.addColorStop(.22, `rgba(${c[0]},${c[1] * .42})`); d.addColorStop(1, `rgba(${c[0]},0)`); g.fillStyle = d; g.fillRect(x - r, y - r, r * 2, r * 2); } },
      mesa: {
        tema: {
          climas: .65,
          // a mesma rua, no avesso: chão escuro, e a rua com o ouro dos fios que se veem do alto
          mat: { 0: ['#2b2c66', '#3d3e82', '#5a59a4', '#a49cec'], 1: ['#1e3c66', '#2d5484', '#4672a4', '#93c0ea'], 2: ['#2e1a48', '#472a66', '#654088', '#8f6fb8'], 3: ['#6f66b4', '#918ad0', '#b8b2ec', '#564c98'], 4: ['#b8aee6', '#d2caf4', '#ebe6ff', '#7a6cc0'], 5: ['#a08a6c', '#b8a283', '#d2bf9e', '#7c6850'], 8: ['#332a68', '#5c50a0', '#a298e0', '#5f86c8'], 6: ['#5a3a78', '#7d569c', '#a47ec0', '#33204c'] },
          agua: ['#fffaf0', '#efe6e2', '#b9bdf0'], espuma: '#ffffff', nevoaCor: '#8f8ad0', sol: ['#d9ccff', 1.7], ceu: ['#a094f0', 1.1], lua: ['#b4a8ff', 1.5], peca: { cor: ['#1d1656', '#d9ccff'], forca: .72, borda: ['#fff0c4', .55] }, lampada: [3.4], arte: { tinta: '#120c34', traco: .3, sombra: '#1c1450', brilho: '#ffe2a0', sat: 1, contraste: 1.08, grao: .01, vinheta: .3 }
        }
      },
      // cristas de serra claras, e no mar as ondas que saem da costa
      pele: (a, o, u) => { const m = (r, g, b, t) => { a[0] += (r - a[0]) * t; a[1] += (g - a[1]) * t; a[2] += (b - a[2]) * t; }; if (o.L > 0) { m(196, 180, 246, u.sua(.45, .95, o.S) * .5); m(255, 244, 214, Math.exp(-o.d * o.d / 7) * .6); } else { const q = Math.pow(.5 + .5 * Math.cos(o.L * 95), 5) * u.sua(-.22, -.03, o.L) * u.sua(-.004, -.03, o.L) * .5; m(150, 150, 226, q); } }
    },

    // Um arquipélago no ar. Não há chão embaixo: a ilha dura enquanto alguém sonha com ela.
    {
      id: 'sono', nome: 'O Sono', frase: 'Você chega atrasado à prova, de pijama, e a escola fica numa ilha que voa.',
      mora: ['gente dormindo, de passagem', 'a professora que nunca se aposenta', 'bichos que falam só o necessário', 'o acordador, que ninguém gosta de encontrar'],
      cor: { campo: '#f2a48c', campo2: '#f7c39a', mata: '#c8557a', selva: '#a53f74', rocha: '#8a5a9a', rocha2: '#e0b4d6', areia: '#ffe6bd', neve: '#fff1ea', gelo: '#ffd9e0', deserto: '#f6b36e', deserto2: '#ea8e63', cinza: '#5f3a6b', papel: '#ffe9d2', mar1: '#3fa9ad', mar2: '#27809a', mar3: '#1b4a77', tinta: '#5a2a5c', divisa: '#b0347a' },
      tons: ['#f6b08c', '#f29aa0', '#f9cf9c', '#e88aa6', '#f5bf8a', '#eda4c0', '#fbd9ae', '#e59a8c', '#f2a6b4', '#f7c6a4'],
      fio: ['rgba(70,30,90,.35)', '#7fe0d6', 'rgba(90,40,90,.35)', '#fff0c9', '#4fb8b4', '#f6cfa6'],
      letras: { papel: 'rgba(255,240,226,.88)', tinta: '#4a1f50', cont: '#7a2466', mar: '#dffaf2', ponto: '#fff3e2', forte: '#d6336c', bar: '#ffb84d' },
      forma: { serra: .8, gelo: false, vulcoes: 0, gente: .8, molda: (B, x, y, z, u) => { const w = u.n3(x * 3 + 5, y * 3, z * 3) * .16, r = u.nf(x * 1.5 + w + 21, y * 1.5 + w, z * 1.5 + 8, 3.1, 2); B[0] = r * 1.15 - .17 + .12 * u.n3(x * 1.2, y * 1.2 + 40, z * 1.2); B[1] = u.sua(.12, .5, B[0]) * .9 * u.sua(-.3, .3, u.n3(x * 7, y * 7 + 30, z * 7)); } },
      vaza: true,
      ceu: {
        fundo: ['#3a7f9c', '#1c2458'], ar: 0, estrelas: .5, sombra: .45,
        // lua deitada feito rede, e nuvem de algodão com base reta
        tela: (g, L, A, x, y, R, S) => { const a = x + R * 1.02, b = y - R * .92, r = R * .4; g.save(); g.beginPath(); g.arc(a, b, r, 0, 7); g.arc(a + r * .34, b - r * .3, r * .86, 0, 7, true); g.fillStyle = '#ffe6bd'; g.fill('evenodd'); g.restore(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.arc(a + r * .34, b - r * .3, r * .86, 0, 7); g.fill(); g.globalCompositeOperation = 'source-over'; for (let i = 0; i < 9; i++) { const nx = S() * L, ny = A * (.55 + S() * .42), w = R * (.25 + S() * .5), c = S() < .5 ? '255,190,190' : '255,220,196'; g.fillStyle = `rgba(${c},${.22 + S() * .3})`; g.beginPath(); g.moveTo(nx - w, ny); for (let k = 0; k <= 5; k++) g.arc(nx - w + (k + .5) * w / 3, ny, w * (.16 + .16 * Math.sin((k + .5) / 6 * 3.14) + S() * .05), 3.1416, 0); g.closePath(); g.fill(); } }
      },
      luz: { hora: 18.1, nevoa: 0, dentro: .35 },
      gov: ['Sonho de ', 'Cochilo de ', 'Travesseiro de ', 'Nuvem de '],
      som: [[['Nana', 'Lulu', 'Sono', 'Embalo', 'Dormi', 'Ronca', 'Luni', 'Vagalu', 'Pluma', 'Boce'], ['lândia', 'nha', 'mel', 'voa', 'zinha', 'dor', 'lume', 'perto', 'leve', 'jada']], [['Escada ', 'Quintal ', 'Corredor ', 'Porta ', 'Quarto ', 'Elevador ', 'Piscina ', 'Escola ', 'Janela ', 'Telhado '], ['Sem Fim', 'de Novo', 'do Avesso', 'Que Voa', 'da Infância', 'Errado', 'Azul', 'de Ontem', 'Dentro do Mar', 'Trocado']]],
      bares: ['do Pijama', 'da Meia Trocada', 'do Carneiro 100', 'da Soneca', 'do Leite Morno', 'do Dente Mole', 'da Coberta', 'do Cuco', 'do Tapete', 'da Queda'],
      terras: ['Sesta', 'O Colo', 'O Voo', 'Quase', 'Lençol', 'Fofura', 'Pirraça', 'Pijama', 'Cafuné', 'Pio'], mares: ['O Alto', 'Céu de Baixo', 'A Queda', 'Mar de Lençol', 'O Fundo do Quarto', 'Céu das Pipas', 'O Vão', 'Mar de Fôlego', 'Céu Morno'],
      mesa: {
        matas: { folhagem: 2.4, arvore_selva: 1.6, palmeira: 1.2, flores: 2.2, arbusto: 1 },
        tema: {
          peca: { cor: ['#54348c', '#ffe2da'], forca: .5, borda: ['#fff4d8', .3] }, mat: { 0: ['#f2ab9c', '#f5b5a4', '#f8c0ac', '#fcd6b8'], 1: ['#cc7098', '#dd8ba4', '#eea8b2', '#ffd8bc'], 2: ['#8a4a86', '#a8689c', '#c890b8', '#e0b4d0'], 3: ['#f2cf9c', '#ffe4b8', '#fff4d8', '#d8a878'], 4: ['#cdb6ec', '#e2d0f8', '#f4e8ff', '#9a7cc4'], 5: ['#8d86c2', '#a099d0', '#b5afde', '#766eb0'], 8: ['#7a4a8c', '#a878b4', '#dcb0d8', '#6ab0a8'] },
          agua: ['#c4f6e4', '#5cc8c0', '#2a6fa4'], espuma: '#fff3e2', nevoaCor: '#ffc4c0', sol: ['#ffcfae', 2.1], ceu: ['#e0a4d8', .95], lua: ['#b79cff', 1.2], arte: { tinta: '#5a2a5c', sombra: '#5a2f8a', brilho: '#ffe6bd', sat: 1.08, contraste: .98, grao: 0, vinheta: .12 }
        }
      },
      // no vão não há mar: só a borda da ilha, que mostra a raiz de terra embaixo, e o resto é céu
      pele: (a, o, u) => { if (o.L > 0) return; const n = u.nf(o.x * 3, o.y * 3, o.z * 8 + 4, 1.6, 4), p = u.sua(-.075 + n * .03, -.05 + n * .03, o.L), s = u.sua(-.06, 0, o.L); if (o.zoom > 9) { return; } a[0] = 74 + 74 * s; a[1] = 34 + 36 * s; a[2] = 96 + 30 * s; a[3] = 255 * Math.max(p, u.sua(9, 6.5, o.zoom) < 1 ? 1 - u.sua(9, 6.5, o.zoom) : 0); }
    },

    // A cópia que as máquinas guardam: costa em linha reta, curvas de nível, tudo cotado. Planta de engenheiro, não neon.
    {
      id: 'reflexo', nome: 'O Reflexo', frase: 'A cópia que as máquinas fizeram do mundo, um pouco mais arrumada que o original.',
      mora: ['perfis de quem apagou a conta', 'mapas que se corrigem sozinhos', 'a voz da rota, que tem opinião', 'erros antigos, já com nome e endereço'],
      cor: { campo: '#e9eff8', campo2: '#dbe5f3', mata: '#b7cbe8', selva: '#a5bfe4', rocha: '#c2d0e6', rocha2: '#ffffff', areia: '#ffffff', neve: '#ffffff', gelo: '#5f8fe6', deserto: '#f3f0ea', deserto2: '#e6dfd2', cinza: '#8fa8cf', papel: '#ffffff', mar1: '#2f66dc', mar2: '#1f4cc0', mar3: '#15369a', tinta: '#0f2a80', divisa: '#ff5a36' },
      tons: ['#e3ebf8', '#d6e2f5', '#f1f4fa', '#cbdaf2', '#e8e9f2', '#dce9fb', '#c4d5f0', '#eef1f8', '#d2def0', '#e0e6f4'],
      fio: ['rgba(15,42,128,.25)', '#2f66dc', 'rgba(15,42,128,.35)', '#ff8a5c', '#2f66dc', '#c2d0e6'],
      letras: { papel: 'rgba(255,255,255,.92)', tinta: '#0f2a80', cont: '#15369a', mar: '#d5e3ff', ponto: '#ffffff', forte: '#ff5a36', bar: '#ffb48f' },
      // a conta da terra só é feita nos cantos de uma malha de triângulos; no meio é linha reta
      forma: {
        // o planeta é um sólido de faces planas: cada ponto vai até a face mais próxima
        casca: (x, y, z, u) => { let F = u.guarda.faces; if (!F) { F = u.guarda.faces = []; for (let i = 0; i < 26; i++) { const h = 1 - (i + .5) / 13, r = Math.sqrt(1 - h * h), a = i * 2.39996 + .4; F.push([r * Math.cos(a), r * Math.sin(a), h]); } } let m = 0; for (const f of F) m = Math.max(m, x * f[0] + y * f[1] + z * f[2]); return .93 / m; },
        gelo: false, vulcoes: 0, rios: .5, molda: (B, x, y, z, u) => {
          const N = 40, P = Math.PI, G = u.guarda, H = N * .5, v = (Math.asin(u.lim(z, -1, 1)) / P + .5) * H * .87 * 1.1547, j = Math.floor(v), b = v - j, t = (Math.atan2(y, x) / P + 1) / 2 * N, k0 = (j & 1) * .5, k1 = .5 - k0, i0 = Math.floor(t - k0), f0 = t - k0 - i0, i1 = Math.floor(t - k1), f1 = t - k1 - i1;
          const pt = (i, j) => { i = ((i % N) + N) % N; const c = u.sem + '.' + i + '.' + j; if (G[c]) return G[c]; const la = (j / (H * .87 * 1.1547) - .5) * P, lo = (i + (j & 1) * .5) / N * 2 * P - P, h = Math.cos(la), X = h * Math.cos(lo), Y = h * Math.sin(lo), Z = Math.sin(la); return G[c] = [(u.nf(X + 7.3, Y + 3.1, Z + 5.7, 1.5, 3) - .03) * 2.2 - .5 * u.sua(1.1, 1.45, Math.abs(la)), u.sua(.1, .5, u.n3(X * 3 + 60, Y * 3, Z * 3))]; };
          let A, C, E, a, c, e; if (f0 >= b * .5 && f0 <= 1 - b * .5) { A = pt(i0, j); C = pt(i0 + 1, j); E = pt(k0 ? i0 + 1 : i0, j + 1); e = b; c = f0 - b * .5; } else { A = pt(i1, j + 1); C = pt(i1 + 1, j + 1); E = pt(k1 ? i1 + 1 : i1, j); e = 1 - b; c = f1 - (1 - b) * .5; } a = 1 - c - e;
          B[0] = A[0] * a + C[0] * c + E[0] * e; B[1] = (A[1] * a + C[1] * c + E[1] * e) * u.sua(0, .25, B[0]) * .8;
        }
      },
      ceu: {
        fundo: ['#2554c4', '#1a3f9f'], ar: 0, estrelas: 0, sombra: .42,
        // a folha: malha, eixo, círculo de construção e cotas
        tela: (g, L, A, x, y, R) => { const li = (a, c = .35, w = 1) => { g.strokeStyle = `rgba(214,228,255,${c})`; g.lineWidth = w; g.beginPath(); a.forEach((p, i) => g[i % 2 ? 'lineTo' : 'moveTo'](p[0], p[1])); g.stroke(); }, e = R / 8, m = [], M5 = []; for (let i = -40; i <= 40; i++) { (i % 5 ? m : M5).push([x + i * e, 0], [x + i * e, A], [0, y + i * e], [L, y + i * e]); } li(m, .09); li(M5, .2); g.setLineDash([14, 5, 3, 5]); li([[x - R * 1.5, y], [x + R * 1.5, y], [x, y - R * 1.2], [x, y + R * 1.2]], .6); g.setLineDash([5, 5]); g.strokeStyle = 'rgba(214,228,255,.6)'; g.beginPath(); g.arc(x, y, R * 1.06, 0, 7); g.stroke(); g.setLineDash([]); g.strokeStyle = 'rgba(255,138,92,.95)'; g.fillStyle = '#ff8a5c'; const cx = x - R * 1.2; li([[cx - 10, y - R], [x, y - R], [cx - 10, y + R], [x, y + R]], .45); g.strokeStyle = '#ff8a5c'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(cx, y - R); g.lineTo(cx, y + R); for (const s of [-1, 1]) { g.moveTo(cx - 6, y + s * R + 6); g.lineTo(cx + 6, y + s * R - 6); } g.stroke(); g.save(); g.translate(cx - 9, y); g.rotate(-1.5708); g.font = `500 ${Math.max(11, R * .045)}px "Alegreya Sans",sans-serif`; g.textAlign = 'center'; g.fillText('12.742 km (conferir)', 0, 0); g.restore(); for (let i = 0; i < 72; i++) { const a = i / 72 * 6.28318, k = i % 6 ? 1.09 : 1.12; li([[x + Math.cos(a) * R * 1.06, y + Math.sin(a) * R * 1.06], [x + Math.cos(a) * R * k, y + Math.sin(a) * R * k]], .55); } }
      },
      luz: { hora: 12, nevoa: 0, dentro: .6 },
      gov: ['Região ', 'Zona ', 'Camada ', 'Índice '],
      som: [[['Nó', 'Eco', 'Vetor', 'Pixe', 'Cópia', 'Índi', 'Matri', 'Ping', 'Soma', 'Luga'], ['ria', 'polis', 'landa', 'zeiro', 'nópolis', 'cema', 'val', 'dor', 'réu', 'rinho']], [['Santa ', 'São ', 'Vila ', 'Porto ', 'Nova ', 'Alto ', 'Barra ', 'Lagoa ', 'Monte ', 'Campo '], ['Cópia', 'Versão', 'Rascunho', 'Sem Título', 'Dois', 'Arquivo', 'Espelho', 'Prévia', 'Modelo', 'Padrão']]],
      bares: ['Sem Sinal', 'da Versão 2', 'do Aceito Tudo', 'da Senha Esquecida', 'do Recarregar', 'do Robô Manso', 'da Aba Aberta', 'do Rascunho', 'Tente Mais Tarde', 'da Nuvem'],
      terras: ['Terra 1', 'Terra 1 (cópia)', 'Continente Sem Título', 'Novo Continente', 'Terra Final', 'Terra Final Mesmo', 'Rascunho Sul', 'Camada 3', 'Bloco Norte', 'Teste'], mares: ['Fundo Azul', 'Mar Não Carregado', 'Área Livre', 'Oceano Padrão', 'Mar de Exemplo', 'Margem', 'Mar Vazio', 'Fora da Folha', 'Mar Reservado'],
      mesa: {
        matas: { cerca_viva: 1, arvore: 2, pinheiro: 2 },
        tema: {
          peca: { cor: ['#1a44b4', '#ffffff'], forca: .88, borda: ['#1f4cc0', .6] }, // gramado que é malha de projeto, rua azul de planta
          mat: { 0: { t: 4, c: ['#e2eaf8', '#edf2fb', '#f8faff', '#9db8ea'], p: [2, 2, .018, 0] }, 1: { t: 4, c: ['#c2d3f0', '#d0def5', '#e0eafa', '#7f9fdc'], p: [4, 4, .03, 0] }, 2: ['#b8c8e6', '#c8d5ee', '#d8e2f5', '#a4b6da'], 3: ['#f0f2f8', '#fafbff', '#ffffff', '#d2dcf0'], 4: ['#a8c2f0', '#b9cff5', '#cbdcf9', '#2f66dc'], 5: ['#1f4cc0', '#2658cc', '#3166d8', '#1a40a4'], 8: ['#a9bfe8', '#cddaf4', '#ffffff', '#8fb0ea'], 6: ['#d8e2f5', '#e6edfa', '#f4f7fd', '#5f88dc'], 7: ['#e2eaf8', '#f0f4fc', '#ffffff', '#5f88dc'] },
          agua: ['#9fc0ff', '#2f66dc', '#15369a'], espuma: '#ffffff', nevoaCor: '#dbe6fb', sol: ['#ffffff', 1.45], ceu: ['#b4caff', .8], lua: ['#7f9dff', 1.2], arte: { tinta: '#0f2a80', traco: .9, sombra: '#1f4cc0', brilho: '#ffffff', sat: .62, contraste: 1.06, grao: 0, vinheta: .05 }
        }
      },
      // curvas de nível e a malha de graus
      pele: (a, o, u) => { const m = (r, g, b, t) => { a[0] += (r - a[0]) * t; a[1] += (g - a[1]) * t; a[2] += (b - a[2]) * t; }, g = Math.max(Math.abs(o.L / (o.d || 1e-6)), 1e-7), s = o.zoom < 4 ? .11 : o.zoom < 7 ? .055 : .0275, q = Math.abs(((o.L / s) % 1 + 1.5) % 1 - .5) * s / g, W = 262144, p = W / Math.pow(2, o.zoom) / 256, r = W / Math.pow(2, Math.max(4, Math.floor(o.zoom) + 2)), e = Math.min(Math.abs(((o.X / r) % 1 + 1.5) % 1 - .5), Math.abs(((o.Y / r) % 1 + 1.5) % 1 - .5)) * r / p, t = o.L > 0; if (o.zoom < 11) { t ? m(88, 124, 206, (1 - u.sua(.4, 1.3, q)) * .55) : m(150, 184, 255, (1 - u.sua(.4, 1.3, q)) * .4); t ? m(47, 102, 220, (1 - u.sua(.3, 1.1, e)) * .2) : m(213, 227, 255, (1 - u.sua(.3, 1.1, e)) * .24); } }
    }
  ];
})(window.M);
