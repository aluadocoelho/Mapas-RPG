# Objetos reaproveitados entre cenários (cores e proporções entram por parâmetro).
from formas import *
from base import _aneis

MAD = ["#6b4528", "#7a5030", "#5c3b24", "#84592f"]          # madeira escura
MADC = ["#9a7040", "#8a6236", "#a67c4a", "#7e5830"]         # madeira clara
PEDRAQ = ["#a39580", "#94866f", "#b3a68f", "#877a68"]       # pedra quente
FERRO = "#5b5a5f"; CORDA = "#b39767"; OURO = "#c9a24c"

# ================================================================ natureza
def flores(P, R, n, tons, tam=(.075, .12), petalas=(5, 8)):
    r = P.r; mp = malha_folha("larga")
    for x, y in espalha(r, R, R * .30, 400)[:n]:
        s = r.uniform(*tam); z = r.uniform(.22, .36); c = tons[r.integers(len(tons))]; k = r.integers(*petalas); inc = r.normal(0, .3, 2); a0 = r.random() * TAU
        M = [T(x, y, z) @ Rx(inc[0]) @ Ry(inc[1]) @ Rz(a0 + i / k * TAU) @ Ry(-.35) @ E(s, s * .95, s) for i in range(k)]
        P.inst(mp, M, c, "folha", var=.12, tinta=.80 + .32 * mp.v[:, 0]); P.add(bola(s * .30, s * .30, s * .25, 0, 0, 2).t(T(x, y, z + s * .10)), "#e0b84a" if c != "#e7c04c" else "#7a5a2c", "folha")
        P.add(tubo([(x * .6, y * .6, 0), (x, y, z)], .014, 5), "#5d7236", "folha")

def juncos(P, R, n, tons=("#6b4528", "#7a5030")):
    r = P.r
    for i in range(n):
        a = r.random() * TAU; q = r.uniform(.1, 1) * R; b = a + r.normal(0, .5); h = r.uniform(.6, .85); o = np.array([math.cos(a) * q, math.sin(a) * q, 0]); d = np.array([math.cos(b), math.sin(b), 0]) * r.uniform(.18, .34)
        c = linha(o, o + d * .4 + [0, 0, h * .7], o + d + [0, 0, h], n=5); P.add(tubo(c, .014, 5), "#8c8a4a", "folha")
        e = uni(c[-1] - c[-3]) + np.r_[uni(d[:2]) * .9, -.3]; e = uni(e); P.add(tubo([c[-1] - e * .02, c[-1], c[-1] + e * .15, c[-1] + e * .17], [.02, .040, .040, .015], 8), list(tons), "tecido"); P.add(tubo([c[-1] + e * .17, c[-1] + e * .25], .009, 4), "#b9a867", "folha")

def topo_cortado(P, r0, M, tom="#c09a63", s=0):
    """Face cortada de tronco com anéis."""
    n = 40; q = np.linspace(0, 1, 16); a = np.arange(n) / n * TAU; Q, A = np.meshgrid(q, a, indexing="ij"); irr = 1 + .07 * ruido(np.stack([np.cos(A) * 2, np.sin(A) * 2, A * 0 + s], -1), s)
    v = np.stack([Q * r0 * irr * np.cos(A), Q * r0 * irr * np.sin(A), .02 * (1 - Q)], -1).reshape(-1, 3); m = Malha(v, [_aneis(16, n)], v * 1.)
    t = .86 + .16 * np.sin(Q * 21 + .8 * ruido(np.stack([np.cos(A) * 1.5, np.sin(A) * 1.5, Q * 2], -1), s + 1)).ravel(); t = t * np.where(Q.ravel() > .9, .62, 1); t *= 1 - .22 * np.exp(-(Q.ravel() / .16) ** 2)
    P.add(m, tom, "madeira", M, tinta=lambda _v: t)

def tronco_caido(P, L, r0, tons, musgo_=True, corte="#c09a63"):
    r = P.r; n = 26; x = np.linspace(-L / 2, L / 2, n); c = np.stack([x, .06 * np.sin(x * 1.6), np.full(n, r0 * .9)], -1); k = 22
    rr = r0 * (1.02 - .10 * (x / L + .5)); m = tubo(c, rr, k); v = m.v; ang = np.arctan2(v[:, 2] - r0 * .9, v[:, 1] - np.repeat(c[:, 1], k))
    d = .085 * np.abs(ruido(np.stack([v[:, 0] * 1.6, np.cos(ang) * 3.4, np.sin(ang) * 3.4], -1), 4)) + .05 * ruido(v * 3, 9)
    m.v = v + np.stack([v[:, 0] * 0, np.cos(ang), np.sin(ang)], -1) * d[:, None]; P.add(m, tons, "casca")
    for s in (-1, 1): topo_cortado(P, r0 * (.98 if s < 0 else .88), T(s * (L / 2 + .015), c[0 if s < 0 else -1, 1], r0 * .92) @ Rz(0 if s > 0 else math.pi) @ Ry(math.pi / 2 - .5), corte, 3)
    galho(P, (.35, .10, r0 * 1.5), (.62, .30, r0 * 2.0), .07, .045, tons); topo_cortado(P, .05, T(.63, .305, r0 * 2.02) @ Ry(.4), corte)
    galho(P, (-.45, -.10, r0 * 1.3), (-.72, -.29, r0 * 1.3), .055, .03, tons)
    if musgo_:
        musgo(P, [(x, .05 + r.uniform(-.09, .09), r0 * 1.92) for x in (-.7, -.6, -.15, .1, .75, .85)], .09, n=2)
        for i in range(5): cogumelo(P, -.32 + i * .07, -.20 - .02 * (i % 2), .22, .05 + .012 * (i % 3), "#c9a06a", .05)

def toco(P, tons, corte="#c09a63"):
    r = P.r
    m = revol([(.40, 0), (.30, .08), (.265, .20), (.262, .30), (.25, .315)], 40, .10, 5, tampa=False); a = np.arctan2(m.v[:, 1], m.v[:, 0]); d = 1 + .10 * np.abs(np.sin(a * 6 + 1)) * np.clip(1.2 - m.v[:, 2] * 1.8, .4, 1); m.v[:, :2] *= d[:, None]; P.add(m, tons, "casca")
    topo_cortado(P, .275, T(0, 0, .312), corte, 5)
    for i in range(6): a = (i + r.uniform(-.25, .25)) / 6 * TAU; galho(P, (math.cos(a) * .24, math.sin(a) * .24, .07), (math.cos(a) * .42, math.sin(a) * .42, -.01), .075, .02, tons, torto=.2)
    P.add(extr([(0, -.012), (.20, 0), (0, .012)], 0, .004, 0), "#4b321f", "liso", T(.03, .02, .334) @ Rz(1.0)); musgo(P, [(-.24, .12, .16), (-.28, .02, .10), (.16, -.28, .08)], .07, n=2); cogumelo(P, .30, .14, .05, .06, "#b5583c")

def pedra_grande(P, rx, ry, h, tons=PEDRAQ, n=3, acab="pedra_musgo"):
    P.add(pedra(rx, ry, h, P.semente, 18, .10, corte=.66), tons, acab)
    for i in range(n):
        a = P.r.random() * TAU; s = P.r.uniform(.18, .36) * rx
        P.add(pedra(s, s * .8, s * .75, P.semente + i + 1, 10, .1, 3).t(T(math.cos(a) * rx * .95, math.sin(a) * ry * .95, -.02)), tons, acab)

def pedrinhas(P, R, n, tons=PEDRAQ, acab="pedra_musgo", capim_=("#6a7f3a", "#7c8c42")):
    r = P.r; pts = espalha(r, R * .85, R * .36, 300)[:n]
    for i, (x, y) in enumerate(pts): s = r.uniform(.09, .20) * R / .46 * (1.1 if i < 2 else .9); P.add(pedra(s, s * r.uniform(.7, 1), s * .7, r.integers(9999), 10, .1, 3).t(T(x, y, -.01) @ Rz(r.random() * 6)), tons, acab)
    if capim_:
        for x, y in espalha(r, R * .8, R * .6, 60)[:3]: m = P.marca(); capim(P, 7, .04, .16, list(capim_), .035, .7); P.move(T(x, y, 0), m)

