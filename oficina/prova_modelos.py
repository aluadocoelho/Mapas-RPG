# Prova da conversão: o modelo da vista inclinada tem de fechar como a peça original.
#   blender -b -t 3 --factory-startup -P prova_modelos.py -- <cenario> <pacote.js ou pasta de .npz> [ids...] [lote=i/n]
# De doze lados (20, 45 e 68 graus a partir do alto) uma grade de raios acha o que se vê na peça original. É furo quando o
# raio passa pelo modelo e segue adiante, sem superfície nenhuma por perto. É sobra quando o modelo mostra algo onde a
# original não tem nada. É avesso quando a face vista olha para o outro lado e a da original não: pano e folha de uma face só
# têm avesso mesmo. Folha de árvore é losango com recorte: tampa o que está atrás dela, mas não conta como furo nem como sobra.
import sys, os, math, glob, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
a = sys.argv[sys.argv.index("--") + 1:]; CEN, PAC = a[:2]; IDS = [x for x in a[2:] if not x.startswith("lote=")]; LOTE = next(([int(y) for y in x[5:].split("/")] for x in a if x.startswith("lote=")), [0, 1])
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [CEN, os.path.join(os.environ.get("TEMP", "."), "prova_vazia"), "nenhuma_peca"]     # modelos.py só empresta a montagem
import modelos as M, leve, numpy as np, base, empacota
from mathutils import Vector
from mathutils.bvhtree import BVHTree
FURO, SOBRA, AVESSO = 1.0, 1.0, 1.0            # quanto se tolera, em % dos raios que tocam a peça
LADO = 44; DIRS = [(i, g + k * 13) for k, i in enumerate((20, 45, 68)) for g in (17, 107, 197, 287)]

def des_oct(x, y):
    x, y = x / 127., y / 127.; z = 1 - abs(x) - abs(y); d = z < 0; a = np.where(d, (1 - abs(y)) * np.where(x >= 0, 1, -1), x); b = np.where(d, (1 - abs(x)) * np.where(y >= 0, 1, -1), y); n = np.stack([a, b, z], 1); return n / np.linalg.norm(n, axis=1, keepdims=True)
def le(pac):
    if os.path.isdir(pac):
        for f in glob.glob(os.path.join(pac, "*.npz")):
            d = np.load(f); nf = int(d["folhas"]); i = d["i"]; yield os.path.basename(f)[:-4], (d["v"], d["n"], i, nf)
        return
    d, c = empacota.abre(pac); u16 = lambda k: c[k][0].astype(int) | c[k][1].astype(int) << 8; s8 = lambda k: c[k][0].astype(np.int8).astype(float); X = [u16(k) for k in range(3)]; I = u16(10); nx, ny = s8(3), s8(4)
    for p in d["pecas"]:
        o = slice(p["ov"], p["ov"] + p["v"]); q = np.stack([np.cumsum(x[o]) & 65535 for x in X], 1); v = (q / 4095 * p["tam"] + p["min"]) * [1, -1, 1]; n = des_oct(nx[o], ny[o]) * [1, -1, 1]; i = (np.cumsum(I[p["oi"]:p["oi"] + p["t"] * 3]) & 65535).reshape(-1, 3)
        yield p["id"], (v, n, i, p.get("folhas", 0))
def bv(v, t): return BVHTree.FromPolygons(v.tolist(), t.tolist()) if len(t) else None

def longe(b, p): d = b.find_nearest(p)[3] if b else None; return 9 if d is None else d

