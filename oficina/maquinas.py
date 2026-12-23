# Máquinas, lajes, veículos e luzes: compartilhado por cyberpunk e moderno.
from objetos import *

CIANO = "#4fe8ee"; MAGENTA = "#f04fb4"; AMBAR = "#ffb03e"; ACIDO = "#a6f04a"; VERM = "#ff5140"; BRANCO = "#e9f4ff"; ROXO = "#9a6cff"
ACO = ["#5a6472", "#4d5664", "#66707e"]; ESC = ["#39414f", "#323947", "#424b5a"]

def cx(P, x, y, z, L, W, H, cor, acab="chapa", ch=.03, a=0, **k):
    P.add(caixa(L, W, H, ch), cor, acab, T(x, y, z) @ Rz(a), **k)

def ventoinha(P, x, y, z, R, cor="#2b313c", aro="#77818e", pas=5, luz=None):
    """Ventilador embutido: poço escuro, pás e grade."""
    P.add(revol([(R * 1.02, 0), (R * 1.12, .03), (R * 1.02, .05), (R * .95, .02)], 30, tampa=False), aro, "metal", T(x, y, z)); P.add(cil(R, .012, 26, .002), luz or "#12151b", "luz" if luz else "liso", T(x, y, z), brilho=.7 if luz else 0, var=0)
    a0 = P.r.random() * TAU
    for i in range(pas):
        a = a0 + i / pas * TAU; q = extr([(R * .15, -R * .10), (R * .92, -R * .30), (R * .94, R * .12), (R * .2, R * .14)], 0, .02, .004); P.add(q, aro, "metal", T(x, y, z + .02) @ Rz(a) @ Rx(.35), var=.03)
    P.add(cil(R * .22, .05, 14, .01), aro, "metal", T(x, y, z + .02))
    for q in (.45, .74): P.add(tubo(np.array([(x + math.cos(t) * R * q, y + math.sin(t) * R * q, z + .065) for t in np.linspace(0, TAU, 25)]), .011, 5), cor, "metal")
    for i in range(3): a = i / 3 * math.pi; P.add(tubo([(x - math.cos(a) * R, y - math.sin(a) * R, z + .06), (x + math.cos(a) * R, y + math.sin(a) * R, z + .06)], .013, 5), cor, "metal")

def ar(P, x, y, z, L, W, H, fans=1, cor=ACO, a=0, acab="chapa", luz=None):
    """Condensadora com ventiladores, pés e frestas."""
    m = P.marca(); cx(P, 0, 0, .05, L, W, H - .05, cor, acab, .035); [cx(P, s * L * .36, 0, 0, .08, W * 1.04, .08, ESC, "chapa", .01) for s in (-1, 1)]
    if fans:
        n = fans; R = min(L / n, W) * .38
        for i in range(n): ventoinha(P, (i - (n - 1) / 2) * L / n, 0, H - .005, R, luz=luz)
    else:
        for i in range(int(W / .11)): cx(P, 0, -W / 2 + .09 + i * .11, H - .01, L * .8, .05, .03, cor, acab, .01)
    P.move(T(x, y, z) @ Rz(a), m)

def duto(P, pts, w=.34, h=.26, cor=ACO, acab="chapa", passo=.55):
    """Duto retangular com flanges; pts em (x, y, z do fundo)."""
    pts = [np.asarray(p, float) for p in pts]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        d = uni(b - a); a2 = a - d * w / 2 * (k > 0) if k else a; b2 = b + d * w / 2 if k < len(pts) - 2 else b; L = np.linalg.norm(b2 - a2); an = math.atan2(d[1], d[0]); c = (a2 + b2) / 2
        P.add(caixa(L, w, h, .035), cor, acab, T(*c) @ Rz(an), .04); n = max(1, int(L / passo))
        for i in range(n + 1): p = a2 + (b2 - a2) * (i + .0) / n; P.add(caixa(.05, w + .06, h + .035, .012), cor, acab, T(*p) @ Rz(an), .08)

def cano(P, pts, r=.05, cor="#7a6a58", acab="ferro", juntas=True, suave=False):
    c = linha(*pts, n=10) if suave else np.array(pts, float)
    if suave: P.add(tubo(c, r, 10), cor, acab)
    else:
        for a, b in zip(c[:-1], c[1:]): P.add(tubo([a, b], r, 10), cor, acab)
        for p in c[1:-1]: P.add(bola(r * 1.25, sub=2).t(T(*p)), cor, acab)
    if juntas and not suave:
        for a, b in zip(c[:-1], c[1:]):
            L = np.linalg.norm(b - a); d = (b - a) / L
            for t in np.arange(.35, L, .8): p = a + d * t; P.add(tubo([p - d * .035, p + d * .035], r * 1.3, 10), cor, acab)

