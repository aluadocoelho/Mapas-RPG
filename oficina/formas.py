# Geradores de formas compartilhados pelos quatro cenários.
from base import *
from base import _aneis

# ================================================================ folhagem
def malha_folha(tipo="oval"):
    """Folha de comprimento 1 no eixo x, dobrada na nervura."""
    if tipo == "oval": q = [(0, .05), (.22, .36), (.55, .46), (.84, .26), (1, .02)]
    elif tipo == "larga": q = [(0, .08), (.2, .5), (.5, .62), (.8, .42), (1, .03)]
    elif tipo == "lobada": q = [(0, .06), (.18, .30), (.30, .20), (.46, .50), (.60, .30), (.78, .42), (1, .05)]
    elif tipo == "fina": q = [(0, .05), (.3, .16), (.65, .15), (1, .01)]
    elif tipo == "ponta": q = [(0, .10), (.35, .34), (.7, .20), (1, .01)]
    n = len(q); v = []
    for i, (x, w) in enumerate(q):
        z = -.22 * x * x
        v += [(x, -w, z - w * .30), (x, 0, z), (x, w, z - w * .30)]
    f = []
    for i in range(n - 1):
        a = i * 3; f += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    return Malha(v, [np.array(f)])

def tinta_folha(m):
    x = m.v[:, 0]; y = np.abs(m.v[:, 1])
    return .92 + .14 * x - .10 * (y > .1)

def poe_folhas(P, pos, dirs, nor, comp, larg, cor, tipo="oval", peso=.55, nrm=None, acab="folha", rola=None):
    """Folhas em pos apontando para dirs, com a face virada para nor."""
    dirs = uni(dirs); lado = uni(np.cross(nor, dirs)); up = np.cross(dirs, lado)
    if rola is not None:
        c, s = np.cos(rola)[:, None], np.sin(rola)[:, None]; lado, up = lado * c + up * s, up * c - lado * s
    M = np.zeros((len(pos), 4, 4)); M[:, 3, 3] = 1
    M[:, :3, 0] = dirs * np.reshape(comp, (-1, 1)); M[:, :3, 1] = lado * np.reshape(larg, (-1, 1)); M[:, :3, 2] = up * np.reshape(comp, (-1, 1)); M[:, :3, 3] = pos
    m = malha_folha(tipo)
    P.inst(m, M, cor, acab, var=0, nrm=nor if nrm is None else nrm, peso=peso, tinta=tinta_folha(m))

def tufo(P, c, rt, tom, folha=(.17, .115), tipo="oval", dens=150, achata=.75, peso=.55, abre=-.12, falha=.0, solto=.0, miolo=True, brilho=0):
    """Um tufo redondo de folhas em escama, com miolo escuro."""
    r = P.r; tom = hexa(tom); n = max(12, int(dens * rt * rt * 4))
    ct = 1 - (np.arange(n) + .5) / n * (1 - abre); ct = np.clip(ct + r.normal(0, .03, n), -1, 1)
    fi = np.arange(n) * 2.39996 + r.normal(0, .25, n); st = np.sqrt(1 - ct ** 2)
    d = np.stack([st * np.cos(fi), st * np.sin(fi), ct], -1)
    sd = r.integers(0, 9999)
    g = 1 + .34 * ruido(d * 1.9 + sd * .37, sd) + r.normal(0, .05, n)
    fic = r.random(n) > falha
    if falha: fic &= ruido(d * 2.4 + sd * .11, sd + 5) > -.75 + falha
    p = np.asarray(c) + d * (rt * g)[:, None] * [1, 1, achata]
    et = np.stack([ct * np.cos(fi), ct * np.sin(fi), -st], -1); ef = np.stack([-np.sin(fi), np.cos(fi), 0 * fi], -1)
    a = r.normal(0, .55, n)[:, None]; pi = r.uniform(-.05, .5 + solto, n)[:, None]
    di = (et * np.cos(a) + ef * np.sin(a)) * np.cos(pi) + d * np.sin(pi)
    t = np.interp(ct, [abre, .2, .6, 1], [.46, .76, 1.0, 1.16]) * r.uniform(.90, 1.10, n) * (1 + .16 * (g - 1) / .3)
    cor = tom[None] * t[:, None]
    q = np.clip((t - 1) * 2, 0, .5)[:, None]; cor = cor * (1 - q * .5) + cor * [1.18, 1.10, .80] * q * .5
    l = folha[0] * r.uniform(.78, 1.2, n)
    poe_folhas(P, p[fic], di[fic], uni(d + r.normal(0, .15, (n, 3)))[fic], l[fic], (l * folha[1] / folha[0])[fic], np.clip(cor, 0, 1)[fic], tipo, peso, nrm=uni(d * [1, 1, 1.1])[fic])
    if miolo:
        P.add(bola(rt * .80, rt * .80, rt * .80 * achata, sd, .4, 2).t(T(*c)), tom * [.36, .42, .44], "folha", nrm=None)

