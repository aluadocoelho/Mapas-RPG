# Receitas do cenário Cthulhu: Nova Inglaterra de 1920 que apodreceu. Ripas cinza, ardósia faltando, pedra verde e molhada, bronze oxidado.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquinas import *

CINZA = ["#85847a", "#76766c", "#929083", "#686a62"]          # ripa cinza
PODRE = ["#5d5548", "#4e483d", "#6a6152", "#443f36"]          # madeira podre
ARD = ["#5e6a70", "#525d64", "#6a767a", "#48525a", "#63706c"]
VPED = ["#6b7a68", "#5d6c5c", "#7a8874", "#52604f"]           # pedra verde
OSSO = ["#cfc7a8", "#bfb594", "#d8d1b6"]
TIJ = ["#7a4a3e", "#6b4038", "#865446", "#5d3a34"]
BRONZE = ["#5f9080", "#4f7d6e", "#6f8a5c"]
VERDE_L = "#8fe07a"; FR = "#3f4344"
A_M = ("ardosia", ("camada", (("#66735a", .30, .8, .7), ("#262b2d", .30, 1.1, .5))))
P_M = ("pedra", ("camada", (("#3f5a3c", .38, 1.4, .8), ("#272f2c", .22, .9, .5))), ("refl", .38))

# ================================================================ natureza
for i, (R, H, t) in enumerate(((1.6, 2.2, ["#7c7a48", "#6b6e42", "#8a7f4a"]), (1.45, 2.0, ["#666f4c", "#59634a"]), (1.3, 1.9, ["#8b7748", "#7a6a44", "#6f7046"]), (1.2, 2.1, ["#5f6a58", "#6d7452"]))):
    @peca("arvore_torta_%d" % (i + 1), "arvore_torta", "Árvore torta", "natureza", medida=(2 * R, 2 * R), semente=140 + i * 7)
    def _(P, R=R, H=H, t=t):
        r = P.r; pt = seca(P, R * .88, H, ["#5f584c", "#524c42"], 5, .13, 3, .30, abre=.66)
        for p in pt:
            if r.random() < .86: q = r.uniform(.19, .32) * R / 1.4; tufo(P, (p[0] * .97, p[1] * .97, min(p[2], H - .1)), q, P.cores(t, 1, .1)[0], (.16, .075), "oval", 95, .55, .5, abre=-.05, falha=.22, solto=.3, miolo=False)
        for p in pt[::2]:                           # barba de velho pendurada
            for _k in range(3): a = r.random() * TAU; c = linha(p, p + [math.cos(a) * .10, math.sin(a) * .10, -.12], p + [math.cos(a) * .24, math.sin(a) * .24, -.5], n=4); P.add(tubo(c, np.linspace(.022, .006, len(c)), 5), ["#8b9478", "#7a836a"], "folha")
for i in range(3):
    @peca("arvore_seca_%d" % (i + 1), "arvore_seca", "Árvore seca", "natureza", medida=(2.4, 2.4), semente=210 + i * 5)
    def _(P, i=i): seca(P, 1.2, 1.8, [["#6a655a", "#5b574e"], ["#77756c", "#68665e"], ["#5a5348", "#4e483f"]][i], 6, .11, 3, .32)
for i, (R, H) in enumerate(((1.1, 2.4), (1.0, 2.0))):
    @peca("pinheiro_%d" % (i + 1), "pinheiro", "Pinheiro", "natureza", medida=(2.2, 2.2))
    def _(P, R=R, H=H, i=i): conifera(P, R, H, ["#4f6354", "#465a4e"] if i == 0 else ["#5e6a50", "#556048"], 6, "#4a443c", ralo=.20)
for i, t in enumerate((["#70744a", "#5f653f"], ["#6e6250", "#7c6a4e", "#5f5a48"])):
    @peca("arbusto_%d" % (i + 1), "arbusto", "Arbusto", "natureza", medida=(1, 1))
    def _(P, t=t):
        copa(P, .5, .5, t, rt=(.16, .25), folha=(.13, .065), dens=170, raiz=False, falha=.2, nt=1.05)
        for a in np.arange(7) / 7 * TAU: galho(P, (0, 0, .15), (math.cos(a) * .5, math.sin(a) * .5, .3), .03, .008, "#5a5448", torto=.25)
for i in range(2):
    @peca("junco_%d" % (i + 1), "junco", "Junco", "natureza", medida=(1, 1))
    def _(P, i=i): capim(P, 46, .24, .52, ["#8f8a5a", "#7d7c50", "#9c9464"], .080, .85, .62); juncos(P, .26, 6 + i, ("#5a4638", "#4e3d32"))
for i, (a, b, h) in enumerate(((.95, .78, .6), (.70, .66, .55), (.55, .5, .42))):
    @peca("pedra_%d" % (i + 1), "pedra", "Pedra", "natureza", medida=[(2, 2), (1.6, 1.6), (1.2, 1.2)][i], semente=50 + i * 3)
    def _(P, a=a, b=b, h=h, i=i):
        pedra_grande(P, a, b, h, ["#6d7770", "#5f6963", "#7b847a"], 3, P_M)
        for k in range(16): t = P.r.random() * TAU; q = P.r.uniform(.72, .98); x, y = math.cos(t) * a * q, math.sin(t) * b * q; P.add(revol([(.050, 0), (.026, .045), (.016, .040), (.012, .02), (.001, .02)], 9), OSSO, "osso", T(x, y, h * (1.0 - .95 * q) + .10) @ Rx(-math.sin(t) * .8) @ Ry(math.cos(t) * .8))
@peca("pedrinhas", "pedrinhas", "Pedrinhas", "natureza", medida=(1, 1))
def _(P): pedrinhas(P, .46, 10, ["#7b847a", "#6d7770", "#8a8f82"], P_M, ("#7d7c50", "#6b6e42"))
@peca("tronco", "tronco", "Tronco caído", "natureza", medida=(2.4, .6))
def _(P): tronco_caido(P, 2.2, .24, ["#625c50", "#565046"], corte="#8f8468")
@peca("ossada", "ossada", "Ossada de baleia", "natureza", medida=(2.4, 5))
def _(P):
    O = OSSO; y = np.linspace(1.15, -2.35, 25)                        # espinha
    for i, yy in enumerate(y): s = .15 * (1 - .62 * (i / 24) ** 1.4); xx = .10 * math.sin(yy * 1.3); P.add(bola(s, s * .62, s, i, .15, 2).t(T(xx, yy, .26 - .08 * i / 24)), O, "osso"); [P.add(tubo([(xx + q * s * .8, yy, .26), (xx + q * s * 2.1, yy - .03, .22)], [s * .32, s * .16], 7), O, "osso") for q in (-1, 1)]; P.add(tubo([(xx, yy, .30), (xx, yy - .05, .30 + s * 1.5)], [s * .3, s * .12], 6), O, "osso")
    for i in range(10):                             # costelas
        yy = 1.0 - i * .235; f = math.sin((i + 2.2) / 12 * math.pi); xx = .10 * math.sin(yy * 1.3)
        for q in (-1, 1):
            if (i, q) in ((3, 1), (7, -1)): continue
            L = 1.12 * f; t = np.linspace(0, 1, 14)[:, None]; c = np.array([xx, yy, .28]) + np.c_[q * np.sin(t * 1.9) * L, -t ** 2 * .34 - .05 * np.sin(t * 5), .62 * f * np.sin(t * 2.7) - .22 * t ** 2]; P.add(tubo(c, np.interp(t[:, 0], [0, .4, 1], [.062, .058, .022]), 9), O, "osso")
    k = P.marca()                                    # crânio e mandíbulas
    P.add(bola(.46, .42, .30, 3, .12).t(T(0, 0, .22)), O, "osso"); P.add(varre([(0, .1, .30), (0, .5, .27), (0, .95, .18), (0, 1.25, .10)], ret(.62, .22, .08, -.11), [(1.0, 1), (.72, .9), (.42, .7), (.14, .4)]), O, "osso"); P.add(caixa(.05, 1.0, .05, .02), "#6f684f", "osso", T(0, .62, .30) @ Rx(-.15))
    for q in (-1, 1): P.add(bola(.15, .14, .12).t(T(q * .30, .08, .37)), "#2b2a24", "liso"); P.add(tubo(linha((q * .46, -.12, .12), (q * .72, .42, .12), (q * .50, 1.0, .09), (q * .10, 1.36, .05), n=7), np.linspace(.085, .04, 22), 9), O, "osso")
    P.move(T(.08, 1.38, 0) @ Rz(-.06) @ E(.92, .82, 1), k); capim(P, 26, .5, .2, ["#7d7c50", "#6b6e42"], .04, .8)

# ================================================================ construções
def ard(falta=.035, tons=ARD): return lambda P, o, u, v, pol: telhas(P, o, u, v, pol, .34, .34, "ardosia", tons, A_M, falta=falta, jit=.09, sobe=.12, fundo="#332c26", var=.14)
def ripa(P, o, u, v, pol): telhas(P, o, u, v, pol, .24, .40, "chata", CINZA, "madeira_velha", jit=.075, falta=.03, fundo="#332c26")
def cume(P, a, b, r=.13): cumeeira(P, a, b, r, .42, BRONZE, "ferro", tipo="quina")
def buraco(P, x, y, w, h, z0=.6):
    """Rombo no telhado: tira telhas e mostra caibros quebrados."""
    r = P.r
    for b in P.blocos:
        if (b["mat"] == P.mats.index(A_M) if A_M in P.mats else False) or (isinstance(P.mats[b["mat"]], str) and P.mats[b["mat"]] in ("madeira", "madeira_velha") and len(b["v"]) > 60 and b["v"][:, 2].min() > z0):
            q = ((b["v"][:, 0] - x) / w) ** 2 + ((b["v"][:, 1] - y) / h) ** 2 + .35 * ruido(np.c_[b["v"][:, :2] * 2.2, b["v"][:, :1] * 0], 3)
            for i, f in enumerate(b["f"]):
                if not isinstance(f, tuple): b["f"][i] = f[~(q[f].mean(1) < 1)]
            b["f"] = [f for f in b["f"] if isinstance(f, tuple) or len(f)]
    P.add(extr(disco(1, 26) * [w * 1.3, h * 1.3] + [x, y], 0, z0, 0), "#15130f", "madeira", var=0)
    for i in range(4): xx = x - w + (i + .5) * w / 2; yb = y + r.uniform(-.2, .5) * h; viga(P, (xx, y - h * 1.1, z0 + .75), (xx + .04, yb, z0 + 1.0), .09, .10, PODRE, "madeira_velha", .03)
    viga(P, (x - w * 1.1, y + h * .2, z0 + .6), (x + w * .7, y - h * .4, z0 + .95), .10, .09, PODRE, "madeira_velha")
