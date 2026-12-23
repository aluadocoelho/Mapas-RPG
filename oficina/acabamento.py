# Acabamento e empacotamento das peças (Python do sistema: numpy, scipy, Pillow).
#   python acabamento.py <cenario> [provas|folha|tudo] [ids...]
# Lê os passes brutos do Blender, pinta (Kuwahara + quina clara), reduz, estende a borda,
# monta a folha de contato em oficina/provas e o arquivo final em pecas/.
import sys, os, json, base64, io, math, tempfile
import numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageDraw, ImageFont
from concurrent.futures import ProcessPoolExecutor

RAIZ = os.environ.get("PECAS_TMP", os.path.join(tempfile.gettempdir(), "mapas-pecas"))
AQUI = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(AQUI)
CHAO = dict(dnd=("#7f8a48", "#6d7a3e"), cthulhu=("#77775f", "#62664f"), cyberpunk=("#3a4150", "#2e3441"), moderno=("#86a552", "#769747"))
DEDENTRO = dict(dnd=("#8b7f6c", "#786d5c"), cthulhu=("#6d5a48", "#5d4c3d"), cyberpunk=("#48505e", "#3b424f"), moderno=("#c1a57e", "#b0946d"))

def suave_ponderado(x, a, s):
    w = nd.gaussian_filter(a, s) + 1e-5
    return nd.gaussian_filter(x * (a[..., None] if x.ndim == 3 else a), (s, s, 0) if x.ndim == 3 else s) / (w[..., None] if x.ndim == 3 else w)

def kuwahara(c, a, r):
    """Kuwahara de 8 setores aproximado por caixas deslocadas: junta a cor em pinceladas."""
    lum = c @ [.3, .59, .11]; k = 2 * r // 2 * 2 + 1; k = r + 1 if (r + 1) % 2 else r + 2
    aw = nd.uniform_filter(a, k) + 1e-4
    m = np.stack([nd.uniform_filter(c[..., i] * a, k) for i in range(3)], -1) / aw[..., None]
    ml = nd.uniform_filter(lum * a, k) / aw; v = np.maximum(nd.uniform_filter(lum * lum * a, k) / aw - ml * ml, 0)
    so = 0; sw = 0; d = r * .75
    for i in range(8):
        t = i / 8 * math.tau; dy, dx = int(round(math.sin(t) * d)), int(round(math.cos(t) * d))
        vv = np.roll(v, (dy, dx), (0, 1)); w = 1 / (1e-5 + vv) ** 2.0 * (np.roll(aw, (dy, dx), (0, 1)) > .05)
        so = so + np.roll(m, (dy, dx), (0, 1)) * w[..., None]; sw = sw + w
    return np.where(sw[..., None] > 0, so / np.maximum(sw, 1e-9)[..., None], c)

def reduz(x, f=2):
    h, w = x.shape[:2]; return x[:h // f * f, :w // f * f].reshape(h // f, f, w // f, f, *x.shape[2:]).mean((1, 3))

def termina(arq):
    d = np.load(arq); meta = json.loads(str(d["meta"])); cor = d["cor"].astype(np.float32); nor = d["nor"].astype(np.float32); dat = d["dat"].astype(np.float32)
    a = np.clip(cor[..., 3], 0, 1); q = np.maximum(a, 1e-3)[..., None]
    c = np.clip(cor[..., :3] / q, 0, 1); n = nor / q * 2 - 1; dat = dat / q
    n = np.where(a[..., None] > .02, n, [0, 0, 1.])
    # pincelada
    k = kuwahara(c, a, 4); c = c * .35 + k * .65
    # quina convexa clareia, dobra escurece (sem direção, vem da divergência da normal)
    ns = suave_ponderado(n, a, 1.6); curv = np.gradient(ns[..., 0], axis=1) - np.gradient(ns[..., 1], axis=0)
    ns2 = suave_ponderado(n, a, 4.5); curv2 = np.gradient(ns2[..., 0], axis=1) - np.gradient(ns2[..., 1], axis=0)
    e = np.clip(curv * 1.5, -.22, .20) + np.clip(curv2 * 1.8, -.16, .12)
    br = np.clip(dat[..., 1:2], 0, 1)
    c = np.clip(c * (1 + e[..., None] * (1 - br)), 0, 1)
    # reduzir com alfa
    A = reduz(a); w = np.maximum(A, 1e-4)[..., None]
    C = reduz(c * a[..., None]) / w; N = reduz(n * a[..., None]) / w; D = reduz(dat * a[..., None]) / w
    A = np.clip((A - .06) / .88, 0, 1)
    N[..., 1] *= -1                                     # y para baixo
    N /= np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-3)
    # recorte justo e simétrico em torno do centro (o centro é o ponto de giro)
    ys, xs = np.nonzero(A > .02); H, W = A.shape
    mx = min(xs.min(), W - 1 - xs.max()); my = min(ys.min(), H - 1 - ys.max()); mx = max(mx - 1, 0); my = max(my - 1, 0)
    if meta.get("quadro"): mx = my = 0
    s = (slice(my, H - my), slice(mx, W - mx)); A, C, N, D = A[s], C[s], N[s], D[s]
    # borda estendida
    fora = A < .5; i = nd.distance_transform_edt(fora, return_distances=False, return_indices=True)
    C = np.where(fora[..., None], C[i[0], i[1]], C); N = np.where(fora[..., None], N[i[0], i[1]], N); D = np.where(fora[..., None], D[i[0], i[1]], D)
    return dict(meta=meta, A=A.astype(np.float32), C=C.astype(np.float32), N=N.astype(np.float32), Z=np.clip(D[..., 0], 0, None).astype(np.float32), B=np.clip(D[..., 1], 0, 1).astype(np.float32), R=np.clip(D[..., 2], 0, 1).astype(np.float32))

