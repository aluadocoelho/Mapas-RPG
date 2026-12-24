# As peças do impacto (T-063): o asteroide, a mineração, os quatro distritos, a Peneira e o que tombou.
#   python impacto.py ../modelos/impacto.js [ids...]
# Usa o mesmo desenho de peça de megalopole.py (Obra), mas roda sem o Blender: a sombra de contato é medida aqui, numa grade de cubos.
# Unidade: um quadrado (1,5 m). Frente para -y. Os materiais de 40 a 59 são pintados por js/impacto.js.
import sys, os, types, math, json, base64, gzip, time
import random
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
try: import mathutils
except ImportError: m = types.ModuleType("mathutils"); b = types.ModuleType("mathutils.bvhtree"); b.BVHTree = m.Vector = None; m.bvhtree = b; sys.modules["mathutils"] = m; sys.modules["mathutils.bvhtree"] = b
import megalopole as mg
from megalopole import *
from megalopole import Obra
import megalopole_margem as mm
from megalopole_margem import parede, piso, duna, ferros, trelica, varal, toldo, carcaca
from megalopole_alta import PEDRA
mg.LISTA.clear()                      # daqui para a frente, só as minhas
ROCHA, ANIL, VID, OXIDO, NACAR, FOLE, LISTRA, REJEITO, CORREIA = range(40, 49)

# ---------------------------------------------------------------- pedra
def _h(i, j, k, s): n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def ruido(P, s=0):
    P = np.asarray(P, float); I = np.floor(P).astype(np.int64); f = P - I; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(I[:, 0] + a, I[:, 1] + b, I[:, 2] + c, s) * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return r * 2 - 1
_ico = {}
def ico(n):
    if n in _ico: return _ico[n]
    if n == 0:
        t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); V /= np.linalg.norm(V[0]); F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    else:
        V0, F0 = ico(n - 1); V = [tuple(v) for v in V0]; m = {}; F = []
        def meio(a, b):
            k = (min(a, b), max(a, b))
            if k not in m: q = np.array(V[a]) + np.array(V[b]); m[k] = len(V); V.append(tuple(q / np.linalg.norm(q)))
            return m[k]
        for a, b, c in F0: x, y, z = meio(a, b), meio(b, c), meio(c, a); F += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        V = np.array(V)
    _ico[n] = (V, F); return _ico[n]
def rocha(o, c, r, sem, n=3, mat=ROCHA, tom=1, ext=0, cortes=9, aspero=.12, g=0, inc=0, molda=None, z0=-.4):
    """Pedra lascada: esfera amassada por ruído e aparada por planos. O que passa de z0 para baixo não é desenhado."""
    V, F = ico(n); S = np.random.RandomState(sem); P = V * (1 + aspero * (ruido(V * 1.7 + sem, sem)[:, None] + .5 * ruido(V * 4.1 + sem, sem + 1)[:, None]))
    for _ in range(cortes): q = S.normal(size=3); q /= np.linalg.norm(q); d = S.uniform(.62, .90); e = P @ q; P = P - np.outer(np.maximum(0, e - d), q)
    P = P * r; ca, sa = math.cos(inc), math.sin(inc); P = np.stack([P[:, 0] * ca + P[:, 2] * sa, P[:, 1], -P[:, 0] * sa + P[:, 2] * ca], 1); ca, sa = math.cos(g), math.sin(g); P = np.stack([P[:, 0] * ca - P[:, 1] * sa, P[:, 0] * sa + P[:, 1] * ca, P[:, 2]], 1) + np.array(c)
    if molda: P = molda(P)
    for f in F:
        q = P[list(f)]
        if q[:, 2].max() < z0: continue
        w = np.abs(np.cross(q[1] - q[0], q[2] - q[0])); k = int(np.argmax(w)); uv = [((p[1], p[2]) if k == 0 else (p[0], p[2]) if k == 1 else (p[0], p[1])) for p in q]; o.face([tuple(p) for p in q], [(a + 64, b + 64) for a, b in uv], mat, tom, ext)
    return P
def cristal(o, x, y, z, h, r, dx=0, dy=0, ext=235, tom=0):
    """Lasca de anil: prisma de seis lados com a ponta cortada de viés."""
    n = 6; a0 = o.r.uniform(0, 1); b = [(x + r * math.cos(a0 + k / n * TAU), y + r * math.sin(a0 + k / n * TAU), z - .3) for k in range(n)]; t = [(p[0] + dx * h, p[1] + dy * h, z + h * (.72 + .10 * math.cos(k + a0))) for k, p in enumerate(b)]; c = (x + dx * h * 1.25 + r * .3, y + dy * h * 1.25, z + h)
    for k in range(n): j = (k + 1) % n; o.face([b[k], b[j], t[j], t[k]], [(k * r, 0), (k * r + r, 0), (k * r + r, h), (k * r, h)], ANIL, tom, ext); o.face([t[k], t[j], c], [(0, 0), (r, 0), (r / 2, r)], ANIL, tom, min(255, ext + 15))
