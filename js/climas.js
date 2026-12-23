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
  // que planta do cenário vira qual no ambiente
  const TIPO = { carvalho: 'arv', pinheiro: 'arv', arvore: 'arv', arvore_torta: 'arv', arvore_seca: 'arv', palmeira: 'arv', arbusto: 'moita', flores: 'flor', cogumelos: 'flor', junco: 'junco', toco: 'lenha', tronco: 'lenha', pedra: 'pedra' };
  for (const id of M.CLIMA_ORD) {
    const K = M.CLIMAS[id], feito = new Map(); K.id = id; K.i = M.CLIMA_ORD.indexOf(id);
    K.de = f => TIPO[f] && K.troca[TIPO[f]] || null;
    K.mistura = mi => { const ch = JSON.stringify(mi); if (feito.has(ch)) return feito.get(ch); const r = {}; for (const f in mi) { const t = K.de(f); if (!t) { r[f] = (r[f] || 0) + mi[f]; continue; } const s = Object.values(t).reduce((a, b) => a + b, 0); for (const g in t) r[g] = (r[g] || 0) + mi[f] * t[g] / Math.max(1, s); } feito.set(ch, r); return r; };
  }
  // ---------- o canal de ambiente do mapa: 4 pesos por amostra, na ordem de CLIMA_ORD
  M.novoClima = (m, id) => { const n = m.larg * m.alt * M.POR_C * M.POR_C, v = new Uint8Array(n * 4); if (id) for (let i = M.CLIMAS[id].i; i < v.length; i += 4) v[i] = 255; return v; };
  M.climaEm = (m, x, y) => { if (!m.clima) return ''; const l = m.larg * M.POR_C, i = (M.lim(y * M.POR_C | 0, 0, m.alt * M.POR_C - 1) * l + M.lim(x * M.POR_C | 0, 0, l - 1)) * 4; for (let k = 0; k < 4; k++) if (m.clima[i + k] > 127) return M.CLIMA_ORD[k]; return ''; };
  M.climasUsados = m => { const u = [0, 0, 0, 0]; if (m.clima) for (let i = 0; i < m.clima.length; i++) if (m.clima[i] > 2) u[i & 3] = 1; return u; };
  M.mataEm = (m, x, y) => { const c = M.climaEm(m, x, y); return c ? M.CLIMAS[c].mistura(M.MATA[m.cenario]) : M.MATA[m.cenario]; };
});