def cogumelo(P, x, y, h, R, cor, z=0, pintas=False):
    r = P.r; P.add(cil(R * .32, h, 8, .01, R * .25), "#ddd0b0", "liso", T(x, y, z))
    inc = T(x, y, z + h) @ Rx(r.normal(0, .15)) @ Ry(r.normal(0, .15)); P.add(revol([(R * .3, -R * .1), (R * .98, -R * .08), (R, 0), (R * .86, R * .28), (R * .55, R * .48), (R * .2, R * .58), (.001, R * .6)], 18, .06, r.integers(99)), cor, "liso", inc, tinta=lambda v: .86 + .24 * np.clip(1 - np.hypot(v[:, 0] - x, v[:, 1] - y) / R, 0, 1))
    if pintas:
        for i in range(7): a = i * 2.4; q = R * (.15 + .11 * i); P.add(bola(R * .12, R * .12, R * .07, 0, 0, 1).t(inc @ T(math.cos(a) * q, math.sin(a) * q, R * .6 * (1 - (q / R) ** 2) + R * .02)), "#efe3c6", "liso")

def cogumelos(P, R, tons=("#b8412f", "#c4553a", "#b8412f")):
    capim(P, 26, R, .16, ["#6a7f3a", "#5b7033"], .035, .7)
    for x, y, h, q in ((-.02, .05, .30, .20), (.22, -.10, .22, .13), (-.21, -.13, .18, .12), (.10, -.26, .13, .085), (.21, .16, .15, .09), (-.24, .15, .11, .07)): cogumelo(P, x, y, h, q, list(tons), pintas=True)

def monte_feno(P, R, H, tons, n=1100):
    r = P.r; P.add(bola(R * .88, R * .88, H * .9, 3, .25), P.cores(list(tons), 1)[0] * .55, "palha")
    ct = 1 - (np.arange(n) + .5) / n; fi = np.arange(n) * 2.39996 + r.normal(0, .3, n); st = np.sqrt(1 - ct ** 2); d = np.stack([st * np.cos(fi), st * np.sin(fi), ct], -1); g = 1 + .20 * ruido(d * 1.8, 5)
    p = d * g[:, None] * [R * .92, R * .92, H]; et = np.stack([ct * np.cos(fi), ct * np.sin(fi), -st], -1); ef = np.stack([-np.sin(fi), np.cos(fi), fi * 0], -1); a = r.normal(0, .8, n)[:, None]
    L = r.uniform(.18, .32, n); poe_folhas(P, p, et * np.cos(a) + ef * np.sin(a) + d * .12, d, L, L * .30, P.cores(list(tons), n, .12) * np.interp(ct, [0, .5, 1], [.85, 1.05, 1.18])[:, None], "fina", .6, acab="palha")

# ================================================================ partes de construção
def trapeira(P, x, y, larg, comp, z0, z1, cobre, tons, dy=0):
    """Água-furtada virada para baixo: telhadinho com cumeeira em y."""
    m = P.marca(); telhado_duas_aguas(P, comp, larg, z0, z1, eixo="y", cobre=cobre, oitao=MAD, corpo=False); P.add(cubo(-larg / 2 + .2, larg / 2 - .2, -comp / 2 + .14, comp / 2, .8, z0 + .1), "#cdbb94", "pedra"); cumeeira(P, (0, -comp / 2 - .03, z1 + .03), (0, comp / 2 + .2, z1 + .03), .13, .36, tons); P.move(T(x, y, 0), m)

def alpendre(P, x, y, L, W, z0, z1, cobre, tons=MAD):
    """Telhadinho sobre a porta, com dois esteios."""
    c = math.hypot(W, z1 - z0); cobre(P, (x - L / 2, y - W, z0), (1, 0, 0), (0, W / c, (z1 - z0) / c), [(0, 0), (L, 0), (L, c), (0, c)])
    for s in (-1, 1): P.add(cil(.06, z0, 8), tons, "madeira", T(x + s * (L / 2 - .12), y - W + .12, 0)); viga(P, (x + s * (L / 2 + .02), y - W - .08, z0), (x + s * (L / 2 + .02), y, z1 + .02), .09, .10, tons)

def lenha(P, x, y, L, W, tons=("#7a5b3e", "#6b4f37")):
    r = P.r
    for k in range(3):
        for i in range(5 - k):
            yy = y + (i - (4 - k) / 2) * .115; z = .06 + k * .10; l = L * r.uniform(.9, 1.05); P.add(tubo([(x - l / 2, yy, z), (x, yy + r.normal(0, .01), z), (x + l / 2, yy, z)], .062, 9), list(tons), "casca", var=.15)
            for s in (-1, 1): topo_cortado(P, .056, T(x + s * (l / 2 + .002), yy, z) @ Ry(s * 1.2))

def remendo(P, f, x, y, w, h, a, cor):
    c, s = math.cos(a), math.sin(a)
    def g(X, Y):
        r_ = f(x + X * c - Y * s, y + X * s + Y * c); return r_ if not isinstance(r_, tuple) else (r_[0], r_[1], r_[2] + .02)
    P.add(grade(-w / 2, w / 2, -h / 2, h / 2, 9, 8, g), cor, "tecido")

# ================================================================ rua
def barril(P, r=.4, h=.7, tons=MADC, aro=FERRO, acab="madeira", n=13):
    pf = [(r * .84, 0), (r * .97, h * .3), (r, h * .5), (r * .97, h * .7), (r * .86, h)]
    for i in range(n):
        a = i / n * TAU; w = TAU * r / n * .95
        P.add(varre([(q - .035, 0, z) for q, z in pf], ret(w, .07, .015, -.035), [q / r for q, _ in pf], cima=(1, 0, 0)), tons, acab, Rz(a), .16)
    P.add(cil(r * .80, h - .10, 24), tons[-1], acab)
    k = 5; w = r * 1.58 / k
    for i in range(k):
        y = (i - (k - 1) / 2) * w; l = 2 * math.sqrt(max(.01, (r * .80) ** 2 - (abs(y) + w * .2) ** 2)); P.add(caixa(l, w * .94, .04, .012), tons, acab, T(0, y, h - .10), .16)
    for z, q in ((h * .2, .95), (h * .82, .945), (h * .975, .875)): P.add(revol([(r * q, z - .035), (r * q + .035, z - .03), (r * q + .035, z + .03), (r * q, z + .035)], 30, tampa=False), aro, "ferro")

def caixote(P, L, h, tons=MADC, tons2=MAD, acab="madeira_velha"):
    P.add(cubo(-L / 2 + .04, L / 2 - .04, -L / 2 + .04, L / 2 - .04, 0, h - .06), "#3f2c1c", "madeira")
    tabuas(P, -L / 2 + .02, L / 2 - .02, -L / 2 + .02, L / 2 - .02, h - .09, L / 5, .05, tons, acab, onda=.004, ponta=.01)
    w = L * .15
    for s in (-1, 1): viga(P, (-L / 2, s * (L / 2 - w / 2), h - .02), (L / 2, s * (L / 2 - w / 2), h - .02), w, .07, tons2, onda=.005); viga(P, (s * (L / 2 - w / 2), -L / 2 + w, h - .02), (s * (L / 2 - w / 2), L / 2 - w, h - .02), w, .07, tons2, onda=.005)
    viga(P, (-L / 2 + w, -L / 2 + w, h - .022), (L / 2 - w, L / 2 - w, h - .022), w, .06, tons2, onda=.005)
    for s in (-1, 1): P.add(cubo(-L / 2, L / 2, s * L / 2 - .02, s * L / 2 + .02, 0, h * .9), tons, acab); P.add(cubo(s * L / 2 - .02, s * L / 2 + .02, -L / 2, L / 2, 0, h * .9), tons, acab)
    d = L / 2 - w / 2; pregos(P, [(a * d + e * .03, b * d - e * .03, h + .015) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)], .02)