def espalha(r, R, dmin, n=400, ry=None, furo=0):
    """Pontos espalhados num disco com distância mínima."""
    o = []; ry = ry or R
    for _ in range(n):
        a, q = r.random() * TAU, math.sqrt(r.uniform(furo, 1)); p = np.array([math.cos(a) * R * q, math.sin(a) * ry * q])
        if all(np.hypot(*(p - z)) > dmin for z in o): o.append(p)
    return np.array(o)

def galho(P, a, b, r0, r1, cor, acab="casca", torto=.12, n=7, lados=7, var=.05):
    """Galho torto de a até b; devolve o caminho."""
    a = np.asarray(a, float); b = np.asarray(b, float); t = np.linspace(0, 1, n)[:, None]
    L = np.linalg.norm(b - a); s = P.r.integers(0, 9999)
    d = np.stack([ruido(np.c_[t * 2.6 + s * .7 + k * 9, t * 0], s + k) for k in range(3)], -1) * [1, 1, .5]
    c = a * (1 - t) + b * t + d * L * torto * np.sin(np.linspace(0, 1, n) * np.pi * .8)[:, None] * 1.6
    P.add(tubo(c, np.linspace(r0, r1, n), lados), cor, acab, var=var); return c

def copa(P, R, H, tons, nt=.98, rt=(.40, .56), folha=(.18, .12), tipo="oval", dens=150, tronco="#5b4230", falha=.0, ry=None, peso=.70, solto=0, furo=0, zmin=.42, achata=.75, raiz=True):
    """Copa em tufos. nt = distância mínima entre tufos em fração do raio do tufo."""
    r = P.r; rm = sum(rt) / 2; Rc = R - rm * .92; ryc = (ry or R) - rm * .92
    pts = espalha(r, Rc, rm * nt, 300, ryc, furo)
    d = np.hypot(pts[:, 0] / Rc, pts[:, 1] / ryc)
    if raiz:
        P.add(revol([(R * .16, 0), (R * .10, .12), (R * .075, H * .5)], 9, .3, P.semente), tronco, "casca")
    o = np.argsort(-d)
    for i in o:
        rr = r.uniform(*rt) * (1.08 - .16 * d[i]); z = H * (zmin + (1 - zmin) * (1 - d[i] ** 1.7)) - rr * achata + r.uniform(-.10, .06) * H
        z = max(z, rr * .3)
        c = (pts[i, 0], pts[i, 1], z)
        galho(P, (pts[i, 0] * .08, pts[i, 1] * .08, H * .34), (c[0] * .96, c[1] * .96, z + rr * .1), .075 * R / 1.5, .035, tronco, n=6)
        tufo(P, c, rr, P.cores(tons, 1, .07)[0] * (1.06 - .14 * d[i]), folha, tipo, dens, achata, peso, falha=falha, solto=solto)

def conifera(P, R, H, tons, andares=6, tronco="#4e3a2c", ralo=0, neve=None):
    """Conífera vista de cima: andares de galhos em estrela com agulhas."""
    r = P.r; P.add(cil(.11, H * .7, 8), tronco, "casca")
    for k in range(andares):
        t = k / (andares - 1); Rk = R * (1 - t) ** .85 + .16; z = H * (.22 + .74 * t); n = int(round(15 - 6 * t)); fi0 = r.random() * TAU
        tom_k = P.cores(tons, 1, .05)[0] * (.86 + .40 * t)
        for i in range(n):
            if r.random() < ralo: continue
            fi = fi0 + (i + r.uniform(-.22, .22)) / n * TAU; L = Rk * r.uniform(.80, 1.08); q = r.uniform(.22, .40)
            m = 12 if L > .5 else 7; s = np.linspace(.02, 1, m)
            esp = np.stack([np.cos(fi) * s * L, np.sin(fi) * s * L, z + .10 * s * L - q * (s * L) ** 1.6 * .8], -1)
            esp[:, :2] += (np.array([-math.sin(fi), math.cos(fi)]) * (r.uniform(-.14, .14) * L * s ** 2)[:, None])
            P.add(tubo(esp, np.linspace(.035, .012, m), 5), tronco, "casca")
            tg = uni(np.gradient(esp, axis=0)); lado = uni(np.cross([0, 0, 1], tg))
            pos, di, nn, ll, cc = [], [], [], [], []
            for lad in (-1, 1, 0):
                for j in range(1, m):
                    for _ in range(3 if lad else 1):
                        ab = lad * r.uniform(.5, 1.0); f = tg[j] * math.cos(ab) + lado[j] * math.sin(ab) + [0, 0, r.uniform(-.15, .12)]
                        pos.append(esp[j] - tg[j] * r.uniform(0, L / m)); di.append(f); nn.append(uni([0, 0, 1.] + lado[j] * lad * .5 + r.normal(0, .12, 3)))
                        ll.append((.27 - .11 * s[j]) * r.uniform(.8, 1.2) * (.75 + .35 * R)); cc.append(tom_k * (.80 + .34 * s[j]) * r.uniform(.86, 1.14))
            ll = np.array(ll); poe_folhas(P, np.array(pos), np.array(di), np.array(nn), ll, ll * .46, np.clip(np.array(cc), 0, 1), "ponta", .55)
    tufo(P, (0, 0, H - .1), .14, P.cores(tons, 1)[0] * 1.2, (.13, .06), "ponta", 260, 1)

