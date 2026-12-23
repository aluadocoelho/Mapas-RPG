# Receitas do cenário D&D: acolhedor e gasto. Palha grossa, telha de barro com musgo, madeira escura, pedra quente.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formas import *
from objetos import *

BARRO = ["#ad5f38", "#9c5231", "#b86d42", "#8f4a2d", "#bd7c4b", "#86503a"]
PALHA = ["#c79c55", "#b78a48", "#d4ae68", "#a67a3e"]
VERDE = ["#6f8238", "#5f7534", "#7f8f3f", "#55692f"]
FLORES = [["#d8574a", "#e8d9b0"], ["#e7c04c", "#8a5fa8"]]

# ================================================================ natureza
def carvalho(P, R, H, tons, **k): copa(P, R, H, tons, tipo="lobada", folha=(.20, .145), **k)

@peca("carvalho_1", "carvalho", "Carvalho", "natureza", medida=(3.2, 3.2))
def _(P): carvalho(P, 1.6, 2.4, VERDE)
@peca("carvalho_2", "carvalho", "Carvalho", "natureza", medida=(2.7, 2.7))
def _(P): carvalho(P, 1.35, 2.1, ["#7d8a3a", "#8c9444", "#6d7c34"], rt=(.36, .52))
@peca("carvalho_3", "carvalho", "Carvalho", "natureza", medida=(3.4, 3.4))
def _(P): carvalho(P, 1.7, 2.6, ["#56703a", "#4b6433", "#64803e"], rt=(.42, .62), ry=1.55)
@peca("carvalho_4", "carvalho", "Carvalho", "natureza", medida=(3.0, 3.0))
def _(P): carvalho(P, 1.5, 2.3, ["#8e8a3c", "#7c7f38", "#a08c40", "#6d7834"], furo=.10)

for i, (R, H, t) in enumerate([(1.2, 2.6, ["#5b7a42", "#517040"]), (1.05, 2.2, ["#66823f", "#5b763c"]), (.92, 1.9, ["#4f7049", "#587b50"])]):
    @peca("pinheiro_%d" % (i + 1), "pinheiro", "Pinheiro", "natureza", medida=(R * 2, R * 2))
    def _(P, R=R, H=H, t=t): conifera(P, R, H, t, 6 if R > 1 else 5)

for i, c in enumerate((["#7d6850", "#6d5a46"], ["#8a7c68", "#786a58"])):
    @peca("arvore_seca_%d" % (i + 1), "arvore_seca", "Árvore seca", "natureza", medida=(2.4, 2.4), semente=31 + i * 9)
    def _(P, c=c): seca(P, 1.2, 1.7, c)

@peca("arbusto_1", "arbusto", "Arbusto", "natureza", medida=(1.3, 1.3))
def _(P): copa(P, .65, .62, VERDE, rt=(.22, .32), folha=(.15, .10), dens=230, raiz=False)
@peca("arbusto_2", "arbusto", "Arbusto", "natureza", medida=(1.1, 1.1))
def _(P):
    copa(P, .55, .55, ["#5d7a42", "#6c8848"], rt=(.20, .28), folha=(.14, .10), dens=240, raiz=False)
    a, _b = P.limites()
    for q in espalha(P.r, .40, .13, 60): P.add(bola(.036, sub=2).t(T(q[0], q[1], .60 - .5 * (q @ q))), ["#c8453a", "#b03530"], "pintura")
@peca("arbusto_3", "arbusto", "Arbusto", "natureza", medida=(.9, .9))
def _(P): copa(P, .45, .5, ["#8a8c42", "#777f3a"], nt=.8, rt=(.20, .27), folha=(.13, .08), dens=260, raiz=False, tipo="oval")

for i, (a, b) in enumerate(FLORES):
    @peca("flores_%d" % (i + 1), "flores", "Flores", "natureza", medida=(.9, .9))
    def _(P, a=a, b=b):
        capim(P, 60, .30, .30, ["#6a7f3a", "#5b7033", "#7c8c42"], .06, .6)
        flores(P, .36, 15, [a, b])

for i in range(2):
    @peca("junco_%d" % (i + 1), "junco", "Junco", "natureza", medida=(.9, .9))
    def _(P, i=i):
        capim(P, 44, .20, .50, ["#93a052", "#7f8f46", "#aeac5c"], .085, .85, .62)
        juncos(P, .24, 7 + i)

@peca("tronco", "tronco", "Tronco caído", "natureza", medida=(2.4, .6))
def _(P): tronco_caido(P, 2.2, .24, ["#7a5b3e", "#6b4f37"])
@peca("toco", "toco", "Toco", "natureza", medida=(.8, .8))
def _(P): toco(P, ["#7a5b3e", "#6b4f37"])

