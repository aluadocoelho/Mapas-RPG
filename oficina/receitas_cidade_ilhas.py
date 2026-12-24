# Peças da cidade em ilhas flutuantes (T-045). A folha pronta fica em prototipos/cidades/ilhas/pecas.js.
# Tudo o que passa da borda desce abaixo de z = 0: de cima vira rocha recuada, inclinado vira penhasco.
#   PECAS_TMP=<pasta> ./render.sh cidade_ilhas [ids]     depois: python ../prototipos/cidades/ilhas/ferramentas/fecha.py folha
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cidade import *
from navio import cabo, tronco, verga, bandeira, larg_proa, larg_popa, conves
from lugares import cristal

ROCHA = ["#a08a6c", "#8f7a5f", "#b09a7a", "#83705a", "#99846a"]; FUNDA = ["#7a6a5c", "#6c5e54", "#85745f", "#5f544e"]; FUNDO2 = ["#5d5552", "#514b4b", "#696058"]
RAMA = ["#6d7f3a", "#7c8c42", "#5d7034", "#889548"]; RAIZ_ = ["#7a5c3e", "#6a4e35", "#8a6b48"]; CEU = ["#6fd8e8", "#4fb0dc", "#a9ecf2"]
ARDO = ["#4f6f92", "#44617f", "#5d7fa3", "#3b5672", "#6789a8"]; PALIDA = ["#d6c8a6", "#c8b994", "#e0d4b5", "#bcab88"]; ORO = "#d8b04a"
LONA1, LONA2 = "#ead9b0", "#b2452f"

# ================================================================ a borda da ilha
def degrau_rocha(P, L, y, z, n, k, tons, acab, s):
    """Fiada de pedras lascadas que desce pela encosta."""
    r = P.r; x = -L / 2 + r.uniform(0, .15)
    while x < L / 2 - .3:
        w = min(r.uniform(.75, 1.35) * k, L / 2 - x); q = 1 - .45 * abs((x + w / 2) / (L / 2)) ** 3
        h = r.uniform(.55, .85) * k; m = pedra(w * .60, h * .62 * q, .52 * k, int(r.integers(9999)), 13, .11, 3)
        P.add(m, [tons[int(r.integers(len(tons)))]], acab, T(x + w / 2, y * q + r.uniform(-.10, .10), z + r.uniform(-.12, .10)) @ Rz(r.uniform(-.4, .4))); x += w * .80
def borda(P, i, L=3.4):
    """Beirada: barranco de terra, pedra com musgo em cima e penhasco que some na sombra. O vazio fica para -y."""
    r = P.r; P.centra = False
    degrau_rocha(P, L * .72, -1.12, -2.35, 5, .85, FUNDO2, "pedra", 3); degrau_rocha(P, L * .86, -.84, -1.45, 5, .95, FUNDA, "pedra", 2); degrau_rocha(P, L * .95, -.50, -.72, 5, .92, ROCHA[1:], "pedra", 1); degrau_rocha(P, L, -.14, -.34, 5, .78, ROCHA, "pedra_musgo", 0)
    [musgo(P, [(x, y, z)], .13) for x, y, z in zip(r.uniform(-L * .42, L * .42, 5), r.uniform(-.40, .0, 5), r.uniform(-.02, .06, 5))]
    for x in np.linspace(-L * .44, L * .44, 9): m = P.marca(); capim(P, 16, .13, .26, RAMA, .045, .75); P.move(T(x + r.uniform(-.15, .15), .14 + r.uniform(-.10, .08), -.06), m)
    if i % 2:                                      # cipó caindo
        for _ in range(2):
            x = r.uniform(-L * .34, L * .34); c = linha((x, .1, .10), (x + .1, -.35, .02), (x + r.uniform(-.2, .2), -.72, -.65), (x + r.uniform(-.3, .3), -1.15, -1.6), n=8); P.add(tubo(c, .028, 6), RAIZ_, "casca")
            for p in c[3::2]: tufo(P, tuple(p + [0, -.02, .06]), .13, RAMA[int(r.integers(4))], (.10, .07), dens=170, miolo=False)
def borda_cristal(P):
    borda(P, 0); r = P.r
    for x, y, z, R, H in ((-.25, -.72, -.80, .95, 1.25), (.55, -.98, -1.3, .75, 1.0), (-.95, -.95, -1.5, .60, .8)):
        m = P.marca(); n = 6
        for i in range(n):
            a = r.uniform(-1.2, 1.2) - math.pi / 2; w = R * (.20 if i == 0 else r.uniform(.10, .16)); h = H * (1 if i == 0 else r.uniform(.45, .85)); P.add(revol([(w * .8, 0), (w, h * .70), (.001, h)], 6).duro(), CEU[i % 3], "vidro", Rz(a) @ Ry(.95 if i == 0 else r.uniform(.5, 1.25)), brilho=.60, reflexo=1.)
        P.move(T(x, y, z), m)
def raizes(P, i):
    """Raiz grossa que passa da beira e pende no vazio."""
    r = P.r; P.centra = False
    def desce(p, d, R, comp, nv):
        n = 5; pts = [p]; q = np.array(p, float); d = np.array(d, float)
        for k in range(n):
            d = uni(d + r.normal(0, .26, 3) * [1, .5, .4] + [0, -.02, -.30]); q = q + d * comp / n; pts.append(q.copy())
        c = linha(*pts, n=5); P.add(tubo(c, R * np.linspace(1, .22, len(c)), 8), RAIZ_, "casca", var=.10)
        if nv:
            for k in (2, 3, 4): desce(pts[k], (r.uniform(-1, 1), -.5, -.4), R * (.55 - .07 * k), comp * r.uniform(.42, .7), nv - 1)
        return pts
    for k, x in enumerate(((-.62, .05, .70), (-.45, .52), (-.75, -.12, .28, .82))[i]):
        R = (.15, .10, .13, .09)[k] * r.uniform(.9, 1.1); g = r.uniform(-.35, .35); pts = [(x * .6 - g * .6, 1.15 + r.uniform(-.2, .2), -.10), (x * .8 - g * .2, .62, .05), (x + g * .15, .12, .11), (x + g * .5, -.30, -.02), (x + g * .4, -.66, -.42), (x + g * .1 + r.uniform(-.2, .2), -.98, -1.05), (x + g * -.3 + r.uniform(-.3, .3), -1.28, -1.8), (x + g * -.8, -1.5, -2.5)]
        c = linha(*pts, n=6); P.add(tubo(c, R * np.interp(np.linspace(0, 1, len(c)), [0, .3, .5, 1], [.30, 1, .95, .16]), 8), RAIZ_, "casca", var=.10)
        for j, l in ((2, 1.1), (3, 1.0), (4, .9), (5, .7)):
            if r.random() < .82: desce(pts[j], (r.choice([-1, 1]) * r.uniform(.5, 1.1), -.55, -.25), R * (.62 - .08 * (j - 2)), l * r.uniform(.8, 1.2), 1 if j < 4 else 0)
    for _ in range(5): p = (r.uniform(-.7, .7), r.uniform(-.5, .35), .10); musgo(P, [p], .11)
    for _ in range(4 + 3 * (i == 1)): tufo(P, (r.uniform(-.8, .8), r.uniform(-.95, .05), r.uniform(-.7, .05)), r.uniform(.13, .22), RAMA[int(r.integers(4))], (.12, .08), dens=160)