def seca(P, R, H, cor, n=6, esp=.10, nivel=3, torto=.15, acab="casca", cai=0, abre=.62):
    """Árvore sem folha: galhos que se abrem do tronco."""
    r = P.r
    pontas = []
    P.add(revol([(esp * 2.7, 0), (esp * 1.7, .1), (esp * 1.25, H * .30), (esp * .9, H * .42)], 10, .35, P.semente), cor, acab)
    for i in range(6):                             # raízes
        a = (i + r.uniform(-.3, .3)) / 6 * TAU; L = esp * r.uniform(4, 6.5)
        galho(P, (0, 0, .10), (math.cos(a) * L, math.sin(a) * L, -.02), esp * .75, esp * .15, cor, acab, .2)
    def cresce(p, ang, L, z1, r0, nv):
        q = np.array([p[0] + math.cos(ang) * L, p[1] + math.sin(ang) * L, z1])
        c = galho(P, p, q, r0, r0 * .5, cor, acab, torto, 13, 7)
        if nv == 0: pontas.append(c[-1]); return
        for _ in range(r.integers(2, 4)):
            j = r.integers(5, 13); s = r.choice([-1, 1]); cresce(c[j], ang + s * r.uniform(.30, .75), L * r.uniform(.42, abre), min(H, z1 + r.uniform(-.1 - cai, .25)), r0 * (.62 - .018 * j), nv - 1)
    a0 = r.random() * TAU
    for i in range(n):
        cresce(np.array([0, 0, H * .36]), a0 + (i + r.uniform(-.28, .28)) / n * TAU, R * r.uniform(.45, .66), H * r.uniform(.62, .95), esp * r.uniform(.7, 1), nivel - 1)
    return pontas

def capim(P, n, Rb, comp, tons, larg=.05, cai=.5, H=None, ry=None):
    """Touceira de lâminas longas que se curvam para fora."""
    r = P.r
    for i in range(n):
        a = r.random() * TAU; q = math.sqrt(r.random()) * Rb; o = np.array([math.cos(a) * q, math.sin(a) * q * (ry or Rb) / Rb, 0])
        b = a + r.normal(0, .7); L = comp * r.uniform(.6, 1.1); t = np.linspace(0, 1, 6)[:, None]
        h = (H or L) * r.uniform(.7, 1)
        c = o + np.array([math.cos(b), math.sin(b), 0]) * L * (t ** 1.6) * cai * 1.4 + np.array([0, 0, 1.]) * h * (t - cai * .62 * t ** 2.4)
        P.add(varre(c, np.array([(-.5, 0), (0, .16), (.5, 0), (0, .02)]), larg * np.array([.7, 1, .95, .75, .45, .06])), P.cores(tons, 1, .12)[0] * r.uniform(.85, 1.12), "folha", nrm=np.array([[0, 0, 1.]] * (6 * 4)), peso=.55, tinta=lambda v: .74 + .46 * np.clip(v[:, 2] / (h * .7 + 1e-6), 0, 1))

def musgo(P, pts, rr=.12, tons=("#6f7f3a", "#7f8d43", "#5c6d35"), n=1):
    """Almofadas de musgo baixinhas."""
    for p in pts:
        for _ in range(n):
            q = np.asarray(p) + np.r_[P.r.normal(0, rr * .7, 2), 0]; s = rr * P.r.uniform(.6, 1.2)
            P.add(bola(s, s * P.r.uniform(.7, 1.2), s * .42, P.r.integers(999), .5, 2, 2.4).t(T(*q)), list(tons), (("folha"), ("mancha", (6, .22))), var=.1)

