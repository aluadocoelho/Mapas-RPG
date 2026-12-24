# As receitas de oficina/impacto.py (T-063). Este arquivo é lido por ele, não roda sozinho.
peca = lambda id_, nome, **k: obra(id_, nome, "ar" if id_.startswith("fundo") else "impacto", **k)

# ================================================================ O FUNDO: a pedra e quem cava
@peca("imp_prego", "O Prego", sem=11, inteira=1)
def _(o):
    """O asteroide, encravado de viés. A frente foi cortada em bancadas; o resto ainda é como caiu."""
    def bancada(P):
        # um lado foi arrancado na queda, e o outro ficou em ponta
        P = P.copy(); b = ruido(P * .085, 3)[:, None] * 3.4 + ruido(P * .19, 9)[:, None] * 1.3; q = P - (0, 1, 5); q /= np.linalg.norm(q, axis=1, keepdims=True); P = P + q * b; e = P @ np.array((-.62, .20, .76)) - 15.2; P = P - np.outer(np.maximum(0, e), (-.62, .20, .76)); P[:, 0] += np.maximum(0, P[:, 2] - 9) * .34
        m = (P[:, 1] < -1) & (np.abs(P[:, 0] - 2 - P[:, 2] * .16) < 12.5) & (P[:, 2] < 20.5); z = P[m, 2]; k = np.floor((z + ruido(P[m] * .3, 4) * .4) / 3.6); P[m, 1] = np.maximum(P[m, 1], -(13.2 - np.maximum(0, k) * 2.3) + ruido(P[m] * .4, 5) * .35); return P
    P = rocha(o, (0, 1, 7.0), np.array([21.5, 17, 17.5]), 8, 5, ROCHA, 0, 0, 13, .15, .18, -.38, bancada, -.5); r = o.r
    for c, q, s_ in (((-19, -5, 1.4), (5, 4.4, 5), 3), ((-15.5, 10, 1), (6, 5, 4.4), 17), ((19, 9, 1.4), (5.5, 5, 6.6), 29), ((21.5, -4, .6), (3.6, 3, 3.4), 41)): rocha(o, c, np.array(q), s_, 3, ROCHA, 0, 0, 10, .2, s_, .4)
    def frente(x, z): q = P[(np.abs(P[:, 0] - x) < .9) & (np.abs(P[:, 2] - z) < .9)]; return q[:, 1].min() if len(q) else 0
    def topo(x, y): q = P[(np.abs(P[:, 0] - x) < 1.1) & (np.abs(P[:, 1] - y) < 1.1)]; return q[:, 2].max() if len(q) else 0
    # veios abertos nas bancadas
    F_ = P[(P[:, 1] < -5) & (P[:, 2] > .4) & (P[:, 2] < 19) & (np.abs(P[:, 0] - 3) < 11)]
    for k in range(46): x, y, z = F_[r.randrange(len(F_))]; h = r.uniform(.6, 1.9); cristal(o, x, y + .15, z, h, h * .24, r.uniform(-.4, .4), -r.uniform(.3, .8))
    # andaimes e plataformas: a gente dá a medida da pedra
    for x, z0, z1 in ((-5.5, 0, 7.2), (-3, 7.4, 14.6), (10, 0, 10.8)): y = min(frente(x, z) for z in np.linspace(z0 + .5, z1, 5)); escada(o, x, y + .1, z0, z1)
    for z, x0, x1 in ((3.7, -5, 11), (7.3, -4, 11), (10.9, -2, 10)):
        n = 9; Q = [(x0 + (x1 - x0) * k / n, frente(x0 + (x1 - x0) * k / n, z - .5) - .15) for k in range(n + 1)]
        for a, b in zip(Q, Q[1:]): o.prisma([(a[0], a[1] - .7), (b[0], b[1] - .7), (b[0], b[1] + .5), (a[0], a[1] + .5)], z - .1, z + .02, METAL, METAL, 1, fundo=METAL); o.viga((a[0], a[1] - .68, z + .5), (b[0], b[1] - .68, z + .5), .05, LISTRA, 1); o.viga((a[0], a[1] - .68, z), (a[0], a[1] - .68, z + .5), .05, METAL, 3)
        for k in (1, 4, 7): lampada(o, Q[k][0], Q[k][1] - .66, z + .55)
    # em cima: guindastes de lança, sonda e a bandeira de cada dona
    for x, y, g, L in ((-9, 2, 2.6, 8), (5, 6, .7, 9), (9, -2, -.6, 7)):
        z = topo(x, y) - .4; m0 = o.M; leva(o, x, y, z, g); trelica(o, (0, 0, 0), (0, 0, 4.6), .7, .10, 4, LISTRA, 1); trelica(o, (-2, 0, 4.4), (L, 0, 6.4), .5, .08, 7, LISTRA, 1, 3, .3); o.caixa(0, 0, 1.2, 1, 4.2, 5.1, METAL, tom=1); o.caixa(-2, 0, 1, .9, 3.7, 4.6, METAL, tom=4); o.viga((0, 0, 7), (L * .9, 0, 6.2), .04, METAL, 4); o.viga((0, 0, 4.6), (0, 0, 7), .14, LISTRA, 1); o.viga((L * .95, 0, 6.3), (L * .95, 0, 1.5), .04, METAL, 4); o.caixa(L * .95, 0, .7, .7, .9, 1.5, ANIL, tom=0, ext=200); lampada(o, L, 0, 6.5, VERMELHO); o.M = m0
    # cintas de aço: a pedra foi amarrada, e ninguém explica por quê
    for u in (-.62, .16): 
        x = u * 17; C = []
        for y in np.linspace(-13, 15, 18): z = topo(x, y); z > 1.5 and C.append((x, y, z + .12))
        if len(C) > 3: o.tubo(C, .28, METAL, 3, n=5); [o.caixa(q[0], q[1], .9, .5, q[2] - .1, q[2] + .5, LISTRA, tom=2) for q in C[::4]]
    o.pe(0, 20, 17, 12)