@peca("pedra_1", "pedra", "Pedra", "natureza", medida=(2.0, 2.0))
def _(P): pedra_grande(P, .95, .75, .62)
@peca("pedra_2", "pedra", "Pedra", "natureza", medida=(1.5, 1.5))
def _(P): pedra_grande(P, .62, .70, .5)
@peca("pedra_3", "pedra", "Pedra", "natureza", medida=(1.2, 1.2))
def _(P): pedra_grande(P, .55, .48, .40, n=2)
for i in range(2):
    @peca("pedrinhas_%d" % (i + 1), "pedrinhas", "Pedrinhas", "natureza", medida=(1, 1))
    def _(P): pedrinhas(P, .46, 9)
@peca("cogumelos", "cogumelos", "Cogumelos", "natureza", medida=(.8, .8))
def _(P): cogumelos(P, .32)

# ================================================================ construções
def cobre_barro(P, o, u, v, pol): telhas(P, o, u, v, pol, .36, .36, "escama", BARRO)
def cobre_palha(P, o, u, v, pol): palha(P, o, u, v, pol, PALHA)
def cobre_tabuinha(P, o, u, v, pol): telhas(P, o, u, v, pol, .26, .42, "chata", ["#8a7355", "#7a6449", "#96805f", "#6c5942"], "madeira_velha", jit=.09, falta=.03)

@peca("casa_1", "casa", "Casa de telha", "construcoes", medida=(6, 5))
def _(P):
    telhado_duas_aguas(P, 5.9, 4.4, 1.15, 2.45, y=.3, cobre=cobre_barro, oitao=MAD)
    cumeeira(P, (-3.02, .3, 2.49), (3.02, .3, 2.49), .16, .40, BARRO)
    trapeira(P, 1.35, -1.05, 1.5, 1.35, 1.55, 2.25, cobre_barro, BARRO)
    alpendre(P, -1.3, -1.8, 1.6, .85, .85, 1.35, cobre_barro)
    fiada(P, -1.9, -.7, -2.78, 0, .5, .3, .14, PEDRAQ, irr=.08)
    chamine(P, -1.9, 1.15, 1.4, 2.85, .66, .62)
    cede(P, .16, .07)

@peca("casa_2", "casa", "Casa de telha", "construcoes", medida=(6, 5))
def _(P):
    B2 = ["#a8683f", "#96573a", "#b77a4c", "#85503a", "#9d6b48"]
    cb = lambda P, o, u, v, pol: telhas(P, o, u, v, pol, .36, .36, "escama", B2)
    telhado_quatro_aguas(P, 5.9, 4.3, 1.15, 2.5, 1.7, cobre=cb, y=.3)
    cumeeira(P, (-1.3, .3, 2.5), (1.3, .3, 2.5), .17, .40, B2)
    for sx in (-1, 1):
        for sy in (-1, 1): cumeeira(P, (sx * 2.93, .3 + sy * 2.13, 1.2), (sx * 1.25, .3, 2.5), .14, .40, B2)
    telhado_duas_aguas(P, 2.6, 2.1, 1.05, 1.95, x=-.9, y=-1.45, eixo="y", cobre=cb, oitao=MAD, pontas=(-1,))
    cumeeira(P, (-.9, -2.72, 1.99), (-.9, -.45, 1.99), .15, .38, B2)
    chamine(P, 1.7, .65, 1.4, 2.9, .6, .6)
    fiada(P, -1.4, -.4, -2.86, 0, .5, .26, .14, PEDRAQ, irr=.08)
    cede(P, .15, .07)

@peca("casa_3", "casa", "Casa em L", "construcoes", medida=(7, 6.5))
def _(P):
    telhado_duas_aguas(P, 6.9, 3.6, 1.2, 2.4, y=1.4, cobre=cobre_barro, oitao=MAD)
    cumeeira(P, (-3.5, 1.4, 2.44), (3.5, 1.4, 2.44), .16, .40, BARRO)
    telhado_duas_aguas(P, 4.6, 3.4, 1.2, 2.3, x=1.72, y=-.9, eixo="y", cobre=cobre_barro, oitao=MAD, pontas=(-1,))
    cumeeira(P, (1.72, -3.2, 2.34), (1.72, 1.3, 2.34), .16, .40, BARRO)
    trapeira(P, -1.8, .55, 1.35, 1.2, 1.55, 2.2, cobre_barro, BARRO)
    chamine(P, -2.5, 2.1, 1.4, 2.85, .62, .62); chamine(P, 2.75, -.9, 1.3, 2.6, .52, .52)
    # quintalzinho no canto do L: piso, barril e lenha
    lajes(P, -1.9, -.1, -1.9, -.5, 0, .5, .08, PEDRAQ, irr=.12)
    m = P.marca(); barril(P, .27, .5); P.move(T(-.35, -.75, .06), m)
    lenha(P, -2.75, -.75, 1.0, .42)
    cede(P, .16, .08)

