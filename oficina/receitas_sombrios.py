# Peças dos continentes sombrios de D&D: lava, trevas, ossos, podre, fungos e abismo.
# Folha à parte: pecas/dnd_sombrios.js só é carregada quando o mapa pisa num desses domínios. Como refazer: oficina/sombrios.sh
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from formas import *
from objetos import *
import cidade as C, lugares

BAS = ["#393233", "#453c3a", "#2d282a", "#52463f"]; ESC = ["#5a4138", "#4a352f", "#6b4b3d"]; FOGO = ["#ff8a22", "#ff6a14", "#ffb03c"]; FERRUGEM = ["#6b3c2a", "#7c4830", "#59311f", "#8a5636"]
TREVA = ["#3b3048", "#463a56", "#2e2539", "#54476a"]; ARD = ["#4d4168", "#5b4d7c", "#403558", "#6a5a8c"]; ROXO = ["#b061ff", "#c98aff", "#9a48f0"]
OSSO = ["#e3d8b8", "#d3c6a2", "#efe6cc", "#bfb08a"]; COURO = ["#9a6b4a", "#87593c", "#ab7c58", "#754a33"]; SANGUE = ["#8c2a22", "#a1382c", "#74201c"]
LODO = ["#4f4a30", "#5e583a", "#403c28", "#6c6440"]; TABUA = ["#6f6846", "#5f5a3c", "#7e7650"]; PALHAP = ["#7d7440", "#8e8349", "#6a6536", "#99904f"]; BILE = ["#cfe04a", "#e2ee74", "#b4cc34"]
CHAPEU = [["#2c6a72", "#265c66", "#357a80"], ["#6e3260", "#5e2a54", "#7e3c6c"], ["#94523a", "#844632", "#a56046"]]; TALO = ["#cfd6c4", "#bcc6b4", "#dde2d0"]; LUME = ["#58f0da", "#8ff8ea", "#3fd8cc"]
LOUSA = ["#7f8ca6", "#6f7c96", "#93a1ba", "#616d86"]; NOITE = ["#2c3a66", "#36467a", "#243054", "#445690"]; ASTRO = ["#9fc8ff", "#cfe4ff", "#7fb0ff"]; LATAO = ["#c79a4a", "#b3873c", "#d8ae60"]
rosa = lambda i, n, d=0.: (math.cos(i / n * TAU + d), math.sin(i / n * TAU + d))

def solta(P, x, y, z, cor, s=.05, brilho=1.): P.add(bola(s, sub=2).t(T(x, y, z)), cor, "luz", brilho=brilho)
def chifre(P, a, m, b, r, cor, acab="osso"): c = linha(a, m, b, n=9); P.add(tubo(c, np.linspace(r, r * .12, len(c)), 9), cor, acab)
def fresta(P, c, r, cor, brilho=1.):
    """Rachadura acesa por cima de uma superfície."""
    P.add(tubo(np.asarray(c, float), r, 6), cor, "luz", brilho=brilho)
def janelas(P, L, W, z, cor, n=2, h=.34):
    def f(Q): [P.add(caixa(.28, .05, h, .01), cor, "luz", T((k + .5) / n * Q - Q / 2, -.03, z), brilho=.75) for k in range(n)]
    for i in range(4): C.lado(P, i, L, W, f)
def roda_pedra(P, R, h, tons, acab="pedra", n=14, fiadas=5):
    P.add(cil(R * .95, h, 32), tons[0], acab)
    for k in range(fiadas): anel_pedra(P, R * .97, k * h / fiadas, n, .16, h / fiadas * 1.02, tons, acab, a0=k * .4)
def luneta(P, x, y, z, R, cor, brilho=.9): P.add(cil(R, .02, 18), cor, "luz", T(x, y, z), brilho=brilho)

# ================================================================ lava
for i, (R, H) in enumerate([(1.15, 2.1), (.95, 1.8)]):
    @peca("pinheiro_brasa_%d" % (i + 1), "pinheiro_brasa", "Árvore em brasa", "natureza", medida=(R * 2, R * 2), semente=61 + i * 7)
    def _(P, R=R, H=H):
        pt = seca(P, R, H, ["#2b2423", "#362c29", "#211c1c"], n=8, esp=.12, nivel=3, torto=.18)
        for q in pt[::2]: solta(P, *q, FOGO[P.r.integers(3)], P.r.uniform(.022, .042))
        for k in range(6): x, y = rosa(k, 6, .4); fresta(P, linha((x * .17, y * .17, .10), (x * .12, y * .12, .36), (x * .09 + .03, y * .09, .70), n=6), .017, FOGO)
def colunas(P, R, H, q=.23, falta=.12):
    P.add(cil(R * .80, .05, 24, .02, irr=.2, s=P.semente), FOGO, "luz", brilho=.95); r = P.r
    for a in range(-6, 7):
        for b in range(-6, 7):
            x, y = q * 1.76 * (a + b * .5), q * 1.52 * b; d = math.hypot(x, y) / R
            if d > 1 or r.random() < falta * d: continue
            h = max(.10, H * (1 - d ** 1.6) * r.uniform(.62, 1.05) + .08); P.add(cil(q * .95, h, 6, .025).t(Rz(TAU / 12)), BAS, "pedra", T(x, y, 0) @ Rx(r.normal(0, .03)), var=.16)
@peca("basalto_1", "basalto", "Colunas de basalto", "natureza", medida=(2.3, 2.3), semente=5)
def _(P): colunas(P, 1.15, 1.35)
@peca("basalto_2", "basalto", "Colunas de basalto", "natureza", medida=(1.6, 1.6), semente=8)
def _(P): colunas(P, .8, .85, .19)
@peca("fumarola", "fumarola", "Boca de fogo", "natureza", medida=(1.5, 1.5), semente=4)
def _(P):
    P.add(revol([(.74, 0), (.58, .16), (.40, .40), (.30, .54), (.24, .55), (.20, .44), (.001, .42)], 30, .16, 4), ESC, "pedra"); P.add(cil(.21, .02, 20), FOGO[2], "luz", T(0, 0, .45), brilho=1.)
    for k in range(5): x, y = rosa(k, 5, .3); c = linha((x * .27, y * .27, .54), (x * .40 + .04, y * .40, .40), (x * .56, y * .56 + .05, .19), (x * .70, y * .70, .04), n=5); fresta(P, c, np.linspace(.040, .015, len(c)), FOGO)
    for k in range(9): x, y = rosa(k, 9); P.add(pedra(.12, .10, .10, k, 9, .1, 3).t(T(x * .66, y * .66, .02)), BAS, "pedra")
@peca("casa_lava", "casa_lava", "Casa de basalto", "construcoes", medida=(5.5, 5.0), semente=12)
def _(P):
    L, W, h, z1 = 4.4, 3.7, 1.3, 2.35; C.corpo(P, L, W, h, "pedra", porta=.4, tijolo=BAS, folha=None); C.telhado(P, L, W, h, z1, cobre=C.tl(BAS, "chata", "pedra", .52, .56, jit=.10, falta=.0), tons=ESC, cor=BAS, acab="pedra", aba=.32, oit=ESC, cacab="pedra", cume="quina")
    for s in (-1, 1):                                # canaletas acesas descem do cume até o beiral
        for x in ((-1.6, .3) if s < 0 else (-.7, 1.4)): q = P.r.uniform(-.34, .34, 5); c = linha(*[(x + q[k], s * (.16 + .47 * k), z1 + .11 - (z1 - h) * .235 * k) for k in range(5)], n=5); fresta(P, c, np.linspace(.030, .062, len(c)), FOGO)
    for k in range(7): P.add(revol([(.13, 0), (.10, .20), (.001, .46)], 5).duro(), BAS, "vidro", T(-2.1 + k * .70, 0, z1 + .05) @ Ry((k - 3) * .06))
    chamine(P, 1.5, .85, 1.5, 2.75, .74, .74, tons=BAS, fogo=True); luneta(P, 1.5, .85, 2.80, .25, FOGO[2], 1.); janelas(P, L, W, .55, FOGO[0], 3)
