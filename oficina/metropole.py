# Casas e prédios das cidades grandes de Cthulhu, Moderno e Cyberpunk (T-068): o que faltava para um bairro não ser feito só de garagem e casebre.
# Folha e modelos à parte (pecas/<cenario>_cidade.js e modelos/<cenario>_cidade.js), carregados só quando o mundo tem cidade grande. Como refazer: oficina/metropole.sh
# Frente sempre em -y. laje() e telhado_*() ganham janelas, portas e vitrines em fachadas.py; pele() troca a cor da parede de uma peça só.
import contextlib
from maquinas import *
import maquinas, fachadas, base

@contextlib.contextmanager
def pele(cen, **k):
    J = fachadas.JEITO[cen]; v = dict(J); J.update(k)
    try: yield
    finally: J.clear(); J.update(v)
def letreiro(P, x, y, z, w, h, fundo, letra, acab="pintura", luz=None):
    """Placa em pé na fachada, com riscos no lugar das letras."""
    P.add(cubo(x - w / 2, x + w / 2, y - .07, y, z, z + h), fundo, acab); n = max(3, int(w / .26)); r = P.r
    for i in range(n):
        a = x - w * .42 + w * .84 * (i + .5) / n; e = r.uniform(.25, .42) * w / n; P.add(cubo(a - e, a + e, y - .09, y - .06, z + h * .28, z + h * r.uniform(.6, .76)), letra, "luz" if luz else acab, **({"brilho": luz} if luz else {}))
def marquise(P, W, y, z, c1, c2, fundo=.8, n=11):
    A, B = hexa(c1), hexa(c2); pano(P, -W / 2, W / 2, y - fundo, y, lambda X, Y: (X, Y, z - .42 * (y - Y) / fundo - .08 * np.clip((y - fundo + .1 - Y) / .1, 0, 1)), None, lambda x, y_: np.where((np.floor((x / W + .5) * n).astype(int) % 2 == 0)[:, None], A, B), 120, 16)
def planta_vaso(P, x, y, z, R=.2, cor=("#5f8c40", "#6f9a4a")): P.add(revol([(R * .7, 0), (R, .22), (R * .8, .22), (.001, .18)], 16), ["#b5694c"], "pedra", T(x, y, z)); m = P.marca(); tufo(P, (0, 0, .3), R * 1.1, cor[0], (.10, .06), "oval", 260, .8); P.move(T(x, y, z), m)

