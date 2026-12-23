# Peças da fase 4: tavernas, lagos, subterrâneos e os quatro ambientes (neve, deserto, selva e vulcão).
# Cada receitas_*.py chama lugares.registra(cenário) no fim, para a ordem das peças antigas não mudar.
from formas import *
from objetos import *
from maquinas import cx, cano, neon, palmeira, ventoinha, poca, carro

# madeira, madeira escura, pedra, metal, acabamento da madeira, acabamento da pedra
EST = dict(dnd=(MADC, MAD, PEDRAQ, FERRO, "madeira", "pedra"),
           cthulhu=(["#6f4a33", "#614029", "#7c553b"], ["#4a3226", "#3f2a20", "#553a2c"], ["#7f857a", "#70766c", "#8d9286"], "#55565a", "madeira", "pedra_musgo"),
           cyberpunk=(["#59616e", "#4d5561", "#67707d"], ["#2f3540", "#282e38"], ["#5d6470", "#525966", "#6a717d"], "#77818e", "chapa", "concreto"),
           moderno=(["#b98750", "#a87843", "#c9965d"], ["#7b5433", "#6c492c"], ["#b9b4a6", "#a8a396", "#c7c2b5"], "#8d939a", "madeira", "concreto"))
GARRAFAS = ["#3f7a4a", "#8a4a2c", "#c9a24c", "#5a7f8f", "#7a3040", "#d8d0b0", "#4a5a30"]

def garrafa(P, x, y, z, cor, k=1.):
    P.add(revol([(.050 * k, 0), (.055 * k, .13 * k), (.022 * k, .19 * k), (.022 * k, .26 * k)], 12), cor, "vidro", T(x, y, z), reflexo=.8)
def garrafas(P, x0, x1, y, z, n, k=1.):
    for i in range(n): garrafa(P, x0 + (x1 - x0) * (i + .5) / n + P.r.normal(0, .012), y + P.r.normal(0, .02), z, GARRAFAS[int(P.r.integers(len(GARRAFAS)))], k * P.r.uniform(.85, 1.15))

# ---------------------------------------------------------------- taverna
def balcao_bar(P, c):
    A, B, S, F, m, _ = EST[c]
    for i in range(12): P.add(caixa(.23, .60, .60, .02), P.cores(B, 1, .10)[0], m, T(-1.32 + i * .24, .10, 0))
    viga(P, (-1.5, .06, .64), (1.5, .06, .64), .80, .09, A, m, .008); viga(P, (-1.48, -.36, .22), (1.48, -.36, .22), .05, .05, F, "ferro", 0)
    for x, y in ((-1.05, -.10), (-.35, .02), (.22, -.12), (1.12, -.04)): caneca(P, x, y, .685)
    garrafas(P, -.95, -.35, .30, .685, 4); prato(P, .62, .10, .685, comida=True); vela(P, .92, .28, .685); m0 = P.marca(); barril(P, .19, .30, A, F, m, 10); P.move(T(1.24, .26, .67), m0)
def banqueta(P, c):
    A, B, S, F, m, _ = EST[c]; cor = dict(dnd=A, cthulhu=["#6f2f2a"], cyberpunk=["#8a3a56"], moderno=["#b23b34"])[c]
    for a in (.785, 2.36, 3.93, 5.50): P.add(tubo([(math.cos(a) * .23, math.sin(a) * .23, 0), (math.cos(a) * .14, math.sin(a) * .14, .42)], .028, 7), B if c == "dnd" else F, m if c == "dnd" else "ferro")
    P.add(cil(.225, .09, 24, .035), cor, m if c == "dnd" else "tecido", T(0, 0, .42))
def mesa_redonda(P, c):
    A, B, S, F, m, _ = EST[c]; P.add(cil(.12, .46, 12), B, m); [P.add(caixa(.62, .12, .08, .02), B, m, Rz(a)) for a in (.4, 1.97)]
    m0 = P.marca(); n = 6; R = .72
    for i in range(n):
        x = -R + (i + .5) * 2 * R / n; h = math.sqrt(max(.02, R * R - x * x)); P.add(caixa(2 * R / n * .96, 2 * h, .07, .015), P.cores(A, 1, .10)[0], m, T(x, 0, .46))
    P.add(revol([(R - .05, .455), (R + .015, .465), (R + .015, .525), (R - .05, .535)], 40, tampa=False), B, m)
    caneca(P, .32, .22, .535); caneca(P, -.40, .10, .535); prato(P, -.05, -.38, .535, comida=c != "cthulhu")
    if c == "cthulhu": [P.add(caixa(.09, .13, .006, .001), "#e6dfc4", "liso", T(x, y, .54) @ Rz(a)) for x, y, a in ((.05, .05, .2), (.12, .03, .5), (-.02, .12, -.3), (.30, -.18, 1.1), (.24, -.22, .8))]
    else: vela(P, .02, .04, .535)
