# Peças das cidades grandes de D&D: lojas, templos, guildas, muralha, estátuas, bancas de feira e a tralha das ruas.
# receitas_dnd.py chama cidade.registra() no fim, para a ordem das peças antigas não mudar.
# Toda construção tem corpo inteiro (paredes, porta e janelas nos quatro lados): de cima só se vê o telhado, a 45 graus se vê o resto.
from formas import *
from objetos import *

BARRO = ["#ad5f38", "#9c5231", "#b86d42", "#8f4a2d", "#bd7c4b", "#86503a"]; VINHO = ["#8e4238", "#7d3830", "#9c5044", "#6f322c"]; AZUL = ["#5b7084", "#4e6275", "#6a8093", "#455768"]; COBRE = ["#5f8672", "#527764", "#6f9882", "#476a59"]
ROXO = ["#6f567f", "#604a70", "#7e658e", "#533f63"]; OCRE = ["#b98d4c", "#a87c40", "#c79d5c", "#977038"]; CINZA = ["#77797a", "#686b6e", "#868889", "#5c6064", "#7d7f78"]; TABUINHA = ["#8a7355", "#7a6449", "#96805f", "#6c5942"]; PALHA = ["#c79c55", "#b78a48", "#d4ae68", "#a67a3e"]
REBOCO = ["#dcc9a0", "#d2bd92", "#e3d3ae"]; MARMORE = ["#ddd6c6", "#cfc7b5", "#e6e0d2"]; BRONZE = ["#6f8f7c", "#5f7f6d", "#7f9c86"]; COBREV = ["#8a6a3c", "#7a5c32", "#9a7a48"]; VIDRO = "#e8c37a"

def tl(tons, tipo="escama", acab="telha", a=.34, b=.36, **k): return lambda P, o, u, v, pol: telhas(P, o, u, v, pol, a, b, tipo, tons, acab, **k)
def pl(P, o, u, v, pol): palha(P, o, u, v, pol, PALHA)
def lado(P, i, L, W, fn):
    """Desenha uma face olhando para -y e leva para um dos quatro lados. fn(comprimento)."""
    m = P.marca(); fn(L if i % 2 == 0 else W); P.move(Rz(i * math.pi / 2) @ T(0, -(W if i % 2 == 0 else L) / 2, 0), m)
def vao(P, x, z, w=.42, h=.46, arco=False, folha="#6b7f5a", luz=False):
    """Janela com caixilho, peitoril e folhas abertas."""
    P.add(caixa(w, .07, h, .01), VIDRO if luz else "#5f7f88", "vidro", T(x, -.02, z)); viga(P, (x - w / 2 - .06, -.05, z), (x + w / 2 + .06, -.05, z), .12, .07, MAD, onda=0); viga(P, (x - w / 2 - .04, -.05, z + h), (x + w / 2 + .04, -.05, z + h), .08, .07, MAD, onda=0)
    for k in (-.5, 0, .5): P.add(caixa(.045, .08, h, .008), MAD, "madeira", T(x + k * w, -.04, z))
    if folha: [P.add(caixa(w * .48, .04, h * .96, .01), folha, "madeira", T(x + s * w * .80, -.05, z + .01) @ Rz(s * .16)) for s in (-1, 1)]
def porta_(P, x, h=.86, w=.62, cor=MADC, pedra_=True):
    for i in range(4): P.add(caixa(w / 4 * .95, .08, h, .012), cor, "madeira", T(x - w / 2 + (i + .5) * w / 4, -.05, .02), .14)
    for z in (.18, .62): P.add(caixa(w * .86, .03, .06, .008), FERRO, "ferro", T(x, -.10, z))
    P.add(bola(.035, sub=2).t(T(x + w * .30, -.12, .42)), OURO, "ouro"); viga(P, (x - w / 2 - .12, -.06, h + .05), (x + w / 2 + .12, -.06, h + .05), .16, .12, MAD, onda=0)
    for s in (-1, 1): P.add(caixa(.12, .14, h + .02, .02), PEDRAQ if pedra_ else MAD, "pedra" if pedra_ else "madeira", T(x + s * (w / 2 + .05), -.05, 0))
    P.add(bloco(w + .5, .34, .09, 5, .05, .2).t(T(x, -.24, 0)), PEDRAQ, "pedra")
def corpo(P, L, W, h, estilo="enxaimel", porta=0., reboco=REBOCO, folha="#6b7f5a", base_=.50, tijolo=PEDRAQ, luz=True, vazio=()):
    """Paredes completas. estilo: enxaimel, pedra ou tabua. porta: x da porta na frente (None = sem). vazio: faces sem janela."""
    P.add(cubo(-L / 2 + .03, L / 2 - .03, -W / 2 + .03, W / 2 - .03, 0, h), reboco if estilo == "enxaimel" else tijolo if estilo == "pedra" else MADC, "concreto" if estilo == "enxaimel" else "pedra" if estilo == "pedra" else "madeira_velha")
    def face(i):
        def f(C):
            n = max(2, round(C / 1.05)); q = C / n; pt = porta if i == 0 else None
            if estilo == "enxaimel":
                fiada(P, -C / 2, C / 2, 0, 0, .46, .12, base_ / 2, tijolo, irr=.05); fiada(P, -C / 2, C / 2, 0, base_ / 2, .46, .12, base_ / 2, tijolo, irr=.05)
                for z in (base_ + .04, h * .5 + base_ * .5, h - .06): viga(P, (-C / 2, -.01, z), (C / 2, -.01, z), .10, .10, MAD, onda=.008)
                for k in range(n + 1): viga(P, (-C / 2 + k * q, -.01, base_), (-C / 2 + k * q, -.01, h), .10, .09, MAD, onda=.006)
                for s in (-1, 1): viga(P, (s * (C / 2 - .05), -.01, base_ + .06), (s * (C / 2 - q + .06), -.01, h * .5 + base_ * .5), .08, .07, MAD, onda=.006)
            elif estilo == "pedra":
                for z in np.arange(0, h - .2, .30):
                    for s in (-1, 1): P.add(bloco(.34 if int(z * 10) % 2 else .24, .10, .27, int(z * 30) + s, .05, .2).t(T(s * (C / 2 - .12), 0, z)), ["#b3a68f", "#bdb098"] if tijolo is PEDRAQ else tijolo, "pedra")
                viga(P, (-C / 2, -.02, h - .06), (C / 2, -.02, h - .06), .14, .12, tijolo, "pedra", onda=.0); viga(P, (-C / 2, -.02, .10), (C / 2, -.02, .10), .14, .20, tijolo, "pedra", onda=.0)
            else:
                for k in range(int(C / .24)): P.add(caixa(.21, .05, h * P.r.uniform(.97, 1.0), .012), MADC, "madeira_velha", T(-C / 2 + (k + .5) * .24, -.01, 0), .16)
                viga(P, (-C / 2, -.04, h - .12), (C / 2, -.04, h - .12), .10, .10, MAD)
            if i in vazio: return
            zs = [base_ + .20 if h < 1.3 else .40] + ([h * .5 + base_ * .5 + .10] if h > 1.35 else [])
            for z in zs:
                for k in range(n):
                    x = -C / 2 + (k + .5) * q
                    if pt is not None and z < 1 and abs(x - pt) < .85: continue
                    if (k + i) % 2 and n > 2: continue
                    vao(P, x, z, folha=folha, luz=luz and (k * 3 + i) % 4 == 0)
            if pt is not None: porta_(P, pt)
        return f
    for i in range(4): lado(P, i, L, W, face(i))
def empena(P, L, W, z0, z1, eixo="x", cor=REBOCO, acab="concreto", pontas=(-1, 1), madeira=True):
    """Triângulo de parede que fecha a ponta do telhado de duas águas."""
    m = P.marca()
    for a in pontas:
        P.add(extr([(-W / 2, 0), (W / 2, 0), (0, z1 - z0)], -.04, .04, 0), cor, acab, T(a * L / 2, 0, z0) @ Rz(math.pi / 2) @ Rx(math.pi / 2))
        if madeira: viga(P, (a * (L / 2 + .03), 0, z0), (a * (L / 2 + .03), 0, z1 - .1), .09, .08, MAD, onda=0); viga(P, (a * (L / 2 + .03), -W / 4, z0 + (z1 - z0) * .5), (a * (L / 2 + .03), W / 4, z0 + (z1 - z0) * .5), .08, .08, MAD, onda=0)
    P.move(np.eye(4) if eixo == "x" else Rz(math.pi / 2), m)
def telhado(P, L, W, z0, z1, eixo="x", cobre=None, tons=BARRO, x=0, y=0, aba=.30, oit=MAD, cor=REBOCO, acab="concreto", pontas=(-1, 1), cume="redonda", cacab="telha", cumeeira_=True):
    """Duas águas com beiral, empenas e cumeeira. L acompanha a cumeeira."""
    m = P.marca(); telhado_duas_aguas(P, L + aba * 2, W + aba * 2, z0 - .06, z1, cobre=cobre, oitao=oit, corpo=False, pontas=pontas); empena(P, L, W, z0, z1 - .10, cor=cor, acab=acab, pontas=pontas, madeira=acab == "concreto")
    if cumeeira_: cumeeira(P, (-L / 2 - aba - .03, 0, z1 + .04), (L / 2 + aba + .03, 0, z1 + .04), .14, .38, tons, cacab, tipo=cume)
    P.move(T(x, y, 0) @ (np.eye(4) if eixo == "x" else Rz(math.pi / 2)), m)
def quatro(P, L, W, z0, z1, rec, tons, cobre, aba=.28, acab="telha", tipo="redonda"):
    telhado_quatro_aguas(P, L + aba * 2, W + aba * 2, z0 - .05, z1, rec, cobre=cobre); a, b = L / 2 + aba, W / 2 + aba
    if a - rec > .1: cumeeira(P, (-a + rec, 0, z1 + .03), (a - rec, 0, z1 + .03), .14, .36, tons, acab, tipo=tipo)
    for sx in (-1, 1):
        for sy in (-1, 1): cumeeira(P, (sx * a, sy * b, z0 - .02), (sx * (a - rec), 0, z1 + .02), .12, .36, tons, acab, tipo=tipo)

# ---------------------------------------------------------------- placas: tábua inclinada com o símbolo em relevo, legível de cima
def risco(P, M, pts, w, h, cor, acab="ouro"):
    for a, b in zip(pts, pts[1:]): viga(P, (M @ [*a, .03, 1])[:3], (M @ [*b, .03, 1])[:3], w, h, cor, acab, 0, .01)
def simbolo(P, M, s, cor="#d8b04a", k=1., acab="ouro"):
    """Símbolo chato de uns 0,7 quadrado, deitado no plano xy de M."""
    M = M @ E(k, k, 1); p = lambda pol, c=cor, a=acab, h=.06: P.add(extr(pol, 0, h, .015), c, a, M); d = lambda x, y, r, c=cor, a=acab: P.add(cil(r, .06, 18, .015), c, a, M @ T(x, y, 0)); r = lambda *q, w=.05, c=cor: risco(P, M, q, w * k, .05, c, acab)
    if s == "bigorna": p([(-.34, .16), (.30, .16), (.22, .02), (.08, -.02), (.10, -.14), (.22, -.22), (-.22, -.22), (-.10, -.14), (-.08, -.02), (-.24, .04)])
    elif s == "espada": p([(-.035, .30), (0, .38), (.035, .30), (.035, -.12), (-.035, -.12)], "#cfd5da", "ferro"); r((-.15, -.13), (.15, -.13)); r((0, -.13), (0, -.30))
    elif s == "escudo": p([(-.26, .26), (.26, .26), (.24, -.04), (.12, -.22), (0, -.32), (-.12, -.22), (-.24, -.04)]); p([(-.03, .22), (.03, .22), (.03, -.26), (-.03, -.26)], "#8e2f2a", "pintura", .08)
    elif s == "frasco": d(0, -.08, .20, "#8a5fb0", "vidro"); p([(-.06, .06), (.06, .06), (.06, .26), (-.06, .26)], "#8a5fb0", "vidro"); r((-.09, .27), (.09, .27))
    elif s == "estrela": p([(math.cos(i * TAU / 10 + 1.571) * (.32 if i % 2 == 0 else .13), math.sin(i * TAU / 10 + 1.571) * (.32 if i % 2 == 0 else .13)) for i in range(10)])
    elif s == "livro": p([(-.32, -.18), (-.02, -.23), (-.02, .20), (-.32, .24)], "#efe4c4", "liso"); p([(.02, -.23), (.32, -.18), (.32, .24), (.02, .20)], "#e4d7b2", "liso"); [r((s_ * .07, y), (s_ * .26, y + .02), w=.025, c="#6a4a34") for s_ in (-1, 1) for y in (-.08, .02, .12)]
    elif s == "gema": p([(-.28, .06), (-.14, .22), (.14, .22), (.28, .06), (0, -.28)], "#58b8c8", "vidro"); r((-.28, .06), (.28, .06), w=.03); r((-.10, .06), (0, -.26), (.10, .06), w=.025)
    elif s == "tesoura": r((-.20, .30), (.10, -.10)); r((.20, .30), (-.10, -.10)); [P.add(revol([(.07, 0), (.10, .02), (.07, .05)], 14, tampa=False), cor, acab, M @ T(x, -.19, 0)) for x in (-.14, .14)]
    elif s == "pao": [P.add(bola(.12, .17, .08, i, .08, 2).t(M @ T(x, .02 - abs(x) * .3, .04) @ Rz(-x * 1.5)), "#c98a44", "liso") for i, x in enumerate((-.20, 0, .20))]
    elif s == "cutelo": p([(-.30, .22), (.12, .22), (.12, -.04), (-.26, -.04)], "#cfd5da", "ferro"); r((.12, .16), (.34, .16), w=.08, c="#7a5030")
    elif s == "ferradura": r(*[(math.cos(a) * .22, .04 + math.sin(a) * .25) for a in np.linspace(-.9, 4.04, 12)], w=.08)
    elif s == "caneca": p([(-.22, -.22), (.12, -.22), (.12, .16), (-.22, .16)], "#a3713c", "madeira"); P.add(revol([(.09, 0), (.13, .02), (.09, .05)], 14, tampa=False), "#a3713c", "madeira", M @ T(.16, -.03, 0)); [d(x, .20, .10, "#f3ead2", "liso") for x in (-.15, -.03, .09)]
    elif s == "cama": r((-.30, .20), (-.30, -.22)); r((-.30, -.08), (.30, -.08), w=.12, c="#b8433a"); r((.30, -.02), (.30, -.22)); d(-.18, .04, .08, "#efe6cc", "liso")
    elif s == "moeda": d(0, 0, .29); P.add(cil(.20, .09, 18, .01), "#b98f36", acab, M); p([(-.05, -.12), (.05, -.12), (.05, .12), (-.05, .12)], cor, acab, .12)
    elif s == "sol": d(0, 0, .17); [p([(math.cos(a - .16) * .20, math.sin(a - .16) * .20), (math.cos(a) * .36, math.sin(a) * .36), (math.cos(a + .16) * .20, math.sin(a + .16) * .20)][::1]) for a in np.arange(8) * TAU / 8]
    elif s == "lua": q = [(math.cos(a) * .30, math.sin(a) * .30) for a in np.linspace(1.0, 5.28, 16)]; p(q + [(.10 + math.cos(a) * .22, math.sin(a) * .22) for a in np.linspace(4.95, 1.33, 14)], "#e3e6ea")
    elif s == "caveira": d(0, .06, .19, "#e6dcc0", "osso"); p([(-.10, -.20), (.10, -.20), (.12, -.02), (-.12, -.02)], "#e6dcc0", "osso"); [P.add(cil(.055, .08, 10, .005), "#2a2320", "liso", M @ T(x, .06, 0)) for x in (-.08, .08)]
    elif s == "onda": [r(*[(x, y + .06 * math.sin(x * 16)) for x in np.linspace(-.32, .32, 14)], w=.05, c="#5aa6b8") for y in (-.16, 0, .16)]
    elif s == "tridente": r((0, -.34), (0, .32)); r((-.18, .30), (-.18, .10), (.18, .10), (.18, .30))
    elif s == "balanca": r((0, -.28), (0, .28)); r((-.28, .20), (.28, .20)); r((-.12, -.28), (.12, -.28)); [d(x, .0, .10) for x in (-.26, .26)]; [r((x, .20), (x, .02), w=.02) for x in (-.26, .26)]
    elif s == "folha": p([(0, -.34), (.05, -.16), (.20, -.10), (.14, .02), (.24, .12), (.10, .16), (.10, .28), (0, .36), (-.10, .28), (-.10, .16), (-.24, .12), (-.14, .02), (-.20, -.10), (-.05, -.16)], "#7f9a45", "pintura"); r((0, -.32), (0, .28), w=.025)
    elif s == "trigo": r((0, -.34), (0, .10)); [P.add(bola(.045, .09, .05, 0, 0, 2).t(M @ T(s_ * .08, y, .04) @ Rz(-s_ * .5)), cor, acab) for s_ in (-1, 1) for y in (-.06, .08, .22)]; P.add(bola(.045, .09, .05, 0, 0, 2).t(M @ T(0, .32, .04)), cor, acab)
    elif s == "martelo": r((0, -.32), (0, .10), w=.08, c="#7a5030"); p([(-.24, .06), (.24, .06), (.24, .28), (-.24, .28)], "#c0c6cc", "ferro", .10)
    elif s == "harpa": r(*[(-.18 + .02 * i, -.26 + i * .055) for i in range(10)]); r((-.18, -.26), (.20, .06), (.12, .26), (.0, .24)); [r((-.14 + i * .05, -.18 + i * .10), (-.10 + i * .08, -.17 + i * .06), w=.02) for i in range(4)]
    elif s == "chama": p([(0, -.26), (.18, -.16), (.20, .02), (.08, .14), (.06, .34), (-.08, .16), (-.12, .04), (-.20, .06), (-.18, -.14)], "#e8863a", "pintura"); d(0, -.10, .09, "#ffd257", "pintura")
    elif s == "torre": p([(-.18, -.26), (.18, -.26), (.14, .12), (.22, .12), (.22, .28), (.12, .28), (.12, .20), (.05, .20), (.05, .28), (-.05, .28), (-.05, .20), (-.12, .20), (-.12, .28), (-.22, .28), (-.22, .12), (-.14, .12)])
    elif s == "grade": [r((x, -.26), (x, .26), w=.05, c="#8b8f96") for x in (-.20, -.07, .07, .20)]; [r((-.26, y), (.26, y), w=.05, c="#8b8f96") for y in (-.14, .14)]
