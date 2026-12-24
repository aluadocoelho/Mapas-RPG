# Redução das peças pedaço a pedaço, para a vista inclinada. Usado por modelos.py.
# Um simplificador só, para a peça toda, reparte o orçamento entre centenas de pedaços soltos e transforma telha, pedra e
# viga em lascas. Aqui cada pedaço é refeito pela forma que tem: caixa vira caixa de oito cantos, pedra vira bloco, tubo
# perde anéis e lados até a tolerância. Nenhum pedaço some por falta de orçamento, então a silhueta fecha.
# Cada face nova sabe quais faces da peça original ela cobre: é por elas que se decide se alguém a vê e de que cor ela é.
import math, numpy as np
import base, bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

class Tr(np.ndarray):
    """Faces em grade que lembram como foram feitas: g = dict(tipo, n anéis, k pontos por anel, fecha, ...)."""
    def __array_finalize__(s, o): s.g = getattr(o, "g", None)
def marca(q, **g): r = np.asarray(q).view(Tr); r.g = g; return r

def liga():
    """Troca as formas de base.py antes de os outros módulos as importarem. As malhas saem idênticas, só que etiquetadas."""
    an, cx, ex, es = base._aneis, base.caixa, base.extr, base.esfera
    base._aneis = lambda n, k, fecha=True: marca(an(n, k, fecha), tipo="aneis", n=n, k=k, fecha=fecha)
    def caixa(L, W, H, ch=.02, *a, **q):
        m = cx(L, W, H, ch, *a, **q); c = min(ch, L * .4, W * .4, H * .4); c = min(c, W * .45, H * .45); g = m.f[0].g; m.f[0] = marca(m.f[0], **{**g, "tipo": "caixa", "r": c / max(W - 2 * c, 1e-6)}); return m
    def extr(pol, z0, z1, ch=.02):
        m = ex(pol, z0, z1, ch); m.f[0] = marca(m.f[0], **{**m.f[0].g, "tipo": "extr", "r": ch / max(z1 - ch - z0, 1e-6) if ch else 0}); return m
    def esfera(sub=3): m = es(sub); m.f = [marca(m.f[0], tipo="ico", sub=sub)]; return m
    base.caixa, base.extr, base.esfera = caixa, extr, esfera
    bl = base.Peca._bloco; ins = base.Peca.inst
    def bloco(s, v, f, loc, *a): bl(s, v, f, loc, *a); s.blocos[-1].update(molde=(f, 1, len(v)))
    def inst(s, m, mats, cor, acab="liso", *a, **k):
        n0 = len(s.blocos); ins(s, m, mats, cor, acab, *a, **k)
        if len(s.blocos) > n0: s.blocos[-1].update(molde=(m.f, len(mats), len(m.v)), copias=(len(mats), len(m.v), acab))
    base.Peca._bloco, base.Peca.inst = bloco, inst

def liga_pedra(formas):
    b0 = formas.bloco
    def bloco(*a, **k): m = b0(*a, **k); m.f = [marca(m.f[0], tipo="pedra", sub=3)]; return m
    formas.bloco = bloco

def desvio(P, a, b):
    """Maior distância dos pontos entre a e b (eixo 0) à reta que liga as pontas."""
    q = P[a + 1:b]; d = P[b] - P[a]; l = (d * d).sum(-1); t = np.clip(((q - P[a]) * d).sum(-1) / np.maximum(l, 1e-12), 0, 1); e = np.linalg.norm(q - P[a] - t[..., None] * d, axis=-1); e = e.reshape(len(q), -1).max(1); i = int(e.argmax()); return e[i], a + 1 + i
def poda(P, tol, fecha=False, mn=2):
    """Quais fatias (eixo 0) ficam para ninguém se afastar mais que tol."""
    n = len(P)
    if fecha:
        P = np.concatenate([P, P[:1]]); e = np.linalg.norm(P[:n] - P[:1], axis=-1).reshape(n, -1).max(1); fica = {0, int(e.argmax()), n}
    else: fica = {0, n - 1}
    fila = sorted(fica); fila = [(a, b) for a, b in zip(fila, fila[1:]) if b > a + 1]; h = []
    for a, b in fila: h.append((*desvio(P, a, b), a, b))
    while h:
        h.sort(); e, i, a, b = h.pop()
        if e < tol and len(fica) - fecha >= mn: break
        if e < 1e-7: break
        fica.add(i)
        for c, d in ((a, i), (i, b)):
            if d > c + 1: h.append((*desvio(P, c, d), c, d))
    r = sorted(fica); return np.array(r[:-1] if fecha else r)