@peca("imp_cristal", "Veio de anil", sem=12, inteira=1, raso=1, azul=1.2)
def _(o):
    rocha(o, (0, 0, -.2), np.array([1.5, 1.2, .8]), 5, 2, ROCHA, 0)
    for k in range(9): a = k / 9 * TAU + o.r.uniform(-.3, .3); h = o.r.uniform(.8, 2.1); d = o.r.uniform(.1, .8); cristal(o, d * math.cos(a), d * math.sin(a), .2, h, h * .17, math.cos(a) * .5, math.sin(a) * .5)
@peca("imp_escavadeira", "Roda de caçambas", sem=13, inteira=1)
def _(o):
    """Escavadeira de roda: a lança comprida de um lado, o contrapeso do outro."""
    for y in (-1.7, 1.7): esteiras(o, 6, 1.1, 1.3, 0, y)
    o.prisma(ret(4.4, 4.2, .8), 1.2, 2.2, OXIDO, METAL, 1); o.torno([(1.7, 2.2), (1.7, 2.7), (0, 2.7)], 14, mat=METAL, tom=3); o.caixa(-.3, 0, 4.2, 2.6, 2.7, 4.6, OXIDO, METAL, tom=0); o.caixa(1.2, -1.45, 1.4, .3, 3.3, 4.2, VIDRO, METAL, tom=6, ext=230); o.anel(ret(4.2, 2.6, cx=-.3), 4.3, AMBAR, .08, .04)
    a, b = np.array((1.2, 0, 3.6)), np.array((11.4, 0, 3.4)); m = np.array((.2, 0, 8.4))
    for y in (-.7, .7):
        q = np.array((0, y, 0)); w = np.array((0, y * .55, 0)); o.viga(a + q, b + w, .26, OXIDO, 0); o.viga(a + q + (0, 0, 1), b + w + (-.6, 0, .5), .18, OXIDO, 0)
        for k in range(7): t = k / 7; u = (k + .5) / 7; o.viga(a + (b - a) * t + q * (1 - t * .45), a + (b - a) * u + (0, 0, 1 - u * .5) + q * (1 - u * .45), .1, OXIDO, 0); o.viga(a + (b - a) * u + (0, 0, 1 - u * .5) + q * (1 - u * .45), a + (b - a) * (t + 1 / 7) + q * (1 - (t + 1 / 7) * .45), .1, OXIDO, 0)
        o.viga((-.6, y, 4.4), m + q * .4, .2, OXIDO, 0); o.viga((1.6, y, 4.4), m + q * .4, .2, OXIDO, 0); o.viga(m + q * .4, b + w * .5 + (-1, 0, .6), .07, METAL, 4); o.viga(m + q * .4, (-7.4, y * .8, 4.4), .07, METAL, 4); o.viga((-2, y, 4), (-7.6, y * .8, 4.2), .22, OXIDO, 0)
    o.caixa(-7.6, 0, 2, 2.4, 3.2, 4.8, CONC, LISTRA, tom=1, tt=2, fundo=True); lampada(o, 0.1, 0, 8.4, VERMELHO, .2)
    # a roda
    R = 2.7; c = np.array((11.8, 0, 3.2)); o.M = lambda p: (c[0] + p[0], p[2], c[2] + p[1]); o.torno([(R - .5, -.3), (R, -.3), (R, .3), (R - .5, .3), (R - .5, -.3)], 20, mat=OXIDO, tom=0); o.M = None
    for k in range(10):
        a_ = k / 10 * TAU; d = np.array((math.cos(a_), 0, math.sin(a_))); t = np.array((-d[2], 0, d[0])); k % 2 == 0 and o.viga(c, c + d * (R - .4), .14, METAL, 1); e = c + d * (R + .3)
        B = [e - t * .35 + (0, -.5, 0), e + t * .35 + (0, -.5, 0), e + t * .35 + (0, .5, 0), e - t * .35 + (0, .5, 0)]; T = [p + d * .55 + t * .2 for p in B]
        for i in range(4): j = (i + 1) % 4; chapa2(o, [tuple(B[i]), tuple(B[j]), tuple(T[j]), tuple(T[i])], [(0, 0), (1, 0), (1, 1), (0, 1)], METAL, 3)
    o.caixa(c[0], 0, 1, 1.4, c[2] - .5, c[2] + .5, METAL, tom=4, fundo=True); o.pe(0, 5, 5, 2.6)
