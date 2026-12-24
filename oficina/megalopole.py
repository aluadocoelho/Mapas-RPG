# As construções da megalópole (T-062). Roda dentro do Blender 3.6:
#   blender -b --factory-startup -P megalopole.py -- ../modelos/megalopole.js [ids...]
# Aqui as malhas já nascem leves: não passam pelo simplificador de modelos.py. A fachada (janela, painel, letreiro, ferrugem)
# é pintada por js/megalopole.js a partir do material de cada face; o Blender mede só a sombra de contato, por vértice.
# Unidade: um quadrado (1,5 m). x para a direita, y para o fundo (vira no fim), z para cima. A frente olha para -y.
import sys, os, math, json, base64, gzip, random, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
from mathutils.bvhtree import BVHTree
from mathutils import Vector

AND = .85          # um andar: 3,2 m na mesma compressão de altura dos prédios que já existem
CONC, VIDRO, METAL, NEON, PLACA, LAJE, TIJOLO, COBRE, JANELA, CHAPA, ESTUFA, LONA, PINTA, POUSO, AREIA, VERDE, GRADE, HOLO, VAO = range(19)
CIANO, MAGENTA, AMBAR, ACIDO, BRANCO, VERMELHO, VIOLETA, QUENTE = range(8)
TAU = math.tau
LISTA = []
def obra(id_, nome, faixa, **k):
    def d(f): LISTA.append(dict(id=id_, nome=nome, faixa=faixa, f=f, **k)); return f
    return d

def ret(w, d, ch=0, cx=0, cy=0):
    a, b = w / 2, d / 2
    if ch <= 0: p = [(-a, -b), (a, -b), (a, b), (-a, b)]
    else: p = [(-a + ch, -b), (a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch)]
    return [(x + cx, y + cy) for x, y in p]
def reg(n, r, rot=0, cx=0, cy=0): return [(cx + r * math.cos(rot + k / n * TAU), cy + r * math.sin(rot + k / n * TAU)) for k in range(n)]
def mov(p, dx, dy): return [(x + dx, y + dy) for x, y in p]
def gir(p, a): c, s = math.cos(a), math.sin(a); return [(c * x - s * y, s * x + c * y) for x, y in p]
def folga(p, d):
    """Polígono convexo encolhido (d > 0) ou crescido (d < 0) por igual."""
    n = len(p); r = []; L = []
    for i in range(n):
        (x0, y0), (x1, y1) = p[i], p[(i + 1) % n]; dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l, dx / l; L.append((x0 + nx * d, y0 + ny * d, dx / l, dy / l))
    for i in range(n):
        a, b = L[i - 1], L[i]; det = a[2] * b[3] - a[3] * b[2]
        if abs(det) < 1e-6: r.append((b[0], b[1])); continue
        t = ((b[0] - a[0]) * b[3] - (b[1] - a[1]) * b[2]) / det; r.append((a[0] + a[2] * t, a[1] + a[3] * t))
    return r