# ================================================================ pedra e madeira
_blo = {}
def bloco(l, w, h, s=0, irr=.10, quad=.34):
    """Bloco de pedra arredondado e irregular; base em z=0."""
    m = esfera(3); v = np.sign(m.v) * np.abs(m.v) ** quad
    v /= np.abs(v).max(0)
    v = v * (1 + irr * ruido(m.v * 1.6 + s * 3.7, s)[:, None] + irr * .4 * ruido(m.v * 4 + s, s + 1)[:, None])
    v = v * [l / 2, w / 2, h / 2] + [0, 0, h / 2]
    return Malha(v, m.f, v.copy())

def anel_pedra(P, R, z, n, larg, h, cor, acab="pedra", irr=.12, vao=.92, ry=None, jit=.03, a0=0, a1=TAU):
    """Fiada de blocos em círculo."""
    for i in range(n):
        a = a0 + (i + .5 * (int(z * 97) % 2)) / n * (a1 - a0); l = abs(a1 - a0) * R / n * vao * P.r.uniform(.9, 1.06)
        x, y = math.cos(a) * R, math.sin(a) * (ry or R)
        P.add(bloco(l, larg * P.r.uniform(.9, 1.08), h, P.r.integers(9999), irr).t(T(x, y, z + P.r.uniform(-jit, jit)) @ Rz(a + math.pi / 2 + P.r.normal(0, .04))), cor, acab, var=.13)

def fiada(P, x0, x1, y, z, comp, larg, h, cor, acab="pedra", irr=.10, eixo="x", jit=.02):
    """Fiada reta de blocos."""
    x = x0
    while x < x1 - .05:
        l = min(comp * P.r.uniform(.7, 1.3), x1 - x)
        if x1 - x - l < comp * .35: l = x1 - x
        m = bloco(l * .96, larg * P.r.uniform(.94, 1.05), h * P.r.uniform(.94, 1.06), P.r.integers(9999), irr)
        c = T(x + l / 2, y + P.r.uniform(-jit, jit), z) if eixo == "x" else T(y + P.r.uniform(-jit, jit), x + l / 2, z) @ Rz(math.pi / 2)
        P.add(m.t(c @ Rz(P.r.normal(0, .015))), cor, acab, var=.12); x += l

def lajes(P, x0, x1, y0, y1, z, cel, h, cor, acab="pedra", irr=.06, vao=.96, forma=None):
    """Piso de lajes de pedra em fiadas desencontradas."""
    y = y0; k = 0
    while y < y1 - .04:
        a = min(cel * P.r.uniform(.8, 1.2), y1 - y)
        if y1 - y - a < cel * .4: a = y1 - y
        x = x0
        while x < x1 - .04:
            l = min(cel * P.r.uniform(.8, 1.7), x1 - x)
            if x1 - x - l < cel * .45: l = x1 - x
            if forma is None or forma(x + l / 2, y + a / 2):
                P.add(bloco(l * vao, a * vao, h, P.r.integers(9999), irr, .22).t(T(x + l / 2, y + a / 2, z + P.r.uniform(-.015, .015))), cor, acab, var=.12)
            x += l
        y += a; k += 1

def tabuas(P, x0, x1, y0, y1, z, larg, esp, cor, acab="madeira", eixo="x", onda=.02, falta=0, ponta=.05, vao=.94, var=.13, giro=.008):
    """Tábuas lado a lado. eixo = direção do comprimento."""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if eixo == "x" else (y0, y1, x0, x1)
    n = max(1, round((b1 - b0) / larg)); w = (b1 - b0) / n
    for i in range(n):
        if P.r.random() < falta: continue
        d0, d1 = P.r.uniform(-ponta, ponta * .3, 2); L = a1 - a0 + d0 + d1; c = (a0 + a1) / 2 + (d1 - d0) / 2; q = b0 + (i + .5) * w
        m = caixa(L, w * vao, esp * P.r.uniform(.85, 1.15), min(.025, w * .2), 7, onda, P.r.integers(9999))
        M = T(c, q, z) if eixo == "x" else T(q, c, z) @ Rz(math.pi / 2)
        P.add(m, cor, acab, M @ Rz(P.r.normal(0, giro)), var)

def viga(P, a, b, w, h, cor, acab="madeira", onda=.02, ch=.025, var=.08):
    """Viga reta de a até b, deitada, centrada no eixo."""
    a = np.asarray(a, float); b = np.asarray(b, float); L = np.linalg.norm(b - a); x = (b - a) / L
    up = np.array([0, 0, 1.]) if abs(x[2]) < .95 else np.array([0, 1., 0]); y = uni(np.cross(up, x)); zz = np.cross(x, y)
    return P.add(caixa(L, w, h, ch, 6, onda, P.r.integers(9999)).t(T(0, 0, -h / 2)), cor, acab, base((a + b) / 2, x, y, zz), var)

