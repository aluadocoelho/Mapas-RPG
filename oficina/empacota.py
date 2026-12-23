# Junta as malhas (modelos.py) e as folhas inclinadas (inclinadas.py) em arquivos .js que abrem com dois cliques.
#   python empacota.py modelos <cenario> <pasta> <saida.js> [ids...]
#   python empacota.py inclinadas <cenario> <pasta> <saida.js>
import sys, os, json, base64, gzip, io, glob
import numpy as np

def oct_(n):
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9); x, y = n[:, 0].copy(), n[:, 1].copy(); b = n[:, 2] < 0
    x2 = (1 - np.abs(y)) * np.where(x >= 0, 1, -1); y2 = (1 - np.abs(x)) * np.where(y >= 0, 1, -1); x[b] = x2[b]; y[b] = y2[b]
    return np.round(np.stack([x, y], 1) * 127).clip(-127, 127).astype(np.int8)

def ordena(i, nv):
    """Vértices na ordem em que os triângulos os pedem: comprime melhor e a placa aproveita o cache."""
    novo = np.full(nv, -1); k = 0; f = i.ravel(); o = np.empty(nv, int)
    for a in f:
        if novo[a] < 0: novo[a] = k; o[k] = a; k += 1
    return novo[i], o[:k]

def dif(a): a = a.astype(np.int64); return np.diff(a, prepend=0)
def b16(a): a = np.asarray(a).astype(np.int64) & 65535; return np.concatenate([(a & 255).astype(np.uint8), (a >> 8).astype(np.uint8)]).tobytes()
def b8(a): return (np.asarray(a).astype(np.int64) & 255).astype(np.uint8).tobytes()

def modelos(cen, pasta, saida, so):
    P, V, I = [], [[] for _ in range(10)], []; ov = oi = 0; orig = 0
    for arq in sorted(glob.glob(os.path.join(pasta, "*.npz"))):
        id_ = os.path.basename(arq)[:-4]
        if so and id_ not in so: continue
        d = np.load(arq); v, n, c, p, i = (d[k] for k in "vncpi"); v = v * [1, -1, 1]; n = n * [1, -1, 1]     # y para baixo, como no mapa
        # triângulos vizinhos perto na lista: ordena por região
        ct = v[i].mean(1); i = i[np.lexsort((np.round(ct[:, 0] * 2), np.round(ct[:, 1] * 2), np.round(ct[:, 2] * 1.5)))]
        i, o = ordena(i, len(v)); v, n, c, p = v[o], n[o], c[o], p[o]
        lo, hi = v.min(0), v.max(0); t = np.maximum(hi - lo, 1e-4); q = np.round((v - lo) / t * 4095).astype(int); on = oct_(n); cc = np.round(np.clip(c, 0, 1) ** .5 * 255).astype(int)
        for k in range(3): V[k].append(dif(q[:, k]))
        V[3].append(on[:, 0]); V[4].append(on[:, 1])
        for k in range(3): V[5 + k].append(dif(cc[:, k]))
        V[8].append(np.round(np.clip(p[:, 1], 0, 1) * 255)); V[9].append(np.round(np.clip(p[:, 2], 0, 1) * 255)); I.append(dif(i.ravel())); orig += int(d["original"])
        P.append(dict(id=id_, v=len(v), t=len(i), ov=ov, oi=oi, min=[round(float(x), 4) for x in lo], tam=[round(float(x), 4) for x in t], folhas=int(d["folhas"]))); ov += len(v); oi += i.size
    cru = b"".join([b16(np.concatenate(V[k])) for k in range(3)] + [b8(np.concatenate(V[k])) for k in range(3, 10)] + [b16(np.concatenate(I))])
    gz = gzip.compress(cru, 9, mtime=0); b = base64.b64encode(gz).decode()
    with open(saida, "w", encoding="utf-8", newline="\n") as f: f.write('MODELOS_PACOTE("%s",{"nv":%d,"ni":%d,"pecas":[\n%s\n],\n"dados":"%s"});\n' % (cen, ov, oi, ",\n".join(json.dumps(p, separators=(",", ":")) for p in P), b))
    print("%s: %d peças, %d vértices, %d triângulos (de %d), cru %.2f MB, arquivo %.2f MB" % (cen, len(P), ov, oi // 3, orig, len(cru) / 1e6, os.path.getsize(saida) / 1e6))

def abre(arq):
    """Um pacote de modelos já escrito: as peças e os onze canais, ainda em diferenças."""
    t = open(arq, encoding="utf-8").read(); d = json.loads(t[t.index("{"):t.rindex(");")]); cru = np.frombuffer(gzip.decompress(base64.b64decode(d["dados"])), np.uint8); o = 0; c = []
    for k in range(11):
        n = d["ni"] if k == 10 else d["nv"]; dois = k < 3 or k == 10; c.append(cru[o:o + n * (2 if dois else 1)].reshape(2 if dois else 1, n)); o += c[-1].shape[1] * c[-1].shape[0]
    return d, c

def junta(cen, pasta, saida):
    """Acrescenta ao pacote as peças que ele ainda não tem; as antigas ficam byte a byte como estavam."""
    d, c = abre(saida); tem = {p["id"] for p in d["pecas"]}; novas = [i for i in sorted(os.path.basename(a)[:-4] for a in glob.glob(os.path.join(pasta, "*.npz"))) if i not in tem]
    if not novas: return print("nada de novo")
    tmp = os.path.join(pasta, "novas.js"); modelos(cen, pasta, tmp, novas); e, f = abre(tmp); P = d["pecas"] + [{**p, "ov": p["ov"] + d["nv"], "oi": p["oi"] + d["ni"]} for p in e["pecas"]]
    b = base64.b64encode(gzip.compress(b"".join(np.concatenate([x, y], 1).tobytes() for x, y in zip(c, f)), 9, mtime=0)).decode()
    with open(saida, "w", encoding="utf-8", newline="\n") as g: g.write('MODELOS_PACOTE("%s",{"nv":%d,"ni":%d,"pecas":[\n%s\n],\n"dados":"%s"});\n' % (cen, d["nv"] + e["nv"], d["ni"] + e["ni"], ",\n".join(json.dumps(p, separators=(",", ":")) for p in P), b))
    print("%s: %d peças, %d novas, arquivo %.2f MB" % (cen, len(P), len(novas), os.path.getsize(saida) / 1e6))

if __name__ == "__main__":
    modo, cen, pasta, saida = sys.argv[1:5]
    if modo == "modelos": modelos(cen, pasta, saida, sys.argv[5:])
    elif modo == "junta": junta(cen, pasta, saida)
    else:
        import folhas; folhas.junta(cen, pasta, saida)
