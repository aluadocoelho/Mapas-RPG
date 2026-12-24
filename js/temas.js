/* Cenários: terreno, luz, acabamento e tipos de mapa. */
M.parte(function (M) {
  'use strict';
  // camadas de chão, na ordem em que uma cobre a outra
  M.CAMADAS = ['base', 'mato', 'terra', 'areia', 'pedra', 'estrada', 'piso', 'piso2'];
  // materiais: 0 a 7 = camadas; 8 rocha; 9 topo; 10 parede; 11 onda
  const G = (c, p) => ({ t: 0, c, p }), T = (c, p) => ({ t: 1, c, p }), A = (c, p) => ({ t: 2, c, p }), P = (c, p) => ({ t: 3, c, p }),
    L = (c, p) => ({ t: 4, c, p }), B = (c, p) => ({ t: 5, c, p }), F = (c, p) => ({ t: 6, c, p }), R = (c, p) => ({ t: 7, c, p }),
    PF = (c, p) => ({ t: 15, c, p }), LQ = (c, p) => ({ t: 16, c, p }), PP = (c, p) => ({ t: 17, c, p }), EB = (c, p) => ({ t: 18, c, p }),
    N = (c, p) => ({ t: 8, c, p }), C = (c, p) => ({ t: 9, c, p }), H = (c, p) => ({ t: 10, c, p });

  M.TEMAS = {
    dnd: {
      nome: 'D&D', frase: 'Aventura de fim de tarde',
      chao: ['Grama', 'Mato alto', 'Terra', 'Areia', 'Calçamento', 'Estrada de terra', 'Tábuas', 'Laje de pedra'],
      mat: [
        G(['#4f6232', '#6c7f41', '#8c9a55', '#bdb272'], [1.05, .55, .025, .4]),
        G(['#2f4a22', '#4b6b2d', '#71893b', '#a7a24a'], [1.25, .8, .05, .6]),
        T(['#54402a', '#7c6040', '#a5855a', '#9c9484'], [.55, .5, 0, 0]),
        A(['#b3935c', '#d3b67c', '#ecd6a0', '#8f7a58'], [.12, 0, .7, 0]),
        PF(['#6a665e', '#8f897c', '#b5ad99', '#4a4030'], [8, 12, .75, .55]),
        EB(['#6b5236', '#927350', '#bb9b70', '#8d8676'], [.75, .5, .8, 0]),
        B(['#5a3b22', '#875b34', '#b18150', '#2a1a10'], [13, 2, .3, 0]),
        L(['#5b5850', '#85806f', '#a8a08a', '#2c2a26'], [5, 5, .045, 3]),
        R(['#4c4741', '#837a6c', '#b9ab93', '#6f7a43'], [.5, 0, 0, 0]),
        N(['#a9b8c8', '#dfe7ec', '#ffffff', '#ffffff'], [1, 0, 0, 0]),
        P(['#6f675a', '#978c79', '#bdb197', '#39332a'], [13, .05, .14, 0])],
      dobra: [.16, .10], neve: 3.5, ondas: 1, parede: { esp: .3, alt: 1.15 },
      agua: ['#6fae9c', '#2f7480', '#12384f'], espuma: '#e9f1dc',
      luz: { hora: 16, nevoa: 0 }, dentro: { hora: 21, sol: .3, amb: 1.6 },
      sol: ['#ffdfab', 2.35], ceu: ['#8fa6c9', .62], lua: ['#8fa8e0', .95], lampada: [1.5],
      arte: { tinta: '#2c1a0c', traco: .62, hachura: 0, sombra: '#3a2a4a', brilho: '#ffe2ae', sat: .98, contraste: 1.05, molhado: 0, grao: .03, vinheta: .28 },
      nevoaCor: '#d9d3c0',
      mata: ['Mata fechada', 'Carvalhos, pinheiros e clareiras'],
      tipos: [
        { id: 'aberto', nome: 'Vale selvagem', dica: 'Montanhas, rio e mata' },
        { id: 'habitado', nome: 'Aldeia', dica: 'Casas, praça e plantações' },
        { id: 'dentro', nome: 'Masmorra', dica: 'Salas, corredores e tochas' }]
    },
    cthulhu: {
      nome: 'Cthulhu', frase: 'Costa fria, 1920',
      chao: ['Grama morta', 'Charco', 'Terra negra', 'Cascalho', 'Calçamento', 'Estrada de barro', 'Assoalho', 'Ladrilho xadrez'],
      mat: [
        G(['#3e4430', '#5b5f43', '#7d7d5a', '#a39a72'], [1.15, .9, .05, .7]),
        G(['#232c22', '#38452f', '#56603e', '#6e7a3e'], [1.0, .9, .1, .9]),
        T(['#25231f', '#3c3831', '#58524a', '#77736a'], [.5, .7, 0, 0]),
        C(['#4d504c', '#74776f', '#9fa096', '#33352f'], [20, .3, 0, 0]),
        LQ(['#53575a', '#787c7b', '#a2a599', '#2f322d'], [2, 6, .38, 0]),
        EB(['#352f26', '#50483a', '#6f654f', '#64645c'], [.55, .3, 1, 0]),
        B(['#4a3524', '#715338', '#977351', '#1c130c'], [16, 2, .15, 0]),
        L(['#22262a', '#7c7f74', '#c2bfa6', '#15171a'], [6, 6, .02, 1]),
        R(['#2b3133', '#535c59', '#868f83', '#45573c'], [.7, .12, 0, 0]),
        N(['#8a9490', '#b7bdb2', '#d9dbca', '#eeeedd'], [.6, 0, 0, 0]),
        B(['#3a3a35', '#5b5a50', '#7d7a6a', '#1b1b18'], [15, 1, .5, 0])],
      dobra: [.18, .10], neve: 9, ondas: 1.5, parede: { esp: .24, alt: 1.15 },
      agua: ['#6b8f7c', '#2b5a54', '#0d2a32'], espuma: '#c3cdb9',
      luz: { hora: 17.2, nevoa: .15 }, dentro: { hora: 22, sol: .56, amb: 4.4 },
      sol: ['#f0e6bd', 2.5], ceu: ['#7fa09c', .8], lua: ['#87b3a4', .8], lampada: [2.3],
      arte: { tinta: '#0c1210', traco: .85, hachura: .5, sombra: '#0f2a2a', brilho: '#e8e6c2', sat: .88, contraste: 1.1, molhado: .15, grao: .045, vinheta: .42 },
      nevoaCor: '#a3b0a4',
      mata: ['Bosque morto', 'Troncos tortos e silêncio'],
      tipos: [
        { id: 'aberto', nome: 'Costa e pântano', dica: 'Mar, charco e pedras erguidas' },
        { id: 'habitado', nome: 'Vila costeira', dica: 'Porto, igreja e cemitério' },
        { id: 'dentro', nome: 'Mansão', dica: 'Cômodos e o que há no porão' }]
    },
    cyberpunk: {
      nome: 'Cyberpunk', frase: 'Noite molhada, neon',
      chao: ['Asfalto sujo', 'Mato seco', 'Terra batida', 'Entulho', 'Calçada', 'Pista', 'Chapa de metal', 'Piso de laboratório'],
      mat: [
        F(['#262a33', '#373c47', '#4b515c', '#141a26'], [.35, .9, .8, 0]),
        G(['#30352c', '#4a4e3a', '#69694b', '#8b8050'], [1.0, .9, .05, 1]),
        T(['#2e2926', '#463e39', '#625750', '#6d6a6b'], [.8, .8, 0, 0]),
        C(['#32353c', '#565a62', '#83868c', '#1e2026'], [15, .45, 0, 0]),
        L(['#4a505b', '#626975', '#7d8591', '#262a33'], [4, 4, .04, 3]),
        F(['#262a34', '#343945', '#474d5a', '#10182a'], [.25, .6, 1, 0]),
        L(['#363c47', '#4d5562', '#69727f', '#1a1d25'], [4, 4, .025, 2]),
        H(['#7c8894', '#a3aeb7', '#c5ced3', '#4a535e'], [8, 0, 0, 0]),
        R(['#25272e', '#474a52', '#74767c', '#7a4a2e'], [.8, .1, 0, 0]),
        C(['#4a3428', '#7a5038', '#a5714a', '#271c18'], [18, .3, 0, 0]),
        L(['#3c434f', '#566070', '#768292', '#181b22'], [6, 6, .03, 2])],
      dobra: [.10, .0], neve: 3.6, ondas: .6, parede: { esp: .26, alt: 1.15, neon: ['#19e3ff', '#ff2f9e'] },
      agua: ['#2f6a66', '#12363f', '#081722'], espuma: '#8fd8c8',
      luz: { hora: 22, nevoa: .06 }, dentro: { hora: 22, sol: .7 },
      sol: ['#ffd9b8', 1.9], ceu: ['#7f8fc0', .6], lua: ['#8093e4', 1.45], lampada: [2.1],
      arte: { tinta: '#05060f', traco: .5, hachura: 0, sombra: '#150b3a', brilho: '#c8f4ff', sat: 1.2, contraste: 1.1, molhado: 1, grao: .03, vinheta: .42 },
      nevoaCor: '#4a3f78',
      mata: ['Terreno baldio', 'Mato, sucata e palmeiras'],
      tipos: [
        { id: 'aberto', nome: 'Ferro-velho', dica: 'Sucata, barracos e canal' },
        { id: 'habitado', nome: 'Distrito', dica: 'Prédios, avenidas e neon' },
        { id: 'dentro', nome: 'Laboratório', dica: 'Salas, servidores e tanques' }]
    },
    moderno: {
      nome: 'Moderno', frase: 'Dia claro, comum demais',
      chao: ['Gramado', 'Mato alto', 'Terra', 'Areia', 'Calçada', 'Asfalto', 'Madeira', 'Azulejo'],
      mat: [
        G(['#5b8a3c', '#7aa84c', '#9cc163', '#d8d878'], [.7, .35, .008, .15]),
        G(['#4a6e30', '#6f8f40', '#9caf58', '#d5c56a'], [1.2, .8, .06, .5]),
        T(['#73573d', '#9a7a58', '#bd9c76', '#aaa295'], [.5, .4, 0, 0]),
        A(['#c9ae7e', '#e2cc9e', '#f4e5c1', '#a99775'], [.08, 0, .5, 0]),
        L(['#a5a197', '#c0bbae', '#d5d0c3', '#767267'], [5, 5, .028, 0]),
        F(['#54575a', '#696c6e', '#808283', '#45484c'], [.3, .5, .0, 0]),
        B(['#8f6238', '#b98750', '#dcae76', '#4b3018'], [14, 2, .15, 0]),
        L(['#b9c6c8', '#d5dedd', '#eef3f0', '#8f9c9e'], [9, 9, .022, 0]),
        R(['#6a655d', '#9b9487', '#c9c0ae', '#7f8a52'], [.4, 0, 0, 0]),
        N(['#b4c4d6', '#e6eef4', '#ffffff', '#ffffff'], [.6, 0, 0, 0]),
        L(['#c9c4b6', '#dcd7c9', '#ece8dc', '#aaa595'], [3, 3, .008, 0])],
      dobra: [.08, .0], neve: 4, ondas: .7, parede: { esp: .24, alt: 1.15 },
      agua: ['#74c3c9', '#358fae', '#1c5a86'], espuma: '#ffffff',
      luz: { hora: 10, nevoa: 0 }, dentro: { hora: 11, sol: .75 },
      sol: ['#fff0d6', 2.2], ceu: ['#a9c1e6', .8], lua: ['#8fa4dc', .95], lampada: [1.5],
      arte: { tinta: '#26303f', traco: .42, hachura: 0, sombra: '#33406a', brilho: '#fff3d6', sat: 1.04, contraste: 1.03, molhado: 0, grao: .015, vinheta: .14 },
      nevoaCor: '#dfe6ea',
      mata: ['Bosque', 'Árvores e sombra'],
      tipos: [
        { id: 'aberto', nome: 'Estrada rural', dica: 'Campo, celeiro e posto' },
        { id: 'habitado', nome: 'Bairro', dica: 'Casas, quintais e comércio' },
        { id: 'dentro', nome: 'Casa', dica: 'Quartos, sala e cozinha' }]
    }
  };
  M.ONDA = { t: 11, c: ['#000000', '#000000', '#000000', '#000000'], p: [0, 0, 0, 0] };
});