class Obra:
    def __init__(s, sem): s.v, s.n, s.uv, s.m, s.f = [], [], [], [], []; s.r = random.Random(sem); s.M = None; s.seg = []; s.fu = []
    # ---- o tijolo de tudo: uma face plana convexa
    def face(s, P, UV, mat, tom=0, ext=0):
        if s.M: P = [s.M(p) for p in P]
        a = np.array(P, float); q = np.roll(a, -1, 0); n = np.array([((a[:, 1] - q[:, 1]) * (a[:, 2] + q[:, 2])).sum(), ((a[:, 2] - q[:, 2]) * (a[:, 0] + q[:, 0])).sum(), ((a[:, 0] - q[:, 0]) * (a[:, 1] + q[:, 1])).sum()]); l = np.linalg.norm(n)
        if l < 1e-7: return
        k = len(s.v); s.v += [tuple(p) for p in a]; s.n += [tuple(n / l)] * len(a); s.uv += list(UV); s.m += [(mat, tom, ext)] * len(a); s.f += [(k, k + i, k + i + 1) for i in range(1, len(a) - 1)]
    def quadra(s, a, b, c, d, mat, tom=0, ext=0, uv=None, passo=5.):
        """Quadrilátero a b (baixo) c d (cima), repartido para a sombra de contato ter onde morar. uv em quadrados."""
        a, b, c, d = (np.array(p, float) for p in (a, b, c, d)); L, H = max(np.linalg.norm(b - a), np.linalg.norm(c - d)), max(np.linalg.norm(d - a), np.linalg.norm(c - b))
        if uv is None: uv = ((0, 0), (L, 0), (L, H), (0, H))
        u = [np.array(x, float) for x in uv]; nx, ny = max(1, math.ceil(L / passo)), max(1, math.ceil(H / passo))
        # perto do pé a malha aperta: é onde a sombra muda
        ys = [j / ny for j in range(ny + 1)]
        if ny > 1 and H > 6: ys = sorted(set([0, 1.1 / H] + ys))
        mix = lambda p, i, j: (p[0] * (1 - i) + p[1] * i) * (1 - j) + (p[3] * (1 - i) + p[2] * i) * j
        for j0, j1 in zip(ys, ys[1:]):
            for i in range(nx): q = ((i / nx, j0), ((i + 1) / nx, j0), ((i + 1) / nx, j1), (i / nx, j1)); s.face([mix((a, b, c, d), *z) for z in q], [mix(u, *z) for z in q], mat, tom, ext)
    def prisma(s, p, z0, z1, lado, topo=LAJE, tom=0, ext=0, p2=None, fundo=None, tt=0, et=0, passo=5., z2=None, lados=None):
        """p: planta em sentido anti-horário. p2: planta no alto. z2: função (x, y) -> z, para topo inclinado. lados: material por aresta."""
        p2 = p2 or p; n = len(p); u = 0; zt = (lambda q: z2(*q)) if z2 else (lambda q: z1)
        for i in range(n):
            a, b, c, d = p[i], p[(i + 1) % n], p2[(i + 1) % n], p2[i]; L = math.hypot(b[0] - a[0], b[1] - a[1]); L2 = math.hypot(c[0] - d[0], c[1] - d[1]); mt = lados[i] if lados else (lado, tom, ext)
            if L < 1e-4 and L2 < 1e-4: continue
            if mt: g = (L - L2) / 2; s.quadra((*a, z0), (*b, z0), (*c, zt(c)), (*d, zt(d)), *mt, uv=((u, z0), (u + L, z0), (u + L - g, zt(c)), (u + g, zt(d))), passo=passo)
            u += L
        ox, oy = np.mean(p2, 0) if topo == POUSO else (0, 0)      # o desenho do pouso nasce no meio da própria plataforma
        if topo is not None: s.face([(*q, zt(q)) for q in p2], [(q[0] - ox + 32, q[1] - oy + 32) for q in p2], topo, tt, et)
        # o avesso do chão: só aparece quando a torre é cortada, e é nele que se desenha a planta do andar
        if fundo is None and not s.M and -.3 <= z0 <= .3 and z1 - z0 > .9:
            a = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(n)) / 2
            if a > 5: s.face([(*q, max(z0, 0) + .05) for q in reversed(p)], [(q[0] + 32, q[1] + 32) for q in reversed(p)], VAO, 0)
        if fundo is not None: s.face([(*q, z0) for q in reversed(p)], [(q[0] + 32, q[1] + 32) for q in reversed(p)], fundo)
    def caixa(s, x, y, w, d, z0, z1, mat, topo=None, tom=0, ext=0, fundo=False, tt=None, g=0):
        p = mov(gir(ret(w, d), g), x, y); s.prisma(p, z0, z1, mat, mat if topo is None else topo, tom, ext, fundo=mat if fundo else None, tt=tom if tt is None else tt, et=ext if topo is None else 0)
    def faixa(s, p, z, h, sai, mat=CONC, tom=0, ext=0, topo=None): q = folga(p, -sai); s.prisma(q, z, z + h, mat, mat if topo is None else topo, tom, ext, fundo=mat, tt=tom, et=ext, passo=9)
    def anel(s, p, z, cor=CIANO, h=.13, sai=.07): s.faixa(p, z, h, sai, NEON, cor, 200)
    def mureta(s, p, z, h=.45, e=.22, mat=CONC, tom=0, neon=None):
        q = folga(p, e); n = len(p)
        for i in range(n):
            a, b, c, d = p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]; L = math.hypot(b[0] - a[0], b[1] - a[1])
            s.quadra((*a, z), (*b, z), (*b, z + h), (*a, z + h), mat, tom, passo=9); s.quadra((*c, z), (*d, z), (*d, z + h), (*c, z + h), mat, tom, passo=9); k = .38 if neon is not None else 0; w = lambda u, v: (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k, z + h); s.face([w(a, d), w(b, c), (*c, z + h), (*d, z + h)], [(0, 0), (L, 0), (L, e), (0, e)], mat, tom)
            if k: s.face([(*a, z + h), (*b, z + h), w(b, c), w(a, d)], [(0, 0), (L, 0), (L, .1), (0, .1)], NEON, neon, 170)
    def nervuras(s, p, z0, z1, cada=2., sai=.35, larg=.22, mat=METAL, tom=0, p2=None, arestas=None):
        n = len(p); p2 = p2 or p
        for i in range(n):
            if arestas is not None and i not in arestas: continue
            a, b, c, d = map(np.array, (p[i], p[(i + 1) % n], p2[(i + 1) % n], p2[i])); L = np.linalg.norm(b - a)
            if L < cada * .8: continue
            t = (b - a) / L; nr = np.array([t[1], -t[0]]); k = max(1, int(round(L / cada)))
            for j in range(k + 1):
                u = j / k; lo, hi = a + (b - a) * u, d + (c - d) * u; q = lambda o: [tuple(o - t * larg / 2 + nr * sai), tuple(o + t * larg / 2 + nr * sai), tuple(o + t * larg / 2 - nr * .05), tuple(o - t * larg / 2 - nr * .05)]
                s.prisma(q(lo), z0, z1, mat, mat, tom, p2=q(hi), passo=12)
    def viga(s, a, b, e=.16, mat=METAL, tom=0, ext=0, e2=None):
        """Barra quadrada de a até b, em qualquer rumo."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d)
        if l < 1e-5: return
        d /= l; w = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0]); x = np.cross(d, w); x /= np.linalg.norm(x); y = np.cross(d, x); e2 = e if e2 is None else e2; o = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        A_ = [a + (x * i + y * j) * e / 2 for i, j in o]; B = [b + (x * i + y * j) * e2 / 2 for i, j in o]; uv = [(0, 0), (e, 0), (e, e), (0, e)]
        for i in range(4): j = (i + 1) % 4; s.face([A_[i], A_[j], B[j], B[i]], [(0, 0), (e, 0), (e, l), (0, l)], mat, tom, ext)
        s.face(B, uv, mat, tom, ext); s.face(A_[::-1], uv, mat, tom, ext)
    def tubo(s, P, r=.2, mat=COBRE, tom=0, ext=0, n=7, tampa=True):
        P = [np.array(p, float) for p in P]; A_ = []; u = 0; U = [0]
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); d /= np.linalg.norm(d) or 1; w = np.array([0, 0, 1.]) if abs(d[2]) < .93 else np.array([0, 1., 0]); x = np.cross(d, w); x /= np.linalg.norm(x); y = np.cross(d, x); A_.append((p, x, y))
            if i: u += np.linalg.norm(p - P[i - 1]); U.append(u)
        pt = lambda i, k: A_[i][0] + (A_[i][1] * math.cos(k / n * TAU) + A_[i][2] * math.sin(k / n * TAU)) * r
        for i in range(len(P) - 1):
            for k in range(n): a, b = k / n * r * TAU, (k + 1) / n * r * TAU; s.face([pt(i, k), pt(i, k + 1), pt(i + 1, k + 1), pt(i + 1, k)], [(a, U[i]), (b, U[i]), (b, U[i + 1]), (a, U[i + 1])], mat, tom, ext)
        if tampa: s.face([pt(len(P) - 1, k) for k in range(n)], [(0, 0)] * n, mat, tom, ext); s.face([pt(0, k) for k in range(n - 1, -1, -1)], [(0, 0)] * n, mat, tom, ext)
    def torno(s, perfil, n=16, cx=0, cy=0, mat=METAL, tom=0, ext=0, rot=0, arco=(0, 1), mats=None):
        """Perfil (raio, z) girado em volta do eixo. Sobe no sentido em que a face olha para fora."""
        u = 0; k0, k1 = int(arco[0] * n), int(round(arco[1] * n))
        for i in range(len(perfil) - 1):
            (r0, z0), (r1, z1) = perfil[i], perfil[i + 1]; h = math.hypot(r1 - r0, z1 - z0); mt = mats[i] if mats else (mat, tom, ext); rm = max(r0, r1); chao = abs(z1 - z0) < 1e-4; reto = abs(r1 - r0) < 1.2
            for k in range(k0, k1):
                a, b = rot + k / n * TAU, rot + (k + 1) / n * TAU; q = [(r0, a, z0), (r0, b, z0), (r1, b, z1), (r1, a, z1)]; P = [(cx + r * math.cos(t), cy + r * math.sin(t), z) for r, t, z in q]; ua, ub = k / n * rm * TAU, (k + 1) / n * rm * TAU; va, vb = (z0, z1) if reto and z0 >= 0 else (u, u + h)
                UV = [(x + 32, y + 32) for x, y, _ in P] if chao else [(ua, va), (ub, va), (ub, vb), (ua, vb)]
                if r0 < 1e-4: P.pop(0); UV.pop(0)
                elif r1 < 1e-4: P.pop(3); UV.pop(3)
                s.face(P, UV, *mt)
            u += h
        if perfil[0][0] > 1.4 and -.1 <= perfil[0][1] <= .1 and not s.M and mat != AREIA: s.face([(cx + perfil[0][0] * math.cos(-k / n * TAU), cy + perfil[0][0] * math.sin(-k / n * TAU), .05) for k in range(n)], [(0, 0)] * n, VAO, 0)
    # ---- letreiro: painel com moldura e dois braços. nx, ny: para onde olha
    def placa(s, x, y, z, nx, ny, w, h, sinal, dupla=False, e=.18, fora=.3, moldura=METAL, cor=0):
        l = math.hypot(nx, ny); nx /= l; ny /= l; t = np.array([-ny, nx]); nr = np.array([nx, ny]); c = np.array([x, y]) + nr * fora; p = lambda u, f, v: (*(c + t * u + nr * f), z + v)
        B = [tuple(c + t * u + nr * f) for u, f in ((-w / 2 - .1, e / 2 - .04), (-w / 2 - .1, -e / 2), (w / 2 + .1, -e / 2), (w / 2 + .1, e / 2 - .04))][::-1]
        s.prisma(B, z - .1, z + h + .1, moldura, moldura, fundo=moldura, passo=99); uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        s.face([p(-w / 2, e / 2, 0), p(w / 2, e / 2, 0), p(w / 2, e / 2, h), p(-w / 2, e / 2, h)], uv, PLACA, sinal, cor)
        if dupla: s.face([p(w / 2, -e / 2 - .03, 0), p(-w / 2, -e / 2 - .03, 0), p(-w / 2, -e / 2 - .03, h), p(w / 2, -e / 2 - .03, h)], uv, PLACA, sinal, cor)
        if fora > .2:
            for v in (.18, .82): s.viga((x - nx * .1, y - ny * .1, z + h * v), (*(c - nr * e / 2), z + h * v), .1)
    def lamina(s, x, y, z, nx, ny, w, h, sinal, cor=0):
        """Letreiro em pé, atravessado na fachada: os dois lados acendem."""
        l = math.hypot(nx, ny); nx /= l; ny /= l; s.placa(x + nx * (w / 2 + .35), y + ny * (w / 2 + .35), z, -ny, nx, w, h, sinal, True, .2, 0, cor=cor)
        for v in (.12, .88): s.viga((x - nx * .1, y - ny * .1, z + h * v), (x + nx * .4, y + ny * .4, z + h * v), .1)
    # ---- tralha de cobertura
    def ar(s, x, y, z, k=1., g=0):
        s.caixa(x, y, 1.1 * k, .9 * k, z, z + .7 * k, METAL, tom=s.r.choice((1, 2, 3)), g=g); s.torno([(.36 * k, z + .7 * k), (.36 * k, z + .82 * k), (.28 * k, z + .82 * k), (0, z + .72 * k)], 9, x, y, METAL, 4)
    def antena(s, x, y, z, h, luz=VERMELHO):
        s.viga((x, y, z), (x, y, z + h), .16, METAL, 1, e2=.05); s.caixa(x, y, .17, .17, z + h, z + h + .17, NEON, tom=luz, ext=240)
        for k in range(2): t = z + h * (.45 + .25 * k); w = h * (.09 - .03 * k); s.viga((x - w, y, t), (x + w, y, t), .06, METAL, 1); s.viga((x, y - w, t + .12), (x, y + w, t + .12), .06, METAL, 1)
    def prato(s, x, y, z, r=.6, g=0):
        s.viga((x, y, z), (x, y, z + r), .12); c = np.array([math.cos(g), math.sin(g), .75]); c /= np.linalg.norm(c); a = np.cross(c, (0, 0, 1)); a /= np.linalg.norm(a); b = np.cross(a, c); o = np.array([x, y, z + r * 1.15]); q = [o + c * .28 * r + (a * math.cos(k / 10 * TAU) + b * math.sin(k / 10 * TAU)) * r for k in range(10)]; uv = [(0, 0), (1, 0), (1, 1)]
        for k in range(10): s.face([o, q[k], q[(k + 1) % 10]], uv, METAL, 5); s.face([o, q[(k + 1) % 10], q[k]], uv, METAL, 5)
        s.viga(o, o + c * r * .8, .05)
    def caixadagua(s, x, y, z, r=.7, h=1.2, mat=CHAPA):
        for k in range(4): a = (k + .5) / 4 * TAU; s.viga((x + r * .8 * math.cos(a), y + r * .8 * math.sin(a), z), (x + r * .7 * math.cos(a), y + r * .7 * math.sin(a), z + .55), .1)
        s.torno([(0, z + .5), (r, z + .5), (r, z + .5 + h), (0, z + .5 + h * 1.28)], 10, x, y, mat, 2)
    def cobertura(s, p, z, k=1.):
        """Enche uma laje de máquinas sem deixar nada passar da beira."""
        xs, ys = [q[0] for q in p], [q[1] for q in p]; x0, x1, y0, y1 = min(xs) + 1, max(xs) - 1, min(ys) + 1, max(ys) - 1; r = s.r; usados = []
        if x1 <= x0 or y1 <= y0: return
        for _ in range(int((x1 - x0) * (y1 - y0) * .22 * k) + 1):
            for _ in range(9):
                x, y = r.uniform(x0, x1), r.uniform(y0, y1)
                if all(math.hypot(x - a, y - b) > c + .75 for a, b, c in usados): break
            else: continue
            t = r.random(); usados.append((x, y, .75))
            if t < .5: s.ar(x, y, z, r.uniform(.8, 1.25), r.choice((0, TAU / 4)))
            elif t < .62: s.prato(x, y, z, r.uniform(.4, .7), r.uniform(0, TAU))
            elif t < .74: s.antena(x, y, z, r.uniform(1.5, 3.2))
            elif t < .86: s.caixa(x, y, 1.5, 1.2, z, z + 1.1, CONC, LAJE); s.caixa(x, y - .62, .5, .06, z + .1, z + .9, NEON, tom=QUENTE, ext=120)
            else: s.caixadagua(x, y, z, .5, .8)
    def plataforma(s, x, y, z, r=2.6, bx=0, by=0, cor=CIANO):
        """Heliporto em balanço, com escora até (bx, by) na parede."""
        p = reg(8, r, TAU / 16, x, y); s.prisma(p, z - .3, z, METAL, POUSO, 1, fundo=METAL, tt=cor); s.anel(p, z - .2, cor, .1, .05)
        dx, dy = bx - x, by - y; l = math.hypot(dx, dy)
        if l > .1:
            for k in (-1, 1): ox, oy = -dy / l * r * .45 * k, dx / l * r * .45 * k; s.viga((x + ox, y + oy, z - .3), (bx + ox * .6, by + oy * .6, z - r * .9), .22, METAL, 1)
        else: s.prisma(reg(8, r * .45, TAU / 16, x, y), z - 1.6, z - .3, METAL, None, 1)
    # ---- base com pé-direito alto: vidro aceso, pilares e marquise
    def saguao(s, p, h=2.6, cor=CIANO, rec=.8, cada=2.4, topo=True):
        q = folga(p, rec); s.prisma(q, 0, h, VIDRO, None, 6, 235, passo=3); s.nervuras(folga(p, .45), 0, h, cada, 0, .36, CONC, 1); s.prisma(p, h, h + .55, CONC, LAJE if topo else None, 1, fundo=METAL); s.anel(p, h + .08, cor, .12)
    def fumo(s, x, y, z, r=.8, cor=0): s.fu.append([round(x, 2), round(-y, 2), round(z, 2), round(r, 2), cor])      # 0 vapor claro, 1 fumaça morna, 2 vapor verde
    def pe(s, z0, z1, hx, hy): s.seg.append([round(z0, 2), round(z1, 2), round(hx, 2), round(hy, 2)])
A = lambda n: n * AND

# ================================================================ NÚCLEO
@obra("mega_fenda", "Torre da Fenda", "nucleo", sem=11)
def _(o):
    """Duas lâminas e uma fenda acesa de cima a baixo."""
    b = ret(17, 13, 1.6); o.saguao(b, 3.4, MAGENTA); o.prisma(ret(15.6, 11.6, 1.2), 3.95, 7.2, CONC, LAJE, 1); o.nervuras(ret(15.6, 11.6, 1.2), 3.95, 7.2, 1.3, .3, .3, METAL, 1)
    for sx, h, inc in ((-1, 60.4, .75), (1, 51.8, .5)):
        c = sx * 4.35; p = [(c - 3.2, -5), (c + 3.2, -5), (c + 3.2, 5), (c - 3.2, 5)]; e = .9 if sx < 0 else 0; f = .9 - e; p2 = [(c - 3.2 + e, -4), (c + 3.2 - f, -4), (c + 3.2 - f, 4.4), (c - 3.2 + e, 4.4)]; fora = 3 if sx < 0 else 1
        ld = [(VIDRO, 0, 120), (VIDRO, 0, 95), (VIDRO, 0, 120), (VIDRO, 0, 95)]; ld[4 - fora] = (METAL, 1, 0)
        o.prisma(p, 7.2, h, VIDRO, METAL, p2=p2, z2=lambda x, y, h=h, inc=inc, c=c, sx=sx: h - (x - c) * inc * sx, lados=ld, passo=6)
        o.nervuras(p, 7.2, h - 3, 2.2, .3, .16, METAL, 1, p2=p2, arestas=[0, 2]); o.nervuras(p, 7.2, h - 5, 3.4, .75, .5, CONC, 1, p2=p2, arestas=[fora])
        for z in (A(20), A(36), A(52)): o.faixa([(q[0] * (1 - z / h) + w[0] * z / h, q[1] * (1 - z / h) + w[1] * z / h) for q, w in zip(p, p2)], z, .85, .16, METAL, 1)
    o.prisma(ret(2.4, 7.4), 7.2, 49, NEON, METAL, MAGENTA, 70); o.prisma(ret(1.9, 8), 7.2, 48, METAL, METAL, 1)
    for k in range(8): z = 9.6 + k * 5.1; o.caixa(0, 0, 2.5, 9.4, z, z + .5, METAL, tom=1, fundo=True); o.caixa(0, -4.75, 2.4, .1, z + .1, z + .35, NEON, tom=MAGENTA, ext=230)
    o.plataforma(-10.2, -1.5, A(27), 2.7, -7.2, -1.5, MAGENTA); o.lamina(7.5, -3.6, A(14), 1, 0, 2.2, 13.5, 16); o.placa(-4.35, -4.8, A(12), 0, -1, 5, 7.6, 32, cor=1, fora=.6); o.antena(-6, 2.2, 61, 8); o.antena(-5.2, .6, 60, 5); o.pe(0, 7.2, 8.5, 6.5); o.pe(7.2, 60, 7.6, 5)

@obra("mega_colmeia", "Colmeia Vertical", "nucleo", sem=5)
def _(o):
    """Cápsulas de moradia encaixadas num eixo, como gavetas mal fechadas."""
    b = ret(15, 15, 2.6); o.saguao(b, 2.6, AMBAR); o.prisma(ret(6.4, 6.4, .6), 3.1, 44, METAL, LAJE, 1); o.prisma(ret(5, 5), 44, 46, CONC, LAJE, 1); o.plataforma(0, 0, 47.4, 3.6, 0, 0, AMBAR); r = o.r
    H = 2.55; pos = [(x, y) for x in (-4.9, -1.65, 1.65, 4.9) for y in (-4.9, -1.65, 1.65, 4.9) if max(abs(x), abs(y)) > 3]
    for k in range(15):
        z = 3.5 + k * (H + .12)
        for x, y in pos:
            quina = abs(x) > 3 and abs(y) > 3
            if r.random() < (.42 if quina else .13) + (.25 if k > 12 else 0): continue
            dx = (r.choice((0, .35, .8, 1.3)) if abs(x) > 3 else 0) * np.sign(x); dy = (r.choice((0, .35, .8, 1.3)) if abs(y) > 3 else 0) * np.sign(y); cor = r.random(); q = ret(3.1, 3.1, .22, x + dx, y + dy); m = [(CONC, 1 if cor < .5 else 2, 0)] * 8; c = (JANELA, r.randrange(4), r.choice((90, 150, 215)))
            if y < -3: m[0] = c
            if x > 3: m[2] = c
            if y > 3: m[4] = c
            if x < -3: m[6] = c
            o.prisma(q, z, z + H, CONC, LAJE, lados=m, fundo=METAL, tt=1, passo=9)
            if r.random() < .16: o.anel(q, z + .05, r.choice((AMBAR, MAGENTA, CIANO)), .1, .04)
            if r.random() < .3 and y < -3: o.caixa(x + dx + r.uniform(-.8, .8), y + dy - 1.75, .8, .4, z + .3, z + .8, METAL, tom=3, fundo=True)
    for x, y in ((-3.3, -3.3), (3.3, 3.3), (3.3, -3.3)): o.tubo([(x, y, 3), (x, y, 45)], .28, COBRE, 1)
    o.lamina(5.2, -6.9, A(15), 0, -1, 2, 9.5, 17); o.lamina(-7.2, -5, A(28), -1, 0, 1.8, 8, 20); o.placa(0, -7.6, A(5), 0, -1, 6, 3, 1, fora=.4); o.antena(1.8, 1.8, 47.4, 6); o.pe(0, 3, 7.5, 7.5); o.pe(3, 43, 6.8, 6.8)

@obra("mega_aneis", "Torre dos Anéis", "nucleo", sem=23)
def _(o):
    """Doca vertical: três anéis de pouso e a coroa aberta."""
    b = reg(12, 9, TAU / 24); o.saguao(b, 3, CIANO); o.prisma(reg(12, 7.6, TAU / 24), 3.55, 8, CONC, LAJE, 1); p = reg(12, 5.9, TAU / 24); p2 = reg(12, 5.0, TAU / 24)
    o.prisma(p, 8, 56, VIDRO, LAJE, 1, 110, p2=p2, passo=6); o.nervuras(p, 8, 56, 2.9, .34, .24, METAL, 1, p2=p2)
    for z, r in ((17, 9.4), (31, 8.7), (44, 8)):
        o.torno([(5, z - 2.2), (r - .3, z - .5), (r, z - .35), (r, z), (5, z)], 24, mats=[(METAL, 1, 0), (NEON, CIANO, 210), (METAL, 2, 0), (LAJE, 1, 0)]); o.torno([(5.75, z), (5.75, z + 1.7), (5.2, z + 1.7)], 24, mat=VIDRO, tom=6, ext=230)
        for k in range(5): a = k / 5 * TAU + z; x, y = math.cos(a) * (r - 1.7), math.sin(a) * (r - 1.7); o.prisma(reg(8, 1.3, 0, x, y), z, z + .08, METAL, POUSO, tt=k % 4)
        for k in range(8): a = (k + .5) / 8 * TAU; o.viga((math.cos(a) * 5.6, math.sin(a) * 5.6, z - 4.2), (math.cos(a) * (r - .9), math.sin(a) * (r - .9), z - .6), .3, METAL, 1)
    o.prisma(reg(12, 5.4, TAU / 24), 56, 57, METAL, LAJE, 1); o.prisma(reg(8, 2.4, 0), 57, 61, VIDRO, LAJE, 6, 230)
    R = 7.4; o.torno([(R - .7, 62), (R, 61.6), (R + .3, 62.4), (R, 63.6), (R - .7, 63.2), (R - .7, 62)], 28, mats=[(METAL, 1, 0), (METAL, 2, 0), (METAL, 1, 0), (METAL, 1, 0), (NEON, CIANO, 230)])
    for k in range(6): a = k / 6 * TAU; c, d = math.cos(a), math.sin(a); o.viga((c * 5, d * 5, 56.8), (c * (R - .3), d * (R - .3), 62.2), .34, METAL, 1)
    o.antena(0, 0, 61, 10); o.placa(0, -7.4, 4.4, 0, -1, 7, 3.2, 2, fora=.5); o.pe(0, 8, 9, 9); o.pe(8, 56, 6, 6)

@obra("mega_jardins", "Zigurate dos Jardins", "nucleo", sem=31)
def _(o):
    """Terraços plantados: quem mora no alto não vê a rua."""
    w, d = 22, 18; o.saguao(ret(w, d, 1.5), 3, ACIDO); z = 3.55; r = o.r
    for k in range(8):
        h = A(r.choice((4, 5, 5))); w2, d2 = w - 1.5 - k * 2.05, d - 1.4 - k * 1.7; cx = (.5 if k % 2 else -.5) * min(1, k * .4); p = ret(w2, d2, 1.1, cx, 0); o.prisma(p, z, z + h, VIDRO if k % 3 else JANELA, LAJE, (3, 2, 1)[k % 3], 150, tt=1, passo=5); o.faixa(p, z + h - .35, .35, .2, CONC, 2)
        o.mureta(folga(p, .35), z + h, .4, .8, CONC, 2); g = folga(p, .45); g2 = folga(g, .6); n = 8
        for i in range(n):
            a, b, c, e = g[i], g[(i + 1) % n], g2[(i + 1) % n], g2[i]; o.quadra((*a, z + h + .46), (*b, z + h + .46), (*c, z + h + .62), (*e, z + h + .62), VERDE, 0, passo=1.6); L = math.hypot(b[0] - a[0], b[1] - a[1])
            for _ in range(int(L / 1.1)): t = r.random(); x, y = (a[0] * (1 - t) + b[0] * t) * .97 + cx * .03, (a[1] * (1 - t) + b[1] * t) * .97; s = r.uniform(.4, .85); o.torno([(0, z + h + .3), (s, z + h + .5 + s * .5), (s * .7, z + h + .6 + s * 1.1), (0, z + h + .7 + s * 1.4)], 6, x, y, VERDE, r.randrange(3), rot=r.random())
        if k == 1: o.placa(cx, -d2 / 2, z - 1.4, 0, -1, 9, 5.2, 33, cor=3, fora=1.4)
        z += h
    o.prisma(ret(3.4, 3, .5), z, z + 4.2, ESTUFA, LAJE, 0, 200); o.antena(0, 0, z + 4.2, 6); o.lamina(10.3, -6, 4.8, 1, 0, 1.9, 6.5, 21); o.pe(0, 8, 11, 9); o.pe(8, 18, 8.6, 7.2); o.pe(18, 34, 5, 4.4)

@obra("mega_gemeas", "As Gêmeas", "nucleo", sem=41)
def _(o):
    """Duas torres que se dão as mãos em três alturas."""
    o.saguao(ret(21, 11.5, 2), 3, VIOLETA); H = (56, 49)
    for i, (cx, g) in enumerate(((-5.6, .16), (5.6, -.16))):
        n = 5; z = 3.55
        for k in range(n):
            h = (H[i] - 3.55) / n; q = mov(gir(ret(7.4 - k * .32, 7.4 - k * .32, 1.5), g + k * .11 * (1 if i else -1)), cx, 0); o.prisma(q, z, z + h - .5, VIDRO, LAJE, 4 if i else 0, 130 + k * 12, passo=6); o.prisma(folga(q, .5), z + h - .5, z + h, NEON if k < n - 1 else METAL, LAJE, VIOLETA, 120); o.nervuras(q, z, z + h - .5, 1.9, .2, .14, METAL, 1); z += h
        o.cobertura(folga(q, .6), z, .8); o.antena(cx, 1, z, 7 - i * 2)
    for z in (15, 29, 42):
        p = ret(8, 3.4); o.prisma(p, z, z + 2.55, VIDRO, LAJE, 6, 225, fundo=METAL); o.faixa(p, z - .2, .3, .12, METAL, 1); o.faixa(p, z + 2.5, .25, .12, METAL, 1); o.anel(p, z - .3, VIOLETA, .1, .14)
        for sx in (-1, 1): o.viga((sx * 2.6, 0, z - .1), (sx * 4.4, 0, z - 3.4), .4, METAL, 1)
    o.placa(-5.6, -3.7, A(12), -.16, -1, 5, 9, 34, cor=6, fora=.6); o.lamina(9.4, -1, A(16), 1, -.2, 2, 11, 18); o.placa(5.6, -3.7, A(38), .1, -1, 5, 2.6, 3, fora=.6); o.pe(0, 3.5, 10.5, 5.7); o.pe(3.5, 49, 9.3, 4)

@obra("mega_agulha", "Agulha", "nucleo", sem=53)
def _(o):
    """A mais alta, com o disco de observação."""
    b = ret(15, 15, 3.6); o.saguao(b, 3.2, BRANCO); o.prisma(ret(12.6, 12.6, 3.2), 3.75, 9, JANELA, LAJE, 1, 150); o.mureta(ret(12.6, 12.6, 3.2), 9, .5, .3, CONC, 1, BRANCO)
    for k in range(4): a = k / 4 * TAU + TAU / 8; c, s = math.cos(a), math.sin(a); p = gir([(4.6, -.55), (7.9, -.55), (7.9, .55), (4.6, .55)], a); q = gir([(2.4, -.3), (3.1, -.3), (3.1, .3), (2.4, .3)], a); o.prisma(p, 3.7, 40, CONC, CONC, 1, p2=q, passo=6); o.viga((c * 7.95, s * 7.95, 4), (c * 3.15, s * 3.15, 40), .16, NEON, BRANCO, 200)
    o.torno([(4.6, 9), (3.4, 26), (2.7, 44)], 12, mat=VIDRO, tom=2, ext=140, rot=TAU / 24); o.torno([(2.7, 44), (6.6, 46.4), (7, 46.9), (7, 47.4), (6.2, 49.4), (3, 50.2), (2, 50.2)], 24, mats=[(METAL, 2, 0), (METAL, 1, 0), (NEON, BRANCO, 230), (VIDRO, 6, 240), (METAL, 2, 0), (LAJE, 1, 0)])
    o.torno([(2, 50), (1.5, 66), (.9, 74), (0, 74.2)], 10, mat=VIDRO, tom=2, ext=90)
    for z in (55, 60, 65, 70): r = 2 - (z - 50) * .045; o.torno([(r - .1, z), (r + .5, z + .12), (r + .5, z + .34), (r - .2, z + .34)], 14, mats=[(METAL, 1, 0), (NEON, BRANCO, 180), (METAL, 1, 0)])
    o.antena(0, 0, 74, 13); o.placa(0, -6.3, 4.6, 0, -1, 6, 3, 4, fora=.5); o.pe(0, 9, 7.5, 7.5); o.pe(9, 44, 4.4, 4.4); o.pe(44, 51, 7, 7); o.pe(51, 74, 2, 2)

@obra("mega_portico", "Pórtico", "nucleo", sem=61)
def _(o):
    """Uma torre montada na avenida: a rua passa por baixo dela, ao longo de y (vão de 8 quadrados)."""
    for sx in (-1, 1):
        c = sx * 7.4; o.saguao(ret(6.6, 13, 1, c, 0), 2.8, AMBAR, .6); q = ret(6.2, 12.6, .9, c, 0); o.prisma(q, 3.3, 17, JANELA, None, 2, 140); o.nervuras(q, 3.3, 17, 2.1, .3, .3, CONC, 1); x0, x1 = c - 3.1, c + 3.1; y = 6.3
        o.prisma([(x0, -y), (x1, -y), (x1, y), (x0, y)], 17, 22, METAL, None, 1, p2=[(x0 if sx < 0 else 0, -y), (x1 if sx > 0 else 0, -y), (x1 if sx > 0 else 0, y), (x0 if sx < 0 else 0, y)], fundo=METAL)
    for y in (-4.6, -1.5, 1.5, 4.6): o.caixa(0, y, 5, .4, 19.2, 19.6, NEON, tom=AMBAR, ext=150, fundo=True)
    z = 22.6; o.prisma(ret(21, 12.8, .9), 22, z, CONC, METAL, 1, fundo=METAL)
    for k, (w, d, h) in enumerate(((20.4, 12, 9), (18.6, 11, 9), (12, 9.4, 8), (7.5, 7, 5))):
        cx = (0, 0, -2.4, -3.4)[k]; q = ret(w, d, .9, cx, 0); o.prisma(q, z, z + h, VIDRO if k % 2 == 0 else JANELA, LAJE, (5, 2, 5, 1)[k], 140, passo=6); o.nervuras(q, z, z + h, 2.6, .28, .2, METAL, 1); o.faixa(q, z + h, .3, .15, CONC, 1, topo=LAJE); z += h + .3
        if k == 3: o.cobertura(q, z, .8)
    o.plataforma(6.6, 0, 42.6, 2.7, 6.6, 0, AMBAR); o.placa(0, -6.35, 23.2, 0, -1, 14, 6, 35, cor=2, fora=.6); o.placa(-7.4, -6.6, 5, 0, -1, 4.6, 2.3, 5, fora=.4); o.lamina(7.4, -6.6, 5, 0, -1, 1.7, 8, 19); o.antena(-3.4, 0, z, 7); o.pe(0, 22, 10.8, 6.6); o.pe(22, 32, 10.3, 6.1); o.pe(32, 50, 8, 5)

@obra("mega_bigorna", "Bigorna", "nucleo", sem=71)
def _(o):
    """Fuste fino e a cabeça enorme em balanço: escritório de quem manda."""
    b = ret(13, 13, 2); o.saguao(b, 3.2, VERMELHO); p = ret(7, 7, 1.2); o.prisma(p, 3.75, 27, METAL, None, 1); o.nervuras(p, 3.75, 27, 1.6, .5, .28, CONC, 1)
    for sx in (-1, 1): o.caixa(sx * 3.62, 0, .12, 1.5, 4, 27, NEON, tom=VERMELHO, ext=150)
    q = ret(19, 14.5, 1.6); o.prisma(p, 27, 32, METAL, None, 2, p2=q, passo=4); z = 32
    for k in range(3): h = A(6); w = folga(q, k * .15); o.prisma(w, z, z + h - .6, VIDRO, METAL, 0 if k != 1 else 6, 170, passo=5); o.prisma(folga(w, .35), z + h - .6, z + h, NEON if k == 1 else METAL, METAL, VERMELHO, 170); z += h
    o.faixa(q, z - .1, .7, .3, METAL, 1, topo=LAJE); o.mureta(folga(q, -.3), z + .6, .6, .4, METAL, 1, VERMELHO); o.prisma(ret(6, 5, .8, -4.6, 0), z + .6, z + 5, METAL, LAJE, 1); o.plataforma(4.6, 0, z + 1.9, 3.6, 4.6, 0, VERMELHO); o.antena(-4.6, 0, z + 5, 9); o.cobertura(ret(6, 5, 0, -4.6, 0), z + 5, .5)
    for k in range(4): a = k / 4 * TAU + TAU / 8; o.viga((math.cos(a) * 4.4, math.sin(a) * 4.4, 14), (math.cos(a) * 9, math.sin(a) * 9, 31), .55, CONC, 1)
    o.placa(0, -7.1, 34, 0, -1, 9, 4.5, 36, cor=5, fora=.5); o.placa(0, -4.2, 6, 0, -1, 5.4, 2.7, 6, fora=.7); o.pe(0, 4, 6.5, 6.5); o.pe(4, 27, 4, 4); o.pe(27, 48, 9.6, 7.3)

@obra("mega_servidor", "Cofre de Dados", "nucleo", sem=83)
def _(o):
    """Sem uma janela: só calor, ventiladores e luz de alerta."""
    o.prisma(ret(17, 13, .6), 0, 2.2, CONC, LAJE, 1); q = ret(15.6, 11.6, .5); o.prisma(q, 2.2, 29, METAL, LAJE, 1, passo=5); o.nervuras(q, 2.2, 28, 1.05, .55, .3, METAL, 1)
    for z in (9, 16, 23): o.faixa(q, z, 1.2, .7, METAL, 2); o.anel(q, z + .5, VERMELHO, .14, .74)
    z = 29; o.mureta(ret(16.4, 12.4, .5), z, .8, .5, METAL, 1)
    for x in (-5, 0, 5):
        for y in (-2.9, 2.9): o.torno([(2.1, z), (2.1, z + 1.7), (1.8, z + 1.7), (1.7, z + 1), (.4, z + 1), (.4, z + 1.4), (0, z + 1.4)], 16, x, y, mats=[(METAL, 1, 0), (METAL, 2, 0), (NEON, VERMELHO, 60), (METAL, 4, 0), (METAL, 1, 0), (METAL, 1, 0)])
    for x in (-1, 1): o.tubo([(x * 8.35, -3, .3), (x * 8.35, -3, 26), (x * 6.3, -3, 29.6)], .5, COBRE, 1, n=9); o.tubo([(x * 8.35, 2.4, .3), (x * 8.35, 2.4, 20), (x * 6.8, 2.4, 21)], .5, COBRE, 1, n=9)
    o.placa(0, -6.35, 5, 0, -1, 5, 2.5, 7, fora=.7); o.caixa(0, -6.55, 3.4, .3, 0, 1.9, METAL, tom=3); o.caixa(0, -6.72, 3.5, .1, 1.9, 2.0, NEON, tom=VERMELHO, ext=160); o.pe(0, 30, 8.4, 6.6)

# ================================================================ CIDADE ALTA: o que enche os quarteirões entre as grandes
def medio(o, w, d, partes, tom, cor):
    o.saguao(ret(w, d, .7), 2.3, cor, .5); z = 2.85
    for k, (e, n, m) in enumerate(partes): q = ret(w * e - .4, d * e - .4, .6); h = A(n); o.prisma(q, z, z + h, m, LAJE, tom if m == VIDRO else (tom + k) % 4, 140, passo=5); o.nervuras(q, z, z + h, 2.3, .2, .2, METAL if m == VIDRO else CONC, 1); z += h; o.mureta(q, z, .45, .22, CONC, 1, cor if k == len(partes) - 1 else None)
    e = partes[-1][0]; o.cobertura(ret(w * e - 1.2, d * e - 1.2), z, 1.1); return z
@obra("alto_vitral", "Edifício Vitral", "alta", sem=101)
def _(o): z = medio(o, 11, 9.5, ((1, 12, VIDRO), (.8, 8, VIDRO), (.52, 4, JANELA)), 1, CIANO); o.placa(0, -4.75, 4.2, 0, -1, 6, 3, 8, fora=.4); o.lamina(5.4, -2.6, 5.5, 1, 0, 1.5, 7, 22); o.pe(0, 12, 5.5, 4.8); o.pe(12, z, 4.4, 3.8)
@obra("alto_varandas", "Condomínio Varanda", "alta", sem=103)
def _(o):
    w, d = 10.5, 10; o.saguao(ret(w, d, .5), 2.3, QUENTE, .5); p = ret(w - 1.6, d - 1.6, .4); n = 17; o.prisma(p, 2.85, 2.85 + A(n), JANELA, LAJE, 3, 170); r = o.r
    for k in range(n):
        z = 2.85 + A(k); o.faixa(p, z - .06, .12, .78 if k % 6 else .95, CONC, 2)
        for nx, ny in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            for u in (-2.9, 0, 2.9):
                if r.random() < .28: continue
                c = (nx * (w / 2 - .06) - ny * u, ny * (d / 2 - .06) + nx * u); a, b = (c[0] + ny * 1.2, c[1] - nx * 1.2), (c[0] - ny * 1.2, c[1] + nx * 1.2); lona = r.random() < .22; h = .75 if lona else .4; m, t = (LONA, r.randrange(5)) if lona else (METAL, 3)
                o.quadra((*a, z), (*b, z), (*b, z + h), (*a, z + h), m, t, passo=9); o.quadra((*b, z), (*a, z), (*a, z + h), (*b, z + h), m, t, passo=9)
    z = 2.85 + A(n); o.mureta(p, z, .5); o.cobertura(p, z, 1.3); o.lamina(-3.6, -5.1, 5, 0, -1, 1.5, 8, 23); o.placa(2.4, -5.0, 3.2, 0, -1, 4, 2, 9, fora=.4); o.pe(0, z, 5.3, 5)
@obra("alto_capsulas", "Hotel Cápsula", "alta", sem=107)
def _(o):
    w, d = 12, 8; o.saguao(ret(w, d, .4), 2.3, MAGENTA, .5); q = ret(w - .6, d - .6, .3); o.prisma(q, 2.85, 14.6, CONC, LAJE, 2); r = o.r
    for k in range(9):
        for i in range(8):
            x = -4.9 + i * 1.4; z = 3.15 + k * 1.26
            for f in (-1, 1): y = f * (d / 2 - .3); c = r.choice((QUENTE, QUENTE, CIANO, MAGENTA, BRANCO, None, None)); o.caixa(x, y, 1.16, .5, z, z + 1.02, METAL, tom=2, fundo=True); a, b = x + .4 * f, x - .4 * f; yy = y + .26 * f; o.face([(a, yy, z + .16), (b, yy, z + .16), (b, yy, z + .84), (a, yy, z + .84)], [(0, 0), (1, 0), (1, 1), (0, 1)], NEON if c is not None else METAL, 4 if c is None else c, r.randrange(70, 190))
    o.mureta(q, 14.6, .5, .22, CONC, 1, MAGENTA); o.cobertura(ret(6, 6, 0, -2.4, 0), 14.6, 1.1); o.prisma(ret(3, 5, .3, 3.8, 0), 14.6, 17.4, JANELA, LAJE, 1, 180)
    o.placa(2.8, -2.7, 18, 0, -1, 6, 3, 10, dupla=True, fora=0); o.viga((0, -2.5, 14.6), (0, -2.5, 20.6), .16); o.viga((5.6, -2.5, 14.6), (5.6, -2.5, 20.6), .16); o.lamina(5.7, -2.6, 3.8, 1, 0, 1.6, 9, 24); o.lamina(-5.7, 2, 5, -1, 0, 1.4, 7.5, 25); o.pe(0, 17, 6, 4)
def carro_chao(o, x, y, z, tom, g=0):
    o.caixa(x, y, .95, 1.9, z + .08, z + .42, PINTA, tom=tom, g=g); o.caixa(x, y + .1, .8, .95, z + .42, z + .7, VIDRO, PINTA, tom=7, tt=tom, g=g)
@obra("alto_garagem", "Garagem Vertical", "alta", sem=109)
def _(o):
    w, d = 12, 10; p = ret(w, d, .8); r = o.r
    for k in range(8):
        z = k * 1.55; o.prisma(p, z - .02, z + .22, CONC, LAJE, 2, fundo=METAL); o.anel(ret(w - 2, d - 2), z + 1.38, BRANCO if k % 3 else AMBAR, .07, 0)
        if k: o.mureta(p, z + .2, .42, .16, METAL, 5 if k % 2 else 2)
        for i in range(4):
            for f in (-1, 1):
                if k and r.random() < .72: carro_chao(o, -4 + i * 2.6, f * 3.3, z + .22, r.randrange(6))
    for x in (-5, 0, 5):
        for y in (-4, 4): o.caixa(x, y, .55, .55, 0, 12.2, CONC, tom=1)
    o.prisma(ret(3, 3.2), 0, 14.4, CONC, LAJE, 1); o.prisma(p, 12.4, 12.65, CONC, LAJE, 2, fundo=METAL); o.mureta(p, 12.65, .5, .18, METAL, 5); o.plataforma(3.6, 0, 14.4, 2.1, 3.6, 0, AMBAR); o.lamina(-6, -3, 3, -1, 0, 1.6, 7, 26); o.placa(0, -5.0, 5, 0, -1, 5, 2.5, 11, fora=.4); o.pe(0, 14.4, 6, 5)

# ================================================================ PEÇAS DO AR
@obra("passarela", "Passarela fechada", "ar", sem=3, trecho=8)
def _(o):
    """Trecho de 8 quadrados ao longo de x; o motor estica até a distância certa."""
    p = ret(8, 1.8); o.prisma(p, -.25, .1, METAL, None, 1, fundo=METAL); o.prisma(ret(8, 1.6), .1, 1.45, VIDRO, METAL, 6, 235, tt=2)
    for k in range(5): o.caixa(-4 + k * 2, 0, .22, 1.9, -.4, 1.6, METAL, tom=1, fundo=True)
    for y in (-.92, .92): o.viga((-4, y, -.12), (4, y, -.12), .09, NEON, CIANO, 200); o.viga((-4, y * .9, 1.52), (4, y * .9, 1.52), .12, METAL, 1)
@obra("trilho_alto", "Trilho suspenso", "nucleo", sem=4, trecho=8, raso=1)
def _(o):
    o.prisma(ret(8, 1.1), 5.2, 5.9, CONC, METAL, 1, fundo=CONC); o.prisma(ret(8, 1.6), 5.9, 6.05, METAL, METAL, 1, fundo=METAL)
    for y in (-.82, .82): o.viga((-4, y, 5.97), (4, y, 5.97), .08, NEON, AMBAR, 190)
    o.prisma(ret(1.1, 1.3, .25), 0, 5.2, CONC, None, 1, p2=ret(.9, 1.6, .2)); o.prisma(ret(1.8, 1.9, .3), 0, .5, CONC, CONC, 1); o.caixa(0, 0, 1.14, 1.36, 1, 1.5, PINTA, tom=6)
@obra("trem", "Trem suspenso", "ar", sem=6, voa=1)
def _(o):
    for k in range(3): x = -5.4 + k * 5.4; p = mov(ret(5, 1.9, .2), x, 0); o.prisma(p, .1, .7, PINTA, None, 7, fundo=METAL); o.prisma(p, .7, 1.35, VIDRO, None, 6, 245); o.prisma(p, 1.35, 1.75, PINTA, METAL, 7, p2=mov(ret(4.8, 1.5, .2), x, 0)); o.caixa(x + 2.7, 0, .4, 1.3, .2, 1.4, METAL, tom=1)
    for s in (-1, 1): o.caixa(s * 7.95, 0, .08, 1.3, .35, .6, NEON, tom=BRANCO if s > 0 else VERMELHO, ext=250)
def voador(o, L, W, H, tom, estilo):
    """Carro sem roda: nariz para +x, luz branca na frente e vermelha atrás."""
    a, w = L / 2, W / 2; p = [(-a, -w * .8), (-a * .55, -w), (a * .45, -w), (a, -w * .55), (a, w * .55), (a * .45, w), (-a * .55, w), (-a, w * .8)]; o.prisma(folga(p, .12), -H * .22, 0, METAL, None, 1, p2=p, fundo=METAL); o.prisma(p, 0, H * .38, PINTA, PINTA, tom, p2=folga(p, .1), tt=tom)
    c = [(-a * .6, -w * .7), (a * .35, -w * .7), (a * .35, w * .7), (-a * .6, w * .7)]; t = [(-a * .42, -w * .55), (a * .02, -w * .55), (a * .02, w * .55), (-a * .42, w * .55)]; o.prisma(c, H * .36, H * .8, VIDRO, PINTA, 7, p2=t, tt=tom)
    for s in (-1, 1):
        o.caixa(a * .93, s * w * .42, .1, w * .34, H * .02, H * .2, NEON, tom=BRANCO, ext=255); o.caixa(-a + .02, s * w * .5, .1, w * .5, H * .06, H * .22, NEON, tom=VERMELHO, ext=255)
        for x in (-a * .62, a * .5): o.torno([(.0, -H * .34), (.26, -H * .34), (.3, -H * .1)], 8, x, s * w * .72, mats=[(NEON, CIANO if estilo < 2 else AMBAR, 220), (METAL, 1, 0)])
    if estilo == 1: o.caixa(-a * .8, 0, .3, W * .95, H * .55, H * .64, PINTA, tom=tom, fundo=True); o.caixa(-a * .8, -w * .8, .2, .08, H * .3, H * .56, METAL); o.caixa(-a * .8, w * .8, .2, .08, H * .3, H * .56, METAL)
    if estilo == 2: o.caixa(-a * .2, 0, .55, W * .5, H * .8, H * .98, NEON, tom=AMBAR, ext=230)
for i, (n, L, W, H, tom, e) in enumerate((("Voador", 2.1, 1.05, .8, 0, 0), ("Voador esportivo", 2.3, 1.1, .66, 1, 1), ("Táxi voador", 2.2, 1.1, .85, 2, 2), ("Furgão voador", 2.9, 1.3, 1.2, 3, 0))): obra("voador_%d" % (i + 1), n, "ar", sem=200 + i, voa=1)(lambda o, a=(L, W, H, tom, e): voador(o, *a))
@obra("balsa_voadora", "Balsa de carga", "ar", sem=210, voa=1)
def _(o):
    p = ret(9, 3.2, .8); o.prisma(folga(p, .6), -1, 0, METAL, None, 1, p2=p, fundo=METAL); o.prisma(p, 0, .5, PINTA, LAJE, 6); r = o.r
    for i in range(3):
        for j in (-.72, .72):
            for k in range(1 + (r.random() < .5)): o.caixa(-2.9 + i * 2.3, j, 2.1, 1.25, .5 + k * 1.05, 1.5 + k * 1.05, CHAPA, tom=r.randrange(5))
    o.caixa(3.5, 0, 1.2, 1.8, .5, 1.7, VIDRO, METAL, tom=6, ext=230)
    for x in (-3.4, 0, 3.4):
        for y in (-1.5, 1.5): o.torno([(0, -1.25), (.5, -1.25), (.55, -.6)], 10, x, y, mats=[(NEON, AMBAR, 230), (METAL, 1, 0)])
    o.anel(p, .15, AMBAR, .1, .04)
@obra("holo_carpa", "Carpa de luz", "ar", sem=220, voa=1)
def _(o):
    """Holograma: uma carpa que nada em volta da praça."""
    n, m = 22, 10; f = lambda t: (.12 + 1.35 * math.sin(min(1, t * 1.12) ** .8 * math.pi) ** .8 * (1 - .35 * t)) if t < .86 else .32 * (1 - (t - .86) * 1.5); ce = lambda t: (4 - t * 8, math.sin(t * 5.2 + .4) * 1.1 * t, 0)
    def P(i, k): t = i / n; x, y, z = ce(t); r = f(t); a = k / m * TAU; return (x, y + math.cos(a) * r * .8, z + math.sin(a) * r * 1.05)
    for i in range(n):
        for k in range(m): o.face([P(i, k), P(i, k + 1), P(i + 1, k + 1), P(i + 1, k)][::-1], [(i * .4 + .4, k * .4), (i * .4 + .4, k * .4 + .4), (i * .4, k * .4 + .4), (i * .4, k * .4)], HOLO, AMBAR if (i * 7 + k * 3) % 11 < 3 and 2 < i < 18 else MAGENTA if i < 19 else VIOLETA, 190)
    def nad(Q, c):
        for q in (Q, Q[::-1]): o.face(q, [(0, 0), (1, 0), (1, 1), (0, 1)][:len(q)], HOLO, c, 150)
    x, y, z = ce(1); nad([(x + .3, y, .1), (x - 2.4, y + 1, 1.9), (x - 1.5, y + .7, .1)], VIOLETA); nad([(x + .3, y, -.1), (x - 1.5, y + .7, -.1), (x - 2.2, y + .8, -1.8)], VIOLETA); nad([(1.2, .1, 1.1), (-1.6, .2, 1.0), (-1.9, .5, 1.9), (.3, .2, 2.4)], MAGENTA)
    for s in (-1, 1): nad([(2, s * .9, -.4), (1, s * .9, -.5), (.2, s * 2.6, -1), (1.3, s * 2.3, -.8)], MAGENTA); nad([(-1.2, s * .5 + .5, -.7), (-1.8, s * .5 + .6, -.7), (-2.3, s * 1.5 + .6, -1.2)], VIOLETA)

# ================================================================ mede a sombra de contato e empacota
def direcoes(n=44):
    d = []
    for k in range(n): u = (k + .5) / n; r = math.sqrt(u); a = k * 2.399963; d.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
    return np.array(d)
DIR = direcoes(); ALC = 7.
def sombra(o, voa):
    V, N, F = np.array(o.v), np.array(o.n), np.array(o.f); bvh = BVHTree.FromPolygons(V.tolist(), F.tolist()); ce = np.zeros_like(V); ct = np.zeros(len(V))
    for f in F:
        c = V[f].mean(0)
        for i in f: ce[i] += c; ct[i] += 1
    ce /= np.maximum(ct, 1)[:, None]; ao = np.ones(len(V))
    for i in range(len(V)):
        n = N[i]; w = np.array([0, 0, 1.]) if abs(n[2]) < .9 else np.array([1., 0, 0]); x = np.cross(w, n); x /= np.linalg.norm(x); y = np.cross(n, x); g = ce[i] - V[i]; p = V[i] + g * min(.12 if o.m[i][0] < 19 else .3, (.3 if o.m[i][0] < 19 else 1.) / (np.linalg.norm(g) + 1e-6)) + n * .03; D = DIR[:, :1] * x + DIR[:, 1:2] * y + DIR[:, 2:] * n; s = 0; op = Vector(p)
        for d in D:
            h = bvh.ray_cast(op, Vector(d), ALC)[3]
            if h is not None: s += (1 - h / ALC) ** .7
            elif not voa and d[2] < -.02 and -p[2] / d[2] < ALC: s += .55 * (1 - (-p[2] / d[2]) / ALC)
        ao[i] = 1 - s / len(D)
    return np.clip(ao, .06, 1)

def oct_(n):
    n = n / np.maximum(np.abs(n).sum(1, keepdims=True), 1e-9); x, y = n[:, 0].copy(), n[:, 1].copy(); b = n[:, 2] < 0
    x2 = (1 - np.abs(y)) * np.where(x >= 0, 1, -1); y2 = (1 - np.abs(x)) * np.where(y >= 0, 1, -1); x[b] = x2[b]; y[b] = y2[b]; return np.round(np.stack([x, y], 1) * 127).astype(np.int8)
def junta_iguais(o, ao):
    """Vértices repetidos pela repartição das paredes viram um só."""
    ch, novo, fica = {}, [], []
    for i in range(len(o.v)):
        k = (*[round(c * 200) for c in o.v[i]], *[round(c * 40) for c in o.n[i]], *[round(c * 60) for c in o.uv[i]], *o.m[i])
        if k not in ch: ch[k] = len(fica); fica.append([i, ao[i], 1])
        else: fica[ch[k]][1] += ao[i]; fica[ch[k]][2] += 1
        novo.append(ch[k])
    return [f[0] for f in fica], np.array([f[1] / f[2] for f in fica]), [[novo[a] for a in f] for f in o.f]

def main():
    i = sys.argv.index("--"); saida, so = os.path.abspath(sys.argv[i + 1]), sys.argv[i + 2:]
    if os.path.exists(os.path.join(AQUI, "megalopole_margem.py")): import megalopole_margem
    import megalopole_alta
    import megalopole_vias
    pecas = []; B = [bytearray(), bytearray()]; nv = ni = 0; guarda = os.environ.get("GUARDA")   # GUARDA: pasta com o que já foi medido, para refazer só os ids pedidos
    if guarda: guarda = os.path.join(guarda, "cache"); os.makedirs(guarda, exist_ok=True)
    for q in LISTA:
        arq = guarda and os.path.join(guarda, q["id"] + ".npz"); t0 = time.time(); pedido = not so or any(q["id"].startswith(s) for s in so)
        if arq and not pedido and os.path.exists(arq): d = np.load(arq); V, N, UV, MT, AO, F, seg = (d[k] for k in ("V", "N", "UV", "MT", "AO", "F", "seg")); seg = seg.tolist(); fu = d["fu"].tolist() if "fu" in d else []
        else:
            o = Obra(q.get("sem", 1)); q["f"](o); ao = sombra(o, q.get("voa")); f, AO, F = junta_iguais(o, ao); V, N, UV, MT, F = np.array(o.v)[f], np.array(o.n)[f], np.array(o.uv, float)[f], np.array(o.m)[f], np.array(F); seg = o.seg; fu = o.fu
            if arq: np.savez(arq, V=V, N=N, UV=UV, MT=MT, AO=AO, F=F, seg=np.array(seg, float), fu=np.array(fu, float))
            print("OK %-18s %6d tri %6d vert  alt %.1f  %.1fs" % (q["id"], len(F), len(V), V[:, 2].max(), time.time() - t0), flush=True)
        if len(V) > 65535: raise SystemExit("ERRO %s passou de 65535 vértices" % q["id"])
        V = V * [1, -1, 1]; N = N * [1, -1, 1]; lo, hi = V.min(0), V.max(0); t = np.maximum(hi - lo, 1e-4); uv = np.where((MT[:, 0] == PLACA)[:, None], UV * 4096, (UV + np.maximum(0, np.ceil(-UV.min(0) / 8) * 8)) * 64)
        R = np.zeros(len(V), dtype=[("p", "<u2", 3), ("m", "u1"), ("ao", "u1"), ("n", "i1", 2), ("tom", "u1"), ("ext", "u1"), ("uv", "<u2", 2)]); R["p"] = np.round((V - lo) / t * 65535); R["m"] = MT[:, 0]; R["ao"] = np.round(AO * 255); R["n"] = oct_(N); R["tom"] = MT[:, 1]; R["ext"] = np.clip(MT[:, 2], 0, 255); R["uv"] = np.clip(np.round(uv), 0, 65535)
        # cada campo em sequência e em diferenças: comprime bem melhor
        cru = R.view(np.uint8).reshape(len(V), 16); B[0] += np.diff(cru.astype(np.int16), axis=0, prepend=0).astype(np.uint8).T.tobytes(); ix = np.diff(F.ravel().astype(np.int64), prepend=0) & 65535; B[1] += np.concatenate([(ix & 255).astype(np.uint8), (ix >> 8).astype(np.uint8)]).tobytes()
        tri = V[F]; ar = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; cor = [round(float(ar[(MT[F[:, 0], 0] == NEON) & (MT[F[:, 0], 1] == k) & (tri[:, :, 2].mean(1) < 12)].sum()), 1) for k in range(8)]
        pecas.append(dict(id=q["id"], nome=q["nome"], faixa=q["faixa"], v=len(V), t=len(F), ov=nv, oi=ni, min=[round(float(x), 3) for x in lo], tam=[round(float(x), 3) for x in t], pe=seg, luz=cor, **({'fumo': fu} if fu else {}), **{k: q[k] for k in ("trecho", "voa", "raro", "raso") if k in q})); nv += len(V); ni += len(F) * 3
    gz = gzip.compress(bytes(B[0]) + bytes(B[1]), 9, mtime=0)
    with open(saida, "w", encoding="utf-8", newline="\n") as f: f.write('MODELOS_PACOTE("megalopole",{"nv":%d,"ni":%d,"pecas":[\n%s\n],\n"dados":"%s"});\n' % (nv, ni, ",\n".join(json.dumps(p, separators=(",", ":"), ensure_ascii=False) for p in pecas), base64.b64encode(gz).decode()))
    print("FIM %d peças, %d vértices, %d triângulos, arquivo %.2f MB" % (len(pecas), nv, ni // 3, os.path.getsize(saida) / 1e6))
if __name__ == "__main__": sys.modules["megalopole"] = sys.modules["__main__"]; main()
