# Peças de navio: convés em tábuas que acompanham o casco, amurada, cavername, mastros, velas e o que vai a bordo.
# A proa das peças aponta para -y. O contorno do casco daqui é o mesmo de js/navios.js (PROA e POPA): mudar um pede mudar o outro.
from interior import *
from maquinas import tanque, mastro as torre, parabolica, solar

PROA = dict(dnd=(2.1, .66), cthulhu=(1.9, .80), cyberpunk=(1.25, .62), moderno=(1.75, .92))     # w = (1 - (1 - t)^a)^b, t da ponta ao casco cheio
POPA = dict(dnd=(2.0, .30), cthulhu=(3.2, .62), cyberpunk=(2.0, .10), moderno=(2.0, .16))       # w = 1 - k t^a, t do casco cheio ao painel
def larg_proa(c, t): a, b = PROA[c]; return (1 - (1 - np.clip(t, 0, 1)) ** a) ** b
def larg_popa(c, t): a, k = POPA[c]; return 1 - k * np.clip(t, 0, 1) ** a

# ================================================================ casco
CONVES = dict(dnd=["#a67c4a", "#9a7040", "#b0874f", "#8f683a", "#a2784a"], cthulhu=["#7d7462", "#716956", "#898069", "#655e4d", "#7a7260"], cyberpunk=["#4d5664", "#475060", "#535d6c", "#4a5462", "#505a68"], moderno=["#cf9f66", "#c4935a", "#d8aa72", "#bd8c54", "#cb9a60"])
def conves(P, c, parte, aco=False):
    """Placa de convés com 4 de boca. As tábuas correm paralelas ao casco e morrem na tábua do meio."""
    P.centra = False; B = 2.0; C = dict(proa=4.0, meio=2.0, popa=3.0)[parte]; nx, ny = int(4.0 * 110), int(C * 110)
    X, Y = np.meshgrid(np.linspace(-B, B, nx), np.linspace(-C / 2, C / 2, ny)); yy = np.linspace(-C / 2, C / 2, 1200)
    w = B * (larg_proa(c, (yy + C / 2) / C) if parte == "proa" else larg_popa(c, (yy + C / 2) / C) if parte == "popa" else np.ones(1200)); W = np.interp(Y, yy, w)
    inc = np.interp(Y, yy, np.gradient(w, yy)); D = (W - np.abs(X)) / np.sqrt(1 + np.minimum(inc, 3) ** 2)       # distância até o casco
    dentro_ = D > -.02; pint = aco; aco = aco or c == "cyberpunk"; tw = .155 if not aco else .50; k = np.floor(D / tw); f = D / tw - k; meio = np.abs(X) < (.10 if not aco else .30); lado_ = X > 0
    tons = np.array([hexa(q) for q in (["#5f7f72", "#587769", "#66877a", "#547266", "#5d7c6f"] if pint else CONVES[c])]); h = lambda a, b: (np.sin(a * 12.9898 + b * 78.233) * 43758.5453) % 1; i = (h(k, lado_ * 3 + 1) * len(tons)).astype(int) % len(tons)
    cor = tons[i] * (.93 + .14 * h(k, lado_ * 5 + 2))[..., None]; g = (Y + C / 2 + 2 * h(k, 7.)) % 2.0                       # emendas desencontradas
    borda = np.minimum(f, 1 - f) * tw; li = borda < (.009 if not aco else .010); emenda = (np.abs(g - 1) < .008); P0 = np.stack([X * .9, Y * 7, X * 0], -1)
    if aco:
        emenda = np.abs(((Y + C / 2) % 1.0) - .5) < .010; chap = h(np.floor(Y + C / 2 + .5), k * 3 + lado_); cor = tons[(chap * 5).astype(int) % 5] * (.92 + .16 * chap)[..., None]
        rug = (np.abs(((X + Y) / .16) % 1 - .5) < .10) & (np.abs(((X - Y) / .16) % 2 - 1) < .5) & (k % 2 == 1); cor = cor * np.where(rug, 1.22, 1.)[..., None]; cor = np.where(((D > .16) & (D < .21))[..., None], hexa("#c9a23a"), cor)
    grao = 1 + .10 * ruido(np.stack([D * 34, Y * 1.6 + k * 9, k * 3.1], -1).reshape(-1, 3), 3).reshape(X.shape) + .09 * ruido(np.stack([X * 1.3, Y * 1.3, X * 0], -1).reshape(-1, 3), 9).reshape(X.shape)
    if not aco:                                       # trincaniz na beira, tábua mestra no meio, pregos nas emendas
        cor = np.where((D < .15)[..., None], tons[3] * .78, cor); cor = np.where(meio[..., None], tons[1] * .84, cor); li = li | (np.abs(np.abs(X) - .10) < .009); emenda = emenda & ~meio
        prego = ((np.abs(np.abs(g - 1) - .035) < .010) & (np.abs(f - .5) * tw < .010)); cor = np.where(prego[..., None], hexa("#3a2c1e"), cor)
    cor = cor * grao[..., None]; esc = li | emenda; cor = np.where(esc[..., None], cor * (.34 if c != "moderno" else .30), cor)
    if c == "cthulhu": suj = ruido(np.stack([X * 1.1 + 4, Y * 1.1, X * 0], -1).reshape(-1, 3), 21).reshape(X.shape); cor = cor * (1 - .22 * np.clip(suj, 0, 1))[..., None]
    Z = .03 + .010 * np.clip(borda / .02, 0, 1) * ~emenda; n = nx; J, I = np.nonzero(dentro_[:-1, :-1] & dentro_[1:, 1:] & dentro_[1:, :-1] & dentro_[:-1, 1:]); q = J * n + I
    m = Malha(np.stack([X, Y, Z], -1).reshape(-1, 3), [np.stack([q, q + 1, q + n + 1, q + n], -1)]); P.add(m, np.clip(cor, 0, 1).reshape(-1, 3), "lataria_suja" if pint else "chapa" if aco else "liso", var=0)

FORA = dict(dnd=(["#6b4528", "#5c3b24", "#754d2c"], "madeira"), cthulhu=(["#2b3033", "#24292c", "#30363a"], "lataria_suja"), cyberpunk=(["#39424f", "#323b47", "#424c5a"], "chapa"), moderno=(["#e6ebee", "#dde3e7"], "pintura"))
def amurada(P, c, porta=False):
    """Um quadrado de borda: por fora o costado desce até a água, por dentro o trincaniz."""
    P.centra = False; t, ac = FORA[c]; e = .53; H = .56; r = P.r
    fx = lambda y0, y1, z0, z1, cor, a, ch=.006, x0=-e, x1=e, **k: P.add(cubo(x0, x1, y0, y1, z0, z1, ch, seg=1), cor, a, **k)
    vao = ((-e, -.21), (.21, e)) if porta else ((-e, e),)
    for i, (y, z) in enumerate(((-.12, .40), (-.17, .20), (-.22, 0), (-.27, -.20), (-.32, -.40), (-.36, -.60))):   # costado
        cor = t[i % len(t)]
        if c == "dnd" and i == 0: cor = "#8a2c26"
        if c == "cthulhu" and i == 1: cor = "#b9b7a6"
        if c == "cthulhu" and i >= 4: cor = "#7a3428"
        if c == "moderno" and i in (1, 2): cor = "#2f6fa0" if i == 1 else "#3f86b8"
        for a, b in (vao if i < 2 else ((-e, e),)): P.add(cubo(a, b, -.035, .05, 0, .235, .012 if ac == "madeira" else .004, seg=1).t(T(0, y, z) @ Rx(-.24)), cor, ac, var=.05)
    if c == "dnd": fx(-.20, -.10, .60 - .22, .62 - .17, OURO, "ouro"); fx(-.31, -.20, .02, .09, MAD[2], "madeira")
    if c == "cyberpunk": P.add(tubo([(-e, -.235, .20), (e, -.235, .20)], .020, 8), MAGENTA, "luz", brilho=1.); [P.add(bola(.018, sub=1).t(T(x, -.17, .52)), "#8b95a2", "metal") for x in (-.4, -.15, .15, .4)]
    if c == "moderno":                               # balaústre aberto com corrimão de teca
        fx(-.12, .02, 0, .16, t[0], ac); [P.add(tubo([(x, -.04, .1), (x, -.02, H)], .020, 7), PRATA, "metal") for x in (-.25, .25)]; [P.add(tubo([(-e, -.03, z), (e, -.03, z)], .012, 6), PRATA, "metal") for z in (.28, .42)]; fx(-.10, .06, H, H + .055, ["#b98750"], "madeira", .015)
    else:
        for a, b in vao: fx(-.07, .07, 0, H, de(c, MAD, ["#5e6a66", "#56625e"], ACO, ""), de(c, "madeira", "lataria_suja", "chapa", ""), x0=a, x1=b)
        if porta: fx(-.07, .07, 0, .12, MAD, "madeira", x0=-.22, x1=.22); fx(-.07, .07, .44, H, MAD, "madeira", x0=-.22, x1=.22); P.add(cubo(-.20, .20, -.02, .02, 0, .34, .01).t(T(0, -.17, .50) @ Rx(1.9)), "#8a2c26", "madeira"); [viga(P, (x, -.18, .52), (x, -.46, .60), .04, .02, FERRO, "ferro", 0) for x in (-.11, .11)]
        for x in (-.25, .25): P.add(cubo(x - .045, x + .045, .05, .17, 0, H - .02, .012), de(c, MADC, "#4c5753", ESC, ""), de(c, "madeira", "lataria_suja", "chapa", ""))
        fx(-.13, .15, H, H + .075, de(c, ["#8a5a32"], ["#6f4a33"], ESC, ""), de(c, "madeira", "madeira", "chapa", ""), .02)
        if c == "cthulhu": P.add(bola(.028, sub=2).t(T(0, .0, H + .08)), LATAO, "ouro")
        if c == "cyberpunk": [fx(-.12, .14, H + .070, H + .080, "#c9a23a", "pintura", .002, x0=x, x1=x + .10) for x in (-.45, -.20, .05, .30)]
        if c == "dnd": pregos(P, [(x, .01, H + .078) for x in (-.4, -.13, .13, .4)], .018, "#4a3a2a")
    P.add(cubo(-e, e, .07, .30, 0, .045, .01, seg=1), de(c, ["#7a5030"], ["#5a5344"], ESC, ["#9a6d40"]), "chapa" if c == "cyberpunk" else "madeira", tinta=lambda v: np.interp(v[:, 1], [.06, .16, .30], [.55, .85, 1.]))