# ================================================================ o que prende uma ilha na outra
def ponte_corda(P, i, C=2.0, W=1.5):
    """Trecho de ponte pênsil, para emendar no eixo vertical. As tábuas têm frestas: por elas se vê o mundo."""
    P.centra = False; r = P.r; n = 9; p = C / n
    for k in range(n):
        y = -C / 2 + (k + .5) * p
        if i == 1 and k == 5: continue
        g = r.normal(0, .035); L = W * r.uniform(.90, 1.02); w = p * r.uniform(.68, .84)
        if i == 2 and k == 3: P.add(caixa(L * .55, w, .055, .012, 4, .012, k), MADC, "madeira_velha", T(-L * .24, y, .02) @ Rz(.16), .18); continue
        P.add(caixa(L, w, .055, .012, 6, .014, k + i * 20), MADC if (k * 7 + i) % 5 else MAD, "madeira_velha", T(r.normal(0, .02), y, .02 + r.uniform(-.01, .01)) @ Rz(g), .18)
    yy = np.linspace(-C / 2 - .02, C / 2 + .02, 12)
    for s in (-1, 1):
        P.add(tubo(np.stack([yy * 0 + s * (W / 2 - .14), yy, yy * 0 + .085], -1), .030, 7), "#8a6d42", "tecido"); P.add(tubo(np.stack([yy * 0 + s * (W / 2 - .14), yy, yy * 0 - .01], -1), .030, 7), "#8a6d42", "tecido")
        P.add(tubo(np.stack([s * (W / 2 + .10) + .012 * np.sin(yy * math.pi), yy, .72 - .05 * np.cos(yy * math.pi)], -1), .045, 8), "#b39767", "tecido")
        for k in range(4): y = -C / 2 + (k + .5) * C / 4; P.add(tubo([(s * (W / 2 - .14), y, .04), (s * (W / 2 + .04), y + .02, .38), (s * (W / 2 + .10), y, .70)], .020, 6), "#a08455", "tecido"); P.add(bola(.055, .07, .055, sub=2).t(T(s * (W / 2 + .10), y, .70)), "#8a6d42", "tecido")
def ponte_poste(P, W=1.5):
    """Cabeceira da ponte: soleira de pedra, dois esteios grossos, corda enrolada e lanternas."""
    lajes(P, -1.15, 1.15, -.42, .45, -.02, .42, .09, PEDRAQ, irr=.09)
    for s in (-1, 1):
        x = s * (W / 2 + .14); P.add(pedra(.34, .32, .22, 5 + s, 11, .1, 3), PEDRAQ, "pedra_musgo", T(x, .02, .0)); P.add(tubo([(x, .06, 0), (x + s * .02, .02, .7), (x + s * .03, 0, 1.32)], [.13, .12, .10], 10), MAD, "madeira_velha"); P.add(cil(.13, .07, 10, .02), MADC, "madeira", T(x + s * .03, 0, 1.31))
        for k in range(4): P.add(tubo(np.array([(x + s * .02 + math.cos(a) * .145, .02 + math.sin(a) * .145, .62 + k * .055 + .01 * math.sin(a)) for a in np.linspace(0, TAU, 16)]), .03, 6), "#b39767", "tecido")
        cabo(P, (x, .05, .68), (x + s * .15, .42, .30), (x + s * .24, .70, .02), r=.028); P.add(pedra(.12, .11, .10, 9 + s, 9, .1, 2), PEDRAQ, "pedra", T(x + s * .24, .72, -.02)); viga(P, (x, 0, 1.18), (x - s * .30, -.10, 1.24), .05, .05, FERRO, "ferro", 0); lanterna(P, x - s * .30, -.10, .86, .10)
def elo(P, y, plano, k=1., tons=("#55555b", "#4a4a50", "#616168")):
    a = np.linspace(0, TAU, 26); lx, ly = .19 * k, .34 * k; c = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75 * lx, np.sin(a) * ly, a * 0], -1)
    P.add(tubo(c, .066 * k, 9), list(tons), "ferro", T(0, y, 0) @ (np.eye(4) if plano else Ry(math.pi / 2 - .22)))
def corrente_ilha(P, C=2.0):
    """Trecho de corrente de ilha, para emendar no eixo vertical: cada elo tem o tamanho de um braço."""
    P.centra = False; n = 4; [elo(P, -C / 2 + (k + .5) * C / n, k % 2 == 0) for k in range(-1, n + 1)]