def cabos(P, pts, n=3, r=.018, cores=("#1c1f27", "#2a2430", "#3a2a26"), solto=.10):
    for i in range(n): q = np.array(pts, float); q[1:-1, :2] += P.r.normal(0, solto, (len(q) - 2, 2)); q[[0, -1], :2] += P.r.normal(0, .03, (2, 2)); P.add(tubo(linha(*q, n=8), r, 6), list(cores), "liso")

def neon(P, pts, r=.028, cor=CIANO, fecha=False, suave=False, base_=True, brilho=1.0):
    """Tubo de neon com calha escura por baixo."""
    p = np.array(pts, float)
    if fecha: p = np.concatenate([p, p[:1]])
    if suave: p = linha(*p, n=8)
    for a, b in (zip(p[:-1], p[1:]) if not suave else [(None, None)]):
        c = p if suave else [a, b]; P.add(tubo(c, r, 8), cor, "luz", brilho=brilho, var=.02)
        if base_: P.add(tubo(np.asarray(c) - [0, 0, r * 1.3], r * 1.9, 6), "#1b1f28", "liso")
    if not suave: P.inst(bola(r * 1.02, sub=1), [T(*q) for q in p], cor, "luz", brilho=brilho, var=0)

GLIFOS = [  # traços inventados numa grade 0..4, sem significado
    [((0, 4), (4, 4)), ((2, 4), (2, 0)), ((0, 2), (4, 2)), ((0, 0), (4, 0))], [((0, 4), (0, 0)), ((0, 4), (4, 4)), ((4, 4), (4, 0)), ((1.4, 2.6), (2.7, 2.6)), ((1.4, 1.2), (2.7, 1.2))],
    [((2, 4), (0, 1.6)), ((2, 4), (4, 1.6)), ((1, 1.8), (3, 1.8)), ((2, 1.8), (2, 0)), ((.4, 0), (3.6, 0))], [((0, 3.4), (4, 3.4)), ((1.2, 4), (1.2, 2.4)), ((2.8, 4), (2.8, 2.4)), ((3.4, 2.2), (.4, 0)), ((.6, 2), (3.6, 0))],
    [((0, 4), (4, 4)), ((4, 4), (1, 0)), ((0, 2.2), (2.4, 2.2)), ((2.2, .6), (4, 0))], [((.6, 4), (.6, 0)), ((.6, 2), (4, 2)), ((2.6, 4), (2.6, 0)), ((2.6, 0), (4, 0))]]
def glifos(P, x, y, z, w, h, n, cor, a=0, vert=False, r=None, brilho=1.0, sem=0):
    """Letreiro de n sinais inventados, em tubo aceso, deitado virado para o céu."""
    m = P.marca(); q = (h if vert else w) / n; s = min(q * .78, (w if vert else h) * .86) / 4; r = r or s * .36
    for i in range(n):
        ox, oy = (0, h / 2 - (i + .5) * q) if vert else (-w / 2 + (i + .5) * q, 0)
        for (x1, y1), (x2, y2) in GLIFOS[(i * 5 + sem) % 6]: P.add(tubo([(ox + (x1 - 2) * s, oy + (y1 - 2) * s, 0), (ox + (x2 - 2) * s, oy + (y2 - 2) * s, 0)], r, 7), cor, "luz", brilho=brilho, var=0)
    P.move(T(x, y, z) @ Rz(a), m)

def placa(P, x, y, z, w, h, n, cor, a=0, inc=.0, vert=False, fundo="#1d1a2b", moldura=None, sem=0):
    """Painel com letreiro aceso; inc inclina para o céu a partir da borda de cima."""
    m = P.marca(); cx(P, 0, 0, -.10, w, h, .10, fundo, "chapa", .02); glifos(P, 0, 0, .025, w * .9, h * .86, n, cor, vert=vert, sem=sem)
    q = [(-w / 2 + .03, -h / 2 + .03, .02), (w / 2 - .03, -h / 2 + .03, .02), (w / 2 - .03, h / 2 - .03, .02), (-w / 2 + .03, h / 2 - .03, .02)]; neon(P, q, .017, moldura or cor, True, base_=False)
    P.move(T(x, y, z) @ Rz(a) @ Rx(inc), m)

