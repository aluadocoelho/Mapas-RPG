# Receitas do cenário cyberpunk: lajes cheias de máquina, dutos, lonas, remendos. Base escura azulada, cor no que brilha.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquinas import *

FERR = ["#7a5040", "#6a4a40", "#84604a"]; AZ = ["#2f3a4c", "#38445a", "#293344"]

# ================================================================ construções
@peca("predio_1", "predio", "Prédio", "construcoes", medida=(7, 7))
def _(P):                                           # torre escalonada com anel de neon
    z = laje(P, 7, 7, 2.9); poca(P, -2.3, -1.6, z, .55); poca(P, .6, 2.5, z, .4)
    laje(P, 3.9, 3.7, 3.7, AZ, x=1.2, y=.9, z0=2.8, cel=1.2); zt = 3.7
    R = 1.12; a = np.linspace(.45, TAU - .1, 44); neon(P, np.stack([1.2 + np.cos(a) * R, 1.0 + np.sin(a) * R, a * 0 + zt + .22], -1), .06, MAGENTA); [P.add(cil(.03, .2, 6), ESC, "chapa", T(1.2 + math.cos(b) * R, 1.0 + math.sin(b) * R, zt)) for b in np.arange(8) / 8 * TAU + .5]
    glifos(P, 1.2, 1.0, zt + .16, .9, 1.0, 1, CIANO, sem=2); mastro(P, 2.6, 2.25, zt, .75)
    ar(P, -.1, -.45, zt, .9, .6, .4, 1); casinha(P, 2.4, -.45, zt, .8, .7, .4, luz=None)
    ar(P, -2.5, 2.4, z, 1.4, .8, .45, 2, FERR); ar(P, -2.5, 1.35, z, 1.4, .8, .45, 2); ar(P, -1.35, 2.6, z, .6, .7, .4, 1)
    duto(P, [(-2.5, .8, z + .08), (-2.5, -.4, z + .08), (-1.1, -.4, z + .08), (-1.1, .3, z + .08)], .36, .28); duto(P, [(-.5, -2.9, z + .05), (-.5, -1.6, z + .05), (1.8, -1.6, z + .05)], .30, .24, FERR)
    cano(P, [(-3.0, -2.9, z + .1), (-3.0, .9, z + .1), (-3.0, 2.9, z + .1)], .055, "#8a5a3e"); cano(P, [(-2.85, -2.9, z + .1), (-2.85, .3, z + .1)], .04, "#5f7f86")
    casinha(P, 2.3, -2.3, z, 1.0, 1.0, .55); claraboia(P, .75, -2.45, z, 1.1, .8, CIANO); cabos(P, [(-1.6, -2.6, z + .02), (-1.0, -2.0, z + .02), (-1.7, -1.1, z + .02), (-.7, -.9, z + .02)], 4)
    placa(P, -1.7, -3.40, z + .30, 2.7, .52, 5, AMBAR, inc=.35, sem=1); neon(P, [(.2, -3.36, z + .2), (3.36, -3.36, z + .2), (3.36, -1.2, z + .2)], .03, CIANO)
    tanque(P, -1.55, -1.75, z, .42, .62, FERR)

@peca("predio_2", "predio", "Prédio", "construcoes", medida=(8, 6))
def _(P):                                           # cortiço: barracos, lonas e varal na laje
    z = laje(P, 8, 6, 2.8, ["#454553", "#3c3d4b", "#4c4d5b"], cel=1.0); poca(P, 1.3, -1.7, z, .5); r = P.r
    for (x, y, w, h, c, a) in ((-2.7, 1.6, 1.9, 1.7, ["#5f7f86", "#4e6c74"], .0), (-.7, 1.75, 1.7, 1.4, FERR, .04), (2.9, 1.5, 1.5, 1.9, ["#6a6f7a"], -.03)):
        cx(P, x, y, z, w - .15, h - .15, .5, ESC, a=a); chapa_ondulada(P, x - w / 2, x + w / 2, y - h / 2, y, z + .46, z + .60, c, a=a); chapa_ondulada(P, x - w / 2, x + w / 2, y, y + h / 2, z + .62, z + .52, [c[-1]], a=a); cx(P, x, y - h / 2 - .02, z + .32, .6, .10, .06, AMBAR, "luz", .02, brilho=1.); [cx(P, x + r.uniform(-.6, .6) * w * .5, y + r.uniform(-.3, .3) * h, z + .62, .30, .24, .05, ESC, a=r.random()) for _ in range(2)]
    lona(P, -3.6, -1.6, -1.2, .4, z + .62, "#a03f6e", .06); lona(P, -1.4, .7, -.9, .7, z + .56, "#2f7f8c", -.08); lona(P, 1.0, 2.6, -.4, .8, z + .6, "#b9822f", .1, listra="#4a3a40")
    varal(P, (-3.4, -1.75), (.4, -1.5), z + .5, 8); [neon(P, linha((-3.5, -2.1, z + .45), (-1.5, -2.2, z + .38), (.8, -2.0, z + .5), n=10), .012, "#ffcf7a", suave=False, base_=False, brilho=.5)]
    for x in np.linspace(-3.4, .7, 9): P.add(bola(.055).t(T(x, -2.1 - .08 * math.sin((x + 3.4) / 4.2 * 3.1), z + .42)), "#ffcf7a", "luz", brilho=1.)
    tanque(P, 1.55, 2.3, z, .48, .62, ["#4b6a86"]); tanque(P, .55, 2.4, z, .36, .5, ["#4b6a86"]); parabolica(P, 3.2, -.3, z, .42, a=.6); ar(P, 2.5, -1.5, z, 1.1, .7, .42, 1); ar(P, 3.45, -1.5, z, .6, .7, .42, 1, FERR)
    casinha(P, 1.5, -2.2, z, .9, .8, .5); cano(P, [(3.7, -2.5, z + .1), (3.7, 2.5, z + .1)], .05); cabos(P, [(-3.2, -2.5, z + .02), (-1, -2.6, z + .02), (.6, -1.2, z + .02), (2.2, -.6, z + .02)], 4)
    placa(P, 2.75, -2.86, z + .30, 2.1, .56, 4, MAGENTA, inc=.35, sem=3); placa(P, -3.86, .3, z + .30, .56, 2.2, 4, ACIDO, vert=True, sem=2); [ar(P, -4.1, y, z - .9, .35, .6, .5, 0) for y in (-1.9, 2.0)]

@peca("predio_3", "predio", "Prédio com heliponto", "construcoes", medida=(6, 8))
def _(P):
    z = laje(P, 6, 8, 3.4, AZ, cel=1.3); q = z + .55; n = 8; R = 2.25; pol = np.stack([np.cos((np.arange(n) + .5) / n * TAU) * R, 1.35 + np.sin((np.arange(n) + .5) / n * TAU) * R], -1)
    for x in (-1.2, 1.2):
        for y in (.2, 2.5): P.add(cil(.12, .5, 10), ACO, "chapa", T(x, y, z))
    P.add(extr(pol, q - .10, q, .03), "#3b4456", "laje"); P.add(extr((pol - [0, 1.35]) * .90 + [0, 1.35], q - .01, q + .012, .005), "#303848", "laje")
    a = np.linspace(0, TAU, 60); P.add(varre(np.stack([np.cos(a) * 1.55, 1.35 + np.sin(a) * 1.55, a * 0 + q + .012], -1), ret(.12, .012, .003)), "#c9a23c", "laje")
    for s in (-1, 1): cx(P, s * .48, 1.35, q + .010, .20, 1.45, .014, "#d8d6cc", "laje", .004)
    cx(P, 0, 1.35, q + .010, .80, .20, .014, "#d8d6cc", "laje", .004); neon(P, [(x, y, q + .03) for x, y in (pol - [0, 1.35]) * .965 + [0, 1.35]], .025, CIANO, True); [P.add(bola(.06).t(T(x, y, q + .05)), VERM, "luz", brilho=1.) for x, y in (pol - [0, 1.35]) * .965 + [0, 1.35]]
    for i in range(6): cx(P, 0, -.95 - i * .15, z + .46 - i * .085, .9, .15, .06, ACO)
    grade_piso(P, -.45, .45, -2.3, -1.85, z + .02); casinha(P, 1.9, -1.9, z, 1.1, 1.0, .55); ar(P, -2.05, -1.7, z, 1.2, 1.2, .5, 1); ar(P, -2.05, -3.0, z, 1.2, 1.0, .5, 1, FERR); duto(P, [(-1.4, -3.0, z + .08), (.5, -3.0, z + .08), (.5, -2.5, z + .08)], .32, .26); solar(P, 1.7, -3.15, z, 1.5, .8, 3, 2)
    poca(P, -.6, -2.2, z, .42); cano(P, [(2.6, -1.2, z + .1), (2.6, 3.5, z + .1)], .05, "#5f7f86"); cano(P, [(-2.6, -.9, z + .1), (-2.6, 3.5, z + .1), (-1.2, 3.5, z + .1)], .06); mastro(P, 2.35, 3.4, z, .95); neon(P, [(-2.88, -3.88, z + .2), (2.88, -3.88, z + .2)], .035, MAGENTA); placa(P, 2.88, .6, z + .30, .5, 2.4, 4, CIANO, vert=True, sem=4)

