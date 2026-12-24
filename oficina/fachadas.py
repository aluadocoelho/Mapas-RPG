# Fachadas. De cima ninguém via as paredes das casas e dos prédios, então as receitas deixaram ali uma caixa lisa.
# Aqui as duas funções que fazem esse corpo (telhado_* e laje) ganham porta, janela, esteio e vitrine, sem tocar em oficina/.
import math, numpy as np
import base, formas, maquinas
from base import T, Rz, Malha

# reboco, rodapé, esteio, esquadria, vidro, porta, acabamento do reboco
JEITO = {
    "dnd": dict(reb="#d9c49c", rod="#8b806c", est="#5e4029", esq="#4a3120", vid="#e8b45a", por="#6d4526", ac="terra", viga=True, luz=.0, folha="#7a5232"),
    "cthulhu": dict(reb="#8f978e", rod="#55595a", est="#6f7771", esq="#d0cfbd", vid="#39474a", por="#3f3a34", ac="madeira_velha", viga=False, luz=0, ripa=True),
    "moderno": dict(reb="#eadfc9", rod="#9a958a", est="#d8cdb8", esq="#f7f4ec", vid="#5f7f96", por="#a8462f", ac="concreto", viga=False, luz=0),
    "cyberpunk": dict(reb="#454c5b", rod="#2a2f3a", est="#5a6273", esq="#20252f", vid="#182436", por="#2f3644", ac="laje", viga=False, luz=.8)}
cen, atual = ["dnd"], [""]
NEON = ["#ffb95a", "#ffd9a0", "#58e0f0", "#e862b8", "#ffc46e"]

def cx(x0, x1, y0, y1, z0, z1, passo=9.):
    """Caixa de cinco faces (sem fundo), a frente dividida para a sombra das quinas ter onde morar."""
    v, f = [], []
    def pl(o, a, b, na, nb):
        k = len(v)
        for j in range(nb + 1):
            for i in range(na + 1): v.append(np.asarray(o, float) + np.multiply(a, i / na) + np.multiply(b, j / nb))
        for j in range(nb):
            for i in range(na): q = k + j * (na + 1) + i; f.append((q, q + 1, q + na + 2, q + na + 1))
    L, W, H = x1 - x0, y1 - y0, z1 - z0; n = lambda d: max(1, int(math.ceil(d / passo)))
    pl((x0, y0, z0), (L, 0, 0), (0, 0, H), n(L), n(H)); pl((x0, y1, z0), (0, -W, 0), (0, 0, H), 1, 1); pl((x1, y0, z0), (0, W, 0), (0, 0, H), 1, 1); pl((x0, y0, z1), (L, 0, 0), (0, W, 0), 1, 1)
    return Malha(np.array(v), [np.array(f)], suave=False)

def poe(P, m, cor, ac, M, **k):
    P.add(m, cor, ac, M, **k); P.blocos[-1]["fixo"] = True