def chapa2(o, q, uv, mat, tom=0, ext=0, mat2=None, tom2=None, ext2=None): o.face(q, uv, mat, tom, ext); o.face(q[::-1], uv[::-1], mat if mat2 is None else mat2, tom if tom2 is None else tom2, ext if ext2 is None else ext2)
def malha2(o, f, nu, nv, mat, tom=0, ext=0, esc=(1, 1), dupla=None):
    """Superfície f(u, v) em nu x nv pedaços. dupla: (material, tom, ext) do avesso."""
    P = [[np.array(f(i / nu, j / nv), float) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; uv = [(i / nu * esc[0], j / nv * esc[1]), ((i + 1) / nu * esc[0], j / nv * esc[1]), ((i + 1) / nu * esc[0], (j + 1) / nv * esc[1]), (i / nu * esc[0], (j + 1) / nv * esc[1])]; [o.face([tuple(q[k]) for k in t], [uv[k] for k in t], mat, tom, ext) for t in ((0, 1, 2), (0, 2, 3))]; dupla and [o.face([tuple(q[k]) for k in t], [uv[k] for k in t], *dupla) for t in ((2, 1, 0), (3, 2, 0))]
def curva(P, n=10):
    """Passa macio pelos pontos dados."""
    P = [np.array(p, float) for p in P]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; r = []
    for i in range(1, len(P) - 2):
        for k in range(n): t = k / n; a, b, c, d = P[i - 1:i + 3]; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [P[-2]]
def arco(o, r0, r1, a0, a1, z0, z1, lado, topo=(CONC, 0, 0), n=8, r0b=None, r1b=None, dentro=None):
    """Prédio em arco: parede de fora em r1, de dentro em r0, em volta da origem. Tudo em (material, tom, ext)."""
    r0b = r0 if r0b is None else r0b; r1b = r1 if r1b is None else r1b; dentro = dentro or lado; A_ = [a0 + (a1 - a0) * k / n for k in range(n + 1)]; p = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
    for a, b in zip(A_, A_[1:]):
        o.quadra(p(r1, a, z0), p(r1, b, z0), p(r1b, b, z1), p(r1b, a, z1), *lado, uv=((a * r1 + 64, z0), (b * r1 + 64, z0), (b * r1 + 64, z1), (a * r1 + 64, z1)), passo=3.4); o.quadra(p(r0, b, z0), p(r0, a, z0), p(r0b, a, z1), p(r0b, b, z1), *dentro, uv=((b * r0 + 64, z0), (a * r0 + 64, z0), (a * r0 + 64, z1), (b * r0 + 64, z1)), passo=3.4)
        q = [p(r0b, a, z1), p(r1b, a, z1), p(r1b, b, z1), p(r0b, b, z1)]; o.face(q, [(t[0] + 64, t[1] + 64) for t in q], *topo)
    for a, s in ((a0, 1), (a1, -1)): q = [p(r0, a, z0), p(r1, a, z0), p(r1b, a, z1), p(r0b, a, z1)][::s]; o.face(q, [(math.hypot(t[0], t[1]), t[2]) for t in q], *lado)
def leva(o, dx, dy, dz=0, g=0, f=None): c, s = math.cos(g), math.sin(g); o.M = lambda p: (lambda q: (c * q[0] - s * q[1] + dx, s * q[0] + c * q[1] + dy, q[2] + dz))(f(p) if f else p)
def escada(o, x, y, z0, z1, w=2.2, n=None):
    """Andaime em zigue-zague encostado numa parede, com lâmpada em cada patamar."""
    n = n or max(1, round((z1 - z0) / 1.7)); h = (z1 - z0) / n
    for sx in (-1, 1):
        for sy in (0, 1): o.viga((x + sx * w / 2, y - sy * .8, z0), (x + sx * w / 2, y - sy * .8, z1 + .5), .09, METAL, 3)
    for k in range(n): z = z0 + (k + 1) * h; s = 1 if k % 2 else -1; o.caixa(x, y - .4, w, .8, z - .08, z, METAL, tom=1, fundo=True); o.viga((x - s * w / 2, y - .4, z - h), (x + s * w / 2, y - .4, z), .16, LISTRA, 1); k % 2 == 0 and o.caixa(x + s * w / 2, y - .85, .14, .14, z + .5, z + .64, NEON, tom=BRANCO, ext=230)
def esteiras(o, L, W, h, x=0, y=0, z=0):
    """Lagarta de máquina pesada."""
    p = [(-L / 2, h * .45), (-L / 2 + h * .4, 0), (L / 2 - h * .4, 0), (L / 2, h * .45), (L / 2 - h * .4, h), (-L / 2 + h * .4, h)]; n = len(p)
    for i in range(n): (a, b), (c, d) = p[i], p[(i + 1) % n]; o.face([(x + a, y - W / 2, z + b), (x + a, y + W / 2, z + b), (x + c, y + W / 2, z + d), (x + c, y - W / 2, z + d)][::-1], [(0, 0), (W, 0), (W, 1), (0, 1)], METAL, 4)
    for s in (-1, 1): q = [(x + a, y + s * W / 2, z + b) for a, b in p][::-s]; o.face(q, [(t[0] + 32, t[2]) for t in q], METAL, 1)
    for k in range(4): o.tubo([(x - L / 2 + h * .5 + k * (L - h) / 3, y - W / 2 - .06, z + h * .5), (x - L / 2 + h * .5 + k * (L - h) / 3, y + W / 2 + .06, z + h * .5)], h * .3, METAL, 3, n=8)
def lampada(o, x, y, z, cor=BRANCO, r=.16): o.caixa(x, y, r, r, z, z + r, NEON, tom=cor, ext=240)
def contorno(sem, r, n=20, k=.28):
    S = np.random.RandomState(sem); f = S.uniform(0, TAU, 5); return [(r[0] * w * math.cos(a), r[1] * w * math.sin(a)) for a in (i / n * TAU for i in range(n)) for w in [1 + k * (.5 * math.sin(2 * a + f[0]) + .4 * math.sin(3 * a + f[1]) + .3 * math.sin(5 * a + f[2]) + .2 * math.sin(8 * a + f[3]))]]
def poca(o, p, z=.1, mat=VID, tom=0, ext=0):
    """Mancha no chão. u vai de 0 no meio a 1 na beira: o material recorta a beira torta."""
    n = len(p); f = (0, .45, .8, 1.06); c = [[(x * k, y * k, z) for x, y in p] for k in f]
    for i in range(n):
        j = (i + 1) % n; o.face([c[0][0], c[1][i], c[1][j]], [(0, i), (.45, i), (.45, i + 1)], mat, tom, ext)
        for a in (1, 2): o.face([c[a][i], c[a + 1][i], c[a + 1][j], c[a][j]], [(f[a], i), (f[a + 1], i), (f[a + 1], i + 1), (f[a], i + 1)], mat, tom, ext)


for _arq in ("impacto_pecas.py", "impacto_distritos.py"): exec(compile(open(os.path.join(AQUI, _arq), encoding="utf-8").read(), _arq, "exec"))

# ================================================================ sombra de contato numa grade de cubos
def sombra(o, voa):
    V, N, F = np.array(o.v), np.array(o.n), np.array(o.f); C = max(.14, float((V.max(0) - V.min(0)).max()) / 260); lo = V.min(0) - C * 3; T = np.ceil((V.max(0) + C * 3 - lo) / C).astype(int) + 1; T[2] = min(T[2], int((V[:, 2].max() + 1 - lo[2]) / C) + 3); G = np.zeros(T, bool)
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; lado = np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)); passo = np.clip(np.ceil(lado / C * 1.3), 1, 400).astype(int)
    for k in np.unique(passo):
        s = passo == k; i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); w = i + j <= k; u, v = i[w] / k, j[w] / k; P = a[s][:, None] + (b - a)[s][:, None] * u[None, :, None] + (c - a)[s][:, None] * v[None, :, None]; I = np.floor((P.reshape(-1, 3) - lo) / C).astype(int); I = np.clip(I, 0, T - 1); G[I[:, 0], I[:, 1], I[:, 2]] = True
    ce = np.zeros_like(V); ct = np.zeros(len(V)); m = V[F].mean(1)
    for k in range(3): np.add.at(ce, F[:, k], m); np.add.at(ct, F[:, k], 1)
    ce /= np.maximum(ct, 1)[:, None]; g = ce - V; l = np.linalg.norm(g, axis=1, keepdims=True) + 1e-6; w = np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); x = np.cross(w, N); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9; y = np.cross(N, x); p = V + g * np.minimum(.25, .5 / l) + N * C * 1.9; ALC = 7.; s = np.zeros(len(V)); ts = np.concatenate([np.arange(0, 2, C * .9), np.arange(2, ALC, C * 1.8)])
    for d in mg.DIR:
        D = x * d[0] + y * d[1] + N * d[2]; livre = np.ones(len(V), bool); h = np.full(len(V), ALC)
        for t in ts:
            I = np.floor((p + D * t - lo) / C).astype(int); ok = ((I >= 0) & (I < T)).all(1) & livre; k = np.where(ok)[0]
            if len(k): q = k[G[I[k, 0], I[k, 1], I[k, 2]]]; h[q] = t; livre[q] = False
        s += np.where(h < ALC, (1 - h / ALC) ** .7, 0)
        if not voa: dz = np.where(D[:, 2] < -.02, -p[:, 2] / np.minimum(D[:, 2], -.02), 99); s += np.where(livre & (dz < ALC) & (dz > 0), .55 * (1 - dz / ALC), 0)
    return np.clip(1 - s / len(mg.DIR), .08, 1)