def cavername(P, c):
    """Parede do casco vista por dentro: forro, cavernas e dormente. Cobre o muro que está embaixo."""
    P.centra = False; e = .53; H = 1.20; md = c in ("dnd", "cthulhu"); t, ac = (["#6b4528", "#5c3b24"], "madeira") if c == "dnd" else (["#3a4144", "#32393c"], "lataria_suja") if c == "cthulhu" else (["#424c5a", "#39424f"], "chapa") if c == "cyberpunk" else (["#dfe5e8", "#d3dade"], "pintura")
    t2 = de(c, MADC, ["#5e6a66"], ESC, ["#b9c3c9"]); P.add(cubo(-e, e, -.20, .06, 0, H - .03, .006), t, ac)
    for i in range(3): P.add(cubo(-e, e, -.19 + i * .125, -.19 + (i + .92) * .125, H - .05, H + .01 * (i % 2), .010, seg=2), t, ac, var=.10)
    for x in (-.25, .25):
        P.add(cubo(x - .07, x + .07, .02, .27, 0, H - .16, .02), t2, ac if c != "dnd" else "madeira"); P.add(varre([(x, .30, .0), (x, .25, .4), (x, .22, .8), (x, .30, 1.02), (x, .40, 1.10)], ret(.13, .13, .02)), t2, ac if c != "dnd" else "madeira", tinta=lambda v: np.interp(v[:, 2], [.2, 1.1], [.7, 1.1])); P.add(cubo(x - .075, x + .075, -.17, .14, H, H + .035, .012), t2, ac if c != "dnd" else "madeira")
        md or pregos(P, [(x, y, H + .038) for y in (-.12, .08)], .016, "#8b95a2")
    if c == "cyberpunk": P.add(tubo([(-e, .10, H - .02), (e, .10, H - .02)], .022, 8), CIANO, "luz", brilho=.9)
    if c == "cthulhu": P.add(tubo([(-e, .15, .92), (e, .15, .92)], .045, 9), "#8a5a3a", "ferro")
    if c == "moderno": P.add(tubo([(-e, .13, 1.0), (e, .13, 1.0)], .035, 9), "#c9a23a", "pintura")

def antepara(P, c):
    P.centra = False; H = 1.18; t = de(c, MADC, ["#7a5540", "#6b4937", "#85604a"], ACO, ["#e3e8ea"]); k = 6
    for i in range(k): x = -.5 + (i + .5) / k; P.add(caixa(.98 / k, .19, H - .03, .008), t, de(c, "madeira", "madeira", "chapa", "pintura"), T(x, 0, 0), .12)
    P.add(cubo(-.505, .505, -.165, .165, H - .05, H + .02, .014, seg=2), de(c, ["#7a5030"], ["#4a3226"], ESC, ["#b98750"]), de(c, "madeira", "madeira", "chapa", "madeira"))
    for x in (-.5, .5): P.add(cubo(max(-.505, x - .06), min(.505, x + .06), -.15, .15, 0, H + .03, .01), de(c, MAD, ["#4a3226"], ESC, ["#b98750"]), de(c, "madeira", "madeira", "chapa", "madeira"))

# ================================================================ mastros e velas
CORDA_ = "#c4ab7c"; LONA = ["#e6dcc0"]
def cabo(P, *pts, r=.016, cor=CORDA_): P.add(tubo(linha(*pts, n=6) if len(pts) > 2 else np.array(pts, float), r, 6), cor, "tecido")
def verga(P, L, y, z, cor=MADC, r=.07): t = np.linspace(-1, 1, 11); P.add(tubo(np.stack([t * L / 2, t * 0 + y, t * 0 + z], -1), r * (1 - .45 * np.abs(t) ** 2), 10), cor, "madeira")
def tronco(P, H, r=.13, cor=MADC, topo=None):
    P.add(tubo([(0, 0, 0), (0, 0, H * .6), (0, 0, H)], [r, r * .9, r * .5], 14), cor, "madeira"); P.add(revol([(r * 2.1, 0), (r * 2.0, .10), (r * 1.2, .16)], 16), MAD, "madeira"); [P.add(revol([(r * 1.02, z - .03), (r * 1.18, z), (r * 1.02, z + .03)], 16, tampa=False), CORDA, "tecido") for z in (H * .22, H * .42)]
    P.add(bola(r * .75).t(T(0, 0, H + .02)), topo or OURO, "ouro")
def gavea(P, z, R=.44):
    P.add(cil(R * .80, .06, 24), MAD, "madeira", T(0, .02, z)); [P.add(caixa(.10, .035, .30, .01), MADC, "madeira", T(math.cos(a) * R, .02 + math.sin(a) * R, z) @ Rz(a + math.pi / 2)) for a in np.arange(16) / 16 * TAU]; P.add(revol([(R - .02, z + .28), (R + .05, z + .29), (R + .05, z + .34), (R - .02, z + .35)], 28, tampa=False), MAD, "madeira", T(0, .02, 0))
def pano_vela(P, Lt, Lb, zt, zb, y, barriga, desenho=None, tons=("#ebe1c6", "#dfd3b4")):
    """Vela redonda cheia de vento: presa na verga de cima, solta embaixo pelos dois punhos."""
    a, b = hexa(tons[0]), hexa(tons[1])
    def f(U, V): s = np.sin(np.clip(V, 0, 1) * math.pi * .86) ** .8 * (1 - .55 * U ** 4); l = (Lt * (1 - V) + Lb * V) / 2; return U * l * (1 - .05 * np.sin(V * math.pi)), y - barriga * s - .10 * V - .02 * np.sin(U * 24) * (1 - V), zt - (zt - zb) * V + .16 * V * (1 - U ** 2) * (V > .5) * (V - .5) * 2 + .012 * np.sin(U * 40)
    def cor(U, V): c = np.where((np.floor((U + 1) * 5.5).astype(int) % 2 == 0)[:, None], a, b); c = np.where((np.abs(((U + 1) * 5.5) % 1 - .5) > .47)[:, None], c * .80, c); c = c if desenho is None else desenho(U, V, c); return c * (1.05 - .18 * V)[:, None]
    m = grade(-1, 1, 0, 1, 90, 44, f); P.add(m, np.clip(cor(m.loc[:, 0], m.loc[:, 1]), 0, 1), "tecido"); q = m.v.reshape(44, 90, 3); [P.add(tubo(k, .020, 6), CORDA_, "tecido") for k in (q[:, 0], q[:, -1], q[-1])]; return q
def sol_vela(U, V, c): x = U * 2.1; y = (V - .46) * 2.0; r = np.hypot(x, y); a = np.arctan2(y, x); m = (r < .34) | ((r > .40) & (r < .40 + .26 * np.abs(np.cos(a * 6)) ** .6 + .02)); return np.where(m[:, None], hexa("#a8342c"), c)
def bandeira(P, z, cor, cor2, k=1.): P.add(grade(0, .80 * k, -.14 * k, .14 * k, 26, 8, lambda X, Y: (Y * .35 + .07 * np.sin(X * 9), -X, z + Y * (1 - .55 * X / (.8 * k)))), None, "tecido") if False else pano(P, 0, .80 * k, -.15 * k, .15 * k, lambda X, Y: (Y * .5 * (1 - .8 * X / k) + .07 * np.sin(X * 8), -X, z + .8 * Y * (1 - .8 * X / k)), None, lambda x, y: np.where((np.abs(y) < .05 * k)[:, None], hexa(cor2), hexa(cor)), 30, 8)

def vela_aberta(P):
    H = 3.5; tronco(P, H); verga(P, 4.7, -.16, 2.25); verga(P, 3.3, -.15, 3.20, r=.055); q = pano_vela(P, 4.4, 4.6, 2.22, .62, -.24, .78, sol_vela); pano_vela(P, 3.0, 4.1, 3.17, 2.32, -.22, .46); gavea(P, 2.42)
    for s in (-1, 1): cabo(P, (s * 2.25, -.16, 2.25), (0, 0, 3.05)); cabo(P, tuple(q[-1, 0 if s < 0 else -1]), (s * 2.35, .9, .55), (s * 2.4, 1.3, .30)); cabo(P, (s * 1.6, -.15, 3.2), (0, 0, 3.45)); cabo(P, (s * 2.3, -.16, 2.25), (s * 1.9, .9, 1.2), (s * 1.7, 1.25, .35))
    bandeira(P, H - .02, "#a8342c", "#e3bf5a")
