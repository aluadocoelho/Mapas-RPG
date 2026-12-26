# Prédios das cidades comuns do Cyberpunk (T-078): parentes pequenos da Sem-Fim. Torres altas de silhueta variada,
# paredes escuras salpicadas de janelas acesas, anéis e letreiros de neon. Registrado por metropole.py; como refazer: metropole.sh
# Frente sempre em -y. As paredes são daqui (não passam por fachadas.py): saem iguais na folha e no modelo 3D.
# A ponte e o que mais vier do Moderno entram depois, por ponte_cyber.py.
from maquinas import *
import base

PAREDE = ["#333b52", "#3a3150", "#27404a", "#41343c"]; BREU = "#1b202c"; TETO = ["#2a3040", "#252b3a", "#30374a"]; NERV = "#59627a"
FRIA = ["#bfe6ff", "#58e0f0"]; QUENTE = ["#ffc46e", "#ffd9a0", "#ffb95a"]; FERRUGEM = "#7a5040"

def octo(w, d, c=None, x=0, y=0):
    """Retângulo de cantos cortados, anti-horário."""
    c = min(w, d) * .2 if c is None else c; a, b = w / 2, d / 2
    return np.array([(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)], float) + (x, y)
def poli(n, r, rot=None, x=0, y=0, ry=None):
    a = np.arange(n) / n * TAU + (math.pi / n if rot is None else rot)
    return np.stack([x + np.cos(a) * r, y + np.sin(a) * (r if ry is None else ry)], -1)
def encolhe(p, k):
    c = p.mean(0); return c + (p - c) * k
def fixo(P, m, cor, acab, **k):
    P.add(m, cor, acab, **k); P.blocos[-1]["fixo"] = True

def corpo(P, pol, z0, z1, cor, topo=None, teto=TETO):
    """Paredes retas ou inclinadas (topo = polígono de cima) e a tampa."""
    p = np.asarray(pol, float); q = p if topo is None else np.asarray(topo, float); n = len(p)
    v = np.concatenate([np.c_[p, np.full(n, z0)], np.c_[q, np.full(n, z1)]]); i = np.arange(n); j = (i + 1) % n
    fixo(P, Malha(v, [np.stack([i, j, j + n, i + n], -1)], suave=False), cor, "liso", var=.05)
    if teto is not None: fixo(P, Malha(np.c_[q, np.full(n, z1)], [tuple(range(n))], suave=False), teto, "laje", var=.02)
    return q

def luzes(P, pol, z0, z1, topo=None, cores=QUENTE + FRIA[:1], andar=.46, passo=.30, acesa=.34, modo="pontos", w=.56, h=.52, lados=None):
    """Janelas acesas: um retângulo só por janela, um pouco fora da parede. As apagadas ficam por conta da parede escura.
    modo: pontos (salteadas), fitas (uma faixa por andar), colunas (frestas em pé)."""
    p = np.asarray(pol, float); q = p if topo is None else np.asarray(topo, float); n = len(p); r = P.r
    na = max(1, int((z1 - z0) / andar)); a = (z1 - z0) / na; sai = {}
    for e in range(n):
        if lados is not None and e not in lados: continue
        f = (e + 1) % n; L = np.linalg.norm(p[f] - p[e])
        if L < .28: continue
        d = (p[f] - p[e]) / L; nr = np.array([d[1], -d[0]]) * .016
        def quad(t0, t1, za, zb, c, br):
            P4 = []
            for t, z in ((t0, za), (t1, za), (t1, zb), (t0, zb)):
                u = (z - z0) / (z1 - z0); A = p[e] + (q[e] - p[e]) * u; B = p[f] + (q[f] - p[f]) * u; P4.append((*(A + (B - A) * t + nr), z))
            sai.setdefault((c, br), []).extend(P4)
        nc = max(1, int((L - .12) / passo)); m = .06 / L
        if modo == "colunas":
            for i in range(nc):
                if r.random() > acesa * 1.5: continue
                t = m + (i + .5) * (1 - 2 * m) / nc; c = cores[r.integers(len(cores))]; quad(t - .028 / L * 2, t + .028 / L * 2, z0 + .12, z1 - .12 - r.uniform(0, (z1 - z0) * .3), c, .5)
            continue
        for k in range(na):
            za = z0 + (k + .5 - h / 2) * a; zb = za + a * h
            if modo == "fitas":
                if r.random() > acesa * 1.7: continue
                c = cores[r.integers(len(cores))]; t = m
                while t < 1 - m - .05:
                    l = min(1 - m - t, r.uniform(.5, 1.6) / L)
                    if r.random() < .8: quad(t, t + l * .96, za + a * .08, zb - a * .08, c, float(r.choice([.3, .45, .62])))
                    t += l
                continue
            c = cores[r.integers(len(cores))]
            for i in range(nc):
                if r.random() > (acesa * 1.9 if (k * 7 + e) % 9 == 0 else acesa): continue
                t = m + (i + .5) * (1 - 2 * m) / nc; l = (1 - 2 * m) / nc * w / 2; quad(t - l, t + l, za, zb, c if r.random() < .7 else cores[r.integers(len(cores))], float(r.choice([.32, .48, .66])))
    for (c, br), v in sai.items():
        fixo(P, Malha(np.array(v, float), [np.arange(len(v)).reshape(-1, 4)], suave=False), c, "luz", brilho=br, var=.04)