def grampo(P):
    """Onde a corrente morde a ilha: bloco de pedra lavrada, argola e cunhas de ferro."""
    r = P.r; [P.add(pedra(r.uniform(.35, .5), r.uniform(.3, .42), .34, 20 + k, 12, .1, 3), ROCHA, "pedra_musgo", T(x, y, -.05)) for k, (x, y) in enumerate(((-.72, .1), (.70, .16), (-.35, .55), (.42, .58), (0, .72)))]
    P.add(bloco(1.15, .92, .52, 6, .06, .2).t(T(0, .10, 0)), PEDRAQ, "pedra"); P.add(caixa(1.24, .20, .58, .02), FERRO, "ferro", T(0, .10, 0)); [P.add(cil(.075, .09, 8, .015), FERRO, "ferro", T(x, .10, .57)) for x in (-.42, .42)]
    P.add(tubo(np.array([(math.cos(a) * .30, -.32 + math.sin(a) * .34, .34 + .10 * math.sin(a)) for a in np.linspace(0, TAU, 26)]), .085, 10), FERRO, "ferro"); m = P.marca(); elo(P, 0, True); P.move(T(0, -.80, .20) @ Rx(.25), m); [musgo(P, [(x, y, .5)], .09) for x, y in ((-.4, .42), (.45, -.18))]

# ================================================================ barcos do ar
def casco_ar(P, B, Lp, Lm, Lt, fundo, borda_, tons, faixa):
    """Casco inteiro, da proa (-y) à popa. Devolve a meia boca em cada y."""
    y0 = -(Lp + Lm + Lt) / 2; yy = np.linspace(y0, -y0, 46); t = yy - y0
    w = B / 2 * np.where(t < Lp, larg_proa("dnd", t / Lp), np.where(t > Lp + Lm, larg_popa("dnd", (t - Lp - Lm) / Lt), 1.)); w = np.maximum(w, .04)
    q = np.linspace(0, 1, 9); ergue = borda_ + .30 * np.clip(1 - t / Lp, 0, 1) ** 2 + .22 * np.clip((t - Lp - Lm) / Lt, 0, 1) ** 2; quilha = -fundo * (1 - .75 * np.clip(1 - t / Lp, 0, 1) ** 2.2 - .45 * np.clip((t - Lp - Lm) / Lt, 0, 1) ** 2)
    for s in (-1, 1):
        v = np.stack([s * w[:, None] * (q[None] ** .55) * 1.0, np.repeat(yy[:, None], 9, 1), quilha[:, None] * (1 - q[None] ** 1.7) + ergue[:, None] * q[None] ** 1.7], -1); n = 9; i = (np.arange(45)[:, None] * n + np.arange(8)[None]).ravel(); f = np.stack([i, i + 1, i + n + 1, i + n], -1)
        cor = np.array([hexa(tons[int(k) % len(tons)]) for k in (np.arange(9) * 1.0)]); cor = np.repeat(cor[None], 46, 0); cor[:, 6] = hexa(faixa); P.add(Malha(v.reshape(-1, 3), [f if s < 0 else f[:, ::-1]]), cor.reshape(-1, 3), "madeira")
        P.add(varre(np.stack([s * w, yy, ergue], -1), ret(.13, .12, .03, -.04)), MAD, "madeira")
        for z, e in ((.55, .05), (.80, .045)): P.add(varre(np.stack([s * w * (q[6] ** .55 if z < .6 else .985) * 1.01, yy, quilha * (1 - z ** 1.7) + ergue * z ** 1.7], -1), ret(.07, .05, .01, -.02)), [ORO] if z > .6 else MADC, "ouro" if z > .6 else "madeira")
    c = np.stack([yy * 0, yy, quilha - .04], -1); P.add(tubo(c, .08, 8), MAD, "madeira")
    X = np.linspace(-1, 1, 25); G = np.stack([X[None] * w[:, None] * .97, np.repeat(yy[:, None], 25, 1), np.zeros((46, 25)) + .02], -1); i = (np.arange(45)[:, None] * 25 + np.arange(24)[None]).ravel(); P.add(Malha(G.reshape(-1, 3), [np.stack([i, i + 1, i + 26, i + 25], -1)]), "#4a3423", "madeira")
    n = int(B / .17); xs = np.linspace(-B / 2, B / 2, n + 1)
    for k in range(n):
        x = (xs[k] + xs[k + 1]) / 2; ok = yy[w > abs(x) + .10]
        if len(ok) < 2: continue
        a, b = ok.min(), ok.max(); cortes = [a] + list(np.arange(a + .7 + (k % 3) * .55, b - .3, 1.7)) + [b]
        for c0, c1 in zip(cortes[:-1], cortes[1:]): P.add(caixa(B / n * .93, c1 - c0 - .015, .05, .008), ["#a67c4a", "#9a7040", "#b0874f", "#8f683a"], "madeira", T(x, (c0 + c1) / 2, .03), .16)
    return yy, w, ergue
def asa(P, s, raiz, ponta, y, z, n, corda_, tons, sobe=.55, varre_=.9, ouro=ORO):
    """Asa de lona armada em varas, como leque aberto. s = lado."""
    u = np.linspace(0, 1, 60); V = np.linspace(0, 1, 26); U, W = np.meshgrid(u, V)
    fe = lambda U: y - .35 * np.sin(U * 2.2) + varre_ * U ** 2; cr = lambda U: corda_ * (1 - .62 * U ** 1.8) * (1 + .10 * (1 - np.abs(((U * n) % 1) * 2 - 1)) * -1.6)
    X = s * (raiz + (ponta - raiz) * U); Y = fe(U) + cr(U) * W; Z = z + sobe * U ** 1.4 - .16 * np.sin(np.pi * ((U * n) % 1)) * np.sin(W * np.pi * .8) - .10 * W
    a, b = hexa(tons[0]), hexa(tons[1]); k = np.floor(U * n).astype(int); c = np.where((k % 2 == 0)[..., None], a, b); c = np.where((np.abs(W - .86) < .035)[..., None], hexa(ouro) * .9, c); c = c * (.93 + .10 * np.sin(np.pi * ((U * n) % 1)))[..., None]
    i = (np.arange(25)[:, None] * 60 + np.arange(59)[None]).ravel(); f = np.stack([i, i + 1, i + 61, i + 60], -1); P.add(Malha(np.stack([X, Y, Z], -1).reshape(-1, 3), [f if s > 0 else f[:, ::-1]]), np.clip(c, 0, 1).reshape(-1, 3), "tecido")
    P.add(tubo(np.stack([X[0], Y[0], Z[0] + .04], -1), .10 * np.linspace(1, .35, 60), 9), MAD, "madeira")
    for q in range(1, n + 1): j = min(59, int(round(q / n * 59))); P.add(tubo(np.stack([X[:, j], Y[:, j], Z[:, j] + .045], -1), np.linspace(.045, .018, 26), 7), MADC, "madeira")
    P.add(tubo(np.stack([X[-1], Y[-1], Z[-1] + .02], -1), .022, 6), "#8a6d42", "tecido"); cabo(P, (s * raiz * .3, y + .4, z + 1.3), (float(X[0, 38]), float(Y[0, 38]), float(Z[0, 38]) + .1), r=.018)