def cumeeira_palha(P, L, z, y=0):
    palha(P, (-L / 2, y - .34, z - .10), (1, 0, 0), (0, 1, .10), [(0, 0), (L, 0), (L, .5), (0, .5)], PALHA[:3], passo=.5, comp=.72, esp=.14)
    for x in np.linspace(-L / 2 + .35, L / 2 - .35, int(L / .75)):
        for s in (-1, 1): viga(P, (x - s * .17, y - .46, z - .06), (x + s * .17, y + .46, z - .06 + .02), .07, .07, MAD, onda=.01)
    viga(P, (-L / 2 - .1, y, z + .10), (L / 2 + .1, y, z + .10), .10, .10, MAD)

@peca("cabana_1", "cabana", "Cabana de palha", "construcoes", medida=(4.5, 4))
def _(P):
    telhado_duas_aguas(P, 4.3, 3.8, .8, 2.0, cobre=cobre_palha, oitao=MAD)
    cumeeira_palha(P, 4.35, 2.12)
    chamine(P, 1.25, .95, 1.1, 2.2, .5, .5)
    musgo(P, [(x, y, 2.0 - abs(y) * .63 + .10) for x, y in P.r.uniform([-1.9, -1.6], [-.6, -.7], (4, 2))], .10, n=2)
    cede(P, .20, .10)

@peca("cabana_2", "cabana", "Cabana redonda", "construcoes", medida=(4.4, 4))
def _(P):
    r = P.r; R = 1.95; z0, z1 = .75, 2.3
    P.add(cil(1.6, z0, 28), "#9c8a6c", "pedra")
    n = 16
    for k in range(n):                              # gomos de palha
        a = (k + .5) / n * TAU; l = 2 * R * math.tan(math.pi / n); u = np.array([-math.sin(a), math.cos(a), 0]); d = np.array([math.cos(a), math.sin(a), 0]); c = math.hypot(R, z1 - z0)
        palha(P, d * R + [0, 0, z0] - u * l / 2, u, (-d[0] * R / c, -d[1] * R / c, (z1 - z0) / c), [(0, 0), (l, 0), (l / 2 + .01, c), (l / 2 - .01, c)], PALHA, desvio=.16)
    for k in range(9):
        a = k / 9 * TAU; d = np.array([math.cos(a), math.sin(a), 0]); viga(P, d * .62 + [0, 0, 1.97], d * .02 + [0, 0, 2.44], .08, .07, MAD, onda=.02)
    P.add(revol([(.50, 2.02), (.56, 2.06), (.50, 2.10)], 24, tampa=False), CORDA, "tecido"); P.add(bola(.14, .14, .12, 1, .2).t(T(0, 0, 2.42)), CORDA, "tecido")
    # entrada com toldo de palha
    palha(P, (-.62, -2.12, .72), (1, 0, 0), (0, .92, .39), [(0, 0), (1.24, 0), (1.24, .8), (0, .8)], PALHA, passo=.40, comp=.6)
    viga(P, (-.72, -2.08, .74), (.72, -2.08, .74), .09, .08, MAD)
    P.deforma(lambda v: np.stack([v[:, 0] * 1.08, v[:, 1], v[:, 2]], -1)); cede(P, .16, .12)

@peca("torre", "torre", "Torre", "construcoes", medida=(4.2, 4.2))
def _(P):
    r = P.r
    P.add(cil(1.95, 3.0, 48), PEDRAQ[1], "pedra")
    P.add(revol([(2.0, 0), (2.02, .3), (1.86, .5)], 40, .03, tampa=False), PEDRAQ[1], "pedra")
    lajes(P, -1.8, 1.8, -1.8, 1.8, 2.95, .42, .08, ["#8f836f", "#81755f"], forma=lambda x, y: math.hypot(x, y) < 1.78)
    anel_pedra(P, 1.84, 2.95, 26, .36, .28, PEDRAQ)
    anel_pedra(P, 1.84, 3.18, 13, .38, .42, ["#b3a68f", "#a39580", "#bdb098"], vao=.62)
    P.add(cil(1.25, 3.2, 32), PEDRAQ[2], "pedra")
    m = P.marca(); cone_telhas(P, 1.48, 3.15, 4.35, .34, .34, tons=["#8f4a34", "#7f4030", "#a05a3c", "#74443a"])
    P.add(bola(.10, .10, .12).t(T(0, 0, 4.36)), "#c39a45", "ouro"); P.add(cil(.03, .5, 8), "#c39a45", "ouro", T(0, 0, 4.1))
    # bandeira ao vento
    f = lambda X, Y: (X, Y + .10 * np.sin(X * 6) * X, 4.42 + .05 * np.sin(X * 7 + 1))
    q = grade(0, 1.1, -.17, .17, 20, 6, lambda X, Y: (X, Y * (1 - .55 * X) + .07 * np.sin(X * 6.5), 4.44 + .05 * np.sin(X * 7)))
    P.add(q, "#a8342f", "tecido", Rz(-.5)); cede(P, .03, .05)

