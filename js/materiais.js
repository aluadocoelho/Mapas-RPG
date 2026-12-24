/* Materiais a mais: paredes, vidros, espelhos e peles de chão. Aqui ficam o cadastro e os dados; o desenho está em materiais-gl.js.
   Parede: w.m é o material e, na janela, w.v é o vidro. Sem os dois, é a parede de sempre.
   Pele de chão: um número por amostra (m.pele) que veste um dos chãos de sempre. Quem não a conhece vê o chão de baixo, e o jogo continua sabendo que ali é piso, calçada ou terra.
   OS NÚMEROS FICAM GRAVADOS NOS MAPAS SALVOS: nunca mude nem reaproveite um número. Material novo entra no fim, com número novo. */
M.parte(function (M) {
  'use strict';
  /* número, cenário, família, nome, receita, cores, medidas, extras
     alto: o desenho vai do pé ao topo, e "e" é quantos quadrados a folha cobre de lado; tp: o alto do muro, quando é de outro material [receita, cores, medidas];
     quina: material que aparece nas quinas gastas; fora: material da face de fora, quando um lado da parede é cômodo e o outro é rua; base: folha lisa por baixo do que o desenho pinta sozinho (pixa)
     torto: beira irregular vista de cima; neon: leva o fio de luz do Cyberpunk; acende: a cor viva da folha tem luz própria */
  const TABUA = c => [5, c, [9, 1, .2, 0]], MASSA = c => [26, c, [0, .3, .3, 0]];
  const P = [
    [1, 'dnd', 'Pedra', 'Pedra aparelhada', 4, ['#857b69', '#b0a48c', '#d6cbb0', '#4c4436'], [6, 12, .035, 3], { torto: 1 }],
    [2, 'dnd', 'Pedra', 'Tijolo de barro', 24, ['#74382a', '#9c5239', '#bd7452', '#b3a48c'], [12, 26, .03, 0], { torto: 1 }],
    [3, 'dnd', 'Madeira', 'Enxaimel', 31, ['#cbb78e', '#e6d6ae', '#f3e8c9', '#4c3220'], [3, 4.2, 1.15, 0], { alto: 1, e: 4.2, tp: TABUA(['#3d2818', '#5a3c26', '#775335', '#1c120a']) }],
    [4, 'dnd', 'Madeira', 'Troncos', 28, ['#4e3320', '#7a5434', '#a57a4c', '#20140b'], [13, 0, 0, 0], { torto: 1 }],
    [5, 'dnd', 'Reboco', 'Reboco caiado', 26, ['#cfc3a6', '#e8dec4', '#f6efdc', '#a5614a'], [0, .4, .5, 1.9], { alto: 1, e: 5, quina: 2, tp: MASSA(['#cfc3a6', '#e8dec4', '#f6efdc', '#a5937a']) }],
    [6, 'dnd', 'Pedra', 'Rocha de masmorra', 7, ['#2b2a2e', '#4a484c', '#6e6b6a', '#3f4a36'], [.5, .12, 0, 0], { torto: 1 }],
    [7, 'cthulhu', 'Interior', 'Papel desbotado', 32, ['#48604f', '#7f9076', '#cfcaa4', '#3a2417'], [16, 6, 1.15, 0], { alto: 1, e: 6, fora: 28, tp: MASSA(['#6c6a5c', '#8d8a78', '#aaa793', '#4a4234']) }],
    [8, 'cthulhu', 'Interior', 'Lambri de carvalho', 33, ['#45291a', '#704729', '#9c6b41', '#1a0f08'], [4, 3, 1.15, 0], { alto: 1, e: 3, fora: 28, tp: TABUA(['#2f1c11', '#4c2f1c', '#6e4629', '#120a06']) }],
    [9, 'cthulhu', 'Pedra', 'Tijolo úmido', 24, ['#5a3329', '#824c3c', '#a56e59', '#565c50'], [12, 26, .03, .5], { torto: 1 }],
    [10, 'cthulhu', 'Reboco', 'Reboco mofado', 26, ['#62655a', '#8c8d78', '#b3b198', '#38442f'], [0, 1, 1, .75], {}],
    [11, 'cthulhu', 'Interior', 'Azulejo de hospital', 34, ['#54776f', '#bcc7b4', '#dfe3cf', '#57543f'], [20, .62, 1.15, 1], { alto: 1, e: 4, fora: 9, tp: MASSA(['#a3a894', '#c3c7b2', '#dadcc8', '#6b6a56']) }],
    [12, 'cthulhu', 'Pedra', 'Pedra ciclópica', 3, ['#1f2f29', '#3b554c', '#668274', '#07100d'], [4, .045, .2, 0], { torto: 1, b: .25 }],
    [13, 'cyberpunk', 'Concreto', 'Concreto armado', 26, ['#6f7682', '#9aa1ac', '#c4cad2', '#3a3f4a'], [4, .6, .6, 0], { tp: MASSA(['#a3a9b3', '#c6cbd2', '#e2e6ea', '#5d636e']) }],
    [14, 'cyberpunk', 'Metal', 'Chapa ondulada', 30, ['#46515e', '#6d7b8a', '#a3b1be', '#8a4a26'], [22, .7, 0, 0], {}],
    [15, 'cyberpunk', 'Concreto', 'Tijolo pichado', 24, ['#4a2c30', '#6b4044', '#8b5c5b', '#31333c'], [12, 26, .03, 1], { base: 30, pixa: 1, tp: [24, ['#5a363a', '#7d4c50', '#a06c6a', '#3a3c46'], [12, 26, .03, 0]] }],
    [16, 'cyberpunk', 'Metal', 'Contêiner', 30, ['#6b2a1c', '#a5452a', '#d36f42', '#3a2620'], [9, .35, 0, 1], {}],
    [17, 'cyberpunk', 'Tecnologia', 'Painel técnico', 27, ['#1f2531', '#39435a', '#5c6a82', '#ff2f9e'], [4, 1, .4, 0], { neon: 1, acende: 1 }],
    [18, 'cyberpunk', 'Tecnologia', 'Parede de servidores', 27, ['#0d1017', '#1b2130', '#37415a', '#19e3ff'], [5, 4, 1.15, 2], { alto: 1, e: 4, fora: 13, acende: 1, tp: [23, ['#242a35', '#39414f', '#566174', '#12151c'], [3, 0, 0, 2]] }],
    [19, 'moderno', 'Pintura', 'Parede terracota', 40, ['#b5694a', '#c97d5b', '#dc9676', '#efe6d8'], [0, 4, 1.15, 0], { alto: 1, e: 4, tp: MASSA(['#dcd4c6', '#ebe5d9', '#f6f2ea', '#b7a994']) }],
    [20, 'moderno', 'Alvenaria', 'Tijolo à vista', 24, ['#8a4630', '#b0644a', '#cf8c6c', '#c9bda9'], [13, 28, .028, 0], {}],
    [21, 'moderno', 'Alvenaria', 'Concreto aparente', 26, ['#8b8c88', '#a8a9a4', '#c4c5bf', '#74756f'], [4, .35, .3, 0], {}],
    [22, 'moderno', 'Pintura', 'Azulejo e tinta', 34, ['#2f7f94', '#dbe9e8', '#f6f8f3', '#a9b4b2'], [20, .6, 1.15, 0], { alto: 1, e: 4, fora: 31, tp: MASSA(['#dfe3df', '#eef1ec', '#fafbf7', '#b9c2be']) }],
    [23, 'moderno', 'Madeira', 'Tapume com cartazes', 37, ['#2f5f56', '#3f7a6d', '#5b9988', '#1c2b28'], [4, 4, 1.15, 0], { alto: 1, e: 4, tp: TABUA(['#6e5738', '#92764e', '#b59668', '#3a2c1a']) }],
    [24, 'moderno', 'Alvenaria', 'Bloco de concreto', 24, ['#8a8b88', '#a9aaa5', '#c8c8c2', '#6f6f6a'], [6, 12, .028, 0], {}],
    [25, 'dnd', 'Pedra', 'Mármore', 22, ['#a89f92', '#ddd6c8', '#f4efe3', '#8b7f66'], [3, .8, .02, 0], { b: .7, f: .8 }],
    [26, 'dnd', 'Madeira', 'Paliçada', 28, ['#4a3a28', '#745f41', '#9f875f', '#1c150d'], [14, 0, 0, 1], { torto: 1, tp: [39, ['#6f5432', '#a5834f', '#cfae76', '#1c150d'], [14, 0, 0, 0]] }],
    [27, 'moderno', 'Madeira', 'Ripado de madeira', 28, ['#6a452a', '#96673f', '#c39461', '#1e130b'], [40, 0, 0, 2], { tp: TABUA(['#5b3b24', '#805633', '#a67748', '#22150c']) }],
    [28, 'cthulhu', 'Interior', 'Ripa descascada', 5, ['#5e6258', '#90947f', '#c1c2ab', '#1c1d18'], [18, 1, 1, 0], {}],
    [29, 'dnd', 'Reboco', 'Reboco em ruína', 26, ['#cfc3a6', '#e8dec4', '#f6efdc', '#a5614a'], [0, .5, .5, .9], {}],
    [30, 'cyberpunk', 'Concreto', 'Tijolo escuro', 24, ['#4a2c30', '#6b4044', '#8b5c5b', '#31333c'], [12, 26, .03, 0], {}],
    [31, 'moderno', 'Pintura', 'Parede branca', 40, ['#d3d0c6', '#e7e4da', '#f7f5ee', '#9aa3a6'], [0, 4, 1.15, 0], { alto: 1, e: 4, tp: MASSA(['#d3d0c6', '#e7e4da', '#f7f5ee', '#a9a598']) }],
    /* vidros e espelhos. k é o jeito dele: 1 liso, 2 fosco, 3 vitral, 4 rachado, 5 tela, 6 espelho, 7 metal polido, 8 fumê, 9 fachada, 10 latão e vidro, 11 loja.
       A receita é a da esquadria; vid: cor do vidro; vao: de quantos em quantos quadrados há montante; pe: altura do rodapé; gr: meia grossura da esquadria */
    [101, '*', 'Vidro', 'Vidro liso', 23, ['#5f6a70', '#879298', '#b3bcc0', '#2b3236'], [3, 0, 0, 2], { k: 1, vid: '#cfeee6', vao: 2, pe: .07, gr: .045 }],
    [102, '*', 'Vidro', 'Vidro fosco', 23, ['#5f6a70', '#879298', '#b3bcc0', '#2b3236'], [3, 0, 0, 2], { k: 2, vid: '#e3f0ee', vao: 2, pe: .07, gr: .045 }],
    [103, '*', 'Vidro', 'Vitral', 23, ['#2a2622', '#403a33', '#5f574c', '#141210'], [3, 0, 0, 2], { k: 3, vid: '#b8412f', vao: 1, pe: .12, gr: .055 }],
    [104, '*', 'Vidro', 'Vidro rachado', 23, ['#4f5659', '#6f777a', '#949b9d', '#24292b'], [3, 0, 0, 2], { k: 4, vid: '#d6ebe6', vao: 1, pe: .07, gr: .045 }],
    [105, '*', 'Vidro', 'Tela acesa', 23, ['#151922', '#252b38', '#3a4355', '#0a0c11'], [3, 0, 0, 2], { k: 5, vid: '#19e3ff', vao: 2, pe: .10, gr: .06 }],
    [106, '*', 'Espelho', 'Espelho', 5, ['#4f3420', '#7a5534', '#a57c4e', '#20140b'], [9, 1, .2, 0], { k: 6 }],
    [107, '*', 'Espelho', 'Metal polido', 23, ['#6d7680', '#99a3ad', '#c6ced5', '#343a42'], [3, 0, 0, 2], { k: 7, b: .8, f: .6 }],
    [108, '*', 'Vidro', 'Vidro fumê', 23, ['#1b1f26', '#2b313b', '#444d5a', '#0c0e12'], [3, 0, 0, 2], { k: 8, vid: '#24303c', vao: 2, pe: .07, gr: .045 }],
    [109, 'cyberpunk', 'Vidro', 'Vidro de fachada', 23, ['#1d2330', '#313a4c', '#4f5b72', '#0c0f16'], [3, 0, 0, 2], { k: 9, vid: '#3f8fb8', vao: 1, pe: .05, gr: .05 }],
    [110, 'cyberpunk', 'Vidro', 'Latão e vidro', 23, ['#7a5220', '#b98a3c', '#f0cf7e', '#3a250d'], [3, 0, 0, 2], { k: 10, vid: '#f2dca6', vao: 1, pe: .16, gr: .07 }],
    [111, 'moderno', 'Vidro', 'Vidro de loja', 23, ['#9aa0a3', '#c3c8ca', '#e6e9ea', '#5a6063'], [3, 0, 0, 2], { k: 11, vid: '#d3efe9', vao: 2, pe: .22, gr: .04 }]
  ];
  // número, cenário, família, nome, chão que veste, receita, cores, medidas, extras (n: natural, gira para não repetir; b: brilho de polido; f: força do relevo; e: acende)
  const C = [
    [1, 'dnd', 'Pedra', 'Tijolo em espinha', 'pedra', 20, ['#7d3f2a', '#a4583a', '#c67a53', '#5a4a3a'], [24, 3, .035, 1]],
    [2, 'dnd', 'Pedra', 'Seixo de rio', 'pedra', 3, ['#6d6f6c', '#9a9a90', '#c9c4b2', '#4c4436'], [20, .10, .22, 0]],
    [3, 'dnd', 'Pedra', 'Laje com musgo', 'piso2', 3, ['#54564c', '#7c7d6c', '#a3a08a', '#3f5a2a'], [7, .07, .10, 0]],
    [4, 'dnd', 'Pedra', 'Basalto polido', 'piso2', 4, ['#26262c', '#3b3b44', '#565661', '#101014'], [6, 6, .035, 3], { b: .75 }],
    [5, 'dnd', 'Nobre', 'Mármore claro', 'piso2', 22, ['#a79f93', '#dcd5c8', '#f3eee2', '#8d8272'], [4, .8, .02, 0], { b: .88, f: .5 }],
    [6, 'dnd', 'Nobre', 'Mosaico do templo', 'piso2', 21, ['#233f66', '#e2d5b4', '#b8412f', '#6d6252'], [2, 0, 0, 1], { b: .5 }],
    [7, 'dnd', 'Nobre', 'Tapete real', 'piso', 25, ['#5a1420', '#8c1f2c', '#d8a94a', '#26101a'], [2, 0, 0, 2]],
    [8, 'dnd', 'Madeira', 'Taco em espinha', 'piso', 20, ['#6b4021', '#95602f', '#bd8748', '#2f1b0e'], [24, 4, .022, 0], { b: .5 }],
    [9, 'dnd', 'Natural', 'Palha espalhada', 'terra', 0, ['#8a6a34', '#b89248', '#dcc07a', '#f0dfa6'], [1.1, .9, .14, .7], { n: 1 }],
    [10, 'dnd', 'Natural', 'Folhas caídas', 'mato', 35, ['#6f3a1a', '#a85c22', '#d1922f', '#3e4a22'], [1, 0, 0, 0], { n: 1 }],
    [11, 'dnd', 'Natural', 'Terra lavrada', 'terra', 36, ['#3d2918', '#5f4227', '#83603b', '#7a8a3c'], [12, .35, 0, 0]],
    [12, 'dnd', 'Natural', 'Trilha de carroça', 'estrada', 42, ['#5c442b', '#8b6a45', '#b08e62', '#6f7a3a'], [2, .9, 0, 0]],
    [13, 'cthulhu', 'Madeira', 'Assoalho podre', 'piso', 5, ['#2b2a22', '#474436', '#6a6550', '#0c0b08'], [13, 2, .6, 0]],
    [14, 'cthulhu', 'Madeira', 'Taco encerado', 'piso', 20, ['#3f2414', '#67391d', '#8f5a2f', '#1b0f08'], [24, 4, .02, 0], { b: .86, f: .7 }],
    [15, 'cthulhu', 'Nobre', 'Mármore negro', 'piso2', 22, ['#0f1214', '#22272a', '#3a4144', '#b9b49c'], [4, .5, .015, 0], { b: .92, f: .5 }],
    [16, 'cthulhu', 'Nobre', 'Ladrilho hidráulico', 'piso2', 21, ['#2c3f44', '#b8b190', '#7a3a2c', '#1c2224'], [5, 0, 0, 0], { b: .4 }],
    [17, 'cthulhu', 'Nobre', 'Tapete persa', 'piso', 25, ['#3a1418', '#6f2a26', '#c2a06a', '#182c40'], [1, 0, 0, 3]],
    [18, 'cthulhu', 'Pedra', 'Laje ciclópica', 'piso2', 3, ['#26352f', '#40554b', '#64796a', '#0d1512'], [4, .05, .16, 0], { b: .35 }],
    [19, 'cthulhu', 'Pedra', 'Tijolo úmido', 'pedra', 24, ['#3a211c', '#5a342b', '#7a4c3e', '#242a24'], [10, 20, .05, .5], { b: .35 }],
    [20, 'cthulhu', 'Pedra', 'Cimento manchado', 'piso2', 26, ['#4a4c47', '#6a6c64', '#8b8b7e', '#353b34'], [0, 1, .3, 0]],
    [21, 'cthulhu', 'Pedra', 'Azulejo encardido', 'piso2', 4, ['#8f9a8c', '#b9c2b1', '#d9decb', '#4c4a38'], [12, 12, .022, 0], { b: .5 }],
    [22, 'cthulhu', 'Natural', 'Folhas mortas', 'mato', 35, ['#3a2f1e', '#5c4a2c', '#7f6a40', '#262a1c'], [1, 0, 0, 0], { n: 1 }],
    [23, 'cthulhu', 'Natural', 'Conchas quebradas', 'areia', 9, ['#7d7a70', '#aaa595', '#dcd6c4', '#5a5648'], [26, .35, 0, 0], { n: 1 }],
    [24, 'cthulhu', 'Natural', 'Barro com rodeiras', 'estrada', 42, ['#2e2a1f', '#4c4633', '#6b644a', '#3f4a30'], [3, .5, 0, 0], { b: .3 }],
    [25, 'cyberpunk', 'Metal', 'Grade sobre o vazio', 'piso', 23, ['#0b0d13', '#4a5363', '#8f9caf', '#030408'], [20, 0, 0, 0], { b: .3, f: 3 }],
    [26, 'cyberpunk', 'Metal', 'Chapa xadrez', 'piso', 23, ['#2d333e', '#4a5361', '#8593a5', '#171a22'], [20, 0, 0, 1], { b: .62 }],
    [27, 'cyberpunk', 'Metal', 'Aço escovado', 'piso', 23, ['#5d6875', '#8a96a4', '#b6c1cc', '#2b313b'], [3, 0, 0, 2], { b: .88, f: .6 }],
    [28, 'cyberpunk', 'Tecnologia', 'Trilha de luz', 'piso2', 27, ['#12151e', '#232936', '#3a4354', '#19e3ff'], [4, 1, .75, 0], { b: .7, e: 1 }],
    [29, 'cyberpunk', 'Tecnologia', 'Colmeia escura', 'piso2', 10, ['#151922', '#262d3b', '#3d475a', '#07080c'], [10, 0, 0, 0], { b: .75 }],
    [30, 'cyberpunk', 'Tecnologia', 'Placa de circuito', 'piso2', 27, ['#0d2420', '#15382f', '#22594a', '#39ff9a'], [4, 1, .35, 1], { b: .5, e: 1 }],
    [31, 'cyberpunk', 'Concreto', 'Concreto polido', 'piso2', 26, ['#4b515c', '#676e7a', '#858d99', '#343943'], [2, .4, .1, 0], { b: .84, f: .6 }],
    [32, 'cyberpunk', 'Concreto', 'Azulejo de metrô', 'piso2', 24, ['#8d9aa3', '#b7c3c9', '#dbe4e6', '#2b3038'], [9, 18, .03, 0], { b: .7, f: .9 }],
    [33, 'cyberpunk', 'Nobre', 'Mármore com ouro', 'piso2', 22, ['#10131c', '#1e2431', '#343d50', '#c9a25a'], [3, .55, .012, 0], { b: .94, f: .5 }],
    [34, 'cyberpunk', 'Nobre', 'Carpete de escritório', 'piso', 25, ['#39435f', '#5a6890', '#8493bd', '#1d2338'], [5, 0, 0, 0]],
    [35, 'cyberpunk', 'Natural', 'Terra árida', 'terra', 1, ['#6a4632', '#98694a', '#c19168', '#b79a7e'], [.25, 1.6, 0, 0], { n: 1 }],
    [36, 'cyberpunk', 'Concreto', 'Pista de placas', 'estrada', 41, ['#2b2f39', '#434956', '#606876', '#0f1116'], [2, 0, 0, 0], { b: .3 }],
    [37, 'moderno', 'Madeira', 'Taco', 'piso', 20, ['#8a5a30', '#b57f48', '#d9a86c', '#4a2d16'], [24, 4, .02, 0], { b: .82, f: .7 }],
    [38, 'moderno', 'Madeira', 'Tábua clara', 'piso', 5, ['#b39a78', '#d0b996', '#e8d7b8', '#7e6a4e'], [9, 1, .1, 0], { b: .5 }],
    [39, 'moderno', 'Madeira', 'Deque', 'piso', 28, ['#5a3c26', '#80583a', '#a87c56', '#1c120a'], [16, 0, 0, 3]],
    [40, 'moderno', 'Frio', 'Porcelanato', 'piso2', 22, ['#c4c0b8', '#e4e1da', '#f7f5f0', '#a8a49a'], [4, .35, .012, 0], { b: .94, f: .5 }],
    [41, 'moderno', 'Frio', 'Cimento queimado', 'piso2', 26, ['#80817e', '#9d9e9a', '#b9bab5', '#6a6b68'], [0, .35, .1, 0], { b: .82, f: .6 }],
    [42, 'moderno', 'Frio', 'Granilite', 'piso2', 38, ['#5a5550', '#d9d4c8', '#b8683f', '#8f8a80'], [26, 0, 0, 0], { b: .84, f: .3 }],
    [43, 'moderno', 'Frio', 'Ladrilho hidráulico', 'piso2', 21, ['#24506e', '#e8e2d2', '#d08a3a', '#8a8574'], [6, 0, 0, 0], { b: .5 }],
    [44, 'moderno', 'Frio', 'Carpete', 'piso', 25, ['#6f7480', '#8b909c', '#a7acb6', '#565a64'], [0, 0, 0, 0]],
    [45, 'moderno', 'Rua', 'Pedra portuguesa', 'pedra', 21, ['#2a2a2c', '#dcd8cc', '#dcd8cc', '#8a857a'], [1, 0, 0, 3]],
    [46, 'moderno', 'Rua', 'Bloquete', 'pedra', 20, ['#7a5a50', '#9a7768', '#b89888', '#54463e'], [20, 2, .03, 1]],
    [47, 'moderno', 'Rua', 'Paralelepípedo', 'pedra', 24, ['#5c5d60', '#7d7e80', '#a1a1a0', '#3c3a36'], [11, 18, .06, 0]],
    [48, 'moderno', 'Rua', 'Folhas secas', 'mato', 35, ['#8a5424', '#bd7a2e', '#dfae52', '#6a7a38'], [1, 0, 0, 0], { n: 1 }],
    [49, 'moderno', 'Rua', 'Calçadão de ondas', 'pedra', 17, ['#bdb8aa', '#d3cec1', '#e6e1d5', '#5c5b58'], [44, 5, .02, .10]]
  ];
  M.MUROS = P.map(([id, cen, fam, nome, t, c, p, o]) => ({ id, cen, fam, nome, t, c, p, ...o })); M.PELES = C.map(([id, cen, fam, nome, canal, t, c, p, o]) => ({ id, cen, fam, nome, canal, t, c, p, ...o }));
  const muro = [], pele = []; M.MUROS.forEach(q => { muro[q.id] = q; }); M.PELES.forEach(q => { pele[q.id] = q; }); M.POCA = 128;
  M.muroDe = id => muro[id] || null; M.peleDe = id => pele[id & 127] || null; M.jeitoMuro = id => (muro[id] && muro[id].k) || 0;
  // vidro deixa ver o que está atrás; 6 e 7 são espelho e metal, que são parede cheia
  M.ehVidro = id => { const k = M.jeitoMuro(id); return k > 0 && k !== 6 && k !== 7; };
  M.murosDe = cen => M.MUROS.filter(q => q.cen === cen || q.cen === '*'); M.pelesDe = cen => M.PELES.filter(q => q.cen === cen); M.vidrosDe = cen => M.murosDe(cen).filter(q => M.ehVidro(q.id));
  // só passa o que se conhece: estes dados podem vir de um arquivo de outra pessoa
  M.limpaMuro = (w, a, b) => { a = +a | 0; b = +b | 0; if (muro[a]) w.m = a; if (w.t === 2 && muro[b] && M.ehVidro(b)) w.v = b; return w; };
  // para o painel: as famílias de um cenário, na ordem em que aparecem
  M.familias = l => { const F = new Map(); for (const q of l) { if (!F.has(q.fam)) F.set(q.fam, []); F.get(q.fam).push(q); } return F; };
  // pele de chão: m.pele só existe no mapa que a usa. Sete bits para o número e um para a poça
  M.peleLe = m => m.pele || (m.pele = new Uint8Array(m.l * m.a)); M.temPele = p => !!p && p.some(v => v);
  M.limpaPele = p => { for (let i = 0; i < p.length; i++) if (p[i] & 127 && !pele[p[i] & 127]) p[i] &= 128; return M.temPele(p) ? p : null; };
  // copia um retângulo de pele: de s (largura sl, canto a, b) para m; sem pele na origem, limpa
  M.colaPele = (m, x0, y0, w, h, s, sl, a, b) => { if (!s && !m.pele) return; const P = M.peleLe(m); for (let y = 0; y < h; y++) { const k = (y0 + y) * m.l + x0; if (s) P.set(s.subarray((b + y) * sl + a, (b + y) * sl + a + w), k); else P.fill(0, k, k + w); } };
  M.recortaPele = (p, l, r) => { if (!p) return null; const w = r.x1 - r.x0, h = r.y1 - r.y0, o = new Uint8Array(w * h); for (let y = 0; y < h; y++) { const k = (y + r.y0) * l + r.x0; o.set(p.subarray(k, k + w), y * w); } return o; };
  M.discoMuro = w => w.v ? [w.m | 0, w.v] : w.m ? [w.m] : [];
  M.mesmoMuro = (a, b) => (a.m | 0) === (b.m | 0) && (a.v | 0) === (b.v | 0);
  // o vidro que se vê num trecho: a parede inteira de vidro ou o da janela
  M.vidroEm = w => w.t === 2 ? w.v | 0 : w.t ? 0 : M.ehVidro(w.m) ? w.m : 0;
  // vidro por onde uma ficha enxerga (js/nevoa.js)
  M.vidroLimpo = w => { const k = M.jeitoMuro(M.vidroEm(w)); return k === 1 || k === 4 || k === 8 || k > 8; };
  // luz da tela acesa: x, y, raio, altura, cor, miolo. A cor troca de quadrado em quadrado, como na própria tela
  M.corTela = u => { const s = Math.sin(Math.floor(u * .5) * 12.9898) * 43758.5453; return s - Math.floor(s) > .5 ? [.10, .85, 1] : [1, .16, .62]; };
  M.luzMuro = (w, ox, oy) => { if (M.jeitoMuro(M.vidroEm(w)) !== 5) return null; const x = (w.x1 + w.x2) / 2, y = (w.y1 + w.y2) / 2; return [x, y, 3.2, 1.1, ...M.corTela(x + ox + y + oy).map(v => v * .8), .3]; };
});