def nau(P):
    """Nau do ar: casco de oito quadrados, duas asas de lona listrada e leme em leque."""
    yy, w, e = casco_ar(P, 2.5, 3.0, 2.6, 2.4, 1.35, .42, ["#5c3b24", "#6b4528", "#754d2c", "#6b4528"], "#8a2c26")
    for s in (-1, 1): asa(P, s, 1.05, 4.7, -1.3, .55, 6, 2.6, (LONA1, LONA2)); asa(P, s, .55, 1.9, 3.0, .65, 3, 1.5, (LONA2, LONA1), .25, .7)
    m = P.marca(); [P.add(caixa(1.86 - .1 * k, 1.35, .10, .02), MADC, "madeira", T(0, 0, .42 + k * .0)) for k in range(1)]; P.add(cubo(-.90, .90, -.66, .66, 0, .44), MAD, "madeira"); tabuas(P, -.92, .92, -.70, .70, .50, .17, .05, MADC); [viga(P, (s * .92, -.7, .78), (s * .92, .7, .78), .07, .07, MAD) for s in (-1, 1)]; [P.add(caixa(.06, .06, .28, .01), MAD, "madeira", T(s * .92, y, .52)) for s in (-1, 1) for y in (-.66, -.2, .25, .66)]; vao(P, 0, .10, .5, .28, folha=None, luz=True); lanterna(P, -.62, .56, .6, .13); lanterna(P, .62, .56, .6, .13); P.move(T(0, 2.75, 0), m)
    m = P.marca(); P.add(tubo(np.array([(math.cos(a) * .27, 0, .30 + math.sin(a) * .27) for a in np.linspace(0, TAU, 24)]), .035, 7), MADC, "madeira"); [viga(P, (0, 0, .30), (math.cos(a) * .36, 0, .30 + math.sin(a) * .36), .04, .04, MAD, onda=0) for a in np.arange(6) * TAU / 6]; P.move(T(0, 2.55, .5) @ Rx(-.5), m)
    m = P.marca(); tronco(P, 2.6, .14); P.add(revol([(.42, 0), (.46, .16), (.40, .18)], 20, tampa=False), MAD, "madeira", T(0, 0, 1.75)); P.add(cil(.40, .05, 20), MADC, "madeira", T(0, 0, 1.74)); P.move(T(0, -.35, .05), m); m = P.marca(); bandeira(P, 2.75, "#2f5a7a", "#e3bf5a", 1.2); P.move(T(0, -.35, 0) @ Rz(math.pi), m)
    [cabo(P, (0, -.35, 2.45), (s * float(np.interp(y, yy, w)), y, .5), r=.02) for s in (-1, 1) for y in (-2.0, .9)]; P.add(cubo(-.42, .42, -.36, .36, 0, .10), MAD, "madeira", T(0, .95, .05)); [viga(P, (-.40, y, .17), (.40, y, .17), .05, .05, MADC) for y in (-.2, 0, .2)]
    pecas_de(P, lambda: caixote(P, .46, .36), .60, -1.35, .05, .3); pecas_de(P, lambda: caixote(P, .40, .32), -.62, -.95, .05, -.2); P.add(tubo([(0, -3.4, .45), (0, -4.35, .95)], [.10, .05], 10), MADC, "madeira"); P.add(revol([(.10, 0), (.22, .10), (.16, .26), (.001, .50)], 10), ORO, "ouro", T(0, -4.05, .74) @ Rx(1.1))
    for y in (-1.6, 1.3): P.add(pedra(.30, .30, .26, int(y * 10) + 40, 10, .08, 3), CEU, "vidro", T(0, y, -1.40), brilho=.6)
def balao(P):
    """Balão de carga: bolsa de lona costurada em gomos, rede de corda e barca de madeira embaixo."""
    L, R, Z = 3.0, 1.45, 2.35; a = np.linspace(0, TAU, 73); x = np.linspace(0, math.pi, 44); A, X = np.meshgrid(a, x); rr = R * np.sin(X) ** .72; g = 1 - .045 * np.abs(np.sin(A * 6)) ** .5 * 0 + .030 * np.abs(np.cos(A * 6)) ** .6
    v = np.stack([np.cos(A) * rr * g, -np.cos(X) * L, Z + np.sin(A) * rr * g * .86], -1); k = np.floor(A / TAU * 12 + 1e-6).astype(int); c = np.where((k % 2 == 0)[..., None], hexa("#d9b66a"), hexa("#a8483a")); fai = np.abs(X - math.pi / 2) < .16; c = np.where(fai[..., None], hexa("#ecdfb8"), c)
    i = (np.arange(43)[:, None] * 73 + np.arange(72)[None]).ravel(); P.add(Malha(v.reshape(-1, 3), [np.stack([i, i + 1, i + 74, i + 73], -1)]), c.reshape(-1, 3) * .98, "tecido")
    for q in np.linspace(.35, math.pi - .35, 7): rq = R * math.sin(q) ** .72 * 1.035; P.add(tubo(np.array([(math.cos(b) * rq, -math.cos(q) * L, Z + math.sin(b) * rq * .86) for b in np.linspace(-.6, math.pi + .6, 30)]), .026, 6), "#8a6d42", "tecido")
    for b in (.5, 1.05, 1.57, 2.09, 2.64): P.add(tubo(np.array([(math.cos(b) * R * math.sin(q) ** .72 * 1.035, -math.cos(q) * L, Z + math.sin(b) * R * math.sin(q) ** .72 * .86 * 1.035) for q in np.linspace(.18, math.pi - .18, 26)]), .022, 6), "#8a6d42", "tecido")
    m = P.marca(); yy, w, e = casco_ar(P, 1.5, 1.7, 1.4, 1.2, .55, .34, ["#6b4528", "#7a5030", "#5c3b24"], "#3f6f86"); P.move(T(0, .1, -.10), m); [cabo(P, (s * .72, y, .26), (s * 1.28, y * 1.1, 1.75), r=.022) for s in (-1, 1) for y in (-.9, 0, .9)]
    for s in (-1, 1): asa(P, s, .2, 1.45, 2.55, 2.35, 3, 1.15, ("#a8483a", "#d9b66a"), .1, .5)
    P.add(revol([(.14, 0), (.10, .16), (.001, .40)], 10), ORO, "ouro", T(0, -3.0, Z) @ Rx(math.pi / 2)); m = P.marca(); [P.add(extr([(-.07, .08), (.07, .08), (.17, .95), (-.02, 1.0)], -.015, .015, .004), MADC, "madeira", Ry(k * TAU / 3) @ Rx(math.pi / 2) @ Rz(0)) for k in range(3)]; P.move(T(0, 2.35, .35), m)