@peca("imp_perfuratriz", "Perfuratriz", sem=14, inteira=1)
def _(o):
    for y in (-1.2, 1.2): esteiras(o, 4.4, .9, 1.1, 0, y)
    o.caixa(-.6, 0, 4, 2.6, 1.1, 1.6, METAL, tom=1); o.caixa(-1.5, 0, 2.2, 2.2, 1.6, 3.1, OXIDO, METAL, tom=0); o.caixa(-.2, -1.35, 1.1, .1, 2.0, 2.8, VIDRO, tom=6, ext=220); o.caixa(-.2, -.6, 1.2, 1.4, 1.6, 3, OXIDO, METAL, tom=2)
    a, b = np.array((2.6, 0, .4)), np.array((-1.0, 0, 9.6)); trelica(o, a, b, 1.1, .13, 9, LISTRA, 1); d = (b - a) / np.linalg.norm(b - a); o.viga(a - d * .8, b - d * 2.4, .34, METAL, 3); o.torno([(.7, 0), (.5, .5), (.15, .9)], 8, 2.7, 0, METAL, 5); o.caixa(*(a + d * 5.4)[:2], 1.2, 1.2, (a + d * 5.4)[2] - .6, (a + d * 5.4)[2] + .6, METAL, tom=4, fundo=True)
    for y in (-.8, .8): o.viga((-1.8, y, 3), a + d * 6.6 + (0, y * .5, 0), .14, METAL, 5)
    o.tubo(curva([(-2.6, .6, 2.8), (-3, .6, 4.2), (-1.6, .5, 6.4), tuple(a + d * 7.6)], 5), .12, METAL, 4, n=5); lampada(o, b[0], 0, 9.7, VERMELHO, .22); lampada(o, 1.3, -.9, 2.4); lampada(o, 1.3, .9, 2.4); o.torno([(1.3, -.05), (.6, .35), (0, .45)], 10, 2.9, 0, REJEITO); o.pe(0, 3.2, 2.6, 1.6); o.fumo(2.9, 0, .6, .5, 0)
@peca("imp_guindaste", "Guindaste de lança", sem=15, inteira=1)
def _(o):
    o.prisma(reg(8, 1.7, TAU / 16), 0, .7, CONC, LISTRA, 1, tt=2); trelica(o, (0, 0, .6), (0, 0, 9), 1.3, .14, 7, LISTRA, 1); o.torno([(1, 9), (1, 9.5), (0, 9.5)], 10, mat=METAL, tom=3); o.caixa(.2, -.9, 1.2, .9, 9.3, 10.5, VIDRO, METAL, tom=6, ext=225); c = (11, 3.4, 13.6); trelica(o, (0, 0, 9.6), c, .9, .1, 10, LISTRA, 1, 4, .4); trelica(o, (0, 0, 9.6), (-4.4, -1.4, 10.6), .8, .1, 4, LISTRA, 1, 4, .7); o.caixa(-4.4, -1.4, 1.6, 1.4, 9.2, 10.8, CONC, tom=1, fundo=True, g=.3); o.viga((0, 0, 9.5), (-.6, -.2, 13), .18, LISTRA, 1); o.viga((-.6, -.2, 13), (9.6, 3, 13.3), .05, METAL, 4); o.viga((-.6, -.2, 13), (-4.2, -1.3, 10.8), .05, METAL, 4)
    o.viga(c, (11, 3.4, 4), .05, METAL, 4); rocha(o, (11, 3.4, 3), np.array([1.3, 1, 1]), 3, 2, ROCHA, 0, z0=-9); [cristal(o, 11 + dx, 3.4 + dy, 3.2, .9, .18, dx, dy) for dx, dy in ((.5, -.4), (-.5, -.2), (.1, .5))]; lampada(o, *c, VERMELHO, .22); o.pe(0, 9, 1.6, 1.6)
@peca("imp_esteira", "Esteira", sem=16, inteira=1, trecho=8, raso=1)
def _(o):
    z = 2.3; [o.viga((-4, y, z), (4, y, z), .16, METAL, 3) for y in (-.62, .62)]; o.caixa(0, 0, 8, 1.0, z + .04, z + .12, CORREIA, tom=0, fundo=True)
    for k in range(4): x = -3 + k * 2; [o.viga((x, y * 1.5, -.2), (x, y * .62, z), .12, METAL, 3) for y in (-1, 1)]; o.viga((x, -.9, 1), (x, .9, 1), .08, METAL, 3); o.viga((x - 1, .66, z), (x, .74, 1), .07, METAL, 3)
    for k in range(16): x = -3.8 + k * .5 + o.r.uniform(-.1, .1); y = o.r.uniform(-.25, .25); o.r.random() < .6 and rocha(o, (x, y, z + .22), np.array([.24, .2, .18]), k, 0, ROCHA, 0, z0=-9); k % 3 == 0 and cristal(o, x, y, z + .2, .42, .1, .3, .2)
    lampada(o, -3, -.72, z + .1, AMBAR); lampada(o, 1, -.72, z + .1, AMBAR)