@peca("cabana_lava", "cabana_lava", "Fundição", "construcoes", medida=(4.2, 4.2), semente=14)
def _(P):
    roda_pedra(P, 1.65, 1.05, BAS)
    for k in range(9): m = P.marca(); P.add(extr([(-.66, -1.02), (.66, -1.02), (.30, .56), (-.30, .56)], 0, .13, .03), BAS if k % 3 else FERRUGEM, "pedra" if k % 3 else "ferro", var=.14); P.move(Rz(k / 9 * TAU + .2) @ T(0, -1.18, 1.36) @ Rx(.60), m)   # lajes em volta da boca do forno
    P.add(cil(.60, .5, 24), ESC, "pedra", T(0, 0, 1.35)); luneta(P, 0, 0, 1.86, .62, FOGO[0], 1.); anel_pedra(P, .66, 1.72, 9, .22, .28, BAS)
    for k in range(9): x, y = rosa(k, 9, .2 + TAU / 18 - TAU / 4); fresta(P, linha((x * .72, y * .72, 1.80), (x * 1.3, y * 1.3, 1.44), (x * 1.95, y * 1.95, .98), n=6), .035, FOGO)
    P.add(caixa(.9, .5, .95, .04), BAS, "pedra", T(0, -1.78, 0)); P.add(caixa(.5, .08, .7, .02), FOGO[0], "luz", T(0, -2.03, 0), brilho=.8)
@peca("torre_lava", "torre_lava", "Torre de obsidiana", "construcoes", medida=(4.2, 4.2), semente=17)
def _(P):
    R, h = 1.30, 3.1; P.add(revol([(R * 1.32, 0), (R * 1.10, .5), (R * .92, h * .8), (R * 1.06, h), (R * .78, h + .02), (R * .74, h - .22), (.001, h - .22)], 8).duro(), BAS, "pedra", Rz(TAU / 16)); luneta(P, 0, 0, h - .20, R * .60, FOGO[2], 1.); chamas(P, 0, 0, h - .15, .55, .9, 22)
    for k in range(8):
        x, y = rosa(k, 8, TAU / 16); b = 1 if k % 2 else .78; chifre(P, (x * R * .98, y * R * .98, h - .3), (x * R * 1.42 * b, y * R * 1.42 * b, h + .25), (x * R * 1.18, y * R * 1.18, h + .95 * b), .17, BAS, "vidro")
        fresta(P, linha((x * R * 1.31, y * R * 1.31, .05), (x * R * 1.10, y * R * 1.10, .7), (x * R * .99, y * R * .99, h * .7), n=8), .032, FOGO)
    for k in range(4): x, y = rosa(k, 4); P.add(caixa(.5, .9, 1.25, .06, afina=.6), BAS, "pedra", T(x * 1.62, y * 1.62, 0) @ Rz(k * TAU / 4 + TAU / 4))

# ================================================================ trevas
for i, (R, H) in enumerate([(1.45, 2.4), (1.2, 2.1)]):
    @peca("arvore_maldita_%d" % (i + 1), "arvore_maldita", "Árvore maldita", "natureza", medida=(R * 2, R * 2), semente=71 + i * 5)
    def _(P, R=R, H=H):
        pt = seca(P, R, H, ["#3a3046", "#483b56", "#2c2436"], n=6, esp=.17, nivel=3, torto=.42, abre=.70)
        for q in pt[::7]: solta(P, q[0], q[1], q[2] - .05, ROXO, .045)
        P.add(bola(.09, .13, .06).t(T(.13, -.10, H * .40)), ROXO[0], "luz", brilho=.9)