def esquife(P):
    """Esquife do ar: barquinho de dois lugares com um par de velas em pé de pato."""
    casco_ar(P, 1.0, 1.25, .8, .9, .42, .26, ["#7a5030", "#84592f", "#6b4528"], "#c98a2a")
    for s in (-1, 1): asa(P, s, .42, 1.75, -.55, .30, 4, 1.25, ("#e3d3ae", "#3f6f86"), .35, .5)
    [P.add(caixa(.78, .22, .06, .01), MADC, "madeira", T(0, y, .20)) for y in (-.35, .45)]; asa(P, 1, .0, .55, 1.1, .32, 2, .8, ("#3f6f86", "#e3d3ae"), .1, .3); asa(P, -1, .0, .55, 1.1, .32, 2, .8, ("#3f6f86", "#e3d3ae"), .1, .3); lanterna(P, 0, -1.45, .34, .09)

# ================================================================ cais, palafita, passarela
def esteios(P, L, W, fundo=1.3, n=2):
    """Mãos francesas que seguram o tablado no paredão (a ilha fica para +y)."""
    for x in np.linspace(-L / 2 + .3, L / 2 - .3, n): viga(P, (x, -W / 2 + .25, -.12), (x * .85, W / 2 - .1, -fundo), .15, .15, MAD, "madeira_velha"); viga(P, (x, -W / 2 + .1, -.12), (x, W / 2, -.12), .16, .16, MAD, "madeira_velha")
def cais_voador(P, C=4.0, W=2.8):
    """Trapiche do ar, com defensas de corda, cabeços e lanterna. A ponta livre fica para -y."""
    P.centra = False; r = P.r; esteios(P, W, C, 1.6, 2); [viga(P, (-W / 2 - .05, y, -.10), (W / 2 + .05, y, -.10), .16, .14, MAD, "madeira_velha") for y in np.linspace(-C / 2 + .15, C / 2 - .15, 5)]; tabuas(P, -W / 2, W / 2, -C / 2, C / 2, .0, .22, .07, MADC, "madeira_velha", "x", onda=.012, vao=.92)
    for s in (-1, 1):
        for y in (-C / 2 + .35, 0, C / 2 - .5): P.add(tubo([(s * (W / 2 - .12), y, -.4), (s * (W / 2 - .12), y, .52)], [.12, .11], 10), MAD, "madeira"); P.add(revol([(.10, .50), (.17, .54), (.17, .62), (.001, .68)], 12), FERRO, "ferro", T(s * (W / 2 - .12), y, 0))
        for y in (-1.1, .8): P.add(tubo(np.array([(s * (W / 2 + .10), y + math.cos(a) * .20, -.02 + math.sin(a) * .20) for a in np.linspace(0, TAU, 18)]), .075, 8), "#b39767", "tecido")
    pecas_de(P, lambda: caixote(P, .55, .45), -.75, .95, .07, .2); pecas_de(P, lambda: caixote(P, .46, .36), -.72, 1.45, .07, -.3); k = np.linspace(0, 5 * TAU, 150); P.add(tubo(np.stack([.75 + np.cos(k) * (.08 + k * .008), -.95 + np.sin(k) * (.08 + k * .008), .10 + 0 * k], -1), .03, 6), "#b39767", "tecido"); P.add(tubo([(W / 2 - .2, -C / 2 + .2, 0), (W / 2 - .2, -C / 2 + .2, 1.5)], .06, 8), MAD, "madeira"); lanterna(P, W / 2 - .2, -C / 2 + .2, 1.5, .15)