@peca("moinho", "moinho", "Moinho de vento", "construcoes", medida=(6, 6))
def _(P):
    anel_pedra(P, 1.95, 0, 22, .5, .5, PEDRAQ, "pedra_musgo")
    P.add(cil(1.9, .5, 32), PEDRAQ[1], "pedra")
    for k in range(22):                             # corpo de tábuas em cone
        a = k / 22 * TAU; d = np.array([math.cos(a), math.sin(a), 0]); viga(P, d * 1.78 + [0, 0, .5], d * 1.30 + [0, 0, 2.2], .50, .08, MADC, "madeira_velha")
    tabuas(P, -2.05, 2.05, -2.05, 2.05, .95, .24, .07, MADC, "madeira_velha")            # passarela
    m = P.marca()
    P.blocos = [b for b in P.blocos if not (b["v"][:, 2].min() > .9 and b["v"][:, 2].max() < 1.1 and np.abs(b["v"][:, 1]).max() > 1.95)]
    P.deforma(lambda v: np.where((np.abs(v[:, 2:3] - 1.0) < .09) & (np.hypot(v[:, 0], v[:, 1])[:, None] > 2.05), v * [2.05, 2.05, 0] / np.maximum(np.hypot(v[:, 0], v[:, 1]), .1)[:, None] + v * [0, 0, 1], v))
    P.add(revol([(1.98, 1.32), (2.05, 1.30), (2.08, 1.36), (2.0, 1.40)], 40, tampa=False), MAD[1], "madeira")
    for k in range(14): a = k / 14 * TAU; P.add(cil(.05, .42, 7), MAD, "madeira", T(math.cos(a) * 2.0, math.sin(a) * 2.0, .98))
    cone_telhas(P, 1.55, 2.0, 3.3, .30, .40, "chata", ["#80684b", "#6f5a41", "#8f7757", "#614d39"], "madeira_velha", jit=.08)
    P.add(bola(.16, .16, .14).t(T(0, 0, 3.3)), MAD[2], "madeira")
    viga(P, (0, .5, 2.95), (0, -1.35, 3.30), .26, .24, MAD)
    # pás: eixo inclinado para o céu, para o X aparecer de cima
    m = P.marca(); L = 3.0
    for k in range(4):
        q = P.marca(); viga(P, (0, 0, .06), (L, 0, .06), .13, .10, MAD)
        for x in np.arange(.75, L, .32): viga(P, (x, -.06, 0), (x, .66, 0), .05, .045, MADC, onda=.01)
        for y in (.32, .66): viga(P, (.70, y, .02), (L - .04, y, .02), .05, .05, MADC, onda=.01)
        rasgo = k == 2
        pano(P, .80, L - (.95 if rasgo else .1), .05, .63, lambda X, Y: .06 + .05 * np.sin(X * 9.8) * np.sin(Y * 5), ["#d8c9a4", "#cbbb95"], nx=40, ny=12)
        P.move(Rz(k * math.pi / 2 + .62), q)
    P.add(cil(.24, .22, 16), MAD[0], "madeira", T(0, 0, .02)); P.add(bola(.11, .11, .1).t(T(0, 0, .26)), FERRO, "ferro")
    P.move(T(0, -1.0, 3.45) @ Rx(G(24)), m); P.move(E(1, 1, .95), m)
    P.deforma(lambda v: np.stack([v[:, 0], v[:, 1], np.minimum(v[:, 2], 4.5)], -1), m)