def mansarda(P, x, y, L, C, z0, z1, a=0):
    """Janela no telhado, com vidro sujo aceso de leve por dentro ou tábuas pregadas."""
    m = P.marca(); telhado_duas_aguas(P, C, L, z0, z1, eixo="y", cobre=ard(), oitao=CINZA, corpo=False); P.add(cubo(-L / 2 + .14, L / 2 - .14, -C / 2 + .08, C / 2, .8, z0 + .06), CINZA, "madeira_velha"); cume(P, (0, -C / 2, z1 + .03), (0, C / 2, z1 + .03), .10); P.move(T(x, y, 0) @ Rz(a), m)
def varanda(P, x0, x1, y0, y1, z0, z1, n=4):
    c = math.hypot(y1 - y0, z1 - z0); ripa(P, (x0, y0, z0), (1, 0, 0), (0, (y1 - y0) / c, (z1 - z0) / c), [(0, 0), (x1 - x0, 0), (x1 - x0, c), (0, c)])
    for x in np.linspace(x0 + .12, x1 - .12, n): P.add(caixa(.12, .12, z0, .02), CINZA, "madeira_velha", T(x, y0 + .12, 0))
    viga(P, (x0 - .05, y0 - .04, z0), (x1 + .05, y0 - .04, z0), .10, .10, CINZA, "madeira_velha", .03)
def degraus(P, x, y, w, n=3, cor=CINZA, acab="madeira_velha"):
    for i in range(n): P.add(caixa(w, .24, .10 * (n - i), .02), cor, acab, T(x, y - i * .22, 0))
def chamine_t(P, x, y, z1, a=.6, b=.5):
    chamine(P, x, y, 1.2, z1, a, b, TIJ, "pedra")
    for s in (-1, 1): P.add(revol([(.11, 0), (.09, .16), (.115, .20), (.07, .20), (.065, .05), (.001, .05)], 14), ["#8a5a44"], "pedra", T(x + s * a * .20, y, z1 - .08))

@peca("casarao_1", "casarao", "Casarão", "construcoes", medida=(6.5, 5.5))
def _(P):
    telhado_gambrel(P, 6.3, 4.3, 1.3, 2.2, 2.75, y=.45, cobre=ard(.05), oitao=CINZA); cume(P, (-3.15, .45, 2.8), (3.15, .45, 2.8))
    telhado_gambrel(P, 3.1, 2.4, 1.3, 2.05, 2.5, x=-.2, y=-1.05, eixo="y", cobre=ard(.04), oitao=CINZA, q=.32); cume(P, (-.2, -2.58, 2.55), (-.2, .4, 2.55))
    buraco(P, 2.0, -.35, .62, .48, 1.0); mansarda(P, -2.2, -.95, .95, .9, 2.0, 2.4); chamine_t(P, -2.2, 1.1, 3.1); chamine_t(P, 2.55, 1.2, 3.0, .5, .5); degraus(P, 1.75, -1.95, 1.0); cede(P, .22, .11)
@peca("casarao_2", "casarao", "Casarão com torreão", "construcoes", medida=(6.5, 5.5))
def _(P):
    telhado_gambrel(P, 5.6, 3.7, 1.3, 2.15, 2.65, x=.35, y=.8, cobre=ard(), oitao=CINZA); cume(P, (-2.45, .8, 2.7), (3.15, .8, 2.7))
    telhado_gambrel(P, 4.2, 2.9, 1.25, 2.05, 2.5, x=1.65, y=-.55, eixo="y", cobre=ard(.05), oitao=CINZA); cume(P, (1.65, -2.65, 2.55), (1.65, .7, 2.55))
    P.add(cil(1.0, 2.3, 8), CINZA, "madeira_velha", T(-2.05, -.95, 0) @ Rz(.39)); m = P.marca(); cone_telhas(P, 1.22, 2.2, 3.6, .30, .32, "ardosia", ARD, A_M, falta=.04, jit=.08); P.move(T(-2.05, -.95, 0), m); P.add(cil(.03, .5, 8), BRONZE, "ferro", T(-2.05, -.95, 3.5)); P.add(bola(.08).t(T(-2.05, -.95, 3.72)), BRONZE, "ferro")
    varanda(P, -1.2, .35, -1.95, -.9, .95, 1.3, 3); degraus(P, -.4, -2.1, .9, 2); chamine_t(P, .2, 1.5, 3.05); mansarda(P, -1.0, -.45, .8, .8, 1.95, 2.3); cede(P, .20, .10)
@peca("casarao_3", "casarao", "Casarão com mirante", "construcoes", medida=(6.5, 5.5))
def _(P):
    telhado_quatro_aguas(P, 6.1, 4.3, 1.4, 2.5, 1.9, cobre=ard(.05, ["#6a6a66", "#5d5f5e", "#76746c", "#52565a"]), y=.5)
    for sx in (-1, 1):
        for sy in (-1, 1): cume(P, (sx * 3.03, .5 + sy * 2.13, 1.45), (sx * 1.15, .5, 2.55), .11)
    P.add(cubo(-1.25, 1.25, -.25, 1.25, 1.5, 2.55), CINZA, "madeira_velha"); tabuas(P, -1.25, 1.25, -.25, 1.25, 2.55, .21, .06, CINZA, "madeira_velha", falta=.08, ponta=.03); q = [(-1.25, -.25), (1.25, -.25), (1.25, 1.25), (-1.25, 1.25)]
    for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
        if (a, b) != (1.25, 1.25): viga(P, (a, b, 2.98), (c, d, 2.98), .07, .06, CINZA, "madeira_velha")
        for t in np.linspace(0, 1, 7)[:-1]: P.add(caixa(.05, .05, .42, .01), CINZA, "madeira_velha", T(a + (c - a) * t, b + (d - b) * t, 2.58))
    P.add(cubo(.45, 1.0, .5, 1.05, 2.6, 2.68), PODRE, "madeira_velha"); varanda(P, -3.0, 3.0, -2.75, -1.55, 1.0, 1.4, 7); telhado_duas_aguas(P, 1.4, 1.5, 1.15, 1.75, x=0, y=-2.1, eixo="y", cobre=ard(), oitao=CINZA, corpo=False); cume(P, (0, -2.82, 1.79), (0, -1.4, 1.79), .10); chamine_t(P, -2.2, 1.2, 2.9); chamine_t(P, 2.2, .0, 2.9, .5, .5); buraco(P, 1.95, 1.75, .45, .38, 1.0); cede(P, .20, .11)

for i in range(2):
    @peca("casebre_%d" % (i + 1), "casebre", "Casebre", "construcoes", medida=(4.5, 3.6))
    def _(P, i=i):
        s = 1 - 2 * i; telhado_duas_aguas(P, 4.3 if i == 0 else 3.2, 2.9, .95, 1.75, x=0 if i == 0 else .55, y=.3, cobre=ripa, oitao=CINZA); x0, x1 = (-2.2, 2.2) if i == 0 else (-1.1, 2.2); cumeeira(P, (x0, .3, 1.79), (x1, .3, 1.79), .13, .5, CINZA, "madeira_velha", tipo="quina")
        if i == 0: varanda(P, -1.9, .4, -1.75, -1.0, .75, 1.0, 3); chamine(P, 1.3, .8, 1.0, 2.0, .5, .5, TIJ); [viga(P, (1.0 + d, -1.0, 1.35), (1.75 + d * .5, -.2, 1.62), .22, .05, PODRE, "madeira_velha") for d in (-.3, .1)]
        else: c = math.hypot(1.4, .35); ripa(P, (-2.2, 1.55, .75), (0, -1, 0), (1.3 / math.hypot(1.3, .4), 0, .4 / math.hypot(1.3, .4)), [(0, 0), (2.4, 0), (2.4, 1.36), (0, 1.36)]); P.add(tubo([(1.4, .9, 1.2), (1.42, .92, 2.0)], .09, 12), FR, "ferro"); P.add(revol([(.16, 0), (.02, .12)], 12), FR, "ferro", T(1.42, .92, 2.05)); lenha(P, -1.7, -1.15, .9, .4, ("#625c50", "#565046")); m = P.marca(); barril(P, .26, .5, CINZA, FR, "madeira_velha"); P.move(T(-.8, -1.3, 0), m)
        cede(P, .24, .12)

@peca("igreja", "igreja", "Igreja", "construcoes", medida=(5.5, 9))
def _(P):
    PI = ["#7c7f78", "#6d716a", "#8a8c84"]
    for y in (-1.9, -.3, 1.3, 2.9):
        for s in (-1, 1): P.add(bloco(.6, .40, 1.2, int(y * 9) + s, .05, .22).t(T(s * 2.35, y, 0)), PI, P_M)
    telhado_duas_aguas(P, 6.6, 4.4, 1.5, 3.1, y=.9, eixo="y", cobre=ard(.045), oitao=PI); cume(P, (0, -2.4, 3.15), (0, 4.2, 3.15), .14); telhado_duas_aguas(P, 5.4, 1.7, 1.3, 2.3, y=2.1, cobre=ard(), oitao=PI); cume(P, (-2.7, 2.1, 2.34), (2.7, 2.1, 2.34), .12)
    P.add(cubo(-1.12, 1.12, -4.45, -2.2, 0, 3.1), PI[1], P_M); yc = -3.32
    for z, q in ((2.82, 1.18), (3.04, 1.12)):
        for s in (-1, 1): fiada(P, -q, q, yc + s * (q - .10), z, .42, .30, .26, PI, P_M); fiada(P, yc - q + .2, yc + q - .2, s * (q - .10), z, .42, .30, .26, PI, P_M, eixo="y")
    for sx in (-1, 1):
        for sy in (-1, 1): P.add(revol([(.17, 0), (.15, .1), (.01, .7)], 4), ARD, A_M, T(sx * .98, yc + sy * .98, 3.2) @ Rz(.785))
    m = P.marca(); n = 8; Rr = .98                  # agulha de oito faces
    for k in range(n):
        a = (k + .5) / n * TAU; l = 2 * Rr * math.tan(math.pi / n); u = np.array([-math.sin(a), math.cos(a), 0]); d = np.array([math.cos(a), math.sin(a), 0]); c = math.hypot(Rr, 1.3); telhas(P, d * Rr + [0, 0, 3.12] - u * l / 2, u, (-d[0] * Rr / c, -d[1] * Rr / c, 1.3 / c), [(0, 0), (l, 0), (l / 2 + .01, c), (l / 2 - .01, c)], .22, .26, "ardosia", ARD, A_M, falta=.03, jit=.06)
        b = k / n * TAU; q = Rr / math.cos(math.pi / n); viga(P, (math.cos(b) * q, math.sin(b) * q, 3.14), (0, 0, 4.46), .07, .06, BRONZE, "ferro", 0)
    P.move(T(0, yc, 0), m); P.add(cubo(-.035, .035, yc - .30, yc + .26, 4.44, 4.5), BRONZE, "ferro"); P.add(cubo(-.18, .18, yc + .02, yc + .09, 4.44, 4.5), BRONZE, "ferro"); degraus(P, 0, -4.5, 1.3, 1, PI, P_M); buraco(P, -1.1, .3, .5, .6, 1.4); cede(P, .14, .08)

