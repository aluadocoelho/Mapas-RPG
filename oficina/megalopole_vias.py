# Vias, pontes colossais, hologramas e torres em cunha da megalópole (T-062, segunda rodada). Entra em megalopole.py.
# As peças de via são trechos retos e curtos ao longo de x: js/megalopole.js enfileira, estica e inclina cada um pela linha da planta.
import math
import numpy as np
from megalopole import *
from megalopole_alta import PEDRA, ARCO, LAT, cornija, balaustre
TAU = math.tau; PI = math.pi

# ================================================================ torres para quarteirão em cunha: a proa aponta para +y
def cunha(w, l, bico=1.2): return [(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, -l / 2 + 2.2), (bico, l / 2 - .5), (0, l / 2 + .2), (-bico, l / 2 - .5), (-w / 2, -l / 2 + 2.2)]
@obra("mega_proa", "Torre da Proa", "nucleo", sem=901)
def _(o):
    """Quarteirão em ponta, torre em ponta: três cascos recuados e uma lâmina de luz na quina."""
    p = cunha(15, 20); o.saguao(p, 3.2, CIANO, .7, 2.2); o.prisma(folga(p, .4), 3.75, 7, CONC, LAJE, 1); o.nervuras(folga(p, .4), 3.75, 7, 1.4, .25, .3, METAL, 1)
    z = 7
    for i, (f, h, ext) in enumerate(((.6, 27, 130), (1.35, 45, 110), (2.1, 60, 125))):
        q = folga(p, f); q2 = folga(p, f + .25); o.prisma(q, z, h, VIDRO, LAJE, 0 if i != 1 else 3, ext, p2=q2, passo=6); o.nervuras(q, z, h, 2.6 - i * .3, .3, .18, METAL, 1, p2=q2)
        for k in range(1, 4): t = k / 4; o.faixa(folga(p, f + .25 * t), z + (h - z) * t, .5, .22, METAL, 1)
        o.anel(q2, h - .3, CIANO, .16, .1); o.mureta(q2, h, .5, .2, METAL, 1); y = 10.1 - f * 2.6; o.prisma([(-.35, y - .5), (0, y - 1), (.35, y - .5), (0, y + .55)], z, h + 2.4, NEON, METAL, CIANO, 235, passo=9); z = h
    o.prisma(reg(6, 2, 0, 0, -3.5), 60, 63, METAL, LAJE, 1); o.antena(0, -3.5, 63, 9); o.lamina(-5.6, -5.5, 12, -1, 0, 2, 12, 18, cor=1); o.placa(0, -9.6, 11, 0, -1, 8, 6, 33, fora=.6); o.plataforma(6.6, -11.4, 27, 2.4, 4.5, -8.4, CIANO); o.pe(0, 7, 7.2, 9.4); o.pe(7, 45, 5.2, 7.4); o.pe(45, 60, 4, 6)
@obra("alto_proa", "Edifício Quilha", "alta", sem=903)
def _(o):
    p = cunha(9, 12, .8); o.saguao(p, 2.2, MAGENTA, .5, 2); o.prisma(folga(p, .3), 2.75, 17, JANELA, LAJE, 1, 170); o.nervuras(folga(p, .3), 2.75, 17, 1.8, .22, .25, CONC, 1); q = folga(p, 1.1); o.prisma(q, 17, 23, VIDRO, LAJE, 2, 170); o.anel(q, 22.7, MAGENTA, .14); o.anel(folga(p, .3), 16.8, MAGENTA, .12)
    o.lamina(0, 5.4, 5, 0, 1, 1.6, 9, 22, cor=1); o.antena(0, -2, 23, 5); o.ar(1.2, -2.6, 23); o.pe(0, 17, 4.2, 5.6); o.pe(17, 23, 3, 4.4)