def mastro_dnd(P):
    """Mastro com as velas ferradas: a lona enrolada nas vergas."""
    H = 3.5; tronco(P, H); gavea(P, 2.42)
    for L, z, R in ((4.7, 2.10, .155), (3.2, 3.12, .115)):
        verga(P, L, -.15, z, r=.07 if L > 4 else .055); x = np.linspace(-L * .46, L * .46, 60); P.add(tubo(np.stack([x, -.17 + 0 * x, z + .10 + .015 * np.sin(x * 9)], -1), R * (.62 + .38 * np.abs(np.sin(x * math.pi / .46)) ** .5) * (1 - .35 * np.abs(x / (L * .46)) ** 3), 14), LONA, "tecido")
        [P.add(tubo(np.array([(X, -.17 + math.cos(a) * R * .75, z + .10 + math.sin(a) * R * .75) for a in np.linspace(0, TAU, 14)]), .018, 6), "#8a6a3c", "tecido") for X in np.arange(-math.floor(L * .46 / .46), math.floor(L * .46 / .46) + 1) * .46]
        [cabo(P, (s * L * .48, -.15, z), (0, 0, z + .75 if z < 3 else H)) for s in (-1, 1)]
    bandeira(P, H - .02, "#a8342c", "#e3bf5a", .8)
def vela_latina(P, c):
    """Vela triangular no sentido do barco, com a retranca para trás."""
    br = c == "moderno"; H = 3.3; cor = ["#f4f5f2"] if br else MADC; (P.add(tubo([(0, 0, 0), (0, 0, H)], [.07, .05], 12), PRATA, "metal") if br else tronco(P, H, .11)); a, b = (hexa("#f7f8f5"), hexa("#e6ebee")) if br else (hexa("#ebe1c6"), hexa("#dfd3b4"))
    if br: C = 2.7; f = lambda U, V: (.40 * np.sin(np.clip(U, 0, 1) * math.pi) * np.sin(np.clip(V * .9 + .1, 0, 1) * math.pi) ** .7, .06 + U * C * (1 - V), .50 + V * (H - .62)); viga(P, (0, 0, .46), (0, C + .1, .44), .09, .09, PRATA, "metal", 0)
    else: f = lambda U, V: (.46 * np.sin(np.clip(U, 0, 1) * math.pi) * np.sin(np.clip(V * .85 + .15, 0, 1) * math.pi) ** .7 - .08, (-1.25 + 3.0 * V) + (1.55 - (-1.25 + 3.0 * V)) * U, (.75 + 2.7 * V) + (.55 - (.75 + 2.7 * V)) * U); P.add(tubo([(-.12, -1.35, .66), (-.12, .25, 2.1), (-.12, 1.85, 3.54)], [.045, .07, .035], 10), MADC, "madeira")
    lis = lambda u, v: np.where((np.abs((v * 7) % 1 - .5) > .46)[:, None], b * .82, np.where((v > .62)[:, None] & br, hexa("#2f6fa0"), np.where((np.floor(v * 7).astype(int) % 2 == 0)[:, None], a, b)))
    pano(P, 0, 1, 0, 1, f, None, lis, 50, 60)
    if br: g = lambda U, V: (-.30 * np.sin(U * math.pi) * np.sin(np.clip(V * .9 + .1, 0, 1) * math.pi) ** .7, -(1.9 - 1.9 * V) + U * (1.6 * (1 - V)), .45 + V * (H - .9)); pano(P, 0, 1, 0, 1, g, None, lambda u, v: np.where((np.abs((v * 6) % 1 - .5) > .46)[:, None], b * .82, a), 40, 50); [cabo(P, (0, y, .4), (0, 0, H), cor="#c9d0d6", r=.012) for y in (-2.0, 2.85)]
    else: cabo(P, (-.1, 1.55, .55), (-.05, 1.8, .2)); bandeira(P, H, "#a8342c", "#e3bf5a", .7)
def enxarcia(P):
    """Escada de corda da amurada até o mastro."""
    b0, b1, tp = np.array([-.80, -1.2, .50]), np.array([.80, -1.2, .50]), np.array([0, 1.25, 2.45]); L = lambda u, v: (b0 * (1 - u) + b1 * u) * (1 - v) + (tp + [(u - .5) * .30, 0, 0]) * v
    for u in np.linspace(0, 1, 5): P.add(tubo([L(u, 0), L(u, .5), L(u, 1)], .026, 7), "#7a5c38", "tecido"); P.add(bola(.055, .055, .035, sub=2).t(T(*L(u, .02))), MAD[2], "madeira")
    for v in np.linspace(.07, .93, 13): P.add(tubo([L(0, v), L(.5, v) - [0, 0, .015], L(1, v)], .017, 6), CORDA_, "tecido")
    P.add(cubo(-.95, .95, -1.32, -1.10, .44, .50, .015), MAD, "madeira")

def mastro_carga(P, c):
    if c == "cthulhu":
        H = 3.0; A = "#8a6a3a"; P.add(tubo([(0, 0, 0), (0, 0, H)], [.13, .075], 14), A, "madeira"); P.add(revol([(.26, 0), (.24, .12), (.15, .2)], 16), "#3a4144", "ferro"); P.add(bola(.09).t(T(0, 0, H)), LATAO, "ouro")
        for s, x, y in ((-1, -.75, -2.0), (1, .8, 1.95)): P.add(tubo([(0, s * .12, .55), (x, y, 1.75)], [.065, .045], 10), A, "madeira"); cabo(P, (x, y, 1.75), (0, 0, H - .1), cor="#3a3a38"); cabo(P, (x, y, 1.72), (x, y, .75), cor="#3a3a38"); P.add(bola(.075).t(T(x, y, 1.62)), "#3a4144", "ferro"); P.add(tubo(np.array([(x + math.sin(a) * .07, y, .70 - math.cos(a) * .07) for a in np.linspace(-.4, 4.2, 10)]), .022, 6), "#55565a", "ferro")
        lanterna(P, 0, -.24, 1.5, .10); viga(P, (0, -.2, 1.76), (0, 0, 1.76), .05, .05, "#3a4144", "ferro", 0); cx(P, .30, .05, 0, .34, .30, .40, "#3a4144", "ferro", .03); P.add(tubo([(.30, -.14, .30), (.30, .26, .30)], .10, 14), "#7a5c38", "tecido")
    elif c == "cyberpunk":
        torre(P, 0, 0, 0, 2.9, .42); parabolica(P, .42, .36, .9, .30, a=.8); parabolica(P, -.42, .30, 1.3, .22, a=-1.); cx(P, 0, 0, 1.9, 1.2, .16, .12, ACO, "chapa", .02); [P.add(cil(.06, .08, 12), VERM, "luz", T(s * .55, 0, 2.02), brilho=1.) for s in (-1, 1)]; cx(P, 0, -.30, .0, .60, .34, .5, ESC, "chapa", .03); [cx(P, -.18 + i * .12, -.46, .5, .07, .03, .01, ACIDO, "luz", .002, brilho=.8) for i in range(4)]
    else:
        W = "#eef1f2"; [P.add(tubo(linha((s * .85, .15, 0), (s * .72, .05, .9), (s * .30, 0, 1.45), (0, 0, 1.5), n=5), .07, 10), W, "pintura") for s in (-1, 1)]; cx(P, 0, 0, 1.45, .70, .40, .07, W, "pintura", .02); P.add(cil(.05, .30, 10), W, "pintura", T(0, .05, 1.5)); cx(P, 0, .05, 1.80, .95, .13, .09, W, "pintura", .03); P.add(bola(.15, .15, .17).t(T(-.24, .05, 1.64)), W, "pintura"); P.add(bola(.12, .12, .14).t(T(.25, .05, 1.62)), W, "pintura"); P.add(tubo([(.33, 0, 1.5), (.36, .08, 2.6)], [.018, .006], 6), PRATA, "metal"); P.add(bola(.04).t(T(0, .05, 1.96)), VERM, "luz", brilho=1.)

def gurupes(P):
    """Gurupés com a carranca: dragão dourado olhando para a frente."""
    P.add(tubo([(0, 1.7, .42), (0, 0, .82), (0, -1.75, 1.30)], [.11, .09, .05], 12), MADC, "madeira"); P.add(extr([(-.55, 1.2), (.55, 1.2), (.16, -.35), (-.16, -.35)], .08, .16, .02), MAD, "madeira"); [viga(P, (s * .52, 1.2, .34), (s * .12, -.42, .40), .07, .10, "#8a2c26", "madeira") for s in (-1, 1)]; [P.add(caixa(1.0 - i * .17, .05, .05, .01), MADC, "madeira", T(0, 1.0 - i * .26, .16)) for i in range(5)]
    x = np.linspace(-1, 0, 30); C = np.stack([0 * x + .0, .1 + x * 1.15, .98 + x * -.36], -1); P.add(tubo(C, .085 * (.7 + .3 * np.abs(np.sin(x * 12))), 10), LONA, "tecido")
    G = ["#d8b04a", "#c79c3a"]; k = linha((0, .1, .20), (0, -.35, .34), (0, -.62, .60), (0, -.92, .58), n=7); P.add(tubo(k, np.interp(np.linspace(0, 1, len(k)), [0, .5, .8, 1], [.17, .13, .12, .09]), 12), G, "ouro"); P.add(bola(.13, .21, .11).t(T(0, -1.02, .57)), G, "ouro"); P.add(bola(.075, .13, .06).t(T(0, -1.22, .54)), G, "ouro")
    for s in (-1, 1): P.add(tubo(linha((s * .07, -.92, .66), (s * .16, -.74, .74), (s * .18, -.56, .72), n=4), [.035] * 4 + [.022] * 4 + [.006], 7), "#efe6cc", "osso"); P.add(bola(.028).t(T(s * .075, -1.06, .66)), "#a8342c", "vidro"); P.add(extr([(0, 0), (.42, .16), (.50, .42), (.30, .34), (.20, .50), (.05, .40)], 0, .03, .008), G, "ouro", T(s * .10, -.45, .46) @ E(s, 1, 1) @ Ry(-.35))
    [cabo(P, (s * .04, -1.6, 1.25), (s * .50, 1.4, .45), cor="#7a5c38") for s in (-1, 1)]

