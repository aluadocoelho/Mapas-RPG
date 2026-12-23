# Peças do castelo e do reino: trono, armas, boneco de treino e os símbolos (castelo e casario vistos de longe).
# Cada receitas_*.py chama castelo.registra(cenário) depois de lugares.registra.
from formas import *
from objetos import *
from lugares import EST

COR = dict(dnd=dict(pano="#a8342f", borda="#c39a45", telha=["#8f4a34", "#7f4030", "#a05a3c", "#74443a"], casa=[["#a5573a", "#8f4a34"], ["#8a6a45", "#7a5c3c"], ["#6f7480", "#5f646f"], ["#b0704a", "#9a5f3e"]], parede="#cdbb98"),
           cthulhu=dict(pano="#4a5a48", borda="#8a8a5c", telha=["#4b524f", "#3f4644", "#5a615c", "#363c3a"], casa=[["#4f5552", "#424846"], ["#5c4a40", "#4d3e36"], ["#3f4a4c", "#364042"], ["#66594a", "#564b3f"]], parede="#8f8a76"))

def trono(P, c):
    A, B, S, F, m, ps = EST[c]; K = COR[c]
    P.add(bloco(1.28, 1.16, .16, 3, .03, .12), S[0], ps); P.add(bloco(1.02, .92, .14, 5, .03, .12).t(T(0, .04, .16)), S[2], ps)
    P.add(caixa(.70, .58, .30, .03), B, m, T(0, .02, .30)); P.add(caixa(.56, .46, .08, .035), K["pano"], "tecido", T(0, -.02, .60))
    P.add(caixa(.84, .16, 1.0, .04), B, m, T(0, .38, .30)); P.add(caixa(.62, .06, .62, .02), K["pano"], "tecido", T(0, .285, .62))
    for s in (-1, 1):
        P.add(caixa(.13, .60, .12, .03), A, m, T(s * .42, .02, .72)); P.add(caixa(.11, .11, .44, .02), B, m, T(s * .42, -.24, .30)); P.add(bola(.085, sub=2).t(T(s * .42, -.27, .87)), "#c39a45", "ouro"); P.add(bola(.085, .085, .11).t(T(s * .40, .38, 1.36)), "#c39a45", "ouro")
    P.add(bola(.10, .10, .14).t(T(0, .38, 1.38)), "#c39a45", "ouro"); P.add(bola(.055, sub=2).t(T(0, .27, 1.30)), K["pano"], "vidro", reflexo=.8)
def armas(P, c):
    A, B, S, F, m, _ = EST[c]; L = 1.8
    for x in (-L / 2 + .05, L / 2 - .05): P.add(caixa(.11, .46, .10, .02), B, m, T(x, 0, 0)); viga(P, (x, .12, .05), (x, .16, 1.0), .10, .10, B, m)
    viga(P, (-L / 2, .15, .92), (L / 2, .15, .92), .09, .08, A, m); viga(P, (-L / 2, -.06, .16), (L / 2, -.06, .16), .12, .08, A, m)
    for i, x in enumerate(np.linspace(-.72, .72, 6)):
        a, b = np.array([x, -.14, .22]), np.array([x + P.r.normal(0, .02), .14, 1.06])
        if i % 3 == 2: P.add(tubo([a, b], .026, 7), A, m); P.add(caixa(.24, .16, .03, .006), "#b9bfc6", "ferro", T(x + .07, .12, 1.06))
        elif i % 3 == 1: P.add(tubo([a, b + [0, .08, .10]], .022, 7), A, m); P.add(revol([(.05, 0), (.045, .05), (.001, .20)], 8), "#c4cad0", "ferro", T(x, .20, 1.14) @ Rx(-.5))
        else: viga(P, a + [0, .06, .10], b, .055, .02, "#c4cad0", "ferro", 0); P.add(caixa(.20, .04, .04, .008), "#c39a45", "ouro", T(x, -.08, .34)); P.add(tubo([a - [0, .06, .02], a + [0, .06, .10]], .026, 7), B, m)
    P.add(cil(.24, .05, 28, .02), COR[c]["pano"], "tecido", T(.0, -.02, .42) @ Rx(-1.0)); P.add(bola(.06, sub=2).t(T(0, -.07, .46)), "#c39a45", "ouro")
