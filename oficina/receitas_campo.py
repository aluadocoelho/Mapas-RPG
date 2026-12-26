# Peças do campo entre as cidades (T-070): culturas, divisas, bichos e obras de sítio, uma folha para cada cenário.
# Saem em pecas/<cenario>_campo.js e modelos/<cenario>_campo.js; nada das peças comuns é tocado. Como refazer: oficina/campo.sh
# As culturas são ladrilhos: 4 x 4 quadrados e, com P no fim do nome, 2 x 2 para as beiras. As fileiras correm no eixo x e emendam umas nas outras.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formas import *
from objetos import *
import cidade as C

CEN = os.environ.get("CAMPO", "dnd")
TERRA = ["#6b4d33", "#5c4029", "#775839"]; LA = ["#d8ccae", "#cbbe9c", "#e2d8be"]; CINZA = ["#7f7a6c", "#6d685c", "#908b7c", "#5e5a50"]
if CEN == "cthulhu": MAD, MADC, PALHA, PEDRA = ["#4b423b", "#574d44", "#3e3732"], CINZA, ["#a59668", "#94865b", "#b3a477", "#837650"], ["#77797a", "#686a6a", "#868886", "#5a5c5c"]
else: PALHA, PEDRA = C.PALHA, PEDRAQ
def so(*c): return CEN in c
def peca_(cs, *a, **k):
    """Registra só nos cenários pedidos."""
    return peca(*a, **k) if CEN in cs.split() else (lambda f: f)

# ================================================================ culturas
def fileiras(L, q): n = max(1, round(L / q)); return [(j + .5) * L / n - L / 2 for j in range(n)]
def seara(P, L, colmo, espiga, h=.5, q=.29, den=21, esp=(.21, .058), fundo=None, deita=.75, falha=0.):
    """Cereal: fileiras de colmos com a espiga deitada pelo vento."""
    r = P.r; X, D, N, S, K = [], [], [], [], []; X2, D2, N2 = [], [], []
    for j, y in enumerate(fileiras(L, q)):
        P.add(caixa(L * .995, q * .92, h * .56, .05, 14, .05, j + P.semente), fundo or colmo[-1], "palha", T(0, y, 0), var=.10, tinta=lambda v: .66 + .30 * np.clip(v[:, 2] / (h * .5), 0, 1))
        k = int(L * den); x = (np.arange(k) + .5) / k * L - L / 2 + r.normal(0, .03, k); f = r.random(k) > falha; x = x[f]; k = len(x); on = ruido(np.stack([x * .9, np.full(k, y * .9), np.full(k, P.semente * .7)], 1), 3)
        yy = np.clip(y + r.normal(0, q * .34, k), -L / 2 + .02, L / 2 - .02); hh = h * (1 + .16 * on + r.normal(0, .07, k)); a = .5 * on + r.normal(0, .62, k)
        X.append(np.stack([np.clip(x, -L / 2, L / 2), yy, hh], 1)); D.append(np.stack([np.cos(a) * deita, np.sin(a) * deita, np.full(k, .42)], 1)); K.append(1 + .13 * on + .05 * r.normal(0, 1, k))
        b = r.uniform(0, TAU, k); X2.append(np.stack([x, yy, hh * .55], 1)); D2.append(np.stack([np.cos(b) * .6, np.sin(b) * .6, np.full(k, .7)], 1))
    X, D, K, X2, D2 = (np.concatenate(v) for v in (X, D, K, X2, D2)); D = uni(D); D2 = uni(D2); up = np.array([0, 0, 1.]); n = len(X)
    poe_folhas(P, X2, D2, uni(up - D2 * D2[:, 2:]), r.uniform(.20, .32, n), r.uniform(.05, .07, n), P.cores(colmo, n, .12), "fina", .6)
    poe_folhas(P, X, D, uni(up - D * D[:, 2:]), esp[0] * r.uniform(.8, 1.2, n), esp[1] * 3 * r.uniform(.8, 1.15, n), np.clip(P.cores(espiga, n, .09) * K[:, None], 0, 1), "fina", .7, acab="palha")
def restolho(P, L):
    r = P.r
    for j, y in enumerate(fileiras(L, .31)):
        k = int(L * 17); x = (np.arange(k) + .5) / k * L - L / 2 + r.normal(0, .025, k); a = r.uniform(0, TAU, k); D = uni(np.stack([np.cos(a) * .55, np.sin(a) * .55, np.full(k, .75)], 1)); up = np.array([0, 0, 1.])
        poe_folhas(P, np.stack([x, y + r.normal(0, .03, k), np.full(k, .02)], 1), D, uni(up - D * D[:, 2:]), r.uniform(.12, .19, k), np.full(k, .11), P.cores(PALHA, k, .14) * 1.05, "fina", .5, acab="palha")
    k = int(L * L * 22); a = r.uniform(0, TAU, k); D = np.stack([np.cos(a), np.sin(a), a * 0 + .02], 1); poe_folhas(P, np.c_[r.uniform(-L / 2 + .12, L / 2 - .12, (k, 2)), np.full(k, .04)], D, np.tile([0, 0, 1.], (k, 1)), r.uniform(.14, .28, k), np.full(k, .07), P.cores(PALHA, k, .12) * 1.06, "fina", .5, acab="palha")
def leira(P, L, y, larg=.34, h=.10, j=0): P.add(caixa(L * .998, larg, h, .06, 16, .05, j), TERRA, "terra", T(0, y, 0), var=.10)
def repolhos(P, L):
    for j, y in enumerate(fileiras(L, .666)):
        leira(P, L, y, .40, .09, j); tons = [["#7f9f6a", "#8aa878", "#76966a"], ["#8fae52", "#9ab85e", "#84a24a"], ["#6d5a72", "#7a6680", "#624f68"]][[0, 0, 1, 1, 0, 2][(j + P.semente) % 6]]
        for x in fileiras(L, .50):
            if P.r.random() < .06: continue
            c = (x + P.r.normal(0, .03), y + P.r.normal(0, .02), .13); k = P.r.uniform(.86, 1.12)
            a = np.arange(6) / 6 * TAU + P.r.random() * 6; D = uni(np.stack([np.cos(a), np.sin(a), a * 0 + .30], 1)); poe_folhas(P, np.tile(c, (6, 1)) + D * .04, D, uni(np.array([0, 0, 1.]) - D * D[:, 2:]), np.full(6, .21 * k), np.full(6, .20 * k), P.cores(tons, 6, .08) * .86, "larga", .6); tufo(P, (c[0], c[1], c[2] + .04), .105 * k, tons[P.r.integers(3)], (.13, .125), "larga", 380, .75, abre=.0, miolo=True)
