/* Os especiais feitos à mão, por id do catálogo: M.MAGICOS[id] = [forma, p]. M.doCatalogo olha aqui antes de escolher sozinho.
   E: espada com desenho próprio; X: um modelo de base mais os detalhes que contam o efeito ([nome, lugar, tamanho, tinta, opções]). */
(function (M) {
  'use strict'; const PI = Math.PI, G = M.MAGICOS = {}, E = p => ['espada-magica', p], X = (de, p, fx, luzT, mais) => ['magico', { de, p, fx, luzT, ...mais }], V = (fx, luzT, mais) => X('vazio', {}, fx, luzT, { rot: [.25, -.4, .08], ...mais });
  // ---------- espadas
  Object.assign(G, {
    'arma-mais-1': E({ grav: 'fio', luzT: 'luzLua', metalT: 'ferro', pomo: 'disco', couroT: 'couroAzul' }),
    'arma-mais-2': E({ grav: 'sulcos', gravOp: { n: 2 }, luzT: 'luzLua', metalT: 'prata', guarda: 'aneis', pomo: 'gema', couroT: 'couroAzul' }),
    'arma-mais-3': E({ comp: 3.8, acoT: 'prata', grav: 'runas', gravOp: { n: 9, s: 5 }, luzT: 'luzAzul', metalT: 'prata', guarda: 'aneis', pomo: 'gema', couroT: 'couroAzul', fx: [['estrelas', [0, 2.2, 0], .5, 'luzAzul']] }),
    'adaga-venenosa': E({ comp: 1.5, larg: .2, lamina: 'ondulada', grav: 'vinco', luzT: 'luzVerde', acoT: 'acoVerde', metalT: 'bronze', guarda: 'serpente', cabo: .75, couroT: 'couroPreto', fx: [['gotas', [.24, 1.0, 0], .14, 'luzVerde', { mv: 2 }]] }),
    'espada-dancante': E({ larg: .15, grav: 'fio', luzT: 'luzRosa', metalT: 'prata', sobe: .25, couroT: 'couroVinho', rot: [.1, .3, -.4], fx: [['fita', [0, -1.2, 0], .4, 'panoVermelho', { mv: 3 }], ['arcos', [0, 1.6, 0], .7, 'luzRosa']] }),
    'defensora': E({ larg: .34, comp: 2.9, grav: 'sulcos', gravOp: { n: 1 }, luzT: 'luzAmarela', metalT: 'ouro', guarda: 'escudo', pomo: 'disco', couroT: 'couroAzul' }),
    'matadora-de-dragoes': E({ grav: 'escamas', luzT: 'luzFogo', acoT: 'acoVerde', metalT: 'bronze', guarda: 'asas', pomo: 'gema', couroT: 'couroVinho' }),
    'lingua-flamejante': E({ grav: 'vinco', luzT: 'luzFogo', acoT: 'acoNegro', metalT: 'ferro', guarda: 'chama', couroT: 'couroPreto', fx: [['chamas', [0, .8, .02], .5, 'chama', { n: 5, passo: 1.15 }]] }),
    'marca-gelida': E({ lamina: 'gelo', luzT: 'luzLua', metalT: 'prata', guarda: 'geada', pomo: 'gema', couroT: 'couroAzul', fx: [['pingos', [0, 2, 0], 1.1, 'luzLua', { n: 9, mv: 2 }]] }),
    'vingadora-sagrada': E({ comp: 3.9, larg: .27, acoT: 'prata', grav: 'sulcos', gravOp: { n: 1 }, luzT: 'luzAmarela', metalT: 'ouro', guarda: 'asas', sobe: .4, pomo: 'gema', couroT: 'couroAzul', fx: [['aureola', [0, .9, 0], .5, 'luzAmarela']] }),
    'lamina-da-sorte': E({ comp: 2.2, larg: .26, grav: 'fio', luzT: 'luzVerde', metalT: 'ouro', pomo: 'trevo', couroT: 'panoVerde', cabo: .8, fx: [['estrelas', [0, 1.2, 0], .5, 'luzVerde']] }),
    'ladra-de-nove-vidas': E({ grav: 'runas', gravOp: { n: 9, apagadas: 3 }, acoT: 'acoNegro', luzT: 'luzRoxa', metalT: 'ferro', pomo: 'caveira', couroT: 'couroPreto' }),
    'lamina-solar': E({ lamina: 'feixe', luzT: 'luzAmarela', metalT: 'ouro', guarda: 'copo', pomo: 'disco', couroT: 'couroVinho', larg: .17, comp: 3.4, canal: 0, fx: [['sol', [0, .2, 0], .34, 'ouro', { rot: [PI / 2, 0, 0], mv: 1 }]] }),
    'espada-ladra-de-vida': E({ grav: 'veios', acoT: 'acoNegro', luzT: 'luzVermelha', metalT: 'acoNegro', guarda: 'espinhos', pomo: 'gema', couroT: 'couroVinho' }),
    'espada-afiada': E({ larg: .34, acoT: 'prata', grav: 'fio', luzT: 'luzLua', metalT: 'prata', lguarda: .95, pomo: 'disco', canal: 0, fioT: null }),
    'espada-do-ferimento': E({ lamina: 'serrilhada', larg: .17, grav: 'vinco', luzT: 'luzVermelha', metalT: 'ferro', guarda: 'espinhos', espT: 'ferro', couroT: 'couroVinho', fx: [['gotas', [.2, 1.6, 0], .12, 'luzVermelha', { mv: 2 }]] }),
    'espada-vorpal': E({ lamina: 'curva', comp: 4, larg: .22, acoT: 'prata', grav: 'fio', luzT: 'luzRoxa', metalT: 'acoNegro', lguarda: .4, pomo: 'lua', couroT: 'couroPreto', cabo: 1.4, fx: [['arcos', [.1, 3, 0], .5, 'luzRoxa']] }),
    'arma-radiante': E({ comp: 2.2, larg: .26, grav: 'vinco', luzT: 'luzAmarela', metalT: 'latao', guarda: 'aneis', pomo: 'disco', cabo: .8 }),
    'espada-da-vinganca': E({ acoT: 'acoNegro', grav: 'veios', gravOp: { s: 9 }, luzT: 'luzRoxa', metalT: 'ferro', sobe: -.15, pomo: 'caveira', caveiraT: 'acoNegro', fx: [['fumaca', [0, 1.4, .1], .7, 'neve', { mv: 2 }]] }),
    'espada-da-resposta': E({ acoT: 'prata', grav: 'nome', luzT: 'luzAzul', metalT: 'ouro', guarda: 'asas', lguarda: .5, sobe: .1, pomo: 'gema' }),
    'espada-tocada-pela-lua': E({ grav: 'fio', luzT: 'luzLua', metalT: 'ferro', fioT: null, couroT: 'couro' }),
    'cimitarra-veloz': E({ lamina: 'curva', larg: .18, comp: 3.2, grav: 'fio', luzT: 'luzLua', metalT: 'prata', lguarda: .4, couroT: 'couroAzul', fx: [['arcos', [0, 1.8, 0], .8, 'luzLua'], ['fita', [0, -1.2, 0], .3, 'panoAzul', { mv: 3 }]] }),
    'arma-de-alerta': E({ lamina: 'curva', grav: 'fio', luzT: 'luzAmarela', metalT: 'latao', lguarda: .4, fx: [['sino', [.44, .5, 0], .14, 'luzAmarela', { mv: 3 }]] }),
    'foice-lunar-mais-1': X('foice', { acoT: 'prata' }, [['lua', [.76, 2.15, .05], .13]], 'luzLua'),
    'foice-lunar-mais-2': X('foice', { acoT: 'prata' }, [['lua', [.4, 2.06, .05], .13], ['lua', [1.12, 2.06, .05], .13]], 'luzLua'),
    'foice-lunar-mais-3': X('foice', { acoT: 'neve', madeiraT: 'madeiraClara' }, [['lua', [.21, 1.92, .05], .12], ['lua', [.76, 2.15, .05], .16], ['lua', [1.31, 1.92, .05], .12], ['estrelas', [.76, 1.7, 0], .7]], 'luzLua'),
    // ---------- machados, martelos, maças, hastes e tiro
    'matadora-de-gigantes': X('arma-cabo', { cabeca: 'machado', comp: 3.2, tam: 1.6, metalT: 'bronze' }, [['runa', [.8, 2.82, .1], .2], ['gema', [0, 2.82, .16], .1, 0, { baixo: .1 }]], 'luzAmarela'),
    'arremessador-anao': X('arma-cabo', { cabeca: 'martelo', comp: 2.4, tam: 1.25, metalT: 'ouro', couroT: 'couroVinho' }, [['rosto', [0, 2.1, .3], .2, 'ouro', { humor: -1, olhos: 'luzAmarela' }], ['cone', [0, 1.98, .34], .13, 'ouro', { h: 2.4, rot: [PI, 0, 0], ez: .5 }], ['anel', [0, 1.2, 0], .11, 'ouro', { rot: [PI / 2, 0, 0] }], ['anel', [0, 1.45, 0], .11, 'ouro', { rot: [PI / 2, 0, 0] }], ['vento', [0, 2.1, 0], .5]], 'luzAmarela'),
    'martelo-dos-trovoes': X('arma-cabo', { cabeca: 'malho', comp: 3.4, acoT: 'acoRoxo', metalT: 'ouro', couroT: 'couroVinho' }, [['raios', [0, 3.16, 0], 1.1, 0, { n: 6 }], ['raios', [0, 3.16, 0], .9, 0, { n: 5, rot: [0, PI / 2, 0] }]], 'luzAzul'),
    'maca-da-ruptura': X('arma-cabo', { cabeca: 'maca', comp: 2.3, acoT: 'ouro', metalT: 'ouro' }, [['esfera', [0, 2.06, 0], .17, 0, { mat: 'luz', mv: 0 }], ['aureola', [0, 2.06, 0], .5]], 'luzLua'),
    'maca-da-destruicao': X('arma-cabo', { cabeca: 'estrela', comp: 2.4, acoT: 'acoNegro', metalT: 'acoNegro', couroT: 'couroPreto' }, [['raios', [0, 2.24, 0], .52, 0, { n: 7, mv: 0 }], ['raios', [0, 2.24, 0], .5, 0, { n: 6, mv: 0, rot: [0, PI / 2, 0] }]], 'luzVermelha'),
    'maca-do-terror': X('arma-cabo', { cabeca: 'maca', comp: 2.3, acoT: 'acoNegro', metalT: 'acoNegro', couroT: 'couroPreto' }, [['caveira', [0, 2.82, 0], .26, 'acoNegro', { olhos: 'luzVerde' }]], 'luzVerde'),
    'arma-cruel': X('arma-cabo', { cabeca: 'machado', comp: 2.5, bico: 1, madeiraT: 'osso', acoT: 'acoNegro' }, [['espinhos', [.52, 2.2, 0], .34, 'acoNegro', { n: 7, rot: [PI / 2, 0, 0] }], ['gema', [0, 2.26, .16], .08, 0, { baixo: .1 }]], 'luzVermelha'),
    'machado-do-furioso': X('arma-cabo', { cabeca: 'machado', comp: 3.6, tam: 1.3, dupla: 1, acoT: 'acoNegro', metalT: 'acoNegro', madeiraT: 'madeiraEscura' }, [['corrente', [0, 1.3, 0], .13, 'acoNegro', { h: 11, v: 3 }], ['gema', [0, 3.29, .16], .11, 0, { baixo: .1 }], ['pingos', [.6, 3.3, .1], .3, 'fruta', { mat: 'organico', n: 6, mv: 0 }], ['pingos', [-.6, 3.3, .1], .3, 'fruta', { mat: 'organico', n: 5, mv: 0, s: 9 }]], 'luzVermelha'),
    'bastao-do-poder-senhorial': X('arma-cabo', { cabeca: 'maca', comp: 2.6, metalT: 'prata', madeiraT: 'chumbo', couroT: 'couroAzul' }, ['luzVermelha', 'luzAmarela', 'luzVerde', 'luzAzul', 'luzRoxa', 'luzRosa'].map((t, i) => ['gema', [0, 1.1 + i * .2, .09], .07, t, { baixo: .1, mv: 0 }]).concat([['coroa', [0, 2.72, 0], .22, 'ouro'], ['gema', [0, 2.95, 0], .09, 'luzAzul']]), 'luzAzul'),
    'arma-bumerangue': X('arma-cabo', { cabeca: 'machado', comp: 1.7, tam: .8 }, [['vento', [.3, 1.3, 0], .45], ['runa', [0, .9, .1], .1]], 'luzAmarela'),
    'azagaia-do-relampago': X('arma-haste', { cabeca: 'azagaia', comp: 2.7, r: .055, acoT: 'acoRoxo' }, [['raio', [0, 2.7, 0], 1.2, 0, { mv: 3 }], ['raios', [0, 3.1, 0], .45]], 'luzAzul'),
    'tridente-de-comando-dos-peixes': X('arma-haste', { cabeca: 'tridente', comp: 3.4, r: .075, acoT: 'acoVerde', metalT: 'bronze', madeiraT: 'madeiraEscura' }, [['concha', [.02, 3.32, .1], .13, 'rosa', { rot: [.5, 0, 0] }], ['coral', [0, 2.9, 0], .26, 'luzVermelha'], ['peixe', [.7, 3.9, 0], .17, 'laranja']], 'luzVerde'),
    'arco-do-juramento': X('arco', { alt: 2.5, fundo: .6, recurvo: .3, gros: 1.4, madeiraT: 'neve', couroT: 'ouro', chifre: 1, fitaT: 'ouro' }, [['folhas', [-.5, .7, 0], .3, 'folha', { n: 3 }], ['folhas', [-.5, -.7, 0], .3, 'folha', { n: 3, rot: [PI, 0, 0] }], ['estrelas', [-.3, 0, 0], .5]], 'luzVerde'),
    'disparo-recorrente': X('besta', { estribo: 1, penaT: 'luzAzul' }, [['raio', [0, -.06, .22], 1.05, 0, { mv: 0 }], ['estrelas', [0, .5, .2], .3]], 'luzAzul')
  });
  // ---------- anéis: o engaste é o efeito
  const R = (p, fx, luzT) => X('anel', { nu: fx ? 1 : 0, ...p }, fx || [], luzT || p.gemaT || 'luzAzul', { rot: [.35, -.5, .1] }), T = [0, .78, 0];
  Object.assign(G, {
    'anel-de-protecao': R({ metalT: 'prata', gemaT: 'luzLua', lados: 4 }),
    'anel-de-influencia-animal': R({ metalT: 'cobre', aberto: .12 }, [['lobo', [-.2, .8, 0], .2, 'cobre', { mat: 'metal', g: .6, olhos: 'luzAmarela', rot: [0, 0, -.5] }], ['cone', [.16, .78, 0], .05, 'cobre', { h: 4, rot: [0, 0, 1.9], n: 6 }]], 'luzAmarela'),
    'anel-de-invocacao-de-djinn': R({ metalT: 'ouro', grosso: 1 }, [['vento', [0, .86, 0], .15, 'luzAzul'], ['esfera', [0, .98, 0], .27, 'vidro', { mat: 'vidro', mv: 0 }]], 'luzAzul'),
    'anel-de-comando-elemental': R({ metalT: 'prata', grosso: 1 }, [['neve', -.42], ['laranja', -.14], ['luzVermelha', .14], ['luzAzul', .42]].map(([t, a]) => ['gema', [Math.sin(a) * .72, Math.cos(a) * .72 + .06, 0], .1, t, { n: 4, mv: 0 }]), 'luzVermelha'),
    'anel-da-evasao': R({ metalT: 'aco', metal2T: 'prata', torcido: 1 }, [['gema', [0, .74, 0], .07, 'luzLua', { n: 4 }]], 'luzLua'),
    'anel-da-queda-suave': R({ metalT: 'prata' }, [['pena', [0, .86, 0], .3, 'papel', { rot: [0, 0, 1.3] }]], 'luzLua'),
    'anel-de-liberdade': R({ metalT: 'ouro', aberto: .14 }, [['anel', [.3, 1.0, 0], .13, 'ouro', { g: .25, rot: [0, .6, .5], mv: 2 }]], 'luzAmarela'),
    'anel-de-invisibilidade': R({ metalT: 'ouro', aberto: .5 }, [['pingos', [0, .3, 0], .62, 'luzLua', { n: 9, mv: 2 }]], 'luzLua'),
    'anel-do-salto': R({ metalT: 'cobre' }, [['esfera', [0, .84, 0], .12, 'verdura', { mat: 'organico', mv: 0 }], ['garras', [0, .76, 0], .13, 'verdura', { n: 2, rot: [0, PI / 2, 0] }]], 'luzVerde'),
    'anel-de-protecao-mental': R({ metalT: 'acoNegro', grosso: 1 }, [['olho', [0, .9, 0], .2, 'luzRoxa', { palpebra: 'acoNegro' }]], 'luzRoxa'),
    'anel-de-regeneracao': R({ metalT: 'verdura', metal2T: 'ouro', torcido: 1 }, [['folhas', [0, .66, 0], .2, 'verdura', { n: 3 }]], 'luzVerde'),
    'anel-de-resistencia': R({ metalT: 'prata', grosso: 1, gemaT: 'luzFogo', lados: 4 }),
    'anel-de-estrelas-cadentes': R({ metalT: 'acoRoxo' }, [['estrelas', [0, 0, 0], .9, 'luzLua'], ['gema', T, .09, 'luzLua', { n: 4 }]], 'luzLua'),
    'anel-armazenador-de-magias': R({ metalT: 'prata', grosso: 1 }, [.5, 1.02, 1.57, 2.12, 2.64].map((a, i) => ['cubo', [Math.cos(a) * .6, Math.sin(a) * .6, .19], .06, i % 2 ? 'chumbo' : 'luzAzul', { mat: i % 2 ? 'metal' : 'luz', mv: 0 }]), 'luzAzul'),
    'anel-de-reflexao-de-magias': R({ metalT: 'prata' }, [['disco', [0, .96, 0], .24, 'prata', { mat: 'aco', n: 6, mv: 0 }], ['anel', [0, .96, 0], .25, 'ouro', { g: .12 }]], 'luzLua'),
    'anel-de-natacao': R({ metalT: 'acoRoxo' }, [[.9, 'laranja'], [1.57, 'prata'], [2.24, 'laranja']].map(([a, t]) => ['peixe', [Math.cos(a) * .76, Math.sin(a) * .76, 0], .13, t, { rot: [0, 0, a + PI / 2], mv: 0 }]), 'luzAzul'),
    'anel-de-telecinesia': R({ metalT: 'prata' }, [['gema', [0, 1.16, 0], .14, 'luzRoxa']], 'luzRoxa'),
    'anel-do-carneiro': R({ metalT: 'bronze', grosso: 1 }, [['carneiro', [0, .86, .04], .21, 'bronze']], 'luzAmarela'),
    'anel-dos-tres-desejos': R({ metalT: 'ouro', grosso: 1 }, [['gema', [-.26, .74, 0], .1, 'luzVermelha', { mesa: .5, n: 8, mv: 0 }], ['gema', [0, .84, 0], .12, 'luzVermelha', { mesa: .5, n: 8, mv: 0 }], ['gema', [.26, .74, 0], .1, 'couroVinho', { mesa: .5, n: 8, mat: 'pedra', mv: 0 }]], 'luzVermelha'),
    'anel-de-aquecimento': R({ metalT: 'cobre' }, [['esfera', T, .1, 'luzFogo', { mat: 'luz', mv: 0 }], ['chamas', [0, .84, 0], .26]], 'luzFogo'),
    'anel-de-caminhar-sobre-as-aguas': R({ metalT: 'prata' }, [['gema', [0, .98, 0], .12, 'luzAzul', { n: 8, alto: 2, baixo: .7 }], ['anel', [0, .74, 0], .16, 'luzAzul', { mat: 'luz', g: .2, rot: [PI / 2, 0, 0] }]], 'luzAzul'),
    'anel-de-visao-de-raio-x': R({ metalT: 'aco', grosso: 1 }, [['olho', [0, .92, 0], .2, 'luzVerde']], 'luzVerde'),
    'anel-de-reabastecimento-de-magia': R({ metalT: 'cobre' }, [['esfera', [0, .9, 0], .09, 'luzAzul', { mat: 'luz', mv: 0 }], ['esfera', [0, .92, 0], .17, 'vidro', { mat: 'vidro', mv: 0 }]], 'luzAzul')
  });
  // ---------- pedras iônicas, gemas e fragmentos
  const I = (forma, tinta, tinta2, lados) => ['ionica', { forma, tinta, tinta2, lados }], O0 = [0, 0, 0], vid = (t, r = .6) => ['esfera', O0, r, t, { mat: 'vidro', mv: 0 }];
  Object.assign(G, {
    'pedra-ionica-da-protecao': I('prisma', 'luzRosa'), 'pedra-ionica-do-alerta': I('losango', 'panoAzul'), 'pedra-ionica-da-reserva': I('prisma', 'luzRoxa', null, 4), 'pedra-ionica-do-sustento': I('fuso', 'vidro'), 'pedra-ionica-da-agilidade': I('esfera', 'luzVermelha'), 'pedra-ionica-da-forca': I('losango', 'luzAzul'), 'pedra-ionica-do-vigor': I('losango', 'rosa'),
    'pedra-ionica-do-intelecto': I('esfera', 'luzAzul', 'luzVermelha'), 'pedra-ionica-da-intuicao': I('esfera', 'luzLua'), 'pedra-ionica-da-lideranca': I('esfera', 'luzRosa', 'luzVerde'), 'pedra-ionica-da-absorcao': I('elipsoide', 'luzRoxa'), 'pedra-ionica-da-absorcao-maior': I('elipsoide', 'luzRoxa', 'luzVerde'), 'pedra-ionica-da-maestria': I('prisma', 'luzVerde', null, 3), 'pedra-ionica-da-regeneracao': I('fuso', 'neve'),
    'perola-do-poder': V([['torno', [0, 0, 0], 1, 'prata', { pf: [[.001, 0], [.5, .04], [.9, .22], [1, .4]], n: 12, liso: false, achata: .8 }], ['torno', [0, .3, -.75], 1, 'prata', { pf: [[.001, 0], [.5, .04], [.9, .22], [1, .4]], n: 12, liso: false, achata: .8, rot: [-1.9, 0, 0] }], ['esfera', [0, .42, 0], .3, 'couroPreto', { mv: 0 }], ['estrelas', [0, .6, 0], .6, 'luzRoxa']], 'luzRoxa', { rot: [.45, -.4, 0] }),
    'pedra-da-boa-sorte': V([['esfera', O0, .5, 'acoVerde', { mat: 'pedra', mv: 0 }], ['anel', [0, .86, 0], .42, 'couro', { mat: 'corda', g: .07 }], ['trevo', [0, 0, .5], .14, 'folha']], 'luzVerde'),
    'gema-da-claridade': V([['gema', O0, .34, 'luzLua', { n: 3, alto: 2, baixo: 2, mv: 0 }], ['raio', [0, .7, 0], 1.3, 'luzAmarela', { mv: 3 }], ['halo', [0, .7, 0], .3, 'luzAmarela']], 'luzAmarela'),
    'gema-da-visao': V([['olho', O0, .5, 'luzVerde', { fenda: 1 }], ['anel', O0, .54, 'ouro', { g: .12, rot: [0, 0, 0], mv: 0 }]], 'luzVerde'),
    'gema-elemental-ar': V([['vento', [0, -.3, 0], .32, 'luzLua'], vid('luzAzul')], 'luzAzul'), 'gema-elemental-terra': V([['pingos', O0, .3, 'madeira', { mat: 'pedra', n: 7 }], vid('luzAmarela', .6, 8)], 'luzAmarela'),
    'gema-elemental-fogo': V([['chamas', [0, -.4, 0], .6], vid('luzVermelha', .6, 5)], 'luzFogo'), 'gema-elemental-agua': V([['vento', [0, -.2, 0], .3, 'luzAzul'], ['jorro', [-.2, -.1, 0], .3, 'agua', { mv: 0 }], ['onda', [.1, -.25, 0], .2, 'neve', { n: 2, rot: [-PI / 2, 0, 0], mat: 'gema' }], vid('luzVerde', .6, 7)], 'luzAzul'),
    'conta-de-forca': V([['esfera', O0, .2, 'panoPreto'], ['halo', O0, .44, 'luzAzul'], ['esfera', O0, .6, 'vidro', { mat: 'vidro', mv: 0 }]], 'luzAzul'),
    'bola-de-cristal': X('gema', { tipo: 'orbe', metalT: 'prata', tinta: 'luzLua' }, [['nuvem', [0, 1.05, 0], .3, 'neve', { antes: 1, mat: 'vidro' }]], 'luzLua', { rot: [.2, -.4, 0] }),
    'pedra-de-controle-de-elementais-da-terra': ['estatueta', { tipo: 'pedra', tinta: 'madeira', luzT: 'luzAmarela', marca: 3, especial: 1 }],
    'globo-flutuante': V([['esfera', O0, .3, 'luzLua', { mat: 'luz', mv: 0 }], ['esfera', O0, .6, 'vidro', { mat: 'vidro', mv: 0 }], ['halo', [0, -.75, 0], .4, 'luzLua']], 'luzLua'),
    'pedras-de-mensagem': V([['esfera', [-.5, 0, 0], .42, 'pedra', { mat: 'pedra', mv: 0 }], ['esfera', [.5, .1, .2], .42, 'chumbo', { mat: 'pedra', mv: 0 }], ['runa', [-.5, 0, .42], .2, 0, { s: 4 }], ['runa', [.5, .1, .62], .2, 0, { s: 4 }]], 'luzAzul'),
    'olho-postico': V([['olho', O0, .6, 'luzAzul', { rot: [0, .5, 0] }]], 'luzAzul'),
    'orbe-da-direcao': V([['dente', O0, .34, 'luzVermelha', { rot: [0, 0, 1.2], mv: 1 }], ['esfera', O0, .6, 'vidro', { mat: 'vidro', mv: 0 }]], 'luzVermelha'),
    'orbe-do-tempo': V([['sol', [-.22, .05, 0], .2, 'ouro', { mv: 1 }], ['lua', [.25, -.05, 0], .18, 'luzLua', { mv: 1 }], ['esfera', O0, .62, 'vidro', { mat: 'vidro', mv: 0 }]], 'luzAmarela'),
    'rubi-do-mago-de-guerra': V([['garras', [0, -.5, 0], .4, 'prata', { mat: 'metal' }], ['gema', [0, .2, 0], .42, 'luzVermelha', { mesa: .4, n: 8, mv: 0 }], ['runa', [0, .5, .3], .16, 'luzFogo']], 'luzVermelha'),
    'fragmento-da-agrestia-das-fadas': V([['cristais', O0, .9, 'luzVerde', { mv: 0 }], ['cogumelo', [.4, -.1, .3], .3, 'luzRosa'], ['folhas', [-.3, .0, .3], .3, 'rosa', { n: 5 }]], 'luzRosa'),
    'fragmento-astral': V([['cristais', O0, .9, 'luzLua', { mv: 0 }], ['estrelas', [0, .5, 0], .7, 'luzLua', { n: 5 }]], 'luzLua'),
    'fragmento-da-essencia-elemental': V([['luzVermelha', -.45, .3], ['luzAzul', -.15, -.1], ['laranja', .15, .1], ['luzLua', .45, -.3]].map(([t, x, rz]) => ['gema', [x, 0, 0], .2, t, { alto: 3, baixo: 2, rot: [0, 0, rz], mv: 0 }]).concat([['raios', [0, .7, 0], .3, 'luzAmarela']]), 'luzAmarela'),
    'fragmento-do-reino-distante': V([['cristais', O0, .9, 'luzRoxa', { mv: 0 }], ['olho', [.1, .5, .26], .16, 'luzVerde', { fenda: 1 }], ['tentaculo', [-.3, -.1, .2], .3, 'uva']], 'luzRoxa'),
    'fragmento-da-essencia-exterior': V([['gema', [-.14, 0, 0], .3, 'neve', { alto: 2.4, baixo: 2, mv: 0 }], ['gema', [.14, 0, 0], .3, 'panoPreto', { alto: 2.4, baixo: 2, mat: 'pedra', mv: 0 }], ['anel', O0, .5, 'ouro', { rot: [PI / 2, 0, 0], g: .1, mv: 1 }]], 'luzAmarela'),
    'fragmento-de-pendor-das-sombras': V([['cristais', O0, .9, 'chumbo', { mv: 0 }], ['pingos', [0, -.5, 0], .6, 'panoPreto', { mat: 'tecido', n: 10, mv: 2 }]], 'luzRoxa')
  });
  // ---------- amuletos: o pingente é o efeito
  const A = (p, fx, luzT) => X('amuleto', { forma: 'vazio', cs: p.cordao ? 1 : .55, ...p }, fx, luzT, { rot: [.1, -.35, 0] }), C = [0, .5, 0], contas = (ts, r) => ts.map((t, i) => { const a = .5 + i / (ts.length - 1) * (PI - 1); return ['esfera', [Math.cos(a) * .95, Math.sin(a) * .95 * 1.25 + 1.5, 0], r * (1 + (i * 3 % 4) * .2), t, { mat: /^luz/.test(t) ? 'gema' : 'metal', mv: 0 }]; });
  Object.assign(G, {
    'amuleto-da-saude': A({ metalT: 'ouro' }, [['coracao', C, .3, 'luzVermelha', { mv: 0 }], ['anel', [0, .52, 0], .44, 'ouro', { g: .1 }]], 'luzVermelha'),
    'amuleto-contra-deteccao-e-localizacao': A({ forma: 'olho', metalT: 'prata', gemaT: 'chumbo' }, [['bloco', [0, .5, .12], 1, 'acoNegro', { d: [1.6, .13, .08], rot: [0, 0, .6] }], ['anel', [0, .5, .02], .8, 'prata', { g: .06 }]], 'luzLua'),
    'amuleto-dos-planos': A({ metalT: 'ouro' }, [['anel', C, .5, 'ouro', { mv: 1 }], ['anel', C, .38, 'prata', { mv: 1, rot: [.9, 0, 0], vel: -1.5 }], ['anel', C, .26, 'cobre', { mv: 1, rot: [0, 0, .9], vel: 2 }], ['gema', C, .1, 'luzRoxa']], 'luzRoxa'),
    'broche-da-protecao': V([['escudinho', O0, .7, 'prata', { t2: 'luzAzul' }], ['dente', [0, -.1, -.14], .5, 'prata', { rot: [0, 0, 1.2] }]], 'luzAzul'),
    'medalhao-dos-pensamentos': A({ forma: 'disco', metalT: 'ouro', marca: 14 }, [['vento', [0, .5, .1], .3, 'luzRoxa', { rot: [PI / 2, 0, 0] }]], 'luzRoxa'),
    'colar-da-adaptacao': A({ metalT: 'prata', cordao: 1, correnteT: 'couro' }, [.9, 1.3, 1.84, 2.24].map(a => ['concha', [Math.cos(a) * .95, Math.sin(a) * 1.19 + 1.5, 0], .14, 'neve', { rot: [0, 0, a - PI / 2] }]).concat([['concha', C, .3, 'rosa', { rot: [PI, 0, 0] }]]), 'luzAzul'),
    'colar-de-bolas-de-fogo': A({ metalT: 'ouro', cordao: 1, correnteT: 'couroPreto' }, contas(['luzFogo', 'luzFogo', 'luzAmarela', 'luzFogo', 'luzFogo', 'luzAmarela', 'luzFogo'], .09).concat([['chamas', [0, 2.8, 0], .3]]), 'luzFogo'),
    'colar-de-contas-de-oracao': A({ metalT: 'prata', cordao: 1, correnteT: 'couro' }, contas(['luzAmarela', 'prata', 'luzVerde', 'luzAmarela', 'prata', 'luzVerde', 'luzAmarela', 'prata', 'luzVerde'], .08).concat([['sol', C, .22, 'ouro']]), 'luzAmarela'),
    'periapto-da-saude': A({ metalT: 'ouro' }, [['folhas', [0, .3, 0], .22, 'folha', { n: 1, rot: [0, 0, .9] }], ['gema', C, .32, 'luzAmarela', { mat: 'vidro', alto: 1.7, baixo: .9, n: 8, mv: 0 }]], 'luzAmarela'),
    'periapto-da-prova-contra-veneno': A({ metalT: 'prata' }, [['gema', [0, .4, 0], .28, 'panoPreto', { mat: 'pedra', mv: 0 }], ['garras', [0, .92, 0], .26, 'prata', { mat: 'metal', rot: [PI, 0, 0], n: 4 }]], 'luzVerde'),
    'periapto-do-fechamento-de-feridas': A({ metalT: 'prata' }, [['gema', C, .3, 'luzVermelha', { mv: 0, n: 5 }], ['raio', [-.1, .2, .26], .6, 'luzLua', { mv: 0, s: 6 }]], 'luzVermelha'),
    'escaravelho-da-protecao': A({ metalT: 'ouro' }, [['asas', [0, .5, -.06], .5, 'ouro', { mat: 'metal', rot: [0, 0, 0] }], ['esfera', [-.11, .45, 0], .2, 'luzAzul', { mv: 0, ey: 1.5, ez: .6 }], ['esfera', [.11, .45, 0], .2, 'luzAzul', { mv: 0, ey: 1.5, ez: .6 }], ['esfera', [0, .8, 0], .12, 'acoNegro', { mat: 'metal', mv: 0, ez: .6 }], ...[.62, .46, .28].flatMap(y => [1, -1].map(d => ['tubo', [0, y, 0], 1, 'acoNegro', { pts: [[d * .2, 0, 0], [d * .42, .08, 0], [d * .5, -.08, 0]], g: .025, reto: 1 }]))], 'luzAzul'),
    'talisma-do-bem-puro': A({ forma: 'disco', metalT: 'prata', marca: 3 }, [['sol', [0, .5, .08], .3, 'ouro'], ['pingos', [0, .5, .09], .5, 'neve', { mat: 'organico', n: 7, mv: 0 }], ['halo', C, .75, 'luzAmarela', { rot: [PI / 2, 0, 0] }]], 'luzAmarela'),
    'talisma-do-mal-supremo': A({ forma: 'disco', metalT: 'acoNegro', marca: 21 }, [['chifres', [0, .9, 0], .4, 'osso'], ['olho', [0, .5, .0], .16, 'luzVermelha', { fenda: 1 }]], 'luzVermelha'),
    'amuleto-do-relogio': A({ forma: 'disco', metalT: 'cobre', marca: 8 }, [['sol', [-.14, .56, .08], .2, 'latao', { n: 10, t2: 'chumbo' }], ['sol', [.2, .36, .08], .14, 'prata', { n: 8, t2: 'chumbo' }]], 'luzAmarela'),
    'amuleto-do-fragmento-negro': A({ metalT: 'prata' }, [['gema', [0, .4, 0], .2, 'panoPreto', { n: 3, alto: 2.4, baixo: 1, mat: 'pedra', mv: 0 }], ['corrente', [0, .5, 0], .2, 'prata', { h: 1.6, v: 1 }]], 'luzRoxa'),
    'amuleto-do-devoto-mais-1': A({ forma: 'sol', metalT: 'bronze', gemaT: 'neve' }, [], 'luzAmarela'),
    'amuleto-do-devoto-mais-2': A({ forma: 'sol', metalT: 'prata', gemaT: 'neve' }, [['esfera', [0, .1, .06], .07, 'neve', { mat: 'organico', mv: 0 }], ['halo', C, .7, 'luzAmarela', { rot: [PI / 2, 0, 0] }]], 'luzAmarela'),
    'amuleto-do-devoto-mais-3': A({ forma: 'sol', metalT: 'ouro', gemaT: 'neve' }, [['esfera', [-.26, .24, .06], .07, 'neve', { mat: 'organico', mv: 0 }], ['esfera', [.26, .24, .06], .07, 'neve', { mat: 'organico', mv: 0 }], ['raios', C, .95, 'luzAmarela', { n: 8 }]], 'luzAmarela'),
    'emblema-do-guardiao': V([['escudinho', O0, .7, 'aco', { t2: 'luzAzul' }], ['runa', [0, .1, .1], .3, 'luzAzul', { s: 8 }]], 'luzAzul')
  });
})(window.M = window.M || {});