def adega(P, c):
    A, B, S, F, m, _ = EST[c]; L = 2.0; P.add(cubo(-L / 2, L / 2, .18, .28, 0, 1.25), B, m)
    for x in (-L / 2 + .03, 0, L / 2 - .03): P.add(cubo(x - .03, x + .03, -.10, .26, 0, 1.28), A, m)
    for k, (z, y) in enumerate(((.30, -.06), (.72, .02), (1.10, .10))): P.add(cubo(-L / 2, L / 2, y - .13, .24, z - .045, z), A, m); garrafas(P, -L / 2 + .08, L / 2 - .08, y - .03, z, 13, .95)
def sinuca(P, c):
    A, B, S, F, m, _ = EST[c]; W, C = 1.7, 3.0; pano_ = dict(dnd="#2f6b45", cthulhu="#2c5a40", cyberpunk="#38307a", moderno="#2f7d58")[c]
    P.add(caixa(W, C, .16, .04), B, m, T(0, 0, .40)); [P.add(caixa(.16, .16, .42, .02), B, m, T(x, y, 0)) for x in (-.68, .68) for y in (-1.3, 1.3)]
    P.add(caixa(W - .24, C - .24, .02, .003), pano_, "tecido", T(0, 0, .555))
    for s in (-1, 1): P.add(caixa(.13, C, .10, .025), A, m, T(s * (W / 2 - .065), 0, .54)); P.add(caixa(W, .13, .10, .025), A, m, T(0, s * (C / 2 - .065), .54))
    [P.add(cil(.085, .012, 18, .001), "#14110f", "liso", T(x, y, .635)) for x in (-.72, .72) for y in (-1.37, 0, 1.37)]
    cor = ["#d8b23a", "#b23b34", "#2f5fa8", "#6a3a8a", "#d0702c", "#2f7a4a", "#7a2a2a", "#1c1c20", "#e8e2d0"]; k = 0
    for i in range(4):
        for j in range(i + 1): P.add(bola(.055, sub=2).t(T((j - i / 2) * .125, .62 + i * .11, .62)), cor[k % 9], "vidro", reflexo=.7); k += 1
    P.add(bola(.055, sub=2).t(T(.08, -.72, .62)), "#f0ead8", "vidro", reflexo=.7); P.add(tubo([(.30, -1.62, .74), (.10, -.85, .66)], [.022, .012], 7), "#c79a5c", "madeira")
def lareira_pedra(P):
    P.add(bloco(1.84, .60, .08, 2, .04, .2), PEDRAQ, "pedra"); [fiada(P, s * .68 - .22, s * .68 + .22, .06, z, .44, .46, .24, PEDRAQ, "pedra") for s in (-1, 1) for z in (.06, .30, .54)]
    P.add(cubo(-.48, .48, .16, .32, 0, .78), "#241d19", "pedra"); viga(P, (-.95, .16, .84), (.95, .16, .84), .36, .12, MAD)
    lenha(P, 0, -.02, .7, .22); chamas(P, 0, .0, .22, .30, .42, 14); brasas(P, 0, -.05, .10, .30, 18); caneca(P, -.62, .18, .90); vela(P, .66, .18, .90)

# ---------------------------------------------------------------- lago
def pier_novo(P, c):
    A = dict(dnd=MADC, moderno=["#a98d68", "#9b805d", "#b69a74"])[c]; n = 13
    for x in (-.7, .7): P.add(caixa(3.0, .16, .16, .001), MAD, "madeira_velha", T(x, 0, .10) @ Rz(math.pi / 2))
    for i in range(n): P.add(caixa(1.86 + P.r.uniform(-.04, .08), 3 / n * .94, .07, .018, 6, .010, i), A, "madeira", T(P.r.normal(0, .015), -1.5 + (i + .5) * 3 / n, .26) @ Rz(P.r.normal(0, .006)), .12)
    for s in (-1, 1):
        for y in (-.75, .75): P.add(cil(.11, .60, 12, .04, irr=.08, s=int(y * 9) + s), MAD, "casca" if c == "dnd" else "madeira", T(s * .88, y, 0))