def parabolica(P, x, y, z, R, cor=("#8b95a2", "#7c8694"), a=0, inc=.6, acab="chapa"):
    m = P.marca(); q = np.linspace(.02, 1, 9); P.add(revol([(R * t, R * .32 * t * t) for t in q] + [(R * 1.02, R * .33), (R * .98, R * .30 - .02)], 30, tampa=False), list(cor), acab)
    for i in range(3): b = i / 3 * TAU; P.add(tubo([(math.cos(b) * R * .9, math.sin(b) * R * .9, R * .27), (0, 0, R * .62)], .014, 5), "#3a4250", "metal")
    P.add(cil(.05, .09, 10), "#c2683a", "chapa", T(0, 0, R * .56)); P.move(T(0, 0, .35) @ Rx(inc) @ T(0, 0, 0), m); P.add(cil(.07, .38, 10), ESC, "chapa"); cx(P, 0, 0, 0, .34, .34, .08, ESC); P.move(T(x, y, z) @ Rz(a), m)

def mastro(P, x, y, z, h, R=.22, cor="#7c8592", luz=VERM):
    """Torre de treliça afinando para o céu."""
    m = P.marca()
    for i in range(3): a = i / 3 * TAU + .5; P.add(tubo([(math.cos(a) * R, math.sin(a) * R, 0), (0, 0, h)], .022, 6), cor, "chapa")
    for k in range(5): t = k / 5; q = [(math.cos(i / 3 * TAU + .5) * R * (1 - t), math.sin(i / 3 * TAU + .5) * R * (1 - t), h * t) for i in range(4)]; [P.add(tubo([q[i], q[i + 1]], .014, 5), cor, "chapa") for i in range(3)]
    for s, z2 in ((1, .8), (-1, .62)): P.add(tubo([(-.22 * s, .05, h * z2), (.22 * s, -.05, h * z2)], .016, 5), cor, "chapa"); [P.add(tubo([(.22 * t * s - .02, -.05 * t - .07, h * z2), (.22 * t * s + .02, -.05 * t + .07, h * z2)], .012, 5), cor, "chapa") for t in (-1, -.4, .4, 1)]
    P.add(bola(.055).t(T(0, 0, h + .02)), luz, "luz", brilho=1.); P.move(T(x, y, z), m)

def tanque(P, x, y, z, R, h, cor, acab="chapa", tampa=True, faixa=None):
    P.add(revol([(R, 0), (R, h * .86), (R * .92, h * .94), (R * .55, h * .99), (.01, h)], 34), cor, acab, T(x, y, z)); [P.add(revol([(R * .995, h * t), (R * 1.03, h * t + .02), (R * .995, h * t + .04)], 34, tampa=False), cor, acab, T(x, y, z)) for t in (.3, .8)]
    for i in range(8): a = i / 8 * TAU; P.add(varre([(math.cos(a) * R * .93, math.sin(a) * R * .93, h * .935), (math.cos(a) * R * .55, math.sin(a) * R * .55, h * .99), (math.cos(a) * R * .16, math.sin(a) * R * .16, h)], ret(.035, .02, .005)), cor, acab, T(x, y, z))
    if tampa: P.add(cil(R * .22, .07, 18), cor, acab, T(x + R * .42, y - R * .30, z + h * .96)); P.add(cil(R * .14, .06, 14), ESC, "metal", T(x, y, z + h))
    if faixa: P.add(revol([(R * .70, h * .972), (R * .82, h * .957)], 40, tampa=False).t(T(x, y, z + .012)), faixa, "pintura")

def solar(P, x, y, z, w, h, nx=3, ny=2, a=0, inc=.25, cor="#22345c", quadro="#8d96a3"):
    m = P.marca(); cx(P, 0, 0, 0, w, h, .05, quadro, "chapa", .012); cw, chh = w / nx, h / ny
    for i in range(nx):
        for j in range(ny): cx(P, -w / 2 + (i + .5) * cw, -h / 2 + (j + .5) * chh, .035, cw * .90, chh * .92, .025, [cor], "vidro", .008, var=.12, reflexo=.45)
    for i in range(1, nx * 2): P.add(caixa(.010, h * .95, .008, .002), "#5c78a8", "metal", T(-w / 2 + i * cw / 2, 0, .058)) if i % 2 else None
    for j in range(1, ny * 3): P.add(caixa(w * .95, .008, .008, .002), "#48639a", "metal", T(0, -h / 2 + j * h / ny / 3, .058)) if j % 3 else None
    P.move(T(x, y, z + math.sin(inc) * h / 2 + .03) @ Rz(a) @ Rx(inc), m)

