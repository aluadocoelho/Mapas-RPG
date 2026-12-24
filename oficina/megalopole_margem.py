# As faixas de fora da megalópole (T-062): do lado de lá da ponte, periferia, franja e as ruínas do areal.
# Entra sozinho quando oficina/megalopole.py roda. Mesmas regras: um quadrado = 1,5 m, frente para -y, malha leve de nascença.
import math
import numpy as np
from megalopole import *
from megalopole import Obra, A

# ---------------------------------------------------------------- elementos destas faixas
def parede(o, a, b, z0, h, n, m, mat, tom=0, ext=0, falta=None, e=.22, topo=None):
    """Parede fina de a até b repartida em n x m; falta(i, j) tira o pedaço. Serve para muro roído, vão de janela e ruína."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); t = d / L; nr = np.array([t[1], -t[0]]) * e / 2; tem = lambda i, j: 0 <= i < n and 0 <= j < m and not (falta and falta(i, j)); P = lambda i, j, f: (*(a + d * i / n + nr * f), z0 + h * j / m)
    for i in range(n):
        for j in range(m):
            if not tem(i, j): continue
            u = [(L * x / n, z0 + h * y / m) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; o.face([P(i, j, 1), P(i + 1, j, 1), P(i + 1, j + 1, 1), P(i, j + 1, 1)], u, mat, tom, ext); o.face([P(i + 1, j, -1), P(i, j, -1), P(i, j + 1, -1), P(i + 1, j + 1, -1)], [u[1], u[0], u[3], u[2]], mat, tom, ext); q = [(0, 0), (e, 0), (e, 1), (0, 1)]
            if not tem(i, j + 1): o.face([P(i, j + 1, 1), P(i + 1, j + 1, 1), P(i + 1, j + 1, -1), P(i, j + 1, -1)], q, topo or CONC, 3)
            if j and not tem(i, j - 1): o.face([P(i, j, -1), P(i + 1, j, -1), P(i + 1, j, 1), P(i, j, 1)], q, topo or CONC, 3)
            if not tem(i + 1, j): o.face([P(i + 1, j, 1), P(i + 1, j, -1), P(i + 1, j + 1, -1), P(i + 1, j + 1, 1)], q, topo or CONC, 3)
            if not tem(i - 1, j): o.face([P(i, j, -1), P(i, j, 1), P(i, j + 1, 1), P(i, j + 1, -1)], q, topo or CONC, 3)
def piso(o, x0, y0, x1, y1, z, n, m, falta=None, e=.25, mat=CONC, tom=3):
    """Laje repartida, com buracos."""
    tem = lambda i, j: 0 <= i < n and 0 <= j < m and not (falta and falta(i, j)); X = lambda i: x0 + (x1 - x0) * i / n; Y = lambda j: y0 + (y1 - y0) * j / m
    for i in range(n):
        for j in range(m):
            if not tem(i, j): continue
            c = [(X(i), Y(j)), (X(i + 1), Y(j)), (X(i + 1), Y(j + 1)), (X(i), Y(j + 1))]; uv = [(p[0] + 32, p[1] + 32) for p in c]; o.face([(*p, z) for p in c], uv, mat, tom); o.face([(*p, z - e) for p in c[::-1]], uv[::-1], CONC, tom)
            for k, (di, dj) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                if not tem(i + di, j + dj): p, q = c[k], c[(k + 1) % 4]; o.face([(*p, z - e), (*q, z - e), (*q, z), (*p, z)], [(0, 0), (1, 0), (1, e), (0, e)], CONC, tom)
def duna(o, x, y, rx, ry, h, g=0, n=12):
    """Areia encostada: um monte baixo que some no chão."""
    c, s = math.cos(g), math.sin(g); an = [(1, 0), (.72, .38), (.4, .78), (0, 1)]; w = [1 + .16 * math.sin(k * 2.1 + x) for k in range(n)]
    P = lambda r, k, z: (x + c * rx * r * w[k % n] * math.cos(k / n * TAU) - s * ry * r * w[k % n] * math.sin(k / n * TAU), y + s * rx * r * w[k % n] * math.cos(k / n * TAU) + c * ry * r * w[k % n] * math.sin(k / n * TAU), z * h - .04)
    for (r0, z0), (r1, z1) in zip(an, an[1:]):
        for k in range(n): q = [P(r0, k, z0), P(r0, k + 1, z0), P(r1, k + 1, z1), P(r1, k, z1)]; q = q if r1 else q[:3]; o.face(q, [(p[0] + 32, p[1] + 32) for p in q], AREIA)
def ferros(o, x, y, z, n=5, r=.4):
    for _ in range(n): a, b = o.r.uniform(-r, r), o.r.uniform(-r, r); o.viga((x + a, y + b, z - .1), (x + a * 1.7, y + b * 1.7, z + o.r.uniform(.4, 1.1)), .05, METAL, 0)
def trelica(o, a, b, w, e=.12, n=6, mat=METAL, tom=1, lad=4, w2=None):
    """Mastro de treliça de a até b (em pé ou quase)."""
    a, b = np.array(a, float), np.array(b, float); w2 = w if w2 is None else w2; C = lambda t, k: a + (b - a) * t + np.array([math.cos((k + .5) / lad * TAU), math.sin((k + .5) / lad * TAU), 0]) * (w + (w2 - w) * t) * .707
    for k in range(lad): o.viga(C(0, k), C(1, k), e, mat, tom)
    for i in range(n):
        for k in range(lad):
            o.viga(C(i / n, k), C((i + 1) / n, k + (1 if i % 2 else -1)), e * .6, mat, tom)
            if i: o.viga(C(i / n, k), C(i / n, k + 1), e * .6, mat, tom)
def telhado(o, x, y, w, d, z, h, mat=CHAPA, tom=0, bei=.3, eixo='x', empena=TIJOLO, et=0):
    """Duas águas. eixo: para onde corre a cumeeira."""
    a, b = w / 2 + bei, d / 2 + bei; k = h * bei / ((d if eixo == 'x' else w) / 2)
    if eixo == 'x':
        for s in (1, -1): p = [(x - a * s, y - b * s, z - k), (x + a * s, y - b * s, z - k), (x + a * s, y, z + h), (x - a * s, y, z + h)]; L = math.hypot(b, h + k); o.quadra(*p, mat, tom, uv=((0, 0), (2 * a, 0), (2 * a, L), (0, L)), passo=4); o.face([(q[0], q[1], q[2] - .1) for q in p[::-1]], [(0, 0)] * 4, METAL, 1)
        for s in (1, -1): X = x + w / 2 * s; q = [(X, y - d / 2 * s, z), (X, y + d / 2 * s, z), (X, y, z + h)]; o.face(q, [(0, z), (d, z), (d / 2, z + h)], empena, et)
    else:
        for s in (1, -1): p = [(x + a * s, y - b * s, z - k), (x + a * s, y + b * s, z - k), (x, y + b * s, z + h), (x, y - b * s, z + h)]; L = math.hypot(a, h + k); o.quadra(*p, mat, tom, uv=((0, 0), (2 * b, 0), (2 * b, L), (0, L)), passo=4); o.face([(q[0], q[1], q[2] - .1) for q in p[::-1]], [(0, 0)] * 4, METAL, 1)
        for s in (1, -1): Y = y - d / 2 * s; q = [(x - w / 2 * s, Y, z), (x + w / 2 * s, Y, z), (x, Y, z + h)]; o.face(q, [(0, z), (w, z), (w / 2, z + h)], empena, et)
def chamine(o, x, y, z0, z1, r=.8, tom=0, acesa=True, r2=None):
    r2 = r2 or r * .72; k = z1 - z0; o.torno([(r * 1.25, z0), (r * 1.25, z0 + k * .08), (r, z0 + k * .1), (r2, z1 - .8), (r2 * 1.22, z1 - .7), (r2 * 1.22, z1), (r2 * .85, z1), (r2 * .8, z1 - .7)], 12, x, y, TIJOLO, tom); o.torno([(r2 * .8, z1 - .7), (0, z1 - .7)], 12, x, y, VAO, 2 if acesa else 0, 200); o.fumo(x, y, z1, r2 * 1.1, 1)
def varal(o, a, b):
    a, b = np.array(a, float), np.array(b, float); o.viga(a, b, .03, METAL, 4); t = (b - a) / np.linalg.norm(b - a); n = int(np.linalg.norm(b - a) / .7)
    for i in range(n):
        if o.r.random() < .75: p = a + (b - a) * (i + .3) / n; q = p + t * .42; h = o.r.uniform(.4, .75); f = [tuple(p - [0, 0, h]), tuple(q - [0, 0, h]), tuple(q), tuple(p)]; k = o.r.randrange(5); u = [(.1, 0), (.3, 0), (.3, h), (.1, h)]; o.face(f, u, LONA, k); o.face(f[::-1], u, LONA, k)
def toldo(o, x, y, z, w, sai, tom, nx=0, ny=-1):
    t = np.array([-ny, nx]); n = np.array([nx, ny]); c = np.array([x, y]); p = lambda u, f, v: (*(c + t * u + n * f), z + v); f = [p(-w / 2, sai, -.45), p(w / 2, sai, -.45), p(w / 2, 0, 0), p(-w / 2, 0, 0)]; u = [(0, 0), (w, 0), (w, sai), (0, sai)]; o.face(f, u, LONA, tom); o.face(f[::-1], u[::-1], LONA, tom)
def valvula(o, x, y, z, nx=0, ny=-1, r=.28): t = (-ny, nx); o.tubo([(x + r * math.cos(k / 8 * TAU) * t[0], y + r * math.cos(k / 8 * TAU) * t[1], z + r * math.sin(k / 8 * TAU)) for k in range(9)], .05, PINTA, 4, n=4, tampa=False)

# ================================================================ DO LADO DE LÁ
@obra("baixa_pilha", "Casas empilhadas", "ponte", sem=31)
def _(o):
    """Quatro casas de épocas diferentes, uma sentada no ombro da outra."""
    r = o.r; o.prisma(ret(8, 7), 0, 2.3, TIJOLO, LAJE, 2); o.prisma(ret(5.6, .3, cy=-3.5), .1, 1.9, VIDRO, None, 6, 200); toldo(o, -1.4, -3.62, 2.1, 2.6, 1.3, 2); toldo(o, 1.5, -3.62, 2.1, 2.4, 1.2, 0)
    B = [(.2, 0, 7.4, 6.4, 2.3, 5.2, .0, JANELA, 2, 170), (-.7, .3, 6.4, 6.6, 5.2, 8.0, .07, TIJOLO, 0, 0), (.9, -.4, 5.6, 5.4, 8.0, 11.2, -.1, JANELA, 3, 200), (.1, .5, 4.4, 4.6, 11.2, 13.6, .13, TIJOLO, 3, 0)]
    for k, (x, y, w, d, a, b, g, m, t, e) in enumerate(B):
        p = mov(gir(ret(w, d), g), x, y); o.prisma(p, a, b, m, LAJE, t, e, fundo=METAL); o.faixa(p, a - .05, .24, .14, COBRE if k % 2 else CONC, 1 if k % 2 else 3)
        if m == TIJOLO:
            for i in range(4):
                c, s = math.cos(g), math.sin(g)
                for f in (-1, 1): u, v = -w / 2 + (i + .5) * w / 4, f * (d / 2 + .02); o.caixa(x + c * u - s * v, y + s * u + c * v, .75, .12, a + .8, b - .55, VAO, tom=[2, 7, 3, 7][(i + k) % 4], ext=170 if r.random() < .75 else 20, g=g)
    telhado(o, .1, .5, 4.4, 4.6, 13.6, 2.2, CHAPA, 0, .4, 'x', TIJOLO, 3); chamine(o, 1.5, 1.6, 13.5, 17.4, .42, 0)
    o.tubo([(3.95, 1.8, 0), (3.95, 1.8, 6.4), (4.2, 1.8, 7), (4.2, 1.8, 12.6), (3.2, 1.8, 13.3)], .22, COBRE, 0); o.tubo([(-4.25, 2.6, 0), (-4.25, 2.6, 9), (-3.4, 2.6, 9.7)], .3, COBRE, 1); valvula(o, 4.2, 1.5, 3)
    o.caixa(-2.5, -4.0, 2.6, 1.1, 5.25, 5.4, GRADE, METAL, fundo=True); parede(o, (-3.8, -4.55), (-1.2, -4.55), 5.4, .7, 1, 1, GRADE, e=.05); varal(o, (-4.4, -3.6, 8.4), (3, -3.9, 8.7)); o.ar(-2.4, 2.2, 8.0, 1.1); o.lamina(-3.6, -2.4, 2.9, -1, 0, 1.2, 5.2, 19); o.placa(1.4, -3.35, 5.4, 0, -1, 3.4, 1.7, 29, fora=.25); o.fumo(-3.4, 2.6, 9.8, .5, 0); o.pe(0, 8, 4.2, 3.8); o.pe(8, 14, 3, 3)

@obra("baixa_oficina", "Fundição", "ponte", sem=32)
def _(o):
    w, d = 14, 10; p = ret(w, d); o.prisma(p, 0, 4.6, TIJOLO, LAJE, 0); o.nervuras(p, 0, 4.7, 2.3, .22, .5, TIJOLO, 2)
    for i in range(6):
        for f in (-1, 1): o.caixa(-5.8 + i * 2.33, f * 5.02, 1.3, .1, 1.1, 3.9, VAO, tom=2, ext=230 if (i + f) % 3 else 90)
    for k in range(4):
        x = -7 + k * 3.5; q = [(x, -d / 2), (x + 3.5, -d / 2), (x + 3.5, d / 2), (x, d / 2)]; h = 1.9
        o.quadra((x + 3.5, -5, 4.6), (x + 3.5, 5, 4.6), (x + 3.5, 5, 4.6 + h), (x + 3.5, -5, 4.6 + h), ESTUFA, 1, 210); L = math.hypot(3.5, h); o.quadra((x, 5, 4.6), (x, -5, 4.6), (x + 3.5, -5, 4.6 + h), (x + 3.5, 5, 4.6 + h), CHAPA, 4 if k % 2 else 0, uv=((0, 0), (10, 0), (10, L), (0, L)))
        o.face([(x, -5, 4.6), (x + 3.5, -5, 4.6), (x + 3.5, -5, 4.6 + h)], [(0, 4.6), (3.5, 4.6), (3.5, 6.5)], TIJOLO); o.face([(x + 3.5, 5, 4.6), (x, 5, 4.6), (x + 3.5, 5, 4.6 + h)], [(0, 4.6), (3.5, 4.6), (0, 6.5)], TIJOLO)
    chamine(o, -4.2, 6.6, 0, 21, 1.25, 0); chamine(o, .4, 6.6, 0, 17.4, 1.05, 2); o.tubo([(-4.2, 6.6, 8.5), (-4.2, 4.2, 8.5), (-4.2, 4.2, 5)], .42, COBRE, 1); o.tubo([(.4, 6.6, 7.6), (.4, 4, 7.6), (.4, 4, 5)], .36, COBRE, 0)
    o.torno([(1.5, 0), (1.5, 4.2), (1.2, 5), (0, 5.4)], 14, 5, 6.9, COBRE, 0); o.tubo([(5, 6.9, 5.2), (5, 6.9, 6.6), (3, 6.9, 6.6), (3, 4.5, 6.6)], .24, COBRE, 2); o.caixa(0, -5.4, 3.4, .9, 0, .3, CONC); o.placa(0, -5.1, 3.2, 0, -1, 4.4, 2.2, 41, fora=.25); o.caixa(-7.6, 0, 1.2, 5, 0, 2.2, CHAPA, tom=2); o.pe(0, 6.5, 7, 7.6)

@obra("baixa_estufa", "Cúpula de algas", "ponte", sem=33)
def _(o):
    """A comida do bairro: tanque de algas aceso dia e noite."""
    R = 6.2; o.torno([(R + .7, 0), (R + .7, .5), (R + .2, .7), (R, 2.8), (R + .35, 2.9), (R + .35, 3.3), (R - .2, 3.3)], 20, mat=TIJOLO, tom=2); pr = [(R - .2 if k == 0 else (R - .2) * math.cos(k / 6 * TAU / 4), 3.3 + 5.6 * math.sin(k / 6 * TAU / 4)) for k in range(6)] + [(1.1, 8.85)]; o.torno(pr, 20, mat=ESTUFA, tom=0, ext=235)
    for k in range(10): a = k / 10 * TAU; o.tubo([(r * 1.012 * math.cos(a), r * 1.012 * math.sin(a), z) for r, z in pr], .1, COBRE, 3 if k % 2 else 0, n=4, tampa=False)
    o.torno([(4.52, 7.2), (4.62, 7.35), (4.5, 7.45)], 20, mat=COBRE, tom=0); o.torno([(1.3, 8.7), (1.3, 9.8), (1.7, 9.9), (1.2, 10.7), (0, 11.2)], 12, mat=COBRE, tom=0); o.tubo([(0, 0, 11), (0, 0, 13.4)], .12, METAL, 1)
    for k in range(8):
        a = (k + .5) / 8 * TAU; c, s = math.cos(a), math.sin(a); o.caixa(c * (R + .05), s * (R + .05), .16, 1.3, .9, 2.3, VAO, tom=3, ext=150, g=a)
    for a in (.5, 2.3, 4.1): c, s = math.cos(a), math.sin(a); o.torno([(.9, 0), (.9, 3.6), (.6, 4.2), (0, 4.4)], 12, c * 8.1, s * 8.1, COBRE, 3); o.tubo([(c * 8.1, s * 8.1, 4.2), (c * 8.1, s * 8.1, 5.2), (c * 6.6, s * 6.6, 5.2), (c * 5.4, s * 5.4, 5)], .22, COBRE, 2)
    o.caixa(0, -R - .8, 2.6, 1.8, 0, 2.4, TIJOLO, LAJE, tom=2); o.caixa(0, -R - 1.72, 1.4, .1, .1, 1.9, VAO, tom=3, ext=220); o.fumo(0, 0, 11.2, .9, 2); o.pe(0, 9, 7, 7)

@obra("baixa_gas", "Gasômetro", "ponte", sem=34)
def _(o):
    R = 5; o.torno([(R + .6, 0), (R + .6, .6), (R, .6)], 20, mat=TIJOLO, tom=1); o.torno([(R - .3, .6), (R - .3, 8.2), (R - .1, 8.3), (R - .1, 8.6), (R * .5, 9.4), (0, 9.7)], 20, mat=CHAPA, tom=0)
    for k in range(10):
        a, b = k / 10 * TAU, (k + 1) / 10 * TAU; P = lambda t, z: (R * 1.06 * math.cos(t), R * 1.06 * math.sin(t), z); o.viga(P(a, .5), P(a, 13.4), .28, METAL, 1)
        for z in (4.6, 9, 13.3): o.viga(P(a, z), P(b, z), .2, METAL, 1)
        o.viga(P(a, 9), P(b, 13.3), .1, METAL, 1); o.viga(P(b, 9), P(a, 13.3), .1, METAL, 1); o.viga(P(a, 4.6), P(b, 9), .1, METAL, 1); o.caixa(*P(a, 0)[:2], .2, .2, 13.4, 13.65, NEON, tom=AMBAR, ext=230)
    o.tubo([(0, -5.2, 1), (0, -6.6, 1), (3.4, -6.6, 1), (3.4, -6.6, 0)], .34, COBRE, 1); valvula(o, 1.4, -7, 1); o.caixa(-3.4, -6.6, 2.6, 2, 0, 2.6, TIJOLO, LAJE, tom=0); o.caixa(-3.4, -7.62, .8, .08, .1, 1.8, VAO, tom=7, ext=200); o.pe(0, 13.4, 5.5, 5.5)

@obra("baixa_mercado", "Mercado de ferro", "ponte", sem=35)
def _(o):
    """Galeria de vidro sobre arcos; o chão fica livre para a mesa jogar."""
    L, W = 18, 10; n = 6; arco = [(W / 2 * math.cos(t), 3.6 + 3.6 * math.sin(t)) for t in [math.pi * k / 8 for k in range(9)]]
    for i in range(n + 1):
        x = -L / 2 + i * L / n
        for s in (-1, 1): o.torno([(.34, 0), (.34, .4), (.17, .6), (.15, 3.2), (.32, 3.6)], 8, x, s * W / 2, COBRE, 3)
        o.tubo([(x, y, z) for y, z in arco], .16, METAL, 1, n=5, tampa=False)
    for i in range(n):
        x0, x1 = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n
        for (y0, z0), (y1, z1) in zip(arco, arco[1:]):
            if (i * 5 + int(y0 * 2)) % 11 == 0: continue
            l = math.hypot(y1 - y0, z1 - z0); q = [(x0, y0, z0), (x0, y1, z1), (x1, y1, z1), (x1, y0, z0)]; u = [(0, 0), (0, l), (3, l), (3, 0)]; o.face(q, u, ESTUFA, 1, 120); o.face(q[::-1], u[::-1], ESTUFA, 1, 200)
    for s in (-1, 1): o.viga((-L / 2, s * W / 2, 3.6), (L / 2, s * W / 2, 3.6), .26, METAL, 1); o.viga((-L / 2, s * W / 2, 3.2), (L / 2, s * W / 2, 3.2), .1, NEON, QUENTE, 200)
    o.viga((-L / 2, 0, 7.3), (L / 2, 0, 7.3), .3, METAL, 1)
    for i in range(7):
        for s in (-1, 1): x = -7.5 + i * 2.5; o.caixa(x, s * 3.3, 1.9, 1, 0, .8, CHAPA, LONA, tom=(i * 3 + s) % 5); toldo(o, x, s * 3.9, 2, 2.1, 1.7, (i + (s > 0)) % 4, 0, -s); o.viga((x - 1, s * 3.9, 0), (x - 1, s * 3.9, 2), .06); o.viga((x + 1, s * 3.9, 0), (x + 1, s * 3.9, 2), .06); o.caixa(x, s * 2.9, .16, .16, 1.75, 1.95, NEON, tom=[QUENTE, AMBAR, ACIDO][i % 3], ext=240)
    o.placa(-L / 2, 0, 4.6, -1, 0, 5, 2.5, 6, fora=.3); o.placa(L / 2, 0, 4.6, 1, 0, 5, 2.5, 15, fora=.3); o.pe(3, 7.4, 9, 5)

@obra("baixa_pulmao", "Pulmão", "ponte", sem=36)
def _(o):
    """O respiradouro do bairro: puxa o ar ruim e sopra para cima. Marco que se vê de longe."""
    b = reg(8, 6.4, TAU / 16); o.prisma(b, 0, 3, TIJOLO, LAJE, 2); o.nervuras(b, 0, 3.2, 1.6, .2, .4, TIJOLO, 1)
    for k in range(8): a = k / 8 * TAU; o.caixa(5.95 * math.cos(a), 5.95 * math.sin(a), .12, 2.6, .6, 2.4, VAO, tom=3, ext=200, g=a)
    c = reg(8, 4.9, TAU / 16); t = reg(8, 3.5, TAU / 16); o.prisma(c, 3, 22, TIJOLO, None, 0, p2=t); o.nervuras(c, 3, 22, 9, .25, .7, COBRE, 1, p2=t)
    for z in (8, 13.4, 18.6): f = (z - 3) / 19; q = reg(8, 4.9 + (3.5 - 4.9) * f, TAU / 16); o.faixa(q, z, .5, .3, COBRE, 0); o.anel(q, z + .6, ACIDO, .14, .16)
    o.torno([(3.5, 22), (5.2, 24.4), (5.2, 26.4), (4.9, 26.4), (4.7, 24.6)], 20, mat=COBRE, tom=0); o.torno([(4.7, 24.6), (0, 24.6)], 20, mat=VAO, tom=3, ext=210)
    for k in range(7): a = k / 7 * TAU; d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); q = [(*(d * .7 - e * .3), 25.2), (*(d * 4.5 - e * .9), 25.0), (*(d * 4.5 + e * .9), 25.7), (*(d * .7 + e * .3), 25.6)]; o.face(q, [(0, 0), (4, 0), (4, 2), (0, 2)], METAL, 3); o.face(q[::-1], [(0, 0)] * 4, METAL, 1)
    o.torno([(.9, 24.9), (.9, 25.9), (0, 26.3)], 10, mat=COBRE, tom=2)
    for a in (.4, 2.2, 3.9, 5.4): c2, s2 = math.cos(a), math.sin(a); o.tubo([(c2 * 7.2, s2 * 7.2, 0), (c2 * 7.2, s2 * 7.2, 5.2), (c2 * 6.2, s2 * 6.2, 6.6), (c2 * 4.4, s2 * 4.4, 6.6)], .55, COBRE, 0 if a < 3 else 1, n=9)
    o.plataforma(0, 0, 0.01, 0.1) if False else None; o.caixa(4.6, -4.2, 2.4, 2.4, 0, 4.4, TIJOLO, LAJE, tom=3, g=.78); o.fumo(0, 0, 26, 3, 2); o.fumo(1.5, 1, 26, 2.4, 2); o.pe(0, 5, 6.6, 6.6); o.pe(5, 26.4, 5.2, 5.2)

@obra("baixa_cortico", "Cortiço de ferro", "ponte", sem=37)
def _(o):
    """Bloco em L com varanda de ferro correndo por fora e escada em zigue-zague."""
    r = o.r; o.prisma([(-6, -5), (6, -5), (6, 0), (-1, 0), (-1, 5), (-6, 5)][:0] or ret(12, 5, cy=-2.5), 0, 9.4, JANELA, LAJE, 2, 210); o.prisma(ret(5, 5, cx=-3.5, cy=2.5), 0, 7.2, JANELA, LAJE, 3, 190); o.prisma(ret(11.4, .2, cy=-5.02), .1, 1.6, CHAPA, None, 2)
    for k in range(1, 5):
        z = k * 1.88; o.caixa(0, -5.6, 12.2, 1.2, z - .12, z, GRADE, METAL, fundo=True); parede(o, (-6.1, -6.2), (6.1, -6.2), z, .62, 1, 1, GRADE, e=.04); s = 1 if k % 2 else -1
        for i in range(8): o.face([(2.4 * -s + i * .6 * s, -7, z - 1.88 + i * .235), (2.4 * -s + i * .6 * s + .5 * s, -7, z - 1.88 + i * .235), (2.4 * -s + i * .6 * s + .5 * s, -6.2, z - 1.88 + i * .235), (2.4 * -s + i * .6 * s, -6.2, z - 1.88 + i * .235)][::s], [(0, 0), (1, 0), (1, 1), (0, 1)], METAL, 0)
        o.viga((-2.4 * s, -7, z - 1.88 + .5), (2.4 * s, -7, z + .5), .06, METAL, 0)
    for x in (-6, -3, 0, 3, 6): o.viga((x, -6.15, 0), (x, -6.15, 8.6), .14, METAL, 1)
    varal(o, (-5, -6.3, 5), (4.6, -6.3, 5.1)); varal(o, (-5.4, -6.3, 7), (3, -6.3, 7)); varal(o, (-1, 3.6, 5.4), (5.4, 0, 6)); o.caixadagua(3.5, -2, 9.4, 1, 1.5); o.caixadagua(-4, -2.4, 9.4, .8, 1.3); o.caixa(0, -2.5, 3.6, 3, 9.4, 11.4, CHAPA, CHAPA, tom=1, tt=0); o.caixa(0, -4.03, .9, .06, 9.8, 11, VAO, tom=7, ext=210); o.antena(5.2, -.8, 9.4, 4)
    o.tubo([(6.3, -1, 0), (6.3, -1, 8.4), (5.2, -1, 9.6)], .26, COBRE, 0); o.tubo([(6.3, -3, 0), (6.3, -3, 5), (6.3, -1, 5.6)], .2, COBRE, 1); chamine(o, -5, 4, 7.1, 10.8, .4, 0); o.lamina(6, -4, 3, 1, 0, 1.3, 5.4, 24); o.pe(0, 9.6, 6.2, 5.6)

@obra("ferro_passa", "Passarela de ferro", "ar", sem=38, trecho=8)
def _(o):
    o.caixa(0, 0, 8, 1.5, -.1, .02, GRADE, METAL, fundo=True)
    for s in (-1, 1): parede(o, (-4, s * .75), (4, s * .75), .02, .72, 4, 1, GRADE, e=.04); o.viga((-4, s * .75, .78), (4, s * .75, .78), .08, METAL, 0); o.viga((-4, s * .75, -.18), (4, s * .75, -.18), .16, METAL, 1)
    for x in (-3, 0, 3): o.caixa(x, .7, .14, .14, .8, 1, NEON, tom=QUENTE, ext=230); o.viga((x, -.75, -.2), (x, .75, -.2), .1, METAL, 1)
    o.tubo([(-4, .4, -.5), (4, .4, -.5)], .2, COBRE, 0, tampa=False); o.tubo([(-4, -.3, -.46), (4, -.3, -.46)], .13, COBRE, 1, tampa=False)
@obra("canos", "Feixe de canos", "ponte", sem=39, trecho=8, raso=1)
def _(o):
    for y, z, r, t in ((-.7, 3.4, .34, 0), (.05, 3.3, .24, 1), (.7, 3.5, .42, 3)):
        o.tubo([(-4, y, z), (4, y, z)], r, COBRE, t, tampa=False, n=8)
        for x in (-2, 2): o.torno([(r * 1.0, -.14), (r * 1.35, -.14), (r * 1.35, .14), (r, .14)], 8, 0, 0, COBRE, 2) if False else o.tubo([(x - .12, y, z), (x + .12, y, z)], r * 1.3, COBRE, 2, n=8)
    for x in (-3.4, 3.4): o.viga((x, -1.15, 0), (x, -1.15, 3), .2, METAL, 1); o.viga((x, 1.15, 0), (x, 1.15, 3), .2, METAL, 1); o.viga((x, -1.3, 2.95), (x, 1.3, 2.95), .22, METAL, 1)
    o.fumo(-1.6, .7, 3.9, .35, 0); valvula(o, .6, -1.12, 3.4, 0, -1, .32); o.viga((.6, -1.1, 3.4), (.6, -.7, 3.4), .1, METAL, 1)

# ---------------------------------------------------------------- a ponte: o tabuleiro é o chão do mapa, estas são as laterais e as torres
@obra("ponte_lado", "Treliça da ponte", "ponte", sem=41, trecho=8, raso=1)
def _(o):
    for z in (.2, 3.4): o.caixa(0, 0, 8, .5, z, z + .4, METAL, tom=0, fundo=True)
    for k in range(4): x = -4 + k * 2; o.viga((x, 0, .4), (x + 1, 0, 3.5), .26, METAL, 0); o.viga((x + 1, 0, 3.5), (x + 2, 0, .4), .26, METAL, 0); o.viga((x, 0, .4), (x, 0, 3.6), .18, METAL, 1)
    o.viga((-4, -.3, 3.9), (4, -.3, 3.9), .1, NEON, AMBAR, 200); o.caixa(0, .5, .16, .16, 2.6, 2.9, NEON, tom=QUENTE, ext=240); o.viga((0, 0, 2.95), (0, .55, 2.95), .08); o.prisma(ret(8, .9), -1.6, .2, CONC, CONC, 1, fundo=CONC)
@obra("peri_conjunto", "Conjunto habitacional", "periferia", sem=51)
def _(o):
    r = o.r; w, d, h = 15, 5.4, 5 * 1.02
    p = ret(w, d); o.prisma(p, 0, h + .3, JANELA, LAJE, 3, 150); o.mureta(p, h + .3, .4, .2, CONC, 3); o.prisma(ret(w + .1, d + .1), 0, .5, CONC, None, 1)
    for x in (-3.7, 3.7): o.caixa(x, -2.9, 1.9, 1, 0, h + .9, CONC, LAJE, tom=1 if x < 0 else 3); [o.caixa(x, -3.42, .7, .06, .3 + k * 1.02, .9 + k * 1.02, VAO, tom=7, ext=180) for k in range(5)]; o.caixadagua(x, .6, h + .3, .95, 1.3)
    for k in range(1, 5):
        for x in (-6.2, -1, 1, 6.2): o.caixa(x, 2.95, 1.5, .7, k * 1.02 - .1, k * 1.02 + .42, CHAPA if r.random() < .5 else CONC, LAJE, tom=r.randrange(4), fundo=True)
    for i in range(9): o.caixa(-6.6 + i * 1.6, (-2.86 if i % 2 else 2.86), .6, .36, 1 + (i * 7 % 4) * 1.02, 1.45 + (i * 7 % 4) * 1.02, METAL, tom=3, fundo=True)
    varal(o, (-6, 3.4, 3.8), (-1.6, 3.4, 3.8)); varal(o, (1.2, 3.4, 2.7), (6, 3.4, 2.8)); o.prato(-6, 1.4, h + .3, .5, 1); o.prato(5.8, -1, h + .3, .45, 2); o.antena(0, 0, h + .3, 2.4); o.placa(0, -2.75, .6, 0, -1, 3, 1.5, 30, fora=.12); o.pe(0, h + .4, 7.5, 3)
@obra("peri_puxadinho", "Puxadinhos", "periferia", sem=52)
def _(o):
    """Cinco casas que nasceram uma na parede da outra. Laje batida esperando o próximo andar."""
    r = o.r; C = [(-3.4, -1.6, 4, 4.2, 2, TIJOLO, 0), (.6, -2, 3.8, 3.6, 3, TIJOLO, 3), (4, -1, 3, 4.6, 1, CONC, 3), (-2.4, 2.4, 4.6, 3.6, 3, CONC, 0), (2.2, 2.3, 4.4, 3.8, 2, TIJOLO, 0)]
    for k, (x, y, w, d, n, m, t) in enumerate(C):
        z = 0
        for i in range(n):
            W, D = w - i * .35 * (k % 2), d + (.5 if i == 1 and k == 1 else 0); mm = m if i < n - 1 or k % 2 else TIJOLO; o.caixa(x, y, W, D, z, z + 1.6, mm, LAJE, tom=t, fundo=True); f = -1 if y < 0 else 1
            for q in (-.25, .25): o.caixa(x + q * W, y + f * (D / 2 + .01), .7, .1, z + .55, z + 1.25, VAO, tom=[7, 2, 7, 0, 7][k], ext=190 if r.random() < .7 else 15)
            o.caixa(x, y, W + .16, D + .16, z + 1.55, z + 1.7, CONC, LAJE, tom=3, fundo=True); z += 1.7
        if k in (1, 3): [ferros(o, x + a * w * .38, y + b * d * .4, z, 3, .1) for a in (-1, 1) for b in (-1, 1)]; o.caixadagua(x + .6, y + .5, z - .5 + .5, .6, .9)
        elif k == 2: o.quadra((x - w / 2 - .3, y - d / 2 - .3, z + .1), (x + w / 2 + .3, y - d / 2 - .3, z + .1), (x + w / 2 + .3, y + d / 2 + .3, z + .7), (x - w / 2 - .3, y + d / 2 + .3, z + .7), CHAPA, 2)
        else: o.caixadagua(x - .7, y, z, .55, .8); o.prato(x + 1, y + .6, z, .45, r.uniform(0, 6))
    for i in range(9): o.caixa(-1.15, -4 + i * .34, .8, .34, 0, .19 * (i + 1), CONC, tom=3)
    varal(o, (-3.6, -2.6, 4.7), (.6, -2.6, 5.9)); varal(o, (-1, 1, 5.8), (3, 2.4, 4.4)); toldo(o, .6, -3.85, 1.7, 2.4, 1.1, 1); o.placa(.6, -3.85, 1.85, 0, -1, 1.8, .9, 30, fora=.1); o.pe(0, 5.2, 5.4, 4.2)
@obra("peri_sobrado", "Sobrado com loja", "periferia", sem=53)
def _(o):
    o.prisma(ret(6.4, 6), 0, 2, TIJOLO, LAJE, 3); o.prisma(ret(6.8, 6.3, cy=-.1), 2, 2.2, CONC, LAJE, 3, fundo=CONC); o.prisma(ret(6.4, 5.6, cy=.2), 2.2, 4, JANELA, LAJE, 3, 210); o.prisma(ret(6.7, 5.9, cy=.2), 4, 4.18, CONC, LAJE, 3, fundo=CONC); o.caixa(-1.4, .6, 3.2, 3.6, 4.18, 5.8, TIJOLO, tom=0, topo=LAJE); o.caixa(-1.4, -1.22, .8, .06, 4.7, 5.4, VAO, tom=7, ext=200)
    for i, t in enumerate((1, 2, 4)): x = -2.1 + i * 2.1; o.caixa(x, -3.02, 1.7, .1, .05, 1.6, VAO if i != 1 else CHAPA, tom=7 if i != 1 else t, ext=235); toldo(o, x, -3.05, 1.95, 1.9, 1.2, t % 4)
    o.quadra((.4, -2.4, 4.4), (3.3, -2.4, 4.4), (3.3, 3, 5.3), (.4, 3, 5.3), CHAPA, 1); [o.viga((x, y, 4.1), (x, y, z), .1) for x, y, z in ((.5, -2.3, 4.4), (3.2, -2.3, 4.4), (3.2, 2.9, 5.3), (.5, 2.9, 5.3))]
    o.caixadagua(-1.6, 1.2, 5.85, .6, .9); o.prato(-2.6, -.4, 5.85, .45, 4); o.placa(1.2, -2.62, 2.5, 0, -1, 2.6, 1.3, 31, fora=.2); o.lamina(-3.2, -2.2, 2.4, -1, 0, .9, 3.4, 22); o.ar(3.4, 1, 2.9, .6); o.pe(0, 5.8, 3.3, 3.2)
@obra("peri_caixa", "Caixa-d'água do bairro", "periferia", sem=54)
def _(o):
    """Copo de concreto de 25 metros com o nome do bairro pintado em volta: por ela se sabe onde se está."""
    o.torno([(2.6, 0), (2.6, .4), (1.5, .8), (1.15, 5), (1.15, 10.4), (3.8, 13), (3.8, 16), (3.5, 16.2), (0, 17)], 16, mat=CONC, tom=3); o.torno([(3.84, 13.5), (3.84, 15.4)], 16, mat=PINTA, tom=3)
    for a in (0, TAU / 3, TAU * 2 / 3): o.placa(3.5 * math.cos(a), 3.5 * math.sin(a), 13.4, math.cos(a), math.sin(a), 3.9, 1.9, 37, fora=.42)
    for k in range(18): z = .8 + k * .72; o.viga((-.25, -1.35 - .02, z), (.25, -1.37, z), .05)
    for x in (-.27, .27): o.viga((x, -1.4, .3), (x, -1.4, 13), .06)
    o.antena(0, 0, 17, 3); o.mureta(reg(12, 3.5), 16.2, .4, .1, METAL, 0); o.pe(10.4, 17, 3.8, 3.8)
@obra("peri_quadra", "Quadra coberta", "periferia", sem=55)
def _(o):
    """Telhado de zinco sobre a quadra, com refletor aceso. Dá para jogar embaixo."""
    L, W = 14, 9; n = 5; arc = [(W / 2 * math.cos(math.pi * k / 6), 3.4 + 1.7 * math.sin(math.pi * k / 6)) for k in range(7)]
    for i in range(n + 1):
        x = -L / 2 + i * L / n; o.viga((x, -W / 2, 0), (x, -W / 2, 3.4), .2, METAL, 1); o.viga((x, W / 2, 0), (x, W / 2, 3.4), .2, METAL, 1)
        for a, b in zip(arc, arc[1:]): o.viga((x, *a), (x, *b), .13, METAL, 1)
    for i in range(n):
        for k, (a, b) in enumerate(zip(arc, arc[1:])):
            if (i, k) in ((1, 3), (3, 1)): continue
            x0, x1 = -L / 2 + i * L / n, -L / 2 + (i + 1) * L / n; l = math.hypot(b[0] - a[0], b[1] - a[1]); q = [(x0, a[0], a[1] + .1), (x0, b[0], b[1] + .1), (x1, b[0], b[1] + .1), (x1, a[0], a[1] + .1)]; u = [(0, 0), (0, l), (2.8, l), (2.8, 0)]; o.face(q, u, CHAPA, 2 if (i + k) % 3 else 1); o.face([(x, y, z - .08) for x, y, z in q[::-1]], u[::-1], CHAPA, 2)
    for s in (-1, 1): parede(o, (-L / 2, s * W / 2), (L / 2, s * W / 2), 0, 1.6, 5, 1, GRADE, e=.04); [o.caixa(x, s * 3.4, .7, .3, 3.3, 3.5, NEON, tom=BRANCO, ext=250, fundo=True) for x in (-4, 0, 4)]
    for s in (-1, 1): o.viga((s * 6.2, -1, 0), (s * 6.2, -1, 1.5), .1, PINTA, 1); o.viga((s * 6.2, 1, 0), (s * 6.2, 1, 1.5), .1, PINTA, 1); o.viga((s * 6.2, -1, 1.5), (s * 6.2, 1, 1.5), .1, PINTA, 1)
    o.pe(3, 5.2, 7, 4.5)

# ================================================================ FRANJA
def carcaca(o, x, y, z, tom, g=0, ab=.85, inc=0):
    """Carro velho, sem roda nem vidro. ab: quanto sobrou de altura."""
    m0 = o.M; c, s = math.cos(g), math.sin(g); ci, si = math.cos(inc), math.sin(inc)
    def M(p): u, v, w = p; u, w = ci * u + si * w, -si * u + ci * w; return (x + c * u - s * v, y + s * u + c * v, z + w)
    o.M = M; o.prisma(ret(2.6, 1.15, .15), .16, .55 * ab, CHAPA, CHAPA, tom, p2=ret(2.5, 1.05, .15), tt=tom); o.prisma(ret(1.4, 1, cx=-.15), .55 * ab, .98 * ab, VAO, CHAPA, 0, p2=ret(.95, .84, cx=-.2), tt=tom); o.caixa(0, 0, 2.2, .9, 0, .2, METAL, tom=4); o.M = m0
@obra("fran_galpao", "Galpão da franja", "franja", sem=61)
def _(o):
    L, W = 15, 9; k = 8; arc = [(-W / 2 * math.cos(math.pi * i / k), 2.6 + 2.9 * math.sin(math.pi * i / k)) for i in range(k + 1)]; r = o.r
    for s in (-1, 1): o.quadra((-L / 2 * -s, s * W / 2, 0), (L / 2 * -s, s * W / 2, 0), (L / 2 * -s, s * W / 2, 2.6), (-L / 2 * -s, s * W / 2, 2.6), CHAPA, 2 if s < 0 else 0)
    for i in range(5):
        for a, b in zip(arc, arc[1:]): x0, x1 = -L / 2 + i * 3, -L / 2 + i * 3 + 3; l = math.hypot(b[0] - a[0], b[1] - a[1]); rem = r.random() < .22; o.face([(x0, *a), (x1, *a), (x1, *b), (x0, *b)], [(0, 0), (0, 3), (l, 3), (l, 0)] if rem else [(0, 0), (3, 0), (3, l), (0, l)], CHAPA, r.choice((1, 3, 4)) if rem else 2 if (i % 2) else 0)
    for s in (-1, 1): f = [(s * L / 2, y * s * -1 * -1 if s > 0 else -y, z) for y, z in arc]; f = [(s * L / 2, W / 2, 0)] * 0 + [(s * L / 2, -s * W / 2, 0), (s * L / 2, s * W / 2, 0)] + [(s * L / 2, s * a[0] * -1, a[1]) for a in arc]; o.face(f, [(p[1] + 8, p[2]) for p in f], CHAPA, 3 if s > 0 else 0)
    o.caixa(L / 2 + .06, 0, .14, 4, 0, 3.2, VAO, tom=2, ext=150); o.caixa(L / 2 + .16, -2.6, .1, 2.6, 0, 3.4, CHAPA, tom=1); o.caixa(-3, W / 2 + 1.3, 6, 2.6, 0, 2, CHAPA, CHAPA, tom=3, tt=1); o.torno([(.7, 5.3), (.7, 6), (.95, 6.05), (0, 6.6)], 10, 0, 0, METAL, 0); o.torno([(.7, 5.3), (.7, 6), (.95, 6.05), (0, 6.6)], 10, 4.4, 0, METAL, 0); o.placa(L / 2, 0, 3.7, 1, 0, 3, 1.5, 28, fora=.2); o.antena(-6, 0, 5.4, 3.6)
    for i in range(3): o.torno([(.36, 0), (.36, 1), (0, 1)], 9, 5.6 - i * .85, W / 2 + .7 + (i % 2) * .3, CHAPA, i % 5)
    o.pe(0, 5.6, 7.5, 5)
@obra("fran_muralha", "Muralha de sucata", "franja", sem=62, trecho=8, raso=1)
def _(o):
    """Fecha a cidade para o areal: carro prensado, contêiner e chapa."""
    r = o.r
    for k in range(3): o.caixa(-2.7 + k * 2.7, .1, 2.66, 1.7, 0, 1.35, CHAPA, tom=[0, 3, 1][k], g=r.uniform(-.05, .05))
    for k in range(3): carcaca(o, -2.8 + k * 2.75, r.uniform(-.15, .2), 1.35, r.randrange(5), r.uniform(-.12, .12), .8); carcaca(o, -2.4 + k * 2.6, r.uniform(-.2, .2), 2.05, r.randrange(5), 3.1 + r.uniform(-.2, .2), .7)
    o.caixa(1.2, .1, 4.6, 1.5, 2.72, 4, CHAPA, tom=2, g=.04)
    for x in (-3.6, -1.6): o.viga((x, .5, 0), (x + .2, .4, 5), .2, METAL, 0); o.caixa(-2.5, .3, 2.6, .1, 2.8, 4.4, CHAPA, tom=3)
    for k in range(7): o.viga((-3.8 + k * 1.2, -.8, 3.4), (-3.5 + k * 1.2, -1.7, 2.6), .1, METAL, 0, e2=.03)
    o.pe(0, 4.2, 4, 1)
@obra("fran_vigia", "Torre de vigia", "franja", sem=63)
def _(o):
    trelica(o, (0, 0, 0), (0, 0, 7), 2.6, .2, 4, METAL, 0, w2=2); o.caixa(0, 0, 3.6, 3.6, 7, 7.2, METAL, tom=1, fundo=True); parede(o, (-1.7, -1.7), (1.7, -1.7), 7.2, .8, 1, 1, CHAPA, 1, e=.1); parede(o, (1.7, 1.7), (-1.7, 1.7), 7.2, .8, 1, 1, CHAPA, 3, e=.1); parede(o, (1.7, -1.7), (1.7, 1.7), 7.2, .8, 1, 1, CHAPA, 0, e=.1); parede(o, (-1.7, 1.7), (-1.7, -1.7), 7.2, .8, 1, 1, CHAPA, 2, e=.1)
    for a in (-1, 1): [o.viga((a * 1.6, b * 1.6, 7.2), (a * 1.6, b * 1.6, 9.2), .12) for b in (-1, 1)]
    telhado(o, 0, 0, 3.6, 3.6, 9.2, .9, CHAPA, 0, .3, 'x', CHAPA, 1); o.torno([(.45, 8.1), (.5, 8.6), (.1, 8.6)], 10, 1.5, -1.5, METAL, 1); o.caixa(1.75, -1.75, .5, .5, 8.15, 8.55, NEON, tom=BRANCO, ext=255, g=.78); o.caixa(-1.2, 0, .12, .12, 7.4, 8.4, NEON, tom=AMBAR, ext=160); o.prato(1, 1, 10, .5, 1)
    for k in range(12): o.viga((-.3, -1.45 + k * .025, .4 + k * .55), (.3, -1.45 + k * .025, .4 + k * .55), .06)
    o.pe(0, 10, 1.8, 1.8)
@obra("fran_turbina", "Turbina de vento", "franja", sem=64)
def _(o):
    o.torno([(1.5, 0), (1.5, .5), (.8, .6), (.42, 21)], 12, mat=METAL, tom=5); o.caixa(0, .3, 1.1, 2.9, 20.8, 22, METAL, tom=5, fundo=True); o.caixa(0, .4, .16, .16, 22, 22.25, NEON, tom=VERMELHO, ext=250); c = np.array([0, -1.6, 21.4])
    for k in range(3):
        if k == 2: L = 4.6
        else: L = 10.5
        a = .5 + k / 3 * TAU; d = np.array([math.cos(a), 0, math.sin(a)]); e = np.array([-math.sin(a), 0, math.cos(a)]); q = [tuple(c + d * .3 - e * .2), tuple(c + d * L * .25 - e * .6), tuple(c + d * L + e * .05), tuple(c + d * L * .25 + e * .35)]; o.face(q, [(0, 0), (3, 0), (9, .5), (3, 1)], METAL, 5); o.face([(x, y + .1, z) for x, y, z in q[::-1]], [(0, 0)] * 4, METAL, 5)
    o.tubo([(0, -1.2, 21.4), (0, -1.95, 21.4)], .42, METAL, 5, n=9); duna(o, .8, .6, 2.8, 2, .6); o.caixa(1.9, -1.2, 1.3, 1, 0, 1.4, CHAPA, tom=1); o.pe(0, 22, 1, 1)
@obra("fran_barraco", "Casa de contêiner", "franja", sem=65)
def _(o):
    o.caixa(-.8, 0, 6, 2.5, 0, 1.9, CHAPA, tom=1); o.caixa(.6, .3, 5.6, 2.5, 1.95, 3.8, CHAPA, tom=3, fundo=True, g=.12); o.caixa(-1.6, -1.28, .9, .08, .05, 1.6, VAO, tom=2, ext=200); o.caixa(.6, -1.28, 1, .08, .8, 1.4, VAO, tom=7, ext=220); o.caixa(1.2, -.98, 1.4, .08, 2.5, 3.2, VAO, tom=2, ext=210, g=.12)
    o.quadra((-3.4, -3.4, 1.7), (1.4, -3.4, 1.6), (1.4, -1.2, 2.1), (-3.4, -1.2, 2.1), LONA, 3); o.quadra((1.4, -3.4, 1.55), (-3.4, -3.4, 1.65), (-3.4, -1.2, 2.05), (1.4, -1.2, 2.05), LONA, 3); [o.viga((x, -3.3, 0), (x, -3.3, 1.7), .08) for x in (-3.3, -1, 1.3)]
    for i in range(3): P = np.array([-1.6 + i * 1.5, .6, 3.95]); o.face([tuple(P + v) for v in ((-.6, -.7, 0), (.6, -.7, 0), (.6, .5, .6), (-.6, .5, .6))], [(0, 0), (1, 0), (1, 1), (0, 1)], VIDRO, 0, 0)
    o.torno([(.36, 0), (.36, 1), (0, 1)], 9, 3, -1.2, CHAPA, 0); o.torno([(.36, 0), (.36, 1), (0, 1)], 9, 3.8, -.8, CHAPA, 3); o.antena(2.6, 1, 3.8, 3.4, AMBAR); varal(o, (-3.8, 1.6, 2.4), (-3.8, -2.4, 2.2)); o.pe(0, 3.9, 3.8, 1.8)
@obra("fran_guindaste", "Guindaste e sucata", "franja", sem=66)
def _(o):
    r = o.r; trelica(o, (-2, 1.6, 0), (-2, 1.6, 14), 1.4, .16, 8, METAL, 0); a, b = np.array([-6.6, 1.6, 14.2]), np.array([9, 1.6, 14.2])
    for y in (-.5, .5): o.viga(a + [0, y, 0], b + [0, y, 0], .16, PINTA, 6)
    o.viga(a + [2.6, 0, 1.2], b + [-.4, 0, .3], .14, PINTA, 6)
    for k in range(10): t = k / 10; p = a + (b - a) * t; o.viga(p + [0, -.5, 0], p + [.8, 0, 1.15 * (1 - t * .7)], .08, PINTA, 6); o.viga(p + [1.5, .5, 0], p + [.8, 0, 1.15 * (1 - t * .7)], .08, PINTA, 6)
    o.caixa(-6, 1.6, 1.6, 1.5, 12.9, 14.1, CONC, tom=1, fundo=True); o.caixa(-1, .6, 1.3, 1.2, 12.6, 14, VIDRO, METAL, tom=6, ext=200, fundo=True); o.viga((6.4, 1.6, 14), (6.4, 1.6, 5.6), .06); carcaca(o, 6.4, 1.6, 4.4, 1, .6, 1, .35); o.viga((6.4, 1.6, 5.6), (5.6, 1.1, 5), .05); o.viga((6.4, 1.6, 5.6), (7.2, 2.1, 5.1), .05)
    for i in range(20): an = r.uniform(0, TAU); q = r.uniform(0, 3.2); h = max(0, 1.9 - q * .62); carcaca(o, 4.6 + math.cos(an) * q, -2 + math.sin(an) * q * .8, r.uniform(0, h), r.randrange(5), r.uniform(0, 6), r.uniform(.6, .9), r.uniform(-.3, .3))
    o.caixa(-2, 1.6, 3.4, 3.4, 0, .5, CONC, tom=3); o.caixa(8.96, 1.6, .2, .2, 14.4, 14.7, NEON, tom=VERMELHO, ext=250); o.pe(12, 15.6, 8, 1.2)

# ================================================================ O QUE SOBROU NO AREAL
@obra("ruina_posto", "Posto de gasolina", "deserto", sem=71)
def _(o):
    r = o.r; m0 = o.M; o.M = lambda p: (p[0] + 1.6, p[1] - 1.6, p[2] + p[0] * .07 + p[1] * .02 + .1); o.prisma(ret(11, 6.4), 3, 3.6, PINTA, LAJE, 4, fundo=METAL); o.prisma(ret(11.06, 6.46), 3.2, 3.36, PINTA, None, 1); o.M = m0
    for x, y, z in ((-2.6, -1.6, 2.9), (5.4, -1.6, 3.5)): o.viga((x, y, -.2), (x, y, z), .4, METAL, 5)
    for x in (-1, 3.4): o.caixa(x, -1.6, 1.9, .9, 0, .25, CONC, tom=3); o.caixa(x, -1.6, .8, .5, .2, 1.6, PINTA, METAL, tom=4, g=.2 * (x > 0)); o.caixa(x, -1.87, .5, .06, .9, 1.3, VAO, tom=0)
    f = lambda i, j: (j == 1 and i in (1, 2, 4, 5)) or (j >= 2 and i > 6 - j) or (j == 0 and i == 3); parede(o, (-7, 2), (1, 2), 0, 2.7, 8, 4, CONC, 3, falta=f); parede(o, (1, 2), (1, 6), 0, 2.7, 4, 4, CONC, 3, falta=lambda i, j: j > 2 - i % 2); parede(o, (1, 6), (-7, 6), 0, 2.7, 8, 4, CONC, 3, falta=lambda i, j: j == 3 and i < 3); parede(o, (-7, 6), (-7, 2), 0, 2.7, 4, 4, CONC, 3, falta=lambda i, j: j == 1 and i == 1); piso(o, -7, 2, 1, 6, 2.8, 5, 3, lambda i, j: i > 2 - (j == 2), mat=LAJE)
    o.viga((-8.4, -5, 0), (-8.7, -5.2, 6.4), .34, METAL, 5); o.placa(-8.7, -5.0, 4.6, .2, -1, 3, 1.5, 39, True, fora=.05); duna(o, -5, 6.6, 6, 2, 1.7, .1); duna(o, 6.5, 1.6, 3.6, 3, 1.2); duna(o, -4.6, -4, 3.4, 1.6, .5, .4); carcaca(o, 3.2, -4.6, -.12, 4, .5, 1, .06); o.pe(0, 4, 8, 6)
@obra("ruina_galpao", "Galpão sem teto", "deserto", sem=72)
def _(o):
    L, W = 20, 11; r = o.r
    for s in (-1, 1): parede(o, (-L / 2 * -s, s * W / 2), (L / 2 * -s, s * W / 2), 0, 4.4, 10, 4, CHAPA, 2 if s < 0 else 0, falta=lambda i, j, s=s: (i * 7 + s * 3) % 5 == 0 and j > 0 or (j == 3 and (i * 5 + s) % 3 == 0) or (s < 0 and i in (6, 7) and j > 0), e=.08, topo=METAL)
    for i in range(6):
        x = -L / 2 + i * L / 5
        for s in (-1, 1): o.viga((x, s * W / 2, -.2), (x, s * W / 2, 4.4), .28, METAL, 0)
        if i in (3,): continue
        z = 6.6 if i != 2 else 5; o.viga((x, -W / 2, 4.4), (x + (i == 2) * 1.2, 0, z), .22, METAL, 0); o.viga((x, W / 2, 4.4), (x + (i == 2) * 1.2, 0, z), .22, METAL, 0); o.viga((x, -W / 2, 4.4), (x, W / 2, 4.4), .12, METAL, 0)
    for i in (0, 4):
        for s in (-1, 1): x0, x1 = -L / 2 + i * 4, -L / 2 + i * 4 + 4; q = [(x0, s * W / 2, 4.5), (x1, s * W / 2, 4.5), (x1, s * 1.2, 6.2), (x0, s * 1.2, 6.2)][::1 if s < 0 else -1]; o.face(q, [(0, 0), (4, 0), (4, 5), (0, 5)], CHAPA, 0 if i else 4); o.face(q[::-1], [(0, 0), (4, 0), (4, 5), (0, 5)], CHAPA, 0)
    parede(o, (-L / 2, W / 2), (-L / 2, -W / 2), 0, 4.4, 6, 4, CHAPA, 0, falta=lambda i, j: i in (2, 3) and j < 3 or (j == 3 and i > 3), e=.08, topo=METAL); o.placa(-L / 2, 0, 3.4, -1, 0, 4, 2, 28, fora=.2)
    for i in range(7): x, y = -6 + (i % 4) * 2.7, -2 + (i // 4) * 3.6; o.caixa(x, y, 2.2, 1.1, 0, [1.2, 2.4, 1.2, 2.3, .8, 1.2, 1.1][i], CHAPA, tom=i % 5, g=r.uniform(-.2, .2))
    duna(o, 6, 4.4, 7, 3.4, 2, .2); duna(o, -8, -5.4, 4, 2.4, 1.4); duna(o, 9.6, -3, 2.6, 4, 1.3); o.pe(0, 6.6, 10, 5.6)
@obra("ruina_conjunto", "Conjunto afundado", "deserto", sem=73)
def _(o):
    """Três blocos de moradia. Um em pé, um aberto feito casa de boneca, um deitado na areia."""
    r = o.r; an = 1.02; h = 8 * an; o.prisma(ret(6, 8, cx=-9, cy=2), 0, h, JANELA, LAJE, 3, 6); o.mureta(ret(6, 8, cx=-9, cy=2), h, .4, .2, CONC, 3); o.caixa(-9, 3, 2.4, 2.4, h, h + 1.5, CONC, LAJE, tom=3)
    X0, X1, Y0, Y1 = -3, 3.6, -1.5, 6; falta = lambda i, j: j > 5 - i * .6 + (i % 2)
    for k in range(1, 7): piso(o, X0, Y0, X1, Y1, k * an, 5, 4, lambda i, j, k=k: i > 7 - k + (j % 2) - 1 or (k > 3 and j == 0 and i > 1), mat=CONC)
    parede(o, (X0, Y1), (X0, Y0), 0, 7 * an, 6, 14, CONC, 3, falta=lambda i, j: j % 2 == 1 and i % 2 == 1 or j > 12 - i); parede(o, (X1, Y1), (X0, Y1), 0, 7 * an, 6, 14, CONC, 3, falta=lambda i, j: j % 2 == 1 and i % 2 == 1 or j > 4 + i * 1.7)
    for x in (-3, .3, 3.4):
        for y in (-1.4, 2.4): z = [6.6, 5, 2.8][(x > -1) + (x > 2)]; o.viga((x, y, 0), (x, y, z), .32, CONC, 3); ferros(o, x, y, z, 4, .12)
    parede(o, (-1, -1.3), (-1, 5.8), 0, 4 * an, 4, 8, TIJOLO, 3, falta=lambda i, j: j > 5 and i < 2, e=.14)
    m0 = o.M; c, s = math.cos(1.23), math.sin(1.23); o.M = lambda p: (9.4 + (c * p[0] + s * p[2]), p[1] + 1 + p[2] * .05, 1.3 - s * p[0] * 1. + c * p[2] - .6); o.prisma(ret(5, 7), -1, 8, JANELA, LAJE, 2, 0, fundo=CONC); o.M = m0
    duna(o, 12, 1, 7.4, 6, 1.9, .1); duna(o, -6, -2.6, 6, 2.4, 1.6, .15); duna(o, 1, 6.8, 5, 2, 1.8); duna(o, -12, 4, 2.4, 5, 1.7)
    for _ in range(16): x, y = r.uniform(-2, 7), r.uniform(-5, -1); o.caixa(x, y, r.uniform(.3, 1.1), r.uniform(.3, .8), -.1, r.uniform(.15, .6), CONC, tom=3, g=r.uniform(0, 3))
    o.pe(0, 8.4, 13, 6.5)
@obra("ruina_viaduto", "Viaduto", "deserto", sem=74, trecho=12)
def _(o):
    """Um vão de 12 ao longo de x. Emenda com outro igual ou com o quebrado."""
    Z = 6; o.caixa(0, 0, 12, 6.4, Z, Z + .7, CONC, LAJE, tom=3, fundo=True); o.caixa(0, 0, 12, 3.4, Z - .7, Z, CONC, tom=1, fundo=True)
    for s in (-1, 1): parede(o, (-6, s * 3.1), (6, s * 3.1), Z + .7, .8, 8, 1, CONC, 3, falta=lambda i, j, s=s: (i * 3 + s) % 7 == 0, e=.24)
    o.prisma(ret(1.7, 2.4, .3), -.2, Z - 1.6, CONC, None, 3); o.prisma(ret(1.8, 2.4), Z - 1.6, Z - .7, CONC, None, 3, p2=ret(2, 6), fundo=CONC); o.prisma(ret(2.8, 3.6, .4), -.2, .5, CONC, CONC, 3)
    for k in range(4): o.caixa(-4.5 + k * 3, 0, 1.4, .16, Z + .7, Z + .72, PINTA, tom=2)
    duna(o, .8, 1, 3, 2.6, .9); carcaca(o, 2.6, -1.4, Z + .62, 0, .3); o.pe(Z - 1.6, Z + 1.5, 6, 3.3)
@obra("ruina_viaduto_fim", "Viaduto quebrado", "deserto", sem=75)
def _(o):
    """O fim do viaduto: o último vão caiu de bruços e virou rampa."""
    Z = 6; L = 13; m0 = o.M; inc = math.atan2(Z + .5, L); c, s = math.cos(inc), math.sin(inc); o.M = lambda p: (-6 + c * (p[0] + L / 2) + s * p[2] * 0 + s * p[2], p[1] + (p[0] + L / 2) * .04, Z + .7 - s * (p[0] + L / 2) + c * p[2]); L2 = math.hypot(L, Z)
    o.caixa(0, 0, L2 - .6, 6.4, -.7, 0, CONC, LAJE, tom=3, fundo=True); o.caixa(-.6, 0, L2 - 2.6, 3.4, -1.3, -.7, CONC, tom=1, fundo=True)
    for k in (-1, 1): parede(o, (-L2 / 2 + .4, k * 3.1), (L2 / 2 - .6, k * 3.1), 0, .8, 8, 1, CONC, 3, falta=lambda i, j, k=k: (i * 2 + k) % 5 == 0, e=.24)
    for k in range(4): o.caixa(-4.4 + k * 3, 0, 1.4, .16, 0, .03, PINTA, tom=2)
    o.M = m0
    for y in (-2.4, -.8, .8, 2.4): ferros(o, -6.1, y, Z + .5, 4, .3)
    o.prisma(ret(1.7, 2.4, .3, cx=-7.4), -.2, Z - 1.6, CONC, None, 3); o.prisma(ret(1.8, 2.4, cx=-7.4), Z - 1.6, Z, CONC, CONC, 3, p2=ret(2, 6, cx=-7.4), fundo=CONC); duna(o, 6.6, .6, 4.4, 4.4, 1.5); duna(o, 0, 3.4, 4, 2, 1); carcaca(o, 3.4, -4.6, -.1, 3, 2, .9, .1); carcaca(o, -.6, 1.2, 4.2, 1, .1, 1, inc)
    for _ in range(12): x, y = o.r.uniform(-4, 6), o.r.uniform(-5.4, 5); o.caixa(x, y, o.r.uniform(.3, 1), o.r.uniform(.3, .8), -.1, o.r.uniform(.2, .7), CONC, tom=3, g=o.r.uniform(0, 3))
    o.pe(0, 7.4, 8, 4)
@obra("ruina_shopping", "Shopping enterrado", "deserto", sem=76)
def _(o):
    """A areia engoliu o térreo. Entra-se pela claraboia."""
    r = o.r; p = [(-14, -9), (12, -9), (14, -6), (14, 9), (-10, 9), (-14, 5)]; H = 3.4; o.prisma(p, 0, H, CONC, None, 0); o.faixa(p, H - .75, .5, .3, PINTA, 0)
    def tem(x, y): return math.hypot(x * .8, y) < 4.6 or (6 < x < 9.6 and -6.5 < y < -3)
    n, m = 14, 9
    for i in range(n):
        for j in range(m):
            x0, x1, y0, y1 = -14 + 2 * i, -12 + 2 * i, -9 + 2 * j, -7 + 2 * j; cx, cy = x0 + 1, y0 + 1
            if tem(cx, cy) or (cx > 12 and cy < -7) or (cx < -12 and cy > 7): continue
            q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; o.face([(*k, H) for k in q], [(k[0] + 32, k[1] + 32) for k in q], LAJE)
    # o fosso com os andares descendo
    for k, R in ((0, 5.4), (1, 5.0)): z = H - .1 - k * 1.55; o.torno([(R, z - .3), (R, z), (R + 1.4, z)], 16, 0, 0, CONC, 3); o.mureta(reg(16, R + .02), z, .45, .06, VIDRO, 2)
    o.torno([(6.6, .15), (0, .15)], 16, mat=AREIA); o.torno([(6.6, H), (6.6, .1)], 16, mat=VIDRO, tom=2, ext=4); 
    for k in range(9): o.caixa(-3.4 + k * .52, -1.4, .54, 1.3, .1, .3 + k * .3, METAL, tom=3)
    for sg in (-.75, .75): o.viga((-3.6, -1.4 + sg, .9), (1.2, -1.4 + sg, 3.7), .12, VIDRO, 2)
    for k in range(12):
        a = k / 12 * TAU; R = 5.9; q = [(R * math.cos(a) * math.cos(t), R * math.sin(a) * math.cos(t), H + 3.6 * math.sin(t)) for t in (0, .4, .8, 1.2, 1.57)]; q = q if k % 4 != 1 else q[:3]; o.tubo(q, .13, METAL, 5, n=4, tampa=False)
        if k % 3 == 0:
            for i in range(len(q) - 2): b = (k + 1) / 12 * TAU; f = lambda t, a: (R * math.cos(a) * math.cos(t), R * math.sin(a) * math.cos(t), H + 3.6 * math.sin(t)); t0, t1 = i * .4, i * .4 + .4; w = [f(t0, a), f(t0, b), f(t1, b), f(t1, a)]; o.face(w, [(0, 0), (3, 0), (3, 1.5), (0, 1.5)], VIDRO, 1, 0); o.face(w[::-1], [(0, 0), (3, 0), (3, 1.5), (0, 1.5)], VIDRO, 1, 0)
    o.caixa(-4, -9.7, 10, 1.6, 0, 5.4, CONC, LAJE, tom=3); o.placa(-4, -10.5, 1.6, 0, -1, 7.4, 3.4, 38, fora=.25); o.caixa(7.8, -4.7, 3.4, 3.2, .1, .2, AREIA, AREIA); parede(o, (6, -9), (12, -9), H, .9, 6, 1, CONC, 3, falta=lambda i, j: i in (1, 4))
    for x, y in ((-11, -3), (-10, 3), (9, 5), (3, 7)): o.ar(x, y, H, 1.7, r.uniform(0, 1))
    duna(o, -14, -4, 5, 7, 3.1, .1); duna(o, 9, 9, 9, 3.6, 3.2); duna(o, 13.6, -4, 3.4, 5, 2.2); duna(o, 6, -10, 4.6, 2.4, 1.8); o.pe(0, 7, 14, 10)
@obra("ruina_antena", "Torre de transmissão", "deserto", sem=77)
def _(o):
    """Cem metros de treliça, ainda de pé. Alguém trocou a lâmpada do topo."""
    c = lambda t: (t * 1.5, 0, t * 40); trelica(o, (0, 0, 0), c(.35), 6, .3, 5, PINTA, 4, w2=3); trelica(o, c(.35), c(.72), 3, .22, 6, PINTA, 1, w2=1.5); trelica(o, c(.72), c(1), 1.5, .15, 5, PINTA, 4, w2=.7); x, y, z = c(1); o.antena(x, y, z, 6); o.caixa(x, 0, .5, .5, z, z + .4, NEON, tom=VERMELHO, ext=255)
    for t, a, r in ((.68, .6, 1.4), (.75, 2.6, 1.1), (.6, 4.4, 1.6), (.86, 5.4, .8)): u, _, w = c(t); o.prato(u + math.cos(a) * 1.3, math.sin(a) * 1.3, w, r, a)
    for a in (.7, 2.6, 4.9): o.viga(c(.72), (15 * math.cos(a), 15 * math.sin(a), 0), .07, METAL, 1); o.caixa(15 * math.cos(a), 15 * math.sin(a), 1.2, 1.2, -.1, .7, CONC, tom=3)
    for k in range(4): o.caixa(3 * math.cos((k + .5) / 4 * TAU) * 1.41, 3 * math.sin((k + .5) / 4 * TAU) * 1.41, 1.6, 1.6, -.1, .6, CONC, tom=3)
    parede(o, (-3, -7), (2, -7), 0, 2.3, 5, 3, TIJOLO, 3, falta=lambda i, j: (i == 1 and j == 1)); parede(o, (2, -7), (2, -4), 0, 2.3, 3, 3, TIJOLO, 3, falta=lambda i, j: j == 2 and i > 0); parede(o, (2, -4), (-3, -4), 0, 2.3, 5, 3, TIJOLO, 3); parede(o, (-3, -4), (-3, -7), 0, 2.3, 3, 3, TIJOLO, 3, falta=lambda i, j: i == 1 and j < 2); piso(o, -3.2, -7.2, 2.2, -3.8, 2.45, 3, 2, lambda i, j: i == 2 and j == 0, mat=LAJE); o.caixa(-.5, -5.5, .3, .3, 1.6, 1.9, NEON, tom=QUENTE, ext=240); duna(o, 3, 1.4, 4, 3, 1); duna(o, -4, -7, 3, 1.6, 1.2); o.pe(0, 46, 3, 3)
@obra("ruina_aviao", "Avião partido", "deserto", sem=78)
def _(o):
    """Quebrou no meio ao pousar onde já não havia pista."""
    R = 1.9; m0 = o.M; n = 14
    def fus(x0, x1, perf, M, abre0, abre1):
        o.M = M
        for i in range(len(perf) - 1):
            (a, r0, d0), (b, r1, d1) = perf[i], perf[i + 1]
            for k in range(n):
                t0, t1 = k / n * TAU, (k + 1) / n * TAU; q = [(a, -r0 * math.sin(t0), d0 - r0 * math.cos(t0)), (b, -r1 * math.sin(t0), d1 - r1 * math.cos(t0)), (b, -r1 * math.sin(t1), d1 - r1 * math.cos(t1)), (a, -r0 * math.sin(t1), d0 - r0 * math.cos(t1))][::-1]; u = [(a, t1 * R), (b, t1 * R), (b, t0 * R), (a, t0 * R)]; jan = k in (3, 10) and r0 > R * .96 and r1 > R * .96
                o.face(q, u, METAL, 5)
                if jan: [o.face([(a + (b - a) * (w + (.28 if g in (1, 2) else 0)), v[1] * 1.012, v[2] + (0)) for g, v in enumerate(((0, *[-R * math.sin(t0 + .12)] * 1, d0 - R * math.cos(t0 + .12)), (0, -R * math.sin(t0 + .12), d0 - R * math.cos(t0 + .12)), (0, -R * math.sin(t1 - .12), d0 - R * math.cos(t1 - .12)), (0, -R * math.sin(t1 - .12), d0 - R * math.cos(t1 - .12))))][::(1 if k == 10 else -1)], [(0, 0)] * 4, VAO, 0) for w in (.1, .6)]
                if (i == 0 and abre0) or (i == len(perf) - 2 and abre1): o.face([(v[0], v[1] * .97, (v[2] - d0) * .97 + d0) for v in q[::-1]], u[::-1], METAL, 1)
        o.M = m0
    c, s = math.cos(.1), math.sin(.1); fus(0, 0, [(-12.6, .15, -.5), (-12, .9, -.4), (-10.8, 1.5, -.2), (-9, R, 0), (-6, R, 0), (-3, R, 0), (-.4, R, 0)], lambda p: (p[0], p[1], 1.5 + p[2] * c + p[0] * .035), False, True); fus(0, 0, [(0, R, 0), (3, R, 0), (6, R * .98, .05), (9, 1.3, .4), (12, .5, .9)], lambda p: (1.8 + c * p[0] + .35 * p[1] * 0 + s * -p[1], p[1] * c + p[0] * .32 + .8, 1.35 + p[2] + p[0] * .05), True, False)
    asa = lambda P, h: (o.prisma(P, h - .14, h + .14, METAL, METAL, 5, fundo=METAL, tt=5)); asa([(-6.4, -1.6), (-2.6, -1.6), (1.6, -11.4), (.2, -11.8)][::1] if False else [(.2, -11.8), (1.6, -11.4), (-2.6, -1.6), (-6.4, -1.6)], .9); m0 = o.M; o.M = lambda p: (p[0], p[1], p[2] + (p[1] - 1.6) * -.09); asa([(-6.4, 1.6), (-2.6, 1.6), (-.8, 6.6), (-3, 6.4)], 1); o.M = m0
    o.tubo([(-5.6, -5.4, .5), (-2.6, -5.4, .5)], .75, METAL, 3, n=10); q = lambda x: (1.8 + x, .8 + x * .32); (a, b), (a2, b2) = q(8.6), q(11.9)
    o.prisma([(a, b - .12), (a2, b2 - .12), (a2, b2 + .12), (a, b + .12)], 2.6, 7, PINTA, PINTA, 3, p2=[(a2 - .3, b2 - .3), (a2 + 1.2, b2 + .1), (a2 + 1.1, b2 + .3), (a2 - .4, b2 - .1)], tt=3); o.prisma([(a2 - 1.6, b2 - 3.6), (a2 - .3, b2 - 3.4), (a2 + .4, b2 + 3), (a2 - 1, b2 + 3.2)], 2.6, 2.8, METAL, METAL, 5, fundo=METAL, tt=5)
    duna(o, -11, .6, 3.6, 3, 1.1); duna(o, 1, 2, 3, 2, .9); duna(o, 1, -10.6, 2.6, 2, .8); duna(o, 9, 1, 4, 2, .8, .3)
    for _ in range(14): x, y = o.r.uniform(-3, 5), o.r.uniform(-5, 6); o.caixa(x, y, o.r.uniform(.2, .8), o.r.uniform(.2, .5), -.05, o.r.uniform(.1, .5), PINTA if o.r.random() < .4 else METAL, tom=1, g=o.r.uniform(0, 3))
    o.pe(0, 7, 13, 6)
@obra("ruina_controle", "Torre de controle", "deserto", sem=79)
def _(o):
    o.prisma(reg(8, 2, TAU / 16), 0, 12, CONC, None, 0, p2=reg(8, 1.7, TAU / 16)); [o.caixa(0, -1.75, .7, .3, 1.6 + k * 2.2, 2.5 + k * 2.2, VAO, tom=0) for k in range(5)]; a, b = reg(8, 2.4, TAU / 16), reg(8, 3.7, TAU / 16); o.prisma(a, 12, 13.2, CONC, LAJE, 0, p2=b, fundo=CONC); o.prisma(reg(8, 3.1, TAU / 16), 13.2, 15.2, VIDRO, None, 1, 12, p2=reg(8, 3.6, TAU / 16)); o.prisma(reg(8, 4, TAU / 16), 15.2, 15.7, CONC, LAJE, 3, fundo=CONC); o.antena(.6, .4, 15.7, 4, AMBAR); o.prato(-1.4, .6, 15.7, .9, 2); o.mureta(b, 13.2, .5, .1, METAL, 5)
    f = lambda i, j: (j == 1 and i % 3 == 1) or (j == 3 and i > 7) or (j == 2 and i in (9, 10)); parede(o, (-3, 2), (13, 2), 0, 3.4, 12, 4, CONC, 0, falta=lambda i, j: (j < 3 and j > 0 and i % 2 == 1) or (j == 3 and i > 7)); parede(o, (13, 2), (13, 8), 0, 3.4, 5, 4, CONC, 0, falta=lambda i, j: j > 2 - (i % 2)); parede(o, (13, 8), (-3, 8), 0, 3.4, 12, 4, CONC, 0, falta=f); parede(o, (-3, 8), (-3, 2), 0, 3.4, 5, 4, CONC, 0); piso(o, -3, 2, 13, 8, 3.55, 8, 3, lambda i, j: i > 4 and (i + j) % 3 != 0, mat=LAJE); duna(o, 11, 8.6, 5, 2.4, 2.4); duna(o, 4, 1, 5, 1.6, .9); duna(o, -2.6, -1.4, 2.6, 2.2, .8); o.placa(5, 1.8, 3.6, 0, -1, 5, 1.7, 42, fora=.1); o.pe(0, 3.6, 4, 4); o.pe(3.6, 16, 4, 4)
@obra("ruina_portico", "Placa da rodovia", "deserto", sem=80)
def _(o):
    for s, z in ((-1, 5.2), (1, 4.7)): trelica(o, (s * 6, 0, -.3), (s * 6, .3, z), .8, .13, 5, METAL, 5)
    trelica(o, (-6, .3, 5.2), (6, .3, 4.7), .01, .01, 1) if False else None
    for d in (0, .7): o.viga((-6.4, .3, 5.2 + d), (6.4, .3, 4.6 + d), .15, METAL, 5)
    for k in range(9): x = -5.6 + k * 1.4; o.viga((x, .3, 5.2 - (x + 6) * .045), (x + .7, .3, 5.85 - (x + 6) * .045), .08, METAL, 5)
    o.placa(-2.6, .2, 4.0, .02, -1, 3.8, 1.9, 40, fora=.3); o.placa(3.2, .1, 3, -.1, -1, 3.4, 1.7, 42, fora=.3); duna(o, 6, .6, 2.6, 2, 1); duna(o, -6.4, 1, 2, 2.4, .7); o.pe(3, 6, 6.6, .6)