def palafita(P, i, L=4.4, W=4.4):
    """Tablado remendado do bairro pendurado. Leva um casebre em cima; a ilha fica para +y."""
    P.centra = False; r = P.r; esteios(P, L, W, 1.9, 3); [viga(P, (-L / 2, y, -.12), (L / 2, y, -.12), .15, .14, MAD, "madeira_velha", onda=.05) for y in np.linspace(-W / 2 + .2, W / 2 - .2, 5)]
    y = -W / 2; T0 = MADC + ["#8d8468", "#77705a", "#7a5030"]
    while y < W / 2 - .1:
        w = r.uniform(.17, .29); a = -L / 2 - r.uniform(-.12, .16); b = L / 2 + r.uniform(-.12, .16); c = r.uniform(-L * .3, L * .3)
        for p, q in ((a, c), (c, b)): P.add(caixa(q - p - .02, w * .92, .06, .012, 5, .02, int(y * 90) % 99), [T0[int(r.integers(len(T0)))]], "madeira_velha", T((p + q) / 2, y + w / 2, r.uniform(-.015, .02)) @ Rz(r.normal(0, .010)))
        y += w
    for _ in range(3): P.add(caixa(r.uniform(.7, 1.2), r.uniform(.5, .8), .035, .008), ["#6f7a6a", "#8a4b2a", "#77797a"], "madeira_velha", T(r.uniform(-1.6, 1.6), r.uniform(-1.8, -.9), .05) @ Rz(r.uniform(-.4, .4)))
    for s in (-1, 1): [P.add(tubo([(s * (L / 2 - .08), q, -.2), (s * (L / 2 - .06), q, .58)], .055, 7), MAD, "madeira_velha") for q in (-W / 2 + .15, -.6, .7)]; cabo(P, (s * (L / 2 - .06), -W / 2 + .15, .52), (s * (L / 2 - .02), -1.4, .44), (s * (L / 2 - .06), -.6, .52), (s * (L / 2 - .02), .1, .44), (s * (L / 2 - .06), .7, .52), r=.026)
    cabo(P, (-L / 2 + .08, -W / 2 + .15, .52), (-1, -W / 2 + .13, .42), (0, -W / 2 + .15, .50), (1, -W / 2 + .13, .42), (L / 2 - .08, -W / 2 + .15, .52), r=.026); P.add(tubo([(0, -W / 2 + .15, -.2), (0, -W / 2 + .15, .56)], .055, 7), MAD, "madeira_velha")
    if i == 1: pecas_de(P, lambda: barril(P, .26, .5), 1.75, -1.55, .05); pecas_de(P, lambda: caixote(P, .46, .36), 1.60, -.95, .05, .4)
    if i == 2: b = [(-1.9, -1.95, .75), (-1.0, -1.98, .62), (-.1, -1.95, .75)]; cabo(P, *b, r=.02); [P.add(grade(0, .36, 0, 1, 8, 8, lambda X, Y, k=k: (X - 1.75 + k * .52, -1.96 - .10 * Y, .70 - .45 * Y + .02 * np.sin(X * 12))), c, "tecido") for k, c in enumerate(("#b9a37a", "#7d5a4a", "#6c7f86"))]
def passarela(P, C=2.0, W=1.2):
    P.centra = False; r = P.r; [viga(P, (s * (W / 2 - .2), -C / 2, -.06), (s * (W / 2 - .2), C / 2, -.06), .10, .10, MAD, "madeira_velha", 0) for s in (-1, 1)]; n = 10; [P.add(caixa(W * r.uniform(.9, 1.06), C / n * .86, .055, .012, 4, .015, k), MADC + ["#8d8468"], "madeira_velha", T(r.normal(0, .03), -C / 2 + (k + .5) * C / n, .0) @ Rz(r.normal(0, .03)), .18) for k in range(n)]

# ================================================================ ilhota solta, farol e castelo
def ilhota(P, i):
    """Pedaço de terra que se soltou: gramado em cima, pedra em volta e a ponta afinando embaixo."""
    r = P.r; R = (1.25, .85, 1.6)[i]; n = 11
    P.add(extr(disco(R * .84, 30, .12, i + 2), -.30, .02, .08), "#7f8a48", "terra")
    for q, k, z, tt, ac in ((.96, 1., -.38, ROCHA, "pedra_musgo"), (.86, .95, -1.0, ROCHA[1:], "pedra"), (.62, .95, -1.7, FUNDA, "pedra"), (.34, .8, -2.4, FUNDO2, "pedra")):
        for a in np.arange(n) / n * TAU: a += r.uniform(-.2, .2); s = R * k * r.uniform(.26, .38); P.add(pedra(s * 1.15, s * .9, s * 1.05, int(r.integers(9999)), 12, .11, 3), [tt[int(r.integers(len(tt)))]], ac, T(math.cos(a) * R * q, math.sin(a) * R * q, z * (R ** .5) + r.uniform(-.1, .08)) @ Rz(a + math.pi / 2))
    P.add(pedra(R * .55, R * .5, 1.5 * R ** .5, 7 + i, 12, .12, 4), FUNDA, "pedra", T(0, 0, -2.6 * R ** .5))
    for _ in range(int(16 * R)): a = r.random() * TAU; q = R * .82 * math.sqrt(r.random()); m = P.marca(); capim(P, 14, .14, .22, RAMA, .045, .8); P.move(T(math.cos(a) * q, math.sin(a) * q, 0), m)
    if i == 0: [tufo(P, (x, y, z), q, c, (.12, .08), dens=190) for x, y, z, q, c in ((.10, .20, .42, .52, RAMA[0]), (-.30, -.10, .26, .32, RAMA[1]), (.42, -.22, .24, .28, RAMA[3]))]
    if i == 1: [P.add(revol([(w * .8, 0), (w, h * .7), (.001, h)], 6).duro(), CEU[k % 3], "vidro", T(x, y, .0) @ Rz(k * 1.3) @ Ry(.25), brilho=.6, reflexo=1.) for k, (x, y, w, h) in enumerate(((0, 0, .15, .95), (.20, .12, .10, .6), (-.16, .16, .11, .7), (-.05, -.20, .09, .45)))]
    if i == 2:                                     # ruína de coluna
        [P.add(cil(.19, h, 14, .03), MARMORE, "pedra_musgo", T(x, y, 0)) for x, y, h in ((-.7, .4, 1.3), (.1, .75, .7), (.75, .2, 1.05))]; P.add(cil(.18, .9, 14, .03), MARMORE, "pedra_musgo", T(-.2, -.45, .16) @ Rz(.6) @ Rx(math.pi / 2)); P.add(caixa(.52, .52, .12, .02), MARMORE, "pedra", T(-.7, .4, 1.3) @ Rz(.1)); m = P.marca(); tufo(P, (.55, -.55, .20), .34, RAMA[0]); P.move(np.eye(4), m)
