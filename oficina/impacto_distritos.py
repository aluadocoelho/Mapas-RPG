# As peças dos distritos e do que tombou (T-063). Lido por oficina/impacto.py, depois de impacto_pecas.py.
# Cada empresa tem o próprio desenho: a Arroba é redonda e rebitada, a Ocelária é pétala, a Sopro é sanfona e galho, a Zunideira é cunha.
def tromba(o, P, R, n=10, mat=METAL, tom=0, ext=0, tampa=True, boca=None, esc=1.):
    """Tubo por um caminho, com a grossura que se quiser em cada ponto. boca: (material, tom, ext) da ponta aberta."""
    P = [np.array(p, float) for p in P]; m = len(P); R = [R(k / (m - 1)) for k in range(m)] if callable(R) else R; ant = np.array((0, 0, 1.)); A = []; L = 0; C = [0]
    for i in range(m):
        t = P[min(m - 1, i + 1)] - P[max(0, i - 1)]; t /= np.linalg.norm(t) + 1e-9; x = np.cross(ant if abs(ant @ t) < .97 else np.array((1., 0, 0)), t); x /= np.linalg.norm(x) + 1e-9; y = np.cross(t, x); ant = y; A.append([P[i] + (x * math.cos(k / n * TAU) + y * math.sin(k / n * TAU)) * R[i] for k in range(n)]); i and C.append(C[-1] + np.linalg.norm(P[i] - P[i - 1]))
    for i in range(m - 1):
        for k in range(n): j = (k + 1) % n; u0, u1 = k / n * TAU * R[i] * esc, (k + 1) / n * TAU * R[i] * esc; o.face([tuple(A[i][k]), tuple(A[i][j]), tuple(A[i + 1][j]), tuple(A[i + 1][k])], [(u0, C[i]), (u1, C[i]), (u1, C[i + 1]), (u0, C[i + 1])], mat, tom, ext)
    if tampa: o.face([tuple(q) for q in A[-1]], [(q[0] + 64, q[1] + 64) for q in A[-1]], *(boca or (mat, tom, ext)))
    return A
def bolha(o, c, r, mat, tom=0, ext=0, n=12, m=7, inc=(0, 0), z0=-9):
    """Ovo: elipsoide em pé, que pode pender."""
    f = lambda k, j: (lambda a, b: (c[0] + r[0] * math.sin(b) * math.cos(a) + inc[0] * math.cos(b), c[1] + r[1] * math.sin(b) * math.sin(a) + inc[1] * math.cos(b), c[2] + r[2] * math.cos(b)))(k / n * TAU, math.pi - j / m * math.pi)
    for j in range(m):
        for k in range(n): q = [f(k, j), f(k + 1, j), f(k + 1, j + 1), f(k, j + 1)]; max(t[2] for t in q) > z0 and o.face(q if 0 < j < m - 1 else [q[0], q[2], q[3]] if j == 0 else q[:3], [((k + a) * r[0] * TAU / n, (j + b) * r[2] * math.pi / m) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))] if 0 < j < m - 1 else [(k * r[0] * TAU / n, 0), ((k + 1) * r[0] * TAU / n, r[2] * math.pi / m), (k * r[0] * TAU / n, r[2] * math.pi / m)] if j == 0 else [((k + a) * r[0] * TAU / n, (j + b) * r[2] * math.pi / m) for a, b in ((0, 0), (1, 0), (1, 1))], mat, tom, ext)
def centra(o, ex=False): m = [min(v[1] for v in o.v), max(v[1] for v in o.v)]; w = [min(v[0] for v in o.v), max(v[0] for v in o.v)]; dx, dy = (sum(w) / 2 if ex else 0), sum(m) / 2; o.v = [(v[0] - dx, v[1] - dy, v[2]) for v in o.v]; o.fu = [[f[0] - dx, f[1] + dy, *f[2:]] for f in o.fu]

# ================================================================ ARROBA FUNDA: tudo redondo, rebitado e pesado
@peca("arr_balanca", "A Balança", sem=101, inteira=1)
def _(o):
    """A sede: pesa um vagão inteiro contra a consciência de quem o trouxe. O prato da direita está sempre mais baixo."""
    o.torno([(9.6, 0), (9.6, 1.4), (8.6, 1.8), (8.0, 1.8)], 32, mat=CONC, tom=3); o.torno([(8.0, 1.6), (7.4, 6.4), (7.9, 6.8), (7.9, 7.3), (6.2, 7.5), (5.6, 11), (6.0, 11.3), (6.0, 11.8), (0, 12.2)], 32, mat=OXIDO, tom=3, ext=190); [o.torno([(r, z), (r, z + .22)], 32, mat=NEON, tom=AMBAR, ext=190) for r, z in ((9.66, 1.05), (7.96, 6.95), (6.06, 11.45))]
    for k in range(12): a = k / 12 * TAU; c, s = math.cos(a), math.sin(a); o.viga((c * 8.9, s * 8.9, 1.6), (c * 6.3, s * 6.3, 11), .42, OXIDO, 1)
    for s in (-1, 1): tromba(o, curva([(s * 4.2, 0, 11), (s * 3.2, 0, 16), (s * 1.2, 0, 21), (0, 0, 23.4)], 5), lambda t: 1.0 - .45 * t, 10, OXIDO, 0)
    b = curva([(-14, 0, 22.6), (-7, 0, 25.0), (0, 0, 24.2), (7, 0, 22.0), (14, 0, 17.4)], 6); tromba(o, b, lambda t: .45 + 1.0 * math.sin(math.pi * t), 10, OXIDO, 0); o.tubo([(0, -1.7, 24.2), (0, 1.7, 24.2)], 1.5, METAL, 3, n=16)
    o.M = lambda q: (q[0], -1.9 - q[2], 16.4 + q[1]); o.torno([(3.3, -.5), (3.3, .4), (2.9, .4)], 28, mat=OXIDO, tom=0); o.torno([(2.9, .3), (0, .3)], 28, mat=NEON, tom=QUENTE, ext=120); [o.caixa(2.45 * math.cos(a), 2.45 * math.sin(a), .16, .5, .31, .36, METAL, tom=4, g=a + TAU / 4) for a in np.linspace(-.5, math.pi + .5, 13)]; o.prisma([(-.2, -.4), (.22, -.36), (1.9, 1.45), (1.8, 1.5)], .38, .46, NEON, NEON, VERMELHO, 230, tt=VERMELHO, et=230); o.M = None
    for x, z, h in ((-14, 22.6, 12.6), (14, 17.4, 12.4)):
        zb = z - h; [o.viga((x, 0, z), (x + 4.4 * math.cos(a), 4.4 * math.sin(a), zb + 1.6), .1, METAL, 4) for a in np.linspace(0, TAU, 7)[:-1]]; o.torno([(0, zb - .8), (2.6, zb - .3), (4.5, zb + 1.5), (4.7, zb + 1.7), (4.5, zb + 1.9), (0, zb + 1.2)], 24, x, 0, OXIDO, 2 if x < 0 else 0); o.torno([(4.76, zb + 1.5), (4.76, zb + 1.7)], 24, x, 0, NEON, AMBAR, 180)
        if x > 0:
            for k in range(14): a = o.r.uniform(0, TAU); d = o.r.uniform(0, 3); rocha(o, (x + d * math.cos(a), d * math.sin(a), zb + 1.7), np.array([1, .9, .8]) * o.r.uniform(.7, 1.3), k, 1, ROCHA, 0, z0=-9); cristal(o, x + d * math.cos(a), d * math.sin(a), zb + 1.9, o.r.uniform(1, 2.4), .34, math.cos(a) * .3, math.sin(a) * .3)
        else: [o.torno([(1.1, zb + 1.2), (1.1, zb + 1.2 + h2), (.5, zb + 1.5 + h2), (.5, zb + 2 + h2), (0, zb + 2 + h2)], 14, x + dx, dy, METAL, t) for dx, dy, h2, t in ((-1.6, .4, 2.6, 3), (1.3, 1.1, 1.8, 5), (.8, -1.6, 1.2, 1))]
    lampada(o, 0, 0, 25.6, VERMELHO, .4); o.pe(0, 12, 8, 8); o.pe(12, 24, 2, 2)
