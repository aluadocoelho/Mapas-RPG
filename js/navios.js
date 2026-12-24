/* Navios por fora e por dentro: barco pequeno, navio e capitânia nos quatro cenários.
   Tudo é montado no quadro do navio: x para os lados, y ao longo do casco, com a proa em y positivo. */
M.parte(function (M) {
  'use strict';
  const PI = Math.PI, Q = M.POR_Q, lim = M.lim, sua = M.sua, K = M.COMUM;

  // ---------------------------------------------------------------- nomes na tela
  const NOVO = { dnd: ['Navio', 'Barco, caravela ou galeão, do convés ao porão'], cthulhu: ['Vapor', 'Pesqueiro ou vapor, do convés às caldeiras'], cyberpunk: ['Cargueiro', 'Lancha, balsa blindada ou cargueiro armado'], moderno: ['Embarcação', 'Veleiro, iate ou cargueiro, por fora e por dentro'] };
  for (const c in NOVO) { const l = M.TEMAS[c].tipos = M.TEMAS[c].tipos.slice(), i = l.findIndex(t => t.id === 'lago'); l.splice(i < 0 ? l.length : i + 1, 0, { id: 'navio', nome: NOVO[c][0], dica: NOVO[c][1] }); }
  M.AJUSTES.navio = [['porte', 'Porte do navio', .8], ['movel', 'Carga e mobília', .65], ['cais', 'Perto do cais', .5]];

  // ---------------------------------------------------------------- casco
  // contorno: as mesmas contas de PROA e POPA em oficina/navio.py, que desenham o convés
  const FORMA = { dnd: [2.1, .66, 2, .30], cthulhu: [1.9, .80, 3.2, .62], cyberpunk: [1.25, .62, 2, .10], moderno: [1.75, .92, 2, .16] };
  const PORTES = {
    dnd: [['Barco de pesca', .85, 2, .32], ['Caravela', 1.5, 3, .5], ['Galeão', 2.2, 3, .6]], cthulhu: [['Pesqueiro', .85, 2, .32], ['Vapor costeiro', 1.5, 3, .5], ['Vapor de linha', 2.2, 3, .6]],
    cyberpunk: [['Lancha', .85, 2, .32], ['Balsa blindada', 1.6, 2, .5], ['Cargueiro armado', 2.2, 3, .6]], moderno: [['Veleiro', .85, 2, .32], ['Iate', 1.5, 3, .5], ['Cargueiro', 2.2, 3, .6]]
  };
  const FUNDO = { 0: 1, '-1': .97, '-2': .88 };   // o casco afina para baixo
  function Casco(cen, porte) {
    const [nome, e, n, alt] = PORTES[cen][porte], [a, b, c, d] = FORMA[cen], h = { cen, porte, nome, e, n, alt, C: (7 + 2 * n) * e, B: 2 * e, x: 0, y: 0, g: 0 };
    // meia largura na altura y; k: encolhe para os andares de baixo
    h.meia = (y, k = 1) => { y /= k; const p = (h.C / 2 - y) / (4 * e), t = (y + h.C / 2) / (3 * e); if (p < 0 || t < 0) return 0; return h.B * k * (p < 1 ? Math.pow(1 - Math.pow(1 - p, a), b) : t < 1 ? 1 - d * Math.pow(1 - t, c) : 1); };
    // distância até o casco: positiva dentro
    h.folga = (x, y, k = 1) => { const C = h.C * k / 2, Y = lim(y, -C, C), w = h.meia(Y, k), i = (h.meia(Math.min(C, Y + .1), k) - h.meia(Math.max(-C, Y - .1), k)) / .2, dx = (w - Math.abs(x)) / Math.hypot(1, Math.min(6, Math.abs(i))); return y > C || y < -C ? -Math.hypot(Math.abs(y) - C, Math.max(0, Math.abs(x) - w)) : Math.min(dx, y + C); };
    // pedaços do contorno, em volta toda, cada um com o meio, o comprimento e o lado de fora
    h.trechos = (k = 1, passo = 1) => {
      const C = h.C * k / 2, lado = []; for (let i = 0; i <= 400; i++) { const t = i / 400, y = C - 2 * C * t * t; lado.push([h.meia(Math.max(-C, y), k), Math.max(-C, y)]); }
      const ac = [0]; for (let i = 1; i <= 400; i++) ac.push(ac[i - 1] + Math.hypot(lado[i][0] - lado[i - 1][0], lado[i][1] - lado[i - 1][1]));
      const em = s => { let i = 1; while (i < 400 && ac[i] < s) i++; const u = lim((s - ac[i - 1]) / (ac[i] - ac[i - 1] || 1), 0, 1); return [0, 1].map(q => lado[i - 1][q] + (lado[i][q] - lado[i - 1][q]) * u); }, sy = y => { let i = 0; while (i < 400 && lado[i][1] > y) i++; return ac[i]; };
      const s1 = sy(C - 4 * e * k), s2 = sy(-C + 3 * e * k), p = [[0, 0]], corta = (a, b, q) => { const m = Math.max(1, Math.round((b - a) / q)); for (let i = 1; i <= m; i++) p.push(em(a + (b - a) * i / m)); }; p[0] = [0, C]; corta(0, s1, passo * .66); corta(s1, s2, passo); corta(s2, ac[400], passo * .8);
      const w = h.meia(-C, k), m = Math.max(1, Math.round(2 * w / passo)); for (let i = 1; i < m; i++) p.push([w - 2 * w * i / m, -C]); const di = p.slice(0, p.length - (m - 1)); for (let i = di.length - 1; i > 0; i--) p.push([-di[i][0], di[i][1]]);
      return p.map((a, i) => { const b = p[(i + 1) % p.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-6; return { a, b, l, x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, nx: -(b[1] - a[1]) / l, ny: (b[0] - a[0]) / l, popa: a[1] < -C + .01 && b[1] < -C + .01 }; }).filter(t => t.l > 1e-3);
    };
    h.fora = (x, y) => { const c = Math.cos(h.g), s = Math.sin(h.g); return [h.x + c * x - s * y, h.y + s * x + c * y]; };
    h.dentro = (X, Y) => { const c = Math.cos(h.g), s = Math.sin(h.g), dx = X - h.x, dy = Y - h.y; return [c * dx + s * dy, -s * dx + c * dy]; };
    return h;
  }
  M.Casco = Casco;

  // ---------------------------------------------------------------- um andar: ferramentas no quadro do navio
  function Andar(ob, h, z, k) {
    const { S, m } = ob, T = { ob, h, z, k, S, m, cen: h.cen, mv: 1 }, norma = a => Math.atan2(Math.sin(a), Math.cos(a));
    T.um = (...l) => { l = l.flat().filter(f => ob.tem(f)); return l.length ? S.um(l) : null; };
    T.pri = (...l) => l.find(f => ob.tem(f)) || null;                                          // a primeira que o cenário tiver
    T.poe = (f, x, y, a = 0, op = {}) => f ? ob.poe(f, ...h.fora(x, y), norma(h.g + a), op) : null;
    T.junto = (f, x, y, a, op) => T.poe(f, x, y, a, { livre: true, fino: true, ...op });       // peça que faz parte do navio
    T.muro = (x1, y1, x2, y2, t = 0) => { if (Math.hypot(x2 - x1, y2 - y1) < .06) return; const a = h.fora(x1, y1), b = h.fora(x2, y2); m.paredes.push({ x1: a[0], y1: a[1], x2: b[0], y2: b[1], t }); };
    T.reserva = (x, y, rx, ry) => ob.reserva(...h.fora(x, y), rx, ry, h.g);
    // só entra se couber inteira: longe do casco e dentro do cômodo r = [x0, y0, x1, y1]
    T.bota = (f, x, y, a = 0, op = {}) => { const q = typeof f === 'string' ? ob.fam(f, op.i) : f; if (!q) return null; const e = op.e || 1, c = Math.cos(a), s = Math.sin(a), hx = q.lx * e * .48, hy = q.ly * e * .48, mg = op.margem === undefined ? (z < 0 ? .3 : .16) : op.margem; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const X = x + c * i * hx - s * j * hy, Y = y + s * i * hx + c * j * hy; if (h.folga(X, Y, k) < mg) return null; if (op.r && (X < op.r[0] || Y < op.r[1] || X > op.r[2] || Y > op.r[3])) return null; } return T.poe(q, x, y, a, op); };
    // o primeiro ponto em que couber
    T.tenta = (f, ps, a, op) => { const q = ob.fam(f); if (q) for (const p of ps) if (T.bota(q, p[0], p[1], a, op)) return p; return null; };
    // caixas encostadas umas nas outras, em volta de um ponto
    T.pilha = (l, x, y, n, op) => { for (let i = 0; i < n; i++) T.bota(T.um(l), x + ((i % 3) - 1) * .93, y + (i / 3 | 0) * .93, S.sino() * .1, { e: .9, folga: -.02, ...op }); };
    // tábuas do convés, na forma do casco; a peça tem 4 de boca. O cargueiro moderno é de chapa pintada
    T.tabuado = () => { const e = h.e * k, aco = h.cen === 'moderno' && h.porte === 2 && ob.tem('convesAcoMeio') ? 'convesAco' : 'conves'; T.junto(aco + 'Proa', 0, h.C * k / 2 - 2 * e, 0, { e }); for (let i = 0; i < h.n; i++) T.junto(aco + 'Meio', 0, h.C * k / 2 - 5 * e - 2 * e * i, 0, { e }); T.junto(aco + 'Popa', 0, -h.C * k / 2 + 1.5 * e, 0, { e }); };
    // parede de madeira atravessada, com porta no corredor do meio
    T.antepara = (y, x0, x1, portas = [0]) => { const v = [x0]; for (const p of portas) { v.push(p - .5, p + .5); T.muro(p - .5, y, p + .5, y, 1); T.reserva(p, y, .5, .8); } v.push(x1); for (let i = 0; i < v.length; i += 2) T.painel(v[i], y, v[i + 1], y); };
    T.painel = (x1, y1, x2, y2) => { const l = Math.hypot(x2 - x1, y2 - y1); if (l < .12) return; T.muro(x1, y1, x2, y2); T.reserva((x1 + x2) / 2, (y1 + y2) / 2, Math.abs(x2 - x1) / 2 + .1, Math.abs(y2 - y1) / 2 + .1); if (h.cen !== 'dnd') return; /* o muro de D&D é de pedra: a bordo ele ganha forro de tábuas */ const n = Math.max(1, Math.ceil(l)), a = Math.atan2(y2 - y1, x2 - x1); for (let i = 0; i < n; i++) { const t = n === 1 ? .5 : (.5 + i * (l - 1) / (n - 1)) / l; T.junto('antepara', x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, a, { e: Math.min(1, Math.max(l, .9)) }); } };
    return T;
  }

  // cômodo: limites em y e, de cada lado, até onde se pode encostar
  function Comodo(T, y0, y1, x0, x1, op = {}) {
    const { S } = T, R = { y0, y1, x0, x1, ...op, meio: (y0 + y1) / 2, l: y1 - y0 }, bd = (s, y, m) => { const v = s < 0 ? -x0(y) : x1(y); return Math.min(v, x0 === R.casco || s > 0 && x1 === R.casco ? 99 : 99) - m; };
    const caixa = y => [x0(y) + .02, y0 + .12, x1(y) - .02, y1 - .12];
    // de costas para o lado s; t: de 0 (popa) a 1 (proa)
    R.lado = (f, s, t, o = {}) => { const q = typeof f === 'string' ? T.ob.fam(f, o.i) : f; if (!q) return null; const e = o.e || 1, me = q.lx * e / 2, y = y0 + .16 + me + (R.l - .32 - 2 * me) * t; if (R.l - .32 < 2 * me) return null; const b = Math.min(bd(s, y - me, .05), bd(s, y + me, .05)), x = s * (b - q.ly * e / 2 - (o.solto || 0)); return T.bota(q, x, y, s * PI / 2 + (o.a || 0), { ...o, r: caixa(y) }); };
    R.fila = (l, s, o = {}) => { let t = o.t0 || 0, n = 0; while (t <= 1.001 && n < (o.max || 9)) { const f = Array.isArray(l) ? T.um(l) : l; if (R.lado(f, s, Math.min(1, t), o)) n++; t += o.passo || .12; } return n; };
    // de costas para a antepara da popa (0) ou da proa (1)
    R.fundo = (f, p, x, o = {}) => { const q = typeof f === 'string' ? T.ob.fam(f, o.i) : f; if (!q) return null; const e = o.e || 1, y = p ? y1 - .2 - q.ly * e / 2 : y0 + .2 + q.ly * e / 2; return T.bota(q, x, y, p ? PI : 0, { ...o, r: caixa(y) }); };
    R.solta = (f, x, y, a = 0, o = {}) => T.bota(f, x, y, a, { ...o, r: caixa(y) });
    // o mais perto do casco que couber, na altura y
    R.perto = (f, s, y, a = 0, o = {}) => { const q = typeof f === 'string' ? T.ob.fam(f) : f; if (!q) return null; const e = o.e || 1, c = Math.abs(Math.cos(a)), n = Math.abs(Math.sin(a)), hx = (q.lx * c + q.ly * n) * e / 2; for (let x = bd(s, y, 0) - hx; x > hx + .35; x -= .12) if (R.solta(q, s * x, y, a, o)) return x; return null; };
    // miudezas nos cantos que sobraram
    R.miudo = (l, n, o = {}) => { for (let i = 0; i < n * 5 && n > 0; i++) { const s = S.chance(.5) ? 1 : -1, y = S.entre(y0 + .4, y1 - .4), b = bd(s, y, .4), a = Math.max(.5, b - 1.1); if (b < .5) continue; if (R.solta(T.um(l), s * S.entre(a, b), y, S.sino() * .5, { e: S.entre(.72, .95), folga: .02, ...o })) n--; } };
    R.luz = () => { const f = T.um('lampiao', 'poste'), p = S.int(0, 1); if (f) for (const s of [1, -1]) for (const x of [.75, 1.1, 1.5, 2]) if (R.fundo(f, s > 0 ? p : 1 - p, s * x, { e: T.cen === 'cyberpunk' || T.cen === 'moderno' ? .7 : .95, fino: true, folga: -.05 })) break; };
    return R;
  }

  // ---------------------------------------------------------------- o que há em cada cômodo
  const CADEIRA = ['cadeira', 'banqueta'], CARGA = { dnd: ['caixote', 'caixote', 'barril'], cthulhu: ['caixote', 'caixote', 'barril'], cyberpunk: ['caixote', 'caixote', 'pneus'], moderno: ['caixote', 'mantimentos', 'gerador'] }, cargaDe = T => { const l = CARGA[T.cen].filter(f => T.ob.tem(f)); return l.length ? l : ['tonel', 'cordas', 'adega']; };
  const mesaCom = (T, R, x, y, a, e = 1) => { const q = R.solta('mesa', x, y, a, { e, folga: .02 }); if (!q) return false; for (const s of [1, -1]) for (const u of [-.55, .55]) { const c = Math.cos(a), n = Math.sin(a), dx = u * e, dy = s * (q.ly * e / 2 + .3); R.solta(T.um(CADEIRA), x + c * dx - n * dy, y + n * dx + c * dy, a + (s > 0 ? PI : 0), { e: .85, folga: -.05 }); } return true; };
  const larg = (R, s) => s < 0 ? -R.x0(R.meio) : R.x1(R.meio);
  const SALAS = {
    redes(T, R) { const f = ['redeDormir', 'beliche', 'cama'].find(q => T.ob.tem(q)), g = T.h.porte, mi = g ? .44 : .28, q = T.ob.fam(f); if (!q) return; let foi = 0; for (const e of [.9 * (g ? 1 : .82), .78, .68]) { if (foi) break; const hy = q.ly * e / 2, hx = q.lx * e / 2; for (const s of [1, -1]) for (let y = R.y0 + .16 + hy; y < R.y1 - hy; y += hy * 2 + .14) { let x = Math.max(...[-1, 0, 1].map(u => s < 0 ? -R.x0(y + u * hy) : R.x1(y + u * hy))) - hx, n = 0; for (; x - hx > mi && n < 4; x -= .1) if (R.solta(q, s * x, y, 0, { e, folga: .02 })) { n++; foi++; x -= hx * 2 + .2; } } } R.miudo(['bau', 'barril', 'cordas', 'lixeira'], 3 + 3 * T.mv); },
    cozinha(T, R) { const s = T.S.um([1, -1]); R.lado('fogao', s, .15, { e: .95 }); R.fila(['prateleira', 'pia', 'geladeira', 'adega'], s, { t0: .5, passo: .25 }); mesaCom(T, R, -s * Math.max(1.25, larg(R, s) - 1.15), R.meio, PI / 2, .85); R.fila(['tonel', 'prateleira', 'barril', 'geladeira'], -s, { passo: .5, e: .8 }); R.miudo(['barril', 'caixote', 'planta', 'lixeira'], 3 * T.mv); },
    refeitorio(T, R) { for (const s of [1, -1]) { const b = larg(R, s), x = Math.max(1.3, b - 1.35); for (let y = R.y0 + 1.35; y < R.y1 - 1; y += 2.5) mesaCom(T, R, s * x, y, PI / 2, .85); } R.miudo(['barril', 'banqueta', 'planta'], 4 * T.mv); },
    canhoes(T, R) { for (const s of [1, -1]) for (const t of R.vaos.filter(v => v.s === s)) T.bota('canhao', s * (Math.abs(t.x) - 1.02), t.y, -s * PI / 2, { margem: .02 }); R.miudo(['balas', 'balas', 'barril', 'cordas'], 3 + 3 * T.mv); },
    capitao(T, R) { const s = T.S.um([1, -1]), b = Math.min(larg(R, 1), larg(R, -1)), g = b > 2.6; T.junto('tapete', 0, R.meio, 0, { e: Math.min(1.2, R.l / 3.2) }); const deita = () => { for (const [f, e] of g ? [['camaDossel', 1], ['cama', 1], ['cama', .85]] : [['cama', .9], ['cama', .78]]) for (const p of [0, 1]) for (let x = b - .5; x > .6; x -= .15) for (const q of [s, -s]) if (R.fundo(f, p, q * x, { e })) return q; }; deita(); const m = T.um('escrivaninha', 'mesa_holo', 'mesa'); if (R.solta(m, -s * Math.min(b - 1, 1.75), R.meio + .1, s * PI / 2, { e: .85 })) R.solta('cadeira', -s * (Math.min(b - 1, 1.75) - .95), R.meio + .1, s * PI / 2, { folga: -.1 }); R.lado('estante', -s, 1, { e: .9 }); R.lado('guardaRoupa', s, 1, { e: .8 }); R.miudo(['bau', 'bau', 'estante', 'planta'], 2 + T.mv); R.luz(); },
    cabine(T, R) { const s = R.s, q = T.ob.fam('cama'); if (q) { const e = .84, y = R.y1 - .2 - q.ly * e / 2; for (let x = Math.max(Math.abs(R.x0(y)), Math.abs(R.x1(y))) - q.lx * e / 2; x > .9; x -= .08) if (R.solta(q, s * x, y, PI, { e })) break; } R.lado(T.um('escrivaninha', 'guardaRoupa', 'bau', 'estante'), s, 0, { e: .7 }); R.miudo(['bau', 'cadeira', 'planta'], 1 + 2 * T.mv, { e: .7 }); if (T.S.chance(.6)) R.luz(); },
    armas(T, R) { for (const s of [1, -1]) R.fila(['armas', 'armeiro', 'prateleira'].filter(f => f !== 'armeiro' || T.cen !== 'dnd'), s, { passo: .2 }); R.miudo(['balas', 'caixote', 'barril'], 2 + 3 * T.mv); },
    deposito(T, R) { for (const s of [1, -1]) R.fila(['prateleira', 'adega', 'tonel', 'mantimentos'], s, { passo: .22 }); R.miudo(cargaDe(T), 3 + 5 * T.mv); },
    carga(T, R) { const g = T.ob.fam('conteiner'); if (g && larg(R, 1) > 3) { for (const s of [1, -1]) for (let y = R.y0 + 2.2; y < R.y1 - 1.6; y += 4.3) R.perto(g, s, y, 0, { e: .95 }); } for (const s of [1, -1]) for (let y = R.y0 + .6; y < R.y1 - .4; y += .92) { const b = s < 0 ? -R.x0(y) : R.x1(y); for (let x = b - .5; x > 1; x -= .92) if (T.S.chance(.42 + .45 * T.mv)) R.solta(T.um(cargaDe(T)), s * x, y, T.S.sino() * .12, { e: .92, folga: -.02 }); } },
    celas(T, R) { R.miudo(['ossos', 'feno', 'bau', 'banqueta'], 2 + T.mv); },
    cela(T, R) { R.miudo(['ossos', 'feno', 'banqueta', 'ossos', 'cama', 'caixao'], 2, { margem: .3 }); },
    lastro(T, R) { for (const s of [1, -1]) for (let y = R.y0 + .5; y < R.y1 - .2; y += 1) { const b = s < 0 ? -R.x0(y) : R.x1(y); if (b > 1) R.solta(T.um('pedrinhas', 'pedra', 'pneus'), s * (b - .5), y, T.S() * 6, { e: T.S.entre(.6, .8), folga: -.1 }); } R.miudo(['barril', 'cordas', 'escombros', 'tonel'], 2 + 3 * T.mv); },
    paiol(T, R) { R.miudo(['cordas', 'ancora', 'caixote', 'cordas', 'barril'], 4 + 3 * T.mv); },
    maquinas(T, R) { const q = T.ob.fam('caldeira'), g = larg(R, 1) > 2; if (q) for (const s of g ? [1, -1] : [1]) for (let y = R.y0 + .3 + q.ly / 2; y < R.y1 - q.ly / 2; y += .3) if (R.perto(q, s, y, 0, { e: g ? 1 : .62 })) y += q.ly; for (const s of [1, -1]) R.fila(['painel', 'servidor', 'gerador', 'prateleira', 'adega'], s, { passo: .3, e: .85, max: 2 }); R.miudo(['barril', 'tonel', 'pneus', 'cordas'], 3 + 3 * T.mv); },
    ritual(T, R) { T.junto('circulo', 0, R.meio, 0, { e: Math.min(1.2, R.l / 3.6) }); R.lado('altar', 1, .5, { e: .9 }); R.lado('idolo', -1, .5, { e: .85 }); R.miudo(['velas', 'velas', 'ovos', 'ossos', 'caixao'], 4 + 2 * T.mv); },
    salao(T, R) { const s = T.S.um([1, -1]); R.lado(T.um('balcao'), s, .5); R.lado(T.um('piano', 'sofa', 'poltrona'), -s, .1); R.lado(T.um('tv', 'letreiro', 'lareira', 'relogio'), -s, .9); R.solta(T.um('mesa_redonda', 'sinuca'), -s * Math.max(1.35, larg(R, -s) - 1.6), R.meio, 0, { e: .9 }); R.fila(['sofa', 'poltrona', 'planta'], -s, { passo: .25 }); R.miudo(['banqueta', 'planta', 'cadeira', 'mesa_redonda'], 3 + 3 * T.mv); },
    laboratorio(T, R) { R.fila(['servidor', 'tubo', 'bancada'], 1, { passo: .2 }); R.fila(['tubo', 'bancada', 'servidor'], -1, { passo: .2 }); R.miudo(['robo', 'drone', 'caixote'], 2 + T.mv); },
    comando(T, R) { R.fila(['painel', 'servidor', 'estante', 'escrivaninha'], 1, { passo: .3, e: .9 }); R.lado(T.um('mesa_holo', 'mesa', 'escrivaninha'), -1, .5, { e: .9 }); R.miudo(['cadeira', 'planta', 'bau'], 2); }
  };
  // salas em que a escada pode chegar: o miolo é livre
  const ABERTA = new Set(['redes', 'cozinha', 'refeitorio', 'canhoes', 'deposito', 'carga', 'lastro', 'maquinas', 'salao', 'armas', 'laboratorio']);
  // de popa a proa: [sala, peso]
  const PLANTAS = {
    dnd: [{ '-1': [['deposito', 1], ['redes', 1.2]] },
      { '-1': [['capitao', 1.1], ['cabine', 1], ['canhoes', 1.5], ['cozinha', 1.05], ['redes', 1.4]], '-2': [['armas', .8], ['carga', 1.5], ['celas', 1], ['lastro', 1.2]] },
      { '-1': [['cabine', 1.1], ['refeitorio', 1], ['canhoes', 2], ['cozinha', .9], ['redes', 1.4], ['paiol', .7]], '-2': [['armas', .8], ['deposito', 1], ['carga', 1.8], ['celas', 1], ['lastro', 1.3]] }],
    cthulhu: [{ '-1': [['maquinas', 1], ['redes', 1.2]] },
      { '-1': [['cabine', 1.1], ['refeitorio', 1.2], ['cozinha', 1], ['redes', 1.4]], '-2': [['maquinas', 1.3], ['carga', 1.3], ['ritual', 1.1], ['lastro', 1]] },
      { '-1': [['cabine', 1.2], ['salao', 1.3], ['cozinha', .9], ['cabine', 1.1], ['redes', 1.4]], '-2': [['maquinas', 1.5], ['deposito', .8], ['carga', 1.5], ['ritual', 1], ['celas', .9], ['lastro', .9]] }],
    cyberpunk: [{ '-1': [['maquinas', 1], ['redes', 1.2]] },
      { '-1': [['maquinas', 1.1], ['cabine', 1], ['refeitorio', 1.1], ['armas', 1]], '-2': [['laboratorio', 1.1], ['carga', 1.6], ['celas', 1]] },
      { '-1': [['cabine', 1.1], ['salao', 1.2], ['cozinha', .9], ['armas', 1], ['redes', 1.3], ['paiol', .7]], '-2': [['maquinas', 1.4], ['laboratorio', 1.1], ['carga', 2], ['celas', 1], ['lastro', .8]] }],
    moderno: [{ '-1': [['cozinha', 1], ['redes', 1.2]] },
      { '-1': [['capitao', 1.2], ['cabine', 1.2], ['salao', 1.4], ['redes', 1.3]], '-2': [['maquinas', 1.4], ['deposito', 1], ['refeitorio', 1.1], ['redes', 1.2]] },
      { '-1': [['maquinas', 1.2], ['cabine', 1], ['refeitorio', 1.1], ['cozinha', .9], ['redes', 1.4]], '-2': [['maquinas', 1.1], ['deposito', 1], ['carga', 2.4], ['lastro', .9]] }]
  };
  // superestrutura no convés: popa (0) ou meio, quantos módulos de comprimento, meia largura e salas
  const CASAS = { cthulhu: [null, [-.27, 3, 1.75, ['capitao', 'comando']], [-.18, 3, 3, ['capitao', 'salao', 'comando']]], cyberpunk: [null, [-.29, 3, 1.9, ['comando', 'capitao']], [-.262, 2.5, 3, ['capitao', 'comando']]], moderno: [null, [-.10, 3, 1.85, ['cozinha', 'salao']], [-.262, 2.5, 3, ['capitao', 'comando']]] };
  const casaDe = h => { if (h.cen === 'dnd') return h.porte === 2 ? { y0: -h.C / 2, y1: -h.C / 2 + 3 * h.e, hw: 0, salas: ['capitao'], popa: true } : null; const c = CASAS[h.cen][h.porte]; if (!c) return null; const l = c[1] * c[2], m = c[0] * h.C; return { y0: m - l / 2, y1: m + l / 2, hw: c[2], n: c[1], salas: c[3] }; };
  const NOME = { dnd: ['Convés', 'Coberta', 'Porão', 'Tombadilho'], cthulhu: ['Convés', 'Segundo convés', 'Casa de máquinas', 'Ponte de comando'], cyberpunk: ['Convés', 'Alojamento', 'Porão', 'Ponte de comando'], moderno: ['Convés', 'Convés inferior', 'Porão', 'Ponte de comando'] };
  const BATISMO = { dnd: ['Gaivota de Prata', 'Fúria de Netuno', 'Dama do Vento', 'Dragão das Marés', 'Rosa dos Mares', 'Leão do Norte', 'Estrela Errante', 'Coração de Carvalho'], cthulhu: ['Santa Eulália', 'Alerta', 'Vigilante', 'Emma', 'Boa Esperança', 'Miskatonic', 'Dama de Innsmouth', 'Viúva Cinzenta'], cyberpunk: ['Kraken 09', 'Neon Maru', 'Fantasma Azul', 'Dívida Eterna', 'Hai Long', 'Zero Absoluto', 'Mãe de Lata', 'Vetor Sul'], moderno: ['Maresia', 'Horizonte', 'Vento Sul', 'Estrela do Mar', 'Atlântico II', 'Dona Lúcia', 'Boa Viagem', 'Albatroz'] };

  // divide um andar em salas e escolhe por onde passam as escadas; só contas, antes de desenhar
  // tenta de novo, cada vez menos exigente, até que todo andar tenha escada
  function planeja(h, S) { let P; for (let i = 0; i < 24; i++) { P = plano(h, S, i > 7 ? 1 : 0); if (Object.keys(P.salas).every(z => z === 'casa' || P.escadas.some(e => e.para === +z))) break; } return P; }
  function plano(h, S, solto) {
    const pl = PLANTAS[h.cen][h.porte], ca = casaDe(h), P = { salas: {}, escadas: [], casa: ca }, corta = (l, a, b) => { const t = l.reduce((s, q) => s + q[1], 0); let y = a; return l.map(([id, p]) => { const r = { id, y0: y, y1: y += (b - a) * p / t }; return r; }); };
    for (const z of [-1, -2]) if (pl[z]) { const k = FUNDO[z], C = h.C * k / 2, l = pl[z].map(([id, p]) => [id, p * S.entre(.92, 1.08)]); P.salas[z] = corta(l, -C, C); }
    if (ca) P.salas.casa = corta(ca.salas.map(s => [s, 1]), ca.y0, ca.y1);
    const naSala = (z, x, y) => { const s = (P.salas[z] || []).find(r => y > r.y0 + 1.1 - .2 * solto && y < r.y1 - 1.1 + .2 * solto); return s && ABERTA.has(s.id) && h.folga(Math.abs(x) + mx, y, FUNDO[z]) > .42 && h.folga(Math.abs(x) + mx, y + .7, FUNDO[z]) > .4; };
    const mx = h.porte ? .55 : .42, px = h.porte ? 1.2 : .72, livre = (x, y, z) => P.escadas.every(e => e.de < z - 1 || e.para > z || Math.abs(e.y - y) > 2.6 - .5 * solto || (Math.abs(e.y - y) > (solto ? -1 : 1.7) && e.x * x < 0));
    const noConves = y => { const [a, b] = areaLivre(h, ca); return y > a + .8 && y < b - .8; };
    const acha = (de, para, ok) => { const op = []; for (let y = -h.C / 2 + 1; y < h.C / 2 - 1; y += .25) for (const x of [px, -px]) if (ok(x, y) && livre(x, y, de)) op.push([x, y]); if (!op.length) return false; const [x, y] = S.um(op); P.escadas.push({ de, para, x, y }); return true; };
    // de cima para baixo; no galeão e nos navios grandes há dois caminhos para cada andar
    for (let i = 0; i < (h.porte === 2 ? 2 : 1); i++) acha(0, -1, (x, y) => noConves(y) && naSala(-1, x, y) && P.escadas.every(e => Math.abs(e.y - y) > h.C * .2));
    if (P.salas[-2]) for (let i = 0; i < (h.porte === 2 ? 2 : 1); i++) acha(-1, -2, (x, y) => naSala(-1, x, y) && naSala(-2, x, y) && P.escadas.filter(e => e.de === -1).every(e => Math.abs(e.y - y) > h.C * .2));
    if (ca) { const w = ca.popa ? h.meia(ca.y1 - 1.4) : ca.hw, s = S.um([1, -1]); P.escadas.push({ de: 1, para: 0, x: s * (w - 1.05), y: ca.y1 - 1.25 }); }
    return P;
  }
  // trecho do convés aberto, sem castelos nem casa, onde ficam escotilha, escada e carga
  function areaLivre(h, ca) { const pr = h.C / 2 - 2.9 * h.e; if (!h.porte) return [h.cen === 'dnd' ? -h.C / 2 + 1 : -h.C / 2 + 4.1, pr]; if (h.cen === 'dnd') return [-h.C / 2 + (h.porte === 2 ? 4.2 : 3.3) * h.e, pr]; return [ca.y1 + .3, pr]; }

  // ---------------------------------------------------------------- por dentro
  function escadas(T, P) {
    for (const e of P.escadas) { if (e.de !== T.z && e.para !== T.z) continue; const desce = e.de === T.z, s = e.x < 0 ? -1 : 1; T.reserva(e.x, e.y, T.h.porte ? .62 : .5, .85); T.reserva(e.x - s * .5, e.y, .4, .5); if (desce) T.junto('alcapao', e.x, e.y, 0, { e: T.h.porte ? 1 : .82 }); else { const f = T.pri('escadaNavio', 'escada'), q = T.ob.fam(f); if (q) T.junto(q, e.x, e.y, 0, { e: Math.min(T.h.porte ? 1 : .85, 1.7 / q.ly) }); }
      const id = n => `${P.id}.${e.de}${e.para}${Math.round(e.y * 4)}${n}`, w = T.h.fora(e.x, e.y); T.m.portais.push(M.limpaPortal({ id: id(desce ? 'a' : 'b'), par: id(desce ? 'b' : 'a'), k: 'escada', n: (desce ? 'Desce: ' : 'Sobe: ') + P.nomes[desce ? e.para : e.de], x: w[0], y: w[1], t: 1, g: 0, la: { d: '', z: desce ? e.para : e.de } })); }
  }
  function interior(T, P) {
    const { h, k, z, m, S } = T, C = h.C * k / 2, salas = P.salas[z]; m.masc = new Uint8Array(m.l * m.a * 2);
    T.ob.campo((X, Y, i) => { const p = h.dentro(X, Y), d = h.folga(p[0], p[1], k); m.masc[i * 2] = lim(.5 + (d + .42) * 3, 0, 1) * 255; m.masc[i * 2 + 1] = 255; if (d > -.5) m.chaoB[i * 4 + 1] = 255; else m.chaoA[i * 4 + 3] = 255; }); T.tabuado();
    const tr = h.trechos(k); // canhoneiras: vãos alternados no trecho reto da sala dos canhões
    for (const s of salas) { s.vaos = []; if (s.id === 'canhoes') for (const l of [1, -1]) { let y = 99; for (const t of tr) if (t.x * l > 0 && Math.abs(t.ny) < .2 && t.y > s.y0 + .7 && t.y < s.y1 - .7 && Math.abs(t.y - y) > 1.6 && P.escadas.every(e => e.x * l < 0 || Math.abs(e.y - t.y) > 1.4)) { y = t.y; t.vao = true; s.vaos.push({ s: l, x: t.x, y: t.y }); } } }
    for (const t of tr) { if (t.popa && h.porte && z === -1 && t.l > .7 && salas[0].id === 'capitao') t.vao = true; T.muro(...t.a, ...t.b, t.vao ? 2 : 0); if (!t.vao) T.junto('cavername', t.x, t.y, Math.atan2(-t.nx, t.ny), { e: Math.max(1, t.l) }); }
    escadas(T, P); T.reserva(0, 0, h.porte ? .44 : .28, C); const w = y => Math.max(.2, h.meia(y, k) - .40), wy = y => Math.max(0, h.meia(y, k));
    salas.forEach((s, i) => {
      if (i) T.antepara(s.y0, -wy(s.y0), wy(s.y0)); const y1 = i === salas.length - 1 ? Math.min(s.y1, C - .3) : s.y1, partes = s.id === 'cabine' || s.id === 'celas';
      if (!partes) { const R = Comodo(T, s.y0, y1, y => -w(y), w, { vaos: s.vaos }); (SALAS[s.id] || SALAS.deposito)(T, R); R.luz(); return; }
      // cabines e celas: corredor no meio e portas dos dois lados
      const n = Math.max(1, Math.floor((y1 - s.y0) / 2.25)), l = (y1 - s.y0) / n, cx = .72; for (const q of [1, -1]) for (let j = 0; j < n; j++) {
        const a = s.y0 + l * j, b = a + l, my = a + .72; if (j) T.painel(q * cx, a, q * wy(a), a);
        if (s.id === 'celas') { T.muro(q * cx, a, q * cx, my - .5); T.muro(q * cx, my + .5, q * cx, b); for (const [u, v] of [[a, my - .5], [my + .5, b]]) { const d = v - u, c = Math.max(1, Math.round(d)); for (let g = 0; g < c; g++) T.junto('grade', q * cx, u + d * (g + .5) / c, PI / 2, { e: d / c }); } } else { T.painel(q * cx, a, q * cx, my - .5); T.painel(q * cx, my + .5, q * cx, b); }
        T.muro(q * cx, my - .5, q * cx, my + .5, 1); T.reserva(q * (cx + .3), my, .45, .42);
        const R = Comodo(T, a, b, q > 0 ? () => cx + .12 : y => -w(y), q > 0 ? w : () => -cx - .12, { s: q }); SALAS[s.id === 'celas' ? 'cela' : 'cabine'](T, R);
      }
    });
  }

  // ---------------------------------------------------------------- por fora
  const barreira = (T, x0, y0, x1, y1, a) => { const l = Math.hypot(x1 - x0, y1 - y0), n = Math.max(1, Math.round(l)); for (let i = 0; i < n; i++) T.junto('amurada', x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (i + .5) / n, a, { e: l / n }); };
  // a casa do convés: paredes, janelas e salas, vistas sem o teto
  function superestrutura(T, P) {
    const { h } = T, ca = P.casa, w = y => ca.popa ? h.meia(y) : ca.hw, sl = P.salas.casa; T.reserva(0, (ca.y0 + ca.y1) / 2, .44, (ca.y1 - ca.y0) / 2 + (ca.popa ? 0 : .7));
    if (ca.popa) { for (const t of h.trechos(1)) if (t.y < ca.y1 - .1) { const v = t.popa && t.l > .7; T.muro(...t.a, ...t.b, v ? 2 : 0); if (!v) T.junto('cavername', t.x, t.y, Math.atan2(-t.nx, t.ny), { e: Math.max(1, t.l) }); } }
    else for (const s of [1, -1]) { const n = Math.round(ca.y1 - ca.y0), l = (ca.y1 - ca.y0) / n; for (let i = 0; i < n; i++) T.muro(s * ca.hw, ca.y0 + l * i, s * ca.hw, ca.y0 + l * (i + 1), i % 2 ? 2 : 0); T.reserva(s * ca.hw, (ca.y0 + ca.y1) / 2, .15, (ca.y1 - ca.y0) / 2); T.antepara(ca.y0, 0, 0, []); }
    if (!ca.popa) T.antepara(ca.y0, -ca.hw, ca.hw); T.antepara(ca.y1, -w(ca.y1), w(ca.y1)); escadasDe(T, P);
    sl.forEach((s, i) => { if (i) T.antepara(s.y0, -w(s.y0), w(s.y0)); const b = y => w(y) - (ca.popa ? .4 : .2), R = Comodo(T, s.y0, s.y1, y => -b(y), b, { vaos: [] }); SALAS[s.id](T, R); if (!ca.popa) R.luz(); });
  }
  const escadasDe = (T, P) => { if (!T.feitas) { T.feitas = true; escadas(T, P); } };
  function borda(T, P, prancha) {
    const { h } = T, ca = P.casa; const mira = prancha ? prancha.s : 0, canh = P.canhoes || [], tr = h.trechos(1), eb = Math.max(.94, ...tr.map(t => t.l)); for (const t of tr) { if (ca && ca.popa && t.y < ca.y1 - .1) continue; if (mira && t.x * mira > 0 && !t.popa && Math.abs(t.y - prancha.y) < .05) continue; const pt = canh.some(c => c.s * t.x > 0 && Math.abs(c.y - t.y) < .5) && !t.popa; T.junto(pt ? 'amuradaCanhao' : 'amurada', t.x, t.y, Math.atan2(-t.nx, t.ny), { e: eb }); }
  }
  const CONVES = {
    dnd(T, P) {
      const { h, S } = T, { e, C, B, porte } = h, aberta = P.aberta, popa = -C / 2; if (!porte) { T.junto('velaLatina', 0, .55, 0, { e: .95 }); T.bota('timao', 0, popa + 1.1, PI, { e: .75 }); T.bota('barco', 9e9, 0); for (const [f, x, y] of [['cordas', .8, 2.4], ['barril', -.95, -1.9], ['caixote', .95, -2.2], ['ancora', -.55, 2.9]]) T.bota(f, x, y, S.sino(), { e: .8 }); return; }
      const yp = popa + (porte === 2 ? 4.2 : 3.3) * e, yf = C / 2 - 2.9 * e, sobe = (y, a, xs) => { const w = h.meia(y) - .15; let u = -w; for (const x of xs) { barreira(T, u, y, x - .45, y, a); u = x + .45; T.junto('escadaNavio', x, y + Math.cos(a) * .55, a, { e: .78 }); T.reserva(x, y + Math.cos(a) * .7, .5, 1); } barreira(T, u, y, w, y, a); T.reserva(0, y, w, .2); };
      sobe(yp, 0, [-B * .62, B * .62]); sobe(yf, PI, porte === 2 ? [-B * .5, B * .5] : [0]);
      T.junto('gurupes', 0, C / 2 - .2 * e, 0, { e: e * .72 }); const vela = aberta ? 'velaAberta' : 'mastro', em = B / 2.3, ms = porte === 2 ? [[yf - 1.4, 1.02], [yp + 1.9, 1.1]] : [[yf - 1.1, .85], [yp + 1.5, 1]];
      for (const [y, f] of ms) { T.junto(vela, 0, y, 0, { e: em * f }); T.reserva(0, y, .5, .5); for (const s of [1, -1]) { const q = T.ob.fam('enxarcia'); if (q) { const ee = Math.min(1.25, B / 3.1), x = h.meia(y - .5) - 1.12 * ee; T.junto(q, s * x, y - .7, -s * PI / 2, { e: ee }); T.reserva(s * (h.meia(y) - .5), y - .7, .5, .9 * ee); } } }
      if (porte === 1) T.junto('velaLatina', 0, popa + 2.5, 0, { e: .95 }); T.bota('timao', porte === 2 ? 0 : 1.0, porte === 2 ? yp - 1.1 : yp - 1.2, PI, { e: porte === 2 ? 1.1 : .95 }); if (porte === 1) for (const x of [-1.1, 0, 1.1]) T.junto('lanternaPopa', x, popa - .1, PI, { e: 1 });
      const ym = (yp + yf) / 2, es = T.tenta('escotilha', [0, .6, -.6, 1.2, -1.2, 1.8, -1.8].map(u => [0, ym + u]), PI / 2, { e: porte === 2 ? 1 : .8 }); T.bota('cabrestante', 0, yf + 1.3, 0, { e: porte === 2 ? 1 : .85 }); for (const s of [1, -1]) T.bota('ancora', s * h.meia(yf + 1.6) * .62, yf + 1.7, s * .4, { e: .95 });
      for (const c of P.canhoes) T.bota('canhao', c.s * (h.meia(c.y) - 1.02), c.y, -c.s * PI / 2, { margem: -.2, e: .95 }); if (porte === 2) { const s = S.um([1, -1]), v = [0, .8, -.8, 1.6, -1.6]; T.tenta('barco', [...v.map(u => [s * 1.65, ym + u]), ...v.map(u => [-s * 1.65, ym + u])], 0, { e: .9 }); if (es) T.pilha(['caixote', 'barril'], -s * 1.6, es[1] - .4, 5); } solta(T, P, ['barril', 'caixote', 'cordas', 'balas', 'bau', 'cordas'], porte === 2 ? 14 : 8);
    },
    cthulhu(T, P) {
      const { h, S } = T, { C, porte } = h, ca = P.casa; if (!porte) { T.bota('cabine', 0, -C / 2 + 2.45, 0, { e: .92 }); T.bota('canhao', 0, C / 2 - 2.3, 0, { e: .85, margem: -.1 }); T.bota('redes', .55, 1.3, .1, { e: .75 }); solta(T, P, ['caixote', 'barril', 'cordas'], 4); return; }
      const pr = C / 2 - 2.9 * h.e, y = (ca.y1 + pr) / 2; const v = [0, .7, -.7, 1.4, -1.4, 2.1, 2.8], es = T.tenta('escotilha', v.map(u => [0, y - (porte === 2 ? 1.6 : .2) + u]), PI / 2, { e: porte === 2 ? 1.15 : .8 }); if (porte === 2) { T.tenta('escotilha', v.map(u => [0, y + 1.6 + u]), PI / 2, { e: 1 }); for (const s of [1, -1]) T.pilha(['caixote', 'barril', 'caixote'], s * 2, y + S.sino(), S.int(3, 7)); } T.bota('mastro', 0, pr - .4, 0, { e: porte === 2 ? 1.25 : .95, livre: true }); T.bota('cabrestante', 0, pr + 1.5, 0, { e: .9 }); for (const s of [1, -1]) { T.bota('ancora', s * h.meia(pr + 2) * .55, pr + 2.4, s * .3, { e: .9 }); T.bota('ventilador', s * (h.B * .55), ca.y1 + .8, S.sino()); }
      const ps = -C / 2; const yc = ca.y0 - (porte === 2 ? 2.1 : 1.6); T.junto('chamineNavio', 0, yc, 0, { e: porte === 2 ? 1.15 : .85 }); T.reserva(0, yc, 1, 1.1); if (porte === 2) { T.bota('escotilha', 0, ca.y0 - 4.2, PI / 2, { e: .8 }); for (const s of [1, -1]) T.bota('bote', s * (h.B - 1.35), ca.y0 - 2.2, 0, { e: .95 }); } T.bota('lanternaPopa', 0, ps + .45, PI, { margem: -.2 }); solta(T, P, ['caixote', 'barril', 'cordas', 'ventilador', 'redes'], porte === 2 ? 13 : 7);
    },
    cyberpunk(T, P) {
      const { h, S } = T, { C, porte } = h, ca = P.casa, pr = C / 2 - 2.9 * h.e; if (!porte) { T.bota('cabine', 0, -C / 2 + 2.3, 0, { e: .95 }); T.bota('canhao', 0, C / 2 - 2.4, 0, { e: .85 }); solta(T, P, ['caixote', 'cordas', 'drone'], 4); return; }
      T.bota('canhao', 0, pr + (porte === 2 ? 1.6 : .9), 0, { e: porte === 2 ? 1.25 : 1 }); for (const s of [1, -1]) T.bota('cabrestante', s * h.meia(pr) * .55, pr - .3, 0, { e: .75 }); if (porte === 2) { T.junto('chamineNavio', 0, ca.y0 - 1.6, 0, { e: 1 }); T.reserva(0, ca.y0 - 1.6, .8, 1); } T.junto('letreiro', 0, ca.y1 + .28, 0, { e: 1.2 });
      if (S.chance(.55)) { const y = porte === 2 ? pr - 2.6 : (ca.y1 + pr) / 2; T.junto('pouso', 0, y, 0, { e: porte === 2 ? 1.25 : 1 }); T.reserva(0, y, 1.7, 1.7); T.poe('drone', 0, y, S() * 6, { livre: true, e: 1.3 }); } conteineres(T, P, ca.y1 + .9, pr - .4); for (let i = 0; i < 3 * porte; i++) T.pilha(['caixote'], S.um([1, -1]) * S.entre(.8, h.B - 1.8), S.entre(ca.y1 + 1, pr), S.int(2, 5)); solta(T, P, ['caixote', 'cordas', 'barreira', 'pneus', 'poste'], porte === 2 ? 12 : 7);
    },
    moderno(T, P) {
      const { h, S } = T, { C, porte } = h, ca = P.casa, pr = C / 2 - 2.9 * h.e; if (!porte) { T.junto('velaLatina', 0, .55, 0, { e: 1 }); T.bota('timao', 0, -C / 2 + 1.5, 0, { e: .8 }); solta(T, P, ['cordas', 'espreguicadeira'], 3); return; }
      if (porte === 1) { T.bota('jacuzzi', 0, pr + .35, PI, { e: .9 }); for (const s of [1, -1]) for (let i = 0; i < 3; i++) T.bota('espreguicadeira', s * (.65 + .8 * (i % 2)), -C / 2 + 1.4 + 1.95 * (i >> 1), PI, { e: .92 }); T.bota('sofa', 0, ca.y1 + 1.1, 0, { e: .9 }); T.bota('mesa_redonda', 0, ca.y0 - .95, 0, { e: .8 }); solta(T, P, ['cordas', 'planta', 'planta'], 4); return; }
      T.junto('chamineNavio', 0, ca.y0 - 1.6, 0, { e: 1 }); T.reserva(0, ca.y0 - 1.6, .8, 1); T.bota('cabrestante', 0, pr + 1.4, 0); for (const s of [1, -1]) T.bota('ancora', s * h.meia(pr + 2) * .55, pr + 2.6, s * .3, { e: .9 }); conteineres(T, P, ca.y1 + .7, pr + .4); solta(T, P, ['cordas', 'cordas', 'gerador', 'lixeira'], 8);
    }
  };
  function conteineres(T, P, a, b) { const { h, S } = T, q = T.ob.fam('conteiner'); if (!q) return; const mv = T.mv, c = Math.max(1, Math.floor((h.B * 2 - 2.2) / 1.95)); for (let y = a + 2.05; y < b - 1.4; y += 4.5) for (let i = 0; i < c; i++) if (S.chance(.5 + .6 * mv)) { const x = (i - (c - 1) / 2) * 1.95; T.tenta('conteiner', [0, -.5, .5, 1, -1].map(u => [x, y + u]), S.chance(.5) ? PI : 0, { margem: .75 }); } }
  // tralha espalhada, sempre encostada na borda e fora do caminho
  function solta(T, P, l, n) { const { h, S } = T; n = Math.round(n * (.4 + T.mv)); for (let i = 0; i < n * 8 && n > 0; i++) { const y = S.entre(-h.C / 2 + .7, h.C / 2 - 1.8), s = S.um([1, -1]), w = h.meia(y); if (P.casa && y > P.casa.y0 - .3 && y < P.casa.y1 + .6) continue; if (T.bota(T.um(l), s * (w - S.entre(.75, 1.05)), y, S() * 6.283, { e: S.entre(.72, .92), folga: .12 })) n--; } }
  // o andar de cima: só a coberta da casa, com amurada em volta
  function deCima(T, P) {
    const { h, m, S } = T, ca = P.casa, y0 = ca.y0, y1 = ca.y1, l = y1 - y0, my = (y0 + y1) / 2; m.masc = new Uint8Array(m.l * m.a * 2); const d = (x, y) => Math.min(ca.popa ? h.folga(x, y) : ca.hw - Math.abs(x), y - y0, y1 - y);
    T.ob.campo((X, Y, i) => { const p = h.dentro(X, Y), v = d(...p); m.masc[i * 2] = lim(.5 + (v + .22) * 4, 0, 1) * 255; m.chaoB[i * 4 + 1] = 255; m.altura[i] = v > -.08 ? .5 : 0; });
    if (ca.popa) { T.junto('convesPopa', 0, y0 + 1.5 * h.e, 0, { e: h.e }); for (const t of h.trechos(1)) if (t.y < y1 - .1) T.junto('amurada', t.x, t.y, Math.atan2(-t.nx, t.ny), { e: Math.max(.92, t.l) }); const w = h.meia(y1); barreira(T, -w, y1, w, y1, 0); }
    else { const e = ca.hw / 2, n = Math.ceil(l / (2 * e) - .01); for (let i = 0; i < n; i++) T.junto('convesMeio', 0, i === n - 1 ? y1 - e : y0 + e + 2 * e * i, 0, { e }); barreira(T, -ca.hw, y1, ca.hw, y1, 0); barreira(T, -ca.hw, y0, ca.hw, y0, PI); for (const s of [1, -1]) barreira(T, s * ca.hw, y0, s * ca.hw, y1, -s * PI / 2); }
    escadasDe(T, P); const w = ca.popa ? h.meia(my) : ca.hw, b = (f, x, y, a, op) => { const q = T.ob.fam(f); if (!q) return null; const c = Math.abs(Math.cos(a || 0)), s = Math.abs(Math.sin(a || 0)), e = (op && op.e) || 1, rx = (q.lx * c + q.ly * s) * e * .47, ry = (q.lx * s + q.ly * c) * e * .47; if (d(Math.abs(x) + rx, y + ry) < .12 || d(Math.abs(x) + rx, y - ry) < .12) return null; return T.poe(q, x, y, a, op); };
    if (h.cen === 'dnd') { b('timao', 0, y1 - 1.3, PI, { e: 1.1 }); T.junto('velaLatina', 0, my - .4, 0, { e: 1.25 }); T.reserva(0, my, .4, .4); for (const s of [1, -1]) { b('canhao', s * (w - 1.1), my - .6, -s * PI / 2, { e: .9 }); b('bau', s * 1.4, y0 + .9, 0); b('cordas', s * (w - .9), y0 + 1.2, 0); } for (const x of [-1.8, 0, 1.8]) T.junto('lanternaPopa', x, y0 - .1, PI, { e: 1.25 }); return; }
    b('timao', 0, y1 - (ca.hw > 2.5 ? 1.3 : 1.2), h.cen === 'cthulhu' ? PI : 0, { e: ca.hw > 2.5 ? 1.1 : .95 }); const f = h.cen === 'cthulhu' ? ['bote', 'bote'] : h.cen === 'cyberpunk' ? ['canhao', 'antena'] : h.porte === 2 ? ['bote', 'gerador'] : ['sofa', 'espreguicadeira'];
    if (h.cen !== 'cthulhu') T.junto('mastro', 0, my, 0, { e: 1 }); T.reserva(0, my, .7, .3); for (const s of [1, -1]) for (const g of f) { const q = T.ob.fam(g); if (q) b(g, s * (ca.hw - .25 - q.lx / 2), y0 + .3 + q.ly / 2 + (g === f[1] && f[0] !== f[1] ? q.ly * .2 + 1.8 : 0), 0, { e: .95 }); } for (let i = 0; i < 6; i++) b(T.um('caixote', 'cordas', 'planta', 'cadeira', 'ventilador'), S.entre(-ca.hw, ca.hw) * .8, S.entre(y0 + .6, y1 - .6), S() * 6, { e: .8 });
  }

  // ---------------------------------------------------------------- no mundo aberto: a receita do navio leva o plano pronto, e cada andar nasce dela quando alguém desce
  // o quadro tem lados pares, para o meio do navio cair em quadrado inteiro mesmo girado
  function receita(h, P, m, mv) {
    const salas = {}, nomes = {}; for (const z in P.salas) salas[z] = P.salas[z].map(({ id, y0, y1 }) => ({ id, y0, y1 })); for (const z of [0, 1, -1, -2]) if (!z || (z > 0 ? P.casa : P.salas[z])) nomes[z] = P.nomes[z];
    return { id: P.id, f: 'navio', s: m.semente, cen: h.cen, x: h.x, y: h.y, g: h.g, l: 2 * Math.ceil(h.B + 2), a: 2 * Math.ceil(h.C / 2 + 2), b: 0, op: { porte: h.porte, mv, salas, escadas: P.escadas, casa: P.casa }, nomes, ja: [0] };
  }
  (M.PREDIOS = M.PREDIOS || {}).navio = {
    faz(p, z, pac) {
      const { porte, mv, salas, escadas, casa } = p.op, h = Object.assign(Casco(p.cen, lim(porte | 0, 0, 2)), { x: p.l / 2, y: p.a / 2 }), m = M.novoMapa({ cenario: p.cen, tipo: 'navio', semente: p.s, larg: p.l, alt: p.a, z }), T = Andar(M.Obra(m, pac), h, z, FUNDO[Math.min(0, z)]); T.mv = mv; if (z < 0) m.luz = luzDe(z);
      (z > 0 ? deCima : interior)(T, { id: p.id, nomes: p.nomes, salas: Object.fromEntries(Object.entries(salas).map(([k, l]) => [k, l.map(s => ({ ...s }))])), escadas, casa });
      // no mundo não há recorte acima do chão: fora da coberta não se pinta nada, e o convés aparece embaixo
      if (z > 0) { for (let i = 0; i < m.l * m.a; i++) m.chaoB[i * 4 + 1] = m.masc[i * 2]; m.masc = null; } return m;
    }
  };
  const luzDe = z => ({ hora: z === -1 ? 18.4 : 19.3, nevoa: 0 });

  // ---------------------------------------------------------------- mar, cais e o conjunto
  const CAIS = { dnd: ['pedra', ['caixote', 'barril', 'caixote', 'carroca', 'bau'], 'armazem', 'lampiao'], cthulhu: ['pedra', ['caixote', 'barril', 'redes', 'caixote', 'ancora'], 'galpao', 'poste'], cyberpunk: ['pedra', ['conteiner', 'caixote', 'sucata', 'van', 'pneus'], 'barraco', 'poste'], moderno: ['pedra', ['conteiner', 'caminhao', 'carro', 'lixeira', 'banco'], 'loja', 'poste'] };
  K.navio = function (o, aj) {
    const { S, N, L, A, m } = o, cen = m.cenario, reg = !!o.area, mv = aj.movel; let quer = aj.porte < .34 ? 0 : aj.porte < .72 ? 1 : 2, h = null;
    // cabe? o casco, a proa com o gurupés e um dedo de água em volta
    const cabe = (h, mg, ve) => { const pr = [...h.trechos(1, 1.5).map(t => [t.x + t.nx * mg, t.y + t.ny * mg]), [0, h.C / 2 + (cen === 'dnd' ? 1.35 * h.e : .8)], [h.B * 1.12, 0], [-h.B * 1.12, 0]]; return pr.every(p => { const q = h.fora(...p); return q[0] > .3 && q[1] > .3 && q[0] < L - .3 && q[1] < A - .3 && (!reg || o.area(...q) > .3 && o.velho(...q) > ve); }); };
    const cais = !reg && S() < aj.cais, sg = S.um([1, -1]), sc = S.um([1, -1]);
    for (let p = quer; p >= 0 && !h; p--) { const t = Casco(cen, p); if (!reg) { const dp = L >= A; t.g = sg * PI / 2 + (dp ? 0 : PI / 2); const s = (dp ? L : A), b = dp ? A : L, des = cais ? Math.min(b * .10, Math.max(0, b / 2 - t.B - 1.6)) * sc : S.sino() * Math.max(0, b / 2 - t.B - 3) * .5, ao = S.sino() * Math.max(0, s / 2 - t.C / 2 - 3.2) * .6 - (cen === 'dnd' ? sg * .4 * t.e * -1 : 0) * 0; [t.x, t.y] = dp ? [L / 2 + ao, A / 2 + des] : [L / 2 + des, A / 2 + ao]; if (cabe(t, .8)) h = t; else { t.x = L / 2; t.y = A / 2; if (cabe(t, .5)) h = t; } continue; }
      const op = []; for (let y = 1; y < A; y += 1) for (let x = 1; x < L; x += 1) { const d = o.area(x, y); if (d > t.B + .6) op.push([x, y, d]); } op.sort((a, b) => b[2] - a[2]); for (const ve of [4.5, 3, 2.2]) for (const [x, y] of op.slice(0, 260)) { for (const g of [PI / 2, 0, -PI / 2, PI]) { t.x = x; t.y = y; t.g = g; if (!h && cabe(t, .7, ve)) h = Object.assign(Casco(cen, p), { x, y, g }); } if (h) break; } }
    // ---------- água funda por toda parte; perto de terra vizinha ela nasce rasa, perto de água ela segue
    const mar = reg && (o.pontas || []).some(p => p.tipo === 'mar'), dp = h && Math.abs(Math.sin(h.g)) > .5, bx = h && cais ? (dp ? h.y : h.x) + sc * (h.B + 1.25) : 0, noCais = (x, y) => cais && h ? ((dp ? y : x) - bx) * sc : -9;
    o.campo((x, y, k) => { const c = noCais(x, y); if (c > 0) { m.altura[k] = .5; o.cobre(k, 'pedra', 1); return; } const fundo = lim(.93 + N.fbm(x * .12, y * .12, 3) * .16, .86, 1), segue = reg ? fundo * sua(.5, .85, o.banho(x, y)) : 0, v = reg && !mar ? Math.max(lim(.15 + (o.velho(x, y) - .5 + N.fbm(x * .3, y * .3, 3)) * .32, 0, 1), segue) : fundo; m.chaoB[k * 4 + 3] = v * 255; if (v < .6) o.cobre(k, 'areia', 1 - v, false); });
    if (!h) { o.poe('barco', ...(o.meio || [L / 2, A / 2]), S() * 6.283); return; }
    const P = planeja(h, S), nm = NOME[cen]; P.id = 'nv' + (m.semNum >>> 0).toString(36); P.nomes = { 0: nm[0], '-1': nm[1], '-2': nm[2], 1: nm[3] }; if (!h.porte && cen === 'cthulhu') P.nomes[-1] = 'Porão'; P.aberta = !cais && S.chance(.75); const pr = cais ? { s: 0, y: 0 } : null;
    const [a0, a1] = areaLivre(h, P.casa); P.canhoes = []; if (cen === 'dnd' && h.porte) for (const t of h.trechos(1)) { const s = Math.sign(t.x); if (t.y > a0 + .6 && t.y < a1 - .6 && Math.abs(t.ny) < .2 && P.canhoes.every(c => c.s !== s || Math.abs(c.y - t.y) > 1.7) && P.escadas.every(e => e.de || e.x * s < 0 || Math.abs(e.y - t.y) > 1.5)) P.canhoes.push({ s, y: t.y }); }
    if (cais) { const v = h.dentro(...(dp ? [h.x, h.y + sc] : [h.x + sc, h.y])); pr.s = Math.sign(v[0]); const op = []; for (const { x, y } of h.trechos(1)) if (x * pr.s > 0 && y > a0 + .5 && y < a1 && h.meia(y) > h.B * .97 && P.escadas.every(e => e.de || e.x * pr.s < 0 || Math.abs(e.y - y) > 1.6)) op.push(y); if (!op.length) op.push(...h.trechos(1).filter(t => t.x * pr.s > 0).map(t => t.y).sort((a, b) => Math.abs(a - (a0 + a1) / 2) - Math.abs(b - (a0 + a1) / 2)).slice(0, 1)); pr.y = S.um(op); P.canhoes = P.canhoes.filter(c => c.s !== pr.s || Math.abs(c.y - pr.y) > 1.3); }
    P.prancha = pr;
    // ---------- convés
    const yp = -h.C / 2 + (h.porte === 2 ? 4.2 : 3.3) * h.e, yf = h.C / 2 - 2.9 * h.e, alto = cen === 'dnd' && h.porte ? y => y < yp ? .42 : y > yf ? .34 : 0 : () => 0;
    o.campo((X, Y, k) => { const p = h.dentro(X, Y); if (Math.abs(p[0]) > h.B + 1 || Math.abs(p[1]) > h.C / 2 + 1) return; const d = h.folga(p[0], p[1]); if (d < -.1) return; for (let c = 0; c < 4; c++) { m.chaoA[k * 4 + c] = 0; m.chaoB[k * 4 + c] = 0; } m.chaoB[k * 4 + 1] = 255; m.altura[k] = h.alt + alto(p[1]); });
    const andar = (z, ob, mm) => { const T = Andar(ob, h, z, FUNDO[Math.min(0, z)]); T.mv = mv; return T; }, T = andar(0, o); T.tabuado(); if (pr) { T.junto('prancha', pr.s * (h.B + .75), pr.y, PI / 2, { e: 1 }); T.reserva(pr.s * (h.B - .6), pr.y, .8, .7); }
    borda(T, P, pr); escadasDe(T, P); if (P.casa) superestrutura(T, P); CONVES[cen](T, P);
    // ---------- em volta
    if (cais) { const [, l, casa, luz] = CAIS[cen], W = dp ? L : A, F = dp ? A : L, fundo = sc > 0 ? F - bx : bx, p = (u, v) => dp ? [u, bx + sc * v] : [bx + sc * v, u], ga = dp ? (sc > 0 ? PI : 0) : (sc > 0 ? PI / 2 : -PI / 2), up = h.fora(pr.s * h.B, pr.y)[dp ? 0 : 1]; o.reserva(...p(up, 2), dp ? 1.1 : 2.2, dp ? 2.2 : 1.1); const q = o.fam(casa); if (q && fundo > q.ly + 2.2) for (let u = q.lx / 2 + S.entre(.5, 3); u < W - q.lx / 2; u += q.lx + S.entre(1, 4)) o.poe(casa, ...p(u, fundo - q.ly / 2 - .2), ga, {}); for (let u = 2; u < W; u += 5.5) o.poe(luz, ...p(u, .7), ga, {}); if (o.tem('guindaste') && fundo > 5) o.poe('guindaste', ...p(lim(up + S.um([1, -1]) * 5, 3, W - 3), 1.9), ga + PI, {}); for (let i = 0; i < W * fundo * .03 * (.5 + mv); i++) { const u = S.entre(1.5, W - 1.5), f = S.um(l), z = o.fam(f); if (!z) continue; const gr = z.lx < 1.3 && z.ly < 1.3, n = gr ? S.int(3, 7) : 1, a = ga + (gr ? 0 : S.chance(.5) ? 0 : PI / 2) + S.sino() * .08, r = gr ? 1.2 : Math.max(z.lx, z.ly) / 2 + .1; if (fundo - r < r + .9) continue; const v = S.entre(r + .8, fundo - r); for (let k = 0; k < n; k++) o.poe(k % 4 === 3 ? S.um(l.filter(q => { const w = o.fam(q); return w && w.lx < 1.3 && w.ly < 1.3; }).concat(f)) : f, ...p(u + (k % 3) * z.lx * 1.02 * (gr ? 1 : 0), v + (k / 3 | 0) * z.ly * 1.02), a, { folga: gr ? -.02 : .15 }); } }
    const longe = (x, y, r) => { const p = h.dentro(x, y); return h.folga(...p) < -r && noCais(x, y) < -r * .7 && (!reg || o.velho(x, y) > 3 && o.area(x, y) > 2); }; const so = (f, r, op) => { for (let i = 0; i < 40; i++) { const x = S.entre(2, L - 2), y = S.entre(2, A - 2); if (longe(x, y, r)) { o.poe(f, x, y, S() * 6.283, op); return; } } };
    if (S.chance(.5)) so('barco', 3.2, {}); if (cen === 'cthulhu' && S.chance(.55)) for (let i = S.int(2, 5); i > 0; i--) so('tentaculo', 2.2, { e: S.entre(.9, 1.5) });
    // ---------- os outros andares, alinhados por baixo e por cima do mesmo ponto
    const cj = m.cj = { id: 'c' + P.id, nome: S.um(BATISMO[cen]), andares: { 0: m }, predios: [], nau: receita(h, P, m, mv) }; m.z = 0; m.andar = nm[0]; if (!reg && !m.nome) m.nome = h.nome + ' ' + cj.nome; m.navio = { x: h.x, y: h.y, g: h.g, porte: h.porte };
    for (const z of [1, -1, -2]) { if (z > 0 ? !P.casa : !P.salas[z]) continue; const n = M.novoMapa({ cenario: cen, tipo: 'navio', semente: m.semente, larg: L, alt: A, ajustes: m.ajustes, z, andar: P.nomes[z], cj }); n.nome = m.nome; const ob = M.Obra(n, o.pac); if (z < 0) n.luz = luzDe(z); const t = andar(z, ob); (z > 0 ? deCima : interior)(t, P); cj.andares[z] = n; }
  };

  // ---------------------------------------------------------------- Expandir: os andares do lugar novo entram no conjunto do mapa que cresceu
  M.juntaAndares = function (m, T, x0, y0, mundo) {
    if (!T.cj) return; if (mundo) { T.predios = [T.cj.nau]; return; } let suf = ''; const ja = new Set(); for (const q of m.cj ? Object.values(m.cj.andares) : [m]) for (const p of q.portais) ja.add(p.id); for (let i = 2; T.portais.some(p => ja.has(p.id + suf)); i++) suf = '-' + i;
    const leva = l => l.map(p => ({ ...p, id: p.id + suf, par: p.par && p.par + suf, x: p.x + x0, y: p.y + y0, la: p.la && { ...p.la, z: p.la.z + m.z } })), cj = { ...(m.cj || { id: T.cj.id, nome: '' }), andares: {} }; m.portais.push(...leva(T.portais));
    if (m.cj) for (const z in m.cj.andares) if (+z !== m.z) cj.andares[z] = { ...m.cj.andares[z], cj }; cj.andares[m.z] = m; m.cj = cj; if (!m.andar) m.andar = T.andar;
    for (const z of Object.keys(T.cj.andares).map(Number)) { if (!z) continue; const Z = z + m.z, t = T.cj.andares[z], ox = m.ox + x0, oy = m.oy + y0; let n = cj.andares[Z];
      if (!n) { cj.andares[Z] = Object.assign({ ...t }, { ox, oy, z: Z, cj, portais: leva(t.portais).map(p => ({ ...p, x: p.x - x0, y: p.y - y0 })) }); continue; }
      const e = Math.max(0, n.ox - ox), c = Math.max(0, n.oy - oy); n = M.cresce(n, e, c, Math.max(0, ox + t.larg - n.ox - n.larg), Math.max(0, oy + t.alt - n.oy - n.alt)); const dx = ox - n.ox, dy = oy - n.oy;
      for (let y = 0; y < t.a; y++) for (let x = 0; x < t.l; x++) { const a = y * t.l + x; if (t.masc[a * 2] < 8) continue; const b = (y + dy * Q) * n.l + x + dx * Q; n.altura[b] = t.altura[a]; for (let q = 0; q < 4; q++) { n.chaoA[b * 4 + q] = t.chaoA[a * 4 + q]; n.chaoB[b * 4 + q] = t.chaoB[a * 4 + q]; } n.masc[b * 2] = Math.max(n.masc[b * 2], t.masc[a * 2]); n.masc[b * 2 + 1] = t.masc[a * 2 + 1]; }
      n.pecas = n.pecas.concat(t.pecas.map(p => ({ ...p, x: p.x + dx, y: p.y + dy }))); n.paredes = n.paredes.concat(t.paredes.map(w => ({ ...w, x1: w.x1 + dx, y1: w.y1 + dy, x2: w.x2 + dx, y2: w.y2 + dy }))); n.portais = n.portais.concat(leva(t.portais).map(p => ({ ...p, x: p.x - x0 + dx, y: p.y - y0 + dy }))); n.cj = cj; cj.andares[Z] = n; }
  };
});