def h2(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])

def ilumina(tela, luz=(-.55, -.60, .85), sol=1.02, ceu=.46, quente=(1.05, 1.0, .90), frio=(.80, .92, 1.12)):
    """Convenção do guia: luz do alto e da esquerda, sombra marchada pela altura. tela = dict C,N,Z,B (altura em quadrados)."""
    Z = tela["Z"]; L = np.array(luz) / np.linalg.norm(luz); dens = tela["dens"]; som = np.zeros_like(Z)
    px, py = L[0] / math.hypot(L[0], L[1]), L[1] / math.hypot(L[0], L[1]); inc = L[2] / math.hypot(L[0], L[1])
    for k in range(1, 64):
        t = k * 2.0 * dens / 96; dy, dx = int(round(py * t)), int(round(px * t))
        s = np.roll(Z, (-dy, -dx), (0, 1)); som = np.maximum(som, np.clip((s - Z - t / dens * inc) * 7 , 0, 1))
        if t / dens * inc > Z.max(): break
    som = nd.gaussian_filter(som, 1.2 * dens / 96)
    dif = np.clip((tela["N"] * L).sum(-1), 0, 1) * (1 - som)
    C = tela["C"]; c = C * (ceu * np.array(frio) * (.55 + .45 * tela["N"][..., 2:3]) + sol * dif[..., None] * np.array(quente))
    H = L + np.array([0, 0, 1]); H /= np.linalg.norm(H); esp = np.clip((tela["N"] * H).sum(-1), 0, 1) ** 40 * (1 - som) * tela["R"] * .5
    c = c + esp[..., None]
    halo = tela["B"][..., None] * C; g = nd.gaussian_filter(halo, (dens * .28, dens * .28, 0)) * 1.4 + nd.gaussian_filter(halo, (dens * .08, dens * .08, 0)) * .5
    c = c * (1 - tela["B"][..., None] * .85) + halo * 1.05 + g * (.35 + C)
    return np.clip(c, 0, 1)