def nenufar(P, flor):
    r = P.r
    for x, y, R in ((-.28, .16, .30), (.22, .30, .24), (.30, -.20, .32), (-.16, -.32, .22), (.02, .02, .17)):
        a = r.uniform(0, TAU); t = np.linspace(a + .28, a + TAU - .28, 26); P.add(extr([(0, 0)] + [(math.cos(q) * R, math.sin(q) * R) for q in t], 0, .018, .006), P.cores(["#5d8a45", "#6d9a4c", "#4f7a40"], 1, .08)[0], "folha", T(x, y, .01))
    for k, n in ((.13, 9), (.08, 6)):
        for i in range(n): a = i / n * TAU + k * 9; P.add(bola(.030, k * .62, .022, 0, 0, 2).t(T(.30, -.20, .05 + .05 * (.13 - k) * 12) @ Rz(a) @ T(0, k * .6, 0) @ Rx(.45)), flor, "liso")
    P.add(bola(.035, sub=2).t(T(.30, -.20, .10)), "#e7c04c", "liso")
def bote(P):
    casco(P, 1.25, 3.0, .46, ["#d9d4c4", "#c9c4b4"], ["#b98750"], proa_dupla=False, n=4); [tabuas(P, -.50, .50, y - .14, y + .14, .30, .14, .05, ["#b98750"], "madeira") for y in (-.7, .25)]; remo(P, (-.75, -.6, .42), (-.25, 1.1, .46), ["#c9965d"]); remo(P, (.75, -.6, .42), (.28, 1.1, .46), ["#c9965d"])

# ---------------------------------------------------------------- subterrâneo
def estalagmite(P, R, H, n, tons, acab="pedra"):
    r = P.r
    for i in range(n):
        d = 0 if i == 0 else R * r.uniform(.42, .72); a = i * 2.4 + r.uniform(-.3, .3); k = 1 if i == 0 else r.uniform(.35, .62); q = R * .52 * k; h = H * k
        P.add(revol([(q * 1.25, -.02), (q, .10 * h), (q * .72, .34 * h), (q * .60, .46 * h), (q * .36, .74 * h), (q * .14, .95 * h), (.001, h)], 14, .28, int(r.integers(999))), tons, acab, T(math.cos(a) * d, math.sin(a) * d, 0) @ Rx(r.normal(0, .05)) @ Ry(r.normal(0, .05)))
def cristal(P, R, H, n, tons, brilho):
    r = P.r; P.add(pedra(R * .62, R * .55, .16, 4, 10, .1, 3), ["#5c5a5e", "#4c4b52"], "pedra")
    for i in range(n):
        a = i / n * TAU * 1.62; inc = .12 if i == 0 else r.uniform(.35, .75); h = H * (1 if i == 0 else r.uniform(.45, .80)); w = R * (.23 if i == 0 else r.uniform(.12, .19))
        P.add(revol([(w * .82, 0), (w, h * .72), (.001, h)], 6).duro(), tons[i % len(tons)], "vidro", Rz(a) @ T(0 if i == 0 else R * .20, 0, .06) @ Ry(inc), brilho=brilho, reflexo=1.)
def cogumelao(P, R, tons, luz):
    for x, y, h, q in ((0, .05, .95, .46), (.48, -.25, .60, .28), (-.42, -.30, .46, .24), (-.40, .40, .32, .17), (.38, .42, .26, .14)):
        x, y = x * R, y * R; m = P.marca(); cogumelo(P, x, y, h, q, tons)
        for i in range(8): a = i * 2.4; d = q * (.14 + .10 * i); P.add(bola(q * .11, q * .11, q * .06, 0, 0, 1).t(T(x + math.cos(a) * d, y + math.sin(a) * d, h + q * .6 * (1 - (d / q) ** 2) + .01)), luz, "luz", brilho=.95)
def trilho(P):
    for i in range(6): cx(P, 0, -1.5 + (i + .5) * .5, 0, 1.9, .20, .06, ["#4a4038", "#3f372f"], "madeira_velha", .015)
    for s in (-1, 1): cx(P, s * .62, 0, .05, .09, 3.0, .07, "#8b929c", "metal", .012); cx(P, s * .62, 0, .03, .20, 3.0, .03, "#565c66", "ferro", .008)