def anel(P, pol, z, cor, e=.035): neon(P, [(x, y, z) for x, y in pol], e, cor, True, base_=False)
def aba(P, pol, z, sai=.16, h=.12, cor=BREU, luz=None):
    """Cinta que salta da parede, com fio de neon na beirada."""
    q = encolhe(pol, 1 + sai / max(.5, np.ptp(pol[:, 0]) / 2)); corpo(P, q, z - h, z, cor, teto=[cor])
    if luz: anel(P, q, z - h / 2, luz)
def aletas(P, pol, z0, z1, cor=NERV, e=.07, sai=.07, quais=None, topo=None):
    q = pol if topo is None else topo
    for i in range(len(pol)) if quais is None else quais:
        a = encolhe(pol, 1 + sai / 2)[i]; b = encolhe(q, 1 + sai / 2)[i]; viga(P, (a[0], a[1], z0), (b[0], b[1], z1), e, e, cor, "chapa", 0); P.blocos[-1]["fixo"] = True
def filete(P, pol, i, z0, z1, cor, topo=None):
    q = pol if topo is None else topo; a = encolhe(pol, 1.05)[i]; b = encolhe(q, 1.05)[i]; fixo(P, tubo([(a[0], a[1], z0), (b[0], b[1], z1)], .028, 5), cor, "luz", brilho=.85)
def pinaculo(P, x, y, z, h, luz=VERM):
    P.add(revol([(.14, 0), (.07, h * .35), (.035, h * .7), (.012, h)], 8), "#8a93a6", "metal", T(x, y, z))
    for k in (.35, .7): P.add(revol([(.16 - k * .12, -.015), (.19 - k * .12, 0), (.16 - k * .12, .015)], 12, tampa=False), "#8a93a6", "metal", T(x, y, z + h * k))
    P.add(bola(.06, sub=1).t(T(x, y, z + h + .03)), luz, "luz", brilho=1.)
def lamina(P, x, y, z, alt, larg, cor, n, sem=0, a=0):
    """Letreiro em pé saindo da fachada da frente (a = 0), de sinais inventados."""
    placa(P, x, y, z, larg, alt, n, cor, a=a, inc=1.46, vert=True, sem=sem)
    for dz in (-alt * .35, alt * .35): viga(P, (x, y, z + dz), (x, y + .22, z + dz), .04, .04, NERV, "chapa", 0)
def embasamento(P, pol, h, cor, neonc, acesas=.7):
    """O térreo: vitrines acesas, marquise de neon e a calçada escura em volta."""
    corpo(P, pol, 0, h, cor)
    luzes(P, pol, .04, h - .14, cores=QUENTE + FRIA + [MAGENTA], andar=h, passo=.62, acesa=acesas, w=.78, h=.82)
    aba(P, pol, h, .22, .08, luz=neonc)

# ---------------------------------------------------------------- o que vai em cima
def topo_maquinas(P, x, y, z, w, d, k=0):
    r = P.r
    ar(P, x - w * .22, y + d * .2, z, min(1.0, w * .34), min(.75, d * .3), .36, 2 if w > 2.4 else 1, ESC)
    if k % 2: tanque(P, x + w * .24, y + d * .2, z, min(.38, w * .14), .55, FERRUGEM)
    else: casinha(P, x + w * .22, y + d * .18, z, min(.8, w * .3), min(.8, d * .3), .42)
    ar(P, x + w * .2, y - d * .24, z, min(.8, w * .28), min(.6, d * .26), .32, 1, luz=[CIANO, MAGENTA, AMBAR][k % 3])
    duto(P, [(x - w * .3, y + d * .02, z + .03), (x - w * .3, y - d * .3, z + .03), (x, y - d * .3, z + .03)], .24, .18)