def pregos(P, pts, r=.022, cor="#4a4a4e", acab="ferro"):
    P.inst(bola(r, r, r * .7, 0, 0, 1), [T(*p) for p in pts], cor, acab)

# ================================================================ telhados
def malha_telha(tipo):
    """Telha com largura 1 (x de -.5 a .5) e comprimento 1 (y de 0, ponta de baixo, a 1)."""
    if tipo == "escama":
        a = np.linspace(-math.pi, 0, 9); p = np.stack([np.cos(a) * .47, .34 + np.sin(a) * .34], -1)
        m = extr(np.concatenate([p, [(.47, 1), (-.47, 1)]]), 0, .11, .05)
        m.v[:, 2] += .10 * (1 - (m.v[:, 0] / .5) ** 2)
    elif tipo == "chata":
        m = extr([(-.46, 0), (.46, 0), (.47, 1), (-.47, 1)], 0, .10, .04)
    elif tipo == "ardosia":
        m = extr([(-.46, .06), (-.30, 0), (.28, .02), (.46, .08), (.47, 1), (-.47, 1)], 0, .07, .03)
    elif tipo == "canal":                           # capa e canal
        x = np.linspace(-.5, .5, 9); a = .30 * np.sqrt(np.maximum(0, 1 - (x / .34) ** 2)) * (np.abs(x) < .34)
        l = []
        for y, dz in ((0, -.10), (0, 0), (.06, .03), (1, .0)): l.append(np.stack([x, np.full(9, y), a * (1 - .12 * y) + dz], -1))
        m = Malha(np.concatenate(l), [_aneis(4, 9, False)[:, ::-1]])
    return m

def forro(P, o, u, v, pol, z0, cor, acab, passo=.4):
    """Plano sob a cobertura, em malha fina o bastante para ceder junto."""
    pol = np.asarray(pol, float); b0, b1 = pol[:, 1].min(), pol[:, 1].max(); nv = max(2, int((b1 - b0) / passo) + 1); nu = max(2, int(np.ptp(pol[:, 0]) / passo) + 1); q = []
    for y in np.linspace(b0, b1, nv):
        xs = []
        for i in range(len(pol)):
            (x1, y1), (x2, y2) = pol[i], pol[(i + 1) % len(pol)]
            if min(y1, y2) - 1e-9 <= y <= max(y1, y2) + 1e-9: xs += [x1, x2] if abs(y2 - y1) < 1e-9 else [x1 + (x2 - x1) * (y - y1) / (y2 - y1)]
        q += [(x, y, z0) for x in np.linspace(min(xs), max(xs), nu)]
    i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]).ravel()
    P.add(Malha(q, [np.stack([i, i + 1, i + nu + 1, i + nu], -1)]).t(base(o, u, v, np.cross(u, v))), cor, acab)

def telhas(P, o, u, v, pol, tw=.34, tl=.36, tipo="escama", tons=("#a5573a",), acab="telha", falta=.02, jit=.05, sobe=.10, fundo="#4a3423", var=.12, claro=None):
    """Cobre um plano de telhado. o = canto do beiral, u ao longo do beiral, v subindo; pol em (u, v)."""
    o = np.asarray(o, float); u = uni(u); v = uni(v); n = np.cross(u, v); r = P.r
    pol = np.asarray(pol, float); m = malha_telha(tipo); a, b = pol.min(0), pol.max(0)
    forro(P, o, u, v, pol, -.02, fundo, "madeira")
    nl = max(1, round((b[1] - a[1]) / tl)); tl = (b[1] - a[1]) / nl; nc = max(1, round((b[0] - a[0]) / tw)); tw = (b[0] - a[0]) / nc
    M = []; C = []
    for j in range(nl):
        y = a[1] + j * tl; d = .5 if j % 2 and tipo != "canal" else 0
        for i in range(-1 if d else 0, nc):
            x = a[0] + (i + .5 + d) * tw
            if not dentro(np.array([[x, y + tl * .55]]), pol)[0]: continue
            x = min(max(x, a[0] + tw * .3), b[0] - tw * .3)
            if r.random() < falta: continue
            g = r.normal(0, jit * 1.2); q = r.uniform(.94, 1.03); s = sobe + r.uniform(0, .05)
            c, e = math.cos(g), math.sin(g)
            ux = u * c + v * e; vy = v * c - u * e; vy = uni(vy - n * s); nn = np.cross(ux, vy)
            p = o + u * (x + r.normal(0, jit * .25) * tw) + v * (y - tl * .10 + r.normal(0, jit * .5) * tl) + n * (tl * 1.25 * s)
            M.append(base(p, ux * tw * q, vy * tl * 1.32, nn * min(tw, tl)))
            C.append(r.random())
    if not M: return
    cor = P.cores(list(tons), len(M), var)
    P.inst(m, M, cor, acab)

