# Transforma as receitas de oficina/ em modelos 3D leves (malha + cor por vértice) para a vista inclinada.
# Roda dentro do Blender 3.6 e não altera as receitas nem as folhas:
#   blender -b --factory-startup -P modelos.py -- <cenario> <pasta de saída> [ids ou famílias...]
# Depois: python empacota.py modelos <cenario> <pasta de saída>
import sys, os, time, math, json
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import bpy, bmesh, importlib
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector
import base, leve
leve.liga()                       # antes de quem importa as formas de base.py
import formas
leve.liga_pedra(formas)
# o forro fecha as frestas entre telhas: fica sempre, mesmo que ninguém o veja pelo meio
def forra(modulo, nome):
    f = getattr(modulo, nome)
    def g(P, *a, **k):
        n0 = len(P.blocos); f(P, *a, **k)
        if len(P.blocos) > n0: P.blocos[n0]["fixo"] = P.blocos[n0]["forro"] = True
    setattr(modulo, nome, g)
forra(formas, "forro"); forra(formas, "cone_telhas")
import maquinas                   # só agora: os outros módulos guardam cópias do que formas.py tiver neste momento
from base import T, E, uni
import fachadas

args = sys.argv[sys.argv.index("--") + 1:]; CEN, SAIDA, SO = args[0], args[1], args[2:]; LOTE = [int(x) for x in SO.pop(0)[5:].split("/")] if SO and SO[0].startswith("lote=") else [0, 1]
os.makedirs(SAIDA, exist_ok=True)

# de onde a câmera pode olhar: do alto até uns 10 graus do chão
DIRS = [Vector((0, 0, 1))]
for el, n in ((62, 6), (40, 8), (22, 10), (9, 12)):
    for k in range(n):
        a = (k + .5 * (el == 40)) / n * math.tau; c = math.cos(math.radians(el)); DIRS.append(Vector((c * math.cos(a), c * math.sin(a), math.sin(math.radians(el)))))

def quebra(V, A, tri, mat, lim=.42):
    """Parte os triângulos grandes: a visão e a cor passam a ser medidas pedaço a pedaço, e não só no meio."""
    pronto, pm = [], []
    for _ in range(7):
        p = V[tri]; e = np.linalg.norm(p - np.roll(p, -1, 1), axis=2).max(1); g = e > lim; pronto.append(tri[~g]); pm.append(mat[~g]); tri, mat = tri[g], mat[g]
        if not len(tri): break
        a = np.sort(np.stack([tri, np.roll(tri, -1, 1)], -1).reshape(-1, 2), 1); u, inv = np.unique(a, axis=0, return_inverse=True); n = len(V); V = np.concatenate([V, V[u].mean(1)]); A = {k: np.concatenate([x, x[u].mean(1)]) for k, x in A.items()}
        m = inv.reshape(-1, 3) + n; tri = np.concatenate([np.stack([tri[:, 0], m[:, 0], m[:, 2]], 1), np.stack([tri[:, 1], m[:, 1], m[:, 0]], 1), np.stack([tri[:, 2], m[:, 2], m[:, 1]], 1), m]); mat = np.concatenate([mat] * 4)
    return V, A, np.concatenate(pronto + [tri]), np.concatenate(pm + [mat])

def monta(q):
    fachadas.atual[0] = q["familia"]; P = base.Peca(q["semente"]); q["fn"](P); fachadas.depois(P, q); a, b = P.limites()
    if P.centra and not q["quadro"]: P.move(T(-(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2, 0))
    med = b - a
    if q["medida"]:
        ex, ey = q["medida"][0] / med[0], q["medida"][1] / med[1]
        if not q["estica"]: ex = ey = min(ex, ey)
        P.move(E(ex, ey, 1))
    a, b = P.limites(); return P, float(max(b[2], .02)), a, b

def assa(P, altura, V, A, tri, nr, mat, cantos=False):
    """Cor final (pintura x oclusão) no meio de cada triângulo pedido. Um caquinho por triângulo, solto e um fio acima
    da peça: na quina da malha original a oclusão enxerga a própria peça e sai preta."""
    n = len(tri)
    def meio(x): t = x[tri]; c = t.mean(1, keepdims=True); return (c + (t - c) * .45).reshape(n * 3, -1)
    v = meio(V) + np.repeat(nr, 3, 0) * .003; i = np.arange(n * 3).reshape(-1, 3)
    vira = np.einsum("ij,ij->i", np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]), nr) < 0; i[vira] = i[vira][:, ::-1]
    me = bpy.data.meshes.new("cacos"); me.from_pydata(v.tolist(), [], i.tolist())
    for k, x in A.items(): me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", meio(x).astype(np.float32).ravel())
    for a in P.mats: me.materials.append(base._material(a))
    me.polygons.foreach_set("material_index", mat.astype(np.int32)); me.update(); ob = bpy.data.objects.new("cacos", me); bpy.context.scene.collection.objects.link(ob)
    ca = me.color_attributes.new("assado", "FLOAT_COLOR", "POINT"); me.color_attributes.active_color = ca
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
    c = np.empty(n * 12, np.float32); me.color_attributes["assado"].data.foreach_get("color", c); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    c = c.reshape(n, 3, 4)[:, :, :3]
    return c if cantos else c.mean(1)