def arr_bloco(o, R, abre, hs, prof):
    n = len(hs); w = abre / n
    for k, h in enumerate(hs):
        a = -TAU / 4 - abre / 2 + k * w; rec = .5 * (k % 2); arco(o, R - prof + rec, R - rec * .6, a, a + w, 0, h, (OXIDO, 3, 150 + (k * 37) % 90), (OXIDO, 1, 0), 4); arco(o, R - prof * .7, R - prof * .3, a + w * .2, a + w * .8, h, h + .9, (OXIDO, 0, 0), (METAL, 1, 0), 3); [arco(o, R - rec * .6, R - rec * .6 + .35, a, a + w, z, z + .22, (OXIDO, 0, 0), (OXIDO, 0, 0), 4) for z in np.arange(2.2, h + .1, 2.2)]
        am = a + w / 2; r = R - prof / 2; o.torno([(.8, h + .4), (.8, h + 1.9), (0, h + 2.3)], 12, r * math.cos(am + .02), r * math.sin(am + .02), OXIDO, 2) if k % 3 == 0 else o.tubo([(r * math.cos(am), r * math.sin(am), h), (r * math.cos(am), r * math.sin(am), h + 2.8)], .3, METAL, 1, n=8)
        if k % 2: o.fumo(r * math.cos(am), r * math.sin(am), h + 2.8, .5, 1)
    arco(o, R - .1, R + 1.3, -TAU / 4 - abre / 2, -TAU / 4 + abre / 2, 2.0, 2.25, (OXIDO, 0, 0), (LONA, 2, 0), 12); [lampada(o, (R + 1.2) * math.cos(a), (R + 1.2) * math.sin(a), 1.8, QUENTE, .2) for a in np.linspace(-TAU / 4 - abre / 2 + .04, -TAU / 4 + abre / 2 - .04, 8)]
    centra(o); y = [v[1] for v in o.v]; o.pe(0, min(hs), R * math.sin(abre / 2) * .8, (max(y) - min(y)) * .35)
@peca("arr_arco_a", "Quadra em arco", sem=102)
def _(o): arr_bloco(o, 17, .92, (7.5, 9.6, 6.4), 4.6)
@peca("arr_arco_b", "Quadra em arco", sem=103)
def _(o): arr_bloco(o, 27, .74, (5.2, 6.9, 8.6, 5.8), 5)
@peca("arr_arco_c", "Casas de turno", sem=104)
def _(o): arr_bloco(o, 36, .46, (3.4, 4.3, 3.2, 4.8, 3.6), 3.8)
@peca("arr_silos", "Silos", sem=105)
def _(o):
    P = [(-3, .8, 2.1, 9), (.9, 2, 2.4, 11), (2.6, -2, 1.8, 7.4), (-1.4, -2.6, 1.6, 6)]
    for i, (x, y, r, h) in enumerate(P):
        o.torno([(r + .25, 0), (r + .25, .7), (r, .9), (r, h), (r * .8, h + r * .45), (r * .35, h + r * .75), (0, h + r * .8)], 20, x, y, OXIDO, (0, 2, 0, 1)[i]); [o.torno([(r + .12, z), (r + .12, z + .3)], 20, x, y, METAL, 1) for z in (h * .33, h * .66, h - .4)]; lampada(o, x, y, h + r * .8, VERMELHO, .22)
        for k in range(14): a0, a1 = k / 14 * 5.2, (k + 1) / 14 * 5.2; o.viga((x + (r + .4) * math.cos(a0), y + (r + .4) * math.sin(a0), .6 + (h - 1) * k / 14), (x + (r + .4) * math.cos(a1), y + (r + .4) * math.sin(a1), .6 + (h - 1) * (k + 1) / 14), .13, LISTRA, 1)
    for a, b in ((0, 1), (1, 2), (3, 0)): (x, y, r, h), (X, Y, R, H) = P[a], P[b]; o.tubo(curva([(x, y, h + r * .7), ((x + X) / 2, (y + Y) / 2, max(h, H) + 3), (X, Y, H + R * .7)], 6), .34, METAL, 5, n=8)
    o.pe(0, 6, 4, 4)
@peca("arr_posto", "Posto de pesagem", sem=106)
def _(o):
    """O que a Arroba põe onde ainda não pôs uma cidade."""
    o.torno([(3.6, 0), (3.6, .6), (3.2, .8), (3.0, 4.2), (3.4, 4.5), (3.4, 4.9), (2.2, 5.1), (2.0, 7.4), (2.4, 7.7), (0, 8.4)], 22, mat=OXIDO, tom=3, ext=200); o.torno([(3.46, 4.6), (3.46, 4.8)], 22, mat=NEON, tom=AMBAR, ext=200); arco(o, 3.4, 6.6, -TAU / 4 - .8, -TAU / 4 + .8, 2.4, 2.65, (OXIDO, 0, 0), (OXIDO, 2, 0), 8); [o.viga((6.3 * math.cos(a), 6.3 * math.sin(a), 0), (6.3 * math.cos(a), 6.3 * math.sin(a), 2.4), .16, OXIDO, 1) for a in np.linspace(-TAU / 4 - .7, -TAU / 4 + .7, 5)]; tromba(o, curva([(2.4, 1.4, 7), (4.4, 2, 9.4), (7, 1, 9), (8, 0, 7)], 5), lambda t: .5 - .25 * t, 8, OXIDO, 0); o.viga((8, 0, 7), (8, 0, 3.4), .08, METAL, 4); o.torno([(0, 2.6), (1.2, 2.9), (1.5, 3.5), (0, 3.3)], 14, 8, 0, OXIDO, 2); [cristal(o, 8 + dx, dy, 3.3, .9, .18, dx, dy) for dx, dy in ((.3, .1), (-.3, .3), (0, -.4))]; o.antena(0, 0, 8.3, 2.4); centra(o, True); o.pe(0, 8, 3, 3)

# ================================================================ OCELÁRIA: nada em pé, tudo aberto
def petala(o, a, r0, L, W, H, curv=1.6, cava=.9, lado=NACAR, ext=150, z0=0, n=(6, 9)):
    """Uma pétala que sai de perto do centro, sobe e abre para fora."""
    c, s = math.cos(a), math.sin(a)
    def f(u, v): w = W * math.sin(math.pi * min(1, .16 + v * .84)) ** .62 * (u - .5) * 2; r = r0 + L * v ** .9; z = z0 + H * v ** curv + cava * (2 * u - 1) ** 2 * math.sin(math.pi * min(1, .1 + v * .9)); return (c * r - s * w, s * r + c * w, z)
    malha2(o, f, *n, lado, 0, 0, (W * 2, L), (lado, 1, ext)); P = [f(.5, v) for v in np.linspace(.04, .99, 9)]; tromba(o, [(p[0], p[1], p[2] - .12) for p in P], lambda t: .24 * (1 - t) + .05, 6, METAL, 5); b = [f(0, v) for v in np.linspace(.3, 1, 8)]; o.tubo(b, .06, NEON, CIANO, 170, n=4)