def claraboia(P, x, y, z, w, h, cor=None, a=0, nx=3, brilho=.75, quadro=ESC):
    m = P.marca(); cx(P, 0, 0, 0, w, h, .14, quadro, "chapa", .02)
    for s in (-1, 1):
        q = grade(-w / 2 + .06, w / 2 - .06, 0, h / 2 - .05, 8, 5, lambda X, Y: (X, s * Y, .30 - Y / (h / 2) * .16)); P.add(q, cor or "#8fb7c4", "luz" if cor else "vidro", brilho=brilho if cor else 0, reflexo=1.)
    for i in range(nx + 1): X = -w / 2 + .06 + i * (w - .12) / nx; P.add(varre([(X, -h / 2 + .04, .145), (X, 0, .32), (X, h / 2 - .04, .145)], ret(.05, .04, .01)), quadro, "chapa")
    viga(P, (-w / 2, 0, .33), (w / 2, 0, .33), .06, .05, quadro, "chapa", 0); P.move(T(x, y, z) @ Rz(a), m)

def casinha(P, x, y, z, w=1.0, l=1.2, h=.55, cor=ESC, luz=AMBAR, a=0, acab="chapa"):
    """Caixa da escada na laje, com luz na porta."""
    m = P.marca(); cx(P, 0, 0, 0, w, l, h, cor, acab, .03); cx(P, 0, .02, h - .01, w + .14, l + .14, .07, cor, acab, .025)
    for i in range(5): cx(P, -w / 2 + (i + .5) * w / 5, .02, h + .05, .035, l + .08, .025, cor, acab, .008)
    if luz: cx(P, 0, -l / 2 - .04, 0, .5, .05, .42, "#15181f", "liso", .01); cx(P, 0, -l / 2 - .13, h - .10, .56, .16, .05, luz, "luz", .015, brilho=1.); cx(P, 0, -l / 2 - .22, .0, .6, .32, .02, luz, "luz", .005, brilho=.35)
    P.move(T(x, y, z) @ Rz(a), m)

def chapa_ondulada(P, x0, x1, y0, y1, z0, z1, cor, eixo="y", passo=.14, amp=.028, acab="chapa", a=0, c=None):
    """Telha metálica ondulada, caindo de z1 (y1) para z0 (y0)."""
    nx = max(8, int((x1 - x0) / passo * 6)); f = lambda X, Y: z0 + (z1 - z0) * (Y - y0) / (y1 - y0) + amp * np.sin(X / passo * TAU)
    m = grade(x0, x1, y0, y1, nx, 12, f); cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2; P.add(m, cor, acab, T(cxm, cym, 0) @ Rz(a) @ T(-cxm, -cym, 0)); e = m.v.copy(); return m

def poca(P, x, y, z, R, cor="#1b2434", ry=None):
    P.add(extr(disco(R, 40, .55, P.r.integers(999), ry), z - .02, z + .006, .004), cor, "agua")

def laje(P, W, H, alt, cor=ESC, borda=ACO, par=.22, h=.16, cel=1.15, pol=None, acab="laje", x=0, y=0, z0=0, junta="#20252f"):
    """Volume de prédio com laje em placas, platibanda e rufos. Devolve a cota da laje."""
    m = P.marca(); P.add(cubo(-W / 2 + .02, W / 2 - .02, -H / 2 + .02, H / 2 - .02, z0, alt - .03), junta, "laje", var=0); r = P.r
    nx, ny = max(1, round((W - 2 * par) / cel)), max(1, round((H - 2 * par) / cel)); a, b = (W - 2 * par) / nx, (H - 2 * par) / ny
    for i in range(nx):
        for j in range(ny): P.add(caixa(a * .982, b * .982, .06, .012), cor, acab, T(-W / 2 + par + (i + .5) * a, -H / 2 + par + (j + .5) * b, alt - .06 + r.uniform(-.006, .006)), .09)
    for s in (-1, 1):
        for (L, M) in ((W, T(0, s * (H - par) / 2, alt - .2)), (H - 2 * par, T(s * (W - par) / 2, 0, alt - .2) @ Rz(math.pi / 2))):
            n = max(1, round(L / 1.5)); [P.add(caixa(L / n * .992, par, h + .2, .035), borda, acab if borda is not ACO else "chapa", M @ T(-L / 2 + (i + .5) * L / n, 0, 0), .07) for i in range(n)]
    P.move(T(x, y, 0), m); return alt