@peca("imp_esteira_sobe", "Esteira de descarga", sem=17, inteira=1)
def _(o):
    """Sobe a carga e solta no monte."""
    a, b = np.array((-8, 0, 1)), np.array((5.6, 0, 7.2)); d = b - a; f = lambda t, y, z=0: tuple(a + d * t + (0, y, z)); [o.viga(f(0, y), f(1, y), .2, OXIDO, 0) for y in (-.7, .7)]; [o.viga(f(0, y, .9), f(1, y, .9), .12, OXIDO, 0) for y in (-.7, .7)]
    q = [f(0, -.55, .15), f(1, -.55, .15), f(1, .55, .15), f(0, .55, .15)]; chapa2(o, q, [(0, 0), (15, 0), (15, 1), (0, 1)], CORREIA, 0)
    for k in range(10): t = k / 10; [o.viga(f(t, y), f(t + .05, y, .9), .08, OXIDO, 0) for y in (-.7, .7)]; [o.viga(f(t + .05, y, .9), f(t + .1, y), .08, OXIDO, 0) for y in (-.7, .7)]
    for t in (.32, .74): x, _, z = f(t, 0); [o.viga((x + s, y * 1.8, -.2), (x, y * .7, z), .2, METAL, 1) for y in (-1, 1) for s in (-.9, .9)]
    for k in range(22): t = k / 22; o.r.random() < .7 and rocha(o, f(t, o.r.uniform(-.2, .2), .35), np.array([.26, .22, .2]), k, 0, ROCHA, 0, z0=-9); k % 3 == 0 and cristal(o, *f(t, 0, .3), .45, .1, .2, .2)
    o.caixa(-8.4, 0, 2.2, 2.4, 0, 2.2, OXIDO, METAL, tom=1); lampada(o, 5.7, 0, 7.6, VERMELHO, .2); P = [(2.9 * (1 - t), 4.4 * t ** .92) for t in (0, .3, .6, .85, 1)]; o.torno(P, 14, 6.6, 0, REJEITO, 1)
    for _ in range(9): a_ = o.r.uniform(0, TAU); t = o.r.uniform(.2, .9); cristal(o, 6.6 + 2.8 * (1 - t) * math.cos(a_), 2.8 * (1 - t) * math.sin(a_), 4.3 * t ** .92, .5, .12, math.cos(a_) * .4, math.sin(a_) * .4)
    o.pe(0, 5, 7, 1.4)
@peca("imp_trilho", "Trilho", sem=18, inteira=1, trecho=2, raso=1)
def _(o):
    for k in range(3): o.caixa(-.67 + k * .67, 0, .24, 1.9, .06, .16, CONC, tom=3)
    for y in (-.55, .55): o.caixa(0, y, 2.06, .1, .15, .3, METAL, tom=3)
def rodas(o, x, z=.3): [o.tubo([(x, y - .08, z + .32), (x, y + .08, z + .32)], .32, METAL, 1, n=9) for y in (-.6, .6)]
@peca("imp_vagao", "Vagão de anil", sem=19, inteira=1, raso=1, azul=1.0)
def _(o):
    for x in (-1, 1): rodas(o, x)
    o.caixa(0, 0, 3.2, 1, .7, .95, METAL, tom=1, fundo=True); a, b = ret(2.5, 1.1), ret(3.3, 1.7); o.prisma(a, .95, 2.2, OXIDO, None, 0, p2=b); o.faixa(b, 2.12, .14, .05, METAL, 3); o.face([(*p, 2.0) for p in b], [(p[0] + 32, p[1] + 32) for p in b], REJEITO, 1)
    for k in range(9): x, y = o.r.uniform(-1.3, 1.3), o.r.uniform(-.5, .5); rocha(o, (x, y, 2.1), np.array([.4, .34, .3]), k, 1, ROCHA, 0, z0=-9); k % 2 == 0 and cristal(o, x, y, 2.1, .8, .16, o.r.uniform(-.5, .5), o.r.uniform(-.5, .5))
@peca("imp_maquina", "Locomotiva", sem=20, inteira=1)
def _(o):
    for x in (-1.5, -.5, .5, 1.5): rodas(o, x)
    p = [(-2.4, -.85), (1.7, -.85), (2.5, -.3), (2.5, .3), (1.7, .85), (-2.4, .85)]; o.prisma(p, .6, 1.2, METAL, METAL, 1, fundo=METAL); q = [(-2.2, -.75), (1.2, -.75), (2.1, -.2), (2.1, .2), (1.2, .75), (-2.2, .75)]; o.prisma(q, 1.2, 2.2, OXIDO, METAL, 0); o.prisma([(-2.2, -.75), (-.6, -.75), (-.6, .75), (-2.2, .75)], 2.2, 3, VIDRO, OXIDO, 6, 220); o.anel(p, .75, AMBAR, .1, .03); lampada(o, 2.45, 0, 1.5, BRANCO, .34); o.tubo([(.4, 0, 2.1), (.4, 0, 2.9)], .2, METAL, 4); o.fumo(.4, 0, 2.9, .4, 1)
