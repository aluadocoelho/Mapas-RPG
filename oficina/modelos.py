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
import base, formas, maquinas
from base import T, E, uni
import fachadas

args = sys.argv[sys.argv.index("--") + 1:]; CEN, SAIDA, SO = args[0], args[1], args[2:]; LOTE = [int(x) for x in SO.pop(0)[5:].split("/")] if SO and SO[0].startswith("lote=") else [0, 1]
os.makedirs(SAIDA, exist_ok=True)

# de onde a câmera pode olhar: do alto até uns 10 graus do chão
DIRS = [Vector((0, 0, 1))]
for el, n in ((62, 6), (40, 8), (22, 10), (9, 12)):
    for k in range(n):
        a = (k + .5 * (el == 40)) / n * math.tau; c = math.cos(math.radians(el)); DIRS.append(Vector((c * math.cos(a), c * math.sin(a), math.sin(math.radians(el)))))

# guarda as folhas soltas à parte: elas são podadas uma a uma, não simplificadas
_inst = base.Peca.inst
def inst(s, m, mats, cor, acab="liso", *a, **k):
    n0 = len(s.blocos); _inst(s, m, mats, cor, acab, *a, **k)
    if len(s.blocos) > n0: s.blocos[-1]["copias"] = (len(mats), len(m.v), acab)
base.Peca.inst = inst
# o forro fecha as frestas entre telhas: fica sempre, mesmo que ninguém o veja pelo meio
def forra(modulo, nome):
    f = getattr(modulo, nome)
    def g(P, *a, **k):
        n0 = len(P.blocos); f(P, *a, **k)
        if len(P.blocos) > n0: P.blocos[n0]["fixo"] = P.blocos[n0]["forro"] = True
    setattr(modulo, nome, g)
forra(formas, "forro"); forra(formas, "cone_telhas")

def quebra(V, A, tri, mat, lim=.42):
    """Parte os triângulos grandes: a visão e a cor passam a ser medidas pedaço a pedaço, e não só no meio."""
    pronto, pm = [], []
    for _ in range(7):
        p = V[tri]; e = np.linalg.norm(p - np.roll(p, -1, 1), axis=2).max(1); g = e > lim; pronto.append(tri[~g]); pm.append(mat[~g]); tri, mat = tri[g], mat[g]
        if not len(tri): break
        a = np.sort(np.stack([tri, np.roll(tri, -1, 1)], -1).reshape(-1, 2), 1); u, inv = np.unique(a, axis=0, return_inverse=True); n = len(V); V = np.concatenate([V, V[u].mean(1)]); A = {k: np.concatenate([x, x[u].mean(1)]) for k, x in A.items()}
        m = inv.reshape(-1, 3) + n; tri = np.concatenate([np.stack([tri[:, 0], m[:, 0], m[:, 2]], 1), np.stack([tri[:, 1], m[:, 1], m[:, 0]], 1), np.stack([tri[:, 2], m[:, 2], m[:, 1]], 1), m]); mat = np.tile(mat, 4)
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

def ve(bvh, p, n, eps=.012):
    """Algum olhar de cima alcança este ponto? 1 pela frente, -1 pelo avesso, 0 não."""
    for d in DIRS:
        if abs(n.dot(d)) < .05: continue
        o = p + d * eps
        if bvh.ray_cast(o, d)[0] is None: return 1 if n.dot(d) > 0 else -1
    return 0

def vetri(bvh, p, n):
    """O mesmo, para um triângulo: o meio e um ponto perto de cada canto."""
    c = p.mean(0); r = 0; n = Vector(n)
    for q in [c] + [c + (x - c) * .82 for x in p]:
        v = ve(bvh, Vector(q), n)
        if v == 1: return 1
        r = r or v
    return r