def lente(o, c, R, g=0, inc=.5, haste=True):
    """Uma lente de vidro num aro, olhando para cima e para a frente."""
    ci, si, cg, sg = math.cos(inc), math.sin(inc), math.cos(g), math.sin(g); o.M = lambda p: (lambda x, y, z: (c[0] + cg * x - sg * y, c[1] + sg * x + cg * y, c[2] + z))(p[0], p[1] * ci - p[2] * si, p[1] * si + p[2] * ci); o.torno([(R * .9, -.22), (R * 1.08, -.16), (R * 1.08, .16), (R * .9, .22)], 24, mat=NACAR, tom=0); o.torno([(R * .92, .05), (R * .7, .32), (R * .4, .5), (0, .56)], 24, mat=VID, tom=2, ext=150); o.torno([(0, -.4), (R * .5, -.3), (R * .92, -.05)], 24, mat=VID, tom=1, ext=120); o.torno([(R * .34, .53), (R * .30, .60), (R * .24, .60)], 20, mat=NEON, tom=CIANO, ext=210); o.M = None
@peca("oce_olho", "O Olho", sem=111, inteira=1)
def _(o):
    """A sede: sete pétalas em volta de uma lente que nunca pisca."""
    for k in range(7): petala(o, k / 7 * TAU + .2, 2.4, 11.5, 3.6, 7.6 + 1.4 * math.sin(k * 2.1), 1.9, 1.5, ext=190, z0=.4, n=(8, 12))
    for k in range(7): petala(o, (k + .5) / 7 * TAU + .2, 1.8, 6.4, 2.6, 9.4, 1.35, 1.1, ext=230, z0=.8, n=(6, 9))
    o.torno([(4.4, 0), (3.6, 1.2), (2.4, 2.4), (1.8, 4.5), (2.2, 6.4), (0, 6.6)], 24, mat=NACAR, tom=1, ext=220); bolha(o, (0, 0, 11.6), (4.1, 4.1, 4.1), VID, 1, 140, 26, 14); o.M = lambda p: (lambda x, y, z: (x, y * .78 - z * .62, 11.6 + y * .62 + z * .78))(*p); o.torno([(2.9, 2.96), (3.0, 3.1), (1.9, 3.75), (1.7, 3.8)], 28, mat=NEON, tom=CIANO, ext=170); o.torno([(1.7, 3.78), (0, 4.16)], 24, mat=VAO, tom=0); o.torno([(4.3, -.3), (4.6, 0), (4.3, .3)], 32, mat=NACAR, tom=0); o.M = None
    for k in range(3): a = k / 3 * TAU + .9; tromba(o, curva([(2 * math.cos(a), 2 * math.sin(a), 5.6), (4.9 * math.cos(a), 4.9 * math.sin(a), 8.4), (4.5 * math.cos(a), 4.5 * math.sin(a), 11.8)], 6), lambda t: .42 - .2 * t, 8, NACAR, 0)
    o.pe(0, 6, 5, 5); o.pe(6, 15, 4, 4)
def broto(o, x, y, r, h, inc, ext, g=0, dobra=6):
    """Casa: um botão fechado, com a porta na costura."""
    def f(u, v): a = u * TAU; k = math.sin(math.pi * (.10 + .90 * v)) ** .75 * (1 - .22 * v) * (1 + .09 * math.cos(dobra * a + v * 2.4)); return (x + r * k * math.cos(a) + inc[0] * v * v, y + r * k * math.sin(a) + inc[1] * v * v, h * v)
    malha2(o, f, 24, 9, NACAR, 1, ext, (r * TAU, h)); a = -TAU / 4; o.M = lambda p: (x + p[0], y - r * .74 + p[1], p[2]); o.prisma([(-.5, -.35), (.5, -.35), (.5, .5), (-.5, .5)], 0, 1.7, NEON, NACAR, CIANO, 130); o.M = None; o.tubo([f(.75 + .01 * math.sin(v * 5), v) for v in np.linspace(.42, 1, 7)], .07, NEON, CIANO, 200, n=4)
@peca("oce_broto_a", "Casa fechada", sem=112)
def _(o): broto(o, 0, 0, 2.7, 6.6, (.9, .5), 210); petala(o, 2.2, 1.7, 3.4, 1.5, 1.8, 1.8, .5, ext=60, n=(4, 6)); petala(o, .3, 1.7, 3.0, 1.4, 1.3, 1.8, .5, ext=60, n=(4, 6)); o.pe(0, 5, 2.4, 2.4)
@peca("oce_broto_b", "Casa de três botões", sem=113)
def _(o): broto(o, -2, .6, 2.1, 7.8, (-.7, .5), 220, dobra=5); broto(o, 1.6, 1.4, 1.8, 5.8, (.9, .5), 190); broto(o, 1.0, -1.7, 1.5, 4.2, (.6, -.7), 230, dobra=5); petala(o, 3.6, 2.6, 3.0, 1.4, 1.0, 1.8, .4, ext=60, n=(4, 6)); o.pe(0, 4, 3.4, 3)
@peca("oce_flor", "Oficina aberta", sem=114, inteira=1)
def _(o):
    for k in range(5): petala(o, k / 5 * TAU + .3, 1.2, 5.4, 2.4, 3.2 + .8 * math.sin(k * 3), 1.7, .8, ext=180, z0=.3)
    o.torno([(2, 0), (1.5, 1.2), (1.1, 2.6), (1.4, 3.2)], 18, mat=NACAR, tom=1, ext=200); lente(o, (0, 0, 4), 1.9, 0, .45); o.pe(0, 3, 3, 3)
@peca("oce_haste", "Haste", sem=115, inteira=1)
def _(o):
    tromba(o, curva([(0, 0, -.2), (.3, .2, 3.4), (.1, .6, 7), (-.4, 0, 9.4)], 6), lambda t: .42 - .26 * t, 9, NACAR, 0); lente(o, (-.4, -.3, 9.7), 1.5, .2, .8); [petala(o, a, .2, 1.8, .7, .9, 1.4, .2, ext=0, n=(3, 5)) for a in (.4, 2.5, 4.6)]; o.pe(0, 9, .5, .5)
@peca("oce_forno", "Forno de vidro", sem=116)
def _(o):
    bolha(o, (0, .6, 1.2), (3.9, 3.4, 3.2), NACAR, 0, 0, 20, 10, z0=0); o.torno([(1.1, 3.8), (.7, 5.4), (.9, 6.6)], 14, .4, .8, NACAR, 0); o.fumo(.4, .8, 6.6, .7, 0); o.M = lambda p: (p[0], -2.2 + p[1] * .5 - p[2], 1.5 + p[1]); o.torno([(1.7, -.4), (1.7, .5), (1.35, .5)], 18, mat=METAL, tom=5); o.torno([(1.35, .3), (0, .3)], 18, mat=NEON, tom=AMBAR, ext=220); o.M = None; poca(o, [(x * .9, y - 4.6) for x, y in contorno(5, (2.4, 1.6), 14)], .12, VID, 2, 180) if False else None; o.pe(0, 4, 3.4, 3)