def farol_ar(P):
    """Farol de atracação: fogo alto numa gaiola de latão, para os barcos acharem a cidade na bruma."""
    P.add(cil(1.42, .22, 12, .04), PEDRAQ, "pedra_musgo"); P.add(cil(1.08, 2.7, 32, r2=.80), PALIDA, "pedra"); [anel_pedra(P, 1.10 - z * .10, z, 14, .13, .26, PALIDA, irr=.05) for z in np.arange(.22, 2.4, .58)]; [lado(P, i, 1.95, 1.95, lambda C: P.add(caixa(.20, .10, .5, .01), VIDRO, "luz", T(0, .0, 1.35), brilho=.4)) for i in range(1, 4)]; lado(P, 0, 2.1, 2.1, lambda C: porta_(P, 0, .9, .6))
    P.add(revol([(.80, 2.5), (1.18, 2.72), (1.18, 2.88), (.7, 2.88)], 32, tampa=False), PALIDA, "pedra"); tabuas(P, -.80, .80, -.80, .80, 2.86, .18, .05, MADC); [P.add(cil(.035, .42, 7), ORO, "ouro", T(math.cos(a) * 1.10, math.sin(a) * 1.10, 2.86)) for a in np.arange(14) * TAU / 14]; P.add(tubo(np.array([(math.cos(a) * 1.10, math.sin(a) * 1.10, 3.28) for a in np.linspace(0, TAU, 40)]), .04, 7), ORO, "ouro")
    P.add(revol([(.24, 2.88), (.18, 3.05), (.48, 3.30), (.54, 3.42), (.46, 3.42), (.2, 3.3)], 20, tampa=False), "#a8842f", "ouro"); brasas(P, 0, 0, 3.34, .40, 26); chamas(P, 0, 0, 3.40, .36, .70, 16); [P.add(tubo(linha((math.cos(a) * .74, math.sin(a) * .74, 2.88), (math.cos(a) * .72, math.sin(a) * .72, 3.6), (math.cos(a) * .40, math.sin(a) * .40, 4.1), (0, 0, 4.25), n=5), .04, 7), ORO, "ouro") for a in np.arange(6) * TAU / 6 + .3]; P.add(bola(.11, sub=2).t(T(0, 0, 4.3)), ORO, "ouro")

def torre_ceu(P, x, y, R, h, topo, n=1):
    """Torre redonda de cone alto, com cornija e janelas acesas."""
    m = P.marca(); P.add(cil(R, h, 32, r2=R * .94), PALIDA, "pedra"); P.add(revol([(R * 1.12, 0), (R * 1.08, .22), (R, .34)], 32, tampa=False), PALIDA, "pedra"); [anel_pedra(P, R * .97, z, max(9, int(R * 15)), .11, .24, PALIDA, irr=.05) for z in np.arange(.4, h - .5, .62)]
    P.add(revol([(R * .94, h - .30), (R * 1.16, h - .10), (R * 1.16, h + .06), (R * .8, h + .06)], 32, tampa=False), PALIDA, "pedra"); [P.add(caixa(R * .26, .10, .46, .01), VIDRO, "luz", Rz(k * TAU / 5 + .4) @ T(0, -R * .97, h - .92), brilho=.45) for k in range(5)]
    cone_telhas(P, R * 1.22, h, topo, .28, .32, "ardosia", ARDO, "ardosia"); P.add(cil(.025, .34, 6), ORO, "ouro", T(0, 0, topo - .06)); P.add(bola(.075, sub=2).t(T(0, 0, topo + .10)), ORO, "ouro"); P.move(T(x, y, 0), m)