def densa(G, fecha, lim=1.3):
    """Vão comprido ganha pontos no meio, para a sombra das quinas ter onde morar. G (K, n, m, 3): divide ao longo do eixo 1."""
    n = G.shape[1]; pr, de = [], []
    for i in range(n if fecha else n - 1):
        a, b = G[:, i], G[:, (i + 1) % n]; q = max(1, int(math.ceil(np.linalg.norm(b - a, axis=-1).max(1).mean() / lim)))
        for z in range(q): pr.append(a + (b - a) * (z / q)); de.append(i)
    if not fecha: pr.append(G[:, -1])
    return np.stack(pr, 1), np.array(de)

def treli(q):
    """Reconhece uma grade aberta escrita à mão: (i, i+1, i+w+1, i+w)."""
    q = np.asarray(q)
    if q.ndim != 2 or q.shape[1] != 4 or len(q) < 2: return None
    w = q[0, 3] - q[0, 0]
    if w < 2 or (q[:, 1] - q[:, 0] != 1).any() or (q[:, 3] - q[:, 0] != w).any() or (q[:, 2] - q[:, 3] != 1).any() or len(q) % (w - 1): return None
    n = len(q) // (w - 1) + 1; i = (np.arange(n - 1)[:, None] * w + np.arange(w - 1)[None]).ravel() + q[0, 0]
    return dict(tipo="aneis", n=n, k=int(w), fecha=False) if (q[:, 0] == i).all() else None

def fatia(pol):
    """Tampa: polígono qualquer em triângulos."""
    k = len(pol)
    if k == 3: return [(0, 1, 2)]
    if k == 4: return [(0, 1, 2), (0, 2, 3)]
    # corta orelhas no plano da própria tampa: serve à lua e à estrela, que o leque direto taparia por fora
    pol = np.asarray(pol, float); nn = sum((np.cross(pol[i], pol[(i + 1) % k]) for i in range(k)), np.zeros(3)); e = int(np.abs(nn).argmax()); p = np.delete(pol, e, 1); s = 1 if (nn[e] > 0) == (e != 1) else -1
    z = lambda a, b, c: s * ((p[b][0] - p[a][0]) * (p[c][1] - p[a][1]) - (p[b][1] - p[a][1]) * (p[c][0] - p[a][0])); vivo = list(range(k)); r = []
    while len(vivo) > 3:
        n = len(vivo); tenta = [(vivo[i - 1], vivo[i], vivo[(i + 1) % n]) for i in range(n)]
        boas = [t for t in tenta if z(*t) > 1e-12 and not any(z(t[0], t[1], q) >= 0 and z(t[1], t[2], q) >= 0 and z(t[2], t[0], q) >= 0 for q in vivo if q not in t)]
        t = max(boas or tenta, key=lambda t: z(*t) / (np.linalg.norm(p[t[2]] - p[t[0]]) + 1e-9) ** 2); r.append(t); vivo.remove(t[1])
    return r + [tuple(vivo)]

EIXO = [(0, 1), (0, -1), (1, 1), (1, -1), (2, 1), (2, -1)]
def avesso(b):
    """Corpo fechado cujas faces nasceram viradas para dentro (caixa e tubo de base.py): -1. Corpo certo: 1. Com a boca aberta: -2 e 2. Superfície aberta, que se vê dos dois lados: 0."""
    molde, K, nv = b["molde"]; tp = [(getattr(q, "g", None) or {}) for q in molde if not isinstance(q, tuple)]; tampa = any(isinstance(q, tuple) for q in molde)
    if not tp or not all(g.get("tipo") in ("caixa", "extr", "pedra", "ico") or (g.get("tipo") == "aneis" and g["fecha"] and tampa) for g in tp): return 0
    v = b["v"][:nv]; f = 0.; ar = np.concatenate([np.sort(np.stack([q[:, i], q[:, (i + 1) % q.shape[1]]], 1), 1) for q in (np.array([q]) if isinstance(q, tuple) else np.asarray(q) for q in molde) for i in range(q.shape[1])])
    u, n = np.unique(ar, axis=0, return_counts=True); solta = np.unique(u[n == 1]); c = v[solta].mean(0) if len(solta) else (v.max(0) + v.min(0)) / 2       # boca aberta (chapéu, sino): do plano dela a tampa que falta não pesa
    for q in molde:
        q = np.array([q]) if isinstance(q, tuple) else np.asarray(q)
        for i in range(1, q.shape[1] - 1): f += np.einsum("ij,ij->", np.cross(v[q[:, i]] - v[q[:, 0]], v[q[:, i + 1]] - v[q[:, 0]]), v[q[:, 0]] - c)
    return (1 if f >= 0 else -1) * (2 if len(solta) else 1)