def lado(P, M, L, h, J, porta=False, pedra=False, tom=None):
    """Uma parede de comprimento L e altura h, em pé no plano y=0 e virada para -y, levada para o lugar por M."""
    r = P.r; reb = tom or J["reb"]; ac = "pedra" if pedra else J["ac"]
    poe(P, cx(-L / 2, L / 2, -.012, .1, 0, h, .45), reb, ac, M, var=.02)
    poe(P, cx(-L / 2 - .02, L / 2 + .02, -.05, .1, 0, min(.2, h * .2)), J["rod"], "pedra", M)
    if J.get("ripa"):
        for z in np.arange(.28, h - .04, .13): poe(P, cx(-L / 2, L / 2, -.03, .02, z, z + .022), reb, ac, M, var=.08)
    n = max(1, int(round(L / 1.35))); p = L / n; w = min(.46, p * .42); z0 = min(.42, h * .42); z1 = min(z0 + .44, h - .10); ip = n // 2 if porta else -1
    if J["viga"] and not pedra:
        for i in range(n + 1): x = min(max(-L / 2 + i * p, -L / 2 + .06), L / 2 - .06); poe(P, cx(x - .06, x + .06, -.055, .05, .1, h), J["est"], "madeira", M, var=.1)
        poe(P, cx(-L / 2, L / 2, -.05, .05, h - .11, h), J["est"], "madeira", M)
        if z0 > .34: poe(P, cx(-L / 2, L / 2, -.045, .05, z0 - .13, z0 - .05), J["est"], "madeira", M)
    for i in range(n):
        x = -L / 2 + (i + .5) * p
        if i == ip:
            hp = min(.86, h - .06); poe(P, cx(x - .31, x + .31, -.07, .05, 0, hp + .05), J["esq"], "madeira", M); poe(P, cx(x - .25, x + .25, -.085, .05, .02, hp), J["por"], "madeira", M)
            for t in (-.085, .085): poe(P, cx(x + t - .008, x + t + .008, -.092, 0, .03, hp - .01), J["esq"], "madeira", M)
            poe(P, cx(x - .36, x + .36, -.26, 0, 0, .06), J["rod"], "pedra", M); continue
        if z1 - z0 < .18 or (n > 2 and r.random() < .14): continue
        acesa = J["luz"] and r.random() < J["luz"]; poe(P, cx(x - w / 2 - .05, x + w / 2 + .05, -.055, .05, z0 - .05, z1 + .05), J["esq"], "madeira", M); poe(P, cx(x - w / 2, x + w / 2, -.062, .05, z0, z1), J["vid"], "vidro", M, brilho=.12 if J is JEITO["dnd"] else 0)
        poe(P, cx(x - .012, x + .012, -.07, .05, z0, z1), J["esq"], "madeira", M); zm = (z0 + z1) / 2; poe(P, cx(x - w / 2, x + w / 2, -.07, .05, zm - .012, zm + .012), J["esq"], "madeira", M)
        if J.get("folha") and not pedra:
            for s in (-1, 1): a = x + s * (w / 2 + .05); poe(P, cx(min(a, a + s * .19), max(a, a + s * .19), -.075, .05, z0 - .03, z1 + .03), J["folha"], "madeira", M, var=.1)

def volta(P, R, L, W, h, J, porta=True, **k):
    lado(P, R @ T(0, -W / 2, 0), L, h, J, porta, **k); lado(P, R @ T(0, W / 2, 0) @ Rz(math.pi), L, h, J, **k)
    lado(P, R @ T(L / 2, 0, 0) @ Rz(math.pi / 2), W, h, J, **k); lado(P, R @ T(-L / 2, 0, 0) @ Rz(-math.pi / 2), W, h, J, **k)

def torre(P, M, L, z0, h, J):
    """Lado de prédio: andares com janelas em fita, umas acesas; no térreo, vitrine."""
    r = P.r; neon = cen[0] == "cyberpunk"; poe(P, cx(-L / 2, L / 2, -.012, .1, z0, z0 + h, .6), J["reb"], J["ac"], M, var=.02); n = max(1, int(round(L / .62))); p = L / n; na = max(1, int(h / .62)); a = h / na
    for k in range(na):
        zb = z0 + k * a; terreo = k == 0 and z0 < .1 and h > 1.2
        poe(P, cx(-L / 2 - .01, L / 2 + .01, -.05, .05, zb + a - .07, zb + a), J["est"], "chapa", M)
        if terreo:
            m = max(1, int(round(L / 1.5))); q = L / m
            for i in range(m):
                x = -L / 2 + (i + .5) * q; c = NEON[r.integers(0, 5)] if neon else J["vid"]; poe(P, cx(x - q * .40, x + q * .40, -.03, .05, .07, a - .14), c, "vidro", M, brilho=.42 if neon and r.random() < .7 else 0, var=.05); poe(P, cx(x - .015, x + .015, -.045, .05, .05, a - .12), J["esq"], "chapa", M)
                if neon and r.random() < .6: poe(P, cx(x - q * .36, x + q * .36, -.13, .0, a - .13, a - .09), NEON[r.integers(2, 4)], "luz", M, brilho=1.)
            continue
        for i in range(n):
            x = -L / 2 + (i + .5) * p; on = neon and r.random() < .42; c = NEON[[0, 0, 1, 4, 2, 3][r.integers(0, 6)]] if on else J["vid"]
            poe(P, cx(x - p * .36, x + p * .36, -.022, .05, zb + a * .22, zb + a * .74), c, "vidro", M, brilho=float(r.uniform(.22, .62)) if on else 0, var=.06)
    for s in (-1, 1): poe(P, cx(s * (L / 2 - .05) - .07, s * (L / 2 - .05) + .07, -.06, .05, z0, z0 + h), J["est"], "chapa", M)