def varal(P, a, b, z, n=6, cores=("#b04a5a", "#c9c2b0", "#3f7f90", "#c98f3a", "#6a5a90"), tam=(.26, .34)):
    a = np.array([*a, z]); b = np.array([*b, z]); d = uni(b - a); l = np.array([-d[1], d[0], 0]); P.add(tubo(linha(a, (a + b) / 2 - [0, 0, .08], b, n=8), .012, 5), "#20242c", "liso"); [P.add(cil(.03, z, 6), ESC, "metal", T(p[0], p[1], 0)) for p in (a, b)]
    for i in range(n):
        p = a + (b - a) * (i + .7) / (n + .4) - [0, 0, .06]; w, h = P.r.uniform(*tam), P.r.uniform(.26, .40); s = P.r.choice([-1, 1]); f = P.r.random() * 6
        P.add(grade(-w / 2, w / 2, 0, h, 9, 10, lambda X, Y: (X * (1 - .1 * Y), Y * .75, .0 - .5 * Y + .03 * np.sin(X * 14 + f + Y * 3))), list(cores), "tecido", base(p, d, l * s, (0, 0, 1)))

def lona(P, x0, x1, y0, y1, z, cor, a=0, barriga=.12, listra=None, acab="tecido", cai=.18):
    """Lona esticada em cantos, com barriga e vincos."""
    m = P.marca(); w, h = x1 - x0, y1 - y0; s = P.r.integers(999)
    f = lambda X, Y: (X * (1 - .06 * (1 - (2 * Y / h) ** 2)), Y * (1 - .06 * (1 - (2 * X / w) ** 2)), cai * (Y / h) - barriga * (1 - (2 * X / w) ** 2) * (1 - (2 * Y / h) ** 2) + .03 * np.sin(X * 5 + Y * 7 + s) * (1 - (2 * X / w) ** 4))
    lis = None
    if listra: A, B = hexa(cor), hexa(listra); lis = lambda x, y: np.where((np.floor(x / w * 9 + 50).astype(int) % 2 == 0)[:, None], A, B)
    pano(P, -w / 2, w / 2, -h / 2, h / 2, f, cor, lis, 44, 34, acab)
    for sx in (-1, 1):
        for sy in (-1, 1): P.add(tubo([(sx * w / 2 * .99, sy * h / 2 * .99, cai * sy / 2), (sx * (w / 2 + .10), sy * (h / 2 + .10), cai * sy / 2 - .06)], .014, 5), "#1d2028", "liso")
    P.move(T((x0 + x1) / 2, (y0 + y1) / 2, z) @ Rz(a), m)

def grade_piso(P, x0, x1, y0, y1, z, cor=ESC, passo=.12):
    for y in np.arange(y0 + passo / 2, y1, passo): P.add(caixa(x1 - x0, .035, .04, .008), cor, "chapa", T((x0 + x1) / 2, y, z))
    for x in np.linspace(x0, x1, max(2, int((x1 - x0) / .5) + 1)): P.add(caixa(y1 - y0, .05, .045, .01), cor, "chapa", T(x, (y0 + y1) / 2, z) @ Rz(math.pi / 2))