def heliponto(P, x, y, z, R, cor=CIANO):
    P.add(extr(poli(8, R, x=x, y=y), z, z + .14, .03), "#2b3244", "laje"); anel(P, poli(8, R * .93, x=x, y=y), z + .16, cor)
    anel(P, poli(20, R * .55, x=x, y=y), z + .155, "#d8a23c", .02)
    for s in (-1, 1): cx(P, x + s * R * .18, y, z + .14, .09, R * .62, .012, "#d8d6cc", "laje", .003)
    cx(P, x, y, z + .14, R * .34, .09, .012, "#d8d6cc", "laje", .003)
    for q in poli(8, R * .96, x=x, y=y): P.add(bola(.045, sub=1).t(T(*q, z + .17)), VERM, "luz", brilho=1.)

def registra(peca):
    # ============================================================ arranha-céus
    @peca("arranha_1", "arranha", "Torre escalonada", "construcoes", medida=(6.6, 6.6))
    def _(P):
        base_ = octo(6.2, 6.2, 1.1); embasamento(P, base_, .9, PAREDE[0], MAGENTA)
        a = octo(4.6, 4.6, 1.0); corpo(P, a, .9, 6.4, PAREDE[0]); luzes(P, a, 1.0, 6.3); aletas(P, a, .9, 6.7); aba(P, a, 6.4, .14, .14, luz=CIANO)
        b = octo(3.3, 3.3, .8); corpo(P, b, 6.4, 9.4, PAREDE[1]); luzes(P, b, 6.5, 9.3); aba(P, b, 9.4, .14, .14, luz=MAGENTA); aletas(P, b, 6.4, 9.8, quais=(0, 1, 4, 5))
        c = octo(2.0, 2.0, .5); corpo(P, c, 9.4, 11.3, PAREDE[0]); luzes(P, c, 9.5, 11.2, modo="colunas", cores=FRIA); anel(P, c, 11.34, CIANO)
        pinaculo(P, 0, 0, 11.3, 2.2)
        for i in (0, 1): filete(P, a, i, 1.0, 6.3, MAGENTA)
        lamina(P, -.55, -2.5, 3.9, 3.4, .72, AMBAR, 5, 2)
        topo_maquinas(P, -2.3, 0, .9, 1.3, 3.6, 0); topo_maquinas(P, 2.3, .2, .9, 1.3, 3.6, 1); tanque(P, 1.0, 1.0, 9.4, .3, .5, FERRUGEM); ar(P, -1.0, 1.0, 9.4, .7, .5, .3, 1)

    @peca("arranha_2", "arranha", "Torre redonda", "construcoes", medida=(6.2, 6.2))
    def _(P):
        base_ = poli(10, 3.0); embasamento(P, base_, .8, PAREDE[2], CIANO)
        a = poli(14, 2.15); corpo(P, a, .8, 10.0, PAREDE[2]); luzes(P, a, .95, 9.9, modo="fitas", cores=["#bfe6ff", "#58e0f0", "#ffd9a0"], acesa=.3, andar=.5)
        aletas(P, a, .8, 10.6, e=.11, sai=.13, quais=(1, 5, 8, 12))
        for z, c in ((3.6, MAGENTA), (6.9, CIANO)):
            aba(P, a, z, .42, .26, luz=c); luzes(P, encolhe(a, 1 + .42 / 2.1), z - .24, z - .04, cores=QUENTE, andar=.2, passo=.34, acesa=.75, h=.55)
        aba(P, a, 10.0, .3, .2, luz=MAGENTA); heliponto(P, 0, 0, 10.02, 1.9); pinaculo(P, -1.7, 1.4, 10.0, 1.3)
        lamina(P, 0, -2.45, 5.3, 2.4, .7, CIANO, 4, 1)
        for x, y in ((-2.2, -1.2), (2.2, 1.2), (2.0, -1.7)): tanque(P, x, y, .8, .34, .55, FERRUGEM)
        ar(P, -2.1, 1.4, .8, .8, .6, .35, 1); parabolica(P, .2, 2.6, .8, .32)

    @peca("arranha_3", "arranha", "Torre piramidal", "construcoes", medida=(7.0, 7.0))
    def _(P):
        base_ = octo(6.8, 6.8, 1.5); embasamento(P, base_, .75, PAREDE[3], AMBAR)
        a = octo(6.0, 6.0, 1.7); b = octo(3.7, 3.7, 1.05); corpo(P, a, .75, 5.0, PAREDE[3], b); luzes(P, a, .9, 4.9, b, cores=QUENTE, andar=.42, passo=.27, acesa=.42, h=.42)
        aletas(P, a, .75, 5.5, "#6a5a52", .13, .06, quais=(0, 1, 4, 5), topo=b); aba(P, b, 5.0, .18, .18, luz=AMBAR)
        c = octo(3.1, 3.1, .9); d = octo(2.0, 2.0, .55); corpo(P, c, 5.0, 8.2, PAREDE[3], d); luzes(P, c, 5.1, 8.1, d, cores=QUENTE, andar=.42, passo=.27, acesa=.5, h=.42)
        aba(P, d, 8.2, .22, .2, luz=VERM); e = octo(1.3, 1.3, .35); corpo(P, e, 8.2, 8.9, BREU); luzes(P, e, 8.28, 8.82, cores=["#ffe6b0"], andar=.6, passo=.22, acesa=1.2)
        anel(P, e, 8.94, AMBAR); pinaculo(P, 0, 0, 8.9, 1.5, AMBAR)
        for i in (2, 3, 6, 7): filete(P, a, i, .8, 4.9, AMBAR, b)
        for s in (-1, 1): topo_maquinas(P, s * 2.75, 0, .75, 1.0, 3.4, s > 0)
        lamina(P, 0, -3.15, 2.4, 2.5, .9, MAGENTA, 3, 3)

    @peca("arranha_4", "arranha", "Torres gêmeas", "construcoes", medida=(6.8, 6.0))
    def _(P):
        base_ = octo(6.4, 5.6, .9); embasamento(P, base_, 1.0, PAREDE[1], CIANO)
        for s, h, c, sem in ((-1, 11.6, CIANO, 0), (1, 9.0, MAGENTA, 4)):
            a = octo(2.3, 3.9, .55, x=s * 1.7); corpo(P, a, 1.0, h, PAREDE[1 if s < 0 else 0]); luzes(P, a, 1.15, h - .15, cores=QUENTE + FRIA, acesa=.32, passo=.28)
            aletas(P, a, 1.0, h + .5, quais=(0, 1, 4, 5), e=.09); aba(P, a, h, .1, .16, luz=c); filete(P, a, 0 if s < 0 else 1, 1.1, h - .2, c)
            t = octo(1.4, 2.2, .35, x=s * 1.7, y=.3); corpo(P, t, h, h + .8, BREU); anel(P, t, h + .84, c); ar(P, s * 1.7, -1.15, h, .9, .5, .3, 2); pinaculo(P, s * 1.7, .9, h + .8, 1.4 if s < 0 else .9)
        for z in (5.6, 7.9):                                    # passarelas acesas entre as duas
            corpo(P, octo(1.3, .8, .12, y=.5 if z > 6 else -.6), z - .42, z, BREU); luzes(P, octo(1.3, .8, .12, y=.5 if z > 6 else -.6), z - .36, z - .08, cores=FRIA, andar=.28, passo=.24, acesa=1.2, h=.6)
        lamina(P, 0, -1.6, 3.4, 4.0, .62, ACIDO, 6, 1); topo_maquinas(P, 0, .9, 1.0, 1.0, 3.0, 1)

    # ============================================================ espigões (finos, para os lotes apertados)
    @peca("espigao_1", "espigao", "Espigão sextavado", "construcoes", medida=(3.9, 3.9))
    def _(P):
        embasamento(P, poli(6, 1.95, 0), .75, PAREDE[0], CIANO); a = poli(6, 1.4, 0); corpo(P, a, .75, 7.6, PAREDE[0]); luzes(P, a, .9, 7.5, passo=.29, acesa=.36)
        aletas(P, a, .75, 8.2, e=.08); b = poli(6, 1.75, 0, y=.0); corpo(P, b, 7.6, 8.7, BREU); luzes(P, b, 7.75, 8.6, cores=FRIA, andar=.4, passo=.24, acesa=.9, h=.6)
        anel(P, b, 7.62, CIANO); anel(P, b, 8.72, CIANO); topo_maquinas(P, 0, 0, 8.7, 2.0, 2.0, 0); pinaculo(P, -.7, .6, 8.7, 1.6); lamina(P, 0, -1.6, 4.2, 3.0, .6, MAGENTA, 5, 0)

    @peca("espigao_2", "espigao", "Pilha de cápsulas", "construcoes", medida=(3.9, 3.9))
    def _(P):
        embasamento(P, octo(3.6, 3.6, .5), .8, PAREDE[3], MAGENTA); m = octo(1.3, 1.3, .2, y=.2); corpo(P, m, .8, 8.4, BREU); r = P.r
        z = 1.05
        for k in range(7):                                      # caixas em balanço, cada andar virado para um lado
            dx, dy = ((.45, -.3), (-.5, .1), (.2, .45), (-.35, -.45), (.55, .2), (-.2, .35), (.1, -.35))[k]; q = octo(float(r.uniform(2.0, 2.5)), float(r.uniform(1.8, 2.3)), .25, x=dx, y=dy)
            corpo(P, q, z, z + .86, PAREDE[(k * 3 + 1) % 4]); luzes(P, q, z + .08, z + .8, andar=.72, passo=.36, acesa=.5, h=.56, w=.66, cores=QUENTE if k % 3 else FRIA); z += 1.06
            if k % 2 == 0: anel(P, q, z - .2, [MAGENTA, CIANO, AMBAR, ACIDO][k // 2], .028)
        topo_maquinas(P, .1, -.35, z - .2, 2.0, 1.8, 1); mastro(P, -.5, .4, z - .2, 1.3, .2)

    @peca("espigao_3", "espigao", "Torre-agulha", "construcoes", medida=(3.9, 3.9))
    def _(P):
        embasamento(P, octo(3.6, 3.6, .9), .7, PAREDE[2], AMBAR); a = octo(2.3, 2.3, .65); b = octo(1.5, 1.5, .42); corpo(P, a, .7, 9.2, PAREDE[2], b)
        luzes(P, a, .85, 9.0, b, modo="colunas", cores=FRIA + ["#ffd9a0"], acesa=.55, passo=.24); luzes(P, a, .85, 9.0, b, acesa=.13, passo=.3, cores=QUENTE)
        aletas(P, a, .7, 9.9, e=.06, quais=(1, 3, 5, 7), topo=b)
        for z, R, c in ((5.2, 1.65, CIANO), (5.55, 1.5, MAGENTA), (9.5, 1.25, AMBAR)):
            anel(P, poli(20, R), z, c, .045)
            for t in (.4, 2.5, 4.6): viga(P, (math.cos(t) * R, math.sin(t) * R, z), (math.cos(t) * .6, math.sin(t) * .6, z), .05, .04, NERV, "chapa", 0)
        heliponto(P, 0, 0, 9.2, .95, MAGENTA); pinaculo(P, -.55, .5, 9.3, 1.9); topo_maquinas(P, -1.35, 0, .7, .8, 2.4, 0); topo_maquinas(P, 1.35, 0, .7, .8, 2.4, 1)

    # ============================================================ lojas com sobreloja (a rua de neon)
    def toldo(P, W, H, z, c): lona(P, -W * .42, W * .42, -H / 2 - .55, -H / 2 + .05, z, c, .03, cai=.3)

    @peca("sobreloja_1", "sobreloja", "Loja com letreiro", "construcoes", medida=(4.2, 4.8))
    def _(P):
        embasamento(P, octo(4.0, 4.2, .35), 1.0, PAREDE[1], MAGENTA, .9); a = octo(3.6, 3.0, .3, y=.5); corpo(P, a, 1.0, 3.2, PAREDE[1]); luzes(P, a, 1.1, 3.1, andar=.66, passo=.44, acesa=.55, h=.5)
        aba(P, a, 3.2, .1, .14, luz=CIANO); topo_maquinas(P, 0, .5, 3.2, 3.2, 2.6, 0); placa(P, -.2, -1.45, 1.55, 2.6, .7, 5, MAGENTA, inc=1.05, sem=1); lamina(P, 1.75, -1.3, 2.4, 2.2, .5, CIANO, 4, 2)
        tanque(P, -1.45, -1.3, 1.0, .3, .45, FERRUGEM); ar(P, .7, -.95, 1.0, .7, .45, .3, 1); toldo(P, 3.0, 4.2, .95, "#2f7f8c")

    @peca("sobreloja_2", "sobreloja", "Galeria de esquina", "construcoes", medida=(4.4, 4.8))
    def _(P):
        a = np.array([(-2.1, -1.2), (-1.7, -1.9), (-.8, -2.2), (.8, -2.2), (1.7, -1.9), (2.1, -1.2), (2.1, 2.3), (-2.1, 2.3)], float); embasamento(P, a, 1.0, PAREDE[2], CIANO, .9)
        for z0, k, c in ((1.0, .93, MAGENTA), (1.9, .86, CIANO), (2.8, .79, AMBAR)):
            q = encolhe(a, k); corpo(P, q, z0, z0 + .9, PAREDE[2]); luzes(P, q, z0 + .06, z0 + .84, andar=.8, passo=.34, acesa=.8, h=.42, cores=["#ffd9a0", "#bfe6ff"]); aba(P, q, z0 + .9, .12, .1, luz=c)
        topo_maquinas(P, 0, .2, 3.7, 3.0, 3.2, 1); parabolica(P, -1.0, 1.2, 3.7, .34, a=.5); placa(P, 0, -1.55, 4.0, 2.4, .6, 4, ACIDO, inc=1.0, sem=3)

    @peca("sobreloja_3", "sobreloja", "Casa de macarrão", "construcoes", medida=(4.2, 4.6))
    def _(P):
        embasamento(P, octo(4.0, 4.0, .3), 1.05, PAREDE[3], AMBAR, .95); a = octo(3.4, 3.2, .2, y=.35); corpo(P, a, 1.05, 2.3, PAREDE[3], teto=None); luzes(P, a, 1.15, 2.2, andar=1.0, passo=.5, acesa=.7, cores=QUENTE, h=.5)
        n = 14; u = np.linspace(0, math.pi, n)                  # telhado em arco, de chapa escura
        v = np.array([(x, .35 - 1.75 * math.cos(t), 2.3 + .95 * math.sin(t)) for x in (-1.75, 1.75) for t in u]); i = np.arange(n - 1)
        fixo(P, Malha(v, [np.stack([i, i + n, i + n + 1, i + 1], -1)], suave=False), ["#3b4256", "#333a4c"], "chapa")
        for x, s in ((-1.75, 1), (1.75, -1)): fixo(P, Malha(np.array([(x, .35 - 1.75 * math.cos(t), 2.3 + .95 * math.sin(t)) for t in u][::s]), [tuple(range(n))], suave=False), PAREDE[3], "liso")
        for x in np.linspace(-1.77, 1.77, 5): neon(P, [(x, .35 - 1.77 * math.cos(t), 2.31 + .97 * math.sin(t)) for t in u], .022, AMBAR if abs(x) > 1 else "#6a5030", suave=False, base_=False, brilho=.8 if abs(x) > 1 else .2)
        for x in (-.7, .7): claraboia(P, x, .35, 3.12, .8, .9, "#ffcf7a", nx=2, brilho=.5)
        duto(P, [(1.3, 1.5, 1.05), (1.3, 1.9, 1.05), (-1.2, 1.9, 1.05)], .3, .26); placa(P, -.3, -1.35, 1.75, 2.0, .8, 3, AMBAR, inc=1.1, sem=4); lamina(P, -1.8, -1.45, 2.1, 1.9, .46, VERM, 4, 5)
        for x in np.linspace(-1.7, 1.7, 8): P.add(bola(.08, sub=1).t(T(x, -2.12, .9 - .06 * math.sin((x + 1.7) * .9))), VERM, "luz", brilho=.9)

    @peca("sobreloja_4", "sobreloja", "Sobrado de neon", "construcoes", medida=(3.8, 4.8))
    def _(P):
        embasamento(P, octo(3.6, 4.4, .3), .95, PAREDE[0], ACIDO, .85); a = octo(3.2, 3.6, .25, y=.25); corpo(P, a, .95, 4.3, PAREDE[0]); luzes(P, a, 1.05, 4.2, andar=.62, passo=.38, acesa=.45)
        b = octo(2.0, 1.8, .25, x=-.4, y=.9); corpo(P, b, 4.3, 5.2, PAREDE[1]); luzes(P, b, 4.4, 5.1, andar=.66, passo=.36, acesa=.7); aba(P, a, 4.3, .08, .12, luz=MAGENTA); aba(P, b, 5.2, .08, .1, luz=ACIDO)
        lamina(P, -1.1, -1.75, 2.6, 2.9, .56, MAGENTA, 5, 1); lamina(P, 1.15, -1.75, 2.1, 1.8, .42, AMBAR, 4, 3); tanque(P, 1.0, -.6, 4.3, .36, .6, FERRUGEM); ar(P, -.5, -.8, 4.3, .9, .6, .35, 2); parabolica(P, 1.0, 1.4, 4.3, .34)
        for y in (-.6, .6, 1.5):
            for z in (1.7, 2.9): cx(P, 1.68, y, z, .24, .34, .22, "#4a5366"); cx(P, -1.68, y + .2, z + .3, .24, .34, .22, "#4a5366")

    # ============================================================ colmeias
    def modulos(P, x0, y0, w, d, z0, na, cor, neonc):
        """Bloco de apartamentos empilhados: cada fileira avança ou recua, com peitoril e condensadora."""
        r = P.r; z = z0
        for k in range(na):
            q = octo(w + float(r.uniform(-.3, .25)), d + float(r.uniform(-.3, .25)), .2, x=x0 + float(r.uniform(-.12, .12)), y=y0 + float(r.uniform(-.12, .12)))
            corpo(P, q, z, z + .66, cor[k % len(cor)]); luzes(P, q, z + .08, z + .6, andar=.52, passo=.42, acesa=.42, w=.6, h=.66, cores=QUENTE + ["#bfe6ff", "#bfe6ff", "#e862b8"])
            aba(P, q, z + .72, .1, .06, "#4b5368", neonc if k % 3 == 2 else None); z += .72
            lo, hi = q.min(0), q.max(0)
            for _i in range(3):
                x = float(r.uniform(lo[0] + .4, hi[0] - .4)); s = r.random() < .5; cx(P, x, (lo[1] - .14) if s else (hi[1] + .14), z - .55, .42, .24, .28, str(r.choice(["#6a4a40", "#4f6a70", "#5a6472", "#6a6250"])))
        return z

    @peca("colmeia_1", "colmeia", "Colmeia dupla", "construcoes", medida=(6.6, 6.2))
    def _(P):
        embasamento(P, octo(6.4, 6.0, .5), .8, PAREDE[3], CIANO, .6)
        za = modulos(P, -1.5, .3, 2.9, 4.6, .8, 8, [PAREDE[3], PAREDE[0]], MAGENTA); zb = modulos(P, 1.65, -.2, 2.6, 4.2, .8, 6, [PAREDE[2], PAREDE[1]], CIANO)
        corpo(P, octo(1.0, .9, .1, y=.6), 2.9, 3.4, BREU); corpo(P, octo(1.0, .9, .1, y=-.9), 4.2, 4.7, BREU)
        for x, z, k in ((-1.5, za, 0), (1.65, zb, 1)): topo_maquinas(P, x, 0, z, 2.6, 3.8, k); chapa_ondulada(P, x - .9, x + .5, .4, 1.6, z + .5, z + .64, [FERRUGEM, "#4f6a70"][k]); cx(P, x - .2, 1.0, z, 1.2, 1.0, .48, BREU)
        lona(P, -2.5, -.7, -1.6, -.4, za + .5, "#a03f6e", .07); varal(P, (.8, -1.7), (2.5, -1.4), zb + .5, 5); mastro(P, -2.3, 1.9, za, 1.4, .22); lamina(P, -1.5, -2.35, 3.4, 3.2, .7, AMBAR, 5, 0)

    @peca("colmeia_2", "colmeia", "Colmeia em degraus", "construcoes", medida=(6.6, 6.4))
    def _(P):
        embasamento(P, octo(6.4, 6.2, .5), .8, PAREDE[0], AMBAR, .6); z = modulos(P, 0, 0, 5.6, 5.4, .8, 3, [PAREDE[0], PAREDE[2]], CIANO)
        z2 = modulos(P, -.5, .5, 4.2, 4.0, z, 3, [PAREDE[1], PAREDE[0]], MAGENTA); z3 = modulos(P, -1.0, .9, 2.8, 2.8, z2, 4, [PAREDE[2], PAREDE[3]], ACIDO)
        topo_maquinas(P, -1.0, .9, z3, 2.6, 2.6, 0); mastro(P, -1.9, 1.7, z3, 1.5, .24)
        for x, y, c in ((1.9, -1.7, "#2f7f8c"), (-1.6, -1.9, "#a03f6e")): lona(P, x - .7, x + .7, y - .5, y + .5, z + .5, c, .06)
        chapa_ondulada(P, 1.3, 2.6, .2, 2.2, z + .42, z + .56, FERRUGEM); cx(P, 1.95, 1.2, z, 1.1, 1.7, .4, BREU); tanque(P, 1.4, -1.0, z2, .36, .55, FERRUGEM); tanque(P, .6, -1.1, z2, .3, .45, "#4b6a86")
        varal(P, (-2.3, -2.1), (.2, -2.2), z + .5, 7); lamina(P, 1.6, -2.9, 2.2, 2.4, .7, CIANO, 4, 2); placa(P, -.5, -1.55, z2 + .35, 2.4, .6, 4, MAGENTA, inc=1.0, sem=5)

    @peca("colmeia_3", "colmeia", "Colmeia de pátio", "construcoes", medida=(6.8, 6.2))
    def _(P):
        embasamento(P, octo(6.6, 6.0, .7), .75, PAREDE[2], MAGENTA, .6)
        za = modulos(P, -2.2, 0, 1.8, 5.2, .75, 7, [PAREDE[2], PAREDE[0]], AMBAR); zb = modulos(P, 2.2, 0, 1.8, 5.2, .75, 5, [PAREDE[1], PAREDE[3]], CIANO); zc = modulos(P, 0, 1.9, 2.8, 1.6, .75, 9, [PAREDE[0], PAREDE[1]], MAGENTA)
        for x, z, k in ((-2.2, za, 0), (2.2, zb, 1)): topo_maquinas(P, x, 0, z, 1.6, 4.6, k)
        topo_maquinas(P, 0, 1.9, zc, 2.6, 1.4, 1); pinaculo(P, 1.0, 2.2, zc, 1.4)
        for y, z in ((-1.4, 2.3), (.2, 3.7)): corpo(P, octo(2.8, .5, .08, y=y), z, z + .16, BREU); anel(P, octo(2.8, .5, .08, y=y), z + .2, CIANO, .02)
        heliponto(P, 0, -.6, .75, .9, ACIDO); lamina(P, 0, .9, 4.4, 3.2, .8, ACIDO, 5, 4)

    # ============================================================ galpões
    for i, (L, W, c, luz) in enumerate(((8.6, 6.0, ["#48526a", "#404a60"], CIANO), (8.0, 6.8, ["#55434a", "#4a3a42"], AMBAR))):
        @peca("hangar_%d" % (i + 1), "hangar", "Galpão em arco", "construcoes", medida=(L, W + .3))
        def _(P, i=i, L=L, W=W, c=c, luz=luz):
            h = 1.3; n = 16; a = octo(L - .2, W - .4, .2); corpo(P, a, 0, h, PAREDE[i * 3], teto=[BREU])
            vaos = 1 + i; lw = (W - .4) / vaos; u = np.linspace(0, math.pi, n); alt = 1.5 - .45 * i; nx = 9
            for s in range(vaos):
                yc = -(W - .4) / 2 + lw * (s + .5); perfil = [(yc - lw / 2 * math.cos(t), h + alt * math.sin(t)) for t in u]
                for g in range(nx):
                    x0 = -(L - .2) / 2 + g * (L - .2) / nx; x1 = x0 + (L - .2) / nx - .02; v = np.array([(x, y, z) for x in (x0, x1) for y, z in perfil]); j = np.arange(n - 1)
                    fixo(P, Malha(v, [np.stack([j, j + n, j + n + 1, j + 1], -1)], suave=False), c[g % 2], "chapa", var=.08)
                    if g in (2, 6): neon(P, [(x1 + .01, y, z + .012) for y, z in perfil], .02, luz, base_=False, brilho=.7)
                for x, sg in ((-(L - .2) / 2, 1), ((L - .2) / 2, -1)): fixo(P, Malha(np.array([(x, y, z) for y, z in perfil][::sg]), [tuple(range(n))], suave=False), PAREDE[i * 3], "liso")
                for x in (-L * .24, L * .08, L * .3): P.add(revol([(.26, 0), (.26, .22), (.36, .3), (.3, .42), (.05, .48)], 14), "#66707e", "chapa", T(x, yc, h + alt - .06))
                cano(P, [(-L / 2 + .3, yc, h + alt + .06), (L / 2 - .3, yc, h + alt + .06)], .05, "#6f8a45" if i else "#5f7f86")
            for x in (-L * .24, L * .22):
                cx(P, x, -(W - .4) / 2 - .02, 0, 1.7, .06, 1.02, "#20252f"); neon(P, [(x - .9, -(W - .4) / 2 - .09, .04), (x - .9, -(W - .4) / 2 - .09, 1.12), (x + .9, -(W - .4) / 2 - .09, 1.12), (x + .9, -(W - .4) / 2 - .09, .04)], .025, luz)
            luzes(P, a, .5, h - .06, cores=QUENTE, andar=.5, passo=.45, acesa=.3, h=.5)
            placa(P, 0, -W / 2 + .05, h + .55, 1.9, .55, 4, MAGENTA if i else AMBAR, inc=1.0, sem=i + 2)
            tanque(P, L / 2 - .45, W / 2 - .45, 0, .4, 2.6, FERRUGEM)

    # ============================================================ o holograma das praças
    @peca("holograma", "holograma", "Holograma", "rua", medida=(2.6, 2.6))
    def _(P):
        P.add(revol([(1.28, 0), (1.28, .22), (1.1, .34), (.9, .34)], 36), ESC, "chapa"); P.add(cil(.88, .30, 36), "#1c2430", "liso"); [P.add(revol([(R, .345), (R + .05, .365), (R + .1, .345)], 40, tampa=False), CIANO, "luz", brilho=1.) for R in (.35, .72)]; t = np.linspace(0, 1, 60)
        for k in range(3): P.add(tubo(np.stack([np.cos(t * 9 + k * 2.09) * (.55 - .35 * t), np.sin(t * 9 + k * 2.09) * (.55 - .35 * t), .5 + t * 2.6], -1), .035, 7), [CIANO, MAGENTA, ROXO][k], "luz", brilho=.8)
        P.add(bola(.26, .26, .32).t(T(0, 0, 3.2)), "#bff6ff", "luz", brilho=.8); P.add(revol([(.5, 3.15), (.56, 3.2), (.5, 3.25)], 36, tampa=False), MAGENTA, "luz", brilho=1.)