def boneco(P, c):
    A, B, S, F, m, _ = EST[c]; palha_ = ["#c9a558", "#b8944a", "#d6b469"]
    for a in (0, 1.571): viga(P, (math.cos(a) * -.42, math.sin(a) * -.42, .05), (math.cos(a) * .42, math.sin(a) * .42, .05), .10, .09, B, m)
    P.add(cil(.05, 1.1, 10), B, m); viga(P, (-.56, 0, .88), (.56, 0, .88), .07, .07, B, m)
    P.add(bola(.23, .17, .34, 3, .18).t(T(0, 0, .72)), palha_, "palha"); P.add(bola(.15, .15, .16, 5, .16).t(T(0, 0, 1.20)), palha_, "palha")
    for s in (-1, 1): P.add(bola(.10, .085, .085, 4 + s, .2).t(T(s * .44, 0, .88)), palha_, "palha")
    P.add(cil(.24, .05, 26, .02), A, m, T(-.42, -.16, .80) @ Rx(1.1)); P.add(bola(.06, sub=2).t(T(-.42, -.20, .80)), F, "ferro"); [P.add(revol([(.20 - k * .07, 0), (.235 - k * .07, .012), (.20 - k * .07, .02)], 22, tampa=False), "#b0342c", "pintura", T(0, -.16, .74) @ Rx(1.571)) for k in range(2)]

# ---------------------------------------------------------------- símbolos do reino
def casinha(P, x, y, a, L, W, h, tons, parede):
    """Casa pequena de duas águas, já girada."""
    m0 = P.marca(); P.add(caixa(L, W, h, .01), parede, "pedra"); H = h + W * .52
    for s in (-1, 1): P.add(extr([(-L / 2 - .03, 0), (L / 2 + .03, 0), (L / 2 + .03, 1), (-L / 2 - .03, 1)], 0, .035, .002).func(lambda v, s=s: np.stack([v[:, 0], s * (W / 2 + .05) * (1 - v[:, 1]), h - .03 + (H - h + .03) * v[:, 1] + v[:, 2]], -1)), tons[0 if s > 0 else 1], "telha")
    viga(P, (-L / 2 - .03, 0, H + .02), (L / 2 + .03, 0, H + .02), .05, .04, tons[1], "telha", 0)
    if P.r.uniform() < .6: P.add(caixa(.07, .07, .20, .005), "#8d7a68", "pedra", T(L * .25, W * .18, H - .12))
    P.move(T(x, y, 0) @ Rz(a), m0)
def torrinha(P, x, y, R, h, tons, S, ps, cone=True):
    P.add(cil(R, h, 26), S[1], ps, T(x, y, 0)); m0 = P.marca(); anel_pedra(P, R * .94, h - .02, 11, R * .3, .09, S, ps, vao=.62)
    if cone: P.add(revol([(R * 1.05, 0), (R * .55, R * 1.0), (.001, R * 2.1)], 22, .02), tons[0], "telha", T(0, 0, h)); P.add(bola(R * .10, sub=2).t(T(0, 0, h + R * 2.1)), "#c39a45", "ouro")
    P.move(T(x, y, 0), m0)
