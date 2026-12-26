/* A megalópole dentro do editor (T-062). O desenho e as mesas são de js/megalopole.js; aqui ficam as ligações:
   o planeta na lista do Cyberpunk, a carga das torres só quando alguém chega, a descida do globo até a mesa e a volta.
   A mesa daqui não é a do mundo: é um mapa comum, criado pela distância do centro, que sabe de que ponto do planeta veio.
     m.globo: { s, x, y } a semente do mundo e o ponto, vai no arquivo;  m.mundoVivo: o mundo vivo, só na memória
     doc.mesas: { semente da mesa: mapa salvo } só as mesas que a pessoa mudou. As outras nascem de novo iguais.
   Outro pacote entra por M.MEGA.mais.push({ arquivo, junta(a, b), arruma(P, pac), liga(In, mo, pac), lugares(sem) }), como a cratera (T-063). */
(function (M) {
  'use strict';
  const X = M.MEGA, W = 1 << 18, PI = Math.PI, ID = X.planeta.id, volta = x => ((x % W) + W) % W, perto = d => d - Math.round(d / W) * W, num = (v, d = 0) => Number.isFinite(+v) ? +v : d, txt = (v, n) => String(v === undefined || v === null ? '' : v).slice(0, n);
  const lonDe = x => volta(x) / W * 2 * PI - PI, latDe = y => Math.atan(Math.sinh(PI * (1 - 2 * y / W))), xDe = lo => volta((lo + PI) / 2 / PI * W), yDe = la => W / 2 * (1 - Math.asinh(Math.tan(la)) / PI);
  // pixels por quadrado: onde o globo acaba e a mesa começa, e onde a pessoa fica ao voltar
  const GRADE = 96;
  X.mais = X.mais || [];

  // ---------- o planeta: segundo da lista, e o mundo em que os mapas novos do Cyberpunk nascem
  { const l = M.PLANOS.cyberpunk; if (l && !l.some(p => p.id === ID)) l.splice(1, 0, X.planeta); }
  M.PRINCIPAL = { cyberpunk: ID };
  X.marcos = sem => { const c = X.centro(sem); return [{ id: 'centro', nome: 'Sem-Fim', motivo: '', lon: c[0], lat: c[1] }, ...X.ruinas(sem), ...X.pontes(sem), ...X.mais.flatMap(q => q.lugares ? q.lugares(sem) : [])]; };
  const DIZ = { nucleo: 'Torres de cem metros e três andares de trânsito no ar.', alta: 'Vidro, concreto e jardim suspenso. Limpa, por enquanto.', ponte: 'Ferro, tijolo e vapor. Tudo empilhado, tudo aceso por dentro.', periferia: 'Conjuntos, puxadinhos e caixas d’água até perder de vista.', franja: 'Galpão, sucata e muralha. Daqui para fora ninguém asfalta.', deserto: 'Areia, sal e o que sobrou da nossa época.' };

  // o trabalhador recebeu as peças do cenário antes de as torres chegarem: completa a lista dele
  M.parte(M => { M.OFICIOS.torres = (pac, l) => { for (const q of l) if (!pac.por[q.id]) { pac.por[q.id] = q; (pac.fam[q.familia] = pac.fam[q.familia] || []).push(q); pac.lista.push(q); } return 1; }; });

  // ---------- arquivo: o que só a megalópole guarda no mapa
  const limpaMega = j => {
    const L = (v, n) => Array.isArray(v) ? v.slice(0, n) : [], o = {}; if (j.faixa !== undefined) o.faixa = M.lim(num(j.faixa), 0, 5.999);
    const h = L(j.holos, 40).filter(q => q && typeof q === 'object').map(q => Object.fromEntries(['x', 'y', 'z', 'r', 'e', 'f'].filter(k => q[k] !== undefined).map(k => [k, num(q[k])]))), v = L(j.velhas, 40).map(l => L(l, 400).map(p => [num(p && p[0]), num(p && p[1])])), t = L(j.motivos, 40).filter(q => q && typeof q === 'object').map(q => ({ t: txt(q.t, 60), m: txt(q.m, 200), x: num(q.x), y: num(q.y) })); if (h.length) o.holos = h; if (v.length) o.velhas = v; if (t.length) o.motivos = t; return o;
  };
  { const vai = M.empacota, vem = M.desempacota;
    M.empacota = async m => { const j = await vai(m); if (m.tipo === 'megalopole') j.mega = limpaMega(m); if (m.globo) j.globo = m.globo; return j; };
    M.desempacota = async j => { const m = await vem(j); if (j.mega && typeof j.mega === 'object') Object.assign(m, limpaMega(j.mega)); if (j.globo && typeof j.globo === 'object') m.globo = { s: txt(j.globo.s, 200), x: volta(num(j.globo.x)), y: M.lim(num(j.globo.y), 0, W) }; return m; };
    const cabeca = M.cabecaMundo, de = M.mundoDe; M.cabecaMundo = d => { const c = cabeca(d); if (d.mesas && Object.keys(d.mesas).length) c.mesas = d.mesas; return c; };
    M.mundoDe = (j, qs) => { const d = de(j, qs), s = j && j.mesas; if (s && typeof s === 'object' && !Array.isArray(s)) for (const k of Object.keys(s).slice(0, 400)) if (s[k] && s[k].formato === 'mapa-rpg') (d.mesas = d.mesas || {})[txt(k, 120)] = s[k]; return d; }; }
  M.guardaMesa = async (m, mudada) => { if (m.cena) return M.guardaCena(m, mudada); const d = m.mundoVivo; if (!d || !(mudada || m.guardada || JSON.stringify(m.luz) !== m.luz0)) return; const j = await M.empacota(m); m.guardada = true; (d.mesas = d.mesas || {})[m.semente] = j; };

  (M.partes = M.partes || []).push(app => {
    const { mo, el, calmo } = app, Vi = app.Vi, palco = document.getElementById('palco'), tela = document.getElementById('tela'), MOD = {}, daCasa = id => id === 'megalopole' || X.mais.some(q => q.arquivo === id);
    { const era = window.MODELOS_PACOTE; window.MODELOS_PACOTE = (id, p) => { if (daCasa(id)) MOD[id] = p; else era(id, p); }; }
    const script = u => new Promise((ok, no) => { const s = document.createElement('script'); s.src = u; s.onload = ok; s.onerror = () => no(new Error('Não achei ' + u)); document.head.append(s); }), espera = ms => new Promise(r => setTimeout(r, ms));

    // ---------- as torres: descem uma vez, quando a primeira mesa pede
    let pac = null, trazendo = null, folhaDe = null, junto = null, Ca = null, ligado = null; const mega = m => !!m && (m.tipo === 'megalopole' && m.cenario === 'cyberpunk' || !!m.semfim);
    const traz = () => trazendo || (trazendo = (async () => {
      const ids = ['megalopole', ...X.mais.map(q => q.arquivo)]; await Promise.all(ids.map(id => MOD[id] || script('modelos/' + id + '.js'))); const l = []; for (const id of ids) l.push(await X.modelos(MOD[id])); let p = junto || l[0]; if (!junto) { X.mais.forEach((q, i) => { p = q.junta(p, l[i + 1]); }); junto = p; }
      while (mo.tema !== 'cyberpunk' || !mo.pecas()) await espera(30); const P = mo.pecas(); await X.folhaAos(mo, P, p); for (const q of X.mais) if (q.arruma) q.arruma(P, p); pac = p; folhaDe = P; if (mo.sujaPecas) mo.sujaPecas();
      await M.obreiro('torres', P, P.lista.filter(q => q.mega).map(({ minis, img, ...q }) => q)); une();
    })().catch(e => { trazendo = null; throw e; }));
    /* Só fica carregado o que está em cena e o arredor. Ao voltar ao planeta a mesa vai embora na hora; a folha das torres, que é o grosso, sai quando
       a pessoa troca de mundo ou passa um tempo olhando o globo de longe. Aproximar de novo já vai buscando. */
    const largaMesa = () => { if (Ca) Ca.solta(); }, largaTorres = () => { if (!pac || indo || mega(app.mapa)) return; clearTimeout(tFora); if (Ca) Ca.solta(); if (folhaDe && X.desfolha(mo, folhaDe) && mo.sujaPecas) mo.sujaPecas(); pac = folhaDe = trazendo = null; cedo = true; }; let tFora = 0;
    const espreita = () => { clearTimeout(tFora); tFora = setTimeout(() => { if (app.vista !== 'mundo' || !doMeu(app.mapa && app.mapa.mundo)) return; if (indo || app.ocupado || app.Mu.porQ > cheio() * 1.4) espreita(); else largaTorres(); }, 25000); };
    // a maquete só existe depois que alguém inclina: a camada das torres entra junto dela
    { const prepara = Vi.prepara; Vi.prepara = async cen => { await prepara(cen); if (cen === 'cyberpunk' && pac) { une(); await Vi.motor.pronto(); } }; }
    // a grade do jogo só aparece de perto e fraca: de longe ela vira uma trama por cima da cidade. Força zero o motor lê como "a de costume", por isso ela é desligada
    const grade = (op, v) => { const f = (op.gradeForca || .3) * .5 * M.sua(20, 38, v.z / app.dpr()); return f > .012 ? { ...op, gradeForca: f } : { ...op, grade: 0 }; };
    const USA = ['modelo', 'corte', 'chao', 'luz', 'cchaoB', 'cchao']; /* programas da maquete que a megalópole desenha, do mais demorado ao mais rápido */ let vestindo = null; function une() {
      const In = Vi.motor; if (!In || !pac || !In.modelos.cyberpunk) return; if (!Ca) { // uma vez por sessão: programas e malhas ficam
        const l = X.mais.find(q => q.liga), alto = In.alto; Ca = (l ? l.liga : X.liga)(In, mo, pac); ligado = In.camada; In.camada = null; In.alto = alto; const quadro = In.quadro;
        In.quadro = (v, op, mist, peda, destino) => { const m = mo.atual(), eh = mega(m); if (eh && m.semfim) op = { ...op, solto: false }; /* a cidade segue de verdade para fora da área editável: nada de névoa na beira */ if (eh && In.semEspera && !peda && (vestindo !== m || In.alturaVem())) { vestindo = m; In.camada = null; In.alto = 60; return quadro(v, grade(op, v), mist, peda, destino); } /* na descida o chão se veste num quadro e as torres sobem noutro, com a altura certa: juntos eram meio segundo de página parada (T-075) */ if (!eh) { if (In.camada === ligado) { In.camada = null; In.alto = alto; } } else { if (In.camada !== ligado) { In.camada = ligado; In.alto = 60; Ca.ja = true; const d = In.dados(); if (d) d.sombra = null; /* a sombra feita antes não tem as torres */ } Ca.holos = m.holos || []; if (peda) Ca.ja = true; if (Ca.olha(v, peda ? peda.L || peda.l : tela.width, peda ? peda.A || peda.a : tela.height, op.tempo || 0)) app.pede(); } return quadro(v, eh && !peda ? grade(op, v) : op, mist, peda, destino); }; // a grade só aparece perto: de longe ela vira uma trama por cima da cidade
      } Ca.vazias('cyberpunk');
    }

    // ---------- a cortina da descida: a foto do globo avança para o olho, com o nome do lugar
    const cap = el('div', { id: 'mergulho' }), nome = el('b'), fala = el('p'); let foto = null; const dentro = el('div', {}, nome, fala); cap.setAttribute('role', 'status'); cap.append(dentro); palco.append(cap);
    const cortina = (n, f) => { if (foto) foto.remove(); foto = app.Mu.flagra(); foto.removeAttribute('id'); cap.prepend(foto); nome.textContent = n; fala.textContent = f || ''; cap.className = 'on'; cap.offsetWidth; cap.classList.add('desce'); }, abre = () => { cap.classList.add('fim'); setTimeout(() => { if (cap.classList.contains('fim')) { cap.className = ''; if (foto) { foto.width = 1; foto.remove(); foto = null; } } }, 560); };

    // ---------- descer e subir
    // o globo inteiro cabe na tela com `cheio`; dali até quatro vezes mais perto é passeio, e então a mesa abre
    const cheio = () => { const r = palco.getBoundingClientRect(); return Math.min(r.width * .43, r.height * .39) / W * 2 * PI; }, teto = () => cheio() * 4.4, saida = () => cheio() * 1.9;
    let indo = false, naMesa = null, forcou = false, deCima = false; const doMeu = d => !!d && d.cenario === 'cyberpunk' && d.plano === ID, sobeBt = el('button', { id: 'subir', className: 'subir', hidden: true, title: 'Voltar ao planeta', html: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21a8.500 5 0 1 0-.1 0zM12 13V2.500M7.500 7 12 2.500 16.500 7"/></svg><b>Voltar ao planeta</b>', onclick: () => sobe() }); palco.append(sobeBt);
    // o globo pergunta por eles a cada quadro: a conta só é refeita quando a semente ou as mesas guardadas mudam
    let ultM = null; const marcos = d => { const ch = d.sem + '|' + X.mais.length + '|' + Object.entries(d.mesas || {}).map(([k, j]) => k + j.nome + (j.globo ? j.globo.x + ',' + j.globo.y : '')).join(); if (ultM && ultM.ch === ch) return ultM.l; const l = X.marcos(d.sem).map(q => ({ ...q, x: xDe(q.lon), y: yDe(q.lat) })); for (const k in d.mesas || {}) { const j = d.mesas[k], g = j.globo; if (g && !l.some(q => Math.hypot(perto(q.x - g.x), q.y - g.y) < 40)) l.push({ id: k, nome: j.nome || 'Lugar mexido', motivo: '', x: g.x, y: g.y, lon: lonDe(g.x), lat: latDe(g.y), mesa: k }); } ultM = { ch, l }; return l; };
    async function desce(x, y) {
      const Mu = app.Mu, d = app.mapa && app.mapa.mundo; if (indo || !doMeu(d) || app.ocupado) return false; indo = app.ocupado = true; const t0 = performance.now(), T = app.tempoMega = {}, conta = k => { T[k] = Math.round(performance.now() - t0); };
      try {
        const raio = 30 / Mu.porQ, q = marcos(d).map(o => [Math.hypot(perto(o.x - x), o.y - y), o]).sort((a, b) => a[0] - b[0])[0], alvo = q && q[0] < raio ? q[1] : null; if (alvo) { x = alvo.x; y = alvo.y; } else { x = volta(Math.round(x / GRADE) * GRADE); y = Math.round(y / GRADE) * GRADE; }
        const o = X.mesaEm(lonDe(x), latDe(y), d.sem), ch = alvo && alvo.mesa || o.semente, n = alvo && alvo.id !== 'centro' ? alvo.nome : o.nome; cortina(n, alvo && alvo.motivo || DIZ[X.FAIXAS[o.faixa | 0]]); await espera(60); await traz(); conta('torres');
        let m = null; const j = d.mesas && d.mesas[ch]; if (j) { m = await M.desempacota(j); m.guardada = true; } else { m = await M.obreiro('gera', mo.pecas(), { cenario: 'cyberpunk', tipo: 'megalopole', semente: o.semente, larg: o.larg || 96, alt: o.alt || 72, ajustes: o.ajustes }); const P = mo.pecas().por; m.pecas.sort((a, b) => (P[a.p].chato ? 0 : 1) - (P[b.p].chato ? 0 : 1)); m.nome = n; if (d.luz.hora !== X.planeta.luz.hora) m.luz = { ...m.luz, hora: d.luz.hora }; }
        conta('mesa'); m.mundoVivo = d; m.globo = { s: d.semente, x, y }; m.luz0 = JSON.stringify(m.luz); if (!Vi.quer && !mo.nivel && !deCima) { Vi.quer = forcou = true; } // cidade alta se vê de lado; quem escolher "de cima" fica de cima
        if (Vi.quer) try { await cedo; /* o preparo pode estar no meio: seguir sem ele parava a página num programa por terminar */ if (!Vi.motor || !Vi.motor.modelos.cyberpunk) await Vi.prepara('cyberpunk'); une(); while (!await Vi.motor.aquece(() => true, USA)); } catch (e) { console.warn(e); } conta('quente'); if (Vi.motor) Vi.motor.semEspera = true; await app.assume(m, { editado: !!j }); conta('aberta'); d.cam = { ...Mu.guardaCam(), x, y }; naMesa = d; for (let i = 0; i < 200; i++) { if (Vi.quer ? Vi.pronta() && (!Vi.motor || Vi.motor.camada === ligado) : !mo.obras()) break; app.pede(); await espera(25); } conta('pronta'); return true;
      } catch (e) { console.error(e); app.recado('A mesa daqui não abriu. Você continua no globo.'); if (app.vista === 'mundo') Mu.poeCam(x, y, saida()); return false; } finally { if (Vi.motor) Vi.motor.semEspera = false; vestindo = null; const f = 900 - (performance.now() - t0); if (f > 0 && !calmo) await espera(f); abre(); app.ocupado = indo = false; mostra(); }
    }
    async function sobe() {
      const m = app.mapa; if (indo || !m || m.mundo || m.cena || !(m.mundoVivo || m.globo) || app.ocupado) return false; indo = app.ocupado = true;
      try { await app.salvaJa(); const g = m.globo || {}, d = m.mundoVivo || M.novoMundo({ cenario: 'cyberpunk', semente: g.s, plano: ID }); d.cam = { x: num(g.x, W / 2), y: num(g.y, W / 2), z: Math.log2(saida() * W / 256), m: d.cam ? d.cam.m : 1 }; if (forcou) { deCima = !Vi.quer; Vi.quer = forcou = false; } naMesa = null; { const l = app.trocas.tras; if (l.length && l[l.length - 1].mundo === d) l.pop(); } await app.assumeMundo(d, { historia: true }); return true; } // a mesa não entra na lista de desfazer: são 12 MB cada, e ela renasce igual
      catch (e) { console.error(e); app.recado('O planeta não abriu.'); return false; } finally { app.ocupado = indo = false; mostra(); }
    }
    function mostra() { const m = app.mapa, v = app.vista === 'mapa' && !!m && !m.mundo && !m.cena && !!(m.mundoVivo || m.globo); if (sobeBt.hidden === v) sobeBt.hidden = !v; }

    // ---------- os nomes do globo: as cidades sorteadas dão lugar aos pontos com história
    const nomeia = d => { const D = app.Mu && app.Mu.D; if (!doMeu(d) || !D || D.sem !== d.sem) return; const s = marcos(d).map(q => ({ n: q.nome, tipo: 'marco', k: 1, mi: 4.3, x: q.x, y: q.y })), k = s.map(q => q.n).join(); if (D.megaNomes === k) return; D.megaNomes = k; D.lugares.splice(0, D.lugares.length, ...s); };

    // ---------- a escolha do planeta no painel de um mundo novo
    let terra = false; try { terra = localStorage.getItem('mapas-rpg:terra') === '1'; } catch (e) { }
    function escolhe(cx, cen) {
      let c = document.getElementById('qualPlaneta'); const pr = M.PRINCIPAL[cen]; if (!c) { c = el('div', { id: 'qualPlaneta' }); cx.prepend(c); } c.hidden = !pr; const so = !!pr && !terra; for (const q of cx.children) if (q !== c) q.hidden = so; if (!pr) return;
      c.replaceChildren(el('h2', { textContent: 'Planeta' }), app.trio([['', M.planoDe(cen, pr).nome], ['terra', M.planosDe(cen)[0].nome]], terra ? 'terra' : '', v => { terra = v === 'terra'; try { localStorage.setItem('mapas-rpg:terra', terra ? '1' : ''); } catch (e) { } escolhe(cx, cen); }), el('p', { className: 'nota', textContent: terra ? 'Continentes, países e cidades espalhadas.' : 'Uma cidade do tamanho de um continente, e areia no resto do mundo.' }));
    }

    // toque num ponto qualquer: de longe chega perto, de perto abre a mesa dali. Quem aproxima com a roda desce onde o cursor está
    // o que ainda tem mesa própria: a cratera, as duas pontes colossais e o que a pessoa mudou antes de a cidade ser uma só
    const especial = (x, y, d) => { const lo = lonDe(x), la = latDe(y); if (X.impacto && X.impacto.em && X.impacto.em(lo, la, d.sem).r < 3.1) return true; const c = Math.cos(la), p = [c * Math.cos(lo), c * Math.sin(lo), Math.sin(la)]; if (!pontesDe || pontesDe.s !== d.sem) pontesDe = { s: d.sem, l: X.pontes(d.sem) }; if (pontesDe.l.some(q => { const e = i => q[i][0] * p[0] + q[i][1] * p[1] + q[i][2] * p[2]; return e('p') > 0 && Math.abs(e('d')) < .070 && Math.abs(e('q')) < .010; })) return true; return Object.values(d.mesas || {}).some(j => j.globo && Math.hypot(perto(j.globo.x - x), j.globo.y - y) < 64); };
    let ultE = null, pontesDe = null; const temMesa = (x, y, d) => { if (ultE && ultE.d === d && Math.hypot(perto(ultE.x - x), ultE.y - y) < 24) return ultE.v; const v = especial(x, y, d); ultE = { d, x, y, v }; return v; };
    const toca = (x, y) => { const Mu = app.Mu, d = app.mapa.mundo; x = volta(x); if (Mu.porQ < cheio() * 1.7) return Mu.voa(x, y, Mu.zPara(cheio() * 2.2), 700); const q = marcos(d).map(o => [Math.hypot(perto(o.x - x), o.y - y), o]).sort((a, b) => a[0] - b[0])[0]; if (q && q[0] < 30 / Mu.porQ) { x = q[1].x; y = q[1].y; } if (especial(x, y, d)) desce(x, y); else Mu.voa(x, y, Mu.zPara(Math.max(app.zMesa() * 1.35, Mu.porQ < 2 ? 20 : Mu.porQ * 2.2))); }, diz = (x, y, u) => { const d = app.mapa.mundo; return u < cheio() * 1.5 ? d.nome || 'Semente ' + d.semente : X.NOMES[app.Mu.mesa.cidade && u > .05 ? app.Mu.mesa.cidade.bairroEm(x, y)[0] : X.FAIXAS[Math.min(5, X.faixaEm(lonDe(x), latDe(y), d.sem) | 0)]]; };
    /* Cidade alta se vê de lado. Ao chegar na mesa a câmera desce, a não ser que a pessoa tenha escolhido ficar de cima. O que falta da maquete vem por trás,
       com o mapa na tela: aqui não há cortina. */
    let deitando = null; const inclina = () => { if (Vi.quer || mo.nivel || deCima || deitando) return; deitando = (async () => { if (!Vi.motor || !Vi.motor.modelos.cyberpunk) await Vi.prepara('cyberpunk'); une(); await Vi.motor.pronto(); await Vi.motor.aquece(() => app.vista !== 'mesa' ? null : !app.gesto, USA); if (app.vista === 'mesa' && app.mapa.semfim && !deCima) { Vi.quer = forcou = true; Vi.chega(); app.pede(); } })().catch(e => console.warn(e)).finally(() => { deitando = null; }); };
    let mira = null, calma = 0, cedo = null; palco.addEventListener('wheel', e => { if (app.vista === 'mundo' && e.deltaY < 0) mira = { e: { clientX: e.clientX, clientY: e.clientY }, t: performance.now() }; }, { passive: true, capture: true });
    // chegou ao planeta e parou para olhar: as torres e a maquete já vão descendo, para a primeira mesa não esperar
    const adianta = () => { if (cedo) return; cedo = Promise.all([traz(), Promise.resolve(!mo.nivel && !Vi.motor ? Vi.prepara('cyberpunk') : 0).then(() => Vi.motor && Vi.motor.aquece(() => app.vista !== 'mundo' || indo || !doMeu(app.mapa && app.mapa.mundo) ? null : app.Mu.quieto && !app.ocupado, USA))]).then(une).catch(e => { console.warn(e); }); };
    const cedinho = () => { setTimeout(() => traz().catch(e => console.warn(e)), 0); }; let era = null, teve = false, volteio = 0; app.megalopole = { traz, desce, sobe, marcos, teto, get Ca() { return Ca; }, get pac() { return pac; }, get indo() { return indo; } };
    return {
      antesDe: m => mega(m) ? traz() : null,
      planoNovo: cen => { const p = !terra && M.PRINCIPAL[cen] || null; if (p === ID) cedinho(); return p; }, // as torres começam a vir enquanto o planeta nasce: preparar a folha delas leva uns segundos e antes só começava com o globo parado (T-077) planeta: escolhe,
      // chamado a cada quadro com o globo na tela. Verdadeiro: a mesa do mundo não entra
      pousa() {
        const Mu = app.Mu, d = app.mapa && app.mapa.mundo; if (!Mu || !d) return false; const meu = doMeu(d), t = meu && temMesa(Mu.E.x, Mu.E.y, d) ? teto() : 0; if (forcou && teve) { deCima = !Vi.quer; } if (teve) { teve = false; largaMesa(); if (meu) espreita(); } if (!meu && pac) largaTorres(); if (Mu.teto !== t) { Mu.teto = t; } if (Mu.livre !== meu) { Mu.livre = meu; Mu.toque = meu ? toca : null; Mu.diz = meu ? diz : null; } if (!meu) return false; nomeia(d); if (Mu.quieto && !indo && !app.ocupado) { if (!calma) calma = performance.now(); else if (performance.now() - calma > 900) adianta(); } else calma = 0; if (cedo === true && Mu.porQ > cheio() * 1.4) cedo = null;
        if (naMesa === d) { naMesa = null; if (Mu.porQ > saida()) Mu.poeCam(Mu.E.x, Mu.E.y, saida()); return true; } // voltou pelo desfazer
        if (!t) return false; if (!indo && !app.ocupado && Mu.quieto && Mu.porQ >= t * .97 && Mu.doc === d) { const q = mira && performance.now() - mira.t < 2500 && Mu.chaoDe(mira.e); mira = null; desce(...(q && especial(q[0], q[1], d) ? q : [Mu.E.x, Mu.E.y])); } return true;
      },
      sobe() { const m = app.mapa; if (!m || m.mundo || m.cena || !(m.mundoVivo || m.globo)) return false; const t = performance.now(); if (t - volteio > 1200) { volteio = t; app.recado('Afaste de novo para voltar ao planeta.', null, null, 1600); return true; } if (t - volteio < 90) return true; volteio = 0; sobe(); return true; }, // o primeiro afastar a mais só avisa o corpo; o segundo sobe
      mapa(m) { if (era && m && !m.mundo && m !== era && m.semente === era.semente && era.mundoVivo && !era.cena && !m.mundoVivo) { m.mundoVivo = era.mundoVivo; m.globo = era.globo; m.luz0 = era.luz0; for (const k of ['holos', 'motivos', 'velhas', 'faixa']) if (era[k] !== undefined && m[k] === undefined) m[k] = era[k]; } era = m; mostra(); if (m && m.semfim && app.vista === 'mesa') { teve = true; if (!pac) traz().then(() => { if (mo.sujaPecas) mo.sujaPecas(); app.pede(); }).catch(e => console.error(e)); inclina(); } else if (forcou && m && !m.semfim && !mega(m) && !(m.mundo && doMeu(m.mundo))) { Vi.quer = forcou = false; } if (m && !m.mundo) { teve = mega(m); if (!teve) largaTorres(); else if (!pac) traz().then(() => { if (mo.sujaPecas) mo.sujaPecas(); app.pede(); }).catch(e => console.error(e)); } }, // desfazer pode trazer uma mesa daqui de volta sem passar pela porta
      mundo() { if (doMeu(app.mapa && app.mapa.mundo)) cedinho(); era = app.mapa; mostra(); if (forcou && !doMeu(app.mapa && app.mapa.mundo)) Vi.quer = forcou = false; },
      // carro, fumaça e holograma não param: um quadro puxa o outro, a meio passo
      quadro(novo, lado) { if (novo && lado && app.E.mov && mega(app.mapa) && Ca && !document.hidden) setTimeout(app.pede, app.gesto ? 0 : 22); }
    };
  });
})(window.M);