@obra("alta_proa", "Casa da Quina", "alta", sem=905)
def _(o):
    """Pedra clara em ponta, com uma cúpula de latão bem na esquina."""
    p = cunha(13, 16, 2.2); o.prisma(folga(p, -.3), 0, .8, PEDRA, PEDRA, 0); o.prisma(p, .8, 14.6, ARCO, PEDRA, 0, 150, passo=4); o.nervuras(p, .8, 14.6, 2.4, .22, .4, PEDRA, 1); cornija(o, p, 5.2); cornija(o, p, 14.6, .45, .5); q = folga(p, .9); o.prisma(q, 15.2, 18.2, ARCO, None, 0, 130); o.prisma(q, 18.2, 20.6, COBRE, PEDRA, 3, p2=folga(p, 2.4))
    o.torno([(2.5, 0), (2.5, 16.4)], 12, 0, 5.4, mat=ARCO, tom=0, ext=190); cornija(o, reg(12, 2.5, 0, 0, 5.4), 16.4, .4, .4); o.torno([(2.2, 17), (2.2, 19.4)], 12, 0, 5.4, mat=ARCO, tom=0, ext=240); o.torno([(2.7, 19.4), (2.5, 20.4), (1.8, 21.8), (.8, 22.8), (.25, 23.2), (.2, 24.4), (0, 25.4)], 12, 0, 5.4, mat=COBRE, tom=LAT); o.pe(0, 15, 6, 7.6)

# ================================================================ rodovia elevada: a pista fica em z = 0 e o pilar desce dela
def pista(o, w, faixas, tom):
    c = 4.; o.prisma([(-c / 2, -w / 2), (c / 2, -w / 2), (c / 2, w / 2), (-c / 2, w / 2)], -.16, 0, CONC, None, 1, passo=9); o.quadra((-c / 2, -w / 2, 0), (c / 2, -w / 2, 0), (c / 2, w / 2, 0), (-c / 2, w / 2, 0), METAL, 7, passo=9)
    o.prisma([(-c / 2, -w * .3), (c / 2, -w * .3), (c / 2, w * .3), (-c / 2, w * .3)], -.85, -.16, CONC, None, 1, p2=[(-c / 2, -w / 2), (c / 2, -w / 2), (c / 2, w / 2), (-c / 2, w / 2)], fundo=METAL, passo=9)
    for s in (-1, 1): o.caixa(0, s * (w / 2 - .12), c, .24, 0, .55, CONC, tom=2); o.caixa(0, s * (w / 2 + .03), c, .08, .1, .24, NEON, tom=tom, ext=225); o.caixa(0, s * (w / 2 - .3), c, .07, .01, .035, NEON, tom=BRANCO, ext=70)
    for k in range(1, faixas): y = -w / 2 + w * k / faixas; meio = faixas % 2 == 0 and k == faixas // 2; o.caixa(0, y, c if meio else 1.9, .1, .01, .035, NEON, tom=AMBAR if meio else BRANCO, ext=150 if meio else 90)
@obra("via_pista", "Rodovia elevada", "ar", sem=911, trecho=4, voa=1)
def _(o): pista(o, 8.6, 4, CIANO)
@obra("via_ramal", "Alça de acesso", "ar", sem=913, trecho=4, voa=1)
def _(o): pista(o, 3.6, 1, AMBAR)
@obra("via_pilar", "Pilar da rodovia", "ar", sem=915, voa=1)
def _(o):
    o.prisma(ret(1.5, 6.8, .3), -1.7, -.85, CONC, None, 1, p2=ret(1.5, 7.8, .3), fundo=CONC); o.prisma(ret(1.3, 2, .3), -14, -1.7, CONC, None, 1, p2=ret(1.4, 3.4, .3), passo=4); o.anel(ret(1.4, 3.1, .3), -2.6, CIANO, .12, .04); o.caixa(0, 0, 1.36, 2.4, -5.6, -5.1, PINTA, tom=6)
@obra("via_ramalp", "Pilar da alça", "ar", sem=917, voa=1)
def _(o): o.prisma(ret(1, 1, .2), -9, -.85, CONC, None, 1, p2=ret(1.1, 2.2, .2), passo=4)
@obra("via_placa", "Pórtico de sinalização", "ar", sem=919, voa=1)
def _(o):
    for s in (-1, 1): o.viga((0, s * 4.1, 0), (0, s * 4.1, 4.2), .26, METAL, 1)
    o.viga((0, -4.2, 3.5), (0, 4.2, 3.5), .2, METAL, 1); o.viga((0, -4.2, 4.2), (0, 4.2, 4.2), .2, METAL, 1)
    for k in range(6): o.viga((0, -4 + k * 1.33, 3.5), (0, -3.33 + k * 1.33, 4.2), .1, METAL, 1)
    o.placa(-.1, -2, 2.5, -1, 0, 3.6, 1.8, 30, fora=.2); o.placa(.1, 2, 2.5, 1, 0, 3.6, 1.8, 28, fora=.2)