@peca("farol", "farol", "Farol", "construcoes", medida=(3.6, 3.6))
def _(P):
    anel_pedra(P, 1.6, 0, 18, .38, .34, ["#6d7770", "#5f6963", "#7b847a"], P_M); P.add(cil(1.5, .30, 36), "#5f6963", P_M); f = [(1.42, .3), (1.27, 1.2), (1.14, 2.0), (1.03, 2.7), (.95, 3.3)]
    for i, (a, b) in enumerate(zip(f[:-1], f[1:])): P.add(revol([a, b], 48, .012, 3, tampa=False), ["#b9b5a2", "#8a4238"][i % 2], ("pedra", ("mancha", (1.2, .22)), ("camada", (("#5d6c5c", .30, 1.2, .5), ("#3a3a34", .2, .9, .5)))))
    P.add(cil(1.12, .10, 40), FR, "ferro", T(0, 0, 3.25)); n = 18; [P.add(cil(.025, .32, 6), FR, "ferro", T(math.cos(a) * 1.06, math.sin(a) * 1.06, 3.33)) for a in np.arange(n) / n * TAU]; P.add(tubo(np.array([(math.cos(a) * 1.06, math.sin(a) * 1.06, 3.66) for a in np.linspace(0, TAU, 49)]), .03, 6), FR, "ferro")
    P.add(cil(.60, .55, 10), "#ffe6a0", "luz", T(0, 0, 3.3), brilho=1.); P.add(cil(.44, .06, 24), "#fff4cc", "luz", T(0, 0, 3.86), brilho=1.); [viga(P, (math.cos(a) * .62, math.sin(a) * .62, 3.86), (math.cos(a) * .18, math.sin(a) * .18, 4.2), .06, .05, BRONZE, "ferro", 0) for a in np.arange(10) / 10 * TAU]; P.add(revol([(.60, 3.82), (.68, 3.86), (.60, 3.92)], 10, tampa=False), BRONZE, "ferro"); P.add(revol([(.24, 4.1), (.2, 4.22), (.05, 4.32), (.02, 4.45)], 14), BRONZE, "ferro"); degraus(P, .0, -1.62, .7, 2, VPED, P_M)

@peca("cripta", "cripta", "Cripta", "construcoes", medida=(2.6, 3.2))
def _(P):
    C = ["#7f857a", "#70766c", "#8d9286"]; P.add(bloco(2.5, 2.7, .22, 3, .02, .12).t(T(0, .2, 0)), C, P_M); P.add(cubo(-1.05, 1.05, -.8, 1.4, .1, 1.1), C[1], P_M)
    for s in (-1, 1):
        for j in range(4): P.add(bloco(1.22, .60, .13, j + 5 * s, .035, .14).t(T(s * .60, -.72 + j * .61, 1.17) @ Ry(s * .30)), C, P_M, var=.12)
    for j in range(5): P.add(bloco(.26, .50, .16, j, .05, .2).t(T(.0, -.82 + j * .50, 1.36)), C, P_M)
    for x in (-.88, .88): P.add(cil(.13, 1.0, 14), C, P_M, T(x, -.98, .1)); P.add(bloco(.34, .34, .12, 4, .03, .2).t(T(x, -.98, 1.05)), C, P_M)
    P.add(bloco(.24, 1.5, .10, 31, .03, .2).t(T(0, .25, 1.46)), C[2], P_M); P.add(bloco(.95, .22, .10, 32, .03, .2).t(T(0, .55, 1.47)), C[2], P_M)
    for x in (-1.12, 1.12): P.add(revol([(.10, 0), (.06, .08), (.15, .22), (.17, .30), (.12, .32), (.10, .24), (.001, .22)], 16), BRONZE, "ferro", T(x, -1.12, .20))
    P.add(extr([(-.42, -.02), (.42, -.02), (0, .34)], 0, .12, .03), C, P_M, T(0, -1.06, 1.22)); P.add(bola(.12, .12, .1).t(T(0, -1.0, 1.36)), BRONZE, "ferro"); [P.add(tubo(linha((0, -1.0, 1.4), (s * .2, -1.1 - k * .1, 1.36), (s * .34, -.98 - k * .12, 1.32), n=5), np.linspace(.035, .01, 11), 6), BRONZE, "ferro") for s in (-1, 1) for k in (0, 1)]
    degraus(P, 0, -1.28, 1.2, 2, C, P_M); musgo(P, [(-.7, .9, 1.22), (.8, .1, 1.18), (-.5, -.4, 1.3), (.3, 1.2, 1.32)], .09, ("#4f6340", "#5f7348"), 3); P.add(varre([(.3, .2, 1.36), (.5, .5, 1.31), (.44, .8, 1.32), (.8, 1.0, 1.20)], ret(.035, .02, .005)), "#23261f", "liso")

def boia(P, x, y, z, R=.14, a="#b0533c", b="#c9c2a6"): P.add(bola(R, R, R * .8).t(T(x, y, z)), a, "madeira"); P.add(revol([(R * .98, -.03), (R * 1.04, 0), (R * .98, .03)], 18, tampa=False), b, "tecido", T(x, y, z)); P.add(cil(R * .2, R * 1.1, 8), PODRE, "madeira", T(x, y, z))
@peca("galpao", "galpao", "Galpão de pesca", "construcoes", medida=(5, 4))
def _(P):
    telhado_duas_aguas(P, 4.7, 3.3, 1.1, 2.0, y=.25, cobre=ripa, oitao=CINZA); cumeeira(P, (-2.4, .25, 2.04), (2.4, .25, 2.04), .13, .5, CINZA, "madeira_velha", tipo="quina")
    for x in (-1.2, .9): m = P.marca(); claraboia(P, 0, 0, 0, .9, .7, None, nx=2, quadro=CINZA); P.move(T(x, -.62, 1.50) @ Rx(.50), m)
    m = P.marca(); chapa_ondulada(P, -.8, .8, -.55, .55, 0, 0, ["#8a5a42"]); P.move(T(1.2, 1.15, 1.62) @ Rx(-.50) @ Rz(.06), m); rede(P, -1.5, 1.05, .9, .55, 1.72, inc=-.5); tabuas(P, -2.3, 2.3, -1.98, -1.4, .30, .2, .06, CINZA, "madeira_velha", falta=.05); [boia(P, x, -1.72 + .06 * (i % 2), .46) for i, x in enumerate((-2.0, -1.7, -1.42))]
    m = P.marca(); caixote(P, .5, .36, CINZA, PODRE); P.move(T(1.75, -1.68, .36) @ Rz(.15), m); m = P.marca(); barril(P, .22, .42, CINZA, FR, "madeira_velha"); P.move(T(1.2, -1.7, .36), m); cede(P, .22, .10)
def rede(P, x, y, w, h, z, inc=0, cor="#8f8a6e", passo=.13):
    """Rede de pesca: malha em losango com cortiças."""
    m = P.marca(); s = P.r.integers(99); f = lambda X, Y: .04 + .09 * (1 + ruido(np.stack([X * 2.3, Y * 2.3, X * 0], -1), s)); n = int((w + h) * 2 / passo)
    for sg in (-1, 1):
        for k in range(-n, n):
            t = np.linspace(-h, h, 15); X = sg * t + k * passo * 1.0; Y = t; ok = np.abs(X) < w * (1 + .10 * ruido(np.stack([Y * 2, Y * 0 + 3, Y * 0], -1), s))
            if ok.sum() > 2: P.add(tubo(np.stack([X, Y, f(X, Y)], -1)[ok], .011, 4), cor, "tecido", var=.12)
    a = np.linspace(0, TAU, 60); q = np.stack([np.clip(np.cos(a) * 1.35, -1, 1) * w, np.clip(np.sin(a) * 1.35, -1, 1) * h], -1); P.add(tubo(np.c_[q, f(q[:, 0], q[:, 1]) + .01], .022, 6), "#a89c74", "tecido"); [P.add(bola(.05, .05, .045, 0, 0, 2).t(T(x_, y_, .14)), "#a8643f", "madeira") for x_, y_ in q[::6]]; P.move(T(x, y, z) @ Rx(inc), m)

@peca("pier", "pier", "Píer", "construcoes", quadro=(2.04, 3.0))
def _(P):
    n = 13
    for x in (-.7, .7): P.add(caixa(3.0, .16, .16, .001), PODRE, "madeira_velha", T(x, 0, .10) @ Rz(math.pi / 2))
    for i in range(n):
        if i == 8: P.add(caixa(.8, .20, .06, .02), CINZA, "madeira_velha", T(-.5, -1.5 + (i + .5) * 3 / n, .26) @ Rz(.02)); continue
        P.add(caixa(1.86 + P.r.uniform(-.05, .10), 3 / n * .94, .07 * P.r.uniform(.85, 1.2), .018, 6, .012, i), CINZA, "madeira_velha", T(P.r.normal(0, .02), -1.5 + (i + .5) * 3 / n, .26) @ Rz(P.r.normal(0, .008)), .16)
    for s in (-1, 1):
        for y in (-.75, .75): P.add(cil(.12, .62, 12, .04, irr=.10, s=int(y * 9) + s), PODRE, "casca", T(s * .88, y, 0)); P.add(revol([(.125, 0), (.15, .03), (.125, .06)], 14, tampa=False), CORDA, "tecido", T(s * .88, y, .44))
@peca("ponte", "ponte", "Ponte de madeira", "construcoes", medida=(2.4, 5))
def _(P):
    for x in (-.85, .85): viga(P, (x, -2.45, .12), (x, 2.45, .12), .2, .2, PODRE, "madeira_velha")
    tabuas(P, -1.05, 1.05, -2.45, 2.45, .22, .25, .07, CINZA, "madeira_velha", falta=.10, ponta=.10, giro=.03, var=.16)
    for s in (-1, 1):
        for y in (-2.3, -.78, .78, 2.3): P.add(caixa(.15, .15, .66, .03), PODRE, "madeira_velha", T(s * 1.08, y, .1) @ Rz(P.r.normal(0, .15)))
        for k, y0 in enumerate((-2.4, -.8, .75)):
            if (s, k) != (1, 1): viga(P, (s * 1.10, y0, .62), (s * 1.10 + P.r.normal(0, .04), y0 + 1.62, .62), .10, .08, CINZA, "madeira_velha", .04)
    viga(P, (1.12, -.75, .62), (.85, .1, .32), .10, .08, CINZA, "madeira_velha", .04); P.deforma(lambda v: np.stack([v[:, 0] + .05 * np.sin(v[:, 1] * 1.2), v[:, 1], v[:, 2] + .14 * (1 - (v[:, 1] / 2.5) ** 2)], -1))