def poco(P, pedra_=PEDRAQ, mad=MAD, acab="pedra_musgo", agua="#2f5a63", balde=True):
    P.add(cil(.52, .14, 30), agua, "agua", T(0, 0, .0)); P.add(revol([(.50, .0), (.50, .5)], 30, tampa=False), pedra_[1], "pedra")
    for k, (z, n) in enumerate(((0, 13), (.17, 12), (.34, 13))): anel_pedra(P, .60, z, n, .27, .19, pedra_, acab)
    for s in (-1, 1): P.add(caixa(.13, .13, .95, .025), mad, "madeira", T(s * .64, 0, .1)); P.add(caixa(.10, .34, .10, .02), mad, "madeira", T(s * .64, 0, .60))
    P.add(tubo([(-.70, 0, .98), (.70, 0, .98)], .055, 10), mad, "madeira"); P.add(tubo(np.array([(-.16 + .32 * t, math.cos(t * 44) * .07, .98 + math.sin(t * 44) * .07) for t in np.linspace(0, 1, 90)]), .022, 6), CORDA, "tecido")
    P.add(tubo([(.70, 0, .98), (.74, 0, .98), (.74, -.16, 1.02), (.82, -.16, 1.02)], .022, 6), FERRO, "ferro")
    if balde:
        m = P.marca(); corda(P, [(.02, -.07, .95), (.05, -.20, .8), (.10, -.28, .62)], .018)
        P.add(revol([(.09, 0), (.13, .20), (.105, .20), (.09, .05), (.001, .05)], 18), mad[1], "madeira", T(.12, -.34, .50) @ Rx(.25)); [P.add(revol([(q, z - .015), (q + .014, z), (q, z + .015)], 18, tampa=False), FERRO, "ferro", T(.12, -.34, .50) @ Rx(.25)) for q, z in ((.10, .05), (.128, .17))]

def roda_madeira(P, R, M, tons=MAD, raios=8):
    m = P.marca(); P.add(revol([(R * .82, -.04), (R * .98, -.045), (R, 0), (R * .98, .045), (R * .82, .04), (R * .80, 0), (R * .82, -.04)], 28, tampa=False), tons, "madeira"); P.add(revol([(R * .99, -.03), (R * 1.03, -.03), (R * 1.03, .03), (R * .99, .03)], 28, tampa=False), FERRO, "ferro")
    for i in range(raios): a = i / raios * TAU; viga(P, (0, 0, 0), (math.cos(a) * R * .85, math.sin(a) * R * .85, 0), .06, .05, tons, onda=.0)
    P.add(cil(.10, .16, 14), tons, "madeira", T(0, 0, -.08)); P.move(M, m)

def saco(P, x, y, z, R, tons=("#bda87c",)):
    s = P.r.integers(999); m = bola(R, R * .82, R * .62, s, .22, 4, 1.6); m.v[:, 2] += R * .5; P.add(m, list(tons), "tecido", T(x, y, z) @ Rz(P.r.random() * 6))
    a = P.r.random() * 6; q = T(x, y, z + R * 1.0) @ Rz(a) @ Ry(.5); P.add(revol([(R * .20, 0), (R * .13, R * .14), (R * .26, R * .34), (R * .20, R * .36), (.01, R * .2)], 12, .25, s), list(tons), "tecido", q); P.add(revol([(R * .15, R * .10), (R * .19, R * .14), (R * .15, R * .18)], 12, tampa=False), "#7a5a34", "tecido", q)

def fogueira(P, pedra_=PEDRAQ, mad=MAD, n=11):
    P.add(extr(disco(.44, 24, .15, 3), -.01, .03, .01), "#3a322c", "terra")
    for i in range(n): a = (i + P.r.uniform(-.15, .15)) / n * TAU; s = P.r.uniform(.11, .145); P.add(pedra(s, s * .8, s * .8, P.r.integers(9999), 9, .1, 3).t(T(math.cos(a) * .48, math.sin(a) * .48, -.01) @ Rz(a)), pedra_, "pedra")
    brasas(P, 0, 0, .04, .28, 26)
    for i in range(5):
        a = i / 5 * TAU + .3; c = [(math.cos(a) * .40, math.sin(a) * .40, .07), (math.cos(a) * .2, math.sin(a) * .2, .13), (-math.cos(a) * .02, -math.sin(a) * .02, .19)]; P.add(tubo(c, [.055, .06, .05], 8), "#4a3324", "casca"); topo_cortado(P, .05, T(math.cos(a) * .405, math.sin(a) * .405, .07) @ Rz(a) @ Ry(1.2))
    chamas(P, 0, 0, .14, .26, .55, 16)

def casco(P, W, L, H, tons, tons2, proa_dupla=True, n=5, esp=.05):
    """Barco aberto: tabuado sobreposto, com cavernas; proa para cima da imagem."""
    y = np.linspace(-L / 2, L / 2, 34); t = (y + L / 2) / L
    larg = lambda t: np.clip(np.where(t > .45, 1 - np.clip((t - .45) / .55, 0, 1) ** 2.3, 1 - ((.45 - t) / .45) ** 2.2 * (1 if proa_dupla else .34)), .015, 1) * W / 2
    alt_ = lambda t: H * (1 + .35 * np.clip((t - .5) * 2, 0, 1) ** 2 + .12 * np.clip((.3 - t) * 2, 0, 1))
    for k in range(n):                              # fiadas de cada bordo
        q = (k + .5) / n; f = q ** .55
        for s in (-1, 1):
            c = np.stack([s * larg(t) * (.18 + .82 * f), y, alt_(t) * (.10 + .86 * q ** 1.5)], -1); P.add(varre(c, ret(W / 2 / n * 1.35 + .02, .035, .01), None, np.full(34, s * (-.35 - .75 * q)), tampa=True), tons, "madeira", var=.12)
    c = np.stack([y * 0, y, .06 + y * 0], -1); P.add(varre(c, ret(W * .30, .04, .01), np.stack([np.clip(larg(t) / W * 2.2, .1, 1), y * 0 + 1], -1)), tons, "madeira")
    for s in (-1, 1):
        c = np.stack([s * larg(t), y, alt_(t)], -1); P.add(varre(c, ret(.085, .07, .02, -.03)), tons2, "madeira")
    for tt in np.linspace(.14, .86, 8):             # cavernas
        w = float(larg(tt)); h = float(alt_(tt)); a = np.linspace(-1, 1, 13); P.add(varre(np.stack([a * w * .97, a * 0 + (tt - .5) * L, .09 + np.abs(a) ** 2.6 * (h - .1)], -1), ret(.06, .045, .01)), tons2, "madeira")
    if not proa_dupla: viga(P, (-float(larg(0)), -L / 2 + .02, H), (float(larg(0)), -L / 2 + .02, H), .10, .30, tons2)
    viga(P, (0, L / 2 - .16, H * 1.3), (0, L / 2 + .04, H * 1.45), .09, .12, tons2)

def remo(P, a, b, tons=MADC):
    a = np.asarray(a, float); b = np.asarray(b, float); d = uni(b - a); P.add(tubo([a, (a + b) / 2, b], .028, 8), tons, "madeira"); l = uni(np.cross([0, 0, 1], d)); P.add(extr([(0, -.03), (.12, -.075), (.42, -.085), (.46, 0), (.42, .085), (.12, .075), (0, .03)], -.015, .02, .01), tons, "madeira", base(a + d * .02, -d, -l, (0, 0, 1)))