@peca("imp_tubo", "Tubulação", sem=21, inteira=1, trecho=4, raso=1)
def _(o):
    for y, r, m, t, z in ((-.5, .42, METAL, 5, .95), (.45, .26, OXIDO, 0, .8), (.95, .16, COBRE, 0, .72)): o.tubo([(-2.05, y, z), (0, y, z), (2.05, y, z)], r, m, t, n=10, tampa=False); o.tubo([(-1.95, y, z), (-1.75, y, z)], r * 1.22, METAL, 1, n=10)
    for x in (-1, 1): o.caixa(x, .1, .3, 2.4, 0, .5, CONC, tom=3)
@peca("imp_britador", "Britador", sem=22, inteira=1)
def _(o):
    """Onde a pedra vira pó e o anil é separado: funil, tambores e três ciclones."""
    o.prisma(ret(9, 6, 1), 0, .6, CONC, METAL, 1); o.caixa(-1.6, .4, 4.4, 3.8, .6, 5, OXIDO, METAL, tom=1); o.nervuras(ret(4.4, 3.8, cx=-1.6, cy=.4), .6, 5, 1.4, .15, .2, METAL, 1); o.prisma(ret(2.6, 2.4, cx=-1.6, cy=.4), 5, 7.6, OXIDO, None, 0, p2=ret(5, 4.4, cx=-1.6, cy=.4)); o.faixa(ret(5, 4.4, cx=-1.6, cy=.4), 7.5, .3, .1, LISTRA, 2); o.face([(*p, 7.1) for p in ret(4.7, 4.1, cx=-1.6, cy=.4)], [(0, 0), (4, 0), (4, 4), (0, 4)], REJEITO, 1)
    for k in range(3): x, y = 2.6, -1.7 + k * 1.8; o.torno([(.18, 1), (.75, 3), (.75, 4.4), (.5, 4.7), (0, 4.7)], 12, x, y, METAL, 5); o.tubo(curva([(x, y, 4.6), (x, y, 5.6), (x - 1.2, y * .7 + .2, 6), (.5, .4, 5.6)], 4), .26, METAL, 3, n=7); [o.viga((x + .7 * math.cos(a), y + .7 * math.sin(a), .5), (x + .72 * math.cos(a), y + .72 * math.sin(a), 3.2), .09, METAL, 1) for a in (.8, 2.4, 4, 5.5)]
    o.caixa(-1.6, -1.56, 2.6, .12, 1.0, 1.9, ANIL, tom=0, ext=230); escada(o, .4, -1.6, .6, 5); o.anel(ret(9, 6, 1), .2, AMBAR, .1, .04); o.tubo([(3.8, 2, .6), (3.8, 2, 6.8)], .4, METAL, 1, n=9); o.fumo(3.8, 2, 6.8, .7, 0); lampada(o, -3.7, -1.4, 5.1); lampada(o, .5, -1.4, 5.1); o.pe(0, 5, 4.5, 3)
@peca("imp_muro", "Muro da concessão", sem=23, inteira=1, trecho=4, raso=1)
def _(o):
    q = [(-2.03, -.45), (2.03, -.45), (2.03, .45), (-2.03, .45)]; o.prisma(q, -.6, 2.5, OXIDO, None, 1, p2=[(-2.03, -.18), (2.03, -.18), (2.03, .18), (-2.03, .18)], lados=[(OXIDO, 1, 0), None, (OXIDO, 1, 0), None]); o.caixa(0, 0, 4.06, .5, 2.5, 2.75, METAL, tom=1); o.caixa(0, -.26, 4.06, .04, 2.56, 2.66, NEON, tom=VERMELHO, ext=150)
    for s in (-1, 1): o.prisma([(s * 1.9 - .16, -.8), (s * 1.9 + .16, -.8), (s * 1.9 + .16, .3), (s * 1.9 - .16, .3)], -.6, 3.1, METAL, METAL, 1, p2=[(s * 1.9 - .16, -.2), (s * 1.9 + .16, -.2), (s * 1.9 + .16, .3), (s * 1.9 - .16, .3)])
    [o.viga((-2, .1 * k, 2.75 + .22 * k), (2, .1 * k, 2.75 + .22 * k), .03, METAL, 3) for k in (1, 2)]