def cumeeira(P, a, b, r=.12, passo=.34, tons=("#a5573a",), acab="telha", var=.12, tipo="redonda"):
    """Peças de cumeeira sobrepostas de a até b."""
    a = np.asarray(a, float); b = np.asarray(b, float); L = np.linalg.norm(b - a); n = max(1, round(L / passo)); x = (b - a) / L
    y = uni(np.cross([0, 0, 1], x)); z = np.cross(x, y); p = L / n
    if tipo == "redonda":
        t = np.linspace(-.25, math.pi + .25, 9); pf = np.concatenate([np.stack([np.cos(t), np.sin(t)], -1), np.stack([np.cos(t[::-1]), np.sin(t[::-1])], -1) * .78])
    else:
        pf = np.array([(1.05, -.55), (1.05, -.35), (0, .62), (-1.05, -.35), (-1.05, -.55), (0, .40)])
    m = varre([(0, 0, 0), (.04, 0, 0), (1.12, 0, 0)], pf, [.96, 1.04, .90])
    P.inst(m, [base(a + x * (i * p) + z * P.r.uniform(-.01, .01), x * p, uni(y + x * P.r.normal(0, .05)) * r, z * r) for i in range(n)], list(tons), acab, var)

def palha(P, o, u, v, pol, tons, passo=.46, larg=.15, comp=.92, var=.10, barba=.17, acab="palha", esp=.075, desvio=.15):
    """Palha em camadas de feixes; a ponta de baixo é desfiada."""
    o = np.asarray(o, float); u = uni(u); v = uni(v); n = np.cross(u, v); r = P.r; pol = np.asarray(pol, float); a, b = pol.min(0), pol.max(0)
    forro(P, o, u, v, pol, .0, "#4b3a22", "palha")
    pf = np.array([(-.5, 0), (-.34, .7), (0, 1), (.34, .7), (.5, 0)])
    m = varre([(0, 0, 0), (.12, 0, 0), (.5, 0, 0), (1, 0, 0)], pf, [(.45, .5), (.9, 1), (1, .9), (.7, .4)])
    nl = max(1, round((b[1] - a[1]) / passo)); p = (b[1] - a[1]) / nl
    for j in range(nl):
        M = []; C = []; y = a[1] + j * p
        for x in np.arange(a[0], b[0], larg * .55):
            x += r.uniform(-.05, .05)
            if not dentro(np.array([[x, y + p * .5]]), pol)[0]: continue
            g = r.normal(0, desvio); d = uni(v + u * g - n * .06); l = u - v * g; q = r.uniform(.8, 1.2)
            M.append(base(o + u * x + v * (y - r.uniform(0, barba) - p * .15) + n * (.075 + r.uniform(-.015, .03)), d * comp * r.uniform(.8, 1.1), uni(l) * larg * q, n * esp * q)); C.append(r.uniform(.84, 1.1))
        if M: P.inst(m, M, P.cores(list(tons), len(M), var) * np.array(C)[:, None], acab, tinta=.80 + .28 * np.clip(1 - m.v[:, 0], 0, 1))

def telhado_duas_aguas(P, L, W, z0, z1, x=0, y=0, eixo="x", cobre=None, oitao=None, corpo=True, pontas=(-1, 1)):
    """Duas águas. L ao longo da cumeeira, W através, beiral em z0 e cumeeira em z1. cobre(P,o,u,v,pol). oitao = tons da tábua de ponta."""
    R = T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)); h = z1 - z0; c = math.hypot(W / 2, h); marca = P.marca()
    pol = [(0, 0), (L, 0), (L, c), (0, c)]
    cobre(P, (-L / 2, -W / 2, z0), (1, 0, 0), (0, W / 2 / c, h / c), pol)
    cobre(P, (L / 2, W / 2, z0), (-1, 0, 0), (0, -W / 2 / c, h / c), pol)
    if corpo: P.add(cubo(-L / 2 + .3, L / 2 - .3, -W / 2 + .3, W / 2 - .3, 0, z0), "#6b5a45", "madeira")
    if oitao:
        for a in pontas:
            for b in (-1, 1): viga(P, (a * (L / 2 + .02), b * (W / 2 + .10), z0 - .02), (a * (L / 2 + .02), -b * .10, z1 + .14), .11, .12, oitao, onda=.02)
    P.move(R, marca)