def prova(cen, ps, arq, escala=1.0, larg=2300, nomes=True, chao=None, noite=None):
    m = 34; x = y = m; lin = 0; pos = []
    for p in ps:
        h, w = p["A"].shape
        if x + w + m > larg: x = m; y += lin + m + 12; lin = 0
        pos.append((x, y)); x += w + m; lin = max(lin, h)
    H = y + lin + m; W = larg; a, b = [h2(q) for q in (chao or CHAO[cen])]
    r = np.random.default_rng(3); f = sum(nd.zoom(r.random((H // e + 3, W // e + 3)), e, order=1)[:H, :W] * g for e, g in ((90, .5), (24, .3), (7, .2)))
    t = np.clip((f - .35) / .3, 0, 1)[..., None]; C = (a * (1 - t) + b * t).astype(np.float32); N = np.zeros((H, W, 3), np.float32); N[..., 2] = 1
    Z = np.zeros((H, W), np.float32); B = Z.copy(); R = Z.copy() + .05
    for p, (x, y) in zip(ps, pos):
        h, w = p["A"].shape; s = (slice(y, y + h), slice(x, x + w)); k = p["A"][..., None]
        C[s] = C[s] * (1 - k) + p["C"] * k; N[s] = N[s] * (1 - k) + p["N"] * k; Z[s] = np.where(p["A"] > .5, p["Z"], 0); B[s] = p["B"] * p["A"]; R[s] = R[s] * (1 - p["A"]) + p["R"] * p["A"]
    tela = dict(C=C, N=N, Z=Z, B=B, R=R, dens=96.)
    if escala != 1:
        f = int(round(1 / escala)); tela = {k: (reduz(v, f) if k != "dens" else v / f) for k, v in tela.items()}
    kw = dict(sol=.30, ceu=.52, quente=(.7, .85, 1.1), frio=(.8, .92, 1.1)) if (noite if noite is not None else cen == "cyberpunk") else {}
    im = Image.fromarray((ilumina(tela, **kw) * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if nomes and escala == 1:
        ft = ImageFont.load_default(15)
        for p, (x, y) in zip(ps, pos): d.text((x, y + p["A"].shape[0] + 3), "%s  %.1f" % (p["meta"]["id"], p["meta"]["altura"]), fill="white", font=ft, stroke_width=2, stroke_fill="black")
    os.makedirs(os.path.dirname(arq), exist_ok=True); im.save(arq)
    return im

def empacota(tam, W, ordem=0, hmax=4096):
    """Encaixe por retângulos livres (maxrects), sempre no ponto mais alto da folha. tam = [(w, h)] com margem. Devolve posições e altura."""
    chave = (lambda w, h: (-h, -w), lambda w, h: (-w * h, -h), lambda w, h: (-max(w, h), -min(w, h)), lambda w, h: (-w, -h))[ordem % 4 if ordem < 4 else ordem % 2]
    r = np.random.default_rng(ordem); s = r.uniform(.8, 1, (len(tam), 2)) if ordem > 3 else np.ones((len(tam), 2))      # depois das quatro primeiras, ordens sorteadas
    livre = np.array([[0, 0, W, hmax]]); pos = [None] * len(tam); H = 0
    for i in sorted(range(len(tam)), key=lambda i: chave(tam[i][0] * s[i, 0], tam[i][1] * s[i, 1])):
        w, h = tam[i]; ok = livre[(livre[:, 2] - livre[:, 0] >= w) & (livre[:, 3] - livre[:, 1] >= h)]
        if not len(ok): return None, 1 << 30
        x, y = ok[np.lexsort((ok[:, 0], ok[:, 1]))[0], :2]; pos[i] = (int(x), int(y)); H = max(H, int(y) + h); a, b = x + w, y + h
        bate = (livre[:, 0] < a) & (livre[:, 2] > x) & (livre[:, 1] < b) & (livre[:, 3] > y); q = livre[bate]; novo = [livre[~bate]]
        for c, v in ((2, x), (0, a), (3, y), (1, b)): k = q.copy(); k[:, c] = v; novo.append(k[(k[:, 2] - k[:, 0] > 8) & (k[:, 3] - k[:, 1] > 8)])
        l = np.unique(np.concatenate(novo), axis=0); dentro = (l[:, None, 0] >= l[None, :, 0]) & (l[:, None, 1] >= l[None, :, 1]) & (l[:, None, 2] <= l[None, :, 2]) & (l[:, None, 3] <= l[None, :, 3]); livre = l[dentro.sum(1) == 1]
    return pos, H

def webp(a, q, **k):
    b = io.BytesIO(); Image.fromarray(a).save(b, "WEBP", quality=q, method=6, **k); return b.getvalue()

def tenta(a): return empacota(*a)
QUALIDADE = dict(dnd=(68, 74, 80))                  # folha grande: um pouco mais comprimida
def folha(cen, ps, alvo=5.6):
    m = 3; M = 6; tam = [(p["A"].shape[1] + M, p["A"].shape[0] + M) for p in ps]; area = sum(w * h for w, h in tam); melhor = None
    lmin = max(w for w, h in tam)
    with ProcessPoolExecutor(6) as ex:
        for lote in ([(tam, W, o) for W in range(1024, 4097, 128) if W >= lmin and W * 4096 >= area for o in range(4)], [(tam, 4096, o) for o in range(4, 100)]):
            if melhor: break
            for (_, W, o), (pos, H) in zip(lote, ex.map(tenta, lote)):
                H = (H + 15) // 16 * 16
                if H <= 4096 and (melhor is None or W * H < melhor[0]): melhor = (W * H, W, H, pos)
        if not melhor: raise SystemExit("não coube em 4096 x 4096: %.1f%% de peças" % (area / 4096 ** 2 * 100))
    _, W, H, pos = melhor
    cor = np.zeros((H, W, 4), np.float32); rel = np.full((H, W, 3), .5, np.float32); rel[..., 2] = 0; bri = np.zeros((H, W, 3), np.float32); pecas = []; ocup = np.zeros((H, W), bool)
    for p, (x, y) in zip(ps, pos):
        x += m; y += m; h, w = p["A"].shape; s = (slice(y - m, y + h + m), slice(x - m, x + w + m)); mt = p["meta"]
        def b(v): return np.pad(v, ((m, m), (m, m)) + ((0, 0),) * (v.ndim - 2), "edge")
        cor[s] = np.concatenate([b(p["C"]), np.pad(p["A"], m)[..., None]], -1)
        rel[s] = np.stack([b(p["N"][..., 0]) * .5 + .5, b(p["N"][..., 1]) * .5 + .5, np.clip(b(p["Z"]) / mt["altura"], 0, 1)], -1)
        bri[s] = np.stack([b(p["B"] * (p["A"] > .02)), b(p["R"]), np.pad(p["A"], m) * 0], -1)
        pecas.append(dict(id=mt["id"], familia=mt["familia"], nome=mt["nome"], grupo=mt["grupo"], x=int(x), y=int(y), w=int(w), h=int(h), altura=round(mt["altura"], 3), luz=mt["luz"], chato=mt["chato"]))
    u8 = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)
    q0, q1, q2 = QUALIDADE.get(cen, (84, 86, 80))
    while True:
        bc = webp(u8(cor), q0, exact=True, alpha_quality=90); br = webp(u8(rel), q1); bb = webp(u8(reduz(bri)), q2)
        tot = (len(bc) + len(br) + len(bb)) * 4 / 3 / 1048576
        if tot <= alvo or q0 < 50: break
        q0 -= 4; q1 -= 3
    uri = lambda b: "data:image/webp;base64," + base64.b64encode(b).decode()
    dest = os.path.join(PROJ, "pecas", cen + ".js"); tmp = dest + ".novo"
    cab = json.dumps(dict(densidade=96, larg=W, alt=H), separators=(",", ":"))[1:-1]
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write('PECAS_PACOTE("%s", {%s,\n"pecas":[\n' % (cen, cab) + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in pecas) + '\n],\n"cor":"%s",\n"relevo":"%s",\n"brilho":"%s"\n});\n' % (uri(bc), uri(br), uri(bb)))
    os.replace(tmp, dest)
    Image.fromarray(u8(cor)).save(os.path.join(RAIZ, cen, "folha_cor.png")); Image.fromarray(u8(rel)).save(os.path.join(RAIZ, cen, "folha_relevo.png")); Image.fromarray(u8(reduz(bri))).save(os.path.join(RAIZ, cen, "folha_brilho.png"))
    print("folha %s: %d peças, %dx%d, ocupação %.0f%%, cor %.2f relevo %.2f brilho %.2f MB, total %.2f MB em base64, qualidade %d/%d" % (cen, len(ps), W, H, area / W / H * 100, len(bc) / 1e6, len(br) / 1e6, len(bb) / 1e6, tot, q0, q1))

def carrega(cen, so=()):
    ordem = json.load(open(os.path.join(RAIZ, cen, "ordem.json"))); br = os.path.join(RAIZ, cen, "bruto")
    ids = [i for i in ordem if os.path.exists(os.path.join(br, i + ".npz")) and (not so or any(i == s or i.startswith(s) for s in so))]
    falta = [i for i in ordem if not os.path.exists(os.path.join(br, i + ".npz"))]
    if falta and not so: print("sem render:", falta)
    with ProcessPoolExecutor(6) as ex: return list(ex.map(termina, [os.path.join(br, i + ".npz") for i in ids]))

if __name__ == "__main__":
    cen = sys.argv[1]; modo = sys.argv[2] if len(sys.argv) > 2 else "tudo"; ps = carrega(cen, sys.argv[3:]); pv = os.path.join(AQUI, "provas")
    if modo == "ver":                               # prova rápida, fora do projeto
        prova(cen, ps, os.path.join(RAIZ, cen, "ver.png"), larg=1500)
        prova(cen, ps, os.path.join(RAIZ, cen, "ver48.png"), .5, larg=1500)
    if modo in ("provas", "tudo"):
        fora = [p for p in ps if p["meta"]["grupo"] != "interior"]; den = [p for p in ps if p["meta"]["grupo"] == "interior"]
        a = prova(cen, fora, os.path.join(RAIZ, cen, "fora.png")); im = [a]
        if den: im.append(prova(cen, den, os.path.join(RAIZ, cen, "dentro.png"), chao=DEDENTRO[cen]))
        t = Image.new("RGB", (max(i.width for i in im), sum(i.height for i in im))); y = 0
        for i in im: t.paste(i, (0, y)); y += i.height
        t.save(os.path.join(pv, cen + ".png")); prova(cen, ps, os.path.join(pv, cen + "_48.png"), .5)
    if modo in ("folha", "tudo"): folha(cen, ps)