def aboboras(P, L):
    r = P.r
    for j, y in enumerate(fileiras(L, 1.0)):
        leira(P, L, y, .5, .08, j)
        for x in fileiras(L, .42): tufo(P, (x + r.normal(0, .06), y + r.normal(0, .10), .12), r.uniform(.20, .28), ["#6f8838", "#7c9440", "#637c34"][r.integers(3)], (.22, .20), "larga", 78, .55, abre=.05, miolo=False)
        for x in fileiras(L, 1.0):
            R = r.uniform(.15, .23); c = T(x + r.normal(0, .15), y + r.choice([-1, 1]) * r.uniform(.12, .24), R * .75); m = bola(R, R, R * .78, sub=3); a = np.arctan2(m.v[:, 1], m.v[:, 0]); m.v = m.v * (1 + .035 * np.cos(a * 9))[:, None]; P.add(m, ["#d9812a", "#c96f22", "#e2963c"], "liso", c, var=.1); P.add(tubo([(0, 0, R * .6), (.02, .01, R * 1.05)], [.025, .016], 6), "#5d6a30", "liso", c)
def milho(P, L, h=1.25, tons=("#7c9a3e", "#8aa748", "#6c8a36"), seco=False):
    r = P.r; tons = ["#a8965c", "#b7a66c", "#8f8050"] if seco else list(tons); Q, D, N, L_, W_, Co = [], [], [], [], [], []
    for j, y in enumerate(fileiras(L, .66)):
        P.add(caixa(L * .99, .16, h * .45, .05, 12, .06, j), tons[2], "folha", T(0, y, 0), var=.1, tinta=lambda v: .40 + .3 * np.clip(v[:, 2], 0, 1))
        for x in fileiras(L, .33):
            x += r.normal(0, .03); b = r.random() * TAU; hh = h * r.uniform(.86, 1.08); P.add(tubo([(x, y, 0), (x + .02, y, hh)], [.022, .012], 5), tons[1], "folha")
            for k in range(7): a = b + k * 2.6 + r.normal(0, .3); z = hh * (.36 + .60 * k / 6); e = .28 + .3 * k / 6; Q.append((x, y, z)); D.append((math.cos(a), math.sin(a), e)); L_.append(.42 * (1.12 - .5 * k / 6) * r.uniform(.85, 1.15)); W_.append(.17); Co.append(.80 + .34 * k / 6)
            for k in range(4): a = r.random() * TAU; Q.append((x, y, hh)); D.append((math.cos(a) * .5, math.sin(a) * .5, .8)); L_.append(.17); W_.append(.07); Co.append(-1)
    D = uni(np.array(D, float)); Co = np.array(Co); n = len(Co); c = P.cores(tons, n, .10) * np.abs(Co)[:, None]; pe = Co < 0; c[pe] = P.cores(["#c9a85a", "#b8964a"], int(pe.sum()), .1)
    poe_folhas(P, np.array(Q), D, uni(np.array([0, 0, 1.]) - D * D[:, 2:]), np.array(L_), np.array(W_), np.clip(c, 0, 1), "fina", .6)
def moitas(P, L, tons, q=.5, R=.21, z=.20, folha=(.12, .10), passo=.30, tipo="oval"):
    for j, y in enumerate(fileiras(L, q)):
        for x in fileiras(L, passo): tufo(P, (x + P.r.normal(0, .03), y + P.r.normal(0, .02), z), R * P.r.uniform(.86, 1.12), tons[P.r.integers(len(tons))], folha, tipo, 95, .85, abre=-.2)
def paineis(P, L):
    for j, y in enumerate(fileiras(L, 1.333)):
        for z, yy in ((.26, -.38), (.66, .36)): P.add(tubo([(-L / 2, y + yy, z), (L / 2, y + yy, z)], .03, 6), "#8f959c", "metal")
        for x in fileiras(L, 1.0):
            [P.add(cil(.035, h, 7, .005), "#7c828a", "metal", T(x, y + yy, 0)) for h, yy in ((.26, -.38), (.66, .36))]; M = T(x, y, .50) @ Rx(.46); P.add(caixa(.95, .98, .05, .012), "#aab0b6", "metal", M); P.add(caixa(.89, .92, .02, .004), ["#1f2f5c", "#243766", "#1b2952"], "vidro", M @ T(0, 0, .045), var=.12)
            for k in range(1, 4): P.add(caixa(.012, .92, .012, .002), "#7f93b8", "liso", M @ T(-.445 + k * .2225, 0, .060)); P.add(caixa(.89, .012, .012, .002), "#7f93b8", "liso", M @ T(0, -.46 + k * .23, .060))
def calhas(P, L):
    for j, y in enumerate(fileiras(L, 1.0)):
        for s in (-1, 1): P.add(cubo(-L / 2, L / 2, y + s * .34 - .035, y + s * .34 + .035, .16, .42, .01), ["#5c636e", "#4e5560"], "chapa")
        P.add(cubo(-L / 2, L / 2, y - .34, y + .34, .14, .20, .005), "#3c434d", "chapa"); P.add(grade(-L / 2, L / 2, y - .31, y + .31, 40, 6, lambda X, Y: (X, Y, .33 + .012 * np.sin(X * 5 + Y * 9))), "#2f8a5e", "agua", brilho=.06, tinta=lambda v: .72 + .5 * np.clip(ruido(v * 2.4, j), -.4, .6))
        for x in fileiras(L, 2.0): P.add(caixa(.09, .78, .10, .01), "#6d7480", "ferro", T(x, y, .36)); P.add(caixa(.05, .5, .02, 0), "#7dffc0", "luz", T(x, y, .46), brilho=.5); [P.add(caixa(.09, .09, .18, .01), "#4a505a", "ferro", T(x, y + s * .3, 0)) for s in (-1, 1)]
def cultura(cs, id, nome, fn, n=2):
    for i in range(n):
        @peca_(cs, "%s_%d" % (id, i + 1), id, nome, "natureza", semente=31 + i * 17 + len(id))
        def _(P): P.centra = False; fn(P, 4.0)
    @peca_(cs, id + "P_1", id + "P", nome + ", pedaço", "natureza", semente=77 + len(id))
    def _(P): P.centra = False; fn(P, 2.0)
