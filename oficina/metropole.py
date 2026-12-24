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
def cthulhu(peca):
    import receitas_cthulhu as C
    TIJ = ["#7d4a3c", "#6e4136", "#8a5444", "#613a31"]; BREU = ["#4a4b4a", "#424342", "#535452"]; PEDRA = ["#a39c8a", "#968f7e", "#aea894"]; FERRO = "#3a3e40"; ARD = C.ard(.03)
    def caixa_madeira(P, x, y, z, R=.62):
        """Caixa d'água de tábua sobre pernas: a marca do alto das cidades dos anos vinte."""
        [viga(P, (x + sx * R * .7, y + sy * R * .7, z), (x + sx * R * .55, y + sy * R * .55, z + .8), .09, .09, C.PODRE, "madeira_velha", 0) for sx in (-1, 1) for sy in (-1, 1)]
        P.add(cil(R * 1.02, .08, 26), C.PODRE, "madeira_velha", T(x, y, z + .8)); P.add(revol([(R, .88), (R * .97, 1.85)], 26), C.CINZA, "madeira_velha", T(x, y, z)); m = P.marca(); cone_telhas(P, R * 1.12, z + 1.82, z + 2.35, .26, .28, "ardosia", C.ARD, C.A_M); P.move(T(x, y, 0), m); [P.add(revol([(R * 1.01, h), (R * 1.03, h + .03), (R * 1.01, h + .06)], 26, tampa=False), FERRO, "ferro", T(x, y, z)) for h in (1.0, 1.3, 1.6)]
    def escada_ferro(P, x, y, a, h=.66):
        for k in range(1, int(a / h)):
            z = k * h + .12; P.add(cubo(x - .75, x + .75, y - .42, y, z, z + .04), FERRO, "ferro"); [viga(P, (x - .75, y - .40, z + q), (x + .75, y - .40, z + q), .025, .025, FERRO, "ferro", 0) for q in (.16, .30)]; s = 1 if k % 2 else -1; viga(P, (x - .5 * s, y - .22, z), (x + .5 * s, y - .22, z - h + .04), .22, .03, FERRO, "ferro", 0)
    def tijolo(P, L, W, a, i=0, x=0, y=0, z0=0, tom=None, borda=None):
        with pele("cthulhu", reb=tom or TIJ[i % 4], ac="pedra", ripa=False, est="#8f8674", esq="#b9b29c"): return laje(P, L, W, a, BREU, borda or ["#8f8674"], .22, .22, 1.3, x=x, y=y, z0=z0, acab="concreto", junta="#2f302f")
    for i, (L, W, a) in enumerate(((6.4, 6.0, 3.7), (7.2, 5.6, 4.4), (5.6, 6.2, 3.1))):
        @peca("predio_tijolo_%d" % (i + 1), "predio_tijolo", "Prédio de tijolo", "construcoes", medida=(L + .3, W + .5))
        def _(P, i=i, L=L, W=W, a=a):
            z = tijolo(P, L, W, a, i); P.add(cubo(-L / 2 - .12, L / 2 + .12, -W / 2 - .16, -W / 2 + .1, a - .28, a - .06), PEDRA, "pedra"); caixa_madeira(P, [-L * .26, L * .24, -L * .2][i], W * .2, z)
            casinha(P, [L * .22, -L * .22, L * .22][i], W * .22, z, 1.1, 1.2, .6, TIJ, None, acab="pedra"); C.chamine_t(P, L * .36, -W * .26, a + .9, .5, .5); C.chamine_t(P, -L * .36, -W * .28, a + .8, .45, .45); claraboia(P, 0, -W * .16, z, 1.3, .9, None, nx=3, quadro=[FERRO]); escada_ferro(P, L * .22, -W / 2, a); letreiro(P, -L * .18, -W / 2 - .02, .98, L * .44, .28, ["#2f3a36", "#4a2f2a", "#33302a"][i], "#c9b98a")
            if i == 2: varal(P, (-L * .36, W * .0), (L * .1, W * .02), z + .5, 5, ("#8a8474", "#a89f8a", "#6a7468"))
    for i, (L, W, a) in enumerate(((3.8, 4.6, 2.2), (4.2, 4.6, 2.6), (3.6, 4.8, 2.4), (4.4, 4.8, 2.2))):
        @peca("sobrado_tijolo_%d" % (i + 1), "sobrado_tijolo", "Sobrado de tijolo", "construcoes", medida=(L, W + .5))
        def _(P, i=i, L=L, W=W, a=a):
            if i % 2:
                z = tijolo(P, L, W, a, i); C.chamine_t(P, L * .34, W * .2, a + .8, .5, .5); C.chamine_t(P, -L * .34, W * .2, a + .7, .45, .45); claraboia(P, 0, -W * .1, z, .9, .8, None, nx=2, quadro=[FERRO]); casinha(P, 0, W * .3, z, .8, .8, .45, TIJ, None, acab="pedra"); P.add(cubo(-L / 2 - .06, L / 2 + .06, -W / 2 - .12, -W / 2 + .1, a - .26, a - .06), PEDRA, "pedra")
            else:
                with pele("cthulhu", reb=TIJ[i % 4], ac="pedra", ripa=False, esq="#b9b29c"): telhado_gambrel(P, L, W, a - .3, a + .5, a + .85, eixo="x", cobre=ARD, oitao=TIJ, q=.28)
                C.cume(P, (-L / 2, 0, a + .9), (L / 2, 0, a + .9)); C.chamine_t(P, L * .36, .7, a + 1.4, .5, .5); [C.mansarda(P, x, -W * .3, .7, .8, a + .1, a + .5) for x in (-L * .22, L * .22)]
            for k in range(3): P.add(cubo(-.45, .45, -W / 2 - .16 - .14 * k, -W / 2 + .05, 0, .30 - k * .09), PEDRA, "pedra")
    for i, (L, W) in enumerate(((3.6, 3.9), (3.2, 4.2), (4.2, 3.7))):
        @peca("casa_torta_%d" % (i + 1), "casa_torta", "Casa torta", "construcoes", medida=(L, W))
        def _(P, i=i, L=L, W=W):
            eixo = "xyx"[i]; A, B = (L, W) if eixo == "x" else (W, L)
            with pele("cthulhu", reb=["#6f7468", "#7a6e60", "#5f6a6a"][i]): telhado_gambrel(P, A, B, 1.55, 2.4, 2.95, eixo=eixo, cobre=C.ard(.07) if i != 1 else C.ripa, oitao=C.CINZA, q=.3)
            C.cume(P, *(((-L / 2, 0, 3.0), (L / 2, 0, 3.0)) if eixo == "x" else ((0, -W / 2, 3.0), (0, W / 2, 3.0)))); C.chamine_t(P, L * .26, W * .16, 3.5, .5, .45)
            if i != 1: C.mansarda(P, -L * .18, -W * .28, .8, .8, 2.1, 2.5)
            C.buraco(P, -L * .28, W * .22, .45, .4, 1.4); cede(P, .34, .20)
    for i, (L, W) in enumerate(((7.4, 5.2), (6.4, 6.0))):
        @peca("armazem_cais_%d" % (i + 1), "armazem_cais", "Armazém do cais", "construcoes", medida=(L, W))
        def _(P, i=i, L=L, W=W):
            with pele("cthulhu", reb=TIJ[1 + i], ac="pedra", ripa=False, por="#4a4238"): telhado_duas_aguas(P, L, W, 1.9, 3.1, cobre=C.ard(.05) if i else C.ripa, oitao=TIJ); 
            C.cume(P, (-L / 2, 0, 3.14), (L / 2, 0, 3.14)); [(P.add(cubo(x - .7, x + .7, -W / 2 + .14, -W / 2 + .27, 0, 1.4), C.PODRE, "madeira_velha"), viga(P, (x - .7, -W / 2 + .12, .1), (x + .7, -W / 2 + .12, 1.3), .10, .05, C.CINZA, "madeira_velha", 0)) for x in (-L * .24, L * .24)]
            viga(P, (0, -W / 2 + .4, 2.5), (0, -W / 2 - .3, 2.5), .14, .14, C.PODRE, "madeira_velha"); C.corda if False else None; [C.boia(P, x, -W / 2 + .1, 1.7) for x in (-L * .4, L * .4)]
            for x in (-L * .25, L * .2): m = P.marca(); claraboia(P, 0, 0, 0, 1.2, .8, None, nx=3, quadro=C.CINZA); P.move(T(x, -W * .24, 2.52) @ Rx(math.atan2(1.2, W / 2)), m)
            cede(P, .12, .05)
    for i, (L, W, n) in enumerate(((9.0, 6.6, 3), (7.6, 7.2, 3))):
        @peca("fabrica_%d" % (i + 1), "fabrica", "Fábrica", "construcoes", medida=(L, W))
        def _(P, i=i, L=L, W=W, n=n):
            z = tijolo(P, L, W, 1.9, i + 1); h = W / n
            for k in range(n):                          # telhado em dentes de serra, com vidro virado para trás
                y0 = -W / 2 + k * h + .12; y1 = y0 + h - .2; ln = L - (3.0 if i else 2.4); x0 = -L / 2 + .25; c = math.hypot(y1 - y0, .95)
                C.ripa(P, (x0, y0, z), (1, 0, 0), (0, (y1 - y0) / c, .95 / c), [(0, 0), (ln, 0), (ln, c), (0, c)]); P.add(cubo(x0, x0 + ln, y1 - .06, y1, z, z + .93), "#5a6a68", "vidro"); [P.add(cubo(x - .03, x + .03, y1 - .08, y1 + .03, z, z + .95), FERRO, "ferro") for x in np.linspace(x0, x0 + ln, 9)]
                for x in (x0, x0 + ln): P.add(extr([(0, 0), (y1 - y0, 0), (y1 - y0, .95)], -.05, .05, .005), TIJ, "pedra", T(x, y0, z) @ base.base((0, 0, 0), (0, 1, 0), (0, 0, 1)))
            for q in range(1 + (i == 0)): m = P.marca(); P.add(revol([(.52, 0), (.52, .5), (.44, .6), (.32, 4.6), (.40, 4.7), (.40, 4.95), (.26, 4.95), (.26, 4.4)], 22), TIJ, "pedra"); P.move(T(L / 2 - 1.0, W * .26 - q * 2.2, z), m)
            letreiro(P, -L * .1, -W / 2, 1.42, L * .5, .32, "#33302a", "#c9b98a"); ar(P, L / 2 - 1.1, -W * .34, z, 1.0, .9, .5, 0, ["#4a4b4a"], acab="ferro")
    @peca("universidade", "universidade", "Universidade", "construcoes", medida=(11, 8.4))
    def _(P):
        with pele("cthulhu", reb="#8a8674", ac="pedra", ripa=False, est="#6a6656", esq="#c9c2a8"):
            telhado_duas_aguas(P, 10.8, 3.2, 2.2, 3.5, y=2.2, cobre=ARD, oitao=PEDRA); C.cume(P, (-5.4, 2.2, 3.55), (5.4, 2.2, 3.55))
            for s in (-1, 1): telhado_duas_aguas(P, 5.0, 3.0, 2.2, 3.4, x=s * 3.85, y=-1.5, eixo="y", cobre=ARD, oitao=PEDRA); C.cume(P, (s * 3.85, -4.0, 3.45), (s * 3.85, 2.0, 3.45)); C.chamine_t(P, s * 2.6, 2.9, 3.9)
            laje(P, 2.2, 2.2, 5.2, BREU, PEDRA, .16, .2, 1.0, y=.5, acab="pedra", junta="#2f302f")
        m = P.marca(); telhado_quatro_aguas(P, 2.3, 2.3, 5.2, 7.0, 1.15, cobre=ARD); P.move(T(0, .5, 0), m); P.add(cil(.5, .06, 28), "#d8d0b4", "pintura", T(0, -.62, 4.5) @ Rx(1.571)); P.add(cubo(-.02, .02, -.72, -.68, 4.5, 4.85), FERRO, "ferro"); P.add(cubo(0, .26, -.72, -.68, 4.48, 4.52), FERRO, "ferro")
        P.add(cubo(-2.2, 2.2, -3.9, -.7, 0, .04), "#5a6a48", "terra"); capim(P, 200, 1.7, .14, ["#5a6a48", "#667752"], .05, .6); P.add(cubo(-.4, .4, -4.0, -.6, .02, .07), PEDRA, "pedra"); m = P.marca(); P.add(revol([(.35, 0), (.35, .5), (.28, .55), (.12, 1.0), (.16, 1.25), (.10, 1.5), (.001, 1.6)], 16), C.BRONZE, "ferro"); P.move(T(0, -2.4, 0), m)
    @peca("prefeitura", "prefeitura", "Prefeitura", "construcoes", medida=(8.4, 7.2))
    def _(P):
        z = tijolo(P, 8.0, 5.0, 3.2, 0, y=.8, tom="#a39c8a", borda=PEDRA)
        with pele("cthulhu", reb="#a39c8a", ac="pedra", ripa=False): laje(P, 1.9, 1.9, 5.4, BREU, PEDRA, .14, .16, 1.0, y=.2, z0=z - .1, acab="pedra", junta="#2f302f")
        P.add(revol([(1.02, 0), (.95, .4), (.62, .9), (.2, 1.15), (.001, 1.2)], 28), C.BRONZE, "ferro", T(0, .2, 5.4)); P.add(cil(.04, .9, 8), FERRO, "ferro", T(0, .2, 6.5)); P.add(cil(.5, .06, 28), "#d8d0b4", "pintura", T(0, -.77, 4.6) @ Rx(1.571)); P.add(cubo(-.02, .02, -.87, -.83, 4.6, 4.95), FERRO, "ferro"); P.add(cubo(-.24, 0, -.87, -.83, 4.58, 4.62), FERRO, "ferro")
        [P.add(revol([(.22, 0), (.22, .14), (.16, .18), (.14, 2.3), (.2, 2.4), (.2, 2.55)], 18), PEDRA, "pedra", T(x, -2.7, .25)) for x in np.linspace(-1.9, 1.9, 5)]; P.add(cubo(-2.3, 2.3, -3.0, -1.6, 2.8, 3.05), PEDRA, "pedra"); telhado_duas_aguas(P, 1.6, 4.7, 3.0, 3.6, y=-2.3, eixo="y", cobre=ARD, oitao=PEDRA, corpo=False); [P.add(cubo(-2.3 - k * .1, 2.3 + k * .1, -3.1 - k * .16, -1.7, 0, .25 - k * .08), PEDRA, "pedra") for k in range(3)]; [C.chamine_t(P, s * 3.2, 2.4, 4.0) for s in (-1, 1)]; [claraboia(P, s * 2.4, .4, z, 1.4, .9, None, nx=3, quadro=[FERRO]) for s in (-1, 1)]
    @peca("hotel", "hotel", "Hotel", "construcoes", medida=(7.6, 7.0))
    def _(P):
        z = tijolo(P, 7.4, 6.2, 4.6, 2); P.add(cubo(-3.85, 3.85, -3.25, -2.9, 4.2, 4.5), PEDRA, "pedra"); [viga(P, (x, .2, z), (x, .2, z + 1.2), .06, .06, FERRO, "ferro", 0) for x in (-1.8, 0, 1.8)]; [P.add(cubo(-1.7 + k * .9, -1.0 + k * .9, .12, .2, z + .55, z + 1.25), "#d8a24a", "luz", brilho=.5) for k in range(4)]; caixa_madeira(P, 2.3, 1.9, z); casinha(P, -2.2, 1.9, z, 1.3, 1.2, .7, TIJ, None, acab="pedra"); C.chamine_t(P, -3.1, -1.8, 5.5)
        P.add(cubo(-1.3, 1.3, -3.9, -3.1, 1.02, 1.14), "#5a2f2a", "pintura"); [P.add(cubo(x - .05, x + .05, -3.93, -3.89, 1.05, 1.11), "#ffd98a", "luz", brilho=.9) for x in np.linspace(-1.2, 1.2, 9)]; escada_ferro(P, 2.4, -3.1, 4.4)
    @peca("cinema", "cinema", "Cinema", "construcoes", medida=(6.2, 7.6))
    def _(P):
        z = tijolo(P, 6.0, 6.6, 2.7, 3, y=.4); P.add(cubo(-2.0, 2.0, -3.2, -2.8, 0, 4.1), ["#8f8674"], "pedra"); P.add(cubo(-2.6, 2.6, -4.0, -2.9, 1.12, 1.42), "#5a2f2a", "pintura"); letreiro(P, 0, -4.0, 1.14, 4.8, .26, "#e8dcb8", "#33302a"); [P.add(cubo(x - .05, x + .05, -4.04, -3.99, 1.10, 1.15), "#ffd98a", "luz", brilho=.9) for x in np.linspace(-2.5, 2.5, 17)]; P.add(cubo(-.35, .35, -3.5, -3.15, 1.6, 4.4), "#5a2f2a", "pintura"); [P.add(cubo(-.2, .2, -3.54, -3.5, 1.8 + k * .5, 2.15 + k * .5), "#ffcf7a", "luz", brilho=.8) for k in range(5)]; ar(P, 1.6, 2.2, z, 1.2, 1.0, .5, 0, ["#4a4b4a"], acab="ferro"); casinha(P, -1.7, 2.3, z, 1.1, 1.1, .6, TIJ, None, acab="pedra"); poca(P, .4, .2, z, .5, "#33383a")