# ================================================================ a ponte vermelha: torres em lira, cabo grosso e tabuleiro de treliça
VERM = 0
@obra("rubra_torre", "Torre da Ponte Rubra", "ponte", sem=931)
def _(o):
    """140 metros. Duas pernas que se inclinam uma para a outra e se fecham em cima, como uma lira."""
    f = lambda z: 14.6 - 5.6 * (max(0, z - 6) / 88) ** 1.5; Z = [0, 6, 18, 31, 45, 59, 73, 86, 94]
    for s in (-1, 1):
        o.prisma(mov(ret(8.4, 11, 1.2), s * 14.8, 0), 0, 3.4, CONC, CONC, 1); o.prisma(mov(ret(6.8, 9, 1), s * 14.7, 0), 3.4, 6, PEDRA, PEDRA, 1); o.anel(mov(ret(8.4, 11, 1.2), s * 14.8, 0), 2.9, VERMELHO, .18)
        for a, b in zip(Z[1:], Z[2:]):
            w = lambda z: (5.2 - 2.6 * z / 94, 7 - 3.6 * z / 94); p, q = mov(ret(*w(a), .5), s * f(a), 0), mov(ret(*w(b), .5), s * f(b), 0); o.prisma(p, a, b, PINTA, PINTA, 8, p2=q, tt=8, passo=5)
            for y in (-1, 1): o.prisma(mov(ret(.5, .3), s * f(a), y * w(a)[1] / 2), a, b, PINTA, None, 9, p2=mov(ret(.5, .3), s * f(b), y * w(b)[1] / 2), passo=9)
            o.faixa(q, b - .5, 1, .3, PINTA, 9)
        o.caixa(s * f(94), 0, 2.2, 3, 94, 97, PINTA, tom=9); o.caixa(s * f(94), 0, .5, .5, 97, 98, NEON, tom=VERMELHO, ext=255)
        for z in (10, 24, 38, 52, 66, 80): o.caixa(s * (f(z) - 2.4), 0, .16, 2.4, z, z + .5, NEON, tom=QUENTE, ext=220)
    # as travessas são arcos rasos, cada uma virada para um lado
    for z, h, k in ((14, 3, 1), (43, 3.4, -1), (68, 3, 1), (90, 4, -1)):
        r = f(z) - 1.6; n = 8; pt = [(-r + 2 * r * i / n, (1 - (2 * i / n - 1) ** 2) * 2.6 * k) for i in range(n + 1)]
        for (a, za), (b, zb) in zip(pt, pt[1:]):
            for y in (-1.5, 1.5): o.quadra((a, y, z + za), (b, y, z + zb), (b, y, z + zb + h), (a, y, z + za + h), PINTA, 8) if y < 0 else o.quadra((b, y, z + zb), (a, y, z + za), (a, y, z + za + h), (b, y, z + zb + h), PINTA, 8)
            o.quadra((a, -1.5, z + za + h), (b, -1.5, z + zb + h), (b, 1.5, z + zb + h), (a, 1.5, z + za + h), PINTA, 9); o.quadra((a, 1.5, z + za), (b, 1.5, z + zb), (b, -1.5, z + zb), (a, -1.5, z + za), PINTA, 9)
        o.viga((-r, -1.62, z + .3), (r, -1.62, z + .3), .14, NEON, QUENTE, 190)
    o.pe(0, 94, 18.5, 5.4)
@obra("rubra_cabo", "Cabos da Ponte Rubra", "ar", sem=933, trecho=60)
def _(o):
    """Meio vão, de -30 (torre, z 92) a 30 (o ponto mais baixo). O motor estica e espelha."""
    n = 20
    for y in (-13.4, 13.4):
        z = lambda t: 9 + 83 * (1 - t) ** 2; q = [(-30 + 60 * k / n, y - (y / abs(y)) * 4.2 * (1 - k / n) ** 3, z(k / n)) for k in range(n + 1)]
        for k in range(n): o.viga(q[k], q[k + 1], .95, PINTA, 8)
        for k in range(1, n + 1): o.viga((q[k][0], y, .6), q[k], .16, PINTA, 9); o.caixa(q[k][0], q[k][1], .34, .34, q[k][2] + .45, q[k][2] + .8, NEON, tom=QUENTE, ext=245)