def placa(P, x, y, z, s, fundo="#5b3a26", k=1., inc=.62):
    """Placa redonda ou de tábua presa à fachada, inclinada para quem olha de cima."""
    M = T(x, y, z) @ Rx(inc); P.add(extr([(-.46 * k, -.40 * k), (.46 * k, -.40 * k), (.50 * k, 0), (.46 * k, .40 * k), (0, .50 * k), (-.46 * k, .40 * k), (-.50 * k, 0)], -.07, 0, .02), fundo, "madeira", M); risco(P, M @ T(0, 0, -.03), [(-.44 * k, -.38 * k), (.44 * k, -.38 * k), (.48 * k, 0), (.44 * k, .38 * k), (0, .48 * k), (-.44 * k, .38 * k), (-.48 * k, 0), (-.44 * k, -.38 * k)], .06, .06, OURO)
    simbolo(P, M, s, k=k); viga(P, (x, y + .10, z - .10), (x, y + .62, z - .02), .07, .07, FERRO, "ferro", 0); viga(P, (x, y + .06, z - .30), (x, y + .60, z - .62), .05, .05, FERRO, "ferro", 0)
def toldo(P, x, y, L, prof, z, c1, c2, n=7):
    """Toldo listrado que cai para a frente, preso na parede em y."""
    a, b = hexa(c1), hexa(c2)
    def f(X, Y): t = -Y / prof; return X + x, y + Y - .05 * np.abs(np.sin((X / L + .5) * math.pi * n)) * (t > .93), z - .34 * t ** 1.3 + .02 * np.cos(X * 9) * t
    m = grade(-L / 2, L / 2, -prof, 0, 71, 16, f); P.add(m, np.where((np.floor((m.loc[:, 0] / L + .5) * n * .9999).astype(int) % 2 == 0)[:, None], a, b), "tecido")
    for s in (-1, 1): viga(P, (x + s * (L / 2 - .04), y, z - .20), (x + s * (L / 2 - .04), y - prof + .06, z - .34), .04, .04, FERRO, "ferro", 0)
def base_pedra(P, x0, x1, y0, y1, h=.06): lajes(P, x0, x1, y0, y1, -.02, .46, h, PEDRAQ, irr=.08)
def bancada(P, x, y, L, W=.5, h=.46): tabuas(P, x - L / 2, x + L / 2, y - W / 2, y + W / 2, h, .17, .06, MADC, onda=.006); [P.add(caixa(.09, .09, h, .01), MAD, "madeira", T(x + a * (L / 2 - .08), y + b * (W / 2 - .08), 0)) for a in (-1, 1) for b in (-1, 1)]
def pecas_de(P, fn, x, y, z=0, a=0): m = P.marca(); fn(); P.move(T(x, y, z) @ Rz(a), m)

# ---------------------------------------------------------------- lojas
def ferraria(P):
    corpo(P, 3.5, 2.5, 1.35, "pedra", porta=-.9); telhado(P, 3.5, 2.5, 1.35, 2.35, cobre=tl(CINZA, "ardosia", "ardosia"), tons=CINZA, cor=PEDRAQ, acab="pedra", cume="quina", cacab="ardosia"); P.move(T(0, .85, 0))
    base_pedra(P, -2.1, 2.1, -1.95, -.45)
    for x in (-.05, 2.0): P.add(caixa(.15, .15, 1.2, .02), MAD, "madeira", T(x, -1.55, 0))
    telhado_ = P.marca(); tabuas(P, 0, 1.62, -.98, 1.0, 0, .24, .06, TABUINHA, "madeira_velha", eixo="x", onda=.012, falta=.05); P.move(T(1.05, -.95, 1.20) @ Rx(.22) @ T(-.85, 0, 0) @ Rz(0), telhado_)
    # fornalha acesa e bigorna do lado aberto
    m = P.marca(); [fiada(P, -.55, .55, y, z, .30, .22, .22, PEDRAQ) for y in (-.34, .34) for z in (0, .22)]; [fiada(P, -.34, .34, x, z, .30, .22, .22, PEDRAQ, eixo="y") for x in (-.46, .46) for z in (0, .22)]; brasas(P, 0, 0, .38, .30, 34); chamas(P, 0, 0, .40, .16, .26, 9); P.move(T(-1.35, -1.15, 0), m)
    chamine(P, -1.35, .55, 1.0, 2.75, .74, .66)
    m = P.marca(); P.add(cil(.20, .34, 12, .03, irr=.05), MAD, "casca"); P.add(extr([(-.32, -.09), (.18, -.09), (.40, 0), (.18, .09), (-.32, .09)], .34, .50, .02), "#8b9096", "metal"); viga(P, (-.10, .02, .53), (.16, .14, .56), .05, .04, "#ff8a3a", "luz", 0); P.blocos[-1]["par"][:, 1] = .9; P.luz = True; P.move(T(-.42, -1.25, 0) @ Rz(.25), m)
    pecas_de(P, lambda: barril(P, .22, .42), .55, -1.75); [viga(P, (1.0 + i * .16, -.42, .05), (1.02 + i * .16, -.34, .95), .05, .03, "#b9bfc6", "ferro", 0) for i in range(5)]; placa(P, 1.05, -2.0, 1.02, "bigorna")
    cede(P, .08, .03)
def armeiro(P):
    corpo(P, 3.7, 3.1, 1.6, "enxaimel", porta=0., folha="#7a2f2a"); telhado(P, 3.1, 3.7, 1.6, 2.85, eixo="y", cobre=tl(VINHO), tons=VINHO); P.move(T(0, .95, 0)); base_pedra(P, -1.9, 1.9, -1.75, -.6)
    placa(P, 0, -1.62, 1.55, "escudo", "#3f3a3c", 1.1)
    for s in (-1, 1): bancada(P, s * 1.22, -1.42, 1.15, .52)
    for i in range(4): x = -1.62 + i * .27; viga(P, (x, -1.62, .55), (x, -1.18, .55), .06, .025, "#cdd3d8", "ferro", 0); viga(P, (x - .08, -1.24, .57), (x + .08, -1.24, .57), .04, .04, OURO, "ouro", 0)
    for i, c in enumerate(("#2f5a7a", "#8e2f2a")): M = T(.95 + i * .52, -1.42, .54) @ Rx(.12); P.add(cil(.23, .05, 22, .02), c, "pintura", M); P.add(revol([(.21, .02), (.25, .04), (.21, .07)], 22, tampa=False), "#b9bfc6", "ferro", M); P.add(bola(.07, sub=2).t(M @ T(0, 0, .06)), OURO, "ouro")
    cede(P, .10, .04)