def guerreiro(P, cor, acab, z):
    """Figura em pé vista de cima: cabeça, ombros, manto, escudo e espada."""
    m = P.marca(); A = dict(cor=cor, acab=acab)
    P.add(revol([(.36, 0), (.33, .3), (.26, .62), (.18, .80)], 26, .12, 3), cor, acab)
    man = grade(-1, 1, 0, 1, 40, 16, lambda X, Y: (X * (.30 + .20 * Y), .06 + .42 * Y * np.sqrt(np.maximum(0, 1 - (X * .8) ** 2)), .86 - .72 * Y ** 1.3 + .035 * np.sin(X * 13) * Y)); P.add(man, cor, acab)
    P.add(bola(.36, .17, .14, 2, .08).t(T(0, 0, .82)), cor, acab)
    for s in (-1, 1): P.add(bola(.145, .15, .13, 4, .06).t(T(s * .30, 0, .86)), cor, acab)
    P.add(tubo([(.30, 0, .84), (.36, -.20, .74), (.26, -.38, .70)], [.10, .085, .07], 10), cor, acab); P.add(tubo([(-.30, 0, .84), (-.38, -.18, .74), (-.30, -.30, .66)], [.10, .085, .07], 10), cor, acab)
    P.add(bola(.145, .16, .16, 1, .04).t(T(0, -.02, 1.06)), cor, acab); P.add(revol([(.155, .0), (.175, .02), (.155, .05)], 20, tampa=False), cor, acab, T(0, -.02, 1.05)); P.add(varre([(0, .16, 1.12), (0, .08, 1.24), (0, -.06, 1.26), (0, -.17, 1.16)], ret(.045, .06, .015)), cor, acab)
    q = T(-.30, -.36, .66) @ Rx(.55) @ Rz(.1); P.add(extr([(-.24, .22), (-.24, -.05), (-.14, -.26), (0, -.36), (.14, -.26), (.24, -.05), (.24, .22), (0, .27)][::-1], 0, .06, .03), cor, acab, q); P.add(caixa(.06, .50, .04, .015), cor, acab, q @ T(0, -.04, .05)); P.add(caixa(.40, .06, .04, .015), cor, acab, q @ T(0, .05, .05))
    e0 = np.array([.27, -.40, .74]); d = uni([.12, -.75, -.10]); viga(P, e0 - d * .16, e0 + d * .72, .085, .035, cor, acab, 0, .015); l = uni(np.cross([0, 0, 1], d)); viga(P, e0 + d * .04 - l * .15, e0 + d * .04 + l * .15, .06, .06, cor, acab, 0)
    P.move(T(0, .10, z), m)

def fruta(P, x0, x1, y0, y1, z, cor, s=.055, acab="pintura", n=None):
    r = P.r; M = []
    for y in np.arange(y0 + s, y1 - s * .5, s * 1.7):
        for x in np.arange(x0 + s, x1 - s * .5, s * 1.8): M.append(T(x + r.normal(0, s * .2), y + r.normal(0, s * .2), z + r.uniform(0, s * .7)) @ E(s * r.uniform(.9, 1.15)))
    P.inst(esfera(2), M, cor, acab, .16, reflexo=.25)

def barraca_feira(P, c1, c2, modo=0, W=2.4, tons=MAD):
    """Banca de feira: lona listrada que cai para a frente, mercadoria no balcão."""
    P.add(cubo(-W / 2 + .05, W / 2 - .05, -.95, -.30, 0, .46), MADC, "madeira"); tabuas(P, -W / 2, W / 2, -.98, -.25, .46, .18, .05, MADC, onda=.01)
    cx = [(-1.1, -.38), (-.34, .36), (.40, 1.1)]; cor = [["#b8412f", "#c4553a"], ["#d59a35", "#c98a2c"], ["#6f8a3a", "#839a45"]] if modo == 0 else [["#c9b48a", "#b89c6c"], ["#7a3f57", "#6b3450"], ["#c9702c", "#b9602a"]]
    for (a, b), c in zip(cx, cor):
        q = P.marca()
        for s in (-1, 1): viga(P, (a, -.65 + s * .26, .60), (b, -.65 + s * .26, .60), .045, .16, MADC, onda=.005); viga(P, ((a if s < 0 else b), -.90, .60), ((a if s < 0 else b), -.40, .60), .045, .16, MADC, onda=.005)
        fruta(P, a + .02, b - .02, -.90, -.40, .55, c, .062 if modo == 0 else .072)
    for x in (-1, 1):
        for y, h in ((-.62, 1.15), (.9, 1.5)): P.add(cil(.05, h, 8), tons, "madeira", T(x * (W / 2 + .02), y, 0))
    y0, y1 = -.46, 1.0; n = 9
    def f(X, Y):
        t = (Y - y0) / (y1 - y0); fr = np.clip((.10 - t) / .10, 0, 1)
        yy = Y - fr * .05 * (1 - np.abs(np.sin((X / (W + .16) + .5) * math.pi * n))) * -1.6
        return X, yy, 1.12 + .50 * t - .10 * np.sin(np.clip(t, 0, 1) * math.pi) + .035 * np.cos(X * TAU / W * 2) * np.sin(t * math.pi) - .16 * fr ** 1.2
    a, b = hexa(c1), hexa(c2); lis = lambda x, y: np.where((np.floor((x / (W + .16) + .5) * n).astype(int) % 2 == 0)[:, None], a, b)
    m = pano(P, -W / 2 - .08, W / 2 + .08, y0, y1, f, None, lis, nx=91, ny=40)
    viga(P, (-W / 2 - .12, y1, 1.62), (W / 2 + .12, y1, 1.62), .08, .08, tons); viga(P, (-W / 2 - .12, y0 + .13, 1.17), (W / 2 + .12, y0 + .13, 1.17), .07, .07, tons) if False else None

def lanterna(P, x, y, z, R=.15, cor="#ffc45a", ferro="#4a474a"):
    """Lanterna: vidro aceso com armação, legível de cima."""
    P.add(cil(R * .95, R * 1.6, 8, .01), cor, "luz", T(x, y, z), brilho=.95); P.add(revol([(R * .95, 0), (R * 1.15, .01), (R * 1.15, .04), (R * .9, .05)], 8, tampa=False), ferro, "ferro", T(x, y, z))
    for i in range(4): a = i / 4 * TAU; viga(P, (x + math.cos(a) * R * 1.05, y + math.sin(a) * R * 1.05, z + R * 1.6), (x + math.cos(a) * R * .15, y + math.sin(a) * R * .15, z + R * 2.3), .035, .03, ferro, "ferro", 0)
    P.add(revol([(R * .92, R * 1.55), (R * 1.12, R * 1.6), (R * .92, R * 1.75)], 8, tampa=False), ferro, "ferro", T(x, y, z)); P.add(cil(R * .36, .05, 10, .015), ferro, "ferro", T(x, y, z + R * 2.2)); P.add(revol([(R * .16, 0), (R * .24, .02), (R * .16, .04)], 12, tampa=False), ferro, "ferro", T(x, y, z + R * 2.6))

# ================================================================ interior
def batente(P, tons, acab, w=.15, d=.42, h=.86):
    for s in (-1, 1): P.add(bloco(w, d, h, 3 + s, .05, .20).t(T(s * (.5 - w / 2), 0, 0)), tons, acab)
    P.add(caixa(1 - 2 * w, d * .8, .03, .01), tons, acab)
def folha_porta(P, L, tons, acab="madeira", esp=.17, z=.74, ferro=FERRO):
    """Folha de porta vista por cima: exagerada na espessura para se ler."""
    k = 5
    for i in range(k): P.add(caixa(L / k * .95, esp, z, .02), tons, acab, T(-L / 2 + (i + .5) * L / k, 0, 0), .14)
    for x in (-.28, .28): P.add(caixa(.07, esp + .05, z - .02, .015), ferro, "ferro", T(x * L, 0, .05))
def porta(P, mad, ped, acab="pedra", ferro=FERRO):
    batente(P, ped, acab); folha_porta(P, .70, mad, ferro=ferro); P.add(revol([(.035, 0), (.055, .015), (.035, .03)], 14, tampa=False), ferro, "ferro", T(.20, -.14, .6)); P.add(bola(.045, .035, .04).t(T(.22, -.12, .66)), OURO, "ouro")