def vagao(P):
    W, C = 2.3, 7.4; P.add(caixa(W, C, 1.0, .18), "#66717e", "lataria_suja", T(0, 0, .2)); P.add(caixa(W - .34, C - .30, .12, .05), "#4d5661", "chapa", T(0, 0, 1.19))
    for s in (-1, 1):
        neon(P, [(s * (W / 2 - .03), -C / 2 + .4, 1.0), (s * (W / 2 - .03), C / 2 - .4, 1.0)], .026, "#ff8a2a")
        for i in range(6): cx(P, s * (W / 2 - .05), -2.95 + i * 1.18, .72, .12, .80, .30, "#ffd98a" if i % 3 else "#2a313c", "luz" if i % 3 else "vidro", .02, brilho=.45 if i % 3 else 0)
    for y in (-2.4, 0, 2.4): cx(P, 0, y, 1.29, 1.25, 1.15, .16, "#6f7a87", "chapa", .04); ventoinha(P, -.28, y, 1.45, .24); ventoinha(P, .28, y, 1.45, .24)
    for y in (-1.2, 1.2): cx(P, .1, y, 1.29, .7, .5, .05, "#7a5038", "ferro", .01)
    for s in (-1, 1): cx(P, 0, s * (C / 2 - .02), .72, 1.5, .10, .34, "#1c2733", "vidro", .03); [cx(P, q * .82, s * (C / 2 + .01), .5, .22, .08, .14, "#fff0c8" if s < 0 else "#ff4a3a", "luz", .02, brilho=1.) for q in (-1, 1)]
def catraca(P):
    cx(P, -.42, 0, 0, .34, 1.1, .72, "#59616e", "chapa", .04); cx(P, .42, 0, 0, .34, 1.1, .72, "#59616e", "chapa", .04); cx(P, -.42, -.30, .72, .20, .26, .02, "#5aff9a", "luz", .004, brilho=.9); cx(P, .42, -.30, .72, .20, .26, .02, "#ff5a4a", "luz", .004, brilho=.9)
    [P.add(tubo([(-.26, .05, .52), (-.26 + .42 * math.cos(a), .05 + .30 * math.sin(a), .52)], .026, 8), "#aab4bf", "metal") for a in (0, 2.09, 4.19)]
def beliche(P):
    F = "#5f6a5a"
    for x in (-.52, .52):
        for y in (-1.0, 1.0): P.add(tubo([(x, y, 0), (x, y, 1.45)], .035, 8), F, "ferro")
    cx(P, 0, 0, 1.02, 1.02, 1.98, .14, "#8d9480", "tecido", .05); cx(P, 0, -.28, 1.13, .98, 1.38, .07, "#66724f", "tecido", .03); cx(P, 0, .70, 1.14, .66, .36, .10, "#dcd8c8", "tecido", .05)
    for s in (-1, 1): P.add(tubo([(s * .52, -1, 1.38), (s * .52, 1, 1.38)], .024, 8), F, "ferro")
    [P.add(tubo([(.52, -.95, .25 + i * .28), (.70, -.95, .25 + i * .28)], .02, 6), F, "ferro") for i in range(4)]
def gerador(P):
    cx(P, 0, 0, 0, 1.7, 1.0, .12, "#3d4238", "ferro", .03); cx(P, -.22, 0, .12, 1.1, .84, .62, "#7c8a4e", "lataria_suja", .05); cx(P, .58, 0, .12, .42, .74, .5, "#4d5348", "ferro", .04); ventoinha(P, -.45, 0, .74, .26); [cx(P, -.02 + i * .07, 0, .74, .03, .6, .05, "#4b5238", "ferro", .005) for i in range(5)]
    cano(P, [(.58, .20, .6), (.58, .20, .95), (.58, .46, .95)], .06); cx(P, .58, -.14, .62, .26, .20, .05, "#23282c", "chapa", .01); [P.add(bola(.028, sub=2).t(T(.50 + i * .08, -.14, .68)), c, "luz", brilho=1.) for i, c in enumerate(("#6aff7a", "#ffb03a", "#ff4a3a"))]