OURO_ = ["#d2a648", "#c5973c", "#dcb45a", "#b98a34"]
if CEN == "cthulhu": OURO_ = ["#ab9a62", "#9c8b56", "#b8a870", "#8a7b4a"]
if CEN == "moderno": OURO_ = ["#dcb65c", "#d0a84e", "#e6c470", "#c49c42"]
cultura("dnd cthulhu moderno", "trigo", "Trigo", lambda P, L: seara(P, L, ["#b39345", "#a08038", "#8a6e30"], OURO_))
cultura("dnd", "cevada", "Cevada verde", lambda P, L: seara(P, L, ["#6f8a3a", "#5f7a32", "#536c2c"], ["#a0b05a", "#93a650", "#aebb68", "#869a48"], .40))
cultura("dnd", "linho", "Linho em flor", lambda P, L: seara(P, L, ["#66854a", "#587640", "#4c6838"], ["#7f9c5e", "#88a466", "#7f9c5e", "#8a9fc6", "#7d95c2"], .38, .27, 18, (.12, .075), deita=.5))
cultura("dnd cthulhu moderno", "restolho", "Restolho", restolho)
cultura("dnd cthulhu moderno", "repolho", "Repolhos", repolhos)
cultura("dnd cthulhu", "abobora", "Aboboral", aboboras)
cultura("cthulhu moderno", "milho", "Milharal", lambda P, L: milho(P, L, seco=so("cthulhu")))
cultura("cyberpunk moderno", "soja", "Soja", lambda P, L: moitas(P, L, ["#7f9a42", "#8ba64c", "#72903c"] if CEN == "moderno" else ["#5d7f5e", "#6a8c62", "#527356"]))
cultura("cyberpunk moderno", "painel", "Painéis solares", lambda P, L: paineis(P, L))
cultura("cyberpunk", "calha", "Calhas de alga", lambda P, L: calhas(P, L))
@peca_("dnd", "vinha_1", "vinha", "Videiras", "natureza", semente=5)
def vinha(P):
    P.centra = False; r = P.r; [P.add(cil(.045, 1.0, 7, .01, irr=.2, s=k), MAD, "madeira_velha", T(x, 0, 0)) for k, x in enumerate((-1.95, -.65, .65, 1.95))]; [corda(P, [(-1.98, 0, z), (0, .01, z - .02), (1.98, 0, z)], .012, "#8a7a5a") for z in (.62, .92)]
    for x in np.arange(-1.62, 1.8, .66): P.add(tubo([(x, .02, 0), (x + .06, -.03, .3), (x - .02, .02, .66)], [.05, .036, .03], 7), "#5d4433", "casca")
    for x in np.arange(-1.86, 1.9, .30): tufo(P, (x + r.normal(0, .05), r.normal(0, .04), r.uniform(.66, .86)), r.uniform(.20, .28), ["#76883a", "#829444", "#6a7c34", "#94963e"][r.integers(4)], (.20, .18), "lobada", 90, .85, abre=-.45)
    for k in range(16):
        x, s = r.uniform(-1.8, 1.8), r.choice([-1, 1]); [P.add(bola(.034, sub=2).t(T(x + r.normal(0, .035), s * .27 + r.normal(0, .03), .60 - q * .026)), ["#5a3158", "#6b3c66"], "pintura") for q in range(7)]
@peca_("dnd", "vinha_2", "vinha", "Videiras", "natureza", semente=9)
def _(P): vinha(P)
@peca_("moderno", "cafe_1", "cafe", "Cafezal", "natureza", semente=5)
def cafe(P):
    P.centra = False; r = P.r
    for x in np.arange(-1.78, 1.8, .38):
        for s in (-1, 1): tufo(P, (x + r.normal(0, .04), s * .19 + r.normal(0, .03), r.uniform(.44, .60)), r.uniform(.27, .35), ["#456b38", "#3d6234", "#50783f"][r.integers(3)], (.16, .10), "oval", 120, .95, abre=-.4)
    for k in range(60): a = r.uniform(-1.8, 1.8); P.add(bola(.028, sub=2).t(T(a, r.normal(0, .26), .84 + r.normal(0, .03))), ["#b8402e", "#c85a34", "#8f9a3c"], "pintura")
@peca_("moderno", "cafe_2", "cafe", "Cafezal", "natureza", semente=11)
def _(P): cafe(P)

# ================================================================ árvores de pomar e divisas
FRUTA = {"macieira_1": ("Macieira", ["#c9402e", "#d8653a", "#b8342a"], ["#78933f", "#86a148", "#6b8638"]), "macieira_2": ("Pereira", ["#d3b84a", "#c4a83c"], ["#83984a", "#91a656", "#748a40"])}
if CEN == "moderno": FRUTA = {"macieira_1": ("Laranjeira", ["#e8902c", "#f0a23c", "#dd7f20"], ["#5f8a3c", "#6b9844", "#547c36"]), "macieira_2": ("Limoeiro", ["#e6d24a", "#d8c23c"], ["#6b9348", "#78a052", "#5e8540"])}
for i, (id, (nome, fr, tons)) in enumerate(FRUTA.items()):
    @peca_("dnd moderno", id, "macieira", nome, "natureza", medida=(2.5, 2.5), semente=21 + i * 8)
    def _(P, fr=fr, tons=tons):
        copa(P, 1.25, 1.7, tons, rt=(.34, .46), folha=(.17, .115), dens=130, zmin=.46); r = P.r
        for k in range(38): a = r.random() * TAU; d = math.sqrt(r.random()) * 1.08; P.add(bola(.055, .055, .05, sub=2).t(T(math.cos(a) * d, math.sin(a) * d, 1.78 - .62 * (d / 1.1) ** 2)), fr, "pintura")
        for k in range(5): a = r.random() * TAU; P.add(bola(.05, sub=2).t(T(math.cos(a) * 1.18, math.sin(a) * 1.18, .05)), fr, "pintura")
def sebe_viva(P, flor, tons):
    P.centra = False; r = P.r
    for k in range(5): x = -.9 + k * .45; galho(P, (x, r.normal(0, .06), 0), (x + r.normal(0, .15), r.normal(0, .12), .55), .05, .02, "#5a4632", n=5)
    for k, x in enumerate(np.linspace(-.92, .92, 8)): tufo(P, (x + r.normal(0, .05), r.normal(0, .11), r.uniform(.34, .56)), r.uniform(.28, .42), tons[r.integers(len(tons))], (.15, .10), "oval", 125, .95, abre=-.45, falha=.10, solto=.3)
    for k in range(4): tufo(P, (r.uniform(-.85, .85), r.choice([-1, 1]) * r.uniform(.24, .36), .18), r.uniform(.14, .22), tons[-1], (.13, .085), "ponta", 140, .9, abre=-.2, solto=.4)
    mp = malha_folha("larga")
    for k in range(34 if flor else 0): x, y = r.uniform(-.95, .95), r.normal(0, .22); P.inst(mp, [T(x, y, .86 - abs(y) * .5) @ Rz(i / 5 * TAU) @ Ry(-.3) @ E(.055, .055, .055) for i in range(5)], flor, "folha", var=.06)
SEBE = {"dnd": ["#6a7e38", "#768a40", "#5e7232"], "cthulhu": ["#59623c", "#646c44", "#4c5534"], "moderno": ["#5f8a40", "#6c9849", "#527a38"]}.get(CEN, ["#5f7534"])
for i, fl in enumerate((None, ["#efe9da", "#f4e4dc"], None)):
    @peca_("dnd cthulhu moderno", "sebeViva_%d" % (i + 1), "sebeViva", "Cerca viva", "natureza", semente=41 + i * 13)
    def _(P, fl=fl): sebe_viva(P, None if CEN == "cthulhu" else fl, SEBE)