def oitao(P, M, pts, J, tom=None, pedra=False, jan=True):
    """O triângulo da ponta do telhado. pts = [(meia largura, z), ...] de baixo para cima."""
    z = np.array([p[1] for p in pts]); w = np.array([p[0] for p in pts]); H = z[-1] - z[0]
    if H < .12: return
    zs = np.unique(np.concatenate([np.linspace(z[0], z[-1], 7), z])); n = 6; v = [(x * max(.004, np.interp(h, z, w)), -.012, h) for h in zs for x in np.linspace(-1, 1, n + 1)]; i = (np.arange(len(zs) - 1)[:, None] * (n + 1) + np.arange(n)[None]).ravel()
    poe(P, Malha(np.array(v, float), [np.stack([i, i + 1, i + n + 2, i + n + 1], -1)], suave=False), tom or J["reb"], "pedra" if pedra else J["ac"], M, var=.02)
    if J["viga"] and not pedra: poe(P, cx(-w[0], w[0], -.05, .05, z[0] - .04, z[0] + .06), J["est"], "madeira", M); poe(P, cx(-.05, .05, -.045, .05, z[0], z[-1] - .10), J["est"], "madeira", M)
    if J.get("ripa"):
        for h in np.arange(z[0] + .06, z[-1] - .12, .13): q = float(np.interp(h + .02, z, w)); poe(P, cx(-q, q, -.03, .02, h, h + .022), J["reb"], J["ac"], M, var=.08)
    if jan and H > .62 and w[0] > .8:
        h = z[0] + H * .30; a = .15 + .04 * J["viga"]; poe(P, cx(-a - .05, a + .05, -.065, .05, h - .05, h + .37), J["esq"], "madeira", M); poe(P, cx(-a, a, -.072, .05, h, h + .32), J["vid"], "vidro", M, brilho=.12 if J["viga"] else 0); poe(P, cx(-.012, .012, -.08, .05, h, h + .32), J["esq"], "madeira", M)

def vao(P, M, J, w, z0, z1, porta=False):
    """Porta ou janela solta, para parede redonda ou de pedra. M leva a origem à parede, virada para -y."""
    poe(P, cx(-w / 2 - .07, w / 2 + .07, -.07, .16, z0 - (0 if porta else .06), z1 + .07), J["esq"], "madeira", M); poe(P, cx(-w / 2, w / 2, -.085, .1, z0 + .01, z1), J["por"] if porta else J["vid"], "madeira" if porta else "vidro", M, brilho=0 if porta or not J["viga"] else .12)
    if porta:
        for t in np.linspace(-w / 2, w / 2, 5)[1:-1]: poe(P, cx(t - .008, t + .008, -.092, 0, z0 + .02, z1 - .01), J["esq"], "madeira", M)
        poe(P, cx(-w / 2 - .1, w / 2 + .1, -.28, 0, 0, .06), J["rod"], "pedra", M)
    else: poe(P, cx(-.012, .012, -.092, .05, z0, z1), J["esq"], "madeira", M)

def em(ang, R): return T(math.sin(ang) * R, -math.cos(ang) * R, 0) @ Rz(ang)

def a_parte(fn):
    """A fachada sorteia por conta própria: as telhas que vêm depois saem iguais às da folha vista de cima."""
    def g(P, *a, **k):
        r = P.r; P.r = np.random.default_rng(P.semente + 77)
        try: fn(P, *a, **k)
        finally: P.r = r
    return g