# ================================================================ veículos
def carro(P, W=1.5, L=3.0, cor="#b03a34", perfil=None, vidro="#1c2733", acab="lataria", canto=3.2, canto_t=None, cab=(.32, .44, .74, .88), hc=.34, hb=.46, hcapo=.44, htras=.46, wcab=.80, farol="#fff0c8", lanterna_="#ff3a2a", teto=None, pinta=None, aceso=True, nervura=True, cunha=.0, bico=.0, para="#2a2d33", portas=2, roda="#1b1c20", cacamba=None, sulco="#000000"):
    """Carro visto de cima, frente para baixo. cab = início do para-brisa, início do teto, fim do teto, fim do vidro (fração da frente para trás)."""
    nx, ny = int(W * 62) | 1, int(L * 62); u = np.linspace(-1, 1, nx); t = np.linspace(0, 1, ny); ct = canto_t or canto; b0, b1, b2, b3 = cab
    # contorno: elipse superposta em cada ponta
    e = .17; fr = np.clip((e - t) / e, 0, 1); tr = np.clip((t - 1 + e * .8) / (e * .8), 0, 1)
    w = W / 2 * (1 - (1 - (1 - fr ** canto) ** (1 / canto)) * .72) * (1 - (1 - (1 - tr ** ct) ** (1 / ct)) * .62) * (1 - cunha * (1 - t) ** 1.5); w = w * (1 + .025 * np.exp(-((t - .19) / .07) ** 2) + .03 * np.exp(-((t - .80) / .08) ** 2) - .015)
    U, TT = np.meshgrid(u, t); Wd = w[:, None]; X = U * Wd; Y = -L / 2 + TT * L - bico * (1 - np.abs(U) ** 2) * np.clip(1 - TT * 4, 0, 1)
    S = lambda a, b, x: np.clip((x - a) / (b - a + 1e-9), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a + 1e-9), 0, 1))
    corpo = np.interp(TT, [0, .02, .06, b0, b3, .96, .99, 1], [hcapo * .45, hcapo * .72, hcapo * .90, hb, max(hb, htras), htras, htras * .85, htras * .5])
    wc = wcab * W / 2 * (1 - .10 * S(b2 - .1, b3, TT)); alt_ = S(b0, b1, TT) * (1 - S(b2, b3, TT)); lado = S(0, 1, (wc + .055 - np.abs(X)) / .15)
    q = np.abs(U); z = corpo * (1 - .16 * q ** 6) * np.where(q > .985, .55, 1); z = z + hc * alt_ * lado + .018 * (1 - (2 * X / W) ** 2) * alt_
    if nervura: z = z + .022 * np.exp(-((np.abs(X) - W * .20) / .035) ** 2) * (TT < b0) * np.clip(TT * 12, 0, 1)
    if cacamba: z = np.where((TT > cacamba) & (TT < .955) & (np.abs(X) < W * .39), .24 + .012 * np.sin(X * 60), z)
    C = np.tile(hexa(cor), (ny, nx, 1)); br = np.zeros((ny, nx)); rf = np.full((ny, nx), .65)
    if teto is not None: C[(alt_ > .93) & (lado > .93)] = hexa(teto)
    if cacamba: C[(TT > cacamba) & (TT < .955) & (np.abs(X) < W * .39)] = hexa("#3b3d42")
    def p(m, c, b=0, r=None):
        C[m] = hexa(c); br[m] = b
        if r is not None: rf[m] = r
    ax = np.abs(X)
    parab = (TT > b0 + .008) & (TT < b1 - .004) & (ax < wc - .035 - .02 * (b1 - TT) / (b1 - b0)); tras = (TT > b2 + .006) & (TT < b3 - .010) & (ax < wc - .06); lat = (lado > .10) & (lado < .80) & (TT > b0 + (b1 - b0) * .55) & (TT < b2 + (b3 - b2) * .5)
    for m in (parab, tras, lat): p(m, vidro, 0, 1.)
    for k in np.linspace(b1, b2, portas + 1)[1:-1] if portas > 1 else []: p(lat & (np.abs(TT - k) < .012), cor)
    ln = .011 / L * 2; esc = hexa(cor) * .52
    for k in [b0 + .01] + list(np.linspace(b1 - .02, b2, portas + 1)[1:]): p((np.abs(TT - k) < ln) & (lado < .05), esc)
    if not cacamba: p((np.abs(TT - (b3 + .012)) < ln) & (ax < W * .40), esc); p((np.abs(ax - W * .40) < .010) & (TT > b3 + .01), esc)
    p((np.abs(ax - W * .395 - .02 * (TT / b0)) < .010) & (TT < b0) & (TT > .06), esc); p((np.abs(TT - .062) < ln) & (ax < W * .40), esc)
    if pinta: pinta(X, Y, TT, U, p, alt_, lado)
    p((TT < .020) & (q < .93), para, 0, .3); p((TT > .985) & (q < .95), para, 0, .3)
    p((TT > .022 + .035 * q ** 3) & (TT < .064 + .055 * q ** 3) & (q > .56) & (q < .95), farol, .85 if aceso else 0, 1.); p((TT > .950) & (TT < .984) & (q > .60) & (q < .96), lanterna_, .75 if aceso else .0, .8)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); v = np.stack([X, Y, z], -1).reshape(-1, 3)
    P.add(Malha(v, [np.stack([i, i + 1, i + nx + 1, i + nx], -1)]), C.reshape(-1, 3), acab, brilho=br.ravel(), reflexo=rf.ravel())
    if br.max() > 0: P.luz = True
    for s in (-1, 1):                               # retrovisores e rodas
        ty = -L / 2 + (b0 + .06) * L; P.add(bloco(.15, .09, .08, 3, .05, .5).t(T(s * (W / 2 + .035), ty, hb + .02) @ Rz(-s * .25)), para if teto is None else cor, acab)
        for k in (.19, .80): P.add(revol([(.22, -.07), (.24, -.05), (.24, .05), (.22, .07)], 18), roda, "liso", T(s * (W / 2 - .075), -L / 2 + k * L, .22) @ Ry(math.pi / 2))
    for s in (-1, 1): P.add(tubo([(s * W * .24, -L / 2 + (b0 + .004) * L, hb + .015), (s * W * .02, -L / 2 + (b0 + .030) * L, hb + hc * .24 + .015)], .010, 5), "#15171b", "liso")

