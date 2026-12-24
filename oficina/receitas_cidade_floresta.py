# Peças da cidade dentro da floresta (T-048). Mesma escala, mesma luz e mesmos materiais do cenário D&D.
# Família de formas: madeira viva que se curva, telhado de folha caída (âmbar e ferrugem), casca com musgo para os pobres,
# folha dourada e verde de cobre para os ricos. As copas são verdes; os telhados nunca, para a cidade aparecer no meio delas.
# Rodar:  prototipos/cidades/floresta/oficina/faz.sh [ids...]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formas import *
from objetos import *
from base import _aneis

CASCA = ["#6f5238", "#5f452f", "#7d5e41", "#54402f"]
CASCAC = ["#8f7355", "#80664a", "#a08364"]
MUSGO = ("#6f7f3a", "#7f8d43", "#5c6d35", "#8a9448")
TABUA = ["#a98255", "#9a7349", "#b89363", "#8c683f"]
TABUAV = ["#97825f", "#887250", "#a69270", "#7a6647"]
AMBAR = ["#c98a35", "#b9752b", "#d69d45", "#a9632a", "#c67f3a"]
FERRUGEM = ["#b0532c", "#9c4427", "#c06a38", "#8c3b26", "#b86a34"]
OUROF = ["#d9b04a", "#c99a38", "#e6c566", "#bb8a34"]
COBREV = ["#4f9484", "#3f8076", "#66a893", "#5b8f86"]
VINHO = ["#8a3f4a", "#7a3341", "#9c5054", "#6d2f3c"]
CASCAT = ["#8a8272", "#7a7060", "#9c9382", "#6b6152"]
CLARA = ["#c4ae86", "#b39d76", "#d2bf9a", "#a38d68"]
LUZQ = "#ffc765"
C, N, R, I = "construcoes", "natureza", "rua", "interior"

def pol(a, r, z=0): return np.array([math.cos(a) * r, math.sin(a) * r, z])

# ================================================================ madeira viva
def raiz_viva(P, pts, r0, r1=.03, cor=CASCA, afunda=.45, n=9, lados=9, musgo_=.5, nasce=.14):
    """Raiz ou galho grosso que serpenteia; o meio fica acima do chão."""
    c = linha(*pts, n=n); L = len(c); t = np.linspace(0, 1, L); e = r0 * (1 - t) ** .75 + r1; k = P.r.integers(0, 999)
    e = e * (1 + .14 * ruido(np.stack([t * 7 + k, t * 0], -1), k)) * (.12 + .88 * np.clip(t / nasce, 0, 1) ** .5 if nasce else 1)
    c = c + np.stack([t * 0, t * 0, -e * afunda], -1); P.add(tubo(c, e, lados), cor, "casca", var=.09)
    if musgo_:
        for i in range(2, L - 2):
            if P.r.random() < musgo_ * .5: musgo(P, [c[i] + [0, 0, e[i] * .82]], e[i] * .62, MUSGO)
    return c, e

def fuste(P, r, z0, z1, pes, alcance=2.0, cor=CASCA, n=96, passos=22, fecha=True, oco=0):
    """Tronco enorme com contrafortes: no pé vira estrela de raízes, em cima é quase redondo. Devolve o contorno do alto."""
    a = np.arange(n) / n * TAU; s = P.semente; q = np.zeros(n)
    for b, f in pes: d = np.abs(np.arctan2(np.sin(a - b), np.cos(a - b))); q = np.maximum(q, f * np.exp(-(d / .26) ** 1.6))
    v = []; loc = []
    for z in np.linspace(0, 1, passos) ** 1.7:
        h = z0 + (z1 - z0) * z; ab = math.exp(-(h - z0) / .55); g = 1 + .10 * ruido(np.stack([np.cos(a) * 1.6 + s, np.sin(a) * 1.6, a * 0 + h * .3], -1), s) + .035 * np.sin(a * 17 + 2.2 * ruido(np.stack([a * 0 + h, a * 0 + s, a * 0], -1), s + 1)) + .02 * np.sin(a * 41 + s)
        R_ = r * g * (1 + .20 * ab) + (alcance - 1) * r * q * ab ** 1.15 + .16 * r * q
        v.append(np.stack([np.cos(a) * R_, np.sin(a) * R_, np.full(n, h)], -1)); loc.append(np.stack([np.full(n, h), a * r, a * 0], -1))
    P.add(Malha(np.concatenate(v), [_aneis(passos, n)], np.concatenate(loc)), cor[0], (("casca"), ("mancha", (1.1, .24)), ("camada", [("#6f7f3a", .40, 1.0, .8)])), var=.03)
    return v[-1]

def miolo(P, top, z, fundo=.55):
    """O tronco que segue para cima, visto de cima: beirada grossa de casca viva e o miolo no escuro. Nada de anel de serra."""
    n = len(top); s = P.semente; c = top.mean(0); m = 20; v = []; col = []; a = np.arange(n) / n * TAU
    for k in range(m):
        t = 1 - k / (m - 1); p = c + (top - c) * t; bo = np.clip((1 - t) / .30, 0, 1); gomo = .05 * np.sin(a * 17 + 1.7 * np.sin(a * 3 + s)) + .07 * ruido(np.stack([p[:, 0] * 2.1 + s, p[:, 1] * 2.1], -1), s + 3)
        p[:, 2] = z + .16 * np.sin(np.minimum(bo * 1.25, 1) * math.pi) * (bo < .8) + gomo * (1 - bo) - fundo * bo ** 2.2; v.append(p)
        tom = hexa("#7a5d40") * (1 - bo) ** .8 + hexa("#1b140d") * (1 - (1 - bo) ** .8); col.append(np.repeat(tom[None], n, 0))
    P.add(Malha(np.concatenate(v), [_aneis(m, n)[:, ::-1]], np.concatenate([np.stack([a * 0 + k * .16, a * 1.9, a * 0], -1) for k in range(m)])), np.concatenate(col), (("casca"), ("camada", [("#6f7f3a", .34, 1.1, .8)])), var=.02)

def pernadas(P, r, z, k, alcance, sobe, tons, tufos=2):
    """O tronco se abre em galhos que sobem; nas pontas e no meio ficam tufos de folha."""
    R_ = P.r
    for j in range(k):
        a = (j + R_.uniform(-.22, .22)) / k * TAU; L = r * alcance * R_.uniform(.85, 1.15); b = a + R_.normal(0, .28)
        c, w = raiz_viva(P, [pol(a, r * .12, z - .35), pol(a, r * .52, z + sobe * .32), pol(b, L * .72, z + sobe * .70), pol(b + R_.normal(0, .2), L, z + sobe)], r * R_.uniform(.25, .33), .05, CASCA, 0, 9, 10, .5, nasce=0)
        for t, l in ((.55, -1), (.72, 1)):
            q = c[int(t * (len(c) - 1))]; galho(P, q, q + pol(b + l * R_.uniform(.6, 1.0), L * .34, sobe * .16), .085, .025, CASCA)
        for i in range(tufos): q = c[-1 - 3 * i]; tufo(P, (q[0] + R_.normal(0, .10), q[1] + R_.normal(0, .10), q[2] + .02), r * R_.uniform(.24, .33), P.cores(tons, 1, .08)[0], (.27, .19), "larga", 120, .74, .62, falha=.08, solto=.2)
    for i in range(4): q = pol(R_.random() * TAU, r * R_.uniform(.05, .34), z + sobe * .28); tufo(P, tuple(q), r * R_.uniform(.22, .32), P.cores(tons, 1, .08)[0] * .85, (.27, .19), "larga", 120, .74, .62, falha=.08, solto=.2)

def tronco(P, r, h, k, alc=2.05, oco=False):
    pes = [((i + P.r.uniform(-.28, .28)) / k * TAU + .4, P.r.uniform(.75, 1.25)) for i in range(k)]
    if oco: pes = [(a, f) for a, f in pes if abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) > .50]
    top = fuste(P, r, 0, h, pes, alc)
    for a, f in pes:                                # as raízes saem dos contrafortes e somem na terra
        L = r * alc * f; d = r * (1.0 + (alc - 1) * f * .75); b = a + P.r.normal(0, .25); e = r * .24 * f
        raiz_viva(P, [pol(a, r * .95, .30 * r), pol(a, d * .86, .20 * r), pol(a * .6 + b * .4, d * 1.12, .09 * r), pol(b, d + L * .36, .05), pol(b + P.r.normal(0, .14), d + L * .68, .0)], e, .03, nasce=.4)
        if P.r.random() < .7: l = P.r.choice([-1, 1]); raiz_viva(P, [pol(a, d * .80, .20 * r), pol(a + .10 * l, d * 1.02, .10), pol(a + .24 * l, d + L * .20, .05), pol(a + .30 * l, d + L * .46, .0)], e * .62, .025, nasce=.3)
    return top, pes

for i, (r, h, k, s) in enumerate([(1.95, 1.75, 7, 11), (1.95, 1.75, 6, 47)]):
    @peca("tronco_vivo_%d" % (i + 1), "tronco_vivo", "Tronco de árvore antiga", N, semente=s)
    def _(P, r=r, h=h, k=k):
        top, pes = tronco(P, r, h, k); miolo(P, top, h, .8); pernadas(P, r * .92, h - .1, 4, 1.02, .75, ("#5d7d3c", "#4f7038", "#6a8a3c"), 1)
        for j in range(26): a = P.r.random() * TAU; musgo(P, [pol(a, r * P.r.uniform(1.0, 1.32), P.r.uniform(.25, 1.0))], .15, MUSGO)
        for j in range(3): a = P.r.random() * TAU; [cogumelo(P, *pol(a + d, r * 1.36 + e)[:2], .22, .13, "#c98a4a", z=.12) for d, e in ((0, 0), (.09, .1), (-.08, .14))]