# ================================================================ rua
LAP = ["#a0a59a", "#90958b", "#aeb2a6"]
@peca("lapide_1", "lapide", "Lápide", "rua", medida=(.7, .7))
def _(P): lapide(P, 0)
@peca("lapide_2", "lapide", "Lápide", "rua", medida=(.7, .7))
def _(P): lapide(P, 1)
@peca("lapide_3", "lapide", "Lápide", "rua", medida=(.7, .7))
def _(P): lapide(P, 2)
def lapide(P, k):
    """Lápide tombada para trás, para a face aparecer de cima, sobre terra revolvida."""
    P.add(bola(.36, .15, .11, k, .3).t(T(0, -.30, 0)), "#5f5542", "terra"); m = P.marca(); a = np.linspace(0, math.pi, 13)
    if k == 0:
        P.add(extr(np.concatenate([[(-.23, 0), (.23, 0)], np.stack([np.cos(a) * .23, .36 + np.sin(a) * .20], -1)]), 0, .12, .025), LAP, P_M); P.add(tubo(np.array([(math.cos(t) * t * .013, .40 + math.sin(t) * t * .013, .125) for t in np.linspace(0, 9, 40)]), .012, 5), "#3d433c", "liso"); [P.add(caixa(l, .022, .01, .003), "#3d433c", "liso", T(0, y, .118)) for y, l in ((.24, .30), (.18, .24), (.12, .28))]
    elif k == 1:
        P.add(extr([(-.08, 0), (.08, 0), (.07, .28), (.24, .27), (.24, .42), (.07, .42), (.075, .62), (-.075, .62), (-.07, .42), (-.24, .42), (-.24, .27), (-.07, .28)], 0, .13, .025), LAP, P_M); P.add(revol([(.13, .05), (.17, .06), (.17, .09), (.13, .10)], 24, tampa=False), LAP, P_M, T(0, .35, 0))
    else:
        P.add(extr([(-.25, 0), (.25, 0), (.25, .30), (.12, .36), (.04, .30), (-.10, .40), (-.25, .33)], 0, .12, .02), LAP, P_M); [P.add(caixa(l, .024, .01, .003), "#3d433c", "liso", T(x, y, .118)) for y, l, x in ((.22, .32, 0), (.15, .24, -.03), (.08, .30, 0))]
    P.move(T(0, -.30, .14) @ Rz([.06, -.10, .12][k]) @ Rx(G([24, 26, 20][k])) @ E(1.18, 1.05, 1.1), m)
    if k == 2: P.add(extr([(-.12, -.06), (.14, -.08), (.10, .07), (-.06, .11)], 0, .09, .02), LAP, P_M, T(.20, -.34, .08) @ Rz(.6) @ Rx(.15))
    m = P.marca(); capim(P, 14, .10, .16, ["#7d7c50", "#6b6e42"], .035, .8); P.move(T(-.24, -.32, .06), m); [P.add(bola(.034, sub=2).t(T(x, -.38, .13)), c, "folha") for x, c in ((.02, "#7a3a44"), (.07, "#8a5a5a"), (-.03, "#6a3a4a"))] if k < 2 else None
def poste_gas(P):
    P.add(revol([(.16, 0), (.15, .1), (.07, .2), (.05, .3), (.045, 1.5), (.07, 1.55), (.04, 1.62)], 12), FR, "ferro"); P.add(revol([(.08, 1.62), (.17, 1.9)], 6), "#ffd98a", "luz", brilho=1.); P.add(revol([(.17, 1.88), (.215, 1.9), (.215, 1.94), (.16, 1.95)], 6, tampa=False), BRONZE, "ferro"); [viga(P, (math.cos(a) * .19, math.sin(a) * .19, 1.94), (math.cos(a) * .05, math.sin(a) * .05, 2.10), .035, .03, BRONZE, "ferro", 0) for a in np.arange(6) / 6 * TAU]; P.add(revol([(.07, 2.06), (.06, 2.12), (.02, 2.2)], 10), BRONZE, "ferro"); viga(P, (-.26, 0, 1.60), (.26, 0, 1.60), .03, .03, FR, "ferro", 0); [P.add(bola(.035).t(T(s * .27, 0, 1.6)), FR, "ferro") for s in (-1, 1)]
@peca("poste", "poste", "Poste a gás", "rua", medida=(.6, .6))
def _(P): poste_gas(P)
def carro_antigo(P, cor, capota, aberto=False):
    L = "lataria_suja"; pre = "#26272a"; cx(P, 0, .1, .22, 1.36, 1.35, .06, ["#4a463f"], "madeira", .02); cx(P, 0, 0, .2, .7, 2.6, .12, pre, "ferro")
    for s in (-1, 1):
        for y, R in ((-1.02, .30), (1.02, .30)):
            P.add(revol([(R * .55, -.05), (R * .95, -.05), (R, 0), (R * .95, .05), (R * .55, .05)], 22), pre, "liso", T(s * .62, y, R) @ Ry(math.pi / 2)); a = np.linspace(-.35, math.pi + .1, 12); P.add(varre(np.stack([a * 0 + s * .62, y - np.cos(a) * (R + .10) * (1 if y < 0 else 1), R + np.sin(a) * (R + .05)], -1), np.array([(-.14, -.03), (-.13, .01), (-.08, .045), (0, .06), (.08, .045), (.13, .01), (.14, -.03)]), np.stack([np.interp(a, [-.35, .5, 2.6, 3.24], [.55, 1, 1, .72]), np.ones(12)], -1)), [cor] if False else ["#33353a"], "lataria")
        viga(P, (s * .62, -.70, .27), (s * .62, .72, .27), .24, .05, pre, "ferro", 0)
    hp = [(-.30, 0), (.30, 0), (.31, .24), (.24, .36), (.10, .42), (-.10, .42), (-.24, .36), (-.31, .24)]; P.add(varre([(0, -1.18, .34), (0, -1.15, .34), (0, -.25, .36), (0, -.22, .36)], np.array(hp), [(.72, .92), (.76, .96), (1.12, 1.05), (1.14, 1.06)]), cor, L); [P.add(caixa(.03, .10, .02, .005), pre, "ferro", T(s * .22, -.92 + i * .10, .68) @ Ry(s * .5)) for s in (-1, 1) for i in range(6)]; viga(P, (0, -1.15, .755), (0, -.24, .825), .035, .03, "#b59a5a", "ouro", 0)
    P.add(varre([(0, -1.26, .34), (0, -1.17, .34)], np.array(hp), [(.78, .98), (.80, 1.0)]), "#b59a5a", "ouro"); [P.add(caixa(.40, .015, .02, .004), pre, "ferro", T(0, -1.27, .4 + i * .06)) for i in range(5)]
    for s in (-1, 1): P.add(revol([(.03, -.10), (.09, -.03), (.115, .04), (.10, .06)], 16), "#b59a5a", "ouro", T(s * .36, -1.18, .56) @ Rx(math.pi / 2)); P.add(bola(.085, .05, .085).t(T(s * .36, -1.25, .56)), "#ffe6b0", "luz", brilho=.75)
    P.add(bloco(1.12, 1.36, .62, 3, .01, .16).t(T(0, .52, .30)), cor, L)
    if not aberto:
        P.add(bloco(1.10, 1.30, .14, 5, .015, .18).t(T(0, .50, 1.08)), capota, "tecido"); [P.add(varre([(-.54, y, 1.19), (0, y, 1.235), (.54, y, 1.19)], ret(.05, .03, .01)), hexa(capota[0]) * .72, "tecido") for y in (0, .32, .64, .98)]; cx(P, 0, .5, .85, 1.04, 1.24, .26, "#1f2628", "vidro", .02)
    else:
        P.add(cubo(-.44, .44, -.02, 1.05, .8, .935), "#33291f", "tecido"); [P.add(bloco(.86, .30, .22, 4 + int(y * 9), .03, .3).t(T(0, y, .86)), ["#6b3f2c", "#7a4a34"], "tecido") for y in (.36, .92)]; [P.add(bloco(.88, .12, .34, 14 + int(y * 9), .03, .3).t(T(0, y, .86)), ["#6b3f2c", "#7a4a34"], "tecido") for y in (.55, 1.10)]; P.add(revol([(.115, 0), (.135, .015), (.115, .03)], 20, tampa=False), pre, "liso", T(-.20, .10, 1.06) @ Rx(-.5)); viga(P, (-.31, .10, 1.07), (-.09, .10, 1.07), .02, .02, pre, "liso", 0); P.add(bloco(1.0, .34, .20, 9, .06, .3).t(T(0, 1.22, .90)), capota, "tecido")
    P.add(caixa(1.06, .05, .34, .01), "#8fa4a0", "vidro", T(0, -.16, .86) @ Rx(-.35)); viga(P, (-.54, -.06, 1.20), (.54, -.06, 1.20), .035, .035, "#b59a5a", "ouro", 0); m = P.marca(); P.add(revol([(.12, -.05), (.24, -.05), (.27, 0), (.24, .05), (.12, .05)], 24), pre, "liso"); P.add(cil(.10, .08, 14), cor, L); P.move(T(0, 1.36, .62) @ Rx(-math.pi / 2 + .5), m); [cx(P, s * .42, 1.30, .5, .10, .06, .08, "#c23a2a", "luz", .02, brilho=.5) for s in (-1, 1)]
@peca("carro_1", "carro", "Carro antigo", "rua", medida=(1.6, 3))
def _(P): carro_antigo(P, "#4a5a52", ["#3f3b36"])
@peca("carro_2", "carro", "Carro antigo conversível", "rua", medida=(1.6, 3))
def _(P): carro_antigo(P, "#6b3630", ["#7a6c54"], True)
@peca("barco", "barco", "Barco de pesca", "rua", medida=(1.8, 4))
def _(P):
    casco(P, 1.62, 3.9, .62, ["#7a8a84", "#6a7a75", "#8a9790"], CINZA, proa_dupla=False, n=5); tabuas(P, -.62, .62, -1.75, .9, .22, .17, .05, CINZA, "madeira_velha", eixo="y"); tabuas(P, -.40, .40, .95, 1.62, .52, .16, .05, CINZA, "madeira_velha")
    cx(P, 0, .28, .25, .92, 1.0, .75, ["#a8a48e"], "madeira_velha", .03); tabuas(P, -.54, .54, -.30, .86, 1.0, .18, .05, ["#8a4a3c", "#7a4236", "#96543f"], "madeira_velha", eixo="y"); P.add(tubo([(.26, .55, 1.0), (.26, .55, 1.32)], .075, 12), FR, "ferro"); P.add(cil(.05, .1, 10), "#ffd98a", "luz", T(-.30, -.12, 1.05), brilho=.8)
    P.add(tubo([(0, -.42, .2), (0, -.42, 1.7)], .05, 8), PODRE, "madeira"); viga(P, (0, -.42, 1.35), (.10, -1.55, 1.15), .06, .06, PODRE, "madeira"); rede(P, .1, -1.2, .42, .30, .24); boia(P, -.45, -1.45, .38, .12); boia(P, -.50, -.95, .36, .10, "#a8a08a", "#8a4238"); m = P.marca(); caixote(P, .36, .2, CINZA, PODRE); P.move(T(.42, -1.62, .27) @ Rz(.2), m); corda(P, [(-.2, 1.3, .6), (.05, 1.45, .6), (.1, 1.2, .6), (-.15, 1.15, .6), (-.2, 1.4, .62)], .025)