# ================================================================ no convés
def timao(P, c):
    if c in ("dnd", "cthulhu"):
        A = de(c, MADC, ["#6b4a34", "#7a5540"]); P.add(cubo(-.42, .42, -.30, .34, 0, .08), de(c, MAD, ["#4a3226"]) if c == "dnd" else ["#4a3226"], "madeira"); [P.add(caixa(.13, .20, .74, .03), A, "madeira", T(s * .16, .08, .06)) for s in (-1, 1)]; P.add(tubo([(0, -.12, .70), (0, .28, .70)], .07, 12), LATAO, "ouro")
        q = P.marca(); R = .40; P.add(varre(np.array([(math.cos(a) * R, math.sin(a) * R, 0) for a in np.linspace(0, TAU, 37)]), ret(.085, .075, .02, -.037)), A, "madeira"); P.add(revol([(R - .02, .036), (R, .045), (R + .02, .036)], 36, tampa=False), LATAO, "ouro")
        for i in range(8): a = i / 8 * TAU + .2; u = np.array([math.cos(a), math.sin(a), 0]); P.add(tubo([u * .05, u * .26, u * (R + .06), u * (R + .11), u * (R + .20)], [.030, .024, .022, .034, .026], 8), A, "madeira")
        P.add(cil(.095, .12, 18, .02), LATAO, "ouro", T(0, 0, -.06)); P.move(T(0, -.20, .74) @ Rx(.95), q)
        if c == "cthulhu": P.add(revol([(.13, 0), (.10, .06), (.08, .60), (.15, .66), (.15, .78), (.05, .86)], 18), LATAO, "ouro", T(.62, .10, 0)); P.add(cil(.11, .012, 18, .002), "#efe8d0", "liso", T(.62, .10, .80) if False else T(.62, .06, .86) @ Rx(.5)); P.add(tubo([(.62, .06, .88), (.70, -.06, .92)], .016, 6), "#a8342c", "metal")
        else: P.add(revol([(.15, 0), (.13, .5), (.16, .56)], 14), MAD, "madeira", T(.60, .10, 0)); P.add(cil(.13, .05, 20, .01), LATAO, "ouro", T(.60, .10, .56)); P.add(cil(.10, .012, 18, .002), "#efe8d0", "liso", T(.60, .10, .61)); P.add(caixa(.15, .022, .01, .002), "#a8342c", "liso", T(.60, .10, .622) @ Rz(.9))
    else:
        cy = c == "cyberpunk"; t, ac = (ESC, "chapa") if cy else (["#eef1f2"], "pintura"); cx(P, 0, -.18, 0, 1.70, .44, .62, t, ac, .04); q = P.marca(); cx(P, 0, 0, 0, 1.64, .40, .06, ACO if cy else ["#3a4046"], "chapa" if cy else "liso", .02)
        for x, w, co in ((-.52, .44, CIANO if cy else "#7fc4e0"), (.0, .44, AMBAR if cy else "#7fd0a0"), (.52, .44, MAGENTA if cy else "#7fc4e0")): cx(P, x, .03, .06, w, .25, .012, "#101820", "liso", .003); P.add(tubo(np.array([(x - w * .4 + w * .8 * u, .03 + .06 * math.sin(u * 9 + x * 5), .078) for u in np.linspace(0, 1, 24)]), .010, 5), co, "luz", brilho=.9); [cx(P, x - .15 + i * .10, -.13, .06, .05, .04, .014, [co, "#e8e2d0", VERM][i % 3], "luz" if i % 3 != 1 else "liso", .003, brilho=.7 if i % 3 != 1 else 0) for i in range(4)]
        P.move(T(0, -.16, .62) @ Rx(.28), q); q = P.marca(); P.add(tubo(np.array([(math.cos(a) * .19, math.sin(a) * .19, 0) for a in np.linspace(0, TAU, 28)]), .026, 8), "#8b95a2" if cy else PRATA, "metal"); [P.add(tubo([(0, 0, -.02), (math.cos(a) * .19, math.sin(a) * .19, 0)], .016, 6), "#8b95a2" if cy else PRATA, "metal") for a in (1.57, 3.66, 5.76)]; P.move(T(0, .16, .66) @ Rx(-.5), q); P.add(tubo([(0, 0, .5), (0, .14, .64)], .03, 8), PRETO, "metal")
        cadeira_ = P.marca(); P.add(cil(.05, .36, 10), PRATA, "metal"); P.add(bloco(.42, .40, .12, 2, .03, .3).t(T(0, 0, .36)), "#2b2f38" if cy else "#e9ecec", "tecido"); P.add(bloco(.42, .10, .42, 3, .03, .3).t(T(0, .20, .42) @ Rx(-.15)), "#6a2350" if cy else "#2f6fa0", "tecido"); P.move(T(0, .62, 0), cadeira_)

def canhao(P, c):
    if c == "dnd":
        for s in (-1, 1): P.add(extr([(-.55, 0), (.62, 0), (.62, .14), (.38, .14), (.38, .24), (.14, .24), (.14, .34), (-.55, .38)], -.05, .05, .015), "#8a2c26", "madeira", T(s * .21, 0, .12) @ Rz(math.pi / 2) @ Rx(math.pi / 2)); [P.add(cil(.13, .08, 18, .015), MAD, "madeira", T(s * .28 + (0 if s > 0 else -.08), y, .13) @ Ry(math.pi / 2)) for y in (-.40, .46)]; [P.add(cil(.035, .10, 10), FERRO, "ferro", T(s * .28 + (0 if s > 0 else -.10), y, .13) @ Ry(math.pi / 2)) for y in (-.40, .46)]
        [viga(P, (-.22, y, .16), (.22, y, .16), .13, .10, MAD) for y in (-.40, .05, .46)]; q = P.marca(); K = ["#4a4a50", "#404046"]; P.add(revol([(.001, -.12), (.05, -.11), (.035, -.05), (.12, -.02), (.175, .03), (.18, .10), (.165, .14), (.165, .45), (.180, .47), (.180, .52), (.150, .55), (.125, 1.15), (.155, 1.20), (.160, 1.28), (.125, 1.31), (.08, 1.31)], 24, tampa=False), K, "ferro"); P.add(cil(.085, .01, 16, .002), "#0c0b0b", "liso", T(0, 0, 1.302)); P.add(tubo([(-.25, 0, .50), (.25, 0, .50)], .045, 10), K, "ferro"); P.move(T(0, .55, .47) @ Rx(math.pi / 2 - .03), q)
        P.add(cil(.022, .02, 8), "#1a1512", "liso", T(0, .42, .645)); cabo(P, (-.26, .52, .30), (-.42, .30, .06), (-.44, -.30, .05), (-.30, -.62, .10), r=.028); cabo(P, (.26, .52, .30), (.42, .30, .06), (.44, -.30, .05), (.30, -.62, .10), r=.028)
    elif c == "cthulhu":                            # canhão de arpão do pesqueiro
        P.add(revol([(.34, 0), (.32, .06), (.14, .12), (.11, .55), (.16, .62)], 20), "#3a4144", "ferro"); q = P.marca(); P.add(revol([(.10, -.30), (.13, -.20), (.12, .20), (.085, .30), (.075, .80), (.09, .84)], 18), "#55565a", "ferro"); P.add(tubo([(0, 0, .80), (0, 0, 1.35)], .030, 8), "#a8a49a", "metal"); P.add(revol([(.03, 1.30), (.075, 1.36), (.001, 1.58)], 6).duro(), "#c9c7b8", "metal"); [P.add(tubo([(0, 0, 1.48), (math.cos(a) * .13, math.sin(a) * .13, 1.32)], [.02, .006], 5), "#a8a49a", "metal") for a in (0, 1.57, 3.14, 4.71)]; P.add(tubo([(0, .02, -.28), (0, .14, -.62)], [.04, .03], 8), ["#6b4a34"], "madeira"); P.move(T(0, .1, .74) @ Rx(math.pi / 2), q)
        P.add(tubo(np.array([(.42 + math.cos(a) * (.10 + .012 * a / 6), .28 + math.sin(a) * (.10 + .012 * a / 6), .04 + a * .0035) for a in np.linspace(0, 50, 220)]), .022, 6), CORDA_, "tecido"); cabo(P, (.42, .18, .22), (.30, -.10, .60), (.04, -.80, .74), r=.018)
    else:
        P.add(cil(.66, .10, 12, .03), ESC, "chapa"); neon(P, np.array([(math.cos(a) * .58, math.sin(a) * .58, .11) for a in np.linspace(0, TAU, 36)]), .014, VERM, suave=True, base_=False); P.add(revol([(.42, .1), (.46, .26), (.36, .60), (.22, .70)], 8).duro(), ACO, "chapa"); cx(P, 0, .16, .40, .62, .64, .34, ["#4d5664"], "chapa", .06)
        for s in (-1, 1): P.add(tubo([(s * .16, -.10, .56), (s * .16, -1.02, .60)], .055, 12), "#77818e", "metal"); [P.add(tubo([(s * .16, y, .56 - y * .04), (s * .16, y - .06, .56 - y * .04)], .078, 12), ESC, "chapa") for y in (-.30, -.52, -.92)]; P.add(cil(.03, .02, 8), PRETO, "liso", T(s * .16, -1.02, .60) @ Rx(math.pi / 2)); cx(P, s * .40, .22, .36, .20, .44, .26, "#5c6a50", "chapa", .03)
        P.add(bola(.07).t(T(0, -.14, .72)), VERM, "luz", brilho=1.); cx(P, 0, .30, .74, .30, .20, .03, "#c9a23a", "pintura", .006)