@obra("rubra_grade", "Guarda da Ponte Rubra", "ponte", sem=935, trecho=8, raso=1)
def _(o):
    o.prisma(ret(8, 1.6), -4.6, -3.8, PINTA, PINTA, 9, fundo=PINTA); o.prisma(ret(8, 1.8), -.6, .3, PINTA, PINTA, 8, fundo=PINTA)
    for k in range(2): x = -4 + k * 4; o.viga((x, 0, -4), (x + 2, 0, -.4), .5, PINTA, 8); o.viga((x + 2, 0, -.4), (x + 4, 0, -4), .5, PINTA, 8)
    o.caixa(0, 0, 8, .3, 1.35, 1.6, PINTA, tom=9, fundo=True)
    for k in range(9): o.caixa(-4 + k, 0, .14, .14, .3, 1.35, PINTA, tom=9)
    o.caixa(0, .5, 8, .1, .32, .44, NEON, tom=QUENTE, ext=170)

# ================================================================ a estaiada: um mastro em forma de vela, e os cabos abrem em leque
@obra("estai_mastro", "Mastro da Vela", "ponte", sem=941)
def _(o):
    """A pista passa entre as pernas a uns oito quadrados do chão. y é o rumo da pista."""
    f = lambda z: 8.2 - 1.2 * z / 12 if z < 12 else 7 * (1 - ((z - 12) / 40) ** .8) + .0; Z = [0, 6, 12, 20, 28, 37, 46, 52]
    for s in (-1, 1):
        o.prisma(mov(ret(4.6, 6, .8), s * 8.2, 0), -1.4, 1.2, CONC, CONC, 2)
        for a, b in zip(Z, Z[1:]):
            wa, wb = 2.3 - a * .02, 2.3 - b * .02; p, q = mov(ret(wa, 3.4 - a * .02, .3), s * max(f(a), .6), 0), mov(ret(wb, 3.4 - b * .02, .3), s * max(f(b), .6), 0); o.prisma(p, a, b, PINTA, PINTA, 1, p2=q, tt=1, passo=6)
            o.viga((s * max(f(a) - wa / 2, .1), -1.75, a), (s * max(f(b) - wb / 2, .1), -1.75, b), .14, NEON, CIANO, 235); o.viga((s * max(f(a) - wa / 2, .1), 1.75, a), (s * max(f(b) - wb / 2, .1), 1.75, b), .14, NEON, CIANO, 235)
    o.caixa(0, 0, 15, 2.2, 5.4, 6.8, PINTA, tom=1, fundo=True); o.prisma(ret(2, 2.8, .3), 52, 60, PINTA, PINTA, 1, p2=ret(.7, 1, .1)); o.caixa(0, 0, .5, .5, 60, 60.6, NEON, tom=CIANO, ext=255); o.pe(0, 12, 9.4, 1.9); o.pe(12, 52, 6.4, 1.8)
@obra("estai_cabos", "Estais da Vela", "ar", sem=943, trecho=56)
def _(o):
    """Ao longo de x, dos dois lados do mastro, da pista (z 0) até o alto."""
    for s in (-1, 1):
        for y in (-1, 1):
            for k in range(11): x = 4 + k * 2.4; z = 22 + k * 2.15; o.viga((s * x, y * 4.4, .3), (s * .5, y * max(.25, 3.4 - k * .33), z), .13, METAL, 5); o.caixa(s * x, y * 4.4, .3, .3, .3, .6, NEON, tom=CIANO, ext=240)

# ================================================================ hologramas: luz solta no ar, sempre vazada
def folha(o, Q, c, ext=150):
    for q in (Q, Q[::-1]): o.face(q, [(p[0] * .5 + 20, p[2] * .5 + 20) for p in q], HOLO, c, ext)
def pele_(o, P, n, m, c, ext, fecha=True):
    for i in range(n):
        for k in range(m): q = [P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)]; o.face(q, [(k * .5, i * .5), (k * .5 + .5, i * .5), (k * .5 + .5, i * .5 + .5), (k * .5, i * .5 + .5)], HOLO, c(i, k) if callable(c) else c, ext)