def tira_corpo(P, de, dims):
    """A caixa lisa que a receita deixou debaixo do telhado dá lugar à fachada."""
    for k in range(len(P.blocos) - 1, de - 1, -1):
        v = P.blocos[k]["v"]; t = np.sort(np.ptp(v, 0)[:2]); z = v[:, 2]
        if len(v) < 200 and abs(z.min()) < .02 and np.allclose([*t, z.max()], [*sorted(dims[:2]), dims[2]], atol=.03): P.blocos.pop(k); return True

def faixa(P, M, L, z0, z1, cor, ac):
    """O pedaço de parede entre o alto do corpo e o forro: sem ele se vê o céu por baixo do beiral."""
    if z1 - z0 > .01: poe(P, cx(-L / 2, L / 2, -.03, .07, z0, z1, .6), cor, ac, M, var=.03)

@a_parte
def encosta(P, M, L, W, zb, zc, aba, cor, ac, rec=None, pontas=(-1, 1)):
    """Leva a parede de cidade.py até o plano do telhado. zb: beiral; zc: cumeeira; aba: quanto o beiral passa da parede. rec: recuo da cumeeira nas quatro águas."""
    h = lambda meia: zb + (zc - zb) * aba / meia + .03  # entra no forro
    a = h(W / 2 + aba); lado_ = lambda s, d: M @ (T(0, s * W / 2, 0) @ Rz(0 if s < 0 else math.pi) if d else T(s * L / 2, 0, 0) @ Rz(s * math.pi / 2))
    for s in (-1, 1): faixa(P, lado_(s, True), L, zb - .06, a, cor, ac)
    if rec is not None:
        for s in (-1, 1): faixa(P, lado_(s, False), W, zb - .06, h(rec), cor, ac)
        return
    n = 6; pts = [(W / 2, zb - .06), (W / 2, a)] + [(W / 2 * (1 - k / n), a + (zc + .01 - a) * k / n) for k in range(1, n + 1)]
    for s in pontas:
        v = [(x * max(.004, w), -.03, z) for w, z in pts for x in np.linspace(-1, 1, 7)]; i = (np.arange(len(pts) - 1)[:, None] * 7 + np.arange(6)[None]).ravel()
        poe(P, Malha(np.array(v, float), [np.stack([i, i + 1, i + 8, i + 7], -1)], suave=False), cor, ac, lado_(s, False), var=.03)

def cidade_(c):
    """As casas de cidade.py têm corpo próprio; aqui só se fecha o que falta entre ele e o telhado."""
    if c != "dnd": return
    import cidade
    t0, q0 = cidade.telhado, cidade.quatro
    def telhado(P, L, W, z0, z1, eixo="x", cobre=None, tons=cidade.BARRO, x=0, y=0, aba=.30, oit=cidade.MAD, cor=cidade.REBOCO, acab="concreto", pontas=(-1, 1), **k):
        t0(P, L, W, z0, z1, eixo, cobre, tons, x, y, aba, oit, cor, acab, pontas, **k); encosta(P, T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)), L, W, z0 - .06, z1, aba, cor, acab, pontas=pontas)
    def quatro(P, L, W, z0, z1, rec, tons, cobre, aba=.28, **k):
        q0(P, L, W, z0, z1, rec, tons, cobre, aba, **k); encosta(P, np.eye(4), L, W, z0 - .05, z1, aba, PAREDE4.get(atual[0], cidade.REBOCO), "concreto" if atual[0] in ("boticario",) else "pedra", rec)
    PAREDE4 = {"boticario": ["#cfd2ac", "#c5c8a0"], "joalheiro": ["#cbbfa4", "#bdb196"], "banco": ["#d2c8b2", "#c4b9a2"], "mansao": ["#d9ccb0", "#cdbfa2"]}
    cidade.telhado, cidade.quatro = telhado, quatro
    c0, d0 = cidade.casebre, cidade.cede
    def casebre(P, i):
        """O barraco de uma água só: a parede sobe até a tábua inclinada, e a janela para nela."""
        def cede(P, *k):
            if i == 1:
                pl = lambda y: 1.18 - .1614 * y
                for b in P.blocos:
                    v = b["v"]; m, e = (v.min(0) + v.max(0)) / 2, v.max(0) - v.min(0)
                    if e.max() < 1.3 and max(abs(m[0]), abs(m[1])) > 1.0: v[:, 2] = np.minimum(v[:, 2], pl(v[:, 1]) - .02)
                sobe(P, pl)
            d0(P, *k)
        cidade.cede = cede
        try: c0(P, i)
        finally: cidade.cede = d0
    @a_parte
    def sobe(P, pl):
        C = ["#6d5236", "#7a5d3e"]; poe(P, cx(-1.1, 1.1, -.03, .07, .97, pl(-1.1) + .02, .6), C, "madeira_velha", T(0, -1.1, 0), var=.05)
        for s in (-1, 1):
            y = np.linspace(-1.1, 1.1, 9); x = s * 1.12; v = [(x, k, z) for k in y for z in (.95, pl(k) + .02)]; q = np.arange(8) * 2; f = np.stack([q, q + 2, q + 3, q + 1], -1)
            poe(P, Malha(np.array(v, float), [f if s > 0 else f[:, ::-1]], suave=False), C, "madeira_velha", T(), var=.05)
    cidade.casebre = casebre