def escotilha(P, c):
    L, W = 2.0, 1.6; t = de(c, MAD, ["#4c5753", "#434d4a"], ESC, ["#dfe5e8"]); ac = de(c, "madeira", "lataria_suja", "chapa", "pintura"); w = .15; h = .24; P.add(cubo(-L / 2 + .1, L / 2 - .1, -W / 2 + .1, W / 2 - .1, 0, .06), "#0f0c0a", "liso", var=0)
    for s in (-1, 1): viga(P, (-L / 2, s * (W / 2 - w / 2), h / 2), (L / 2, s * (W / 2 - w / 2), h / 2), w, h, t, ac, .004); viga(P, (s * (L / 2 - w / 2), -W / 2 + w, h / 2), (s * (L / 2 - w / 2), W / 2 - w, h / 2), w, h, t, ac, .004)
    if c == "dnd":
        [P.add(caixa(L - 2 * w, .070, .06, .012), MADC, "madeira", T(0, y, h - .11), .10) for y in np.linspace(-W / 2 + w + .09, W / 2 - w - .09, 8)]; [P.add(caixa(W - 2 * w, .070, .06, .012), MADC, "madeira", T(x, 0, h - .085) @ Rz(math.pi / 2), .10) for x in np.linspace(-L / 2 + w + .09, L / 2 - w - .09, 11)]; [argola(P, s * .70, .05, h - .02, .08) for s in (-1, 1)]
    elif c == "cthulhu":
        pano(P, -L / 2 + .06, L / 2 - .06, -W / 2 + .06, W / 2 - .06, lambda X, Y: (X, Y, h + .06 - .05 * np.clip((np.abs(X) - .75) / .2, 0, 1) - .05 * np.clip((np.abs(Y) - .55) / .2, 0, 1) + .012 * np.sin(X * 9 + Y * 4) + .02 * np.abs(np.sin(X * 4.2))), ["#5f6650"]); [viga(P, (x, -W / 2 + .05, h + .08), (x, W / 2 - .05, h + .08), .06, .03, "#3a4144", "ferro", 0) for x in (-.55, 0, .55)]; cabo(P, (-.95, -.75, h + .05), (0, 0, h + .13), (.95, .75, h + .05), r=.02); cabo(P, (-.95, .75, h + .05), (0, 0, h + .14), (.95, -.75, h + .05), r=.02)
    elif c == "cyberpunk":
        [cx(P, s * .43, 0, .10, .84, W - .32, .12, ACO, "chapa", .02) for s in (-1, 1)]; [cx(P, s * .43, -.42 + i * .28, .215, .66, .05, .02, ESC, "chapa", .006) for s in (-1, 1) for i in range(4)]; neon(P, [(0, -W / 2 + .18, .23), (0, W / 2 - .18, .23)], .018, AMBAR, base_=False); [cx(P, -L / 2 + .12 + i * .22, s * (W / 2 - .07), h, .11, .13, .008, "#c9a23a", "pintura", .002) for i in range(9) for s in (-1, 1)]
    else:
        [cx(P, x, 0, h - .06, .54, W - .32, .07, ["#e9edf0"], "pintura", .02) for x in (-.57, 0, .57)]; [cx(P, x, 0, h + .008, .40, W - .52, .012, "#7fa9bd", "vidro", .004) for x in (-.57, 0, .57)]; [P.add(tubo([(x - .10, -.58, h + .03), (x + .10, -.58, h + .03)], .018, 7), PRATA, "metal") for x in (-.57, 0, .57)]

def cabrestante(P, c):
    if c == "dnd":
        P.add(cil(.50, .08, 28, .02), MAD, "madeira"); P.add(revol([(.30, .08), (.22, .20), (.20, .40), (.27, .54), (.36, .58), (.36, .72), (.30, .76)], 26), MADC, "madeira"); [P.add(varre([(math.cos(a) * .30, math.sin(a) * .30, .09), (math.cos(a) * .24, math.sin(a) * .24, .25), (math.cos(a) * .24, math.sin(a) * .24, .42), (math.cos(a) * .31, math.sin(a) * .31, .55)], ret(.07, .06, .01)), MAD, "madeira") for a in np.arange(8) / 8 * TAU]
        P.add(tubo(np.array([(math.cos(a) * .27, math.sin(a) * .27, .20 + a * .0065) for a in np.linspace(0, 25, 160)]), .028, 7), CORDA_, "tecido"); [P.add(tubo([(math.cos(a) * .30, math.sin(a) * .30, .65), (math.cos(a) * .78, math.sin(a) * .78, .66)], [.040, .030], 9), MADC, "madeira") for a in np.arange(6) / 6 * TAU + .26]; P.add(cil(.12, .04, 16, .01), FERRO, "ferro", T(0, 0, .75))
    else:
        t, ac = de(c, "", (["#3a4144"], "ferro"), (ESC, "chapa"), (["#5f686f"], "metal")); cx(P, 0, 0, 0, 1.5, .9, .08, t, ac, .02); [cx(P, s * .52, 0, .06, .14, .60, .52, t, ac, .04) for s in (-1, 1)]; P.add(tubo([(-.74, 0, .44), (.74, 0, .44)], .06, 12), "#8b8f94", "metal")
        co = de(c, "", CORDA_, "#2a2f38", "#c9ab72"); P.add(tubo([(-.44, 0, .44), (.44, 0, .44)], .19, 20), t, ac); P.add(tubo(np.array([(-.40 + .80 * a / 90, math.cos(a) * .22, .44 + math.sin(a) * .22) for a in np.linspace(0, 90, 420)]), .030, 6), co, "tecido"); [P.add(revol([(.27, -.03), (.29, 0), (.27, .03)], 24), de(c, "", "#7a3428", AMBAR, "#e0b63a"), "pintura" if c != "cyberpunk" else "chapa", T(s * .45, 0, .44) @ Ry(math.pi / 2)) for s in (-1, 1)]; [P.add(revol([(.13, 0), (.08, .06), (.08, .12), (.14, .18)], 18), t, ac, T(s * .60, 0, .44) @ Ry(s * math.pi / 2)) for s in (-1, 1)]
        cx(P, 0, .36, .06, .50, .26, .34, t, ac, .03); c == "cyberpunk" and neon(P, [(-.2, .36, .42), (.2, .36, .42)], .016, ACIDO, base_=False)

def ancora(P, c):
    t = de(c, ["#4a4a50", "#404046"], ["#5a4236", "#3a4144"], ["#59616e"], ["#6d747b"]); z = .10; ac = "ferro" if c != "moderno" else "metal"
    P.add(tubo([(0, .52, z), (0, -.42, z)], [.055, .075], 10), t, ac); C = np.array([(math.cos(a) * .52, .10 + math.sin(a) * .52, z) for a in np.linspace(math.pi * 1.10, math.pi * 1.90, 22)]); P.add(tubo(C, .045 + .035 * np.sin(np.linspace(0, math.pi, 22)), 10), t, ac)
    for k, s in ((0, -1), (-1, 1)): P.add(extr([(-.13, -.02), (.13, -.02), (0, .24)], 0, .07, .02), t, ac, T(C[k][0], C[k][1] - .05, z - .02) @ Rz(-s * .35))
    P.add(tubo([(-.34, .36, z + .03), (.34, .36, z + .03)], .042, 9), de(c, MAD, t, t, t), "madeira" if c == "dnd" else ac); [P.add(bola(.06).t(T(s * .35, .36, z + .03)), t, ac) for s in (-1, 1)]; P.add(tubo(np.array([(math.cos(a) * .10, .62 + math.sin(a) * .10, z) for a in np.linspace(0, TAU, 20)]), .026, 7), t, ac)
    corrente(P, (.08, .66, .08), (.40, .56, .06), .045); corrente(P, (.40, .54, .06), (.46, .12, .06), .045)
