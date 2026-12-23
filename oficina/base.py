# Biblioteca comum das peças. Roda dentro do Blender 3.6 (bpy + numpy).
# Unidade: 1.0 = 1 quadrado. x para a direita, y para cima na imagem, z para o céu.
# A frente das peças aponta para -y. Tudo o que é sorteio sai de semente fixa.
#
# Uso (dentro de receitas_*.py):
#   @peca("carvalho_1", "carvalho", "Carvalho", "natureza", medida=(3, 3))
#   def _(P): P.add(caixa(1, 1, 1), "#885522", "madeira")
import bpy, math, os, sys, json, time, tempfile
import numpy as np

DENS = 96
SOBRE = 2          # amostragem maior que a final
RAIZ = os.environ.get("PECAS_TMP", os.path.join(tempfile.gettempdir(), "mapas-pecas"))
TAU = math.tau

# ------------------------------------------------------------------ cor
def hexa(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.asarray(c, float)

def mistura(a, b, t):
    return hexa(a) * (1 - t) + hexa(b) * t

# ------------------------------------------------------------------ ruído
def _h(ix, iy, iz, s):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 1274126177 + int(s) * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 2246822519) & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 0xFFFFFF

def ruido(p, s=0):
    """Ruído suave em [-1, 1] para pontos (N,3)."""
    p = np.asarray(p, float)
    if p.shape[-1] == 2:
        p = np.concatenate([p, np.zeros(p.shape[:-1] + (1,))], -1)
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * f * (f * (f * 6 - 15) + 10)
    x, y, z = i[..., 0], i[..., 1], i[..., 2]
    fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
    r = 0
    for dz, wz in ((0, 1 - fz), (1, fz)):
        for dy, wy in ((0, 1 - fy), (1, fy)):
            for dx, wx in ((0, 1 - fx), (1, fx)):
                r = r + _h(x + dx, y + dy, z + dz, s) * wx * wy * wz
    return r * 2 - 1

def fbm(p, o=4, s=0, g=.5):
    p = np.asarray(p, float)
    r, a, t = 0, 1, 0
    for k in range(o):
        r = r + a * ruido(p * 2 ** k + 13.7 * k, s + k)
        t += a
        a *= g
    return r / t