@peca("imp_guarita", "Guarita da balança", sem=24, inteira=1)
def _(o):
    """A entrada: passa-se por cima da balança, e o ponteiro é grande para todo mundo ver."""
    for s in (-1, 1): o.prisma(mov(reg(6, 1.6, 0), s * 4.4, 0), 0, 4.4, OXIDO, METAL, 1, p2=mov(reg(6, 1.25, 0), s * 4.4, 0)); o.caixa(s * 4.4, -1.35, 1.3, .1, 2.6, 3.5, VIDRO, tom=6, ext=235); lampada(o, s * 4.4, 0, 4.4, VERMELHO, .3)
    p = curva([(-4.4, 0, 4.2), (-2.6, 0, 6.2), (0, 0, 6.9), (2.6, 0, 6.2), (4.4, 0, 4.2)], 4); [o.tubo([(x, y, z + dz) for x, z in ((q[0], q[2]) for q in p)], .22, OXIDO, 0, n=6) for y in (-.5, .5) for dz in (0, .9)]
    for q in p[::2]: [o.viga((q[0], y, q[2]), (q[0], y, q[2] + .9), .1, OXIDO, 0) for y in (-.5, .5)]
    o.M = lambda q: (q[0], -.8 - q[2], 7.2 + q[1]); o.torno([(2, 0), (2, .5), (1.75, .5)], 20, mat=OXIDO, tom=0); o.torno([(1.75, .4), (0, .4)], 20, mat=NACAR, tom=0); o.prisma([(-.1, -.3), (.1, -.3), (.04, 1.5), (-.04, 1.5)], .42, .5, NEON, NEON, VERMELHO, 220, tt=VERMELHO); [o.caixa(1.45 * math.cos(a), 1.45 * math.sin(a), .12, .3, .41, .46, METAL, tom=4, g=a + TAU / 4) for a in np.linspace(-.3, math.pi + .3, 11)]; o.M = None
    o.caixa(0, 0, 5.4, 3.4, .02, .16, METAL, LISTRA, tom=1, tt=2); o.caixa(0, 0, 4.4, 2.6, .16, .2, METAL, tom=3); o.viga((-2.7, -1.9, 1.1), (1.8, -1.9, 1.1), .14, LISTRA, 2); o.pe(0, 4.4, 6, 1.6)
@peca("imp_alojamento", "Alojamento", sem=25)
def _(o):
    """Beliches do tamanho de prédio: cápsulas em arco, viradas para o serviço."""
    for k, (r0, r1, n0) in enumerate(((7.4, 11, 0), (7.8, 11, 1), (8.4, 11, 2))):
        for i in range(9 - k):
            a = -TAU / 4 + (i - (8 - k) / 2) * .142 * 1.0; leva(o, r0 * 0 + math.cos(a) * 9.2, math.sin(a) * 9.2 + 9.4, .5 + n0 * 1.35, a + TAU / 4); t = o.r.choice((0, 2, 2, 1)); o.prisma(ret(1.24, r1 - r0, .16), 0, 1.2, OXIDO, METAL, t, fundo=METAL); y = -(r1 - r0) / 2 - .02; ac = o.r.random() < .72; o.caixa(0, y, .86, .06, .3, .95, VIDRO if ac else VAO, tom=6 if ac else 0, ext=235); k == 2 and o.r.random() < .5 and o.ar(0, .6, 1.2, .7)
    o.M = None
    for k in range(10): a = -TAU / 4 + (k - 4.5) * .142; x, y = math.cos(a), math.sin(a); o.viga((x * 11.2, y * 11.2 + 9.4, 0), (x * 11.2, y * 11.2 + 9.4, 4.4), .12, METAL, 3)
    for z in (1.75, 3.1): q = [(math.cos(a) * r, math.sin(a) * r + 9.4) for a in np.linspace(-TAU / 4 - .64, -TAU / 4 + .64, 9) for r in (11.0, 11.7)]; [o.face([(*q[i], z), (*q[i + 1], z), (*q[i + 3], z), (*q[i + 2], z)], [(0, 0), (.7, 0), (.7, 1.3), (0, 1.3)], METAL, 1) for i in range(0, len(q) - 2, 2)]
    m = [min(v[1] for v in o.v), max(v[1] for v in o.v)]; o.v = [(v[0], v[1] - sum(m) / 2, v[2]) for v in o.v]; o.pe(0, 4.8, 7.4, 2.4)
@peca("imp_caminhao", "Caminhão fora de estrada", sem=26, inteira=1)
def _(o):
    for x in (-1.5, 1.6):
        for y in (-1.15, 1.15): o.tubo([(x, y - .36, .85), (x, y + .36, .85)], .85, METAL, 4, n=12); o.tubo([(x, y - .4, .85), (x, y + .4, .85)], .4, LISTRA, 1, n=8)
    o.caixa(.2, 0, 5, 1.3, .8, 1.4, METAL, tom=1, fundo=True); o.caixa(2.3, 0, 1.3, 2.6, 1.3, 2.4, LISTRA, METAL, tom=1); o.caixa(2.2, -.6, 1.1, 1.2, 2.4, 3.3, VIDRO, LISTRA, tom=6, ext=190, tt=1); lampada(o, 2.95, -.9, 1.6, BRANCO, .25); lampada(o, 2.95, .9, 1.6, BRANCO, .25)
    a, b = [(-2.7, -1.2), (1.4, -1.2), (1.4, 1.2), (-2.7, 1.2)], [(-3.3, -1.6), (1.7, -1.6), (1.7, 1.6), (-3.3, 1.6)]; o.prisma(a, 1.5, 3, LISTRA, None, 1, p2=b); o.face([(*p, 2.7) for p in b], [(p[0] + 32, p[1] + 32) for p in b], REJEITO, 1); rocha(o, (-.8, 0, 2.7), np.array([2, 1.2, .8]), 9, 2, REJEITO, 1, z0=-9); [cristal(o, o.r.uniform(-2.2, .8), o.r.uniform(-.8, .8), 3, .7, .15, .2, .2) for _ in range(5)]; o.prisma([(1.4, -1.6), (3, -1.6), (3, 1.6), (1.4, 1.6)], 3.3, 3.45, LISTRA, LISTRA, 1, fundo=METAL)