# ================================================================ SOPRO & FILHAS: galho, casulo e fole
def fole(o, x, y, z, r, h, k, inc=(0, 0), ext=170, n=20):
    """Coluna sanfonada: cada dobra entra e sai."""
    Z = []; 
    for i in range(k): t = i / k; Z += [(r * .74, t), (r * (1 + .04 * math.sin(i * 1.7)), t + .5 / k)]
    Z += [(r * .74, 1)]; P = [[(x + inc[0] * t * t + R * math.cos(a / n * TAU), y + inc[1] * t * t + R * math.sin(a / n * TAU), z + h * t) for a in range(n + 1)] for R, t in Z]
    for i in range(len(P) - 1):
        for a in range(n): q = [P[i][a], P[i][a + 1], P[i + 1][a + 1], P[i + 1][a]]; o.face(q, [(a / n * TAU * r, i * .5), ((a + 1) / n * TAU * r, i * .5), ((a + 1) / n * TAU * r, i * .5 + .5), (a / n * TAU * r, i * .5 + .5)], FOLE, i % 2, ext)
    return (x + inc[0], y + inc[1], z + h)
def corneta(o, c, d, L, r, mat=FOLE, tom=2):
    """Boca de captação: abre como flor de trombeta."""
    P = curva([c, (c[0] + d[0] * .15 * L, c[1] + d[1] * .15 * L, c[2] + L * .55), (c[0] + d[0] * .6 * L, c[1] + d[1] * .6 * L, c[2] + L * .85), (c[0] + d[0] * L, c[1] + d[1] * L, c[2] + L * .8)], 5); tromba(o, P, lambda t: r * (.36 + .1 * t + .9 * t ** 5), 14, mat, tom, boca=(NEON, MAGENTA, 90))
@peca("sop_mae", "O Pai", sem=121, inteira=1)
def _(o):
    """A sede: o fole que nunca parou. Os empregados o chamam pelo parentesco."""
    o.torno([(7.4, 0), (7, .9), (5.6, 1.6)], 28, mat=CONC, tom=0); t = fole(o, 0, 0, 1.4, 5.0, 13, 9, (.6, 0), 210, 28); o.torno([(4, 14.2), (4.3, 14.7), (3.4, 15.4)], 24, .6, 0, METAL, 5); u = fole(o, .6, 0, 15.2, 3.1, 7.4, 7, (.9, .3), 230, 24); o.torno([(2.5, 22.5), (2.7, 23), (1.8, 23.8), (0, 24)], 22, 1.5, .3, METAL, 5)
    for k in range(5): a = k / 5 * TAU + .5; corneta(o, (1.5 + math.cos(a), .3 + math.sin(a), 23), (math.cos(a), math.sin(a)), 5.4, 1.7)
    for k in range(4): a = k / 4 * TAU + .5; c, s = math.cos(a), math.sin(a); tromba(o, curva([(c * 4.6, s * 4.6, 13.4), (c * 8, s * 8, 11), (c * 9, s * 9, 5), (c * 11, s * 11, .9), (c * 14, s * 14, .5)], 5), lambda t: 1.0 - .1 * t, 12, FOLE, 2)
    lampada(o, 1.5, .3, 24, VERMELHO, .4); o.fumo(1.5, .3, 24, 1.2, 0); o.pe(0, 14, 5, 5); o.pe(14, 24, 3, 3)
@peca("sop_filha_a", "Filha mais velha", sem=122)
def _(o): o.torno([(3.6, 0), (3.2, .7), (2.6, 1)], 22, mat=CONC, tom=0); fole(o, 0, 0, .8, 2.5, 11, 10, (.8, .4), 210, 20); o.torno([(2, 11.7), (2.2, 12.1), (1.3, 12.8), (0, 13)], 18, .8, .4, METAL, 5); [corneta(o, (.8 + .5 * math.cos(a), .4 + .5 * math.sin(a), 12.2), (math.cos(a), math.sin(a)), 3.4, 1.15) for a in (.6, 2.7, 4.8)]; o.pe(0, 12, 2.6, 2.6)
@peca("sop_filha_b", "Filhas gêmeas", sem=123)
def _(o):
    for x, h, i in ((-2.1, 8, (-.6, .3)), (2.0, 6.2, (.7, -.2))): o.torno([(2.4, 0), (2.1, .5), (1.8, .7)], 18, x, 0, CONC, 0); fole(o, x, 0, .5, 1.75, h, 8, i, 220, 18); o.torno([(1.3, h + .4), (1.5, h + .8), (0, h + 1.5)], 16, x + i[0], i[1], METAL, 5); corneta(o, (x + i[0], i[1], h + 1), (i[0], -.8), 2.6, .95)
    tromba(o, curva([(-2.4, .2, 7.6), (-.4, .4, 9), (1.4, .2, 7.4), (2.5, 0, 6)], 5), .42 and (lambda t: .42), 10, FOLE, 2); o.pe(0, 7, 3.8, 2)
@peca("sop_casulo_a", "Casulos", sem=124)
def _(o):
    """Moradia: casulos pendurados num galho de ar, com o ar incluído no aluguel."""
    T = curva([(-6.4, .4, .5), (-3, -.2, 1.6), (0, .3, 2.4), (3.4, -.3, 2.0), (6.6, .4, .6)], 6); tromba(o, T, lambda t: .75 - .3 * abs(t - .4), 11, FOLE, 2)
    for k, (t, s, r, h) in enumerate(((.08, 1, 1.5, 2.6), (.2, -1, 1.7, 3.2), (.33, 1, 1.6, 3.6), (.46, -1, 1.9, 3.0), (.58, 1, 1.7, 3.8), (.72, -1, 1.5, 2.6), (.86, 1, 1.4, 2.3))): p = T[int(t * (len(T) - 1))]; c = (p[0] + .3 * s, p[1] + s * 2.2, h * .82); bolha(o, c, (r, r * .95, h * .85), FOLE, 3, 210, 14, 9, (.3 * s, .2), 0); tromba(o, curva([tuple(p), (p[0], p[1] + s * .8, p[2] + 1.6), (c[0], c[1], c[2] + h * .8)], 4), lambda t: .3, 8, FOLE, 2); o.caixa(c[0], c[1] - r * .92, .8, .3, 0, 1.6, NEON, tom=MAGENTA, ext=110)
    o.pe(0, 3, 6, 3)
@peca("sop_casulo_b", "Casulos em pilha", sem=125)
def _(o):
    tromba(o, curva([(0, 0, -.2), (.5, .3, 4), (-.4, 0, 8), (.6, -.4, 11.5)], 5), lambda t: .8 - .5 * t, 11, FOLE, 2)
    for k in range(9): a = k * 2.3; z = 1.6 + k * 1.15; r = 1.55 - k * .07; bolha(o, (math.cos(a) * 1.9, math.sin(a) * 1.9, z), (r, r, r * 1.35), FOLE, 3, 220, 13, 8, (.3 * math.cos(a), .3 * math.sin(a)), 0)
    corneta(o, (.6, -.4, 11.2), (.7, -.7), 2.6, .9); o.pe(0, 11, 2.6, 2.6)