def castelo_ceu(P):
    """O castelo da ilha maior: terraços claros, torres de ardósia azul, nave central e pátio com jardim. Portão para -y."""
    P.centra = False
    pol = [(-3.0, -5.2), (3.0, -5.2), (5.3, -2.6), (5.3, 2.8), (3.0, 5.2), (-3.0, 5.2), (-5.3, 2.8), (-5.3, -2.6)]; P.add(extr(pol, -.2, .24, .05), PALIDA[1], "pedra"); lajes(P, -5.2, 5.2, -5.1, 5.1, .20, .62, .08, ["#c4b592", "#b5a582", "#d0c3a2", "#ab9b7a"], irr=.05, forma=lambda x, y: abs(x) < 5.0 and abs(y) < 4.95 and abs(x) * 1.04 + abs(y) * .92 < 7.55)
    n = len(pol)
    for k in range(n):                             # muro do terraço, baixo, com ameias
        a, b = np.array(pol[k]) * .965, np.array(pol[(k + 1) % n]) * .965; d = b - a; L = float(np.linalg.norm(d)); m = P.marca(); vz = 1.15 if k == 0 else 0
        for x0, x1 in (((-L / 2, -vz), (vz, L / 2)) if vz else ((-L / 2, L / 2),)): P.add(cubo(x0, x1, -.20, .20, 0, 1.05), PALIDA[1], "pedra"); fiada(P, x0, x1, 0, 1.0, .52, .50, .16, PALIDA, irr=.04); [P.add(bloco(.34, .30, .30, i, .05, .2).t(T(x, -.08, 1.14)), PALIDA, "pedra") for i, x in enumerate(np.arange(x0 + .35, x1 - .15, .72))]
        P.move(T(*((a + b) / 2), .15) @ Rz(math.atan2(d[1], d[0])), m)
    for k, (x, y) in enumerate(pol): torre_ceu(P, x * .965, y * .965, .62, 1.75 if k > 1 else 2.05, 3.0 if k > 1 else 3.35)
    m = P.marca(); P.add(cubo(-1.2, 1.2, -.34, .34, 1.45, 2.05), PALIDA, "pedra"); [P.add(bloco(.34, .72, .28, i, .05, .2).t(T(x, 0, 2.03)), PALIDA, "pedra") for i, x in enumerate((-.9, -.3, .3, .9))]; simbolo(P, T(0, -.40, 1.72) @ Rx(1.35), "estrela", k=.6); P.move(T(0, -5.02, 0), m); degraus(P, 2.0, .5, 3, PALIDA, y=-5.35, h=.08, passo=.18)
    z = .24; m = P.marca(); ca = tl(ARDO, "ardosia", "ardosia", .30, .34, falta=0)
    corpo(P, 3.0, 5.4, 2.05, "pedra", porta=0., folha=None, tijolo=PALIDA, base_=.4); telhado(P, 5.4, 3.0, 2.05, 3.55, eixo="y", cobre=ca, tons=ARDO, cor=PALIDA, acab="pedra", cume="quina", cacab="ardosia", oit=PALIDA, aba=.16); P.add(cil(.52, .07, 24, .01), "#8fd0e8", "luz", T(0, -2.76, 1.85) @ Rx(math.pi / 2), brilho=.5); P.add(tubo(np.array([(math.cos(a) * .55, -2.80, 1.85 + math.sin(a) * .55) for a in np.linspace(0, TAU, 30)]), .06, 7), ORO, "ouro"); P.move(T(0, -.1, z), m)
    m = P.marca(); corpo(P, 7.2, 2.3, 1.75, "pedra", porta=None, folha=None, tijolo=PALIDA, base_=.4); telhado(P, 7.2, 2.3, 1.75, 2.85, cobre=ca, tons=ARDO, cor=PALIDA, acab="pedra", cume="quina", cacab="ardosia", oit=PALIDA, aba=.16); P.move(T(0, .75, z), m)
    torre_ceu(P, 0, .75, 1.05, 3.05, 4.55); torre_ceu(P, -3.55, .75, .92, 2.75, 4.30); torre_ceu(P, 3.6, .70, .74, 2.35, 3.80); [torre_ceu(P, s * 1.62, -2.70, .50, 2.35, 3.60) for s in (-1, 1)]; torre_ceu(P, -1.62, 2.55, .60, 2.60, 3.95); torre_ceu(P, 1.55, 2.60, .48, 2.25, 3.45)
    for s in (-1, 1):                              # jardim dos dois lados do adro, com espelho d'água atrás
        q = P.marca(); P.add(extr([(-.85, -.95), (.85, -.95), (.85, .95), (-.85, .95)], .22, .32, .03), "#77813f", "terra"); fiada(P, -.9, .9, -1.0, .24, .4, .14, .16, PALIDA); fiada(P, -.9, .9, 1.0, .24, .4, .14, .16, PALIDA); fiada(P, -1.0, 1.0, .9, .24, .4, .14, .16, PALIDA, eixo="y"); fiada(P, -1.0, 1.0, -.9, .24, .4, .14, .16, PALIDA, eixo="y")
        tufo(P, (0, .05, 1.0), .52, "#8a8f3c" if s < 0 else "#a39b48", (.13, .09), dens=190); P.add(cil(.08, .7, 8), MAD, "casca", T(0, .05, .3)); [tufo(P, (x, y, .42), .20, t, (.09, .07)) for x, y, t in ((-.6, -.65, "#c9685a"), (.6, -.65, "#d9b75a"), (-.6, .7, "#6b7f38"), (.6, .7, "#c9685a"))]; P.move(T(s * 3.35, -1.95, 0), q)
    P.add(extr(disco(.86, 26), .2, .34, 0), "#4f93a8", "agua", T(-3.2, 3.05, 0)); q = P.marca(); anel_pedra(P, .95, .22, 17, .24, .22, PALIDA, irr=.05); P.add(revol([(.24, 0), (.20, .34), (.30, .40), (.26, .46)], 16), PALIDA, "pedra"); P.move(T(-3.2, 3.05, 0), q)
    q = P.marca(); P.add(cil(1.02, 1.5, 28), PALIDA, "pedra"); anel_pedra(P, 1.0, 1.42, 18, .22, .16, PALIDA, irr=.04); P.add(revol([(1.0, 1.5), (.96, 1.85), (.78, 2.18), (.45, 2.42), (.10, 2.50)], 32), COBRE, "ouro"); [P.add(tubo([(math.cos(a) * w, math.sin(a) * w, z) for w, z in ((1.02, 1.52), (.98, 1.87), (.80, 2.21), (.46, 2.45), (.1, 2.53))], .035, 6), ORO, "ouro") for a in np.arange(10) * TAU / 10]; P.add(caixa(.30, 1.05, .10, .02), "#2b3a44", "vidro", T(0, -.45, 2.25) @ Rx(-.6)); P.add(tubo([(0, -.2, 2.35), (0, -.85, 2.95)], [.14, .17], 12), ORO, "ouro"); P.move(T(3.05, 3.0, z) @ Rz(.7), q)      # observatório, com a luneta para fora
    for x, y, z_ in ((0, .75, 4.75), (-3.55, .75, 4.45), (3.6, .70, 3.95)): m = P.marca(); bandeira(P, 0, "#2f5a8a", "#e3bf5a", 1.1); P.move(T(x, y, z_) @ Rz(2.4), m)

# ================================================================ registro
def p(id, fam, nome, grupo, fn, **k): peca(id, fam, nome, grupo, **k)(fn)
N, C, R_ = "natureza", "construcoes", "rua"
for i in range(4): p("borda_%d" % (i + 1), "borda", "Beira de ilha", N, lambda P, i=i: borda(P, i), quadro=(3.9, 4.0))
p("borda_cristal", "borda_cristal", "Beira com pedra de voo", N, borda_cristal, quadro=(3.9, 4.6))
for i in range(3): p("raizes_%d" % (i + 1), "raizes", "Raízes penduradas", N, lambda P, i=i: raizes(P, i), quadro=(3.0, 4.6))
for i in range(3): p("ponte_corda_%d" % (i + 1), "ponte_corda", "Ponte de corda", R_, lambda P, i=i: ponte_corda(P, i), quadro=(2.0, 2.0))
p("ponte_poste", "ponte_poste", "Cabeceira de ponte", R_, ponte_poste)
p("corrente_ilha", "corrente_ilha", "Corrente de ilha", R_, corrente_ilha, quadro=(.56, 2.0)); p("grampo", "grampo", "Grampo da corrente", R_, grampo)
p("nau", "nau", "Nau do ar", R_, nau); p("balao", "balao", "Balão de carga", R_, balao); p("esquife", "esquife", "Esquife do ar", R_, esquife)
p("cais_voador", "cais_voador", "Trapiche do ar", R_, cais_voador, quadro=(3.4, 4.3))
for i in range(3): p("palafita_%d" % (i + 1), "palafita", "Tablado pendurado", C, lambda P, i=i: palafita(P, i), quadro=(4.9, 4.7))
p("passarela", "passarela", "Passarela", R_, passarela, quadro=(1.4, 2.0))
for i in range(3): p("ilhota_%d" % (i + 1), "ilhota", "Ilhota solta", N, lambda P, i=i: ilhota(P, i))
p("farol_ar", "farol_ar", "Farol de atracação", C, farol_ar); p("castelo_ceu", "castelo_ceu", "Castelo do céu", C, castelo_ceu, quadro=(11.8, 11.9))
if __name__ == "__main__": roda("cidade_ilhas")