def mantimentos(P):
    F = "#7d848a"; r = P.r
    for x in (-.96, 0, .96): [P.add(cubo(x - .03, x + .03, y - .03, y + .03, 0, 1.3), F, "ferro") for y in (-.18, .22)]
    for z, y in ((.35, -.04), (.80, .02), (1.24, .06)):
        P.add(cubo(-1, 1, y - .20, .26, z - .03, z), F, "chapa"); x = -.92
        while x < .80:
            w = r.uniform(.16, .30); t = r.random()
            if t < .5: cx(P, x + w / 2, y + .02, z, w * .94, .26, r.uniform(.14, .24), ["#a88a5c", "#8f7348", "#6e7a52", "#b9b4a6"][int(r.integers(4))], "tecido", .015)
            else: [P.add(cil(.055, .16, 14, .01), ["#b23b34", "#d8b23a", "#3f7a4a", "#c9ccd0"][int(r.integers(4))], "metal", T(x + .07 + q * .12, y + dy, z)) for q in range(max(1, int(w / .12))) for dy in (-.05, .08)]
            x += w + .03
def painel(P):
    cx(P, 0, .12, 0, 2.2, .56, .70, "#6b7468", "chapa", .04); m = P.marca(); cx(P, 0, 0, 0, 2.1, .46, .06, "#3a413c", "chapa", .02)
    for x, c in ((-.72, "#6aff9a"), (0, "#ffcf6a"), (.72, "#6aff9a")): cx(P, x, .07, .06, .52, .24, .012, c, "luz", .004, brilho=.55); [cx(P, x - .2 + i * .1, .07 + .06 * math.sin(i * 1.7 + x), .072, .06, .02, .004, "#12301c", "liso", .001) for i in range(5)]
    [P.add(bola(.022, sub=2).t(T(-.95 + i * .127, -.14, .075)), ("#ff4a3a", "#e8e2d0", "#ffb03a")[i % 3], "luz" if i % 3 == 0 else "liso", brilho=.8 if i % 3 == 0 else 0) for i in range(16)]; P.move(T(0, .06, .70) @ Rx(.16), m)

# ---------------------------------------------------------------- ambientes
CACTO = ["#6f8f55", "#64844d", "#7d9a5e"]
def gomo(P, cam, r, n=9, tons=CACTO):
    """Braço de cacto com nervuras e espinhos claros."""
    c = np.asarray(cam, float); P.add(tubo(c, np.concatenate([[r * .9], np.full(len(c) - 2, r), [r * .55]]), n * 2).func(lambda v: v), tons, "folha"); P.add(bola(r * .62, r * .62, r * .5, 2, 0, 2).t(T(*c[-1])), tons, "folha")
def cacto(P, bracos=3, H=1.7):
    r = P.r; k = 11; perf = [(.20, 0), (.27, .15), (.28, H * .6), (.25, H * .86), (.14, H * .98), (.001, H)]; m = revol(perf, k * 4)
    P.add(m.func(lambda v: np.concatenate([v[:, :2] * (1 + .10 * np.cos(np.arctan2(v[:, 1], v[:, 0]) * k))[:, None], v[:, 2:]], 1)), CACTO, "folha")
    for i in range(k):
        a = (i) / k * TAU
        for t in np.linspace(.25, .97, 5): q = .29 if t < .8 else .20; P.add(bola(.018, sub=1).t(T(math.cos(a) * q, math.sin(a) * q, H * t)), "#e8dfb8", "liso")
    for i in range(bracos):
        a = i / bracos * TAU + r.uniform(-.3, .3); L = r.uniform(.52, .68); z = H * r.uniform(.32, .5); c, s = math.cos(a), math.sin(a)
        gomo(P, linha((c * .15, s * .15, z), (c * L, s * L, z + .05), (c * (L + .05), s * (L + .05), z + r.uniform(.45, .75)), n=5), .135)
    P.add(bola(.06, .06, .05, 1, .3, 2).t(T(.03, .02, H)), "#d8574a", "liso")
def bola_cacto(P):
    for x, y, R in ((-.14, .10, .40), (.36, -.16, .27), (-.30, -.36, .20)):
        k = 14; P.add(revol([(R * .8, 0), (R, R * .5), (R * .9, R * .95), (R * .5, R * 1.25), (.001, R * 1.3)], k * 4).func(lambda v: np.concatenate([v[:, :2] * (1 + .09 * np.cos(np.arctan2(v[:, 1], v[:, 0]) * k))[:, None], v[:, 2:]], 1)), CACTO, "folha", T(x, y, 0))
        for i in range(k):
            a = i / k * TAU; [P.add(bola(.016, sub=1).t(T(x + math.cos(a) * R * q, y + math.sin(a) * R * q, R * z)), "#efe6bd", "liso") for q, z in ((1.05, .6), (.86, 1.02), (.52, 1.26))]
        P.add(bola(R * .16, sub=2).t(T(x, y, R * 1.3)), "#e0708a", "liso")