@peca("sop_orgao", "Órgão de vento", sem=126)
def _(o):
    for k in range(11): t = k / 10; a = -2.4 + t * 1.7; x, y = 9 * math.cos(a), 9 * math.sin(a) + 7.5; h = 3.4 + 7.4 * math.sin(math.pi * (t * .8 + .15)); r = .52; tromba(o, [(x, y, 0), (x, y, h * .5), (x, y, h)], [r, r, r * 1.08], 12, FOLE if k % 3 else METAL, 2 if k % 3 else 5, boca=(VAO, 0, 0)); o.caixa(x, y - r, .5, .16, .8, 1.5, NEON, tom=MAGENTA, ext=150)
    P = [(9 * math.cos(a), 9 * math.sin(a) + 7.5, .5) for a in np.linspace(-2.5, -.6, 12)]; tromba(o, P, lambda t: .95, 10, FOLE, 2); centra(o); o.pe(0, 5, 5, 1.4)
@peca("sop_galho", "Galho de ar", sem=127, inteira=1, trecho=5, raso=1)
def _(o):
    P = [(x, 0, .45) for x in np.linspace(-2.6, 2.6, 5)]; tromba(o, P, lambda t: .82, 12, FOLE, 2, tampa=False); [o.torno([(0, 0)], 3) if False else o.tubo([(x - .14, 0, .45), (x + .14, 0, .45)], .98, METAL, 5, n=12) for x in (-1.6, 1.6)]; lampada(o, 0, 0, 1.24, MAGENTA, .2)
@peca("sop_no", "Nó de ar", sem=128, inteira=1, raso=1)
def _(o): bolha(o, (0, 0, .5), (1.7, 1.7, 1.3), FOLE, 2, 0, 16, 8, z0=0); o.torno([(1.0, 1.6), (.7, 1.9), (0, 2)], 14, mat=METAL, tom=5); lampada(o, 0, 0, 2, MAGENTA, .26)

# ================================================================ ZUNIDEIRA: cunha, listra e pressa
@peca("zun_rampa", "A Rampa", sem=131, inteira=1)
def _(o):
    """Sessenta quadrados de trilho que sobem até soltar o mundo. A carga sai daqui e cai do lado aceso."""
    L = 31; f = lambda x: .9 + 21 * max(0, (x + 14) / 45) ** 2.1; X = np.linspace(-L, L, 40)
    for a, b in zip(X, X[1:]):
        A, B = f(a), f(b)
        for s in (-1, 1): o.viga((a, s * 1.15, A), (b, s * 1.15, B), .42, METAL, 3); o.viga((a, s * 1.15, A - 1.1), (b, s * 1.15, B - 1.1), .22, LISTRA, 1) if A > 2.2 else None; o.viga((a, s * 1.15, A - 1.1), (b, s * 1.15, B), .14, LISTRA, 1) if A > 2.2 else None
        o.face([(a, -.8, A - .1), (b, -.8, B - .1), (b, .8, B - .1), (a, .8, A - .1)], [(a + 64, 0), (b + 64, 0), (b + 64, 1.6), (a + 64, 1.6)], LISTRA, 0); o.viga((a, -1.15, A), (a, 1.15, A), .14, METAL, 1); o.caixa((a + b) / 2, 0, .9, .18, (A + B) / 2, (A + B) / 2 + .1, NEON, tom=AMBAR, ext=220)
    for k, x in enumerate(np.linspace(-26, 29, 11)):
        z = f(x); inc = math.atan(21 * 2.1 / 45 * max(0, (x + 14) / 45) ** 1.1); ci, si = math.cos(inc), math.sin(inc); r = 3.0; Q = [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(-.5, math.pi + .5, 11)]; o.M = lambda p, x=x, z=z, ci=ci, si=si: (x + p[0] * ci - p[2] * si, p[1], z + .3 + p[0] * si + p[2] * ci); tromba(o, [(0, a, b) for a, b in Q], lambda t: .42, 6, LISTRA, 2); o.tubo([(.5, a * .88, b * .88) for a, b in Q], .09, NEON, AMBAR, 230, n=4); o.M = None
        if z > 2.4:
            for s in (-1, 1): o.viga((x - 1.5 - z * .10, s * (1.6 + z * .16), -.4), (x, s * 1.3, z - .8), .5, LISTRA, 0, e2=.3); o.viga((x + 1.2, s * (1.6 + z * .16), -.4), (x, s * 1.3, z - .8), .4, LISTRA, 0, e2=.26)
            z > 6 and o.viga((x - .7, -(1.5 + z * .08), z * .5), (x - .7, 1.5 + z * .08, z * .5), .2, LISTRA, 1)
    o.prisma([(-12, -.8), (-8.6, -.8), (-6.4, 0), (-8.6, .8), (-12, .8)], 1.3, 2.9, LISTRA, LISTRA, 1, fundo=METAL, tt=0); lampada(o, L, 0, f(L) + .4, VERMELHO, .5); o.pe(0, 3, 30, 1.5)
def cunha(o, L, W, h0, h1, ext=200, x=0, y=0, g=0, bico=.0, cauda=True):
    """Corpo em flecha: baixo e fino na ponta, alto atrás, com o rabo cortado."""
    m0 = o.M; leva(o, x, y, 0, g); P = [(-L / 2, -bico * W), (L * .30, -W / 2), (L / 2, -W * .22), (L / 2, W * .22), (L * .30, W / 2), (-L / 2, bico * W + .01)]; z = lambda p: h0 + (h1 - h0) * ((p[0] + L / 2) / L) ** 1.25; Q = [(p[0] * .94 + L * .02, p[1] * .70, z(p)) for p in P]; n = len(P)
    for i in range(n): j = (i + 1) % n; l = math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]); l > .05 and o.quadra((*P[i], 0), (*P[j], 0), Q[j], Q[i], LISTRA, 3, ext, uv=((0, 0), (l, 0), (l, Q[j][2]), (0, Q[i][2])), passo=3)
    c = (L * .12, 0, z((L * .12, 0)) + .25); [o.face([Q[i], Q[(i + 1) % n], c], [(q[0] + 64, q[1] + 64) for q in (Q[i], Q[(i + 1) % n], c)], LISTRA, 0) for i in range(n)]; [o.viga(Q[i], Q[i + 1], .14, NEON, AMBAR, 190) for i in (0, 3)]
    if cauda: b = L * .34; o.prisma([(b - L * .22, -.18), (b + L * .10, -.18), (b + L * .10, .18), (b - L * .22, .18)], z((b, 0)) * .8, h1 * 1.75, LISTRA, LISTRA, 2, p2=[(b + L * .02, -.1), (b + L * .12, -.1), (b + L * .12, .1), (b + L * .02, .1)], tt=1); lampada(o, b + L * .08, 0, h1 * 1.75, VERMELHO, .28)
    o.M = m0
@peca("zun_sede", "Torre do disparo", sem=132)
def _(o):
    cunha(o, 24, 13, 2.0, 11, 220); cunha(o, 13, 5, 1.6, 6.4, 210, 3, -7.2, -.30, cauda=False); cunha(o, 13, 5, 1.6, 6.4, 210, 3, 7.2, .30, cauda=False); o.prisma([(3, -1.6), (9.4, -2.3), (10.4, 0), (9.4, 2.3), (3, 1.6), (1.6, 0)], 9.5, 17, LISTRA, LISTRA, 3, 230, p2=[(6.6, -1.5), (11.6, -2), (12.4, 0), (11.6, 2), (6.6, 1.5), (5.4, 0)], tt=0); o.prisma([(5.0, -1.9), (11.8, -2.6), (13, 0), (11.8, 2.6), (5.0, 1.9), (3.6, 0)], 17, 18.6, VIDRO, LISTRA, 6, 240, fundo=METAL, tt=1); o.antena(9, 0, 18.6, 4); o.pe(0, 8, 11, 6); o.pe(8, 18, 4, 2.4)