@peca("imp_rejeito", "Monte de rejeito", sem=27, inteira=1)
def _(o):
    P = lambda t, a: (6.4 * (1 - t) * (1 + .10 * math.sin(3 * a + 1)) * math.cos(a), 5.2 * (1 - t) * (1 + .12 * math.sin(2 * a)) * math.sin(a), 4.6 * t ** .95 - .15); n = 18; ts = (0, .18, .38, .6, .82, 1)
    for t0, t1 in zip(ts, ts[1:]):
        for k in range(n): a, b = k / n * TAU, (k + 1) / n * TAU; q = [P(t0, a), P(t0, b), P(t1, b), P(t1, a)]; q = q if t1 < 1 else q[:3]; o.face(q, [(p[0] + 64, p[1] + 64) for p in q], REJEITO, 0)
    for _ in range(10): a, t = o.r.uniform(0, TAU), o.r.uniform(.03, .5); x, y, z = P(t, a); rocha(o, (x, y, z), np.array([.6, .5, .4]) * o.r.uniform(.5, 1.3), o.r.randrange(99), 1, ROCHA, 1, z0=-9)
    o.pe(0, 2, 5, 4)

# ================================================================ PEDRA LANÇADA, VIDRO, PAREDE DA CRATERA
for _k, _s, _r, _c in (("a", 5, (4.6, 3.4, 4.2), 1.6), ("b", 21, (3.2, 4.4, 5.8), 1.4), ("c", 33, (6.6, 4.6, 3.4), .8)):
    @peca("imp_bloco_" + _k, "Bloco lançado", sem=30 + _s, inteira=1)
    def _(o, _s=_s, _r=_r, _c=_c):
        """Pedaço do chão fundo que voou e caiu aqui, do tamanho de uma casa."""
        rocha(o, (0, 0, _c), np.array(_r), _s, 4, ROCHA, 1, 0, 12, .2, _s, .3); [rocha(o, (o.r.uniform(-1.2, 1.2) * _r[0], o.r.uniform(-1.2, 1.2) * _r[1], .1), np.array([.9, .7, .6]) * o.r.uniform(.5, 1.5), o.r.randrange(999), 1, ROCHA, 1) for _ in range(9)]; duna(o, _r[0] * .5, _r[1] * .3, _r[0], _r[1], .8, .4); o.pe(0, _r[2], _r[0] * .8, _r[1] * .8)
def lamina_(o, x, y, h, w, g, inc, e=.22, tom=1):
    """Placa de vidro quebrada, em pé e torta."""
    r = o.r; n = r.choice((4, 5)); P = [(-w / 2, -.4), (w / 2, -.4), (w * r.uniform(.25, .5), h * r.uniform(.5, .8)), (w * r.uniform(-.1, .15), h)] + ([(-w * r.uniform(.3, .5), h * r.uniform(.35, .7))] if n == 5 else []); c, s = math.cos(g), math.sin(g); T = lambda u, f, v: (x + c * u - s * (f + v * inc), y + s * u + c * (f + v * inc), v); a = [T(u, -e / 2, v) for u, v in P]; b = [T(u, e / 2, v) for u, v in P]; uv = [(u + 32, v + 1) for u, v in P]; o.face(a, uv, VID, tom, 90); o.face(b[::-1], uv[::-1], VID, tom, 90)
    for i in range(len(P)): j = (i + 1) % len(P); o.face([a[j], a[i], b[i], b[j]], [(0, 0), (1, 0), (1, .2), (0, .2)], VID, 2, 200)
@peca("imp_lasca", "Lâminas de vidro", sem=41, inteira=1, azul=0)
def _(o):
    for k in range(11): a = k / 11 * TAU; d = o.r.uniform(.2, 2.6); h = o.r.uniform(2, 6.6) * (1.15 - d / 4); lamina_(o, d * math.cos(a), d * math.sin(a), h, h * .42, o.r.uniform(0, 3.1), o.r.uniform(-.35, .35))
    o.pe(0, 4, 2, 2)
@peca("imp_lasca_onda", "Onda de vidro", sem=43, inteira=1)
def _(o):
    """A areia espirrou, virou vidro no ar e ficou assim: uma onda parada."""
    dente = [o.r.uniform(.55, 1.15) for _ in range(40)]
    def f(u, v): k = u * 34; i = int(min(38, k)); de = dente[i] * (1 - k + i) + dente[i + 1] * (k - i); a = (u - .5) * 1.9; r = 8.4 + .8 * math.sin(u * 7) * v; h = 5.6 * math.sin(math.pi * min(1, u * .92 + .04)) ** .55 * (1 + (de - 1) * v ** 3); t = v * 1.5; return (math.sin(a) * r * 1.12, -8 + math.cos(a) * r - (1 - math.cos(t)) * 3.4 * (h / 5.6), math.sin(t) * h - .25)
    malha2(o, f, 34, 7, VID, 1, 60, (16, 7), (VID, 1, 110)); [lamina_(o, o.r.uniform(-6, 6), o.r.uniform(-3, 1.4), o.r.uniform(.8, 2.6), o.r.uniform(.5, 1.2), o.r.uniform(0, 3), o.r.uniform(-.4, .4)) for _ in range(9)]; o.pe(0, 4, 6, 2)
