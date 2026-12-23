# Peças de interior que faltavam: escadas, móveis de casa nobre, cozinha, celas, muralhas por cima e boca de caverna.
# Cada receitas_*.py chama interior.registra(cenário) no fim, para a ordem das peças antigas não mudar.
from formas import *
from objetos import *
from maquinas import cx, cano, cabos, neon, ventoinha, glifos, CIANO, MAGENTA, AMBAR, ACIDO, VERM, ACO, ESC
from lugares import EST, garrafa, garrafas

CENAS = ("dnd", "cthulhu", "cyberpunk", "moderno")
def de(c, *v): return v[CENAS.index(c)]
PRATA = "#c3c8cc"; LATAO = "#b08d48"; PRETO = "#1c1d21"
LOUCA = lambda c: de(c, "#b9ab8c", "#dcd8c8", "#3a4250", "#f1efe8")

# ================================================================ escadas e passagens
def escada_caracol(P, c):
    """Degraus em leque em volta de um eixo; os de baixo somem no escuro do poço."""
    A, B, S, F, m, ps = EST[c]; R = .90; n = 12; V = TAU * .86; H = 1.75; d = V / n; a0 = -math.pi / 2 + .32
    cor, ac = de(c, (S, ps), (["#4b4d50", "#404246", "#575a5c"], "ferro"), (["#4d5664", "#414957", "#5a6472"], "chapa"), (["#c08d52", "#b07d45", "#cc9b60"], "madeira"))
    P.add(revol([(R + .07, 0), (R + .08, .03), (R + .03, .05), (R, .02)], 44), "#191714", "liso", var=0)
    for i in range(n):
        a = a0 + i * d; z = H * (i + 1) / n; t = np.linspace(0, 1, 9); b = a + d * 1.05
        pol = [(.07 * math.cos(q), .07 * math.sin(q)) for q in (b, a)] + [(R * math.cos(a + (b - a) * u), R * math.sin(a + (b - a) * u)) for u in t]
        k = P.cores(cor, 1, .05)[0] * np.interp(i, [0, n * .4, n - 1], [.40, .82, 1.18]); P.add(extr(pol, max(0, z - (.5 if c in ("dnd",) else .10)), z - .012, 0), k * .7, ac)
        P.add(grade(0, 1, 0, 1, 12, 17, lambda U, V_: ((.07 + (R - .07) * U) * np.cos(a + (b - a) * V_), (.07 + (R - .07) * U) * np.sin(a + (b - a) * V_), z + 0 * U)), k, ac, tinta=lambda v: np.interp(((np.arctan2(v[:, 1], v[:, 0]) - a + .05) % TAU - .05) / d, [0, .13, .20, .66, .84, 1.05], [1.42, 1.36, 1.0, .90, .42, .28]))
        if c == "cyberpunk": neon(P, [(.16 * math.cos(a + .03), .16 * math.sin(a + .03), z + .012), (R * .96 * math.cos(a + .03), R * .96 * math.sin(a + .03), z + .012)], .010, CIANO, base_=False, brilho=.55 + .4 * i / n)
        if c == "dnd" and i % 3 == 1: q = a + d * .5; P.add(varre([(.35 * math.cos(q), .35 * math.sin(q), z + .002), (.55 * math.cos(q + .05), .55 * math.sin(q + .05), z + .002), (.82 * math.cos(q - .04), .82 * math.sin(q - .04), z + .002)], ret(.02, .008, .002, -.004)), "#4a4038", "liso")
    ei = de(c, MAD, "#4b4d50", "#77818e", "#e6e3da"); P.add(cil(.13, H + .34, 16, .02), ei, de(c, "madeira", "ferro", "metal", "pintura")); P.add(bola(.15).t(T(0, 0, H + .38)), de(c, OURO, LATAO, CIANO, PRATA), de(c, "ouro", "ouro", "luz", "metal"), brilho=.9 if c == "cyberpunk" else 0)
    t = np.linspace(0, 1, 50); P.add(tubo(np.stack([np.cos(a0 + t * V) * R, np.sin(a0 + t * V) * R, .16 + t * H + .40], -1), .036 if c != "dnd" else .045, 8), de(c, MAD, "#5a5c5f", "#8b95a2", "#aeb4b9"), de(c, "madeira", "ferro", "metal", "metal"))
    for i in range(n): a = a0 + (i + .5) * d; z = H * (i + 1) / n; P.add(tubo([(R * math.cos(a), R * math.sin(a), z), (R * math.cos(a), R * math.sin(a), z + .42)], .018 if c != "dnd" else .03, 6), de(c, MADC, "#4b4d50", "#59616e", "#aeb4b9"), de(c, "madeira", "ferro", "metal", "metal"))

def escada_metal(P):
    n = 9; L = 1.5; C = 2.1; H = 1.5
    for i in range(n):
        d = C / n; y = -C / 2 + (i + .5) * d; z = H * (i + 1) / n; k = .72 + .42 * i / (n - 1)
        P.add(caixa(L - .22, d * 1.02, .05, .01), hexa("#4d5664") * k, "chapa", T(0, y, z - .05)); [P.add(caixa(L - .30, .018, .02, .004), hexa("#77818e") * k, "chapa", T(0, y - d * .22 + j * d * .20, z - .008)) for j in range(4)]
        neon(P, [(-L / 2 + .16, y - d * .47, z + .004), (L / 2 - .16, y - d * .47, z + .004)], .012, CIANO, base_=False, brilho=.55 + .4 * i / n)
    for s in (-1, 1):
        viga(P, (s * (L / 2 - .07), -C / 2, .10), (s * (L / 2 - .07), C / 2, H), .13, .16, ESC, "chapa", 0); P.add(tubo([(s * (L / 2 - .05), -C / 2, .55), (s * (L / 2 - .05), C / 2, H + .46)], .032, 8), "#8b95a2", "metal")
        [P.add(tubo([(s * (L / 2 - .05), -C / 2 + .05 + i * .5, .12 + i * .34), (s * (L / 2 - .05), -C / 2 + .05 + i * .5, .56 + i * .335)], .022, 6), "#59616e", "metal") for i in range(5)]
    cx(P, L / 2 - .07, -C / 2 + .02, 0, .16, .10, .74, "#c9a23a", "chapa", .02)

def corrente(P, a, b, r=.035, cor="#6d6c70"):
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; n = int(L / (r * 2.1)); l = uni(np.cross([0, 0, 1], d))
    for i in range(n):
        o = a + d * L * (i + .5) / n; u = l if i % 2 else np.array([0, 0, 1.]); P.add(tubo(np.array([o + d * math.cos(q) * r * 1.5 + u * math.sin(q) * r * .85 for q in np.linspace(0, TAU, 11)]), r * .30, 5), cor, "ferro")
def argola(P, x, y, z, r, cor=FERRO, a=0, acab="ferro"):
    P.add(cil(r * .42, .03, 12, .008), cor, acab, T(x, y, z)); P.add(tubo(np.array([(x + math.sin(q) * r, y - r * .9 + math.cos(q) * r, z + .05 + .015 * math.cos(q)) for q in np.linspace(0, TAU, 22)]), r * .20, 7), cor, acab)
def alcapao(P, c):
    A, B, S, F, m, ps = EST[c]; L = 1.12
    if c in ("dnd", "cthulhu"):
        P.add(cubo(-L / 2, L / 2, -L / 2, L / 2, 0, .02), "#17120e", "liso", var=0); w = .12
        for s in (-1, 1): viga(P, (-L / 2, s * (L / 2 - w / 2), .06), (L / 2, s * (L / 2 - w / 2), .06), w, .09, B, m); viga(P, (s * (L / 2 - w / 2), -L / 2 + w, .06), (s * (L / 2 - w / 2), L / 2 - w, .06), w, .09, B, m)
        tabuas(P, -L / 2 + w + .015, L / 2 - w - .015, -L / 2 + w + .015, L / 2 - w - .015, .04, .17, .05, A, m if c == "dnd" else "madeira_velha", "y", .004, ponta=.004)
        for y in (-.22, .24): viga(P, (-.42, y, .10), (.42, y, .10), .085, .03, F, "ferro", 0, .008); pregos(P, [(x, y, .12) for x in (-.36, -.18, 0, .18, .36)], .02, "#8b8785")
        if c == "dnd": argola(P, 0, -.02, .11, .10, F)
        else: corrente(P, (-.46, -.44, .16), (.46, .44, .16)); corrente(P, (-.46, .44, .17), (.46, -.44, .17)); P.add(bloco(.20, .17, .10, 2, .02, .2).t(T(0, -.03, .16)), LATAO, "ouro"); P.add(tubo(np.array([(math.cos(q) * .065, .05 + math.sin(q) * .09, .22) for q in np.linspace(0, math.pi, 10)]), .020, 7), "#8b8785", "metal"); P.add(cil(.022, .012, 10, .002), "#1a1512", "liso", T(0, -.05, .26))
    elif c == "cyberpunk":
        cx(P, 0, 0, 0, L, L, .05, ESC, "chapa", .02); P.add(cil(.43, .05, 40, .015), ACO, "chapa", T(0, 0, .045)); neon(P, np.array([(math.cos(a) * .475, math.sin(a) * .475, .06) for a in np.linspace(0, TAU, 40)]), .013, AMBAR, suave=True, base_=False)
        [cx(P, math.cos(a) * .36, math.sin(a) * .36, .09, .16, .09, .05, "#c9a23a" if i % 2 else ESC, "chapa", .012, a) for i, a in enumerate(np.arange(6) / 6 * TAU)]
        P.add(tubo(np.array([(math.cos(a) * .19, math.sin(a) * .19, .17) for a in np.linspace(0, TAU, 30)]), .026, 8), "#a8453a", "metal"); [P.add(tubo([(0, 0, .15), (math.cos(a) * .19, math.sin(a) * .19, .17)], .018, 6), "#a8453a", "metal") for a in (.5, 2.6, 4.7)]; P.add(cil(.05, .12, 14, .015), "#8b95a2", "metal", T(0, 0, .08))
        for a in (-1, 1): [cx(P, a * .48, b * .48, .05, .10, .10, .02, "#77818e", "metal", .02) for b in (-1, 1)]
    else:
        cx(P, 0, 0, 0, L, L, .04, "#8d939a", "metal", .02); [cx(P, s * .26, 0, .035, .49, 1.0, .03, "#7c838a", "chapa", .012) for s in (-1, 1)]
        M = [T(-.45 + i * .10 + (i > 4) * .02, -.44 + j * .10, .068) @ Rz(.785 if (i + j) % 2 else -.785) for i in range(10) for j in range(10) if abs(-.44 + j * .10) > .12 or abs(-.45 + i * .1) > .22]; P.inst(caixa(.075, .022, .010, .004), M, "#a4abb2", "metal")
        for s in (-1, 1): cx(P, s * .13, 0, .062, .14, .20, .008, "#3c4146", "liso", .003); P.add(tubo([(s * .13, -.07, .085), (s * .13, .07, .085)], .018, 8), PRATA, "metal")
        for i in range(8): [cx(P, -.49 + i * .14, s * .525, .04, .07, .05, .006, "#e0b63a" if i % 2 else "#26282b", "pintura", .001) for s in (-1, 1)]