@peca("zun_hangar", "Hangar de carga", sem=133)
def _(o):
    cunha(o, 12, 8, 1.4, 4.8, 120, cauda=False); o.prisma([(6.04, -2.1), (6.1, -2.1), (6.1, 2.1), (6.04, 2.1)], .1, 3.4, NEON, METAL, AMBAR, 120); o.prisma([(5.6, -2.5), (9, -3), (9, 3), (5.6, 2.5)], .05, .16, LISTRA, LISTRA, 2, tt=2); [o.viga((8.8, s * 2.9, 0), (8.8, s * 2.9, 2), .14, LISTRA, 1) for s in (-1, 1)]; o.pe(0, 4, 5, 3)
@peca("zun_lamina", "Lâmina", sem=134)
def _(o):
    """Moradia de quem tem apólice: andares em lâmina, inclinados no rumo do disparo."""
    for x, y, L, h, k in ((-2.2, -2.3, 8, 9.5, 1.5), (0, 0, 10, 13, 2.2), (-2.6, 2.3, 7.5, 7.6, 1.2)): p = [(x - L / 2, y), (x + L * .2, y - 1), (x + L / 2, y), (x + L * .2, y + 1)]; o.prisma(p, 0, h, LISTRA, LISTRA, 3, 225, p2=[(a * .8 + k + x * .2, (b - y) * .8 + y) for a, b in p], tt=1); o.viga((x + L / 2, y, .2), (x * .2 + (x + L / 2) * .8 + k, y, h + 1.6), .16, NEON, AMBAR, 200)
    o.pe(0, 8, 5, 3)
@peca("zun_capsula", "Contêiner de arremesso", sem=135, inteira=1)
def _(o):
    [o.prisma([(x - .2, -1.1), (x + .2, -1.1), (x + .2, 1.1), (x - .2, 1.1)], 0, .7, METAL, METAL, 1) for x in (-1.4, 1.2)]; tromba(o, [(-2.6, 0, 1.5), (-2.4, 0, 1.5), (1.2, 0, 1.5), (2.2, 0, 1.5), (3.1, 0, 1.5)], [.6, 1.05, 1.05, .8, .12], 12, LISTRA, 1); o.tubo([(-1.7, 0, 1.5), (-1.4, 0, 1.5)], 1.1, LISTRA, 2, n=12); [o.prisma([(-2.7, -.06), (-1.2, -.06), (-1.2, .06), (-2.7, .06)], 2.3, 3.4, LISTRA, LISTRA, 0, p2=[(-2.9, -.05), (-2.2, -.05), (-2.2, .05), (-2.9, .05)])]; lampada(o, .8, 0, 2.5, VERMELHO, .2)

# ================================================================ PENEIRA: o que sobrou das quatro
def pano(o, A, B, C_, D, cai=.7, tom=1, n=6):
    """Correia velha esticada entre quatro pontos, com barriga."""
    A, B, C_, D = [np.array(p, float) for p in (A, B, C_, D)]; f = lambda u, v: tuple((A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C_ * u) * v - np.array((0, 0, cai * math.sin(math.pi * u) * math.sin(math.pi * v)))); malha2(o, f, n, n, CORREIA, tom, 0, (np.linalg.norm(B - A), np.linalg.norm(D - A)), (CORREIA, tom, 40)); [o.viga((p[0] * 1.02, p[1] * 1.02, -.2), (p[0], p[1], p[2] + .3), .13, METAL, 1) for p in (A, B, C_, D)]
for _k, _s in (("a", 1), ("b", 2), ("c", 3)):
    @peca("pen_tenda_" + _k, "Tenda de correia", sem=140 + _s, inteira=1)
    def _(o, _s=_s):
        r = random.Random(_s * 7); w, d = r.uniform(3, 4.4), r.uniform(2.4, 3.4); q = lambda x, y, z: (x + r.uniform(-.5, .5), y + r.uniform(-.5, .5), z + r.uniform(-.4, .5)); pano(o, q(-w / 2, -d / 2, 2.2), q(w / 2, -d / 2, 2.0), q(w / 2, d / 2, 3.0), q(-w / 2, d / 2, 3.2), .6, _s); _s != 2 and pano(o, q(-w * .2, -d * .9, 1.7), q(w * .75, -d * .9, 1.8), q(w * .75, -d * .2, 2.5), q(-w * .2, -d * .2, 2.6), .4, (_s + 1) % 4); [o.caixa(r.uniform(-w * .35, w * .35), r.uniform(-.2, d * .35), r.uniform(.6, 1.3), r.uniform(.5, 1), 0, r.uniform(.5, 1.5), r.choice((CHAPA, TIJOLO, CORREIA)), tom=r.randrange(3), g=r.uniform(-.6, .6)) for _ in range(5)]; lampada(o, 0, 0, 1.9, QUENTE, .3); lampada(o, w * .3, -d * .6, 1.5, AMBAR, .2)
@peca("pen_bueiro", "Casas de bueiro", sem=144, inteira=1)
def _(o):
    """Três anéis de concreto empilhados: cada um é uma casa, e a do alto tem vista."""
    for x, z, g, t in ((-1.62, 1.6, .05, 1), (1.62, 1.6, -.06, 3), (.05, 4.35, .02, 0)):
        c, s = math.cos(g), math.sin(g); n = 20
        for k in range(n):
            a, b = k / n * TAU, (k + 1) / n * TAU; p = lambda r, a, y: (x + r * math.cos(a) * c - y * s, y * c + r * math.cos(a) * s, z + r * math.sin(a)); o.face([p(1.6, a, -2.6), p(1.6, b, -2.6), p(1.6, b, 2.6), p(1.6, a, 2.6)][::-1], [(a * 1.6, 0), (b * 1.6, 0), (b * 1.6, 5.2), (a * 1.6, 5.2)][::-1], CONC, 3); o.face([p(1.32, b, -2.6), p(1.32, a, -2.6), p(1.32, a, 2.6), p(1.32, b, 2.6)][::-1], [(0, 0), (.5, 0), (.5, 5), (0, 5)], CONC, 1); [o.face([p(1.32, a, y), p(1.32, b, y), p(1.6, b, y), p(1.6, a, y)][::i], [(0, 0), (.5, 0), (.5, .3), (0, .3)], CONC, 3) for y, i in ((-2.6, -1), (2.6, 1))]
        yy = -1.5; o.face([(x + 1.3 * math.cos(a), yy, z + 1.3 * math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]], [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 15)[:-1]], CORREIA, t); o.caixa(x + .3, yy - .06, .6, .06, z - .5, z + .3, NEON, tom=QUENTE, ext=200)
    o.viga((-.4, -2.7, 0), (-.3, -2.7, 3.2), .1, METAL, 3); o.viga((.2, -2.7, 0), (.3, -2.7, 3.2), .1, METAL, 3); [o.viga((-.4, -2.7, z), (.25, -2.7, z), .07, METAL, 3) for z in np.arange(.4, 3.2, .45)]; o.prato(.6, 1, 5.9, .7, .4); varal(o, (-3, -2.6, 3), (3, -2.7, 3.2)) if False else None; o.pe(0, 3, 3, 2.4)