def liga(c):
    """Troca as funções nos módulos antes de as receitas as importarem."""
    cen[0] = c; J = JEITO[c]
    def jeito():
        q = atual[0]
        if q in ("capela", "igreja"): return dict(J, reb="#a3988a" if c == "dnd" else J["reb"], vid="#e0a848" if c == "dnd" else J["vid"], ripa=False), True
        if q == "cabana": return dict(J, reb="#b2946a", folha=None), False
        if q == "celeiro": return dict(J, reb="#a04436", esq="#f0ece2", folha=None), False
        return J, False
    da, qa, ga, la = formas.telhado_duas_aguas, formas.telhado_quatro_aguas, formas.telhado_gambrel, maquinas.laje
    @a_parte
    def f2(P, L, W, z0, z1, x, y, eixo, pontas):
        j, pe = jeito(); R = T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)); l, w = L - .58, W - .58; hz = z0 + .58 * (z1 - z0) / W + .015; volta(P, R, l, w, hz, j, eixo == "x" or L < 5, pedra=pe)
        for s in (-1, 1): oitao(P, R @ T(s * l / 2, 0, 0) @ Rz(s * math.pi / 2), [(w / 2, hz), (0, z1 - .03)], j, pedra=pe)
    def duas(P, L, W, z0, z1, x=0, y=0, eixo="x", cobre=None, oitao=None, corpo=True, pontas=(-1, 1)):
        m = P.marca(); da(P, L, W, z0, z1, x, y, eixo, cobre, oitao, corpo, pontas)
        if corpo and z0 > .5 and min(L, W) > 1.2: tira_corpo(P, m, (L - .6, W - .6, z0)); f2(P, L, W, z0, z1, x, y, eixo, pontas)
    @a_parte
    def f4(P, L, W, z0, z1, rec, x, y):
        j, pe = jeito(); hz = z0 + .29 * (z1 - z0) / max(rec, W / 2) + .015; volta(P, T(x, y, 0), L - .58, W - .58, hz, j, pedra=pe)
    def quatro(P, L, W, z0, z1, rec=None, cobre=None, x=0, y=0):
        m = P.marca(); qa(P, L, W, z0, z1, rec, cobre, x, y)
        if z0 > .5 and min(L, W) > 2.2: tira_corpo(P, m, (L - .6, W - .6, z0)); f4(P, L, W, z0, z1, W / 2 if rec is None else rec, x, y)
    @a_parte
    def fg(P, L, W, z0, zq, z1, x, y, eixo, q):
        j, pe = jeito(); R = T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)); h = W / 2; a = h * q; l, w = L - .58, W - .78; hz = min(zq, z0 + .39 * (zq - z0) / a) + .015; volta(P, R, l, w, hz, j, True, pedra=pe)
        for s in (-1, 1): oitao(P, R @ T(s * l / 2, 0, 0) @ Rz(s * math.pi / 2), [(w / 2, hz)] + ([(h - a, zq)] if a > .4 else []) + [(0, z1 - .03)], j, pedra=pe)
    def gambrel(P, L, W, z0, zq, z1, x=0, y=0, eixo="x", cobre=None, oitao=None, q=.30):
        m = P.marca(); ga(P, L, W, z0, zq, z1, x, y, eixo, cobre, oitao, q)
        if z0 > .5: tira_corpo(P, m, (L - .6, W - .8, z0)); fg(P, L, W, z0, zq, z1, x, y, eixo, q)
    @a_parte
    def fl(P, R, W, H, z0, h):
        for M, L in ((T(0, -H / 2, 0), W), (T(0, H / 2, 0) @ Rz(math.pi), W), (T(W / 2, 0, 0) @ Rz(math.pi / 2), H), (T(-W / 2, 0, 0) @ Rz(-math.pi / 2), H)): torre(P, R @ M, L - .02, z0, h, J)
    def laje(P, W, H, alt, *a, **k):
        z = la(P, W, H, alt, *a, **k); z0 = k.get("z0", 0); h = alt - .24 - z0
        if h > .5: fl(P, T(k.get("x", 0), k.get("y", 0), 0), W, H, z0, h)
        return z
    import objetos
    for m in (formas, objetos, maquinas): m.telhado_duas_aguas, m.telhado_quatro_aguas, m.telhado_gambrel = duas, quatro, gambrel      # cada módulo guardou a sua cópia
    maquinas.laje = laje; cidade_(c)