def boca_caverna(P, c):
    """Boca aberta para baixo: encosta de pedra em volta e o chão que some no escuro."""
    A, B, S, F, m, ps = EST[c]; r = P.r; tons = de(c, PEDRAQ, ["#666d64", "#575e57", "#757b70"], ["#737985", "#666c78", "#808794"], ["#a59a88", "#93897a", "#b5ab98"]); W = 1.02
    esc = hexa(de(c, "#7b6446", "#49443a", "#3a3f4a", "#94794f")); f = lambda v: np.interp(v[:, 1], [-1.62, -1.05, -.55], [1, .38, .02])[:, None]
    P.add(grade(-1.35, 1.35, -1.60, .5, 24, 28, lambda X, Y: (X, Y - .10 * (np.abs(X) < 1.3) * np.cos(X * 1.2) * (Y < -1.3), .015 + .012 * np.sin(X * 9 + Y * 5))), esc, "terra", tinta=f)
    P.add(cubo(-1.3, 1.3, -.45, .4, 0, .9), "#0a0908", "liso", var=0)
    ac = de(c, "pedra_musgo", "pedra_musgo", "pedra", "pedra"); k = 0
    def p(x, y, rx, ry, h, z=0, g=0): nonlocal k; k += 1; P.add(pedra(rx, ry, h, P.semente + k * 7, 16, .12, 3 if rx < .5 else 4, .68).t(T(x, y, z) @ Rz(g)), tons, ac)
    p(0, .95, 1.75, .95, 1.55); p(-1.35, .55, .95, .95, 1.25, 0, .3); p(1.38, .50, .92, 1.0, 1.32, 0, -.4)
    for x, y, a, h in ((-1.42, -.35, .52, .95), (-1.52, -1.02, .40, .55), (1.45, -.38, .50, 1.0), (1.50, -1.08, .38, .50), (-1.28, -1.45, .22, .26), (1.22, -1.50, .20, .22)): p(x, y, a, a * .9, h, 0, r.uniform(0, 3))
    for x, z, a in ((-.92, .78, .46), (-.36, 1.0, .48), (.30, 1.02, .50), (.90, .80, .46)): p(x, -.02 - .10 * (abs(x) < .5), a, .36, .52, z, r.uniform(-.3, .3))
    for i in range(14): a = r.uniform(0, 1) * 2.6 - 1.3; s = r.uniform(.05, .11); P.add(pedra(s, s, s * .7, i, 8, .1, 2).t(T(a, -1.35 + r.uniform(-.28, .35) + .25 * (abs(a) > .8), 0)), tons, ac)
    if c == "dnd":
        musgo(P, [(-.9, .9, 1.55), (.4, 1.2, 1.75), (1.3, .2, 1.35), (-1.5, -.2, .98), (-.3, .1, 1.62), (.9, .85, 1.6)], .17, n=3); [capim(P, 16, .16, .26, ["#6a7f3a", "#7c8c42"], .04, .7) or P.move(T(x, y, z), P.marca() - 16) for x, y, z in ((-1.75, -1.0, .1), (1.72, -.7, .1), (.9, 1.55, .7))]
        for x0, x1, x2 in ((-.7, -.62, -.72), (-.15, -.05, -.12), (.48, .42, .55)): P.add(tubo(linha((x0, .22, 1.62), (x1, -.30, 1.42), (x2, -.62, .72), (x2 + .06, -.78, .40), n=6), np.linspace(.045, .012, 19), 7), ["#5b4532", "#6d553d"], "casca")
        osso(P, (.55, -1.28, .05), (.88, -1.18, .05), .03)
    elif c == "cthulhu":
        q = P.marca(); t = np.linspace(0, 1, 60); P.add(tubo(np.stack([np.cos(t * 13) * .30 * t, np.sin(t * 13) * .30 * t, 0 * t], -1), .020, 6), "#7fe0a0", "luz", brilho=.75); P.move(T(0, .72, 1.98) @ Rx(-.12), q)
        for x0, s in ((-.75, 1), (.62, -1)): L = linha((x0, -.45, .10), (x0 + s * .18, -.85, .12), (x0 - s * .05, -1.20, .10), (x0 + s * .22, -1.50, .12), (x0 + s * .42, -1.46, .20), n=7); P.add(tubo(L, np.linspace(.13, .02, len(L)), 10), ["#4c5f4e", "#3f5245"], "liso", reflexo=.7); [P.add(bola(.030 * (1 - i / 9), sub=1).t(T(*(L[3 + i * 2] + [s * .05, 0, .09 * (1 - i / 9)]))), "#a9b591", "liso") for i in range(8)]
        P.add(cil(.05, .02, 12), "#c9c7a8", "osso", T(.05, -1.35, .02)); musgo(P, [(-1.2, .8, 1.4), (1.1, .9, 1.5), (0, .1, 1.62)], .15, ("#56663f", "#66733f"), 2)
    elif c == "cyberpunk":
        for x in (-1.12, 1.12): cx(P, x, -.62, 0, .26, .42, 1.35, ["#6a717d", "#5d6470"], "concreto", .03); [cx(P, x, -.84, .15 + i * .28, .28, .03, .12, "#c9a23a" if i % 2 else PRETO, "pintura", .004) for i in range(4)]
        cx(P, 0, -.60, 1.30, 2.62, .52, .24, ["#6a717d", "#5d6470"], "concreto", .03); neon(P, [(-.95, -.80, 1.57), (.95, -.80, 1.57)], .028, VERM); glifos(P, 0, -.55, 1.58, 1.2, .30, 4, AMBAR)
        cabos(P, [(-.9, .3, 1.6), (-.7, -.4, 1.62), (-.6, -.9, .6), (-.75, -1.45, .06)], 4, .024, ("#1c1f27", "#2a2430", "#7a3038")); cano(P, [(1.0, -.2, .12), (.86, -1.0, .10), (.9, -1.55, .10)], .06)
        [P.add(tubo([(x, .1, 1.5), (x + .06, -.12, 1.85), (x + .16, -.15, 2.02)], .014, 5), "#7a5038", "ferro") for x in (.3, .45, .7)]
    else:
        for x in (-1.05, 1.05): viga(P, (x, -.66, 0), (x * .94, -.62, 1.42), .24, .24, MAD, "madeira_velha", .02)
        viga(P, (-1.38, -.64, 1.52), (1.38, -.64, 1.52), .28, .24, MAD, "madeira_velha", .02); [viga(P, (s * .98, -.64, 1.02), (s * .58, -.64, 1.42), .12, .12, MADC, "madeira_velha") for s in (-1, 1)]
        for i in range(5): cx(P, 0, -1.62 + i * .24, .02, 1.05, .11, .05, ["#5b4632", "#4c3a29"], "madeira_velha", .012)
        for s in (-1, 1): P.add(caixa(1.05, .05, .07, .012), "#8d939a", "metal", T(s * .34, -1.12, .06) @ Rz(math.pi / 2))
        P.add(caixa(.62, .34, .03, .01), "#e0b63a", "pintura", T(-.02, -.70, 1.66) @ Rx(.35)); P.add(extr([(-.11, -.08), (.11, -.08), (0, .12)], 0, .012, .003), PRETO, "liso", T(-.02, -.71, 1.70) @ Rx(.35))