def roseta(P, R, n, tons, larg=.16, H=.55, cai=.35, fino=1.):
    """Planta de folhas largas abertas em estrela."""
    r = P.r; po, di, no, co, la, tom = [], [], [], [], [], []; T0 = [hexa(t) for t in tons]
    for i in range(n):
        a = i * 2.39996; t = i / n; L = R * (1 - .55 * t) * r.uniform(.9, 1.08); sobe = .15 + .75 * t; po.append((math.cos(a) * .05, math.sin(a) * .05, .08 + H * .30 * t)); di.append(uni(np.array([math.cos(a), math.sin(a), sobe]))); no.append(uni(np.array([-math.cos(a) * sobe, -math.sin(a) * sobe, 1.]))); co.append(L); la.append(larg * L * 2.0 * fino); tom.append(T0[i % len(T0)] * (.72 + .45 * t) * r.uniform(.92, 1.08))
    poe_folhas(P, np.array(po), np.array(di), np.array(no), np.array(co), np.array(la), np.clip(np.array(tom), 0, 1), "oval" if fino >= 1 else "fina", .35)
def lava_pedra(P, rx, ry, h):
    P.add(pedra(rx, ry, h, int(P.r.integers(99)), 12, .16, 4), ["#35302f", "#2b2728", "#403937"], "pedra"); [P.add(pedra(rx * q, ry * q, h * q, i, 10, .14, 3).t(T(x * rx, y * ry, 0)), ["#3a3433", "#2e2a2a"], "pedra") for i, (x, y, q) in enumerate(((.85, -.5, .36), (-.8, .55, .30)))]
def gelo(P, R):
    r = P.r
    for i in range(7): a = i * 2.4; d = 0 if i == 0 else R * r.uniform(.30, .62); h = (.95 if i == 0 else r.uniform(.35, .65)); w = R * (.30 if i == 0 else r.uniform(.16, .24)); P.add(revol([(w, 0), (w * .82, h * .55), (.001, h)], 5, .12, i).duro(), ["#cfe6f0", "#b5d6e6", "#e2f1f6"][i % 3], "vidro", T(math.cos(a) * d, math.sin(a) * d, 0) @ Rz(a) @ Ry(r.uniform(.05, .35)), reflexo=1.)