for i in range(3):
    @peca_("dnd cthulhu", "muroPedra_%d" % (i + 1), "muroPedra", "Muro de pedra seca", "construcoes", semente=51 + i * 7)
    def _(P, i=i):
        P.centra = False; r = P.r; cai = (i == 2)
        for z, larg, h in ((0, .50, .24), (.22, .42, .20), (.41, .34, .18)):
            x = -1.0 - r.uniform(0, .12)
            while x < .98:
                c = r.uniform(.20, .42); c = min(c, 1.06 - x)
                if not (cai and z > .1 and abs(x - .1) < .30 + z * .5):
                    for s in ((-1, 1) if larg > .4 else (0,)): P.add(bloco(c * .97, larg * (.50 if s else .95), h, int(r.integers(9999)), .13, .30).t(T(x + c / 2, s * larg * .25 + r.normal(0, .015), z + r.normal(0, .012)) @ Rz(r.normal(0, .06))), PEDRA, "pedra_musgo", var=.12)
                x += c
        if cai: [P.add(pedra(r.uniform(.09, .15), r.uniform(.08, .12), .08, k, 9, .1, 3).t(T(.1 + r.normal(0, .3), r.choice([-1, 1]) * r.uniform(.32, .46), .05)), PEDRA, "pedra_musgo") for k in range(7)]
        for k in range(5): m = P.marca(); capim(P, 7, .06, .20, ["#6a7f3a", "#7c8c42"] if CEN == "dnd" else ["#69704a", "#7a7f58"], .035, .6); P.move(T(r.uniform(-.9, .9), r.choice([-1, 1]) * .29, 0), m)
        musgo(P, [(r.uniform(-.8, .8), r.normal(0, .1), .56) for _ in range(3)], .07)
for i in range(2):
    @peca_("dnd cthulhu cyberpunk moderno", "cercaCampo_%d" % (i + 1), "cercaCampo", "Cerca de pasto", "construcoes", semente=61 + i * 9)
    def _(P, i=i):
        P.centra = False; r = P.r
        if CEN in ("cyberpunk", "moderno"):         # mourões e arame
            for x in (-.98, 0): P.add(cil(.055, .95, 8, .015, irr=.08, s=i), ["#8a7a62", "#7a6b55"] if CEN == "moderno" else ["#5a6068", "#4c5159"], "madeira_velha" if CEN == "moderno" else "ferro", T(x, 0, 0) @ Rx(r.normal(0, .04)))
            for z in (.30, .55, .80): P.add(tubo([(-1.02, 0, z), (0, .01, z - .02), (1.02, 0, z)], .014, 5), "#8f959a", "metal")
            for k in range(3): m = P.marca(); capim(P, 9, .07, .28, ["#8a9a4a", "#9aa856"] if CEN == "moderno" else ["#6a6a44", "#77754e"], .035, .7); P.move(T(r.uniform(-.9, .9), r.normal(0, .05), 0), m)
            return
        for x in (-.96, .02): P.add(cil(.075, r.uniform(.72, .84), 8, .03, irr=.18, s=i + int(x)), MAD, "casca", T(x, r.normal(0, .02), 0) @ Rx(r.normal(0, .07)))
        for z in (.30, .56):
            for a, b in ((-1.04, .06), (-.02, 1.06)): viga(P, (a, .06 + r.normal(0, .02), z + r.normal(0, .035)), (b, .06 + r.normal(0, .02), z + r.normal(0, .035)), .085, .075, MADC, "madeira_velha", .03)
        for k in range(2): m = P.marca(); capim(P, 9, .07, .24, ["#6a7f3a", "#7c8c42"], .035, .7); P.move(T(r.uniform(-.9, .9), 0, 0), m)

# ================================================================ bichos: frente para -y
def patas(P, ax, ay, h, r, cor):
    for sx in (-1, 1):
        for sy in (-1, 1): P.add(tubo([(sx * ax, sy * ay, h), (sx * ax, sy * ay - .01, 0)], [r * 1.3, r], 7), cor, "liso")
def ovelha(P, pasta):
    r = P.r; patas(P, .12, .20, .26, .035, "#3b332c"); P.add(bola(.23, .36, .22, 2, .08).t(T(0, .03, .42)), "#cfc4a6", "liso"); d = esfera(3).v; d = d[(d[:, 2] > -.35) & (r.random(len(d)) < .5)]; p = d * [.24, .37, .22] + [0, .03, .42]
    P.inst(bola(.052, .052, .046, 3, .35, 2), [T(*q) @ Rz(r.random() * 6) @ E(r.uniform(.85, 1.25)) for q in p + r.normal(0, .012, p.shape)], LA, "folha", var=.05)
    m = P.marca(); cor = ["#40372f", "#4a4038"]; P.add(bola(.075, .13, .08, 1).t(T(0, -.07, 0)), cor, "liso"); [P.add(bola(.055, .025, .02, 0, 0, 2).t(T(s * .10, .0, .01) @ Rz(-s * .4)), cor, "liso") for s in (-1, 1)]; P.add(bola(.075, .07, .06, 5, .3, 2).t(T(0, .02, .06)), LA, "folha"); P.move(T(0, -.37, .30 if pasta else .50) @ Rz(.4 if pasta else -.2) @ Rx(.5 if pasta else .1), m); P.add(bola(.045, .07, .06, 1, .2, 2).t(T(0, .42, .42)), LA, "folha")
for i in range(3):
    @peca_("dnd moderno", "ovelha_%d" % (i + 1), "ovelha", "Ovelha", "natureza", semente=3 + i)
    def _(P, i=i): ovelha(P, i != 1)
PELO = [("#8a5a38", None), ("#ece2cf", "#5b3b28"), ("#3f342d", None)] if CEN != "moderno" else [("#efe9dc", "#2e2a28"), ("#e6dcc8", None), ("#efe9dc", "#2e2a28")]
for i, (c1, c2) in enumerate(PELO):
    @peca_("dnd cthulhu moderno", "vaca_%d" % (i + 1), "vaca", "Vaca", "natureza", semente=5 + i * 3)
    def _(P, i=i, c1=c1, c2=c2):
        b = hexa(c2) / hexa(c1) if c2 else None; mal = (lambda v: np.where((ruido(v * 2.6 + i * 7.3, 4) > .02)[:, None], b, 1.)) if c2 else None; A = lambda m, q=c1: P.add(m, q, "liso", tinta=mal, var=.04)
        patas(P, .20, .42, .42, .055, c1); A(varre([(0, .72, .62), (0, .62, .64), (0, .42, .65), (0, .10, .62), (0, -.20, .64), (0, -.44, .67), (0, -.58, .68)], circ(1, 26), [.08, .23, .285, .305, .29, .25, .14]))
        m = P.marca(); A(tubo([(0, .22, -.02), (0, -.02, .10)], [.18, .13], 12)); A(bola(.12, .22, .12, 3, .03).t(T(0, -.16, .08))); P.add(bola(.09, .07, .08, 0, 0, 2).t(T(0, -.35, .04)), "#c9a08c" if c1 != "#3f342d" else "#5a4a42", "liso"); [P.add(bola(.10, .035, .03, 0, 0, 2).t(T(s * .19, -.02, .10) @ Rz(-s * .3)), c1, "liso") for s in (-1, 1)]; [P.add(tubo([(s * .09, -.04, .17), (s * .20, -.06, .24), (s * .20, -.14, .32)], [.032, .022, .008], 7), "#ddd0ae", "osso") for s in (-1, 1)]
        P.move(T(0, -.62, .78 if i == 1 else .46) @ Rz([.35, -.3, .0][i]) @ Rx(.15 if i == 1 else .55), m); P.add(tubo([(0, .66, .80), (.05, .78, .60), (.03, .80, .34)], [.03, .02, .035], 6), c2 or c1, "liso")