# ================================================================ sala e salão
def trono(P, c):
    if c == "cyberpunk":
        P.add(cil(.66, .12, 8, .03), ESC, "chapa"); neon(P, np.array([(math.cos(a) * .60, math.sin(a) * .60, .125) for a in np.linspace(0, TAU, 9)]) @ np.eye(3), .018, MAGENTA, base_=False)
        P.add(bloco(.62, .60, .26, 2, .01, .2).t(T(0, -.06, .16)), "#22242c", "tecido"); P.add(bloco(.50, .46, .10, 3, .02, .3).t(T(0, -.10, .40)), "#6a2350", "tecido")
        for s in (-1, 1): cx(P, s * .36, -.08, .12, .15, .62, .46, ACO, "chapa", .03); neon(P, [(s * .36, -.36, .60), (s * .36, .18, .60)], .013, CIANO, base_=False); cx(P, s * .36, -.30, .58, .11, .14, .04, "#15181f", "vidro", .01)
        for i in range(7): x = (i - 3) * .135; h = 1.55 - abs(i - 3) * .15; m = P.marca(); cx(P, 0, 0, 0, .12, .17, h - .35, ["#59616e", "#4d5664"], "chapa", .025); P.move(T(x, .36 - abs(i - 3) * .03, .30) @ Ry((i - 3) * .06) @ Rx(-.16), m)
        neon(P, [(0, .32, 1.0), (0, .46, 1.62)], .03, MAGENTA, base_=False); P.add(cil(.09, .03, 6), CIANO, "luz", T(0, .50, 1.62), brilho=1.); cabos(P, [(.2, .45, .9), (.45, .62, .5), (.62, .3, .05)], 3, .022); cabos(P, [(-.2, .45, .9), (-.5, .6, .4), (-.6, .15, .05)], 3, .022)
    else:
        cx(P, 0, 0, 0, 1.30, 1.24, .10, ["#7b5433", "#6c492c"], "madeira", .02); cx(P, 0, -.03, .10, 1.12, 1.10, .015, "#8e2f33", "tecido", .005); K = "#6b2a26"
        P.add(bloco(.74, .66, .30, 2, .01, .16).t(T(0, -.02, .16)), K, "tecido"); P.add(bloco(.56, .54, .13, 3, .02, .30).t(T(0, -.10, .40)), "#7d332c", "tecido")
        for s in (-1, 1): P.add(bloco(.18, .72, .40, 5 + s, .01, .30).t(T(s * .41, -.04, .20)), K, "tecido"); P.add(bloco(.16, .66, .05, 5, .01, .3).t(T(s * .41, -.05, .58)), "#a87843", "madeira")
        P.add(bloco(.86, .20, 1.05, 9, .01, .22).t(T(0, .36, .16) @ Rx(-.10)), K, "tecido"); viga(P, (-.44, .46, 1.20), (.44, .46, 1.20), .16, .10, ["#a87843"], "madeira")
        P.inst(bola(.026, sub=2), [T(x, .30 + .015 * j, .72 + j * .16) for j in range(3) for x in (-.27, -.09, .09, .27)], "#4c1c1a", "tecido"); P.add(cil(.11, .04, 24, .01), OURO, "ouro", T(0, .46, 1.24)); [P.add(caixa(.13, .035, .02, .006), OURO, "ouro", T(s * .20, .46, 1.255) @ Rz(s * .25)) for s in (-1, 1)]; [P.add(bola(.06).t(T(s * .44, .46, 1.26)), OURO, "ouro") for s in (-1, 1)]