@peca("capela", "capela", "Capela", "construcoes", medida=(5, 8))
def _(P):
    AR = ["#77797a", "#686b6e", "#868889", "#5c6064", "#7d7f78"]
    ca = lambda P, o, u, v, pol: telhas(P, o, u, v, pol, .34, .36, "ardosia", AR, "ardosia", jit=.06)
    for y in (-1.6, -.1, 1.4, 2.6):
        for s in (-1, 1): P.add(bloco(.5, .42, 1.05, int(y * 10) + s, .05, .25).t(T(s * 2.12, y, 0)), PEDRAQ, "pedra_musgo")
    # abside redonda
    P.add(cil(1.42, 1.3, 32), PEDRAQ[1], "pedra", T(0, 2.65, 0))
    m = P.marca(); cone_telhas(P, 1.5, 1.25, 2.1, .32, .34, "ardosia", AR, "ardosia"); P.move(T(0, 2.65, 0), m)
    telhado_duas_aguas(P, 5.5, 3.9, 1.3, 2.7, y=.0, eixo="y", cobre=ca, oitao=["#8d8069"])
    cumeeira(P, (0, -2.7, 2.74), (0, 2.8, 2.74), .15, .40, AR, "ardosia", tipo="quina")
    telhado_duas_aguas(P, 4.9, 1.9, 1.2, 2.2, y=.9, eixo="x", cobre=ca, oitao=["#8d8069"])
    cumeeira(P, (-2.46, .9, 2.24), (2.46, .9, 2.24), .14, .40, AR, "ardosia", tipo="quina")
    # torre do sino na frente
    P.add(cubo(-1.0, 1.0, -4.0, -2.1, 0, 3.0), PEDRAQ[1], "pedra")
    for z, q in ((2.72, 1.06), (2.95, 1.0)):
        for s in (-1, 1): fiada(P, -q, q, -3.05 + s * (q - .10), z, .42, .30, .26, PEDRAQ); fiada(P, -3.05 - q + .2, -3.05 + q - .2, s * (q - .10), z, .42, .30, .26, PEDRAQ, eixo="y")
    q = P.marca(); telhado_quatro_aguas(P, 1.72, 1.72, 3.1, 4.1, .85, cobre=lambda P, o, u, v, pol: telhas(P, o, u, v, pol, .29, .30, "ardosia", AR, "ardosia"))
    for sx in (-1, 1):
        for sy in (-1, 1): cumeeira(P, (sx * .86, sy * .86, 3.12), (0, 0, 4.12), .09, .30, AR, "ardosia", tipo="quina")
    P.move(T(0, -3.05, 0), q)
    P.add(cubo(-.05, .05, -3.42, -2.68, 4.22, 4.30, .02), "#c9a24c", "ouro"); P.add(cubo(-.24, .24, -2.98, -2.88, 4.22, 4.30, .02), "#c9a24c", "ouro"); P.add(cil(.05, .3, 8), "#c9a24c", "ouro", T(0, -3.05, 3.98))
    cede(P, .10, .06)

@peca("tenda_1", "tenda", "Tenda", "construcoes", medida=(2.6, 2.6))
def _(P):
    L, W, h = 2.2, 2.0, 1.15
    def f(X, Y):
        t = np.abs(Y) / (W / 2); z = h * (1 - t) ** .85 * (1 - .10 * np.cos(X / L * TAU) ) * 1 + .04 * np.sin(X * 9 + Y * 3) * t
        return (X * (1 + .06 * t), Y * (1 + .10 * np.cos(X * 5.7)), np.maximum(z, .02))
    for s in (-1, 1):                               # abas remendadas
        pano(P, -L / 2, L / 2, 0 if s > 0 else -W / 2, W / 2 if s > 0 else 0, f, ["#b89a68"] if s > 0 else ["#bfa272"], nx=60, ny=30)
    for x, y, a, c in ((-.55, -.5, .3, "#8c5a42"), (.5, .42, -.2, "#7d7a52")): remendo(P, f, x, y, .34, .28, a, c)
    viga(P, (-L / 2 - .22, 0, h + .0), (L / 2 + .22, 0, h + .02), .08, .08, MAD)
    for x in (-1, 0, 1):
        for s in (-1, 1): corda(P, [(x * L / 2 * .96, s * W / 2 * .98, .10), (x * L / 2 * 1.02, s * 1.26, 0)], .02); P.add(cil(.035, .14, 6), MAD, "madeira", T(x * L / 2 * 1.02, s * 1.26, 0))
    for s in (-1, 1): viga(P, (s * 1.12, -.35, .05), (s * 1.12, .02, h), .06, .06, MAD); viga(P, (s * 1.12, .35, .05), (s * 1.12, -.02, h), .06, .06, MAD)

@peca("tenda_2", "tenda", "Pavilhão", "construcoes", medida=(2.6, 2.6))
def _(P):
    n = 12; A = np.linspace(0, TAU, 97); Rr = np.linspace(0, 1, 26)
    a, q = np.meshgrid(A, Rr); gomo = np.abs(np.sin(a * n / 2)); R = 1.18 * q * (1 - .05 * (1 - gomo) * q * 0 + .045 * (gomo - .5) * q)
    z = np.where(q < .82, 1.75 - 1.05 * (q / .82) ** .75, .70 - .55 * ((q - .82) / .18)) + .05 * (gomo - .6) * q
    v = np.stack([R * np.cos(a), R * np.sin(a), z], -1); i = (np.arange(25)[:, None] * 97 + np.arange(96)[None]).ravel()
    M = Malha(v.reshape(-1, 3), [np.stack([i, i + 97, i + 98, i + 1], -1)[:, ::-1]], np.stack([a, q, q * 0], -1).reshape(-1, 3))
    k = ((a * n / TAU).astype(int) % 2).ravel()[:, None]; c = np.where(k, hexa("#a63e34"), hexa("#d9c79c")); borda = (q.ravel() > .80)[:, None] & (q.ravel() < .87)[:, None]
    P.add(M, np.where(borda, hexa("#c29a48"), c), "tecido")
    for j in range(n): a0 = j / n * TAU; corda(P, [(math.cos(a0) * 1.05, math.sin(a0) * 1.05, .7), (math.cos(a0) * 1.29, math.sin(a0) * 1.29, .0)], .014)
    P.add(bola(.09, .09, .1).t(T(0, 0, 1.78)), "#c9a24c", "ouro")
    P.add(grade(0, .62, -.11, .11, 14, 5, lambda X, Y: (X, Y * (1 - 1.1 * X) + .05 * np.sin(X * 9), 1.86 + .04 * np.sin(X * 10))), "#31557a", "tecido", Rz(.5))