for i, c in enumerate((["#a8612f", "#96532a"], ["#e6dcc6", "#d8ccb2"], ["#3a332e", "#4a4038"])):
    @peca_("dnd cthulhu moderno", "galinha_%d" % (i + 1), "galinha", "Galinha", "natureza", semente=8 + i)
    def _(P, c=c):
        P.add(bola(.085, .13, .09, 1, .05, 3).t(T(0, 0, .15)), c, "liso"); P.add(bola(.045, .05, .055, 1, 0, 2).t(T(0, -.12, .25)), c, "liso"); P.add(revol([(.02, 0), (.001, .05)], 6), "#d8a23c", "liso", T(0, -.165, .245) @ Rx(math.pi / 2)); P.add(bola(.012, .035, .03, 0, 0, 2).t(T(0, -.12, .31)), "#c4392c", "liso")
        a = np.array([-.5, -.2, .1, .4]); D = uni(np.stack([np.sin(a) * .5, a * 0 + .8, a * 0 + .5], 1)); poe_folhas(P, np.tile([0, .10, .17], (4, 1)), D, uni(np.array([0, 0, 1.]) - D * D[:, 2:]), np.full(4, .13), np.full(4, .08), P.cores(c, 4) * .85, "fina", .3); [P.add(bola(.03, .085, .05, 0, 0, 2).t(T(s * .07, .02, .17)), c, "liso") for s in (-1, 1)]; [P.add(tubo([(s * .03, 0, .1), (s * .03, 0, 0)], .008, 4), "#d8a23c", "liso") for s in (-1, 1)]

# ================================================================ miudezas do sítio
@peca_("dnd cthulhu", "meda_1", "meda", "Meda de feno", "rua", medida=(1.9, 1.9), semente=4)
def meda(P): monte_feno(P, .92, 1.15, PALHA, 2600); P.add(cil(.04, 1.62, 7), MAD, "madeira"); P.add(revol([(.22, 1.08), (.10, 1.26), (.03, 1.34)], 12, .1), PALHA[1], "palha"); r = P.r; k = 60; a = r.random(k) * TAU; D = np.stack([np.cos(a), np.sin(a), a * 0], 1); poe_folhas(P, D * r.uniform(.80, .98, k)[:, None] + [0, 0, .03], D, np.tile([0, 0, 1.], (k, 1)), r.uniform(.15, .3, k), np.full(k, .05), P.cores(PALHA, k, .1), "fina", .5, acab="palha")
@peca_("dnd", "meda_2", "meda", "Meda de feno", "rua", medida=(1.6, 1.6), semente=9)
def _(P): meda(P)
@peca_("dnd cthulhu", "feixe_1", "feixe", "Feixes de trigo", "rua", semente=6)
def _(P):
    r = P.r
    for k in range(5):
        a = k / 5 * TAU; b = np.array([math.cos(a), math.sin(a), 0]); n = 46; f = r.uniform(0, TAU, n); q = np.sqrt(r.random(n)) * .07; o = b * .24 + np.stack([np.cos(f) * q, np.sin(f) * q, f * 0], 1); t = b * .05 + np.stack([np.cos(f) * q * 1.6, np.sin(f) * q * 1.6, f * 0 + r.uniform(.50, .62, n)], 1); D = t - o
        poe_folhas(P, o, uni(D), uni(b + [0, 0, .5] + r.normal(0, .3, (n, 3))), np.linalg.norm(D, axis=1), np.full(n, .10), P.cores(PALHA, n, .1), "fina", .5, acab="palha"); e = uni(D * [1, 1, .4] + b * r.uniform(-.1, .35, n)[:, None] + r.normal(0, .06, (n, 3))); poe_folhas(P, t, e, uni(np.array([0, 0, 1.]) - e * e[:, 2:]), r.uniform(.14, .22, n), np.full(n, .16), P.cores(OURO_, n, .1), "fina", .6, acab="palha")
@peca_("dnd cthulhu moderno", "espantalho_1", "espantalho", "Espantalho", "rua", semente=7)
def _(P):
    r = P.r; roupa = {"dnd": ("#8c4a34", "#5f6f52"), "cthulhu": ("#4c4640", "#38342f"), "moderno": ("#b8483a", "#4a6a94")}[CEN]; P.add(cil(.045, 1.5, 7), MAD, "madeira"); viga(P, (-.62, 0, 1.12), (.62, 0, 1.12), .06, .06, MAD); P.add(varre([(-.52, 0, 1.12), (0, -.01, 1.16), (.52, 0, 1.12)], circ(1, 10), [.09, .13, .10]), roupa[0], "tecido"); P.add(revol([(.24, .52), (.20, .80), (.16, 1.12), (.05, 1.18)], 14, .14, 2), roupa[0], "tecido"); P.add(revol([(.25, .30), (.21, .62)], 12, .16, 5), roupa[1], "tecido"); P.add(bola(.13, .13, .14, 2, .08).t(T(0, -.02, 1.32)), "#c9b184", "tecido")
    P.add(revol([(.30, 1.40), (.29, 1.42), (.14, 1.44), (.11, 1.58), (.001, 1.62)], 18, .10, 3), PALHA if CEN != "cthulhu" else "#3a332c", "palha"); n = 26
    for s in (-1, 1): a = r.normal(0, .5, n); D = uni(np.stack([s * np.cos(a), np.sin(a), a * 0 - .15], 1)); poe_folhas(P, np.tile([s * .52, 0, 1.12], (n, 1)), D, np.tile([0, 0, 1.], (n, 1)), r.uniform(.12, .22, n), np.full(n, .05), P.cores(PALHA, n, .1), "fina", .5, acab="palha")