def castical(P, x, y, z, n=3, a=0, cor=LATAO):
    m = P.marca(); P.add(revol([(.09, 0), (.10, .02), (.03, .04), (.03, .22), (.05, .24)], 16), cor, "ouro"); P.add(tubo([(-.17, 0, .22), (.17, 0, .22)], .018, 7), cor, "ouro")
    for i in range(n): X = (i - (n - 1) / 2) * .17; P.add(cil(.040, .02, 12, .006), cor, "ouro", T(X, 0, .23)); vela(P, X, 0, .25, .11 + .04 * (i == n // 2), .028, pires=False)
    P.move(T(x, y, z) @ Rz(a), m)
def taca(P, x, y, z, cor="#7a1f2c", vid="#d5e3e6"): P.add(revol([(.045, 0), (.012, .015), (.012, .09), (.045, .13), (.050, .18), (.040, .18)], 14, tampa=False), vid, "vidro", T(x, y, z)); P.add(cil(.040, .010, 14, .002), cor, "agua", T(x, y, z + .15))
def talher(P, x, y, z, a, cor=PRATA): P.add(caixa(.018, .19, .012, .004), cor, "metal", T(x, y, z) @ Rz(a))
def mesa_banquete(P, c):
    L, W = 5.0, 1.72; A, B, S, F, m, ps = EST[c]; z = .56; r = P.r; lo = LOUCA(c)
    if c == "cyberpunk":
        cx(P, 0, 0, z - .08, L, W, .08, "#171a22", "vidro", .03); [cx(P, x, 0, 0, .34, 1.1, z - .08, ESC, "chapa", .04) for x in (-1.7, 0, 1.7)]; neon(P, [(-L / 2 + .05, -W / 2 + .05, z), (L / 2 - .05, -W / 2 + .05, z), (L / 2 - .05, W / 2 - .05, z), (-L / 2 + .05, W / 2 - .05, z)], .016, MAGENTA, True, base_=False)
        cx(P, 0, 0, z, 3.9, .30, .02, "#262b36", "chapa", .008); neon(P, [(-1.9, -.17, z + .02), (1.9, -.17, z + .02)], .009, CIANO, base_=False); neon(P, [(-1.9, .17, z + .02), (1.9, .17, z + .02)], .009, CIANO, base_=False)
    else:
        mesa(P, L, W, B if c == "dnd" else A, z, m, .215)
        if c == "dnd": q = P.marca(); toalha(P, .62, L + .06, z, "#8a2a2c", OURO); P.move(Rz(math.pi / 2), q)
        else: q = P.marca(); toalha(P, W - .10, L - .10, z + .028, de(c, "", "#cfc6ae", "", "#f3f0ea"), de(c, "", "#8d7f66", "", "#c9d2d6")); P.move(Rz(math.pi / 2), q)
    z += de(c, .02, .05, 0, .05)
    for i in range(5):
        for s in (-1, 1):
            x = -1.96 + i * .98 + r.normal(0, .015); y = s * .60
            if c == "cyberpunk":
                P.add(revol([(.07, 0), (.13, .07), (.115, .07), (.09, .035)], 20, tampa=False), ["#b23a5a", "#2f6a80", "#22252d"], "pintura", T(x, y, z)); P.add(cil(.105, .02, 18, .004), "#c98b3a", "liso", T(x, y, z + .035)); [P.add(tubo(np.array([(x + math.cos(a) * q, y + math.sin(a) * q, z + .062) for a in np.linspace(j, j + 3.4, 9)]), .010, 5), "#ecd9a0", "liso") for j, q in enumerate((.03, .055, .08))]
                [P.add(tubo([(x + .15, y - .12, z + .02 + .0 * k), (x + .20 + k * .03, y + .13, z + .02)], .007, 5), "#c2683a", "liso") for k in (0, 1)]; P.add(cil(.040, .13, 12, .01), [CIANO, MAGENTA, ACIDO][(i + (s > 0)) % 3], "luz", T(x - .22, y + .02 * s, z), brilho=.65)
            else:
                prato(P, x, y, z, .165, lo, comida=(i * 2 + (s > 0)) % 3 != 1 and c != "cthulhu"); talher(P, x - .22, y, z + .008, .05, PRATA); talher(P, x + .22, y, z + .008, -.05, PRATA)
                calice(P, x + .30, y - s * .20, z, .062) if c == "dnd" else taca(P, x + .30, y - s * .20, z)
    if c == "dnd":
        P.add(bola(.40, .21, .19, 4, .10).t(T(0, 0, z + .16)), ["#8f4a24"], "liso", tinta=lambda v: np.interp(v[:, 2], [z, z + .3], [.7, 1.25]), reflexo=.6); P.add(bola(.15, .13, .12, 3, .08).t(T(-.42, 0, z + .15)), "#9c5429", "liso", reflexo=.6); P.add(tubo([(-.52, 0, z + .13), (-.60, 0, z + .12)], .055, 10), "#b0673a", "liso"); P.add(bola(.05).t(T(-.63, 0, z + .13)), "#b8412f", "pintura")
        [P.add(extr([(0, -.04), (.09, 0), (0, .04)], 0, .02, .004), "#8f4a24", "liso", T(-.40, s * .10, z + .24) @ Rz(s * .7)) for s in (-1, 1)]; [P.add(bola(.10, .06, .07).t(T(.24 * a, .20 * b, z + .07)), "#8f4a24", "liso") for a in (-1, 1) for b in (-1, 1)]; [P.add(bola(.045, sub=2).t(T(math.cos(a) * .52, math.sin(a) * .28, z + .03)), ["#7d9140", "#b8412f", "#d59a35"], "liso") for a in np.arange(16) / 16 * TAU]
        castical(P, -1.05, 0, z); castical(P, 1.05, 0, z); pao(P, 1.52, .05, z); pao(P, 1.72, -.10, z + .01); P.add(revol([(.19, 0), (.20, .10), (.18, .12)], 26), "#e0b84a", "liso", T(-1.62, .02, z)); P.add(extr([(0, 0), (.21, -.05), (.21, .09)], 0, .125, 0), "#3a2a18", "liso", T(-1.62, .02, z + .002)); fruta(P, 2.08, 2.34, -.13, .13, z + .05, ["#b8412f", "#c98a2c", "#6f8a3a"], .055); fruta(P, -2.36, -2.10, -.12, .14, z + .05, ["#6b3450", "#7a3f57"], .042)
    elif c == "cthulhu":
        P.add(revol([(.42, 0), (.50, .03), (.47, .04), (.36, .02)], 36), PRATA, "metal", T(0, 0, z), reflexo=.8); P.add(bola(.17, .15, .16, 3, .12).t(T(-.04, .02, z + .12)), ["#7a4a5a"], "liso", reflexo=.8)
        for i in range(8): a = i / 8 * TAU; b = a + .9; C = linha((math.cos(a) * .12, math.sin(a) * .12, z + .08), (math.cos(a) * .28, math.sin(a) * .24, z + .07), (math.cos(b - .3) * .40, math.sin(b - .3) * .36, z + .06), (math.cos(b) * .34, math.sin(b) * .30, z + .07), n=5); P.add(tubo(C, np.linspace(.055, .012, len(C)), 8), ["#8a5565", "#7a4a5a"], "liso", reflexo=.8)
        [P.add(bola(.028, sub=2).t(T(-.04 + s * .07, -.10, z + .20)), "#e8d9a0", "liso") for s in (-1, 1)]; castical(P, -1.15, 0, z, 5); castical(P, 1.15, 0, z, 5); garrafa(P, 1.85, .05, z, "#2f4a34", 1.3); garrafa(P, -1.80, -.03, z, "#4a2330", 1.3); P.add(extr(disco(.15, 22, .5, 3), 0, .008, .002), "#6d1f1a", "agua", T(-2.1, .05, z + .012)); P.add(caixa(.30, .20, .008, .002), "#e6dfc4", "liso", T(2.12, -.02, z + .01) @ Rz(.3))
    elif c == "cyberpunk":
        P.add(revol([(.20, 0), (.24, .03), (.20, .05)], 8), ESC, "chapa", T(0, 0, z)); [P.add(tubo(np.array([(math.cos(a) * q, math.sin(a) * q * .8, z + .10 + k * .09) for a in np.linspace(0, TAU, 26)]), .010, 5), CIANO if k % 2 else MAGENTA, "luz", brilho=.9) for k, q in enumerate((.14, .20, .22, .17, .08))]
        for x in (-1.2, 1.2): cx(P, x, 0, z + .02, .70, .26, .03, "#6b4a34", "madeira", .01); [cx(P, x - .28 + i * .112, .05 * (-1) ** i, z + .05, .075, .11, .06, ["#e88a5a", "#e9e4d8", "#c94a4a"][i % 3], "liso", .02) for i in range(6)]
    else:
        for x in (-1.35, 0, 1.35): P.add(revol([(.10, 0), (.13, .08), (.10, .12)], 20), "#e9f0f0", "vidro", T(x, 0, z)); m0 = P.marca(); flores(P, .20, 11, ["#e08aa0", "#f3efe4", "#d8574a"], (.07, .10)); P.move(T(x, 0, z + .02), m0)
        garrafa(P, -.68, .06, z, "#2f4a34", 1.3); garrafa(P, .70, -.04, z, "#c9b35a", 1.3); [vela(P, x, .0, z, .20, .032, "#f3efe4") for x in (-2.05, 2.05)]

def cama_dossel(P, c):
    A, B, S, F, m, ps = EST[c]; L, C, H = 1.95, 2.42, 1.36
    pano1, pano2 = de(c, ("#8a2430", "#c9a24c"), ("#33463c", "#8d7f56"), ("#3a2a66", CIANO), ("#f1ede4", "#cfd6d8"))
    if c == "cyberpunk":
        P.add(bloco(L + .20, C + .12, .30, 2, .01, .12), ESC, "chapa"); P.add(bloco(L - .12, C - .20, .22, 3, .01, .16).t(T(0, 0, .24)), "#5a4a80", "tecido"); [P.add(bloco(.72, .38, .14, 5 + s, .06, .4).t(T(s * .43, .86, .42)), "#c9ccd8", "tecido") for s in (-1, 1)]
        sd = 4; pano(P, -L / 2 + .02, L / 2 - .02, -C / 2 + .10, .55, lambda X, Y: (X, Y, .50 + .035 * ruido(np.stack([X * 2.4, Y * 2.4, X * 0], -1), sd) - .18 * np.clip((np.abs(X) - .82) / .12, 0, 1) ** 1.6), "#4a3690")
        for y, q in ((1.12, 1.), (.62, 1.05), (.10, 1.05)): t = np.linspace(0, math.pi, 22); arc = np.stack([np.cos(t) * 1.06 * q, 0 * t + y, .15 + np.sin(t) ** .7 * (H - .2)], -1); P.add(varre(arc, ret(.10, .05, .012)), "#77818e", "chapa"); neon(P, arc + [0, -.055, .03], .013, MAGENTA if y > 1 else CIANO, suave=True, base_=False)
        cx(P, 0, .88, H - .06, 1.0, .46, .05, "#141821", "vidro", .02); glifos(P, 0, .90, H, .8, .24, 3, CIANO); [cx(P, s * 1.0, -.6, .30, .10, .5, .05, AMBAR, "luz", .01, brilho=.6) for s in (-1, 1)]
        return
    cama(P, L, C, B if c != "moderno" else ["#e6e3da", "#dcd8cd"], de(c, "#b04038", "#7f9382", "", "#bcd0d8"), de(c, "#e0d3b4", "#c9c4ae", "", "#f6f3ec"), m if c != "moderno" else "pintura", travesseiros=2)
    pc = de(c, B, B, "", "#e6e3da"); pa = "madeira" if c != "moderno" else "pintura"; X, Y = L / 2 - .02, C / 2 - .02
    for a in (-1, 1):
        for b in (-1, 1): P.add(revol([(.075, 0), (.085, .5), (.05, .58), (.06, .9), (.045, H - .1), (.07, H)], 12), pc, pa, T(a * X, b * Y, 0)); P.add(bola(.085).t(T(a * X, b * Y, H + .07)), de(c, OURO, LATAO, "", "#e6e3da"), de(c, "ouro", "ouro", "", "pintura"))
        viga(P, (a * X, -Y, H - .02), (a * X, Y, H - .02), .09, .10, pc, pa)
    viga(P, (-X, -Y, H - .02), (X, -Y, H - .02), .09, .10, pc, pa); viga(P, (-X, Y + .03, .86), (X, Y + .03, .86), .05, .06, pc, pa)      # cabeceira baixa: não faz sombra no travesseiro
    # aberto em cima: sanefa em ondas nos quatro lados e cortinas presas nos esteios
    a_, b_ = hexa(pano1), hexa(pano2)
    def sanefa(L_, M):
        q = P.marca(); f = lambda U, V: (U, V - .035 * np.abs(np.sin((U / L_ + .5) * math.pi * 8)) * (V < -.02), H + .05 - .9 * np.clip(-V, 0, 1) - .015 * np.cos(U * 30))
        pano(P, -L_ / 2, L_ / 2, -.10, .05, f, None, lambda x, y: np.where((y < -.06)[:, None], b_, a_), 60, 9); P.move(M, q)
    sanefa(2 * X + .1, T(0, -Y, 0)); [sanefa(2 * Y + .1, T(s * X, 0, 0) @ Rz(s * math.pi / 2)) for s in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1):
            q = P.marca()
            for i in range(6): d = (i - 2.5) * .06; P.add(tubo(linha((d * 1.7, .02 * (-1) ** i, H - .02), (d * 1.3, .03 * (-1) ** i, H * .72), (d * .45, 0, H * .52), (d * 1.5, .03 * (-1) ** i, .06), n=5), [.058] * 16, 7), [pano1], "tecido")
            P.add(revol([(.10, 0), (.12, .03), (.10, .06)], 14, tampa=False), pano2, "tecido", T(0, 0, H * .50)); P.move(T(a * (X + .01), b * (Y - .22), 0) @ Rz(math.pi / 2), q)
    # manta dobrada nos pés e almofada
    P.add(bloco(L - .10, .52, .10, 7, .03, .20).t(T(0, -C / 2 + .52, .44)), de(c, "#d9b45c", "#a89868", "", "#6f94a6"), "tecido", tinta=lambda v: 1 + .10 * np.sign(np.sin(v[:, 1] * 40))); P.add(bloco(.44, .30, .16, 4, .06, .42).t(T(.03, C / 2 - .66, .44) @ Rz(.12)), pano2 if c != "moderno" else "#d9a441", "tecido")

def roupas(P, x0, x1, y, z, tons, L=.36):
    x = x0; P.add(tubo([(x0 - .04, y, z + .04), (x1 + .04, y, z + .04)], .018, 7), PRATA, "metal")
    while x < x1 - .05:
        w = P.r.uniform(.06, .10); l = L * P.r.uniform(.80, 1.05); P.add(bloco(w * 1.05, l, .55, P.r.integers(999), .05, .22).t(T(x + w / 2, y + P.r.normal(0, .012), z - .52) @ Rz(P.r.normal(0, .05))), tons, "tecido", var=.12, tinta=lambda v: np.interp(np.abs(v[:, 1] - y) / l, [0, .3, .5], [1.10, 1.0, .72])); P.add(tubo([(x + w / 2, y, z + .02), (x + w / 2, y, z + .08)], .010, 5), PRATA, "metal"); x += w
def guarda_roupa(P, c):
    A, B, S, F, m, ps = EST[c]; L = 1.76; h = 1.45; t = de(c, MADC, ["#5a3829", "#4d2f23", "#664232"], ACO, ["#e9e5da", "#dedacd"]); t2 = de(c, MAD, B, ESC, ["#b98750"]); ac = de(c, m, m, "chapa", "pintura")
    P.add(cubo(-L / 2, L / 2, -.36, .36, 0, .14), t2, ac if c != "moderno" else "madeira"); P.add(cubo(-L / 2 + .03, L / 2 - .03, .04, .36, 0, h), t, ac); P.add(cubo(-L / 2 + .06, L / 2 - .06, -.34, .06, .1, .16), "#241a14", "liso", var=0)
    for s in (-1, 1): P.add(cubo(s * (L / 2 - .03) - .03, s * (L / 2 - .03) + .03, -.36, .34, 0, h), t, ac)
    tabuas(P, -L / 2 - .03, L / 2 + .03, .0, .40, h, .20, .07, t2, ac if c != "moderno" else "madeira", onda=.004, ponta=.004) if c != "cyberpunk" else cx(P, 0, .20, h, L + .04, .40, .07, t2, ac, .02)
    roupas(P, -L / 2 + .12, L / 2 - .12, -.17, 1.10, de(c, ["#8a2f2c", "#2f4f6a", "#6d7a3c", "#b98a3c", "#5a3a5c", "#c9b48a"], ["#2c2f33", "#4a3b30", "#6a6a5a", "#39443c", "#7a2f2a"], ["#2a2f3c", "#8a2f66", "#2f7a88", "#c9a23a", "#3a3148"], ["#3f6f98", "#d8574a", "#e8e2d4", "#4f7a55", "#2f3a4c", "#e0b64a"]))
    for s in (-1, 1):                               # portas abertas para fora
        q = P.marca(); P.add(cubo(0, .50, -.034, .034, .14, h - .04), t, ac); [P.add(caixa(.34, .02, .45, .01), t2, ac if c != "moderno" else "pintura", T(.26, -.04, z)) for z in (.26, .82)]; P.add(bola(.035).t(T(.44, -.07, .8)), de(c, OURO, LATAO, CIANO, PRATA), "ouro" if c in ("dnd", "cthulhu") else "metal"); P.move(T(s * (L / 2 - .02), -.36, 0) @ E(-s, 1, 1) @ Rz(-2.35), q)
    z = h + .07
    if c == "cyberpunk": neon(P, [(-L / 2 + .06, .02, h + .05), (L / 2 - .06, .02, h + .05)], .018, MAGENTA); ventoinha(P, .55, .22, z, .11); cx(P, -.35, .22, z, .5, .24, .14, "#6a4a30", "chapa", .02)
    else:
        P.add(revol([(.17, 0), (.18, .02), (.10, .03), (.10, .12), (.08, .14)], 22), de(c, "#5a3a2a", "#26272b", "", "#c9ab72"), "tecido", T(-.48, .20, z)); P.add(revol([(.103, .03), (.106, .055), (.103, .07)], 22, tampa=False), de(c, "#c9a24c", "#5a2a2a", "", "#7a3038"), "tecido", T(-.48, .20, z))
        P.add(bloco(.56, .28, .18, 3, .02, .12).t(T(.32, .20, z)), de(c, "#7a5230", "#6b4a30", "", "#3f6f7a"), "tecido"); [P.add(caixa(.04, .30, .19, .008), de(c, "#4a3020", "#3c2a1c", "", "#26414a"), "tecido", T(.32 + s * .17, .20, z + .002)) for s in (-1, 1)]

def lustre(P, c):
    """Pende do teto: a sombra fica baixa para não tapar a mesa."""
    z = 1.35
    if c == "dnd":
        q = P.marca(); roda_madeira(P, .70, T(0, 0, z), MAD, 6); P.add(cil(.12, .16, 14), FERRO, "ferro", T(0, 0, z)); [corrente(P, (math.cos(a) * .66, math.sin(a) * .66, z + .05), (0, 0, z + .48), .028) for a in (.3, 2.39, 4.49)]
        for i in range(8): a = (i + .5) / 8 * TAU; P.add(cil(.075, .025, 14, .008), FERRO, "ferro", T(math.cos(a) * .70, math.sin(a) * .70, z + .03)); vela(P, math.cos(a) * .70, math.sin(a) * .70, z + .05, .12, .038, pires=False)
    elif c == "cthulhu":
        P.add(revol([(.03, 0), (.12, .06), (.16, .14), (.08, .22), (.03, .30), (.03, .50)], 20), LATAO, "ouro", T(0, 0, z - .05)); P.add(tubo(np.array([(math.cos(a) * .34, math.sin(a) * .34, z + .10) for a in np.linspace(0, TAU, 34)]), .016, 6), LATAO, "ouro")
        for i in range(6):
            a = i / 6 * TAU; u = np.array([math.cos(a), math.sin(a), 0]); P.add(tubo(linha(u * .10 + [0, 0, z + .05], u * .32 + [0, 0, z - .08], u * .56 + [0, 0, z + .02], u * .62 + [0, 0, z + .14], n=5), .022, 7), LATAO, "ouro"); P.add(revol([(.05, 0), (.10, .05), (.115, .12), (.10, .14)], 18), "#ffe2a0", "luz", T(*(u * .62 + [0, 0, z + .14])), brilho=.9)
            for k in range(5): p = u * (.40 + .035 * k) + [0, 0, z - .02 - .02 * k]; b = a + .52; P.add(bola(.028, sub=1).duro().t(T(math.cos(b) * (.34 - k * .045), math.sin(b) * (.34 - k * .045), z + .10 - .07 * math.sin(k / 4 * 3.1))), "#cfe0da", "vidro", reflexo=1.)
    elif c == "cyberpunk":
        for R, dz, co, inc in ((.68, .0, CIANO, .10), (.48, .10, MAGENTA, -.14), (.27, .20, AMBAR, .10)): q = P.marca(); pts = np.array([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, TAU, 44)]); P.add(varre(pts, ret(.10, .05, .012)), ESC, "chapa"); neon(P, pts + [0, 0, .06], .024, co, suave=True, base_=False); P.move(T(0, 0, z + dz) @ Rx(inc) @ Ry(inc * .7), q)
        cx(P, 0, 0, z + .30, .16, .16, .10, ACO, "chapa", .03); [P.add(tubo([(math.cos(a) * .66, math.sin(a) * .66, z + .04), (0, 0, z + .36)], .010, 5), "#8b95a2", "metal") for a in (.4, 2.5, 4.6)]
    else:
        P.add(bola(.11).t(T(0, 0, z + .16)), LATAO, "ouro")
        for i in range(12):
            a = i * 2.39996; e = (-.35, .15, .6)[i % 3]; u = uni(np.array([math.cos(a), math.sin(a), e])); R = .66 if i % 3 != 2 else .48; o = np.array([0, 0, z + .16]); P.add(tubo([o, o + u * R], .013, 6), LATAO, "ouro"); P.add(bola(.082, sub=3).t(T(*(o + u * R))), "#fff0cc", "luz", brilho=.9)

# ================================================================ cozinha, despensa e lareira
def panela(P, x, y, z, R, h, cor, caldo, acab="ferro", cabo=True):
    P.add(revol([(R * .86, 0), (R, h * .3), (R * .98, h), (R * 1.05, h + .02), (R * .90, h + .015), (R * .88, h * .7), (.001, h * .7)], 26), cor, acab, T(x, y, z)); P.add(cil(R * .88, .012, 24, .003), caldo, "agua", T(x, y, z + h * .72)); [P.add(bola(.03, .025, .015, 0, 0, 1).t(T(x + math.cos(i * 2.4) * R * .17 * math.sqrt(i + 1), y + math.sin(i * 2.4) * R * .17 * math.sqrt(i + 1), z + h * .72 + .012)), ["#d8903a", "#7d9140", "#e9dcb0"], "liso") for i in range(9)]
    if cabo: [P.add(tubo(np.array([(x + s * (R + .05 * math.sin(q)), y + .06 * math.cos(q), z + h * .8) for q in np.linspace(0, math.pi, 7)]), .016, 6), cor, acab) for s in (-1, 1)]
def frigideira(P, x, y, z, R, a, cor=PRETO):
    P.add(revol([(R * .82, 0), (R, .05), (R * .92, .05), (R * .78, .015), (.001, .015)], 24), cor, "ferro", T(x, y, z)); d = np.array([math.cos(a), math.sin(a), 0]); P.add(tubo([np.array([x, y, z + .04]) + d * R * .95, np.array([x, y, z + .06]) + d * R * 2.5], .020, 7), cor, "ferro")
    for dx, dy in ((-.3, .1), (.28, -.18)): P.add(extr(disco(R * .40, 18, .25, int(dx * 9) + 5), 0, .012, .003), "#f4efe0", "liso", T(x + dx * R, y + dy * R, z + .016)); P.add(bola(R * .16, R * .16, R * .10, 0, 0, 2).t(T(x + dx * R, y + dy * R, z + .03)), "#f0b030", "liso")
def fogao(P, c):
    if c == "dnd":
        L, W = 1.72, 1.10; lajes(P, -L / 2, L / 2, -W / 2, W / 2, 0, .46, .07, PEDRAQ); [fiada(P, -L / 2 + .04, L / 2 - .04, y, z, .40, .30, .24, PEDRAQ, "pedra") for y in (.36,) for z in (.06, .29, .52, .75, .97)]; [fiada(P, -W / 2 + .04, .24, s * (L / 2 - .17), z, .34, .30, .24, PEDRAQ, "pedra", eixo="y") for s in (-1, 1) for z in (.06, .28)]
        P.add(cubo(-.56, .56, -.42, .24, .02, .12), "#241d19", "pedra"); brasas(P, 0, -.10, .13, .42, 34); chamas(P, 0, -.06, .16, .30, .22, 10); [P.add(tubo([(-.60, y, .46), (.60, y, .46)], .022, 7), FERRO, "ferro") for y in (-.40, -.28, -.16, -.04, .08, .20)]; panela(P, -.26, -.08, .48, .25, .26, "#3c3a3c", "#a5622c"); frigideira(P, .32, -.08, .48, .17, -.9)
        P.add(cubo(-.34, .34, .26, .48, .9, 1.24), "#17120f", "liso"); caneca(P, -.68, .36, 1.20); P.add(revol([(.07, 0), (.08, .08), (.05, .13), (.06, .15)], 16), "#a5573a", "telha_limpa", T(.66, .37, 1.20))
    elif c == "cthulhu":
        K = ["#33353a", "#2b2d31"]; L, W = 1.50, .98; cx(P, 0, .04, .10, L, W - .16, .50, K, "ferro", .03); cx(P, 0, .02, .58, L + .08, W - .06, .05, K, "ferro", .02); [P.add(tubo([(x, -.40, 0), (x, -.34, .12)], .04, 8), K, "ferro") for x in (-.66, .66)]; P.add(tubo([(-L / 2, -.49, .60), (L / 2, -.49, .60)], .024, 8), PRATA, "metal")
        for x, y in ((-.46, -.14), (-.46, .28), (.10, -.14), (.10, .28), (.56, .06)): P.add(revol([(.16, 0), (.175, .012), (.15, .016)], 24, tampa=False), "#6a6c70", "metal", T(x, y, .628)); P.add(cil(.148, .012, 22, .003), "#26272a", "ferro", T(x, y, .628))
        P.add(cil(.146, .013, 22, .003), "#ff8a2a", "luz", T(.10, -.14, .630), brilho=.8); panela(P, -.46, -.12, .64, .18, .20, "#7d3a30", "#5a6a3a", "pintura"); frigideira(P, .56, .02, .64, .15, -1.9)
        q = P.marca(); P.add(revol([(.13, 0), (.16, .05), (.14, .14), (.05, .19), (.02, .22)], 22), "#8f9a94", "metal"); P.add(tubo([(.13, 0, .10), (.22, 0, .17), (.25, 0, .19)], [.035, .024, .018], 8), "#8f9a94", "metal"); P.add(tubo(np.array([(0, math.cos(a) * .12, .16 + math.sin(a) * .13) for a in np.linspace(0, math.pi, 10)]), .014, 6), PRETO, "ferro"); P.move(T(.10, .26, .64) @ Rz(.7), q)
        P.add(cil(.13, 1.55, 18, .02), K, "ferro", T(-.10, .47, .5)); P.add(revol([(.14, 0), (.17, .02), (.14, .05)], 18, tampa=False), LATAO, "ouro", T(-.10, .47, 1.5)); cx(P, 0, .50, .62, L, .12, .30, K, "ferro", .02); cx(P, -.42, -.46, .22, .44, .03, .26, "#ff8a2a", "luz", .01, brilho=.7); [cx(P, -.60 + i * .09, -.475, .22, .03, .03, .27, K, "ferro", .006) for i in range(5)]
    else:
        L, W = 1.70, 1.02; cx(P, 0, 0, 0, L, W, .56, ACO, "chapa", .03); cx(P, 0, -.02, .56, L + .06, W + .02, .05, "#8b95a2", "metal", .015)
        for x, co in ((-.52, MAGENTA), (.04, CIANO)): [neon(P, np.array([(x + math.cos(a) * R, -.12 + math.sin(a) * R, .625) for a in np.linspace(0, TAU, 30)]), .011, co, suave=True, base_=False) for R in (.22, .15)]
        P.add(revol([(.05, 0), (.20, .09), (.27, .16), (.255, .165), (.17, .08), (.001, .05)], 28), PRETO, "ferro", T(-.52, -.12, .65)); [P.add(tubo(np.array([(-.52 + math.cos(a) * q, -.12 + math.sin(a) * q, .735) for a in np.linspace(j, j + 3.6, 10)]), .013, 5), "#ecd9a0", "liso") for j, q in enumerate((.04, .08, .12, .155))]; [P.add(bola(.028, sub=2).t(T(-.52 + math.cos(j * 2.4) * .10, -.12 + math.sin(j * 2.4) * .10, .75)), ["#d8574a", "#7dbb4a"], "liso") for j in range(6)]
        P.add(tubo([(-.30, -.30, .80), (-.05, -.56, .84)], .022, 7), "#7a4a2e", "madeira"); panela(P, .04, -.12, .63, .17, .18, "#8b95a2", "#c2683a", "metal"); cx(P, .58, -.12, .61, .42, .50, .03, "#6b4a34", "madeira", .01); [cx(P, .46 + i * .055, -.10 + .02 * (i % 2), .64, .04, .16, .045, ["#e88a5a", "#e9e4d8", "#7dbb4a"][i % 3], "liso", .012) for i in range(5)]
        cx(P, 0, .40, .60, L, .26, .62, ESC, "chapa", .03); ventoinha(P, -.45, .40, 1.22, .11); ventoinha(P, .45, .40, 1.22, .11); cx(P, 0, .40, 1.22, .34, .18, .05, "#77818e", "chapa", .01); neon(P, [(-.78, .26, 1.18), (.78, .26, 1.18)], .015, AMBAR, base_=False)

def lareira(P, c):
    if c == "cyberpunk":
        cx(P, 0, 0, 0, 1.92, .74, .10, "#171a22", "vidro", .02); cx(P, 0, .20, .10, 1.86, .32, 1.02, ["#22262f"], "laje", .02); [cx(P, s * .84, -.04, .10, .20, .44, .82, ACO, "chapa", .03) for s in (-1, 1)]; cx(P, 0, -.10, .10, 1.44, .22, .05, "#0c0e13", "liso", .01)
        cx(P, 0, -.10, .15, 1.36, .05, .03, "#8b95a2", "metal", .008)
        for i in range(17): x = -.64 + i * .08; h = P.r.uniform(.20, .46); P.add(tubo(linha((x, -.10, .16), (x + P.r.normal(0, .03), -.12, .16 + h * .5), (x + P.r.normal(0, .05), -.14, .16 + h), n=4), np.linspace(.040, .004, 9), 6), [MAGENTA, "#ff7ad0", ROXO_][i % 3], "luz", brilho=.95)
        cx(P, 0, .16, 1.12, 1.96, .46, .06, ESC, "chapa", .02); neon(P, [(-.92, -.05, 1.16), (.92, -.05, 1.16)], .014, CIANO, base_=False); P.add(bola(.10).t(T(-.55, .20, 1.26)), "#cfd6e6", "metal"); cx(P, .15, .20, 1.18, .30, .18, .03, "#141821", "vidro", .008); [cx(P, .06 + i * .06, .20, 1.21, .03, .12, .008, ACIDO, "luz", .002, brilho=.8) for i in range(4)]; P.add(cil(.05, .20, 12), "#2f6a80", "vidro", T(.62, .22, 1.18))
    else:
        T_ = ["#e6e0d4", "#d9d2c4", "#efe9de"]; P.add(cubo(-.95, .95, -.36, .36, 0, .07), "#5d6166", "laje"); [fiada(P, s * .69 - .23, s * .69 + .23, .06, .07 + z * .13, .23, .44, .125, T_, "pedra", .05) for s in (-1, 1) for z in range(6)]
        P.add(cubo(-.48, .48, .16, .32, .05, .84), "#2a2523", "liso"); cx(P, 0, -.02, .07, .92, .34, .04, "#33302e", "ferro", .01); lenha(P, 0, .0, .64, .22); chamas(P, 0, .02, .20, .28, .40, 14); brasas(P, 0, -.05, .12, .28, 14); [P.add(tubo([(x, -.20, .08), (x, -.20, .42)], .012, 5), PRETO, "ferro") for x in np.linspace(-.44, .44, 9)]; P.add(tubo([(-.46, -.20, .42), (.46, -.20, .42)], .016, 6), LATAO, "ouro")
        viga(P, (-1.0, .21, .90), (1.0, .21, .90), .34, .10, ["#a87843", "#b98750"], "madeira"); [cx(P, x, .22, .95, w, .20, .03, co, "liso", .008) or cx(P, x, .22, .975, w - .08, .13, .008, ce, "liso", .002) for x, w, co, ce in ((-.62, .30, "#f2efe8", "#7fa6b8"), (-.24, .24, "#4a3426", "#c9b48a"))]; m0 = P.marca(); flores(P, .13, 8, ["#e08aa0", "#f3efe4"], (.05, .07)); P.move(T(.32, .20, .97), m0); vela(P, .66, .20, .95, .16, .04, "#f3efe4"); vela(P, .82, .22, .95, .10, .04, "#f3efe4")
ROXO_ = "#b47cff"

def pote(P, x, y, z, R, h, cor, tampa, acab="vidro"): P.add(revol([(R * .9, 0), (R, h * .2), (R, h * .7), (R * .75, h * .85)], 16), cor, acab, T(x, y, z)); P.add(cil(R * .80, h * .22, 16, .01), tampa, "tecido" if acab == "vidro" else "madeira", T(x, y, z + h * .82))
def prateleira(P, c):
    A, B, S, F, m, ps = EST[c]; L = 2.0; r = P.r; met = c == "cyberpunk"; t = de(c, MADC, A, ACO, ["#c9965d", "#b98750"]); e = de(c, MAD, B, ESC, ["#8d939a"]); ae = de(c, m, m, "chapa", "metal")
    P.add(cubo(-L / 2, L / 2, .20, .27, 0, 1.18), e, ae); [P.add(cubo(x - .03, x + .03, -.36, .26, 0, .66), e, ae) or P.add(cubo(x - .03, x + .03, -.14, .26, 0, 1.16), e, ae) for x in (-L / 2 + .03, 0, L / 2 - .03)]
    for k, (z, y0) in enumerate(((.62, -.36), (.88, -.15), (1.12, .04))):
        P.add(cubo(-L / 2, L / 2, y0, .24, z - .05, z), t, "madeira" if not met else "chapa"); x = -L / 2 + .10; y = (y0 + (.24 if k == 2 else (-.16, .03)[k])) / 2 + .01; W = (.18, .16, .19)[k]
        while x < L / 2 - .16:
            q = r.random(); w = .15
            if met: 
                if q < .4: cx(P, x + .09, y, z, .16, W, .16, ["#6a4a30", "#4f5a48", "#59616e"], "chapa", .015); w = .19
                elif q < .7: P.add(cil(.05, .15, 12, .01), [CIANO, MAGENTA, ACIDO, AMBAR][int(r.integers(4))], "luz", T(x + .06, y, z), brilho=.55); w = .13
                else: cx(P, x + .10, y, z, .18, W, .07, "#22262f", "chapa", .01); cx(P, x + .10, y - .03, z + .07, .10, .03, .008, ACIDO, "luz", .002, brilho=.8); w = .22
            elif q < .30: pote(P, x + .065, y, z, .062, .16, de(c, ["#b9743a", "#8a9a5a", "#c9b48a"], ["#8a7a4a", "#5a6a4a", "#7a8a80"], "", ["#c9702c", "#8aa04a", "#b23b34"])[int(r.integers(3))], de(c, "#c9b48a", "#8d7f66", "", "#d8d4c8")); w = .145
            elif q < .52: P.add(revol([(.055, 0), (.075, .07), (.045, .14), (.055, .16)], 16), de(c, ["#a5573a", "#8f4a30"], ["#6f6a5a", "#5c584c"], "", ["#e8e4da", "#5f8aa0"]), "telha_limpa" if c != "moderno" else "pintura", T(x + .08, y, z)); w = .165
            elif q < .68: saco(P, x + .10, y, z, .10, de(c, ("#bda87c",), ("#8f8464",), "", ("#c9b48a",))); w = .21
            elif q < .84: cx(P, x + .11, y, z, .20, W, .13, de(c, MADC, ["#6b5a44"], "", ["#c8a878", "#b8976a"]), "madeira" if c != "moderno" else "tecido", .012); w = .23
            else: P.add(revol([(.10, 0), (.105, .06), (.09, .075)], 20), de(c, "#e0b84a", "#a89a6a", "", "#e8c45a"), "liso", T(x + .11, y, z)) if W > .15 else livro(P, x + .10, y, z, .16, .11, False, "#6b2f2a", .1); w = .22
            x += w + .012
    if c == "cthulhu": m0 = P.marca(); cranio(P, .075); P.move(T(.02, .13, 1.19), m0)

def tonel(P, c):
    """Barrica deitada no berço, com torneira na frente (para baixo)."""
    A, B, S, F, m, ps = EST[c]; L = 1.95; R = .70; zc = .82
    for y in (-.58, .58):
        cx(P, 0, y, 0, 1.30, .20, .20, de(c, MAD, B, ESC, ["#6d747b"]), de(c, m, m, "chapa", "metal"), .02); [P.add(extr([(0, 0), (.32, 0), (.32, .40)], -.09, .09, .01), de(c, MAD, B, ESC, ["#6d747b"]), de(c, m, m, "chapa", "metal"), T(s * .30, y, .18) @ (np.eye(4) if s > 0 else Rz(math.pi)) @ Rx(math.pi / 2)) for s in (-1, 1)]
    q = P.marca()
    if c in ("dnd", "cthulhu"): barril(P, R, L, de(c, MADC, ["#6b4a34", "#5d3f2d", "#785540"]), de(c, FERRO, "#8a6a3c"), "madeira", 20); [P.add(revol([(R * k, z - .035), (R * k + .035, z - .03), (R * k + .035, z + .03), (R * k, z + .035)], 34, tampa=False), de(c, FERRO, "#8a6a3c"), "ferro") for z, k in ((L * .36, .985), (L * .64, .985))]
    else:
        t = de(c, "", "", ["#5c6a50", "#526047"], ["#b9c0c6", "#aab2b9"]); P.add(revol([(.05, 0), (R * .72, .05), (R * .96, .20), (R, .34), (R, L - .34), (R * .96, L - .20), (R * .72, L - .05), (.05, L)], 44), t, de(c, "", "", "chapa", "metal")); [P.add(revol([(R, z - .03), (R + .03, z - .02), (R + .03, z + .02), (R, z + .03)], 44, tampa=False), de(c, "", "", ESC, "#8d939a"), "metal") for z in (.42, L / 2, L - .42)]
    P.move(T(0, L / 2, zc) @ Rx(math.pi / 2), q); top = zc + R
    if c in ("dnd", "cthulhu"): P.add(cil(.085, .07, 14, .015), MADC[2], "madeira", T(0, .06, top - .01)); P.add(tubo([(0, -L / 2 + .04, zc - .38), (0, -L / 2 - .22, zc - .38)], .045, 9), LATAO, "ouro"); P.add(tubo([(0, -L / 2 - .19, zc - .38), (0, -L / 2 - .19, zc - .55)], .034, 8), LATAO, "ouro"); viga(P, (-.10, -L / 2 - .14, zc - .28), (.10, -L / 2 - .14, zc - .28), .05, .05, LATAO, "ouro", 0); caneca(P, 0, -L / 2 - .20, 0, .085)
    elif c == "cyberpunk":
        cx(P, 0, .0, top - .03, .30, .95, .05, "#141a14", "vidro", .02); cx(P, 0, 0, top + .012, .20, .82, .02, ACIDO, "luz", .008, brilho=.8); [cx(P, s * .30, -.52 + i * .14, top - .095, .13, .07, .02, "#c9a23a" if i % 2 else PRETO, "pintura", .004) for i in range(8) for s in (1,)]; cano(P, [(-.34, .60, top - .06), (-.34, .60, top + .16), (-.34, -.20, top + .16), (-.55, -.20, top - .10)], .05); P.add(cil(.08, .04, 14), "#a8453a", "metal", T(-.34, .2, top + .20)); P.add(extr(disco(.20, 24, .5, 4), 0, .02, .006), ACIDO, "luz", T(.30, -L / 2 - .02, 0), brilho=.7)
    else: P.add(cil(.20, .07, 24, .02), "#8d939a", "metal", T(0, .22, top - .02)); P.add(tubo(np.array([(math.cos(a) * .13, .22 + math.sin(a) * .13, top + .09) for a in np.linspace(0, TAU, 24)]), .018, 6), "#b23b34", "pintura"); P.add(cil(.10, .05, 22, .01), "#f2f2ee", "liso", T(0, -.36, top)); P.add(caixa(.09, .014, .01, .002), "#b23b34", "liso", T(.02, -.36, top + .05) @ Rz(.8)); P.add(tubo([(0, -L / 2 + .04, zc - .38), (0, -L / 2 - .18, zc - .38), (0, -L / 2 - .18, zc - .52)], .036, 8), PRATA, "metal")

# ================================================================ armas, celas e muralha
def arma(P, x, tipo, luz=None):
    """Arma comprida deitada ao longo de y, cano para cima da imagem."""
    m = P.marca(); mad = ["#7a4a2c", "#6b3f26"]; K = "#3d4046"
    if tipo in ("rifle", "espingarda"):
        P.add(extr([(-.035, -.46), (.075, -.46), (.060, -.16), (.030, -.05), (-.030, -.05), (-.022, -.20)], 0, .05, .015), mad, "madeira"); P.add(caixa(.20, .06, .055, .01), K, "metal", T(0, .02, 0) @ Rz(math.pi / 2)); P.add(caixa(.26, .055, .045, .012), mad, "madeira", T(0, .22, 0) @ Rz(math.pi / 2))
        [P.add(tubo([(dx, .05, .055), (dx, .50, .055)], .016, 7), "#6a6d73", "metal") for dx in ((-.017, .017) if tipo == "espingarda" else (0,))]; tipo == "rifle" and P.add(tubo([(0, -.04, .09), (0, .16, .09)], .022, 8), PRETO, "metal")
    elif tipo == "tommy": P.add(extr([(-.03, -.40), (.07, -.42), (.055, -.14), (-.03, -.10)], 0, .05, .015), mad, "madeira"); P.add(caixa(.30, .065, .06, .01), K, "metal", T(0, .02, 0) @ Rz(math.pi / 2)); P.add(cil(.085, .06, 22, .015), K, "metal", T(-.02, .10, .0)); P.add(tubo([(0, .16, .035), (0, .42, .035)], .020, 8), "#6a6d73", "metal"); P.add(caixa(.09, .05, .05, .01), mad, "madeira", T(0, .26, 0) @ Rz(math.pi / 2))
    else:
        P.add(caixa(.44, .085, .06, .015), K if tipo == "fuzil" else ACO, "chapa", T(0, -.02, 0) @ Rz(math.pi / 2)); P.add(extr([(-.03, -.44), (.06, -.44), (.05, -.22), (-.03, -.22)], 0, .05, .012), PRETO, "liso"); P.add(extr([(-.14, .03), (-.03, .07), (-.03, -.02), (-.12, -.06)], .005, .045, .008), PRETO, "liso"); P.add(tubo([(0, .18, .035), (0, .48, .035)], .018, 7), "#6a6d73", "metal"); P.add(tubo([(.01, -.08, .085), (.01, .10, .085)], .026, 9), PRETO, "metal")
        if luz: neon(P, [(.028, -.16, .064), (.028, .16, .064)], .010, luz, base_=False)
    P.move(T(x, 0, 0) @ E(1.45, 1.08, 1.1), m)
def armeiro(P, c):
    A, B, S, F, m, ps = EST[c]; L = 2.0; t = de(c, "", ["#5a3829", "#4d2f23"], ESC, ["#6d747b", "#626970"]); ac = de(c, "", "madeira", "chapa", "chapa"); inc = .52; q = P.marca()
    P.add(cubo(-L / 2, L / 2, -.54, .54, -.09, -.03), t, ac); P.add(cubo(-L / 2 + .06, L / 2 - .06, -.48, .48, -.03, -.015), de(c, "", "#3f5a48", "#14171e", "#2c3034"), "tecido"); [viga(P, (-L / 2, y, .01), (L / 2, y, .01), .09, .10, t, ac, 0) for y in (-.54, .54)]; [viga(P, (s * L / 2, -.54, .01), (s * L / 2, .54, .01), .09, .10, t, ac, 0) for s in (-1, 1)]
    lista = de(c, (), ("espingarda", "rifle", "tommy", "rifle", "espingarda"), ("laser",) * 5, ("fuzil", "fuzil", "espingarda", "fuzil", "fuzil"))
    for i, k in enumerate(lista): arma(P, -.74 + i * .37, k, [CIANO, MAGENTA, ACIDO, CIANO, AMBAR][i] if c == "cyberpunk" else None)
    [P.add(caixa(L - .16, .035, .055, .008), t, ac, T(0, y, .035)) for y in (-.30, .30)] ; P.move(T(0, .02, .52) @ Rx(inc), q)
    P.add(cubo(-L / 2, L / 2, .12, .46, 0, .62), t, ac); P.add(cubo(-L / 2, L / 2, -.42, .2, 0, .20), t, ac); c == "cyberpunk" and neon(P, [(-L / 2 + .05, -.50, .20), (L / 2 - .05, -.50, .20)], .018, VERM)

def grade_(P, c):
    """Um quadrado de grade de cela; encosta na vizinha sem emenda."""
    F = de(c, ["#58585d", "#4c4c51"], ["#4f4e4b", "#5f5648"], ESC, ["#8a9097", "#7d848b"]); ac = de(c, "ferro", "ferro", "chapa", "metal"); P.centra = False
    if c == "cyberpunk":
        P.add(cubo(-.5, .5, -.12, .12, 0, .10, .004), F, ac); P.add(cubo(-.5, .5, -.045, .045, 1.10, 1.17, .004), F, ac); [P.add(tubo([(x, 0, .1), (x, 0, 1.12)], .030, 8), VERM, "luz", brilho=1.) for x in (-.375, -.125, .125, .375)]; [P.add(cil(.055, .03, 12, .006), "#8b95a2", "metal", T(x, 0, .10)) for x in (-.375, -.125, .125, .375)]; [cx(P, x, s * .085, .10, .10, .04, .012, "#c9a23a", "pintura", .003, .5) for x in (-.25, 0, .25) for s in (-1, 1)]
        for y in (-.075, .075): P.add(tubo([(-.5, y, 1.14), (.5, y, 1.14)], .013, 6), VERM, "luz", brilho=.9)
        return
    for z, w in ((.10, .13), (1.02, .13)): P.add(cubo(-.5, .5, -w / 2, w / 2, z, z + .07, .01), F, ac)
    for x in (-.375, -.125, .125, .375):
        P.add(cil(.042, 1.2, 10, .01) if c != "moderno" else caixa(.06, .06, 1.18, .01), F, ac, T(x, 0, 0)); P.add(bola(.052, .052, .03, sub=2).t(T(x, 0, 1.10)), F, ac) if c != "dnd" else P.add(revol([(.03, 0), (.055, .05), (.03, .12), (.001, .22)], 8), F, ac, T(x, 0, 1.18))

def ameia(P, c):
    """Dois quadrados de parapeito; o lado de fora é para cima da imagem."""
    A, B, S, F, m, ps = EST[c]; P.centra = False; W = .56
    if c in ("dnd", "cthulhu"):
        P.add(cubo(-1, 1, -.24, .24, 0, .34, .002), S[1], ps); fiada(P, -1, 1, -.13, .02, .5, .27, .36, S, ps, .06, jit=.004); fiada(P, -1, 1, .13, .02, .5, .27, .36, S, ps, .06, jit=.004)
        for x in (-.5, .5): fiada(P, x - .31, x + .31, -.12, .36, .31, .25, .34, S, ps, .07); fiada(P, x - .31, x + .31, .12, .36, .31, .25, .34, S, ps, .07); P.add(bloco(.70, W + .06, .13, int(x * 9) + 11, .04, .14).t(T(x, 0, .70)), S[2], ps)
        c == "cthulhu" and musgo(P, [(-.7, .1, .84), (.35, -.1, .84), (.02, .1, .40)], .09, ("#56663f", "#66733f"), 2)
    elif c == "cyberpunk":
        P.add(cubo(-1, 1, -.22, .22, 0, .34, .004), S, "concreto")
        for x in (-.5, .5): cx(P, x, .06, .30, .66, .16, .58, ACO, "chapa", .02); cx(P, x, .15, .36, .56, .06, .46, ESC, "chapa", .015); viga(P, (x - .2, -.18, .34), (x - .2, .0, .74), .06, .06, ESC, "chapa", 0); viga(P, (x + .2, -.18, .34), (x + .2, .0, .74), .06, .06, ESC, "chapa", 0); [cx(P, x - .26 + i * .13, .06, .88, .07, .14, .008, "#c9a23a" if i % 2 == 0 else PRETO, "pintura", .002) for i in range(5)]
        neon(P, [(-1, -.17, .35), (1, -.17, .35)], .016, VERM, base_=False)
    else:
        def fila(xs, y, z, a=0): [P.add(bloco(.46, .27, .19, int(P.r.integers(999)), .09, .42).t(T(x, y + P.r.normal(0, .012), z) @ Rz(a + P.r.normal(0, .05))), ["#b9a67c", "#a8956c", "#c7b58c"], "tecido", var=.08, tinta=lambda v: 1 - .25 * np.clip((np.abs(v[:, 0] - x) - .17) / .06, 0, 1)) for x in xs]
        for y in (-.14, .14): fila((-.78, -.32, .14, .60), y, 0); fila((-.62, -.16, .30, .74), y, .15)
        for x in (-.5, .5): fila((x,), -.13, .30); fila((x,), .13, .30); fila((x - .10, x + .12) if x < 0 else (x,), 0, .45, 1.57 if x < 0 else 0)
        P.add(cubo(-1, 1, -.2, .2, 0, .24, .002), "#8f7f5c", "tecido")

def altar(P, c):
    if c == "cyberpunk":
        cx(P, 0, 0, 0, 2.0, 1.06, .16, ESC, "chapa", .04); cx(P, 0, .04, .16, 1.72, .80, .58, ["#22262f"], "laje", .03); cx(P, 0, .04, .74, 1.86, .92, .08, ACO, "chapa", .02); neon(P, [(-.86, -.36, .83), (.86, -.36, .83), (.86, .44, .83), (-.86, .44, .83)], .015, MAGENTA, True, base_=False)
        P.add(cil(.26, .06, 6), ESC, "chapa", T(0, .14, .82)); q = P.marca(); P.add(bola(.15, .17, .16, 2, .03).t(T(0, 0, .16)), "#cfd6e6", "metal"); [P.add(bola(.040).t(T(s * .06, -.10, .24)), CIANO, "luz", brilho=1.) for s in (-1, 1)]; P.add(tubo(np.array([(math.cos(a) * .30, .06 + math.sin(a) * .30, .20) for a in np.linspace(0, TAU, 34)]), .018, 7), AMBAR, "luz", brilho=1.); [P.add(tubo(linha((math.cos(a) * .10, .10, .10), (math.cos(a) * .3, .26, .04), (math.cos(a) * .55, .22 + .1 * math.sin(a * 3), .0), n=5), .016, 6), ["#7a3038", "#1c1f27", "#2f6a80"][k % 3], "liso") for k, a in enumerate((.1, .7, 1.4, 1.9, 2.5, 3.0))]; P.move(T(0, .14, .88), q)
        for x, h in ((-.70, .20), (-.56, .13), (-.64, .10), (.68, .18), (.54, .12)): P.add(cil(.045, h, 10, .01), "#d8c9e0", "liso", T(x, -.14 + h, .82)); P.add(cil(.022, .06, 8, .01), MAGENTA if x < 0 else CIANO, "luz", T(x, -.14 + h, .82 + h), brilho=1.)
        cx(P, .30, -.18, .82, .28, .18, .02, "#141821", "vidro", .006); glifos(P, .30, -.18, .845, .24, .12, 2, ACIDO); [P.add(cil(.05, .02, 14), OURO, "ouro", T(-.28 + i * .07, -.20 + .03 * (i % 2), .82 + .015 * i)) for i in range(4)]
    else:
        cx(P, 0, 0, 0, 2.1, 1.10, .12, ["#d3ccbd", "#c7c0b1"], "pedra", .02); [cx(P, x, 0, .12, .30, .66, .62, ["#e3ddd0"], "pedra", .03) for x in (-.72, .72)]; cx(P, 0, 0, .74, 1.96, .92, .10, ["#eae5da"], "pedra", .02)
        q = P.marca(); toalha(P, .92, 2.02, .84, "#fbfaf5", OURO); P.move(Rz(math.pi / 2), q); toalha(P, .50, .98, .86, "#5a7f5a", OURO); livro(P, 0, -.04, .88, .42, .30, True, "#7a2a2a"); [vela(P, x, .22, .86, .26, .042, "#fbf6e6") for x in (-.62, .62)]; calice(P, .40, .10, .87, .075)
        for x in (-.84, .84): P.add(revol([(.07, 0), (.10, .08), (.07, .16), (.09, .18)], 18), "#eef0ee", "pintura", T(x, .0, .86)); m0 = P.marca(); flores(P, .16, 9, ["#f3efe4", "#f0d9e0", "#f6e3a0"], (.055, .08)); P.move(T(x, .0, .98), m0)

def registra(c):
    def p(id, nome, grupo, medida, fn, **k): peca(id, id, nome, grupo, medida=medida, **k)(lambda P: fn(P, c))
    I = "interior"
    if c == "cyberpunk": p("escada", "Escada", I, (1.5, 2.2), lambda P, c: escada_metal(P)); p("estante", "Estante", I, (2, .62), estante_neon)
    p("escadaCaracol", "Escada caracol", I, (2, 2), escada_caracol); p("alcapao", "Alçapão", I, (1.12, 1.12), alcapao, chato=True)
    if c in ("cyberpunk", "moderno"): p("trono", de(c, "", "", "Trono de comando", "Poltrona de honra"), I, None, trono); p("lareira", "Lareira", I, None, lareira); p("altar", "Altar", I, None, altar)
    p("mesaBanquete", "Mesa de banquete", I, None, mesa_banquete); p("camaDossel", de(c, "Cama com dossel", "Cama com dossel", "Cama-casulo", "Cama com dossel"), I, None, cama_dossel); p("guardaRoupa", "Guarda-roupa", I, None, guarda_roupa); p("lustre", "Lustre", I, None, lustre)
    if c != "dnd": p("armeiro", "Armeiro", I, None, armeiro)       # em D&D o nome é da loja; o suporte é a família armas
    if c != "moderno": p("fogao", "Fogão", I, None, fogao)
    p("grade", "Grade", I, None, grade_, quadro=(1, de(c, .20, .20, .28, .20))); p("tonel", de(c, "Tonel", "Tonel", "Tanque deitado", "Tanque de inox"), I, None, tonel); p("prateleira", "Prateleira", I, None, prateleira)
    p("ameia", de(c, "Ameia", "Ameia", "Parapeito blindado", "Barricada de sacos"), "construcoes", None, ameia, quadro=(2, .68)); p("bocaCaverna", de(c, "Boca de caverna", "Boca de caverna", "Boca de túnel", "Entrada de mina"), "construcoes", None, boca_caverna)

def estante_neon(P, c):
    estante(P, 2.0, .62, ACO, acab="chapa", lombos=["#2f6a80", "#7a2f5a", "#3a4250", "#8a7a3a", "#3f5a48", "#59616e"], caveira=False); neon(P, [(-.94, -.30, 1.0), (.94, -.30, 1.0)], .014, CIANO, base_=False); cx(P, -.06, .13, 1.31, .26, .20, .05, "#141821", "vidro", .01); glifos(P, -.06, .13, 1.37, .2, .14, 2, MAGENTA)
