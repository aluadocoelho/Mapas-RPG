# Ajudante de floresta.sh: a folha e os modelos da cidade nas copas (T-071).
#   python floresta.py folha          junta os renders em pecas/dnd_floresta.js
#   python floresta.py modelos <pasta> encolhe as malhas na mesma medida da folha e escreve modelos/dnd_floresta.js
#   blender -b --factory-startup -P floresta.py -- centros          onde fica o miolo de cada receita dentro da imagem
#   blender -b --factory-startup -P floresta.py -- cidade_floresta <pasta> [ids]     as malhas
# A folha é colada por baixo da do D&D e só tem 2700 linhas livres. As peças grandes que quase sempre ficam debaixo da copa entram menores (K);
# quem planta a cidade lê k e c em pac.por e devolve o tamanho certo.
import os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
CEN = "cidade_floresta"; RAIZ = os.environ.get("PECAS_TMP", ""); CENTROS = os.path.join(RAIZ, CEN, "centros.json")
K = dict(tronco_mae=.72, tronco_vivo=.50, tronco_oco=.60, galhada=.50, fuste_alto=.66, copa=.76, copa_mae=.80, raiz=.75, folhas_caidas=.7, samambaia=.9, terreiro=.74, deque=.70, deque_menor=.80, templo_mata=.86, escada_viva=.75, roda_conselho=.84, flor_mae=.76, casa_rica=.95, casulo=.9)
arg = sys.argv[-1]

def folha():
    import numpy as np
    from PIL import Image
    from scipy import ndimage as nd
    import acabamento as A
    def menor(p, k):
        if k == 1: return p
        h, w = p["A"].shape; W, H = max(2, round(w * k / 2) * 2), max(2, round(h * k / 2) * 2); a = np.maximum(p["A"], 0)
        z = lambda v: np.asarray(Image.fromarray(v.astype(np.float32), "F").resize((W, H), Image.Resampling.HAMMING)); q = np.maximum(z(a), 1e-3); r = lambda v: z(v * a) / q
        o = dict(p, A=np.clip(z(a), 0, 1)); o["C"] = np.stack([r(p["C"][..., i]) for i in range(3)], -1); o["N"] = np.stack([r(p["N"][..., i]) for i in range(3)], -1); o["N"] /= np.maximum(np.linalg.norm(o["N"], axis=-1, keepdims=True), 1e-3)
        o["Z"] = np.clip(r(p["Z"]), 0, None) * k; o["B"] = np.clip(r(p["B"]), 0, 1); o["R"] = np.clip(r(p["R"]), 0, 1); fora = o["A"] < .5; i = nd.distance_transform_edt(fora, return_distances=False, return_indices=True)
        for n in "CNZBR": f = fora[..., None] if o[n].ndim == 3 else fora; o[n] = np.where(f, o[n][i[0], i[1]], o[n]).astype(np.float32)
        o["C"] = np.clip(o["C"], 0, 1); o["meta"] = dict(p["meta"], altura=p["meta"]["altura"] * k); return o
    ps = [menor(p, K.get(p["meta"]["familia"], 1)) for p in A.carrega(CEN)]; ct = json.load(open(CENTROS))
    class Um:
        def __init__(s, *a): pass
        def __enter__(s): return s
        def __exit__(s, *a): pass
        def map(s, f, l): return map(f, l)
    velho, n = A.empacota, [0]
    def largo(tam, W, o):
        if W < 4096 or n[0] > 40: return None, 1 << 30
        n[0] += 1; return velho(tam, W, o)
    A.empacota, A.ProcessPoolExecutor = largo, Um; dest = os.path.join(A.PROJ, "pecas", "dnd_floresta.js"); A.PROJ = A.RAIZ; os.makedirs(os.path.join(A.RAIZ, "pecas"), exist_ok=True); A.folha(CEN, ps); L = []
    for t in open(os.path.join(A.RAIZ, "pecas", CEN + ".js"), encoding="utf-8").read().split("\n"):
        if t.startswith('{"id"'):
            f = t.endswith(","); q = json.loads(t.rstrip(",")); k = K.get(q["familia"], 1)
            if k != 1: q["k"] = k
            if q["id"] in ct: q["c"] = ct[q["id"]]
            t = json.dumps(q, ensure_ascii=False, separators=(",", ":")) + ("," if f else "")
        L.append(t.replace('PECAS_PACOTE("%s"' % CEN, 'PECAS_PACOTE("dnd_floresta"', 1))
    open(dest, "w", encoding="utf-8", newline="\n").write("\n".join(L)); print(dest, "%.2f MB" % (os.path.getsize(dest) / 1e6))

def centros():
    import base, receitas_cidade_floresta; o = {}
    for q in base.LISTA:
        P = base.Peca(q["semente"]); q["fn"](P)
        if P.centra and not q["quadro"]:
            a, b = P.limites()[:2]; k = q["medida"][0] / (b[0] - a[0]) if q["medida"] else 1; x, y = -(a[0] + b[0]) / 2 * k, (a[1] + b[1]) / 2 * k          # y para baixo, como no mapa
            if abs(x) + abs(y) > .06: o[q["id"]] = [round(float(x), 2), round(float(y), 2)]
    json.dump(o, open(CENTROS, "w")); print("OK centros", len(o))

def modelos(pasta):
    import numpy as np, glob, empacota
    fam = {}
    for t in open(os.path.join(AQUI, "..", "pecas", "dnd_floresta.js"), encoding="utf-8"):
        if t.startswith('{"id"'): q = json.loads(t.rstrip(",\n")); fam[q["id"]] = q.get("k", 1)
    menor = os.path.join(pasta, "menor"); os.makedirs(menor, exist_ok=True)
    for a in glob.glob(os.path.join(pasta, "*.npz")): i = os.path.basename(a)[:-4]; d = dict(np.load(a)); d["v"] = d["v"] * fam.get(i, 1); np.savez(os.path.join(menor, i + ".npz"), **d) if i in fam else print("fora da folha:", i)
    empacota.modelos("dnd_floresta", menor, os.path.join(AQUI, "..", "modelos", "dnd_floresta.js"), [])

if __name__ == "__main__":
    if arg == "folha": folha()
    elif arg == "centros": centros()
    elif sys.argv[1] == "modelos": modelos(sys.argv[2])
    else:
        import fachadas
        velha = fachadas.liga; fachadas.liga = lambda c: velha("dnd" if c == CEN else c)      # mesmas paredes do D&D
        exec(compile(open(os.path.join(AQUI, "modelos.py"), encoding="utf-8").read(), os.path.join(AQUI, "modelos.py"), "exec"))