@peca("ponte", "ponte", "Ponte de madeira", "construcoes", medida=(2.4, 5))
def _(P):
    for x in (-.85, 0, .85): viga(P, (x, -2.45, .12), (x, 2.45, .12), .18, .18, MAD)
    tabuas(P, -1.05, 1.05, -2.45, 2.45, .22, .25, .07, MADC, "madeira_velha", eixo="x", falta=.04, ponta=.08, giro=.02)
    for s in (-1, 1):
        for y in (-2.3, -.78, .78, 2.3): P.add(caixa(.17, .17, .62, .03), MAD, "madeira", T(s * 1.08, y, .1) @ Rz(P.r.normal(0, .1)))
        for y0 in (-2.4, -.8, .75): viga(P, (s * 1.10 + P.r.normal(0, .02), y0, .60), (s * 1.10 + P.r.normal(0, .02), y0 + 1.62, .60), .10, .08, MADC, "madeira_velha", .03)
    pregos(P, [(s * .85 + P.r.normal(0, .02), y, .30) for s in (-1, 1) for y in np.arange(-2.3, 2.4, .25)], .02)
    P.deforma(lambda v: np.stack([v[:, 0], v[:, 1], v[:, 2] + .18 * (1 - (v[:, 1] / 2.5) ** 2)], -1))

@peca("muralha_torre", "muralha_torre", "Torre de muralha", "construcoes", medida=(2.4, 2.4))
def _(P):
    P.add(cubo(-1.1, 1.1, -1.1, 1.1, 0, 2.4), PEDRAQ[1], "pedra")
    lajes(P, -.86, .86, -.86, .86, 2.36, .44, .08, ["#8f836f", "#81755f", "#9b8e78"])
    for s in (-1, 1):
        fiada(P, -1.18, 1.18, s * 1.0, 2.36, .44, .36, .24, PEDRAQ); fiada(P, -.84, .84, s * 1.0, 2.36, .44, .36, .24, PEDRAQ, eixo="y")
        for t in (-.98, 0, .98):
            P.add(bloco(.46, .40, .42, int(t * 9) + s, .07, .24).t(T(t, s * 1.0, 2.54)), ["#b3a68f", "#bdb098"], "pedra")
            if t == 0: P.add(bloco(.40, .46, .42, 77 + s, .07, .24).t(T(s * 1.0, t, 2.54)), ["#b3a68f", "#bdb098"], "pedra")
    P.add(cubo(-.12, .62, -.62, .12, 2.38, 2.45), MAD[2], "madeira"); tabuas(P, -.10, .60, -.60, .10, 2.44, .18, .06, MAD); [ferragem(P, (-.08, y, 2.52), (.5, y, 2.52)) for y in (-.45, -.06)]
    P.add(revol([(.07, 0), (.09, .02), (.07, .04)], 14, tampa=False), FERRO, "ferro", T(.45, -.25, 2.51))

# ================================================================ rua
@peca("poco", "poco", "Poço", "rua", medida=(1.5, 1.5))
def _(P): poco(P, PEDRAQ, MAD)