def moto(P, cor="#c23a7a", luz=CIANO, farol="#fff0c8", acab="lataria"):
    for y, w in ((-.56, .13), (.52, .17)): P.add(revol([(.17, -w / 2), (.23, -w * .4), (.245, 0), (.23, w * .4), (.17, w / 2)], 24), "#17181c", "liso", T(0, y, .24) @ Ry(math.pi / 2)); P.add(tubo([(-w * .9, y, .26), (w * .9, y, .26)], .05, 8), "#8b929c", "metal")
    P.add(bloco(.26, .50, .24, 3, .04, .5).t(T(0, -.16, .38)), cor, acab); P.add(bloco(.20, .56, .10, 4, .04, .45).t(T(0, .26, .48)), "#25262c", "tecido"); P.add(bloco(.22, .22, .16, 5, .04, .5).t(T(0, .60, .46)), cor, acab); P.add(bloco(.24, .22, .18, 6, .04, .45).t(T(0, -.50, .46)), cor, acab)
    P.add(tubo(linha((-.33, -.26, .66), (-.20, -.38, .68), (0, -.42, .66), (.20, -.38, .68), (.33, -.26, .66), n=5), .024, 7), "#9aa2ad", "metal"); [P.add(tubo([(s * .34, -.25, .66), (s * .26, -.32, .67)], .036, 8), "#17181c", "liso") for s in (-1, 1)]; P.add(cil(.05, .03, 12), luz, "luz", T(0, -.33, .66), brilho=.8)
    P.add(bola(.085, .05, .07).t(T(0, -.63, .52)), farol, "luz", brilho=.95); P.add(caixa(.13, .05, .06, .015), "#ff3a2a", "luz", T(0, .72, .52), brilho=.9)
    for s in (-1, 1): P.add(tubo([(s * .15, -.02, .26), (s * .17, .30, .24), (s * .16, .66, .30)], [.05, .045, .055], 9), "#a0a7b0", "metal"); luz and neon(P, [(s * .135, -.36, .52), (s * .11, .05, .58)], .014, luz, base_=False); P.add(cil(.05, .03, 8), "#8b929c", "metal", T(s * .19, .02, .30))