def telhado_gambrel(P, L, W, z0, zq, z1, x=0, y=0, eixo="x", cobre=None, oitao=None, q=.30):
    """Telhado gambrel: água de baixo íngreme até zq, água de cima mansa até z1. q = fração da meia largura onde quebra."""
    m = P.marca(); h = W / 2; a = h * q; c1 = math.hypot(a, zq - z0); c2 = math.hypot(h - a, z1 - zq)
    for s in (1, -1):
        o = (-L / 2 * s, -h * s, z0); u = (s, 0, 0)
        cobre(P, o, u, (0, s * a / c1, (zq - z0) / c1), [(0, 0), (L, 0), (L, c1), (0, c1)]); cobre(P, (-L / 2 * s, -(h - a) * s - s * .06, zq - .01), u, (0, s * (h - a) / c2, (z1 - zq) / c2), [(0, 0), (L, 0), (L, c2 + .05), (0, c2 + .05)])
    P.add(cubo(-L / 2 + .3, L / 2 - .3, -h + .4, h - .4, 0, z0), "#4a453c", "madeira")
    if oitao:
        for e in (-1, 1):
            for s in (-1, 1): X = e * (L / 2 + .02); viga(P, (X, s * (h + .05), z0), (X, s * (h - a - .02), zq + .10), .11, .12, oitao, "madeira_velha"); viga(P, (X, s * (h - a + .05), zq + .06), (X, -s * .06, z1 + .12), .11, .12, oitao, "madeira_velha")
    P.move(T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)), m)

def telhado_quatro_aguas(P, L, W, z0, z1, rec=None, cobre=None, x=0, y=0):
    """Quatro águas; rec = recuo da cumeeira em cada ponta."""
    rec = W / 2 if rec is None else rec; h = z1 - z0; marca = P.marca()
    c = math.hypot(W / 2, h); d = math.hypot(rec, h)
    pol = [(0, 0), (L, 0), (L - rec, c), (rec, c)]
    cobre(P, (-L / 2, -W / 2, z0), (1, 0, 0), (0, W / 2 / c, h / c), pol)
    cobre(P, (L / 2, W / 2, z0), (-1, 0, 0), (0, -W / 2 / c, h / c), pol)
    pol = [(0, 0), (W, 0), (W / 2 + .001, d), (W / 2 - .001, d)]
    cobre(P, (L / 2, -W / 2, z0), (0, 1, 0), (-rec / d, 0, h / d), pol)
    cobre(P, (-L / 2, W / 2, z0), (0, -1, 0), (rec / d, 0, h / d), pol)
    P.add(cubo(-L / 2 + .3, L / 2 - .3, -W / 2 + .3, W / 2 - .3, 0, z0), "#6b5a45", "madeira")
    P.move(T(x, y, 0), marca)

def cone_telhas(P, R, z0, z1, tw=.34, tl=.36, tipo="escama", tons=("#a5573a",), acab="telha", falta=.01, jit=.05, var=.12, lados=None):
    """Telhado cônico, fiada por fiada."""
    r = P.r; c = math.hypot(R, z1 - z0); nl = round(c / tl); tl = c / nl; m = malha_telha(tipo); M = []
    P.add(revol([(R * .96, z0 - .06), (.02, z1 - .06)], 32), "#4a3423", "madeira")
    for j in range(nl):
        rr = R * (1 - j / nl); n = max(5, round(TAU * rr / tw)); w = TAU * rr / n
        for i in range(n):
            if r.random() < falta: continue
            a = (i + .5 * (j % 2)) / n * TAU + r.normal(0, jit * .2) * w / max(rr, .1); d = np.array([math.cos(a), math.sin(a), 0])
            u = np.array([-math.sin(a), math.cos(a), 0]); v = uni(-d * R + np.array([0, 0, z1 - z0])); nn = np.cross(u, v)
            s = .10 + r.uniform(0, .05); vy = uni(v - nn * s + u * r.normal(0, jit)); ux = uni(u - np.dot(u, vy) * vy)
            M.append(base(d * rr + [0, 0, z0 + (z1 - z0) * j / nl] + nn * tl * 1.2 * s - v * tl * .1, ux * w * r.uniform(.95, 1.03), vy * tl * 1.3, np.cross(ux, vy) * min(tw, tl)))
    P.inst(m, M, list(tons), acab, var)