def porta_aberta(P, mad, ped, acab="pedra", ferro=FERRO):
    batente(P, ped, acab); m = P.marca(); folha_porta(P, .72, mad, ferro=ferro); P.add(bola(.045, .035, .04).t(T(.26, .12, .66)), OURO, "ouro"); P.move(T(-.33, 0, 0) @ Rz(-math.pi / 2 + .22) @ T(.38, 0, 0), m)
def janela(P, mad, ped, acab="pedra", vidro="#8fb4b8", d=.30):
    for s in (-1, 1): P.add(bloco(.12, d, .82, 5 + s, .04, .2).t(T(s * .44, 0, 0)), ped, acab)
    P.add(caixa(.80, d * .9, .42, .02), ped, acab); P.add(caixa(.76, .075, .66, .01), vidro, "vidro")
    for y in (-.06, .06): viga(P, (-.38, y, .70), (.38, y, .70), .045, .06, mad, onda=0)
    for x in (-.38, -.13, .13, .38): P.add(caixa(.05, .16, .74, .012), mad, "madeira", T(x, 0, 0))

def mesa(P, L, W, tons, h=.5, acab="madeira", larg=.22, onda=.012):
    for a in (-1, 1):
        for b in (-1, 1): P.add(caixa(.13, .13, h - .04, .02), tons, acab, T(a * (L / 2 - .14), b * (W / 2 - .14), 0))
    tabuas(P, -L / 2, L / 2, -W / 2, W / 2, h - .07, larg, .07, tons, acab, onda=onda, ponta=.02)
    for s in (-1, 1): pregos(P, [(s * (L / 2 - .10), y, h + .002) for y in np.arange(-W / 2 + larg / 2, W / 2, larg)], .016)
def prato(P, x, y, z, R=.15, tom="#b9ab8c", comida=False):
    P.add(revol([(R * .6, 0), (R, .03), (R * .97, .04), (R * .66, .018), (.001, .016)], 26), tom, "metal" if tom == "#b9ab8c" else "liso", T(x, y, z), reflexo=.3)
    if comida: P.add(bola(R * .46, R * .34, R * .30, 4, .3).t(T(x - .02, y + .01, z + .03)), "#8a4f2a", "liso"); P.add(tubo([(x + .03, y - .01, z + .05), (x + .11, y - .05, z + .05)], [.018, .016], 6), "#e3d6b8", "osso"); [P.add(bola(.03).t(T(x - .05 + i * .035, y - .075, z + .03)), "#7d9140", "liso") for i in range(3)]
def caneca(P, x, y, z, R=.075, tons=MADC, dentro_="#d9b25a"):
    P.add(revol([(R, 0), (R * .95, .15), (R * .76, .15), (R * .76, .11), (.001, .112)], 18), tons, "madeira", T(x, y, z)); P.add(cil(R * .76, .012, 16, .003), dentro_, "liso", T(x, y, z + .118)); P.add(revol([(R * 1.0, .09), (R * 1.08, .10), (R * 1.0, .11)], 18, tampa=False), FERRO, "ferro", T(x, y, z)); P.add(tubo(np.array([(x + R * .95 + .055 * math.sin(t), y, z + .075 + .05 * math.cos(t)) for t in np.linspace(0, math.pi, 8)]), .016, 6), tons, "madeira")
def pao(P, x, y, z): P.add(bola(.15, .085, .07, 3, .12).t(T(x, y, z + .05) @ Rz(.5)), "#b9813f", "liso", tinta=lambda v: .85 + .3 * np.clip((v[:, 2] - z) / .1, 0, 1)); [P.add(caixa(.015, .10, .012, .004), "#e0bd80", "liso", T(x + d * .87, y + d * .48, z + .112 - abs(d) * .12) @ Rz(.9)) for d in (-.07, 0, .07)]
def vela(P, x, y, z, h=.16, R=.045, cera="#e6d8b0", pires=True, luz="#ffb648"):
    if pires: P.add(revol([(R * 1.9, 0), (R * 2.2, .02), (R * 1.9, .025), (.001, .015)], 18), "#a88a4c", "ouro", T(x, y, z), reflexo=.5)
    P.add(revol([(R * 1.25, 0), (R, .03), (R * .95, h), (R * .6, h - .01), (.001, h - .02)], 14, .12, int(x * 50) % 97), cera, "liso", T(x, y, z), brilho=.10)
    P.add(tubo([(x, y, z + h - .02), (x + .004, y, z + h + .04), (x + .012, y - .012, z + h + .10)], [.026, .046, .006], 8), luz, "luz", brilho=1.0)
def cadeira(P, tons, acab="madeira", s=.62, almofada=None):
    """Assento com encosto na frente (para baixo)."""
    for a in (-1, 1):
        for b in (-1, 1): P.add(caixa(.09, .09, .34 if b > 0 else .86, .018), tons, acab, T(a * (s / 2 - .05), b * (s / 2 - .05), 0))
    tabuas(P, -s / 2 + .02, s / 2 - .02, -s / 2 + .04, s / 2, .33, s / 4, .05, tons, acab, eixo="y", onda=.006, ponta=.015)
    if almofada: P.add(bloco(s * .8, s * .74, .10, 4, .05, .32).t(T(0, .04, .37)), almofada, "tecido")
    for z, w in ((.84, .12), (.62, .09)): viga(P, (-s / 2 - .02, -s / 2 + .10 - (z - .5) * .38, z), (s / 2 + .02, -s / 2 + .10 - (z - .5) * .38, z), w, .09, tons[2 % len(tons)] if acab.startswith("mad") else tons, acab, .01)
def bau(P, L, W, tons, ferro, h=.36, acab="madeira"):
    """Baú de tampa abaulada, visto de cima."""
    P.add(cubo(-L / 2 + .03, L / 2 - .03, -W / 2 + .03, W / 2 - .03, 0, h), tons, acab); n = 7
    arc = lambda a, q=0: (-math.cos(a) * (W / 2 - .02 + q), h + math.sin(a) * (W * .33 + q))
    for i in range(n):
        a0, a1 = i / n * math.pi, (i + 1) / n * math.pi; (y0, z0), (y1, z1) = arc(a0), arc(a1); viga(P, (-L / 2 + .02, (y0 + y1) / 2, (z0 + z1) / 2), (L / 2 - .02, (y0 + y1) / 2, (z0 + z1) / 2), math.hypot(y1 - y0, z1 - z0) * .98, .05, tons, acab, .004, var=.14) if False else P.add(caixa(L - .04, math.hypot(y1 - y0, z1 - z0) * .97, .05, .012), tons, acab, base((0, (y0 + y1) / 2, (z0 + z1) / 2), (1, 0, 0), uni([0, y1 - y0, z1 - z0])), .16)
    for x in (-L / 2 + .06, -L * .20, L * .20, L / 2 - .06): P.add(varre([(x, *arc(a, .035)) for a in np.linspace(0, math.pi, 15)], ret(.085, .035, .01, -.01)), ferro, "ferro"); pregos(P, [(x, *arc(a, .065)) for a in (.7, 1.25, 1.9, 2.45)], .018, "#8b8785")
    P.add(caixa(L, .05, .08, .015), ferro, "ferro", T(0, -W / 2 + .01, h - .02)); P.add(caixa(.18, .10, .20, .025), OURO, "ouro", T(0, -W / 2 - .01, h - .10)); P.add(bola(.028).t(T(0, -W / 2 - .06, h + .05)), "#2a2018", "liso"); P.add(caixa(.16, .16, .03, .012), OURO, "ouro", T(0, -W / 2 + .10, h + .115) @ Rx(.75))