def boticario(P):
    corpo(P, 3.4, 2.9, 1.5, "enxaimel", porta=.75, folha="#5f8a62", reboco=["#cfd2ac", "#c5c8a0"]); quatro(P, 3.4, 2.9, 1.5, 2.55, 1.2, COBRE, tl(COBRE)); P.move(T(0, .90, 0))
    # estufa de vidro sobre o telhado e chaminé torta com fumaça de caldeirão
    P.add(cil(.52, .20, 8, .02), MAD, "madeira", T(-.70, .75, 2.18)); P.add(revol([(.50, 0), (.44, .24), (.26, .42), (.02, .50)], 8).duro(), "#9fd6c0", "vidro", T(-.70, .75, 2.36), brilho=.18, reflexo=1.); [viga(P, (-.70 + math.cos(a) * .50, .75 + math.sin(a) * .50, 2.38), (-.70, .75, 2.88), .035, .035, FERRO, "ferro", 0) for a in np.arange(8) * TAU / 8]
    chamine(P, 1.10, 1.35, 1.4, 2.75, .46, .46); base_pedra(P, -1.8, 1.8, -1.65, -.55); bancada(P, -.75, -1.38, 1.5, .5)
    for i in range(9): x = -1.38 + (i % 5) * .30; y = -1.48 + (i // 5) * .20; c = ["#b0483a", "#4f8a5a", "#8a5fb0", "#d8a83a", "#4f86a8"][i % 5]; P.add(revol([(.055, 0), (.095, .05), (.09, .13), (.035, .19), (.04, .25)], 12), c, "vidro", T(x, y, .52), reflexo=.9)
    placa(P, .75, -1.58, 1.42, "frasco"); m = P.marca(); capim(P, 40, .16, .30, ["#6f8f45", "#83a050"], .06, .6); P.add(revol([(.15, 0), (.20, .20), (.16, .22)], 14), BARRO, "pedra"); P.move(T(1.55, -1.40, 0), m); cede(P, .10, .05)
def loja_magia(P):
    corpo(P, 2.5, 2.3, 1.5, "pedra", porta=.55, folha="#5a4a86", tijolo=["#8c8698", "#7d778a", "#9a94a6"]); telhado(P, 2.5, 2.3, 1.5, 2.35, cobre=tl(ROXO, "ardosia", "ardosia"), tons=ROXO, cor=["#8c8698"], acab="pedra", cume="quina", cacab="ardosia"); P.move(T(.75, .65, 0))
    m = P.marca(); P.add(cil(1.12, 2.35, 30), ["#8c8698"], "pedra"); anel_pedra(P, 1.10, 2.10, 17, .22, .22, ["#a49eb0", "#918b9e"]); [lado(P, i, 2.18, 2.18, lambda C: vao(P, 0, 1.35, .34, .50, folha=None, luz=True)) for i in range(4)]
    cone_telhas(P, 1.36, 2.28, 3.85, .32, .34, "ardosia", ROXO, "ardosia"); P.add(bola(.13).t(T(0, 0, 3.95)), "#9fe0ff", "luz", brilho=.9); [P.add(tubo([(math.cos(a) * .17, math.sin(a) * .17, 3.82), (math.cos(a) * .22, math.sin(a) * .22, 3.98), (math.cos(a) * .10, math.sin(a) * .10, 4.14)], .018, 6), OURO, "ouro") for a in (0, 2.09, 4.19)]
    for i in range(9):                              # estrelas douradas pregadas no cone
        a = i * 2.4; t = .22 + .55 * (i / 9); rr = 1.36 * (1 - t); inc = math.atan2(1.57, 1.36); simbolo(P, T(math.cos(a) * rr, math.sin(a) * rr, 2.28 + 1.57 * t + .10) @ Rz(a + math.pi / 2) @ Rx(inc) @ T(0, 0, .05), "estrela", "#e8c65a", .42)
    P.move(T(-.75, .45, 0), m); base_pedra(P, -1.0, 2.1, -1.55, -.50); placa(P, 1.30, -1.38, 1.40, "estrela", "#3c3160"); bancada(P, .10, -1.30, .8, .42); livro(P, -.05, -1.30, .52, .34, .26); P.add(bola(.10, sub=2).t(T(.34, -1.30, .62)), "#8fd8ff", "vidro", brilho=.55, reflexo=1.); P.add(revol([(.09, 0), (.05, .05)], 12), OURO, "ouro", T(.34, -1.30, .52)); cede(P, .05, .04)
def livraria(P):
    corpo(P, 3.6, 2.7, 1.55, "enxaimel", porta=.95, folha="#345a72"); telhado(P, 3.6, 2.7, 1.55, 2.65, cobre=tl(AZUL), tons=AZUL); trapeira(P, -.75, -.95, 1.15, 1.0, 1.75, 2.35, tl(AZUL), AZUL); P.move(T(0, .98, 0)); base_pedra(P, -1.9, 1.9, -1.55, -.42); toldo(P, -.70, -.40, 2.0, .72, 1.40, "#2f4f68", "#d8cba4", 6)
    bancada(P, -.70, -1.42, 1.9, .44); x = -1.55
    while x < .12: w = P.r.uniform(.06, .11); P.add(caixa(w, .26, .18, .012), P.cores(LOMBOS, 1, .1)[0], "tecido", T(x + w / 2, -1.42 + P.r.normal(0, .02), .52) @ Rz(P.r.normal(0, .06))); x += w + .008
    placa(P, .95, -1.48, 1.42, "livro", "#2c4054"); m = P.marca(); caixote(P, .46, .30); [P.add(caixa(.30, .07, .12, .01), P.cores(LOMBOS, 1, .1)[0], "tecido", T(P.r.normal(0, .02), -.15 + i * .08, .28) @ Rx(.3)) for i in range(5)]; P.move(T(1.62, -1.35, 0) @ Rz(.2), m); cede(P, .10, .04)
def joalheiro(P):
    corpo(P, 3.0, 2.7, 1.6, "pedra", porta=0., folha="#8a6a2a", tijolo=["#cbbfa4", "#bdb196", "#d6cbb2"]); quatro(P, 3.0, 2.7, 1.6, 2.45, 1.15, AZUL, tl(AZUL, "ardosia", "ardosia"), acab="ardosia", tipo="quina"); P.add(revol([(.30, 0), (.34, .06), (.18, .30), (.001, .52)], 8).duro(), "#63c0d0", "vidro", T(0, 0, 2.50), brilho=.15, reflexo=1.); P.move(T(0, .80, 0)); base_pedra(P, -1.6, 1.6, -1.55, -.55)
    placa(P, 0, -1.42, 1.50, "gema", "#2b3a48", 1.05)
    for s in (-1, 1): P.add(caixa(.80, .42, .46, .02), "#4a3040", "madeira", T(s * 1.05, -1.30, 0)); P.add(caixa(.70, .33, .03, .005), "#6e2236", "tecido", T(s * 1.05, -1.30, .45)); [P.add(pedra(.05, .05, .05, i, 7, .05, 2).t(T(s * 1.05 - .24 + i * .16, -1.30 + .06 * (-1) ** i, .49)), ["#58c0d8", "#d84a5a", "#6fc46a", "#e8c65a"][i], "vidro", reflexo=1.) for i in range(4)]
    [P.add(cil(.13, .30, 14, .03), BARRO, "pedra", T(s * 1.55, -.98, 0)) for s in (-1, 1)]; cede(P, .05, .02)
def alfaiate(P):
    corpo(P, 3.5, 2.7, 1.55, "enxaimel", porta=-.95, folha="#9a4a5a", reboco=["#e6cdb8", "#dcc1aa"]); telhado(P, 3.5, 2.7, 1.55, 2.65, cobre=tl(OCRE), tons=OCRE); chamine(P, 1.15, .55, 1.4, 2.95, .48, .48); P.move(T(0, .98, 0)); base_pedra(P, -1.85, 1.85, -1.60, -.42); toldo(P, .72, -.40, 1.9, .70, 1.40, "#a8485a", "#ecdcb8", 6); bancada(P, .72, -1.40, 1.9, .5)
    for i, c in enumerate(("#a8342f", "#2f5a7a", "#d8a83a", "#5a7a4a", "#7a4a86", "#d8cdb0")): P.add(tubo([(-.06 + i * .29, -1.62, .60), (-.06 + i * .29, -1.18, .60)], .095, 12), c, "tecido"); P.add(cil(.03, .06, 8), MAD, "madeira", T(-.06 + i * .29, -1.64, .60) @ Rx(1.571))
    placa(P, -.95, -1.50, 1.42, "tesoura", "#4a2f3a"); P.add(cil(.03, .9, 7), MAD, "madeira", T(-1.62, -1.35, 0)); P.add(revol([(.24, .15), (.14, .50), (.18, .72), (.10, .86)], 14), "#3f5f86", "tecido", T(-1.62, -1.35, 0)); cede(P, .10, .04)
def padaria(P):
    corpo(P, 3.4, 2.7, 1.45, "enxaimel", porta=.85, folha="#b06a2a", reboco=["#ead7a8", "#e0ca96"]); telhado(P, 3.4, 2.7, 1.45, 2.5, cobre=tl(BARRO), tons=BARRO); P.move(T(0, .98, 0))
    P.add(revol([(.72, 0), (.72, .42), (.60, .72), (.32, .94), (.02, 1.0)], 24, .04), ["#b8785a", "#a5684c"], "pedra", T(-2.05, .95, 0)); chamine(P, -1.80, 1.45, .8, 2.65, .50, .50); P.add(caixa(.34, .20, .30, .02), "#ff9a3a", "luz", T(-2.05, .22, .16), brilho=.8); base_pedra(P, -2.0, 1.8, -1.55, -.40); toldo(P, -.75, -.38, 1.9, .70, 1.34, "#c98a3a", "#f0e2bc", 6); bancada(P, -.75, -1.40, 1.9, .5)
    for i in range(12): P.add(bola(.13, .085, .075, i, .1, 2).t(T(-1.55 + (i % 6) * .32, -1.52 + (i // 6) * .22, .57) @ Rz(P.r.normal(.2, .3))), ["#c98a44", "#b87838", "#d69c58"], "liso")
    placa(P, .85, -1.46, 1.36, "pao", "#6a4028"); saco(P, 1.55, -1.30, 0, .24, ["#dccfae"]); cede(P, .12, .05)
def acougue(P):
    corpo(P, 3.2, 2.7, 1.45, "enxaimel", porta=-.85, folha="#8e2f2a"); telhado(P, 2.7, 3.2, 1.45, 2.55, eixo="y", cobre=tl(TABUINHA, "chata", "madeira_velha", .26, .42, jit=.09), tons=TABUINHA, cacab="madeira_velha", cume="quina"); P.move(T(0, .98, 0)); base_pedra(P, -1.7, 1.7, -1.60, -.40); toldo(P, .60, -.38, 1.9, .62, 1.34, "#a33a34", "#ecdfc6", 6)
    viga(P, (-.30, -1.55, .95), (1.55, -1.55, .95), .06, .06, MAD); [P.add(caixa(.09, .09, .98, .015), MAD, "madeira", T(x, -1.55, 0)) for x in (-.30, 1.55)]
    for i in range(3): x = .02 + i * .44; P.add(bola(.13, .10, .24, i, .12, 3).t(T(x, -1.55, .66)), ["#a8453e", "#b85a4c"], "liso"); P.add(bola(.10, .04, .20, i, .1, 2).t(T(x, -1.63, .64)), "#e8d6c0", "liso"); P.add(cil(.012, .14, 6), FERRO, "ferro", T(x, -1.55, .84))
    [P.add(tubo(linha((1.32, -1.55, .92), (1.24, -1.52, .72), (1.40, -1.56, .66), (1.36, -1.55, .90), n=6), .045, 8), "#9c4a38", "liso")]; bancada(P, .60, -1.22, 1.7, .36, .40); [P.add(bola(.15, .10, .06, i, .15, 2).t(T(.10 + i * .42, -1.22, .48)), ["#b8534a", "#c9685a", "#a84238"][i % 3], "liso") for i in range(3)]
    placa(P, -.85, -1.50, 1.36, "cutelo", "#4a2420"); cede(P, .12, .05)
def estabulo(P):
    corpo(P, 4.8, 2.2, 1.25, "tabua", porta=None, vazio=(0,)); telhado(P, 4.8, 2.2, 1.25, 2.15, cobre=pl, cor=MADC, acab="madeira_velha", cumeeira_=False); viga(P, (-2.7, 0, 2.30), (2.7, 0, 2.30), .12, .12, MAD); P.move(T(0, 1.75, 0))
    base_ = extr([(-2.4, -1.7), (2.4, -1.7), (2.4, .7), (-2.4, .7)], -.01, .03, .01); P.add(base_, "#8a7048", "terra"); [viga(P, (P.r.uniform(-2.2, 2.2), P.r.uniform(-1.6, -.1), .045), (P.r.uniform(-2.2, 2.2), P.r.uniform(-1.6, -.1), .045), .0001, .0001, PALHA) for _ in range(0)]
    capim(P, 90, .8, .16, PALHA, .05, .9, .04, ry=.5); P.move(np.eye(4))
    for y in (-1.72,):
        for x in (-2.35, -1.2, .1, 1.25, 2.35): P.add(cil(.08, .62, 8, .02, irr=.1), MAD, "casca", T(x, y, 0))
        for z in (.28, .50): viga(P, (-2.4, y, z), (.12, y, z), .09, .08, MADC, "madeira_velha", .02); viga(P, (1.2, y, z), (2.4, y, z), .09, .08, MADC, "madeira_velha", .02)
    for s in (-1, 1): [viga(P, (s * 2.36, -1.72, z), (s * 2.36, .7, z), .09, .08, MADC, "madeira_velha", .02) for z in (.28, .50)]
    # cavalo no cercado, cocho e feno
    cavalo(P, -.80, -.48, -1.15, ["#7a5236", "#6b4630"]); cavalo(P, 1.45, -.45, 2.75, ["#d8cbb0", "#c9bb9e"]); m = P.marca(); monte_feno(P, .42, .38, PALHA, 420); P.move(T(-1.9, .10, 0), m); P.add(cubo(.15, 1.0, -.20, .06, 0, .28), MAD, "madeira_velha"); P.add(cubo(.21, .94, -.15, .01, .20, .26), "#4a7f8a", "agua"); placa(P, .66, -1.86, .95, "ferradura", k=.9); cede(P, .12, .05)
def cavalo(P, x, y, a, tons, z=0, sela=None):
    """Cavalo visto de cima, com cabeça, crina e rabo; frente para -y."""
    m = P.marca(); P.add(bola(.23, .56, .24, 2, .05).t(T(0, 0, .62)), tons, "liso"); P.add(bola(.24, .26, .24, 4, .05).t(T(0, .34, .64)), tons, "liso"); P.add(tubo([(0, -.40, .70), (0, -.62, .92), (0, -.80, .98)], [.17, .13, .11], 12), tons, "liso"); P.add(bola(.10, .24, .11, 3, .03).t(T(0, -.98, .92)), tons, "liso")
    crina = ["#3a2a20", "#2e211a"]; P.add(varre([(0, -.30, .88), (0, -.55, 1.06), (0, -.80, 1.12)], ret(.08, .12, .02, -.02)), crina, "palha"); P.add(tubo([(0, .56, .68), (.03, .74, .56), (.0, .86, .34)], [.06, .09, .03], 8), crina, "palha"); [P.add(bola(.035, .05, .06, 0, 0, 2).t(T(s * .07, -.84, 1.08)), tons, "liso") for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-.36, .38): P.add(tubo([(sx * .13, sy, .56), (sx * .14, sy, .28), (sx * .14, sy - .02, 0)], [.085, .055, .06], 8), tons, "liso")
    if sela: P.add(bola(.25, .22, .12).t(T(0, .02, .80)), sela, "tecido")
    P.move(T(x, y, z) @ Rz(a), m)
def taverna(P):
    corpo(P, 5.0, 3.0, 1.65, "enxaimel", porta=-.2, folha="#4f7048"); telhado(P, 5.0, 3.0, 1.65, 2.95, cobre=tl(BARRO), tons=BARRO)
    m = P.marca(); corpo(P, 2.2, 1.6, 1.65, "enxaimel", porta=None, folha="#4f7048", vazio=(2,)); telhado(P, 1.7, 2.2, 1.65, 2.6, eixo="y", cobre=tl(BARRO), tons=BARRO, pontas=(-1,)); P.move(T(1.35, -1.95, 0), m); trapeira(P, -1.35, -1.15, 1.2, 1.1, 1.9, 2.55, tl(BARRO), BARRO); chamine(P, -1.75, .75, 1.6, 3.25, .62, .58); P.move(T(0, .90, 0))
    base_pedra(P, -2.55, .05, -2.05, -.62)
    m = P.marca(); mesa_(P); P.move(T(-1.75, -1.42, 0) @ Rz(.15), m); [pecas_de(P, lambda: barril(P, .24, .46), x, y) for x, y in ((-.15, -1.85), (.02, -1.40))]; placa(P, -.72, -1.35, 1.52, "caneca", k=1.15); lanterna(P, .16, -.90, .95, .11); cede(P, .14, .06)
def mesa_(P): tabuas(P, -.52, .52, -.28, .28, .42, .18, .06, MADC, onda=.01); [P.add(caixa(.08, .5, .42, .01), MAD, "madeira", T(x, 0, 0)) for x in (-.40, .40)]; [viga(P, (-.5, y, .24), (.5, y, .24), .18, .05, MADC) for y in (-.50, .50)]; caneca(P, -.25, .08, .48); caneca(P, .22, -.10, .48); prato(P, .0, .06, .48, .12, comida=True)
def estalagem(P):
    corpo(P, 5.4, 2.6, 1.9, "enxaimel", porta=0., folha="#a5563a", reboco=["#e2cfa4", "#d8c394"]); telhado(P, 5.4, 2.6, 1.9, 3.0, cobre=tl(VINHO), tons=VINHO)
    for s in (-1, 1): m = P.marca(); corpo(P, 1.8, 2.2, 1.9, "enxaimel", porta=None, folha="#a5563a", vazio=(2,)); telhado(P, 2.4, 1.8, 1.9, 2.75, eixo="y", cobre=tl(VINHO), tons=VINHO, pontas=(-1,)); P.move(T(s * 1.80, -2.15, 0), m)
    chamine(P, -.95, .62, 1.7, 3.35, .54, .54); chamine(P, 2.1, .60, 1.7, 3.25, .50, .50); P.move(T(0, 1.10, 0)); base_pedra(P, -.88, .88, -2.10, -.20); tabuas(P, -.88, .88, -.62, -.18, 1.04, .15, .05, MADC); [viga(P, (x, -.62, 1.08), (x, -.62, 1.34), .05, .05, MAD) for x in np.linspace(-.84, .84, 8)]; viga(P, (-.88, -.62, 1.36), (.88, -.62, 1.36), .07, .06, MAD)
    placa(P, 0, -1.02, 1.30, "cama", k=1.05); [P.add(caixa(.62, .22, .20, .02), MAD, "madeira", T(s * .52, -2.0, 0)) for s in (-1, 1)]; [flor_vaso(P, s * .52, -2.0, .20) for s in (-1, 1)]; lanterna(P, .70, -.95, .80, .10); cede(P, .12, .05)
def flor_vaso(P, x, y, z, R=.24, cores=("#d8574a", "#e8d9b0", "#e7c04c")): m = P.marca(); capim(P, 26, R * .7, .18, ["#6a7f3a", "#5b7033"], .05, .7); flores(P, R, 9, [list(cores)], (.055, .085)); P.move(T(x, y, z), m)
def banco(P):
    T0 = ["#d2c8b2", "#c4b9a2", "#ddd4c0"]; corpo(P, 3.8, 3.0, 1.75, "pedra", porta=0., folha=None, tijolo=T0); quatro(P, 3.8, 3.0, 1.75, 2.45, 1.4, COBRE, tl(COBRE, "chata", "telha_limpa"), acab="telha_limpa", tipo="quina"); P.move(T(0, .60, 0))
    for i in range(3): P.add(cubo(-1.7 + i * .12, 1.7 - i * .12, -2.05 + i * .18, -.9, i * .09, .09 + i * .09), T0, "pedra")
    for x in (-1.25, -.45, .45, 1.25): P.add(cil(.17, 1.25, 16, .03), T0, "pedra", T(x, -1.35, .27)); P.add(caixa(.42, .42, .10, .02), T0, "pedra", T(x, -1.35, 1.50))
    P.add(extr([(-1.65, 0), (1.65, 0), (0, .52)], -.35, .35, .02), T0, "pedra", T(0, -1.30, 1.60) @ Rx(math.pi / 2)); m = P.marca(); telhado_duas_aguas(P, .95, 3.5, 1.62, 2.18, eixo="y", cobre=tl(COBRE, "chata", "telha_limpa"), oitao=T0, corpo=False); P.move(T(0, -1.28, 0), m)
    placa(P, 0, -2.02, 1.50, "moeda", "#2f4a40", 1.1); cede(P, .03, .02)
def guilda(P):
    corpo(P, 5.0, 3.3, 1.8, "pedra", porta=None, tijolo=PEDRAQ, folha="#6a4a2a"); telhado(P, 5.0, 3.3, 1.8, 3.05, cobre=tl(COBRE), tons=COBRE, cor=PEDRAQ, acab="pedra"); m = P.marca(); corpo(P, 1.9, 1.3, 1.9, "enxaimel", porta=0., vazio=(1, 2, 3)); telhado(P, 1.6, 1.9, 1.9, 2.95, eixo="y", cobre=tl(COBRE), tons=COBRE, pontas=(-1,)); P.move(T(0, -2.05, 0), m); P.move(T(0, .65, 0)); base_pedra(P, -1.5, 1.5, -2.65, -2.05)
    placa(P, 0, -2.95, 2.05, "martelo", "#3a4a3a", 1.15)
    for s in (-1, 1): P.add(tubo([(s * 1.75, -1.10, 1.70), (s * 1.75, -1.95, 1.95)], .04, 8), MAD, "madeira"); P.add(grade(-.30, .30, 0, .95, 14, 14, lambda X, Y: (s * 1.75 + X, -1.92 + .05 * np.sin(X * 9) - Y * .30, 1.90 - Y * .80 + .03 * np.sin(X * 12))), ["#a8342f"] if s < 0 else ["#c79a3a"], "tecido")
    P.add(cil(.40, .55, 8, .02), PEDRAQ, "pedra", T(0, .65, 2.85)); cone = P.marca(); cone_telhas(P, .55, 3.35, 3.95, .26, .28, "escama", COBRE); P.move(T(0, .65, 0), cone); P.add(bola(.08, sub=2).t(T(0, .65, 4.0)), OURO, "ouro"); cede(P, .08, .04)
def armazem(P):
    corpo(P, 3.6, 4.6, 1.5, "tabua", porta=None, vazio=(0, 2)); telhado(P, 4.6, 3.6, 1.5, 2.7, eixo="y", cobre=tl(TABUINHA, "chata", "madeira_velha", .28, .46, jit=.09, falta=.03), tons=TABUINHA, cor=MADC, acab="madeira_velha", cacab="madeira_velha", cume="quina")
    lado(P, 0, 3.6, 4.6, lambda C: [P.add(caixa(.78, .07, 1.15, .02), MADC, "madeira", T(s * .42, -.07, 0)) for s in (-1, 1)] + [viga(P, (s * .08, -.12, .1), (s * .78, -.12, 1.05), .09, .05, MAD, onda=0) for s in (-1, 1)]); viga(P, (0, -2.4, 2.35), (0, -3.15, 2.35), .12, .12, MAD); corda(P, [(0, -3.05, 2.3), (.02, -3.05, 1.6), (0, -3.05, .9)], .025); pecas_de(P, lambda: caixote(P, .50, .36), 0, -3.05, .50, .3)
    [pecas_de(P, lambda L=L: caixote(P, L, L * .75), x, y, 0, a) for x, y, L, a in ((-1.35, -2.80, .62, .1), (-1.25, -2.78, .5, .4))][:1]; pecas_de(P, lambda: barril(P, .25, .46), 1.35, -2.75); saco(P, 1.05, -3.05, 0, .24); cede(P, .14, .06)
def quartel(P):
    corpo(P, 5.4, 2.6, 1.45, "pedra", porta=0., folha="#6e2a26"); telhado(P, 5.4, 2.6, 1.45, 2.4, cobre=tl(VINHO), tons=VINHO, cor=PEDRAQ, acab="pedra"); P.move(T(-.35, .30, 0)); m = P.marca(); P.add(cubo(-.95, .95, -.95, .95, 0, 2.7), PEDRAQ, "pedra"); [lado(P, i, 1.9, 1.9, lambda C: (vao(P, 0, 1.7, .26, .5, folha=None), fiada(P, -.95, .95, 0, 2.66, .40, .26, .24, PEDRAQ), [P.add(bloco(.34, .28, .26, k + 3, .06, .2).t(T(x, 0, 2.86)), ["#b3a68f", "#bdb098"], "pedra") for k, x in enumerate((-.78, 0, .78))])) for i in range(4)]
    lajes(P, -.8, .8, -.8, .8, 2.64, .40, .08, ["#8f836f", "#81755f"]); P.add(cil(.04, 1.0, 8), MAD, "madeira", T(-.4, .4, 2.7)); P.add(grade(0, .95, -.22, .22, 18, 8, lambda X, Y: (X, Y * (1 - .3 * X) + .06 * np.sin(X * 7), 3.55 + .05 * np.sin(X * 8))), "#a8342f", "tecido", T(-.4, .4, 0) @ Rz(-.4)); P.move(T(2.45, -.10, 0), m)
    base_pedra(P, -1.2, .5, -1.75, -1.05); placa(P, -.35, -1.55, 1.36, "escudo", "#4a1f1c"); [viga(P, (-2.6 + i * .22, -1.25, .04), (-2.6 + i * .22, -1.02, 1.0), .04, .04, MAD) for i in range(6)]; [P.add(revol([(.04, 0), (.001, .20)], 6), "#c4cad0", "ferro", T(-2.6 + i * .22, -1.02, .98)) for i in range(6)]; cede(P, .06, .03)
def prisao(P):
    corpo(P, 3.6, 3.2, 1.75, "pedra", porta=0., folha=None, tijolo=["#7f7b74", "#716d66", "#8c8880"], luz=False); lajes(P, -1.6, 1.6, -1.4, 1.4, 1.72, .48, .10, ["#77726a", "#6a665e", "#837e75"]); T0 = ["#8f8a82", "#7f7b74"]
    for s in (-1, 1): fiada(P, -1.85, 1.85, s * 1.55, 1.74, .44, .34, .26, T0); fiada(P, -1.4, 1.4, s * 1.70, 1.74, .44, .34, .26, T0, eixo="y"); [P.add(bloco(.40, .36, .30, i + 5, .06, .22).t(T(x, s * 1.55, 1.96)), T0, "pedra") for i, x in enumerate((-1.68, -.56, .56, 1.68))]
    P.add(cubo(-.62, .62, -.30, .72, 1.76, 1.82), "#2a2624", "liso"); [viga(P, (x, -.34, 1.88), (x, .76, 1.88), .06, .06, FERRO, "ferro", 0) for x in np.linspace(-.55, .55, 6)]; [viga(P, (-.66, y, 1.92), (.66, y, 1.92), .06, .05, FERRO, "ferro", 0) for y in (-.05, .48)]; P.move(T(0, .3, 0)); base_pedra(P, -1.1, 1.1, -2.0, -1.35); placa(P, 0, -1.72, 1.50, "grade", "#2f2c2b"); cede(P, .03, .03)
def mansao(P, tons, folha, modo):
    T0 = ["#d9ccb0", "#cdbfa2", "#e2d6bc"]; cb = tl(tons, "ardosia", "ardosia") if modo == 0 else tl(tons); ac = "ardosia" if modo == 0 else "telha"; tp = "quina" if modo == 0 else "redonda"; corpo(P, 4.6, 2.8, 1.9, "pedra", porta=0., folha=folha, tijolo=T0); quatro(P, 4.6, 2.8, 1.9, 2.85, 1.35, tons, cb, acab=ac, tipo=tp)
    if modo == 0:
        m = P.marca(); P.add(cil(.98, 2.35, 26), T0, "pedra"); [lado(P, i, 1.9, 1.9, lambda C: vao(P, 0, 1.45, .3, .48, folha=None, luz=True)) for i in range(4)]; cone_telhas(P, 1.18, 2.28, 3.55, .30, .34, "ardosia", tons, "ardosia"); P.add(bola(.09, .09, .13).t(T(0, 0, 3.60)), OURO, "ouro"); P.move(T(2.0, -1.05, 0), m)
        chamine(P, -1.55, .55, 1.8, 3.15, .52, .52)
    else:
        for s in (-1, 1): m = P.marca(); corpo(P, 1.5, 1.5, 1.9, "pedra", porta=None, folha=folha, tijolo=T0, vazio=(2,)); telhado(P, 1.5, 1.5, 1.9, 2.65, eixo="y", cobre=cb, tons=tons, cor=T0, acab="pedra", pontas=(-1,), oit=T0, cacab=ac); P.move(T(s * 1.55, -1.75, 0), m)
        chamine(P, -.70, .60, 1.8, 3.2, .52, .52); chamine(P, .95, .60, 1.8, 3.2, .52, .52)
    P.move(T(0, .75, 0)); base_pedra(P, -.75, .75, -2.2, -.70)
    for s in (-1, 1): flor_vaso(P, s * .95, -2.05, .0, .22)
    [P.add(cil(.13, .85, 12, .03), T0, "pedra", T(s * .55, -1.05, 0)) for s in (-1, 1)]; P.add(cubo(-.80, .80, -1.25, -.62, .85, .96), T0, "pedra"); cede(P, .04, .02)
VERDES = ["#5f7534", "#6f8238", "#55692f"]
def sobrado(P, i):
    """Casa estreita de cidade, colada nas vizinhas: frente curta, dois andares."""
    L, W, tons, cb, folha, reb, eixo, z1 = [(2.7, 3.3, BARRO, tl(BARRO), "#4f7a72", REBOCO, "y", 2.75), (3.1, 3.0, VINHO, tl(VINHO), "#a5763a", ["#e0cdb4", "#d5c0a4"], "x", 2.65), (2.6, 3.5, AZUL, tl(AZUL), "#8e4a3a", ["#d5d0b8", "#c9c3a8"], "y", 2.95), (3.3, 2.9, OCRE, tl(OCRE), "#5a6f8a", ["#e8d3a8", "#dcc492"], "x", 2.6), (2.8, 3.2, TABUINHA, tl(TABUINHA, "chata", "madeira_velha", .26, .42, jit=.09, falta=.03), "#6b7f5a", REBOCO, "y", 2.7)][i]; h = 1.62; px = -.55 if i % 2 else .5
    corpo(P, L, W, h, "enxaimel", porta=px, folha=folha, reboco=reb); a, b = (W, L) if eixo == "y" else (L, W); telhado(P, a, b, h, z1, eixo=eixo, cobre=cb, tons=tons, aba=.22, cacab="madeira_velha" if i == 4 else "telha", cume="quina" if i == 4 else "redonda"); chamine(P, (L / 2 - .5) * (1 if i % 2 else -1), W / 2 - .75, h, z1 + .30, .42, .42)
    if i == 1: trapeira(P, .55, -.85, 1.05, .95, 1.80, 2.32, cb, tons)
    if i == 3: alpendre(P, px, -W / 2 - .02, 1.3, .55, .92, 1.20, cb)
    if i == 2: tabuas(P, -.8, .8, -W / 2 - .42, -W / 2 + .1, 1.0, .16, .05, MADC); [viga(P, (x, -W / 2 - .40, 1.03), (x, -W / 2 - .40, 1.28), .045, .045, MAD) for x in np.linspace(-.76, .76, 7)]; viga(P, (-.8, -W / 2 - .40, 1.30), (.8, -W / 2 - .40, 1.30), .06, .05, MAD)
    cede(P, .13, .05)
def casebre(P, i):
    """Barraco do cortiço: tábua torta, remendo e telhado cansado."""
    if i == 0: corpo(P, 2.3, 2.0, 1.05, "tabua", porta=.35, vazio=(2,)); telhado(P, 2.3, 2.0, 1.05, 1.75, cobre=pl, cor=MADC, acab="madeira_velha", aba=.20, cumeeira_=False); viga(P, (-1.4, 0, 1.88), (1.4, 0, 1.88), .10, .10, MAD)
    elif i == 1:
        corpo(P, 2.2, 2.2, 1.0, "tabua", porta=-.3, vazio=(1,)); m = P.marca(); tabuas(P, -1.35, 1.35, -1.35, 1.35, 0, .26, .06, TABUINHA + ["#6f7466"], "madeira_velha", eixo="y", onda=.02, falta=.07, ponta=.16, giro=.03); [viga(P, (-1.25, y, .08), (1.25, y, .08), .10, .05, MAD) for y in (-.7, .75)]; remendo(P, lambda X, Y: X * 0 + .10, .45, .25, .85, .70, .15, "#8c6a52"); [P.add(pedra(.12, .10, .08, k, 8, .1, 3).t(T(x, y, .08)), PEDRAQ, "pedra") for k, (x, y) in enumerate(((-.9, .5), (.8, -.8), (-.3, -.95)))]; P.move(T(0, 0, 1.18) @ Rx(-.16), m); P.add(cubo(-1.05, 1.05, .8, 1.06, 1.0, 1.25), MADC, "madeira_velha")
    else: corpo(P, 2.0, 2.5, 1.35, "tabua", porta=0.); telhado(P, 2.5, 2.0, 1.35, 2.05, eixo="y", cobre=tl(TABUINHA, "chata", "madeira_velha", .28, .44, jit=.12, falta=.09), tons=TABUINHA, cor=MADC, acab="madeira_velha", aba=.18, cacab="madeira_velha", cume="quina"); viga(P, (1.05, .3, 0), (1.35, .3, 1.0), .10, .10, MAD); P.add(cil(.06, .8, 8), FERRO, "ferro", T(-.55, .6, 1.5))
    cede(P, .30, .13)

# ---------------------------------------------------------------- templos
def degraus(P, L, W, n, cor, y=0, h=.10, passo=.22, acab="pedra"):
    for i in range(n): d = (n - 1 - i) * passo; P.add(bloco(L + 2 * d, W + 2 * d, h * (i + 1), i, .008, .10).t(T(0, y, 0)), cor, acab)
def templo_sol(P):
    """Rotunda clara, cúpula dourada com raios e pórtico de colunas."""
    P.add(cil(2.55, .12, 44, .03), MARMORE, "concreto"); P.add(cil(2.35, .24, 44, .03), MARMORE, "concreto"); P.add(cil(1.62, 1.75, 40), MARMORE, "concreto"); [P.add(caixa(.30, .10, .80, .02), VIDRO, "luz", Rz(a) @ T(0, -1.60, .70), brilho=.35) for a in np.arange(12) * TAU / 12 if abs(a) > .3]
    for k in range(14): a = k / 14 * TAU + TAU / 28; P.add(cil(.15, 1.32, 14, .03), MARMORE, "concreto", T(math.cos(a) * 2.02, math.sin(a) * 2.02, .24)); P.add(caixa(.38, .38, .09, .02), MARMORE, "concreto", T(math.cos(a) * 2.02, math.sin(a) * 2.02, 1.52) @ Rz(a))
    P.add(revol([(1.5, 1.60), (2.28, 1.60), (2.30, 1.80), (2.20, 1.84), (1.62, 1.98)], 44, tampa=False), MARMORE, "concreto"); P.add(revol([(1.66, 1.92), (1.66, 2.06), (1.58, 2.10)], 44, tampa=False), MARMORE, "concreto")
    P.add(revol([(1.56, 2.05), (1.50, 2.35), (1.30, 2.72), (.98, 3.02), (.55, 3.22), (.18, 3.30)], 48), ["#d3a83e", "#c79a34"], "ouro"); [P.add(tubo([(math.cos(a) * r_, math.sin(a) * r_, z) for r_, z in ((1.58, 2.08), (1.52, 2.36), (1.32, 2.74), (1.0, 3.05), (.56, 3.25), (.2, 3.33))], .045, 6), "#f0d58a", "ouro") for a in np.arange(16) * TAU / 16]
    P.add(cil(.26, .30, 12, .03), MARMORE, "concreto", T(0, 0, 3.26)); simbolo(P, T(0, 0, 3.58), "sol", "#ffd86a", 1.35)
    m = P.marca(); [P.add(cubo(-1.05, 1.05, -.62 - i * .16, .6, 0, .24 - i * .08), MARMORE, "concreto") for i in range(3)]; [P.add(cil(.16, 1.32, 14, .03), MARMORE, "concreto", T(x, -.32, .24)) for x in (-.78, .78)]; P.add(cubo(-1.05, 1.05, -.55, .5, 1.56, 1.74), MARMORE, "concreto"); telhado_duas_aguas(P, 1.25, 2.3, 1.70, 2.15, y=0, eixo="y", cobre=tl(MARMORE, "chata", "pedra", .30, .34), oitao=MARMORE, corpo=False); P.move(T(0, -2.35, 0), m)
    [brazeiro_(P, s * 1.38, -2.75) for s in (-1, 1)]
def brazeiro_(P, x, y): P.add(revol([(.16, 0), (.08, .08), (.07, .38), (.20, .48), (.24, .58)], 14), "#a8842f", "ouro", T(x, y, 0)); chamas(P, x, y, .56, .15, .26, 8)
def templo_colunas(P):
    """Templo de colunata: adro aberto com colunas soltas na frente, corpo coberto atrás. Comércio, justiça ou sabedoria."""
    degraus(P, 3.9, 5.2, 3, MARMORE, h=.09, passo=.20); z = .27; P.add(cubo(-1.35, 1.35, -.62, 2.25, z, 1.75), MARMORE, "pedra"); m = P.marca(); porta_(P, 0, 1.05, .8); P.move(T(0, -.62, z), m); lajes(P, -1.8, 1.8, -2.45, -.7, z - .03, .52, .06, MARMORE, irr=.04)
    def col(x, y, h=1.32): P.add(cil(.17, h, 14, .03), MARMORE, "pedra", T(x, y, z)); P.add(caixa(.42, .42, .10, .02), MARMORE, "pedra", T(x, y, z + h)); P.add(cil(.23, .09, 14, .02), MARMORE, "pedra", T(x, y, z))
    [col(s * 1.70, y) for y in np.linspace(-.55, 2.35, 5) for s in (-1, 1)]; [col(x, 2.35) for x in (-.6, .6)]; [col(s * 1.62, y, 1.15) for y in (-2.25, -1.45) for s in (-1, 1)]; [P.add(bola(.15, sub=2).t(T(s * 1.62, y, z + 1.36)), OURO, "ouro") for y in (-2.25, -1.45) for s in (-1, 1)]; [viga(P, (s * 1.62, -2.35, z + 1.30), (s * 1.62, -1.35, z + 1.30), .22, .10, MARMORE, "pedra", 0) for s in (-1, 1)]
    P.add(cubo(-1.98, 1.98, -.80, 2.60, z + 1.40, z + 1.56), MARMORE, "pedra"); m = P.marca(); telhado_duas_aguas(P, 3.7, 4.3, z + 1.54, z + 2.35, eixo="y", cobre=tl(["#8fa6b0", "#80979f", "#9db3bb", "#738a94"], "chata", "telha_limpa", .34, .40), oitao=MARMORE, corpo=False); empena(P, 3.45, 3.9, z + 1.54, z + 2.28, eixo="y", cor=MARMORE, acab="concreto", madeira=False); cumeeira(P, (0, -1.88, z + 2.40), (0, 1.88, z + 2.40), .14, .40, MARMORE, "telha_limpa", tipo="quina"); P.move(T(0, .90, 0), m)
    [P.add(revol([(.10, 0), (.16, .06), (.05, .18), (.12, .30), (.001, .42)], 10), OURO, "ouro", T(x, y, zz)) for x, y, zz in ((0, -.95, z + 2.42), (0, 2.75, z + 2.42), (-2.1, -.85, z + 1.66), (2.1, -.85, z + 1.66), (-2.1, 2.65, z + 1.66), (2.1, 2.65, z + 1.66))]
    P.add(bloco(1.0, .56, .5, 4, .02, .14).t(T(0, -1.75, z)), MARMORE, "pedra"); simbolo(P, T(0, -1.75, z + .50), "balanca", k=1.0); brazeiro_(P, -.95, -2.95); brazeiro_(P, .95, -2.95)
def templo_noite(P):
    """Templo escuro de agulhas: lua, morte ou magia."""
    T0 = ["#6b6a78", "#5d5c6a", "#787786"]; AR = ["#4a5266", "#3f475a", "#566074", "#363d4e"]; ca = tl(AR, "ardosia", "ardosia"); corpo(P, 2.7, 5.0, 1.75, "pedra", porta=0., folha=None, tijolo=T0, vazio=(2,)); telhado(P, 5.0, 2.7, 1.75, 3.05, eixo="y", cobre=ca, tons=AR, cor=T0, acab="pedra", cume="quina", cacab="ardosia", oit=T0, aba=.18)
    m = P.marca(); corpo(P, 4.5, 1.5, 1.7, "pedra", porta=None, folha=None, tijolo=T0); telhado(P, 4.5, 1.5, 1.7, 2.55, cobre=ca, tons=AR, cor=T0, acab="pedra", cume="quina", cacab="ardosia", oit=T0, aba=.14); P.move(T(0, .85, 0), m)
    for x, y, h in ((-1.55, -2.35, 2.5), (1.55, -2.35, 2.5), (-1.55, 2.35, 2.1), (1.55, 2.35, 2.1)): m = P.marca(); P.add(caixa(.62, .62, h, .03), T0, "pedra"); P.add(revol([(.44, 0), (.40, .06), (.001, 1.25)], 4).duro(), AR, "ardosia", T(0, 0, h) @ Rz(math.pi / 4)); P.add(bola(.06, sub=2).t(T(0, 0, h + 1.27)), "#c8ccd6", "ouro"); P.move(T(x, y, 0), m)
    P.add(cil(.62, 1.0, 8, .03), T0, "pedra", T(0, .85, 2.3)); P.add(revol([(.78, 0), (.70, .05), (.001, 1.05)], 8).duro(), AR, "ardosia", T(0, .85, 3.25)); simbolo(P, T(0, .30, 3.58) @ Rx(.45), "lua", "#eef0f4", 1.25); [P.add(caixa(.10, .34, .75, .02), "#8fb0ff", "luz", T(s * 1.36, y, .65), brilho=.35) for s in (-1, 1) for y in (-1.4, -.4, 1.95)]; P.add(cil(.34, .06, 20, .01), "#a9c0ff", "luz", T(0, -2.52, 1.55) @ Rx(1.571), brilho=.4); base_pedra(P, -.9, .9, -3.25, -2.6); P.move(np.eye(4))
def templo_bosque(P):
    """Bosque sagrado: círculo de pedras em pé, altar e o carvalho velho."""
    P.add(extr(disco(2.75, 40, .06, 3), -.01, .04, .01), "#7d7748", "terra"); lajes(P, -.5, .5, -2.8, -.9, .02, .5, .06, PEDRAQ, irr=.14); lajes(P, -2.2, 2.2, -2.2, 2.2, .02, .55, .05, PEDRAQ, irr=.16, vao=.86, forma=lambda x, y: 1.75 < math.hypot(x, y) < 2.15)
    n = 11
    for i in range(n):
        a = -math.pi / 2 + (i + .5) / n * TAU; m = pedra(.26, .17, .62, i * 3, 12, .08, 3); P.add(m.func(lambda v: v * [1, 1, 1.35]), PEDRAQ, "pedra_musgo", T(math.cos(a) * 2.45, math.sin(a) * 2.45, .2) @ Rz(a + math.pi / 2))
        if i % 3 == 1: b = -math.pi / 2 + (i + 1.5) / n * TAU; p, q = np.array([math.cos(a) * 2.45, math.sin(a) * 2.45, 1.25]), np.array([math.cos(b) * 2.45, math.sin(b) * 2.45, 1.25]); P.add(bloco(np.linalg.norm(q - p) + .3, .36, .24, i, .10, .2).t(T(*((p + q) / 2)) @ Rz(math.atan2(*(q - p)[1::-1]))), PEDRAQ, "pedra_musgo")
    m = P.marca(); copa(P, 1.45, 2.7, ["#7f8f3a", "#8f9a44", "#6d7f34", "#b0a048"], tipo="lobada", folha=(.20, .145), rt=(.36, .52)); P.move(T(0, .45, 0), m); P.add(bloco(1.0, .5, .42, 7, .08, .2).t(T(0, -1.35, 0)), PEDRAQ, "pedra_musgo"); simbolo(P, T(0, -1.35, .43), "folha", k=.6); vela(P, -.36, -1.35, .42); vela(P, .36, -1.35, .42); [musgo(P, [(x, y, .06)], .12) for x, y in ((-1.6, -.9), (1.7, .2), (-1.2, 1.7))]
def templo_forja(P):
    """Templo octogonal de pedra com a grande fornalha aberta no meio: ofício, fogo ou terra."""
    T0 = ["#8f8474", "#807667", "#9c9180"]; P.add(cil(2.55, .14, 8, .03), T0, "pedra", Rz(TAU / 16)); P.add(revol([(2.15, 0), (2.15, 1.75), (1.7, 1.75)], 8, tampa=False).duro(), T0, "pedra", Rz(TAU / 16))
    for k in range(8):
        a = k / 8 * TAU - math.pi / 2; m = P.marca(); L = 2 * 2.42 * math.tan(math.pi / 8); telhas(P, (-L / 2, -2.24, 1.66), (1, 0, 0), (0, .80, .60), [(0, 0), (L, 0), (L * .5 + .34, 1.75), (L * .5 - .34, 1.75)], .34, .36, "escama", BARRO); P.move(Rz(a + math.pi / 2), m); b = a + TAU / 16; P.add(caixa(.40, .50, 1.9, .05), T0, "pedra", T(math.cos(b) * 2.28, math.sin(b) * 2.28, 0) @ Rz(b + math.pi / 2)); cumeeira(P, (math.cos(b) * 2.42, math.sin(b) * 2.42, 1.72), (math.cos(b) * .95, math.sin(b) * .95, 2.75), .13, .36, BARRO)
    [lado(P, i, 3.98, 3.98, (lambda C: porta_(P, 0, 1.0, .9)) if i == 0 else (lambda C: vao(P, 0, .7, .5, .7, folha=None, luz=True))) for i in range(4)]; P.add(revol([(1.02, 0), (.98, 2.95), (.74, 2.95), (.70, 2.4), (.001, 2.4)], 8).duro(), T0, "pedra", Rz(TAU / 16)); anel_pedra(P, .86, 2.86, 8, .30, .22, ["#a89c88", "#b5a994"]); brasas(P, 0, 0, 2.44, .58, 60); chamas(P, 0, 0, 2.48, .46, .75, 20)
    m = P.marca(); P.add(caixa(1.3, .5, .30, .03), T0, "pedra"); P.add(extr([(-.42, -.12), (.26, -.12), (.52, 0), (.26, .12), (-.42, .12)], .44, .66, .03), "#8b9096", "metal"); P.add(caixa(.36, .24, .16, .02), "#7b8086", "metal", T(-.05, 0, .30)); P.move(T(0, -2.85, 0), m)

# ---------------------------------------------------------------- arena, muralha, portão, ponte, porto
def arena(P):
    """Anfiteatro: arquibancada em anéis, areia no meio, toldos e bandeiras."""
    T0 = ["#c0ad8a", "#b19e7c", "#cdbb98"]; esc = 4.5
    P.add(extr(disco(2.15, 40), -.01, .05, .01), "#d8b878", "terra"); P.add(revol([(2.15, .02), (2.15, .62), (2.35, .62)], 48, tampa=False), T0, "concreto")
    for k in range(6): r0 = 2.35 + k * .33; z = .62 + k * .24; P.add(revol([(r0, z - .24), (r0, z), (r0 + .34, z)], 60, tampa=False), T0, "concreto"); n = int(r0 * 7); [P.add(bloco(TAU * r0 / n * .94, .24, .10, i + k * 40, .05, .2).t(Rz(i / n * TAU + k * .3) @ T(r0 + .17, 0, z - .04) @ Rz(math.pi / 2)), T0, "pedra", var=.10) for i in range(n)]
    P.add(revol([(4.33, 0), (4.38, 1.95), (4.30, 2.12), (4.05, 2.12), (4.05, 1.8)], 64, tampa=False), T0, "concreto"); [P.add(caixa(.34, .30, 1.0, .03), "#4a3c30", "liso", Rz(a) @ T(0, -4.28, .10)) for a in np.arange(24) * TAU / 24]; [P.add(caixa(.18, .20, 2.2, .03), T0, "pedra", Rz(a + TAU / 48) @ T(0, -4.38, 0)) for a in np.arange(24) * TAU / 24]
    for a in np.arange(8) * TAU / 8 + TAU / 16: [P.add(caixa(.42, .34, .13, .02), "#a5926f", "pedra", Rz(a) @ T(0, -2.52 - i * .33, .62 + i * .24)) for i in range(6)]
    for a in (0, math.pi): P.add(caixa(1.0, 2.3, .06, .01), "#b89c6c", "terra", Rz(a) @ T(0, -3.25, .0)); P.add(cubo(-.72, .72, -4.42, -2.1, 1.25, 1.45), T0, "pedra", Rz(a)); [P.add(cubo(s * .62 - .12, s * .62 + .12, -4.42, -2.15, 0, 1.30), T0, "pedra", Rz(a)) for s in (-1, 1)]; [viga(P, (Rz(a) @ [x, -2.12, .0, 1])[:3], (Rz(a) @ [x, -2.12, 1.2, 1])[:3], .05, .05, FERRO, "ferro", 0) for x in np.linspace(-.4, .4, 5)]
    for i, a in enumerate(np.arange(10) * TAU / 10 + .31):
        P.add(cil(.035, .95, 7), MAD, "madeira", Rz(a) @ T(0, -4.2, 2.1)); c = ["#a8342f", "#c79a3a", "#2f5a7a"][i % 3]; P.add(grade(0, .72, -.15, .15, 14, 5, lambda X, Y: (X, Y * (1 - .8 * X) + .04 * np.sin(X * 9), 2.98 + .03 * np.sin(X * 11))), c, "tecido", Rz(a) @ T(0, -4.2, 0) @ Rz(-a - .4))
    m = P.marca(); toldo(P, 0, 0, 2.0, 1.0, 2.62, "#a8342f", "#e6d2a0", 7); P.add(cubo(-.85, .85, -.95, -.05, 1.5, 1.62), MADC, "madeira"); P.move(T(0, 4.05, 0) @ Rz(0), m); [P.add(bola(.10, .06, .05, i, .2, 2).t(T(x, y, .05)), "#9c6a4a", "terra") for i, (x, y) in enumerate(((.6, .4), (-.8, -.3), (.2, -.9)))]; [(P.add(cil(.05, .75, 8), MAD, "madeira", T(x, y, .04))) for x, y in ((-1.0, .9), (1.1, .8), (.9, -.8))]
def muralha(P, C=4.0):
    """Trecho de muralha para emendar: caminho de ronda com ameias dos dois lados. Frente (fora) para baixo."""
    P.add(cubo(-C / 2, C / 2, -.58, .58, 0, 1.95, .001), PEDRAQ[1], "pedra"); [fiada(P, -C / 2, C / 2, s * .58, z, .55, .14, .30, PEDRAQ, irr=.06) for s in (-1, 1) for z in np.arange(0, 1.9, .30)]
    lajes(P, -C / 2, C / 2, -.44, .44, 1.92, .44, .08, ["#8f836f", "#81755f", "#9b8e78"], irr=.05); fiada(P, -C / 2, C / 2, -.56, 1.92, .50, .30, .24, PEDRAQ); fiada(P, -C / 2, C / 2, .58, 1.92, .50, .20, .16, PEDRAQ)
    for k in range(5): P.add(bloco(.46, .32, .38, k + 9, .07, .22).t(T(-C / 2 + (k + .5) * C / 5, -.56, 2.12)), ["#b3a68f", "#bdb098", "#a89b84"], "pedra")
    [musgo(P, [(x, -.40, 2.0)], .07) for x in (-1.3, .9)]
def torre_muro(P):
    """Torre redonda de muralha com telhado, maior que a quadrada."""
    P.add(cil(1.62, 2.75, 36, r2=1.50), PEDRAQ, "pedra"); P.add(revol([(1.74, 0), (1.70, .28), (1.56, .45)], 36, .02, tampa=False), PEDRAQ, "pedra"); [anel_pedra(P, 1.52, z, 21, .16, .28, PEDRAQ, irr=.06) for z in np.arange(.5, 2.5, .62)]; [lado(P, i, 3.0, 3.0, lambda C: P.add(caixa(.13, .12, .62, .01), "#231d19", "liso", T(0, -.05, 1.35))) for i in range(4)]
    P.add(revol([(1.5, 2.5), (1.78, 2.68), (1.78, 2.90), (1.4, 2.90)], 36, tampa=False), PEDRAQ, "pedra"); anel_pedra(P, 1.62, 2.88, 13, .30, .40, ["#b3a68f", "#a39580", "#bdb098"], vao=.60); lajes(P, -1.4, 1.4, -1.4, 1.4, 2.84, .42, .08, ["#8f836f", "#81755f"], forma=lambda x, y: math.hypot(x, y) < 1.38); m = P.marca(); cone_telhas(P, 1.22, 2.95, 4.15, .32, .34, tons=VINHO); P.add(cil(.03, .55, 7), OURO, "ouro", T(0, 0, 4.05)); P.add(grade(0, .80, -.16, .16, 16, 6, lambda X, Y: (X, Y * (1 - .6 * X) + .05 * np.sin(X * 8), 4.42 + .03 * np.sin(X * 9))), "#a8342f", "tecido", Rz(-.5))
def portao(P):
    """Portão de cidade: duas torres, passagem de três quadrados e adarve por cima. A estrada passa por baixo."""
    for s in (-1, 1):
        m = P.marca(); P.add(cil(1.30, 2.95, 32, r2=1.22), PEDRAQ, "pedra"); [anel_pedra(P, 1.24, z, 17, .15, .28, PEDRAQ, irr=.06) for z in np.arange(.2, 2.6, .62)]; P.add(revol([(1.24, 2.7), (1.48, 2.86), (1.48, 3.06), (1.1, 3.06)], 32, tampa=False), PEDRAQ, "pedra"); anel_pedra(P, 1.34, 3.04, 12, .28, .36, ["#b3a68f", "#a39580", "#bdb098"], vao=.60); lajes(P, -1.2, 1.2, -1.2, 1.2, 3.0, .40, .08, ["#8f836f", "#81755f"], forma=lambda x, y: math.hypot(x, y) < 1.15); cone_telhas(P, 1.0, 3.1, 4.05, .30, .32, tons=VINHO); P.add(bola(.08, .08, .12).t(T(0, 0, 4.08)), OURO, "ouro"); P.move(T(s * 2.70, 0, 0), m); [P.add(caixa(.13, .12, .55, .01), "#231d19", "liso", T(s * 2.70, y, 1.5)) for y in (-1.28, 1.28)]
    P.add(cubo(-1.6, 1.6, -.95, .95, 1.45, 2.35), PEDRAQ, "pedra"); [fiada(P, -1.6, 1.6, s * .95, z, .46, .16, .30, PEDRAQ, irr=.06) for s in (-1, 1) for z in (1.45, 1.75, 2.05)]; lajes(P, -1.5, 1.5, -.80, .80, 2.32, .44, .08, ["#8f836f", "#81755f", "#9b8e78"]); [fiada(P, -1.55, 1.55, s * .88, 2.36, .44, .28, .22, PEDRAQ) for s in (-1, 1)]; [P.add(bloco(.42, .32, .36, k + (s > 0) * 9, .07, .22).t(T(-1.2 + k * .8, s * .88, 2.54)), ["#b3a68f", "#bdb098"], "pedra") for k in range(4) for s in (-1, 1)]
    [viga(P, (x, -.72, .55), (x, -.72, 1.5), .08, .08, FERRO, "ferro", 0) for x in np.linspace(-1.2, 1.2, 7)]; [viga(P, (-1.35, -.72, z), (1.35, -.72, z), .07, .07, FERRO, "ferro", 0) for z in (.75, 1.15)]; P.add(grade(-.42, .42, 0, 1.0, 14, 14, lambda X, Y: (X + 0, -1.06 - Y * .16 + .03 * np.sin(X * 10), 2.35 - Y * .95)), "#a8342f", "tecido"); simbolo(P, T(0, -1.20, 1.88) @ Rx(1.35), "torre", k=.7); [tocha_(P, s * 1.45, -1.0) for s in (-1, 1)]; P.add(cubo(-.45, .45, -.35, .35, 2.38, 2.44), MAD, "madeira")
def tocha_(P, x, y): viga(P, (x, y, 1.15), (x, y - .22, 1.38), .06, .06, FERRO, "ferro", 0); chamas(P, x, y - .24, 1.38, .10, .22, 7)
def ponte_pedra(P, C=4.0, W=3.4):
    """Trecho de ponte de pedra para emendar no eixo vertical, com parapeito."""
    P.add(cubo(-W / 2, W / 2, -C / 2, C / 2, .0, .42, .001), PEDRAQ[1], "pedra"); lajes(P, -W / 2 + .26, W / 2 - .26, -C / 2, C / 2, .38, .46, .09, ["#a39580", "#94866f", "#aea088"], irr=.05)
    for s in (-1, 1): fiada(P, -C / 2, C / 2, s * (W / 2 - .13), .36, .52, .28, .34, PEDRAQ, eixo="y"); fiada(P, -C / 2, C / 2, s * (W / 2 - .13), .68, .60, .34, .12, ["#b3a68f", "#bdb098"], eixo="y"); P.add(bloco(.44, .56, .92, 3 + s, .05, .2).t(T(s * (W / 2 - .10), 0, .2)), ["#b3a68f"], "pedra"); P.add(caixa(.62, .34, .12, .03), ["#bdb098"], "pedra", T(s * (W / 2 - .10), 0, 1.06) @ Rz(math.pi / 2)); P.add(extr([(-.55, -.35), (.55, -.35), (.55, .35), (-.55, .35)], 0, .30, .1), PEDRAQ, "pedra_musgo", T(s * (W / 2 - .02), 0, 0) @ Rz(math.pi / 2))
def guindaste(P):
    base_pedra(P, -.9, .9, -.9, .9); P.add(caixa(1.1, 1.1, .5, .04), MAD, "madeira"); P.add(cil(.14, 2.2, 10), MAD, "madeira", T(0, 0, .3)); viga(P, (0, .75, 1.35), (0, -2.1, 2.55), .18, .18, MADC); viga(P, (0, 0, 1.2), (0, -1.2, 2.1), .12, .12, MAD); m = P.marca(); roda_madeira(P, .62, T(.42, .42, .95) @ Ry(1.15)); corda(P, [(0, -2.05, 2.5), (.02, -2.05, 1.6), (0, -2.05, .8)], .025); pecas_de(P, lambda: caixote(P, .55, .40), 0, -2.05, .42, .4); corda(P, [(0, .1, 2.0), (0, -1.0, 2.2), (0, -2.0, 2.58)], .02)

# ---------------------------------------------------------------- estátuas
def figura(P, cor, acab, z, saia=.34, ombro=.33, h=1., mao_d=(.36, -.36, .72), mao_e=(-.36, -.30, .70), manto=None, cabelo=False, capuz=False, y=.12):
    """Figura em pé, feita para se ler de cima: ombros largos, manto aberto atrás e mãos longe do corpo. Devolve as mãos no mundo."""
    m = P.marca(); P.add(revol([(saia, 0), (saia * .93, .3), (.25, .60), (.19, .82)], 24, .10, P.semente % 50), cor, acab)
    M_ = manto or cor; P.add(grade(-1, 1, 0, 1, 34, 14, lambda X, Y: (X * (.29 + .26 * Y), .06 + .46 * Y * np.sqrt(np.maximum(0, 1 - (X * .8) ** 2)), .90 - .84 * Y ** 1.25 + .035 * np.sin(X * 13) * Y)), M_, acab)
    P.add(bola(ombro + .03, .17, .14, 2, .06).t(T(0, 0, .84)), cor, acab); [P.add(bola(.14, .15, .13, 4, .05).t(T(s * ombro * .92, 0, .88)), cor, acab) for s in (-1, 1)]
    for s, q in ((1, mao_d), (-1, mao_e)): a = np.array([s * ombro * .92, 0, .86]); b = np.array(q, float); c = (a + b) / 2 + [s * .08, -.02, -.04]; P.add(tubo([a, c, b], [.10, .085, .065], 10), cor, acab); P.add(bola(.075, sub=2).t(T(*b)), cor, acab)
    P.add(cil(.07, .16, 10), cor, acab, T(0, -.01, .90)); P.add(bola(.145, .165, .165, 1, .03).t(T(0, -.02, 1.12)), cor, acab)
    if cabelo: P.add(grade(-1, 1, 0, 1, 20, 12, lambda X, Y: (X * (.15 + .05 * Y), .04 + .30 * Y, 1.27 - .42 * Y ** 1.6 - .10 * X * X + .015 * np.sin(X * 14))), M_, acab)
    if capuz: P.add(revol([(.24, .80), (.23, 1.05), (.17, 1.24), (.02, 1.36)], 18, .04), M_, acab, T(0, .05, 0)); P.add(bola(.12, .07, .12, sub=2).t(T(0, -.16, 1.10)), "#1d1b20", "liso")
    P.move(T(0, y, z) @ E(1, 1, h), m); return [np.array([q[0], q[1] + y, z + q[2] * h]) for q in (mao_d, mao_e)]
def coroa(P, z, y=.10, cor=OURO, R=.15): P.add(revol([(R, 0), (R + .02, .02), (R + .02, .10), (R, .10)], 16, tampa=False), cor, "ouro", T(0, y, z)); [P.add(revol([(.035, 0), (.001, .11)], 5), cor, "ouro", T(math.cos(a) * R, y + math.sin(a) * R, z + .08)) for a in np.arange(7) * TAU / 7]
def pedestal(P, s=None, redondo=False, R=.82, h=.52, cor=PEDRAQ, acab="pedra_musgo", ouro="#d8b04a"):
    """Base com o símbolo dourado na frente, inclinado para cima."""
    if redondo: P.add(cil(R, .16, 30, .03), cor, "concreto"); P.add(cil(R * .84, .30, 30, .03), cor, "concreto"); P.add(cil(R * .66, h, 30, .03), cor, "concreto")
    else: P.add(bloco(R * 2, R * 2, .18, 3, .03, .16), cor, acab); P.add(bloco(R * 1.66, R * 1.66, .32, 4, .03, .16), cor, acab); P.add(bloco(R * 1.28, R * 1.20, h, 5, .03, .16).t(T(0, .05, 0)), cor, acab)
    if s: P.add(extr([(-.34, -.26), (.34, -.26), (.34, .26), (-.34, .26)], 0, .05, .02), "#4a4038", "pedra", T(0, -R * .80, .30) @ Rx(.45)); simbolo(P, T(0, -R * .80, .35) @ Rx(.45), s, ouro, .72)
def est_rei(P):
    pedestal(P, "torre", R=.90, h=.60); d, e = figura(P, COBREV, "metal", .60, .40, .36, 1.05, (.42, -.40, .80), (-.34, -.34, .74), COBREV); coroa(P, .60 + 1.24 * 1.05); P.add(tubo([d + [0, .25, -.35], d + [.02, -.30, .42]], .035, 8), OURO, "ouro"); P.add(bola(.10, sub=2).t(T(*(d + [.02, -.32, .46]))), OURO, "ouro"); P.add(bola(.11, sub=2).t(T(*(e + [0, -.02, .09]))), OURO, "ouro"); P.add(caixa(.05, .05, .14, .01), OURO, "ouro", T(*(e + [0, -.02, .18])))
def est_rainha(P):
    pedestal(P, "lua", True, R=.92, h=.58, cor=MARMORE, acab="pedra"); d, e = figura(P, MARMORE, "pedra", .58, .50, .30, 1.05, (.30, -.44, .84), (-.44, -.16, .62), ["#c9d0d4", "#bcc4c9"], cabelo=True); coroa(P, .58 + 1.25 * 1.05, R=.14); m = P.marca(); [P.add(bola(.055, sub=2).t(T(*(d + [math.cos(a) * .07, math.sin(a) * .07 - .02, .08]))), "#b8433a", "pintura") for a in np.arange(5) * TAU / 5]; P.add(bola(.05, sub=2).t(T(*(d + [0, -.02, .13]))), "#d8574a", "pintura")
def espada_(P, a, d, L=.85, cor="#c4ccc4", acab="metal", ouro=OURO): d = uni(d); a = np.asarray(a, float); l = uni(np.cross([0, 0, 1], d)); viga(P, a - d * .16, a + d * L, .085, .035, cor, acab, 0, .015); viga(P, a + d * .06 - l * .17, a + d * .06 + l * .17, .06, .06, ouro, "ouro", 0)
def escudo_(P, M, cor, acab): P.add(extr([(-.26, .24), (-.26, -.05), (-.15, -.28), (0, -.38), (.15, -.28), (.26, -.05), (.26, .24), (0, .29)][::-1], 0, .06, .03), cor, acab, M)
def est_heroi(P):
    pedestal(P, "espada", R=.90, h=.60); d, e = figura(P, BRONZE, "metal", .60, .36, .38, 1.05, (.50, -.10, 1.10), (-.42, -.34, .70), BRONZE); espada_(P, d, [.35, -.75, .55], .95, ["#93b09c"], "metal", BRONZE[2]); escudo_(P, T(*(e + [0, -.08, -.02])) @ Rx(.5), BRONZE, "metal"); P.add(varre([(0, .28, 1.78), (0, .16, 1.94), (0, .0, 1.96), (0, -.14, 1.82)], ret(.06, .09, .015)), BRONZE, "metal")
def est_maga(P):
    pedestal(P, "estrela", True, R=.88, h=.56); C = ["#a9a5b6", "#9b97a9"]; d, e = figura(P, C, "pedra", .56, .42, .30, 1.05, (.42, -.34, .80), (-.44, -.32, .84), C); P.add(tubo([d + [.02, .30, -.55], d + [0, -.12, .30]], .035, 8), COBREV, "metal"); P.add(bola(.10, sub=2).t(T(*(d + [0, -.16, .40]))), "#9fe0ff", "luz", brilho=.8); P.add(revol([(.34, 0), (.30, .03), (.16, .06), (.10, .30), (.001, .55)], 18, .05), C, "pedra", T(0, .10, .56 + 1.20)); P.add(bola(.09, .09, .05, sub=2).t(T(*(e + [0, 0, .12]))), "#ffd98a", "luz", brilho=.5)
def est_cavaleiro(P):
    P.add(bloco(1.7, 2.7, .20, 3, .02, .14), PEDRAQ, "pedra_musgo"); P.add(bloco(1.30, 2.30, .62, 4, .02, .14), PEDRAQ, "pedra_musgo"); cavalo(P, 0, .10, 0, BRONZE, .60); [b.update(cor=np.clip(np.repeat(P.cores(BRONZE, 1, .05), len(b["v"]), 0), 0, 1)) for b in P.blocos[2:]]; [b.update(par=np.stack([b["par"][:, 0], b["par"][:, 1], np.full(len(b["v"]), .55)], -1)) for b in P.blocos[2:]]
    d, e = figura(P, BRONZE, "metal", .60 + .62, .30, .33, .92, (.46, -.22, 1.02), (-.26, -.36, .60), BRONZE, y=.16); espada_(P, d, [.25, -.85, .35], .85, ["#93b09c"], "metal", BRONZE[2]); P.add(extr([(-.34, -.24), (.34, -.24), (.34, .24), (-.34, .24)], 0, .05, .02), "#4a4038", "pedra", T(0, -1.22, .36) @ Rx(.45)); simbolo(P, T(0, -1.22, .41) @ Rx(.45), "ferradura", k=.7)
def est_deus(P, s):
    """Um deus por símbolo: cada um com material, gesto e objeto próprios."""
    cor, ac = dict(sol=(["#d8b04a", "#c99f3c"], "ouro"), lua=(["#c3cad6", "#b2bac8"], "metal"), forja=(["#7d6a5a", "#6d5b4d"], "metal"), morte=(["#4c4a52", "#403e46"], "pedra"), natureza=(["#7c8560", "#6c7552"], "pedra_musgo"), mar=(["#6fa39c", "#5f938d"], "metal"), justica=(MARMORE, "pedra"), magia=(["#8b84a8", "#7b7498"], "pedra"), guerra=(["#8a5a48", "#7a4c3c"], "metal"), colheita=(["#c9ac72", "#b99c62"], "pedra"), sorte=(["#a9c0a0", "#99b090"], "pedra"), saber=(["#b9b2a2", "#a9a292"], "pedra"))[s]
    ic = dict(sol="sol", lua="lua", forja="martelo", morte="caveira", natureza="folha", mar="onda", justica="balanca", magia="estrela", guerra="espada", colheita="trigo", sorte="moeda", saber="livro")[s]; pedestal(P, ic, s in ("sol", "lua", "mar", "magia", "sorte"), R=.94, h=.62, cor=["#6a6670", "#5c5862"] if s == "morte" else PEDRAQ); z = .62; k = 1.12; O = P.add
    pos = dict(sol=((.48, -.20, 1.10), (-.48, -.20, 1.10)), lua=((.44, -.30, .98), (-.30, -.38, .72)), forja=((.48, -.26, 1.0), (-.34, -.44, .62)), morte=((.42, -.26, .80), (-.36, -.40, .66)), natureza=((.44, -.24, .76), (-.46, -.30, .70)), mar=((.48, -.18, .90), (-.40, -.40, .60)), justica=((.50, -.22, 1.02), (-.36, -.36, .66)), magia=((.44, -.36, .96), (-.44, -.36, .96)), guerra=((.46, -.30, .96), (-.46, -.20, .80)), colheita=((.26, -.44, .70), (-.26, -.44, .70)), sorte=((.46, -.36, .92), (-.42, -.16, .56)), saber=((.30, -.42, .74), (-.30, -.42, .74)))[s]
    d, e = figura(P, cor, ac, z, .44 if s in ("lua", "colheita", "sorte", "morte", "magia") else .36, .40 if s in ("forja", "guerra", "mar") else .32, k, *pos, cabelo=s in ("lua", "colheita", "sorte", "justica"), capuz=s == "morte"); topo = z + 1.12 * k
    if s == "sol": [viga(P, (math.cos(a) * .20, .20, topo + math.sin(a) * .0 + .02), (math.cos(a) * .46, .20 + math.sin(a) * .34, topo + .06), .07, .03, "#ffdf8a", "ouro", 0) for a in np.arange(11) * TAU / 11]; O(bola(.13, sub=2).t(T(*(d + [0, -.02, .16]))), "#ffd257", "luz", brilho=.85); O(bola(.13, sub=2).t(T(*(e + [0, -.02, .16]))), "#ffd257", "luz", brilho=.85)
    elif s == "lua": simbolo(P, T(*(d + [.05, -.10, .16])) @ Rx(.3), "lua", "#f2f4f8", 1.0); O(revol([(.17, 0), (.20, .02), (.17, .05)], 18, tampa=False), "#eef0f4", "ouro", T(0, .10, topo + .04))
    elif s == "forja": viga(P, d + [0, .20, -.1], d + [.02, -.36, .16], .06, .06, MAD, "madeira", 0); O(caixa(.46, .26, .24, .03), "#b9bfc6", "metal", T(*(d + [.02, -.38, .06]))); O(extr([(-.30, -.10), (.18, -.10), (.38, 0), (.18, .10), (-.30, .10)], 0, .18, .02), "#8b9096", "metal", T(*(e + [-.02, -.06, -.02])) @ Rz(.4)); O(bola(.13, .10, .22, 3, .1).t(T(0, -.12, topo - .16)), cor, ac)
    elif s == "morte": O(tubo([d + [.04, .30, -.75], d + [0, -.10, .52]], .032, 8), MAD, "madeira"); c = [d + [-.05 - .62 * math.sin(t) * 1.0, -.12 - .10 * math.sin(t), .52 - .28 * (1 - math.cos(t))] for t in np.linspace(0, 1.4, 9)]; P.add(varre(c, ret(.10, .03, .008), np.linspace(1, .15, 9)), "#c4cad0", "metal"); O(bola(.10, sub=2).t(T(*(e + [0, -.02, .10]))), "#e6dcc0", "osso")
    elif s == "natureza": [P.add(tubo(linha(*[(q * x, .10 + y_, topo + zz) for x, y_, zz in ((.08, 0, .06), (.24, .02, .20), (.42, -.06, .30), (.50, -.20, .40))], n=5), .032, 7), "#d6c79c", "osso") for q in (-1, 1)]; [P.add(tubo([(q * .30, .08, topo + .24), (q * .34, .26, topo + .38)], [.03, .012], 6), "#d6c79c", "osso") for q in (-1, 1)]; O(tubo([d + [0, .22, -.72], d + [0, -.08, .45]], [.05, .035], 7), MAD, "casca"); tufo(P, d + [0, -.10, .50], .20, "#6f8a3c", (.12, .08), dens=170); tufo(P, e + [0, 0, .08], .12, "#8f9a44", (.10, .07), dens=170)
    elif s == "mar": q0, q1 = d + [.05, .40, -.62], d + [-.02, -.42, .50]; O(tubo([q0, q1], .034, 8), "#c9a24c", "ouro"); u = uni(q1 - q0); [P.add(tubo([q1 + [x * .16, 0, 0], q1 + u * .34 + [x * .18, 0, 0]], [.034, .012], 7), "#c9a24c", "ouro") for x in (-1, 0, 1)]; viga(P, q1 - [.18, 0, 0], q1 + [.18, 0, 0], .05, .05, "#c9a24c", "ouro", 0); [P.add(tubo([(math.cos(a) * r_, math.sin(a) * r_, .66 + .10 * math.sin(a * 5)) for a in np.linspace(0, TAU, 40)], .045, 6), "#8fc4c0", "agua") for r_ in (.50, .42)]
    elif s == "justica": viga(P, d - [.29, 0, -.06], d + [.29, 0, .06], .05, .05, OURO, "ouro", 0); [(O(cil(.15, .04, 16, .01), OURO, "ouro", T(*(d + [x, -.02, -.24]))), [corda(P, [d + [x, 0, .10], d + [x + a_, -.02 + b_, -.06], d + [x + a_ * 1.6, -.02 + b_ * 1.6, -.22]], .008, "#d8b04a") for a_, b_ in ((.06, .04), (-.06, .04), (0, -.07))]) for x in (-.27, .27)]; espada_(P, e, [-.10, -.55, -.60], .55); O(caixa(.32, .10, .06, .01), "#8e2f2a", "tecido", T(0, -.02, topo - .02))
    elif s == "magia": O(bola(.17, sub=3).t(T(0, -.48, z + 1.18 * k)), "#b79cff", "luz", brilho=.8); [P.add(revol([(q, 0), (q + .02, .015), (q, .03)], 26, tampa=False), OURO, "ouro", T(0, -.48, z + 1.18 * k) @ Rx(a) @ Ry(b)) for q, a, b in ((.25, .5, .2), (.30, -.4, .5))]; [simbolo(P, T(math.cos(a) * .40, .16 + math.sin(a) * .30, topo + .02), "estrela", "#ffe08a", .28) for a in np.linspace(.2, 2.94, 5)]
    elif s == "guerra": espada_(P, d, [.30, -.85, .30], .95); O(cil(.32, .07, 26, .03), "#8e2f2a", "pintura", T(*(e + [-.04, -.06, 0])) @ Rx(.5) @ Ry(-.3)); O(bola(.09, sub=2).t(T(*(e + [-.05, -.11, .07]))), OURO, "ouro"); P.add(varre([(0, .34, topo - .06), (0, .20, topo + .14), (0, .02, topo + .18), (0, -.12, topo + .04)], ret(.08, .13, .02)), "#a8342f", "tecido")
    elif s == "colheita": [P.add(tubo([(x, -.20 + abs(x) * .3, z + .52), (x * 1.9, -.62, z + 1.0)], [.02, .055], 6), ["#e0bd5a", "#cda644"], "palha") for x in np.linspace(-.20, .20, 9)]; O(revol([(.19, 0), (.23, .03), (.19, .06)], 16, tampa=False), "#8a9a44", "folha", T(0, .10, topo + .02)); [P.add(bola(.045, sub=2).t(T(math.cos(a) * .20, .10 + math.sin(a) * .20, topo + .07)), ["#d8574a", "#e7c04c"], "pintura") for a in np.arange(8) * TAU / 8]
    elif s == "sorte": O(cil(.21, .05, 24, .015), OURO, "ouro", T(*(d + [0, -.06, .14])) @ Rx(.35)); O(cil(.13, .07, 20, .01), "#b98f36", "ouro", T(*(d + [0, -.06, .14])) @ Rx(.35)); [P.add(cil(.07, .02, 12, .005), OURO, "ouro", T(-.42 + P.r.normal(0, .10), -.30 + P.r.normal(0, .12), z + .02 + i * .002)) for i in range(9)]
    elif s == "saber": livro(P, 0, -.52, z + .80, .56, .40); O(bola(.10, .12, .13, 1).t(T(-.40, .02, z + 1.12)), "#8a7358", "liso"); [O(bola(.028, sub=1).t(T(-.40 + x, -.08, z + 1.18)), "#ffd257", "pintura") for x in (-.04, .04)]

# ---------------------------------------------------------------- fontes, feira e rua
def fonte_grande(P):
    """Fonte de três bacias com heróis de bronze nos cantos."""
    base_pedra(P, -2.1, 2.1, -2.1, 2.1, .05); P.blocos = [b for b in P.blocos if np.hypot(*b["v"][:, :2].mean(0)) < 2.05]; P.add(revol([(1.72, 0), (1.78, .34), (1.86, .40), (1.80, .48), (1.58, .48), (1.52, .36)], 48, .01, tampa=False), PEDRAQ, "concreto"); P.add(cil(1.56, .34, 48, .001), "#4f8f9c", "agua"); anel_pedra(P, 1.68, .42, 22, .30, .12, ["#b3a68f", "#bdb098", "#a89b84"], irr=.05)
    for R, z in ((.86, 1.0), (.46, 1.55)): P.add(revol([(.24, z - .55), (.20, z - .22), (R * .75, z - .10), (R, z), (R * .92, z), (R * .5, z - .06)], 36, tampa=False), MARMORE, "concreto"); P.add(cil(R * .92, .04, 36, .001), "#63a6b2", "agua", T(0, 0, z - .06)); [P.add(tubo([(math.cos(a) * R, math.sin(a) * R, z), (math.cos(a) * R * 1.22, math.sin(a) * R * 1.22, z - .16), (math.cos(a) * R * 1.32, math.sin(a) * R * 1.32, z - .55)], [.035, .045, .06], 6), "#c4e6ea", "agua") for a in np.arange(10 if R > .6 else 7) * TAU / (10 if R > .6 else 7)]
    P.add(cil(.22, .6, 14), MARMORE, "pedra", T(0, 0, .3)); P.add(revol([(.10, 1.5), (.14, 1.7), (.07, 1.85), (.13, 2.0), (.001, 2.2)], 14), MARMORE, "pedra"); [P.add(tubo([(0, 0, 2.15), (math.cos(a) * .12, math.sin(a) * .12, 2.3), (math.cos(a) * .26, math.sin(a) * .26, 1.75)], [.03, .035, .03], 6), "#d5eef0", "agua") for a in np.arange(5) * TAU / 5]
    for a in np.arange(4) * TAU / 4 + TAU / 8: m = P.marca(); P.add(bola(.13, .30, .14, 1, .05).t(T(0, 0, .14)), BRONZE, "metal"); P.add(bola(.10, .13, .11).t(T(0, -.30, .26)), BRONZE, "metal"); P.add(tubo([(0, .24, .16), (.10, .38, .20), (.0, .46, .32)], [.06, .05, .02], 7), BRONZE, "metal"); P.add(tubo([(0, -.40, .26), (0, -.62, .20), (0, -.74, -.10)], .03, 6), "#d5eef0", "agua"); P.move(Rz(a) @ T(0, 1.68, .52), m)
def fonte_peq(P):
    P.add(revol([(1.0, 0), (1.04, .30), (1.10, .38), (.90, .38), (.86, .26)], 8, tampa=False).duro(), PEDRAQ, "concreto", Rz(TAU / 16)); P.add(cil(.92, .26, 8, .001), "#4f8f9c", "agua", Rz(TAU / 16)); P.add(cil(.17, .9, 12, .02), PEDRAQ, "pedra"); P.add(revol([(.16, .70), (.46, .84), (.42, .86), (.2, .80)], 20, tampa=False), PEDRAQ, "concreto"); P.add(cil(.40, .03, 20, .001), "#63a6b2", "agua", T(0, 0, .80)); P.add(revol([(.12, .88), (.15, 1.0), (.001, 1.2)], 12), PEDRAQ, "pedra"); [P.add(tubo([(math.cos(a) * .44, math.sin(a) * .44, .85), (math.cos(a) * .56, math.sin(a) * .56, .72), (math.cos(a) * .60, math.sin(a) * .60, .28)], .035, 6), "#c4e6ea", "agua") for a in np.arange(4) * TAU / 4 + .3]; musgo(P, [(.92, .3, .36), (-.6, -.75, .36)], .08)
def banca(P, modo, c1, c2):
    """Banca de feira com a mercadoria à vista: toldo só na metade de trás."""
    W = 2.4; bancada(P, 0, -.42, W, .86, .46); P.add(cubo(-W / 2 + .1, W / 2 - .1, -.80, -.76, .05, .44), MADC, "madeira_velha"); [P.add(cil(.045, h, 8), MAD, "madeira", T(x, y, 0)) for x in (-W / 2 + .04, W / 2 - .04) for y, h in ((.02, 1.22), (.80, 1.42))]; m = P.marca(); toldo(P, 0, 0, W + .16, .92, 1.46, c1, c2, 9); P.move(T(0, .86, 0), m); r = P.r; z = .52; y0, y1 = -.80, -.06
    if modo == "frutas":
        for i, c in enumerate((["#b8412f", "#c4553a"], ["#d59a35", "#e0ac48"], ["#6f8a3a", "#86a048"], ["#7a3f67", "#6b3458"])): a = -1.12 + i * .57; [viga(P, (a, y, z + .05), (a + .52, y, z + .05), .04, .12, MADC, onda=0) for y in (y0 + .04, y1 - .02)]; [viga(P, (a + q, y0 + .04, z + .05), (a + q, y1 - .02, z + .05), .04, .12, MADC, onda=0) for q in (0, .52)]; fruta(P, a + .02, a + .50, y0 + .06, y1 - .04, z + .06, c, .062)
    elif modo == "peixe":
        P.add(cubo(-1.12, 1.12, y0 + .02, y1 - .02, z, z + .05), "#cfe0e4", "vidro"); [(lambda x, y, a, c: (P.add(bola(.085, .20, .05, i, .05, 2).t(T(x, y, z + .08) @ Rz(a)), c, "metal"), P.add(extr([(0, 0), (-.09, .12), (.09, .12)], 0, .03, .005), c, "metal", T(x, y, z + .07) @ Rz(a) @ T(0, .17, 0))))(-1.0 + (i % 8) * .285, -.62 + (i // 8) * .36, r.normal(0, .22), ["#9fb0b8", "#8a9ca6", "#c98a6a", "#b0bcc0"][i % 4]) for i in range(16)]
    elif modo == "panos": [P.add(tubo([(-1.02 + i * .26, y0 + .04, z + .10), (-1.02 + i * .26 + r.normal(0, .02), y1 - .04, z + .10)], .105, 12), c, "tecido") for i, c in enumerate(("#a8342f", "#d8a83a", "#2f5a7a", "#5a7a4a", "#7a4a86", "#d8cdb0", "#b8663a", "#3f7a78", "#8e2f4a"))]
    elif modo == "armas": [(viga(P, (-1.0 + i * .24, y0 + .06, z + .03), (-1.0 + i * .24, y1 - .10, z + .03), .07, .03, "#cdd3d8", "ferro", 0), viga(P, (-1.09 + i * .24, y1 - .22, z + .05), (-.91 + i * .24, y1 - .22, z + .05), .045, .05, OURO, "ouro", 0)) for i in range(4)]; [(P.add(cil(.25, .05, 22, .02), c, "pintura", T(x, -.42, z)), P.add(revol([(.23, .02), (.27, .04), (.23, .07)], 22, tampa=False), "#b9bfc6", "ferro", T(x, -.42, z)), P.add(bola(.07, sub=2).t(T(x, -.42, z + .06)), OURO, "ouro")) for x, c in ((.22, "#8e2f2a"), (.86, "#2f5a7a"))]
    elif modo == "pocoes": P.add(cubo(-1.12, 1.12, y0 + .02, y1 - .02, z, z + .015), "#4a3160", "tecido"); [P.add(revol([(.06, 0), (.10, .05), (.095, .14), (.035, .20), (.042, .27)], 12), c, "vidro", T(-1.0 + (i % 8) * .285, -.66 + (i // 8) * .24 + r.normal(0, .02), z), reflexo=.9, brilho=.12) for i in range(24) for c in [["#c0483a", "#4f9a5a", "#8a5fc0", "#e0b03a", "#4f90c0", "#d86a9a"][int(r.integers(6))]]]
    elif modo == "ceramica": [P.add(revol([(.10 * k, 0), (.17 * k, .12 * k), (.15 * k, .24 * k), (.08 * k, .30 * k), (.11 * k, .35 * k), (.07 * k, .33 * k)], 16), c, "pedra", T(-.95 + (i % 6) * .38, -.62 + (i // 6) * .38, z)) for i in range(12) for k, c in [(r.uniform(.75, 1.1), [["#b8683f"], ["#c98a5a"], ["#4f7f8a"], ["#8a5a42"], ["#d8c9a4"]][int(r.integers(5))])]]
    elif modo == "especiarias": [(P.add(revol([(.13, 0), (.17, .10), (.16, .16), (.13, .14)], 14, .05, i), ["#c9b184"], "tecido", T(x, y, z)), P.add(revol([(.14, 0), (.07, .09), (.001, .15)], 14), c, "terra", T(x, y, z + .12))) for i in range(12) for x, y, c in [(-.95 + (i % 6) * .38, -.62 + (i // 6) * .38, ["#c9402a", "#e0a02a", "#8a5a2a", "#d8c06a", "#7a8a3a", "#5a2f2a"][(i * 5 + i // 6) % 6])]]
    elif modo == "paes": [P.add(bola(.15, .09, .08, i, .1, 2).t(T(-.98 + (i % 7) * .33, -.68 + (i // 7) * .26, z + .05) @ Rz(r.normal(.2, .3))), ["#c98a44", "#b87838", "#d69c58"], "liso") for i in range(14)]; [P.add(cil(.17, .11, 20, .03), ["#e4bf5a", "#d8b048"], "liso", T(x, -.17, z)) for x in (-.7, .1, .85)]
def horta(P):
    P.add(extr([(-1.25, -.9), (1.25, -.9), (1.25, .9), (-1.25, .9)], -.01, .05, .03), "#6b4d33", "terra"); r = P.r; [viga(P, (-1.28, s * .92, .08), (1.28, s * .92, .08), .08, .14, MADC, "madeira_velha", .02) for s in (-1, 1)]; [viga(P, (s * 1.28, -.92, .08), (s * 1.28, .92, .08), .08, .14, MADC, "madeira_velha", .02) for s in (-1, 1)]
    for j, y in enumerate((-.64, -.22, .22, .64)):
        P.add(caixa(2.35, .26, .09, .05, 8, .02, j), "#5c4029", "terra", T(0, y, .02))
        for x in np.arange(-1.05, 1.1, .30 if j % 2 else .24):
            if j in (0, 3): tufo(P, (x, y, .12), .115, ["#7f9f45", "#8fae52"][j % 2], (.13, .10), "larga", 260, .6)
            elif j == 1: capim(P, 9, .04, .16, ["#6f8f3a"], .05, .7, .16) if False else tufo(P, (x, y, .16), .08, "#6b8a3a", (.10, .06), "ponta", 260, 1.1); P.add(bola(.05, sub=2).t(T(x + .06, y - .07, .12)), "#c8503a", "pintura")
            else: tufo(P, (x, y, .12), .10, "#a5b060", (.12, .09), "larga", 240, .6); P.add(bola(.055, .055, .04, sub=2).t(T(x, y, .17)), "#efe8cc", "liso")
def varal(P):
    [P.add(cil(.05, 1.15, 8), MAD, "madeira", T(x, 0, 0)) for x in (-1.6, 1.6)]; [viga(P, (x, -.22, 1.12), (x, .22, 1.12), .06, .06, MAD) for x in (-1.6, 1.6)]
    for y in (-.16, .16): corda(P, [(-1.6, y, 1.12), (0, y, 1.02), (1.6, y, 1.12)], .012)
    x = -1.42
    for i, (w, c) in enumerate(((.55, "#d9d2bc"), (.42, "#7a93a8"), (.60, "#b0483a"), (.40, "#dcc27a"), (.55, "#cfd6cc"))): y = -.16 if i % 2 else .16; P.add(grade(0, w, -1, 1, 12, 14, lambda X, Y: (X + x, y + Y * .16 + .02 * np.sin(X * 14 + Y * 3), 1.06 - np.abs(Y) ** 1.3 * .42)), c, "tecido"); x += w + .08
def lapide(P, i):
    P.add(extr(disco(.50, 20, .06, 2, .32), -.01, .06, .03), "#6b5a3e", "terra", T(0, -.42, 0) @ Rz(math.pi / 2)); T0 = ["#8f8d84", "#807e76", "#9b998f"]
    if i == 0: P.add(extr([(-.26, 0), (.26, 0), (.26, .5), (.16, .68), (0, .74), (-.16, .68), (-.26, .5)], -.08, .08, .02), T0, "pedra_musgo", T(0, .12, 0) @ Rx(math.pi / 2 - .18)); [viga(P, (-.12, .02 + k * .02, .30 + k * .12), (.12, .02 + k * .02, .30 + k * .12), .02, .03, "#55534d", "liso", 0) for k in range(3)]
    elif i == 1: P.add(caixa(.17, .15, .82, .02), T0, "pedra_musgo", T(0, .12, 0) @ Rx(-.12)); P.add(caixa(.54, .15, .17, .02), T0, "pedra_musgo", T(0, .06, .48) @ Rx(-.12)); P.add(bloco(.46, .34, .14, 3, .06, .2).t(T(0, .12, 0)), T0, "pedra_musgo")
    else: P.add(bloco(.62, 1.05, .16, 5, .03, .14).t(T(0, -.30, 0)), T0, "pedra_musgo"); simbolo(P, T(0, -.25, .16), "sol", "#a5a297", .5, "pedra"); P.add(bloco(.56, .16, .52, 6, .05, .2).t(T(0, .30, 0)), T0, "pedra_musgo")
    if i != 2: flor_vaso(P, .12, -.30, .04, .10)
def mausoleu(P):
    T0 = ["#a5a094", "#969185", "#b2ada1"]; degraus(P, 2.2, 2.6, 2, T0, h=.09, passo=.16); m = P.marca(); corpo(P, 1.9, 2.0, 1.2, "pedra", porta=0., folha=None, tijolo=T0, vazio=(1, 2, 3)); telhado_duas_aguas(P, 2.3, 2.25, 1.18, 1.75, eixo="y", cobre=tl(T0, "chata", "pedra_musgo", .38, .42), oitao=T0, corpo=False); empena(P, 1.95, 1.9, 1.2, 1.68, "y", T0, "pedra", madeira=False); P.move(T(0, .15, .18), m); [P.add(cil(.12, 1.15, 12, .02), T0, "pedra", T(s * .72, -1.12, .18)) for s in (-1, 1)]; P.add(cubo(-.95, .95, -1.28, -.80, 1.32, 1.46), T0, "pedra"); simbolo(P, T(0, -1.06, 1.47) @ Rx(.2), "caveira", k=.75)
def canteiro(P):
    [fiada(P, -.72, .72, s * .62, 0, .36, .18, .24, PEDRAQ) for s in (-1, 1)]; [fiada(P, -.54, .54, s * .62, 0, .36, .18, .24, PEDRAQ, eixo="y") for s in (-1, 1)]; P.add(cubo(-.55, .55, -.55, .55, 0, .17), "#5c4029", "terra"); m = P.marca(); capim(P, 80, .44, .20, ["#6a7f3a", "#5b7033", "#7c8c42"], .06, .7); flores(P, .42, 22, [["#d8574a", "#e8d9b0"], ["#e7c04c", "#8a5fa8"]]); P.move(T(0, 0, .16), m)
def sebe(P): [tufo(P, (x, 0, .30), .34, c, (.12, .085), dens=190, achata=.95, abre=-.5) for x, c in zip(np.linspace(-.72, .72, 5), ("#5f7534", "#6b7f38", "#5a7032", "#667a36", "#5f7534"))]; P.deforma(lambda v: np.stack([v[:, 0], np.clip(v[:, 1], -.33, .33), np.minimum(v[:, 2], .58)], -1))
def banco_rua(P): [P.add(bloco(.16, .42, .30, 3 + s, .06, .2).t(T(s * .55, 0, 0)), PEDRAQ, "pedra") for s in (-1, 1)]; [viga(P, (-.76, y, .34), (.76, y, .34), .13, .07, MADC, onda=.01) for y in (-.14, .0, .14)]
def obelisco(P): pedestal(P, "sol", R=.72, h=.45); P.add(revol([(.34, 0), (.24, 2.2), (.001, 2.6)], 4).duro(), ["#c4b795", "#b7aa88"], "pedra", T(0, .02, .42) @ Rz(math.pi / 4)); P.add(revol([(.20, 0), (.001, .32)], 4).duro(), OURO, "ouro", T(0, .02, 2.78) @ Rz(math.pi / 4))
def palco(P):
    tabuas(P, -1.7, 1.7, -1.1, 1.1, .50, .24, .07, MADC, onda=.012); [P.add(caixa(.13, .13, .5, .02), MAD, "madeira", T(x, y, 0)) for x in (-1.6, 0, 1.6) for y in (-1.0, 1.0)]; P.add(cubo(-1.68, 1.68, -1.08, -1.0, .05, .5), MADC, "madeira_velha"); [P.add(cil(.055, 1.55, 8), MAD, "madeira", T(x, 1.0, .5)) for x in (-1.62, 1.62)]; m = P.marca(); toldo(P, 0, 0, 3.4, .85, 2.15, "#7a3f86", "#e3c25a", 9); P.move(T(0, 1.12, 0), m); [P.add(cubo(-.42 - i * .0, .42, -1.32 - i * .22, -1.10 - i * .22, 0, .34 - i * .16), MADC, "madeira") for i in range(2)]; P.add(cil(.20, .26, 16, .02), "#b0483a", "pintura", T(.85, -.35, .56)); P.add(cil(.18, .03, 16, .005), "#e8dcc0", "tecido", T(.85, -.35, .81)); tapete_ = P.add(caixa(1.3, .9, .02, .004), "#7e2b2b", "tecido", T(-.2, -.35, .57)); P.add(tubo([(-.35, -.2, .60), (-.12, -.5, .62)], [.10, .035], 10), MADC, "madeira")
def pelourinho(P): tabuas(P, -.95, .95, -.8, .8, .32, .22, .06, MADC, "madeira_velha", onda=.012, falta=.0); [P.add(caixa(.12, .12, .32, .02), MAD, "madeira", T(x, y, 0)) for x in (-.8, .8) for y in (-.7, .7)]; [P.add(caixa(.15, .15, 1.0, .02), MAD, "madeira", T(x, .15, .34)) for x in (-.62, .62)]; [viga(P, (-.75, .15, z), (.75, .15, z), .16, .15, MADC, onda=.01) for z in (.98, 1.15)]; [P.add(cil(R, .03, 12, .002), "#2a2019", "liso", T(x, .15, 1.225)) for x, R in ((0, .08), (-.32, .045), (.32, .045))]; [P.add(cubo(-.35, .35, -.98 - i * .2, -.80 - i * .2, 0, .22 - i * .1), MADC, "madeira") for i in range(2)]
def carrocao(P):
    """Carroção coberto de mercador."""
    tabuas(P, -.62, .62, -1.1, 1.5, .48, .21, .06, MADC, "madeira_velha", eixo="y"); [viga(P, (s * .66, -1.1, .66), (s * .66, 1.55, .66), .08, .28, MAD) for s in (-1, 1)]; [roda_madeira(P, R, T(s * .84, y, R - .06) @ Rz(0 if s > 0 else math.pi) @ Ry(G(74))) for s in (-1, 1) for y, R in ((-.72, .40), (1.0, .50))]
    a = np.linspace(0, 1, 40); P.add(grade(-1, 1, -.95, 1.5, 26, 40, lambda X, Y: (np.sin(X * 1.5) * .74, Y, .72 + np.cos(X * 1.5) * (.86 + .05 * np.cos(Y * 7.7)))), ["#dccfae", "#d2c4a0"], "tecido"); [P.add(tubo([(math.sin(q) * .76, y, .72 + math.cos(q) * .92) for q in np.linspace(-1.5, 1.5, 14)], .025, 6), MAD, "madeira") for y in (-.95, -.14, .68, 1.5)]; viga(P, (-.55, -1.18, .72), (.55, -1.18, .72), .30, .06, MADC); [viga(P, (s * .34, -1.2, .46), (s * .26, -2.1, .34), .08, .07, MAD) for s in (-1, 1)]; remendo(P, lambda X, Y: 1.60 - X * 0 - .4 * X * X, .16, .5, .36, .32, .3, "#a8655a"); lanterna(P, .52, -1.12, .82, .08)
def estandarte(P, c1, c2, s): P.add(bloco(.36, .36, .14, 2, .08, .3).t(T(0, .22, 0)), PEDRAQ, "pedra"); P.add(cil(.045, 2.0, 8), MAD, "madeira", T(0, .22, 0)); viga(P, (-.36, .16, 1.92), (.36, .16, 1.92), .05, .05, MAD); P.add(grade(-.33, .33, 0, 1, 12, 16, lambda X, Y: (X, .10 - Y * .52 + .03 * np.sin(X * 9), 1.92 - Y * 1.05 + .03 * np.sin(Y * 8))), c1, "tecido"); simbolo(P, T(0, -.14, 1.46) @ Rx(1.1), s, c2, .60); P.add(bola(.07, sub=2).t(T(0, .22, 2.02)), OURO, "ouro")

def registra():
    def p(id, fam, nome, grupo, fn, **k): peca(id, fam, nome, grupo, **k)(fn)
    C, R = "construcoes", "rua"
    for id, nome, fn in (("ferraria", "Ferraria", ferraria), ("armeiro", "Armas e armaduras", armeiro), ("boticario", "Boticário", boticario), ("loja_magia", "Loja de magia", loja_magia), ("livraria", "Livraria", livraria), ("joalheiro", "Joalheiro", joalheiro), ("alfaiate", "Alfaiate", alfaiate), ("padaria", "Padaria", padaria), ("acougue", "Açougue", acougue), ("estabulo", "Estábulo", estabulo), ("taverna", "Taverna", taverna), ("estalagem", "Estalagem", estalagem), ("banco", "Casa de câmbio", banco), ("guilda", "Sede de guilda", guilda), ("armazem", "Armazém", armazem), ("quartel", "Quartel da guarda", quartel), ("prisao", "Prisão", prisao)): p(id, id, nome, C, fn)
    p("mansao_1", "mansao", "Casa nobre", C, lambda P: mansao(P, AZUL, "#8a3a34", 0)); p("mansao_2", "mansao", "Casa nobre", C, lambda P: mansao(P, BARRO, "#3f5f7a", 1))
    for i in range(5): p("sobrado_%d" % (i + 1), "sobrado", "Sobrado", C, lambda P, i=i: sobrado(P, i))
    for i in range(3): p("casebre_%d" % (i + 1), "casebre", "Casebre", C, lambda P, i=i: casebre(P, i))
    for id, nome, fn in (("templo_sol", "Templo da cúpula dourada", templo_sol), ("templo_colunas", "Templo das colunas", templo_colunas), ("templo_noite", "Templo das agulhas", templo_noite), ("templo_bosque", "Bosque sagrado", templo_bosque), ("templo_forja", "Templo da fornalha", templo_forja)): p(id, id, nome, C, fn)
    p("arena", "arena", "Arena", C, arena); p("muralha", "muralha", "Muralha", C, muralha, quadro=(4.0, 1.56)); p("torre_muro", "torre_muro", "Torre de vigia", C, torre_muro); p("portao", "portao", "Portão da cidade", C, portao); p("ponte_pedra", "ponte_pedra", "Ponte de pedra", C, ponte_pedra, quadro=(3.9, 4.0)); p("guindaste", "guindaste", "Guindaste do cais", R, guindaste); p("mausoleu", "mausoleu", "Mausoléu", C, mausoleu)
    p("est_rei", "est_rei", "Estátua de rei", R, est_rei); p("est_rainha", "est_rainha", "Estátua de rainha", R, est_rainha); p("est_heroi", "est_heroi", "Estátua de herói", R, est_heroi); p("est_maga", "est_maga", "Estátua de arquimaga", R, est_maga); p("est_cavaleiro", "est_cavaleiro", "Estátua equestre", R, est_cavaleiro)
    for s, nome in (("sol", "do sol"), ("lua", "da lua"), ("forja", "da forja"), ("morte", "dos mortos"), ("natureza", "da natureza"), ("mar", "do mar"), ("justica", "da justiça"), ("magia", "da magia"), ("guerra", "da guerra"), ("colheita", "da colheita"), ("sorte", "da sorte"), ("saber", "do saber")): p("deus_" + s, "deus_" + s, "Divindade " + nome, R, lambda P, s=s: est_deus(P, s))
    p("fonte_grande", "fonte_grande", "Fonte monumental", R, fonte_grande); p("fonte", "fonte", "Fonte", R, fonte_peq)
    for m, nome, a, b in (("frutas", "Banca de frutas", "#4f7a45", "#e8dcb4"), ("peixe", "Banca de peixes", "#3f6f86", "#e3dcc2"), ("panos", "Banca de tecidos", "#8e3f5a", "#ead3a4"), ("armas", "Banca de armas", "#7a2f2a", "#cfc2a0"), ("pocoes", "Banca de poções", "#5a4486", "#d8c9e0"), ("ceramica", "Banca de cerâmica", "#a5683a", "#ecdcb4"), ("especiarias", "Banca de especiarias", "#c98a2a", "#f0e0b0"), ("paes", "Banca de pães e queijos", "#b0683a", "#f0e4c0")): p("banca_" + m, "banca_" + m, nome, R, lambda P, m=m, a=a, b=b: banca(P, m, a, b))
    p("horta", "horta", "Horta", R, horta); p("varal", "varal", "Varal", R, varal); [p("lapide_%d" % (i + 1), "lapide", "Lápide", R, lambda P, i=i: lapide(P, i)) for i in range(3)]; p("canteiro", "canteiro", "Canteiro", R, canteiro); p("sebe", "sebe", "Sebe", "natureza", sebe); p("banco_rua", "banco_rua", "Banco de praça", R, banco_rua); p("obelisco", "obelisco", "Obelisco", R, obelisco); p("palco", "palco", "Palco", R, palco); p("pelourinho", "pelourinho", "Pelourinho", R, pelourinho); p("carrocao", "carrocao", "Carroção", R, carrocao)
    p("estandarte_1", "estandarte", "Estandarte", R, lambda P: estandarte(P, "#a8342f", "#e3bf5a", "torre")); p("estandarte_2", "estandarte", "Estandarte", R, lambda P: estandarte(P, "#2f5a7a", "#e3bf5a", "estrela"))