@peca("espinheiro_negro", "espinheiro_negro", "Espinheiro negro", "natureza", medida=(1.6, 1.6), semente=9)
def _(P):
    r = P.r
    for k in range(11):
        a, b = r.uniform(0, TAU), r.uniform(1.4, 2.6); R = r.uniform(.45, .76); z = r.uniform(.40, .62); c = np.array([(math.cos(a + b * t) * R * (.45 + .55 * t), math.sin(a + b * t) * R * (.45 + .55 * t), .05 + z * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]); P.add(tubo(c, np.linspace(.055, .018, 16), 7), ["#42364e", "#33293f", "#544560"], "casca")
        for j in range(2, 15, 2): d = uni(np.array([r.normal(), r.normal(), .6])); P.add(tubo(np.array([c[j], c[j] + d * .13]), [.020, .003], 5), ["#7c6a90"], "osso")
@peca("runa_chao", "runa_chao", "Círculo de magia negra", "sinistro", medida=(2.6, 2.6), chato=True, semente=3)
def _(P):
    P.add(extr(disco(1.28, 60, .05, 2), 0, .012, .004), "#1e1729", "terra")
    def risco(p, w=.022): P.add(tubo(np.asarray(p, float), w, 5).func(lambda v: v * [1, 1, .35] + [0, 0, .022]), ROXO[0], "luz", brilho=.95)
    volta = lambda R: [(math.cos(t) * R, math.sin(t) * R, 0) for t in np.linspace(0, TAU, 72)]; risco(volta(1.18), .028); risco(volta(.94)); risco(volta(.36))
    for k in range(7): (a, b), (c, d) = rosa(k, 7), rosa(k + 3, 7); risco([(a * .94, b * .94, 0), (c * .94, d * .94, 0)], .018)
    letras = [[(-.05, -.08), (0, .08), (.05, -.08)], [(-.05, .08), (.05, .02), (-.05, -.03), (.05, -.08)], [(0, -.08), (0, .08), (.06, .02)], [(-.05, 0), (0, .08), (.05, 0), (0, -.08), (-.05, 0)]]
    for k in range(14): m = P.marca(); risco([(x, y, 0) for x, y in letras[k % 4]], .014); P.move(Rz(k / 14 * TAU) @ T(0, 1.06, 0), m)
@peca("menir_negro", "menir_negro", "Menir das sombras", "sinistro", medida=(1.3, 1.3), semente=6)
def _(P):
    P.add(pedra(.60, .55, .16, 3, 12, .12, 4), TREVA, "pedra"); m = P.marca(); P.add(caixa(.52, .34, 1.7, .05, 4, .03, 2, .62), TREVA, "pedra")
    fresta(P, [(-.10, -.19, .5), (.10, -.18, .75), (-.10, -.17, 1.0), (.10, -.16, 1.25)], .025, ROXO[0]); P.add(caixa(.20, .08, .02, .005), ROXO[0], "luz", T(0, 0, 1.70), brilho=1.); P.move(Rx(.16) @ Ry(.10), m)
    for k in range(5): x, y = rosa(k, 5, .5); P.add(pedra(.12, .10, .13, k, 9, .1, 3).t(T(x * .52, y * .50, .04)), TREVA, "pedra")
def agulha(P, x, y, z, R, H, tons, acab="ardosia", torce=.12):
    """Telhado de chapéu de bruxa: cone alto que entorta na ponta."""
    m = P.marca(); cone_telhas(P, R, 0, H, .26, .32, "escama", tons, acab); s = lambda v: np.clip(v[:, 2] / H, 0, 1) ** 2.2 * torce * R; P.deforma(lambda v: np.stack([v[:, 0] + 2 * s(v), v[:, 1] + .5 * s(v), v[:, 2]], -1), m); P.add(revol([(.09, 0), (.05, .22), (.001, .50)], 8), ["#8a7a9c"], "ferro", T(torce * R * 2, torce * .5 * R, H - .06)); P.move(T(x, y, z), m)
@peca("casa_treva", "casa_treva", "Casa sombria", "construcoes", medida=(5.5, 5.2), semente=21)
def _(P):
    L, W, h, z1 = 4.2, 3.0, 1.35, 2.75; cobre = C.tl(ARD, "escama", "ardosia", .34, .38, jit=.08, falta=.02); C.corpo(P, L, W, h, "tabua", porta=-.5, folha=None); C.telhado(P, L, W, h, z1, cobre=cobre, tons=ARD, cor=TREVA, acab="madeira_velha", aba=.36, oit=TREVA, cacab="ardosia", cume="quina")
    m = P.marca(); C.telhado(P, 2.3, 1.7, h, 2.35, eixo="y", cobre=cobre, tons=ARD, cor=TREVA, acab="madeira_velha", aba=.26, oit=TREVA, pontas=(-1,), cacab="ardosia", cume="quina"); P.add(cubo(-.82, .82, -1.12, 1.1, 0, h), TREVA, "madeira_velha"); P.add(caixa(.36, .05, .5, .01), ROXO[0], "luz", T(0, -1.14, .55), brilho=.85); P.move(T(1.05, -1.25, 0), m)
    P.add(cil(.80, 1.9, 20), TREVA, "pedra", T(-1.65, .95, 0)); agulha(P, -1.65, .95, 1.86, 1.0, 1.35, ARD); [P.add(caixa(.22, .06, .42, .01), ROXO[0], "luz", T(-1.65, .95, 0) @ Rz(k * TAU / 4 + .4) @ T(0, -.80, 1.2), brilho=.85) for k in range(4)]
    janelas(P, L, W, .60, ROXO[1]); [chifre(P, (s * 2.42, 0, z1), (s * 2.75, 0, z1 + .10), (s * 2.72, 0, z1 + .55), .09, ["#6d5f80"], "ferro") for s in (-1, 1)]; cede(P, .12, .08)
@peca("cabana_treva", "cabana_treva", "Choupana da bruxa", "construcoes", medida=(4.2, 4.2), semente=23)
def _(P):
    P.add(cil(1.35, 1.05, 26, irr=.05, s=2), TREVA, "madeira_velha"); m = P.marca(); cone_telhas(P, 1.98, 1.0, 2.9, .36, .42, "chata", ["#4a3f3f", "#5b4c4a", "#3b3236", "#6a5a52"], "madeira_velha", falta=.04, jit=.12); s = lambda v: np.clip((v[:, 2] - 1) / 1.9, 0, 1) ** 2; P.deforma(lambda v: np.stack([v[:, 0] + .55 * s(v), v[:, 1] + .18 * s(v), v[:, 2]], -1), m)
    chamine(P, -.85, .55, 1.3, 2.65, .5, .5, tons=TREVA); luneta(P, -.85, .55, 2.70, .15, ROXO[0])
    for x, y, h, R in ((-.75, -1.0, 1.75, .22), (-.45, -1.18, 1.62, .14), (1.25, .55, 1.66, .20)): cogumelo(P, x, y, .10, R, ["#8a4fc0"], z=h - .1); solta(P, x, y, h + R * .5, ROXO[1], .045)
    P.add(caixa(.95, .75, .06, .02), ["#4a3f3f"], "madeira_velha", T(.1, -1.62, 1.0) @ Rx(.35)); P.add(caixa(.5, .06, .8, .02), ["#2a2230"], "madeira", T(.1, -1.36, 0)); lanterna(P, .72, -1.72, .55, .14, ROXO[1])
@peca("torre_treva", "torre_treva", "Torre do necromante", "construcoes", medida=(4.4, 4.4), semente=26)
def _(P):
    R, h = 1.18, 3.2; roda_pedra(P, R, h, TREVA, n=16, fiadas=9); P.add(cil(R * 1.24, .22, 30), TREVA[1], "pedra", T(0, 0, h - .05)); anel_pedra(P, R * 1.17, h + .16, 12, .24, .26, TREVA, vao=.6); P.add(cil(.62, .55, 20), TREVA, "pedra", T(0, 0, h + .1)); P.add(bola(.36).t(T(0, 0, h + .92)), ROXO[1], "luz", brilho=1.)
    for k in range(5): x, y = rosa(k, 5, TAU / 4); chifre(P, (x * .62, y * .62, h + .1), (x * 1.02, y * 1.02, h + .7), (x * .26, y * .26, h + 1.30), .15, ["#5d5072", "#4c4160"], "osso")
    for k in range(5): x, y = rosa(k, 5, TAU / 4 + TAU / 10); P.add(cil(.40, h * .72, 14), TREVA[1], "pedra", T(x * 1.45, y * 1.45, 0)); agulha(P, x * 1.45, y * 1.45, h * .71, .54, 1.0, ARD, torce=.05)

# ================================================================ ossos
for i, (R, H) in enumerate([(1.2, 2.0), (1.0, 1.7)]):
    @peca("arvore_osso_%d" % (i + 1), "arvore_osso", "Árvore de ossos", "natureza", medida=(R * 2, R * 2), semente=81 + i * 6)
    def _(P, R=R, H=H):
        for q in seca(P, R, H, OSSO, n=5, esp=.15, nivel=2, torto=.10, acab="osso", abre=.72): [P.add(bola(.055, sub=2).t(T(q[0] + s * .035, q[1] + s * .02, q[2])), OSSO, "osso") for s in (-1, 1)]
@peca("costela", "costela", "Costelas de gigante", "natureza", medida=(2.9, 3.8), semente=7)
def _(P):
    for k in range(9): x, y = .05 * math.sin(k * .8), -1.7 + k * .42; P.add(bloco(.40, .34, .30, k, .12, .4).t(T(x, y, .02)), OSSO, "osso", var=.10); P.add(revol([(.10, 0), (.05, .26), (.001, .34)], 7), OSSO, "osso", T(x, y, .28))
    for k in range(6):
        for s in (-1, 1):
            if (k, s) == (2, 1): continue
            y = -1.25 + k * .50; R = 1.36 * math.sin(.75 + k * .36); q = 1 if (k, s) != (4, -1) else .55; c = np.array([(s * (.14 + R * math.sin(t)), y - .12 * t, .16 + .65 * R * (1 - math.cos(t))) for t in np.linspace(0, 2.35 * q, 18)]); P.add(tubo(c, np.linspace(.115, .05, 18), 9), OSSO, "osso")
@peca("ossada", "ossada", "Ossada", "natureza", medida=(1.4, 1.4), semente=5)
def _(P):
    r = P.r; [osso(P, (r.uniform(-.5, .5), r.uniform(-.5, .5), .05 + k * .012), (r.uniform(-.55, .55), r.uniform(-.55, .55), .06 + k * .012), .040, OSSO) for k in range(11)]
    for x, y, a, s in ((-.22, .18, .5, .19), (.28, -.12, -.8, .16), (-.05, -.36, 2.2, .14)): m = P.marca(); cranio(P, s, OSSO); P.move(T(x, y, .18) @ Rz(a) @ Rx(-.2), m)
@peca("cranio_gigante", "cranio_gigante", "Crânio de gigante", "natureza", medida=(3.6, 3.1), semente=2)
def _(P):
    cranio(P, 1.35, OSSO[:3]); [chifre(P, (s * 1.0, .75, .85), (s * 1.95, 1.0, .95), (s * 1.75, -.35, 1.05), .27, ["#7d6a50", "#6b5a44"]) for s in (-1, 1)]
    for s in (-1, 1): [P.add(revol([(.10, -.05), (.09, .12), (.03, .17), (.001, .18)], 8), OSSO[1::2], "osso", T(s * (.10 + k * .17), -1.92 + .035 * k * k, .52) @ Rx(1.2), var=.12) for k in range(4)]; P.add(bola(.30, .26, .10, 2, .2).t(T(s * .52, .22, 1.12)), OSSO[3], "osso")      # dentes e sobrancelha
    for c in ([(-.62, 1.30, .98), (-.30, .98, 1.18), (-.38, .70, 1.24), (-.05, .42, 1.25)], [(-.38, .70, 1.24), (-.66, .52, 1.12)], [(.70, 1.0, 1.0), (.42, .92, 1.17), (.36, .60, 1.23)]): P.add(tubo(np.array(c), .028, 6), "#4a3a2a", "liso")
    [P.add(pedra(.34, .26, .16, k, 10, .12, 3).t(T(x, y, 0)), ["#b8a88a", "#a4957a"], "terra") for k, (x, y) in enumerate(((-1.15, -.2), (1.1, -.6), (.75, 1.55), (-.7, 1.6), (.1, 1.85)))]; P.move(E(1, 1, .85))
def lona(P, L, W, z0, z1, n=6):
    """Couro esticado sobre arcos de osso."""
    arco = lambda y: np.sqrt(np.clip(1 - np.abs(y) ** 1.7, 0, 1)); r = P.r
    for k in range(n - 1): a, b = -L / 2 + k * L / (n - 1), -L / 2 + (k + 1) * L / (n - 1); P.add(grade(a, b + .02, -W / 2, W / 2, 10, 44, lambda X, Y: z0 + (z1 - z0) * arco(Y / (W / 2)) - .10 * np.abs(np.sin((X / L + .5) * math.pi * (n - 1)))), COURO[int(r.integers(4))], "tecido", var=.12)
    for k in range(n): x = -L / 2 + k * L / (n - 1); P.add(tubo(np.array([(x, y * W / 2 * 1.05, z0 + (z1 - z0 + .05) * arco(y) - (.35 if abs(y) == 1 else 0)) for y in np.linspace(-1, 1, 30)]), .075, 8), OSSO, "osso")
@peca("casa_osso", "casa_osso", "Salão de ossos", "construcoes", medida=(5.5, 4.7), semente=31)
def _(P):
    L, W = 4.5, 3.6; P.add(cubo(-L / 2, L / 2, -W / 2 + .08, W / 2 - .08, 0, .80), COURO[3], "tecido"); lona(P, L, W, .75, 2.2, 7); P.add(tubo(linha((-L / 2 - .3, 0, 2.26), (0, 0, 2.30), (L / 2 + .3, 0, 2.26), n=8), .10, 10), OSSO, "osso"); [P.add(bloco(.24, .36, .16, k, .1, .4).t(T(-2.1 + k * .465, 0, 2.30)), OSSO, "osso") for k in range(10)]
    m = P.marca(); cranio(P, .42, OSSO); P.move(T(0, -W / 2 - .12, 1.10) @ Rx(.9), m); [chifre(P, (s * .5, -W / 2, 0), (s * .85, -W / 2 - .35, .7), (s * .25, -W / 2 - .30, 1.45), .13, OSSO) for s in (-1, 1)]; P.add(caixa(.72, .06, .95, .02), SANGUE, "tecido", T(0, -W / 2 - .02, 0))
    [chifre(P, (s * (L / 2 + .1), 0, 2.2), (s * (L / 2 + .55), 0, 2.3), (s * (L / 2 + .45), .1, 2.8), .11, OSSO) for s in (-1, 1)]
@peca("cabana_osso", "cabana_osso", "Tenda de couro", "construcoes", medida=(4.1, 4.1), semente=33)
def _(P):
    P.add(cil(1.62, .8, 30), COURO[3], "tecido"); n = 12
    for k in range(n):
        a, b = k / n * TAU, (k + 1) / n * TAU
        def gomo(v, a=a, b=b): t, R = a + (b - a) * v[:, 1], .28 + 1.55 * v[:, 0]; return np.stack([np.cos(t) * R, np.sin(t) * R, 2.05 - 1.30 * v[:, 0] ** 1.35 - .09 * np.sin(v[:, 1] * math.pi)], -1)
        P.add(grade(0, 1, 0, 1, 10, 8, lambda X, Y: X * 0).func(gomo), COURO[k % 4], "tecido", var=.12); x, y = rosa(k, n); P.add(tubo(linha((x * .22, y * .22, 2.25), (x * 1.0, y * 1.0, 1.56), (x * 1.95, y * 1.95, .55), n=7), .055, 8), OSSO, "osso")
    luneta(P, 0, 0, 1.98, .26, "#ff7a3a", .8); P.add(caixa(.75, .5, .06, .02), SANGUE, "tecido", T(0, -1.75, .95) @ Rx(.3)); m = P.marca(); cranio(P, .28, OSSO); P.move(T(0, -1.75, 1.16), m); [osso(P, (s * .5, -1.75, 0), (s * .5, -1.85, 1.05), .06, OSSO) for s in (-1, 1)]
@peca("torre_osso", "torre_osso", "Torre dos ossos", "construcoes", medida=(4.2, 4.2), semente=35)
def _(P):
    R, h = 1.25, 2.9; roda_pedra(P, R, h, ["#a8977a", "#b8a78a", "#94846a"], n=13, fiadas=7); P.add(cil(R * 1.1, .10, 28), "#94846a", "pedra", T(0, 0, h - .05)); P.add(extr(disco(.72, 30, .2, 3), 0, .02, .005).t(T(0, 0, h + .05)), SANGUE, "tecido"); m = P.marca(); braseiro(P, .42, "#4a3a34"); P.move(T(0, 0, h + .06), m)
    for k in range(9): x, y = rosa(k, 9, .17); chifre(P, (x * 1.18, y * 1.18, h - .7), (x * 1.95, y * 1.95, h + .1), (x * 1.30, y * 1.30, h + 1.15), .16, OSSO)
    for k in range(9): a = k / 9 * TAU + .17 + TAU / 18; m = P.marca(); cranio(P, .20, OSSO); P.move(T(math.cos(a) * 1.10, math.sin(a) * 1.10, h + .16) @ Rz(a + TAU / 4), m)

# ================================================================ podre
def raizes(P, R, n=9, z=.75):
    r = P.r
    for k in range(n): a = k / n * TAU + r.uniform(-.2, .2); L = R * r.uniform(.5, .85); c = linha((0, 0, z), (math.cos(a) * L * .45, math.sin(a) * L * .45, z * .82), (math.cos(a) * L, math.sin(a) * L, -.05), n=7); P.add(tubo(c, np.linspace(.13, .045, len(c)), 8), LODO, "casca")
for i, (R, H) in enumerate([(1.5, 2.1), (1.2, 1.8)]):
    @peca("arvore_podre_%d" % (i + 1), "arvore_podre", "Árvore podre", "natureza", medida=(R * 2, R * 2), semente=91 + i * 4)
    def _(P, R=R, H=H):
        r = P.r; raizes(P, R); pt = seca(P, R * .92, H, LODO, n=6, esp=.15, nivel=2, torto=.26)
        for q in pt[::2]: tufo(P, (q[0], q[1], q[2] - .06), r.uniform(.20, .34), ["#77793c", "#8f8436", "#5f6630"][int(r.integers(3))], folha=(.17, .09), dens=95, falha=.3)
        for q in pt[::3]: P.add(tubo(linha((q[0], q[1], q[2]), (q[0] * 1.10, q[1] * 1.10, q[2] * .55), (q[0] * 1.14, q[1] * 1.14, q[2] * .15), n=5), .022, 5), PALHAP, "folha")
@peca("arvore_morta", "arvore_morta", "Árvore afogada", "natureza", medida=(2.3, 2.3), semente=97)
def _(P): raizes(P, 1.1, 7, .5); seca(P, 1.15, 1.9, ["#8a8468", "#77725a", "#9c967a"], n=5, esp=.13, nivel=2, torto=.22, acab="madeira_velha")
@peca("bolha_podre", "bolha_podre", "Bolhas de lodo", "natureza", medida=(1.2, 1.2), semente=3)
def _(P):
    P.add(extr(disco(.58, 40, .28, 3), 0, .03, .01), "#5a5a24", "agua")
    for x, y, R in ((-.12, .08, .27), (.24, -.12, .19), (.10, .30, .13), (-.30, -.22, .15), (.02, -.34, .10), (-.38, .20, .08), (.38, .16, .09)): P.add(bola(R, R, R * .75, 1, .04).t(T(x, y, .03)), BILE, "vidro", brilho=.30); P.add(bola(R * .28, sub=2).t(T(x - R * .3, y + R * .3, .03 + R * .60)), "#f4f8c0", "luz", brilho=.8)
@peca("passarela", "passarela", "Passarela sobre estacas", "construcoes", semente=48, quadro=(1.5, 3.0))
def _(P):
    [galho(P, (x, y, -.02), (x * 1.04, y, .62), .085, .075, LODO, "madeira_velha", .03) for x in (-.58, .58) for y in (-1.2, 0, 1.2)]; [viga(P, (x, -1.5, .32), (x, 1.5, .32), .10, .09, LODO, "madeira_velha") for x in (-.42, .42)]
    tabuas(P, -.62, .62, -1.5, 1.5, .40, .24, .07, TABUA, "madeira_velha", onda=.03, falta=.10, ponta=.12, giro=.05); P.add(tubo(linha((-.60, -1.2, .60), (-.62, -.6, .48), (-.60, 0, .60), (-.62, .6, .47), (-.60, 1.2, .60), n=5), .022, 5), "#8f8560", "tecido")
palhap = lambda P, o, u, v, pol: palha(P, o, u, v, pol, PALHAP)
@peca("casa_podre", "casa_podre", "Palafita", "construcoes", medida=(5.5, 5.2), semente=41)
def _(P):
    [galho(P, (x, y, -.02), (x * .98, y * .98, .6), .11, .09, LODO, "madeira_velha", .04) for x in (-2.3, 0, 2.3) for y in (-2.1, 0, 2.1)]; tabuas(P, -2.5, 2.5, -2.35, 2.3, .50, .30, .09, TABUA, "madeira_velha", eixo="y", onda=.03, falta=.05, ponta=.20, giro=.025); m = P.marca(); L, W, h, z1 = 3.6, 2.7, 1.0, 1.95
    C.corpo(P, L, W, h, "tabua", porta=.3, folha=None); C.telhado(P, L, W, h, z1, cobre=palhap, cor=LODO, acab="madeira_velha", aba=.34, oit=LODO, cumeeira_=False); viga(P, (-2.2, 0, z1 + .10), (2.2, 0, z1 + .10), .16, .12, LODO, "madeira_velha", onda=.05); janelas(P, L, W, .42, BILE[0], 2, .28); r = P.r
    for k in range(9): x, s, y = r.uniform(-1.9, 1.9), r.choice([-1, 1]), r.uniform(.2, 1.5); tufo(P, (x, s * y, z1 - y * .62 + .08), r.uniform(.16, .30), "#7d8f36", folha=(.11, .07), dens=120, achata=.45)
    P.move(T(-.15, .35, .55), m); cede(P, .20, .10, m)
    for x, y in ((2.2, -2.1), (-2.3, -2.0)): galho(P, (x, y, .4), (x, y, 1.45), .06, .05, LODO, "madeira_velha"); lanterna(P, x, y, 1.45, .16, BILE[0])
@peca("cabana_podre", "cabana_podre", "Choça de junco", "construcoes", medida=(4.2, 4.2), semente=43)
def _(P):
    r = P.r; [galho(P, (x * 1.7, y * 1.7, 0), (x * 1.6, y * 1.6, .6), .11, .10, LODO, "madeira_velha", .03) for x, y in (rosa(k, 8) for k in range(8))]; P.add(cil(1.95, .10, 28, irr=.06, s=3), LODO, "madeira_velha", T(0, 0, .5)); P.add(cil(1.35, .8, 26), LODO[3], "palha", T(0, 0, .6)); n = 420; po, di, no = [], [], []
    for i in range(n): a = r.uniform(0, TAU); t = (i / n) ** .8; q = 1.42 * (1 - t) + .05; c, s = math.cos(a), math.sin(a); po.append((c * q, s * q, 1.42 + 1.05 * t)); di.append(uni(np.array([c, s, -.62 + r.normal(0, .08)]))); no.append(uni(np.array([c * .55, s * .55, 1.])))
    P.add(revol([(1.75, 1.18), (.9, 1.90), (.001, 2.45)], 24), "#5b5630", "palha"); poe_folhas(P, np.array(po), np.array(di), np.array(no), r.uniform(.55, .85, n), r.uniform(.10, .16, n), np.array([hexa(PALHAP[k]) for k in r.integers(0, 4, n)]), "fina", .4, acab="palha")
    P.add(revol([(.24, 0), (.13, .22), (.001, .34)], 12), LODO, "madeira_velha", T(0, 0, 2.42)); P.add(caixa(.62, .5, .85, .03), "#2f2c1c", "madeira_velha", T(0, -1.22, .6)); lanterna(P, .65, -1.72, .95, .15, BILE[0]); tabuas(P, -.4, .4, -2.6, -1.7, .48, .22, .07, TABUA, "madeira_velha", falta=.1)
@peca("torre_podre", "torre_podre", "Mirante do brejo", "construcoes", medida=(4.0, 4.0), semente=45)
def _(P):
    h = 2.5; V = lambda a, b: viga(P, a, b, .09, .09, LODO, "madeira_velha")
    for a in (-1, 1):
        for b in (-1, 1): galho(P, (a * 1.45, b * 1.45, 0), (a * .95, b * .95, h), .15, .12, LODO, "madeira_velha", .03); P.add(cil(.07, .95, 8), LODO, "madeira_velha", T(a * .92, b * .92, h))
        for q, w in ((.3, 1.35), (.65, 1.12)): V((-w, a * w, h * q), (w, a * w, h * (q + .2))); V((a * w, -w, h * q), (a * w, w, h * (q + .2)))
        V((-1.4, a * 1.38, h + .5), (1.4, a * 1.38, h + .5)); V((a * 1.38, -1.4, h + .5), (a * 1.38, 1.4, h + .5))
    tabuas(P, -1.45, 1.45, -1.45, 1.45, h, .26, .08, TABUA, "madeira_velha", falta=.05, ponta=.14, giro=.03); m = P.marca(); telhado_quatro_aguas(P, 2.35, 2.35, h + .85, h + 1.85, cobre=palhap); P.move(Rz(.10) @ T(.05, .05, 0), m); lanterna(P, 1.12, -1.12, h + .12, .20, BILE[0]); tufo(P, (.4, .3, h + 1.6), .28, "#7d8f36", folha=(.11, .07), dens=120, achata=.4)

# ================================================================ fungos
def chapeu(P, x, y, h, R, tons, inc=(0, 0), pintas=9, alto=.42, talo=True):
    """Cogumelo gigante: talo, borda acesa e chapéu com pintas."""
    if talo: P.add(revol([(R * .34, 0), (R * .22, .12 * h), (R * .17, h * .7), (R * .26, h)], 16, .10, P.semente), TALO, "liso", T(x, y, 0))
    m = P.marca(); r = P.r; on = r.uniform(0, 9)
    def borda(v): t = np.arctan2(v[:, 1], v[:, 0]); return np.concatenate([v[:, :2] * (1 + .05 * np.sin(t * 5 + on) + .025 * np.sin(t * 11 + on * 2))[:, None], v[:, 2:]], 1)
    def tom(v): d = np.hypot(v[:, 0], v[:, 1]) / R; t = np.arctan2(v[:, 1], v[:, 0]); return np.where(d > .90, .60, .74 + .62 * np.clip(1 - d, 0, 1) ** .8) * (1 + .13 * np.sin(t * 17 + on + 3 * d) * np.clip(d * 1.6 - .3, 0, 1) + .07 * np.sin(t * 41 + on) * d)
    A = R * alto; pf = [(R, 0), (R * .95, A * .34), (R * .80, A * .62), (R * .55, A * .86), (R * .26, A * .98), (.001, A)]; P.add(revol([(R * .22, -R * .10), (R * .97, -R * .05), *pf], 96).func(borda), tons, "liso", tinta=tom); P.add(tubo(borda(np.array([(math.cos(t) * R * .985, math.sin(t) * R * .985, -R * .02) for t in np.linspace(0, TAU, 60)])), R * .028, 6), LUME, "luz", brilho=.85)
    for i in range(pintas):
        a = i * 2.39996 + on; d = R * math.sqrt((i + .4) / pintas) * .84; s = R * r.uniform(.060, .125) * (1.1 - .4 * d / R); v = i % 3 == 0; z = np.interp(d, [q[0] for q in pf[::-1]], [q[1] for q in pf[::-1]]); P.add(bola(s, s, s * .45, i, .1, 2).t(T(math.cos(a) * d, math.sin(a) * d, z)), LUME if v else ["#e9e2c8", "#d8d2b8"], "luz" if v else "liso", brilho=.8 * v)
    P.move(T(x, y, h) @ Rx(inc[0]) @ Ry(inc[1]), m)
for i, (R, H) in enumerate([(1.35, 2.5), (1.15, 2.1), (1.0, 1.8)]):
    @peca("fungo_gigante_%d" % (i + 1), "fungo_gigante", "Fungo gigante", "natureza", medida=(R * 2.5, R * 2.5), semente=101 + i * 5)
    def _(P, R=R, H=H, i=i):
        chapeu(P, 0, .05, H, R, CHAPEU[i], (.06, -.08), 11 + i * 2, .48); chapeu(P, R * .86, -R * .72, H * .48, R * .42, CHAPEU[(i + 1) % 3], (.12, .16), 6); chapeu(P, -R * .92, -R * .55, H * .34, R * .32, CHAPEU[i], (.1, -.15), 5); [cogumelo(P, math.cos(a) * R * .95, math.sin(a) * R * .95, .22, .12, TALO) for a in (1.0, 1.5, 2.6)]
@peca("fungo_coral", "fungo_coral", "Fungo coral", "natureza", medida=(1.8, 1.8), semente=6)
def _(P): [solta(P, *q, ["#ffc4b0", "#ffe0d0"], .055, .75) for q in seca(P, .9, 1.25, ["#b65774", "#c96a80", "#9c4568"], n=9, esp=.13, nivel=2, torto=.16, acab="liso", abre=.7)]
@peca("fungo_moita", "fungo_moita", "Moita de fungos", "natureza", medida=(1.3, 1.3), semente=8)
def _(P):
    r = P.r
    for k in range(13): a = k * 2.39996; d = .56 * math.sqrt(k / 13); chapeu(P, math.cos(a) * d, math.sin(a) * d, r.uniform(.20, .55) * (1.3 - d), r.uniform(.12, .22) * (1.25 - d), CHAPEU[[0, 0, 1, 2][k % 4]], (r.normal(0, .15), r.normal(0, .15)), 3, .55)
def porta_fungo(P, y, n=3):
    P.add(cil(.40, .10, 18), "#5d4a3c", "madeira", T(0, y, .48) @ Rx(math.pi / 2)); P.add(caixa(.80, .10, .48, .01), "#5d4a3c", "madeira", T(0, y - .05, 0)); P.add(cil(.10, .12, 14), LUME[0], "luz", T(0, y - .01, .55) @ Rx(math.pi / 2), brilho=.9); [P.add(bloco(.44, .32, .07, k, .15, .3).t(T(.05 * k, y - .45 - k * .34, 0)), TALO, "pedra") for k in range(n)]
@peca("casa_fungo", "casa_fungo", "Casa de chapéu", "construcoes", medida=(5.5, 5.2), semente=51)
def _(P):
    P.add(revol([(1.75, 0), (1.5, .4), (1.45, 1.2), (1.6, 1.5)], 30, .05, 4), TALO, "liso", T(-.35, .3, 0)); chapeu(P, -.35, .3, 1.45, 2.15, CHAPEU[2], pintas=17, alto=.50, talo=False); P.add(revol([(.95, 0), (.82, .3), (.80, 1.0)], 22, .05, 2), TALO, "liso", T(1.65, -.95, 0)); chapeu(P, 1.65, -.95, .95, 1.22, CHAPEU[0], pintas=9, alto=.52, talo=False); chapeu(P, -1.75, -1.35, .75, .72, CHAPEU[1], pintas=6, alto=.5)
    m = P.marca(); chamine(P, 0, 0, 0, .75, .46, .46, tons=["#7d8a84", "#6b7872", "#8f9c94"]); luneta(P, 0, 0, .80, .14, LUME[1]); P.move(T(.45, 1.05, 2.05), m); m = P.marca(); P.add(cil(.34, .16, 20), "#6b5a48", "madeira"); P.add(cil(.26, .18, 20), "#ffe0a0", "luz", brilho=.85); P.move(T(-.95, -.55, 2.10) @ Rx(.45) @ Ry(-.20), m); porta_fungo(P, -1.32)
@peca("cabana_fungo", "cabana_fungo", "Toca de cogumelo", "construcoes", medida=(4.1, 4.1), semente=53)
def _(P):
    P.add(revol([(1.4, 0), (1.15, .4), (1.12, 1.0), (1.3, 1.25)], 28, .05, 4), TALO, "liso"); chapeu(P, 0, .1, 1.2, 1.72, CHAPEU[1], pintas=14, alto=.56, talo=False); chapeu(P, 1.45, -1.25, .55, .50, CHAPEU[0], pintas=5, alto=.5); chapeu(P, -1.6, -.95, .42, .38, CHAPEU[2], pintas=4, alto=.5); m = P.marca(); P.add(cil(.13, .7, 12), "#7d6a58", "ferro"); P.add(revol([(.24, 0), (.001, .18)], 12), "#8f7a64", "ferro", T(0, 0, .72)); P.move(T(.55, .75, 1.75) @ Ry(.12), m); porta_fungo(P, -1.10, 2)
@peca("torre_fungo", "torre_fungo", "Torre de fungos", "construcoes", medida=(4.3, 4.3), semente=55)
def _(P):
    P.add(revol([(1.15, 0), (.85, .5), (.72, 3.3)], 24, .06, 3), TALO, "liso")
    for k in range(9): a = k * 2.1; chapeu(P, math.cos(a) * 1.12, math.sin(a) * 1.12, .5 + k * .27, .74 - k * .03, CHAPEU[k % 2], pintas=4, alto=.36, talo=False)
    chapeu(P, 0, 0, 3.15, 1.50, CHAPEU[2], pintas=13, alto=.42, talo=False); chapeu(P, .05, .05, 3.75, .80, CHAPEU[0], pintas=7, alto=.62, talo=False); solta(P, .05, .05, 4.30, LUME[1], .13)

# ================================================================ abismo
def lasca(P, x, y, z, rx, ry, h, a, s):
    """Pedaço de chão que perdeu o chão: topo plano, barriga em ponta."""
    m = P.marca(); r = np.random.default_rng(s); n = 7; pol = [(math.cos(t) * rx * q, math.sin(t) * ry * q) for t, q in ((i / n * TAU + r.uniform(-.25, .25), r.uniform(.78, 1.05)) for i in range(n))]; P.add(extr(pol, 0, h * .32, .05), LOUSA, "pedra", var=.12); P.add(extr([(u * .86, v * .86) for u, v in pol], h * .30, h * .36, .02), ["#a9b6cc", "#9aa8c0"], "pedra")
    for i in range(4): q, w = r.uniform(-.4, .4, 2); P.add(pedra(rx * .42, ry * .42, h * .5, s + i, 9, .1, 3).t(T(q * rx, w * ry, -h * .42)), LOUSA, "pedra")
    P.move(T(x, y, z) @ Rz(a) @ Rx(r.normal(0, .10)) @ Ry(r.normal(0, .10)), m)
@peca("lasca_abismo_1", "lasca_abismo", "Lascas suspensas", "natureza", medida=(2.6, 2.6), semente=4)
def _(P):
    for i, a in enumerate(((-.25, .30, 1.1, .82, .66, .7, .3), (.72, -.35, .75, .52, .40, .5, 1.1), (-.68, -.70, .5, .40, .32, .4, 2.0), (.62, .78, .32, .32, .26, .3, .6), (.02, -.92, .22, .22, .18, .25, 2.6))): lasca(P, *a, 7 + i)
    [P.add(revol([(.07, 0), (.08, .22), (.001, .36)], 6).duro(), ASTRO, "vidro", T(x, y, 1.30) @ Rx(i * .2 - .2), brilho=.7) for i, (x, y) in enumerate(((-.35, .42), (-.12, .22), (-.48, .14)))]
@peca("lasca_abismo_2", "lasca_abismo", "Lascas suspensas", "natureza", medida=(1.9, 1.9), semente=9)
def _(P): [lasca(P, *a, 27 + i) for i, a in enumerate(((.12, .10, .8, .62, .50, .6, .8), (-.62, -.28, .45, .36, .28, .4, 1.9), (.50, -.62, .25, .30, .24, .3, .2)))]
@peca("ilha_solta", "ilha_solta", "Pedaço de chão solto", "natureza", medida=(3.6, 3.2), semente=13)
def _(P):
    lasca(P, 0, .1, .35, 1.55, 1.25, 1.3, .3, 60); [lasca(P, *a, 61 + i) for i, a in enumerate(((1.55, -.95, .2, .32, .26, .4, 1.), (-1.45, -1.0, .1, .26, .22, .3, 2.), (1.35, 1.15, .15, .22, .20, .3, .4)))]
    capim(P, 60, .7, .20, ["#7d8ca2", "#94a3b8"], .035, .7, H=.55); m = P.marca(); seca(P, .7, 1.0, ["#5b6376", "#6b7488"], n=5, esp=.08, nivel=2, torto=.25); P.move(T(-.35, .3, .80), m)
@peca("ponte_partida", "ponte_partida", "Ponte que termina no nada", "construcoes", semente=15, quadro=(2.4, 5.2))
def _(P):
    r = P.r; f = lambda y: .72 - .10 * math.cos((y + 2.6) / 5.2 * math.pi)
    for k in range(15):
        y = -2.45 + k * .29
        if k in (11, 13): continue
        w = 1.0 - (.16 * r.random() if k < 10 else .34 * r.random()); d = 0 if k < 10 else r.uniform(-.25, .25); m = P.marca(); P.add(caixa(w * 2, .25, .22, .03, 3, .02, k), LOUSA, "pedra", var=.14); P.move(T(d * .5, y, f(y) - .22 - (0 if k < 11 else (k - 10) * .05)) @ Rz(d * .6) @ Ry(d * .35), m)
    for s in (-1, 1):
        for k in range(4 if s < 0 else 3): y = -2.35 + k * 1.05; P.add(caixa(.24, .24, .62, .03), LOUSA[1], "pedra", T(s * .98, y, f(y))); P.add(revol([(.10, 0), (.001, .26)], 6).duro(), ASTRO, "vidro", T(s * .98, y, f(y) + .62), brilho=.6)
        P.add(tubo(linha(*[(s * .98, -2.35 + k * .525, f(0) + (.52 if k % 2 == 0 else .36)) for k in range(7 if s < 0 else 5)], n=4), .025, 6), LATAO, "ouro")
    [lasca(P, x, y, z, .20, .16, .24, k, 80 + k) for k, (x, y, z) in enumerate(((.45, 2.1, .34), (-.55, 2.35, .22), (.05, 2.45, .5)))]
@peca("cristal_vazio", "cristal_vazio", "Cristal do vazio", "natureza", medida=(1.3, 1.3), semente=11)
def _(P): lugares.cristal(P, .64, 1.15, 9, ["#5f8ae0", "#8fb4ff", "#4668b8"], .45)
def cupula(P, x, y, z, R, h, n=12):
    P.add(revol([(R, 0)] + [(R * math.cos(t), h * math.sin(t)) for t in np.linspace(.12, 1.45, 9)] + [(.001, h)], 36), NOITE, "pintura", T(x, y, z)); r = P.r
    for k in range(n): c, s = rosa(k, n); P.add(tubo(np.array([(x + c * R * 1.01 * math.cos(t), y + s * R * 1.01 * math.cos(t), z + h * 1.01 * math.sin(t)) for t in np.linspace(.02, 1.5, 14)]), .028, 6), LATAO, "ouro")
    P.add(revol([(R * 1.07, -.06), (R * 1.09, .04), (R * 1.0, .09)], 36, tampa=False), LATAO, "ouro", T(x, y, z))
    for k in range(int(26 * R)): t, a = math.asin(r.uniform(.15, .98)), r.uniform(0, TAU); solta(P, x + math.cos(a) * R * math.cos(t), y + math.sin(a) * R * math.cos(t), z + h * math.sin(t), ASTRO, r.uniform(.016, .034), .9)
def aro(P, x, y, z, R, inc, g, w=.045, astro=None):
    m = P.marca(); P.add(tubo(np.array([(math.cos(t) * R, math.sin(t) * R, 0) for t in np.linspace(0, TAU, 64)]), w, 8), LATAO, "ouro")
    if astro: a, s, cor = astro; P.add(bola(s).t(T(math.cos(a) * R, math.sin(a) * R, 0)), cor, "luz", brilho=.9)
    P.move(T(x, y, z) @ Rz(g) @ Rx(inc), m)
@peca("casa_abismo", "casa_abismo", "Casa dos astros", "construcoes", medida=(5.5, 5.0), semente=61)
def _(P):
    L, W, h = 4.5, 3.4, 1.35; C.corpo(P, L, W, h, "pedra", porta=.9, tijolo=LOUSA, folha=None); P.add(caixa(L + .42, W + .42, .16, .04), LOUSA[2], "pedra", T(0, 0, h)); lajes(P, -L / 2, L / 2, -W / 2, W / 2, h + .16, .62, .05, ["#5f6c8a", "#6c7a98", "#54617e"], "ardosia"); [fiada(P, -L / 2 - .1, L / 2 + .1, s * (W / 2 + .06), h + .16, .44, .20, .22, LOUSA) for s in (-1, 1)]; [fiada(P, -W / 2, W / 2, s * (L / 2 + .06), h + .16, .44, .20, .22, LOUSA, eixo="y") for s in (-1, 1)]
    P.add(cil(1.36, .35, 34), LOUSA, "pedra", T(-.75, .1, h + .15)); cupula(P, -.75, .1, h + .5, 1.28, 1.0); P.add(cil(.62, .9, 20), LOUSA, "pedra", T(1.45, .75, h + .1)); cupula(P, 1.45, .75, h + 1.0, .60, .55, 8)
    P.add(extr(disco(.52, 34), 0, .02, .005).t(T(1.45, -.85, h + .24)), NOITE[0], "agua"); aro(P, 1.45, -.85, h + .27, .54, 0, 0, .06); [solta(P, 1.45 + x, -.85 + y, h + .27, ASTRO, s) for x, y, s in ((-.2, .1, .035), (.1, .25, .025), (.22, -.12, .04), (-.05, -.28, .025), (0, 0, .03))]; janelas(P, L, W, .55, ASTRO[0])
@peca("cabana_abismo", "cabana_abismo", "Refúgio de lousa", "construcoes", medida=(4.1, 4.1), semente=63)
def _(P):
    roda_pedra(P, 1.55, 1.1, LOUSA); cone_telhas(P, 1.92, 1.05, 2.05, .40, .44, "chata", NOITE + ["#566a9c"], "ardosia", falta=.0, jit=.05); P.add(cil(.50, .20, 24), LATAO, "ouro", T(0, 0, 1.86)); P.add(bola(.44, .44, .30).t(T(0, 0, 2.05)), ASTRO[0], "vidro", brilho=.7)
    P.add(caixa(1.0, .7, 1.0, .04), LOUSA, "pedra", T(0, -1.62, 0)); P.add(caixa(1.2, .9, .10, .03), NOITE[1], "ardosia", T(0, -1.62, 1.0)); P.add(caixa(.5, .06, .75, .01), "#38435e", "madeira", T(0, -1.98, 0)); [P.add(revol([(.10, 0), (.12, .5), (.001, .8)], 6).duro(), ASTRO, "vidro", T(x * 1.80, y * 1.80, 0), brilho=.55) for x, y in (rosa(k, 5, .3) for k in range(5)) if y > -.5]
@peca("torre_abismo", "torre_abismo", "Observatório do vazio", "construcoes", medida=(4.4, 4.4), semente=65)
def _(P):
    h = 2.7; roda_pedra(P, 1.42, h, LOUSA, n=16, fiadas=8); P.add(cil(1.70, .16, 36), LOUSA[2], "pedra", T(0, 0, h)); anel_pedra(P, 1.60, h + .14, 14, .20, .20, LOUSA, vao=.7); cupula(P, 0, 0, h + .16, 1.15, .75, 10); P.add(bola(.24).t(T(0, 0, h + 1.15)), ASTRO[1], "luz", brilho=1.)
    aro(P, 0, 0, h + .75, 2.05, .30, .4, .065, (2.2, .17, ASTRO[0])); aro(P, 0, 0, h + .75, 1.80, -.42, 1.7, .055, (.9, .13, LATAO[2])); aro(P, 0, 0, h + .75, 1.55, .20, 2.8); [lasca(P, x * 1.72, y * 1.72, .15 + k * .22, .34, .28, .5, k, 40 + k) for k, (x, y) in enumerate(rosa(k, 4, TAU / 8) for k in range(4))]

# ================================================================ gente das terras sombrias: no lugar das tendas e bancas alegres
@peca("tenda_sombria", "tenda_sombria", "Tenda gasta", "construcoes", medida=(2.7, 2.7), semente=70)
def _(P):
    n = 8
    for k in range(n):
        a, b = k / n * TAU, (k + 1) / n * TAU
        def gomo(v, a=a, b=b): t, R = a + (b - a) * v[:, 1], .06 + 1.24 * v[:, 0]; R = R * (1 - .07 * np.sin(v[:, 1] * math.pi)); return np.stack([np.cos(t) * R, np.sin(t) * R, 1.75 - 1.55 * v[:, 0] ** .80 - .06 * np.sin(v[:, 1] * math.pi)], -1)
        P.add(grade(0, 1, 0, 1, 12, 8, lambda X, Y: X * 0).func(gomo), ["#6a5f57", "#584e49", "#776a5e", "#4d4442"][(k * 3) % 4], "tecido", var=.12); x, y = rosa(k, n); P.add(tubo([(x * .05, y * .05, 1.78), (x * .62, y * .62, .88), (x * 1.32, y * 1.32, .10)], .026, 6), MAD, "madeira")
    [P.add(tubo([(0, 0, 1.70), (x * .16, y * .16, 2.05)], .028, 6), MAD, "madeira") for x, y in (rosa(k, 3) for k in range(3))]; m = P.marca(); cranio(P, .11, OSSO); P.move(T(0, -1.05, .72) @ Rx(.6), m)
@peca("banca_sombria", "banca_sombria", "Banca velada", "rua", medida=(2.6, 2.0), semente=72)
def _(P):
    [P.add(cil(.05, 1.25, 8), MAD, "madeira", T(x, y, 0)) for x in (-1.15, 1.15) for y in (-.05, .85)]; P.add(cubo(-1.2, 1.2, -.75, -.15, 0, .55), MAD, "madeira_velha"); pano(P, -1.28, 1.28, -.20, .98, lambda X, Y: 1.28 - .10 * np.cos(X * 5.4) - .22 * (Y - .4) ** 2 - .10 * (np.abs(X) > 1.18), ["#4d4442"], None)
    for x in (-.8, 0, .85): vela(P, x + .18, -.32, .55, .20, .05, "#d8cfb0", True, "#ffb648"); P.add(bola(.10, .10, .13, 3, .1).t(T(x - .15, -.42, .66)), ["#5f3a66", "#3f5a4a", "#6b3630"], "vidro")
    m = P.marca(); cranio(P, .10, OSSO); P.move(T(.42, -.48, .60), m)

if __name__ == "__main__": roda("sombrios")