def cama(P, L, C, tons, colcha, lencol, acab="madeira", retalho=None, travesseiros=1, h=.38, dobra=True, pe=True):
    """Cama com cabeceira em cima; colcha com dobras."""
    for a in (-1, 1):
        for b in (-1, 1):
            if b > 0 or pe: P.add(caixa(.12, .12, .62 if b > 0 else .48, .025), tons, acab, T(a * (L / 2 - .06), b * (C / 2 - .06), 0)); P.add(bola(.06).t(T(a * (L / 2 - .06), b * (C / 2 - .06), .65 if b > 0 else .5)), tons, acab)
    viga(P, (-L / 2 + .08, C / 2 - .06, .50), (L / 2 - .08, C / 2 - .06, .50), .10, .22, tons, acab); pe and viga(P, (-L / 2 + .08, -C / 2 + .06, .38), (L / 2 - .08, -C / 2 + .06, .38), .10, .16, tons, acab)
    for s in (-1, 1): viga(P, (s * (L / 2 - .05), -C / 2 + .1, .26), (s * (L / 2 - .05), C / 2 - .1, .26), .09, .12, tons, acab)
    P.add(bloco(L - .16, C - .20, .28, 2, .02, .14).t(T(0, 0, .10)), lencol, "tecido"); w = (L - .22) / travesseiros
    for i in range(travesseiros):
        x = (i - (travesseiros - 1) / 2) * w; m = bloco(w * .90, .36, .15, 5 + i, .10, .42); P.add(m, lencol, "tecido", T(x, C / 2 - .33, h - .01) @ Rz(P.r.normal(0, .05)), var=.03)
    y0, y1 = -C / 2 + .10, C / 2 - .58; sd = P.semente
    def f(X, Y):
        b = np.clip((np.abs(X) - (L / 2 - .14)) / .12, 0, 1); z = h + .055 + .030 * ruido(np.stack([X * 2.2, Y * 2.2 + X * .8, X * 0 + sd], -1), sd) + .018 * ruido(np.stack([X * 5 + Y * 2, Y * 3, X * 0 + sd], -1), sd + 1); return X, Y + .03 * np.sin(X * 4 + sd), z - .16 * b ** 1.6
    lis = None
    if retalho:
        q = .24; tt = np.array([hexa(c) for c in retalho]); rr = np.random.default_rng(sd).integers(0, len(tt), (40, 40))
        def lis(x, y):
            i = np.floor(x / q + 20).astype(int); j = np.floor(y / q + 20).astype(int); c = tt[rr[i, j]]; u = np.minimum(np.abs((x / q) % 1 - .5), np.abs((y / q) % 1 - .5)); bx = np.maximum(np.abs((x / q) % 1 - .5), np.abs((y / q) % 1 - .5)); return np.where((bx > .455)[:, None], c * .62 + .12, c)
    pano(P, -L / 2 + .02, L / 2 - .02, y0, y1, f, [colcha] if isinstance(colcha, str) else colcha, lis, nx=100, ny=130)
    if dobra: P.add(varre([(x, y1 + .03 * math.sin(x * 4 + sd) - .02, h + .085 - .14 * max(0, (abs(x) - L / 2 + .14) / .12) ** 1.5) for x in np.linspace(-L / 2 + .02, L / 2 - .02, 24)], np.stack([np.cos(np.arange(10) / 10 * TAU) * .11, np.sin(np.arange(10) / 10 * TAU) * .035], -1)), lencol, "tecido", var=.02)

def livro(P, x, y, z, w=.40, h=.30, aberto=True, cor="#6b2f2a", a=0):
    m = P.marca()
    if aberto:
        P.add(caixa(w + .04, h + .04, .025, .008), cor, "tecido")
        for s in (-1, 1): P.add(grade(0, w / 2, -h / 2, h / 2, 14, 12, lambda X, Y: (s * X, Y, .03 + .055 * np.sin(np.clip(X / (w / 2), 0, 1) * math.pi * .85 + .25))), "#e4d6b0", "liso", tinta=lambda v: np.where((np.abs(((v[:, 1] / h + .5) * 8) % 1 - .5) < .18) & (np.abs(np.abs(v[:, 0]) - w / 4) < w * .17), .72, 1.) if True else 1); 
        P.add(caixa(.03, h + .10, .02, .005), "#a5342d", "tecido", T(.01, -.03, .06))
    else:
        P.add(caixa(w, h, .08, .012), cor, "tecido"); P.add(caixa(w * .97, h * .9, .05, .005), "#e4d6b0", "liso", T(.012, 0, .015)); P.add(caixa(w * .7, h * .12, .012, .004), OURO, "ouro", T(0, h * .22, .076))
    P.move(T(x, y, z) @ Rz(a), m)

LOMBOS = ["#a5443c", "#44708a", "#7d9150", "#c99a4c", "#765088", "#b0764a", "#d8c698", "#5a7268"]
def estante(P, L, W, tons, modo=0, acab="madeira", h=1.25, lombos=LOMBOS, caveira=True):
    """Estante vista de cima, exagerada: prateleiras em degrau mostram as lombadas; tralha no topo."""
    r = P.r; yb = W / 2
    P.add(cubo(-L / 2, L / 2, -W / 2 + .02, yb, 0, .3), tons, acab); P.add(cubo(-L / 2 + .04, L / 2 - .04, -.02, yb - .02, 0, h), tons, acab)
    tabuas(P, -L / 2, L / 2, -.05, yb, h, (W / 2 + .05) / 2, .06, tons, acab, onda=.006, ponta=.01)
    for s in (-1, 1): P.add(cubo(s * (L / 2 - .04) - .04, s * (L / 2 - .04) + .04, -W / 2, yb, 0, h + .02), tons, acab)
    x = -L / 2 + .10                                # lombadas, inclinadas para o céu
    while x < L / 2 - .16:
        w = r.uniform(.055, .10); hh = r.uniform(.19, .245); ti = 0 if r.random() < .85 else r.choice([-.25, .25]); P.add(caixa(w * .94, hh, .16, .015), lombos, "tecido", T(x + w / 2, -W / 2 + .035 + hh / 2, .82 + r.uniform(0, .05)) @ Rz(ti * .5), .14)
        if r.random() < .5: P.add(caixa(w * .9, .02, .01, .003), OURO, "ouro", T(x + w / 2, -W / 2 + .035 + hh * .7, .99 + .03))
        x += w * (1.02 if not ti else 1.5)
    viga(P, (-L / 2 + .04, -W / 2 + .02, .92), (L / 2 - .04, -W / 2 + .02, .92), .05, .10, tons, acab, .004)
    z = h + .06; livro(P, -L * .33, .13, z, .26, .20, False, lombos[1], .2); livro(P, -L * .34, .12, z + .08, .22, .17, False, lombos[3], -.25)
    if caveira: m = P.marca(); cranio(P, .085); P.move(T(-.05, .12, z + .06), m)
    for i, c in enumerate(("#4f8a78", "#9a4a3a", "#5a6fa0")): xx = L * .16 + i * .15; P.add(revol([(.05, 0), (.062, .05), (.05, .11), (.022, .14), (.022, .19), (.028, .20)], 14), c, "vidro", T(xx, .13 + .03 * (i % 2), z), reflexo=.8); P.add(cil(.02, .03, 8, .005), "#a98658", "liso", T(xx, .13 + .03 * (i % 2), z + .19))
    P.add(tubo([(L * .42, .02, z + .03), (L * .42, .24, z + .03)], .035, 10), "#e0cf9e", "tecido"); P.add(tubo([(L * .42 - .06, .03, z + .03), (L * .42 - .05, .25, z + .03)], .03, 10), "#d3bf8a", "tecido")

def cranio(P, s, tons=("#ddd0ae", "#cfc09a")):
    """Caveira olhando para o céu; o queixo aponta para -y."""
    k = P.marca(); P.add(bola(1, 1.08, .92, 3, .05).t(T(0, .25, 0)), list(tons), "osso"); P.add(bola(.66, .60, .60, 5, .08).t(T(0, -.72, .12)), list(tons), "osso"); P.add(bloco(.80, .34, .5, 3, .05, .4).t(T(0, -1.12, -.1)), list(tons), "osso")
    for a in (-1, 1): P.add(bola(.29, .27, .24).t(T(a * .40, -.26, .72)), "#241c18", "liso"); P.add(bola(.2, .34, .24).t(T(a * .66, -.62, .34)), list(tons), "osso")
    P.add(extr([(0, .16), (-.14, -.12), (.14, -.12)], 0, .1, .02), "#241c18", "liso", T(0, -.70, .66)); [P.add(caixa(.03, .22, .06, .01), "#3a2e24", "liso", T(x, -1.12, .36)) for x in (-.26, -.13, 0, .13, .26)]
    P.move(E(s), k)