for _k, _s, _r in (("a", 3, (9, 6)), ("b", 8, (6, 7)), ("c", 14, (4, 3.2)), ("d", 23, (13, 7))):
    @peca("imp_poca_" + _k, "Poça de vidro", sem=50 + _s, raso=1, inteira=1)
    def _(o, _s=_s, _r=_r): poca(o, contorno(_s, _r, 26, .42), .1)
@peca("imp_fenda", "Fenda acesa", sem=61, inteira=1, raso=1, azul=1.4, trecho=8)
def _(o):
    """Rachadura no piso da cratera, com o anil lá embaixo."""
    n = 10; e = [(-4 + 8 * k / n, .7 * math.sin(k * 1.7) + .35 * math.sin(k * 3.1), (.26 + .5 * math.sin(math.pi * k / n) ** .8 * (.8 + .3 * math.sin(k * 2.3)))) for k in range(n + 1)]; e[0] = (*e[0][:1], 0, .1); e[-1] = (*e[-1][:1], 0, .1)
    for (x, y, w), (X_, Y, W) in zip(e, e[1:]):
        o.face([(x, y - w, .11), (X_, Y - W, .11), (X_, Y + W, .11), (x, y + w, .11)], [(x + 32, y - w), (X_ + 32, Y - W), (X_ + 32, Y + W), (x + 32, y + w)], ANIL, 1, 200)
        for s in (-1, 1): b = .45; q = [(x, y + s * w, .1), (X_, Y + s * W, .1), (X_, Y + s * (W + .16), .30), (x, y + s * (w + .16), .30)]; o.face(q[::1 if s < 0 else -1][::-1], [(0, 0), (1, 0), (1, .3), (0, .3)], ROCHA, 2); q = [(x, y + s * (w + .16), .30), (X_, Y + s * (W + .16), .30), (X_, Y + s * (W + b + .5), -.1), (x, y + s * (w + b + .5), -.1)]; o.face(q[::1 if s < 0 else -1][::-1], [(x + 32, 0), (X_ + 32, 0), (X_ + 32, 1), (x + 32, 1)], ROCHA, 2)
def paredao(o, sem, L=78, H=40, n=40):
    """A parede da cratera, longe: degraus tortos com casa de empresa agarrada neles."""
    P0 = [(0, 0), (3, 7), (8, 8), (10, 15), (17, 16.5), (19, 25), (28, 27), (31, 36), (40, H), (52, H - 2)]; m = len(P0) - 1; S = np.array([[(-L / 2 + L * i / n), 0, 0] for i in range(n + 1)]); G = []
    for i in range(n + 1):
        x = -L / 2 + L * i / n; l = []
        for j, (y, z) in enumerate(P0): r = ruido([[x * .07, j * .6, sem]], 3)[0] * 4 + ruido([[x * .21, j * 1.3, sem + 9]], 5)[0] * 1.6; k = 1 - (abs(x) / (L / 2)) ** 6 * .0; l.append((x + ruido([[x * .3, j, sem + 4]], 6)[0], y + r + x * x * -.0035 * 0 + (x / 11) ** 2 * -.35, (z + (r * .35 if j else -.6)) * k))
        G.append(l)
    for i in range(n):
        for j in range(m): q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; [o.face([q[k] for k in t], [(q[k][0] + 64, q[k][2]) for k in t], ROCHA, 1) for t in ((0, 1, 2), (0, 2, 3))]
    for j in (2, 4, 6):
        for k in range(7):
            i = o.r.randrange(2, n - 2); x, y, z = G[i][j]; w = o.r.uniform(1.4, 4); h = o.r.uniform(1.4, 4.4)
            if o.r.random() < .5: o.caixa(x, y - .8, w, 2, z - 1, z + h, VIDRO if o.r.random() < .6 else JANELA, OXIDO, tom=o.r.choice((2, 1)), ext=150)
            else: o.torno([(w * .5, z - 1), (w * .5, z + h), (0, z + h * 1.1)], 9, x, y, OXIDO, o.r.choice((0, 2))); lampada(o, x, y - w * .5, z + h * .6, o.r.choice((AMBAR, BRANCO, VERMELHO)), .35)
        P = [(G[i][j][0], G[i][j][1] - .5, G[i][j][2] + .25) for i in range(0, n + 1, 2)]; [lampada(o, *p, AMBAR if j != 4 else BRANCO, .34) for p in P]
for _k in "abc":
    @peca("fundo_imp_parede_" + _k, "Parede da cratera", sem=70 + ord(_k))
    def _(o, _k=_k): paredao(o, ord(_k))
@peca("fundo_imp_serra", "Borda ao longe", sem=77)
def _(o): paredao(o, 7, 90, 17, 26)