# ------------------------------------------------------------------ matrizes
def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = x, y, z; return m
def E(x=1, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[:2, :2] = [[c, -s], [s, c]]; return m
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1:3, 1:3] = [[c, -s], [s, c]]; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def base(o, x, y, z=None):
    """Matriz com origem o e eixos x, y (z = x cruz y)."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = np.cross(x, y) if z is None else np.asarray(z, float)
    m = np.eye(4); m[:3, 0] = x; m[:3, 1] = y; m[:3, 2] = z; m[:3, 3] = o; return m
def G(graus): return math.radians(graus)
def uni(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ malha
class Malha:
    """v (N,3); f lista de arrays (k,3) ou (k,4) e tuplas (polígonos); loc coordenada local da textura."""
    def __init__(s, v, f, loc=None, suave=True):
        s.v = np.asarray(v, float); s.f = f
        s.loc = s.v.copy() if loc is None else np.asarray(loc, float)
        s.suave = suave
    def t(s, m):
        return Malha(s.v @ m[:3, :3].T + m[:3, 3], s.f, s.loc, s.suave)
    def func(s, fn):
        return Malha(fn(s.v.copy()), s.f, s.loc, s.suave)
    def duro(s):
        s.suave = False; return s

def junta(ms):
    v, f, l, n = [], [], [], 0
    for m in ms:
        v.append(m.v); l.append(m.loc)
        for q in m.f:
            f.append(tuple(i + n for i in q) if isinstance(q, tuple) else q + n)
        n += len(m.v)
    return Malha(np.concatenate(v), f, np.concatenate(l), ms[0].suave)

def _aneis(n, k, fecha=True):
    a = np.arange(n - 1)[:, None] * k
    j = np.arange(k if fecha else k - 1)[None]
    q = np.stack([a + j, a + (j + 1) % k, a + k + (j + 1) % k, a + k + j], -1)
    return q.reshape(-1, 4)

def ret(w, h, ch=.02, z0=0):
    """Perfil retangular chanfrado, centrado na largura, base em z0."""
    ch = min(ch, w * .45, h * .45)
    a, b = w / 2, h
    return np.array([(-a + ch, z0), (a - ch, z0), (a, z0 + ch), (a, z0 + b - ch), (a - ch, z0 + b), (-a + ch, z0 + b), (-a, z0 + b - ch), (-a, z0 + ch)])

def circ(r=1, n=10, z0=0):
    a = np.arange(n) / n * TAU
    return np.stack([np.cos(a) * r, np.sin(a) * r + z0], -1)

def varre(cam, perfil, esc=None, giro=None, cima=(0, 0, 1), tampa=True):
    """Passa um perfil 2D por um caminho 3D. esc escala o perfil em cada ponto."""
    cam = np.asarray(cam, float); n = len(cam); k = len(perfil)
    t = uni(np.gradient(cam, axis=0)) if n > 1 else np.array([[1, 0, 0.]])
    esc = np.ones(n) if esc is None else np.asarray(esc, float)
    if esc.ndim == 1: esc = np.stack([esc, esc], -1)
    up = np.asarray(cima, float)
    if abs(np.dot(up, t[0])) > .95: up = np.array([0, 1., 0]) if abs(t[0][1]) < .9 else np.array([1., 0, 0])
    b = uni(up - np.dot(up, t[0]) * t[0]); v = []; loc = []
    comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cam, axis=0), axis=1))])
    for i in range(n):
        b = uni(b - np.dot(b, t[i]) * t[i])
        l = np.cross(b, t[i])
        p = np.asarray(perfil) * esc[i]
        if giro is not None:
            c, s = math.cos(giro[i]), math.sin(giro[i]); p = np.stack([p[:, 0] * c - p[:, 1] * s, p[:, 0] * s + p[:, 1] * c], -1)
        v.append(cam[i] - p[:, :1] * l + p[:, 1:] * b)
        loc.append(np.stack([np.full(k, comp[i]), p[:, 0], p[:, 1]], -1))
    f = [_aneis(n, k)]
    if tampa: f += [tuple(range(k - 1, -1, -1)), tuple(range((n - 1) * k, n * k))]
    return Malha(np.concatenate(v), f, np.concatenate(loc))

def caixa(L, W, H, ch=.02, seg=1, onda=0, s=0, afina=1):
    """Caixa chanfrada ao longo de x, centrada em xy, com base em z=0. onda entorta."""
    ch = min(ch, L * .4, W * .4, H * .4)
    x = np.concatenate([[-L / 2, -L / 2 + ch], np.linspace(-L / 2 + ch, L / 2 - ch, seg + 1)[1:-1], [L / 2 - ch, L / 2]])
    n = len(x); cam = np.zeros((n, 3)); cam[:, 0] = x
    if onda:
        cam[:, 1] += onda * ruido(np.stack([x * 1.7, x * 0 + s * 3.1], -1), s)
        cam[:, 2] += onda * .5 * ruido(np.stack([x * 1.7, x * 0 + s * 5.3], -1), s + 7)
    e = np.ones((n, 2)); e[0] = e[-1] = [(W - 2 * ch) / W, 1]
    e[:, 0] *= np.interp(x, [-L / 2, L / 2], [1, afina])
    m = varre(cam, ret(W, H, ch), e)
    k = 8                                       # chanfro também no topo das pontas
    for i in (0, n - 1):
        z = m.v[i * k:(i + 1) * k, 2]; c = cam[i, 2]
        m.v[i * k:(i + 1) * k, 2] = c + np.clip(z - c, ch, H - ch)
    return m

def cubo(x0, x1, y0, y1, z0, z1, ch=.02, **k):
    return caixa(x1 - x0, y1 - y0, z1 - z0, ch, **k).t(T((x0 + x1) / 2, (y0 + y1) / 2, z0))

def revol(perf, n=24, irr=0, s=0, ang=TAU, tampa=True):
    """Sólido de revolução: perf = [(raio, z), ...] de baixo para cima. tampa=False para aros."""
    perf = np.asarray(perf, float); a = np.arange(n) / n * ang
    v = np.stack([perf[:, :1] * np.cos(a), perf[:, :1] * np.sin(a), np.repeat(perf[:, 1:], n, 1)], -1).reshape(-1, 3)
    if irr:
        v[:, :2] *= 1 + irr * ruido(v * 2.3 + s, s)[:, None]
    comp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(perf, axis=0), axis=1))])
    loc = np.stack([np.repeat(comp[:, None], n, 1), a[None] * np.maximum(perf[:, :1], .1), np.zeros((len(perf), n))], -1).reshape(-1, 3)
    f = [_aneis(len(perf), n)] + ([tuple(range((len(perf) - 1) * n, len(perf) * n))] if tampa else [])
    return Malha(v, f, loc)

def cil(r, h, n=20, ch=.02, r2=None, irr=0, s=0):
    r2 = r if r2 is None else r2; ch = min(ch, h * .4, r2 * .5)
    return revol([(r, 0), (r2 + (r - r2) * ch / h, h - ch), (r2 - ch, h)], n, irr, s)

def tubo(cam, r, n=8, tampa=True):
    r = np.asarray(r, float)
    esc = np.full(len(cam), float(r)) if r.ndim == 0 else r
    return varre(cam, circ(1, n), esc, tampa=tampa)

_ico = {}
def esfera(sub=3):
    if sub in _ico: return Malha(_ico[sub].v.copy(), _ico[sub].f)
    g = (1 + 5 ** .5) / 2
    v = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    v = [tuple(uni(q)) for q in v]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        c = {}; nf = []
        def meio(a, b):
            k = (min(a, b), max(a, b))
            if k not in c:
                c[k] = len(v); v.append(tuple(uni(np.add(v[a], v[b]))))
            return c[k]
        for a, b, d in f:
            x, y, z = meio(a, b), meio(b, d), meio(d, a)
            nf += [(a, x, z), (b, y, x), (d, z, y), (x, y, z)]
        f = nf
    _ico[sub] = Malha(np.array(v), [np.array(f)])
    return Malha(_ico[sub].v.copy(), _ico[sub].f)

def pedra(rx, ry, rz, s=0, planos=14, rug=.12, sub=4, corte=.72):
    """Pedra lascada: bola deformada e cortada por planos sorteados. Base em z=0 (enterrada)."""
    r = np.random.default_rng(s + 991)
    m = esfera(sub); v = m.v
    v = v * (1 + .28 * ruido(v * 1.1 + s * 7.7, s)[:, None])
    for i in range(planos):
        d = uni(r.normal(size=3) * [1, 1, .8] + [0, 0, .15]); h = r.uniform(corte, corte + .24)
        e = v @ d - h; v = v - np.where(e > 0, e, 0)[:, None] * d * .93
    v = v * (1 + rug * fbm(v * 3 + s, 3, s + 3)[:, None])
    v = v * [rx, ry, rz]
    v[:, 2] += rz * .35
    return Malha(v, m.f, v.copy())

def bola(rx, ry=None, rz=None, s=0, irr=0, sub=3, fr=1.5):
    ry = rx if ry is None else ry; rz = rx if rz is None else rz
    m = esfera(sub)
    if irr: m.v = m.v * (1 + irr * fbm(m.v * fr + s * 3.3, 2, s)[:, None])
    m.v = m.v * [rx, ry, rz]; m.loc = m.v.copy(); return m

def grade(x0, x1, y0, y1, nx, ny, fn, saia=None):
    """Superfície z = fn(x, y); fn pode devolver (x, y, z)."""
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    r = fn(X, Y)
    if isinstance(r, tuple): v = np.stack(np.broadcast_arrays(*r), -1).reshape(-1, 3).astype(float)
    else: v = np.stack([X, Y, np.broadcast_to(r, X.shape)], -1).reshape(-1, 3)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
    return Malha(v, [np.stack([i, i + 1, i + nx + 1, i + nx], -1)], np.stack([X, Y, X * 0], -1).reshape(-1, 3))

def _recua(p, d):
    a = np.roll(p, 1, 0); b = np.roll(p, -1, 0)
    e1 = uni(p - a); e2 = uni(b - p)
    n1 = np.stack([-e1[:, 1], e1[:, 0]], -1); n2 = np.stack([-e2[:, 1], e2[:, 0]], -1)
    m = uni(n1 + n2); c = np.maximum((m * n1).sum(-1, keepdims=True), .35)
    return p + m * d / c

def extr(pol, z0, z1, ch=.02):
    """Polígono (anti-horário) erguido de z0 a z1, com chanfro no topo."""
    p = np.asarray(pol, float); k = len(p)
    A = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    if A < 0: p = p[::-1]
    q = _recua(p, ch) if ch else p
    an = [np.c_[p, np.full(k, z0)], np.c_[p, np.full(k, z1 - ch)]] + ([np.c_[q, np.full(k, z1)]] if ch else [])
    return Malha(np.concatenate(an), [_aneis(len(an), k), tuple(range((len(an) - 1) * k, len(an) * k))])

def disco(r, n=32, irr=0, s=0, ry=None):
    a = np.arange(n) / n * TAU
    q = 1 + irr * ruido(np.stack([np.cos(a) * 1.7 + s, np.sin(a) * 1.7], -1), s)
    return np.stack([np.cos(a) * r * q, np.sin(a) * (r if ry is None else ry) * q], -1)

def linha(*pts, n=8):
    """Curva suave (Catmull-Rom) pelos pontos dados."""
    p = np.array(pts, float); p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]); o = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, n, endpoint=i == len(p) - 3)[:, None]
        a, b, c, d = p[i - 1:i + 3]
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o)

def dentro(p, pol):
    x, y = p[..., 0], p[..., 1]; r = np.zeros(x.shape, bool); n = len(pol)
    for i in range(n):
        (x1, y1), (x2, y2) = pol[i], pol[(i + 1) % n]
        if y1 == y2: continue
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
        r ^= c
    return r

# ------------------------------------------------------------------ peça
class Peca:
    def __init__(s, semente=0):
        s.r = np.random.default_rng(semente); s.semente = semente
        s.blocos = []; s.mats = []; s.quadro = None; s.centra = True; s.luz = False
    def _mat(s, acab):
        if acab not in s.mats: s.mats.append(acab)
        return s.mats.index(acab)
    def cores(s, cor, n, var=.05):
        """n cores sorteadas de uma lista de tons, com pequena variação de valor e matiz."""
        if isinstance(cor, np.ndarray) and cor.ndim == 2: return cor
        if isinstance(cor, (str, np.ndarray)): cor = [cor]
        c = np.array([hexa(x) for x in cor])[s.r.integers(0, len(cor), n)]
        return np.clip(c * (1 + var * s.r.uniform(-1, 1, (n, 1))) + var * .12 * s.r.uniform(-1, 1, (n, 3)), 0, 1)
    def add(s, m, cor, acab="liso", mat=None, var=.05, brilho=0, reflexo=None, nrm=None, peso=0, tinta=None):
        """Junta uma malha à peça. tinta(v) pode devolver multiplicador de cor por vértice."""
        if mat is not None: m = m.t(mat)
        n = len(m.v)
        c = cor if isinstance(cor, np.ndarray) and cor.ndim == 2 else np.repeat(s.cores(cor, 1, var), n, 0)
        if tinta is not None: c = np.clip(c * tinta(m.v).reshape(n, -1), 0, 1)
        s._bloco(m.v, m.f, m.loc, m.suave, c, np.full(n, s.r.random()), acab, brilho, reflexo, nrm, peso)
        return m
    def inst(s, m, mats, cor, acab="liso", var=.07, brilho=0, reflexo=None, nrm=None, peso=0, tinta=None):
        """Muitas cópias de uma malha. mats (K,4,4). cor: lista de tons ou (K,3). nrm (K,3)."""
        mats = np.asarray(mats, float)
        if len(mats) == 0: return
        K, n = len(mats), len(m.v)
        v = (np.einsum("kij,nj->kni", mats[:, :3, :3], m.v) + mats[:, None, :3, 3]).reshape(-1, 3)
        f = []; of = np.arange(K) * n
        for q in m.f:
            q = np.array([q]) if isinstance(q, tuple) else q
            f.append((q[None] + of[:, None, None]).reshape(-1, q.shape[1]))
        c = np.repeat(s.cores(cor, K, var), n, 0)
        if tinta is not None: c = np.clip(c * np.tile(np.asarray(tinta).reshape(n, -1), (K, 1)), 0, 1)
        nn = None if nrm is None else np.repeat(nrm, n, 0)
        br = np.repeat(brilho, n) if isinstance(brilho, np.ndarray) else brilho
        s._bloco(v, f, np.tile(m.loc, (K, 1)), m.suave, c, np.repeat(s.r.random(K), n), acab, br, reflexo, nn, peso)
    def _bloco(s, v, f, loc, suave, cor, sem, acab, brilho, reflexo, nrm, peso):
        n = len(v)
        if reflexo is None: reflexo = ACAB[acab if isinstance(acab, str) else acab[0]].get("refl", .1)
        s.blocos.append(dict(v=v, f=f, loc=loc, suave=suave, cor=cor, mat=s._mat(acab),
            par=np.stack([sem, np.broadcast_to(brilho, n), np.broadcast_to(reflexo, n)], -1).astype(float),
            nrm=np.zeros((n, 3)) if nrm is None else nrm, peso=np.full(n, float(peso))))
        if np.max(brilho) > 0: s.luz = True
    def marca(s): return len(s.blocos)
    def deforma(s, fn, de=0):
        """fn(v) -> v em tudo o que entrou desde a marca."""
        for b in s.blocos[de:]: b["v"] = fn(b["v"].copy())
    def move(s, m, de=0):
        for b in s.blocos[de:]:
            b["v"] = b["v"] @ m[:3, :3].T + m[:3, 3]
            if b["peso"][0] > 0: b["nrm"] = uni(b["nrm"] @ m[:3, :3].T)
    def limites(s):
        v = np.concatenate([b["v"] for b in s.blocos]); return v.min(0), v.max(0)

# ------------------------------------------------------------------ acabamentos (materiais)
# mancha: (escala, força)  veio: (escala ao longo, através, força)  gran: (escala, força)
# camada: [(cor, quantidade 0..1, escala, vale)] manchas de outra cor por cima (musgo, ferrugem, sujeira)
ACAB = {
    "liso":     dict(mancha=(2.2, .10), relevo=.0, refl=.12),
    "folha":    dict(mancha=(1.2, .10), relevo=.0, refl=.10, ao=.85, fundo=.30),
    "madeira":  dict(mancha=(1.6, .20), veio=(1.1, 11, .30), relevo=.010, refl=.10),
    "madeira_velha": dict(mancha=(2.0, .26), veio=(1.3, 13, .38), relevo=.014, refl=.08, camada=[("#8d9184", .34, 1.6, .5)]),
    "casca":    dict(mancha=(2.5, .22), veio=(2.2, 9, .30), relevo=.02, refl=.06, fundo=.06, ao=.8),
    "pedra":    dict(mancha=(1.5, .24), gran=(7, .16), relevo=.018, refl=.10),
    "pedra_musgo": dict(mancha=(1.5, .24), gran=(7, .16), relevo=.018, refl=.10, camada=[("#6d7a3c", .36, 1.5, .8)]),
    "telha":    dict(mancha=(1.3, .20), gran=(6, .12), relevo=.008, refl=.10, camada=[("#6f7a3e", .22, .75, .7), ("#4a3730", .22, 1.1, .5)]),
    "telha_limpa": dict(mancha=(1.0, .14), gran=(6, .08), relevo=.006, refl=.12, camada=[("#5a4238", .14, .8, .5)]),
    "ardosia":  dict(mancha=(1.4, .22), gran=(5, .14), relevo=.010, refl=.22, camada=[("#6b7a58", .26, .8, .7), ("#2b2f33", .25, 1.2, .5)]),
    "palha":    dict(mancha=(1.1, .18), veio=(.8, 14, .22), relevo=.010, refl=.06, camada=[("#7b7340", .20, .7, .6)]),
    "tecido":   dict(mancha=(1.4, .14), gran=(9, .06), relevo=.006, refl=.05),
    "metal":    dict(mancha=(1.8, .20), gran=(6, .10), relevo=.004, refl=.65),
    "ferro":    dict(mancha=(2.4, .24), gran=(7, .16), relevo=.008, refl=.45, camada=[("#8a4b2a", .26, 2.2, .5)]),
    "ouro":     dict(mancha=(2.2, .22), relevo=.004, refl=.8),
    "osso":     dict(mancha=(2.6, .16), gran=(6, .10), relevo=.008, refl=.12, camada=[("#8b7a52", .26, 2.4, .5)]),
    "agua":     dict(mancha=(1.0, .16), relevo=.0, refl=.95),
    "vidro":    dict(mancha=(.8, .18), relevo=.0, refl=1.0),
    "luz":      dict(mancha=(1.2, .06), relevo=.0, refl=.1, ao=0),
    "terra":    dict(mancha=(1.8, .24), gran=(8, .2), relevo=.02, refl=.05),
    "concreto": dict(mancha=(.7, .16), gran=(5, .08), relevo=.006, refl=.12, camada=[("#5a574f", .15, .6, .5)]),
    "chapa":    dict(mancha=(1.1, .18), gran=(5, .10), relevo=.004, refl=.5, camada=[("#7a4a2e", .24, 1.3, .5), ("#1d2128", .22, .9, .5)]),
    "laje":     dict(mancha=(.6, .20), gran=(4, .10), relevo=.005, refl=.30, camada=[("#1c212b", .30, .55, .5)]),
    "lataria":  dict(mancha=(.9, .12), relevo=.0, refl=.65, ao=.8, fundo=.10),
    "lataria_suja": dict(mancha=(1.1, .18), gran=(5, .06), relevo=.0, refl=.5, ao=.8, fundo=.10, camada=[("#6b4430", .20, 1.6, .5)]),
    "pintura":  dict(mancha=(.8, .10), relevo=.0, refl=.6),
}

def _material(chave):
    nome = str(chave)
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    a = dict(ACAB[chave if isinstance(chave, str) else chave[0]])
    if not isinstance(chave, str): a.update(dict(chave[1:]))
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    def no(t, **k):
        n = N.new("ShaderNode" + t)
        for q, w in k.items(): setattr(n, q, w)
        return n
    def liga(x, soc):
        if hasattr(x, "links") or isinstance(x, bpy.types.NodeSocket): L.new(x, soc)
        else: soc.default_value = x
    def mt(op, x, y=0., c=False):
        n = no("Math", operation=op, use_clamp=c); liga(x, n.inputs[0]); liga(y, n.inputs[1]); return n.outputs[0]
    def vm(op, x, y=None):
        n = no("VectorMath", operation=op); liga(x, n.inputs[0])
        if y is not None: liga(y, n.inputs[3] if op == "SCALE" else n.inputs[1])
        return n.outputs[0]
    def faixa(x, a0, a1, b0, b1, tipo="LINEAR"):
        n = no("MapRange", interpolation_type=tipo); liga(x, n.inputs[0])
        for i, q in enumerate((a0, a1, b0, b1)): liga(q, n.inputs[i + 1])
        return n.outputs[0]
    def mix(t, x, y, modo="MIX"):
        n = no("MixRGB", blend_type=modo); liga(t, n.inputs[0]); liga(x, n.inputs[1]); liga(y, n.inputs[2]); return n.outputs[0]
    def rui(vec, esc, det=2, rug=.55, dist=0):
        n = no("TexNoise"); liga(vec, n.inputs["Vector"]); n.inputs["Scale"].default_value = esc
        n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = rug; n.inputs["Distortion"].default_value = dist
        return n.outputs["Fac"]
    def atr(x): return no("Attribute", attribute_name=x)
    cor = atr("cor").outputs["Color"]
    par = no("SeparateXYZ"); L.new(atr("par").outputs["Vector"], par.inputs[0]); sem, bri, ref = par.outputs
    ex = no("SeparateXYZ"); L.new(atr("extra").outputs["Vector"], ex.inputs[0]); peso, alt, spe = ex.outputs
    geo = no("NewGeometry"); pos = geo.outputs["Position"]
    pz = no("SeparateXYZ"); L.new(pos, pz.inputs[0]); z = pz.outputs[2]
    des = no("CombineXYZ"); L.new(mt("MULTIPLY", sem, 91.), des.inputs[0]); L.new(mt("MULTIPLY", sem, 57.), des.inputs[1]); L.new(mt("MULTIPLY", sem, 23.), des.inputs[2])
    loc = vm("ADD", atr("loc").outputs["Vector"], des.outputs[0])
    dp = no("CombineXYZ"); L.new(mt("MULTIPLY", spe, 13.), dp.inputs[0]); L.new(mt("MULTIPLY", spe, 29.), dp.inputs[1])
    mun = vm("ADD", pos, dp.outputs[0])
    # 1) manchas largas em degraus macios: a pincelada de guache
    esc, fo = a["mancha"]
    n1 = rui(mun, esc, 2.5, .55, .6)
    d1 = faixa(faixa(n1, .36, .46, 0, 1, "SMOOTHSTEP"), 0, 1, -1, 0)
    d2 = faixa(n1, .53, .62, 0, 1, "SMOOTHSTEP")
    tom = mt("ADD", mt("MULTIPLY", mt("ADD", d1, d2), fo), 1.)
    n2 = rui(loc, esc * 2.1, 2, .5, .4)
    tom = mt("MULTIPLY", tom, faixa(n2, .35, .65, 1 - fo * .6, 1 + fo * .5, "SMOOTHSTEP"))
    alt_b = None
    if "veio" in a:
        ax, at, fv = a["veio"]
        es = no("Mapping"); L.new(loc, es.inputs[0]); es.inputs["Scale"].default_value = (ax, at, at)
        nv = rui(es.outputs[0], 1., 2, .5, .5)
        tom = mt("MULTIPLY", tom, faixa(nv, .38, .52, 1 - fv, 1.03, "SMOOTHSTEP"))
        alt_b = nv
    if "gran" in a:
        eg, fg = a["gran"]; ng = rui(loc, eg, 2, .5)
        tom = mt("MULTIPLY", tom, faixa(ng, .36, .5, 1 - fg, 1.02, "SMOOTHSTEP"))
        alt_b = ng if alt_b is None else mt("ADD", alt_b, ng)
    c = vm("SCALE", cor, tom)
    # sombra de tom puxa para o frio, claro puxa para o quente
    c = mix(faixa(tom, .65, 1., .30, 0), c, vm("MULTIPLY", c, (.88, .96, 1.06)))
    nz = no("SeparateXYZ"); L.new(geo.outputs["Normal"], nz.inputs[0])
    refl = ref
    for cc, q, ec, vale in a.get("camada", []):
        nc = rui(mun, ec, 4, .62, .3); nd = rui(loc, 5., 2)
        w = mt("ADD", nc, mt("MULTIPLY", mt("SUBTRACT", nd, .5), .30))
        k = faixa(w, .66 - q * .42, .70 - q * .42 + .05, 0, 1, "SMOOTHSTEP")
        k = mt("MULTIPLY", k, .88)
        h = hexa(cc); t2 = faixa(nd, .3, .7, .78, 1.18)
        cor2 = no("CombineXYZ")
        for i in range(3): L.new(mt("MULTIPLY", t2, float(h[i])), cor2.inputs[i])
        c = mix(k, c, cor2.outputs[0]); refl = mt("MULTIPLY", refl, faixa(k, 0, 1, 1, .35))
    # 2) base mais fria e escura, topo mais claro
    fz = a.get("fundo", .16)
    q = faixa(mt("DIVIDE", z, alt), 0, 1, 0, 1)
    c = mix(1., c, mix(q, (1 - fz * 1.25, 1 - fz, 1 - fz * .75, 1), (1.05, 1.04, 1.01, 1)), "MULTIPLY")
    # 3) fresta
    ao = a.get("ao", 1.)
    if ao:
        o1 = no("AmbientOcclusion", samples=3); o1.inputs["Distance"].default_value = .16
        o2 = no("AmbientOcclusion", samples=3); o2.inputs["Distance"].default_value = .75
        ob = mt("MULTIPLY", faixa(o1.outputs["AO"], .15, .95, 1 - .50 * ao, 1), faixa(o2.outputs["AO"], .1, .95, 1 - .52 * ao, 1))
        ob = mt("MAXIMUM", ob, bri)
        c = mix(ob, vm("MULTIPLY", c, (.16, .17, .24)), c)
    em = no("Emission"); L.new(c, em.inputs[0])
    out = no("OutputMaterial"); L.new(em.outputs[0], out.inputs[0])
    # normal: relevo fino + normal emprestada (copa das árvores)
    nor = geo.outputs["Normal"]
    if a.get("relevo") and alt_b is not None:
        b = no("Bump"); b.inputs["Strength"].default_value = 1; b.inputs["Distance"].default_value = a["relevo"]; L.new(alt_b, b.inputs["Height"]); nor = b.outputs[0]
    nor = vm("NORMALIZE", vm("ADD", vm("SCALE", nor, mt("SUBTRACT", 1., peso)), vm("SCALE", atr("nrm").outputs["Vector"], peso)))
    av = no("OutputAOV"); av.name = "nor"; L.new(vm("ADD", vm("SCALE", nor, .5), (.5, .5, .5)), av.inputs[0])
    da = no("CombineXYZ"); L.new(z, da.inputs[0]); L.new(bri, da.inputs[1]); L.new(refl, da.inputs[2])
    av = no("OutputAOV"); av.name = "dat"; L.new(da.outputs[0], av.inputs[0])
    return m

# ------------------------------------------------------------------ render
def prepara(amostras=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene; c.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try:
        pr.compute_device_type = "OPTIX"; pr.get_devices()
        for d in pr.devices: d.use = d.type == "OPTIX"
        c.cycles.device = "GPU"
    except Exception as e: print("sem placa:", e)
    c.cycles.samples = amostras; c.cycles.use_adaptive_sampling = False; c.cycles.use_denoising = False; c.cycles.seed = 7
    c.cycles.max_bounces = 0; c.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; c.cycles.filter_width = 1.4
    c.render.film_transparent = True; c.render.use_persistent_data = False; c.render.resolution_percentage = 100
    c.view_settings.view_transform = "Raw"; c.display_settings.display_device = "sRGB"
    w = bpy.data.worlds.new("w"); w.use_nodes = False; w.color = (0, 0, 0); c.world = w
    vl = c.view_layers[0]
    for n in ("nor", "dat"):
        a = vl.aovs.add(); a.name = n; a.type = "COLOR"
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); c.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.location = (0, 0, 30); cam.data.clip_end = 60; c.camera = cam
    c.use_nodes = True; nt = c.node_tree; nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers"); fo = nt.nodes.new("CompositorNodeOutputFile")
    fo.format.file_format = "OPEN_EXR"; fo.format.color_depth = "32"; fo.format.exr_codec = "ZIP"; fo.format.color_mode = "RGBA"
    fo.file_slots.clear()
    for s in ("Image", "nor", "dat"): fo.file_slots.new(s); nt.links.new(rl.outputs[s], fo.inputs[s])
    comp = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], comp.inputs[0])
    # chão invisível para a câmera, só para a oclusão
    me = bpy.data.meshes.new("chao"); me.from_pydata([(-40, -40, -.002), (40, -40, -.002), (40, 40, -.002), (-40, 40, -.002)], [], [(0, 1, 2, 3)])
    ch = bpy.data.objects.new("chao", me); c.collection.objects.link(ch); ch.visible_camera = False
    return cam, fo

def _objeto(P, altura):
    vs, li, ls, mi, su = [], [], [], [], []; n = 0
    for b in P.blocos:
        vs.append(b["v"])
        for q in b["f"]:
            q = np.array([q]) if isinstance(q, tuple) else np.asarray(q)
            li.append((q + n).ravel()); ls.append(np.full(len(q), q.shape[1])); mi.append(np.full(len(q), b["mat"])); su.append(np.full(len(q), b["suave"]))
        n += len(b["v"])
    v = np.concatenate(vs); li = np.concatenate(li); ls = np.concatenate(ls); mi = np.concatenate(mi); su = np.concatenate(su)
    me = bpy.data.meshes.new("peca"); me.vertices.add(n); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(len(li)); me.loops.foreach_set("vertex_index", li.astype(np.int32))
    me.polygons.add(len(ls)); st = np.concatenate([[0], np.cumsum(ls)[:-1]])
    me.polygons.foreach_set("loop_start", st.astype(np.int32)); me.polygons.foreach_set("loop_total", ls.astype(np.int32))
    me.polygons.foreach_set("material_index", mi.astype(np.int32)); me.polygons.foreach_set("use_smooth", su)
    me.update(calc_edges=True); me.use_auto_smooth = True; me.auto_smooth_angle = G(38)
    def at(nome, d, tipo="FLOAT_VECTOR"):
        x = me.attributes.new(nome, tipo, "POINT"); x.data.foreach_set("vector", d.astype(np.float32).ravel())
    for k in ("cor", "loc", "par", "nrm"): at(k, np.concatenate([b[k] for b in P.blocos]))
    pe = np.concatenate([b["peso"] for b in P.blocos])
    at("extra", np.stack([pe, np.full(n, altura), np.full(n, float(P.semente % 97))], -1))
    for a in P.mats: me.materials.append(_material(a))
    ob = bpy.data.objects.new("peca", me); bpy.context.scene.collection.objects.link(ob)
    return ob

LISTA = []
def peca(id, familia, nome, grupo, medida=None, chato=False, semente=None, estica=False, quadro=None):
    """Registra a receita. medida = (largura, altura) em quadrados; None mantém o que foi modelado."""
    def d(fn):
        LISTA.append(dict(id=id, familia=familia, nome=nome, grupo=grupo, medida=medida, chato=chato, estica=estica, quadro=quadro,
                          semente=semente if semente is not None else sum(ord(c) * (i * 7 + 3) for i, c in enumerate(id)) % 9973, fn=fn))
        return fn
    return d

def _le(cam):
    im = bpy.data.images.load(cam); im.colorspace_settings.name = "Non-Color"
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1]

def roda(cenario):
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    amostras = 40; lote = (0, 1); so = []
    for a in args:
        if a.startswith("a="): amostras = int(a[2:])
        elif a.startswith("lote="): lote = tuple(int(x) for x in a[5:].split("/"))
        else: so.append(a)
    saida = os.path.join(RAIZ, cenario, "bruto"); exr = os.path.join(RAIZ, cenario, "exr%d" % os.getpid())
    os.makedirs(saida, exist_ok=True); os.makedirs(exr, exist_ok=True)
    ord_ = {}
    for i, q in enumerate(LISTA): ord_[q["id"]] = i
    with open(os.path.join(RAIZ, cenario, "ordem.json"), "w") as f: json.dump([q["id"] for q in LISTA], f)
    faz = [q for q in LISTA if not so or q["id"] in so or q["familia"] in so]
    faz = faz[lote[0]::lote[1]]
    cam, fo = prepara(amostras); fo.base_path = exr
    for q in faz:
        t0 = time.time()
        try:
            P = Peca(q["semente"]); q["fn"](P)
            a, b = P.limites()
            if P.centra and not q["quadro"]:
                P.move(T(-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))
            med = b - a
            if q["medida"]:
                ex, ey = q["medida"][0] / med[0], q["medida"][1] / med[1]
                if not q["estica"]: ex = ey = min(ex, ey)
                P.move(E(ex, ey, 1))
                if max(abs(ex - 1), abs(ey - 1)) > .2: print("  AJUSTE GRANDE", q["id"], round(ex, 2), round(ey, 2))
            a, b = P.limites(); altura = float(max(b[2], .02))
            if q["quadro"]: W, H = q["quadro"]
            else: W, H = 2 * max(-a[0], b[0]) + .08, 2 * max(-a[1], b[1]) + .08
            pw, ph = int(math.ceil(W * DENS / 2)) * 2, int(math.ceil(H * DENS / 2)) * 2
            sc = bpy.context.scene; sc.render.resolution_x = pw * SOBRE; sc.render.resolution_y = ph * SOBRE
            cam.data.ortho_scale = max(pw, ph) / DENS
            ob = _objeto(P, altura)
            bpy.ops.render.render(write_still=False)
            fr = "%04d.exr" % sc.frame_current
            cor, nor, dat = (_le(os.path.join(exr, s + fr)) for s in ("Image", "nor", "dat"))
            np.savez(os.path.join(saida, q["id"] + ".npz"), cor=cor.astype(np.float16), nor=nor[..., :3].astype(np.float16), dat=dat[..., :3].astype(np.float16),
                     meta=json.dumps(dict(id=q["id"], familia=q["familia"], nome=q["nome"], grupo=q["grupo"], altura=altura, luz=bool(P.luz), chato=q["chato"])))
            me = ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
            print("OK %-20s %4dx%-4d alt %.2f  %5d faces  %.1fs" % (q["id"], pw, ph, altura, sum(len(f) if not isinstance(f, tuple) else 1 for bl in P.blocos for f in bl["f"]), time.time() - t0), flush=True)
        except Exception as e:
            import traceback; print("ERRO", q["id"], e); traceback.print_exc()