@peca_("dnd cthulhu moderno", "cocho_1", "cocho", "Cocho", "rua", semente=2)
def _(P): P.add(extr([(-.8, -.26), (.8, -.26), (.8, .26), (-.8, .26)], .12, .20, .02), MAD, "madeira_velha"); [P.add(cubo(-.82, .82, s * .26 - .04, s * .26 + .04, .10, .42), MADC, "madeira_velha") for s in (-1, 1)]; [P.add(cubo(s * .80 - .04, s * .80 + .04, -.28, .28, .10, .42), MADC, "madeira_velha") for s in (-1, 1)]; P.add(cubo(-.76, .76, -.22, .22, .20, .34, .01), "#5f8f96", "agua"); [P.add(caixa(.10, .62, .14, .02), MAD, "madeira", T(x, 0, 0)) for x in (-.55, .55)]
@peca_("dnd", "colmeia_1", "colmeia", "Colmeias", "rua", semente=2)
def _(P):
    [viga(P, (-.95, y, .30), (.95, y, .30), .13, .06, MADC, "madeira_velha") for y in (-.13, .02, .17)]; [P.add(caixa(.10, .42, .28, .02), MAD, "madeira", T(x, 0, 0)) for x in (-.75, .75)]
    for k, x in enumerate((-.62, .02, .64)): [P.add(tubo([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, TAU, 17)], .045, 7), PALHA, "palha", T(x, .02, .37 + z)) for R, z in ((.22, 0), (.235, .07), (.225, .14), (.195, .21), (.15, .27), (.09, .32))]; P.add(bola(.21, .21, .33, k, .02).t(T(x, .02, .34)), PALHA[1], "palha"); P.add(bola(.05, .03, .035, 0, 0, 2).t(T(x, -.23, .40)), "#2c2018", "liso")
@peca_("dnd cthulhu", "lenha_1", "lenha", "Pilha de lenha", "rua", semente=4)
def _(P): lenha(P, 0, 0, 1.7, .75)
@peca_("dnd cthulhu", "saco_1", "saco", "Saco de farinha", "rua", semente=4)
def _(P): saco(P, 0, 0, 0, .28, ("#cdbb92", "#bfac82"))
@peca_("dnd", "carroFeno_1", "carroFeno", "Carro de feno", "rua", semente=6)
def _(P):
    tabuas(P, -.62, .62, -1.1, 1.1, .50, .2, .06, MADC, "madeira_velha", eixo="y"); [viga(P, (s * .66, -1.15, .56), (s * .66, 1.15, .56), .08, .12, MAD) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-.62, .66): roda_madeira(P, .42, T(s * .80, y, .42) @ Ry(math.pi / 2), MAD, 8)
    [viga(P, (s * .28, -1.1, .52), (s * .20, -2.0, .26), .07, .07, MADC) for s in (-1, 1)]; [viga(P, (s * .66, y, .56), (s * .78, y, 1.05), .06, .06, MAD) for s in (-1, 1) for y in (-1.0, 1.0)]; m = P.marca(); monte_feno(P, .78, .72, PALHA, 2200); P.move(T(0, 0, .52) @ E(.92, 1.42, 1), m); viga(P, (.2, .1, 1.18), (.9, 1.3, .5), .045, .045, MAD)
@peca_("dnd moderno cthulhu", "oratorio_1", "oratorio", "Oratório de estrada", "construcoes", semente=5)
def _(P):
    P.add(bloco(1.10, .95, .16, 3, .05, .2), PEDRA, "pedra_musgo"); P.add(bloco(.62, .50, .72, 7, .05, .15).t(T(0, .06, .14)), PEDRA, "pedra_musgo"); P.add(cubo(-.30, .30, -.18, .28, .84, 1.36), C.REBOCO, "concreto"); P.add(caixa(.36, .06, .38, .01), "#3a2c22", "liso", T(0, -.18, .90)); P.add(bola(.06, .05, .12, sub=2).t(T(0, -.22, 1.0)), "#e8d9b0", "ouro"); P.add(bola(.03, sub=2).t(T(.10, -.23, .94)), "#ffc45a", "luz", brilho=.9)
    m = P.marca(); telhado_duas_aguas(P, .86, .92, 1.30, 1.66, eixo="y", cobre=C.tl(C.BARRO if CEN != "cthulhu" else PEDRA, "escama", "telha", .16, .17), oitao=MAD, corpo=False); P.move(T(0, .04, 0), m); m = P.marca(); flores(P, .26, 9, [["#d8574a", "#e8d9b0"], ["#e7c04c", "#8a5fa8"]], (.05, .08)); capim(P, 26, .30, .18, ["#6a7f3a", "#5b7033"], .04, .7); P.move(T(.0, -.52, .05) @ E(1.4, .7, .7), m)
@peca_("dnd cthulhu moderno", "legua_1", "legua", "Marco de légua", "rua", semente=5)
def _(P): P.add(extr([(-.20, 0), (.20, 0), (.20, .62), (.10, .78), (-.10, .78), (-.20, .62)], -.11, .11, .03), PEDRA, "pedra_musgo", Rx(math.pi / 2 - .10)); [viga(P, (-.10, -.12 + k * .012, .56 - k * .10), (.10, -.12 + k * .012, .56 - k * .10), .022, .03, "#4f4a42", "liso", 0) for k in range(3)]; capim(P, 22, .26, .20, ["#6a7f3a", "#7c8c42"], .04, .7)
@peca_("dnd cthulhu", "placa_1", "placa", "Placa de encruzilhada", "rua", semente=5)
def _(P):
    P.add(cil(.06, 1.55, 8, .02, irr=.1), MAD, "madeira")
    for z, a, L in ((1.30, .25, .86), (1.06, 2.75, .74)): m = P.marca(); P.add(extr([(0, -.12), (L - .14, -.12), (L, 0), (L - .14, .12), (0, .12)], -.02, .03, .01), MADC, "madeira_velha", Rx(1.0)); viga(P, (.12, -.04, .05), (L - .2, -.04, .05), .03, .02, "#4a3424", "liso", 0); P.move(T(0, 0, z) @ Rz(a), m)
    capim(P, 24, .22, .22, ["#6a7f3a", "#7c8c42"], .04, .7); [P.add(pedra(.10, .09, .07, k, 9, .1, 3).t(T(math.cos(k * 2) * .16, math.sin(k * 2) * .16, .03)), PEDRA, "pedra_musgo") for k in range(4)]

# ================================================================ celeiros
@peca_("dnd", "celeiroPalha_1", "celeiroPalha", "Celeiro", "construcoes", medida=(5.6, 6.4), semente=12)
def celeiro(P, eixo="y"):
    L, W, h, z1 = 5.6, 4.6, 1.35, 3.2; m = P.marca(); C.corpo(P, W, L, h, "tabua", porta=None, base_=.3, vazio=(0, 1, 2, 3)); C.telhado(P, L, W, h, z1, eixo="y", cobre=C.pl, cor=MADC, acab="madeira_velha", cumeeira_=False, aba=.38)
    a = L / 2 + .40; P.add(tubo([(0, -a, z1 + .04), (0, 0, z1 + .08), (0, a, z1 + .04)], .17, 10), PALHA, "palha"); [viga(P, (-.20, y, z1 + .14), (.20, y + .02, z1 + .14), .06, .05, MAD) for y in np.arange(-a + .3, a, .55)]
    yf = -L / 2 - .04
    for s in (-1, 1):
        for k in range(4): P.add(caixa(.20, .06, 1.22, .01), MAD, "madeira_velha", T(s * (.12 + k * .21), yf - .04, .03), .12)
        viga(P, (s * .06, yf - .10, .25), (s * .82, yf - .10, 1.10), .08, .05, MADC, onda=0)
    P.add(extr([(-1.2, 0), (1.2, 0), (1.0, -.62), (-1.0, -.62)], 0, .05, .02), TERRA, "terra", T(0, yf, 0)); n = 60; r = P.r; a = r.random(n) * TAU; poe_folhas(P, np.stack([r.normal(0, .6, n), yf - .3 + r.normal(0, .16, n), np.full(n, .07)], 1), np.stack([np.cos(a), np.sin(a), a * 0], 1), np.tile([0, 0, 1.], (n, 1)), r.uniform(.14, .28, n), np.full(n, .04), P.cores(PALHA, n, .1), "fina", .5, acab="palha"); C.cede(P, .10, .05, m)