# ================================================================ comuns ao cyberpunk e ao moderno
def palmeira(P, R, H, tons, luz=None, n=11, tronco=("#5a5460",), acab_t="chapa"):
    r = P.r; P.add(tubo(linha((.05, -.05, 0), (.02, 0, H * .5), (0, 0, H * .9), n=6), np.linspace(.13, .08, 13), 12), list(tronco), acab_t)
    if luz: P.add(revol([(.30, 0), (.34, .04), (.34, .1), (.28, .12)], 24), ESC, "chapa"); P.add(revol([(.29, .10), (.32, .13), (.29, .16)], 24, tampa=False), luz, "luz", brilho=1.)
    for i in range(n):
        a = (i + r.uniform(-.2, .2)) / n * TAU + (i % 2) * .1; L = R * r.uniform(.85, 1.08) * (1 if i % 2 else .86); m = 13; s = np.linspace(.03, 1, m); q = r.uniform(.5, .8); tw = r.uniform(-.25, .25)
        e = np.stack([np.cos(a + tw * s) * s * L, np.sin(a + tw * s) * s * L, H * (.92 + .04 * (i % 2)) + .30 * s - q * s ** 2.2], -1); P.add(tubo(e, np.linspace(.024, .008, m), 5), luz if luz and i % 2 else hexa(tons[0]) * .8, "luz" if luz and i % 2 else "folha", brilho=.9 if luz and i % 2 else 0)
        tg = uni(np.gradient(e, axis=0)); ld = uni(np.cross([0, 0, 1], tg)); po, di, no, ll = [], [], [], []
        for lad in (-1, 1):
            for j in np.linspace(.12, 1, 17):
                k = min(m - 1, int(j * (m - 1))); po.append(np.array([np.interp(j, s, e[:, c]) for c in range(3)])); di.append(tg[k] * .75 + ld[k] * lad * (1.05 - .5 * j) + [0, 0, -.22]); no.append(uni([0, 0, 1.] + ld[k] * lad * .5)); ll.append(R * .40 * math.sin(.35 + j * 2.35) * r.uniform(.85, 1.1))
        ll = np.array(ll); poe_folhas(P, np.array(po), np.array(di), np.array(no), ll, ll * .23 + .018, P.cores(list(tons), len(ll), .14) * np.tile(np.linspace(.82, 1.12, 17), 2)[:, None], "fina", .4)
    [P.add(bola(.07, sub=2).t(T(math.cos(b) * .10, math.sin(b) * .10, H * .93)), tons[1], "folha") for b in (0, 2.1, 4.2)]

def sofa(P, L, W, cor, almof, n=2, acab="tecido", luz=None, pes=None):
    """Sofá com encosto na frente (para baixo)."""
    P.add(bloco(L, W, .28, 2, .015, .16), cor, acab); w = (L - .40) / n
    for i in range(n): P.add(bloco(w * .97, W - .30, .17, 3 + i, .03, .30).t(T(-L / 2 + .20 + (i + .5) * w, .10, .24)), cor, acab, var=.04); P.add(bloco(w * .95, .26, .34, 8 + i, .05, .34).t(T(-L / 2 + .20 + (i + .5) * w, -W / 2 + .20, .30) @ Rx(.12)), cor, acab, var=.05)
    for s in (-1, 1): P.add(bloco(.22, W * .98, .50, 5 + s, .02, .26).t(T(s * (L / 2 - .11), 0, 0)), cor, acab)
    P.add(bloco(L * .99, .17, .64, 9, .015, .2).t(T(0, -W / 2 + .085, 0)), cor, acab)
    for x, y, a, c in almof: P.add(bloco(.34, .30, .13, int(x * 50) % 99, .06, .42).t(T(x, y, .40) @ Rz(a) @ Rx(-.4)), c, acab)
    if luz: neon(P, [(-L / 2 + .05, -W / 2 + .02, .06), (L / 2 - .05, -W / 2 + .02, .06)], .02, luz)

def vaso_planta(P, R, tons, vaso, acab, luz=None, n=16, H=.75):
    r = P.r; P.add(revol([(R * .38, 0), (R * .50, .28), (R * .54, .32), (R * .46, .33), (R * .44, .27), (.001, .27)], 26), vaso, acab); P.add(cil(R * .44, .02, 20, .004), "#3a2c24", "terra", T(0, 0, .26)); luz and P.add(revol([(R * .50, .30), (R * .53, .33), (R * .50, .35)], 26, tampa=False), luz, "luz", brilho=1.); m = malha_folha("larga")
    for i in range(n):
        a = i * 2.39996 + r.normal(0, .2); t = i / n; L = R * (1.0 - .55 * t) * r.uniform(.8, 1.05); e = linha((0, 0, .28), (math.cos(a) * L * .25, math.sin(a) * L * .25, .30 + H * .35 * (.5 + t)), (math.cos(a) * L * .45, math.sin(a) * L * .45, .36 + H * .4 * (.4 + t)), n=4); P.add(tubo(e, .012, 5), tons[-1], "folha"); d = np.array([math.cos(a), math.sin(a), -.25 + .5 * t]); q = L * .66
        poe_folhas(P, e[-1:], d[None], np.array([[0, 0, 1.]]), np.array([q]), np.array([q * .62]), P.cores(tons, 1, .12) * (.82 + .38 * t), "larga", .25)