MOD = dict(le(PAC)); ruins = feitas = 0
for q in [q for q in base.LISTA if q["id"] in MOD and (not IDS or q["id"] in IDS or q["familia"] in IDS)][LOTE[0]::LOTE[1]]:
    t0 = time.time(); P, alt, lo, hi = M.monta(q); m = MOD[q["id"]]
    V, T_, FO, BL, n = [], [], [], [], 0
    for b in P.blocos:
        k0 = len(T_)
        for f in b["f"]:
            if isinstance(f, tuple): T_ += [tuple(f[z] + n for z in t) for t in leve.fatia(b["v"][list(f)])]
            else: f = np.asarray(f) + n; T_ += [t for k in range(1, f.shape[1] - 1) for t in f[:, [0, k, k + 1]].tolist()]
        BL += [len(V)] * (len(T_) - k0); FO += [len(b.get("copias", ())) > 2 and b["copias"][2] == "folha"] * (len(T_) - k0)
        V.append(b["v"]); n += len(b["v"])
    V = np.concatenate(V); A = bv(V, np.array(T_)); v, nr, i = m[:3]; B = bv(v, i)
    if A is None or not len(T_): continue
    nf = (m[3] if len(m) > 3 else 0) * 4; folha = [bool(z) for z in (i < nf).all(1)]
    c = Vector((lo + hi) / 2); R = float(np.linalg.norm(hi - lo)) / 2; AV = []; BU = []; QB = []; SB = []; tot = fu = so = av = 0; pior = (0, None); r = np.random.default_rng(1)
    for inc, giro in DIRS:
        e, g = math.radians(90 - inc), math.radians(giro); d = -Vector((math.cos(e) * math.cos(g), math.cos(e) * math.sin(g), math.sin(e))); x = d.cross(Vector((0, 0, 1))).normalized(); y = x.cross(d); f0 = t_ = 0
        for k, (s, t) in enumerate(((np.stack(np.meshgrid(np.arange(LADO), np.arange(LADO)), -1).reshape(-1, 2) + r.random((LADO * LADO, 2))) / LADO * 2 - 1) * R):
            o = c + x * s + y * t - d * (R + 1); p0, n0, j0, d0 = A.ray_cast(o, d); p1, n1, j, d1 = B.ray_cast(o, d) if B else (None,) * 4
            if p0 is not None and p0.z > .03 and not FO[j0]:
                t_ += 1
                if (p1 is None or d1 > d0 + .10) and longe(B, p0) > .045: f0 += 1; BU.append([*p0, *n0]); QB.append(BL[j0])
            if p1 is not None and p1.z > .03 and not folha[j]:
                if (p0 is None or d1 < d0 - .10) and longe(A, p1) > .06: so += 1; SB.append([*p1, *n1])
                if Vector(nr[i[j]].mean(0)).dot(d) > .30 and p0 is not None and abs(d1 - d0) < .1 and n0.dot(d) < 0: av += 1; AV.append([*p1, *nr[i[j]].mean(0)])
        tot += t_; fu += f0
        if t_ and f0 / t_ > pior[0]: pior = (f0 / t_, "%d/%d" % (inc, giro))
    if not tot: continue
    a, b, z = 100 * fu / tot, 100 * so / tot, 100 * av / tot; ok = a <= FURO and b <= SOBRA and z <= AVESSO; ruins += not ok; feitas += 1
    if os.environ.get("ONDE") and QB: print("   furo em blocos", *["%d x%d %s %s %s" % (z, k, P.blocos[z]["molde"][1:], np.ptp(P.blocos[z]["v"], 0).round(2), [(getattr(y, "g", None) or {}).get("tipo", type(y).__name__) for y in P.blocos[z]["molde"][0]]) for z, k in list(zip(*np.unique(QB, return_counts=True)))[:9]])
    for nome, x in (("avesso", AV), ("furo", BU), ("sobra", SB)):
        if os.environ.get("ONDE") and x: x = np.array(x); print("   %s em" % nome, *["%s x%d" % (z, k) for z, k in sorted(((tuple(z.tolist()), int(k)) for z, k in zip(*np.unique((x * 4).round() / 4, axis=0, return_counts=True))), key=lambda z: -z[1])[:8]])
    print("%s %-18s furo %5.2f%% (pior lado %5.2f%% em %s)  sobra %5.2f%%  avesso %5.2f%%  %6d tri  %.1fs" % ("PASSA" if ok else "FALHA", q["id"], a, pior[0] * 100, pior[1], b, z, len(i), time.time() - t0), flush=True)
print("PROVA %s: %d peças, %d com defeito" % (CEN, feitas, ruins), flush=True)
os._exit(1 if ruins else 0)