@peca_("cthulhu", "celeiroVelho_1", "celeiroVelho", "Celeiro velho", "construcoes", medida=(5.8, 6.6), semente=14)
def _(P):
    L, W, h = 5.8, 4.8, 1.5; T0 = ["#6d5a50", "#5f4e46", "#7b675b", "#544540"]; P.add(cubo(-W / 2, W / 2, -L / 2, L / 2, 0, h), T0, "madeira_velha")
    for i in range(4):
        def f(Q):
            for k in range(int(Q / .22)):
                if P.r.random() < .06: P.add(caixa(.2, .03, h, .0), "#17130f", "liso", T(-Q / 2 + (k + .5) * .22, -.01, 0)); continue
                P.add(caixa(.20, .06, h * P.r.uniform(.94, 1.0), .012), T0, "madeira_velha", T(-Q / 2 + (k + .5) * .22, -.02, 0) @ Ry(P.r.normal(0, .012)), .16)
        C.lado(P, i, W, L, f)
    m = P.marca(); telhado_gambrel(P, L + .5, W + .5, h - .05, h + 1.25, h + 1.95, cobre=C.tl(["#5a5753", "#6a6660", "#4c4a47", "#77706a"], "chata", "madeira_velha", .26, .34, falta=.10, jit=.09), oitao=T0); P.move(Rz(math.pi / 2), m)
    for s in (-1, 1): P.add(caixa(.95, .07, 1.30, .01), T0, "madeira_velha", T(s * .55 + (.22 if s > 0 else 0), -L / 2 - .10, .02) @ Rz(.18 if s > 0 else 0)); viga(P, (s * .15, -L / 2 - .17, .2), (s * .95, -L / 2 - .17, 1.2), .09, .05, CINZA, onda=0)
    P.add(cil(.95, 2.9, 20, .02), T0, "madeira_velha", T(W / 2 + .75, L / 2 - 1.2, 0)); [P.add(revol([(.97, z), (.99, z + .03), (.97, z + .06)], 20, tampa=False), "#4a3c34", "ferro", T(W / 2 + .75, L / 2 - 1.2, 0)) for z in np.arange(.3, 2.8, .42)]; P.add(revol([(1.02, 2.88), (.70, 3.28), (.001, 3.55)], 18, .03), CINZA, "chapa", T(W / 2 + .75, L / 2 - 1.2, 0)); C.cede(P, .16, .09)
@peca_("cthulhu", "moinhoMorto_1", "moinhoMorto", "Moinho abandonado", "construcoes", medida=(6, 6), semente=8)
def _(P):
    r = P.r; T0 = ["#6d6458", "#5f574d", "#7c7266", "#524b43"]; anel_pedra(P, 1.75, 0, 20, .5, .55, PEDRA, "pedra_musgo"); P.add(cil(1.65, .5, 26), PEDRA[1], "pedra")
    for k in range(20):
        if k in (4, 5, 13): continue
        a = k / 20 * TAU; d = np.array([math.cos(a), math.sin(a), 0]); viga(P, d * 1.60 + [0, 0, .5], d * 1.12 + [0, 0, 2.3 * r.uniform(.9, 1.03)], .48, .08, T0, "madeira_velha")
    P.add(cil(1.0, 1.7, 18), "#1e1a17", "liso", T(0, 0, .4)); cone_telhas(P, 1.35, 2.2, 3.05, .26, .30, "chata", CINZA, "madeira_velha", falta=.22, jit=.09); m = P.marca(); P.add(cil(.10, .9, 10), MAD, "madeira", T(0, -.5, 0) @ Rx(math.pi / 2))
    for k in range(4):
        a = k * math.pi / 2 + .5; R = 2.75 if k != 2 else 1.4; b = np.array([math.cos(a), 0, math.sin(a)]); l = np.array([-math.sin(a), 0, math.cos(a)]); o = np.array([0, -.95, 0]); viga(P, o, o + b * R, .10, .10, MAD)
        for q in np.arange(.6, R, .30): viga(P, o + b * q, o + b * q + l * (.55 if r.random() > .25 else .22), .045, .045, T0)
        viga(P, o + b * .6 + l * .55, o + b * (R * .8) + l * .55, .05, .05, T0)
    P.move(T(0, -.35, 2.45) @ Rx(-1.05), m); [viga(P, (r.uniform(-2.2, 2.2), r.uniform(-2.4, -1.9), .06), (r.uniform(-2.2, 2.2), r.uniform(-2.4, -1.9), .10), .14, .05, T0, "madeira_velha") for _ in range(6)]

# ================================================================ cyberpunk e moderno
for i in range(2):
    @peca_("cyberpunk moderno", "estufa_%d" % (i + 1), "estufa", "Estufa", "construcoes", semente=15 + i * 6)
    def _(P, i=i):
        P.centra = False; ne = CEN == "cyberpunk"; r = P.r; H, L = .95, 7.7; f = lambda X, Y: (X, Y * 1.72, .32 + H * np.sqrt(np.clip(1 - Y ** 2, 0, 1)))
        P.add(cubo(-L / 2, L / 2, -1.76, 1.76, 0, .34, .02), "#5b616b" if ne else "#c9c4b6", "concreto"); n = 11; u = np.linspace(0, math.pi, 15)
        for k in range(n):
            x0 = -L / 2 + k * L / n; x1 = x0 + L / n; luz = ne and (k * 5 + i * 3) % 11 not in (2, 7); P.add(grade(x0 + .03, x1 - .03, -1, 1, 3, 22, f), ("#d06ac0" if luz else "#4c4a66") if ne else ["#dfe6e2", "#d3dcd8", "#e8edea"], "vidro", brilho=.30 if luz else 0, var=.05)
            for y in (-1.05, -.55, 0, .55, 1.05):       # as fileiras de planta aparecem pela cobertura
                z = .32 + H * math.sqrt(max(0, 1 - (y / 1.72) ** 2)); P.add(caixa(L / n * .82, .20, .012, .004), "#5b8a5a" if ne else "#a3c08a", "liso", T((x0 + x1) / 2, y, z + .002) @ Rx(-math.asin(max(-1, min(1, y / 1.72))) * .52), var=.14)
        for k in range(n + 1): x = -L / 2 + k * L / n; P.add(tubo(np.stack([u * 0 + x, 1.74 * np.cos(u), .32 + (H + .02) * np.sin(u)], 1), .035, 6), "#8b929c" if ne else "#aeb4b4", "metal")
        viga(P, (-L / 2, 0, .34 + H), (L / 2, 0, .34 + H), .16, .07, "#6d7480" if ne else "#b9bfbe", "metal", onda=0)
        for s in (-1, 1): P.add(extr([(1.70 * math.cos(a), H * math.sin(a)) for a in u], -.03, .03, 0), "#6a5a86" if ne else "#cdd6d2", "vidro", T(s * L / 2, 0, .32) @ Rz(math.pi / 2) @ Rx(math.pi / 2)); P.add(caixa(.08, .72, .95, .01), "#3c424c" if ne else "#8fa6a0", "metal", T(s * (L / 2 + .04), 0, .02))
        if ne: P.add(caixa(.5, .5, .32, .03), "#59606a", "chapa", T(-L / 2 + .8, 0, .36 + H)); P.add(cil(.17, .03, 14), "#2a2f36", "ferro", T(-L / 2 + .8, 0, .68 + H)); P.add(tubo([(-L / 2, 1.9, .10), (L / 2, 1.9, .10)], .06, 7), "#7a818c", "metal")