def registra(c):
    def p(id, fam, nome, grupo, medida, fn, **k): peca(id, fam, nome, grupo, medida=medida, **k)(fn)
    # taverna
    if c != "cyberpunk": p("balcao", "balcao", "Balcão", "interior", (3, .9), lambda P: balcao_bar(P, c))
    p("banqueta", "banqueta", "Banqueta", "interior", (.5, .5), lambda P: banqueta(P, c)); p("mesa_redonda", "mesa_redonda", "Mesa redonda", "interior", (1.5, 1.5), lambda P: mesa_redonda(P, c)); p("adega", "adega", "Prateleira de garrafas", "interior", (2, .45), lambda P: adega(P, c))
    if c == "dnd": p("lareira", "lareira", "Lareira", "interior", (1.9, .7), lareira_pedra)
    else: p("sinuca", "sinuca", "Mesa de sinuca", "interior", (1.7, 3.2), lambda P: sinuca(P, c))
    # lago
    if c in ("dnd", "moderno"): p("pier", "pier", "Píer", "construcoes", None, lambda P: pier_novo(P, c), quadro=(2.04, 3.0))
    if c == "moderno": p("barco", "barco", "Bote", "rua", (1.3, 3.0), bote)
    if c != "cyberpunk": p("nenufar", "nenufar", "Vitória-régia", "natureza", (1.1, 1.1), lambda P: nenufar(P, dict(dnd="#e9b8c8", cthulhu="#c9c6a8", moderno="#f2d5e2")[c]))
    # subterrâneo
    tp = EST[c][2]
    if c in ("dnd", "cthulhu"):
        for i, (R, H, n) in enumerate(((.75, 1.5, 4), (.55, 1.1, 3), (.9, 1.2, 6))): p("estalagmite_%d" % (i + 1), "estalagmite", "Estalagmite", "natureza", (R * 2, R * 2), lambda P, R=R, H=H, n=n: estalagmite(P, R, H, n, tp, EST[c][5]))
        tc = ["#6fd8e8", "#4fb0dc", "#a9ecf2"] if c == "dnd" else ["#7fe0a0", "#58c088", "#b6f0c0"]; [p("cristal_%d" % (i + 1), "cristal", "Cristal", "natureza", (R * 2, R * 2), lambda P, R=R, H=H, n=n: cristal(P, R, H, n, tc, .62)) for i, (R, H, n) in enumerate(((.7, 1.2, 7), (.48, .8, 5)))]
        p("cogumelo_luz", "cogumelo_luz", "Cogumelos que brilham", "natureza", (1.5, 1.5), lambda P: cogumelao(P, .75, ["#3f6f8c", "#4a5f96"] if c == "dnd" else ["#4c6a4a", "#5a6f44"], "#8ff0ff" if c == "dnd" else "#a8ff9a"))
    if c == "cyberpunk": p("trilho", "trilho", "Trilho", "construcoes", None, trilho, quadro=(2.0, 3.0)); p("vagao", "vagao", "Vagão de metrô", "construcoes", (2.4, 7.6), vagao); p("catraca", "catraca", "Catraca", "interior", (1.3, 1.1), catraca)
    if c == "moderno": p("beliche", "beliche", "Beliche", "interior", (1.3, 2.1), beliche); p("gerador", "gerador", "Gerador", "interior", (1.8, 1.0), gerador); p("mantimentos", "mantimentos", "Prateleira de mantimentos", "interior", (2.1, .55), mantimentos); p("painel", "painel", "Painel de rádio", "interior", (2.2, .75), painel)
    # ambientes
    p("cacto_1", "cacto", "Cacto", "natureza", (1.5, 1.5), lambda P: cacto(P, 3, 1.7)); p("cacto_2", "cacto", "Cacto", "natureza", (1.4, 1.4), lambda P: cacto(P, 2, 1.35)); p("cacto_3", "cacto_bola", "Cacto redondo", "natureza", (1.2, 1.2), bola_cacto); p("agave", "agave", "Agave", "natureza", (1.1, 1.1), lambda P: roseta(P, .55, 26, ["#8fa58a", "#7d957c", "#a3b596"], .11, .5, fino=.8))
    if c in ("dnd", "cthulhu"): p("palmeira_1", "palmeira", "Palmeira", "natureza", (2.9, 2.9), lambda P: palmeira(P, 1.35, 2.5, ["#5f8a3c", "#739a45"], tronco=("#7a6248", "#6b553e"), acab_t="casca"))
    p("folhagem_1", "folhagem", "Folhagem da selva", "natureza", (1.7, 1.7), lambda P: roseta(P, .85, 22, ["#3f7d3a", "#528f40", "#2f6a38"], .20, .8)); p("folhagem_2", "folhagem", "Folhagem da selva", "natureza", (1.3, 1.3), lambda P: roseta(P, .65, 30, ["#6a9a3a", "#4f8540", "#80aa48"], .15, .7)); p("selva_1", "arvore_selva", "Árvore da selva", "natureza", (3.6, 3.6), lambda P: copa(P, 1.8, 3.0, ["#2f6a34", "#3d7a3a", "#4d8a3e", "#255a30"], folha=(.27, .16), rt=(.44, .66))); p("selva_2", "arvore_selva", "Árvore da selva", "natureza", (2.9, 2.9), lambda P: copa(P, 1.45, 2.6, ["#4a8a3a", "#5c9a40", "#3a7836"], folha=(.24, .17), rt=(.38, .56), furo=.08))
    for i in range(2): p("queimada_%d" % (i + 1), "arvore_queimada", "Árvore queimada", "natureza", (2.2, 2.2), lambda P: seca(P, 1.1, 1.6, ["#2c2726", "#231f1f"]), semente=70 + i * 13)
    p("pedra_negra_1", "pedra_negra", "Pedra vulcânica", "natureza", (1.9, 1.6), lambda P: lava_pedra(P, .8, .62, .62)); p("pedra_negra_2", "pedra_negra", "Pedra vulcânica", "natureza", (1.2, 1.1), lambda P: lava_pedra(P, .5, .42, .42)); p("gelo", "gelo", "Pontas de gelo", "natureza", (1.3, 1.3), lambda P: gelo(P, .65))