def arvore_neon(P, x, y, z, R, tons, luz=None, H=.8):
    m = P.marca(); copa(P, R, H, tons, rt=(R * .42, R * .55), folha=(.15, .10), dens=190, raiz=False, zmin=.6)
    if luz:
        for q in espalha(P.r, R * .7, R * .38, 60)[:7]: P.add(bola(.035, sub=2).t(T(q[0], q[1], H * (.98 - .35 * (q @ q) / R / R))), luz, "luz", brilho=1.)
    P.move(T(x, y, z), m)

@peca("predio_4", "predio", "Prédio com jardim suspenso", "construcoes", medida=(9, 7))
def _(P):
    z = laje(P, 9, 7, 3.1, ["#474e5a", "#3e4552", "#505865"], cel=1.2); G1 = ["#3f7a62", "#4d8a5e", "#35695c"]; RO = ["#a3527f", "#8d4a80", "#b8648c"]
    for (x0, x1, y0, y1) in ((-4.1, -2.3, .2, 3.1), (-4.1, -.4, -3.1, -1.7), (2.7, 4.1, -1.2, 3.1)):
        cx(P, (x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, .26, ACO, "chapa", .04); P.add(caixa(x1 - x0 - .2, y1 - y0 - .2, .05, .02), "#3f5a44", "terra", T((x0 + x1) / 2, (y0 + y1) / 2, z + .24)); m = P.marca()
        for q in range(int((x1 - x0) * (y1 - y0) * 4)): k = P.marca(); capim(P, 6, .06, .2, G1, .05, .8); P.move(T(P.r.uniform(x0 + .2, x1 - .2), P.r.uniform(y0 + .2, y1 - .2), z + .27), k)
    for x, y, R, t, l in ((-3.2, 2.3, .85, RO, MAGENTA), (-3.3, .95, .65, G1, None), (-3.4, -2.4, .72, G1, CIANO), (-1.9, -2.35, .60, RO, None), (3.4, 2.3, .72, G1, None), (3.4, .9, .66, RO, MAGENTA), (3.45, -.4, .5, G1, CIANO)): arvore_neon(P, x, y, z + .3, R, t, l)
    # estufa acesa
    cx(P, .3, 2.0, z, 3.4, 2.0, .3, ACO)
    P.add(caixa(3.2, 1.84, .04, .01), "#5fc896", "luz", T(.3, 2.0, z + .29), brilho=.38, tinta=lambda v: 1 + .3 * ruido(np.c_[v[:, :2] * 2, v[:, :1] * 0], 9))
    for x in np.linspace(-1.1, 1.7, 7):
        for y in (1.42, 2.0, 2.58): tufo(P, (x + P.r.normal(0, .06), y + P.r.normal(0, .04), z + .38), P.r.uniform(.15, .21), P.cores(["#3f9a5a", "#2f8060", "#6fae4a", "#b0568a"], 1, .1)[0], (.15, .08), "oval", 260, .8, brilho=0)
    for x in np.linspace(-1.6, 1.6, 7): P.add(varre([(x + .3, 1.05, z + .33), (x + .3, 2.0, z + .75), (x + .3, 2.95, z + .33)], ret(.05, .04, .01)), ESC, "chapa")
    [viga(P, (-1.35, y, h), (1.95, y, h), .05, .05, ESC, "chapa", 0) for y, h in ((2.0, z + .76), (1.5, z + .54), (2.5, z + .54))]
    # espelho d'água e passarela
    cx(P, .4, -.4, z, 3.6, 1.5, .16, ACO, "chapa", .04); P.add(caixa(3.36, 1.26, .04, .01), "#2ea3a8", "luz", T(.4, -.4, z + .14), brilho=.35, reflexo=1.); neon(P, [(-1.26, -1.01, z + .2), (2.06, -1.01, z + .2), (2.06, .21, z + .2), (-1.26, .21, z + .2)], .02, CIANO, True)
    for x in np.arange(-1.9, -1.4, .24): cx(P, x, .8, z, .2, 4.2, .05, ["#7a5a48", "#6c5042"], "madeira")
    [cx(P, .4 + i * .42, -.4, z + .17, .36, .5, .05, "#5a6472", "laje") for i in (-1, 0, 1)]
    casinha(P, .7, -2.5, z, 1.2, 1.0, .5, luz=CIANO); ar(P, 2.1, -2.6, z, .9, .8, .42, 1); ar(P, 3.2, -2.6, z, .9, .8, .42, 1); tanque(P, 2.0, -1.5, z, .30, .45, ACO); placa(P, 2.6, -3.38, z + .30, 3.0, .52, 6, MAGENTA, inc=.35, sem=0); neon(P, [(-4.36, -3.36, z + .2), (.9, -3.36, z + .2)], .03, ACIDO)

@peca("predio_5", "predio", "Prédio corporativo", "construcoes", medida=(6, 6))
def _(P):
    k = 1.0; pol = lambda s: [(-3 * s, -(3 - k) * s), (-(3 - k) * s, -3 * s), ((3 - k) * s, -3 * s), (3 * s, -(3 - k) * s), (3 * s, (3 - k) * s), ((3 - k) * s, 3 * s), (-(3 - k) * s, 3 * s), (-3 * s, (3 - k) * s)]
    z = 3.8; P.add(extr(pol(1), 0, z, .04), ACO, "chapa"); P.add(extr(pol(.93), z - .1, z + .14, .03), "#262d3a", "laje"); z2 = 4.0; P.add(extr(pol(.86), z, z2, .03), AZ, "laje"); neon(P, [(x, y, z + .13) for x, y in pol(.965)], .035, MAGENTA, True)
    # átrio de vidro em losango
    R = 1.35; P.add(extr([(R + .14, 0), (0, R + .14), (-R - .14, 0), (0, -R - .14)], z2 - .05, z2 + .12, .03), ACO, "chapa")
    for i in range(4):
        a = i * math.pi / 2; m = P.marca(); n = 8; P.add(Malha([(R, 0, z2 + .10), (0, R, z2 + .10), (0, 0, z2 + .42)], [np.array([[0, 1, 2]])]), ["#c64fd0", "#7c62e0"][i % 2], "luz", brilho=.62, reflexo=1., var=.02)
        for t in (.33, .66): viga(P, (R * (1 - t), R * t, z2 + .12), (0, 0, z2 + .44), .035, .03, ESC, "chapa", 0); viga(P, (R * (1 - t), 0, z2 + .11 + .32 * t), (0, R * (1 - t), z2 + .11 + .32 * t), .035, .03, ESC, "chapa", 0)
        viga(P, (R, 0, z2 + .12), (0, 0, z2 + .45), .07, .05, ACO, "chapa", 0); P.move(Rz(a), m)
    for x, y, a in ((-1.75, 1.45, .785), (1.75, 1.45, -.785), (1.75, -1.45, .785 + math.pi)): solar(P, x, y, z2, 1.5, .72, 3, 2, a)
    ar(P, -1.75, -1.35, z2, .8, .8, .34, 1, a=.785); ar(P, -1.05, -1.95, z2, .7, .5, .34, 1); mastro(P, 0, 2.2, z2, .5, .16); mastro(P, .42, 2.1, z2, .35, .12, luz=CIANO); casinha(P, .5, -2.05, z2, .8, .55, .32)
    for a in (0, math.pi / 2, math.pi): m = P.marca(); [cx(P, 2.94, y, z - .6, .20, .16, .7, ACO) for y in np.linspace(-1.6, 1.6, 7)]; P.move(Rz(a), m)
    placa(P, 0, -2.86, z + .30, 2.6, .44, 5, CIANO, inc=.3, sem=5)

@peca("predio_6", "predio", "Prédio de máquinas", "construcoes", medida=(5, 5))
def _(P):
    z = laje(P, 5, 5, 2.5, ["#4a4650", "#403d49", "#524d57"], FERR, cel=1.0)
    for x in (-1.25, .55): cx(P, x, 1.2, z, 1.7, 1.7, .42, FERR if x < 0 else ACO, "chapa", .05); ventoinha(P, x, 1.2, z + .42, .68, pas=6, luz=None if x < 0 else AMBAR)
    tanque(P, 1.5, -1.1, z, .62, .75, ["#4f6a48", "#5a7650"], faixa="#d8b23a"); P.add(cil(.40, .03, 24), ACIDO, "luz", T(1.5, -1.1, z + .75), brilho=.8); [P.add(varre([(1.5 + math.cos(a) * .42, -1.1 + math.sin(a) * .42, z + .79), (1.5 - math.cos(a) * .42, -1.1 - math.sin(a) * .42, z + .79)], ret(.05, .03, .01)), ESC, "chapa") for a in (0, 1.05, 2.1)]
    P.add(revol([(.34, 0), (.30, .6), (.36, .64), (.36, .72), (.26, .72), (.24, .4), (.001, .4)], 24), FERR, "chapa", T(1.95, 1.75, z)); P.add(cil(.23, .02, 18), "#ff7a2a", "luz", T(1.95, 1.75, z + .42), brilho=.7)
    duto(P, [(-1.25, .3, z + .1), (-1.25, -.7, z + .1), (.5, -.7, z + .1)], .4, .3, ACO); cano(P, [(-2.1, -2.0, z + .12), (-2.1, 2.1, z + .12)], .07); cano(P, [(-1.9, -2.0, z + .12), (-1.9, .2, z + .12)], .05, "#5f7f86"); cano(P, [(.9, -1.1, z + .2), (.9, -1.9, z + .2), (-1.2, -1.9, z + .2)], .06, "#6f8a45")
    casinha(P, -.9, -1.35, z, .8, .7, .45); poca(P, .3, -1.35, z, .3); placa(P, .9, -2.42, z + .30, 1.9, .46, 4, AMBAR, inc=.3, sem=2); cabos(P, [(-1.7, -1.9, z + .02), (-1.5, -.9, z + .02), (-.4, -.35, z + .02), (.2, .2, z + .02)], 3)

for i, (c1, c2, l, a) in enumerate(((["#5d7780", "#4f6872"], FERR, "#a03f6e", AMBAR), (FERR, ["#6d6f58", "#5d5f4e"], "#2f7f8c", CIANO), (["#74706a", "#64615e"], ["#4b6a86"], "#b9822f", MAGENTA))):
    @peca("barraco_%d" % (i + 1), "barraco", "Barraco", "construcoes", medida=(3.2, 3))
    def _(P, i=i, c1=c1, c2=c2, l=l, a=a):
        r = P.r; cx(P, 0, .2, 0, 2.7, 2.3, 1.0, ESC); s = 1 if i != 1 else -1
        chapa_ondulada(P, -1.5, .1, -.9, 1.45, 1.02, 1.22, c1, a=.02 * s); chapa_ondulada(P, -.05, 1.5, -.8, 1.4, 1.10, 1.20, c2, a=-.03 * s); chapa_ondulada(P, -.6, .6, .3, 1.5, 1.24, 1.32, [c1[-1]], a=.12 * s)
        lona(P, -1.45 if s > 0 else -.2, .3 if s > 0 else 1.45, -1.5, -.55, .98, l, .03, .06); remend = [(-1.0, .9), (.9, .2), (.5, -.35)]
        for x, y in remend: cx(P, x, y, 1.20, .5, .36, .03, r.choice([ESC, ACO, FERR][i % 3:i % 3 + 1][0]), a=r.normal(0, .3)); pregos(P, [(x + dx, y + dy, 1.245) for dx in (-.17, .17) for dy in (-.11, .11)], .02, "#9aa2ad")
        [P.add(revol([(.15, -.07), (.22, -.06), (.24, 0), (.22, .06), (.15, .07)], 20, tampa=False), "#1c1d22", "liso", T(x, y, 1.34) @ Rx(.1)) for x, y in ((-.95, .15),)]; [P.add(bloco(.22, .15, .10, 7, .1), "#7a7672", "concreto", T(x, y, 1.27) @ Rz(x)) for x, y in ((1.1, 1.0), (.2, 1.15))]
        if i == 0: parabolica(P, 1.0, .75, 1.18, .34, a=.4)
        elif i == 1: ar(P, -.85, .6, 1.2, .7, .5, .32, 1); tanque(P, .95, .85, 1.2, .3, .4, ["#4b6a86"])
        else: solar(P, .85, .6, 1.2, .8, .55, 2, 2); P.add(tubo([(-1.05, .9, 1.1), (-1.05, .9, 1.6)], .08, 10), FERR, "chapa")
        cx(P, .75 * s, -1.02, .72, .55, .12, .08, a, "luz", .02, brilho=1.); placa(P, 1.05 * s, -1.24, .84, .95, .36, 3, a, inc=.3, sem=i * 2); cabos(P, [(-1.3, 1.3, 1.25), (-.3, .8, 1.36), (.5, .0, 1.3), (1.3 * s, -.9, 1.0)], 2)

for i, (c, l) in enumerate((("#a8482f", CIANO), ("#2f6f86", AMBAR), ("#7d7f46", MAGENTA))):
    @peca("conteiner_%d" % (i + 1), "conteiner", "Contêiner", "construcoes", medida=(1.7, 4))
    def _(P, i=i, c=c, l=l):
        cx(P, 0, 0, 0, 1.58, 3.9, .98, c, "chapa", .02, var=.02); chapa_ondulada(P, -1.88, 1.88, -.72, .72, 1.0, 1.0, c, passo=.17, amp=.03, a=0) if False else None
        m = grade(-.72, .72, -1.86, 1.86, 10, 200, lambda X, Y: 1.0 + .035 * np.tanh(3 * np.sin(Y / .22 * TAU))); P.add(m, c, "chapa", var=.02)
        for s in (-1, 1): cx(P, s * .77, 0, .9, .10, 3.92, .16, hexa(c) * .8, "chapa", .02); cx(P, 0, s * 1.92, .9, 1.64, .10, .16, hexa(c) * .8, "chapa", .02)
        for a in (-1, 1):
            for b in (-1, 1): cx(P, a * .74, b * 1.88, .86, .20, .20, .24, ACO, "chapa", .03); cx(P, a * .74, b * 1.88, 1.09, .09, .05, .02, "#12141a", "liso", .005)
        if i == 0: glifos(P, 0, .1, 1.055, .8, 2.2, 3, "#d8cdb8", vert=True, brilho=0, r=.045, sem=1)
        if i == 1: ar(P, .1, 1.0, 1.03, .8, .7, .32, 1); cx(P, -.2, -.4, 1.03, .7, .6, .03, FERR, a=.1); claraboia(P, 0, -1.15, 1.0, .9, .6, l)
        if i == 2: lona(P, -.75, .75, .2, 1.7, 1.20, "#4a3a5a", .05, .08); cx(P, .2, -.9, 1.03, .6, .8, .03, ["#8d8a5a"], a=-.08); [P.add(caixa(.5, .5, .35, .02), MADC, "madeira", T(-.2, -1.2, 1.03) @ Rz(.2))]
        cx(P, 0, -2.0, .55, .9, .10, .10, l, "luz", .03, brilho=1.)

@peca("antena", "antena", "Antena", "construcoes", medida=(2.2, 2.2))
def _(P):
    P.add(caixa(2.0, 2.0, .20, .04), ["#4c5260"], "laje"); mastro(P, 0, .15, .2, 3.4, .55); P.blocos[-1]
    for k in range(4): a = k / 4 * TAU + .78; P.add(tubo([(math.cos(a) * 1.3, math.sin(a) * 1.3, .1), (0, .15, 2.4)], .012, 5), "#8a93a0", "metal"); P.add(cil(.09, .2, 10), FERR, "chapa", T(math.cos(a) * 1.28, math.sin(a) * 1.28, .1))
    parabolica(P, -.62, -.42, .75, .50, a=-.7, inc=.5); parabolica(P, .66, .52, .55, .40, a=2.2, inc=.5); cx(P, .60, -.62, .2, .5, .7, .42, ACO); neon(P, [(.42, -.62, .65), (.78, -.62, .65)], .02, ACIDO); neon(P, [(-.92, -.92, .24), (.92, -.92, .24), (.92, .92, .24), (-.92, .92, .24)], .02, CIANO, True)
    a = np.linspace(0, TAU, 30); neon(P, np.stack([np.cos(a) * .40, .15 + np.sin(a) * .40, a * 0 + 2.0], -1), .03, VERM, base_=False)

@peca("tanque", "tanque", "Tanque químico", "construcoes", medida=(2.4, 2.4))
def _(P):
    P.add(cil(1.12, .18, 40), ["#4c5260"], "laje"); tanque(P, 0, 0, .1, .95, 1.6, ["#50665a", "#5c7264"], tampa=False, faixa="#d8b23a"); P.add(cil(.42, .03, 26), ACIDO, "luz", T(0, 0, 1.69), brilho=.85)
    P.add(revol([(.42, 1.66), (.50, 1.70), (.50, 1.76), (.42, 1.78)], 30, tampa=False), ACO, "chapa"); [viga(P, (-math.cos(a) * .44, -math.sin(a) * .44, 1.76), (math.cos(a) * .44, math.sin(a) * .44, 1.76), .05, .04, ESC, "chapa", 0) for a in (.4, 1.45, 2.5)]
    cano(P, [(.62, .5, 1.6), (1.02, .78, 1.6), (1.02, .78, .1)], .08, "#8a5a3e"); cano(P, [(-.55, .62, 1.6), (-.80, .88, 1.6), (-.8, .88, .1)], .06, "#5f7f86"); grade_piso(P, -.35, .35, -1.18, -.92, 1.5); [cx(P, s * .2, -1.16, .1, .04, .04, 1.5, ACO) for s in (-1, 1)]
    P.add(extr(disco(.32, 30, .6, 7), 0, .012, .003), ACIDO, "luz", T(.92, -.72, .18), brilho=.6); P.add(extr([(0, .18), (-.17, -.12), (.17, -.12)], 0, .02, .01), "#e0b83a", "pintura", T(-.66, -.28, 1.56)); P.add(caixa(.03, .12, .01, .002), "#16181d", "liso", T(-.66, -.25, 1.585))

# ================================================================ natureza
for i, l in enumerate((MAGENTA, CIANO)):
    @peca("palmeira_%d" % (i + 1), "palmeira", "Palmeira sintética", "natureza", medida=(2, 2))
    def _(P, i=i, l=l): palmeira(P, 1.0, 1.9, ["#3f8a78", "#357868", "#4b9a80"] if i == 0 else ["#6a4f92", "#5b4584", "#7a5ca0"], l, 11 + i * 2)
for i, c in enumerate((["#7d7a88", "#6c6978"], ["#8a8290", "#746d7c"])):
    @peca("arvore_seca_%d" % (i + 1), "arvore_seca", "Árvore seca", "natureza", medida=(2.2, 2.2), semente=77 + i * 4)
    def _(P, c=c, i=i):
        seca(P, .9, 1.6, c)
        if i: q = linha((-.6, -.3, 1.1), (0, .2, 1.45), (.5, -.1, 1.2), (.7, .5, 1.0), n=6); P.add(tubo(q, .010, 5), "#1c1f27", "liso"); [P.add(bola(.04, sub=2).t(T(*p)), "#ffcf7a", "luz", brilho=1.) for p in q[::3]]
for i, (t, l) in enumerate(((["#3f7a62", "#4d8a5e"], CIANO), (["#8d4a80", "#a3527f"], None))):
    @peca("arbusto_%d" % (i + 1), "arbusto", "Arbusto em canteiro", "natureza", medida=(1.2, 1.2))
    def _(P, t=t, l=l):
        P.add(extr(np.array([(1, .42), (.42, 1), (-.42, 1), (-1, .42), (-1, -.42), (-.42, -1), (.42, -1), (1, -.42)]) * .59, 0, .24, .04), ACO, "chapa"); P.add(extr(disco(.48, 20), .2, .26, .02), "#3a3530", "terra"); arvore_neon(P, 0, 0, .2, .50, t, None, .5)
        if l: a = np.linspace(0, TAU, 9)[:-1] + .39; neon(P, [(math.cos(b) * .585, math.sin(b) * .585, .25) for b in a], .02, l, True)

for i in range(4):
    @peca("sucata_%d" % (i + 1), "sucata", "Sucata", "natureza", medida=[(2.4, 2.4), (2.0, 2.0), (1.7, 1.7), (1.4, 1.4)][i])
    def _(P, i=i):
        r = P.r; R = [1.1, .92, .78, .66][i]; P.add(bola(R * .85, R * .8, R * .42, i, .5), "#3a3438", "terra"); C = [FERR, ACO, ESC, ["#8a7a3a"], ["#7a3f3a"], ["#3f6a78"]]
        if i in (0, 2): m = P.marca(); carro(P, 1.3, 2.3, "#6a5a4a" if i == 0 else "#4a6068", acab="lataria_suja", aceso=False, vidro="#14171c", farol="#4a4a48", lanterna_="#5a2a26"); P.move(T(.05, .05, .32) @ Rz(.7 + i) @ Ry(.12) @ E(.80 if i == 0 else .62), m)
        for k in range([44, 40, 30, 26][i]):
            a = r.random() * TAU; q = R * math.sqrt(r.uniform(.12 if i in (0, 2) else 0, .85)); z = R * .42 * (1 - (q / R) ** 2) + r.uniform(0, .08); M = T(math.cos(a) * q, math.sin(a) * q, z) @ Rz(r.random() * TAU) @ Rx(r.normal(0, .35)) @ Ry(r.normal(0, .35)); c = C[r.integers(len(C))]; t = r.integers(6)
            if t == 0: P.add(caixa(r.uniform(.3, .6), r.uniform(.2, .4), .04, .012), c, "chapa", M)
            elif t == 1: P.add(tubo([(-.3, 0, 0), (.05, .02, 0), (.3, .12, 0)], .045, 9), c, "chapa", M)
            elif t == 2: P.add(caixa(.26, .22, .18, .03), c, "chapa", M); P.add(cil(.07, .02, 14, .004), "#16181d", "liso", M @ T(0, 0, .18))
            elif t == 3: P.add(revol([(.10, -.06), (.17, -.055), (.19, 0), (.17, .055), (.10, .06)], 20, tampa=False), "#1c1d22", "liso", M)
            elif t == 4: n = 10; b = np.arange(n * 4) / (n * 4) * TAU; q2 = .14 * np.where(np.arange(n * 4) % 4 < 2, 1.15, .92); P.add(extr(np.stack([np.cos(b) * q2, np.sin(b) * q2], -1), 0, .05, .008), c, "chapa", M); P.add(cil(.05, .02, 12, .003), "#16181d", "liso", M @ T(0, 0, .045))
            else: P.add(grade(-.2, .2, -.15, .15, 26, 4, lambda X, Y: .02 * np.sin(X * 45)), c, "chapa", M)
        cabos(P, [(-R * .7, -R * .2, .25), (0, R * .3, R * .5), (R * .6, -R * .3, .3)], 2); i in (1, 3) and P.add(caixa(.16, .10, .06, .015), ACIDO if i == 1 else VERM, "luz", T(R * .2, -R * .15, R * .5), brilho=.9)
@peca("pneus", "pneus", "Pilha de pneus", "natureza", medida=(1.1, 1.1))
def _(P):
    def pn(x, y, z, R, inc=0, a=0):
        M = T(x, y, z) @ Rz(a) @ Rx(inc); P.add(revol([(R * .55, 0), (R * .62, -.03), (R * .92, -.01), (R, .05), (R, .13), (R * .92, .19), (R * .62, .21), (R * .55, .18), (R * .55, 0)], 34, tampa=False), ["#565963", "#4a4d57", "#62656f"], "liso", M, reflexo=.2); P.inst(caixa(.05, .035, .02, .006), [M @ T(math.cos(b) * R * .93, math.sin(b) * R * .93, .185) @ Rz(b) for b in np.arange(26) / 26 * TAU], "#6c707b", "liso"); P.add(revol([(R * .74, .205), (R * .77, .218), (R * .80, .205)], 34, tampa=False), "#7d818c", "liso", M)
    pn(-.22, .20, 0, .28); pn(-.20, .22, .21, .28); pn(.27, .18, 0, .27); pn(.02, -.26, 0, .28); pn(.03, -.24, .21, .27); pn(.02, .04, .40, .28, .12, .4); P.add(revol([(.10, 0), (.15, .03), (.15, .08), (.06, .10)], 18), ACO, "chapa", T(.27, .18, .06))
for i in range(2):
    @peca("pedra_%d" % (i + 1), "pedra", "Bloco de concreto quebrado", "natureza", medida=(1.4, 1.4))
    def _(P, i=i):
        r = P.r; c = ["#7d828c", "#6e737e", "#8a8e96"]
        for k, (x, y, s) in enumerate(((-.08, .10, 1.0), (.36, -.30, .55), (-.42, -.36, .42), (.40, .38, .34))): n = 7; a = np.sort(r.uniform(0, TAU, n) * .5 + np.arange(n) / n * TAU * .5 + np.arange(n) * .2); a = np.arange(n) / n * TAU + r.uniform(-.25, .25, n); q = .50 * s * r.uniform(.75, 1.1, n); P.add(extr(np.stack([np.cos(a) * q, np.sin(a) * q * .85], -1), 0, .34 * (s ** .5), .035), c, "concreto", T(x, y, -.02) @ Rz(r.random()) @ Rx(r.normal(0, .16)) @ Ry(r.normal(0, .16)))
        for k in range(5): a = r.uniform(-.6, 1.6) + (k % 2) * 3; b = np.array([math.cos(a), math.sin(a), 0]); P.add(tubo(linha(b * .34 + [0, 0, .2], b * .52 + [0, 0, .24], b * .66 + [r.normal(0, .06), r.normal(0, .06), .18], n=5), .017, 6), "#8a4b2e", "ferro")
        for k in range(16): a = r.random() * TAU; q = r.uniform(.4, .66); s = r.uniform(.03, .07); P.add(pedra(s, s, s * .7, k, 6, .1, 2).t(T(math.cos(a) * q, math.sin(a) * q, 0)), c, "concreto")
        if i: P.add(caixa(.5, .08, .006, .002), "#d8b23a", "concreto", T(-.08, .12, .325) @ Rz(.5))

# ================================================================ rua
def faixa_luz(c, y0=.10, y1=.94, u0=.86, u1=.93):
    return lambda X, Y, t, U, p, alt_, lado: p((np.abs(U) > u0) & (np.abs(U) < u1) & (t > y0) & (t < y1), c, .95)
@peca("carro_1", "carro", "Carro esportivo", "rua", medida=(1.7, 3.2))
def _(P):
    def pt(X, Y, t, U, p, al, la): faixa_luz(CIANO, .14, .90)(X, Y, t, U, p, al, la); p((np.abs(np.abs(X) - .16) < .05) & (al < .9) & (t < .3) & (t > .07), "#20232c"); p((np.abs(X) < .30) & (t > .80) & (np.sin(t * 190) > 0) & (t < .93), "#14161c")
    carro(P, 1.62, 3.15, "#a82f63", cab=(.30, .46, .62, .80), hcapo=.34, hb=.40, hc=.28, wcab=.72, cunha=.14, bico=.10, canto=2.2, pinta=pt, farol="#d8f6ff", portas=1); cx(P, 0, 1.46, .55, 1.4, .16, .05, "#20232c", "chapa", .02)
@peca("carro_2", "carro", "Táxi", "rua", medida=(1.7, 3.2))
def _(P):
    def pt(X, Y, t, U, p, al, la): k = ((np.floor(X / .10) + np.floor(Y / .10)) % 2 == 0); p((np.abs(U) > .80) & (np.abs(U) < .97) & (t > .30) & (t < .80), "#1c1e25"); p((np.abs(U) > .80) & (np.abs(U) < .97) & (t > .30) & (t < .80) & k, "#d9b23f")
    carro(P, 1.58, 3.15, "#d09a2e", cab=(.28, .40, .74, .87), pinta=pt, acab="lataria_suja"); cx(P, 0, .10, .82, .74, .24, .12, AMBAR, "luz", .03, brilho=.9); glifos(P, 0, .10, .945, .6, .18, 3, "#3a2410", brilho=0, sem=1); ar(P, 0, .62, .80, .5, .36, .14, 1); neon(P, [(-.45, -.36, .84), (.45, -.36, .84)], .02, MAGENTA)
@peca("carro_3", "carro", "Carro remendado", "rua", medida=(1.7, 3.2))
def _(P):
    def pt(X, Y, t, U, p, al, la): p((t < .29) & (X > .05) & (X < .60) & (t > .07), "#8a4b32"); p((t > .60) & (X < -.45), "#7a7f88"); p((np.abs(X - .28) < .02) & (np.abs((t * 40) % 1 - .5) < .3) & (t < .29) & (t > .07), "#2a2c33")
    carro(P, 1.56, 3.0, "#4a6a72", cab=(.29, .41, .86, .95), pinta=pt, acab="lataria_suja", portas=2, htras=.5); cano(P, [(-.52, -.28, .90), (-.52, 1.02, .90)], .03, "#8a93a0", "metal", False); cano(P, [(.52, -.28, .90), (.52, 1.02, .90)], .03, "#8a93a0", "metal", False)
    for y in (-.05, .75): cano(P, [(-.55, y, .92), (.55, y, .92)], .028, "#8a93a0", "metal", False)
    cx(P, -.14, .18, .93, .52, .44, .24, ["#6a5a3f"], "tecido", .05, .1); cx(P, .28, .52, .93, .34, .46, .20, FERR, a=-.1); P.add(revol([(.13, -.06), (.22, -.05), (.24, 0), (.22, .05), (.13, .06)], 22, tampa=False), "#1c1d22", "liso", T(-.20, .72, 1.02)); neon(P, [(-.6, -1.30, .46), (-.2, -1.40, .48)], .018, ACIDO)
@peca("carro_4", "carro", "Viatura", "rua", medida=(1.7, 3.2))
def _(P):
    def pt(X, Y, t, U, p, al, la): p((t < .28) & (np.abs(X) < .50) & (t > .07), "#aab4c0"); p((np.abs(U) > .72) & (t > .30) & (t < .55) & (la < .05), "#aab4c0"); faixa_luz(CIANO, .60, .92)(X, Y, t, U, p, al, la)
    carro(P, 1.64, 3.2, "#262c3a", cab=(.29, .42, .72, .85), pinta=pt, cunha=.05, bico=.05); cx(P, 0, -.02, .80, 1.0, .22, .06, "#15181f"); cx(P, -.27, -.02, .84, .42, .17, .08, "#ff3a40", "luz", .025, brilho=1.); cx(P, .27, -.02, .84, .42, .17, .08, "#3a7cff", "luz", .025, brilho=1.); glifos(P, 0, .42, .835, .6, .3, 3, "#c9d3de", brilho=0, sem=4); mastro(P, .42, .70, .8, .3, .05, luz=VERM)
    P.add(tubo([(-.62, -1.60, .30), (.62, -1.60, .30)], .05, 8), "#4d5664", "metal")
@peca("van", "van", "Van", "rua", medida=(1.9, 3.8))
def _(P):
    def pt(X, Y, t, U, p, al, la): faixa_luz(MAGENTA, .30, .95, .90, .95)(X, Y, t, U, p, al, la); [p((np.abs(t - k) < .004) & (np.abs(X) < .7), "#343a48") for k in (.35, .48, .61, .74)]
    carro(P, 1.78, 3.75, "#565f72", cab=(.10, .21, .955, .985), hc=.62, hb=.52, wcab=.90, pinta=pt, acab="lataria_suja", portas=1); ar(P, -.25, 1.05, 1.13, .8, .8, .24, 1); parabolica(P, .38, .30, 1.0, .30, a=.8); cx(P, .3, -.42, 1.14, .5, .4, .05, FERR, a=.1); neon(P, [(-.66, -.95, 1.2), (.66, -.95, 1.2)], .03, AMBAR); cano(P, [(-.66, -.6, 1.2), (-.66, .5, 1.2)], .05, "#5f7f86")
@peca("moto", "moto", "Moto", "rua", medida=(.7, 1.6))
def _(P): moto(P)
for i, l in enumerate((CIANO, MAGENTA)):
    @peca("poste_%d" % (i + 1), "poste", "Poste de neon", "rua", medida=(.8, .8))
    def _(P, i=i, l=l):
        cx(P, 0, .22, 0, .30, .30, .2, ESC, "chapa", .04); P.add(cil(.055, 2.2, 10), ACO, "chapa", T(0, .22, 0))
        if i == 0: a = np.linspace(0, TAU, 28); neon(P, np.stack([np.cos(a) * .27, np.sin(a) * .27 - .06, a * 0 + 2.2], -1), .042, l); viga(P, (0, .25, 2.2), (0, -.33, 2.2), .06, .05, ACO, "chapa", 0); P.add(cil(.09, .06, 14), BRANCO, "luz", T(0, -.06, 2.2), brilho=1.)
        else: viga(P, (-.36, .08, 2.2), (.36, .08, 2.2), .10, .07, ACO, "chapa", 0); [cx(P, s * .24, -.08, 2.12, .22, .44, .06, ACO, "chapa", .02) for s in (-1, 1)]; [cx(P, s * .24, -.08, 2.17, .13, .36, .04, l, "luz", .015, brilho=1.) for s in (-1, 1)]; cx(P, 0, .22, 2.2, .16, .16, .10, ESC)
for i, l in enumerate((MAGENTA, CIANO, AMBAR)):
    @peca("letreiro_%d" % (i + 1), "letreiro", "Letreiro", "rua", medida=(1.6, .5))
    def _(P, i=i, l=l): placa(P, 0, 0, 1.5, 1.55, .46, 4 - (i == 2), l, inc=.2, sem=i * 2, moldura=[CIANO, MAGENTA, VERM][i]); [P.add(cil(.045, 1.35, 8), ESC, "chapa", T(s * .55, .06, 0)) for s in (-1, 1)]
def barraca_comida(P, c1, c2, l, modo):
    cx(P, 0, -.10, 0, 2.2, 1.3, .55, ESC); cx(P, 0, -.66, .5, 2.34, .34, .08, ["#7a5a48", "#6c5042"], "madeira", .02); [P.add(cil(.12, .36, 14), ["#7a3f3a"], "chapa", T(x, -.98, 0)) for x in (-.8, -.27, .27, .8)]
    for i, x in enumerate((-.85, -.35, .3, .85)):
        if i % 2: prato(P, x, -.66, .58, .11, "#cfd6da"); P.add(bola(.07, .07, .035).t(T(x, -.66, .61)), "#e0963a", "liso")
        else: P.add(revol([(.05, 0), (.10, .08), (.085, .08), (.07, .05), (.001, .05)], 16), "#c94a3a", "liso", T(x, -.66, .58)); P.add(cil(.08, .01, 14, .002), "#e6c070", "liso", T(x, -.66, .64))
    A, B = hexa(c1), hexa(c2); W = 2.36; n = 8; y0, y1 = -.48, .74
    pano(P, -W / 2, W / 2, y0, y1, lambda X, Y: (X, Y, 1.0 + .28 * (Y - y0) / (y1 - y0) - .06 * np.sin((Y - y0) / (y1 - y0) * math.pi) - .10 * np.clip((y0 + .10 - Y) / .10, 0, 1)), None, lambda x, y: np.where((np.floor((x / W + .5) * n).astype(int) % 2 == 0)[:, None], A, B), 90, 30)
    if modo == 0: ventoinha(P, .7, .42, 1.30, .2); cx(P, .7, .42, 1.12, .5, .5, .18, ACO); placa(P, -.35, .36, 1.42, 1.1, .36, 3, l, inc=.15, sem=1)
    else: tanque(P, -.8, .42, 1.15, .18, .3, ["#b04a3a"]); placa(P, .25, .36, 1.42, 1.3, .36, 4, l, inc=.15, sem=3); duto(P, [(-.4, .5, 1.2), (-.4, .1, 1.2)], .18, .14)
    neon(P, [(-W / 2, y0 + .02, .99), (W / 2, y0 + .02, .99)], .022, l); [P.add(bola(.06, .06, .08).t(T(x, y0 - .10, .86)), "#ff6a4a" if modo == 0 else "#ffd07a", "luz", brilho=1.) for x in np.linspace(-1.0, 1.0, 5)]
@peca("barraca_1", "barraca", "Barraca de comida", "rua", medida=(2.4, 1.8))
def _(P): barraca_comida(P, "#8f2f45", "#c9b79a", AMBAR, 0)
@peca("barraca_2", "barraca", "Barraca de comida", "rua", medida=(2.4, 1.8))
def _(P): barraca_comida(P, "#1f5f6a", "#3a3550", MAGENTA, 1)
@peca("maquina", "maquina", "Máquina de venda", "rua", medida=(.9, .7))
def _(P):
    cx(P, 0, .06, 0, .86, .54, 1.2, "#b03a4a", "chapa", .03); cx(P, 0, .16, 1.18, .60, .26, .06, ESC); ventoinha(P, .16, .16, 1.23, .09); m = P.marca(); cx(P, 0, 0, 0, .84, .26, .05, "#1b2030", "liso", .01); [P.add(cil(.034, .03, 10, .006), c, "luz", T(-.27 + i * .11, .055 - j * .10, .045), brilho=.85) for j in range(2) for i, c in enumerate((CIANO, MAGENTA, ACIDO, AMBAR, CIANO))]; cx(P, .33, 0, .04, .09, .19, .03, BRANCO, "luz", .008, brilho=.9); P.move(T(0, -.18, 1.12) @ Rx(.45), m); cx(P, 0, -.33, .3, .5, .06, .1, CIANO, "luz", .01, brilho=.6)
@peca("lixeira", "lixeira", "Caçamba", "rua", medida=(1.8, 1))
def _(P):
    c = ["#3f6a58"]; r = P.r; cx(P, 0, 0, .06, 1.62, .84, .4, "#1b1e24", "liso")
    for s in (-1, 1): cx(P, 0, s * .43, .05, 1.74, .08, .72, c, "chapa", .02); cx(P, s * .84, 0, .05, .08, .84, .72, c, "chapa", .02); [cx(P, x, s * .48, .1, .07, .07, .6, c, "chapa", .015) for x in (-.55, 0, .55)]; [P.add(cil(.07, .06, 12), "#1c1d22", "liso", T(s * .7, t * .4, 0)) for t in (-1, 1)]
    cx(P, .43, .02, .77, .84, .92, .05, c, "chapa", .02); [cx(P, .43, y, .81, .74, .05, .03, c, "chapa", .01) for y in (-.25, 0, .25)]
    for i in range(16): x, y = r.uniform(-.72, -.06), r.uniform(-.32, .32); k = r.integers(3); M = T(x, y, .58 + r.uniform(0, .12)) @ Rz(r.random() * 6) @ Rx(r.normal(0, .3)); P.add([bola(.15, .13, .12, i, .35), caixa(.26, .2, .14, .02), caixa(.3, .16, .02, .005)][k], [["#23252e", "#2c2a38"], ["#8a6a48"], ["#c2bcae", "#a83a44", "#3f8a98"]][k], ["liso", "madeira", "liso"][k], M, reflexo=.5 if k == 0 else .1)
@peca("barreira", "barreira", "Barreira", "rua", medida=(1.8, .4))
def _(P):
    P.add(varre([(-.89, 0, 0), (-.86, 0, 0), (.86, 0, 0), (.89, 0, 0)], np.array([(-.19, 0), (.19, 0), (.19, .10), (.10, .22), (.07, .52), (.055, .55), (-.055, .55), (-.07, .52), (-.10, .22), (-.19, .10)]), [.94, 1, 1, .94]), ["#7d828c"], "concreto")
    [cx(P, x, 0, .545, .14, .12, .012, "#d8a83a", "laje", .004, a=.5) for x in np.linspace(-.7, .7, 7)]; [P.add(cil(.045, .05, 12), VERM, "luz", T(s * .76, 0, .55), brilho=1.) for s in (-1, 1)]
@peca("drone", "drone", "Drone", "rua", medida=(1, 1))
def _(P):
    for a in (.785, 2.356, 3.927, 5.498):
        x, y = math.cos(a) * .34, math.sin(a) * .34; viga(P, (0, 0, .62), (x, y, .64), .07, .05, ESC, "chapa", 0); P.add(revol([(.145, .60), (.165, .62), (.165, .68), (.145, .70)], 24, tampa=False), ACO, "chapa", T(x, y, 0)); b = P.r.random() * 3; [P.add(extr([(0, -.018), (.13, -.03), (.13, .015), (0, .018)], 0, .012, .003), "#9aa4b0", "metal", T(x, y, .665) @ Rz(b + k * math.pi)) for k in (0, 1)]; P.add(cil(.03, .1, 10), "#22262f", "metal", T(x, y, .6)); P.add(bola(.022).t(T(x * 1.44, y * 1.44, .66)), VERM if y > 0 else ACIDO, "luz", brilho=1.)
    P.add(bloco(.26, .34, .16, 2, .02, .5).t(T(0, 0, .56)), ["#c2683a"], "chapa"); P.add(bloco(.16, .16, .06, 3, .02, .5).t(T(0, .05, .70)), ESC, "chapa"); P.add(bola(.06, .05, .05).t(T(0, -.15, .64)), CIANO, "luz", brilho=1.); neon(P, [(-.09, .06, .74), (.09, .06, .74)], .012, CIANO, base_=False)
def pintado(P, pol, cor, s=0, gasto=.35, dens=70):
    """Tinta gasta no chão, com falhas."""
    x0, y0 = np.min(pol, 0); x1, y1 = np.max(pol, 0); d = 1 / dens; xs, ys = np.arange(x0, x1, d), np.arange(y0, y1, d); X, Y = np.meshgrid(xs, ys); p = np.stack([X + d / 2, Y + d / 2], -1).reshape(-1, 2); g = fbm(np.c_[p * 3.2, p[:, :1] * 0 + s], 4, s); q = p[(g < .42 - gasto * .55 + .25) & dentro(p, pol)]
    P.inst(Malha([(0, 0, .012), (d, 0, .012), (d, d, .012), (0, d, .012)], [np.array([[0, 1, 2, 3]])]), [T(a - d / 2, b - d / 2, 0) for a, b in q], cor, "laje", var=0)
ret_ = lambda x0, x1, y0, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
@peca("faixa", "faixa", "Faixa tracejada", "rua", chato=True, quadro=(.24, 1.24))
def _(P): pintado(P, ret_(-.09, .09, -.6, .6), "#c9b45a", 1)
@peca("pedestre", "pedestre", "Faixa de pedestre", "rua", chato=True, quadro=(3.04, 1.64))
def _(P): [pintado(P, ret_(-1.5 + i * .46, -1.5 + i * .46 + .24, -.8, .8), "#b9bfc4", i, .5) for i in range(7)]
@peca("bueiro", "bueiro", "Bueiro", "rua", medida=(.8, .8), chato=True)
def _(P):
    P.add(revol([(.40, 0), (.39, .03), (.34, .03), (.33, .01)], 36, tampa=False), ACO, "chapa"); P.add(cil(.33, .012, 32, .003), "#ff8a3a", "luz", brilho=.35)
    for i in range(6): y = -.25 + i * .10; l = 2 * math.sqrt(.33 ** 2 - y * y); cx(P, 0, y, .012, l, .055, .022, ACO, "chapa", .006)
    cx(P, 0, 0, .014, .06, .64, .024, ACO, "chapa", .006); r = P.r

# ================================================================ interior
PAR = ["#4c5668", "#424b5c"]
def batente_c(P, l=None, d=.40):
    for s in (-1, 1): cx(P, s * .43, 0, 0, .14, d, .86, PAR, "chapa", .03); l and neon(P, [(s * .43, -d / 2 + .06, .88), (s * .43, d / 2 - .06, .88)], .022, l)
@peca("porta", "porta", "Porta deslizante", "interior", medida=(1, .4), quadro=(1.04, .44))
def _(P):
    cx(P, 0, 0, 0, .74, .34, .03, "#22262f", "chapa", .01); batente_c(P, VERM)
    for s in (-1, 1): cx(P, s * .182, 0, 0, .355, .15, .76, ACO, "chapa", .025); cx(P, s * .182, 0, .755, .26, .05, .02, ESC, "chapa", .006)
    neon(P, [(0, -.07, .78), (0, .07, .78)], .014, VERM, base_=False)
@peca("porta_aberta", "porta_aberta", "Porta deslizante aberta", "interior", medida=(1, .4), quadro=(1.04, .44))
def _(P):
    cx(P, 0, 0, 0, .74, .34, .03, "#22262f", "chapa", .01); batente_c(P, ACIDO); neon(P, [(-.34, 0, .035), (.34, 0, .035)], .014, ACIDO, base_=False, brilho=.7)
    for s in (-1, 1): cx(P, s * .325, 0, 0, .08, .15, .76, ACO, "chapa", .02)
    [P.add(extr([(0, .05), (.07, -.03), (0, -.0), (-.07, -.03)], .03, .038, .003), "#d8a83a", "laje", T(x, y, 0)) for x in (-.15, .15) for y in (-.10, .10)]
@peca("janela", "janela", "Janela", "interior", medida=(1, .3), quadro=(1.04, .34))
def _(P):
    [cx(P, s * .45, 0, 0, .10, .30, .84, PAR, "chapa", .025) for s in (-1, 1)]; cx(P, 0, 0, 0, .82, .28, .40, PAR, "chapa", .02); cx(P, 0, 0, .4, .80, .09, .26, "#4fb8d0", "luz", .01, brilho=.45, reflexo=1.); [cx(P, 0, s * .10, .4, .82, .05, .30, ESC, "chapa", .012) for s in (-1, 1)]; [cx(P, x, 0, .4, .035, .2, .31, ESC, "chapa", .008) for x in (-.14, .14)]
@peca("servidor", "servidor", "Servidor", "interior", medida=(1, .8))
def _(P):
    for s in (-1, 1): cx(P, s * .245, .03, 0, .47, .70, 1.3, ["#2c3342", "#343c4d"], "chapa", .03); ventoinha(P, s * .245, .14, 1.30, .15); m = P.marca(); cx(P, 0, 0, 0, .44, .24, .05, "#171b25", "liso", .01); [cx(P, -.12 + i * .08, .07 - j * .07, .045, .055, .026, .015, [CIANO, ACIDO, CIANO, AMBAR, MAGENTA][(i * 3 + j * 2 + (s > 0)) % 5], "luz", .004, brilho=1.) for i in range(4) for j in range(3)]; P.move(T(s * .245, -.27, 1.24) @ Rx(.4), m)
    cabos(P, [(-.3, .34, 1.32), (-.05, .24, 1.40), (.2, .36, 1.32)], 3, .02, (CIANO[:0] or "#8a3a4a", "#2f5f7a", "#8a7a3a"), .04)
@peca("mesa_holo", "mesa_holo", "Mesa holográfica", "interior", medida=(1.8, 1.8))
def _(P):
    n = 8; q = lambda R: np.stack([np.cos((np.arange(n) + .5) / n * TAU) * R, np.sin((np.arange(n) + .5) / n * TAU) * R], -1); P.add(extr(q(.95), 0, .50, .06), ACO, "chapa"); P.add(extr(q(.80), .45, .53, .02), "#141b2a", "liso", reflexo=.9); neon(P, [(x, y, .53) for x, y in q(.80)], .022, CIANO, True); f = lambda X, Y: np.clip(.05 + .30 * np.exp(-((X + .15) ** 2 + (Y - .1) ** 2) * 9) + .20 * np.exp(-((X - .3) ** 2 + (Y + .2) ** 2) * 14) + .05 * ruido(np.stack([X * 5, Y * 5, X * 0], -1), 4), .02, 1)
    for i in range(13):
        for ax in (0, 1):
            t = -.6 + i * .1; L = math.sqrt(max(.0, .70 ** 2 - t * t)); u = np.linspace(-L, L, 26); X, Y = (u, u * 0 + t) if ax == 0 else (u * 0 + t, u); z = f(X, Y); P.add(tubo(np.stack([X, Y, .54 + z], -1), .0095, 5), CIANO, "luz", brilho=.85, tinta=lambda v: np.array([[.10, .40, .62]]) + np.clip((v[:, 2:3] - .60) / .26, 0, 1) * [[2.6, .55, .45]], var=0)
    for cxx, cyy, n_, R_ in ((-.15, .1, 4, .34), (.3, -.2, 3, .24)):          # curvas de nível do holograma
        for k in range(n_): b = np.linspace(0, TAU, 40); q_ = R_ * (k + .6) / n_ * (1 + .16 * np.sin(b * 3 + k + cxx * 9) + .10 * np.sin(b * 5 + k)); P.add(tubo(np.stack([cxx + np.cos(b) * q_, cyy + np.sin(b) * q_, b * 0 + .95 - k * .05], -1), .0125, 5), [BRANCO, "#ff9ad8", MAGENTA, ROXO][k], "luz", brilho=1., var=0)
    P.add(cil(.03, .3, 8), AMBAR, "luz", T(-.15, .1, .9), brilho=1.); P.add(revol([(.10, 1.0), (.12, 1.01), (.10, 1.02)], 20, tampa=False), MAGENTA, "luz", T(-.15, .1, 0), brilho=1.); [cx(P, math.cos(a) * .87, math.sin(a) * .87, .5, .10, .26, .03, [AMBAR, ACIDO, CIANO, MAGENTA][int(k)], "luz", .01, a, brilho=.6) for k, a in enumerate((0, math.pi / 2, math.pi, math.pi * 1.5))]
@peca("mesa", "mesa", "Mesa", "interior", medida=(2, 1))
def _(P):
    cx(P, 0, 0, .42, 2, 1, .08, ["#59616f"], "chapa", .03); cx(P, 0, 0, .49, 1.86, .86, .015, ["#3a4252"], "laje", .005); [cx(P, a * .85, b * .38, 0, .1, .1, .44, ESC) for a in (-1, 1) for b in (-1, 1)]; m = P.marca(); cx(P, 0, 0, 0, .44, .30, .025, "#22262f", "metal", .01); cx(P, 0, .02, .02, .38, .16, .01, "#59616f", "liso", .003); P.move(T(-.45, .02, .505) @ Rz(.15), m); m = P.marca(); cx(P, 0, 0, 0, .44, .28, .02, "#22262f", "metal", .01); cx(P, 0, 0, .018, .40, .24, .01, "#3fb8d0", "luz", .003, brilho=.8); P.move(T(-.49, .22, .52) @ Rz(.15) @ Rx(.9), m)
    caneca(P, .10, .25, .505, .06, ["#b04a5a"], "#3a2418"); prato(P, .55, -.12, .505, .17, "#aeb6be"); [P.add(tubo([(.44 + i * .05, -.2, .54), (.56, -.10 + i * .03, .57), (.66, -.16 + i * .05, .54)], .014, 5), "#e0b060", "liso") for i in range(4)]; cx(P, .55, .28, .505, .26, .16, .02, "#1b1e26", "vidro", .008, .3); cx(P, .05, -.28, .505, .3, .22, .01, ["#c2bcae"], "liso", .002, -.2); neon(P, [(-.9, -.47, .5), (.9, -.47, .5)], .014, CIANO, base_=False)
@peca("cadeira", "cadeira", "Cadeira", "interior", medida=(.8, .8))
def _(P):
    for i in range(5): a = i / 5 * TAU + .3; viga(P, (0, 0, .08), (math.cos(a) * .32, math.sin(a) * .32, .05), .06, .05, ACO, "chapa", 0); P.add(bola(.045).t(T(math.cos(a) * .33, math.sin(a) * .33, .04)), "#1b1c20", "liso")
    P.add(cil(.05, .3, 10), ACO, "metal"); P.add(bloco(.50, .48, .12, 3, .03, .4).t(T(0, .06, .32)), ["#8a3a56"], "tecido"); P.add(bloco(.36, .34, .06, 4, .03, .4).t(T(0, .08, .41)), ["#a04a68"], "tecido"); [cx(P, s * .30, .04, .46, .08, .34, .05, ESC, "chapa", .02) for s in (-1, 1)]
    P.add(varre([(x, -.26 - .10 * (1 - (x / .26) ** 2), .74) for x in np.linspace(-.27, .27, 11)], ret(.15, .42, .05, -.3)), ["#6f2f48"], "tecido"); neon(P, [(x, -.26 - .10 * (1 - (x / .26) ** 2), .87) for x in np.linspace(-.2, .2, 7)], .014, CIANO, base_=False)
@peca("cama", "cama", "Cama cápsula", "interior", medida=(1.2, 2.2))
def _(P):
    P.add(extr([(math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .59, math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * 1.09) for a in np.arange(44) / 44 * TAU], 0, .40, .08), ACO, "chapa"); P.add(extr([(math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .47, math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * .96) for a in np.arange(44) / 44 * TAU], .3, .42, .03), "#c9d2da", "tecido"); a = np.arange(44) / 44 * TAU; neon(P, [(math.copysign(abs(math.cos(b)) ** .5, math.cos(b)) * .515, math.copysign(abs(math.sin(b)) ** .5, math.sin(b)) * 1.01, .43) for b in a], .02, CIANO, True)
    P.add(bloco(.62, .32, .12, 3, .08, .42).t(T(0, .68, .41)), "#e3e8ee", "tecido"); pano(P, -.45, .45, -.92, .36, lambda X, Y: .47 + .035 * ruido(np.stack([X * 2.5, Y * 2.2 + X, X * 0], -1), 5) + .02 * np.sin(X * 9 + Y * 5) - .06 * np.clip((np.abs(X) - .38) / .07, 0, 1), ["#5b4a86"], None, 40, 60)
    for y in (-.62, 1.0): P.add(varre([(x, y, .42 + .46 * math.sqrt(max(0, 1 - (x / .56) ** 2))) for x in np.linspace(-.56, .56, 15)], ret(.10, .05, .015)), ESC, "chapa")
    cx(P, .50, .30, .42, .12, .36, .08, "#1b2030", "liso", .02); [cx(P, .50, .30 + (k - 1) * .1, .495, .07, .06, .01, c, "luz", .003, brilho=1.) for k, c in enumerate((ACIDO, AMBAR, MAGENTA))]
@peca("sofa", "sofa", "Sofá", "interior", medida=(2.2, .9))
def _(P): sofa(P, 2.2, .9, ["#4a3f66"], [(-.7, .02, .4, "#c04a86"), (.72, .04, -.3, "#3fa0b0")], 2)
@peca("balcao", "balcao", "Balcão de bar", "interior", medida=(3, .9))
def _(P):
    cx(P, 0, .1, 0, 2.96, .64, .62, ESC, "chapa", .03); cx(P, 0, .1, .6, 3.0, .70, .07, ["#6a4a56"], "laje", .025); neon(P, [(-1.44, -.23, .66), (1.44, -.23, .66)], .03, MAGENTA); cx(P, 0, .20, .66, 2.8, .30, .012, "#7a3f8a", "luz", .004, brilho=.3)
    for i, c in enumerate(("#4fe0c0", "#e07a3a", "#7a6ae0", "#e04a6a", "#9ae04a", "#e0b43a", "#4a9ae0")): x = -1.2 + i * .15; P.add(revol([(.045, 0), (.05, .12), (.02, .17), (.02, .23)], 12), c, "luz", T(x, .32 + .03 * (i % 2), .67), brilho=.45, reflexo=1.)
    [P.add(revol([(.05, 0), (.06, .10), (.05, .10), (.045, .06), (.001, .06)], 14), c, "vidro", T(x, y, .67)) for x, y, c in ((.1, .02, "#e0b43a"), (.55, .10, "#b04a5a"), (.95, 0, "#4fb8c0"))]; m = P.marca(); cx(P, 0, 0, 0, .36, .26, .10, "#22262f", "chapa", .02); cx(P, 0, 0, .095, .28, .16, .01, CIANO, "luz", .003, brilho=.8); P.move(T(1.2, .26, .67) @ Rx(.2), m)
    [(P.add(cil(.14, .08, 18, .03), ["#8a3a56"], "tecido", T(x, -.33, .40)), P.add(cil(.03, .4, 8), ACO, "metal", T(x, -.33, 0))) for x in (-1.1, -.37, .37, 1.1)]
def corpo(P, z, cor="#b9a898", roupa=None, s=1.0, bracos=.12, acab="liso", brilho=0):
    """Pessoa deitada de costas, cabeça para cima da imagem."""
    m = P.marca(); r = roupa or cor; k = dict(brilho=brilho)
    P.add(bola(.105, .125, .10).t(T(0, .60, .02)), cor, acab, **k); P.add(bola(.20, .17, .10, 3, .06).t(T(0, .34, 0)), r, acab, **k); P.add(bola(.15, .24, .09, 4, .06).t(T(0, .10, 0)), r, acab, **k)
    for q in (-1, 1): P.add(tubo(linha((q * .18, .40, .01), (q * (.22 + bracos * .4), .18, .0), (q * (.20 + bracos), -.06, .03), n=5), np.linspace(.055, .04, 11), 8), cor, acab, **k); P.add(tubo(linha((q * .08, -.08, 0), (q * .10, -.38, .02), (q * .09, -.68, .0), n=5), np.linspace(.08, .05, 11), 8), r, acab, **k)
    P.move(T(0, 0, z) @ E(s), m)
@peca("tubo", "tubo", "Tanque com corpo", "interior", medida=(1.1, 1.1))
def _(P):
    P.add(revol([(.54, 0), (.55, .16), (.48, .22), (.46, .24)], 36), ACO, "chapa"); P.add(cil(.445, .30, 36, .01), "#2f9a7a", "luz", T(0, 0, .2), brilho=.40, reflexo=1.); m = P.marca(); corpo(P, 0, "#d8e8c8", "#b8d8c0", .60, .35, "luz", .55); P.move(T(0, .0, .52) @ Rz(.35), m)
    for i in range(16): a = P.r.random() * TAU; q = P.r.uniform(.15, .40); P.add(bola(P.r.uniform(.012, .028), sub=1).t(T(math.cos(a) * q, math.sin(a) * q, .52)), "#d8fff0", "luz", brilho=.9)
    P.add(revol([(.44, .5), (.52, .52), (.52, .62), (.44, .64)], 36, tampa=False), ACO, "chapa"); a = np.linspace(0, TAU, 33)[:-1]; neon(P, np.stack([np.cos(a) * .48, np.sin(a) * .48, a * 0 + .65], -1), .016, ACIDO, True, base_=False)
    for b in (.5, 2.2, 3.9, 5.4): cx(P, math.cos(b) * .49, math.sin(b) * .49, .3, .12, .12, .40, ESC, "chapa", .02, b)
    cano(P, [(.36, .36, .68), (.46, .46, .5), (.50, .50, .05)], .035, "#5f7f86"); cabos(P, [(-.36, -.34, .66), (-.1, -.2, .56), (.0, .10, .56)], 2, .013)
@peca("bancada", "bancada", "Bancada de trabalho", "interior", medida=(2.2, .9))
def _(P):
    cx(P, 0, 0, .44, 2.2, .88, .08, ["#59616f"], "chapa", .03); [cx(P, s * 1.0, 0, 0, .12, .8, .45, ESC) for s in (-1, 1)]; [cx(P, x, .20, .52, .56, .34, .03, "#1b1e26", "chapa", .01) or cx(P, x, .20, .545, .50, .28, .012, c, "luz", .004, brilho=.75) for x, c in ((-.72, "#2f8a98"), (-.10, "#8a3f7a"))]
    for x, c in ((-.72, CIANO), (-.10, MAGENTA)): P.add(tubo(np.array([(x - .2 + .4 * t, .20 + .08 * math.sin(t * 17) * math.sin(t * 5), .565) for t in np.linspace(0, 1, 26)]), .010, 5), c, "luz", brilho=1.)
    cx(P, -.55, -.20, .52, .58, .20, .03, "#2a2f3a", "chapa", .01); P.inst(caixa(.04, .04, .02, .006), [T(-.79 + i * .054, -.26 + j * .055, .545) for i in range(10) for j in range(3)], ["#8a93a0", "#747d8a"], "liso"); viga(P, (.55, .25, .56), (.80, -.02, .82), .07, .06, ["#c2683a"], "chapa", 0); viga(P, (.80, -.02, .82), (.62, -.22, .62), .06, .05, ["#c2683a"], "chapa", 0); P.add(cil(.11, .08, 16), ESC, "chapa", T(.55, .25, .52)); P.add(bola(.06).t(T(.80, -.02, .82)), ACO, "metal"); P.add(bola(.03).t(T(.61, -.24, .58)), AMBAR, "luz", brilho=1.); cx(P, .55, -.26, .52, .34, .24, .02, "#2f6a4a", "laje", .005); P.inst(caixa(.05, .04, .03, .006), [T(.44 + i * .075, -.32 + j * .07, .54) for i in range(4) for j in range(2)], ["#1b1e26", "#8a8a5a"], "liso"); [P.add(revol([(.045, 0), (.05, .12), (.02, .15)], 12), c, "luz", T(.98, y, .52), brilho=.7) for y, c in ((.30, ACIDO), (.16, AMBAR), (.02, MAGENTA))]; cabos(P, [(-.3, .35, .54), (.2, .10, .54), (.4, .3, .54)], 2, .014)
@peca("robo", "robo", "Robô", "interior", medida=(1, 1))
def _(P):
    c = ["#c2683a", "#b45e36"]; [P.add(bloco(.20, .40, .16, 3, .02, .3).t(T(s * .17, -.05, 0)), ESC, "chapa") for s in (-1, 1)]; cx(P, 0, .02, .15, .34, .28, .4, ESC, "chapa", .05); P.add(bloco(.60, .38, .30, 5, .01, .26).t(T(0, .02, .55)), c, "chapa"); cx(P, 0, .10, .84, .30, .16, .05, ESC, "chapa", .02)
    for s in (-1, 1): P.add(bola(.15, .16, .15).t(T(s * .36, .02, .74)), ACO, "chapa"); P.add(tubo([(s * .38, .0, .68), (s * .42, -.20, .60), (s * .34, -.38, .62)], [.075, .065, .06], 10), ESC, "chapa"); P.add(bloco(.15, .14, .12, 6, .02, .4).t(T(s * .33, -.42, .56)), c, "chapa"); [P.add(tubo([(s * .33 + d, -.47, .62), (s * .33 + d * .7, -.55, .60)], .020, 6), ACO, "metal") for d in (-.05, .05)]
    P.add(bloco(.28, .28, .22, 7, .01, .36).t(T(0, -.03, .86)), ["#aab4c0"], "chapa"); cx(P, 0, -.15, .98, .22, .07, .06, CIANO, "luz", .02, brilho=1.); P.add(tubo([(.08, .06, 1.06), (.10, .09, 1.25)], .012, 6), ACO, "metal"); P.add(bola(.028).t(T(.10, .09, 1.26)), VERM, "luz", brilho=1.); cano(P, [(-.12, .14, .88), (-.14, .22, .80), (-.10, .22, .6)], .03, "#1b1e26", "liso", False)
@peca("caixote", "caixote", "Caixa de carga", "interior", medida=(.9, .9))
def _(P):
    cx(P, 0, 0, 0, .86, .86, .60, ["#5c6a50"], "chapa", .05); cx(P, 0, 0, .58, .62, .62, .05, ["#687858"], "chapa", .02); [cx(P, a * .36, b * .36, .5, .18, .18, .16, ESC, "chapa", .03) for a in (-1, 1) for b in (-1, 1)]; [cx(P, 0, s * .40, .56, .30, .08, .07, ACO, "chapa", .02) for s in (-1, 1)]; [cx(P, s * .40, 0, .56, .08, .30, .07, ACO, "chapa", .02) for s in (-1, 1)]; glifos(P, -.02, .04, .635, .36, .36, 1, "#d8cdb8", brilho=0, r=.022, sem=3); cx(P, .20, -.22, .63, .10, .05, .02, ACIDO, "luz", .005, brilho=1.)
@peca("planta", "planta", "Planta", "interior", medida=(.8, .8))
def _(P): vaso_planta(P, .40, ["#3f8a78", "#4d9a70", "#357868"], ACO, "chapa", CIANO)
@peca("tapete", "tapete", "Tapete", "interior", medida=(2, 3), chato=True)
def _(P): tapete(P, 2, 3, ["#2a2f45", "#3fa0b0", "#a0467a", "#c9c2d0", "#1c2030"], 3, franja=False, gasto=.3)

import lugares; lugares.registra("cyberpunk"); import interior; interior.registra("cyberpunk"); import navio; navio.registra("cyberpunk")
if __name__ == "__main__": roda("cyberpunk")