def cordas(P, c):
    cor = de(c, [CORDA_, "#b39767"], ["#a08f6c", "#8d7d5c"], ["#23272f", "#2d323c"], ["#e6e9ea", "#d3d8da"]); R0 = .34
    for k in range(3): a = np.linspace(0, 6 * TAU, 260); q = R0 - .013 * a * .72; P.add(tubo(np.stack([np.cos(a) * q, np.sin(a) * q, .05 + k * .075 + .010 * np.sin(a * 3 + k)], -1), .036, 7), cor, "tecido", T(.012 * k, -.01 * k, 0) @ Rz(k * 1.3), .10)
    cabo(P, (R0, 0, .22), (.46, .18, .06), (.40, .40, .035), (.14, .47, .035), r=.036, cor=cor[0]); c == "cyberpunk" and P.add(cil(.05, .10, 10), CIANO, "luz", T(.12, .47, .02), brilho=.9)

def prancha(P, c):
    """Prancha de embarque: dois lados iguais, para servir em qualquer sentido."""
    L, W = 2.9, 1.05; t = de(c, MADC, ["#7d7462", "#716956"], ACO, ["#c9d0d6", "#bcc4cb"]); ac = de(c, "madeira", "madeira_velha", "chapa", "metal"); z = .26
    tabuas(P, -W / 2, W / 2, -L / 2, L / 2, z, .21, .06, t, ac, "y", .004, ponta=.01); [viga(P, (-W / 2, y, z + .07), (W / 2, y, z + .07), .06, .035, de(c, MAD, MAD, ESC, "#8d939a"), ac, 0) for y in np.linspace(-L / 2 + .18, L / 2 - .18, 9)]; [viga(P, (x, -L / 2 + .02, z - .04), (x, L / 2 - .02, z - .04), .10, .12, de(c, MAD, MAD, ESC, "#8d939a"), ac, 0) for x in (-.36, .36)]
    for s in (-1, 1):
        X = s * (W / 2 - .02); ys = np.linspace(-L / 2 + .12, L / 2 - .12, 4); [P.add(cil(.034, .62, 8, .01), de(c, MAD, MAD, "#59616e", PRATA), ac, T(X, y, z)) for y in ys]
        for a, b in zip(ys[:-1], ys[1:]): cabo(P, (X, a, z + .58), (X, (a + b) / 2, z + (.46 if c in ("dnd", "cthulhu") else .57)), (X, b, z + .58), r=.022, cor=de(c, CORDA_, "#8d7d5c", "#77818e", PRATA))
        c == "cyberpunk" and neon(P, [(X, -L / 2 + .05, z + .09), (X, L / 2 - .05, z + .09)], .016, AMBAR, base_=False)

def rede_dormir(P, c):
    """Rede de lona entre dois esteios, com manta e travesseiro."""
    C = 2.3; t = de(c, MAD, ["#4a3226"]) if c == "dnd" else ["#4a3226", "#553a2c"]; k = de(c, ("#8f7a4e", "#5f7a88"), ("#7d7a62", "#5a4a4a"), None, None) if c != "dnd" else ("#d8caa4", "#8a4438")
    for s in (-1, 1): P.add(cil(.085, 1.10, 12, .02), t, "madeira", T(0, s * C / 2, 0)); P.add(revol([(.09, .86), (.11, .89), (.09, .92)], 14, tampa=False), CORDA_, "tecido", T(0, s * C / 2, 0)); viga(P, (-.30, s * .86, .72), (.30, s * .86, .72), .045, .045, MADC, "madeira", 0); [P.add(tubo([(0, s * (C / 2 - .06), .89), (x, s * .86, .74)], .013, 5), CORDA_, "tecido") for x in np.linspace(-.28, .28, 7)]
    f = lambda X, Y: (X * (1 + .22 * np.cos(Y / .86 * math.pi / 2)), Y, .74 - .30 * np.cos(np.clip(Y / .86, -1, 1) * math.pi / 2) * (1 - .55 * (X / .30) ** 2) + .012 * np.sin(Y * 13 + X * 7)); pano(P, -.30, .30, -.86, .86, f, None, lambda x, y: np.where((np.abs((x / .15) % 1 - .5) < .10)[:, None], hexa(k[0]) * .78, hexa(k[0])), 30, 60)
    pano(P, -.25, .25, -.80, .28, lambda X, Y: (X * (1.0 + .2 * np.cos(Y)), Y, .82 - .28 * np.cos(np.clip(Y / .86, -1, 1) * math.pi / 2) * (1 - .5 * (X / .30) ** 2) + .022 * np.sin(Y * 8 + X * 9)), [k[1]]); P.add(bloco(.40, .26, .11, 5, .08, .4).t(T(0, .55, .58) @ Rx(.18)), "#e6dcc0", "tecido")
def lanterna_popa(P, c):
    P.add(tubo(linha((0, .30, 0), (0, .26, .5), (0, .10, .72), (0, 0, .76), n=5), .035, 8), FERRO, "ferro"); P.add(bloco(.24, .22, .10, 3, .02, .2).t(T(0, .30, 0)), MAD, "madeira")
    P.add(revol([(.10, 0), (.17, .05), (.15, .08)], 6), LATAO, "ouro", T(0, 0, .74)); P.add(revol([(.13, 0), (.19, .20), (.15, .28)], 6), "#ffc45a", "luz", T(0, 0, .82), brilho=.95); [P.add(tubo([(math.cos(a) * .135, math.sin(a) * .135, .82), (math.cos(a) * .20, math.sin(a) * .20, 1.02), (math.cos(a) * .15, math.sin(a) * .15, 1.12)], .016, 6), LATAO, "ouro") for a in np.arange(6) / 6 * TAU]; P.add(revol([(.19, 0), (.10, .10), (.05, .13), (.05, .17)], 6), LATAO, "ouro", T(0, 0, 1.10)); P.add(bola(.045).t(T(0, 0, 1.30)), OURO, "ouro")
def escada_navio(P, c):
    """Escada íngreme de bordo, larga de uma pessoa, com corrimão de corda."""
    W, L, H = 1.0, 1.35, 1.15; t = de(c, MADC, ["#8a6a4a", "#7a5c40"]); n = 6
    for s in (-1, 1): viga(P, (s * W / 2, -L / 2, .06), (s * W / 2, L / 2, H), .09, .20, MAD, "madeira"); [P.add(cil(.04, .55, 10, .01), MAD, "madeira", T(s * W / 2, y, .06 + (y + L / 2) / L * (H - .06))) for y in (-L / 2 + .08, L / 2 - .08)]; cabo(P, (s * W / 2, -L / 2 + .08, .62), (s * W / 2, 0, 1.02), (s * W / 2, L / 2 - .08, H + .50), r=.026)
    for i in range(n): u = (i + .5) / n; P.add(cubo(-W / 2 + .04, W / 2 - .04, -.12, .12, 0, .06, .014, seg=2).t(T(0, -L / 2 + u * L, .02 + u * H)), t, "madeira", var=.16, tinta=lambda v, y=-L / 2 + u * L: np.interp(v[:, 1] - y, [-.12, -.06, .12], [1.18, 1.0, .72])); P.add(cubo(-W / 2 + .04, W / 2 - .04, .085, .125, -.14, .02, .004, seg=1).t(T(0, -L / 2 + u * L, .02 + u * H)), "#2c1d12", "madeira")
def balas(P): 
    P.add(cubo(-.34, .34, -.34, .34, 0, .07), MAD, "madeira"); [viga(P, (-.34, s * .31, .10), (.34, s * .31, .10), .06, .08, MADC) for s in (-1, 1)]; [viga(P, (s * .31, -.3, .10), (s * .31, .3, .10), .06, .08, MADC) for s in (-1, 1)]
    [P.add(bola(.098).t(T((i - (n - 1) / 2) * .19, (j - (n - 1) / 2) * .19, .16 + k * .14)), ["#3f4046", "#4a4b52"], "ferro") for k, n in enumerate((3, 2, 1)) for i in range(n) for j in range(n)]

# ================================================================ vapor, máquinas e iate
def bote_salva(P):
    """Baleeira nos picadeiros, coberta de lona."""
    casco(P, 1.15, 3.1, .55, ["#d9d4c0", "#c9c3ac"], ["#6b4a34"], True, 5); s = 3; f = lambda X, Y: (X * np.sqrt(np.maximum(.02, 1 - (Y / 1.5) ** 2 * .96)) ** 1.0, Y, .60 + .20 * (1 - (X / .56) ** 2) * (1 - (Y / 1.5) ** 2) + .012 * np.sin(Y * 11) + .02 * np.abs(np.sin(Y * 4))); pano(P, -.56, .56, -1.40, 1.40, f, ["#7c7f68"], None, 40, 80)
    for y in (-1.0, -.5, 0, .5, 1.0): w = .57 * math.sqrt(1 - (y / 1.5) ** 2 * .96); cabo(P, (-w - .03, y, .52), (0, y, .84 - .20 * (y / 1.5) ** 2), (w + .03, y, .52), r=.020)
    [cx(P, 0, y, 0, .9, .14, .20, "#4a3226", "madeira", .02) for y in (-.8, .8)]