@peca("carroca", "carroca", "Carroça", "rua", medida=(1.6, 3))
def _(P):
    tabuas(P, -.52, .52, -.75, 1.35, .42, .21, .06, MADC, "madeira_velha", eixo="y")
    for s in (-1, 1): viga(P, (s * .56, -.8, .62), (s * .56, 1.4, .62), .08, .22, MAD); [P.add(caixa(.09, .09, .42, .02), MAD, "madeira", T(s * .58, y, .38)) for y in (-.7, .3, 1.3)]
    viga(P, (-.6, 1.38, .60), (.6, 1.38, .60), .08, .2, MAD); viga(P, (-.6, -.78, .54), (.6, -.78, .54), .08, .1, MAD)
    for s in (-1, 1): viga(P, (s * .42, -.7, .42), (s * .30, -1.95, .28), .09, .08, MAD); viga(P, (-.78 * 1, .35, .34), (.78, .35, .34), .10, .10, MAD) if s > 0 else None
    viga(P, (-.42, -1.78, .33), (.42, -1.78, .33), .07, .07, MAD)
    for s in (-1, 1): roda_madeira(P, .50, T(s * .74, .35, .42) @ Rz(0 if s > 0 else math.pi) @ Ry(G(66)))
    saco(P, -.24, 1.0, .5, .26); saco(P, .22, .95, .5, .24, ["#b59f74"]); saco(P, -.05, .55, .5, .25, ["#c4b084"])
    m = P.marca(); barril(P, .22, .42); P.move(T(.24, .10, .48), m)
    m = P.marca(); caixote(P, .42, .3); P.move(T(-.24, -.15, .48) @ Rz(.2), m)

@peca("barril", "barril", "Barril", "rua", medida=(.8, .8))
def _(P):
    barril(P); P.add(cil(.05, .04, 10), MAD[2], "madeira", T(.14, .1, .655))
@peca("caixote", "caixote", "Caixote", "rua", medida=(.9, .9))
def _(P): caixote(P, .84, .62)
@peca("feno", "feno", "Monte de feno", "rua", medida=(1.4, 1.4))
def _(P):
    monte_feno(P, .62, .62, PALHA)
    viga(P, (.15, -.62, .32), (.42, .22, .80), .05, .05, MAD); [viga(P, (.15 + d, -.60, .33), (.10 + d * 1.3, -.78, .26), .025, .025, FERRO, "ferro", 0) for d in (-.08, 0, .08)]
@peca("fogueira", "fogueira", "Fogueira", "rua", medida=(1.2, 1.2))
def _(P): fogueira(P, PEDRAQ, MAD)
@peca("cerca", "cerca", "Cerca", "rua", medida=(2, .3), quadro=(2.0, .32))
def _(P):
    for x in (-.93, 0, .93): P.add(cil(.095, .62, 9, .03, irr=.12, s=int(x * 9)), MAD, "casca", T(x, 0, 0))
    viga(P, (-1.0, -.09, .42), (.05, -.06, .48), .12, .09, MADC, "madeira_velha", .03); viga(P, (-.05, -.08, .47), (1.0, -.05, .43), .12, .09, MADC, "madeira_velha", .03)
    viga(P, (-1.0, .07, .26), (1.0, .06, .28), .10, .08, MADC, "madeira_velha", .03)
@peca("barco", "barco", "Barco a remo", "rua", medida=(1.5, 3.6))
def _(P):
    casco(P, 1.2, 3.5, .5, MADC, MAD, proa_dupla=False)
    for y in (-.75, .25, 1.05): tabuas(P, -.62 + max(0, abs(y) - .5) * .12, .62 - max(0, abs(y) - .5) * .12, y - .14, y + .14, .40, .14, .05, MADC, "madeira", onda=.01, ponta=.0)
    for s in (-1, 1): remo(P, (s * .20, -1.2, .50), (s * .34, 1.0, .50), MADC)
    m = P.marca(); [P.add(revol([(q, 0), (q + .03, .02), (q, .05)], 20, tampa=False), CORDA, "tecido", T(.02, 1.32, .30 + .03 * i)) for i, q in enumerate((.20, .15, .10))]
@peca("estatua", "estatua", "Estátua", "rua", medida=(1.5, 1.5))
def _(P):
    P.add(bloco(1.45, 1.45, .22, 3, .04, .18), PEDRAQ, "pedra_musgo"); P.add(bloco(1.12, 1.12, .32, 4, .04, .18).t(T(0, 0, .2)), PEDRAQ, "pedra_musgo")
    guerreiro(P, ["#b9b2a2"], "pedra_musgo", .5)
@peca("barraca_1", "barraca", "Barraca de feira", "rua", medida=(2.6, 2))
def _(P): barraca_feira(P, "#a83c32", "#e0d0a6", 0)
@peca("barraca_2", "barraca", "Barraca de feira", "rua", medida=(2.6, 2))
def _(P): barraca_feira(P, "#3f6a78", "#dccb9c", 1)
@peca("lampiao", "lampiao", "Lampião", "rua", medida=(.6, .6))
def _(P):
    P.add(bloco(.30, .30, .16, 2, .08, .3).t(T(0, .10, 0)), PEDRAQ, "pedra"); P.add(cil(.05, 1.25, 8), MAD, "madeira", T(0, .10, 0))
    viga(P, (0, .20, 1.22), (0, -.22, 1.26), .06, .06, MAD); lanterna(P, 0, -.12, .82, .15)