@peca("barril", "barril", "Barril", "rua", medida=(.8, .8))
def _(P): barril(P, .4, .7, CINZA, ["#5a4a40"], "madeira_velha"); musgo(P, [(.2, .2, .62), (-.15, -.2, .62)], .07, ("#4f6340", "#5f7348"), 2)
@peca("caixote", "caixote", "Caixote", "rua", medida=(.9, .9))
def _(P): caixote(P, .84, .60, CINZA, PODRE); [P.add(caixa(l, .035, .006, .002), "#3a2f2a", "liso", T(x, y, .592) @ Rz(.785)) for x, y, l in ((-.14, .14, .34), (-.2, .08, .2))]
@peca("cerca", "cerca", "Grade de ferro", "rua", medida=(2, .25), quadro=(2.0, .28))
def _(P):
    for y, z in ((.02, .28), (-.02, .72)): viga(P, (-1, y, z), (1, y, z), .085, .05, FR, "ferro", 0)
    for i, x in enumerate(np.linspace(-.9, .9, 11)):
        l = .0 if i != 6 else .05; P.add(tubo([(x, l, 0), (x + l, 0, .85)], .024, 6), FR, "ferro"); P.add(revol([(.02, 0), (.082, .04), (.05, .09), (.004, .2)], 4), BRONZE, "ferro", T(x + l, 0, .84)); P.add(bola(.036, sub=2).t(T(x + l, 0, .76)), FR, "ferro")
    for x in (-.96, .96): P.add(caixa(.075, .22, .95, .02), FR, "ferro", T(x, 0, 0)); P.add(bola(.075).t(T(x, 0, 1.0)), BRONZE, "ferro")
@peca("redes", "redes", "Rede de pesca", "rua", medida=(1.6, 1.6))
def _(P):
    P.add(bola(.60, .52, .20, 3, .35), "#5b573f", "tecido"); rede(P, 0, 0, .66, .66, .10, passo=.15); [boia(P, x, y, .28, .11, *c) for x, y, c in ((-.42, .32, ("#b0533c", "#c9c2a6")), (.40, -.36, ("#c9c2a6", "#8a4238")), (.5, .22, ("#b0533c", "#c9c2a6")))]; [P.add(tubo([(-.7 + .3 * k, -.62 + k * .1, .3), (-.35 + .3 * k, .1, .4)], .02, 6), PODRE, "madeira") for k in (0,)]
@peca("poco", "poco", "Poço", "rua", medida=(1.5, 1.5))
def _(P): poco(P, VPED, PODRE, P_M, "#1a2622"); [P.add(tubo(linha((x, y, .1), (x * 1.3, y * 1.3, .56), (x * 1.75, y * 1.75, .42), (x * 1.9 + .08, y * 1.9, .2), n=6), np.linspace(.055, .012, 19), 8), ["#4f6a58"], ("tecido", ("refl", .6))) for x, y in ((-.30, -.26), (-.14, -.38), (.34, .22))]
@peca("lampiao", "lampiao", "Lampião", "rua", medida=(.5, .5))
def _(P): P.add(cil(.17, .05, 16), FR, "ferro"); lanterna(P, 0, 0, .05, .16, "#ffcf7a", FR); P.add(tubo(np.array([(math.cos(a) * .22, .10 + .05 * math.sin(a), .30 + .16 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]), .016, 6), BRONZE, "ferro")

# ================================================================ sinistro
PV = ["#4f6358", "#445850", "#5b7064"]
P_G = ("pedra", ("camada", (("#2a3c34", .30, 1.3, .5), ("#6f9a5a", .20, 1.8, .8))), ("refl", .5))
def espiral(P, M, R, voltas=2.5, r=.018, cor=VERDE_L, brilho=.55, n=60, sx=1): t = np.linspace(.4, voltas * TAU, n); q = R * (t / t[-1]) ** .8; c = np.stack([np.cos(t) * q * sx, np.sin(t) * q, t * 0], -1) @ M[:3, :3].T + M[:3, 3]; P.add(tubo(c, r, 6), cor, "luz" if brilho else "liso", brilho=brilho, var=0)
FORMAS_M = [[(-.36, 0), (.38, 0), (.40, .55), (.30, 1.05), (.12, 1.42), (-.02, 1.50), (-.16, 1.34), (-.34, .95), (-.42, .45)],
            [(-.34, 0), (.34, 0), (.46, .40), (.45, .80), (.26, 1.10), (.02, 1.18), (-.24, 1.08), (-.44, .78), (-.46, .38)],
            [(-.62, 0), (.60, 0), (.72, .52), (.66, 1.18), (.46, 1.52), (.34, 1.20), (.14, 1.06), (-.02, 1.36), (-.18, 1.70), (-.44, 1.40), (-.66, .82), (-.72, .38)]]
for i in range(3):
    @peca("monolito_%d" % (i + 1), "monolito", "Monólito", "sinistro", medida=[(1.5, 1.6), (1.2, 1.25), (1.8, 1.8)][i])
    def _(P, i=i):                                  # pedra em pé tombada para trás, com a face entalhada virada para o céu
        f = np.array(FORMAS_M[i]); g = []; n = len(f)
        for a, b in zip(f, np.roll(f, -1, 0)): g += [a, (a + b) / 2 + P.r.normal(0, .014, 2)]
        m = P.marca(); P.add(extr(g, -.24, .02, 0), PV, P_G); P.add(extr(g, .0, .12, .10), PV, P_G); z = .125
        if i == 0: espiral(P, T(0, .42, z), .25, 2.7, .022); espiral(P, T(.02, .88, z) @ Rz(2), .16, 2.2, .018); espiral(P, T(-.02, 1.20, z) @ Rz(4), .085, 1.6, .015)
        elif i == 1:                                # olho vazado
            a = np.linspace(0, TAU, 40); P.add(cil(.20, .012, 30, .002), "#0f1411", "liso", T(0, .66, .115), var=0); P.add(tubo(np.stack([np.cos(a) * .22, .66 + np.sin(a) * .22, a * 0 + z], -1), .028, 7), VERDE_L, "luz", brilho=.6, var=0); [espiral(P, T(x, .24, z) @ Rz(x * 8), .11, 1.8, .015) for x in (-.18, .18)]; [P.add(tubo(linha((math.cos(b) * .27, .66 + math.sin(b) * .27, z), (math.cos(b + .15) * .34, .66 + math.sin(b + .15) * .34, z), (math.cos(b) * .40, .66 + math.sin(b) * .38, z - .02), n=4), .013, 5), VERDE_L, "luz", brilho=.5, var=0) for b in np.arange(7) / 7 * TAU + .2]
        else:
            espiral(P, T(0, .56, z), .36, 3.2, .026)
            for x, y, s_ in ((-.40, 1.10, 1), (.44, 1.05, -1)): espiral(P, T(x, y, z) @ Rz(1.5 * s_), .15, 2, .018, sx=s_)
            [P.add(tubo(linha((x, .10, z), (x + .05, .18, z), (x - .02, .27, z), n=4), .015, 5), VERDE_L, "luz", brilho=.5, var=0) for x in (-.5, -.4, .4, .5)]
        for k in range(5): q = f[P.r.integers(2, n)] * .86; c = np.array([*q, .118]); P.add(tubo(linha(c, c * [.8, .93, 1] + [.03, 0, 0], c * [.62, .9, 1], n=4), .011, 5), "#1d2a24", "liso")
        P.move(T(0, -.66, .30) @ Rz([.10, -.14, .05][i]) @ Rx(G(27)), m); w = [.40, .36, .62][i]
        for k in range(9): a = math.pi + k / 8 * math.pi; s_ = P.r.uniform(.10, .19); P.add(pedra(s_, s_ * .8, s_ * .8, k + 9 * i, 9, .1, 3).t(T(math.cos(a) * (w + .06), -.66 + math.sin(a) * .13, .05)), PV, P_G)
        P.add(extr(disco(w + .22, 24, .25, i, .32), -.01, .04, .02), "#453f30", "terra", T(0, -.62, 0))
@peca("idolo", "idolo", "Ídolo", "sinistro", medida=(1.8, 1.8))
def _(P):
    c = PV; P.add(bloco(1.7, 1.6, .22, 4, .05, .22), VPED, P_G); P.add(cil(.62, .30, 10, irr=.05), VPED, P_G, T(0, .02, .2)); [espiral(P, T(math.cos(a) * .72, math.sin(a) * .70, .235), .10, 2, .014) for a in (.785, 2.356, 3.927, 5.498)]; z = .5
    P.add(bola(.40, .36, .34, 3, .12).t(T(0, .14, z + .30)), c, P_G); P.add(bola(.29, .33, .27, 5, .10).t(T(0, -.08, z + .72)), c, P_G); [P.add(revol([(.30 - k * .05, 0), (.32 - k * .05, .02), (.29 - k * .05, .05)], 18, tampa=False), c, P_G, T(0, .06 + k * .06, z + .84 + k * .02) @ Rx(-.5)) for k in range(3)]
    for s in (-1, 1):                               # asas, braços, joelhos, olhos
        w = grade(0, 1, 0, 1, 22, 14, lambda X, Y: (s * (.16 + .66 * X), .20 + .52 * Y * (1 - .55 * X) + .20 * np.sin(X * 2.4) - .10 * Y * np.abs(np.sin(X * 7.5)), z + .62 + .16 * np.sin(X * 3) - .30 * Y * X - .02)); P.add(w, c, P_G)
        for k in range(4): x = .16 + .66 * (k + 1) / 4.2; P.add(tubo(linha((s * .16, .22, z + .68), (s * (x * .7 + .05), .34 + .10 * k * .4, z + .80), (s * x, .66 - .13 * k, z + .52), n=5), np.linspace(.035, .014, 11), 6), c, P_G)
        P.add(tubo(linha((s * .30, .05, z + .52), (s * .46, -.22, z + .40), (s * .26, -.52, z + .20), n=6), np.linspace(.12, .07, 13), 10), c, P_G); [P.add(tubo(linha((s * .26 + d, -.50, z + .20), (s * .26 + d * 1.6, -.62, z + .16), (s * .26 + d * 1.7, -.68, z + .02), n=4), np.linspace(.035, .012, 9), 6), c, P_G) for d in (-.07, 0, .07)]; P.add(bola(.055, .07, .05).t(T(s * .15, -.26, z + .86)), VERDE_L, "luz", brilho=.9)
    for k in range(9): a = -math.pi / 2 + (k - 4) * .26; L = .34 + .10 * ((k * 5) % 3) / 2; P.add(tubo(linha((math.cos(a) * .14, -.20 + math.sin(a) * .12, z + .70), (math.cos(a) * .26, -.22 + math.sin(a) * .28, z + .64), (math.cos(a + .3 * (-1) ** k) * .30, -.24 + math.sin(a) * L, z + .46), (math.cos(a + .7 * (-1) ** k) * .30, -.24 + math.sin(a + .2) * L, z + .34), n=5), np.linspace(.058, .012, 16), 8), c, P_G)
def tentaculo(P, pts, r0, buraco_=True):
    C = ["#5a7a68", "#4f6e60"]; AC = ("tecido", ("mancha", (2.4, .24)), ("refl", .65), ("camada", (("#38504a", .34, 2.2, .5), ("#7f8a5a", .22, 3., .5)))); c = linha(*pts, n=12); n = len(c); t = np.linspace(0, 1, n); rr = r0 * ((1 - t) ** .75 * .93 + .07); k = 16; m = tubo(c, rr, k); P.add(m, C, AC, tinta=lambda v: 1 + .12 * ruido(v * 7, 3))
    tg = uni(np.gradient(c, axis=0)); ld = uni(np.cross(tg, [0, 0, 1.])); d = 0
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); x = .1; j = 0
    while x < s_[-1] * .97:                         # ventosas em duas fileiras no flanco de dentro
        i = np.searchsorted(s_, x); q = rr[i]
        for w_ in (.35, .95): nn = uni(ld[i] * math.cos(w_) + np.array([0, 0, 1.]) * math.sin(w_)); u = tg[i]; M = base(c[i] + nn * q * .97, u, np.cross(nn, u), nn); P.add(revol([(q * .24, -.01), (q * .27, q * .10), (q * .20, q * .13), (q * .10, q * .02), (.001, .0)], 12), ["#c2a78e", "#b3957e"], ("tecido", ("refl", .6)), M)
        x += q * .62; j += 1
    if buraco_:
        a = np.arange(11) / 11 * TAU
        for b in a: s = P.r.uniform(.11, .19) * r0 / .26; P.add(pedra(s, s * .8, s * .7, P.r.integers(999), 9, .1, 3).t(T(pts[0][0] + math.cos(b) * r0 * 1.55, pts[0][1] + math.sin(b) * r0 * 1.55, -.02) @ Rz(b)), ["#5f5a4c", "#6d675a"], "pedra")
        P.add(extr(disco(r0 * 1.5, 26, .2, 3), -.01, .02, .005), "#1c1d18", "terra", T(pts[0][0], pts[0][1], 0))