@obra("holo_medusa", "Medusa de luz", "ar", sem=951, voa=1)
def _(o):
    n, m = 9, 24; R = lambda t: 4.6 * math.sin(t * PI * .56) ** .8
    def P(i, k): t = i / n; a = k / m * TAU; r = R(t) * (1 + (.06 * math.cos(a * 8) if i > 6 else 0)); return (r * math.cos(a), r * math.sin(a), 4.4 * math.cos(t * PI * .56) + 2)
    pele_(o, lambda i, k: P(n - i, k), n, m, lambda i, k: CIANO if k % 3 else VIOLETA, 170); pele_(o, lambda i, k: tuple(np.array(P(n - i, k)) * (.55, .55, .5) + (0, 0, 1.6)), n, m, MAGENTA, 210)
    for j in range(14):
        a = j / 14 * TAU; L = 6 + (j * 7 % 5) * 1.5; r = 2.2 + (j % 3) * .8; q = [(math.cos(a + .25 * math.sin(k * .7 + j)) * r * (1 - k * .02), math.sin(a + .25 * math.sin(k * .7 + j)) * r * (1 - k * .02), 2 - L * k / 10) for k in range(11)]; w = .16 + .16 * (j % 2)
        for k in range(10): folha(o, [(q[k][0] - w, q[k][1], q[k][2]), (q[k][0] + w, q[k][1], q[k][2]), (q[k + 1][0] + w * .8, q[k + 1][1], q[k + 1][2]), (q[k + 1][0] - w * .8, q[k + 1][1], q[k + 1][2])], MAGENTA if j % 2 else CIANO, 190 - k * 12)
@obra("holo_lotus", "Lótus de luz", "ar", sem=953, voa=1)
def _(o):
    for an, (n, L, inc, c, ext) in enumerate(((10, 6.4, .35, MAGENTA, 130), (9, 5.4, .8, MAGENTA, 160), (7, 4.4, 1.15, VIOLETA, 190), (5, 3, 1.4, AMBAR, 235))):
        for j in range(n):
            a = (j + an * .5) / n * TAU; m = 6; d = (math.cos(a), math.sin(a)); lado = (-d[1], d[0])
            def P(t, s): r = L * t * math.cos(inc * (.5 + .5 * t)) + .5; z = L * t * math.sin(inc * (.5 + .6 * t)); w = L * .27 * math.sin(min(1, t * 1.06) * PI) ** .7; return (d[0] * r + lado[0] * w * s, d[1] * r + lado[1] * w * s, z - (1 - s * s) * w * .35)
            for i in range(m):
                for s0, s1 in ((-1, 0), (0, 1)): folha(o, [P(i / m, s0), P(i / m, s1), P((i + 1) / m, s1), P((i + 1) / m, s0)], c, int(ext * (.55 + .45 * i / m)))
@obra("holo_raia", "Raia de luz", "ar", sem=955, voa=1)
def _(o):
    n, m = 14, 16
    def P(i, k, b): u = i / n * 2 - 1; v = k / m; x = (4.2 * (1 - abs(u) ** 1.5) + .2) * (.5 - v) * 2 - abs(u) ** 1.7 * 2.2; e = .95 * (1 - abs(u)) ** 1.4 * math.sin(v * PI) ** .8; return (x, u * 7.6, math.sin(abs(u) * 2.4) * 1.7 + b * e)
    pele_(o, lambda i, k: P(i, k, 1), n, m, lambda i, k: CIANO if (i + k) % 5 else BRANCO, 165); pele_(o, lambda i, k: P(n - i, k, -1), n, m, VIOLETA, 130)
    q = [(-3.8 - k * .85, math.sin(k * .6) * .35, .1 + k * .06) for k in range(12)]
    for a, b in zip(q, q[1:]): folha(o, [(a[0], a[1] - .1, a[2]), (a[0], a[1] + .1, a[2]), (b[0], b[1] + .08, b[2]), (b[0], b[1] - .08, b[2])], CIANO, 200)
@obra("holo_astro", "Astro de luz", "ar", sem=957, voa=1)
def _(o):
    n, m, R = 12, 24, 3.6; pele_(o, lambda i, k: (R * math.sin(PI * (1 - i / n)) * math.cos(k / m * TAU), R * math.sin(PI * (1 - i / n)) * math.sin(k / m * TAU), R * math.cos(PI * (1 - i / n))), n, m, lambda i, k: AMBAR if (i * 5 + k * 2) % 7 < 3 else MAGENTA, 150)
    for r0, r1, inc, c in ((5, 6.4, .35, CIANO), (6.7, 7.1, .35, BRANCO), (7.8, 8, -.5, MAGENTA)):
        T = lambda r, k: (r * math.cos(k / 40 * TAU), r * math.sin(k / 40 * TAU) * math.cos(inc), r * math.sin(k / 40 * TAU) * math.sin(inc))
        for k in range(40): folha(o, [T(r0, k), T(r1, k), T(r1, k + 1), T(r0, k + 1)], c, 190)
