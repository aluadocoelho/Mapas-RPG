/* Ambientes: neve, deserto, selva e vulcão. Valem para o mapa inteiro ou para uma região. */
M.parte(function (M) {
  'use strict';
  const G = (c, p) => ({ t: 0, c, p }), T = (c, p) => ({ t: 1, c, p }), A = (c, p) => ({ t: 2, c, p }), R = (c, p) => ({ t: 7, c, p }), N = (c, p) => ({ t: 8, c, p }), C = (c, p) => ({ t: 9, c, p });
  M.POR_C = 2;                                                    // amostras de ambiente por quadrado
  M.CLIMA_ORD = ['neve', 'deserto', 'selva', 'vulcao'];           // ordem dos canais em m.clima
  // mat: base, mato, terra, areia, rocha, topo. poe: quanto cobre estrada e calçada. cobre: quanto e com que cor cobre as peças. neve: altura em que vira topo
  M.CLIMAS = {
    neve: {
      nome: 'Neve', dica: 'Tudo branco, água gelada', chao: ['Neve', 'Capim gelado', 'Terra gelada', 'Gelo'], poe: .36, cobre: [.84, '#eef4fa'], topo: 1.7, dens: .8,
      mat: [N(['#b4c4d4', '#e2eaf0', '#ffffff', '#ffffff'], [.9, 0, 0, 0]), G(['#6f8078', '#a3b2aa', '#dbe5e5', '#c9c6a8'], [1.0, .9, .05, .5]), T(['#57504a', '#827a73', '#b9b6b2', '#dfe6ec'], [.5, .6, 0, 0]), N(['#8db2c8', '#b7d3e2', '#e4f3f9', '#ffffff'], [.3, 0, 0, 0]), R(['#444b54', '#77818c', '#b3bdc7', '#e6edf3'], [.6, 0, 0, 0]), N(['#a9bccf', '#dfe8ef', '#ffffff', '#ffffff'], [1.1, 0, 0, 0])],
      agua: ['#d3e8ef', '#84b4c8', '#2c5d76'], espuma: '#ffffff', nevoa: '#e6edf2', cai: ['Neve caindo', '#ffffff'],
      troca: { arv: { pinheiro: 5, arvore_seca: 1.2 }, moita: { arbusto: .4, pinheiro: .2 }, flor: {}, junco: { gelo: .5, pedrinhas: .4 } }, matas: ['Pinheiral Branco', 'Mata Gelada', 'Bosque do Inverno', 'Pinheiros do Norte'], mata: ['Pinheiral', 'Pinheiros cobertos de neve']
    },
    deserto: {
      nome: 'Deserto', dica: 'Dunas, cactos e oásis', chao: ['Areia', 'Capim seco', 'Terra rachada', 'Areia clara'], poe: .42, cobre: [.34, '#e0b878'], topo: 99, dens: .42,
      mat: [A(['#bd8649', '#d9a965', '#efcb8b', '#a5784a'], [.26, 0, .6, 0]), G(['#8f7a42', '#b29a58', '#d2bc7a', '#8b9a52'], [1.0, .9, .05, .5]), T(['#8a5333', '#b07248', '#cf9666', '#c9a785'], [.8, .7, 0, 0]), A(['#d3a76c', '#e9c98f', '#f8e3b6', '#bd935f'], [.1, 0, .6, 0]), R(['#824a2c', '#b27047', '#dba075', '#c98757'], [.5, 0, 0, 0]), A(['#b87f46', '#d4a05e', '#ecc583', '#a07040'], [.26, 0, .6, 0])],
      agua: ['#93d6bd', '#2f9f9b', '#0f5e6d'], espuma: '#f5edcf', nevoa: '#e8cf9f',
      troca: { arv: { cacto: 3, cacto_bola: 1, agave: 1, arvore_seca: .5 }, moita: { agave: 1.2, cacto_bola: .6 }, flor: { pedrinhas: .4 }, junco: { palmeira: .5, agave: .5 }, lenha: { arvore_seca: .3 } }, matas: ['Vale dos Cactos', 'Campo de Agaves', 'Espinheiro', 'Terra Seca'], mata: ['Cactos', 'Cactos, agaves e pedra']
    },
    selva: {
      nome: 'Selva', dica: 'Mata densa e úmida', chao: ['Folhagem baixa', 'Mato fechado', 'Barro', 'Areia'], poe: .22, cobre: [.2, '#56743a'], topo: 99, dens: 1.5,
      mat: [G(['#24451d', '#3b6529', '#618d39', '#93b04a'], [1.2, .5, .05, .5]), G(['#15331a', '#275626', '#4a8138', '#9cc04a'], [1.35, .9, .08, .8]), T(['#39291b', '#5b4129', '#80603d', '#6d7b3d'], [.6, .8, 0, 0]), A(['#9c8b5a', '#bfaa74', '#dac995', '#857448'], [.12, 0, .6, 0]), R(['#363d33', '#616b56', '#949d80', '#4d7a37'], [.6, .1, 0, 0]), R(['#33402e', '#5a6b4a', '#8a9a6e', '#4a8035'], [.6, .1, 0, 0])],
      agua: ['#7fa873', '#2f6f55', '#103a34'], espuma: '#dfe9c6', nevoa: '#cfdcc0',
      troca: { arv: { arvore_selva: 4.5, palmeira: 1.6, folhagem: 2.6 }, moita: { folhagem: 3 }, flor: { folhagem: .5, flores: .8 }, junco: { junco: 1, folhagem: 1 } }, matas: ['Selva Funda', 'Mata das Onças', 'Verde Sem Fim', 'Selva do Silêncio'], mata: ['Selva fechada', 'Copas enormes e folhagem']
    },
    vulcao: {
      nome: 'Vulcão', dica: 'Cinza, pedra negra e lava', chao: ['Cinza e rocha', 'Escória', 'Terra queimada', 'Cinza fina'], poe: .36, cobre: [.55, '#6f6965'], topo: 99, dens: .5,
      mat: [T(['#2a2523', '#423a37', '#5c524d', '#756963'], [.7, .7, 0, 0]), C(['#292525', '#494241', '#6a615d', '#161313'], [16, .4, 0, 0]), T(['#38231f', '#55352c', '#78493a', '#8a7468'], [.6, .7, 0, 0]), A(['#423d3c', '#59524f', '#736b67', '#332f2e'], [.15, 0, .3, 0]), R(['#1c1919', '#373130', '#594f4d', '#713823'], [.6, 0, 0, 0]), R(['#241d1c', '#45332e', '#6a493c', '#a5482a'], [.6, 0, 0, 0])],
      agua: ['#b92406', '#f2560e', '#ffa42e'], espuma: '#2a1410', nevoa: '#6b4c42', cai: ['Cinzas caindo', '#8a817c'],
      troca: { arv: { arvore_queimada: 3, pedra_negra: 1.6 }, moita: { pedra_negra: .6, pedrinhas: .6 }, flor: {}, junco: { pedra_negra: .8 }, lenha: { arvore_queimada: .4 }, pedra: { pedra_negra: 1, pedrinhas: .6 } }, matas: ['Mata Queimada', 'Campo de Cinzas', 'Troncos Negros', 'Vale da Fuligem'], mata: ['Mata queimada', 'Troncos negros e pedra']
    }
  };
  /* Domínios sombrios: o lado ruim do mundo. Vão num canal só deles (m.sombra: qual e quanto), para o mapa sem eles continuar igual ao que era.
     Aqui o brilho do material vira luz própria: frestas, esporos, runas. luz: tinta do sol ali. bruma: cor e quanto sempre fica no ar. ar: o que flutua, cor e velocidade (negativa sobe) */
  const X = (c, p) => ({ t: 12, c, p }), O = (c, p) => ({ t: 13, c, p }), V = (c, p) => ({ t: 14, c, p });
  M.SOMBRA_ORD = ['lava', 'trevas', 'ossos', 'podre', 'fungos', 'abismo'];
  Object.assign(M.CLIMAS, {
    lava: {
      nome: 'Terra de lava', realce: [1.75, 0.62, 1.5], muro: '#7a4632', curto: 'Lava', dica: 'Basalto rachado, cinza e fogo', chao: ['Basalto em brasa', 'Escória', 'Terra queimada', 'Cinza'], poe: .3, cobre: [.42, '#4b423e'], topo: 99, dens: .62,
      mat: [X(['#1d1817', '#322927', '#4f413b', '#ff6a18'], [5, .045, .42, .9]), C(['#241d1c', '#3f312d', '#63493f', '#0f0c0c'], [15, .45, 0, 0]), T(['#30150f', '#552619', '#7d3c24', '#93674a'], [.6, .6, 0, 0]), A(['#3d3735', '#5a514d', '#776c67', '#2b2625'], [.16, 0, .3, 0]), R(['#141111', '#2c2422', '#51423c', '#8a3216'], [.5, 0, 0, 0]), X(['#2a1410', '#54251a', '#8a4026', '#ffa234'], [7, .06, .85, 1])],
      agua: ['#c42a06', '#ff6312', '#ffc048'], espuma: '#2a1410', nevoa: '#6b4030', cai: ['Chuva de cinza', '#8a817c'], luz: [1.03, .84, .72], bruma: ['#6e4030', .16], ar: ['#ff9a4a', -.55, .5],
      troca: { arv: { pinheiro_brasa: 2.6, basalto: 2.2, arvore_queimada: 1 }, moita: { fumarola: .5, pedra_negra: .7 }, flor: { fumarola: .25, pedra_negra: .2 }, junco: { basalto: .5, pedra_negra: .6 }, lenha: { arvore_queimada: .4 }, pedra: { basalto: 1, pedra_negra: 1 } }, matas: ['Campo das Brasas', 'Colunas do Forno', 'Bosque Carbonizado', 'Fole do Mundo'], mata: ['Mata em brasa', 'Troncos que ainda queimam por dentro']
    },
    trevas: {
      nome: 'Terra das trevas', realce: [1.6, 0.6, 2.7], muro: '#6a5390', curto: 'Trevas', dica: 'Magia negra, runas e árvores torcidas', chao: ['Chão amaldiçoado', 'Capim morto', 'Terra preta', 'Pó de cripta'], poe: .3, cobre: [.34, '#3a3052'], topo: 99, dens: .9,
      mat: [X(['#1a1524', '#2b233b', '#443758', '#b061ff'], [5, .026, .34, .8]), G(['#1c1728', '#352b48', '#5d4e75', '#9a7cc4'], [1.15, .95, .05, .6]), T(['#120f19', '#231c2f', '#3a3049', '#665877'], [.5, .8, 0, 0]), A(['#342c42', '#4e4460', '#6f6385', '#231d2e'], [.14, 0, .4, 0]), R(['#0f0c16', '#241d32', '#463a59', '#6a3fa6'], [.42, 0, 0, 0]), X(['#1b1429', '#382b54', '#62498c', '#d79bff'], [8, .05, .7, 1])],
      agua: ['#8a4be0', '#3a1677', '#0e0626'], espuma: '#d2a8ff', nevoa: '#5d4b8a', cai: ['Chuva de sombra', '#8f6fd0'], luz: [.80, .74, .92], bruma: ['#5b5278', .36], ar: ['#c48aff', -.32, .55],
      troca: { arv: { arvore_maldita: 4, arvore_seca: .5 }, moita: { espinheiro_negro: 1.6 }, flor: { runa_chao: .12, espinheiro_negro: .2 }, junco: { espinheiro_negro: .5 }, lenha: { arvore_maldita: .2 }, pedra: { menir_negro: .7, pedra_negra: .8 } }, matas: ['Mata Sem Lua', 'Bosque dos Sussurros', 'Galhos da Bruxa', 'Véu de Morrigan'], mata: ['Mata amaldiçoada', 'Troncos torcidos e luz errada']
    },
    ossos: {
      nome: 'Terra dos mortos', realce: [1.0, 0.06, 1.3], muro: '#eadfc4', curto: 'Ossos', dica: 'Deserto de ossos e rios de sangue', chao: ['Pó de osso', 'Ossada', 'Terra de sangue seco', 'Areia branca'], poe: .4, cobre: [.36, '#d8cbab'], topo: 99, dens: .5,
      mat: [A(['#a69c88', '#c9c0ac', '#ebe4d3', '#877d6c'], [.2, 0, .7, 0]), V(['#8f8068', '#c9bb9b', '#f0e7cf', '#5a4a3a'], [9, .7, 0, 0]), T(['#5a382c', '#866049', '#a98468', '#dccfae'], [.8, .8, 0, 0]), A(['#cbc2ae', '#e2dac8', '#f8f3e6', '#a79c86'], [.1, 0, .5, 0]), R(['#74664f', '#a6977a', '#d6caad', '#8c3f34'], [.4, 0, 0, 0]), V(['#b5a88b', '#ddd2b6', '#fbf5e4', '#7d6b55'], [12, .8, 0, 0])],
      agua: ['#b23a30', '#7a1518', '#30070a'], espuma: '#e8c4a4', nevoa: '#dccaa6', cai: ['Pó de osso ao vento', '#efe6d0'], luz: [.90, .98, 1.16], bruma: ['#d6cdbb', .14], ar: ['#f4ead2', .22, .3],
      troca: { arv: { arvore_osso: 2.2, costela: 1.1 }, moita: { ossada: 1.2 }, flor: { ossada: .3 }, junco: { ossada: .5 }, lenha: { costela: .3 }, pedra: { ossada: 1, cranio_gigante: .12 } }, matas: ['Cemitério dos Gigantes', 'Costelas do Deus Morto', 'Planície das Ossadas', 'Campo dos Sem Nome'], mata: ['Bosque de ossos', 'Costelas do tamanho de árvores']
    },
    podre: {
      nome: 'Pântano podre', realce: [1.1, 0.08, 1.5], muro: '#74733c', curto: 'Podre', dica: 'Lama, bolhas e veneno', chao: ['Limo', 'Junco apodrecido', 'Lama borbulhante', 'Lodo seco'], poe: .26, cobre: [.42, '#69752a'], topo: 99, dens: 1.1,
      mat: [O(['#1a190e', '#2e2c17', '#4b4824', '#a9ba3a'], [9, .16, .10, .8]), G(['#171c0d', '#2a3215', '#46501f', '#7f8432'], [1.35, .9, .08, .8]), O(['#1a160c', '#302a15', '#4f4725', '#b4cc34'], [11, .3, .14, 1]), T(['#4c4524', '#6f6534', '#94894a', '#b8ae6c'], [.4, .9, 0, 0]), R(['#2a2c1c', '#4b4d31', '#757549', '#84902c'], [.7, 0, 0, 0]), R(['#33371c', '#5a6030', '#8b8f48', '#a5b43a'], [.7, 0, 0, 0])],
      agua: ['#9fb63a', '#7d9430', '#4c5f22'], espuma: '#e9f08e', nevoa: '#aeb45c', cai: ['Garoa azeda', '#c6d060'], luz: [.95, .96, .74], bruma: ['#8f9a5e', .24], ar: ['#d9ee5a', -.18, .4],
      troca: { arv: { arvore_podre: 2.6, arvore_morta: 1.6 }, moita: { bolha_podre: .8, junco: .8 }, flor: { cogumelos: .5, bolha_podre: .2 }, junco: { junco: 1.4, bolha_podre: .4 }, lenha: { tronco: .6 }, pedra: { pedra: .5, bolha_podre: .4 } }, matas: ['Atoleiro da Peste', 'Mangue dos Enforcados', 'Charco Fedido', 'Lodaçal da Velha'], mata: ['Mata apodrecida', 'Raízes no lodo e cipó']
    },
    fungos: {
      nome: 'Reino dos fungos', realce: [1.05, 0.16, 1.5], muro: '#3f7f82', curto: 'Fungos', dica: 'Cogumelos gigantes que brilham', chao: ['Micélio', 'Tapete de chapéus', 'Terra úmida', 'Esporos'], poe: .24, cobre: [.3, '#1f5c5c'], topo: 99, dens: 1.25,
      mat: [O(['#0f262b', '#1b3f44', '#2f6464', '#58f0da'], [17, .2, .12, .9]), O(['#3c1d3c', '#74335c', '#b65774', '#ffb09a'], [10, .85, .1, .7]), T(['#161a1f', '#2a3036', '#454d52', '#6fbfb0'], [.5, .3, 0, 0]), A(['#33524f', '#4f7a74', '#7cada0', '#253d3b'], [.24, 0, .3, 0]), R(['#122024', '#263a3f', '#456064', '#2f9a8e'], [.6, 0, 0, 0]), O(['#23303f', '#3c5470', '#6b8cab', '#9be8ff'], [13, .5, .2, 1])],
      agua: ['#46e6d4', '#168696', '#082c3c'], espuma: '#c4fff2', nevoa: '#57a9a6', cai: ['Chuva de esporos', '#8ff0e0'], luz: [.62, .84, .92], bruma: ['#4f9fa0', .26], ar: ['#7dffe6', -.2, .6],
      troca: { arv: { fungo_gigante: 4.2, fungo_coral: 1.6 }, moita: { fungo_moita: 2.4 }, flor: { fungo_moita: .8, cogumelos: .5 }, junco: { fungo_moita: .8 }, lenha: { fungo_coral: .4 }, pedra: { fungo_moita: .6, pedra: .5 } }, matas: ['Floresta de Chapéus', 'Jardim do Micélio', 'Bosque que Respira', 'Lume Fundo'], mata: ['Floresta de fungos', 'Chapéus altos como torres']
    },
    abismo: {
      nome: 'Beira do abismo', realce: [1.12, 0.16, 1.5], muro: '#7f90b4', curto: 'Abismo', dica: 'Terra partida sobre o vazio', chao: ['Lousa partida', 'Capim de geada', 'Cascalho', 'Pó de estrela'], poe: .34, cobre: [.32, '#8592ac'], topo: 99, dens: .5,
      mat: [X(['#4a5468', '#69758c', '#93a0b6', '#0a1022'], [4, .045, .0, 0]), G(['#454f64', '#66738a', '#93a1b6', '#c9d6ea'], [1.0, .9, .05, .5]), C(['#3f485a', '#606b80', '#8a96aa', '#1c2334'], [18, .3, 0, 0]), A(['#7d8aa2', '#a3b0c6', '#cbd6e8', '#5c6880'], [.2, 0, .3, 0]), R(['#2c3548', '#4f5b72', '#8794ab', '#1a2238'], [.5, 0, 0, 0]), X(['#5a6680', '#8a98b4', '#c4d0e6', '#8fc0ff'], [6, .05, .7, .9])],
      agua: ['#26356a', '#050a20', '#000103'], espuma: '#9fc0ff', nevoa: '#9aaed6', cai: ['Poeira do vazio', '#cfe0ff'], luz: [.82, .90, 1.04], bruma: ['#8fa6d8', .17], ar: ['#bcd6ff', -.4, .5],
      troca: { arv: { lasca_abismo: 2.4, arvore_seca: .5 }, moita: { cristal_vazio: .9 }, flor: { cristal_vazio: .2, pedrinhas: .5 }, junco: { lasca_abismo: .5 }, lenha: { arvore_seca: .2 }, pedra: { lasca_abismo: 1, pedrinhas: .5 } }, matas: ['Dentes do Vazio', 'Lascas do Céu', 'Fim da Trilha', 'Pedras Penduradas'], mata: ['Lascas do abismo', 'Pedras que flutuam na beira']
    }
  });
  // construção, água solta e o que não combina com cada domínio: tenda listrada, banca de feira e estátua de herói ficam de fora
  const OBRA = (id, marco, mais) => { const c = { ['casa_' + id]: 1 }, k = { ['cabana_' + id]: 1 }, t = { ['torre_' + id]: 1 }, b = { banca_sombria: 1 }, e = { [marco]: 1 }, r = { casa: c, sobrado: c, cabana: k, casebre: k, torre: t, capela: t, moinho: t, tenda: { tenda_sombria: 1 }, barraca: b, canteiro: { [marco]: 1 }, feno: { caixote: 1 } }; for (const f of ['frutas', 'paes', 'panos', 'ceramica', 'peixe', 'armas', 'pocoes', 'especiarias']) r['banca_' + f] = b; for (const f of ['est_heroi', 'est_maga', 'deus_colheita', 'deus_natureza', 'deus_sol', 'deus_mar', 'obelisco', 'estatua']) r[f] = e; for (const f of ['padaria', 'alfaiate', 'joalheiro', 'livraria', 'acougue', 'mansao', 'estalagem', 'armazem', 'estabulo']) r[f] = c; for (const f of ['templo_sol', 'templo_bosque', 'templo_colunas']) r[f] = t; return Object.assign(r, mais); };
  Object.assign(M.CLIMAS.lava, { obra: OBRA('lava', 'fumarola'), poca: [.30, .085, 3, .8] });
  Object.assign(M.CLIMAS.trevas, { obra: OBRA('treva', 'menir_negro') });
  Object.assign(M.CLIMAS.ossos, { obra: OBRA('osso', 'costela') });
  Object.assign(M.CLIMAS.podre, { obra: OBRA('podre', 'arvore_morta'), poca: [.02, .075, 1.6, .75], passa: 1, solta: { arvore_morta: 1.4, bolha_podre: 1 } });
  Object.assign(M.CLIMAS.fungos, { obra: OBRA('fungo', 'fungo_gigante') });
  Object.assign(M.CLIMAS.abismo, { obra: OBRA('abismo', 'cristal_vazio'), poca: [.06, .042, 1.5, .8], veio: 1, quebra: 1, solta: { ilha_solta: 1, lasca_abismo: .8 } });
  // que planta do cenário vira qual no ambiente
  const TIPO = { carvalho: 'arv', pinheiro: 'arv', arvore: 'arv', arvore_torta: 'arv', arvore_seca: 'arv', palmeira: 'arv', arbusto: 'moita', flores: 'flor', cogumelos: 'flor', junco: 'junco', toco: 'lenha', tronco: 'lenha', pedra: 'pedra' };
  for (const id of [...M.CLIMA_ORD, ...M.SOMBRA_ORD]) {
    const K = M.CLIMAS[id], feito = new Map(); K.id = id; K.i = M.CLIMA_ORD.indexOf(id); K.s = M.SOMBRA_ORD.indexOf(id);
    K.de = f => K.obra && K.obra[f] || TIPO[f] && K.troca[TIPO[f]] || null;
    K.mistura = mi => { const ch = JSON.stringify(mi); if (feito.has(ch)) return feito.get(ch); const r = {}; for (const f in mi) { const t = K.de(f); if (!t) { r[f] = (r[f] || 0) + mi[f]; continue; } const s = Object.values(t).reduce((a, b) => a + b, 0); for (const g in t) r[g] = (r[g] || 0) + mi[f] * t[g] / Math.max(1, s); } feito.set(ch, r); return r; };
  }
  // ---------- o canal de ambiente do mapa: 4 pesos por amostra, na ordem de CLIMA_ORD
  M.novoClima = (m, id) => { const n = m.larg * m.alt * M.POR_C * M.POR_C, v = new Uint8Array(n * 4); if (id && M.CLIMAS[id].i >= 0) for (let i = M.CLIMAS[id].i; i < v.length; i += 4) v[i] = 255; return v; };
  M.climaEm = (m, x, y) => { const l = m.larg * M.POR_C; if (m.sombra) { const b = (M.lim(y * M.POR_C | 0, 0, m.alt * M.POR_C - 1) * l + M.lim(x * M.POR_C | 0, 0, l - 1)) * 2; if (m.sombra[b + 1] > 127) return M.SOMBRA_ORD[m.sombra[b]] || ''; } if (!m.clima) return ''; const i = (M.lim(y * M.POR_C | 0, 0, m.alt * M.POR_C - 1) * l + M.lim(x * M.POR_C | 0, 0, l - 1)) * 4; for (let k = 0; k < 4; k++) if (m.clima[i + k] > 127) return M.CLIMA_ORD[k]; return ''; };
  M.climasUsados = m => { const u = [0, 0, 0, 0]; if (m.clima) for (let i = 0; i < m.clima.length; i++) if (m.clima[i] > 2) u[i & 3] = 1; return u; };
  // o canal dos domínios sombrios: dois números por amostra, qual domínio e quanto dele. Nulo quando o mapa não tem nenhum
  M.novaSombra = (m, id) => { const v = new Uint8Array(m.larg * m.alt * M.POR_C * M.POR_C * 2), k = id ? M.CLIMAS[id].s : -1; if (k >= 0) for (let i = 0; i < v.length; i += 2) { v[i] = k; v[i + 1] = 255; } return v; };
  M.sombrasUsadas = m => { const u = M.SOMBRA_ORD.map(() => 0); if (m.sombra) for (let i = 0; i < m.sombra.length; i += 2) if (m.sombra[i + 1] > 2) u[m.sombra[i]] = 1; return u; };
  // põe um ambiente no mapa todo, no canal que é dele
  M.poeClima = (m, id) => { m.ambiente = id; m.clima = M.novoClima(m, id); m.sombra = M.CLIMAS[id] && M.CLIMAS[id].s >= 0 ? M.novaSombra(m, id) : null; };
  M.mataEm = (m, x, y) => { const c = M.climaEm(m, x, y); return c ? M.CLIMAS[c].mistura(M.MATA[m.cenario]) : M.MATA[m.cenario]; };
  // o mesmo canal dentro dos programas da placa: x = qual domínio, y = quanto (0 a 1). E o que ele faz com o ar
  const nS = M.SOMBRA_ORD.length; M.TOT_C = nS + M.CLIMA_ORD.length;
  M.GLSL_SOMBRA = `uniform sampler2D uSom; uniform int uTemS; uniform vec4 uSCob[${nS}],uSBru[${nS}],uSAr[${nS}]; uniform vec3 uSLuz[${nS}],uSRe[${nS}],uSMu[${nS}]; uniform float uSVel[${nS}]; // uSRe: quanto a construção de lá clareia, contorno dela, luz a mais de noite. uSMu: cor da muralha
vec2 sombra(vec2 uv){ if(uTemS==0) return vec2(0.); ivec2 T=textureSize(uSom,0); vec2 q=uv*vec2(T)-.5,f=fract(q); ivec2 i=ivec2(floor(q)); vec4 a=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y),d,w; vec2 t0=texelFetch(uSom,clamp(i,ivec2(0),T-1),0).rg,t1=texelFetch(uSom,clamp(i+ivec2(1,0),ivec2(0),T-1),0).rg,t2=texelFetch(uSom,clamp(i+ivec2(0,1),ivec2(0),T-1),0).rg,t3=texelFetch(uSom,clamp(i+ivec2(1),ivec2(0),T-1),0).rg; d=floor(vec4(t0.r,t1.r,t2.r,t3.r)*255.+.5); w=vec4(t0.g,t1.g,t2.g,t3.g)*a; vec2 m=vec2(d.x,w.x); if(w.y>m.y) m=vec2(d.y,w.y); if(w.z>m.y) m=vec2(d.z,w.z); if(w.w>m.y) m=vec2(d.w,w.w); return vec2(m.x,dot(w,vec4(equal(d,vec4(m.x))))); }
vec3 cobreS(vec3 k,vec2 sb,float pl,float q){ if(sb.y<.02) return k; vec4 c=uSCob[int(sb.x)]; return mix(k,c.rgb*(.80+.26*dot(k,vec3(.33))),c.a*sb.y*smoothstep(.28,.72,pl)*q); }
vec3 pedraS(vec3 k,vec2 sb){ if(sb.y<.02) return k; vec3 c=uSMu[int(sb.x)]; return mix(k,c*(.30+1.5*dot(k,vec3(.33))),sb.y*.86); }
vec3 alheia(vec3 k,vec2 sb,float q){ if(sb.y<.02||q==0.) return k; if(q<0.) return k*(1.-q*sb.y*(uSRe[int(sb.x)].x-1.)); vec3 c=uSCob[int(sb.x)].rgb; return mix(k,c/max(dot(c,vec3(.33)),.05)*dot(k,vec3(.33))*.9,sb.y*q*.74); } // telha e pano de fora perdem a cor alegre
`;
  // pede fbg e h1 (GLSL_RUIDO). g: ponto da tela em alturas de janela
  M.GLSL_AR = `vec3 brumaS(vec3 v,vec2 sb,vec2 P,float h,float t,int s,float noite,vec3 cl){ if(sb.y<.02) return v; int d=int(sb.x); v*=mix(vec3(1.),mix(uSLuz[d],uSLuz[d]*.3+.85,noite),sb.y); v*=1.+(uSRe[d].z-1.)*exp(-dot(v,vec3(.33))*7.)*noite*sb.y; // só o escuro sobe: o que brilha continua igual
  float n=fbg(P/6.+vec2(t*.016,t*.006),4,.55,s+160)*.5+.5; float f=uSBru[d].a*sb.y*(1.35*smoothstep(.34,.80,n)+.22)*(1.-smoothstep(.3,3.,h)*.7)*(d==5?mix(.15,1.,smoothstep(-1.7,-.2,h)):1.); return mix(v,pow(uSBru[d].rgb,vec3(2.2))*mix(.80,.13,noite)+cl*.6,clamp(f,0.,.9)); }
vec3 arS(vec3 v,vec2 sb,vec2 g,float t,int s,float forca,float noite){ if(sb.y<.02) return v; int d=int(sb.x); vec4 a=uSAr[d]; float r=0.,ve=uSVel[d]; for(int c=0;c<3;c++){ float e=9.+float(c)*8.; vec2 u=g*e+vec2(sin(t*.35+g.y*4.+float(c)*2.1)*.5+float(c)*3.7,-t*ve*(1.+float(c)*.3)); ivec2 i=ivec2(floor(u)); vec2 f=fract(u)-.5-vec2(h1(i,s+c+20)-.5,h1(i,s+c+40)-.5)*.6; float z=h1(i,s+c+3),q=.6+.4*sin(t*(.6+z)+z*40.); r+=step(1.-a.a*.42*(.45+forca),z)*smoothstep(.11,.015,length(f)/(.5+z*.8))*(.95-float(c)*.2)*q; } return mix(v,a.rgb,clamp(r,0.,1.)*sb.y*mix(.62,.95,noite)); }
`;
  // cenários que têm a folha de peças dos domínios (pecas/<cenario>_sombrios.js)
  M.COM_SOMBRIOS = { dnd: 1 };
  /* Poças do domínio num mapa solto: lagos de lava, brejo parado, fendas que dão no vazio. Roda antes do mato.
     poca: [quanto falta para abrir, escala do desenho, fundura, folga dos caminhos]; veio: a fenda é um risco comprido e não uma mancha */
  M.cavaSombra = o => {
    const m = o.m, K = M.CLIMAS[m.ambiente]; if (!K || !K.poca || !m.sombra || m.tipo === 'reino') return; const [li, es, fu, fo] = K.poca, { N, S, L, A } = o, nx = Math.ceil(L), liv = new Float32Array(nx * Math.ceil(A));
    for (let y = 0; y < Math.ceil(A); y++) for (let x = 0; x < nx; x++) { let d = 9; for (let r = 1; r <= 3; r++) if (o.via(x + .5, y + .5, r * fo) || o.bate(x + .5, y + .5, r * fo, r * fo) || M.canalEm(m, 'terra', x + .5, y + .5) > .6) { d = r - 1; break; } liv[y * nx + x] = d / 3; }
    // a folga é medida de quadrado em quadrado: alisar duas vezes tira o degrau da borda do buraco
    { const na = Math.ceil(A); for (let v = 0; v < 2; v++) { const c = liv.slice(), le = (x, y) => c[M.lim(y, 0, na - 1) * nx + M.lim(x, 0, nx - 1)]; for (let y = 0; y < na; y++) for (let x = 0; x < nx; x++) liv[y * nx + x] = (le(x, y) * 4 + (le(x - 1, y) + le(x + 1, y) + le(x, y - 1) + le(x, y + 1)) * 2 + le(x - 1, y - 1) + le(x + 1, y - 1) + le(x - 1, y + 1) + le(x + 1, y + 1)) / 16; } }
    const no = (x, y) => { const a = M.lim(x - .5, 0, nx - 1.01), b = M.lim(y - .5, 0, Math.ceil(A) - 1.01), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * nx + i; return M.mis(M.mis(liv[k], liv[k + 1], u), M.mis(liv[k + nx], liv[k + nx + 1], u), v); };
    const forca = (x, y) => { const n = K.veio ? .30 - Math.abs(N.fbm(x * es, y * es + 40, 4)) * 1.5 + N.fbm(x * .05 + 9, y * .05, 2) * .25 : N.fbm(x * es, y * es + 40, 4); return (n - li) - Math.max(0, .88 - no(x, y) - N.fbm(x * .55 + 21, y * .55, 3) * .22) * .75; };
    o.campo((x, y, k) => { const f = forca(x, y); if (f <= -.06) return; if (f > 0) { o.cobre(k, 'agua', .5 + f * fu, false); m.altura[k] *= Math.max(0, 1 - f * 5); } });
    const funda = (x, y) => o.dentroMapa(x, y, .5) && M.canalEm(m, 'agua', x, y) > .62, seca = (x, y) => o.dentroMapa(x, y, 1) && M.canalEm(m, 'agua', x, y) < .3 && !o.bate(x, y, .6, .6);
    if (K.solta) o.espalha(K.solta, 4.2, (x, y) => funda(x, y) && funda(x + 1.2, y) && funda(x - 1.2, y) && funda(x, y + 1.2) && funda(x, y - 1.2) ? .8 : 0, { naAgua: true, aperto: 1, min: .6, max: 1.15 });
    // passarela que atravessa o brejo; ponte que sai da borda e acaba no meio do nada
    const p = o.fam('passarela') && K.passa && o.fam('passarela'), q = K.quebra && o.fam('ponte_partida'); let fez = 0;
    for (let t = 0; t < 500 && fez < (p ? 5 : q ? 3 : 0); t++) { const x = S.entre(3, L - 3), y = S.entre(3, A - 3), g = S() * Math.PI * 2, dx = Math.sin(g), dy = -Math.cos(g); if (!seca(x, y)) continue;
      if (p) { let n = 0; const c = p.ly - .06; while (n < 9 && funda(x + dx * c * (n + .5), y + dy * c * (n + .5))) n++; if (n < 2 || o.bate(x + dx * c * n / 2, y + dy * c * n / 2, .7, c * n / 2, g, .3)) continue; const fim = seca(x + dx * c * (n + .5), y + dy * c * (n + .5)) ? n + 1 : n; for (let i = 0; i < fim; i++) o.poe(p, x + dx * c * (i + .5) - dx * .4, y + dy * c * (i + .5) - dy * .4, g, { livre: true }); fez++; }
      else if (funda(x + dx * 1.6, y + dy * 1.6) && funda(x + dx * 3.4, y + dy * 3.4) && funda(x + dx * 5, y + dy * 5) && seca(x - dx * 1.5, y - dy * 1.5) && !o.bate(x + dx * 2, y + dy * 2, 1.3, 2.6, g, .3)) { o.poe(q, x + dx * 1.7, y + dy * 1.7, g, { livre: true }); fez++; } }
  };
  /* Cidade grande de um domínio: a planta é a de sempre e cada construção cede o lote à parente sombria mais parecida, sem passar do tamanho dela.
     so: só as construções. A torre fica como está, porque a muralha encosta nela */
  M.sombreia = (l, pac, id, so) => {
    const K = M.CLIMAS[id]; if (!K || !K.obra) return; for (const p of l) { const q = pac.por[p.p]; if (!q || q.familia === 'torre') continue; const t = so ? K.obra[q.familia] : K.de(q.familia); if (!t) continue; let a = Math.abs(Math.sin(p.x * 12.9898 + p.y * 78.233) * 43758.5453) % 1; const f = Object.keys(t).filter(k => pac.fam[k]), s = f.reduce((v, k) => v + t[k], 0) * a; let v = 0; const n = f.find(k => (v += t[k]) >= s); if (!n) continue; const c = pac.fam[n], w = c[a * 997 % c.length | 0], casa = K.obra[q.familia]; p.p = w.id; if (casa) p.e = Math.min(q.lx * p.e / w.lx, q.ly * p.e / w.ly, 1.25); }
  };
  const H = c => M.hex(c), KS = M.SOMBRA_ORD.map(k => M.CLIMAS[k]);
  M.uniSombra = () => ({ uSCob: KS.flatMap(k => [...H(k.cobre[1]), k.cobre[0]]), uSBru: KS.flatMap(k => [...H(k.bruma[0]), k.bruma[1]]), uSAr: KS.flatMap(k => [...H(k.ar[0]), k.ar[2]]), uSVel: KS.map(k => k.ar[1]), uSLuz: KS.flatMap(k => k.luz), uSRe: KS.flatMap(k => k.realce), uSMu: KS.flatMap(k => H(k.muro)) });
});