@peca("pen_roda", "Roda de peneirar", sem=145, inteira=1)
def _(o):
    """O governo do lugar: quem gira a roda no dia decide o dia."""
    R = 5.6; cz = 6.2; T = lambda a, r, y: (r * math.cos(a), y, cz + r * math.sin(a)); n = 24
    for y in (-1.3, 1.3): tromba(o, [T(k / n * TAU, R, y) for k in range(n + 1)], lambda t: .24, 6, METAL, 1, tampa=False); [o.viga((0, y, cz), T(k / 8 * TAU, R, y), .2, METAL, 3 if k % 2 else 1) for k in range(8)]
    for k in range(n): a = k / n * TAU; q = [T(a, R - .7, -1.3), T(a + .16, R + .35, -1.3), T(a + .16, R + .35, 1.3), T(a, R - .7, 1.3)]; chapa2(o, q, [(0, 0), (1, 0), (1, 2.6), (0, 2.6)], CORREIA if k % 3 else CHAPA, k % 4)
    for k in range(n): a, b = k / n * TAU, (k + 1) / n * TAU; chapa2(o, [T(a, R - .8, -1.3), T(b, R - .8, -1.3), T(b, R - .8, 1.3), T(a, R - .8, 1.3)], [(k, 0), (k + 1, 0), (k + 1, 2.6), (k, 2.6)], GRADE, 0)
    o.tubo([(0, -2.6, cz), (0, 2.6, cz)], .5, METAL, 1, n=10); [o.viga((s * 3.6, y, -.3), (0, y, cz), .36, TIJOLO if False else METAL, 1) for s in (-1, 1) for y in (-2.3, 2.3)]; tromba(o, curva([(-8.5, 0, 10.2), (-5, 0, 11.8), (-1, 0, 12.2)], 5), lambda t: .4, 8, CHAPA, 1); [o.viga((x, y, -.2), (x, y * .4, 11), .2, METAL, 3) for x in (-7,) for y in (-1.2, 1.2)]; o.torno([(3.6, 0), (2.4, .8), (0, 1.4)], 14, 1, 0, REJEITO, 1); [cristal(o, o.r.uniform(-1, 3), o.r.uniform(-1.4, 1.4), .8, .5, .1, .2, .1) for _ in range(7)]; [lampada(o, *T(k / 6 * TAU, R + .1, -1.6), QUENTE, .3) for k in range(6)]; o.pe(0, 11, 5, 2)
@peca("pen_torre", "Torre remendada", sem=146, inteira=1)
def _(o):
    z = 0; g = 0
    for k in range(6): w, d, h = 4.2 - k * .4 + o.r.uniform(-.4, .4), 3.6 - k * .3, o.r.uniform(1.6, 2.3); g += o.r.uniform(-.35, .35); n = o.r.choice((4, 5, 6)); x, y = o.r.uniform(-.4, .4), o.r.uniform(-.4, .4); p = mov([(a * w / 4.2, b * d / 4.2) for a, b in reg(n, 2.5, g)], x, y); m, t = o.r.choice(((CHAPA, 0), (CHAPA, 3), (TIJOLO, 1), (OXIDO, 1), (CORREIA, 2), (JANELA, 2))); o.prisma(p, z, z + h, m, CHAPA, t, 170, p2=[(a * .94, b * .94) for a, b in p]); o.caixa(x + .3, y - d * .42, .8, .3, z + .5, z + 1.3, NEON, tom=QUENTE, ext=190, g=g * .3); k % 2 and pano(o, (x - 1, y - d * .5, z + h), (x + 1.4, y - d * .5, z + h), (x + 1.6, y - d * .5 - 1.6, z + h - .7), (x - 1.2, y - d * .5 - 1.6, z + h - .7), .2, k % 4, 3) if False else None; z += h
    o.antena(.3, 0, z, 4); o.prato(-.8, .4, z, .9, .7); o.viga((-1, 0, z), (-1.8, .3, z + 3), .12, METAL, 1); o.pe(0, 8, 2, 2)
@peca("pen_casco", "Casco de vagão", sem=147, inteira=1)
def _(o):
    """Vagão da Arroba, virado de boca para baixo. Mora uma família e uma dívida."""
    a, b = ret(6.4, 3.6), ret(5.2, 2.5); o.prisma(a, 0, 2.6, OXIDO, OXIDO, 1, p2=b); [o.tubo([(x, y - .1, 2.9), (x, y + .1, 2.9)], .5, METAL, 1, n=10) for x in (-1.6, 1.6) for y in (-.9, .9)]; o.caixa(0, 0, 4.6, .4, 2.6, 2.9, METAL, tom=1); o.caixa(-.6, -1.66, 1, .3, 0, 1.7, CORREIA, tom=2); o.caixa(1.4, -1.6, .9, .3, .8, 1.5, NEON, tom=QUENTE, ext=200); o.tubo([(2, .4, 2.5), (2, .4, 4.2)], .18, METAL, 1); o.fumo(2, .4, 4.2, .35, 1); o.pe(0, 2.5, 3, 1.6)

# ================================================================ VILA DEITADA: tudo no chão, virado para o mesmo lado (local: o topo aponta para -y)
def deita(o, ang, z=0): c, s = math.cos(ang), math.sin(ang); o.M = lambda p: (p[0], p[1] * c - p[2] * s, z + p[1] * s + p[2] * c)
def predio_deitado(o, W, D, H, ang, z, cor, quebra):
    deita(o, ang, z); n = int(H / 1.8)
    for k in range(n):
        w = W * (1 - (.35 if k >= n - quebra else 0) * o.r.random()); x = -(W - w) / 2 * o.r.choice((-1, 1)); o.caixa(x, 0, w, D, k * 1.8, k * 1.8 + 1.6, JANELA, CONC, tom=cor, ext=6 if k != 2 else 40, fundo=True, tt=3); o.caixa(x, 0, w + .3, D + .3, k * 1.8 + 1.6, k * 1.8 + 1.8, CONC, tom=3, fundo=True); [o.caixa(x + (i - 1) * w * .32, -D / 2 - .45, w * .2, .9, k * 1.8 + .1, k * 1.8 + .7, CONC, tom=2, fundo=True) for i in range(3) if o.r.random() < .75]
    for _ in range(9): x, y = o.r.uniform(-W / 2, W / 2), o.r.uniform(-D / 2, D / 2); o.viga((x, y, n * 1.8 - .3), (x + o.r.uniform(-.7, .7), y + o.r.uniform(-.7, .7), n * 1.8 + o.r.uniform(.6, 1.8)), .07, METAL, 1)
    o.M = None
@peca("tom_predio_a", "Prédio deitado", sem=151, inteira=1)
def _(o):
    predio_deitado(o, 8, 5.4, 21, 1.36, 2.2, 3, 3); centra(o); o.caixa(0, 10.6, 9.5, 5, -.4, .5, CONC, tom=3, g=.06); [o.caixa(o.r.uniform(-5, 5), o.r.uniform(-12, 11), o.r.uniform(.6, 2), o.r.uniform(.5, 1.6), -.2, o.r.uniform(.3, 1), CONC, tom=o.r.choice((2, 3)), g=o.r.uniform(0, 3)) for _ in range(22)]; duna(o, -3.4, 2, 4, 9, 1.6, 0); duna(o, 4.4, -4, 3, 7, 1.2, 0); o.pe(0, 4, 4, 10)