@peca("tentaculo_1", "tentaculo", "Tentáculo", "sinistro", medida=(1.6, 1.6))
def _(P): tentaculo(P, [(-.35, -.35, -.1), (-.30, -.25, .55), (.12, .10, .95), (.50, .42, .75), (.30, .72, .55), (-.05, .60, .55), (.02, .38, .62)], .24)
@peca("tentaculo_2", "tentaculo", "Tentáculo", "sinistro", medida=(2.1, 2.1))
def _(P): tentaculo(P, [(.55, -.55, -.1), (.45, -.45, .7), (-.10, -.35, 1.15), (-.62, .05, .85), (-.52, .58, .45), (.0, .72, .28), (.50, .55, .30), (.62, .20, .40), (.36, .10, .48)], .27)
@peca("tentaculo_3", "tentaculo", "Tentáculos", "sinistro", medida=(2.6, 2.6))
def _(P):
    tentaculo(P, [(0, 0, -.1), (.10, .20, .8), (.55, .62, 1.2), (.95, .35, .8), (1.05, -.15, .4), (.72, -.42, .3), (.50, -.18, .38)], .27); tentaculo(P, [(-.12, -.10, -.1), (-.45, -.10, .7), (-.95, .25, .7), (-1.10, .75, .35), (-.72, 1.05, .22), (-.42, .82, .30)], .22, False); tentaculo(P, [(.05, -.20, -.1), (.0, -.55, .55), (-.35, -1.0, .45), (-.85, -.98, .2), (-.95, -.62, .22), (-.68, -.58, .30)], .20, False)
@peca("circulo", "circulo", "Círculo ritual", "sinistro", medida=(3.4, 3.4), chato=True)
def _(P):
    r = P.r; z = .010; TX = ("tecido", ("mancha", (2.6, .3)), ("gran", (12, .3)), ("refl", .1))
    def traco(p, w, cor=VERDE_L, br=.42, fe=False):
        p = np.asarray(p, float); n = len(p); q = w * (1 + .45 * ruido(np.c_[p * 5, p[:, :1] * 0], 4)); P.add(varre(np.c_[p, np.full(n, z)], np.array([(-.5, 0), (-.3, .006), (.3, .006), (.5, 0)]), np.stack([q, np.ones(n)], -1)), cor, "luz" if br else TX, brilho=br, tinta=lambda v: 1 + .22 * ruido(np.c_[v[:, :2] * 4, v[:, :1] * 0], 6))
    a = np.linspace(0, TAU, 140); on = lambda R, e, k, f=0: np.stack([np.cos(a) * R * (1 + e * np.sin(a * k + f)), np.sin(a) * R * (1 + e * np.sin(a * k + f))], -1)
    P.add(extr(disco(1.62, 60, .06, 3), -.01, .004, .002), "#3b3a2e", TX, tinta=lambda v: 1 + .3 * ruido(np.c_[v[:, :2] * 3, v[:, :1] * 0], 2)); traco(on(1.55, .012, 5), .075); traco(on(1.20, .015, 7, 1), .05); traco(on(.42, .03, 3), .05)
    for k in range(7):                              # estrela de braços curvos, sete pontas
        b = k / 7 * TAU + .2; t = np.linspace(0, 1, 30); q = .42 + .78 * t; w = b + .9 * np.sin(t * 2.2); traco(np.stack([np.cos(w) * q, np.sin(w) * q], -1), .055); w2 = b - .55 * np.sin(t * 2.6) + .3; traco(np.stack([np.cos(w2) * q, np.sin(w2) * q], -1), .028, "#5fae6a", .3)
    for k in range(14):                             # sinais no anel
        b = k / 14 * TAU; M = Rz(b) @ T(1.375, 0, 0); s = .10
        for _t in range(3): p0 = r.uniform(-s, s, 2); p1 = r.uniform(-s, s, 2); pm = (p0 + p1) / 2 + r.normal(0, .06, 2); q = linha([*p0, 0], [*pm, 0], [*p1, 0], n=5)[:, :2]; traco(q @ M[:2, :2].T + M[:2, 3], .026)
    traco(np.stack([np.cos(a) * .24, np.sin(a) * .13], -1), .035); P.add(cil(.07, .012, 20, .003), "#d8ffb0", "luz", brilho=.8)
    for k in range(7): b = k / 7 * TAU + .2; vela(P, math.cos(b) * 1.55, math.sin(b) * 1.55, 0, .10, .055, "#b9b08a", False, "#c8ff8a")
    for x, y, s in ((.7, -.55, .16), (-.62, .75, .11), (-.2, -.95, .08)): P.add(extr(disco(s, 22, .55, int(s * 99)), .0, .012, .003), "#4a1a18", "agua", T(x, y, .004), reflexo=.5)
@peca("olho", "olho", "Olho na terra", "sinistro", medida=(2, 2))
def _(P):
    CR = ["#6b5248", "#5d473f", "#77594d"]; AC = ("tecido", ("mancha", (2.6, .26)), ("refl", .5)); a = np.linspace(0, TAU, 60); lz = lambda t, R, k: (math.cos(t) * R, math.copysign(abs(math.sin(t)) ** 1.25, math.sin(t)) * R * k)
    for i in range(16): t = i / 16 * TAU; s = P.r.uniform(.12, .22); x, y = math.cos(t) * .86, math.sin(t) * .76; P.add(pedra(s, s * .8, s * .7, i, 9, .1, 3).t(T(x, y, -.03) @ Rz(t)), ["#5f5a4c", "#6d675a"], "pedra")
    for R, k, h, w in ((.84, .72, .10, .15), (.76, .64, .16, .13), (.69, .56, .20, .10)): P.add(tubo(np.array([(*lz(t, R * (1 + .03 * math.sin(t * 9 + R * 20)), k), h + .02 * math.sin(t * 7)) for t in a]), w * (1 + .16 * np.sin(a * 11 + R * 30)), 10), CR, AC)
    P.add(bola(.60, .42, .22).t(T(0, 0, .02)), "#d6cf9e", AC, reflexo=.9, brilho=.12, tinta=lambda v: 1.05 - .45 * np.clip((np.hypot(v[:, 0], v[:, 1] * 1.2) - .3) / .3, 0, 1)); [P.add(tubo(linha((math.cos(t) * .56, math.sin(t) * .36, .10), (math.cos(t + .12) * .43, math.sin(t + .1) * .30, .19), (math.cos(t - .08) * .32, math.sin(t - .1) * .25, .235), n=4), np.linspace(.013, .004, 9), 5), "#9a3a30", "liso") for t in np.arange(13) / 13 * TAU]
    n = 60; q = np.linspace(.05, 1, 12); Q, A = np.meshgrid(q, np.arange(n) / n * TAU, indexing="ij"); v = np.stack([np.cos(A) * Q * .27, np.sin(A) * Q * .27, .255 - .03 * Q ** 2], -1).reshape(-1, 3); fz = (.62 + .5 * Q + .25 * np.sin(A * 17 + Q * 4) * Q).ravel(); P.add(Malha(v, [_aneis(12, n)]), "#9fe85a", "luz", brilho=.85, reflexo=1., tinta=lambda _v: np.where((Q.ravel() > .92)[:, None], .45, fz[:, None])); P.add(extr([(0, -.23), (.055, -.08), (.055, .08), (0, .23), (-.055, .08), (-.055, -.08)], .25, .268, .004), "#0e120b", "liso", reflexo=1.)
    for i in range(22): t = i / 22 * TAU + .1; x, y = lz(t, .62, .52); P.add(revol([(.045, 0), (.035, .06), (.003, .20)], 8), OSSO, "osso", T(x, y, .20) @ Rz(t) @ Ry(-1.0 + .2 * (i % 2)))
from base import _aneis
@peca("altar", "altar", "Altar profano", "sinistro", medida=(2.2, 1.3))
def _(P):
    P.add(bloco(2.1, 1.2, .16, 5, .08, .2), VPED, P_G); P.add(bloco(1.5, .8, .5, 6, .10, .3).t(T(0, 0, .1)), PV, P_G); P.add(bloco(1.95, 1.05, .16, 7, .07, .22).t(T(0, 0, .54)), PV, P_G); espiral(P, T(0, .05, .705), .34, 3, .020, sx=1.3); P.add(extr(disco(.30, 30, .5, 3, .2), .69, .704, .003), "#4a1a18", "agua", T(.28, -.16, .0), reflexo=.6); viga(P, (.30, -.34, .72), (.66, .06, .72), .06, .025, "#aab0a8", "metal", 0, .01); viga(P, (.66, .06, .73), (.76, .17, .73), .05, .05, BRONZE, "ferro", 0); [vela(P, x, y, .68, h, .05, "#b9b08a", False, "#c8ff8a") for x, y, h in ((-.80, .32, .22), (-.68, .38, .14), (.80, .34, .18), (.88, -.2, .1), (-.86, -.3, .12))]; m = P.marca(); cranio(P, .11, tuple(OSSO)); P.move(T(-.55, -.16, .74) @ Rz(-.3), m); [P.add(tubo(linha((s * .9, -.5, .05), (s * 1.0, -.35, .4), (s * .86, -.30, .70), (s * .72, -.38, .72), n=5), np.linspace(.09, .02, 16), 8), PV, P_G) for s in (-1, 1)]