def faz(q, quantos):
    t0 = time.time(); P, altura, lo, hi = monta(q); ob = base._objeto(P, altura); me = ob.data; ch = bpy.data.objects.get("chao")
    if ch: ch.location.z = lo[2] - .3 if lo[2] < -.05 else 0       # o costado do navio desce até a água
    V = np.concatenate([b["v"] for b in P.blocos]); A = {k: np.concatenate([b[k] for b in P.blocos]) for k in ("cor", "loc", "par", "nrm")}; pe = np.concatenate([b["peso"] for b in P.blocos]); A["extra"] = np.stack([pe, np.full(len(V), altura), np.full(len(V), float(P.semente % 97))], -1); par = A["par"]
    # triângulos da malha original, já sem as folhas soltas
    me.calc_loop_triangles(); nt = len(me.loop_triangles); tri = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3); pol = np.empty(nt, np.int32); me.loop_triangles.foreach_get("polygon_index", pol); mp = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mp); mat = mp[pol]
    bvh = BVHTree.FromPolygons([tuple(v) for v in V], tri.tolist())
    folha = np.zeros(len(V), bool); fixo = np.zeros(len(V), bool); tudo = np.zeros(len(V), bool); FV, FN, FC, FP, FM = [], [], [], [], []; n = 0; nf = 0
    area = (hi[0] - lo[0]) * (hi[1] - lo[1])
    for b in P.blocos:
        k = len(b["v"])
        if b.get("fixo"): fixo[n:n + k] = True
        if b.get("forro"): tudo[n:n + k] = True
        if "copias" in b and b["copias"][2] == "folha" and b["copias"][1] in (12, 15, 21):
            # a folha vira um losango: base, lado, ponta, lado (a fileira mais larga manda)
            K, nf0 = b["copias"][:2]; w = b["v"].reshape(K, nf0, 3); lf = nf0 // 3; g = 3 * int(np.argmax(np.linalg.norm(w[0, 0::3] - w[0, 2::3], axis=1))); folha[n:n + k] = True
            v = np.stack([w[:, 1], w[:, g], w[:, nf0 - 2], w[:, g + 2]], 1); nr = uni(np.cross(v[:, 2] - v[:, 0], v[:, 3] - v[:, 1]))
            FV.append(v); FC.append(np.stack([n + np.arange(K) * nf0 + z for z in (g + 1, g, g + 2 if g + 5 >= nf0 else g + 4)], 1)); FM.append(np.full(K, b["mat"])); FN.append(b["nrm"].reshape(K, nf0, 3)[:, 0] * .75 + nr * np.sign(nr[:, 2:3] + 1e-6) * .25); FP.append(par[n:n + k].reshape(K, nf0, 3)[:, 0])
        n += k
    pv, pn, pc, pp, pi = [], [], [], [], []; base_i = 0
    if FV:
        v = np.concatenate(FV); fn = uni(np.concatenate(FN)); ft = np.concatenate(FC); fm = np.concatenate(FM); fp = np.concatenate(FP)
        vis = np.array([ve(bvh, Vector(v[i].mean(0)), Vector(fn[i]), .02) for i in range(len(v))]); ids = np.nonzero(vis)[0]
        alvo = int(np.clip(150 + 105 * area, 160, 1300)); r = np.random.default_rng(5); fica = r.permutation(ids)[:alvo]; e = min(1.75, 1.04 * math.sqrt(len(ids) / max(1, len(fica))) ** .8); nf = len(fica)
        w = v[fica]; c = w.mean(1, keepdims=True); qd = c + (w - c) * e       # sobra menos folha, cada uma um pouco maior
        ff = fn[fica] * vis[fica][:, None]; cc = np.repeat(assa(P, altura, V, A, ft[fica], ff, fm[fica])[:, None], 4, 1) * np.array([.86, 1, 1.08, 1])[None, :, None]
        K = len(fica); pv.append(qd.reshape(-1, 3)); pc.append(cc.reshape(-1, 3)); pn.append(np.repeat(fn[fica], 4, 0)); pp.append(np.repeat(fp[fica], 4, 0))
        o = np.arange(K)[:, None] * 4; pi.append(np.concatenate([o + [[0, 1, 2]], o + [[0, 2, 3]]], 0)); base_i = K * 4
    # fachada: já nasceu leve, entra como está
    so = fixo[tri[:, 0]]; ft = tri[so]; nx = 0
    if len(ft):
        fr = uni(np.cross(V[ft[:, 1]] - V[ft[:, 0]], V[ft[:, 2]] - V[ft[:, 0]])); k = np.array([tudo[ft[i, 0]] or vetri(bvh, V[ft[i]], fr[i]) == 1 for i in range(len(ft))]); ft = ft[k]; fr = fr[k]; nx = len(ft)
        fr = np.where(tudo[ft[:, 0]][:, None] & (fr[:, 2:] < 0), -fr, fr); co = assa(P, altura, V, A, ft, fr, mat[so][k], True); co[tudo[ft[:, 0]]] *= 1.8; ch = {}; ix = []
        for i in range(nx):
            for z in range(3):
                c_ = (int(ft[i, z]), *np.round(fr[i] * 2).astype(int).tolist())
                if c_ not in ch: ch[c_] = [len(ch), []]
                ch[c_][1].append(co[i, z]); ix.append(ch[c_][0])
        j = np.array([c_[0] for c_ in ch]); pv.append(V[j]); pn.append(np.array([c_[1:] for c_ in ch], float)); pn[-1] = uni(pn[-1]); pc.append(np.array([np.mean(x[1], 0) for x in ch.values()])); pp.append(par[j]); pi.append(np.array(ix).reshape(-1, 3) + base_i); base_i += len(j)
    # o resto: some o que ninguém vê, junta e simplifica até o orçamento
    so = ~folha[tri[:, 0]] & ~fixo[tri[:, 0]]; cheio = tri[so]; cm = mat[so]; ns = 0
    if len(cheio): V, A, cheio, cm = quebra(V, A, cheio, cm); par = A["par"]
    if len(cheio):
        ctr = V[cheio].mean(1); alto = np.linalg.norm(V[cheio] - ctr[:, None], axis=2).max(1) > .05; nr = uni(np.cross(V[cheio[:, 1]] - V[cheio[:, 0]], V[cheio[:, 2]] - V[cheio[:, 0]]))
        vis = np.array([vetri(bvh, V[cheio[i]], nr[i]) if alto[i] else ve(bvh, Vector(ctr[i]), Vector(nr[i])) for i in range(len(ctr))]); k = vis != 0; cheio = cheio[k]; cm = cm[k]; nr = nr[k] * vis[k][:, None]
        us, inv = np.unique(cheio, return_inverse=True); f2 = inv.reshape(-1, 3)
        ml = bpy.data.meshes.new("leve"); ml.from_pydata(V[us].tolist(), [], f2.tolist()); bm = bmesh.new(); bm.from_mesh(ml); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0015); bm.to_mesh(ml); bm.free()
        ol = bpy.data.objects.new("leve", ml); bpy.context.scene.collection.objects.link(ol); alt = hi[2] - max(0, lo[2])
        alvo = int(np.clip((320 + 110 * area + 190 * alt * math.sqrt(max(area, .05))) * quantos * (.45 if FV else 1), 110, 6000)); m = ol.modifiers.new("d", "DECIMATE"); m.ratio = min(1, alvo / max(1, len(ml.polygons))); m.use_collapse_triangulate = True
        # telhas e tábuas soltas têm um mínimo de faces: se só ele já passa do orçamento, o corte todo caiu no resto da peça
        # (uma torre redonda vira pirâmide). Aí vale dar folga. Quem pede menos (QUANTOS < 1) aceita o mínimo
        ev = ol.evaluated_get(bpy.context.evaluated_depsgraph_get()); k = len(ev.to_mesh().polygons); ev.to_mesh_clear()
        if quantos >= 1 and k > alvo * 1.04: m.ratio = min(1, k * 1.3 / len(ml.polygons))
        ev = ol.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ev.use_auto_smooth = True; ev.auto_smooth_angle = math.radians(55); ev.polygons.foreach_set("use_smooth", np.ones(len(ev.polygons), bool)); ev.calc_normals_split(); ns = len(ev.polygons)
        nl = len(ev.loops); lv = np.empty(nl, np.int32); ev.loops.foreach_get("vertex_index", lv); ln = np.empty(nl * 3, np.float32); ev.loops.foreach_get("normal", ln); ln = ln.reshape(-1, 3); vv = np.empty(len(ev.vertices) * 3, np.float32); ev.vertices.foreach_get("co", vv); vv = vv.reshape(-1, 3)
        # em malha quase plana a simplificação às vezes joga um vértice longe: ele volta para a superfície original
        bo = BVHTree.FromPolygons([tuple(z) for z in V], cheio.tolist())
        for i in range(len(vv)):
            pt, _, _, ds = bo.find_nearest(Vector(vv[i]))
            if ds > .10: vv[i] = pt
        # vértice novo = média da pintura em volta, só do lado que aponta para o mesmo rumo
        fcor = assa(P, altura, V, A, cheio, nr, cm); fpar = par[cheio].mean(1); fc_ = V[cheio].mean(1); fn_ = nr; kd = KDTree(len(cheio))
        for i in range(len(cheio)): kd.insert(fc_[i], i)
        kd.balance(); ch = {}; ix = np.empty(nl, np.int64); LV, LN, LC, LP = [], [], [], []
        # a simplificação às vezes vira a normal do avesso: a face original mais próxima decide o lado
        for i in range(nl):
            pr = kd.find_n(vv[lv[i]], 6); md = sum(fn_[z[1]] for z in pr); l = float(np.linalg.norm(md)) + 1e-6
            if md @ ln[i] < 0: ln[i] = -ln[i]
            ln[i] = uni(ln[i] + md / l * .5)
        # néon não escorre: cada face pergunta à original logo abaixo se acende, e só bebe cor de vizinhas iguais a ela
        acesa = fpar[:, 1] > .3; fcd = vv[lv].reshape(-1, 3, 3).mean(1); bv = BVHTree.FromPolygons([tuple(z) for z in V], cheio.tolist())
        fo_ = [bv.find_nearest(Vector(z))[2] for z in fcd]; fa = acesa[fo_]
        for i in range(nl):
            k = (int(lv[i]), *np.round(ln[i] * 3).astype(int).tolist(), bool(fa[i // 3]))
            if k not in ch:
                ch[k] = len(LV); p = vv[lv[i]]; vz = kd.find_n(p, 18); j = np.array([z[1] for z in vz] + [fo_[i // 3], bv.find_nearest(Vector(p * .85 + fcd[i // 3] * .15))[2]]); d = np.array([z[2] for z in vz] + [.05, .02]); w = np.exp(-(d / .07) ** 2) * np.clip(fn_[j] @ ln[i] + .25, .02, None) + 1e-9; w *= np.where(acesa[j] == k[-1], 1, 1e-7); w /= w.sum()
                LV.append(p); LN.append(ln[i]); LC.append(w @ fcor[j]); LP.append(w @ fpar[j])
            ix[i] = ch[k]
        pv.append(np.array(LV)); pn.append(np.array(LN)); pc.append(np.array(LC)); pp.append(np.array(LP)); pi.append(ix.reshape(-1, 3) + base_i); ol.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear(); bpy.data.objects.remove(ol); bpy.data.meshes.remove(ml)
    v = np.concatenate(pv); np.savez_compressed(os.path.join(SAIDA, q["id"] + ".npz"), v=v.astype(np.float32), n=np.concatenate(pn).astype(np.float32), c=np.concatenate(pc).astype(np.float32), p=np.concatenate(pp).astype(np.float32), i=np.concatenate(pi).astype(np.int32), folhas=nf, altura=altura, original=nt)
    bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    print("OK %-18s %6d -> %5d tri (%4d folhas) %5d vert  %.1fs" % (q["id"], nt, nf * 2 + nx + ns, nf, len(v), time.time() - t0), flush=True)

fachadas.liga(CEN); importlib.import_module("receitas_" + CEN); base.prepara(24); bpy.context.scene.cycles.samples = 24; bpy.context.scene.render.bake.target = "VERTEX_COLORS"
lista = [q for q in base.LISTA if not q["chato"] and (not SO or q["id"] in SO or q["familia"] in SO)]
for q in lista[LOTE[0]::LOTE[1]]:
    try: faz(q, float(os.environ.get("QUANTOS", 1)))
    except Exception as e:
        import traceback; print("ERRO", q["id"], e); traceback.print_exc()