# ================================================================ cyberpunk
def cyberpunk(peca):
    import receitas_cyberpunk as Y
    FERR, AZ = Y.FERR, Y.AZ; LUZ = [CIANO, MAGENTA, AMBAR, ACIDO, ROXO]
    for i, (W, H, a, c) in enumerate(((4.4, 5.0, 2.2, MAGENTA), (5.0, 5.0, 2.8, CIANO), (4.0, 4.8, 2.5, AMBAR), (4.8, 5.2, 2.0, ACIDO))):
        @peca("sobreloja_%d" % (i + 1), "sobreloja", "Loja com sobreloja", "construcoes", medida=(W + .1, H + .7))
        def _(P, i=i, W=W, H=H, a=a, c=c):
            with pele("cyberpunk", reb=["#4f4658", "#3f5058", "#5a4a42", "#46503f"][i]): z = laje(P, W, H, a, [ESC, AZ, ESC, FERR][i], ACO, .2, .16, 1.1)
            P.add(cubo(-W / 2 + .1, W / 2 - .1, -H / 2 - .62, -H / 2, 1.0, 1.07), ESC, "chapa"); neon(P, [(-W / 2 + .1, -H / 2 - .62, 1.03), (W / 2 - .1, -H / 2 - .62, 1.03)], .03, c); placa(P, 0, -H / 2 - .12, 1.36, W * .6, .5, 4, c, inc=1.2, sem=i); placa(P, W * .36, -H / 2 - .3, 1.7, .4, 1.1, 3, LUZ[(i + 1) % 5], vert=True, inc=1.2, sem=i + 3)
            ar(P, -W * .26, H * .26, z, 1.1, .8, .45, 2, FERR); ar(P, W * .2, H * .28, z, .9, .8, .45, 1, luz=LUZ[(i + 2) % 5]); duto(P, [(-W * .26, H * .1, z + .05), (-W * .26, -H * .2, z + .05), (W * .1, -H * .2, z + .05)], .3, .24)
            if i % 2: lona(P, -W * .05, W * .42, -H * .4, -H * .02, z + .6, ["#2f7f8c", "#a03f6e"][i // 2], .05); parabolica(P, -W * .34, -H * .34, z, .3)
            else: tanque(P, W * .28, -H * .24, z, .42, .6, FERR); cabos(P, [(-W * .4, -H * .4, z), (0, 0, z + .05), (W * .4, H * .1, z)], 3)
    for i, (W, H, a) in enumerate(((7.0, 6.4, 5.2), (6.2, 7.0, 6.2), (7.6, 6.0, 4.6))):
        @peca("colmeia_%d" % (i + 1), "colmeia", "Colmeia de apartamentos", "construcoes", medida=(W + .5, H + .8))
        def _(P, i=i, W=W, H=H, a=a):
            r = P.r
            with pele("cyberpunk", reb=["#5a5560", "#4a5a5e", "#60504a"][i]): z = laje(P, W, H, a, [ESC, FERR, AZ][i], FERR if i == 0 else ACO, .2, .2, 1.1)
            for s in (-1, 1):                              # cubículos, condensadoras e lonas pendurados na fachada
                for k in range(int(a / .66) - 1):
                    for x in np.arange(-W / 2 + .7, W / 2 - .4, 1.15):
                        if r.random() < .42: continue
                        zb = .86 + k * .66; d = r.uniform(.22, .42); y = s * H / 2; c = r.choice(["#6a4a40", "#4f6a70", "#5a6472", "#6a6250"]); P.add(cubo(x - .42, x + .42, min(y, y + s * d), max(y, y + s * d), zb, zb + .46), str(c), "chapa")
                        if r.random() < .5: P.add(cubo(x - .28, x + .28, *sorted((y + s * d, y + s * (d + .02))), zb + .12, zb + .36), str(r.choice(["#ffb95a", "#58e0f0", "#ffd9a0"])), "luz", brilho=.5)
            for k in range(3): x = -W * .3 + k * W * .3; cx(P, x, H * .2, z, 1.5, 1.5, .6, [FERR, ACO, AZ][k]); chapa_ondulada(P, x - .85, x + .85, H * .2 - .85, H * .2 + .85, z + .62, z + .74, [FERR, ["#5f7f86"], ACO][(k + i) % 3])
            varal(P, (-W * .4, -H * .1), (W * .1, -H * .14), z + .5, 7); lona(P, W * .1, W * .42, -H * .4, -H * .08, z + .55, ["#a03f6e", "#2f7f8c", "#b9822f"][i], .06); tanque(P, -W * .32, -H * .32, z, .5, .7, FERR); ar(P, -W * .06, -H * .34, z, 1.2, .8, .45, 2); mastro(P, W * .4, H * .4, z, .9)
            placa(P, -W * .28, -H / 2 - .3, a * .5, .6, 2.0, 5, LUZ[i], vert=True, inc=1.2, sem=i + 5)
    for i, (W, H, a, c) in enumerate(((6.4, 6.4, 8.2, CIANO), (6.0, 6.8, 9.4, MAGENTA), (6.8, 6.0, 7.2, AMBAR))):
        @peca("arranha_%d" % (i + 1), "arranha", "Arranha-céu", "construcoes", medida=(W + .5, H + .5))
        def _(P, i=i, W=W, H=H, a=a, c=c):
            with pele("cyberpunk", reb=["#38465c", "#453a58", "#4a4650"][i]):
                a1 = a * .62; z = laje(P, W, H, a1, AZ, ACO, .22, .2, 1.3); w2, h2 = W * .70, H * .70; z2 = laje(P, w2, h2, a * .86, AZ, ACO, .2, .18, 1.2, z0=z - .1); z3 = laje(P, w2 * .62, h2 * .62, a, ESC, ACO, .16, .16, 1.0, z0=z2 - .1)
            for (w, h, zz) in ((W, H, z), (w2, h2, z2), (w2 * .62, h2 * .62, z3)): neon(P, [(-w / 2, -h / 2, zz + .12), (w / 2, -h / 2, zz + .12), (w / 2, h / 2, zz + .12), (-w / 2, h / 2, zz + .12)], .04, c, True)
            [P.add(cubo(s * W / 2 - .06, s * W / 2 + .06, q * H / 2 - .06, q * H / 2 + .06, .1, a1), c, "luz", brilho=.55) for s in (-1, 1) for q in (-1, 1)]; [ar(P, x, y, z, .8, .6, .38, 1) for x, y in ((-W * .42, 0), (W * .42, 0))]; ar(P, 0, h2 * .4, z2, 1.0, .5, .35, 1); mastro(P, 0, 0, z3, 1.6, .3); placa(P, 0, -H / 2 - .1, a1 * .62, W * .62, 1.3, 4, LUZ[(i + 1) % 5], inc=1.45, sem=i + 8); P.add(cubo(-W / 2 - .25, W / 2 + .25, -H / 2 - .25, H / 2 + .25, 0, .1), ESC, "laje")
    for i, (L, W, c) in enumerate(((8.8, 6.4, ["#5a6472", "#4d5664"]), (8.0, 7.2, ["#6a4a40", "#5e4238"]))):
        @peca("hangar_%d" % (i + 1), "hangar", "Galpão industrial", "construcoes", medida=(L, W + .3))
        def _(P, i=i, L=L, W=W, c=c):
            z = laje(P, L, W, 2.1, ESC, FERR if i else ACO, .2, .16, 1.4); n = 4
            for k in range(n): x = -L / 2 + .2 + (L - .4) * k / n; chapa_ondulada(P, x + .03, x + (L - .4) / n - .03, -W * .42, W * .02, z + .02, z + .5, c, passo=.2); chapa_ondulada(P, x + .03, x + (L - .4) / n - .03, W * .02, W * .44, z + .5, z + .02, c, passo=.2)
            for x in (-L * .24, L * .24): P.add(cubo(x - 1.0, x + 1.0, -W / 2 - .06, -W / 2, 0, 1.5), ["#7a6a3a", "#3f4a58"][i], "chapa"); neon(P, [(x - 1.0, -W / 2 - .12, 1.56), (x + 1.0, -W / 2 - .12, 1.56)], .03, [AMBAR, CIANO][i])
            [P.add(revol([(.3, 0), (.3, .3), (.42, .4), (.36, .56), (.06, .62)], 18), ACO, "chapa", T(x, W * .02, z + .46)) for x in (-L * .3, 0, L * .3)]; placa(P, 0, -W / 2 - .1, 1.75, 1.8, .4, 4, [AMBAR, CIANO][i], inc=1.3, sem=i); cano(P, [(-L / 2 + .15, W * .46, z + .1), (L / 2 - .15, W * .46, z + .1)], .09, "#6f8a45")
    @peca("ponte", "ponte", "Ponte de aço", "construcoes", medida=(3.4, 5))
    def _(P):
        P.add(caixa(3.1, 5.0, .28, .02), ESC, "chapa"); P.add(caixa(2.5, 5.0, .03, .004), ["#3a3d48"], "concreto", T(0, 0, .27)); [P.add(cubo(-.05, .05, y - .3, y + .3, .30, .312), "#c9b45a", "pintura") for y in (-2.0, -.83, .83, 2.0)]
        for s in (-1, 1): P.add(cubo(s * 1.45 - .1, s * 1.45 + .1, -2.5, 2.5, .28, .46), ACO, "chapa"); [viga(P, (s * 1.45, y, .4), (s * 1.45, y, 1.0), .07, .07, ACO, "chapa", 0) for y in (-2.4, -1.2, 0, 1.2, 2.4)]; viga(P, (s * 1.45, -2.5, 1.0), (s * 1.45, 2.5, 1.0), .09, .08, ACO, "chapa", 0); [viga(P, (s * 1.45, y, .45), (s * 1.45, y + 1.2, .97), .05, .05, ESC, "chapa", 0) for y in (-2.4, -1.2, 0, 1.2)]; neon(P, [(s * 1.32, -2.5, .48), (s * 1.32, 2.5, .48)], .025, CIANO if s > 0 else MAGENTA)
    @peca("holograma", "holograma", "Holograma", "rua", medida=(2.6, 2.6))
    def _(P):
        P.add(revol([(1.28, 0), (1.28, .22), (1.1, .34), (.9, .34)], 36), ESC, "chapa"); P.add(cil(.88, .30, 36), "#1c2430", "liso"); [P.add(revol([(R, .345), (R + .05, .365), (R + .1, .345)], 40, tampa=False), CIANO, "luz", brilho=1.) for R in (.35, .72)]; t = np.linspace(0, 1, 60)
        for k in range(3): P.add(tubo(np.stack([np.cos(t * 9 + k * 2.09) * (.55 - .35 * t), np.sin(t * 9 + k * 2.09) * (.55 - .35 * t), .5 + t * 1.9], -1), .035, 7), [CIANO, MAGENTA, ROXO][k], "luz", brilho=.8)
        P.add(bola(.26, .26, .32).t(T(0, 0, 2.5)), "#bff6ff", "luz", brilho=.8); P.add(revol([(.5, 2.45), (.56, 2.5), (.5, 2.55)], 36, tampa=False), MAGENTA, "luz", brilho=1.)

FAZ = dict(moderno=moderno, cthulhu=cthulhu, cyberpunk=cyberpunk)
def registra(cen):
    import importlib; importlib.import_module("receitas_" + cen); base.LISTA.clear(); FAZ[cen](base.peca)