def osso(P, a, b, r=.028, tons=("#ddd0ae", "#cfc09a")):
    a = np.asarray(a, float); b = np.asarray(b, float); P.add(tubo([a, a * .7 + b * .3, a * .3 + b * .7, b], [r * 1.1, r * .8, r * .8, r * 1.1], 8), list(tons), "osso"); d = uni(b - a); l = np.array([-d[1], d[0], 0])
    for q in (a, b):
        for s in (-1, 1): P.add(bola(r * 1.35, sub=2).t(T(*(q + l * s * r * .95))), list(tons), "osso")
def ossos(P, R):
    r = P.r
    for a, b in (((-.36, -.14, .03), (.02, -.34, .03)), ((-.30, .30, .03), (.10, .34, .03)), ((.12, -.36, .03), (.40, -.10, .03)), ((-.40, .02, .03), (-.26, .24, .03)), ((.20, .32, .05), (.38, .06, .05))): osso(P, a, b, .032)
    for i in range(5):                              # costelas
        for s in (-1, 1): y = .20 - i * .085; P.add(tubo(np.array([(.10 + s * .16 * math.sin(t) * (1 - i * .06), y - .05 * t * .6, .04 + .13 * math.sin(t * .9 + .4)) for t in np.linspace(.05, 2.6, 10)]), np.linspace(.020, .010, 10), 6), ["#ddd0ae", "#cfc09a"], "osso")
    for i in range(7): P.add(bola(.035, .03, .035, i, .2, 2).t(T(.10, .24 - i * .072, .15)), ["#ddd0ae"], "osso")
    m = P.marca(); cranio(P, .125); P.move(T(-.19, .04, .11) @ Rz(.45) @ Rx(-.12), m)

def coluna(P, R, h, tons, acab="pedra", trinca=True):
    P.add(bloco(2 * R, 2 * R, .22, 2, .03, .16), tons, acab); P.add(revol([(R * .95, .2), (R * .98, .26), (R * .92, .34), (R * .80, .38)], 36), tons, acab)
    n = 16; a = np.arange(n * 6) / (n * 6) * TAU; q = R * .78 * (1 - .07 * np.abs(np.cos(a * n / 2)) ** 3); P.add(extr(np.stack([np.cos(a) * q, np.sin(a) * q], -1), .3, h - .18, .02), tons, acab)
    P.add(revol([(R * .74, h - .20), (R * .90, h - .12), (R * .92, h - .04), (R * .86, h)], 36, .02), tons[2 % len(tons)], acab)
    P.add(revol([(R * .56, h - .005), (R * .60, h + .02), (R * .56, h + .035)], 32, tampa=False), tons, acab); P.add(revol([(R * .2, h), (R * .22, h + .025), (R * .001, h + .03)], 16), tons, acab)
    if trinca: P.add(varre([(R * .1, R * .2, h - .015), (R * .3, R * .32, h - .01), (R * .42, R * .60, h - .01), (R * .7, R * .72, h - .02)], ret(.03, .035, .008)), "#4a4038", "liso")

def braseiro(P, R, ferro, luz=("#ffd257", "#ff9a2e", "#f2601c")):
    for i in range(3): a = i / 3 * TAU + .52; viga(P, (math.cos(a) * R * 1.12, math.sin(a) * R * 1.12, .02), (math.cos(a) * R * .8, math.sin(a) * R * .8, .5), .08, .07, ferro, "ferro", 0); P.add(bola(.06).t(T(math.cos(a) * R * 1.1, math.sin(a) * R * 1.1, .05)), ferro, "ferro")
    P.add(revol([(R * .4, .22), (R * .85, .36), (R, .52), (R * 1.04, .56), (R * .98, .59), (R * .86, .55), (R * .7, .45), (.001, .42)], 32), ferro, "ferro"); [P.add(bola(.028).t(T(math.cos(a) * R * 1.0, math.sin(a) * R * 1.0, .59)), "#8a8784", "metal") for a in np.arange(12) / 12 * TAU]
    brasas(P, 0, 0, .47, R * .72, 34); chamas(P, 0, 0, .50, R * .58, .42, 14, luz)

def escada_pedra(P, L, C, tons, n=7, h=1.4, acab="pedra", mureta=True):
    """Lance que sobe para o alto da imagem."""
    w = L - (.36 if mureta else 0)
    for i in range(n):                              # cada degrau: quina clara na frente, sombra no fundo
        d = C / n; y = -C / 2 + (i + .5) * d; z = h * (i + 1) / n; P.add(cubo(-w / 2, w / 2, y - d / 2 + .03, y + d / 2, 0, z - .1), tons[1], acab)
        m = bloco(w, d * 1.06, .14, P.r.integers(999), .03, .10).t(T(0, y - .01, z - .14)); P.add(m, P.cores(tons, 1, .05)[0] * (.92 + .16 * i / (n - 1)), acab, tinta=lambda v: np.interp((v[:, 1] - y) / d, [-.5, -.40, -.28, .1, .42, .5], [1.22, 1.20, 1.02, .92, .52, .40]))
        x = P.r.uniform(-.5, .5) * w * .8; P.add(varre([(x, y - d * .5, z + .001), (x + .02, y - d * .1, z + .002), (x - .03, y + d * .4, z)], ret(.022, .012, .003, -.006)), "#4a4038", "liso")
    if mureta:
        for s in (-1, 1):
            for i in range(5): y = -C / 2 + (i + .5) * C / 5; P.add(bloco(.19, C / 5 * .97, h * (i + 1.2) / 5 + .22, P.r.integers(999), .04, .2).t(T(s * (L / 2 - .09), y, 0)), tons, acab, var=.12)

def sarcofago(P, L, C, tons, acab="pedra", cruz=False):
    P.add(bloco(L, C, .18, 3, .02, .12), tons, acab); P.add(cubo(-L / 2 + .10, L / 2 - .10, -C / 2 + .10, C / 2 - .10, .1, .5), "#1d1815", "liso", var=0)
    for s in (-1, 1): P.add(bloco(.15, C - .16, .52, 5 + s, .02, .14).t(T(s * (L / 2 - .13), 0, .06)), tons, acab); P.add(bloco(L - .16, .15, .52, 8 + s, .02, .14).t(T(0, s * (C / 2 - .13), .06)), tons, acab)
    m = P.marca(); P.add(bloco(L - .12, C - .14, .13, 11, .02, .12), tons[2 % len(tons)], acab)
    pf = [(-.30, .62), (-.38, .30), (-.30, -.40), (-.22, -.86), (.22, -.86), (.30, -.40), (.38, .30), (.30, .62), (.16, .74), (-.16, .74)]; P.add(extr(np.array(pf) * [1.02, 1.04], .10, .17, .03), tons[1], acab)
    if cruz: P.add(caixa(.12, 1.3, .07, .02), tons[2], acab, T(0, -.05, .15)); P.add(caixa(.52, .12, .07, .02), tons[2], acab, T(0, .22, .15))
    else:                                            # figura deitada com espada
        P.add(bola(.135, .16, .13, 2, .05).t(T(0, .62, .20)), tons, acab); P.add(bola(.27, .15, .10, 3, .06).t(T(0, .37, .19)), tons, acab); P.add(bola(.20, .42, .10, 4, .06).t(T(0, .05, .17)), tons, acab)
        for s in (-1, 1): P.add(tubo([(s * .24, .36, .22), (s * .26, .12, .24), (s * .05, .10, .29)], [.065, .055, .045], 9), tons, acab); P.add(tubo([(s * .10, -.20, .20), (s * .10, -.70, .19)], [.085, .06], 9), tons, acab)
        P.add(caixa(.055, .78, .05, .015), tons[2], acab, T(0, -.28, .27)); P.add(caixa(.24, .055, .05, .015), tons[2], acab, T(0, .02, .28)); P.add(bola(.04).t(T(0, .20, .30)), tons[2], acab)
    P.move(T(.07, -.05, .56) @ Rz(.075), m)