def reduz(b, tol, teto=700):
    """Um bloco em versão leve: cv vértices, ct triângulos, cp face-mãe de cada um, pp face-mãe de cada face original, suave em graus, fofa (pedra)."""
    molde, K, nv = b["molde"]; tol = tol * 1.7 if K > 24 and nv > 12 else tol          # telha, palha e pedrinha repetidas: basta a silhueta
    w = b["v"].reshape(K, nv, 3); am = w[np.unique(np.linspace(0, K - 1, min(K, 6)).astype(int))]
    conta = lambda l: sum(1 if isinstance(q, tuple) else len(q) for q in l); cortado = conta(b["f"]) < conta(molde) * K       # a receita abriu um rombo neste bloco
    if cortado and K == 1: molde = [q if isinstance(q, tuple) else np.asarray(q) for q in b["f"]]
    CV, CT, CP, PP = [], [], [], []; base_v = 0; base_p = 0; grades = []; suave = 40.; fofa = np.zeros(0, bool)
    def poe(v, t, p, np_, pp):          # v (K, m, 3), t (T, 3) de uma cópia, p (T,), pp por face original de uma cópia
        nonlocal base_v, base_p
        m = v.shape[1]; CV.append(v.reshape(-1, 3)); t = np.asarray(t, int).reshape(-1, 3); o = np.arange(K)[:, None, None]; CT.append((t[None] + o * m + base_v).reshape(-1, 3)); CP.append((np.asarray(p, int)[None] + o[:, :, 0] * np_ + base_p).ravel()); PP.append((np.asarray(pp, int)[None] + o[:, :, 0] * np_ + base_p).ravel()); base_v += K * m; base_p += K * np_
    for q in molde:
        if isinstance(q, tuple):
            q = np.array(q); lo = q.min(); g = next((g for g in grades if g["off"] <= lo < g["off"] + g["n"] * g["k"] and len(q) == g["k"]), None)
            if g is not None:
                r = (lo - g["off"]) // g["k"]; v = g["fim"] if r else g["ini"]; vira = q[0] > q[-1]; v = v[:, ::-1] if vira else v
            else: v = w[:, q]
            t = fatia(v[0]); poe(v, t, np.zeros(len(t)), 1, [0]); continue
        g = getattr(q, "g", None); qa = np.asarray(q); g = dict(g) if g else treli(qa)
        if g and g["tipo"] in ("aneis", "caixa", "extr") and len(qa) != (g["n"] - 1) * (g["k"] - (not g["fecha"])): g = treli(qa)
        if g and g["tipo"] in ("aneis", "caixa", "extr"):
            n, k, off = g["n"], g["k"], int(qa.min()); inv = qa[0, 0] != off; W = w[:, off:off + n * k].reshape(K, n, k, 3); fe = g["fecha"]
            if g["tipo"] == "caixa" and k == 8 and n >= 4 and np.linalg.norm(W[0, n // 2, 0] - W[0, n // 2, 1]) * g["r"] < .05:      # chanfro largo (vagão, lataria) continua chanfro
                r = g["r"]; S = W[:, 1:-1]; c = np.stack([S[:, :, 0] + (S[:, :, 0] - S[:, :, 1]) * r, S[:, :, 1] + (S[:, :, 1] - S[:, :, 0]) * r, S[:, :, 4] + (S[:, :, 4] - S[:, :, 5]) * r, S[:, :, 5] + (S[:, :, 5] - S[:, :, 4]) * r], 2)
                m = W.mean(2, keepdims=True); c[:, 0] += (m[:, 0] - m[:, 1]); c[:, -1] += (m[:, -1] - m[:, -2]); R = poda(c[np.linspace(0, K - 1, min(K, 6)).astype(int)].transpose(1, 0, 2, 3), tol); G = c[:, R]; col = np.array([0, 1, 1, 2, 2, 2, 3, 3]); lin = np.clip(np.searchsorted(R, np.clip(np.arange(n - 1) - 1, 0, n - 3), "right") - 1, 0, len(R) - 2)
                nc = 4; fech = True
            else:
                if g["tipo"] == "extr" and g["r"] and n == 3: W = np.stack([W[:, 0], W[:, 1] + (W[:, 1] - W[:, 0]) * g["r"]], 1); lin0 = np.array([0, 0])
                else: lin0 = None
                a = W[np.linspace(0, K - 1, min(K, 6)).astype(int)]; R = poda(a.transpose(1, 0, 2, 3), tol); C = poda(a[:, R].transpose(2, 0, 1, 3), tol, fe, (4 if k in (4, 8) else 3) if fe else 2)
                if g["tipo"] == "aneis": suave = max(suave, 72. if fe and k > 6 else 55.)
                if len(qa) > 1500 and (len(R) - 1) * len(C) * 2 > teto: g = None
                else:
                    G = W[:, R][:, :, C]; nc = len(C); fech = fe; col = np.clip(np.searchsorted(C, np.arange(k - (not fe)), "right") - 1, 0, nc - 1); lin = np.clip(np.searchsorted(R, np.arange(W.shape[1] - 1), "right") - 1, 0, len(R) - 2); lin = lin[lin0] if lin0 is not None else lin
            if g:
                n0 = len(R); m0 = nc if fech else nc - 1; G, dr = densa(G, False); G, dc = densa(G.transpose(0, 2, 1, 3), fech); G = G.transpose(0, 2, 1, 3); nr, nc = G.shape[1:3]; i, j = np.meshgrid(np.arange(nr - 1), np.arange(nc if fech else nc - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); e = (j + 1) % nc; A, B, D, E_ = i * nc + j, i * nc + e, (i + 1) * nc + e, (i + 1) * nc + j
                v = G.reshape(K, nr * nc, 3)
                # diagonal mais curta: nada de lasca atravessada
                cu = np.linalg.norm(v[0, A] - v[0, D], axis=1) <= np.linalg.norm(v[0, B] - v[0, E_], axis=1); t = np.where(cu[:, None, None], np.stack([np.stack([A, B, D], 1), np.stack([A, D, E_], 1)], 1), np.stack([np.stack([A, B, E_], 1), np.stack([B, D, E_], 1)], 1)).reshape(-1, 3); t = t[:, ::-1] if inv else t
                pp = (lin[:, None] * m0 + col[None]).ravel(); poe(v, t, np.repeat(dr[i] * m0 + dc[j], 2), (n0 - 1) * m0, pp); grades.append(dict(off=off, n=n, k=k, ini=G[:, 0], fim=G[:, -1])); continue
        lajao = g and g["tipo"] == "pedra" and K == 1 and len(molde) == 1 and np.ptp(am[0], 0).max() > .9        # laje grande e torta: um bloco só deixaria a beirada de fora
        if g and g["tipo"] == "pedra" and not lajao:
            off = int(qa.min()); m = nv if len(molde) == 1 else int(qa.max()) - off + 1; W = w[:, off:off + m]; l = b["loc"].reshape(K, nv, 3)[0, off:off + m]; l = l - (l.max(0) + l.min(0)) / 2; h = np.abs(l).max(0) + 1e-9
            s = np.array([(x, y, z) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]); ix = [int(((l / h) @ z).argmax()) for z in s]; C = W[:, ix]; c = C.mean(1, keepdims=True); C = C + np.clip((C - c) * .09, -.03, .03)
            t = [(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3), (0, 4, 6), (0, 6, 2), (1, 3, 7), (1, 7, 5)]; p = np.repeat([5, 4, 3, 2, 1, 0], 2)
            u = np.cross(l[qa[:, 1] - off] - l[qa[:, 0] - off], l[qa[:, 2] - off] - l[qa[:, 0] - off]) * h; e = np.abs(u).argmax(1); pp = e * 2 + (u[np.arange(len(u)), e] < 0); poe(C, t, p, 6, pp); fofa = True; continue
        if g and g["tipo"] == "ico":
            off = int(qa.min()); ext = np.ptp(am, 1).max(1).mean() / 2; sub = g["sub"]
            for s, e in ((0, .21), (1, .07), (2, .019), (3, .005), (4, .001)):
                if s >= sub or ext * e < tol: break
            s = min(s, sub); fc = np.asarray(base.esfera(s).f[0]); mv = 10 * 4 ** s + 2; C = w[:, off:off + mv]; c = C.mean(1, keepdims=True); C = c + (C - c) * {0: 1.10, 1: 1.03}.get(s, 1.); poe(C, fc, np.arange(len(fc)), len(fc), np.arange(len(qa)) // 4 ** (sub - s)); suave = 180.; continue
        # forma sem etiqueta: fica como está, ou passa pelo simplificador sozinha (malha inteiriça ele reduz bem)
        us, iv = np.unique(qa, return_inverse=True); iv = iv.reshape(qa.shape); t = np.concatenate([iv[:, [0, 1, 2]], iv[:, [0, 2, 3]]]) if qa.shape[1] == 4 else iv; mae = np.tile(np.arange(len(qa)), 2) if qa.shape[1] == 4 else np.arange(len(qa)); suave = max(suave, 55.)
        ar = np.linalg.norm(np.cross(am[0][us][t[:, 1]] - am[0][us][t[:, 0]], am[0][us][t[:, 2]] - am[0][us][t[:, 0]]), axis=1).sum() / 2; alvo = int(np.clip(60 + ar * 120 * (.016 / tol), 60, 120 if lajao else teto)); fofa = fofa or bool(lajao)
        if len(t) <= alvo or K > 1: poe(w[:, us], t, mae, len(qa), np.arange(len(qa)))
        else: v, t = qem(w[0, us], t, alvo); bv = BVHTree.FromPolygons([tuple(z) for z in v], t.tolist()); ce = w[0][qa].mean(1); poe(v[None], t, np.arange(len(t)), len(t), [bv.find_nearest(Vector(z))[2] or 0 for z in ce])
    if cortado and K > 1:
        # cópias cortadas pela metade ou mais somem; as outras ficam inteiras
        ch = lambda q, z=0: {(int(x[0]), int(x[1])) for x in ([q] if isinstance(q, tuple) else q)}; tem = set().union(*(ch(q) for q in b["f"])); novo = []
        for q, pp in zip(molde, PP):
            q = np.atleast_2d(np.array(q)); fica = np.array([(int(x[0]) + o * nv, int(x[1]) + o * nv) in tem for o in range(K) for x in q]); novo.append((pp, fica, len(q)))
        vivas = sum((f.reshape(K, -1).sum(1) for _, f, _ in novo)) * 2 > sum(n for *_, n in novo); PP = [np.where(vivas[np.repeat(np.arange(K), n)], pp, -1)[f] for pp, f, n in novo]
    if sum(map(len, PP)) != conta(b["f"]): raise ValueError("bloco com faces fora da conta: %d e %d" % (sum(map(len, PP)), conta(b["f"])))
    return np.concatenate(CV), np.concatenate(CT), np.concatenate(CP), np.concatenate(PP), base_p, suave, fofa is True

def qem(v, t, alvo):
    ml = bpy.data.meshes.new("q"); ml.from_pydata(v.tolist(), [], t.tolist()); ol = bpy.data.objects.new("q", ml); bpy.context.scene.collection.objects.link(ol); m = ol.modifiers.new("d", "DECIMATE"); m.ratio = min(1, alvo / len(t)); m.use_collapse_triangulate = True
    ev = ol.evaluated_get(bpy.context.evaluated_depsgraph_get()); e = ev.to_mesh(); e.calc_loop_triangles(); V = np.array([z.co for z in e.vertices]); T_ = np.array([z.vertices[:] for z in e.loop_triangles]); ev.to_mesh_clear(); bpy.data.objects.remove(ol); bpy.data.meshes.remove(ml)
    bv = BVHTree.FromPolygons([tuple(z) for z in v], t.tolist())
    for i in range(len(V)):
        p, n, _, d = bv.find_nearest(Vector(V[i]))
        if d > .06: V[i] = p
    # a simplificação às vezes vira a face do avesso
    c = V[T_].mean(1); n = np.cross(V[T_[:, 1]] - V[T_[:, 0]], V[T_[:, 2]] - V[T_[:, 0]])
    for i in range(len(T_)):
        if Vector(n[i]) @ bv.find_nearest(Vector(c[i]))[1] < 0: T_[i] = T_[i][::-1]
    return V, T_

def normais(v, t, suave, fofa=False):
    """Normal de cada canto: média das faces vizinhas que olham quase para o mesmo lado."""
    p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); a = np.linalg.norm(n, axis=1); u = n / np.maximum(a, 1e-12)[:, None]; ch = t.ravel(); o = np.argsort(ch, kind="stable"); ini = np.r_[0, np.nonzero(np.diff(ch[o]))[0] + 1, len(ch)]; r = np.empty((len(ch), 3)); c = math.cos(math.radians(suave))
    for i, f in zip(ini[:-1], ini[1:]):
        q = o[i:f]; fa = q // 3; m = u[fa] @ u[fa].T >= c - 1e-6; r[q] = m @ n[fa]
    r = base.uni(r); r[np.linalg.norm(r, axis=1) < .5] = (0, 0, 1)
    if fofa: r = base.uni(np.repeat(u, 3, 0) + .75 * r) if suave > 90 else r
    return r.reshape(-1, 3, 3), u, a / 2