def chamine_navio(P, c):
    R = .56; H = 2.5; t = dict(cthulhu=["#7a3428", "#6b2d23"], cyberpunk=ACO, moderno=["#eef1f2"])[c]; ac = dict(cthulhu="lataria_suja", cyberpunk="chapa", moderno="pintura")[c]; el = E(1, 1.25, 1)
    P.add(revol([(R + .10, 0), (R + .08, .10), (R, .16), (R, H * .66)], 34, tampa=False), t, ac, el); P.add(revol([(R + .004, H * .62), (R + .01, H * .66), (R + .01, H), (R - .06, H), (R - .08, H * .7)], 34, tampa=False), dict(cthulhu="#1f2224", cyberpunk=ESC, moderno="#2f6fa0")[c], ac if c != "moderno" else "pintura", el); P.add(cil(R - .07, .02, 30, .004), "#0b0a0a", "liso", T(0, 0, H - .45) @ el, var=0)
    P.add(revol([(R - .06, H - .01), (R + .04, H + .01), (R + .04, H + .06), (R - .06, H + .07)], 34, tampa=False), dict(cthulhu="#3a4144", cyberpunk="#77818e", moderno=PRATA)[c], "metal", el); c != "moderno" and P.add(cil(R - .20, .02, 24, .004), "#7a2c12", "luz", T(0, 0, H - .42) @ el, brilho=.22)
    for s in (-1, 1): P.add(tubo([(s * (R + .10), -.1, 0), (s * (R + .10), -.1, H + .12)], .045, 9), LATAO if c == "cthulhu" else "#8b95a2", "metal")
    [cabo(P, (math.cos(a) * R, math.sin(a) * R * 1.25, H * .8), (math.cos(a) * 1.05, math.sin(a) * 1.2, .02), r=.013, cor="#4a4a4a") for a in (.8, 2.34, 3.94, 5.48)]
    if c == "cyberpunk": neon(P, np.array([(math.cos(a) * (R + .03), math.sin(a) * (R + .03) * 1.25, H * .60) for a in np.linspace(0, TAU, 40)]), .020, MAGENTA, suave=True, base_=False)
def ventilador(P):
    P.add(cil(.19, .60, 20, .02), ["#d9d4c0"], "lataria_suja"); P.add(revol([(.24, 0), (.22, .05)], 20), "#3a4144", "ferro"); q = P.marca(); P.add(revol([(.20, 0), (.24, .10), (.33, .26), (.36, .30)], 26, tampa=False), ["#d9d4c0", "#ccc6b0"], "lataria_suja"); P.add(cil(.30, .01, 24, .002), "#8a2c20", "liso", T(0, 0, .22)); P.move(T(0, .06, .66) @ Rx(1.05), q); P.add(bola(.21, .21, .20).t(T(0, .05, .62)), ["#d9d4c0"], "lataria_suja")
def caldeira(P, c):
    if c == "cthulhu":
        q = P.marca(); R = .70; P.add(revol([(.05, 0), (R * .9, .04), (R, .14), (R, 1.86), (R * .9, 1.96), (.05, 2.0)], 36), ["#3a4144", "#32383b"], "ferro"); [P.add(revol([(R, z - .04), (R + .03, z - .03), (R + .03, z + .03), (R, z + .04)], 36, tampa=False), LATAO, "ouro") for z in (.35, 1.0, 1.65)]; P.inst(bola(.022, sub=1), [T(math.cos(a) * (R + .005), math.sin(a) * (R + .005), z) for z in (.22, .70, 1.32, 1.78) for a in np.arange(40) / 40 * TAU], "#6a6c70", "metal"); P.move(T(0, 1.0, .82) @ Rx(math.pi / 2), q)
        cx(P, 0, 0, 0, 1.5, 1.9, .30, ["#6b4a3a", "#5d4033"], "pedra", .03); [cx(P, s * .36, -1.02, .26, .46, .10, .40, "#2a2d30", "ferro", .03) for s in (-1, 1)]; [cx(P, s * .36, -1.09, .32, .32, .05, .28, "#ff8a2a", "luz", .02, brilho=.95) for s in (-1, 1)]; [cx(P, s * .36, -1.16, .02, .42, .20, .04, "#ff6a1a", "luz", .008, brilho=.45) for s in (-1, 1)]
        cano(P, [(-.30, .35, 1.45), (-.30, .35, 1.85), (-.30, 1.0, 1.85), (-.95, 1.0, 1.85)], .075, LATAO); P.add(tubo(np.array([(math.cos(a) * .15, -.30 + math.sin(a) * .15, 1.68) for a in np.linspace(0, TAU, 22)]), .024, 7), "#a8342c", "pintura"); P.add(cil(.04, .22, 10), LATAO, "ouro", T(0, -.30, 1.48)); [P.add(cil(.10, .05, 20, .01), "#efe8d0", "liso", T(.34, y, 1.42) @ Ry(.45)) for y in (-.45, .10)]; [P.add(caixa(.08, .014, .01, .002), "#a8342c", "liso", T(.36, y, 1.475) @ Ry(.45) @ Rz(.8 + y)) for y in (-.45, .10)]
    else:
        cy = c == "cyberpunk"; t = ACO if cy else ["#4f7a68", "#476f5e"]; ac = "chapa" if cy else "pintura"; cx(P, 0, 0, 0, 1.5, 2.9, .16, ESC if cy else ["#5f686f"], "chapa", .03); cx(P, 0, .05, .14, 1.0, 2.5, .62, t, ac, .06); cx(P, 0, .05, .74, .62, 2.3, .16, ESC if cy else ["#c9d0d6"], "chapa" if cy else "metal", .04)
        for i in range(5):
            y = -.88 + i * .46
            for s in (-1, 1): P.add(tubo([(s * .26, y, .84), (s * .60, y, .66), (s * .64, y, .30)], .060, 9), "#8b95a2" if cy else "#a8adb1", "metal")
            P.add(cil(.13, .10, 18, .02), "#77818e" if cy else "#e0b63a", "metal" if cy else "pintura", T(0, y, .88)); cy and P.add(cil(.085, .012, 16, .003), CIANO, "luz", T(0, y, .985), brilho=1.)
        P.add(cil(.38, .14, 28, .03), "#77818e", "metal", T(0, -1.24, .46) @ Rx(math.pi / 2)); cano(P, [(-.52, 1.0, .6), (-.52, 1.0, 1.05), (.35, 1.0, 1.05), (.35, 1.35, 1.05)], .08, "#a8453a" if cy else "#a8adb1"); cx(P, .60, 1.05, .16, .26, .40, .66, "#2a2f36", "chapa", .02); [P.add(bola(.026, sub=2).t(T(.55 + (i % 2) * .10, .95 + i * .06, .83)), q, "luz", brilho=1.) for i, q in enumerate((ACIDO, AMBAR, VERM))]
        cy and neon(P, [(-.52, -1.15, .5), (-.52, 1.2, .5)], .02, MAGENTA)
def conteiner(P, cor, cor2):
    L, W, H = 4.0, 1.66, 1.35; cx(P, 0, 0, 0, W - .06, L - .06, H - .05, cor, "lataria_suja", .02); n = 30
    [P.add(caixa(W - .16, L / n * .52, .04, .012), cor, "lataria_suja", T(0, -L / 2 + (i + .5) * L / n, H - .06)) for i in range(1, n - 1)]; [viga(P, (s * (W / 2 - .05), -L / 2, H - .04), (s * (W / 2 - .05), L / 2, H - .04), .09, .10, cor2, "lataria_suja", 0) for s in (-1, 1)]; [viga(P, (-W / 2, s * (L / 2 - .05), H - .04), (W / 2, s * (L / 2 - .05), H - .04), .10, .10, cor2, "lataria_suja", 0) for s in (-1, 1)]
    [cx(P, a * (W / 2 - .07), b * (L / 2 - .07), H - .06, .16, .16, .09, "#c9ccd0", "metal", .02) for a in (-1, 1) for b in (-1, 1)]; [P.add(tubo([(x, -L / 2 - .02, .1), (x, -L / 2 - .02, H - .1)], .022, 6), PRATA, "metal") for x in (-.5, -.2, .2, .5)]
    cx(P, .22, .9, H - .015, .62, .30, .008, "#eef1f2", "pintura", .002); [cx(P, .02 + i * .10, .9, H - .008, .055, .16, .006, "#2b3036", "liso", .001) for i in range(5)]
def espreguica(P):
    [P.add(tubo([(s * .32, -.95, .20), (s * .32, .30, .20), (s * .32, .92, .52)], .028, 8), "#eef1f2", "pintura") for s in (-1, 1)]; [P.add(cil(.03, .20, 8), "#eef1f2", "pintura", T(s * .32, y, 0)) for s in (-1, 1) for y in (-.8, .25)]; P.add(bloco(.62, 1.22, .09, 3, .02, .14).t(T(0, -.34, .20)), ["#f3f4f0"], "tecido"); P.add(bloco(.62, .70, .09, 4, .02, .14).t(T(0, .58, .33) @ Rx(.46)), ["#f3f4f0"], "tecido"); P.add(bloco(.46, .20, .10, 5, .05, .4).t(T(0, .78, .52) @ Rx(.46)), "#2f8fb0", "tecido"); pano(P, -.31, .31, -.80, -.30, lambda X, Y: (X, Y, .305 + .010 * np.sin(X * 12) - .06 * (np.abs(X) > .29)), None, lambda x, y: np.where((np.floor(y / .07).astype(int) % 2 == 0)[:, None], hexa("#2f8fb0"), hexa("#f3f4f0")))