def escombros(P, R, tons, mad=None, viga_=False, acab="pedra", n=22, ferro=False):
    r = P.r; P.add(bola(R * .80, R * .72, .16, 4, .4), P.cores(tons, 1)[0] * .66, "terra")
    for x, y in espalha(r, R * .84, R * .26, 400)[:n]:
        q = math.hypot(x, y) / R; s = r.uniform(.16, .34) * (1.05 - .5 * q); z = .16 * (1 - q)
        m = bloco(s * 1.35, s, s * .7, r.integers(9999), .14, .26) if r.random() < .7 else pedra(s * .6, s * .5, s * .5, r.integers(9999), 12, .1, 3); P.add(m, tons, acab, T(x, y, z) @ Rz(r.random() * 6) @ Rx(r.normal(0, .3)) @ Ry(r.normal(0, .3)), .14)
    for i in range(26): a = r.random() * TAU; q = R * r.uniform(.5, .98); s = r.uniform(.025, .06); P.add(pedra(s, s, s * .7, i, 6, .1, 2).t(T(math.cos(a) * q, math.sin(a) * q, 0)), tons, acab)
    if viga_ and mad: viga(P, (-R * .85, -R * .3, .16), (R * .6, R * .5, .42), .15, .14, mad, "madeira_velha", .04); viga(P, (-R * .1, R * .8, .12), (R * .55, -R * .65, .34), .12, .11, mad, "madeira_velha", .04)

def tapete(P, W, C, cores, modo=0, franja=True, gasto=.5):
    """Tapete com desenho: borda, losangos e medalhão. cores = fundo, ouro, centro, claro, escuro."""
    c = np.array([hexa(x) for x in cores]); s = P.semente; nx, ny = int(W * 80), int((C - .16) * 80); w, h = W / 2, C / 2 - .10
    def cor(x, y):
        d = np.minimum(w - np.abs(x), h - np.abs(y)); o = np.tile(c[0], (len(x), 1))
        def poe(m, i): o[m] = c[i]
        if modo == 0:
            u, v = x / .34, y / .34; los = np.abs((u % 1) - .5) + np.abs((v % 1) - .5); poe(los < .20, 4); poe(los < .10, 1)
            q = np.abs(x) / (w * .62) + np.abs(y) / (h * .62); poe(q < 1.0, 1); poe(q < .93, 2); poe((q < .72) & (q > .66), 3); q2 = np.hypot(x / .30, y / .40); a = np.arctan2(y, x); poe(q2 < 1 + .22 * np.cos(a * 8), 3); poe(q2 < .72 + .16 * np.cos(a * 8), 0); poe(q2 < .30, 1)
        elif modo == 1:                             # medalhão orgânico, espirais
            a = np.arctan2(y, x * 1.3); q = np.hypot(x * 1.3, y); e = np.sin(a * 5 + q * 9); poe(e > .55, 4); poe((q < .95) & (np.sin(a * 3 - q * 12) > .2), 1); poe(q < .42, 2); poe((q < .30) & (np.sin(a * 6) > 0), 3); poe(q < .12, 1)
        elif modo == 2:                             # faixas modernas
            t = (y + .35 * x); poe(np.abs((t / .62) % 1 - .5) < .20, 1); poe(np.abs((t / .62) % 1 - .5) < .06, 3); poe(np.hypot(x - .3, y + .4) < .38, 2); poe(np.hypot(x + .35, y - .6) < .28, 4)
        elif modo == 3:                             # circuito
            u, v = np.floor(x / .125), np.floor(y / .125); rr = np.random.default_rng(5).random((64, 64)); k = rr[(u + 32).astype(int), (v + 32).astype(int)]; fx = (x / .125) % 1; fy = (y / .125) % 1; poe((k > .55) & (np.abs(fx - .5) < .14), 1); poe((k < .3) & (np.abs(fy - .5) < .14), 2); poe(np.hypot(fx - .5, fy - .5) < .26 * (k > .9), 3)
        if modo < 2 or modo == 3:
            poe(d < .24, 4); poe(d < .21, 1 if modo != 3 else 0); poe((d < .17) & (np.abs(((x + y) / .16) % 1 - .5) < .26), 0 if modo != 3 else 4); poe(d < .05, 4)
        g = fbm(np.stack([x * 1.6, y * 1.6, x * 0 + s], -1), 3, s); t = np.clip((g - .12) * 3, 0, 1) * gasto; tr = 1 + .05 * np.sign(np.sin(y * 150)); return np.clip((o * (1 - t[:, None]) + (o.mean(1, keepdims=True) * .5 + c[3] * .45) * t[:, None]) * tr[:, None] * (1 + .10 * ruido(np.stack([x * 4, y * 4, x * 0], -1), s)[:, None]), 0, 1)
    f = lambda X, Y: (X + .015 * np.sin(Y * 3 + s), Y + .012 * np.sin(X * 4), .022 + .018 * np.clip(ruido(np.stack([X * 1.1, Y * 1.1 + s, X * 0], -1), s), 0, 1))
    pano(P, -w, w, -h, h, f, None, cor, nx, ny)
    if franja:
        n = int(W / .05); M = [T(-w + (i + .5) * W / n, sg * (h - .01), .012) @ Rz(sg * math.pi / 2 + P.r.normal(0, .16)) for i in range(n) for sg in (-1, 1)]; P.inst(caixa(.11, .026, .018, .006).t(T(.05, 0, 0)), M, [cores[3], cores[1]], "tecido", .12)

def armadilha(P, R, tons, ferro="#8b8a8e", sangue=True):
    r = P.r; k = 4; w = 2 * R / k
    for i in range(k):
        for j in range(k):
            x, y = -R + (i + .5) * w, -R + (j + .5) * w; P.add(bloco(w * .95, w * .95, .07, r.integers(999), .03, .13), tons, "pedra", T(x, y, r.uniform(-.01, .01)), .10)
            P.add(revol([(.10, .062), (.115, .078), (.13, .066)], 18, tampa=False), "#4a443e", "ferro", T(x, y, 0)); P.add(cil(.10, .075, 16, .002), "#1b1614", "liso", T(x, y, 0), var=0)
            a = r.random() * TAU; P.add(revol([(.062, .04), (.050, .18), (.022, .34), (.002, .42)], 4 if False else 10), ferro, "metal", T(x, y, 0) @ Rx(.32 * math.sin(a)) @ Ry(.32 * math.cos(a)))
    if sangue:
        for x, y, s in ((-.25, .22, .17), (.30, -.35, .12), (-.1, .02, .08), (.05, .42, .05), (.52, -.12, .05)): P.add(extr(disco(s, 22, .5, int(s * 100)), .066, .076, .004), "#6d1f1a", "agua", T(x, y, .012), reflexo=.5)

def toalha(P, W, C, z, cor, borda):
    """Toalha que atravessa o tampo e cai na frente."""
    a, b = hexa(cor), hexa(borda)
    def lis(x, y): d = W / 2 - np.abs(x); e = np.minimum(np.abs(y + C / 2), 9); m = ((d > .035) & (d < .075)) | ((y < -C / 2 + .16) & (np.abs(np.sin(x * 26)) > .55) & (y > -C / 2 + .04)); return np.where(m[:, None], b, a)
    pano(P, -W / 2, W / 2, -C / 2, C / 2, lambda X, Y: (X, Y, z + .012 + .010 * np.sin(X * 11) * np.sin(Y * 6)), None, lis, nx=70, ny=70)
def calice(P, x, y, z, R=.10, cor=OURO, dentro_="#6d1f24"):
    P.add(revol([(R * .8, 0), (R * .7, .03), (R * .2, .06), (R * .2, .12), (R * .8, .17), (R, .26), (R * .86, .26), (R * .7, .20), (.001, .19)], 22), cor, "ouro", T(x, y, z)); P.add(cil(R * .80, .01, 18, .002), dentro_, "agua", T(x, y, z + .225))