@peca("tom_predio_b", "Prédio encostado", sem=152, inteira=1)
def _(o): predio_deitado(o, 6.4, 4.6, 14.4, .72, 1.4, 2, 2); centra(o); o.caixa(0, 5.4, 7.6, 4.4, -.4, .8, CONC, tom=3, g=-.05); [o.caixa(o.r.uniform(-4, 4), o.r.uniform(-6, 6), o.r.uniform(.6, 1.8), o.r.uniform(.5, 1.5), -.2, o.r.uniform(.3, .9), CONC, tom=2, g=o.r.uniform(0, 3)) for _ in range(14)]; duna(o, 1, -5.4, 5, 3, 1.5, 0); o.pe(0, 9, 3, 6)
@peca("tom_casa", "Casa empurrada", sem=153, inteira=1)
def _(o):
    k = .42; o.M = lambda p: (p[0], p[1] - max(0, p[2]) * k, p[2] * .93); o.caixa(0, 1, 6, 5, -.3, 2.4, TIJOLO, tom=3); o.caixa(-1.4, -1.55, 1, .1, .1, 1.8, VAO); o.caixa(1.2, -1.55, 1.3, .1, .8, 1.7, VAO); o.M = lambda p: (p[0] + .3, p[1] - 2.2 - p[2] * .3, p[2] * .9 + (p[1]) * .12); [chapa2(o, [(-3.6, 1 + s * 3.2, 2.2), (3.6, 1 + s * 3.2, 2.2), (3.6, 1, 4), (-3.6, 1, 4)][::s], [(0, 0), (7.2, 0), (7.2, 3.6), (0, 3.6)], CHAPA, 0) for s in (-1, 1)]; o.M = None; [o.caixa(o.r.uniform(-3, 3), o.r.uniform(-6, -2.6), o.r.uniform(.4, 1.2), o.r.uniform(.3, .9), -.1, .4, TIJOLO, tom=3, g=o.r.uniform(0, 3)) for _ in range(9)]; duna(o, 0, 3.8, 4, 2, 1.3, 0); o.pe(0, 3, 3, 3)
@peca("tom_poste", "Poste caído", sem=154, inteira=1, raso=1)
def _(o): o.tubo([(0, 4, .5), (0, 0, .36), (.1, -4.2, .2)], .16, CONC, 3, n=7); [o.viga((-1, y, .4), (1, y + .15, .3), .12, METAL, 1) for y in (-3.6, -2.9)]; o.tubo(curva([(-.9, -3.6, .4), (-1.6, -5.4, .1), (-.6, -7, .06)], 4), .04, METAL, 4, n=4); o.caixa(0, 4.3, .8, .8, -.2, .5, CONC, tom=2, g=.3)
@peca("tom_vagoes", "Trem descarrilado", sem=155, inteira=1)
def _(o):
    for x, y, g, inc, t in ((-7.4, 1.4, .16, .12, 2), (-.3, -.6, -.34, 1.15, 2), (7.2, .8, .30, .4, 2)): c, s = math.cos(g), math.sin(g); ci, si = math.cos(inc), math.sin(inc); o.M = lambda p, x=x, y=y, c=c, s=s, ci=ci, si=si: (lambda a, b, d: (x + c * a - s * b, y + s * a + c * b, .7 + si * .9 + d))(p[0], p[1] * ci - p[2] * si, p[1] * si + p[2] * ci); q = [(-3.4, -1.1), (3.4, -1.1), (3.4, 1.1), (-3.4, 1.1)]; o.prisma(q, 0, 2.3, CHAPA, CHAPA, t, p2=[(a, b * .84) for a, b in q], fundo=METAL); o.caixa(0, 0, 6.7, .1, 0, 0, METAL) if False else None; [o.caixa(a, sy * 1.06, .9, .14, 1.0, 1.8, VAO) for a in (-2.4, -1.2, 0, 1.2, 2.4) for sy in (-1, 1)]; [o.tubo([(a, -.9, -.2), (a, .9, -.2)], .42, METAL, 1, n=9) for a in (-2.2, 2.2)]; o.M = None
    duna(o, -1, 2.6, 9, 2, 1.2, .1); o.pe(0, 2.6, 10, 1.6)
@peca("tom_arvore", "Tronco queimado", sem=156, inteira=1, raso=1)
def _(o):
    tromba(o, curva([(0, 3.4, .5), (.2, 1, .7), (0, -1.4, .6), (.4, -3.4, .4)], 4), lambda t: .36 - .24 * t, 7, ROCHA, 2); [tromba(o, curva([(0, y, .6), (s * .8, y - .9, 1), (s * 1.5, y - 2, .8)], 3), lambda t: .15 - .11 * t, 5, ROCHA, 2) for y, s in ((1, 1), (.2, -1), (-1, 1), (-1.6, -1))]; [tromba(o, [(0, 3.4, .5), (math.cos(a) * .8, 3.9, .5 + math.sin(a) * .8)], [.2, .03], 5, ROCHA, 2) for a in np.linspace(0, TAU, 7)[:-1]]
@peca("tom_cofre", "O banco", sem=157, inteira=1)
def _(o):
    """Tudo em volta caiu. O cofre, não."""
    [o.caixa(x, y, w, d, -.2, h, CONC, tom=3, g=g) for x, y, w, d, h, g in ((-3.6, 0, .5, 6, 1.5, .02), (3.4, -.6, .5, 4.6, .9, -.04), (0, 3, 6.6, .5, 2.2, 0))]; o.caixa(0, 0, 7.6, 6.6, -.3, .16, CONC, PINTA, tom=3, tt=1); o.torno([(2.0, .1), (2.0, 3.2), (1.8, 3.5), (0, 3.6)], 24, .4, .6, METAL, 3); [o.torno([(2.06, z), (2.06, z + .2)], 24, .4, .6, COBRE, 2) for z in (.5, 1.7, 2.9)]; o.M = lambda q: (.4 + q[0], -1.3 - q[2], 1.6 + q[1]); o.torno([(1.15, 0), (1.15, .35), (.95, .4), (0, .42)], 20, mat=METAL, tom=5); [o.viga((0, 0, .5), (.7 * math.cos(a), .7 * math.sin(a), .5), .09, COBRE, 2) for a in np.linspace(0, TAU, 6)[:-1]]; o.M = None; [o.caixa(o.r.uniform(-3, 3), o.r.uniform(-6, -3), .9, .7, -.1, .4, CONC, tom=2, g=o.r.uniform(0, 3)) for _ in range(7)]; o.pe(0, 3.4, 2, 2)
# longe, na mesma direção: a silhueta do bairro caído
@peca("fundo_imp_vidro", "Vidro ao longe", sem=161)
def _(o): [lamina_(o, o.r.uniform(-26, 26), o.r.uniform(-5, 5), o.r.uniform(3, 11), o.r.uniform(2, 5), o.r.uniform(-.6, .6), o.r.uniform(-.2, .4)) for _ in range(26)]; [rocha(o, (o.r.uniform(-28, 28), o.r.uniform(-5, 7), .4), np.array([3, 2.4, 2.4]) * o.r.uniform(.6, 1.6), k, 2, ROCHA, 1) for k in range(8)]