def main():
    saida, so = os.path.abspath(sys.argv[1]), sys.argv[2:]; pecas = []; B = [bytearray(), bytearray()]; nv = ni = 0; guarda = os.environ.get("GUARDA")
    if guarda: os.makedirs(guarda, exist_ok=True)
    for q in mg.LISTA:
        arq = guarda and os.path.join(guarda, q["id"] + ".npz"); t0 = time.time(); pedido = not so or any(q["id"].startswith(s) for s in so)
        if arq and not pedido and os.path.exists(arq): d = np.load(arq); V, N, UV, MT, AO, F, seg, fu = (d[k] for k in ("V", "N", "UV", "MT", "AO", "F", "seg", "fu")); seg, fu = seg.tolist(), fu.tolist()
        else:
            o = Obra(q.get("sem", 1)); q["f"](o); ao = sombra(o, q.get("voa")); f, AO, F = junta_iguais(o, ao); V, N, UV, MT, F = np.array(o.v)[f], np.array(o.n)[f], np.array(o.uv, float)[f], np.array(o.m)[f], np.array(F); seg, fu = o.seg, o.fu
            if arq: np.savez(arq, V=V, N=N, UV=UV, MT=MT, AO=AO, F=F, seg=np.array(seg, float), fu=np.array(fu, float))
            print("OK %-20s %6d tri %6d vert  %5.1f x %4.1f x %4.1f  %.1fs" % (q["id"], len(F), len(V), *(V.max(0) - V.min(0)), time.time() - t0), flush=True)
        if len(V) > 65535: raise SystemExit("ERRO %s passou de 65535 vértices" % q["id"])
        V = V * [1, -1, 1]; N = N * [1, -1, 1]; lo, hi = V.min(0), V.max(0); t = np.maximum(hi - lo, 1e-4); uv = np.where((MT[:, 0] == PLACA)[:, None], UV * 4096, (UV + np.maximum(0, np.ceil(-UV.min(0) / 8) * 8)) * 64)
        R = np.zeros(len(V), dtype=[("p", "<u2", 3), ("m", "u1"), ("ao", "u1"), ("n", "i1", 2), ("tom", "u1"), ("ext", "u1"), ("uv", "<u2", 2)]); R["p"] = np.round((V - lo) / t * 65535); R["m"] = MT[:, 0]; R["ao"] = np.round(AO * 255); R["n"] = oct_(N); R["tom"] = MT[:, 1]; R["ext"] = np.clip(MT[:, 2], 0, 255); R["uv"] = np.clip(np.round(uv), 0, 65535)
        cru = R.view(np.uint8).reshape(len(V), 16); B[0] += np.diff(cru.astype(np.int16), axis=0, prepend=0).astype(np.uint8).T.tobytes(); ix = np.diff(F.ravel().astype(np.int64), prepend=0) & 65535; B[1] += np.concatenate([(ix & 255).astype(np.uint8), (ix >> 8).astype(np.uint8)]).tobytes()
        tri = V[F]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; cor = [round(float(ar[(MT[F[:, 0], 0] == NEON) & (MT[F[:, 0], 1] == k) & (tri[:, :, 2].mean(1) < 12)].sum()), 1) for k in range(8)]
        pecas.append(dict(id=q["id"], nome=q["nome"], faixa=q["faixa"], v=len(V), t=len(F), ov=nv, oi=ni, min=[round(float(x), 3) for x in lo], tam=[round(float(x), 3) for x in t], pe=seg, luz=cor, **({'fumo': fu} if fu else {}), **{k: q[k] for k in ("trecho", "voa", "raso", "azul", "inteira") if k in q})); nv += len(V); ni += len(F) * 3
    gz = gzip.compress(bytes(B[0]) + bytes(B[1]), 9, mtime=0)
    with open(saida, "w", encoding="utf-8", newline="\n") as f: f.write('MODELOS_PACOTE("impacto",{"nv":%d,"ni":%d,"pecas":[\n%s\n],\n"dados":"%s"});\n' % (nv, ni, ",\n".join(json.dumps(p, separators=(",", ":"), ensure_ascii=False) for p in pecas), base64.b64encode(gz).decode()))
    print("FIM %d peças, %d vértices, %d triângulos, arquivo %.2f MB" % (len(pecas), nv, ni // 3, os.path.getsize(saida) / 1e6))
if __name__ == "__main__": main()
