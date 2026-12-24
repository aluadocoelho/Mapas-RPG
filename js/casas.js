/* A cara das casas. O reino dá a paleta, o clima dá o telhado, a riqueza dá o acabamento e o lugar dá a casa.
   A peça gravada no mapa continua a mesma (casa_2 em tal ponto, com tal giro): aqui se decide só como ela é desenhada, sempre igual no mesmo lugar.
   M.CASAS.tem(cen, q): esta peça é desenhada assim?   M.CASAS.cara(m, o, q): { chave, forma, l1, l2, lt, lb, pal, idade, hera, sem }   M.CASAS.malha(chave, forma): a malha pronta
   M.CASAS.FAMILIAS: a lista de famílias, com riqueza, clima, bairro e desenhos, para quem planeja as cidades. */
(function (M) {
  'use strict';
  const F = M.FEITO, lim = M.lim;
  // feitos de parede e de telhado: o número é a camada da textura em js/casas-gl.js
  const T = { reboco: 0, gasto: 1, taipa: 2, tijolo: 3, talhada: 4, bruta: 5, tabuaV: 6, tabuaH: 7, tronco: 8, concreto: 9, ondulada: 10, painel: 11, pastilha: 12, cortina: 13, canal: 14, escama: 15, ardosia: 16, tabuinha: 17, palha: 18, cobre: 19, zinco: 20, laje: 21, turfa: 22, madeira: 23, lisa: 24, folhagem: 25 };
  const pega = (S, l) => { let t = 0; for (const x of l) t += x[0]; let r = S() * t; for (const x of l) if ((r -= x[0]) <= 0) return x; return l[0]; };

  // ================================================================ paletas dos reinos
  /* par: [peso, feito, cor, segunda cor, junta, riqueza mínima, riqueza máxima]. tel: o mesmo, para telhado. arm: chance de enxaimel. */
  const R = {
    dnd: [
      { nome: 'Barro e cal', arm: .35, mad: ['#5a3d28', '#6e4c30'], porta: ['#2f6b62', '#8a3a2c', '#3f5f86', '#7a5a2e'], esq: '#6b4a30', ped: '#a2947d', cha: '#a8664c', flor: '#d8504a',
        par: [[4, 'reboco', '#e6d3a8', '#d8bd86', '#b59a70', 1, 3], [3, 'reboco', '#dcae6c', '#cf9a58', '#a87c46', 1, 3], [2, 'gasto', '#e2cda2', '#d2b67e', '#a8573c', 0, 2], [2, 'taipa', '#c79a63', '#b2834e', '#8d6539', 0, 1], [1.5, 'talhada', '#d9c7a0', '#c7b087', '#94815d', 2, 3]],
        tel: [[6, 'canal', '#b4532f', '#d0774a', '#6d2d1b', 1, 3], [2, 'canal', '#96462f', '#b8663f', '#54251a', 0, 3], [2, 'palha', '#b0904e', '#d0b268', '#6e5628', 0, 0], [1.2, 'escama', '#a8482c', '#c56a41', '#5b2417', 1, 3]] },
      { nome: 'Norte da ardósia', arm: .5, mad: ['#34291f', '#40332a'], porta: ['#9c3527', '#27496b', '#c08a2c', '#3b5a3c'], esq: '#efe8d8', ped: '#84868a', cha: '#7c7a7c', flor: '#e0b13c',
        par: [[5, 'reboco', '#eceae2', '#d8d8d2', '#a9aaa8', 1, 3], [2, 'reboco', '#c9d1d2', '#b2bdc1', '#8c979c', 1, 3], [3, 'bruta', '#9a9c9d', '#7f858b', '#c9c7bd', 0, 3], [2, 'talhada', '#b9bcbd', '#a3a8ac', '#6f7479', 2, 3], [1, 'tabuaV', '#7c6a55', '#655443', '#3d3127', 0, 1]],
        tel: [[6, 'ardosia', '#4a596b', '#6c7f93', '#232b36', 1, 3], [2, 'ardosia', '#5a5868', '#7c7a8a', '#2c2a36', 1, 3], [2, 'tabuinha', '#6d6257', '#8c8072', '#362f28', 0, 1], [1, 'cobre', '#4f8f80', '#7db6a2', '#2f5b52', 3, 3]] },
      { nome: 'Casas de tinta', arm: .12, mad: ['#4a3529', '#5b4232'], porta: ['#f0e6cf', '#224c5c', '#7c2f3c', '#d49a2f'], esq: '#f6efdf', ped: '#9b9086', cha: '#9a5a48', flor: '#f0e27a',
        par: [[3, 'reboco', '#e2a93c', '#d49628', '#b07a1f', 1, 3], [3, 'reboco', '#cf6f5a', '#bd5c4a', '#94453a', 1, 3], [3, 'reboco', '#6fa39a', '#5b9088', '#456f69', 1, 3], [3, 'reboco', '#6f95b8', '#5d82a6', '#456280', 1, 3], [2, 'reboco', '#e9ddc0', '#dccaa2', '#b3a078', 1, 3], [2, 'tabuaH', '#a9bfa0', '#94ac8c', '#5f7359', 0, 2], [2, 'gasto', '#dba08a', '#c98a74', '#9a5442', 0, 1]],
        tel: [[5, 'escama', '#574540', '#77605a', '#2b2220', 1, 3], [2, 'ardosia', '#4d4a52', '#6c6973', '#26242a', 1, 3], [2, 'tabuinha', '#7b6552', '#9a836b', '#3e3227', 0, 1], [1.5, 'canal', '#a4503a', '#c47152', '#5c281c', 1, 3]] },
      { nome: 'Tijolo e degrau', arm: .05, mad: ['#3a2d25', '#4b3a2e'], porta: ['#f2ecdc', '#1f3f5c', '#2e5b41', '#1d1d22'], esq: '#f0e9d8', ped: '#b5aa96', cha: '#8c4a38', flor: '#e87f9a', degrau: .6,
        par: [[6, 'tijolo', '#a2503b', '#bd6a4e', '#d8c6ab', 1, 3], [3, 'tijolo', '#7c3c33', '#955043', '#c2ae98', 1, 3], [2, 'tijolo', '#c08a5c', '#d3a274', '#e6d8bd', 1, 3], [2, 'reboco', '#efe6d2', '#dfd2b5', '#b8a986', 2, 3], [2, 'tabuaV', '#6f6355', '#857767', '#3b332b', 0, 1]],
        tel: [[5, 'ardosia', '#474653', '#666575', '#22212b', 1, 3], [3, 'canal', '#a04a34', '#bf6a4a', '#5a271b', 0, 3], [2, 'escama', '#6b3b38', '#8b5450', '#351c1b', 1, 3]] },
      { nome: 'Cobre velho', arm: .15, mad: ['#5c4a36', '#6d5941'], porta: ['#7a2f38', '#274c44', '#c4a24c', '#40304f'], esq: '#d9cfb8', ped: '#c2b698', cha: '#b0a184', flor: '#c65a72',
        par: [[4, 'talhada', '#dccfae', '#cbbb94', '#9b8a67', 1, 3], [3, 'reboco', '#e4d9bd', '#d3c49d', '#a99a77', 1, 3], [2, 'bruta', '#bfb08f', '#a89876', '#d9cdae', 0, 2], [2, 'reboco', '#b9c4a8', '#a5b292', '#7f8c6e', 1, 3]],
        tel: [[5, 'cobre', '#5a9a88', '#8cc2ad', '#356b60', 2, 3], [4, 'escama', '#4f7d70', '#6f9f8f', '#2a463f', 1, 3], [2, 'tabuinha', '#75664f', '#94836a', '#3b3225', 0, 1], [1, 'ardosia', '#54635f', '#748581', '#2a3331', 1, 3]] },
      { nome: 'Cal e anil', arm: 0, mad: ['#6a5238', '#7d6345'], porta: ['#1f5fa0', '#2a7fb0', '#1f6f7f', '#d8b04a'], esq: '#2a6aa6', ped: '#cfc5b0', cha: '#efe9dc', flor: '#d63f86',
        par: [[7, 'reboco', '#f6f2e8', '#e9e3d4', '#cfc6b2', 1, 3], [2, 'reboco', '#f1dcc4', '#e4c8a8', '#c4a684', 1, 3], [2, 'gasto', '#efe8d8', '#dfd4bd', '#c0a888', 0, 1], [1, 'bruta', '#d8ccb2', '#c4b698', '#eee6d4', 0, 2]],
        tel: [[5, 'canal', '#c98a63', '#e0aa82', '#84543a', 1, 3], [2, 'laje', '#e8e0cf', '#d6ccb6', '#b4a88f', 0, 3], [2, 'canal', '#b86a48', '#d18a62', '#6f3b27', 0, 3]] },
      { nome: 'Musgo e pedra', arm: .3, mad: ['#4b3b29', '#5d4a34'], porta: ['#4e6b3a', '#8a5a2a', '#345a63', '#7c3428'], esq: '#7a6446', ped: '#8a8874', cha: '#838270', flor: '#f0d24c', hera: .5, idade: .3,
        par: [[5, 'bruta', '#a19d86', '#868570', '#c4bfa4', 0, 3], [2, 'talhada', '#b3ae96', '#9b977f', '#6d6a55', 2, 3], [3, 'reboco', '#dcd6bb', '#c9c19f', '#9f987a', 1, 3], [2, 'tronco', '#8a6a45', '#6e5335', '#cdbf9c', 0, 1], [2, 'taipa', '#bba67a', '#a48f63', '#7f6c46', 0, 1]],
        tel: [[5, 'tabuinha', '#6f6a48', '#8f8a60', '#343220', 0, 3], [2, 'palha', '#8f7f4e', '#b3a167', '#554a29', 0, 1], [3, 'ardosia', '#58645a', '#778479', '#2b332d', 1, 3], [1.5, 'turfa', '#6d8a42', '#8fae58', '#4a5e2c', 0, 1]] },
      { nome: 'Vinho e violeta', arm: .55, mad: ['#3d2a22', '#4b342a'], porta: ['#c79a3a', '#3f2f5e', '#275650', '#e8dcc4'], esq: '#5a3c34', ped: '#8f897f', cha: '#8a5f50', flor: '#f2c4d2',
        par: [[4, 'reboco', '#ecdcd0', '#ddc7ba', '#b59a90', 1, 3], [3, 'reboco', '#d3a7a0', '#c2918b', '#976c68', 1, 3], [1.5, 'reboco', '#cbbfc6', '#b6a8b0', '#887c86', 1, 3], [2, 'reboco', '#e6c998', '#d6b57e', '#a88a5a', 0, 3], [1.2, 'tijolo', '#91553f', '#a96b51', '#cbb8a0', 1, 3], [2, 'taipa', '#c0a08c', '#a98975', '#836653', 0, 1]],
        tel: [[2.5, 'escama', '#7a4438', '#99614f', '#3f221c', 1, 3], [3, 'escama', '#a0623f', '#bd8058', '#55321f', 1, 3], [2, 'escama', '#5f6148', '#7e8060', '#33351f', 0, 3], [2, 'ardosia', '#4e4260', '#6e6184', '#26202f', 1, 3], [2, 'tabuinha', '#6d4f4c', '#8c6b66', '#372625', 0, 1]] }
    ],
    cthulhu: [
      { nome: 'Costa cinza', mad: ['#3e3a35', '#4d4841'], porta: ['#5b2a26', '#24383a', '#6d5a34', '#20201f'], esq: '#d8d4c4', ped: '#6d6c68', cha: '#6e4a3f', flor: '#8a8f5a', idade: .45,
        par: [[4, 'tabuaH', '#8f978f', '#7b857f', '#474f4c', 0, 3], [3, 'tabuaH', '#c4bfac', '#aea995', '#75705f', 1, 3], [2, 'tabuinha', '#7e776b', '#665f54', '#38332c', 0, 2], [2, 'tijolo', '#6b3f38', '#7f5048', '#a2968a', 1, 3]],
        tel: [[5, 'ardosia', '#3c4346', '#5a6366', '#1c2022', 1, 3], [3, 'tabuinha', '#5b544a', '#776e61', '#2b2721', 0, 3], [1, 'zinco', '#6c7473', '#878f8d', '#7a4a33', 0, 1]] },
      { nome: 'Sangue de boi', mad: ['#332420', '#432f29'], porta: ['#d9d0b8', '#1e2f33', '#3b4a2f', '#7c6a3a'], esq: '#e2dcc8', ped: '#75706a', cha: '#6a3f36', flor: '#a89a5a', idade: .4,
        par: [[4, 'tabuaH', '#7c3a32', '#692f29', '#3a1a17', 0, 3], [2, 'tabuaH', '#9a8f7a', '#857a66', '#51493c', 0, 3], [3, 'tijolo', '#7a463a', '#8e594a', '#b0a392', 1, 3], [2, 'tabuaV', '#5e4a3f', '#4c3b32', '#2a201b', 0, 1]],
        tel: [[5, 'ardosia', '#3a3b44', '#575964', '#1b1c22', 1, 3], [2, 'escama', '#4c3b3a', '#69524f', '#251c1b', 1, 3], [3, 'tabuinha', '#544a40', '#6f6355', '#28221c', 0, 2]] },
      { nome: 'Verde de limo', mad: ['#2f352c', '#3c4438'], porta: ['#7a5b2e', '#4b2430', '#d2cbb4', '#1f2b2b'], esq: '#cfccb2', ped: '#63675c', cha: '#5f5046', flor: '#6f8a4a', idade: .7, hera: .5,
        par: [[4, 'tabuaH', '#7a8770', '#66745e', '#3a4436', 0, 3], [2, 'tabuaH', '#a7a78a', '#919276', '#5a5b46', 1, 3], [3, 'bruta', '#80837a', '#6a6e66', '#a5a596', 0, 3], [2, 'gasto', '#b3ae97', '#9d9880', '#6d4f42', 0, 2]],
        tel: [[4, 'tabuinha', '#4e5544', '#69705b', '#24281f', 0, 3], [4, 'ardosia', '#40504b', '#5d6e68', '#1d2623', 1, 3], [1, 'cobre', '#4c7d6e', '#73a18f', '#2b4c44', 3, 3]] },
      { nome: 'Azul de luto', mad: ['#2b2f38', '#383d48'], porta: ['#8a7a48', '#5a2430', '#d4d2c6', '#22262c'], esq: '#dcdcd2', ped: '#6a6e74', cha: '#5c4440', flor: '#9aa3b8', idade: .4,
        par: [[4, 'tabuaH', '#6b7c8c', '#596978', '#303b46', 0, 3], [2, 'tabuaH', '#b9b7ad', '#a3a197', '#6b6a62', 1, 3], [2, 'tabuinha', '#6f6f6d', '#595a5a', '#2f3031', 0, 2], [2, 'tijolo', '#5e3b3d', '#714b4c', '#9a918c', 1, 3]],
        tel: [[6, 'ardosia', '#363d4b', '#525b6c', '#191d25', 1, 3], [2, 'tabuinha', '#53504d', '#6d6965', '#282624', 0, 2]] }
    ],
    cyberpunk: [
      { nome: 'Rosa e ciano', neon: ['#ff3fb4', '#2fe6ff'], mad: ['#2a2f3a', '#353b48'], porta: ['#7c2350', '#1c5a6a', '#c0a020', '#3a3f4a'], esq: '#3c4352', ped: '#3a3f49', cha: '#4a505c', flor: '#ff3fb4',
        par: [[4, 'painel', '#4a5262', '#5c6678', '#20252f', 1, 3], [3, 'concreto', '#6a6d75', '#5a5d66', '#33363d', 0, 3], [2, 'cortina', '#1d2c3a', '#2b4256', '#5b6a7a', 2, 3], [2, 'pastilha', '#5c3a56', '#6e4a68', '#2a1c28', 1, 3], [6, 'ondulada', '#5e6a70', '#7a5a48', '#3a2c26', 0, 0]] },
      { nome: 'Laranja e petróleo', neon: ['#ff8a1f', '#19d3b0'], mad: ['#2f2a28', '#3e3733'], porta: ['#b8501c', '#1f5f58', '#d8b43a', '#3a3836'], esq: '#4a4540', ped: '#46423e', cha: '#57504a', flor: '#ff8a1f',
        par: [[4, 'concreto', '#666669', '#56575c', '#303136', 0, 3], [3, 'painel', '#4c5258', '#5e666c', '#22262a', 1, 3], [2, 'pastilha', '#2f5f5c', '#3f7672', '#173230', 1, 3], [2, 'tijolo', '#4f4450', '#625562', '#2c2830', 1, 2], [6, 'ondulada', '#6f6a5e', '#8c5230', '#3a2a20', 0, 0]] },
      { nome: 'Verde ácido', neon: ['#a6ff2f', '#9a5cff'], mad: ['#262b2c', '#32393a'], porta: ['#4c7a1f', '#4a3488', '#c8c43a', '#33393a'], esq: '#3a4344', ped: '#3b4141', cha: '#4a5252', flor: '#a6ff2f',
        par: [[4, 'painel', '#46504f', '#586362', '#1d2322', 1, 3], [3, 'cortina', '#182a28', '#27423e', '#50605c', 2, 3], [3, 'concreto', '#62686a', '#53595b', '#2e3233', 0, 3], [2, 'pastilha', '#3d3a5c', '#4d4a70', '#1d1b2c', 1, 3], [6, 'ondulada', '#59655e', '#7a6a3c', '#33332a', 0, 0]] },
      { nome: 'Brasa e luar', neon: ['#ff3a3a', '#ffd9a0'], mad: ['#2b2426', '#3a3033'], porta: ['#a01f28', '#d8c8a8', '#33404f', '#2c2a2e'], esq: '#4b4146', ped: '#443e41', cha: '#544c50', flor: '#ff3a3a',
        par: [[4, 'concreto', '#676470', '#565460', '#302e36', 0, 3], [3, 'pastilha', '#453246', '#59415a', '#1f1724', 1, 3], [3, 'painel', '#4e4a50', '#605c64', '#232126', 1, 3], [2, 'cortina', '#2a2024', '#403036', '#6a5a5e', 2, 3], [6, 'ondulada', '#6b6464', '#84503c', '#3a2a26', 0, 0]] }
    ],
    moderno: [
      { nome: 'Bairro claro', mad: ['#7a5a40', '#8c6a4c'], porta: ['#9a2f2a', '#2c4a6b', '#3d5f45', '#2a2a2c'], esq: '#fbfaf5', ped: '#a5a097', cha: '#9a5a48', flor: '#e8606a',
        par: [[4, 'tabuaH', '#f0ede2', '#e2ded0', '#b5b1a2', 1, 3], [3, 'tabuaH', '#b6c6cf', '#a3b5bf', '#73838c', 1, 3], [2, 'tabuaH', '#e6d8a8', '#d8c892', '#a8996a', 1, 3], [3, 'tijolo', '#a8604a', '#ba735b', '#d6cbbb', 1, 3], [2, 'reboco', '#ece4d4', '#ded4c0', '#b3a992', 1, 3]],
        tel: [[5, 'escama', '#5b5f66', '#7a7f87', '#2f3237', 1, 3], [3, 'escama', '#6e5546', '#8d7160', '#3a2c24', 1, 3], [1.5, 'canal', '#b0583c', '#cd7a55', '#6a3020', 1, 3]] },
      { nome: 'Sol e telha', mad: ['#6b4a32', '#7f5b3f'], porta: ['#2f6f6a', '#b0622a', '#f3ece0', '#3a4a5c'], esq: '#efe6d6', ped: '#b8a88e', cha: '#c08468', flor: '#f0a03a',
        par: [[4, 'reboco', '#f2dfc0', '#e6cda4', '#bfa57c', 1, 3], [3, 'reboco', '#e8b48c', '#dba077', '#b07c58', 1, 3], [2, 'reboco', '#f6f1e6', '#e9e1d0', '#c2b79f', 1, 3], [2, 'reboco', '#c5d0b4', '#b2bf9f', '#8a977a', 1, 3], [1.5, 'pastilha', '#d8cdb8', '#c6b99f', '#988c74', 2, 3]],
        tel: [[7, 'canal', '#bb5c3c', '#d98459', '#74351f', 1, 3], [2, 'laje', '#b9b4aa', '#a8a297', '#87827a', 1, 3], [1, 'canal', '#8c4a38', '#ab6650', '#4e261c', 1, 3]] },
      { nome: 'Concreto e madeira', mad: ['#9a6a40', '#ad7c50'], porta: ['#1f2224', '#c4692c', '#8f8a80', '#24474e'], esq: '#26292c', ped: '#8c8c8a', cha: '#77736e', flor: '#d9c04a',
        par: [[4, 'concreto', '#c3c1bb', '#b1afa8', '#86847e', 1, 3], [3, 'reboco', '#f4f3ef', '#e4e3dd', '#bcbab3', 1, 3], [3, 'tabuaV', '#a87448', '#8f6039', '#573820', 1, 3], [2, 'tijolo', '#5f5a57', '#726c68', '#8e8882', 1, 3]],
        tel: [[6, 'laje', '#a9aaa8', '#979895', '#767774', 1, 3], [3, 'zinco', '#5b6266', '#747c80', '#4a4f52', 1, 3], [1, 'escama', '#4a4c50', '#66696e', '#26282a', 1, 3]] },
      { nome: 'Tijolinho', mad: ['#4f3a2c', '#614838'], porta: ['#22402f', '#7a2730', '#d8b24a', '#20262c'], esq: '#f3efe4', ped: '#b2ab9c', cha: '#8a4736', flor: '#f0f0e8',
        par: [[6, 'tijolo', '#9c5140', '#b16451', '#cdbfac', 1, 3], [3, 'tijolo', '#c39a72', '#d2ac85', '#e2d6c0', 1, 3], [2, 'tijolo', '#6d4038', '#805048', '#a89a8c', 1, 3], [2, 'tabuaH', '#d9dccf', '#c8ccbd', '#989c8c', 1, 2]],
        tel: [[5, 'ardosia', '#4b4f58', '#686d78', '#25282e', 1, 3], [3, 'escama', '#5a4a44', '#786560', '#2e2522', 1, 3]] }
    ]
  };
  // o que o clima manda no telhado: base entra sempre, usa diz o que do reino continua valendo, alto quanto ele empina
  const TEL_CLIMA = {
    neve: { base: [[5, 'ardosia', '#4d5a68', '#6d7c8b', '#252c34', 1, 3], [5, 'tabuinha', '#6a5a4c', '#887668', '#342b23', 0, 3], [3, 'turfa', '#8a9470', '#a4ac88', '#5a6244', 0, 1]], usa: ['ardosia', 'tabuinha', 'escama', 'cobre'], alto: 1.34 },
    selva: { base: [[6, 'palha', '#94824c', '#b8a565', '#574a28', 0, 3], [2, 'palha', '#7d7a4a', '#a09c62', '#484527', 0, 3], [2, 'tabuinha', '#6b5a40', '#8a7756', '#352b1c', 1, 3]], usa: [], alto: 1.2 },
    vulcao: { base: [[6, 'ardosia', '#35343a', '#524f57', '#18171b', 0, 3], [3, 'escama', '#4a3532', '#694c47', '#231817', 1, 3]], usa: ['ardosia'], alto: .95 },
    deserto: { base: [[6, 'laje', '#d8b684', '#c9a26c', '#a07c4c', 0, 3]], usa: [], alto: 1 }
  };
  const ADOBE = [[4, 'taipa', '#d9ab74', '#c89660', '#a2733f', 0, 3], [4, 'reboco', '#e6c79a', '#d8b482', '#ad8a5a', 0, 3], [2, 'reboco', '#f0e0c2', '#e2cda6', '#bca57c', 1, 3], [2, 'taipa', '#c98a5c', '#b5764a', '#8c5732', 0, 2], [1, 'talhada', '#e0c493', '#cfae79', '#a08150', 2, 3]];
  const LAJE = { cyberpunk: [[1, 'laje', '#4a4e57', '#5c616b', '#2c2f36', 0, 3]], moderno: [[1, 'laje', '#a8a59e', '#98958d', '#77746d', 0, 3], [1, 'laje', '#8b8f92', '#7b7f83', '#5e6265', 0, 3]] }, ACO = [[1, 'zinco', '#3d4956', '#536273', '#6a4a52', 0, 3], [1, 'ardosia', '#2f3a49', '#46566a', '#161b24', 0, 3]], CHAPA = [[1, 'zinco', '#5b646a', '#75808a', '#8a5236', 0, 3], [1, 'zinco', '#6d5a4e', '#8a7362', '#8a4a2c', 0, 3]];

  /* As construções do D&D que têm modelo próprio ficam com o modelo e ganham pele: o telhado recebe a cor do reino e o reboco vira outra parede entre as vigas.
     id: [altura do beiral, cor média do telhado na folha, de que ele é, 1 se a cor do telhado pode mudar (loja guarda a dela, que serve de placa)] */
  const PELES = { capela: [1.3, 97, 100, 97, 'pedra', 0], casa_1: [1.15, 133, 82, 51, 'telha', 1], casa_2: [1.15, 131, 88, 57, 'telha', 1], casa_3: [1.15, 134, 83, 52, 'telha', 1], taverna: [1.3, 135, 83, 52, 'telha', 0], estalagem: [0.95, 113, 61, 48, 'telha', 0], armeiro: [0.85, 115, 61, 49, 'telha', 0], boticario: [0.8, 86, 113, 93, 'telha', 0], livraria: [0.9, 83, 93, 97, 'telha', 0], joalheiro: [1.55, 76, 95, 105, 'telha', 0], alfaiate: [0.65, 140, 109, 64, 'telha', 0], padaria: [0.6, 138, 87, 55, 'telha', 0], guilda: [1.85, 82, 108, 89, 'telha', 0], banco: [1.45, 87, 118, 98, 'telha', 0], quartel: [1.45, 117, 71, 60, 'telha', 0], mansao_1: [1.95, 77, 93, 102, 'telha', 1], mansao_2: [1.9, 142, 89, 57, 'telha', 1], sobrado_1: [1.5, 134, 83, 52, 'telha', 1], sobrado_2: [1.5, 114, 60, 48, 'telha', 1], sobrado_3: [1.5, 81, 93, 101, 'telha', 1], sobrado_4: [1.5, 143, 111, 61, 'telha', 1], ferraria: [1.1, 93, 93, 87, 'telha', 0], sobrado_5: [1.5, 110, 96, 74, 'tabua', 1], casebre_2: [1.1, 123, 106, 82, 'tabua', 1], casebre_3: [1.3, 106, 92, 70, 'tabua', 1], armazem: [1.5, 111, 97, 74, 'tabua', 0], acougue: [0.8, 112, 96, 74, 'tabua', 0], cabana_1: [0.95, 135, 107, 60, 'palha', 1], cabana_2: [0.8, 136, 109, 62, 'palha', 1], casebre_1: [1.1, 137, 109, 61, 'palha', 1], estabulo: [0.85, 146, 115, 64, 'palha', 0] };
  const PALHA = [[4, 'palha', '#b08a40', '#d2ae60', '#6e5628'], [2, 'palha', '#8c7a50', '#ab9a72', '#5a5038'], [1.5, 'palha', '#7d7540', '#9f965a', '#484527'], [3, 'palha', '#c49c44', '#e0bf6c', '#7a6030'], [1.5, 'palha', '#84603a', '#a57f52', '#4a3420']];
  // no deserto, o que não é casa também é caiado: telhado de barro liso no lugar da telha e da ardósia
  const BARRO = [[3, 'barro', '#c4925a', '#d9ae78', '#7d5a36'], [2, 'barro', '#b67f50', '#cd9a68', '#6e4a2e'], [2.5, 'barro', '#d8bd92', '#e8d3ae', '#96784e']];
  const TABUA = [[3, 'tabuinha', '#6d6257', '#8c8072', '#362f28'], [2, 'tabuinha', '#7b6148', '#9a7f62', '#3e3024'], [2, 'tabuinha', '#66684c', '#84876a', '#343626'], [1, 'tabuinha', '#54504c', '#706b65', '#2a2725']];
  // o que a telha de escama também pode ser num reino: um telhado em cada quatro foge da regra, como em vila de verdade
  const SOLTA = [[3, 'escama', '#9a583a', '#b8754e', '#54301f'], [2, 'escama', '#7c4a38', '#9a6450', '#432820'], [2, 'ardosia', '#535c66', '#737d88', '#2a3038'], [2, 'escama', '#6b5a48', '#8a7660', '#383026'], [1.5, 'escama', '#5d6a4a', '#7c8a64', '#303826']];

  const mil = v => Math.round(v * 1000) / 1000;
  // ================================================================ quem é desenhado assim
  // família da peça: [forma, riqueza de base, quantos desenhos, bairros]
  const Q = {
    dnd: { casa: ['casa', 1.35, 14, ['mercado', 'casas', 'oficios', 'campo']], cabana: ['cabana', .3, 10, ['campo', 'porto', 'cortico']], casebre: ['casebre', .1, 12, ['cortico', 'porto', 'campo']], sobrado: ['sobrado', 1.9, 16, ['mercado', 'nobre', 'porto', 'casas']], mansao: ['mansao', 2.8, 10, ['nobre']] },
    cthulhu: { casarao: ['casarao', 2.4, 10, ['nobre', 'casas']], casebre: ['casebre_mar', .7, 10, ['casas', 'porto']], galpao: ['galpao', .5, 6, ['porto', 'oficios']] },
    cyberpunk: { predio: ['predio_neon', 2, 14, ['centro', 'mercado']], barraco: ['barraco', .1, 10, ['cortico', 'porto']] },
    moderno: { casa: ['casa_moderna', 1.8, 14, ['casas', 'campo']], predio: ['predio_moderno', 2, 10, ['centro', 'mercado']], loja: ['loja_moderna', 1.6, 8, ['mercado', 'centro']] }
  };
  const JAN = {
    dnd: r => ({ w: r > 1.5 ? .4 : .36, h: r > 1.5 ? .54 : .44, est: 'cruz', folhas: r > .5 ? .62 : .3, flor: r > .8 ? .4 : .1 }), cthulhu: () => ({ w: .36, h: .64, est: 'guilhotina', folhas: .35, flor: 0, verga: true }),
    cyberpunk: () => ({ w: .5, h: .42, est: 'faixa', folhas: 0, flor: 0, k: F.metal }), moderno: () => ({ w: .58, h: .54, est: 'guilhotina', folhas: .3, flor: .15 })
  };
  const HZ = new Map(), hex = h => { let c = HZ.get(h); if (!c) HZ.set(h, c = M.hex(h).map(v => v * 255)); return c; }, tinge = (c, k) => c.map((v, i) => lim(v * (1 + (k[i] || 0)), 0, 255)), serve = (l, r, usa) => { const q = l.filter(p => r >= p[5] - .35 && r <= p[6] + .65 && (!usa || usa.includes(p[1]))); return q.length ? q : usa ? [] : l; };
  const CARA = Symbol('cara'), VOLTA = 1 << 18, volta = x => ((x % VOLTA) + VOLTA) % VOLTA;
  /* de que reino é um ponto. No mundo, quem responde é o lugar mais perto (reinoDe); num mapa solto, a semente dele */
  // no mundo o país do lugar mais perto dá o reino: a mesma terra tem a mesma cara de ponta a ponta
  let deReino = (m, X, Y) => { const D = m.mundo && M.app && M.app.Mu && M.app.Mu.D; if (!D || !D.lugares) return null; let a = null, da = 1e18; for (const l of D.lugares) { let x = Math.abs(l.x - X); if (x > VOLTA / 2) x = VOLTA - x; const y = l.y - Y, d = x * x + y * y; if (d < da) { a = l; da = d; } } return a && a.p !== undefined && a.p !== null ? M.semente('reino ' + String(a.p.n || a.p)) >>> 0 : null; };
  const semDe = m => m.semNum === undefined ? M.semente(String(m.semente)) : m.semNum >>> 0, reino = (m, X, Y) => { const r = deReino && deReino(m, X, Y); return r === null || r === undefined ? semDe(m) : r; };
  const C = M.CASAS = {
    T, REINOS: R, CARA, liga: true, fora: { cyberpunk: 1 }, tem: (cen, q) => !!(C.liga && !C.fora[cen] && q && !q.img && Q[cen] && Q[cen][q.familia]), reinoDe: f => { deReino = f; },
    PELES,
    // fora: cenários em que a peça de sempre ainda ganha da malha nova. A nova continua pronta em escolhe e malha
    // desenhada da malha nova? No D&D só no deserto, onde a vila é de terraço; no resto vale o modelo com pele
    nova: (m, o, q) => C.tem(m.cenario, q) && (m.cenario !== 'dnd' || M.climaEm(m, lim(o.x, 0, m.larg - .01), lim(o.y, 0, m.alt - .01)) === 'deserto'),
    tempele: (cen, q) => !!(C.liga && cen === 'dnd' && q && !q.img && PELES[q.id]),
    pele(m, o, q) {
      const cl = M.climaEm(m, lim(o.x, 0, m.larg - .01), lim(o.y, 0, m.alt - .01)), k = o[CARA]; if (k && k.pele && k.cl === cl && k.q === q.id) return k.pele;
      const n = k && k.q === q.id ? k.n : C.numero(m, o), re = k ? k.re : reino(m, volta(o.x + (m.ox || 0)), o.y + (m.oy || 0)), S = M.Sorte(n), E = R.dnd[re % R.dnd.length], [, r0, g0, b0, tipo, muda] = PELES[q.id], base = Q.dnd[q.familia] ? Q.dnd[q.familia][1] : 1.7, r = lim(base + (S() - .5) * 1.1, 0, 3);
      const pr = serve(cl === 'deserto' ? ADOBE : E.par, r).filter((p, i, l) => p[1] !== 'tronco' && (base > .5 || p[5] === 0 || !l.some(v => v[5] === 0 && v[1] !== 'tronco'))), p1 = pega(S, pr), seco = cl === 'deserto' && tipo !== 'palha', nu = tipo === 'pedra' && !seco, tt = tipo === 'palha' ? PALHA : seco ? BARRO : tipo === 'tabua' ? TABUA : S.chance(.4) ? SOLTA : E.tel.filter(p => !/palha|laje|turfa/.test(p[1])), pt = pega(S, tt), j = () => { const f = (S() - .5) * .16, g = (S() - .5) * .07; return [f + g, f, f - g]; }, j1 = j(), j3 = j(), P = (h, k) => tinge(hex(h), k);
      const A = muda || seco ? P(pt[2], j3) : tinge([r0, g0, b0], j3), B = muda || seco ? P(pt[3], j3) : A.map(v => Math.min(255, v * 1.25)), mad = hex(S.um(E.mad)), pal = [P(p1[2], j1), P(p1[3], j1), P(p1[4], j1), P(p1[2], j1), P(p1[3], j1), P(p1[4], j1), A, B, P(pt[4], j3), mad, hex(E.ped), hex(S.um(E.porta)), hex(E.esq), hex(E.flor), hex(E.cha), hex(E.ped), hex(E.flor)];
      const me = A.map((v, i) => v * .6 + B[i] * .4), re3 = [r0, g0, b0].map((v, i) => lim(me[i] / v, .35, 2.4)), idade = lim((E.idade || .15) + (1.6 - r) * .2 + (S() - .5) * .45, 0, .99), hera = tipo !== 'palha' && cl !== 'deserto' && S.chance((E.hera || .12) * (cl === 'selva' ? 3 : 1)) ? S.entre(.4, .95) : 0;
      const z = { razao: nu ? null : re3, nu, seco, pal, camada: T[p1[1]], idade, hera, sem: (n % 9973) / 9973, reino: E.nome, feitos: [p1[1], pt[1]] }; try { o[CARA] = { ...(k || {}), cl, q: q.id, cen: m.cenario, n, re, r: k && k.cl === cl ? k.r : null, pele: z }; } catch (e) { /* congelada */ } return z;
    },
    // a cara de uma peça. Fica presa a ela: ao ser arrastada ou copiada, a casa não vira outra
    cara(m, o, q) {
      const k = o[CARA], cl = M.climaEm(m, lim(o.x, 0, m.larg - .01), lim(o.y, 0, m.alt - .01)); if (k && k.cl === cl && k.q === q.id && k.cen === m.cenario && k.r) return k.r;
      const n = k && k.q === q.id ? k.n : C.numero(m, o), re = k ? k.re : reino(m, volta(o.x + (m.ox || 0)), o.y + (m.oy || 0)), r = C.escolhe(m.cenario, q, n, re, cl); try { o[CARA] = { cl, q: q.id, cen: m.cenario, n, re, r }; } catch (e) { /* peça congelada: decide de novo na próxima */ } return r;
    },
    // três casas, como o arquivo guarda: quem salva e abre encontra a mesma casa
    numero: (m, o) => M.semente('cara ' + Math.round(volta(mil(o.x) + (m.ox || 0)) * 8 + .013) + ' ' + Math.round((mil(o.y) + (m.oy || 0)) * 8 + .013) + ' ' + semDe(m)) || 1,
    // n: o número da casa; re: o número do reino. Mesma entrada, mesma casa
    escolhe(cen, q, n, re, clima) {
      const [forma, base, nv] = Q[cen][q.familia], S = M.Sorte(n), E = R[cen][re % R[cen].length], TC = cen === 'cyberpunk' ? null : TEL_CLIMA[clima], r = lim(base + (S() - .5) * 1.1, 0, 3), rico = Math.round(r), v = S() * nv | 0, dnd = cen === 'dnd', pp = serve(clima === 'deserto' && dnd ? ADOBE : E.par, r);
      const p1 = pega(S, pp), seg = pp.filter(p => p !== p1), duro = /tijolo|bruta|talhada|tronco/, p2 = S.chance(.55) && seg.length ? pega(S, seg.map(p => [p[0] * (duro.test(p[1]) && !duro.test(p1[1]) ? .25 : 1), ...p.slice(1)])) : p1; // embaixo pedra e em cima reboco, quase nunca o contrário
      let tt; if (cen === 'cyberpunk') tt = forma === 'barraco' || v % 7 === 2 || v % 7 === 5 ? (forma === 'barraco' ? CHAPA : ACO) : LAJE.cyberpunk; else if (forma === 'predio_moderno' || forma === 'loja_moderna') tt = LAJE.moderno; else if (TC) tt = serve(TC.base, r).concat(serve(E.tel, r, TC.usa)); else tt = serve(E.tel, r);
      const pt = pega(S, tt), tel = pt[1] === 'palha' || pt[1] === 'turfa' ? 'palha' : pt[1] === 'laje' ? 'laje' : 'telha', arm = dnd && clima !== 'deserto' && /reboco|gasto|taipa/.test(p2[1]) && S.chance((E.arm || 0) * (r < .7 ? .6 : 1)) ? 1 : 0, cruz = S() * 3 | 0, degrau = E.degrau && tel === 'telha' && S.chance(E.degrau) ? 1 : 0, cl = TC ? clima : '';
      const jt = () => { const f = (S() - .5) * .13, g = (S() - .5) * .05; return [f + g, f, f - g]; }, j1 = jt(), j2 = p2 === p1 ? j1 : jt(), j3 = jt(), P = (h, j) => tinge(hex(h), j), neo = E.neon || [E.flor, E.flor], fl = S.chance(.5) ? 1 : 0, liso = /zinco|cobre/.test(pt[1]) ? 1 : 0;
      const pal = [P(p1[2], j1), P(p1[3], j1), P(p1[4], j1), P(p2[2], j2), P(p2[3], j2), P(p2[4], j2), P(pt[2], j3), P(pt[3], j3), P(pt[4], j3), hex(S.um(E.mad)), hex(E.ped), hex(S.um(E.porta)), hex(E.esq), hex(neo[fl]), hex(E.cha), /talhada|bruta|concreto/.test(p1[1]) ? P(p1[2], [.08, .08, .07]) : P(E.ped, [.16, .15, .12]), hex(neo[1 - fl])];
      const f = { nome: forma, cen, v, tel, liso, arm, cruz: arm ? cruz : 0, rico, clima: cl, degrau, L: q.lx, A: q.ly, alto: TC ? TC.alto : 1 };
      return { chave: [cen, q.id, v, tel, liso, arm, f.cruz, rico, cl, degrau].join('|'), forma: f, l1: T[p1[1]], l2: T[p2[1]], lt: T[pt[1]], lb: rico > 1 || cen === 'moderno' ? T.talhada : cen === 'cyberpunk' ? T.concreto : T.bruta, pal, idade: lim((E.idade || .12) + (1.6 - r) * .22 + (S() - .5) * .3, 0, 1), hera: cen !== 'cyberpunk' && clima !== 'deserto' && S.chance((E.hera || .1) * (clima === 'selva' ? 3 : 1)) ? S.entre(.4, 1) : 0, sem: (n % 9973) / 9973, reino: E.nome, feitos: [p1[1], p2[1], pt[1]] };
    },
    malha(chave, f) {
      const S = M.Sorte(M.semente('forma ' + chave)), m = M.MalhaCasa(S), r = f.rico, torto = f.cen === 'dnd' ? 1.25 - r * .3 : f.cen === 'cthulhu' ? .8 : 0, c = { ...f, jan: JAN[f.cen](r), porta: { w: .5, h: .84, est: r > 1.5 ? 'painel' : 'tabua', lampada: r > .5 && S.chance(.6), alpendre: 0, degraus: 1 }, cada: f.cen === 'moderno' ? 1.3 : 1.05 };
      const portas = [], abre = m.porta; m.porta = (...a) => { const n = m.V.length, r = abre(...a); let x = 0, y = 0; for (let i = n; i < m.V.length; i++) { x += m.V[i][0]; y += m.V[i][1]; } const k = m.V.length - n; if (k) portas.push([x / k, y / k]); return r; }; m.torto = torto; m.telhado = f.tel; m.liso = f.liso; M.FORMAS_CASA[f.nome](m, S, c, f.L, f.A); return Object.assign(m.pronta(torto, 1 + S() * 40), { portas });
    }
  };
  /* Para o plano das cidades: família da peça, riqueza de 0 a 3, climas, bairros e quantos desenhos ela tem. Basta sortear a família no pacote de peças; a cara vem sozinha. */
  C.FAMILIAS = Object.fromEntries(Object.entries(Q).map(([c, l]) => [c, Object.entries(l).map(([familia, [forma, riqueza, desenhos, bairros]]) => ({ familia, riqueza, desenhos, bairros, forma, climas: c === 'dnd' ? ['', 'neve', 'deserto', 'selva', 'vulcao'] : [''] }))]));
})(window.M);