# ================================================================ moderno
def moderno(peca):
    import receitas_moderno as M
    CONC, BR, MET, AR = M.CONC, M.BR, M.MET, M.AR; TIJ = ["#b0664a", "#a35a40", "#bd7355"]; MANTA = ["#8f8c84", "#85827a", "#99968e"]; ESCU = ["#66686a", "#5d5f61", "#707274"]
    PAR = ["#e6c98f", "#d99a7c", "#a9c3b0", "#d8d2c4", "#b7c4d6", "#e2b7a4", "#c9b48c"]
    def topo(P, z, W, H, k):
        """O que se junta em cima de um prédio comum."""
        r = P.r; casinha(P, W * .24, H * .24, z, 1.1, 1.0, .5, BR, None, acab="concreto"); M.caixa_dagua(P, -W * .26, H * .28, z, .42)
        if k % 2: M.caixa_dagua(P, -W * .26 + .95, H * .28, z, .42)
        for i in range(2 + k % 2): ar(P, -W * .30 + i * 1.05, -H * .05, z, .85, .65, .4, 1, AR, acab="concreto")
        if k % 3 == 0: varal(P, (-W * .3, -H * .32), (W * .25, -H * .34), z + .45, 7, ("#d8574a", "#d6cfc2", "#4f86b8", "#e0b13c", "#7fae6a"))
        elif k % 3 == 1: solar(P, W * .2, -H * .2, z, 1.7, .9, 3, 2, inc=.25); solar(P, W * .2, -H * .2 - 1.0 if H > 6 else -H * .2, z, 1.7, .9, 3, 2, inc=.25)
        else: parabolica(P, W * .28, -H * .26, z, .30, ("#d8d8d4", "#c9c9c4"), .8); poca(P, -W * .1, -H * .28, z, .38, "#8a8f8c")
    for i, (W, H, a, c, t1, t2, chao) in enumerate(((4.4, 5.4, 2.5, 0, "#c9483a", "#efe6d4", MANTA), (4.8, 5.6, 3.1, 1, "#3f8a68", "#efe6d4", ESCU), (4.0, 5.4, 2.5, 4, "#3d6ea5", "#e8e2d2", CONC), (5.4, 5.8, 2.9, 2, "#d8a63a", "#7a4a3a", TIJ))):
        @peca("sobrado_loja_%d" % (i + 1), "sobrado_loja", "Sobrado com loja", "construcoes", medida=(W + .1, H + .7))
        def _(P, i=i, W=W, H=H, a=a, c=c, t1=t1, t2=t2, chao=chao):
            with pele("moderno", reb=PAR[c], est="#f0ead9"): z = laje(P, W, H, a, chao, [PAR[c]], .2, .2, 1.4, acab="concreto", junta="#77746a")
            marquise(P, W - .3, -H / 2, 1.18, t1, t2, .7, 9 + 2 * i); letreiro(P, 0, -H / 2, 1.2, W * .62, .30, t1, t2); topo(P, z, W, H, i)
    for i, (L, W, c, tons) in enumerate(((5.2, 5.0, 0, M.TC), (4.4, 5.2, 4, M.TM), (6.0, 5.2, 5, M.TC))):
        @peca("casa_colonial_%d" % (i + 1), "casa_colonial", "Casa antiga", "construcoes", medida=(L, W))
        def _(P, i=i, L=L, W=W, c=c, tons=tons):
            with pele("moderno", reb=PAR[c], esq="#f6f1e4", por=["#3f6a52", "#7a3f2c", "#345a78"][i], folha=["#3f6a52", "#7a3f2c", "#345a78"][i]):
                if i == 1: telhado_quatro_aguas(P, L, W, 1.7, 2.75, W / 2, cobre=M.canal(tons)); M.espigao(P, L, W, min(L, W) / 2 - .02, 1.7, 2.75, 0, 0, tons)
                else: telhado_duas_aguas(P, L, W, 1.6, 2.75, cobre=M.canal(tons), oitao=[PAR[c]]); cumeeira(P, (-L / 2, 0, 2.79), (L / 2, 0, 2.79), .13, .36, tons, "telha_limpa")
            M.chamine_m(P, L * .28, .8, 2.75)
            if i == 2: telhado_duas_aguas(P, 1.6, 1.6, 1.75, 2.35, x=-1.2, y=-1.5, eixo="y", cobre=M.canal(tons), oitao=[PAR[c]], corpo=False)
    for i, (W, H, a) in enumerate(((3.3, 3.5, 1.35), (3.0, 3.3, 2.2), (3.6, 3.2, 1.35), (3.2, 3.6, 2.1))):
        @peca("casa_laje_%d" % (i + 1), "casa_laje", "Casa de laje", "construcoes", medida=(W, H))
        def _(P, i=i, W=W, H=H, a=a):
            cor = [TIJ[0], "#c9b48c", "#8fb0a8", TIJ[1]][i]
            with pele("moderno", reb=cor, ac="pedra" if i in (0, 3) else "concreto", est="#a09a8c"): z = laje(P, W, H, a, [CONC, MANTA, CONC, ESCU][i], [TIJ, ["#c9b48c"], ["#8fb0a8"], TIJ][i], .14, .10, 1.1, acab="concreto", junta="#77746a")
            M.caixa_dagua(P, -W * .25, H * .25, z, .40)
            if i % 2 == 0: chapa_ondulada(P, .0, W * .46, -H * .1, H * .46, z + .62, z + .50, [["#a9aeb0", "#8a5a42"][i // 2]]); [P.add(cil(.035, .6, 6), MET, "metal", T(x, y, z)) for x in (.1, W * .43) for y in (-H * .05, H * .42)]
            else: cx(P, W * .2, H * .18, z, 1.3, 1.3, .8, TIJ, "pedra"); chapa_ondulada(P, W * .2 - .8, W * .2 + .8, H * .18 - .8, H * .18 + .8, z + .86, z + .98, ["#b9684a"])
            varal(P, (-W * .4, -H * .34), (W * .36, -H * .38), z + .4, 5, ("#d8574a", "#d6cfc2", "#4f86b8", "#e0b13c", "#7fae6a")); [viga(P, (sx * (W / 2 - .15), sy * (H / 2 - .15), z), (sx * (W / 2 - .15), sy * (H / 2 - .15), z + .4), .03, .03, "#8a5a42", "ferro", 0) for sx in (-1, 1) for sy in (-1, 1)]
    for i, (W, H, a, c, b) in enumerate(((7.0, 5.6, 4.4, "#d8d2c4", "#b86f50"), (6.0, 6.0, 5.2, "#c9b48c", "#8a7a5e"), (8.4, 5.2, 3.8, "#b7c4d6", "#e8e2d2"))):
        @peca("edificio_%d" % (i + 1), "edificio", "Edifício", "construcoes", medida=(W, H + .8))
        def _(P, i=i, W=W, H=H, a=a, c=c, b=b):
            with pele("moderno", reb=c, est=b): z = laje(P, W, H, a, [MANTA, CONC, ESCU][i], [b], .22, .2, 1.4, acab="concreto", junta="#77746a")
            topo(P, z, W, H, i + 1)
            for k in range(1, int(a / .62)):                      # sacadas
                for x in np.linspace(-W * .32, W * .32, 3 if W > 6.5 else 2): P.add(cubo(x - .55, x + .55, -H / 2 - .34, -H / 2, k * .66 + .04, k * .66 + .10), b, "concreto"); P.add(cubo(x - .55, x + .55, -H / 2 - .36, -H / 2 - .31, k * .66 + .08, k * .66 + .32), "#e8e2d2", "pintura")
            P.add(cubo(-.9, .9, -H / 2 - .6, -H / 2, .82, .92), b, "concreto")
    for i, (W, H, a, c, v) in enumerate(((6.4, 6.4, 7.6, "#8fa6b8", "#4f7896"), (6.8, 5.8, 6.6, "#d2cdc0", "#5f7f96"), (6.0, 6.0, 8.6, "#5f7480", "#6fa0b0"))):
        @peca("torre_%d" % (i + 1), "torre", "Torre de escritórios", "construcoes", medida=(W + .4, H + .4))
        def _(P, i=i, W=W, H=H, a=a, c=c, v=v):
            with pele("moderno", reb=c, vid=v, est=["#c9d2d8", "#a89f8c", "#3f4e58"][i]):
                z = laje(P, W, H, a if i != 2 else a - 2, [ESCU, CONC, ESCU][i], [c], .24, .22, 1.5, acab="concreto", junta="#55575a"); zt = z
                if i == 2: zt = laje(P, W * .68, H * .68, a, ESCU, [c], .2, .2, 1.3, z0=z - .1, acab="concreto", junta="#55575a"); [M.vaso_flor(P, x, y, "#7fae6a", z) for x in (-2.5, 0, 2.5) for y in (-2.5, 2.5)]
                if i == 1: laje(P, W * .5, H * .4, a + .8, CONC, [c], .16, .14, 1.2, y=H * .2, z0=z - .1, acab="concreto", junta="#55575a")
            P.add(cubo(-W / 2 - .2, W / 2 + .2, -H / 2 - .2, H / 2 + .2, .0, .10), CONC, "concreto"); P.add(cubo(-1.2, 1.2, -H / 2 - .2, -H / 2, .84, .96), ["#c9d2d8"], "metal")
            if i == 0:
                P.add(cil(1.7, .12, 40), "#4f5458", "concreto", T(0, .3, zt)); P.add(revol([(1.35, .12), (1.5, .14), (1.5, .12)], 40, tampa=False), "#e8e2d2", "pintura", T(0, .3, zt)); [P.add(cubo(x - .1, x + .1, -.25, .85, zt + .12, zt + .135), "#e8e2d2", "pintura") for x in (-.42, .42)]; P.add(cubo(-.4, .4, .2, .4, zt + .12, zt + .135), "#e8e2d2", "pintura"); ar(P, -2.2, -2.2, zt, 1.2, .8, .45, 2, AR, acab="concreto"); ar(P, 2.2, -2.2, zt, 1.2, .8, .45, 2, AR, acab="concreto")
            elif i == 1: [ar(P, -2.2 + k * 1.45, -1.3, zt, 1.2, .9, .5, 2, AR, acab="concreto") for k in range(4)]; duto(P, [(-2.6, -.4, zt + .05), (2.4, -.4, zt + .05)], .34, .26, MET, "metal"); mastro(P, 2.4, 2.2, zt, 1.0, .16, "#8a8f94")
            else: [ar(P, x, .6, zt, 1.1, .8, .45, 1, AR, acab="concreto") for x in (-.9, .5)]; mastro(P, 0, -.9, zt, 1.5, .24, "#c9d2d8")
    for i, (L, W, c, n) in enumerate(((8.6, 6.2, ["#a9b2b6", "#9ca5a9"], 1), (9.4, 7.0, ["#7f9aa8", "#738e9c"], 2))):
        @peca("galpao_%d" % (i + 1), "galpao", "Galpão", "construcoes", medida=(L, W))
        def _(P, i=i, L=L, W=W, c=c, n=n):
            zn = lambda P, o, u, v, pol: M.chapa_plana(P, o, u, v, pol, c)
            with pele("moderno", reb=["#c4c0b2", "#8f9aa0"][i], por="#4f6a78"):
                for k in range(n): h = W / n; y = -W / 2 + h * (k + .5); telhado_duas_aguas(P, L, h, 1.7, 2.35 if n > 1 else 2.6, y=y, cobre=zn, oitao=BR); viga(P, (-L / 2, y, 2.38 if n > 1 else 2.64), (L / 2, y, 2.38 if n > 1 else 2.64), .3, .06, MET, "chapa", 0)
            for x in np.linspace(-L * .34, L * .34, 4): P.add(revol([(.2, 0), (.2, .16), (.3, .24), (.26, .36), (.05, .42)], 18), MET, "metal", T(x, -W / 2 + W / n / 2, 2.3 if n > 1 else 2.56))
            for x in (-L * .26, L * .1): P.add(cubo(x - .8, x + .8, -W / 2 + .16, -W / 2 + .26, 0, 1.25), "#5f7480", "chapa"); P.add(cubo(x - .95, x + .95, -W / 2 - .1, -W / 2 + .3, 1.3, 1.38), MET, "chapa")
            letreiro(P, L * .32, -W / 2 + .24, 1.2, 1.6, .36, "#c9483a", "#efe6d4")
    @peca("igreja", "igreja", "Igreja", "construcoes", medida=(5.6, 9))
    def _(P):
        with pele("moderno", reb="#efe8d6", vid="#6a86b0", por="#7a4a2c"):
            telhado_duas_aguas(P, 7.0, 4.8, 2.0, 3.4, y=.9, eixo="y", cobre=M.canal(M.TC), oitao=["#efe8d6"]); cumeeira(P, (0, -2.6, 3.44), (0, 4.4, 3.44), .14, .36, M.TC, "telha_limpa"); laje(P, 5.2, 1.6, 2.9, BR, ["#e6dcc4"], .14, .12, 1.2, y=-3.2, acab="concreto", junta="#8a867a")
            for s in (-1, 1): laje(P, 1.5, 1.6, 4.3, BR, ["#e6dcc4"], .12, .12, 1.0, x=s * 1.85, y=-3.2, z0=2.8, acab="concreto", junta="#8a867a"); m = P.marca(); telhado_quatro_aguas(P, 1.6, 1.7, 4.3, 5.3, .8, cobre=M.canal(M.TC)); P.move(T(s * 1.85, -3.2, 0), m); P.add(caixa(.05, .05, .6, .01), "#e0b13c", "metal", T(s * 1.85, -3.2, 5.2)); P.add(caixa(.3, .05, .05, .01), "#e0b13c", "metal", T(s * 1.85, -3.2, 5.6))
        for k in range(3): P.add(cubo(-1.4 - k * .2, 1.4 + k * .2, -4.4 + k * .0 + (2 - k) * .1, -3.9, 0, .22 - k * .07), CONC, "pedra")
    def civil(P, L, W, a, cor, borda, chao):
        with pele("moderno", reb=cor, est=borda): return laje(P, L, W, a, chao, [borda], .24, .2, 1.5, acab="concreto", junta="#77746a")
    @peca("escola", "escola", "Escola", "construcoes", medida=(9.6, 7.6))
    def _(P):
        with pele("moderno", reb="#e6c98f", est="#3f6a8a"):
            for a, b, x, y in ((9.4, 2.7, 0, 2.3), (2.7, 4.6, -3.35, -1.3), (2.7, 4.6, 3.35, -1.3)): m = P.marca(); telhado_duas_aguas(P, max(a, b), min(a, b), 2.0, 2.8, x=x, y=y, eixo="x" if a > b else "y", cobre=M.canal(M.TC), oitao=["#e6c98f"])
        P.add(cubo(-1.95, 1.95, -3.6, .9, 0, .05), "#4f8a6a", "concreto"); P.add(revol([(.6, .05), (.66, .065), (.66, .05)], 32, tampa=False), "#efe6d4", "pintura", T(0, -1.35, 0)); [P.add(cubo(-1.9, 1.9, y - .03, y + .03, .05, .062), "#efe6d4", "pintura") for y in (-3.4, -1.35, .7)]; [(P.add(cil(.04, 1.1, 8), MET, "metal", T(0, y, 0)), P.add(cubo(-.4, .4, y - .03, y + .03, .85, 1.3), "#efe6d4", "pintura")) for y in (-3.5, .8)]; P.add(cil(.04, 2.8, 8), MET, "metal", T(-1.7, -3.65, 0)); P.add(cubo(-1.7, -1.0, -3.66, -3.63, 2.3, 2.75), "#3f8a4a", "tecido")
    @peca("hospital", "hospital", "Hospital", "construcoes", medida=(10, 8))
    def _(P):
        z = civil(P, 9.8, 4.6, 3.6, "#e8e6de", "#9fc0c4", CONC); m = P.marca(); 
        with pele("moderno", reb="#e8e6de", est="#9fc0c4"): laje(P, 4.2, 3.4, 2.3, CONC, ["#9fc0c4"], .2, .16, 1.4, y=-3.9, acab="concreto", junta="#77746a")
        P.add(cil(1.55, .12, 40), "#5a6064", "concreto", T(-2.8, 0, z)); P.add(revol([(1.25, .12), (1.38, .14), (1.38, .12)], 40, tampa=False), "#efe6d4", "pintura", T(-2.8, 0, z)); [P.add(cubo(-2.8 + x - .09, -2.8 + x + .09, -.5, .5, z + .12, z + .135), "#efe6d4", "pintura") for x in (-.36, .36)]; P.add(cubo(-3.16, -2.44, -.09, .09, z + .12, z + .135), "#efe6d4", "pintura")
        P.add(cubo(-.3, .3, -4.6, -3.0, 2.3, 2.36), "#c9483a", "pintura"); P.add(cubo(-.8, .8, -4.1, -3.5, 2.3, 2.36), "#c9483a", "pintura"); [ar(P, .8 + k * 1.4, 1.2, z, 1.2, .9, .5, 2, AR, acab="concreto") for k in range(3)]; casinha(P, 1.4, -.8, z, 1.3, 1.1, .6, BR, None, acab="concreto"); M.caixa_dagua(P, 3.6, -.8, z, .6)
        P.add(cubo(-1.3, 1.3, -6.2, -5.6, .95, 1.05), "#c9483a", "pintura"); [P.add(cil(.06, .95, 10), BR, "pintura", T(x, -6.1, 0)) for x in (-1.2, 1.2)]
    @peca("prefeitura", "prefeitura", "Prefeitura", "construcoes", medida=(8.6, 7))
    def _(P):
        with pele("moderno", reb="#ece2c6", est="#f6f0de"):
            z = laje(P, 8.4, 4.8, 3.0, CONC, ["#f6f0de"], .3, .24, 1.4, y=.6, acab="concreto", junta="#77746a"); laje(P, 1.9, 1.9, 4.9, CONC, ["#f6f0de"], .14, .12, 1.0, y=-.6, z0=z - .1, acab="concreto", junta="#77746a")
            telhado_duas_aguas(P, 1.9, 3.6, 2.6, 3.3, y=-2.5, eixo="y", cobre=M.canal(M.TC), oitao=["#f6f0de"], corpo=False)
        [P.add(revol([(.19, 0), (.19, .12), (.14, .16), (.12, 2.4), (.18, 2.5), (.18, 2.62)], 18), "#f6f0de", "pintura", T(x, -3.1, .2)) for x in np.linspace(-1.5, 1.5, 4)]; P.add(cubo(-1.9, 1.9, -3.4, -1.8, 0, .2), CONC, "pedra"); P.add(cubo(-2.1, 2.1, -3.7, -3.4, 0, .1), CONC, "pedra")
        P.add(revol([(1.0, 0), (.92, .3), (.6, .7), (.2, .92), (.001, .95)], 32), ["#6f9c8a", "#64907e"], "metal", T(0, -.6, 4.9)); P.add(cil(.05, .7, 8), "#e0b13c", "metal", T(0, -.6, 5.8)); P.add(cil(.42, .06, 28), "#f6f0de", "pintura", T(0, -1.56, 4.1) @ Rx(1.571)); P.add(cubo(-.02, .02, -1.65, -1.62, 4.1, 4.4), "#33363a", "metal"); P.add(cubo(-.02, .22, -1.65, -1.62, 4.08, 4.12), "#33363a", "metal"); topo(P, z, 8.4, 3.6, 2)

# ================================================================ cthulhu
# Nova Inglaterra de 1920: tijolo molhado, ripa, ardósia e manta alcatroada. Os prédios chatos nascem de um contorno em polígono
# (em L, em T, de quina cortada) e têm parede própria, para não caírem na caixa lisa nem na fachada de escritório de fachadas.laje.
def cthulhu(peca):
    import receitas_cthulhu as C
    import fachadas as F
    TIJ = ["#7a463a", "#663b33", "#86503f", "#583630"]; PEDRA = ["#a39c8a", "#8f887a", "#aea894", "#857f70"]; FERRO = "#34383a"
    MANTA = ["#3b3d3c", "#424340", "#353839", "#47463f"]; CUME = ["#48635b", "#55655a", "#3d524e", "#5d6a5e"]; OSSO = "#b9b29c"; COPA = ["#57534b", "#4b4943", "#625e55", "#43423d"]; VIDRO = ["#2c3b40", "#33434a", "#28353a"]; LUZ = ["#c8954e", "#d8a85a"]
    ARD = C.ard(.035)

    def cume(P, a, b, r=.12): cumeeira(P, a, b, r, .40, CUME, "ferro", tipo="quina")

    def parede(P, M, L, h, tom, loja=False, porta=False, andar=.78, pedra=False, arco=False):
        """Uma parede em pé, virada para -y: embasamento, faixas, janelas de guilhotina com verga e peitoril, cornija."""
        r = P.r; po = lambda x0, x1, y0, y1, z0, z1, cor, ac, **k: F.poe(P, F.cx(x0, x1, y0, y1, z0, z1, .5), cor, ac, M, **k)
        po(-L / 2, L / 2, -.012, .10, 0, h, tom, "pedra", var=.02); po(-L / 2 - .02, L / 2 + .02, -.05, .06, 0, .16, PEDRA, "pedra")
        for z in np.arange(.3, h - .2, .2): po(-L / 2, L / 2, -.018, .02, z, z + .018, "#3f2c28" if not pedra else "#6f6a5e", "pedra")
        na = max(1, int(round((h - .1) / andar))); a = (h - .1) / na; n = max(1, int(round(L / .86))); p = L / n; w = min(.40, p * .48); ip = n // 2 if porta else -1
        for k in range(na):
            zb = k * a
            if k: po(-L / 2 - .01, L / 2 + .01, -.045, .03, zb - .03, zb + .035, PEDRA, "pedra")
            if k == 0 and loja:
                q = L - .24; po(-q / 2, q / 2, -.04, .03, .08, a - .10, "#2c2a26", "madeira_velha"); m = max(2, int(round(q / .9)))
                for i in range(m):
                    x = -q / 2 + (i + .5) * q / m
                    if i == m // 2: po(x - .22, x + .22, -.075, .03, 0, a - .16, "#4a3a2c", "madeira_velha"); po(x - .13, x + .13, -.09, .0, .34, a - .24, VIDRO, "vidro"); continue
                    po(x - q / m * .42, x + q / m * .42, -.065, .02, .2, a - .18, LUZ if r.random() < .3 else VIDRO, "vidro", brilho=.22); po(x - .012, x + .012, -.08, .0, .2, a - .18, OSSO, "madeira")
                po(-L / 2, L / 2, -.11, .02, a - .14, a - .02, ["#2f3a36", "#4a2f2a", "#33302a"][int(r.integers(3))], "pintura")
                continue
            for i in range(n):
                x = -L / 2 + (i + .5) * p; z0 = zb + a * .24; z1 = zb + a * .84
                if k == 0 and i == ip: po(x - .30, x + .30, -.06, .03, 0, min(a, .86), PEDRA, "pedra"); po(x - .22, x + .22, -.08, .02, 0, min(a - .08, .76), "#3c3228", "madeira_velha"); po(x - .012, x + .012, -.09, 0, .02, min(a - .1, .74), OSSO, "madeira"); po(x - .36, x + .36, -.28, 0, 0, .07, PEDRA, "pedra"); continue
                po(x - w / 2 - .04, x + w / 2 + .04, -.045, .03, z0 - .02, z1 + .02, OSSO, "madeira"); ac = r.random()
                if ac < .07:
                    po(x - w / 2, x + w / 2, -.055, .02, z0, z1, "#17130f", "liso")
                    for q in (.3, .68): F.poe(P, F.cx(-w * .62, w * .62, -.02, .0, -.05, .05), C.PODRE, "madeira_velha", M @ T(x, -.07, z0 + (z1 - z0) * q) @ Ry(r.uniform(-.35, .35)))
                else:
                    on = ac > .90; po(x - w / 2, x + w / 2, -.055, .02, z0, z1, LUZ if on else VIDRO, "vidro", brilho=.35 if on else 0, var=.05)
                    po(x - .011, x + .011, -.066, .0, z0, z1, OSSO, "madeira"); po(x - w / 2, x + w / 2, -.068, .0, (z0 + z1) / 2 - .014, (z0 + z1) / 2 + .014, OSSO, "madeira")
                po(x - w / 2 - .07, x + w / 2 + .07, -.085, .02, z1 + .02, z1 + .09, PEDRA, "pedra"); po(x - w / 2 - .07, x + w / 2 + .07, -.10, .02, z0 - .075, z0 - .02, PEDRA, "pedra")
        po(-L / 2 - .04, L / 2 + .04, -.09, .05, h - .13, h - .06, PEDRA, "pedra"); po(-L / 2 - .07, L / 2 + .07, -.13, .05, h - .06, h + .01, PEDRA, "pedra")
        for x in np.arange(-L / 2 + .12, L / 2 - .05, .44): po(x, x + .09, -.10, .02, h - .20, h - .12, PEDRA, "pedra")

    def arestas(pol):
        for i in range(len(pol)):
            a, b = np.array(pol[i], float), np.array(pol[(i + 1) % len(pol)], float); d = b - a
            yield i, a, b, float(np.linalg.norm(d)), T(*((a + b) / 2), 0) @ Rz(math.atan2(d[1], d[0]))

    def cortes(pol, y):
        """Trechos do polígono cortados pela linha y."""
        xs = []
        for i, a, b, L, M in arestas(pol):
            if (a[1] - y) * (b[1] - y) < 0: xs.append(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
        xs.sort(); return list(zip(xs[::2], xs[1::2]))

    def manta(P, pol, z, pocas=1):
        """Manta alcatroada em faixas tortas, com remendos, poças e musgo."""
        r = P.r; P.add(extr([tuple(q) for q in pol], z - .10, z - .02, .004), "#1c1e1e", "liso", var=0)
        ys = [q[1] for q in pol]; y = min(ys); k = 0
        while y < max(ys) - .02:
            h = min(r.uniform(.46, .62), max(ys) - y)
            for x0, x1 in cortes(pol, y + h / 2):
                x = x0 + .04
                while x < x1 - .1:
                    l = min(r.uniform(1.1, 2.8), x1 - .04 - x)
                    if x1 - x - l < .5: l = x1 - .04 - x
                    P.add(caixa(l - .012, h * 1.04, .022, .004), MANTA[int(r.integers(4))], "pedra", T(x + l / 2, y + h / 2, z - .02 + (k % 2) * .008) @ Rz(r.normal(0, .008)), var=.05); x += l
                P.add(caixa(x1 - x0 - .1, .035, .012, .003), "#1b1c1c", "liso", T((x0 + x1) / 2, y + .02, z + .014), var=.03)
            y += h; k += 1
        def ponto():
            for _ in range(20):
                yy = r.uniform(min(ys) + .5, max(ys) - .5); t = cortes(pol, yy)
                if t:
                    x0, x1 = t[int(r.integers(len(t)))]
                    if x1 - x0 > 1.0: return r.uniform(x0 + .45, x1 - .45), yy
            return float(np.mean([q[0] for q in pol])), float(np.mean(ys))
        for _ in range(3): x, y = ponto(); P.add(caixa(r.uniform(.35, .8), r.uniform(.3, .6), .014, .003), ["#565248", "#2a2d2e", "#5a4a40"][int(r.integers(3))], "pedra", T(x, y, z + .016) @ Rz(r.normal(0, .25)))
        for _ in range(pocas): x, y = ponto(); poca(P, x, y, z + .022, r.uniform(.22, .38), "#3c4a50", ry=r.uniform(.14, .24))
        for _ in range(4): x, y = ponto(); m = P.marca(); capim(P, 14, .16, .07, ["#56603a", "#667048", "#4a5434"], .05, .5); P.move(T(x, y, z + .02), m)

    def platibanda(P, pol, z, tom, alta=.26, pular=()):
        r = P.r
        for i, a, b, L, M in arestas(pol):
            if i in pular: continue
            F.poe(P, F.cx(-L / 2, L / 2, -.0, .16, z - .04, z + alta, .5), tom, "pedra", M)
            n = max(1, int(round(L / .55)))
            for k in range(n):
                if r.random() < .05: continue
                P.add(caixa(L / n * r.uniform(.94, 1.0), .22, .07, .014), COPA, "pedra_musgo" if r.random() < .12 else "pedra", M @ T(-L / 2 + (k + .5) * L / n, .08 + r.normal(0, .008), z + alta) @ Rz(r.normal(0, .03)), var=.14)

    def frontao(P, x, y, L, z, tom, tipo="escada"):
        """A falsa fachada que sobe acima da platibanda: em degraus, curva ou de bico."""
        if tipo == "escada": pts = [(-.5, 0), (-.5, .30), (-.34, .30), (-.34, .58), (-.17, .58), (-.17, .86), (.17, .86), (.17, .58), (.34, .58), (.34, .30), (.5, .30), (.5, 0)]
        elif tipo == "curva": pts = [(-.5, 0), (-.5, .26)] + [(-.36 * math.cos(t), .34 + .55 * math.sin(t)) for t in np.linspace(0, math.pi, 14)] + [(.5, .26), (.5, 0)]
        else: pts = [(-.5, 0), (-.5, .24), (0, 1.0), (.5, .24), (.5, 0)]
        p = [(u * L, v) for u, v in pts]; M = T(x, y + .08, z) @ Rx(math.pi / 2)
        F.poe(P, extr(p, -.09, .09, .004), tom, "pedra", M)
        for a, b in zip(p[1:-1], p[2:-1] if len(p) > 3 else []): viga(P, (x + a[0], y + .08, z + a[1] + .03), (x + b[0], y + .08, z + b[1] + .03), .24, .09, PEDRA, "pedra_musgo", 0)
        F.poe(P, extr(disco(.17, 18), -.11, .11, .004), PEDRA, "pedra", T(x, y + .08, z + .34) @ Rx(math.pi / 2)); F.poe(P, extr(disco(.11, 18), -.125, .125, .004), "#1d2325", "vidro", T(x, y + .08, z + .34) @ Rx(math.pi / 2))

    def corpo_pol(P, pol, h, tom, lojas=(), portas=(), alta=.26, pocas=1, **k):
        for i, a, b, L, M in arestas(pol): parede(P, M, L, h, tom, loja=i in lojas, porta=i in portas, **k)
        manta(P, pol, h + .02, pocas); platibanda(P, pol, h, tom, alta)


    def mansarda_toda(P, x, y, W, H, z0, z1, rec=.55, mans=3):
        """Telhado francês: quatro águas íngremes de ardósia e o alto chato, com trapeiras na frente."""
        h = z1 - z0; c = math.hypot(rec, h)
        for o, u, v, L in (((-W / 2, -H / 2, z0), (1, 0, 0), (0, rec / c, h / c), W), ((W / 2, H / 2, z0), (-1, 0, 0), (0, -rec / c, h / c), W), ((W / 2, -H / 2, z0), (0, 1, 0), (-rec / c, 0, h / c), H), ((-W / 2, H / 2, z0), (0, -1, 0), (rec / c, 0, h / c), H)):
            ARD(P, (o[0] + x, o[1] + y, o[2]), u, v, [(0, 0), (L, 0), (L - rec, c), (rec, c)])
        P.add(cubo(x - W / 2 + .2, x + W / 2 - .2, y - H / 2 + .2, y + H / 2 - .2, z0 - .05, z0 + h * .45), "#2a2a28", "liso", var=0)
        x0, x1, y0, y1 = x - W / 2 + rec, x + W / 2 - rec, y - H / 2 + rec, y + H / 2 - rec
        manta(P, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z1, 1)
        for sx in (-1, 1):
            for sy in (-1, 1): viga(P, (x + sx * W / 2, y + sy * H / 2, z0), (x + sx * (W / 2 - rec), y + sy * (H / 2 - rec), z1 + .04), .12, .10, CUME, "ferro", 0)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): viga(P, (*a, z1 + .04), (*b, z1 + .04), .14, .10, CUME, "ferro", 0)
        for k in range(mans): xx = x - W / 2 + (k + .5) * W / mans; trapeira(P, xx, y - H / 2 + rec * .35, z0 + h * .22, z0 + h * .78)

    def trapeira(P, x, y, z0, z1, w=.56, d=.62):
        F.poe(P, F.cx(x - w / 2 + .05, x + w / 2 - .05, y - d / 2, y + d / 2, z0 - .2, z1), OSSO, "madeira", T())
        F.poe(P, F.cx(x - w * .26, x + w * .26, y - d / 2 - .02, y - d / 2 + .03, z0 - .02, z1 - .08), LUZ if P.r.random() < .2 else VIDRO, "vidro", T(), brilho=.2)
        F.poe(P, F.cx(x - .012, x + .012, y - d / 2 - .035, y - d / 2 + .02, z0 - .02, z1 - .08), OSSO, "madeira", T())
        c = math.hypot(w / 2 + .06, .26)
        for s in (-1, 1): C.ard(.02)(P, (x + s * (w / 2 + .06), y + (d / 2 + .1) * s, z1 - .02), (0, -s, 0), (-s * (w / 2 + .06) / c, 0, .26 / c), [(0, 0), (d + .2, 0), (d + .2, c), (0, c)])
        cume(P, (x, y - d / 2 - .1, z1 + .26), (x, y + d / 2 + .1, z1 + .26), .06)

    def caixa_madeira(P, x, y, z, R=.62):
        """Caixa d'água de tábua sobre pernas: a marca do alto das cidades dos anos vinte."""
        for sx in (-1, 1):
            for sy in (-1, 1): viga(P, (x + sx * R * .75, y + sy * R * .75, z), (x + sx * R * .55, y + sy * R * .55, z + .82), .09, .09, C.PODRE, "madeira_velha", 0)
            viga(P, (x + sx * R * .72, y - R * .72, z + .08), (x + sx * R * .58, y + R * .58, z + .74), .05, .05, C.PODRE, "madeira_velha", 0)
        P.add(cil(R * 1.02, .08, 26), C.PODRE, "madeira_velha", T(x, y, z + .8))
        for k in range(22): a = k / 22 * TAU; P.add(caixa(R * .30, .06, .98, .01), C.PODRE if k % 7 else "#7a6a52", "madeira_velha", T(x + math.cos(a) * R * .97, y + math.sin(a) * R * .97, z + .86) @ Rz(a + math.pi / 2), var=.18)
        m = P.marca(); cone_telhas(P, R * 1.14, z + 1.82, z + 2.42, .24, .27, "chata", C.CINZA, "madeira_velha", falta=.05, jit=.08); P.move(T(x, y, 0), m)
        for hh in (1.0, 1.36, 1.68): P.add(revol([(R * 1.01, hh), (R * 1.04, hh + .03), (R * 1.01, hh + .06)], 26, tampa=False), "#6a4232", "ferro", T(x, y, z))
        P.add(cil(.05, .3, 8), FERRO, "ferro", T(x, y, z + 2.35))

    def escada_ferro(P, M, a, x=0, h=.78):
        """Escada de incêndio em ziguezague, presa na parede."""
        for k in range(1, int(round(a / h))):
            z = k * h; P.add(cubo(x - .7, x + .7, -.46, -.05, z, z + .03), FERRO, "ferro", M)
            for s in (-.68, 0, .68): P.add(cubo(x + s - .012, x + s + .012, -.46, -.44, z, z + .34), FERRO, "ferro", M)
            P.add(cubo(x - .7, x + .7, -.47, -.435, z + .32, z + .35), FERRO, "ferro", M)
            s = 1 if k % 2 else -1; m = P.marca(); viga(P, (x - .5 * s, -.26, z), (x + .5 * s, -.26, z - h + .06), .22, .035, FERRO, "ferro", 0); P.move(M, m)

    def casa_escada(P, x, y, z, w=1.0, l=1.25, tom=None):
        F.poe(P, F.cx(x - w / 2, x + w / 2, y - l / 2, y + l / 2, z - .02, z + .55, .5), tom or TIJ[1], "pedra", T())
        F.poe(P, F.cx(x - .2, x + .2, y - l / 2 - .03, y - l / 2 + .02, z, z + .46), "#2f2820", "madeira_velha", T())
        chapa_ondulada(P, x - w / 2 - .1, x + w / 2 + .1, y - l / 2 - .14, y + l / 2 + .12, z + .80, z + .58, ["#6d6f6a", "#7a5a48"])
        for s in (-1, 1): F.poe(P, extr([(-l / 2, 0), (l / 2, 0), (-l / 2, .22)], -.04, .04, .002), tom or TIJ[1], "pedra", T(x + s * (w / 2 - .04), y, z + .55) @ base.base((0, 0, 0), (0, 1, 0), (0, 0, 1)))

    def lanternim(P, x, y, z, w, h):
        """Claraboia de duas águas, de vidro sujo."""
        P.add(cubo(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z, z + .16), C.PODRE, "madeira_velha")
        c = math.hypot(h / 2, .3)
        for s in (-1, 1):
            o = (x - w / 2 * s, y - h / 2 * s, z + .16); v = (0, s * h / 2 / c, .3 / c); n = 4
            for i in range(n):
                m = T(*o) @ base.base((0, 0, 0), (s, 0, 0), v)
                P.add(cubo(i * w / n + .02, (i + 1) * w / n - .02, .02, c - .02, -.01, .02, .003), ["#5c7478", "#4a6066", "#6d8286", "#2a3436"][int(P.r.integers(4))], "vidro", m, var=.08)
            for i in range(n + 1): viga(P, (x - w / 2 + i * w / n, y - s * h / 2, z + .18), (x - w / 2 + i * w / n, y, z + .48), .04, .04, FERRO, "ferro", 0)
        viga(P, (x - w / 2 - .03, y, z + .49), (x + w / 2 + .03, y, z + .49), .08, .06, CUME, "ferro", 0)

    def chamine(P, x, y, z0, z1, a=.42, b=.62, potes=3):
        F.poe(P, F.cx(x - a / 2, x + a / 2, y - b / 2, y + b / 2, z0, z1, .5), TIJ[1], "pedra", T())
        for z in np.arange(z0 + .1, z1 - .1, .13): F.poe(P, F.cx(x - a / 2 - .008, x + a / 2 + .008, y - b / 2 - .008, y + b / 2 + .008, z, z + .015), "#2f2220", "pedra", T())
        P.add(cubo(x - a / 2 - .06, x + a / 2 + .06, y - b / 2 - .06, y + b / 2 + .06, z1, z1 + .09), PEDRA, "pedra")
        for k in range(potes): yy = y - b / 2 + (k + .5) * b / potes; P.add(revol([(.085, 0), (.07, .17), (.09, .20), (.055, .20), (.05, .06), (.001, .06)], 10), ["#8a5a44", "#74483a"], "pedra", T(x, yy, z1 + .09))

    def letreiro_alto(P, x, y, z, cor="#33302a", h=1.9):
        F.poe(P, F.cx(x - .09, x + .09, y - .62, y - .12, z, z + h), cor, "pintura", T())
        for k in range(int(h / .34)):
            zz = z + .14 + k * .34
            for s in (-1, 1): P.add(cubo(x + s * .095 - .012, x + s * .095 + .012, y - .48, y - .26, zz, zz + .2), "#d8cca4", "pintura")
        for zz in (z + .2, z + h - .2): viga(P, (x, y, zz), (x, y - .2, zz), .04, .04, FERRO, "ferro", 0)

    def ret(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    # ---------------------------------------------------------------- prédios de tijolo
    def predio_1(P):
        tom = TIJ[0]; pol = [(-3.2, -2.9), (3.2, -2.9), (3.2, 1.0), (.2, 1.0), (.2, 3.0), (-3.2, 3.0)]; a = 3.5
        corpo_pol(P, pol, a, tom, lojas=(0,)); frontao(P, -.4, -2.9, 3.2, a, tom)
        caixa_madeira(P, -1.9, 1.5, a); casa_escada(P, 2.2, .0, a); lanternim(P, .5, -1.0, a + .02, 1.7, 1.1)
        chamine(P, 3.0, -1.4, a - .2, a + .85); chamine(P, -3.0, -1.2, a - .2, a + .75); chamine(P, .0, 2.1, a - .2, a + .6, .4, .4, 2)
        escada_ferro(P, T(3.2, -.9, 0) @ Rz(math.pi / 2), a); duto(P, [(2.6, .7, a + .12), (1.2, .7, a + .12), (1.2, -.1, a + .12)], .22, .18, "#6d6f6a", "chapa")
    def predio_2(P):
        tom = TIJ[1]; pol = [(-3.6, -2.4), (3.6, -2.4), (3.6, 1.2), (1.5, 1.2), (1.5, 3.0), (-1.5, 3.0), (-1.5, 1.2), (-3.6, 1.2)]; a = 4.2
        corpo_pol(P, pol, a, tom, lojas=(0,)); frontao(P, 0, -2.4, 3.6, a, tom, "curva")
        lanternim(P, -2.2, -.5, a + .02, 1.6, 1.0); casa_escada(P, .0, 2.0, a, 1.3, 1.3); caixa_madeira(P, 2.4, .0, a, .56)
        for x in (-3.4, 3.4):
            for y in (-1.4, .4): chamine(P, x, y, a - .2, a + .7, .36, .56, 2)
        varal(P, (-1.2, .7), (.9, .9), a + .55, 5, ("#8a8474", "#b0a890", "#6a7468")); escada_ferro(P, T(-.3, -2.4, 0), a, 2.0)
    def predio_3(P):
        tom = TIJ[2]; pol = [(-2.9, -3.0), (1.2, -3.0), (3.0, -1.2), (3.0, 3.0), (.6, 3.0), (.6, 2.0), (-2.9, 2.0)]; a = 3.0
        corpo_pol(P, pol, a, tom, lojas=(0, 1)); m = P.marca(); frontao(P, 0, 0, 2.2, a, tom, "bico"); P.move(T(2.04, -2.16, 0) @ Rz(math.pi / 4), m)
        lanternim(P, -.9, -1.1, a + .02, 1.5, 1.0); casa_escada(P, 2.0, 1.9, a); caixa_madeira(P, -1.8, .8, a, .55)
        chamine(P, -2.7, -1.4, a - .2, a + .75); chamine(P, 2.8, .2, a - .2, a + .7); chamine(P, .4, 1.8, a - .2, a + .65, .5, .36, 2)
        letreiro_alto(P, -1.9, -3.0, 1.1, "#4a2f2a"); duto(P, [(1.6, -.4, a + .12), (.4, -.4, a + .12), (.4, 1.0, a + .12)], .2, .16, "#6d6f6a", "chapa")
    for i, (fn, med) in enumerate(((predio_1, (6.8, 6.4)), (predio_2, (7.6, 6.2)), (predio_3, (6.5, 6.5)))):
        @peca("predio_tijolo_%d" % (i + 1), "predio_tijolo", "Prédio de tijolo", "construcoes", medida=med, semente=901 + i * 13)
        def _(P, fn=fn): fn(P); cede(P, .045, .028)

    # ---------------------------------------------------------------- sobrados geminados: telhado entre duas empenas corta-fogo
    def sobrado(P, i, L, D, a, tipo):
        tom = TIJ[i % 4]; x0, x1 = -L / 2 + .16, L / 2 - .16; y0, y1 = -D / 2, D / 2
        for k, p0, p1, l, M in arestas(ret(-L / 2, L / 2, y0, y1)): parede(P, M, l, a, tom, porta=(k == 0))
        P.add(cubo(x0, x1, y0 + .1, y1 - .1, a - .1, a - .02), "#232423", "liso", var=0)
        if tipo == 0:   q, zq, z1 = .34, a + .95, a + 1.42      # gambrel
        elif tipo == 1: q, zq, z1 = .66, a + .80, a + 1.55      # duas águas quebradas
        else:           q, zq, z1 = .24, a + .78, a + 1.05      # quase francês
        h = D / 2; aa = h * q; c1 = math.hypot(aa, zq - a); c2 = math.hypot(h - aa, z1 - zq); Lr = x1 - x0
        for s in (1, -1):
            ARD(P, (-Lr / 2 * s, -h * s, a), (s, 0, 0), (0, s * aa / c1, (zq - a) / c1), [(0, 0), (Lr, 0), (Lr, c1), (0, c1)])
            ARD(P, (-Lr / 2 * s, -(h - aa) * s - s * .05, zq - .01), (s, 0, 0), (0, s * (h - aa) / c2, (z1 - zq) / c2), [(0, 0), (Lr, 0), (Lr, c2 + .04), (0, c2 + .04)])
        cume(P, (x0, 0, z1 + .05), (x1, 0, z1 + .05), .1)
        perfil = [(-h, a), (-h + aa, zq), (0, z1), (h - aa, zq), (h, a)]
        for s in (-1, 1):
            X = s * (L / 2 - .1); pts = [(-h - .02, a - .15)] + [(yy, zz + .22) for yy, zz in perfil] + [(h + .02, a - .15)]
            F.poe(P, extr(pts, -.11, .11, .004), tom, "pedra", T(X, 0, 0) @ base.base((0, 0, 0), (0, 1, 0), (0, 0, 1)))
            for (ya, za), (yb, zb) in zip(pts[1:-2], pts[2:-1]): viga(P, (X, ya, za + .02), (X, yb, zb + .02), .28, .09, PEDRA, "pedra_musgo", 0)
            chamine(P, X, D * (.18 if (s + i) % 3 else -.16), a, z1 + .62, .34, .66, 3)
        if tipo == 2: trapeira(P, -L * .22, y0 + .32, a + .2, a + .72); trapeira(P, L * .22, y0 + .32, a + .2, a + .72)
        else: trapeira(P, [-.3, .34, 0, -.2][i] * L * .7, y0 + .34, a + .18, a + .7, .66)
        if i % 2 == 0:                                   # janela saliente de três faces, com chapéu próprio
            bx = -L * .24; bay = [(bx - .72, y0), (bx - .42, y0 - .5), (bx + .42, y0 - .5), (bx + .72, y0)]
            for k, p0, p1, l, M in arestas(bay):
                if k < 3: parede(P, M, l, a - .28, tom, andar=(a - .38) / max(1, round((a - .38) / .78)))
            topo = (bx, y0, a + .12)
            for k in range(3):
                p0, p1 = np.array([*bay[k], a - .28]), np.array([*bay[k + 1], a - .28]); u = uni(p1 - p0); l = np.linalg.norm(p1 - p0); w = np.array(topo) - p0; al = float(w @ u); v = w - u * al; cc = float(np.linalg.norm(v))
                C.ard(.0)(P, p0, u, uni(v), [(0, 0), (l, 0), (al + .02, cc), (al - .02, cc)])
        else:                                            # alpendre de tábua
            C.varanda(P, -L * .46, L * .02, y0 - .62, y0 + .02, .86, 1.16, 3)
        for k in range(3): P.add(cubo(-.34, .34, y0 - .24 - .14 * k, y0 + .05, 0, .24 - k * .075), PEDRA, "pedra")
        P.add(cubo(L * .18, L * .44, y1 - .02, y1 + .46, 0, 1.0), tom, "pedra"); chapa_ondulada(P, L * .14, L * .48, y1 - .05, y1 + .54, 1.04, 1.34, ["#6d6f6a", "#7a5a48"])
    for i, (L, D, a, tipo) in enumerate(((3.6, 4.2, 1.9, 0), (4.0, 4.2, 2.3, 1), (3.5, 4.4, 2.1, 0), (4.2, 4.3, 2.0, 2))):
        @peca("sobrado_tijolo_%d" % (i + 1), "sobrado_tijolo", "Sobrado de tijolo", "construcoes", medida=(L + .2, D + .9), semente=931 + i * 11)
        def _(P, i=i, L=L, D=D, a=a, tipo=tipo): sobrado(P, i, L, D, a, tipo); cede(P, .06, .035)

    # ---------------------------------------------------------------- casas tortas de ripa
    for i, (L, W) in enumerate(((3.6, 3.9), (3.2, 4.2), (4.2, 3.7))):
        @peca("casa_torta_%d" % (i + 1), "casa_torta", "Casa torta", "construcoes", medida=(L + .5, W + .7), semente=951 + i * 7)
        def _(P, i=i, L=L, W=W):
            eixo = "xyx"[i]; A, B = (L, W) if eixo == "x" else (W, L)
            with pele("cthulhu", reb=["#6f7468", "#7a6e60", "#5f6a6a"][i]): telhado_gambrel(P, A, B, 1.55, 2.4, 2.95, eixo=eixo, cobre=C.ard(.07) if i != 1 else C.ripa, oitao=C.CINZA, q=.3)
            cume(P, *(((-L / 2, 0, 3.0), (L / 2, 0, 3.0)) if eixo == "x" else ((0, -W / 2, 3.0), (0, W / 2, 3.0)))); C.chamine_t(P, L * .26, W * .16, 3.5, .5, .45)
            if i != 1: C.mansarda(P, -L * .18, -W * .28, .8, .8, 2.1, 2.5); C.varanda(P, -L * .05, L * .52, -W / 2 - .6, -W / 2 + .12, .9, 1.34, 3)
            else: C.varanda(P, -L * .52, L * .52, -W / 2 - .55, -W / 2 + .1, .92, 1.3, 4)
            m = P.marca(); C.ripa(P, (0, 0, 1.05), (1, 0, 0), (0, -.88, .48), [(0, 0), (1.7, 0), (1.7, 1.0), (0, 1.0)]); P.add(cubo(.06, 1.64, -.82, -.05, 0, 1.05), C.PODRE, "madeira_velha"); P.move([T(L * .5 - .25, -.4, 0) @ Rz(math.pi / 2), T(.6, W / 2 - .2, 0) @ Rz(math.pi), T(-L * .5 + .25, 1.0, 0) @ Rz(-math.pi / 2)][i] @ T(0, 0, 0), m)
            C.buraco(P, -L * .28, W * .22, .45, .4, 1.4); cede(P, .34, .20)

    # ---------------------------------------------------------------- armazéns do cais
    def armazem(P, i, L, W):
        with pele("cthulhu", reb=TIJ[1 + i], ac="pedra", ripa=False, por="#4a4238"): telhado_duas_aguas(P, L, W, 1.9, 3.1, cobre=C.ard(.05) if i else C.ripa, oitao=TIJ)
        cume(P, (-L / 2, 0, 3.14), (L / 2, 0, 3.14), .15)
        for x in np.linspace(-L * .28, L * .28, 3): m = P.marca(); lanternim(P, 0, 0, 0, .9, .6); P.move(T(x, W * .02 if x else 0, 2.95), m) if i else None
        if not i:
            for x in (-L * .25, L * .2): m = P.marca(); lanternim(P, 0, 0, 0, 1.2, .7); P.move(T(x, -W * .24, 2.45) @ Rx(math.atan2(1.2, W / 2)), m)
        m = P.marca(); chapa_ondulada(P, -1.1, 1.0, -.7, .7, .0, .0, ["#8a5a42", "#7a6a5a"]); P.move(T([-L * .2, L * .22][i], W * .26, 2.6) @ Rx(-math.atan2(1.2, W / 2)), m)
        # doca de tábua com toldo de um lado, guindaste de carga na empena
        tabuas(P, -L / 2, L / 2, -W / 2 - .85, -W / 2 + .2, .22, .24, .07, C.PODRE, "madeira_velha", eixo="y")
        for x in np.linspace(-L / 2 + .15, L / 2 - .15, 6): P.add(cil(.09, .46, 9), C.PODRE, "madeira_velha", T(x, -W / 2 - .84, 0))
        C.varanda(P, [-L * .48, -L * .02][i], [L * .06, L * .48][i], -W / 2 - .8, -W / 2 + .12, 1.25, 1.75, 4)
        for x in (-L * .26, L * .26): F.poe(P, F.cx(x - .62, x + .62, -W / 2 + .12, -W / 2 + .2, .22, 1.3), C.PODRE, "madeira_velha", T()); viga(P, (x - .6, -W / 2 + .09, .28), (x + .6, -W / 2 + .09, 1.22), .09, .04, C.CINZA, "madeira_velha", 0)
        viga(P, (L / 2 - .2, 0, 2.7), (L / 2 + .55, 0, 2.7), .14, .14, C.PODRE, "madeira_velha", 0); P.add(tubo([(L / 2 + .45, 0, 2.7), (L / 2 + .45, 0, 1.3)], .012, 5), "#8a7a5a", "liso"); caixote_(P, L / 2 + .45, 0, 1.0, .34)
        for k, (x, y) in enumerate(((-L * .42, -W / 2 - .55), (-L * .28, -W / 2 - .62), (L * .40, -W / 2 - .45))): (barril_ if k % 2 else caixote_)(P, x, y, .29, .4)
        chamine(P, -L * .36 if i else L * .36, W * .2, 1.8, 3.35, .4, .5, 2); cede(P, .12, .05)
    def caixote_(P, x, y, z, s):
        P.add(cubo(x - s / 2, x + s / 2, y - s / 2, y + s / 2, z, z + s), ["#7a6a4c", "#6a5a40"], "madeira_velha")
        for q in (-1, 1): viga(P, (x - s / 2, y + q * s / 2, z + s + .01), (x + s / 2, y + q * s / 2, z + s + .01), .05, .03, C.PODRE, "madeira_velha", 0)
    def barril_(P, x, y, z, s):
        P.add(revol([(s * .36, 0), (s * .46, s * .5), (s * .36, s), (.001, s)], 14), "#6a5238", "madeira_velha", T(x, y, z))
        for q in (.2, .78): P.add(revol([(s * .45, s * q), (s * .47, s * q + .02), (s * .45, s * q + .04)], 14, tampa=False), FERRO, "ferro", T(x, y, z))
    for i, (L, W) in enumerate(((7.0, 4.8), (6.2, 5.4))):
        @peca("armazem_cais_%d" % (i + 1), "armazem_cais", "Armazém do cais", "construcoes", medida=(L + .8, W + 1.0), semente=961 + i * 9)
        def _(P, i=i, L=L, W=W): armazem(P, i, L, W)

    # ---------------------------------------------------------------- fábricas
    for i, (L, W, n) in enumerate(((9.0, 6.6, 3), (7.6, 7.2, 3))):
        @peca("fabrica_%d" % (i + 1), "fabrica", "Fábrica", "construcoes", medida=(L, W), semente=971 + i * 5)
        def _(P, i=i, L=L, W=W, n=n):
            pol = ret(-L / 2, L / 2, -W / 2, W / 2) if i else [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L * .12, W / 2), (-L * .12, W * .28), (-L / 2, W * .28)]
            z = 1.9; tom = TIJ[i + 1]; corpo_pol(P, pol, z, tom, portas=(0,), alta=.18, pocas=2); frontao(P, -L * .2, -W / 2, 2.6, z, tom, "escada" if i else "bico")
            x0 = -L / 2 + .25 if i else -L * .08; ln = (L - 2.9) if i else L * .42; h = (W - 1.0) / n
            for k in range(n):                          # telhado em dentes de serra, com vidro virado para trás
                y0 = -W / 2 + .55 + k * h; y1 = y0 + h - .2; c = math.hypot(y1 - y0, .95)
                C.ripa(P, (x0, y0, z + .05), (1, 0, 0), (0, (y1 - y0) / c, .95 / c), [(0, 0), (ln, 0), (ln, c), (0, c)]); P.add(cubo(x0, x0 + ln, y1 - .06, y1, z, z + .98), "#46585a", "vidro")
                for x in np.linspace(x0, x0 + ln, 7): P.add(cubo(x - .03, x + .03, y1 - .08, y1 + .03, z, z + 1.0), FERRO, "ferro")
                for x in (x0, x0 + ln): F.poe(P, extr([(0, 0), (y1 - y0, 0), (y1 - y0, .95)], -.05, .05, .005), tom, "pedra", T(x, y0, z) @ base.base((0, 0, 0), (0, 1, 0), (0, 0, 1)))
                cume(P, (x0, y1, z + 1.02), (x0 + ln, y1, z + 1.02), .07)
            for q in range(1 + (i == 0)):
                m = P.marca(); P.add(revol([(.52, 0), (.52, .5), (.44, .6), (.32, 4.6), (.40, 4.7), (.40, 4.95), (.26, 4.95), (.26, 4.4)], 22), TIJ, "pedra")
                for hh in (1.6, 2.8, 4.0): P.add(revol([(.49 - hh * .034, hh), (.52 - hh * .034, hh + .05), (.49 - hh * .034, hh + .1)], 22, tampa=False), FERRO, "ferro")
                P.move(T(L / 2 - 1.0, W * .26 - q * 2.2, z), m)
            if not i: casa_escada(P, -L * .32, -W * .12, z, 1.4, 1.5); lanternim(P, -L * .3, W * .1, z + .02, 1.6, .9)
            caixa_madeira(P, L / 2 - 1.1 if i else -L * .34, -W * .3 if i else -W * .3, z, .55)
            cede(P, .04, .02)

    # ---------------------------------------------------------------- os grandes da cidade
    @peca("universidade", "universidade", "Universidade", "construcoes", medida=(11, 8.4), semente=981)
    def _(P):
        with pele("cthulhu", reb="#8a8674", ac="pedra", ripa=False, est="#6a6656", esq="#c9c2a8"):
            telhado_duas_aguas(P, 10.8, 3.2, 2.2, 3.5, y=2.2, cobre=ARD, oitao=PEDRA); cume(P, (-5.4, 2.2, 3.55), (5.4, 2.2, 3.55))
            for s in (-1, 1): telhado_duas_aguas(P, 5.0, 3.0, 2.2, 3.4, x=s * 3.85, y=-1.5, eixo="y", cobre=ARD, oitao=PEDRA); cume(P, (s * 3.85, -4.0, 3.45), (s * 3.85, 2.0, 3.45)); chamine(P, s * 2.6, 2.9, 2.6, 4.2)
        corpo_pol(P, ret(-1.2, 1.2, -.7, 1.7), 5.0, "#847d6c", portas=(0,), alta=.2, pocas=0, pedra=True)
        m = P.marca(); telhado_quatro_aguas(P, 2.3, 2.3, 5.25, 7.1, 1.15, cobre=ARD); P.move(T(0, .5, 0), m); P.add(cil(.5, .06, 28), "#d8d0b4", "pintura", T(0, -.78, 4.5) @ Rx(1.571)); P.add(cubo(-.02, .02, -.88, -.84, 4.5, 4.85), FERRO, "ferro"); P.add(cubo(0, .26, -.88, -.84, 4.48, 4.52), FERRO, "ferro")
        P.add(extr([(-2.3, -3.9), (-.8, -4.0), (1.0, -3.85), (2.3, -3.95), (2.25, -.8), (-2.3, -.75)], 0, .04, .01), "#566246", "terra", var=.1)
        for _k in range(9): m = P.marca(); capim(P, 26, .42, .10, ["#5a6a48", "#667752", "#6f7448"], .05, .6); P.move(T(P.r.uniform(-1.9, 1.9), P.r.uniform(-3.5, -1.1), .02), m)
        for _k in range(16): P.add(caixa(P.r.uniform(.32, .5), .2, .03, .01), PEDRA, "pedra_musgo", T(P.r.normal(0, .06), -3.95 + _k * .21, .05) @ Rz(P.r.normal(0, .12)))
        for s in (-1, 1): m = P.marca(); tufo(P, (s * 1.55, -3.1, .55), .55, ["#59603e", "#66683f"][s > 0], (.14, .07), "oval", 160, .7, .4); galho(P, (s * 1.55, -3.1, 0), (s * 1.55, -3.1, .5), .07, .04, "#4a443a")
        m = P.marca(); P.add(revol([(.35, 0), (.35, .5), (.28, .55), (.12, 1.0), (.16, 1.25), (.10, 1.5), (.001, 1.6)], 16), C.BRONZE, "ferro"); P.move(T(0, -2.4, 0), m)

    @peca("prefeitura", "prefeitura", "Prefeitura", "construcoes", medida=(8.6, 7.4), semente=982)
    def _(P):
        pol = [(-4.0, -1.7), (-1.9, -1.7), (-1.9, -2.3), (1.9, -2.3), (1.9, -1.7), (4.0, -1.7), (4.0, 3.2), (-4.0, 3.2)]
        corpo_pol(P, pol, 2.9, "#958e7c", portas=(2,), pocas=2, pedra=True)
        corpo_pol(P, ret(-1.0, 1.0, -.6, 1.4), 4.9, "#8d8676", alta=.16, pocas=0, pedra=True)
        P.add(revol([(1.02, 0), (.95, .4), (.62, .9), (.2, 1.15), (.001, 1.2)], 28), C.BRONZE, "ferro", T(0, .4, 5.0)); P.add(cil(.04, .9, 8), FERRO, "ferro", T(0, .4, 6.1))
        for k in range(8): a = k / 8 * TAU; viga(P, (math.cos(a) * 1.0, .4 + math.sin(a) * 1.0, 5.05), (0, .4, 6.2), .05, .05, CUME, "ferro", 0)
        P.add(cil(.45, .08, 28), "#d8d0b4", "pintura", T(0, -.68, 4.3) @ Rx(1.571)); P.add(cubo(-.02, .02, -.82, -.77, 4.3, 4.62), FERRO, "ferro"); P.add(cubo(-.22, 0, -.82, -.77, 4.28, 4.32), FERRO, "ferro")
        for x in np.linspace(-1.6, 1.6, 4): P.add(revol([(.2, 0), (.2, .12), (.14, .16), (.12, 2.2), (.18, 2.3), (.18, 2.45)], 16), PEDRA, "pedra", T(x, -3.0, .22))
        P.add(cubo(-2.0, 2.0, -3.3, -2.2, 2.62, 2.86), PEDRA, "pedra")
        for s in (-1, 1): C.ard(.02)(P, (s * 2.05, -2.3 + (s < 0) * -1.05 + (s > 0) * 0, 2.86), (0, -s, 0), (-s * .925, 0, .38), [(0, 0), (1.05, 0), (1.05, 2.2), (0, 2.2)])
        cume(P, (0, -3.36, 3.7), (0, -2.25, 3.7), .1); F.poe(P, extr([(-2.0, 0), (2.0, 0), (0, .82)], -.05, .05, .003), PEDRA, "pedra", T(0, -3.3, 2.86) @ Rx(math.pi / 2))
        for k in range(3): P.add(cubo(-2.2 - k * .12, 2.2 + k * .12, -3.4 - k * .16, -2.3, 0, .24 - k * .08), PEDRA, "pedra")
        for s in (-1, 1): chamine(P, s * 3.6, 2.2, 2.6, 3.9); lanternim(P, s * 2.6, .7, 2.92, 1.4, .9)
        cede(P, .03, .012)

    @peca("banco", "banco", "Banco", "construcoes", medida=(5.8, 5.8), semente=983)
    def _(P):
        pol = [(-2.7, -2.0), (2.7, -2.0), (2.7, 2.2), (1.8, 2.9), (-1.8, 2.9), (-2.7, 2.2)]; a = 2.7
        corpo_pol(P, pol, a, "#a09985", alta=.32, pedra=True, andar=1.25)
        for x in np.linspace(-2.1, 2.1, 4):
            P.add(revol([(.24, 0), (.24, .14), (.18, .2), (.15, 2.15), (.22, 2.28), (.22, 2.44)], 16), PEDRA, "pedra", T(x, -2.52, .16))
        P.add(cubo(-2.5, 2.5, -2.8, -1.95, 2.58, 2.94), PEDRA, "pedra"); F.poe(P, extr([(-2.5, 0), (2.5, 0), (0, .95)], -.09, .09, .004), PEDRA, "pedra", T(0, -2.7, 2.94) @ Rx(math.pi / 2))
        for s in (-1, 1): viga(P, (s * 2.56, -2.7, 2.98), (0, -2.7, 3.94), .42, .1, CUME, "ferro", 0)
        P.add(cil(.26, .1, 22), "#b08c3e", "ferro", T(0, -2.76, 3.3) @ Rx(1.571))
        for k in range(3): P.add(cubo(-2.5 - k * .08, 2.5 + k * .08, -3.0 - k * .14, -2.0, 0, .2 - k * .065), PEDRA, "pedra")
        P.add(revol([(1.15, 0), (1.15, .28), (1.0, .34)], 8), PEDRA, "pedra", T(0, .7, a)); P.add(revol([(.98, .34), (.82, .66), (.5, .92), (.14, 1.05), (.001, 1.08)], 8), C.BRONZE, "ferro", T(0, .7, a))
        for k in range(8): an = k / 8 * TAU; viga(P, (math.cos(an) * .98, .7 + math.sin(an) * .98, a + .36), (0, .7, a + 1.1), .06, .05, CUME, "ferro", 0)
        chamine(P, -2.4, 1.4, a - .2, a + .8); chamine(P, 2.4, 1.4, a - .2, a + .8); cede(P, .025, .01)

    @peca("hotel", "hotel", "Hotel", "construcoes", medida=(7.6, 7.0), semente=984)
    def _(P):
        a = 3.6
        for k, p0, p1, l, M in arestas(ret(-3.6, 3.6, -2.2, 1.4)): parede(P, M, l, a, TIJ[2], porta=(k == 0))
        P.add(cubo(-3.7, 3.7, -2.3, 1.5, a - .08, a + .04), PEDRA, "pedra"); mansarda_toda(P, 0, -.4, 7.2, 3.6, a + .02, a + 1.3, .6, 4)
        corpo_pol(P, ret(.6, 3.4, 1.35, 3.1), 2.3, TIJ[0]); escada_ferro(P, T(-1.6, -2.2, 0), a, -1.0); caixa_madeira(P, -1.8, .2, a + 1.3, .55)
        for x in (-3.0, 3.0): chamine(P, x, -.4, a + .4, a + 2.0, .4, .7)
        C.varanda(P, -1.5, 1.5, -3.25, -2.15, .95, 1.3, 4); letreiro_alto(P, 2.2, -2.2, 1.3, "#2f3a36", 2.1)
        for x in np.linspace(-1.35, 1.35, 8): P.add(bola(.05, sub=1).t(T(x, -3.3, .9)), "#ffd98a", "luz", brilho=.9)
        cede(P, .045, .022)

    @peca("cinema", "cinema", "Cinema", "construcoes", medida=(6.0, 7.4), semente=985)
    def _(P):
        pol = [(-2.8, -2.6), (2.8, -2.6), (2.8, 3.2), (-2.8, 3.2)]; a = 2.8
        for k, p0, p1, l, M in arestas(pol): parede(P, M, l, a, TIJ[3], porta=(k == 0))
        manta(P, pol, a + .02, 2); platibanda(P, pol, a, TIJ[3]); frontao(P, 0, -2.62, 5.0, a, "#94897a", "curva")
        for x in (-2.55, 2.55): F.poe(P, F.cx(x - .26, x + .26, -2.82, -2.45, 0, a + .75), "#94897a", "pedra", T()); P.add(revol([(.3, 0), (.24, .24), (.001, .42)], 8), C.BRONZE, "ferro", T(x, -2.64, a + .75))
        F.poe(P, F.cx(-2.1, 2.1, -3.55, -2.6, 1.05, 1.34), "#5a2f2a", "pintura", T()); F.poe(P, F.cx(-1.85, 1.85, -3.6, -3.55, 1.09, 1.30), "#e8dcb8", "pintura", T())
        for x in np.linspace(-1.6, 1.6, 9): P.add(cubo(x - .09, x + .09, -3.62, -3.6, 1.15, 1.25), "#33302a", "pintura")
        for x in np.linspace(-2.05, 2.05, 15): P.add(bola(.045, sub=1).t(T(x, -3.56, 1.37)), "#ffd98a", "luz", brilho=.9)
        for y in np.linspace(-3.45, -2.75, 4):
            for x in (-2.12, 2.12): P.add(bola(.045, sub=1).t(T(x, y, 1.37)), "#ffd98a", "luz", brilho=.9)
        letreiro_alto(P, 0, -2.78, 1.5, "#5a2f2a", 2.6)
        ARD(P, (-2.45, -1.1, a + .12), (1, 0, 0), (0, .943, .333), [(0, 0), (4.9, 0), (4.9, 1.9), (0, 1.9)]); ARD(P, (2.45, 2.48, a + .12), (-1, 0, 0), (0, -.943, .333), [(0, 0), (4.9, 0), (4.9, 1.9), (0, 1.9)]); cume(P, (-2.45, .69, a + .8), (2.45, .69, a + .8), .11)
        for x in (-2.48, 2.48): F.poe(P, extr([(-1.8, 0), (1.8, 0), (0, .66)], -.06, .06, .003), TIJ[3], "pedra", T(x, .69, a) @ base.base((0, 0, 0), (0, 1, 0), (0, 0, 1)))
        casa_escada(P, -1.8, -1.6, a); chamine(P, 2.5, 2.2, a - .2, a + 1.0); duto(P, [(1.8, -1.7, a + .14), (1.0, -1.7, a + .14), (1.0, -1.05, a + .14)], .24, .2, "#6d6f6a", "chapa"); cede(P, .03, .015)

    @peca("igreja_2", "igreja", "Igreja", "construcoes", medida=(5.4, 8.8), semente=986)
    def _(P):
        with pele("cthulhu", reb="#a9aca0", esq="#d8d4c0", vid="#5a5a3c"): telhado_duas_aguas(P, 6.4, 3.8, 2.1, 3.8, y=.8, eixo="y", cobre=ARD, oitao=["#a9aca0"])
        cume(P, (0, -2.4, 3.85), (0, 4.0, 3.85)); J = dict(F.JEITO["cthulhu"], reb="#a9aca0", esq="#d8d4c0")
        F.volta(P, T(0, -2.9, 0), 1.7, 1.7, 3.0, J); F.volta(P, T(0, -2.9, 3.0), 1.5, 1.5, 1.7, J, porta=False)
        for z in (3.0, 4.7): P.add(cubo(-.95, .95, -3.85, -1.95, z - .08, z + .06), OSSO, "madeira")
        for x in (-.55, .55):
            for y in (-3.45, -2.35): P.add(cubo(x - .07, x + .07, y - .07, y + .07, 4.75, 5.65), OSSO, "madeira")
        P.add(revol([(.26, 0), (.22, .24), (.30, .42), (.001, .45)], 14), C.BRONZE, "ferro", T(0, -2.9, 5.05)); P.add(cubo(-.72, .72, -3.62, -2.18, 5.62, 5.76), OSSO, "madeira")
        m = P.marca(); telhado_quatro_aguas(P, 1.45, 1.45, 5.75, 8.2, .72, cobre=ARD); P.move(T(0, -2.9, 0), m); viga(P, (0, -2.9, 8.1), (.06, -2.9, 8.8), .06, .06, FERRO, "ferro", 0); viga(P, (-.2, -2.9, 8.55), (.3, -2.9, 8.55), .05, .05, FERRO, "ferro", 0)
        corpo_pol(P, ret(1.6, 2.7, 1.6, 3.6), 1.35, "#9a9d92", alta=.14, pocas=0)
        for k in range(9):
            x = -2.55 + P.r.normal(0, .12); y = -1.6 + k * .62; P.add(caixa(.34, .12, P.r.uniform(.4, .62), .04), PEDRA, "pedra_musgo", T(x, y, 0) @ Rz(P.r.normal(0, .3)) @ Ry(P.r.normal(0, .14)))
        for k in range(3): P.add(cubo(-.6 - k * .1, .6 + k * .1, -4.0 - k * .14, -3.7, 0, .22 - k * .07), PEDRA, "pedra")
        cede(P, .10, .045)

    @peca("delegacia", "delegacia", "Delegacia", "construcoes", medida=(5.4, 5.0), semente=987)
    def _(P):
        pol = [(-2.6, -1.9), (2.6, -1.9), (2.6, 2.4), (-.4, 2.4), (-.4, 1.4), (-2.6, 1.4)]; a = 2.3
        corpo_pol(P, pol, a, "#8c8778", portas=(0,), alta=.34, pedra=True); frontao(P, 0, -1.9, 2.4, a, "#8c8778", "escada")
        for x in (-.55, .55): P.add(cil(.035, 1.0, 8), FERRO, "ferro", T(x, -2.2, 0)); P.add(bola(.12, sub=2).t(T(x, -2.2, 1.1)), "#7fb8e0", "luz", brilho=.9)
        casa_escada(P, 1.5, 1.2, a); lanternim(P, -.9, -.2, a + .02, 1.4, .9); chamine(P, -2.3, .5, a - .2, a + .8); chamine(P, 2.3, -.6, a - .2, a + .7); cede(P, .03, .015)

    @peca("jornal", "jornal", "Jornal", "construcoes", medida=(5.2, 5.4), semente=988)
    def _(P):
        pol = [(-2.5, -2.4), (2.5, -2.4), (2.5, 2.4), (-2.5, 2.4)]; a = 2.6
        corpo_pol(P, pol, a, TIJ[0], lojas=(0,), portas=(1,)); frontao(P, 0, -2.4, 4.4, a, TIJ[0], "curva")
        for y in (-.9, .6): lanternim(P, -.5, y, a + .02, 2.6, 1.0)
        caixa_madeira(P, 1.5, 1.4, a, .5); chamine(P, -2.2, 1.6, a - .2, a + .9); F.poe(P, F.cx(-1.6, 1.6, -2.56, -2.46, a + .02, a + .34), "#2f3a36", "pintura", T())
        for x in np.linspace(-1.3, 1.3, 7): P.add(cubo(x - .11, x + .11, -2.59, -2.56, a + .09, a + .27), "#d8cca4", "pintura")
        cede(P, .04, .02)

    @peca("bar_porto", "bar_porto", "Bar do porto", "construcoes", medida=(4.6, 5.0), semente=989)
    def _(P):
        with pele("cthulhu", reb="#5f6a66", esq="#b9b29c", vid="#c8954e"): telhado_gambrel(P, 4.2, 4.0, 1.5, 2.35, 2.95, eixo="y", cobre=C.ripa, oitao=C.CINZA, q=.3)
        cume(P, (0, -2.1, 3.0), (0, 2.1, 3.0)); C.chamine_t(P, 1.0, .9, 3.4, .45, .45); C.varanda(P, -2.0, 2.0, -2.75, -1.9, .95, 1.35, 4); C.buraco(P, -.9, .7, .4, .4, 1.4)
        F.poe(P, F.cx(-.8, .8, -2.86, -2.76, 1.0, 1.28), "#4a2f2a", "pintura", T()); P.add(bola(.09, sub=2).t(T(1.7, -2.8, .78)), "#ffd98a", "luz", brilho=.9)
        for k, x in enumerate((-1.7, -1.35, 1.35)): (barril_)(P, x, -2.45, 0, .42)
        cede(P, .22, .12)

    @peca("asilo", "asilo", "Asilo", "construcoes", medida=(9.4, 7.0), semente=990)
    def _(P):
        a = 2.8
        for x0, x1, y0, y1 in ((-4.5, -2.0, -3.3, 2.0), (2.0, 4.5, -3.3, 2.0), (-2.05, 2.05, -1.0, 2.0)):
            for k, p0, p1, l, M in arestas(ret(x0, x1, y0, y1)): parede(P, M, l, a, TIJ[1], porta=(k == 0 and x0 > -3 and x0 < 0))
            mansarda_toda(P, (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, a, a + 1.0, .5, 2 if x1 - x0 < 3 else 3)
        for x in (-4.2, -2.3, 2.3, 4.2): chamine(P, x, .4, a + .3, a + 1.75, .34, .5, 2)
        corpo_pol(P, ret(-.8, .8, -1.5, .1), a + 1.5, TIJ[3], portas=(0,), alta=.18, pocas=0); m = P.marca(); telhado_quatro_aguas(P, 1.7, 1.7, a + 1.7, a + 2.9, .84, cobre=ARD); P.move(T(0, -.7, 0), m)
        for x in np.arange(-1.9, 2.0, .2): P.add(cubo(x - .02, x + .02, -3.22, -3.18, 0, .72), FERRO, "ferro")
        P.add(cubo(-2.0, 2.0, -3.23, -3.17, .6, .66), FERRO, "ferro"); cede(P, .035, .016)

    @peca("estacao", "estacao", "Estação de trem", "construcoes", medida=(10, 6), semente=991)
    def _(P):
        with pele("cthulhu", reb=TIJ[0], ac="pedra", ripa=False, por="#4a4238"): telhado_duas_aguas(P, 7.0, 2.8, 1.8, 3.0, y=.9, cobre=ARD, oitao=TIJ)
        cume(P, (-3.5, .9, 3.05), (3.5, .9, 3.05)); corpo_pol(P, ret(2.9, 4.6, -.4, 2.5), 3.4, TIJ[2], alta=.2, pocas=0)
        m = P.marca(); telhado_quatro_aguas(P, 2.0, 3.2, 3.6, 4.8, 1.3, cobre=ARD); P.move(T(3.75, 1.05, 0), m)
        C.varanda(P, -4.6, 2.9, -2.3, -.4, 1.2, 1.75, 8); tabuas(P, -4.8, 4.8, -3.0, -1.6, 0, .26, .08, C.PODRE, "madeira_velha", eixo="y")
        for x in (-2.4, 1.0): chamine(P, x, 1.6, 2.4, 3.55, .34, .46, 2)
        for x in (-3.4, -1.0, 1.4): caixote_(P, x, -2.6, .08, .34)
        cede(P, .06, .03)

# ================================================================ cyberpunk
def cyberpunk(peca):
    import metropole_cyber; metropole_cyber.registra(peca)   # receitas em metropole_cyber.py (T-078)

FAZ = dict(moderno=moderno, cthulhu=cthulhu, cyberpunk=cyberpunk)
def registra(cen):
    import importlib; importlib.import_module("receitas_" + cen); base.LISTA.clear(); FAZ[cen](base.peca)
