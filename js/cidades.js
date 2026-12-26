/* O que muda de uma cidade para outra: bairros, casas, praças e chão de cada cenário (T-068).
   A planta é a mesma função de sempre (M.planta, em js/capitais.js); estas tabelas dizem com que peças e em que proporção ela trabalha.
   Só valem com doc.planeta.cidades. Família que o pacote não tem é pulada, então uma peça nova entra só por ter o nome certo. */
M.parte(function (M) {
  'use strict';
  /* bairro: { es: distância entre quarteirões, al: tamanho do lote, be: meia largura do beco, dens: quanto da frente vira casa, po: chão batido de 0 a 1,
     rec: recuo da rua, torto: quanto a casa entorta, folga: vão entre vizinhas, plano: livre, grade ou leque, casas, quintal } */
  // cenários com folha própria de prédios de cidade: pecas/<cenario>_cidade.js e modelos/<cenario>_cidade.js
  M.COM_CIDADE = { moderno: 1, cyberpunk: 1, cthulhu: 1 };
  const COMUM = { es: 22, al: 165, be: .62, dens: .97, po: .25, rec: [0, .16], torto: .02, folga: .03, plano: 'livre' }, b = (o, base) => ({ ...COMUM, ...base, ...o });
  const DND = {
    nobre: b({ es: 26, al: 285, be: .9, po: 0, rec: [.1, .7], folga: .35, casas: { mansao: 5, sobrado: 2 }, quintal: { carvalho: 4, canteiro: 3, sebe: 3, fonte: .3, flores: 2, arbusto: 2 } }),
    jardins: b({ es: 30, al: 330, be: 1, po: 0, rec: [.4, 1.4], folga: .8, plano: 'grade', casas: { mansao: 6, casa: 2, sobrado: .6 }, quintal: { carvalho: 6, canteiro: 3, sebe: 4, fonte: .5, flores: 3, arbusto: 3 } }),
    mercado: b({ es: 20, al: 140, be: .55, po: -.8, casas: { sobrado: 7, casa: .5 }, quintal: { caixote: 3, barril: 3, carroca: .8, varal: .7 } }),
    templos: b({ es: 22, al: 175, be: .7, po: 0, casas: { sobrado: 5, casa: 1.4 }, quintal: { carvalho: 4, flores: 3, canteiro: 2, sebe: 2, arbusto: 2 } }),
    oficios: b({ al: 170, po: .5, casas: { sobrado: 5, casa: 1.6, cabana: 1 }, quintal: { caixote: 3, barril: 3, feno: 1, carroca: 1, varal: 1 } }),
    porto: b({ al: 190, be: .8, po: .5, dens: .95, casas: { armazem: 2.6, sobrado: 3, casebre: 2 }, quintal: { caixote: 5, barril: 5, carroca: .8 } }),
    cortico: b({ es: 17, al: 95, be: .42, po: 1, dens: .97, rec: [0, .05], torto: .1, folga: 0, casas: { casebre: 9, cabana: .5 }, quintal: { varal: 2, barril: 2, caixote: 2, feno: .5 } }),
    casas: b({ po: .3, casas: { sobrado: 5, casa: 2, cabana: 1 }, quintal: { horta: 3, varal: 1.6, barril: 1, arbusto: 3, carvalho: 4, poco: .3, flores: 1.6 } }),
    novo: b({ es: 24, al: 175, be: .75, po: .15, plano: 'grade', torto: .01, casas: { sobrado: 7, casa: 1 }, quintal: { carvalho: 3, horta: 2, varal: 1.4, flores: 1.5, arbusto: 2 } }),
    teares: b({ es: 23, al: 150, be: .55, po: .3, plano: 'leque', casas: { sobrado: 7 }, quintal: { varal: 7, barril: 1.5, horta: 1 } }),
    curtume: b({ es: 24, al: 200, be: .7, po: .6, dens: .95, casas: { casebre: 3, armazem: 1.4, cabana: 2, casa: .8 }, quintal: { barril: 5, varal: 3, caixote: 2, feno: 1.4 } }),
    soldados: b({ es: 24, al: 185, be: .8, po: .6, plano: 'grade', torto: 0, casas: { casa: 3, cabana: 3, sobrado: 1.5 }, quintal: { boneco: 2, barril: 1.6, feno: 1.4, caixote: 1 } }),
    hortas: b({ es: 30, al: 340, be: .6, po: .35, dens: .62, rec: [.3, 1.2], torto: .06, folga: .8, casas: { cabana: 4, casa: 2.4, casebre: 1 }, quintal: { horta: 11, carvalho: 2.6, feno: 1.2, poco: .3, arbusto: 1, barril: .6 } }),
    magos: b({ es: 21, al: 150, be: .6, po: 0, plano: 'leque', casas: { sobrado: 6, casa: 1.4, torre: .5 }, quintal: { canteiro: 3, flores: 2, cristal: 1, carvalho: 2, cogumelo_luz: 1 } })
  };
  const CTH = {
    centro: b({ es: 25, al: 210, be: .9, po: -.8, rec: [0, .1], folga: 0, plano: 'grade', casas: { predio_tijolo: 6, sobrado_tijolo: 4, casarao: 1.4 }, quintal: { caixote: 2, barril: 1, carro: .8 } }),
    velho: b({ es: 19, al: 130, be: .5, po: .7, torto: .13, folga: 0, casas: { casa_torta: 6, casebre: 4, casarao: 1.6 }, quintal: { barril: 2, caixote: 2, poco: .4, arvore_seca: 1.4 } }),
    porto: b({ es: 25, al: 230, be: 1, po: .6, dens: .95, casas: { armazem_cais: 5, galpao: 4, casebre: 2 }, quintal: { caixote: 5, barril: 5, redes: 3, bote: 1 } }),
    fabricas: b({ es: 34, al: 420, be: 1.1, po: .7, dens: .95, plano: 'grade', casas: { fabrica: 4, galpao: 5, sobrado_tijolo: 1 }, quintal: { caixote: 5, barril: 4, carro: 1 } }),
    operario: b({ es: 24, al: 165, be: .65, po: .45, plano: 'grade', torto: .015, casas: { sobrado_tijolo: 7, casebre: 3 }, quintal: { barril: 1.5, caixote: 1, arbusto: 2, varal: 2 } }),
    colina: b({ es: 30, al: 340, be: .9, po: 0, rec: [.5, 1.6], folga: 1, casas: { casarao: 6 }, quintal: { arvore_torta: 6, arbusto: 4, cerca: 1, pinheiro: 2, lapide: .3 } }),
    campus: b({ es: 28, al: 300, be: .9, po: 0, rec: [.3, 1], folga: .6, casas: { sobrado_tijolo: 4, casarao: 3 }, quintal: { arvore_torta: 6, arbusto: 3, pinheiro: 2 } }),
    pescadores: b({ es: 20, al: 130, be: .5, po: .9, torto: .09, folga: 0, casas: { casebre: 7, casa_torta: 2 }, quintal: { redes: 4, bote: 1.6, barril: 3, caixote: 2 } }),
    casas: b({ es: 25, al: 230, po: .3, rec: [.2, .9], folga: .4, casas: { casarao: 4, casebre: 3, sobrado_tijolo: 1.4 }, quintal: { arvore_torta: 3, arbusto: 3, pinheiro: 1, poco: .3, barril: .6 } })
  };
  const CYB = {
    centro: b({ es: 30, al: 330, be: 1.3, po: -.8, rec: [0, .2], folga: .1, plano: 'grade', casas: { arranha: 9, espigao: 3, colmeia: 1.2 }, quintal: { maquina: 2, lixeira: 2, moto: 1.4 } }),
    neon: b({ es: 25, al: 230, be: .8, po: -.8, folga: 0, plano: 'leque', casas: { sobreloja: 5, espigao: 3, colmeia: 1.5, predio: .5 }, quintal: { letreiro: 4, maquina: 3, barraca: 3, moto: 2 } }),
    porto: b({ es: 28, al: 280, be: 1.2, po: .5, dens: .95, casas: { hangar: 4, conteiner: 4, tanque: 1.4, espigao: .6 }, quintal: { conteiner: 5, tanque: 1.4, sucata: 2, barreira: 1 } }),
    fabricas: b({ es: 32, al: 400, be: 1.2, po: -.8, plano: 'grade', casas: { hangar: 4, espigao: 1.4, tanque: 2, predio: .5 }, quintal: { tanque: 3, conteiner: 4, sucata: 2, antena: .6 } }),
    colmeia: b({ es: 26, al: 260, be: .8, po: .3, folga: .05, plano: 'grade', casas: { colmeia: 6, espigao: 2, sobreloja: 1.5 }, quintal: { lixeira: 3, moto: 2, maquina: 1, barraca: 1 } }),
    favela: b({ es: 17, al: 95, be: .45, po: 1, torto: .14, folga: 0, rec: [0, .05], casas: { barraco: 9, conteiner: 1.2, sobreloja: .6 }, quintal: { sucata: 3, pneus: 2, lixeira: 1 } }),
    alta: b({ es: 34, al: 420, be: 1.4, po: 0, rec: [.5, 1.4], folga: .9, casas: { arranha: 4, espigao: 2 }, quintal: { palmeira: 7, arbusto: 4, pouso: .6 } }),
    casas: b({ es: 25, al: 220, be: .8, po: .4, casas: { sobreloja: 5, espigao: 1.6, colmeia: 1, barraco: 1.2 }, quintal: { lixeira: 2, moto: 2, pneus: 1, sucata: 1 } })
  };
  const MOD = {
    centro: b({ es: 30, al: 330, be: 1.3, po: -.8, rec: [0, .3], folga: .15, plano: 'grade', casas: { torre: 5, predio: 5, edificio: 3 }, quintal: { arvore: 2, carro: 3, lixeira: 1 } }),
    comercio: b({ es: 25, al: 220, be: .8, po: -.8, folga: 0, casas: { sobrado_loja: 6, loja: 3, edificio: 3, predio: 1 }, quintal: { lixeira: 2, carro: 2, arvore: 2 } }),
    antigo: b({ es: 21, al: 150, be: .6, po: .1, folga: 0, torto: .03, casas: { sobrado_loja: 7, casa_colonial: 5 }, quintal: { arvore: 3, flores: 2, arbusto: 2 } }),
    jardins: b({ es: 34, al: 420, be: 1.1, po: 0, rec: [.7, 1.8], folga: 1.1, casas: { casa: 7 }, quintal: { piscina: 5, arvore: 7, cerca_viva: 4, flores: 3, mesa_jardim: 1.4, trampolim: .6 } }),
    casas: b({ es: 29, al: 300, be: 1, po: 0, rec: [.4, 1], folga: .5, plano: 'grade', casas: { casa: 7, edificio: .8 }, quintal: { arvore: 5, piscina: 1.2, carro: 1.4, arbusto: 3, flores: 2, garagem: 1 } }),
    apartamentos: b({ es: 32, al: 400, be: 1.2, po: 0, rec: [.6, 1.4], folga: 1, plano: 'grade', casas: { edificio: 6, predio: 3 }, quintal: { arvore: 6, carro: 5, arbusto: 3, banco: 1 } }),
    fabricas: b({ es: 34, al: 460, be: 1.3, po: .3, plano: 'grade', casas: { galpao: 6, predio: 1 }, quintal: { conteiner: 4, caminhao: 2, carro: 2 } }),
    porto: b({ es: 32, al: 380, be: 1.3, po: .2, casas: { galpao: 6, loja: 1 }, quintal: { conteiner: 9, caminhao: 1.6 } }),
    periferia: b({ es: 18, al: 100, be: .5, po: .55, torto: .09, folga: 0, rec: [0, .06], casas: { casa_laje: 9, garagem: .6 }, quintal: { arvore: 1, lixeira: 1, arbusto: 1 } })
  };
  // praças: centro, rodas de peças [distância do meio de 0 a 1, quantas, famílias, virada para dentro] e o que fica solto
  const CID = M.CID = {
    T: {
      dnd: { B: DND, base: 'casas', novos: ['novo', 'novo', 'teares', 'hortas', 'casas', 'casas', 'cortico', 'jardins', 'curtume', 'soldados', 'magos', 'oficios', 'hortas', 'casas'], fora: { casebre: 3, cabana: 4, casa: 2, sobrado: 1.6, estabulo: .3, estalagem: .2, taverna: .2 }, foraQ: { horta: 4, feno: 1.4, carroca: 1, arbusto: 2, carvalho: 3, barril: 1, poco: .4 }, meia: [3, 1.75, 1.15], jeitos: [{ p: 'leque', f: .75 }, { p: 'livre', f: .9 }, { p: 'livre', f: .5 }, null], arv: 'carvalho', praca: { academia: { c: ['academia', 'obelisco'], r: [[.62, 6, ['est_maga', 'canteiro', 'cristal']], [.9, 10, ['lampiao', 'banco_rua', 'carvalho']]], s: { flores: 2, canteiro: 1, arbusto: 1 }, n: 8 } } },
      cthulhu: {
        /* mundo novo (T-076). O centro é o "common" das cidades velhas da Nova Inglaterra: um gramado com caminhos em cruz, e em volta dele a prefeitura, a universidade, a igreja e,
           conforme o reino cresce, hotel, banco, jornal e cinema. Visto de cima o centro era um tapete de lajes de piche: agora quase todo telhado é de duas águas */
        n2: {
          claro: 1.3, // de longe a cidade fica na luz do campo em volta: na luz do motor ela era uma mancha preta (js/previa.js)
          B: { centro: b({ ...CTH.centro, casas: { sobrado_tijolo: 6, casarao: 3, predio_tijolo: 1.8, casa_torta: 1 } }), fabricas: b({ ...CTH.fabricas, casas: { fabrica: 2, galpao: 4, armazem_cais: 3, sobrado_tijolo: 2 } }), porto: b({ ...CTH.porto, casas: { armazem_cais: 6, galpao: 2, casebre: 2, casa_torta: 1 } }) },
          palacio: 'capital', // a abadia fica dentro da capital do condado, com o largo e o gramado na frente
          praca: { adro: { c: ['idolo'], r: [[.62, 4, ['velas', 'lapide']], [.9, 8, ['poste', 'arvore_torta']]], s: { lapide: 3, arvore_seca: 1 }, n: 5 }, mercado: { comum: ['prefeitura', 'universidade', 'igreja', 'hotel', 'banco', 'jornal', 'cinema'], c: ['monolito'], r: [], s: { arvore_torta: 5, banco_rua: 2, arbusto: 2, arvore_seca: .6 }, n: 0 }, academia: { c: ['asilo', 'universidade'], r: [[.9, 8, ['arvore_torta', 'poste']]], s: { arvore_torta: 3, arbusto: 2 }, n: 12 } }
        },
        B: CTH, base: 'casas', muro: 0, palacio: 0, calca: 'pedra', beco: 'terra', ponte: 'ponte', ponteE: 1.5, luz: 'poste', central: 'centro', nobre: 'colina', culto: 'velho', oficio: 'fabricas', pobre: 'pescadores', novos: ['operario', 'casas', 'operario', 'casas', 'colina', 'campus', 'fabricas', 'velho', 'operario', 'casas', 'pescadores'], meia: [2.9, 2.3, 1.6], arv: 'arvore_torta', carros: { carro: 5 }, trilho: 1, cais: ['bote', 'barco'], casas: {}, quintal: {}, beira: { barril: 3, caixote: 3 },
        lojas: [['banco', 'centro', 1, 1], ['hotel', 'centro', 1, 2], ['cinema', 'centro', 1, 1], ['delegacia', 'centro', 1, 1], ['jornal', 'centro', 0, 1], ['igreja', 'velho', 1, 2], ['igreja', 'operario', 1, 2], ['igreja', 'casas', 0, 2], ['hospital', 'casas', 0, 1], ['asilo', 'colina', 0, 1], ['bar_porto', 'porto', 1, 3], ['farol', 'porto', 1, 1], ['estacao', 'fabricas', 0, 1], ['cripta', 'colina', 1, 3]],
        fora: { casebre: 5, casarao: 2, galpao: .8 }, foraQ: { arvore_torta: 4, arbusto: 2, barril: 1, poco: .5, cerca: 1 }, solta: { arvore_torta: 4, caixote: 1, barril: 1, poco: .2 },
        praca: { mercado: { c: ['prefeitura', 'monolito'], r: [[.55, 8, ['banco_rua', 'arvore_torta']], [.86, 9, ['poste', 'arvore_torta', 'carro']]], s: { caixote: 1, barril: 1 }, n: 6 }, feira: { c: ['poco', 'monolito'], r: [[.8, 7, ['poste', 'caixote', 'barril']]], s: { caixote: 4, barril: 4, redes: 2, carro: 1 }, n: 26 }, academia: { c: ['universidade'], r: [[.9, 8, ['arvore_torta', 'poste']]], s: { arvore_torta: 3, arbusto: 2 }, n: 12 }, templos: { c: ['igreja'], r: [[.92, 7, ['arvore_torta', 'lapide', 'poste']]], s: { lapide: 6, arvore_seca: 1 }, n: 22 }, largo: { c: ['poco', 'monolito', 'idolo'], r: [[.7, 5, ['poste', 'arvore_torta', 'arvore_seca']]], s: { barril: 1, caixote: 1 }, n: 4 }, parque: { c: ['monolito'], r: [[.4, 5, ['arvore_torta']]], s: { arvore_torta: 6, arbusto: 4, pinheiro: 2, arvore_seca: 1 }, n: 90 }, cemiterio: { c: ['cripta'], r: [[.95, 26, ['cerca']]], s: { lapide: 9, arvore_seca: 1, cripta: .4 }, n: 110 } }
      },
      cyberpunk: {
        n2: { palacio: 'capital', praca: { adro: { c: ['holograma', 'antena'], r: [], s: { poste: 3, palmeira: 3, barreira: 3, drone: 1 }, n: 18 } } }, // a empresa ocupa um quarteirão do centro, com a esplanada na frente
        B: CYB, base: 'casas', muro: 0, palacio: 0, calca: 'estrada', beco: 'estrada', passeio: 'pedra', malha: 1, ponte: 'ponte', ponteE: 1.35, luz: 'poste', central: 'centro', nobre: 'alta', culto: 'neon', oficio: 'fabricas', pobre: 'favela', novos: ['colmeia', 'neon', 'casas', 'favela', 'colmeia', 'fabricas', 'casas', 'favela', 'alta', 'colmeia'], meia: [3.6, 2.9, 1.9], arv: 'palmeira', carros: { carro: 6, van: 1.4, moto: 1 }, faixa: 1, cais: [], casas: {}, quintal: {}, beira: { lixeira: 2, sucata: 1, pneus: 1, maquina: 1 },
        lojas: [['antena', 'centro', 1, 3], ['pouso', 'centro', 1, 3], ['pouso', 'alta', 0, 2], ['antena', 'colmeia', 0, 2]],
        fora: { barraco: 7, conteiner: 2, tanque: .6 }, foraQ: { sucata: 4, pneus: 2, tanque: .5, cacto: 1 }, solta: { barraca: 3, letreiro: 2, maquina: 2, palmeira: 2, lixeira: 1, bueiro: 1 },
        praca: { mercado: { c: ['holograma', 'antena'], r: [[.42, 8, ['palmeira']], [.7, 12, ['barraca', 'maquina', 'barraca']], [.92, 10, ['poste', 'letreiro']]], s: { moto: 2, barraca: 1 }, n: 10 }, feira: { c: ['antena'], r: [[.5, 7, ['barraca']], [.85, 11, ['barraca', 'poste', 'maquina']]], s: { barraca: 5, moto: 2, lixeira: 1 }, n: 24 }, templos: { c: ['pouso'], r: [[.85, 9, ['letreiro', 'palmeira', 'poste']]], s: { maquina: 1, moto: 1 }, n: 6 }, academia: { c: ['tanque'], r: [[.85, 9, ['poste', 'palmeira']]], s: { maquina: 2, moto: 2 }, n: 8 }, largo: { c: ['antena', 'palmeira', 'drone'], r: [[.75, 6, ['barraca', 'poste', 'maquina', 'moto']]], s: { lixeira: 1, moto: 1 }, n: 4 }, parque: { c: ['pouso'], r: [[.45, 7, ['palmeira']]], s: { palmeira: 6, arbusto: 5, barraca: .5 }, n: 70 }, cemiterio: { c: ['sucata'], r: [], s: { sucata: 7, pneus: 3, carro: 2, conteiner: 1 }, n: 90 } }
      },
      moderno: {
        n2: { palacio: 'capital', praca: { adro: { c: ['estatua', 'fonte'], r: [], s: { poste: 3, arvore: 4, arbusto: 3, banco_rua: 2 }, n: 18 } } }, // o quartel ocupa um quarteirão do centro, com a praça de armas na frente
        B: MOD, base: 'casas', muro: 0, palacio: 0, calca: 'estrada', beco: 'estrada', passeio: 'pedra', malha: 1, ponte: 'ponte', ponteE: 1.35, luz: 'poste', central: 'centro', nobre: 'jardins', culto: 'antigo', oficio: 'fabricas', pobre: 'periferia', novos: ['casas', 'apartamentos', 'casas', 'periferia', 'comercio', 'casas', 'apartamentos', 'periferia', 'fabricas', 'jardins', 'casas'], meia: [3.4, 2.6, 1.65], arv: 'arvore', carros: { carro: 8, onibus: .8, caminhonete: 1.2, caminhao: .4 }, faixa: 1, cais: ['barco'], casas: {}, quintal: {}, beira: { lixeira: 2, arbusto: 1, hidrante: .6 },
        lojas: [['posto', 'comercio', 1, 3], ['posto', 'casas', 1, 2], ['igreja', 'antigo', 1, 2], ['escola', 'casas', 1, 3], ['hospital', 'comercio', 1, 1], ['shopping', 'comercio', 0, 1], ['estadio', 'casas', 0, 1], ['loja', 'casas', 2, 5], ['loja', 'apartamentos', 1, 4], ['mercado', 'comercio', 1, 2], ['delegacia', 'centro', 1, 1]],
        fora: { casa: 5, casa_laje: 3, loja: .8, posto: .4, galpao: .8 }, foraQ: { arvore: 5, carro: 2, arbusto: 2, piscina: .3 }, solta: { arvore: 5, banco: 1, lixeira: 1, flores: 1, carro: .6 },
        praca: { mercado: { c: ['prefeitura', 'arvore'], r: [[.5, 8, ['banco', 'arvore']], [.88, 12, ['arvore', 'poste']]], s: { flores: 3, arbusto: 2, lixeira: 1 }, n: 20 }, feira: { c: ['arvore'], r: [[.55, 7, ['banco', 'arvore']], [.88, 9, ['arvore', 'poste']]], s: { mesa_jardim: 3, flores: 2, lixeira: 1 }, n: 16 }, templos: { c: ['igreja', 'arvore'], r: [[.88, 9, ['palmeira', 'banco', 'poste']]], s: { flores: 3, arbusto: 1 }, n: 12 }, academia: { c: ['escola', 'arvore'], r: [[.9, 8, ['arvore', 'poste']]], s: { arvore: 2, banco: 1, flores: 1 }, n: 14 }, largo: { c: ['arvore', 'palmeira'], r: [[.72, 6, ['banco', 'arvore', 'poste', 'flores']]], s: { arbusto: 1, lixeira: 1 }, n: 5 }, parque: { c: ['pouso', 'arvore'], r: [[.35, 6, ['banco', 'palmeira']]], s: { arvore: 9, arbusto: 3, flores: 3, banco: .6, mesa_jardim: .5 }, n: 120 }, cemiterio: { c: ['arvore'], r: [], s: { carro: 9, caminhonete: 2 }, n: 90 } }
      }
    },
    // a tabela pronta de um cenário. A de D&D parte da que a cidade murada sempre usou
    de(cen) { const t = CID.T[cen]; if (!t) return null; if (!t.pronta) { t.pronta = cen === 'dnd' ? { ...M.CIDADES.dnd, ...t } : { templos: [], deuses: [], reis: [], herois: [], bancas: [], verde: {}, ...t }; } return t.pronta; },
    // cidade que cresce com o império (T-076): a mesma tabela, com o que só ela usa (n2). voltas: { fora, velhas }, de js/genese.js; vila grande de reino pequeno não tem muralha
    novo(cen, voltas) { const t = CID.de(cen), n = t.n2 || {}; return { ...t, ...n, B: n.B ? { ...t.B, ...n.B } : t.B, praca: { ...t.praca, ...n.praca }, muro: voltas && voltas.fora ? t.muro : 0 }; },
    /* quantos lugares abertos de cada tipo, conforme o tamanho e o ofício. A lista já vem na ordem de escolha */
    pracas(g, f, S, malha, im = -1) { const n = (a, b, c) => { const v = g > 2 ? c : g > 1 ? b : a; return im < 0 || g < 2 ? v : Math.round(v * (.35 + (malha ? .6 : 1.15) * im) + .2); }, l = []; const poe = (t, k) => { for (let i = 0; i < k; i++) l.push(t); };
      poe('templos', f === 'santuario' ? n(1, 2, 3) : n(1, 1, 2)); poe('academia', f === 'universidade' ? n(1, 1, 2) : n(0, 0, 1)); poe('arena', n(0, f === 'fortaleza' ? 1 : 0, 1)); poe('parque', n(0, 1, 2)); poe('feira', f === 'mercado' ? n(1, 2, 4) : n(0, 1, 2)); poe('cemiterio', n(1, 1, 2)); poe('largo', malha ? n(1, 2, 4) : n(1, 4, 9) + S.int(0, n(1, 2, 4))); return l; }
  };
});