# ================================================================ interior
@peca("porta", "porta", "Porta", "interior", medida=(1, .4), quadro=(1.04, .44))
def _(P): porta(P, MADC, PEDRAQ, "pedra")
@peca("porta_aberta", "porta_aberta", "Porta aberta", "interior", quadro=(1.04, 1.04))
def _(P): porta_aberta(P, MADC, PEDRAQ, "pedra")
@peca("janela", "janela", "Janela", "interior", medida=(1, .3), quadro=(1.04, .34))
def _(P): janela(P, MAD, PEDRAQ, "pedra")
@peca("mesa", "mesa", "Mesa", "interior", medida=(2.2, 1.2))
def _(P):
    mesa(P, 2.2, 1.2, MADC)
    prato(P, -.55, .25, .5); prato(P, .5, -.2, .5, comida=True); caneca(P, -.2, -.25, .5); caneca(P, .78, .3, .5); vela(P, 0, .12, .5); pao(P, -.75, -.22, .5)
@peca("cadeira", "cadeira", "Cadeira", "interior", medida=(.7, .7))
def _(P): cadeira(P, MADC)
@peca("bau", "bau", "Baú", "interior", medida=(1, .7))
def _(P): bau(P, .96, .62, MADC, FERRO)
@peca("cama", "cama", "Cama", "interior", medida=(1.2, 2.1))
def _(P): cama(P, 1.15, 2.05, MAD, "#8c3d33", "#d8caa6", retalho=["#a4513f", "#c2954c", "#7b6a48", "#566c5c", "#8c3d33"])
@peca("estante", "estante", "Estante", "interior", medida=(2, .6))
def _(P): estante(P, 2.0, .58, MAD, 0)
@peca("altar", "altar", "Altar", "interior", medida=(2, 1.1))
def _(P):
    P.add(bloco(2.0, 1.1, .16, 5, .03, .16), PEDRAQ, "pedra"); P.add(bloco(1.7, .85, .42, 6, .03, .16).t(T(0, 0, .12)), PEDRAQ, "pedra"); P.add(bloco(1.9, 1.0, .12, 7, .03, .14).t(T(0, 0, .5)), ["#b3a68f"], "pedra")
    toalha(P, .62, 1.12, .625, "#8c2f33", "#c9a24c"); vela(P, -.72, .28, .62, .30); vela(P, .72, .28, .62, .24); vela(P, -.60, .12, .62, .16)
    calice(P, 0, .22, .64); livro(P, 0, -.16, .64, .42, .32)
@peca("coluna", "coluna", "Coluna", "interior", medida=(.9, .9))
def _(P): coluna(P, .45, 1.9, PEDRAQ)
@peca("tocha", "tocha", "Tocha", "interior", medida=(.5, .5))
def _(P):
    P.add(caixa(.24, .06, .5, .015), FERRO, "ferro", T(0, .21, .7)); viga(P, (0, .2, .9), (0, -.02, 1.05), .05, .05, FERRO, "ferro", 0)
    P.add(tubo([(0, .06, .75), (0, -.05, 1.12)], [.035, .055], 8), MAD, "madeira"); P.add(revol([(.07, 1.05), (.10, 1.1), (.09, 1.14)], 12, tampa=False), FERRO, "ferro", T(0, -.05, 0)); chamas(P, 0, -.05, 1.12, .17, .32, 11)
@peca("braseiro", "braseiro", "Braseiro", "interior", medida=(.9, .9))
def _(P): braseiro(P, .38, FERRO)
@peca("escada", "escada", "Escada", "interior", medida=(1.6, 2))
def _(P): escada_pedra(P, 1.6, 2.0, PEDRAQ)
@peca("sarcofago", "sarcofago", "Sarcófago", "interior", medida=(1.2, 2.3))
def _(P): sarcofago(P, 1.15, 2.25, PEDRAQ)
@peca("ossos", "ossos", "Ossos", "interior", medida=(.9, .9))
def _(P): ossos(P, .40)
for i in range(2):
    @peca("escombros_%d" % (i + 1), "escombros", "Escombros", "interior", medida=(1.4, 1.4))
    def _(P, i=i): escombros(P, .66, PEDRAQ, MAD, viga_=i == 1)
@peca("tapete", "tapete", "Tapete", "interior", medida=(2, 3), chato=True)
def _(P): tapete(P, 2, 3, ["#7e2b2b", "#c09a4e", "#2f4a54", "#d3bf90", "#5c1f24"], 0)
@peca("armadilha", "armadilha", "Armadilha de espinhos", "interior", medida=(1.8, 1.8), chato=True)
def _(P): armadilha(P, .9, PEDRAQ)

import lugares; lugares.registra("dnd"); import castelo; castelo.registra("dnd"); import cidade; cidade.registra(); import interior; interior.registra("dnd"); import navio; navio.registra("dnd")
if __name__ == "__main__": roda("dnd")