def painel(o, w, h, sinal, cor, arco=0.):
    """Tela solta: imagem dos dois lados, canto de metal com lampadinha e nada segurando."""
    n = 8 if arco else 1; pt = [((k / n - .5) * w, -arco * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1)]
    for k in range(n):
        (a, ya), (b, yb) = pt[k], pt[k + 1]; u, v = k / n, (k + 1) / n; o.face([(a, ya, 0), (b, yb, 0), (b, yb, h), (a, ya, h)], [(u, 0), (v, 0), (v, 1), (u, 1)], PLACA, sinal, 0); o.face([(b, yb + .06, 0), (a, ya + .06, 0), (a, ya + .06, h), (b, yb + .06, h)], [(1 - v, 0), (1 - u, 0), (1 - u, 1), (1 - v, 1)], PLACA, sinal, 0)
        for z in (-.16, h + .1): o.viga((a, ya, z), (b, yb, z), .07, NEON, cor, 210)
    for s in (-1, 1):
        for z in (-.3, h + .12): o.caixa(s * (w / 2 + .1), 0, .5, .36, z, z + .2, METAL, tom=1, fundo=True); o.caixa(s * (w / 2 + .1), 0, .16, .4, z + .05, z + .15, NEON, tom=cor, ext=250)
for _i, (_n, _w, _h, _s, _c, _a) in enumerate((("Tela flutuante", 13, 7.4, 32, CIANO, 1.6), ("Tela flutuante", 13, 7.4, 34, MAGENTA, 1.6), ("Tela flutuante", 11, 6.3, 35, AMBAR, 0), ("Faixa flutuante", 4.2, 15, 17, MAGENTA, 0), ("Faixa flutuante", 4.2, 15, 20, CIANO, 0))): obra("holo_tela_%d" % (_i + 1), _n, "ar", sem=960 + _i, voa=1)(lambda o, a=(_w, _h, _s, _c, _a): painel(o, *a))
@obra("holo_anel", "Anel de anúncios", "ar", sem=970, voa=1)
def _(o):
    """Uma fita de letreiros que gira em volta da torre."""
    n = 48; R = 9; S_ = (28, 2, 30, 7, 29, 11)
    for k in range(n):
        a, b = k / n * TAU, (k + 1) / n * TAU; P = lambda t, z, r=R: (r * math.cos(t), r * math.sin(t), z); j = k // 8; u, v = (k % 8) / 8, (k % 8 + 1) / 8; o.face([P(a, 0), P(b, 0), P(b, 2.3), P(a, 2.3)], [(u, 0), (v, 0), (v, 1), (u, 1)], PLACA, S_[j], 0); o.face([P(b, 0, R - .05), P(a, 0, R - .05), P(a, 2.3, R - .05), P(b, 2.3, R - .05)], [(1 - v, 0), (1 - u, 0), (1 - u, 1), (1 - v, 1)], PLACA, S_[j], 0)
        for z in (-.2, 2.45): o.viga(P(a, z), P(b, z), .08, NEON, CIANO if z < 0 else MAGENTA, 210)

# ================================================================ o pé da torre: um pilar só, do tabuleiro até a água; entre um e outro o vão é vazio
@obra("ponte_pe", "Pé da torre", "ponte", sem=981, voa=1)
def _(o):
    o.prisma(mov(ret(8.6, 11.4, 1.4), 0, 0), -5, -.7, CONC, CONC, 1); o.prisma(mov(ret(7, 9.4, 1.2), 0, 0), -12.4, -5, CONC, CONC, 2, p2=mov(ret(8, 10.6, 1.3), 0, 0)); o.prisma(mov(ret(12, 15.5, 4), 0, 0), -15.6, -12.4, PEDRA, PEDRA, 1); o.anel(mov(ret(12, 15.5, 4), 0, 0), -12.8, QUENTE, .16)
    for s in (-1, 1): o.caixa(s * 3.62, 0, .12, .5, -11.6, -5.6, NEON, tom=QUENTE, ext=90)