@peca_("cyberpunk", "galpaoAgro_1", "galpaoAgro", "Galpão de colheita", "construcoes", medida=(5.6, 6.6), semente=6)
def _(P):
    W, L, h = 5.2, 6.2, 1.9; T0 = ["#59616d", "#4e5560", "#656d79"]; P.add(cubo(-W / 2, W / 2, -L / 2, L / 2, 0, h), T0, "chapa"); u = lambda Y: h + .95 * np.sqrt(np.clip(1 - (Y / (W / 2 + .12)) ** 2, 0, 1)) * .72
    for k in range(26): y = -L / 2 - .1 + (k + .5) * (L + .2) / 26; P.add(grade(-W / 2 - .1, W / 2 + .1, y - .115, y + .115, 26, 4, lambda X, Y, y=y: (X, Y, u(X) + .035 * np.cos((Y - y) * 27))), T0 if k % 9 != 4 else ["#8f5a3c", "#7c4e36"], "chapa", var=.10)
    for y in (-1.6, .2, 2.0): P.add(caixa(.9, .9, .34, .03), "#454c57", "chapa", T(0, y, h + .66)); P.add(cil(.32, .03, 18), "#20242a", "ferro", T(0, y, h + 1.0)); P.add(cil(.11, .05, 12), "#5a616c", "metal", T(0, y, h + 1.02))
    for s in (-1, 1): P.add(cubo(s * 1.75 - .07, s * 1.75 + .07, -L / 2, L / 2, u(1.75) + .02, u(1.75) + .07, 0), "#7dffc0", "luz", brilho=.55)
    P.add(caixa(3.0, .08, 1.55, .01), "#2c3139", "chapa", T(0, -L / 2 - .03, 0)); [P.add(caixa(2.9, .05, .03, .002), "#565d68", "metal", T(0, -L / 2 - .09, .2 + k * .22)) for k in range(6)]; P.add(caixa(3.1, .10, .08, .01), "#ff9d3c", "luz", T(0, -L / 2 - .08, 1.62), brilho=.9); [P.add(cil(.12, .5, 10), "#d8a23c", "pintura", T(s * 1.75, -L / 2 - .3, 0)) for s in (-1, 1)]
@peca_("moderno", "capelaRoca_1", "capelaRoca", "Capela", "construcoes", medida=(4.6, 7.0), semente=6)
def _(P):
    BR = ["#efe9da", "#e6dfcd", "#f5f0e4"]; W, L, h = 3.6, 5.4, 1.75; P.add(cubo(-W / 2, W / 2, -L / 2, L / 2, 0, h), BR, "concreto"); P.add(cubo(-W / 2 - .04, W / 2 + .04, -L / 2 - .04, L / 2 + .04, 0, .30), "#4f7fae", "pintura"); C.telhado(P, L, W, h, 3.0, eixo="y", cobre=C.tl(C.BARRO, "escama", "telha", .28, .34), tons=C.BARRO, cor=BR, acab="liso", oit=["#4f7fae"], aba=.26)
    m = P.marca(); P.add(extr([(-W / 2 - .10, 0), (W / 2 + .10, 0), (W / 2 + .10, 1.9), (.9, 2.5), (.55, 3.25), (0, 3.55), (-.55, 3.25), (-.9, 2.5), (-W / 2 - .10, 1.9)], -.14, .14, .02), BR, "concreto", Rx(math.pi / 2)); P.add(caixa(.9, .10, 1.25, .02), "#3f6f9c", "madeira", T(0, -.16, 0)); [P.add(caixa(.42, .06, .62, .01), "#8fb4c8", "vidro", T(s * 1.1, -.15, .85)) for s in (-1, 1)]; P.add(cil(.20, .05, 18), "#c9a04a", "ouro", T(0, -.16, 2.75) @ Rx(math.pi / 2)); viga(P, (0, 0, 3.5), (0, 0, 4.1), .07, .07, "#5b4634"); viga(P, (-.2, 0, 3.86), (.2, 0, 3.86), .07, .07, "#5b4634"); P.move(T(0, -L / 2 - .10, 0), m)
    P.add(caixa(1.7, .8, .10, .02), "#b9b4a6", "concreto", T(0, -L / 2 - .60, 0)); [vao_ for vao_ in ()]; [C.lado(P, i, W, L, lambda Q: [P.add(caixa(.44, .06, .72, .01), "#8fb4c8", "vidro", T(x, -.02, .72)) for x in (-1.6, 0, 1.6)]) for i in (1, 3)]
@peca_("moderno", "outdoor_1", "outdoor", "Outdoor", "rua", semente=4)
def _(P):
    [viga(P, (x, .12, 0), (x, .12, 2.7), .13, .13, "#7a8086", "metal", 0) for x in (-1.5, 0, 1.5)]; [viga(P, (x, .85, 0), (x, .14, 1.9), .09, .09, "#7a8086", "metal", 0) for x in (-1.5, 0, 1.5)]; m = P.marca(); P.add(caixa(4.4, .10, 1.9, .02), "#e9e4d6", "pintura"); P.add(caixa(4.2, .03, .75, .002), "#7fae5a", "pintura", T(0, -.06, .08)); P.add(caixa(4.2, .03, .92, .002), "#9fcfe6", "pintura", T(0, -.06, .84)); P.add(cil(.30, .03, 22), "#f0c24a", "pintura", T(1.1, -.09, 1.22) @ Rx(math.pi / 2)); [P.add(caixa(1.5 - k * .4, .03, .13, .002), "#ffffff", "pintura", T(-.95 - k * .2, -.09, 1.36 - k * .24)) for k in range(2)]; P.move(T(0, 0, .95) @ Rx(-.42), m)

if __name__ == "__main__": roda("campo")