@peca("ovos", "ovos", "Ninho de ovos", "sinistro", medida=(1.2, 1.2))
def _(P):
    LM = ("tecido", ("mancha", (3, .24)), ("refl", .8)); P.add(bola(.56, .54, .13, 3, .4), ["#4c5a48"], LM)
    for i, (x, y, s) in enumerate(((0, .06, .20), (-.26, .16, .16), (.26, .20, .15), (-.18, -.20, .17), (.17, -.19, .18), (.40, -.04, .11), (-.42, -.06, .11), (.0, .38, .12))):
        P.add(bola(s, s * 1.12, s * 1.25, i, .05).t(T(x, y, .06 + s * .6) @ Rx(y * -1.2) @ Ry(x * 1.2)), ["#9fb06a", "#8aa05c", "#aab878"], LM, brilho=.22, tinta=lambda v: .72 + .5 * np.clip((v[:, 2:3] - .1) / .3, 0, 1)); P.add(bola(s * .45, s * .3, s * .3, i, .3, 2).t(T(x + .02, y - .01, .06 + s * 1.62)), "#d8ff9a", "luz", brilho=.75); [P.add(tubo(linha((x, y, .10 + s * 1.80), (x + math.cos(b) * s * .7, y + math.sin(b) * s * .7, .06 + s * 1.5), (x + math.cos(b + .3) * s * 1.08, y + math.sin(b + .3) * s * 1.1, .06 + s * .5), n=4), .011, 5), "#5a6a40", LM) for b in np.arange(5) / 5 * TAU + i]
    for k in range(14): b = k / 14 * TAU; P.add(tubo(linha((math.cos(b) * .34, math.sin(b) * .34, .14), (math.cos(b + .1) * .5, math.sin(b + .1) * .5, .08), (math.cos(b - .1) * .60, math.sin(b - .1) * .60, .01), n=4), np.linspace(.045, .012, 9), 7), ["#55644e", "#4c5a48"], LM)

# ================================================================ interior
MOG = ["#5a3a2c", "#4c3126", "#684534"]; PAP = ["#6a5f52", "#5d5347"]
@peca("porta", "porta", "Porta", "interior", medida=(1, .4), quadro=(1.04, .44))
def _(P):
    [cx(P, s * .43, 0, 0, .14, .38, .86, MOG, "madeira", .025) for s in (-1, 1)]; [cx(P, s * .43, 0, .84, .18, .42, .05, MOG, "madeira", .02) for s in (-1, 1)]; cx(P, 0, 0, 0, .72, .32, .03, PODRE, "madeira", .01); cx(P, 0, 0, 0, .70, .15, .76, ["#70493a"], "madeira", .02); [cx(P, x, 0, .755, .26, .06, .015, MOG, "madeira", .005) for x in (-.17, .17)]; P.add(bola(.045).t(T(.24, -.11, .6)), BRONZE, "ferro"); P.add(bola(.045).t(T(.24, .11, .6)), BRONZE, "ferro")
@peca("porta_aberta", "porta_aberta", "Porta aberta", "interior", quadro=(1.04, 1.04))
def _(P):
    [cx(P, s * .43, 0, 0, .14, .38, .86, MOG, "madeira", .025) for s in (-1, 1)]; [cx(P, s * .43, 0, .84, .18, .42, .05, MOG, "madeira", .02) for s in (-1, 1)]; tabuas(P, -.36, .36, -.16, .16, 0, .16, .03, PODRE, "madeira", ponta=0); m = P.marca(); cx(P, .36, 0, 0, .70, .15, .76, ["#70493a"], "madeira", .02); [cx(P, x + .36, 0, .755, .26, .06, .015, MOG, "madeira", .005) for x in (-.17, .17)]; P.add(bola(.045).t(T(.62, .11, .6)), BRONZE, "ferro"); P.move(T(-.33, .0, 0) @ Rz(-math.pi / 2 + .25), m)
@peca("janela", "janela", "Janela", "interior", medida=(1, .3), quadro=(1.04, .34))
def _(P):
    [cx(P, s * .45, 0, 0, .10, .30, .84, CINZA, "madeira_velha", .02) for s in (-1, 1)]; cx(P, 0, 0, 0, .82, .27, .42, CINZA, "madeira_velha", .02); cx(P, 0, 0, .4, .80, .07, .26, "#8ea59a", "vidro", .01); [viga(P, (-.40, y, .68), (.40, y, .68), .04, .05, CINZA, "madeira_velha", 0) for y in (-.055, .055)]; [cx(P, x, 0, .4, .04, .15, .31, CINZA, "madeira_velha", .01) for x in (-.2, 0, .2)]; viga(P, (-.42, -.11, .62), (.36, -.08, .80), .09, .04, PODRE, "madeira_velha")
@peca("estante", "estante", "Estante", "interior", medida=(2, .6))
def _(P): estante(P, 2, .58, MOG, 0, lombos=["#8a3a34", "#4a6458", "#8a7440", "#54405e", "#7a5a40", "#b0a078", "#3f5a64"])
@peca("escrivaninha", "escrivaninha", "Escrivaninha", "interior", medida=(1.8, 1))
def _(P):
    [cx(P, s * .62, 0, 0, .46, .88, .46, MOG, "madeira", .02) for s in (-1, 1)]; tabuas(P, -.9, .9, -.5, .5, .46, .25, .06, MOG, onda=.004, ponta=.0); cx(P, 0, -.02, .52, 1.0, .62, .012, "#3f5a48", "tecido", .004); livro(P, .05, .0, .53, .44, .32, True, a=.08); P.add(cil(.09, .05, 16), BRONZE, "ferro", T(-.66, .28, .52)); P.add(cil(.02, .3, 8), BRONZE, "ferro", T(-.66, .28, .55)); P.add(bloco(.40, .19, .12, 3, .02, .4).t(T(-.62, .24, .84)), "#5fae7a", "luz", brilho=.55); [P.add(caixa(.24, .32, .008, .002), ["#d3c9a4", "#c4b88f"], "liso", T(x, y, .525 + i * .006) @ Rz(a)) for i, (x, y, a) in enumerate(((.58, .10, .3), (.66, .04, -.2), (.60, -.16, .9)))]; P.add(revol([(.05, 0), (.055, .06), (.03, .07), (.03, .02), (.001, .02)], 12), "#2a3440", "vidro", T(.42, .34, .52)); P.add(tubo([(.42, .34, .55), (.52, .42, .78)], [.006, .03], 5), "#d8d1b6", "tecido"); m = P.marca(); cranio(P, .075, tuple(OSSO)); P.move(T(-.68, -.22, .57) @ Rz(.4), m)
@peca("cama", "cama", "Cama", "interior", medida=(1.3, 2.1))
def _(P): cama(P, 1.25, 2.05, ["#4a4c4a"], ["#5a6a60"], "#c2bba2", "ferro", None, 2); [P.add(extr(disco(s, 22, .55, int(s * 99)), 0, .010, .003), "#4a2420", "tecido", T(x, y, .52)) for x, y, s in ((.2, -.3, .16), (.05, -.12, .06))]
@peca("mesa", "mesa", "Mesa", "interior", medida=(2.4, 1.3))
def _(P):
    [P.add(revol([(.05, 0), (.08, .1), (.05, .2), (.09, .32), (.06, .42)], 12), MOG, "madeira", T(a * 1.0, b * .48, 0)) for a in (-1, 1) for b in (-1, 1)]; tabuas(P, -1.2, 1.2, -.65, .65, .42, .32, .07, MOG, onda=.004, ponta=.0); toalha(P, .62, 1.34, .495, "#8f8a74", "#5d3a38") if False else None; lis = lambda x, y: np.where(((np.abs(np.abs(x) - 1.02) < .02) | (np.abs(np.abs(y) - .27) < .02))[:, None], hexa("#6b3f3a"), hexa("#b3aa8c")); pano(P, -1.1, 1.1, -.34, .34, lambda X, Y: .505 + .012 * ruido(np.stack([X * 3, Y * 3, X * 0], -1), 3), None, lis, nx=110, ny=40)
    P.add(revol([(.10, 0), (.03, .04), (.03, .16), (.05, .18)], 14), BRONZE, "ferro", T(0, 0, .51)); [(P.add(tubo(linha((0, 0, .64), (s * .11, 0, .60), (s * .20, 0, .70), n=4), .016, 6), BRONZE, "ferro"), vela(P, s * .20, 0, .70, .1, .03, pires=False)) for s in (-1, 1)]; vela(P, 0, 0, .69, .13, .03, pires=False); [prato(P, x, y, .5, .14, "#c9c6b4") for x, y in ((-.78, .02), (.78, 0), (-.40, -.20), (.42, .20))]; [P.add(revol([(.045, 0), (.012, .02), (.012, .10), (.05, .15), (.045, .21), (.03, .15), (.001, .12)], 14), "#7a2f34", "vidro", T(x, y, .5)) for x, y in ((-.56, .16), (.98, .2), (.2, .24))]
@peca("cadeira", "cadeira", "Cadeira", "interior", medida=(.7, .7))
def _(P): cadeira(P, MOG, almofada=["#5a6a50"])
@peca("poltrona", "poltrona", "Poltrona", "interior", medida=(1, 1))
def _(P):
    C = ["#6a3f3c", "#5e3835"]; P.add(bloco(.92, .86, .26, 3, .02, .24), C, "tecido"); P.add(bloco(.56, .60, .16, 4, .04, .34).t(T(0, .10, .24)), C, "tecido"); [P.add(bloco(.21, .80, .48, 5 + s, .03, .34).t(T(s * .37, .04, 0)), C, "tecido") for s in (-1, 1)]; P.add(varre([(x, -.36 - .06 * math.cos(x * 3), .5) for x in np.linspace(-.44, .44, 11)], ret(.20, .72, .07, -.42)), C, "tecido"); pregos(P, [(x, -.27 - .06 * math.cos(x * 3), .74) for x in np.linspace(-.3, .3, 5)], .022, BRONZE); pregos(P, [(s * .37, .38, .42) for s in (-1, 1)], .03, BRONZE); P.add(bloco(.30, .26, .10, 8, .06, .42).t(T(.06, .04, .40) @ Rz(.5)), ["#8a8458"], "tecido")