def castelo(P, c):
    A, B, S, F, m, ps = EST[c]; K = COR[c]; R = 1.22; n = 6; pt = [(math.cos(i / n * TAU + .5236) * R, math.sin(i / n * TAU + .5236) * R) for i in range(n)]
    P.add(cil(R * .96, .05, 6), "#a08a66" if c == "dnd" else "#5f5f50", "pedra", Rz(.5236))
    for i in range(n):
        (x0, y0), (x1, y1) = pt[i], pt[(i + 1) % n]; L = math.hypot(x1 - x0, y1 - y0); a = math.atan2(y1 - y0, x1 - x0); m0 = P.marca(); P.add(caixa(L, .17, .50, .01), S[1], ps)
        for k in range(9): P.add(caixa(L / 9 * .56, .06, .09, .006), S[k % len(S)], ps, T(-L / 2 + (k + .5) * L / 9, -.065, .50))
        if i == 4: P.add(caixa(.36, .34, .66, .015), S[0], ps); P.add(caixa(.20, .38, .30, .01), "#2b221b", "madeira")
        P.move(T((x0 + x1) / 2, (y0 + y1) / 2, 0) @ Rz(a), m0)
    for i, (x, y) in enumerate(pt): torrinha(P, x, y, .23, .78, K["telha"], S, ps, i % 2 == 0 or c == "cthulhu")
    P.add(caixa(.92, .66, .86, .02), S[0], ps, T(.02, .22, 0));
    for s in (-1, 1): P.add(extr([(-.50, 0), (.50, 0), (.50, 1), (-.50, 1)], 0, .04, .002).func(lambda v, s=s: np.stack([v[:, 0], s * .38 * (1 - v[:, 1]), .84 + .40 * v[:, 1] + v[:, 2]], -1)), K["telha"][0 if s > 0 else 1], "telha", T(.02, .22, 0))
    torrinha(P, -.46, .44, .27, 1.30, K["telha"], S, ps); torrinha(P, .50, .06, .22, 1.10, K["telha"], S, ps)
    P.add(grade(0, .42, -.08, .08, 14, 4, lambda X, Y: (X, Y * (1 - .5 * X) + .03 * np.sin(X * 14), .02 * np.sin(X * 15))), K["pano"], "tecido", T(-.46, .44, 1.96) @ Rz(-.5)); P.add(cil(.012, .22, 6), F, "ferro", T(-.46, .44, 1.80))
    casinha(P, -.36, -.42, .3, .34, .24, .20, K["casa"][0], K["parede"]); casinha(P, .40, -.50, -.5, .30, .22, .18, K["casa"][1], K["parede"])
def casario(P, c, n, R):
    K = COR[c]; r = P.r; fe = []
    for t in range(400):
        if len(fe) >= n: break
        a, d = r.uniform(0, TAU), R * math.sqrt(r.uniform(0, 1)); L, W = r.uniform(.40, .58), r.uniform(.28, .36); x, y = math.cos(a) * d, math.sin(a) * d
        if any(math.hypot(x - q[0], y - q[1]) < .52 for q in fe): continue
        fe.append((x, y)); casinha(P, x, y, a + math.pi / 2 + r.normal(0, .22), L, W, r.uniform(.18, .28), K["casa"][int(r.integers(4))], K["parede"])

def registra(c):
    if c not in COR: return
    def p(id, fam, nome, grupo, medida, fn, **k): peca(id, fam, nome, grupo, medida=medida, **k)(fn)
    p("trono", "trono", "Trono", "interior", (1.3, 1.2), lambda P: trono(P, c)); p("armas", "armas", "Suporte de armas", "interior", (1.9, .6), lambda P: armas(P, c)); p("boneco", "boneco", "Boneco de treino", "rua", (1.2, 1.0), lambda P: boneco(P, c))
    p("castelo", "castelo", "Castelo ao longe", "construcoes", (3, 3), lambda P: castelo(P, c))
    for i, (n, R) in enumerate(((7, .82), (4, .52), (10, 1.05))): p("casario_%d" % (i + 1), "casario", "Casario ao longe", "construcoes", (R * 2 + .5, R * 2 + .5), lambda P, n=n, R=R: casario(P, c, n, R), semente=31 + i * 17)