def jacuzzi(P):
    P.add(bloco(2.1, 2.1, .46, 2, .0, .16), ["#d8dde0"], "pintura"); P.add(extr(disco(.84, 40), .40, .49, .02), "#eef1f2", "pintura"); P.add(extr(disco(.76, 40), .44, .50, .004), "#46a8c4", "agua"); [P.add(revol([(q, .505), (q + .018, .512), (q + .036, .505)], 30, tampa=False), "#bfe6ee", "agua") for q in (.18, .36, .55)]; r = P.r; P.inst(bola(.022, sub=1), [T(math.cos(a) * q, math.sin(a) * q, .51) for a, q in zip(r.uniform(0, TAU, 130), np.sqrt(r.uniform(.02, .5, 130)))], "#f3fbfc", "liso")
    [P.add(bloco(.34, .22, .10, 3 + i, .05, .4).t(T(math.cos(a) * .92, math.sin(a) * .92, .46) @ Rz(a + math.pi / 2)), "#2f6fa0", "tecido") for i, a in enumerate((.78, 2.36, 3.93, 5.5))]; cx(P, 0, -1.18, 0, .8, .30, .20, ["#b98750"], "madeira", .02)
def pouso(P, c):
    R = 1.62; cy = c == "cyberpunk"; P.add(extr(disco(R, 60), 0, .03, .008), ["#3a424f"] if cy else ["#6f7a80"], "laje" if cy else "concreto"); cor, ac, br = (AMBAR, "luz", .8) if cy else ("#f1f3f1", "pintura", 0)
    P.add(revol([(R * .86, .03), (R * .86, .042), (R * .93, .042), (R * .93, .03)], 60, tampa=False), cor, ac, brilho=br); [P.add(caixa(1.3, .20, .012, .003), "#f1f3f1" if not cy else "#c9a23a", "pintura", T(s * .42, 0, .03) @ Rz(math.pi / 2)) for s in (-1, 1)]; P.add(caixa(.84, .20, .012, .003), "#f1f3f1" if not cy else "#c9a23a", "pintura", T(0, 0, .031)); [P.add(cil(.045, .03, 10, .01), VERM if i % 2 else (CIANO if cy else "#7fd0a0"), "luz", T(math.cos(a) * R * .97, math.sin(a) * R * .97, .02), brilho=1.) for i, a in enumerate(np.arange(8) / 8 * TAU)]
def cabine(P, c):
    """Casa do leme de barco pequeno, vista pelo telhado."""
    t = de(c, None, ["#d3cdb6", "#c6bfa6"], ACO, ["#f1f3f3"]); ac = de(c, "", "lataria_suja", "chapa", "pintura"); L, W, H = 2.0, 2.3, 1.35; cx(P, 0, 0, 0, L, W, H - .1, t, ac, .06)
    for s in (-1, 1): [cx(P, s * L / 2, -.7 + i * .55, .62, .04, .42, .38, "#8fb7c4" if c != "cyberpunk" else CIANO, "vidro" if c != "cyberpunk" else "luz", .01, brilho=.5 if c == "cyberpunk" else 0) for i in range(3)]
    [cx(P, -.62 + i * .62, -W / 2, .62, .50, .05, .40, "#8fb7c4" if c != "cyberpunk" else AMBAR, "vidro" if c != "cyberpunk" else "luz", .01, brilho=.6 if c == "cyberpunk" else 0) for i in range(3)]; cx(P, 0, W / 2, .05, .62, .05, .95, de(c, "", "#6b4a34", ESC, "#b98750"), "madeira" if c != "cyberpunk" else "chapa", .01)
    cx(P, 0, -.08, H - .10, L + .24, W + .30, .10, de(c, None, ["#7a3428", "#6e2f24"], ESC, ["#e6ebee"]), ac, .04)
    if c == "cthulhu": P.add(cil(.13, .62, 16), "#1f2224", "ferro", T(.55, .62, H)); lanterna(P, 0, -.98, H, .13); P.add(revol([(.10, 0), (.14, .18), (.20, .26)], 18, tampa=False), LATAO, "ouro", T(-.5, -.6, H + .10) @ Rx(1.2)); [cabo(P, (s * .9, -1.1, H + .02), (s * .9, 1.0, H + .02), r=.02) for s in (-1, 1)]; P.add(revol([(.17, -.05), (.25, 0), (.17, .05), (.12, 0), (.17, -.05)], 26, tampa=False), "#d9d4c0", "pintura", T(-.45, .45, H + .06)); [P.add(caixa(.14, .10, .11, .02), "#a8342c", "pintura", T(-.45 + math.cos(a) * .185, .45 + math.sin(a) * .185, H + .01) @ Rz(a)) for a in (.78, 2.36, 3.93, 5.5)]
    elif c == "cyberpunk": neon(P, [(-1.02, -1.15, H + .02), (1.02, -1.15, H + .02)], .024, MAGENTA); ventoinha(P, -.45, .45, H, .26); parabolica(P, .50, .50, H, .28); cx(P, .1, -.45, H, .9, .5, .12, "#5c6a50", "chapa", .03); glifos(P, .1, -.45, H + .13, .7, .28, 2, ACIDO)
    else: cx(P, 0, -.55, H + .0, 1.5, .8, .03, "#22303c", "vidro", .01); solar(P, 0, .55, H, 1.4, .7, 4, 2, inc=.05); [P.add(tubo([(s * .98, -1.0, H + .08), (s * .98, 1.0, H + .08)], .020, 7), PRATA, "metal") for s in (-1, 1)]

def registra(c):
    def p(id, nome, grupo, fn, familia=None, **k): peca(id, familia or id, nome, grupo, **k)(fn)
    N = "construcoes"; I = "interior"; R = "rua"; nq = c != "dnd"
    for q, C in (("proa", 4.0), ("meio", 2.0), ("popa", 3.0)): p("conves" + q.capitalize(), "Convés, " + dict(proa="proa", meio="meio", popa="popa")[q], N, lambda P, q=q: conves(P, c, q), chato=True, quadro=(4.04, C))
    p("amurada", "Amurada", N, lambda P: amurada(P, c), quadro=(1.04, 1.0)); p("cavername", "Casco por dentro", I, lambda P: cavername(P, c), quadro=(1.04, .92)); p("antepara", "Antepara", I, lambda P: antepara(P, c), quadro=(1.0, .36))
    if c == "dnd": p("amuradaCanhao", "Portinhola de canhão", N, lambda P: amurada(P, c, True), quadro=(1.04, 1.04)); p("velaAberta", "Mastro com vela aberta", N, vela_aberta); p("mastro", "Mastro com vela recolhida", N, mastro_dnd); p("enxarcia", "Enxárcia", N, enxarcia); p("gurupes", "Gurupés e carranca", N, gurupes); p("balas", "Balas de canhão", I, balas)
    else: p("mastro", de(c, "", "Mastro de carga", "Mastro de radar", "Arco de radar"), N, lambda P: mastro_carga(P, c)); p("chamineNavio", "Chaminé de navio", N, lambda P: chamine_navio(P, c)); p("caldeira", de(c, "", "Caldeira", "Motor de navio", "Motor de navio"), I, lambda P: caldeira(P, c)); p("cabine", "Casa do leme", N, lambda P: cabine(P, c))
    if c in ("dnd", "moderno"): p("velaLatina", "Vela triangular", N, lambda P: vela_latina(P, c))
    if c in ("dnd", "cthulhu"): p("escadaNavio", "Escada de bordo", I, lambda P: escada_navio(P, c)); p("redeDormir", "Rede de dormir", I, lambda P: rede_dormir(P, c)); p("lanternaPopa", "Lanterna de popa", R, lambda P: lanterna_popa(P, c))
    p("timao", de(c, "Timão", "Timão", "Console de comando", "Console de comando"), N, lambda P: timao(P, c)); p("escotilha", "Escotilha", N, lambda P: escotilha(P, c)); p("cabrestante", de(c, "Cabrestante", "Guincho", "Guincho", "Guincho"), R, lambda P: cabrestante(P, c)); p("ancora", "Âncora", R, lambda P: ancora(P, c)); p("cordas", de(c, "Rolo de corda", "Rolo de corda", "Rolo de cabo", "Rolo de corda"), R, lambda P: cordas(P, c)); p("prancha", "Prancha de embarque", N, lambda P: prancha(P, c))
    if c != "moderno": p("canhao", de(c, "Canhão", "Canhão de arpão", "Torreta", ""), R, lambda P: canhao(P, c))
    if c == "cthulhu": p("bote", "Baleeira", R, bote_salva); p("ventilador", "Respiro de convés", R, ventilador)
    if c == "moderno":
        for q, C in (("proa", 4.0), ("meio", 2.0), ("popa", 3.0)): p("convesAco" + q.capitalize(), "Convés de aço, " + dict(proa="proa", meio="meio", popa="popa")[q], N, lambda P, q=q: conves(P, c, q, True), chato=True, quadro=(4.04, C))
        p("conteiner_1", "Contêiner", R, lambda P: conteiner(P, ["#a8443a"], "#8a362e"), "conteiner"); p("conteiner_2", "Contêiner", R, lambda P: conteiner(P, ["#2f6f94"], "#255a78"), "conteiner"); p("espreguicadeira", "Espreguiçadeira", R, espreguica); p("jacuzzi", "Banheira de hidromassagem", R, jacuzzi)
    if c in ("cyberpunk", "moderno"): p("pouso", de(c, "", "", "Pouso de drones", "Heliponto"), N, lambda P: pouso(P, c), chato=True)