@a_parte
def depois(P, q):
    """Corpos que não passam pelas funções de telhado."""
    J = JEITO[cen[0]]; i = q["id"]
    if i == "predio_5" and cen[0] == "cyberpunk":
        k = 1.; pol = [(-3, -(3 - k)), (-(3 - k), -3), (3 - k, -3), (3, -(3 - k)), (3, 3 - k), (3 - k, 3), (-(3 - k), 3), (-3, 3 - k)]
        for n in range(8):
            a, b = np.array(pol[n]), np.array(pol[(n + 1) % 8]); d = b - a; torre(P, T(*((a + b) / 2), 0) @ Rz(math.atan2(d[1], d[0])), float(np.linalg.norm(d)) - .04, 0, 3.72, J)
    if i in ("capela", "igreja"):
        J = dict(J, vid="#e0a848" if i == "capela" else J["vid"]); fr, la, yc = (-4.0, 1.0, -3.05) if i == "capela" else (-4.45, 1.12, -3.32)
        vao(P, T(0, fr, 0), J, .62, 0, 1.02, True); vao(P, T(0, fr, 0), J, .34, 1.75, 2.35)
        for s in (-1, 1): vao(P, T(s * la, yc, 0) @ Rz(s * math.pi / 2), J, .30, 1.75, 2.35)
    if i == "torre":
        vao(P, em(0, 1.93), J, .62, 0, 1.0, True)
        for a, z in ((2.1, .9), (4.2, 1.2), (0, 1.95), (3.2, 2.1), (1.1, 1.6)): vao(P, em(a, 1.92), J, .20, z, z + .46)
    if i == "moinho":
        vao(P, em(.6, 1.86), J, .56, 0, .86, True)
        for a in (2.4, 4.4): vao(P, em(a, 1.60), J, .30, 1.45, 1.80)
    if i == "cabana_2":
        poe(P, formas.cil(1.6, .33, 28), "#9c8a6c", "pedra", np.diag([1.08, 1, 1, 1]) @ T(0, 0, .70))      # da parede baixa até a palha
        vao(P, em(0, 1.62), J, .66, 0, .70, True)
        for a in (1.7, 3.3, 4.7): vao(P, em(a, 1.60), J, .34, .24, .56)
    if i == "farol":
        vao(P, em(0, 1.42), J, .52, 0, .95, True)
        for a, z, R in ((0, 1.5, 1.2), (2.2, 1.0, 1.29), (4.2, 1.7, 1.16), (3.1, 2.3, 1.08)): vao(P, em(a, R), J, .20, z, z + .36)
    # torres de parede lisa: a mesma pedra aparelhada da muralha
    PD = ["#ad9f87", "#a09279", "#b8ab93", "#978a73"]
    if i == "torre":
        for k, z in enumerate(np.arange(.50, 2.75, .285)): formas.anel_pedra(P, 1.89, z, 24, .14, .275, PD, irr=.06, jit=.008, a0=k % 2 * .131, a1=k % 2 * .131 + 2 * math.pi)
    # as torres do muro e do portão tinham fiada sim, fiada não: aqui entram as que faltavam
    if i == "torre_muro":
        for z in (.81, 1.43, 2.05): formas.anel_pedra(P, 1.52, z, 21, .16, .29, PD, irr=.06, jit=.01, a0=math.pi / 21, a1=math.pi / 21 + 2 * math.pi)
    if i == "portao":
        for s in (-1, 1):
            m = P.marca()
            for z in (.51, 1.13, 1.75, 2.37): formas.anel_pedra(P, 1.24, z, 17, .15, .29, PD, irr=.06, jit=.01, a0=math.pi / 17, a1=math.pi / 17 + 2 * math.pi)
            P.move(T(s * 2.70, 0, 0), m)
    if i == "muralha_torre":
        for z in np.arange(.02, 2.3, .29):
            for s in (-1, 1): formas.fiada(P, -1.1, 1.1, s * 1.1, z, .52, .13, .285, PD, irr=.06); formas.fiada(P, -1.1, 1.1, s * 1.1, z, .52, .13, .285, PD, irr=.06, eixo="y")
    if i == "mausoleu":
        for s in (-1, 1): poe(P, cx(-1.0, 1.0, -.03, .07, 1.30, 1.18 + .18 + .57 * .175 / 1.125, .6), ["#a5a094", "#969185"], "pedra", T(s * .95, .15, 0) @ Rz(s * math.pi / 2))
    if i == "cripta":
        C = ["#7f857a", "#70766c"]
        for y, g in ((-.8, 0), (1.4, math.pi)): poe(P, Malha(np.array([(-1.05, -.02, 1.0), (0, -.02, 1.0), (1.05, -.02, 1.0), (1.05, -.02, 1.08), (0, -.02, 1.42), (-1.05, -.02, 1.08)], float), [np.array([(0, 1, 4, 5), (1, 2, 3, 4)])], suave=False), C, "pedra", T(0, y, 0) @ Rz(g))
        vao(P, T(0, -.8, .1), dict(J, por="#3d4a45", esq="#5c625a"), .62, 0, .82, True)
    if i == "posto":
        for x in (-1.9, 1.9):
            for y in (-1.3, 1.3): poe(P, base.cubo(x - .13, x + .13, y - .13, y + .13, 0, 1.92), "#d6cfc2", "pintura", T()); poe(P, base.cubo(x - .2, x + .2, y - .2, y + .2, 0, .22), "#c9483a", "pintura", T())
            poe(P, base.cubo(x - .42, x + .42, -.95, .95, 0, .1), "#b5b0a4", "concreto", T())
            for y in (-.45, .45): poe(P, base.cubo(x - .22, x + .22, y - .15, y + .15, .1, .92), "#e8e2d4", "pintura", T()); poe(P, base.cubo(x - .23, x + .23, y - .16, y + .16, .92, 1.06), "#c9483a", "pintura", T()); poe(P, base.cubo(x - .15, x + .15, y - .165, y, .56, .8), "#39474f", "vidro", T())
    # a chapa da moldura tampava o vidro de quem olha de lado: ele vem para a face, com a travessa por cima
    if i == "janela" and cen[0] in ("cyberpunk", "moderno"):
        cy = cen[0] == "cyberpunk"; y0 = .126 if cy else .081
        for s in (-1, 1):
            poe(P, base.cubo(-.37, .37, *sorted((s * y0, s * (y0 + .012))), .44, .67), "#4fb8d0" if cy else "#9fd0dc", "luz" if cy else "vidro", T(), **(dict(brilho=.45) if cy else {}))
            poe(P, base.cubo(-.02, .02, *sorted((s * y0, s * (y0 + .024))), .42, .69), "#2b313c" if cy else "#f2f0e8", "chapa" if cy else "pintura", T())