def ve(bvh, p, n, eps=.012, frente=False):
    """Algum olhar de cima alcança este ponto? 1 pela frente, -1 pelo avesso, 0 não."""
    for d in DIRS:
        k = n.dot(d)
        if abs(k) < .05 or (frente and k < 0): continue
        o = p + d * eps
        if bvh.ray_cast(o, d)[0] is None: return 1 if n.dot(d) > 0 else -1
    return 0

def votos(bvh, p, n, eps=.012):
    """De quantos lados se vê a frente e de quantos se vê o avesso de uma superfície aberta."""
    f = a = 0
    for d in DIRS[::2]:
        k = n.dot(d)
        if abs(k) >= .05 and bvh.ray_cast(p + d * eps, d)[0] is None: f, a = (f + k, a) if k > 0 else (f, a - k)
    return f, a

def pares(chave, dono):
    """Para cada item de chave, todos os índices de dono com o mesmo valor. Devolve (item, índice)."""
    o = np.argsort(dono, kind="stable"); d = dono[o]; a = np.searchsorted(d, chave, "left"); n = np.searchsorted(d, chave, "right") - a; i = np.repeat(np.arange(len(chave)), n); return i, o[np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(a, n)]

TOL = .017                        # quanto a forma leve pode se afastar da original, em quadrados (1 quadrado = 96 px na folha)
def faz(q, quantos):
    t0 = time.time(); P, altura, lo, hi = monta(q); ob = base._objeto(P, altura); me = ob.data; ch = bpy.data.objects.get("chao"); tol = TOL / quantos ** .6
    if ch: ch.location.z = lo[2] - .3 if lo[2] < -.05 else 0       # o costado do navio desce até a água
    V = np.concatenate([b["v"] for b in P.blocos]); A = {k: np.concatenate([b[k] for b in P.blocos]) for k in ("cor", "loc", "par", "nrm")}; pe = np.concatenate([b["peso"] for b in P.blocos]); A["extra"] = np.stack([pe, np.full(len(V), altura), np.full(len(V), float(P.semente % 97))], -1); par = A["par"]
    me.calc_loop_triangles(); nt = len(me.loop_triangles); tri = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3); pol = np.empty(nt, np.int32); me.loop_triangles.foreach_get("polygon_index", pol); mp = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mp); mat = mp[pol]
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], tri.tolist()); FV, FN, FC, FP, FM = [], [], [], [], []; n = np0 = 0; nf = 0; area = (hi[0] - lo[0]) * (hi[1] - lo[1])
    # peça miúda demais em detalhe (pneus, cacto, sucata) afrouxa a tolerância até caber; o que ninguém vê sai depois e é perto de metade
    grossos = [b for b in P.blocos if not ("copias" in b and b["copias"][2] == "folha")]; mata = q["grupo"] == "natureza"; cabe = 2 * float(np.clip(1100 + 330 * area, 1300, 11000)) if not mata else float(np.clip(700 + 190 * area, 800, 4000)) * (1 if len(grossos) < len(P.blocos) else 1.7)       # o que se repete aos milhares pesa mais: galho sob folha pode ser grosseiro
    fino = mata and len(grossos) == len(P.blocos) and q["familia"] != "cacto"       # junco e flor somem se a tolerância afrouxar
    for _ in range(12):
        if sum(len(leve.reduz(b, tol)[1]) for b in grossos) <= cabe or tol > (.021 if fino else .032): break
        tol *= 1.12
    # cada bloco vira a sua versão leve; mae[face original] = face leve que a representa
    mae = np.full(len(me.polygons), -1); gira = np.ones(len(me.polygons), np.int8); SO_ = []; LV, LT, LP, LN, LF = [], [], [], [], []; nv = npai = 0; DONO = []
    for b in P.blocos:
        k = len(b["v"]); m = sum(1 if isinstance(f, tuple) else len(f) for f in b["f"])
        if "copias" in b and b["copias"][2] == "folha" and b["copias"][1] in (12, 15, 21):
            # a folha vira um losango: base, lado, ponta, lado (a fileira mais larga manda)
            K, nf0 = b["copias"][:2]; w = b["v"].reshape(K, nf0, 3); lf = nf0 // 3; g = 3 * int(np.argmax(np.linalg.norm(w[0, 0::3] - w[0, 2::3], axis=1)))
            v = np.stack([w[:, 1], w[:, g], w[:, nf0 - 2], w[:, g + 2]], 1); nr = uni(np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1]))
            FV.append(v); FC.append(np.stack([n + np.arange(K) * nf0 + z for z in (g + 1, g, g + 2 if g + 5 >= nf0 else g + 4)], 1)); FM.append(np.full(K, b["mat"])); FN.append(b["nrm"].reshape(K, nf0, 3)[:, 0] * .75 + nr * np.sign(nr[:, 2:3] + 1e-6) * .25); FP.append(par[n:n + k].reshape(K, nf0, 3)[:, 0])
        elif np.linalg.norm(np.ptp(b["v"].reshape(b["molde"][1], -1, 3), 1), axis=1).max() > TOL * 2.6:     # menor que isso a própria folha vista de cima já pinta
            cv, ct, cp, pp, np_, su, fofa = leve.reduz(b, tol); sg = leve.avesso(b); boca = abs(sg) == 2; sg = int(np.sign(sg)); ct = ct[:, ::-1] if sg < 0 else ct; gira[np0:np0 + m] = sg or 1; SO_.append(np.full(np_, 2 if boca else int(sg != 0))); nn, _, _ = leve.normais(cv, ct, 180. if fofa else su, fofa); mae[np0:np0 + m] = np.where(pp < 0, -1, pp + npai)
            LV.append(cv); LT.append(ct + nv); LP.append(cp + npai); LN.append(nn); LF.append(np.full(len(ct), bool(b.get("forro")))); nv += len(cv); npai += np_; DONO.append((b, np_))
        n += k; np0 += m
    pv, pn, pc, pp, pi = [], [], [], [], []; base_i = 0
    if FV:
        v = np.concatenate(FV); fn = uni(np.concatenate(FN)); ft = np.concatenate(FC); fm = np.concatenate(FM); fp = np.concatenate(FP)
        vis = np.array([ve(bvh, Vector(v[i].mean(0)), Vector(fn[i]), .02) for i in range(len(v))]); ids = np.nonzero(vis)[0]
        alvo = int(np.clip(150 + 105 * area, 160, 1300)); r = np.random.default_rng(5); fica = r.permutation(ids)[:alvo]; e = min(1.75, 1.04 * math.sqrt(len(ids) / max(1, len(fica))) ** .8); nf = len(fica)
        w = v[fica]; c = w.mean(1, keepdims=True); qd = c + (w - c) * e       # sobra menos folha, cada uma um pouco maior
        ff = fn[fica] * vis[fica][:, None]; cc = np.repeat(assa(P, altura, V, A, ft[fica], ff, fm[fica])[:, None], 4, 1) * np.array([.86, 1, 1.08, 1])[None, :, None]
        K = len(fica); pv.append(qd.reshape(-1, 3)); pc.append(cc.reshape(-1, 3)); pn.append(np.repeat(fn[fica], 4, 0)); pp.append(np.repeat(fp[fica], 4, 0))
        o = np.arange(K)[:, None] * 4; pi.append(np.concatenate([o + [[0, 1, 2]], o + [[0, 2, 3]]], 0)); base_i = K * 4
    ns = 0
    if LV:
        LV, LT, LP, LN, LF = (np.concatenate(x) for x in (LV, LT, LP, LN, LF)); so = mae[pol] >= 0; V, A, tri, mm = quebra(V, A, tri[so], np.stack([mat[so], mae[pol[so]], gira[pol[so]]], 1)); corpo = np.concatenate(SO_); par = A["par"]; mat, ma = mm[:, 0], mm[:, 1]
        # amostras da peça original: quem as vê e de que cor são decide a face leve
        p = V[tri]; ctr = p.mean(1); nr = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ar = np.linalg.norm(nr, axis=1) / 2; nr = nr / np.maximum(ar * 2, 1e-12)[:, None] * mm[:, 2:]; apai = np.bincount(ma, ar, npai); r = np.random.default_rng(3); o = r.permutation(len(tri)); o = o[ar[o] > 1e-9]; o = o[np.argsort(ma[o], kind="stable")]; ini = np.searchsorted(ma[o], np.arange(npai + 1)); vis = np.zeros(len(tri), np.int8); lado = np.zeros(npai, int)
        for i in range(npai):
            a, b = ini[i], ini[i + 1]; cota = int(min(26, 5 + apai[i] / .02)); achou = 0; fv = {}
            for z, j in enumerate(o[a:b]):
                if (z >= cota and achou) or z >= 90: break
                if corpo[i]: x = ve(bvh, Vector(ctr[j]), Vector(nr[j]), .012, True); vis[j] = x; achou += x != 0
                else:
                    f = votos(bvh, Vector(ctr[j]), Vector(nr[j]))
                    if f[0] or f[1]: fv[j] = f; achou += 1
            if corpo[i] == 2 and not achou:        # pela boca aberta se vê o lado de dentro
                for j in o[a:b][:cota]:
                    if ve(bvh, Vector(ctr[j]), Vector(nr[j])): vis[j] = -1; achou -= 1
            lado[i] = np.sign(achou)
            if fv: lado[i] = 1 if sum(f[0] - f[1] for f in fv.values()) >= 0 else -1; vis[list(fv)] = [lado[i] * (f[lado[i] < 0] > 0) for f in fv.values()]
        s = np.nonzero(vis)[0]; s = s[vis[s] == lado[ma[s]]]; cor = assa(P, altura, V, A, tri[s], nr[s] * vis[s][:, None], mat[s])
        # o fio de espessura de uma tábua não faz falta; a peça que é toda fio (corda, palha, grade) fica inteira
        e = np.linalg.norm(LV[LT] - LV[np.roll(LT, -1, 1)], axis=2).max(1); af = np.linalg.norm(np.cross(LV[LT[:, 1]] - LV[LT[:, 0]], LV[LT[:, 2]] - LV[LT[:, 0]]), axis=1) / 2; em = np.zeros(npai); np.maximum.at(em, LP, e); fina = (2 * af / np.maximum(e, 1e-9) < TOL * .8) & ((np.bincount(LP, af, npai) / np.maximum(em, 1e-9))[LP] < TOL * .8)       # a lasca da ponta de uma face larga (lua) não é fio
        copia = np.concatenate([np.repeat(np.arange(b["molde"][1]), n_ // b["molde"][1]) + o_ for (b, n_), o_ in zip(DONO, np.cumsum([0] + [b["molde"][1] for b, _ in DONO]))]); cf = copia[LP]; nc = copia.max() + 1; fio = np.bincount(cf, af * fina, nc) > .4 * np.bincount(cf, af, nc); r = np.random.default_rng(9); o_ = 0
        for b, _ in DONO:
            k = b["molde"][1]; fi = np.nonzero(fio[o_:o_ + k])[0] + o_; fi = np.arange(o_, o_ + k) if q["grupo"] != "construcoes" and "copias" in b and b["copias"][2] == "palha" else fi
            if len(fi) > 220: lado[np.isin(copia, r.permutation(fi)[220:])] = 0       # palha solta: basta uma amostra
            o_ += k
        fica = ((lado[LP] != 0) & (~fina | fio[cf])) | LF; LT, LP, LN, LF = LT[fica], LP[fica], LN[fica], LF[fica]; vira = lado[LP] < 0; LN[vira] = -LN[vira]; ns = len(LT)
        # cor de cada canto: as amostras das faces que ele fecha, as de perto mandando mais
        ch = {}; ix = np.empty(ns * 3, np.int64); f_ = np.repeat(LP, 3); vi = LT.ravel(); nn = LN.reshape(-1, 3); rn = np.round(nn * 4).astype(int)
        for i in range(ns * 3): ix[i] = ch.setdefault((int(vi[i]), *rn[i].tolist()), len(ch))
        nk = len(ch); pos = np.empty((nk, 3)); nor = np.empty((nk, 3)); pos[ix] = LV[vi]; nor[ix] = nn; fo = np.zeros(nk, bool); fo[ix] = np.repeat(LF, 3)
        a, b = pares(f_, ma[s]); d = np.linalg.norm(LV[vi[a]] - ctr[s[b]], axis=1); w = np.exp(-(d / .22) ** 2) + 1e-4 / (d + .05); C = np.stack([np.bincount(ix[a], w * cor[b, z], nk) for z in range(3)], 1); pr = par[tri[s]].mean(1); Q = np.stack([np.bincount(ix[a], w * pr[b, z], nk) for z in range(3)], 1); W = np.bincount(ix[a], w, nk); C = C / np.maximum(W, 1e-12)[:, None]; Q = Q / np.maximum(W, 1e-12)[:, None]
        # o forro aparece só entre uma telha e outra: veste a cor das telhas em volta, um pouco mais escura
        fr = np.nonzero(fo | (W <= 0))[0]
        if len(fr) and len(s):
            te = np.nonzero((nr[s] * vis[s][:, None])[:, 2] > .15)[0]; te = te if len(te) else np.arange(len(s)); kd = KDTree(len(te)); [kd.insert(ctr[s[j]], i) for i, j in enumerate(te)]; kd.balance()
            for i in fr: j = te[[z[1] for z in kd.find_n(pos[i], 10)]]; C[i] = cor[j].mean(0) * .78; Q[i] = pr[j].mean(0) * [1, 0, 1]
        pv.append(pos); pn.append(nor); pc.append(C); pp.append(Q); pi.append(ix.reshape(-1, 3) + base_i)
    v = np.concatenate(pv); np.savez_compressed(os.path.join(SAIDA, q["id"] + ".npz"), v=v.astype(np.float32), n=np.concatenate(pn).astype(np.float32), c=np.concatenate(pc).astype(np.float32), p=np.concatenate(pp).astype(np.float32), i=np.concatenate(pi).astype(np.int32), folhas=nf, altura=altura, original=nt)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    if os.environ.get("CONTA") == "tudo": pr_ = np.cumsum([0] + [n_ for _, n_ in DONO]); [print("CONTA bloco", z, b["molde"][1], len(b["v"]), np.ptp(b["v"], 0).round(3), "vistas", int((lado[pr_[z]:pr_[z + 1]] != 0).sum()), "de", n_, "faces", int(((LP >= pr_[z]) & (LP < pr_[z + 1])).sum())) for z, (b, n_) in enumerate(DONO)]
    if os.environ.get("CONTA") and ns:
        import collections; c = collections.Counter(); o = np.zeros(npai, int); n = 0
        for i, (b, k) in enumerate(DONO): o[n:n + k] = i; n += k
        for i in o[LP]: b = DONO[i][0]; g = [getattr(f, "g", None) for f in b["molde"][0] if not isinstance(f, tuple)]; c[(str(b.get("copias", ("", "", ""))[2] or "-"), (g[0] or {}).get("tipo", "?") if g else "-", "forro" if b.get("forro") else "fixo" if b.get("fixo") else "")] += 1
        es = C[ix].reshape(ns, 9).max(1) < .06; tem = np.bincount(ma[s], minlength=npai)[LP]; print("ESCURAS", int(es.sum()), "sem amostra", int((es & (tem == 0)).sum())); [print("  ", DONO[i][0]["cor"][0].round(2), str(P.mats[DONO[i][0]["mat"]]), "tam", np.ptp(DONO[i][0]["v"], 0).round(2), "meio", DONO[i][0]["v"].mean(0).round(2), "faces", int(((o[LP] == i) & es).sum()), "de", int((o[LP] == i).sum())) for i in np.unique(o[LP][es])[:int(os.environ["CONTA"])]]
        print("CONTA", q["id"], c.most_common(12), "blocos", len(DONO))
    print("OK %-18s %6d -> %5d tri (%4d folhas) %5d vert  tol %.3f  %.1fs" % (q["id"], nt, nf * 2 + ns, nf, len(v), tol, time.time() - t0), flush=True)

fachadas.liga(CEN); importlib.import_module("receitas_" + CEN); base.prepara(24); bpy.context.scene.cycles.samples = 24; bpy.context.scene.render.bake.target = "VERTEX_COLORS"
lista = [q for q in base.LISTA if not q["chato"] and (not SO or q["id"] in SO or q["familia"] in SO)]
G = os.environ.get("GRUPO", ""); lista = [q for q in lista if not G or (q["grupo"] == G.lstrip("-")) != (G[0] == "-")]
for q in lista[LOTE[0]::LOTE[1]]:
    if os.environ.get("RETOMA") and os.path.exists(os.path.join(SAIDA, q["id"] + ".npz")): continue
    try: faz(q, float(os.environ.get("QUANTOS", 1)))
    except Exception as e:
        import traceback; print("ERRO", q["id"], e); traceback.print_exc()