@peca("piano", "piano", "Piano de cauda", "interior", medida=(1.8, 1.9))
def _(P):
    pf = [(-.88, -.50), (.88, -.50), (.88, .10), (.84, .42), (.62, .62), (.36, .74), (.16, .98), (-.10, 1.12), (-.45, 1.16), (-.76, 1.06), (-.88, .80)]; NG = ["#26211f", "#2e2826"]; P.add(extr(pf, .22, .50, .03), NG, "lataria"); q = (np.array(pf) - [0, .28]) * [.90, .88] + [0, .32]; P.add(extr(q[2:], .48, .505, .003), "#a8823e", "ouro"); P.add(extr((q - [0, .3]) * [.96, .94] + [0, .32], .47, .503, .003) if False else caixa(1.5, .10, .03, .01).t(T(0, .06, .5)), "#6b4a30", "madeira")
    for i in range(22): x = -.70 + i * .066; y1 = float(np.interp(x, [-.76, -.45, -.1, .16, .36, .62, .8], [.92, 1.02, .98, .84, .62, .50, .34])); P.add(tubo([(x, .08, .535), (x * .98, y1, .515)], .006, 4), "#d8c48a", "metal")
    lid = [(-.88, .10), (-.88, .80), (-.76, 1.06), (-.45, 1.16), (-.10, 1.12), (.0, 1.05), (-.32, .10)]; P.add(extr(lid, 0, .04, .012), NG, "lataria", T(-.88, 0, .55) @ Ry(-.45) @ T(.88, 0, 0)); cx(P, 0, -.36, .5, 1.72, .30, .02, NG, "lataria", .005); cx(P, 0, -.38, .5, 1.52, .22, .035, "#ddd6be", "osso", .004); [cx(P, -.76 + i * 1.52 / 28, -.38, .53, .008, .22, .007, "#5a5446", "liso", .001) for i in range(1, 28)]; [cx(P, -.76 + (i + 1) * 1.52 / 28, -.33, .53, .032, .13, .03, "#1c1816", "liso", .006) for i in range(27) if i % 7 not in (2, 6)]; cx(P, 0, -.13, .5, .7, .04, .20, NG, "lataria", .01); [P.add(caixa(.24, .20, .006, .002), "#d3c9a4", "liso", T(x, -.19, .60) @ Rx(.9)) for x in (-.13, .13)]; P.add(bloco(.70, .30, .10, 3, .02, .3).t(T(0, -.80, .28)), ["#6a3f3c"], "tecido"); [cx(P, a * .28, -.80 + b * .1, 0, .05, .05, .3, NG, "madeira") for a in (-1, 1) for b in (-1, 1)]
@peca("tapete", "tapete", "Tapete", "interior", medida=(2.2, 3.2), chato=True)
def _(P): tapete(P, 2.2, 3.2, ["#4a4f42", "#8a7a48", "#5a3336", "#a89f7e", "#2f352f"], 1, gasto=.7)
@peca("lareira", "lareira", "Lareira", "interior", medida=(1.8, .7))
def _(P):
    C = ["#7f857a", "#70766c", "#8d9286"]; cx(P, 0, -.12, 0, 1.7, .46, .08, C, P_M, .02); [fiada(P, s * .66 - .2, s * .66 + .2, .10, z, .4, .42, .24, TIJ, "pedra") for s in (-1, 1) for z in (.05, .28, .5)]; P.add(cubo(-.48, .48, .18, .33, 0, .74), "#211b18", "pedra"); P.add(bloco(1.78, .30, .13, 4, .03, .16).t(T(0, .19, .72)), MOG, "madeira"); cx(P, 0, .02, .08, .92, .34, .02, "#241d19", "terra", .005); brasas(P, 0, -.02, .10, .26, 20); [P.add(tubo([(-.32, y, .16 + i * .06), (.32, y + .05 * (-1) ** i, .18 + i * .06)], .05, 9), "#3f2d22", "casca") for i, y in enumerate((-.10, .04))]; chamas(P, -.12, -.03, .2, .15, .4, 8); chamas(P, .14, -.01, .2, .15, .36, 8); [viga(P, (x, -.28, .10), (x, -.28, .32), .03, .03, BRONZE, "ferro", 0) for x in np.linspace(-.45, .45, 7)]; viga(P, (-.5, -.28, .33), (.5, -.28, .33), .04, .035, BRONZE, "ferro", 0)
    vela(P, -.72, .20, .85, .14, .04); m = P.marca(); cranio(P, .06, tuple(OSSO)); P.move(T(.66, .18, .90), m); P.add(revol([(.07, 0), (.09, .03), (.09, .16), (.05, .20)], 16), BRONZE, "ferro", T(0, .20, .85))
@peca("relogio", "relogio", "Relógio de pé", "interior", medida=(.7, .5))
def _(P):
    cx(P, 0, .06, 0, .62, .36, .3, MOG, "madeira", .03); cx(P, 0, .08, .3, .48, .28, 1.0, MOG, "madeira", .02); cx(P, 0, .07, 1.25, .64, .34, .14, MOG, "madeira", .04); m = P.marca(); P.add(cil(.185, .05, 28), BRONZE, "ferro"); P.add(cil(.16, .06, 28, .005), "#d8d0ac", "osso"); [P.add(caixa(.012, .035, .008, .002), "#26211d", "liso", Rz(a) @ T(0, .128, .06)) for a in np.arange(12) / 12 * TAU]; P.add(caixa(.018, .12, .01, .003), "#26211d", "liso", Rz(.9) @ T(0, .05, .062)); P.add(caixa(.018, .085, .01, .003), "#26211d", "liso", Rz(-1.3) @ T(0, .035, .066)); P.move(T(0, -.10, 1.34) @ Rx(.55), m); [P.add(revol([(.04, 0), (.05, .05), (.01, .14)], 10), BRONZE, "ferro", T(s * .27, .12, 1.38)) for s in (-1, 1)]
@peca("velas", "velas", "Velas", "interior", medida=(.6, .6))
def _(P): P.add(extr(disco(.25, 26, .35, 3), 0, .03, .01), "#c9bf98", "luz", brilho=.12); [vela(P, x, y, .02, h, R, "#d8cfa8", False) for x, y, h, R in ((0, .03, .34, .055), (-.13, .08, .22, .05), (.13, .07, .26, .045), (-.06, -.13, .16, .055), (.10, -.10, .12, .045), (-.19, -.05, .10, .04))]
@peca("bau", "bau", "Baú", "interior", medida=(1, .7))
def _(P): bau(P, .96, .62, PODRE, BRONZE, acab="madeira_velha")
@peca("caixao", "caixao", "Caixão", "interior", medida=(1, 2.2))
def _(P):
    pf = np.array([(-.26, -1.05), (.26, -1.05), (.46, .52), (.27, 1.05), (-.27, 1.05), (-.46, .52)]); P.add(extr(pf, 0, .40, .02), MOG, "madeira"); P.add(extr(pf * .86, .34, .405, .005), "#241c1a", "tecido", var=0); m = P.marca(); P.add(extr(pf * 1.03, 0, .07, .025), MOG, "madeira"); P.add(extr(pf * .86, .06, .10, .02), ["#684534"], "madeira"); P.add(caixa(.09, .95, .03, .01), BRONZE, "ferro", T(0, .15, .095)); P.add(caixa(.42, .09, .03, .01), BRONZE, "ferro", T(0, .36, .095)); pregos(P, [(x * .94, y * .94, .075) for x, y in pf], .03, BRONZE); P.move(T(.15, -.03, .42) @ Rz(-.12), m); [P.add(tubo(linha((-.30, y, .40), (-.42, y - .02, .44), (-.47, y - .03, .36), n=4), np.linspace(.024, .012, 9), 6), OSSO, "osso") for y in (.36, .42, .48, .54)]
@peca("escada", "escada", "Escada", "interior", medida=(1.6, 2))
def _(P):
    n = 8; w = 1.24; d = 2.0 / n
    for i in range(n): y = -1 + (i + .5) * d; z = 1.4 * (i + 1) / n; P.add(caixa(w, d * 1.10, .07, .02, 4, .006, i), P.cores(["#6a5242", "#5d483a"], 1, .1)[0], "madeira", T(0, y - .02, z - .07), tinta=lambda v: np.interp((v[:, 1] - y) / d, [-.6, -.45, -.3, .1, .42, .55], [1.25, 1.2, 1.0, .92, .5, .4])); P.add(caixa(.62, d * 1.13, .02, .006), ["#6a3336"], "tecido", T(0, y - .022, z - .008), tinta=lambda v: np.interp((v[:, 1] - y) / d, [-.6, -.45, -.3, .1, .42, .55], [1.2, 1.15, 1.0, .92, .5, .4])); [P.add(caixa(.045, .045, .62, .01), MOG, "madeira", T(s * .70, y, z - .1)) for s in (-1, 1)]
    for s in (-1, 1): viga(P, (s * .70, -.98, .78), (s * .70, .98, 2.0), .10, .08, MOG, "madeira", 0); P.add(caixa(.17, .17, .95, .03), MOG, "madeira", T(s * .70, -.92, 0)); P.add(bola(.08).t(T(s * .70, -.92, 1.0)), MOG, "madeira")
@peca("planta", "planta", "Planta murcha", "interior", medida=(.8, .8))
def _(P):
    from math import cos, sin; r = P.r; P.add(revol([(.16, 0), (.21, .22), (.24, .28), (.20, .30), (.18, .24), (.001, .24)], 22), BRONZE, "ferro"); P.add(cil(.18, .02, 18, .004), "#3a3026", "terra", T(0, 0, .23)); m = malha_folha("fina")
    for i in range(20): a = i * 2.4; L = r.uniform(.26, .40); t = np.linspace(0, 1, 9)[:, None]; c = np.array([0, 0, .25]) + np.array([cos(a), sin(a), 0]) * L * t + np.array([0, 0, 1.]) * (.42 * t - .5 * t ** 2.2) * r.uniform(.7, 1.2); P.add(varre(c, np.array([(-.5, 0), (0, .14), (.5, 0), (0, .02)]), .075 * np.array([.6, .9, 1, 1, .95, .8, .6, .35, .05])), ["#7f7a4a", "#6b6e42", "#8a6f44"], "folha", nrm=np.array([[0, 0, 1.]] * 36), peso=.5, tinta=lambda v: .75 + .5 * np.clip(np.hypot(v[:, 0], v[:, 1]) / .35, 0, 1))
    [P.add(caixa(.12, .05, .004, .001), "#7a6238", "folha", T(x, y, .005) @ Rz(x * 9)) for x, y in ((.3, -.2), (-.28, -.25), (.05, .34))]

import lugares; lugares.registra("cthulhu"); import castelo; castelo.registra("cthulhu"); import interior; interior.registra("cthulhu"); import navio; navio.registra("cthulhu")
if __name__ == "__main__": roda("cthulhu")