@peca("tronco_oco", "tronco_oco", "Tronco oco com morada", N, semente=83)
def _(P):
    """Tronco vazado: a casca é a parede, a porta fica no pé e dentro cabe uma sala redonda."""
    r = 2.25; h = 1.55; top, pes = tronco(P, r, h, 8, 1.9, True); n = len(top); a = np.arange(n) / n * TAU; ri = 1.62 * (1 + .04 * np.sin(a * 5 + 1) + .025 * np.sin(a * 11))
    P.blocos[0]["f"] = [q[~((np.abs(np.arctan2(np.sin(a[q[:, 0] % n] + math.pi / 2), np.cos(a[q[:, 0] % n] + math.pi / 2))) < .24) & (P.blocos[0]["v"][q[:, 0], 2] < 1.05))] for q in P.blocos[0]["f"]]
    port = np.abs(np.arctan2(np.sin(a + math.pi / 2), np.cos(a + math.pi / 2))) < .235
    dentro_ = np.stack([np.cos(a) * ri, np.sin(a) * ri], -1); m = 8; v = []
    v += [np.c_[top[:, :2], top[:, 2]], np.c_[top[:, :2] * .55 + dentro_ * .45, top[:, 2] + .04], np.c_[dentro_, top[:, 2] - .03]] + [np.c_[dentro_ * (1 - .015 * k), np.full(n, h - .05 - (h - .12) * k / m)] for k in range(1, m + 1)]
    f = _aneis(len(v), n)[:, ::-1]; f = f[~(port[f[:, 0] % n] & (np.concatenate(v)[f[:, 0], 2] < 1.02) & (f[:, 0] // n > 2))]
    P.add(Malha(np.concatenate(v), [f]), "#5f472f", (("casca"), ("mancha", (1.1, .24)), ("camada", [("#6f7f3a", .42, 1.1, .8)])), var=.03)
    tabuas(P, -1.6, 1.6, -1.6, 1.6, .02, .30, .07, TABUA, ponta=0); q = P.blocos; de = [b for b in q if b["v"][:, 2].max() < .13 and np.abs(b["v"]).max() < 1.75]
    for b in de: l = np.hypot(b["v"][:, 0], b["v"][:, 1]); k = np.minimum(1, 1.60 / np.maximum(l, 1e-6)); b["v"][:, :2] *= k[:, None]
    P.add(extr(disco(.78, 36, .03, 2), .10, .125, .01), VINHO[0], "tecido"); P.add(extr(disco(.62, 36, .03, 2), .125, .135, .004), OUROF[1], "tecido"); P.add(extr(disco(.52, 36, .03, 2), .135, .145, .004), VINHO[1], "tecido")
    m = P.marca(); cama(P, .82, 1.5, MADC, "#6f7f45", "#d8caa6", h=.3); P.move(T(-1.02, .35, .1) @ Rz(.22), m)
    m = P.marca(); mesa(P, .9, .62, MADC, .42); prato(P, -.2, .05, .42, .12, comida=True); caneca(P, .2, -.08, .42); vela(P, .05, .16, .42, .12); P.move(T(.95, -.15, .1) @ Rz(1.35), m)
    m = P.marca(); P.add(cil(.40, .12, 20, irr=.08), PEDRAQ, "pedra"); anel_pedra(P, .36, .08, 10, .15, .16, PEDRAQ); brasas(P, 0, 0, .14, .24, 16); chamas(P, 0, 0, .16, .20, .34, 9); P.move(T(.35, 1.05, .1), m)
    m = P.marca(); bau(P, .55, .38, MADC, FERRO, .26); P.move(T(.98, -.98, .1) @ Rz(-.75), m)
    tabuas(P, -.42, .42, -2.85, -1.5, .03, .24, .08, TABUAV, "madeira_velha", eixo="x");
    for s in (-1, 1): raiz_viva(P, [(s * .52, -1.95, 1.0), (s * .62, -2.2, .7), (s * .70, -2.75, .25), (s * 1.0, -3.3, .02)], .17, .04)
    for j in range(18): b = P.r.random() * TAU; musgo(P, [pol(b, r * P.r.uniform(1.0, 1.25), P.r.uniform(.25, .9))], .15, MUSGO)

for i, (n_, s) in enumerate((("fuste_alto", 61), ("fuste_alto_2", 34))):
    @peca(n_, "fuste_alto", "Tronco na altura das casas", N, semente=s)
    def _(P, i=i):
        """O mesmo tronco na altura do piso: ali ele se abre em galhos que continuam subindo, com folha nova nas pontas."""
        top = fuste(P, 1.62, -3.0, .95, [], 1.0, passos=14); miolo(P, top, .95, .40); pernadas(P, 1.62, .95, 5 - i, 1.55 + .1 * i, 1.45, ("#5d7d3c", "#6a8a3c", "#547a3e", "#7a9446"), 2)
        for j in range(20): a = P.r.random() * TAU; musgo(P, [pol(a, 1.72, P.r.uniform(.3, .9))], .13, MUSGO)

@peca("tronco_mae", "tronco_mae", "Salão da Árvore-Mãe", C, semente=97)
def _(P):
    """O pé da árvore mais velha, vazado: um salão redondo com fogo, mesa comprida, trono de raiz e a escada que sobe ao palácio. Usa-se em escala 1,5."""
    r = 2.95; h = 1.35; top, pes = tronco(P, r, h, 11, 1.55, True); n = len(top); a = np.arange(n) / n * TAU; ri = 2.38 * (1 + .025 * np.sin(a * 7 + 1) + .02 * np.sin(a * 13)); ab = np.abs(np.arctan2(np.sin(a + math.pi / 2), np.cos(a + math.pi / 2)))
    P.blocos[0]["f"] = [q[~((ab[q[:, 0] % n] < .20) & (P.blocos[0]["v"][q[:, 0], 2] < .95))] for q in P.blocos[0]["f"]]
    di = np.stack([np.cos(a) * ri, np.sin(a) * ri], -1); m = 8; v = [np.c_[top[:, :2], top[:, 2]], np.c_[top[:, :2] * .5 + di * .5, top[:, 2] + .05], np.c_[di, top[:, 2] - .03]] + [np.c_[di * (1 - .012 * k), np.full(n, h - .05 - (h - .12) * k / m)] for k in range(1, m + 1)]
    f = _aneis(len(v), n)[:, ::-1]; f = f[~((ab[f[:, 0] % n] < .20) & (np.concatenate(v)[f[:, 0], 2] < .92) & (f[:, 0] // n > 2))]; P.add(Malha(np.concatenate(v), [f]), "#5f472f", (("casca"), ("mancha", (1.1, .24)), ("camada", [("#6f7f3a", .42, 1.1, .8)])), var=.03)
    de = P.marca(); lajes(P, -2.4, 2.4, -2.4, 2.4, .03, .40, .06, ["#b7a88a", "#a6977a", "#c4b698"], "pedra", irr=.10, forma=lambda x, y: math.hypot(x, y) < 2.34)
    for b in P.blocos[de:]: l = np.hypot(b["v"][:, 0], b["v"][:, 1]); b["v"][:, :2] *= np.minimum(1, 2.36 / np.maximum(l, 1e-6))[:, None]
    for k in range(12): q = k / 12 * TAU; P.add(extr([(.62, 0), (1.0, -.13), (1.45, 0), (1.0, .13)], .09, .115, .008), OUROF if k % 2 else COBREV, "pintura", Rz(q))
    m = P.marca(); P.add(cil(.46, .12, 22, irr=.06), PEDRAQ, "pedra"); anel_pedra(P, .42, .08, 12, .15, .15, PEDRAQ); brasas(P, 0, 0, .14, .30, 22); chamas(P, 0, 0, .16, .26, .40, 12); P.move(T(0, 0, .08), m)
    m = P.marca()                                   # a escada que sobe encostada na parede
    for k in range(17): t = k / 16; P.add(extr([(1.72, -.13), (2.30, -.17), (2.30, .17), (1.72, .13)], 0, .06, .012), TABUA, "madeira", T(0, 0, .12 + 1.05 * t) @ Rz(.15 + t * 1.75))
    P.add(tubo([pol(.15 + t * 1.75, 1.74, .42 + 1.05 * t) for t in np.linspace(0, 1, 24)], .03, 6), CORDA, "tecido")
    P.add(cil(.62, .10, 26), CLARA, "madeira", T(-.95, 1.55, .08)); P.add(extr(disco(.50, 24), .18, .20, .01), VINHO[0], "tecido", T(-.95, 1.55, 0))      # o trono, num estrado
    for s in (-1, 1): raiz_viva(P, [(-.95 + s * .22, 1.42, .2), (-.95 + s * .30, 1.62, .55), (-.95 + s * .22, 1.80, .95), (-.95 + s * .55, 2.0, 1.15)], .075, .03, CLARA, 0, 7, 7, 0)
    P.add(caixa(.42, .40, .22, .03), CLARA, "madeira", T(-.95, 1.58, .2)); P.add(caixa(.36, .32, .06, .02), VINHO[1], "tecido", T(-.95, 1.56, .42)); P.add(caixa(.44, .10, .62, .03), CLARA, "madeira", T(-.95, 1.80, .2)); P.add(bola(.06).t(T(-.95, 1.80, .86)), OURO, "ouro")
    m = P.marca(); mesa(P, 1.7, .46, MADC, .32); [prato(P, x, s * .10, .32, .085, comida=True) for x in (-.6, -.2, .2, .6) for s in (-1, 1)]; [vela(P, x, 0, .32, .10, .03) for x in (-.4, .4)]; [P.add(caixa(1.5, .17, .17, .02), MAD, "madeira", T(0, y, 0)) for y in (-.42, .42)]; P.move(T(-1.35, -.55, .08) @ Rz(1.25), m)
    m = P.marca(); [barril(P, .15, .32) for _ in range(1)]; P.move(T(1.75, -1.0, .08), m); m = P.marca(); caixote(P, .30, .24); P.move(T(1.45, -1.4, .08) @ Rz(.5), m); m = P.marca(); barril(P, .15, .32); P.move(T(1.95, -.65, .08), m)
    P.add(grade(-.26, .26, -2.6, -.75, 6, 24, lambda X, Y: .125 + .006 * np.sin(Y * 11)), VINHO[0], "tecido"); [P.add(cubo(s * .25 - .02, s * .25 + .02, -2.6, -.75, .125, .14), OURO, "ouro") for s in (-1, 1)]
    for s in (-1, 1): lanterna(P, s * .62, -3.35, .5, .13); raiz_viva(P, [(s * .50, -2.6, .9), (s * .60, -3.0, .6), (s * .75, -3.6, .2), (s * 1.2, -4.2, .02)], .17, .04)
    lajes(P, -.42, .42, -3.9, -2.75, 0, .38, .05, PEDRAQ, "pedra_musgo", irr=.16)
    for j in range(26): b = P.r.random() * TAU; musgo(P, [pol(b, r * P.r.uniform(1.02, 1.25), P.r.uniform(.2, .8))], .15, MUSGO)

for i, s in enumerate((5, 29)):
    @peca("galhada_%d" % (i + 1), "galhada", "Galhada de árvore antiga", N, medida=None, semente=s)
    def _(P, i=i):
        """Tronco alto com as pernadas que seguram a copa e as plataformas. Vive na camada de cima."""
        r = P.r; k = 6 + i; pes = [((j + r.uniform(-.25, .25)) / k * TAU, 1) for j in range(k)]
        top = fuste(P, 1.72, 0, 3.3, [], 1.0, passos=16); cen = np.array([0, 0, 3.3]); m = 8; n = len(top)
        P.add(Malha(np.concatenate([cen + (top - cen) * [1 - q ** 1.5, 1 - q ** 1.5, 0] + [0, 0, .75 * math.sin(q * math.pi / 2)] for q in np.linspace(0, .97, m)]), [_aneis(m, n)]), CASCA[0], (("casca"), ("camada", [("#6f7f3a", .30, 1.2, .8)])), var=.02)
        for a, _f in pes:
            R1 = r.uniform(4.6, 5.8); b = a + r.normal(0, .18); e = r.uniform(.42, .60); z = r.uniform(4.2, 5.2)
            c, w = raiz_viva(P, [pol(a, .5, 2.7), pol(a, 1.5, 3.5), pol(b, R1 * .55, z - .35), pol(b + r.normal(0, .14), R1, z)], e, .07, CASCA, 0, 10, 10, .6)
            for t, lado in ((.42, -1), (.58, 1), (.74, -1), (.86, 1)):
                p = c[int(t * (len(c) - 1))]; g = b + lado * r.uniform(.55, .95); L = R1 * r.uniform(.22, .38)
                d, _w = raiz_viva(P, [p, p + pol(g, L * .5, .18), p + pol(g + r.normal(0, .3), L, .34)], w[int(t * (len(c) - 1))] * .52, .035, CASCA, 0, 7, 7, .3)
                galho(P, d[len(d) // 2], d[len(d) // 2] + pol(g - lado * .8, L * .5, .2), .06, .02, CASCA); galho(P, d[-2], d[-2] + pol(g + lado * .5, L * .4, .15), .05, .02, CASCA)

for i, (L, s) in enumerate(((6.4, 3), (5.2, 8), (4.2, 21))):
    @peca("raiz_%d" % (i + 1), "raiz", "Raiz gigante", N, semente=s)
    def _(P, L=L, i=i):
        r = P.r; o = [(-L / 2, r.uniform(-.2, .2), .30)] + [(-L / 2 + L * t, (.55 - .1 * i) * math.sin(t * 7 + i * 2) * (1 - t * .3), .22 * (1 - t)) for t in (.22, .45, .68, .86)] + [(L / 2, r.uniform(-.5, .5), -.02)]
        c, e = raiz_viva(P, o, .52 - .06 * i, .05, CASCA, .30, 9, 12, .9)
        for t, s in ((.35, 1), (.55, -1), (.72, 1)):
            p = c[int(t * (len(c) - 1))]; q = e[int(t * (len(c) - 1))]; raiz_viva(P, [p, p + [.45, s * .45, -.05], p + [1.0, s * r.uniform(.7, 1.1), -.14]], q * .55, .03, CASCA, .3, 6, 8, .4)
        for t in (.2, .5, .75): p = c[int(t * (len(c) - 1))]; capim(P, 7, .12, .30, ["#6a7f3a", "#7c8c42"], .05); P.move(T(p[0], p[1] - .45, 0), len(P.blocos) - 7)

# ================================================================ copa: uma moita de folhas grandes. A copa de cada árvore é montada com várias
def moita(P, Rm, H, tons, n, folha=(.34, .235), dens=62, tipo="larga"):
    r = P.r; rm = Rm * .36; pts = espalha(r, Rm - rm * .95, rm * .92, 260)[:n]; d = np.hypot(pts[:, 0], pts[:, 1]) / (Rm - rm * .9)
    for i in np.argsort(-d):
        rr = rm * r.uniform(.84, 1.22) * (1.06 - .12 * d[i]); z = H * (.36 + .64 * (1 - d[i] ** 1.8)) - rr * .7 + r.uniform(-.06, .06); z = max(z, rr * .35)
        tufo(P, (pts[i, 0], pts[i, 1], z), rr, P.cores(tons, 1, .08)[0] * (1.10 - .22 * d[i]), folha, tipo, dens, .74, .62, falha=.06, solto=.12)
VERDES = [("#4f7038", "#5d7d3c", "#456535"), ("#5c8040", "#698b46", "#50723a"), ("#3f6a4a", "#4b7850", "#386044"), ("#6f8a40", "#7d964a", "#627c38"), ("#5a7a34", "#6a8a3c", "#4d6c32")]
for i, (Rm, H, n) in enumerate([(2.45, 1.7, 16), (2.2, 1.5, 14), (2.5, 1.65, 17), (2.05, 1.45, 13), (1.6, 1.15, 9)]):
    @peca("copa_%d" % (i + 1), "copa", "Moita de copa", N, medida=(Rm * 2, Rm * 2))
    def _(P, i=i, Rm=Rm, H=H, n=n): moita(P, Rm, H, VERDES[i], n)
for i, (Rm, H, n, t) in enumerate([(2.35, 1.6, 15, ("#c9b04a", "#b9a040", "#d8c25c", "#a8983e")), (1.9, 1.35, 12, ("#a9a345", "#bdb04c", "#94963e"))]):
    @peca("copa_mae_%d" % (i + 1), "copa_mae", "Moita da árvore mais velha", N, medida=(Rm * 2, Rm * 2))
    def _(P, i=i, Rm=Rm, H=H, n=n, t=t): moita(P, Rm, H, t, n)

# ================================================================ plataformas e caminhos do alto
def deque(P, Re, Ri, fiadas, s=0, irr=.06, corr=True, vaos=(), n0=7.2):
    """Piso de tábuas em volta do tronco: fiadas em anel, beirada roliça, corrimão de corda. z do piso = .24."""
    r = P.r; f = lambda a: 1 + irr * float(ruido(np.array([[math.cos(a) * 1.4 + s, math.sin(a) * 1.4, 0]]), s)[0])
    for k in range(fiadas):
        a0, a1 = Ri + (Re - Ri) * k / fiadas, Ri + (Re - Ri) * (k + 1) / fiadas; n = int(round(TAU * (a0 + a1) / 2 * n0 / 2.1))
        for j in range(n):
            a = (j + .5 * (k % 2)) / n * TAU; q = f(a); w = TAU * a1 * q / n * .95; w0 = TAU * max(a0, .05) * q / n * .95; e = r.uniform(-.05, .03) if k == fiadas - 1 else 0
            m = extr([(a0 * q + .01, -w0 / 2), (a1 * q - .02 + e, -w / 2), (a1 * q - .02 + e, w / 2), (a0 * q + .01, w0 / 2)], 0, .075 * r.uniform(.8, 1.2), .018)
            m.loc = np.stack([m.v[:, 0], m.v[:, 1], m.v[:, 2]], -1); P.add(m, TABUA, "madeira_velha" if r.random() < .5 else "madeira", T(0, 0, .165) @ Rz(a + r.normal(0, .006)), .12)
    A = np.linspace(0, TAU, 73); P.add(tubo([pol(a, Re * f(a) * .985, .17) for a in A], .085, 8, False), CASCAC, "casca")
    if Ri > .3: P.add(tubo([pol(a, Ri * f(a) + .06, .24) for a in A], .10, 8, False), CASCAC, "casca")
    kb = 9 if Ri > .3 else 5
    for k in range(kb): a = (k + .3) / kb * TAU; viga(P, pol(a, max(Ri - .25, .25), -1.5), pol(a, Re * .86, .10), .20, .20, CASCA, "casca")   # mãos francesas: só aparecem na vista inclinada
    if corr:
        n = int(TAU * Re / 1.05); p = [pol(j / n * TAU, Re * f(j / n * TAU) * .955, .20) for j in range(n)]; livre = lambda a: all(abs(math.atan2(math.sin(a - b), math.cos(a - b))) > w for b, w in vaos)
        for j in range(n):
            a = j / n * TAU
            if not livre(a): continue
            P.add(cil(.062, .62, 8, .02, irr=.15, s=j), CASCAC, "casca", T(*p[j]))
            b = (j + 1) % n
            if livre((j + 1) / n * TAU):
                for z, t in ((.56, .030), (.34, .022)): corda(P, [p[j] + [0, 0, z], (p[j] + p[b]) / 2 + [0, 0, z - .07], p[b] + [0, 0, z]], t)

@peca("deque_1", "deque", "Plataforma em volta do tronco", C, semente=4)
def _(P): deque(P, 4.3, 1.72, 3, 2, .13)
def deque_reto(P, Re, Ri, setores, s=0, irr=.12, a0=0, larg=.33):
    """Piso de tábuas retas: em setores (roda de carroça) ou, com setores=1, todas no mesmo rumo. Beirada torta, como a do galho que a segura."""
    r = P.r; f = lambda a: 1 + irr * float(ruido(np.array([[math.cos(a) * 1.4 + s, math.sin(a) * 1.4, 0]]), s)[0]); A = np.linspace(0, TAU, 97)
    for k in range(setores):
        b = a0 + (k + .5) / setores * TAU; mei = math.pi / setores; y = max(Ri * .9, 0) if setores > 1 else -Re * 1.2
        while y < Re * 1.2:                       # y anda para fora do centro, a tábua corre atravessada
            yc = y + larg / 2; xs = np.linspace(-Re * 1.3, Re * 1.3, 131); p = np.stack([xs, np.full(131, yc)], -1); d = np.hypot(p[:, 0], p[:, 1]); a = np.arctan2(p[:, 1], p[:, 0]) - math.pi / 2 + b
            ok = (d < np.array([Re * f(q) for q in a]) - .02) & (d > Ri + .04)
            if setores > 1: ok &= np.abs(xs) < yc * math.tan(mei) - .02
            corte = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
            for i, j in zip(corte[::2], corte[1::2]):
                x0, x1 = xs[i], xs[j - 1]
                if x1 - x0 < .25: continue
                q = [x0] + ([x0 + (x1 - x0) * r.uniform(.35, .65)] if x1 - x0 > 2.2 else []) + [x1]
                for u, v in zip(q[:-1], q[1:]): P.add(caixa(v - u - .03, larg * .93, .075, .018, 7, .008, r.integers(999)), TABUA, "madeira_velha" if r.random() < .5 else "madeira", Rz(b - math.pi / 2) @ T((u + v) / 2, yc, .165) @ Rz(r.normal(0, .006)), .13)
            y += larg
        if setores > 1: c = b + mei; viga(P, pol(c, Ri + .05, .22), pol(c, Re * f(c) * .97, .22), .17, .10, CASCA, "casca")
    P.add(tubo([pol(a, Re * f(a) * .985, .17) for a in A], .10, 8, False), CASCAC, "casca")
    if Ri > .3: P.add(tubo([pol(a, Ri + .06, .24) for a in A], .10, 8, False), CASCAC, "casca")
    kb = 9 if Ri > .3 else 5
    for k in range(kb): a = (k + .3) / kb * TAU; viga(P, pol(a, max(Ri - .25, .25), -1.5), pol(a, Re * .80, .10), .20, .20, CASCA, "casca")
    n = int(TAU * Re / 1.25); p = [pol(j / n * TAU, Re * f(j / n * TAU) * .955, .20) for j in range(n)]
    for j in range(n):
        P.add(cil(.062, .62, 8, .02, irr=.15, s=j), CASCAC, "casca", T(*p[j])); b = (j + 1) % n
        for z, t in ((.56, .030), (.34, .022)): corda(P, [p[j] + [0, 0, z], (p[j] + p[b]) / 2 + [0, 0, z - .07], p[b] + [0, 0, z]], t)

@peca("deque_2", "deque", "Plataforma em volta do tronco", C, semente=9)
def _(P):
    deque_reto(P, 4.1, 1.72, 6, 7, .16, .3)
    for a in (.7, 2.9, 4.6): musgo(P, [pol(a + d, 3.5 + e, .26) for d, e in ((0, 0), (.08, .2), (-.06, .3))], .14, MUSGO)
@peca("deque_menor_1", "deque_menor", "Plataforma de galho", C, semente=14)
def _(P): deque(P, 2.5, .0, 3, 5, .07)
@peca("deque_menor_2", "deque_menor", "Plataforma de galho", C, semente=17)
def _(P): deque_reto(P, 2.4, 0, 1, 12, .20, .5)
@peca("deque_menor_3", "deque_menor", "Plataforma de galho", C, semente=19)
def _(P):
    deque_reto(P, 2.45, 0, 1, 31, .16, 2.1)
    for a in (.7, 3.3): musgo(P, [pol(a + d, 2.0 + e, .26) for d, e in ((0, 0), (.12, .15), (-.10, .2))], .13, MUSGO)
@peca("terreiro", "terreiro", "Terreiro da copa", C, semente=33)
def _(P):
    """Plataforma grande e vazia no meio, com roda de estrela no piso: é a praça do alto."""
    deque(P, 4.6, 1.15, 4, 3, .05); P.add(cil(1.16, .20, 40, .02), CLARA[1], "madeira", T(0, 0, .03))
    for k in range(9): a = k / 9 * TAU; P.add(extr([(.12, 0), (.5, -.16), (1.05, 0), (.5, .16)], .22, .27, .015), OUROF if k % 2 else COBREV, "pintura", Rz(a))
    P.add(cil(.16, .3, 14), OURO, "ouro")

for i in range(2):
    @peca("passarela_%d" % (i + 1), "passarela", "Passarela de corda", C, quadro=(1.62, 2.0), semente=60 + i)
    def _(P, i=i):
        """Um trecho de 2 quadrados, para emendar em fila. Piso em .10, cordas em .62."""
        P.centra = False; r = P.r; n = 9
        for k in range(n):
            y = -1 + (k + .5) * 2 / n
            if i and k == 5: continue
            P.add(caixa(1.16 + r.uniform(-.06, .06), .185, .06, .015, 5, .015, r.integers(999)), TABUAV, "madeira_velha", T(r.normal(0, .012), y, .06) @ Rz(r.normal(0, .035)), .13)
        for s in (-1, 1):
            P.add(tubo(np.array([(s * .50, y, .055) for y in np.linspace(-1.02, 1.02, 9)]), .04, 6), CORDA, "tecido"); P.add(tubo(np.array([(s * (.72 + .02 * math.cos(y * math.pi)), y, .62 - .02 * math.cos(y * math.pi)) for y in np.linspace(-1.02, 1.02, 13)]), .045, 7), CORDA, (("tecido"), ("veio", (30, 3, .3))))
            for y in (-.75, -.25, .25, .75): P.add(tubo([(s * .55, y, .08), (s * .64, y + .02, .35), (s * .72, y, .62)], .018, 5), CORDA, "tecido")

@peca("passarela_viva", "passarela_viva", "Passarela de galho vivo", C, quadro=(1.9, 2.0), semente=71)
def _(P):
    """Ponte que cresceu: dois galhos trançados com piso de tábuas largas. Para os caminhos nobres."""
    P.centra = False; r = P.r
    for k in range(8): P.add(caixa(1.24, .22, .07, .02, 5, .01, k), CLARA, "madeira", T(0, -1 + (k + .5) * .25, .10) @ Rz(r.normal(0, .015)), .08)
    for s in (-1, 1):
        y = np.linspace(-1.04, 1.04, 25)
        for f in (0, math.pi): P.add(tubo(np.stack([s * (.78 + .07 * np.cos(y * math.pi * 2 + f)), y, .34 + .07 * np.sin(y * math.pi * 2 + f)], -1), .075, 8), CASCAC, "casca")
        for q in (-.7, .1, .6): musgo(P, [(s * .80, q, .44)], .07, MUSGO)

@peca("escada_viva", "escada_viva", "Escada em espiral no tronco", C, semente=55)
def _(P):
    """Sobe do chão ao piso da copa em volta do tronco. Raio de dentro 1,95; a chegada fica na frente (baixo)."""
    n = 30; r = P.r; a0 = -math.pi / 2 - TAU * .80
    for k in range(n):
        t = k / (n - 1); a = a0 + t * TAU * .80; z = .10 + 3.0 * t; w = .30
        P.add(extr([(1.80, -w * .42), (3.05 + r.uniform(-.05, .05), -w * .68), (3.05 + r.uniform(-.05, .05), w * .68), (1.80, w * .42)], 0, .09, .02), TABUA, "madeira", T(0, 0, z) @ Rz(a + r.normal(0, .012)), .12)
        viga(P, pol(a, 1.8, z - .55), pol(a, 2.85, z), .09, .09, CASCA, "casca")
        if k % 3 == 0: P.add(cil(.05, .62, 8), CASCAC, "casca", T(*pol(a, 2.95, z + .05)))
    P.add(tubo([pol(a0 + t * TAU * .80, 2.95, .72 + 3.0 * t) for t in np.linspace(0, 1, 60)], .035, 6), CORDA, "tecido"); P.add(tubo([pol(a0 + t * TAU * .80, 3.0, .10 + 3.0 * t) for t in np.linspace(0, 1, 60)], .07, 7), CASCAC, "casca")

@peca("elevador", "elevador", "Cesto de subir carga", C, semente=66)
def _(P):
    for k in range(20):
        a = k / 20 * TAU; P.add(tubo([pol(a, .62, .1), pol(a + .05, .72, .35), pol(a, .74, .62)], .035, 6), CASCAC, "madeira")
    for z, q in ((.2, .66), (.34, .72), (.48, .74), (.62, .75)): P.add(tubo([pol(a, q, z) for a in np.linspace(0, TAU, 33)], .04, 6, False), CORDA, "tecido")
    tabuas(P, -.6, .6, -.6, .6, .06, .24, .05, TABUA); b = [q for q in P.blocos if q["v"][:, 2].max() < .15 and len(q["f"]) > 1]
    for q in b: l = np.hypot(q["v"][:, 0], q["v"][:, 1]); q["v"][:, :2] *= np.minimum(1, .62 / np.maximum(l, 1e-6))[:, None]
    for k in range(4): a = (k + .5) / 4 * TAU; corda(P, [pol(a, .74, .62), pol(a, .4, 1.1), (0, 0, 1.5)], .026)
    P.add(revol([(.10, 1.46), (.14, 1.52), (.10, 1.58)], 14, tampa=False), FERRO, "ferro"); saco(P, -.2, .1, .1, .26); m = P.marca(); caixote(P, .42, .3); P.move(T(.2, -.15, .1) @ Rz(.4), m)

# ================================================================ telhados de folha e casca
def malha_folhona(curl=.30, nerv=.10, tipo="larga", nu=11, nv=7):
    """Folha caída usada como telha: 1 de comprimento em x, nervura funda, ponta que cai."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv)); w = (np.sin(math.pi * np.clip(u, .0, 1) ** .72) ** .72 * .5 + .10 * (1 - u) ** 2) * (1 if tipo == "larga" else .74)
    y = v * w; z = nerv * np.abs(v) ** 1.3 * (1 - u * .4) - curl * u ** 2.2 - .10 * np.abs(v) ** 3 * u; f = []
    for j in range(nv - 1):
        for i in range(nu - 1): a = j * nu + i; f.append((a, a + 1, a + nu + 1, a + nu))
    m = Malha(np.stack([u, y, z], -1).reshape(-1, 3), [np.array(f)]); vv = np.abs(v).ravel(); uu = u.ravel()
    side = np.abs(np.sin((uu * 1.0 + vv * .35) * math.pi * 5)); m.tom = (.80 + .30 * uu - .10 * vv) * (1 + .22 * (vv < .12)) * (1 - .13 * (side < .28) * (vv > .1)); return m
_FOL = malha_folhona()
def teto_folhas(P, Rx, z0, z1, tons, Ry=None, aneis=5, comp=1.05, larg=.66, x=0, y=0, prof=1.5, giro=0, dens=1.0, ponta=True, espiral=.0, bico=True):
    """Telhado redondo ou oval de folhas em escama, da beirada para o alto. prof: quanto o perfil é bojudo."""
    r = P.r; Ry = Ry or Rx; de = P.marca(); h = z1 - z0; alt = lambda q: z1 - h * np.clip(q, 0, 1.3) ** prof
    q = np.linspace(1.0, 0, 9); P.add(Malha(np.concatenate([np.stack([np.cos(a := np.arange(28) / 28 * TAU) * k * Rx * .93, np.sin(a) * k * Ry * .93, np.full(28, float(alt(k)) - .10)], -1) for k in q]), [_aneis(9, 28)]), "#4b3524", "madeira")
    for j in range(aneis):
        t = j / aneis; q = 1 - t * .93; Rm = (Rx + Ry) / 2 * q; n = max(5, int(round(TAU * Rm / (larg * .62) * dens))); c = comp * (.62 + .38 * q); M = []; K = []
        for i in range(n):
            a = (i + .5 * (j % 2) + r.uniform(-.12, .12)) / n * TAU + j * espiral; q1 = q + r.uniform(-.02, .04); d = uni(np.array([math.cos(a) * Rx, math.sin(a) * Ry, 0])); Rl = math.hypot(Rx * math.cos(a), Ry * math.sin(a))
            p1 = np.array([math.cos(a) * Rx * q1, math.sin(a) * Ry * q1, float(alt(q1))]); q0 = max(q1 - c * .92 / Rl, .0); p0 = np.array([math.cos(a) * Rx * q0, math.sin(a) * Ry * q0, float(alt(q0)) + .02])
            X = uni(p1 - p0); X = uni(X + np.array([-math.sin(a), math.cos(a), 0]) * r.normal(0, .10)); Y = uni(np.cross([0, 0, 1], X)); Z = np.cross(X, Y); L = c * r.uniform(.92, 1.12); w = larg * (.60 + .40 * q) * r.uniform(.92, 1.12); g = r.normal(0, .10); Y, Z = Y * math.cos(g) + Z * math.sin(g), Z * math.cos(g) - Y * math.sin(g)
            M.append(base(p1 - X * L * .92 + Z * (.05 + .012 * (i % 3)), X * L, Y * w * 1.25, Z * .62)); K.append(.86 + .22 * t)
        P.inst(_FOL, M, P.cores(list(tons), n, .10) * np.array(K)[:, None], (("folha"), ("ao", 1.0), ("fundo", .12), ("relevo", .0)), tinta=_FOL.tom, reflexo=.16)
    if bico:
        s = np.linspace(0, 1, 26); P.add(tubo(np.stack([.10 * np.sin(s * 9) * (1 - s), .10 * np.cos(s * 9) * (1 - s), z1 - .15 + s * .5], -1), .07 * (1 - s) + .02, 7), CASCAC[0], "madeira"); P.add(bola(.07).t(T(0, 0, z1 + .38)), OURO, "ouro")
    P.move(T(x, y, 0) @ Rz(giro), de)

def parede_viva(P, Rx, h, Ry=None, z0=0, porta=True, x=0, y=0, janelas=5, cor="#cdb48a", giro=0):
    """Corpo redondo de barro e esteios, com porta em arco e janelas acesas. Quase só a vista inclinada vê."""
    Ry = Ry or Rx; m = P.marca(); P.add(revol([(1, z0), (1.02, z0 + .12), (.97, z0 + h)], 32, tampa=False).func(lambda v: v * [Rx, Ry, 1]), cor, "terra")
    for k in range(12): a = (k + .5) / 12 * TAU; viga(P, (math.cos(a) * Rx * 1.01, math.sin(a) * Ry * 1.01, z0), (math.cos(a) * Rx * .99, math.sin(a) * Ry * .99, z0 + h), .10, .10, CASCA, "casca")
    for k in range(janelas):
        a = -math.pi / 2 + (k + 1) / (janelas + 1) * TAU; M = T(math.cos(a) * Rx, math.sin(a) * Ry, z0 + h * .56) @ Rz(a + math.pi / 2) @ Rx_(math.pi / 2)
        P.add(cil(.20, .07, 14), CASCAC, "madeira", M); P.add(cil(.145, .10, 14), LUZQ, "luz", M, brilho=.75)
    if porta:
        M = T(0, -Ry, z0) @ Rx_(math.pi / 2); arco = lambda w, h: [(-w, 0), (w, 0), (w, h * .6)] + [(w * math.cos(t), h * .6 + h * .4 * math.sin(t)) for t in np.linspace(.2, math.pi - .2, 7)] + [(-w, h * .6)]
        P.add(extr(arco(.36, .98), -.05, .10, .02), CASCAC, "madeira", M); P.add(extr(arco(.27, .86), -.05, .14, .02), "#7a4a2a", "madeira", M); P.add(bola(.03).t(T(.15, .42, .15)), OURO, "ouro", M)
    P.move(T(x, y, 0) @ Rz(giro), m)
Rx_ = Rx

def alpendre_folha(P, y, w=.9, z=1.15, tons=AMBAR, n=5):
    """Folhas grandes que fazem o toldo da porta, viradas para a frente."""
    M = []
    for i in range(n): a = -math.pi / 2 + (i - (n - 1) / 2) * .36; X = uni([math.cos(a), math.sin(a), -.32]); Y = uni(np.cross([0, 0, 1], X)); M.append(base((0 + .12 * (i - (n - 1) / 2), y + .25, z + .03 * (i % 2)), X * w * 1.15, Y * w * .62, np.cross(X, Y) * .6))
    P.inst(_FOL, M, P.cores(list(tons), n, .08), (("folha"), ("ao", 1.0), ("fundo", .1)), tinta=_FOL.tom)
    for s in (-1, 1): viga(P, (s * .42, y - .28, 0), (s * .42, y - .28, z - .10), .07, .07, CASCAC, "casca")

@peca("casa_folha_1", "casa_folha", "Casa de folhas", C, medida=None, semente=101)
def _(P):
    parede_viva(P, 1.35, .95); teto_folhas(P, 1.72, .82, 2.15, AMBAR, aneis=5, espiral=.12); alpendre_folha(P, -1.50, .95, 1.0, FERRUGEM); lanterna(P, .62, -1.86, .62, .10); cede(P, .06, .06)
@peca("casa_folha_2", "casa_folha", "Casa de folhas geminada", C, semente=117)
def _(P):
    parede_viva(P, 1.2, .95, x=-.62, y=.12); parede_viva(P, .95, .85, x=.95, y=-.12, porta=False, janelas=4)
    teto_folhas(P, 1.22, .74, 1.75, FERRUGEM, aneis=4, x=1.0, y=-.12, comp=.92, larg=.58); teto_folhas(P, 1.55, .82, 2.25, FERRUGEM[:3] + AMBAR[3:4], aneis=5, x=-.62, y=.15, espiral=-.1); alpendre_folha(P, -1.30, .8, .95, AMBAR, 4); P.move(T(-.62, 0, 0), len(P.blocos) - 3); chamine(P, 1.15, .62, .9, 1.75, .34, .34); cede(P, .06, .06)
@peca("casa_folha_3", "casa_folha", "Casa comprida de folhas", C, semente=131)
def _(P):
    parede_viva(P, 1.85, 1.0, 1.12); teto_folhas(P, 2.25, .85, 2.05, ["#b88a3e", "#a5762f", "#c79b4c", "#946a2e"], Ry=1.5, aneis=5, prof=1.7); alpendre_folha(P, -1.30, .9, 1.0, AMBAR); chamine(P, -1.1, .35, 1.2, 2.2, .36, .36); lanterna(P, .7, -1.62, .62, .10); cede(P, .08, .07)
@peca("casa_folha_4", "casa_folha", "Casa de folhas vinho", C, semente=149)
def _(P):
    parede_viva(P, 1.30, .95); teto_folhas(P, 1.66, .82, 2.35, VINHO, aneis=5, prof=1.25, espiral=.2); alpendre_folha(P, -1.46, .9, 1.0, AMBAR); cede(P, .06, .05)

def teto_casca(P, R, z0, z1, tons=CASCAT, x=0, y=0):
    """Escamas de casca com musgo por cima: o telhado de quem tem pouco."""
    m = P.marca(); cone_telhas(P, R, z0, z1, .42, .40, "ardosia", tons, (("madeira_velha"), ("camada", [("#6f7f3a", .42, 1.1, .8)])), falta=.05, jit=.10); [musgo(P, [pol(P.r.random() * TAU, R * q, z1 - (z1 - z0) * q + .06)], .15, MUSGO, 2) for q in (.35, .5, .6, .75, .8, .9)]; P.move(T(x, y, 0), m)

@peca("casa_casca_1", "casa_casca", "Casa de casca", C, semente=163)
def _(P):
    parede_viva(P, 1.12, .85, cor="#a3906c", janelas=3); teto_casca(P, 1.50, .74, 1.85); viga(P, (-.5, -1.62, .78), (.5, -1.62, .80), .10, .08, CASCA, "casca"); tabuas(P, -.45, .45, -1.75, -1.15, .80, .20, .05, TABUAV, "madeira_velha", eixo="y"); chamine(P, .5, .5, 1.0, 1.75, .30, .30); cede(P, .10, .09)
@peca("casa_casca_2", "casa_casca", "Barraco de casca", C, semente=171)
def _(P):
    parede_viva(P, .98, .8, cor="#93835f", janelas=2, x=-.3); teto_casca(P, 1.3, .70, 1.6, x=-.3)
    telhas(P, (.55, -1.05, .62), (1, 0, 0), (0, .98, .22), [(0, 0), (1.15, 0), (1.15, 1.9), (0, 1.9)], .36, .42, "chata", TABUAV, "madeira_velha", jit=.10, falta=.05); P.add(cubo(.65, 1.6, -.85, .75, 0, .62), "#7d6a4c", "madeira_velha"); cede(P, .12, .10)
    m = P.marca(); barril(P, .22, .42); P.move(T(1.2, -1.32, 0), m)

for i, (Lx, Ly, t) in enumerate(((1.15, 1.6, ["#a8895a", "#96784b", "#b89a6a"]), (1.0, 1.35, ["#8f8a68", "#7f7a58", "#a09a78"]))):
    @peca("casulo_%d" % (i + 1), "casulo", "Casulo pendurado", C, semente=180 + i * 7)
    def _(P, Lx=Lx, Ly=Ly, t=t):
        """Casa trançada de vime que pende de um galho: faixas que se cruzam, porta redonda na frente."""
        H = 1.75; P.add(bola(Lx * .93, Ly * .93, H * .48, 3, .03).t(T(0, 0, H * .5)), "#5a4430", "madeira")
        for s in (-1, 1):
            for k in range(26):
                u = np.linspace(.05, .97, 30); a = k / 26 * TAU + s * u * 1.9; fi = u * math.pi; q = np.sin(fi) ** .8; P.add(varre(np.stack([np.cos(a) * q * Lx, np.sin(a) * q * Ly, H * .5 - np.cos(fi) * H * .5 + .02 * s], -1), ret(.15, .035, .01), cima=(0, 0, 1)), t, "palha", var=.13)
        P.add(revol([(.30, 0), (.38, .05), (.30, .10)], 20, tampa=False), CASCAC, "casca", T(0, -Ly * .84, H * .56) @ Rx_(G(62))); P.add(cil(.29, .04, 18), LUZQ, "luz", T(0, -Ly * .84, H * .56) @ Rx_(G(62)), brilho=.6)
        for a in range(6): b = a / 6 * TAU; corda(P, [pol(b, .5, H * .93), pol(b + .3, .2, H + .12), (0, 0, H + .28)], .03)
        P.add(tubo([(0, 0, H + .1), (.03, 0, H + .6)], .05, 7), CORDA, "tecido"); P.add(revol([(.14, H + .16), (.18, H + .22), (.14, H + .28)], 14, tampa=False), CORDA, "tecido")

def petalas(P, R, z0, z1, tons, n=9, andares=2, x=0, y=0, larg=.95):
    """Telhado em flor: poucas folhas enormes, douradas ou de cobre, com ponta virada para cima."""
    m0 = P.marca(); g = malha_folhona(-.10, .22, "fina", 13, 9)
    P.add(revol([(R * .80, z0 - .05), (R * .55, z0 + (z1 - z0) * .45), (.05, z1 - .1)], 28), "#4b3524", "madeira")
    for k in range(andares):
        M = []; q = 1 - k * .36
        for i in range(n):
            a = (i + .5 * (k % 2)) / n * TAU; za = z0 + (z1 - z0) * (.80 * k / andares + .55); p0 = pol(a, .06, z0 + (z1 - z0) * (.72 + .20 * k)); p1 = pol(a, R * q, z0 + (z1 - z0) * .42 * k); X = uni(p1 - p0); Y = uni(np.cross([0, 0, 1], X)); L = np.linalg.norm(p1 - p0) * 1.06
            M.append(base(p0, X * L, Y * R * larg * q * TAU / n * 1.45, np.cross(X, Y) * R * .55))
        P.inst(g, M, P.cores(list(tons), n, .06) * (1 + .10 * k), (("metal"), ("refl", .5), ("mancha", (1.4, .16))), tinta=.86 + (g.tom - .9) * .7, reflexo=.45)
        for i, W in enumerate(M): c = [W[:3, 3] + W[:3, 0] * u + W[:3, 2] * (.02 - .0 + .10 * u ** 2.2 + .03) for u in np.linspace(.05, .98, 9)]; P.add(tubo(c, np.linspace(.05, .02, 9), 6), OURO, "ouro")
    P.add(revol([(.16, z1 - .15), (.20, z1), (.07, z1 + .12), (.09, z1 + .2), (.02, z1 + .55)], 14), OURO, "ouro"); P.move(T(x, y, 0), m0)

@peca("casa_rica_1", "casa_rica", "Morada nobre da copa", C, semente=201)
def _(P):
    parede_viva(P, 1.45, 1.05, x=0, y=.15, cor="#e0d6bd"); petalas(P, 1.95, .95, 2.5, COBREV, 9, 2, 0, .15)
    for s in (-1, 1): parede_viva(P, .62, 1.0, x=s * 1.62, y=-.55, porta=False, janelas=3, cor="#e0d6bd"); petalas(P, .92, .98, 2.05, OUROF, 7, 1, s * 1.62, -.55, 1.0)
    alpendre_folha(P, -1.35, .95, 1.05, OUROF); lanterna(P, .6, -1.85, .62, .10); lanterna(P, -.6, -1.85, .62, .10)
@peca("casa_rica_2", "casa_rica", "Solar da copa", C, semente=219)
def _(P):
    parede_viva(P, 1.75, 1.05, 1.2, y=.1, cor="#e0d6bd"); petalas(P, 1.6, .95, 2.35, OUROF, 9, 2, -.62, .1); petalas(P, 1.25, .95, 2.0, COBREV, 8, 2, 1.15, .1); alpendre_folha(P, -1.25, .95, 1.05, COBREV); lanterna(P, -1.2, -1.55, .62, .10); P.add(cil(.5, .18, 20), CLARA, "madeira", T(1.5, -1.45, 0)); flores(P, .3, 14, ["#d8574a", "#e8d9b0", "#8a5fa8"]); P.move(T(1.5, -1.45, .2), len(P.blocos) - 1)

for i, s in enumerate((233, 241)):
    @peca("casa_raiz_%d" % (i + 1), "casa_raiz", "Toca entre raízes", C, semente=s)
    def _(P, i=i):
        """Casa enterrada: monte de musgo com chaminé, duas raízes abraçando a porta redonda e luz lá dentro."""
        r = P.r; Rx1, Ry1, H = (1.75, 1.5, 1.05) if i == 0 else (1.5, 1.65, .95); m = bola(Rx1, Ry1, H, 7 + i, .10, 4, 1.8); m.v[:, 2] = np.maximum(m.v[:, 2], -.05); f = np.clip((-m.v[:, 1] - Ry1 * .66) / .2, 0, 1); m.v[:, 1] = np.where(m.v[:, 1] < -Ry1 * .72, -Ry1 * .72 + (m.v[:, 1] + Ry1 * .72) * .12, m.v[:, 1]); P.add(m, "#5f6f36", (("terra"), ("camada", [("#7f8d43", .5, 1.3, .8), ("#6b5636", .16, 1.6, .6)])))
        for k in range(150): a = r.random() * TAU; q = math.sqrt(r.random()) * .92; p = np.array([math.cos(a) * Rx1 * q, math.sin(a) * Ry1 * q]); z = H * math.sqrt(max(0, 1 - q * q)); musgo(P, [(p[0], max(p[1], -Ry1 * .66), z * .97)], .13, MUSGO)
        for s in (-1, 1): raiz_viva(P, [(s * .15, .25, H + .10), (s * .55, -.55, H * .92), (s * .82, -1.05, .55), (s * 1.10, -1.75, .10), (s * 1.75, -2.15, .0)], .23, .04)
        raiz_viva(P, [(.2, .2, H + .05), (-.5, .9, H * .8), (-1.3, 1.25, .25), (-1.9, 1.6, 0)], .19, .04); y = -Ry1 * .74
        P.add(cil(.50, .16, 24), CASCAC, "madeira", T(0, y, .46) @ Rx_(math.pi / 2 - .22)); P.add(cil(.40, .22, 24), "#a5542f" if i == 0 else "#4f7f78", "pintura", T(0, y, .46) @ Rx_(math.pi / 2 - .22)); P.add(bola(.04).t(T(.2, y - .24, .5)), OURO, "ouro")
        for s in (-1, 1): P.add(cil(.17, .20, 14), LUZQ, "luz", T(s * .86, y + .12, .50) @ Rx_(math.pi / 2 - .3), brilho=.8)
        chamine(P, .55, .55, .7, 1.45, .40, .40); lajes(P, -.42, .42, y - 1.0, y - .22, 0, .38, .06, PEDRAQ, irr=.16); m = P.marca(); flores(P, .35, 12, ["#e7c04c", "#e8d9b0"]); P.move(T(-1.0, -1.35, .02), m)

# ================================================================ o palácio, o templo, a roda e o mercado
def salao(P, R, h, k, cor="#e4dac2", z0=.1):
    """Corpo do palácio: parede clara de muitas janelas sobre um estrado de madeira clara."""
    P.add(extr(disco(R + .55, 56, .02, 2), 0, .12, .03), CLARA[1], "madeira"); parede_viva(P, R, h, z0=z0, janelas=k, cor=cor)
def losangos(P, r0, r1, n, tons=(OUROF, COBREV)):
    for k in range(n): a = (k + .5) / n * TAU; m = (r0 + r1) / 2; P.add(extr([(r0, 0), (m, -.17), (r1, 0), (m, .17)], 0, .045, .012), tons[k % 2], "pintura", Rz(a))

@peca("flor_mae_1", "flor_mae", "Salão da rosa dourada", C, semente=300)
def _(P):
    """Três andares de pétala dourada, o de cima em cobre."""
    salao(P, 2.6, 1.6, 9); petalas(P, 3.55, 1.7, 3.4, OUROF, 13, 1, larg=.95); petalas(P, 2.4, 2.3, 4.0, ["#e2c063", "#d3a945", "#efd482"], 11, 1); petalas(P, 1.28, 2.95, 4.6, COBREV, 8, 1)
@peca("flor_mae_2", "flor_mae", "Salão da tulipa", C, semente=307)
def _(P):
    """Nove folhas largas de cobre verde em volta de um botão vinho que sobe alto; saiote de folha dourada na beirada."""
    salao(P, 2.35, 1.5, 8, "#dfe0cc"); petalas(P, 3.45, 1.45, 2.6, OUROF, 18, 1, larg=.80); petalas(P, 2.95, 1.9, 3.7, COBREV, 9, 1, larg=.98); petalas(P, 1.75, 2.7, 4.9, VINHO, 7, 1, larg=.95); petalas(P, .85, 3.8, 5.5, ["#e2c063", "#d3a945", "#efd482"], 5, 1)
@peca("flor_mae_3", "flor_mae", "Salão das flores irmãs", C, semente=313)
def _(P):
    """Duas flores de tamanho diferente com um corredor de folhas entre elas."""
    for x, y, R, h, k in ((-1.25, .15, 1.9, 1.6, 7), (1.75, -.25, 1.45, 1.3, 6)): m = P.marca(); salao(P, R, h, k); P.move(T(x, y, 0), m)
    teto_folhas(P, 1.5, 1.2, 1.75, FERRUGEM, Ry=.8, aneis=3, x=.55, y=0, bico=False); petalas(P, 2.6, 1.65, 3.3, VINHO, 11, 1, -1.25, .15); petalas(P, 1.6, 2.3, 4.2, ["#e2c063", "#d3a945", "#efd482"], 8, 1, -1.25, .15); petalas(P, 2.0, 1.35, 2.8, OUROF, 9, 1, 1.75, -.25); petalas(P, 1.15, 1.95, 3.5, COBREV, 7, 1, 1.75, -.25)
@peca("flor_mae_4", "flor_mae", "Salão da coroa aberta", C, semente=331)
def _(P):
    """Um anel de pétalas em volta de um pátio com água acesa e uma árvore nova de folha dourada."""
    r = P.r; P.add(extr(disco(3.2, 56, .02, 2), 0, .12, .03), CLARA[1], "madeira"); P.add(cil(1.15, .20, 40), "#4fb5a4", "luz", brilho=.26); anel_pedra(P, 1.28, .1, 18, .26, .22, CLARA[:2] + ["#c6c1ae"]); parede_viva(P, 2.75, 1.35, z0=.1, janelas=10, cor="#e4dac2"); g = malha_folhona(-.10, .22, "fina", 13, 9)
    P.add(revol([(1.62, 1.35), (2.0, 1.72), (2.75, 1.5), (3.0, 1.30)], 48, tampa=False), "#4b3524", "madeira"); P.add(revol([(1.62, .1), (1.60, 1.4)], 40, tampa=False), "#cdbd98", "terra")
    for q0, q1, z0, z1, n, t in ((1.70, 3.65, 1.72, 1.45, 17, OUROF), (1.62, 2.75, 1.95, 2.02, 13, COBREV)):
        M = []
        for i in range(n): a = (i + .5 * (n == 13)) / n * TAU; p0 = pol(a, q0, z0); p1 = pol(a, q1, z1); X = uni(p1 - p0); Y = uni(np.cross([0, 0, 1], X)); M.append(base(p0, X * (q1 - q0) * 1.05, Y * q1 * TAU / n * 1.2, np.cross(X, Y) * 1.6))
        P.inst(g, M, P.cores(list(t), n, .06), (("metal"), ("refl", .5), ("mancha", (1.4, .16))), tinta=.86 + (g.tom - .9) * .7, reflexo=.45)
        for W in M: P.add(tubo([W[:3, 3] + W[:3, 0] * u + W[:3, 2] * (.05 + .10 * u ** 2.2) for u in np.linspace(.05, .98, 9)], np.linspace(.05, .02, 9), 6), OURO, "ouro")
    P.add(tubo([pol(a, 1.64, 1.86) for a in np.linspace(0, TAU, 49)], .09, 8, False), OURO, "ouro"); raiz_viva(P, [(0, 0, .1), (.08, .05, .8), (-.05, .02, 1.5), (0, 0, 2.0)], .20, .06, CLARA, 0, 7, 8, 0)
    for i in range(7): a = i / 7 * TAU; q = .52 if i else 0; tufo(P, (math.cos(a) * q, math.sin(a) * q, 2.1 + (.3 if not i else 0) + r.normal(0, .06)), .46, P.cores(["#d8c25c", "#c9b04a", "#e0cf74"], 1, .06)[0], (.21, .14), "oval", 130, .7, .6, falha=.08)

for i, (R, z0, z1, h, t, n) in enumerate(((1.16, 1.45, 2.8, 1.4, COBREV, 8), (1.02, 1.75, 3.7, 1.7, VINHO, 6), (1.22, 1.25, 2.4, 1.2, OUROF, 9))):
    @peca("torre_flor_%d" % (i + 1), "torre_flor", "Torre em flor", C, semente=340 + i)
    def _(P, R=R, z0=z0, z1=z1, h=h, t=t, n=n, i=i):
        P.add(cil(.95, .10, 26), CLARA, "madeira"); parede_viva(P, .74, h, z0=.05, porta=False, janelas=4, cor="#e4dac2"); petalas(P, R, z0, z1, t, n, 1, larg=1.0)
        if i == 1: petalas(P, .60, z0 + .9, z1 + .55, OUROF, 5, 1)
for i in range(2):
    @peca("arco_vivo_%d" % (i + 1), "arco_vivo", "Arco de galho vivo", C, semente=346 + i)
    def _(P, i=i):
        """Galeria que cresceu entre as torres. Três quadrados e meio, ao longo de x."""
        for y, z, e in ((.18, .15, .15), (-.12, .3, .12), (.04, .5, .10)): raiz_viva(P, [(-1.7, y * .4, z), (-.75, y + .16 * (1 - 2 * i), z + .95), (.75, y - .10 * (1 - 2 * i), z + .95), (1.7, y * .4, z)], e, .10, CLARA, 0, 9, 9, .3)
        for x, s in ((-.8, .30), (.1, .36), (.9, .28)): tufo(P, (x, .05, 1.25), s, P.cores(["#c9b04a", "#8fa04a", "#b9a040"], 1, .08)[0], (.20, .14), "oval", 80, .65, .6, falha=.1)
        P.add(tubo([(0, -.05, 1.2), (0, -.18, .9)], .018, 5), CORDA, "tecido"); P.add(bola(.13, .13, .17).t(T(0, -.18, .78)), LUZQ, "luz", brilho=1.)

@peca("templo_mata", "templo_mata", "Templo das árvores curvas", C, semente=320)
def _(P):
    """Nove bétulas plantadas em roda e curvadas até quase se tocarem; no meio, a água que brilha."""
    r = P.r; n = 9; lajes(P, -3.1, 3.1, -3.1, 3.1, 0, .62, .08, ["#b9b4a0", "#a8a48f", "#c6c1ae"], "pedra_musgo", irr=.14, forma=lambda x, y: 1.25 < math.hypot(x, y) < 3.0); anel_pedra(P, 1.30, .02, 16, .34, .26, CLARA[:2] + ["#c6c1ae"]); P.add(cil(1.2, .12, 40), "#4fb5a4", "luz", brilho=.26)
    for k in range(3): P.add(revol([(.35 + k * .28, .125), (.38 + k * .28, .135), (.41 + k * .28, .125)], 36, tampa=False), "#a5ecd8", "luz", brilho=.45)
    for i in range(n):
        a = -math.pi / 2 + (i + .5) / n * TAU; c, e = raiz_viva(P, [pol(a, 2.75, 0), pol(a, 2.95, .9), pol(a + .06, 2.45, 1.9), pol(a + .18, 1.55, 2.45), pol(a + .34, .98, 2.5)], .23, .05, CLARA, 0, 9, 10, 0)
        for t in np.arange(.08, .9, .09): p = c[int(t * (len(c) - 1))]; q = e[int(t * (len(c) - 1))]; g = uni(c[int(t * (len(c) - 1)) + 1] - p); P.add(revol([(q * 1.01, -.02), (q * 1.05, 0), (q * 1.01, .02)], 12, tampa=False), "#4a443a", "liso", base(p, uni(np.cross(g, [0, .2, 1.])), uni(np.cross(g, np.cross(g, [0, .2, 1.])))))
        b = a + TAU / n; raiz_viva(P, [pol(a, 2.62, 1.55), pol((a + b) / 2, 2.55, 1.95), pol(b, 2.62, 1.55)], .07, .06, CLARA, 0, 7, 7, 0)
        for t, q in ((.46, .40), (.62, .46), (.78, .36)): p = c[int(t * (len(c) - 1))]; tufo(P, p + [*r.normal(0, .12, 2), .10], q, P.cores(["#cfc06a", "#b9b85e", "#dccd80"], 1)[0], (.21, .14), "oval", 120, .6, .6, falha=.1)
        for s in (-1, 1): galho(P, pol(a, 2.75, .12), pol(a + s * .16, 3.25, 0), .09, .03, CLARA)
    for s in (-1, 1): P.add(bloco(.34, .34, .5, 3 + s, .06, .2).t(T(s * .72, -3.05, 0)), "#c6c1ae", "pedra_musgo"); P.add(bola(.12).t(T(s * .72, -3.05, .62)), "#a8f0dc", "luz", brilho=1.)

@peca("roda_conselho", "roda_conselho", "Roda do conselho", R, semente=340)
def _(P):
    """O fogo da clareira, com bancos feitos de tronco rachado em volta: a praça da cidade começa aqui."""
    lajes(P, -1.7, 1.7, -1.7, 1.7, 0, .5, .06, PEDRAQ, "pedra_musgo", irr=.18, forma=lambda x, y: math.hypot(x, y) < 1.62); m = P.marca(); fogueira(P, PEDRAQ, MAD); P.move(T(0, 0, .05) @ E(1.35, 1.35, 1.3), m)
    for k in range(7):
        a = -math.pi / 2 + (k + .5) / 7 * TAU; m = P.marca(); A = np.linspace(-.34, .34, 9); P.add(varre([pol(t, 2.45, .20) for t in A], np.array([(-.24, 0), (.24, 0), (.20, .10), (-.20, .10)]) + [0, .1]), TABUA, "madeira"); P.add(tubo([pol(t, 2.5, .13) for t in A], .20, 9), CASCA, "casca"); [musgo(P, [pol(t, 2.72, .22)], .09, MUSGO) for t in (-.2, .15)]; P.move(Rz(a), m)

for i, (t1, t2) in enumerate(((AMBAR, "frutas"), (VINHO, "potes"), (COBREV, "panos"))):
    @peca("banca_folha_%d" % (i + 1), "banca_folha", "Banca do mercado das raízes", R, semente=350 + i * 9)
    def _(P, t1=t1, t2=t2, i=i):
        """Mesa de tronco com sombrinha de folhas inteiras; a mercadoria fica do lado da frente."""
        r = P.r; tabuas(P, -1.05, 1.05, -.92, -.18, .46, .25, .07, TABUA); [P.add(cil(.09, .46, 8), CASCA, "casca", T(x, y, 0)) for x in (-.9, .9) for y in (-.8, -.3)]
        if t2 == "frutas": [fruta(P, x, x + .5, -.86, -.5, .56, c, .075) for x, c in ((-.98, "#c8453a"), (-.42, "#d9a03a"), (.12, "#8f9c3f"), (.55, "#7d3f6a"))]
        elif t2 == "potes": [P.add(revol([(.07, 0), (.13, .08), (.12, .18), (.06, .24), (.08, .28)], 14), c, "pintura", T(x, y, .53)) for x, y, c in ((-.8, -.7, "#a5542f"), (-.5, -.6, "#4f7f78"), (-.2, -.75, "#c79a45"), (.15, -.65, "#7a3341"), (.5, -.75, "#a5683a"), (.82, -.62, "#5b6f8a"))]
        else: [P.add(tubo([(x, -.85, .58), (x, -.45, .60)], .10, 10), c, "tecido") for x, c in ((-.85, "#8a3f4a"), (-.62, "#c79a45"), (-.38, "#4f7f78"), (-.12, "#d8caa6"), (.15, "#5b6f8a"), (.42, "#a5542f"), (.7, "#6f7f45"))]
        P.add(cil(.07, 1.35, 8), CASCAC, "casca", T(0, .35, 0)); teto_folhas(P, 1.12, 1.05, 1.5, t1, Ry=.92, aneis=2, comp=1.15, larg=.82, y=.32, prof=1.6, dens=.92); saco(P, -.75, .55, 0, .24); m = P.marca(); caixote(P, .42, .3); P.move(T(.95, .5, 0) @ Rz(.3), m)

@peca("lanterna_semente", "lanterna_semente", "Lanternas de semente", R, semente=371)
def _(P):
    """Cacho de sementes ocas com vaga-lumes dentro. Pende dos galhos e marca o caminho."""
    for x, y, z, s in ((0, .05, .75, .17), (.22, -.10, .55, .13), (-.20, -.08, .62, .14)):
        P.add(bola(s, s, s * 1.35, 3, .04).t(T(x, y, z)), LUZQ, "luz", brilho=1.); [P.add(tubo([(x + math.cos(a) * s * q, y + math.sin(a) * s * q, z + h) for q, h in ((.3, s * 1.32), (1.02, 0), (.3, -s * 1.3))], .018, 5), CASCA, "madeira") for a in np.arange(5) / 5 * TAU]; P.add(tubo([(x, y, z + s * 1.3), (x * .4, y * .4 + .05, 1.15), (0, .1, 1.3)], .018, 5), CASCA, "madeira")
    for a in (.4, 2.2, 3.9): M = base((0, .1, 1.28), uni([math.cos(a), math.sin(a), -.15]) * .34, uni([-math.sin(a), math.cos(a), 0]) * .22, np.array([0, 0, .3])); P.inst(_FOL, [M], P.cores(["#7f8f3f"], 1), "folha", tinta=_FOL.tom)

for i, (Rf, t) in enumerate(((1.0, ["#5d7f3a", "#6d8f42", "#4f7034"]), (.78, ["#7d9440", "#8fa04a", "#6a8238"]))):
    @peca("samambaia_%d" % (i + 1), "samambaia", "Samambaia", N, semente=380 + i * 5)
    def _(P, Rf=Rf, t=t, i=i):
        r = P.r; n = 11 - i * 2
        for k in range(n):
            a = (k + r.uniform(-.2, .2)) / n * TAU; L = Rf * r.uniform(.85, 1.1); s = np.linspace(.04, 1, 15); c = np.stack([np.cos(a) * s * L, np.sin(a) * s * L, .08 + 1.5 * Rf * .5 * (s - s ** 2 * .95)], -1); P.add(tubo(c, np.linspace(.025, .008, 15), 5), "#5a6a30", "folha"); lado = np.array([-math.sin(a), math.cos(a), 0]); g = uni(np.gradient(c, axis=0)); pos, di, ll = [], [], []
            for j in range(2, 15):
                for z in (-1, 1): pos.append(c[j]); di.append(lado * z + g[j] * .45 + [0, 0, -.12]); ll.append(L * .36 * math.sin(math.pi * min(1, s[j] * .9 + .08)) ** .8 + .03)
            ll = np.array(ll); poe_folhas(P, np.array(pos), np.array(di), np.array([[0, 0, 1.]] * len(pos)), ll, ll * .42, P.cores(t, 1, .1)[0][None] * (.80 + .3 * np.repeat(s[2:], 2))[:, None], "ponta", .4)

for i, t in enumerate((AMBAR + ["#8f9a44"], FERRUGEM + ["#a9984a"])):
    @peca("folhas_caidas_%d" % (i + 1), "folhas_caidas", "Folhas caídas", N, chato=True, semente=390 + i)
    def _(P, t=t):
        r = P.r; M = []
        for p in espalha(r, 1.45, .20, 260): a = r.random() * TAU; s = r.uniform(.20, .38) * (1.1 - .35 * np.hypot(*p) / 1.5); M.append(base((p[0], p[1], .012 + .01 * r.random()), pol(a, s), pol(a + math.pi / 2, s * .72), np.array([0, 0, .10])))
        P.inst(_FOL, M, P.cores(t, len(M), .14), "folha", tinta=_FOL.tom)

if __name__ == "__main__": roda("cidade_floresta")