def chamine(P, x, y, z0, z1, a=.55, b=.55, tons=("#8d7a68", "#7b6a5c", "#9c8872"), acab="pedra", h=.17, fogo=False):
    """Chaminé de pedra ou tijolo com boca escura."""
    P.add(cubo(x - a * .34, x + a * .34, y - b * .34, y + b * .34, 0, z1 - .22), "#17120f", "liso", var=0)
    for i, z in enumerate((z1 - .4, z1 - .2)):
        e = .12; aa = a + (.07 if i else 0); bb = b + (.07 if i else 0); l = .15
        fiada(P, x - aa / 2, x + aa / 2, y - bb / 2 + l / 2, z, .2, l, .2, tons, acab)
        fiada(P, x - aa / 2, x + aa / 2, y + bb / 2 - l / 2, z, .2, l, .2, tons, acab)
        fiada(P, y - bb / 2 + l, y + bb / 2 - l, x - aa / 2 + l / 2, z, .2, l, .2, tons, acab, eixo="y")
        fiada(P, y - bb / 2 + l, y + bb / 2 - l, x + aa / 2 - l / 2, z, .2, l, .2, tons, acab, eixo="y")
    P.add(cubo(x - a / 2 + .03, x + a / 2 - .03, y - b / 2 + .03, y + b / 2 - .03, 0, z1 - .38), tons[0], acab)

def cede(P, forca=.10, torto=.05, de=0):
    """Deforma a construção: cumeeira que cede e cantos fora do esquadro."""
    s = P.semente
    def f(v):
        q = v[:, :2] * .32
        z = v[:, 2] + forca * ruido(np.c_[q, q[:, :1] * 0] * 1.8 + s, s) * np.clip(v[:, 2], 0, 2.5) * .5
        x = v[:, 0] + torto * ruido(np.c_[q, z * .1] * 1.5 + 5 + s, s + 1); y = v[:, 1] + torto * ruido(np.c_[q, z * .1] * 1.5 + 9 + s, s + 2)
        return np.stack([x, y, z], -1)
    P.deforma(f, de)

# ================================================================ corda, pano, fogo, luz
def corda(P, pts, r=.022, cor="#a58a5c"):
    c = linha(*pts, n=10); P.add(tubo(c, r, 6), cor, (("tecido"), ("veio", (30, 3, .3))))

def pano(P, x0, x1, y0, y1, fn, cor, listras=None, nx=48, ny=40, acab="tecido", esp=.02, reflexo=None):
    """Lona ou lençol: z = fn(x, y). listras(x, y) -> cor por vértice."""
    m = grade(x0, x1, y0, y1, nx, ny, fn)
    if listras is not None: c = listras(m.loc[:, 0], m.loc[:, 1])
    else: c = cor
    P.add(m, c, acab, reflexo=reflexo); return m

def chamas(P, x, y, z, R, h, n=14, tons=("#ffd257", "#ff9a2e", "#f2601c"), brilho=1.0):
    """Labaredas: línguas que saem do centro e sobem."""
    r = P.r
    P.add(bola(R * .55, R * .55, h * .30, 3, .3).t(T(x, y, z)), "#ffe9a0", "luz", brilho=brilho)
    for i in range(n):
        a = i / n * TAU + r.normal(0, .3); q = r.uniform(.2, .95) * R; L = h * r.uniform(.5, 1) * (1.15 - q / R * .6); t = np.linspace(0, 1, 7)[:, None]
        b = a + r.uniform(-1.4, 1.4)
        c = np.array([x + math.cos(a) * q * .5, y + math.sin(a) * q * .5, z]) + np.array([math.cos(a) * q * .5, math.sin(a) * q * .5, 0]) * t + np.array([math.cos(b), math.sin(b), 0]) * R * .35 * t ** 2 + np.array([0, 0, L]) * t ** .8
        P.add(tubo(c, R * .30 * np.array([.7, 1, .95, .75, .5, .25, .03]), 8), tons[0 if q < R * .4 else (1 if q < R * .7 else 2)], "luz", brilho=brilho, tinta=lambda v: 1.15 - .35 * np.clip((v[:, 2] - z) / h, 0, 1))

def brasas(P, x, y, z, R, n=22):
    for i in range(n):
        a = P.r.random() * TAU; q = math.sqrt(P.r.random()) * R; s = P.r.uniform(.04, .075); v = P.r.random()
        P.add(pedra(s, s * .8, s * .7, P.r.integers(999), 6, .1, 2).t(T(x + math.cos(a) * q, y + math.sin(a) * q, z)), "#ff7a2a" if v > .45 else "#3a2a26", "luz" if v > .45 else "pedra", brilho=.9 if v > .45 else 0)

def ferragem(P, a, b, w=.06, h=.025, cor="#4d4c50"):
    viga(P, a, b, w, h, cor, "ferro", 0, .008)
