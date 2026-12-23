# Receitas do cenário moderno: subúrbio e cidade comuns. Telha limpa, laje clara, carro colorido, piscina e um pouco de desordem.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maquinas import *

TC = ["#b9694a", "#ad5f42", "#c47653", "#a5583d"]; TM = ["#8a6a58", "#7d5f4e", "#967463"]; TG = ["#767a80", "#6a6e75", "#82868b"]
CONC = ["#a5a094", "#9b968a", "#aea99d"]; BR = ["#c3beb0", "#b8b3a5"]; MET = ["#a9b0b5", "#9aa1a7", "#b6bcc0"]; GR = ["#6f9440", "#628638", "#7fa34a"]; ASF = ["#56585c", "#4e5054"]
PINUS = ["#c09a66", "#b38d5a", "#cba674"]

# ================================================================ natureza
for i, (R, H, t, k) in enumerate(((1.6, 2.4, ["#6f9a42", "#62893b", "#7da84c"], {}), (1.4, 2.2, ["#8aa845", "#7b9a40", "#98b552"], dict(rt=(.34, .48))), (1.3, 2.1, ["#4f8048", "#447240", "#5c8d50"], dict(tipo="ponta", folha=(.20, .13))), (1.2, 1.9, ["#c98f3a", "#d8a347", "#b97b34"], dict(rt=(.34, .46))))):
    @peca("arvore_%d" % (i + 1), "arvore", "Árvore", "natureza", medida=(2 * R, 2 * R))
    def _(P, R=R, H=H, t=t, k=k): copa(P, R, H, t, tronco="#6b5442", **k)
@peca("pinheiro", "pinheiro", "Pinheiro", "natureza", medida=(2.2, 2.2))
def _(P): conifera(P, 1.1, 2.5, ["#5b8250", "#517848"])
def palmeira_natural(P, R, H): 
    palmeira(P, R, H, ["#7a9c48", "#6b8c40", "#89ab54"], None, 11, ("#8a7458", "#7c684e"), "casca")
@peca("palmeira", "palmeira", "Palmeira", "natureza", medida=(2.2, 2.2))
def _(P): palmeira_natural(P, 1.1, 2.3)
@peca("arbusto_1", "arbusto", "Arbusto", "natureza", medida=(1, 1))
def _(P): copa(P, .5, .6, GR, rt=(.20, .28), folha=(.12, .085), dens=280, raiz=False)
@peca("arbusto_2", "arbusto", "Arbusto florido", "natureza", medida=(1, 1))
def _(P):
    copa(P, .5, .55, ["#5b8244", "#6a924c"], rt=(.19, .27), folha=(.12, .085), dens=280, raiz=False); m = malha_folha("larga")
    for q in espalha(P.r, .42, .12, 90): s = P.r.uniform(.045, .065); z = .56 - .7 * (q @ q); P.inst(m, [T(q[0], q[1], z) @ Rz(k * TAU / 5 + q[0] * 9) @ Ry(-.3) @ E(s) for k in range(5)], ["#d8588a", "#e07aa2"], "folha"); P.add(bola(.016, sub=1).t(T(q[0], q[1], z + .02)), "#f0d060", "folha")
@peca("cerca_viva", "cerca_viva", "Cerca viva", "natureza", medida=(2, .7))
def _(P):
    P.add(bloco(1.86, .52, .55, 3, .03, .22), "#2f4422", "folha"); n = 1500; r = P.r; p = np.stack([r.uniform(-.94, .94, n), r.uniform(-.29, .29, n), r.uniform(.50, .60, n)], -1); lado = np.clip((np.abs(p[:, 1]) - .20) / .09, 0, 1); p[:, 2] -= .22 * lado ** 2; p[:, 2] += .035 * ruido(np.c_[p[:, :2] * 4, p[:, :1] * 0], 3); no = uni(np.stack([p[:, 0] * 0 + np.where(np.abs(p[:, 0]) > .86, np.sign(p[:, 0]), 0), np.sign(p[:, 1]) * lado, np.ones(n) * .9], -1)); a = r.random(n) * TAU; d = np.stack([np.cos(a), np.sin(a), r.uniform(-.1, .4, n)], -1); l = r.uniform(.085, .13, n); poe_folhas(P, p, d, no, l, l * .72, P.cores(GR, n, .14) * (1.08 - .25 * lado)[:, None], "oval", .6)
for i, (a, b) in enumerate((("#e0b13c", "#d8574a"), ("#c9649a", "#d6cfc2"))):
    @peca("flores_%d" % (i + 1), "flores", "Canteiro de flores", "natureza", medida=(1, 1))
    def _(P, a=a, b=b):
        for k in range(15): t = k / 15 * TAU; P.add(bloco(.19, .11, .11, k, .08, .3).t(T(math.cos(t) * .44, math.sin(t) * .44, 0) @ Rz(t + math.pi / 2)), ["#b56a50", "#a45d45", "#c27a5c"], "pedra")
        P.add(extr(disco(.40, 24), 0, .07, .02), "#5a4433", "terra"); capim(P, 60, .30, .22, GR, .055, .7); flores(P, .34, 17, [a, b])
for i in range(2):
    @peca("pedra_%d" % (i + 1), "pedra", "Pedra", "natureza", medida=(1.2, 1.2))
    def _(P, i=i): pedra_grande(P, .52, .44, .42, ["#a3a198", "#94928a", "#b1aea4"], 2 + i, "pedra")
@peca("pedrinhas", "pedrinhas", "Pedrinhas", "natureza", medida=(1, 1))
def _(P): pedrinhas(P, .46, 11, ["#b1aea4", "#a3a198", "#c0b8a6"], "pedra", ("#7fa34a", "#6f9440"))

# ================================================================ construções
def cob(tons, tipo="chata", tw=.30, tl=.34): return lambda P, o, u, v, pol: telhas(P, o, u, v, pol, tw, tl, tipo, tons, "telha_limpa", falta=0, jit=.018, sobe=.10, var=.09)
def canal(tons): return lambda P, o, u, v, pol: telhas(P, o, u, v, pol, .24, .40, "canal", tons, "telha_limpa", falta=0, jit=.012, sobe=.08, var=.09)
def espigao(P, L, W, rec, z0, z1, x, y, tons, r=.12):
    cumeeira(P, (x - L / 2 + rec, y, z1 + .02), (x + L / 2 - rec, y, z1 + .02), r, .36, tons, "telha_limpa")
    for sx in (-1, 1):
        for sy in (-1, 1): cumeeira(P, (x + sx * (L / 2 - .02), y + sy * (W / 2 - .02), z0 + .05), (x + sx * (L / 2 - rec), y, z1 + .02), r * .9, .36, tons, "telha_limpa")
def calha(P, x0, x1, y, z, cor=BR): viga(P, (x0, y, z), (x1, y, z), .10, .09, cor, "pintura", 0, .02)
def piso(P, x0, x1, y0, y1, cor=CONC, cel=.6, h=.05):
    nx, ny = max(1, round((x1 - x0) / cel)), max(1, round((y1 - y0) / cel)); a, b = (x1 - x0) / nx, (y1 - y0) / ny; [P.add(caixa(a * .97, b * .97, h, .012), cor, "concreto", T(x0 + (i + .5) * a, y0 + (j + .5) * b, 0), .06) for i in range(nx) for j in range(ny)]
def chamine_m(P, x, y, z1): chamine(P, x, y, 1.0, z1, .52, .46, ["#a8654c", "#985a43", "#b57358"], "pedra"); P.add(cil(.10, .16, 14), MET, "metal", T(x, y, z1 - .1))
def capacho(P, x, y, c="#7a5a44"): P.add(caixa(.55, .32, .03, .01), c, "tecido", T(x, y, .06))
def mangueira(P, x, y): P.add(tubo(np.array([(x + math.cos(t) * (.14 + .014 * t), y + math.sin(t) * (.14 + .014 * t), .03) for t in np.linspace(0, 17, 90)] + [(x + .45, y - .22, .03), (x + .62, y - .50, .03)]), .026, 6), "#4f9a4a", "pintura")

@peca("casa_1", "casa", "Casa", "construcoes", medida=(7, 6))
def _(P):                                           # quatro águas de barro com varanda
    telhado_quatro_aguas(P, 6.8, 4.6, 1.15, 2.35, 2.1, cobre=canal(TC), y=.55); espigao(P, 6.8, 4.6, 2.1, 1.15, 2.35, 0, .55, TC); telhado_duas_aguas(P, 2.4, 2.3, 1.1, 1.85, x=1.6, y=-1.55, eixo="y", cobre=canal(TC), oitao=BR, pontas=(-1,)); cumeeira(P, (1.6, -2.75, 1.88), (1.6, -.3, 1.88), .12, .36, TC, "telha_limpa"); chamine_m(P, -1.9, 1.5, 2.6); piso(P, -3.1, .3, -2.9, -1.7); capacho(P, -1.0, -2.0); [P.add(cil(.06, 1.1, 10), BR, "pintura", T(x, -2.65, 0)) for x in ()]; mesa_redonda = P.marca(); P.add(cil(.28, .05, 22), PINUS, "madeira", T(-2.4, -2.35, .4)); [P.add(bloco(.26, .26, .10, 3, .03, .4), ["#c9583f"], "tecido", T(-2.4 + d, -2.35, .28)) for d in (-.46, .46)]; vaso_flor(P, .0, -2.7); parabolica(P, 2.6, 1.7, 1.45, .28, ("#d8d8d4", "#c9c9c4"), .5)
def vaso_flor(P, x, y, c="#d8574a", z=.05): P.add(revol([(.11, 0), (.15, .2), (.16, .23), (.12, .23), (.12, .18), (.001, .18)], 18), ["#b5694c"], "pedra", T(x, y, z)); m = P.marca(); tufo(P, (0, 0, .24), .13, "#5f8c40", (.10, .06), "oval", 330, .8); [P.add(bola(.035, sub=2).t(T(q[0], q[1], .36 - 2 * (q @ q))), c, "folha") for q in espalha(P.r, .10, .05, 40)]; P.move(T(x, y, z), m)
@peca("casa_2", "casa", "Casa", "construcoes", medida=(7, 6))
def _(P):                                           # duas águas cinza com garagem embutida
    telhado_duas_aguas(P, 6.8, 4.3, 1.2, 2.45, y=.7, cobre=cob(TG), oitao=BR); cumeeira(P, (-3.42, .7, 2.48), (3.42, .7, 2.48), .13, .36, TG, "telha_limpa", tipo="quina"); telhado_duas_aguas(P, 3.2, 3.0, 1.1, 2.0, x=-1.75, y=-1.3, eixo="y", cobre=cob(TG), oitao=BR, pontas=(-1,)); cumeeira(P, (-1.75, -2.92, 2.03), (-1.75, .1, 2.03), .12, .36, TG, "telha_limpa", tipo="quina")
    for x in (.8, 2.2): m = P.marca(); claraboia(P, 0, 0, 0, .62, .85, None, nx=1, quadro=["#4a4e54"]); P.move(T(x, -.45, 1.84) @ Rx(.52), m)
    calha(P, -.1, 3.45, -1.50, 1.18); piso(P, .1, 3.3, -2.9, -1.4); capacho(P, 1.2, -1.75, "#4a5a6a"); vaso_flor(P, .5, -1.85, "#e0b13c"); vaso_flor(P, 1.95, -1.85, "#e0b13c"); mangueira(P, 2.7, -2.2); chamine_m(P, 2.5, 1.6, 2.7); [P.add(cil(.06, .3, 10), MET, "metal", T(x, 1.7, 1.75)) for x in (-1.2, -.9)]
@peca("casa_3", "casa", "Casa em L", "construcoes", medida=(8, 7))
def _(P):
    telhado_quatro_aguas(P, 7.8, 3.9, 1.15, 2.2, 1.9, cobre=cob(TM), y=1.45); espigao(P, 7.8, 3.9, 1.9, 1.15, 2.2, 0, 1.45, TM); telhado_duas_aguas(P, 5.0, 3.5, 1.1, 2.1, x=-2.1, y=-.95, eixo="y", cobre=cob(TM), oitao=BR, pontas=(-1,)); cumeeira(P, (-2.1, -3.48, 2.13), (-2.1, 1.3, 2.13), .12, .36, TM, "telha_limpa"); chamine_m(P, 2.7, 1.9, 2.4)
    tabuas(P, -.3, 3.7, -2.6, -.5, .12, .22, .06, PINUS, onda=.003, ponta=0); m = P.marca(); mesa_sol(P, .75, "#d8ceb4", "#5a8a9a"); P.move(T(1.2, -1.6, .15) @ E(.8), m); espreguicadeira(P, 2.9, -1.6, .15); vaso_flor(P, .0, -.75, "#c9649a", .16); piso(P, -.2, .6, -3.45, -2.7); [P.add(revol([(.16, 0), (.16, .4), (.18, .42), (.05, .5)], 18), "#3a3d42", "metal", T(3.35, -.9, .16)) for _k in (0,)]; mangueira(P, 2.6, -3.0)
def espreguicadeira(P, x, y, z, c="#cdc9bd"): [cx(P, x + s * .24, y, z + .12, .05, 1.35, .06, BR, "pintura", .01) for s in (-1, 1)]; [P.add(caixa(.44, .11, .05, .015), c, "tecido", T(x, y - .58 + i * .135, z + .16 + max(0, i - 6) * .09) @ Rx(.55 if i > 6 else 0)) for i in range(10)]
@peca("casa_4", "casa", "Casa com painel solar", "construcoes", medida=(7, 6))
def _(P):
    T4 = ["#5a5f68", "#51565f", "#646973"]; telhado_duas_aguas(P, 6.8, 4.7, 1.2, 2.3, y=.45, cobre=cob(T4, tw=.36, tl=.38), oitao=["#3f434a"]); cumeeira(P, (-3.42, .45, 2.33), (3.42, .45, 2.33), .12, .36, T4, "telha_limpa", tipo="quina"); inc = math.atan2(1.1, 2.35)
    m = P.marca(); [solar(P, -1.15 + i * 1.42, 0, .06, 1.34, 1.55, 2, 2, inc=0) for i in range(3)]; P.move(T(.15, -.75, 1.74) @ Rx(inc), m); P.add(cil(.30, 1.1, 20), MET, "metal", T(-2.2, 1.55, 1.7) @ Rx(0) @ T(0, 0, 0)) if False else (P.add(tubo([(-2.75, 1.35, 2.05), (-2.7, 1.35, 2.05), (-1.65, 1.35, 2.05), (-1.6, 1.35, 2.05)], [.18, .22, .22, .18], 20), MET, "metal"), solar(P, -2.18, 1.95, 1.62, 1.1, .8, 4, 1, inc=-.42)); chamine_m(P, 2.6, 1.4, 2.5)
    laje(P, 2.6, 1.3, 1.0, BR, BR, .12, .08, .8, x=1.9, y=-2.35, acab="concreto", junta="#8a867a"); piso(P, -2.9, .4, -2.95, -2.0); capacho(P, -.4, -2.2, "#5a5a5e"); [vaso_flor(P, x, -2.45, "#d6cfc2") for x in (-1.2, -2.0)]; bicicleta(P, -2.6, -2.45)
def bicicleta(P, x, y, a=1.3, cor="#c9483a"):
    m = P.marca(); [P.add(tubo(np.array([(d + math.cos(t) * .20, .10 * math.sin(t) + 0, .20 + math.sin(t) * .17) for t in np.linspace(0, TAU, 25)]), .02, 6), "#2a2b2e", "liso") for d in (-.32, .32)]; [P.add(tubo([p, q], .018, 6), cor, "pintura") for p, q in (((-.32, 0, .2), (-.12, .0, .45)), ((-.12, 0, .45), (.24, 0, .47)), ((.24, 0, .5), (.32, 0, .2)), ((-.05, 0, .2), (.24, 0, .45)))]; P.add(tubo([(.24, -.17, .56), (.22, 0, .56), (.24, .17, .56)], .02, 6), "#3a3b3e", "metal"); P.add(bloco(.18, .09, .05, 2, .05, .5).t(T(-.14, 0, .5)), "#2a2b2e", "liso"); P.move(T(x, y, .05) @ Rz(a), m)

def caixa_dagua(P, x, y, z, R=.55, cor=("#4f86b8", "#4579aa")): P.add(revol([(R * .86, 0), (R, .5), (R * 1.05, .52), (R * 1.05, .58), (R * .8, .66), (R * .3, .70), (.001, .71)], 34), list(cor), "pintura", T(x, y, z), reflexo=.3); [P.add(varre([(math.cos(a) * R * .95, math.sin(a) * R * .95, .60), (math.cos(a) * R * .3, math.sin(a) * R * .3, .715)], ret(.05, .03, .01)), list(cor), "pintura", T(x, y, z), reflexo=.3) for a in np.arange(10) / 10 * TAU]; P.add(cil(R * .18, .06, 14), list(cor), "pintura", T(x, y, z + .69))
AR = ["#b0b2ae", "#a5a7a3"]
@peca("predio_1", "predio", "Prédio", "construcoes", medida=(7, 7))
def _(P):
    z = laje(P, 7, 7, 3.4, CONC, BR, .24, .18, 1.6, acab="concreto", junta="#8a867a"); laje(P, 2.6, 2.4, 4.0, BR, BR, .14, .08, 1.0, x=1.6, y=1.5, z0=3.3, acab="concreto", junta="#8a867a"); caixa_dagua(P, 1.1, 1.75, 4.0, .52); caixa_dagua(P, 2.15, 1.25, 4.0, .46); mastro(P, 2.55, 2.35, 4.0, .45, .10, "#8a8f94")
    [ar(P, x, y, z, 1.1, .8, .45, 1, AR, acab="concreto") for x, y in ((-2.4, 2.4), (-1.1, 2.4), (-2.4, 1.3))]; duto(P, [(-2.4, .7, z + .05), (-2.4, -.6, z + .05), (-.6, -.6, z + .05)], .34, .26, MET, "metal"); claraboia(P, -.6, .9, z, 1.0, .8, quadro=MET); casinha(P, 2.2, -1.9, z, 1.1, 1.0, .5, BR, None, acab="concreto"); varal(P, (-2.9, -2.0), (.7, -2.5), z + .5, 8, ("#d8574a", "#d6cfc2", "#4f86b8", "#e0b13c", "#7fae6a")); [vaso_flor(P, x, -3.0, "#d8574a", z) for x in (-2.8, -2.4, -2.0)]; m = P.marca(); mesa_sol(P, .7, "#d8574a", "#d6cfc2"); P.move(T(.9, -.7, z) @ E(.75), m); poca(P, -1.2, -1.4, z, .4, "#8a8f8c")
@peca("predio_2", "predio", "Prédio", "construcoes", medida=(8, 6))
def _(P):                                           # tijolo, manta escura
    z = laje(P, 8, 6, 2.9, ["#77756f", "#6c6a65", "#827f78"], ["#a8654c", "#985a43", "#b57358"], .28, .20, 1.9, acab="concreto", junta="#55534e"); [ar(P, -2.9 + i * 1.5, 1.9, z, 1.3, .9, .5, 2 if i == 1 else 1, AR, acab="concreto") for i in range(3)]; duto(P, [(-2.9, 1.2, z + .05), (.1, 1.2, z + .05), (1.5, 1.2, z + .05), (1.5, -.5, z + .05)], .38, .28, MET, "metal"); [P.add(revol([(.16, 0), (.16, .2), (.24, .26), (.22, .36), (.06, .42)], 18), MET, "metal", T(x, y, z)) for x, y in ((-3.2, -.4), (-2.4, -.4), (-3.2, -1.2), (2.6, .6))]
    casinha(P, 2.8, 1.8, z, 1.2, 1.2, .55, ["#a8654c", "#985a43"], None, acab="pedra"); claraboia(P, -.3, -.6, z, 1.9, 1.1, nx=4, quadro=MET); claraboia(P, -.3, -1.95, z, 1.9, 1.1, nx=4, quadro=MET); caixa_dagua(P, 2.7, -1.4, z, .62, ("#d8d8d2", "#c9c9c3")); cano(P, [(3.55, -2.5, z + .1), (3.55, 2.5, z + .1)], .04, "#b9a06a", "metal"); parabolica(P, -1.9, -2.0, z, .32, ("#d8d8d4", "#c9c9c4"), .8); poca(P, 1.3, -1.9, z, .5, "#5f6668"); [cx(P, x, -2.98, z - .5, .55, .30, .34, AR, "concreto", .02) for x in (-2.6, .9, 2.4)]
@peca("predio_3", "predio", "Prédio", "construcoes", medida=(9, 8))
def _(P):                                           # terraço com piscina, em dois níveis
    z = laje(P, 9, 8, 3.0, CONC, BR, .24, .18, 1.5, acab="concreto", junta="#8a867a"); laje(P, 4.2, 7.0, 4.1, ["#a9a69c", "#9e9b91"], BR, .2, .14, 1.6, x=-2.0, y=.1, z0=2.9, acab="concreto", junta="#77746a"); zt = 4.1; [ar(P, x, y, zt, 1.2, .9, .4, 1, AR, acab="concreto") for x, y in ((-3.2, 2.7), (-1.9, 2.7), (-3.2, 1.6))]; caixa_dagua(P, -1.0, 1.3, zt, .55); caixa_dagua(P, -1.0, .1, zt, .55); [solar(P, -2.95, -.7 - i * .95, zt, 1.6, .8, 3, 2, inc=.2) for i in range(3)]; casinha(P, -.9, -1.6, zt, 1.0, 1.1, .35, BR, None, acab="concreto"); mastro(P, -.7, 2.9, zt, .4, .10, "#8a8f94")
    tabuas(P, .35, 4.1, -.9, 3.6, z, .22, .06, PINUS, onda=.002, ponta=0, eixo="y"); m = P.marca(); piscina(P, 2.0, 3.0, 1); P.move(T(1.75, 1.6, z + .04), m); [espreguicadeira(P, 3.5, y, z + .06) for y in (2.7,)]; m = P.marca(); mesa_sol(P, .7, "#4f86b8", "#d6cfc2"); P.move(T(3.4, .3, z + .06) @ E(.75), m)
    for x in (.8, 2.0, 3.2): cx(P, x + .3, -3.0, z, 1.05, .7, .28, BR, "concreto", .03); m = P.marca(); copa(P, .42, .5, GR, rt=(.18, .24), folha=(.12, .08), dens=260, raiz=False); P.move(T(x + .3, -3.0, z + .2), m)
@peca("garagem", "garagem", "Garagem", "construcoes", medida=(3.6, 4))
def _(P):
    telhado_duas_aguas(P, 3.7, 3.4, 1.05, 1.75, y=.2, eixo="y", cobre=cob(TG), oitao=BR); cumeeira(P, (0, -1.66, 1.78), (0, 2.06, 1.78), .12, .36, TG, "telha_limpa", tipo="quina"); piso(P, -1.3, 1.3, -2.05, -1.6, cel=.65); m = P.marca(); P.add(caixa(.9, .75, .03, .01), ["#4f86b8"], "tecido"); P.move(T(.8, .9, 1.52) @ Ry(.39) @ Rz(.1), m); [P.add(bloco(.18, .12, .10, k, .1), "#a8654c", "pedra", T(.8 + dx, .9 + dy, 1.56 - dx * .40)) for k, (dx, dy) in enumerate(((-.38, .3), (.38, .3), (-.38, -.3), (.38, -.3)))]; P.add(revol([(.13, -.05), (.22, -.05), (.24, 0), (.22, .05), (.13, .05)], 22, tampa=False), "#2a2b2e", "liso", T(-.85, -.4, 1.52) @ Ry(-.39))
def toldo(P, W, y0, y1, z0, z1, c1, c2, n=13):
    A, B = hexa(c1), hexa(c2); pano(P, -W / 2, W / 2, y0, y1, lambda X, Y: (X, Y - .03 * np.abs(np.sin((X / W + .5) * n * math.pi)) * (Y < y0 + .05), z0 + (z1 - z0) * (Y - y0) / (y1 - y0) - .12 * np.clip((y0 + .12 - Y) / .12, 0, 1)), None, lambda x, y: np.where((np.floor((x / W + .5) * n).astype(int) % 2 == 0)[:, None], A, B), 160, 22)
for i, (c1, c2) in enumerate((("#c9483a", "#d6cfc2"), ("#3f8a68", "#d6cfc2"))):
    @peca("loja_%d" % (i + 1), "loja", "Loja", "construcoes", medida=(6, 5))
    def _(P, i=i, c1=c1, c2=c2):
        z = laje(P, 5.8, 4.0, 1.7, [CONC, ["#8f8a80", "#858076"]][i], [BR, ["#a8654c", "#985a43"]][i], .22, .16, 1.5, acab="concreto", junta="#77746a", y=.5); toldo(P, 5.4, -2.45, -1.52, 1.05, 1.45, c1, c2); ar(P, -1.9, 1.5, z, 1.3, .9, .5, 2, AR, acab="concreto"); ar(P, -.5, 1.5, z, .9, .9, .5, 1, AR, acab="concreto"); duto(P, [(-1.9, .9, z + .05), (-1.9, .0, z + .05), (.6, .0, z + .05)], .32, .24, MET, "metal"); P.add(revol([(.16, 0), (.16, .2), (.24, .26), (.22, .36), (.06, .42)], 18), MET, "metal", T(1.0, 1.7, z)); poca(P, 1.6, -.3, z, .4, "#8a8f8c")
        if i == 0: placa_l = P.marca(); P.add(cil(.62, .16, 32), "#c9483a", "pintura", T(1.9, 1.1, z + .25)); P.add(revol([(.42, .40), (.52, .43), (.42, .46)], 32, tampa=False), "#d6cfc2", "pintura", T(1.9, 1.1, z)); P.add(revol([(.14, .41), (.20, .44), (.02, .47)], 22), "#e0b13c", "pintura", T(1.9, 1.1, z)); [viga(P, (1.9 + s * .5, 1.5, z), (1.9 + s * .3, 1.1, z + .3), .05, .05, MET, "metal", 0) for s in (-1, 1)]
        else: claraboia(P, 1.4, 1.0, z, 1.5, 1.0, nx=3, quadro=MET); caixa_dagua(P, 2.3, -.4, z, .40)
        piso(P, -2.7, 2.7, -2.5, -1.6, CONC, .55, .04); [vaso_flor(P, x, -2.38, "#e0b13c") for x in (-2.75, 2.75)]
@peca("posto", "posto", "Posto de gasolina", "construcoes", medida=(6, 4.5))
def _(P):
    z = 2.2; P.add(caixa(5.9, 4.4, .30, .05), BR, "pintura", T(0, 0, z - .3), reflexo=.3); P.add(caixa(5.55, 4.05, .02, .008), ["#c2beb2"], "concreto", T(0, 0, z)); r = lambda s, zz, c, h=.02: [P.add(caixa(*q), c, "pintura", T(*w), reflexo=.3) for q, w in (((5.9 * s, .16, h, .006), (0, 2.12 * s + .0, zz)), ((5.9 * s, .16, h, .006), (0, -2.12 * s, zz)), ((.16, 4.4 * s, h, .006), (2.87 * s, 0, zz)), ((.16, 4.4 * s, h, .006), (-2.87 * s, 0, zz)))]; r(1, z, "#c9483a", .035); r(.925, z + .001, "#e0b13c", .025)
    for x in np.linspace(-2.2, 2.2, 5): cx(P, x, 0, z + .01, .05, 3.7, .03, ["#cfccc0"], "concreto", .01)
    P.add(cil(.80, .10, 40), "#c9483a", "pintura", T(0, 0, z + .03)); P.add(cil(.66, .11, 40), "#d6cfc2", "pintura", T(0, 0, z + .03)); a = np.linspace(.12, TAU - .12, 60); gota = np.stack([np.sin(a) * np.sin(a / 2) ** 1.5 * .42, np.cos(a) * .46 - .04], -1); P.add(extr(gota, 0, .14, .02), "#c9483a", "pintura", T(0, 0, z + .03)); [ar(P, x, 1.3, z + .02, .9, .7, .32, 1, AR, acab="concreto") for x in (-1.9,)]; [P.add(cil(.05, .06, 10), "#5a5c60", "metal", T(x, y, z)) for x in (-1.9, 1.9) for y in (-1.2,)]; poca(P, 1.7, 1.1, z + .02, .34, "#b0b4b0")
@peca("celeiro", "celeiro", "Celeiro", "construcoes", medida=(6, 8))
def _(P):
    VM = ["#a04436", "#92392e", "#ad5041"]; zn = lambda P, o, u, v, pol: chapa_plana(P, o, u, v, pol, ["#a2503f", "#944636", "#ae5c49"]); telhado_gambrel(P, 7.6, 5.6, 1.5, 2.45, 3.0, y=.1, eixo="y", cobre=zn, oitao=BR, q=.32); viga(P, (0, -3.75, 3.04), (0, 3.95, 3.04), .26, .08, MET, "chapa", 0); [(P.add(caixa(.62, .62, .28, .03), VM, "madeira", T(0, y, 2.95)), telhado_quatro_aguas(P, .84, .84, 3.22, 3.55, .42, cobre=lambda P, o, u, v, pol: chapa_plana(P, o, u, v, pol, ["#8a9092"], .2)) if False else P.add(revol([(.58, 0), (.02, .34)], 4), ["#b3b0a4"], "chapa", T(0, y, 3.22) @ Rz(.785))) for y in (-1.6, 1.8)]
    P.add(cubo(-2.3, 2.3, -3.9, -3.6, 0, 1.5), VM, "madeira"); viga(P, (0, -3.6, 2.6), (0, -3.98, 2.6), .16, .14, PINUS, "madeira"); P.add(cubo(-1.1, 1.1, -3.98, -3.8, 0, .05), CONC, "concreto"); [P.add(tubo([(0, 1.8, 3.5), (0, 1.8, 3.8)], .02, 6), "#4a4c50", "metal"), P.add(caixa(.5, .05, .03, .01), "#4a4c50", "metal", T(0, 1.8, 3.76) @ Rz(.7)), P.add(extr([(0, .10), (-.08, -.04), (.08, -.04)], 0, .03, .008), "#4a4c50", "metal", T(.2, 1.97, 3.76) @ Rz(-.87))]
def chapa_plana(P, o, u, v, pol, tons, larg=.62):
    """Telha metálica trapezoidal, em folhas."""
    o = np.asarray(o, float); u = uni(u); v = uni(v); n = np.cross(u, v); pol = np.asarray(pol, float); a, b = pol.min(0), pol.max(0); k = max(1, round((b[0] - a[0]) / larg)); w = (b[0] - a[0]) / k
    for i in range(k): m = grade(0, w * 1.01, 0, b[1] - a[1], 26, 3, lambda X, Y: .05 + .035 * np.clip(2.4 * np.cos(X / w * 3 * TAU) - 1.1, 0, 1)); P.add(m, tons, "chapa_l", base(o + u * (a[0] + i * w) + v * (a[1] - P.r.uniform(0, .04)), u, v, n), .07)
ACAB["chapa_l"] = dict(mancha=(.8, .14), gran=(5, .06), relevo=.003, refl=.5, camada=[("#8a5a3e", .12, 1.0, .5)])
@peca("silo", "silo", "Silo", "construcoes", medida=(2.4, 2.4))
def _(P):
    C = ["#aeb4b6", "#a0a7a9"]; P.add(cil(1.16, .12, 40), CONC, "concreto"); P.add(revol([(1.08, .1), (1.08, 2.6), (1.12, 2.66)], 48), C, "chapa_l"); q = np.linspace(0, 1, 9); P.add(revol([(1.12 * math.cos(t * 1.45), 2.66 + .62 * math.sin(t * 1.45)) for t in q] + [(.001, 3.29)], 48), C, "chapa_l"); [P.add(varre([(math.cos(a) * 1.12 * math.cos(t * 1.45), math.sin(a) * 1.12 * math.cos(t * 1.45), 2.67 + .62 * math.sin(t * 1.45)) for t in q], ret(.05, .035, .01)), C, "chapa_l") for a in np.arange(16) / 16 * TAU]
    P.add(cil(.24, .14, 20), ["#c9483a"], "pintura", T(0, 0, 3.24)); [cx(P, s * .13, -1.12, .1, .04, .05, 2.6, "#8a8f94", "metal", .01) for s in (-1, 1)]; [viga(P, (s * .13, -1.10, 2.72), (s * .13, -.22, 3.34), .04, .04, "#7a7f84", "metal", 0) for s in (-1, 1)]; [viga(P, (-.13, -1.05 + i * .13, 2.78 + i * .092), (.13, -1.05 + i * .13, 2.78 + i * .092), .035, .03, "#7a7f84", "metal", 0) for i in range(7)]; P.add(tubo([(.3, .2, 3.3), (1.0, .85, 3.0), (1.05, .9, .3)], .07, 10), MET, "metal")
def piscina(P, W, C, k=0):
    """Água clara com reflexos de luz no fundo, borda de pedra e escada."""
    W2, C2 = W / 2, C / 2
    if k == 1: pol = lambda e: np.array([(math.copysign(abs(math.cos(a)) ** .30, math.cos(a)) * (W2 - e), math.copysign(abs(math.sin(a)) ** .30, math.sin(a)) * (C2 - e)) for a in np.arange(80) / 80 * TAU])
    else: pol = lambda e: np.array([((W2 - e) * (1 - .24 * max(0, math.cos(a - .2)) ** 3 * abs(math.cos(a))) * math.cos(a) * (1 + .12 * math.sin(a)), (C2 - e) * math.sin(a)) for a in np.arange(90) / 90 * TAU])
    e = pol(.0); P.add(extr(e, 0, .10, .02), "#8a857a", "concreto"); d = np.linalg.norm(np.diff(np.vstack([e, e[:1]]), axis=0), axis=1); s = np.concatenate([[0], np.cumsum(d)]); n = round(s[-1] / .34); f = pol(.13)
    for i in range(n): t = (i + .5) / n * s[-1]; j = min(np.searchsorted(s, t) - 1, len(e) - 1); u = (t - s[j]) / d[j]; p = f[j] * (1 - u) + f[(j + 1) % len(e)] * u; g = f[(j + 1) % len(e)] - f[j]; P.add(bloco(.325, .24, .10, i, .03, .16).t(T(p[0], p[1], .06) @ Rz(math.atan2(g[1], g[0]))), ["#ddd5c0", "#d2c9b3", "#e5decb"], "concreto", var=.06)
    q = pol(.22); x0, y0 = q.min(0); x1, y1 = q.max(0); nx, ny = int((x1 - x0) * 45), int((y1 - y0) * 45); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); p = np.stack([X, Y, X * 0], -1).reshape(-1, 3); a1 = ruido(p * 3.1 + ruido(p * 1.5, 3)[:, None] * .6, 5); a2 = ruido(p * 4.3 + 9, 8); ca = np.clip(1 - np.abs(a1) * 5.5, 0, 1) ** 1.5 * .8 + np.clip(1 - np.abs(a2) * 6, 0, 1) ** 2 * .4; fundo_ = np.clip((p[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]; cor = hexa("#5fc3cf") * (1 - fundo_) + hexa("#2f8fb4") * fundo_; cor = np.clip(cor + ca[:, None] * [.22, .24, .20], 0, 1); m = Malha(np.c_[p[:, :2], .115 + .012 * ruido(p * 2.6, 4)], [np.stack([(i := (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()), i + 1, i + nx + 1, i + nx], -1)]); ok = dentro(m.v[:, :2], q); m.f = [m.f[0][ok[m.f[0]].all(1)]]; P.add(m, cor, "agua")
    [P.add(tubo(linha((s_ * .16 + .0, -C2 + .02, .16), (s_ * .16, -C2 + .10, .36), (s_ * .16, -C2 + .34, .30), (s_ * .16, -C2 + .40, .10), n=6), .024, 7), MET, "metal") for s_ in (-1, 1)]
@peca("piscina_1", "piscina", "Piscina", "construcoes", medida=(3, 4.5))
def _(P):
    piscina(P, 2.95, 4.45, 1); a = np.linspace(0, TAU, 30); P.add(tubo(np.stack([-.5 + np.cos(a) * .24, .9 + np.sin(a) * .24, a * 0 + .16], -1), .085, 12), None if False else np.repeat(np.where((np.arange(30) // 4 % 2 == 0)[:, None], hexa("#e0574a"), hexa("#f2ede0")), 12, 0), "pintura"); P.add(bloco(.55, 1.05, .07, 3, .03, .24).t(T(.62, .1, .10) @ Rz(.35)), ["#e8c04a"], "pintura"); P.add(bola(.11).t(T(.2, 1.5, .18)), "#d85a8a", "pintura")
@peca("piscina_2", "piscina", "Piscina", "construcoes", medida=(3, 4.5))
def _(P): piscina(P, 2.95, 4.45, 0); cx(P, 0, 2.02, .1, .42, .85, .08, ["#cdc9bd"], "concreto", .02) if True else None; P.add(bloco(.26, .34, .08, 3, .05, .4).t(T(-.3, .5, .10)), "#7fc34a", "pintura")
@peca("ponte", "ponte", "Ponte de concreto", "construcoes", medida=(3.4, 5))
def _(P):
    P.add(caixa(3.0, 5.0, .30, .02), CONC, "concreto"); P.add(caixa(2.5, 5.0, .03, .004), ASF, "concreto", T(0, 0, .29)); [cx(P, 0, y, .30, 2.6, .05, .03, "#3a3b3e", "liso", .01) for y in (-1.67, 0, 1.67)]; [pintado(P, ret_(-.05, .05, y - .3, y + .3), "#e0b13c", 3, .2, z=.335) for y in (-2.0, -.83, .83, 2.0)]
    for s in (-1, 1): P.add(caixa(5.0, .22, .12, .02), CONC, "concreto", T(s * 1.36, 0, .28) @ Rz(math.pi / 2)); [P.add(caixa(1.62, .20, .50, .035), BR, "concreto", T(s * 1.56, y, .15) @ Rz(math.pi / 2)) for y in (-1.67, 0, 1.67)]; [P.add(caixa(.26, .26, .62, .035), CONC, "concreto", T(s * 1.56, y, .15)) for y in (-2.36, -.83, .83, 2.36)]
ret_ = lambda x0, x1, y0, y1: np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], float)
def pintado(P, pol, cor, s=0, gasto=.2, dens=70, z=.0):
    x0, y0 = np.min(pol, 0); x1, y1 = np.max(pol, 0); d = 1 / dens; X, Y = np.meshgrid(np.arange(x0, x1 - d * .5, d), np.arange(y0, y1 - d * .5, d)); p = np.stack([X + d / 2, Y + d / 2], -1).reshape(-1, 2); g = fbm(np.c_[p * 3.2, p[:, :1] * 0 + s], 4, s); q = p[g < .67 - gasto * .55]; P.inst(Malha([(0, 0, .012), (d, 0, .012), (d, d, .012), (0, d, .012)], [np.array([[0, 1, 2, 3]])]), [T(a - d / 2, b - d / 2, z) for a, b in q], cor, "concreto", var=0)

# ================================================================ rua
CV = "#2a3946"
@peca("carro_1", "carro", "Carro", "rua", medida=(1.6, 3))
def _(P): carro(P, 1.5, 2.95, "#c2402f", vidro=CV, aceso=False)
@peca("carro_2", "carro", "Carro", "rua", medida=(1.6, 3))
def _(P): carro(P, 1.5, 2.7, "#4a86b8", vidro=CV, aceso=False, cab=(.27, .40, .88, .97), canto=2.6, wcab=.82); cano(P, [(-.42, -.1, .88), (-.42, .95, .88)], .022, "#8a8f94", "metal", False); cano(P, [(.42, -.1, .88), (.42, .95, .88)], .022, "#8a8f94", "metal", False)
@peca("carro_3", "carro", "Carro", "rua", medida=(1.6, 3))
def _(P): carro(P, 1.52, 3.0, "#c4c3bc", vidro=CV, aceso=False, cab=(.30, .43, .72, .85), teto=None); cx(P, .0, .32, .812, .5, .44, .012, "#1f2a34", "vidro", .005)
@peca("carro_4", "carro", "Conversível", "rua", medida=(1.6, 3))
def _(P):
    def pt(X, Y, t, U, p, al, la): p((np.abs(X) < .52) & (t > .43) & (t < .74), "#5a3a2a", 0, .1); p((np.abs(np.abs(X) - .14) < .045) & ((t < .30) | (t > .80)) & (t > .07) & (t < .95), "#d6cfc2")
    carro(P, 1.5, 2.95, "#e0a92e", vidro=CV, aceso=False, cab=(.33, .40, .405, .42), hc=.16, pinta=pt, canto=2.3); m = P.marca()
    for x in (-.27, .27):
        for y in (.05, .52): P.add(bloco(.40, .36, .12, 3, .03, .34).t(T(x, y, .44)), ["#8a4a34"], "tecido"); P.add(bloco(.40, .14, .30, 4, .03, .34).t(T(x, y + .20, .44)), ["#7a402c"], "tecido")
    P.add(revol([(.12, 0), (.14, .015), (.12, .03)], 20, tampa=False), "#26272a", "liso", T(-.27, -.20, .60) @ Rx(-.6)); viga(P, (-.39, -.20, .61), (-.15, -.20, .61), .03, .02, "#26272a", "liso", 0)
@peca("carro_5", "carro", "Perua", "rua", medida=(1.6, 3))
def _(P):
    carro(P, 1.52, 3.0, "#4f7a5a", vidro=CV, aceso=False, cab=(.27, .39, .90, .97), wcab=.84, portas=3); [cano(P, [(s * .46, -.15, .87), (s * .46, 1.1, .87)], .024, "#8a8f94", "metal", False) for s in (-1, 1)]; [cano(P, [(-.48, y, .89), (.48, y, .89)], .022, "#8a8f94", "metal", False) for y in (.05, .9)]; P.add(extr(np.array([(0, -.95), (.17, -.6), (.20, .2), (.13, .75), (0, .85), (-.13, .75), (-.20, .2), (-.17, -.6)]) * .82, 0, .07, .03), ["#e8e2d0"], "pintura", T(-.16, .42, .92) @ Rz(.05)); P.add(caixa(.03, 1.25, .012, .003), "#d8574a", "pintura", T(-.16, .42, .985) @ Rz(.05)); cx(P, .28, .5, .91, .3, .55, .16, ["#6a5a48"], "tecido", .05, -.06)
@peca("caminhonete", "caminhonete", "Caminhonete", "rua", medida=(1.7, 3.4))
def _(P):
    carro(P, 1.6, 3.4, "#7f8f9a", vidro=CV, aceso=False, cab=(.26, .36, .50, .56), hcapo=.52, hb=.54, htras=.54, cacamba=.575, portas=2, canto=2.8, acab="lataria_suja"); m = P.marca(); [P.add(tubo([(-.45 + i * .14, .42, .34), (-.42 + i * .14, 1.5, .34 + .05 * (i % 2))], .05, 9), PINUS, "madeira") for i in range(3)]; saco(P, .32, .55, .30, .22, ["#cfc7b0"]); m = P.marca(); caixote(P, .42, .28, PINUS, ["#a8824e"], "madeira"); P.move(T(.30, 1.15, .28) @ Rz(.12), m)
@peca("onibus", "onibus", "Ônibus", "rua", medida=(1.9, 6))
def _(P):
    def pt(X, Y, t, U, p, al, la): p((np.abs(X) > .56) & (np.abs(X) < .64) & (t > .10) & (t < .95), "#2f3338"); p((np.abs(X) < .55) & (np.abs((t * 9) % 1 - .5) < .02) & (t > .1) & (t < .95), "#b88420")
    carro(P, 1.8, 5.95, "#dda32c", vidro=CV, aceso=False, cab=(.025, .06, .965, .985), hc=.75, hb=.55, hcapo=.6, wcab=.95, pinta=pt, canto=4, portas=9); [cx(P, 0, y, 1.29, .8, .75, .05, ["#e6b548"], "pintura", .03) for y in (-1.5, 1.35)]; ar(P, 0, 0, 1.29, .95, 1.1, .16, 0, BR, acab="concreto"); [cx(P, 0, y, 1.335, .56, .5, .02, "#c99228", "pintura", .008) for y in (-1.5, 1.35)]; cx(P, 0, -2.62, 1.28, 1.0, .12, .06, "#2f3338", "liso", .02)
@peca("caminhao", "caminhao", "Caminhão", "rua", medida=(1.9, 5))
def _(P):
    m = P.marca(); carro(P, 1.72, 2.1, "#3f6f9a", vidro=CV, aceso=False, cab=(.12, .30, .80, .95), hc=.62, hb=.60, hcapo=.55, wcab=.92, canto=3.4, portas=1); P.move(T(0, -1.42, .05), m); cx(P, 0, .72, .35, 1.82, 3.45, 1.15, ["#c6c2b6"], "pintura", .04, reflexo=.3); [cx(P, 0, -.90 + i * .54, 1.49, 1.74, .05, .03, ["#cfccc0"], "pintura", .01) for i in range(7)]; [cx(P, s * .87, .72, 1.44, .08, 3.42, .09, ["#c4c1b5"], "metal", .02) for s in (-1, 1)]; [cx(P, 0, y, 1.44, 1.80, .08, .09, ["#c4c1b5"], "metal", .02) for y in (-.98, 2.42)]; cx(P, -.72, -.99, .3, .2, .1, .5, MET, "metal"); [P.add(tubo([(s * .74, -.62, .4), (s * .74, -.62, 1.55)], .05, 10), MET, "metal") for s in (-1, 1)]
@peca("poste", "poste", "Poste", "rua", medida=(.8, .8))
def _(P): P.add(revol([(.13, 0), (.11, .1), (.05, .14), (.045, 2.5)], 14), MET, "metal", T(0, .30, 0)); viga(P, (0, .34, 2.48), (0, -.12, 2.54), .07, .06, MET, "metal", 0); P.add(bloco(.24, .48, .12, 3, .01, .36).t(T(0, -.14, 2.46)), MET, "metal"); P.add(bloco(.15, .32, .05, 3, .01, .36).t(T(0, -.16, 2.56)), "#ffe9b0", "luz", brilho=.9); P.add(cil(.09, .05, 14), MET, "metal", T(0, .30, 2.48))
@peca("banco", "banco", "Banco", "rua", medida=(1.5, .5))
def _(P): [cx(P, s * .56, .02, 0, .08, .44, .30, "#4a4c50", "ferro", .015) for s in (-1, 1)]; [cx(P, 0, .19 - i * .115, .30, 1.46, .095, .05, PINUS, "madeira", .015) for i in range(3)]; [cx(P, 0, -.15 - i * .055, .40 + i * .13, 1.46, .06, .10, PINUS, "madeira", .015) for i in range(2)]; [cx(P, s * .60, .0, .42, .07, .40, .04, "#4a4c50", "ferro", .015) for s in (-1, 1)]
@peca("lixeira", "lixeira", "Lixeira", "rua", medida=(.6, .6))
def _(P): V = ["#4f7f5a", "#47744f"]; P.add(revol([(.20, 0), (.25, .5), (.28, .52), (.28, .57), (.21, .57), (.20, .4), (.001, .38)], 28), V, "pintura"); [P.add(caixa(.02, .03, .44, .006), V, "pintura", T(math.cos(a) * .235, math.sin(a) * .235, .04)) for a in np.arange(16) / 16 * TAU]; [P.add([bola(.09, .08, .07, i, .4), caixa(.16, .1, .05, .01), cil(.045, .12, 10)][i % 3], ["#cdc9bd", "#c9833a", "#c9483a"][i % 3], "liso", T(x, y, .42) @ Rz(i) @ Rx(.5)) for i, (x, y) in enumerate(((-.06, .06), (.07, .02), (0, -.09), (.05, .10)))]
@peca("hidrante", "hidrante", "Hidrante", "rua", medida=(.5, .5))
def _(P): V = ["#c9402f"]; P.add(revol([(.19, 0), (.19, .05), (.12, .07), (.12, .38), (.15, .40), (.15, .45), (.12, .48), (.06, .55), (.001, .57)], 24), V, "pintura"); [P.add(tubo([(0, 0, .30), (math.cos(a) * .20, math.sin(a) * .20, .30)], .06, 12), V, "pintura") or P.add(tubo([(math.cos(a) * .19, math.sin(a) * .19, .30), (math.cos(a) * .235, math.sin(a) * .235, .30)], .075, 8), ["#d8d4c8"], "metal") for a in (0, math.pi, -math.pi / 2)]; P.add(extr(disco(.045, 5), 0, .05, .01), ["#e0b13c"], "metal", T(0, 0, .56)); [P.add(bola(.018, sub=1).t(T(math.cos(a) * .135, math.sin(a) * .135, .46)), "#d8d4c8", "metal") for a in np.arange(8) / 8 * TAU]
@peca("semaforo", "semaforo", "Semáforo", "rua", medida=(.8, .8))
def _(P):
    P.add(revol([(.12, 0), (.05, .1), (.045, 2.2)], 12), "#5a5c60", "metal", T(0, .30, 0)); viga(P, (0, .34, 2.2), (0, -.05, 2.2), .06, .06, "#5a5c60", "metal", 0); m = P.marca(); cx(P, 0, 0, 0, .27, .62, .10, "#d8a52e", "pintura", .035); cx(P, 0, 0, .09, .21, .56, .02, "#26272a", "liso", .02); [(P.add(cil(.070, .03, 20, .008), c, "luz", T(0, y, .10), brilho=b), P.add(revol([(.074, .10), (.088, .11), (.088, .16), (.078, .16)], 20, tampa=False), "#26272a", "liso", T(0, y, 0))) for y, c, b in ((.185, "#ff4a38", 1.), (0, "#8a6a20", .15), (-.185, "#2a6a3c", .15))]; P.move(T(0, -.06, 2.12) @ Rx(.22), m)
@peca("cerca", "cerca", "Cerca de madeira", "rua", medida=(2, .2), quadro=(2.0, .24))
def _(P): [cx(P, 0, .05, z, 2.0, .05, .08, BR, "pintura", .01) for z in (.2, .5)]; [P.add(varre([(0, 0, 0), (0, 0, .62), (0, 0, .72)], ret(.13, .05, .01, -.025), [(1, 1), (1, 1), (.12, 1)], cima=(0, 1, 0)), BR, "pintura", T(x, -.01, 0), .07) for x in np.linspace(-.92, .92, 12)]; [cx(P, x, .06, 0, .10, .11, .70, BR, "pintura", .02) for x in (-.95, 0, .95)]
@peca("faixa", "faixa", "Faixa tracejada", "rua", chato=True, quadro=(.24, 1.24))
def _(P): pintado(P, ret_(-.09, .09, -.6, .6), "#cfcbbd", 1)
@peca("pedestre", "pedestre", "Faixa de pedestre", "rua", chato=True, quadro=(3.04, 1.64))
def _(P): [pintado(P, ret_(-1.5 + i * .46, -1.5 + i * .46 + .24, -.8, .8), "#cfcbbd", i, .3) for i in range(7)]
@peca("trampolim", "trampolim", "Cama elástica", "rua", medida=(2, 2))
def _(P):
    P.add(cil(.80, .02, 44, .005), "#2f3338", "tecido", T(0, 0, .5)); P.add(revol([(.77, .53), (.82, .575), (.93, .575), (.97, .53), (.93, .49)], 44, tampa=False), "#3f7fb0", "pintura", reflexo=.2); [P.add(varre([(math.cos(a) * .775, math.sin(a) * .775, .56), (math.cos(a) * .97, math.sin(a) * .97, .58)], ret(.03, .012, .004)), "#cfcbbd", "tecido") for a in np.arange(12) / 12 * TAU]; P.add(revol([(.30, .521), (.33, .526), (.30, .531)], 36, tampa=False), "#d8d4c8", "tecido")
    for a in np.arange(6) / 6 * TAU + .26: P.add(tubo([(math.cos(a) * .96, math.sin(a) * .96, 0), (math.cos(a) * .96, math.sin(a) * .96, 1.25)], .03, 8), MET, "metal"); P.add(bola(.05, sub=2).t(T(math.cos(a) * .96, math.sin(a) * .96, 1.27)), "#e0b13c", "pintura")
    P.add(tubo(np.array([(math.cos(t) * .96, math.sin(t) * .96, 1.22) for t in np.linspace(0, TAU, 60)]), .012, 5), "#4a4c50", "liso"); [P.add(bola(.10).t(T(.3, -.25, .62)), "#d8574a", "pintura")]
def mesa_sol(P, R, c1, c2, n=8):
    P.add(cil(R * .85, .06, 30), PINUS, "madeira", T(0, 0, .42)); P.add(cil(.03, 1.3, 8), PINUS, "madeira")
    for i in range(4): a = i / 4 * TAU + .785; m = P.marca(); cx(P, 0, 0, .22, .42, .40, .05, PINUS, "madeira", .015); cx(P, 0, -.18, .3, .42, .05, .3, PINUS, "madeira", .015); P.move(T(math.cos(a) * R * 1.12, math.sin(a) * R * 1.12, 0) @ Rz(a + math.pi / 2 + math.pi), m)
    A = np.linspace(0, TAU, n * 12 + 1); q, a = np.meshgrid(np.linspace(0.02, 1, 14), A, indexing="ij"); k = np.abs(np.sin(a * n / 2)); r_ = R * 1.06 * q * (1 - .07 * k * q); v = np.stack([r_ * np.cos(a), r_ * np.sin(a), 1.42 - .34 * q ** 1.5 - .05 * k * q], -1).reshape(-1, 3); w = n * 12 + 1; i = (np.arange(13)[:, None] * w + np.arange(w - 1)[None]).ravel(); s = (np.floor(a * n / TAU + 1e-6).astype(int) % 2).ravel()[:, None]; P.add(Malha(v, [np.stack([i, i + w, i + w + 1, i + 1], -1)]), np.where(s, hexa(c1), hexa(c2)), "tecido"); P.add(bola(.05, .05, .06).t(T(0, 0, 1.43)), PINUS, "madeira")
@peca("mesa_jardim", "mesa_jardim", "Mesa com guarda-sol", "rua", medida=(1.8, 1.8))
def _(P): mesa_sol(P, .72, "#3f8a9a", "#d6cfc2")
@peca("trator", "trator", "Trator", "rua", medida=(1.8, 3))
def _(P):
    V = ["#b83a2c"]; [P.add(revol([(R * .55, -w / 2), (R * .90, -w / 2), (R, -w * .3), (R, w * .3), (R * .90, w / 2), (R * .55, w / 2)], 30, tampa=False), "#34363a", "liso", T(s * x, y, R) @ Ry(math.pi / 2)) for s in (-1, 1) for R, w, x, y in ((.58, .40, .68, .72), (.32, .24, .50, -1.0))]
    for s in (-1, 1):
        for i in range(15): a = i / 15 * TAU; [P.add(caixa(.22, .07, .05, .012), "#26272a", "liso", T(s * .68 + d * .10, .72 + math.cos(a) * .58, .58 + math.sin(a) * .58) @ Rx(a - math.pi / 2) @ Rz(d * .5)) for d in (-1, 1)]
        P.add(varre([(s * .52, .72 - math.cos(a) * .68, .58 + math.sin(a) * .68) for a in np.linspace(1.15, 2.7, 10)], ret(.26, .05, .02)), V, "lataria"); P.add(cil(.12, .10, 14), "#e0b13c", "pintura", T(s * .50, -1.0, .32) @ Ry(s * math.pi / 2)); P.add(bola(.07, .05, .07).t(T(s * .15, -1.44, .72)), "#fff0c8", "vidro")
    P.add(bloco(.56, 1.42, .48, 3, .01, .2).t(T(0, -.72, .40)), V, "lataria"); [cx(P, s * .17, -.75, .87, .03, 1.1, .02, "#8a2a20", "lataria", .008) for s in (-1, 1)]; P.add(tubo([(.12, -.85, .85), (.12, -.85, 1.4)], .05, 12), "#4a4c50", "metal"); cx(P, 0, -1.43, .42, .50, .04, .40, "#2f3135", "metal"); P.add(cil(.05, .05, 12), "#d8d4c8", "metal", T(-.12, -.95, .87)); cx(P, 0, .55, .45, .72, .9, .12, "#4a4c50", "metal"); P.add(bloco(.46, .42, .14, 4, .02, .34).t(T(0, .78, .74)), "#2a2b2e", "tecido"); P.add(bloco(.46, .12, .34, 5, .02, .34).t(T(0, 1.00, .76)), "#2a2b2e", "tecido"); P.add(revol([(.16, 0), (.19, .02), (.16, .04)], 22, tampa=False), "#26272a", "liso", T(0, .30, 1.02) @ Rx(-.4)); [viga(P, (0, .30, 1.03), (math.cos(a) * .17, .30 + math.sin(a) * .16, 1.03 + math.sin(a) * -.06), .03, .02, "#26272a", "liso", 0) for a in (0, 2.1, 4.2)]; P.add(tubo([(0, .05, .8), (0, .30, 1.02)], .03, 8), "#4a4c50", "metal"); cx(P, 0, 1.38, .4, .16, .3, .08, "#4a4c50", "metal")
@peca("feno", "feno", "Rolo de feno", "rua", medida=(1.2, 1.2))
def _(P):
    T_ = ["#d0ab58", "#c09b4c", "#dbb868", "#ab8840"]; r = P.r; R = .50; P.add(tubo([(-.55, 0, R), (.55, 0, R)], R * .94, 30), "#8a6c36", "palha"); n = 900; a = r.uniform(.05, math.pi - .05, n); x = r.uniform(-.54, .54, n); p = np.stack([x, np.cos(a) * R, R + np.sin(a) * R], -1); no = np.stack([x * 0, np.cos(a), np.sin(a)], -1); d = np.stack([r.normal(0, .28, n), -np.sin(a), np.cos(a)], -1) * r.choice([-1, 1], n)[:, None]; l = r.uniform(.16, .30, n); poe_folhas(P, p, d + no * .06, no, l, l * .22, P.cores(T_, n, .14), "fina", .5, acab="palha")
    [P.add(varre([(x_, math.cos(b) * R * 1.03, R + math.sin(b) * R * 1.03) for b in np.linspace(.1, math.pi - .1, 20)], ret(.03, .015, .004)), "#e8e2d0", "tecido") for x_ in (-.35, -.12, .12, .35)]; [P.add(tubo(np.array([(s * .565, math.cos(t) * t * .021, R + math.sin(t) * t * .021) for t in np.linspace(0, 21, 100)]), .02, 5), T_, "palha") for s in (-1, 1)]

# ================================================================ interior
PAR = ["#c8c2b1", "#beb8a7"]; LOU = ["#cfcec6", "#c7c6be"]; MV = ["#a9794a", "#9c6e42", "#b58556"]
def bat(P): [cx(P, s * .44, 0, 0, .12, .36, .86, PAR, "pintura", .02) for s in (-1, 1)]; P.add(caixa(.78, .30, .02, .005), MV, "madeira")
@peca("porta", "porta", "Porta", "interior", medida=(1, .4), quadro=(1.04, .44))
def _(P): bat(P); cx(P, 0, 0, 0, .76, .14, .76, ["#b98a58"], "madeira", .02); [P.add(bola(.04).t(T(.27, s * .11, .6)), "#c9c6ba", "metal") for s in (-1, 1)]; cx(P, 0, 0, .755, .62, .05, .012, ["#a9794a"], "madeira", .004)
@peca("porta_aberta", "porta_aberta", "Porta aberta", "interior", quadro=(1.04, 1.04))
def _(P): bat(P); m = P.marca(); cx(P, .38, 0, 0, .76, .13, .76, ["#b98a58"], "madeira", .02); cx(P, .38, 0, .755, .62, .05, .012, ["#a9794a"], "madeira", .004); [P.add(bola(.04).t(T(.66, s * .10, .6)), "#c9c6ba", "metal") for s in (-1, 1)]; P.move(T(-.34, 0, 0) @ Rz(-math.pi / 2 + .12), m)
@peca("janela", "janela", "Janela", "interior", medida=(1, .3), quadro=(1.04, .34))
def _(P): cx(P, 0, 0, 0, 1.0, .28, .42, PAR, "pintura", .02); [cx(P, s * .47, 0, 0, .06, .28, .84, PAR, "pintura", .015) for s in (-1, 1)]; cx(P, 0, 0, .4, .88, .07, .26, "#9fd0dc", "vidro", .01); [cx(P, 0, s * .06, .4, .90, .04, .31, "#f2f0e8", "pintura", .01) for s in (-1, 1)]; [cx(P, x, 0, .4, .04, .14, .33, "#f2f0e8", "pintura", .01) for x in (-.43, 0, .43)]
@peca("cama", "cama", "Cama de casal", "interior", medida=(1.7, 2.1))
def _(P): cama(P, 1.66, 2.05, MV, ["#5f8fa8"], "#d0cdc2", retalho=None, travesseiros=2, pe=False); [P.add(bloco(.40, .30, .13, 21 + int(s), .06, .42).t(T(s * .28, .42, .46) @ Rz(s * .2)), c, "tecido") for s, c in ((-1, "#e0a94a"), (1, "#d8785a"))]; pano(P, -.84, .84, -.95, -.42, lambda X, Y: .535 + .02 * np.sin(X * 4 + Y * 3) - .16 * np.clip((np.abs(X) - .72) / .12, 0, 1) ** 1.5, None, lambda x, y: np.where((np.abs((y / .13) % 1 - .5) < .2)[:, None], hexa("#d6cfc2"), hexa("#d8785a")), 80, 50)
@peca("sofa", "sofa", "Sofá", "interior", medida=(2.2, 1))
def _(P): sofa(P, 2.2, 1.0, ["#8a9a9c", "#82929a"], [(-.68, .05, .4, "#e0a94a"), (.40, .06, .1, "#d8785a"), (.76, .02, -.3, "#d6cfc2")], 2); pano(P, .60, 1.12, -.52, .40, lambda X, Y: .56 + .10 * (Y < -.28) + .015 * np.sin(X * 22) * np.sin(Y * 9), None, lambda x, y: np.where(((np.abs((x / .12) % 1 - .5) < .14) | (np.abs((y / .12) % 1 - .5) < .14))[:, None], hexa("#a8483a"), hexa("#d8b98a")), 40, 60) if False else None
@peca("poltrona", "poltrona", "Poltrona", "interior", medida=(1, 1))
def _(P): sofa(P, .96, .96, ["#c98a4a", "#be8044"], [(.05, .06, .3, "#d6cfc2")], 1)
@peca("mesa", "mesa", "Mesa", "interior", medida=(2, 1.2))
def _(P):
    P.add(bloco(2.0, 1.2, .07, 3, .0, .12).t(T(0, 0, .43)), MV, "madeira"); [P.add(cil(.05, .43, 10), MV, "madeira", T(a * .86, b * .46, 0)) for a in (-1, 1) for b in (-1, 1)]; pano(P, -.95, .95, -.18, .18, lambda X, Y: .512 + .004 * np.sin(X * 20), None, lambda x, y: np.where((np.abs(np.abs(y) - .13) < .018)[:, None], hexa("#d8785a"), hexa("#d6cfc2")), 90, 24)
    for x, y in ((-.5, .38), (.5, .38), (-.5, -.38), (.5, -.38)): P.add(caixa(.44, .32, .012, .004), "#7fa3a0", "tecido", T(x, y, .50)); prato(P, x, y, .51, .125, "#f2efe6"); [cx(P, x + s * .175, y, .512, .018, .2, .012, "#c9c6ba", "metal", .004) for s in (-1, 1)]; P.add(revol([(.04, 0), (.045, .11), (.036, .11), (.034, .02), (.001, .02)], 14), "#a8d0d8", "vidro", T(x + .17, y + (.13 if y < 0 else -.13), .51))
    P.add(revol([(.10, 0), (.19, .10), (.17, .10), (.10, .04), (.001, .04)], 24), "#5f8fa8", "pintura", T(0, 0, .515)); [P.add(bola(.062, sub=2).t(T(*q)), c, "pintura", reflexo=.3) for q, c in (((-.06, .04, .62), "#d8574a"), ((.06, .05, .62), "#e0a92e"), ((.0, -.06, .62), "#8ab04a"), ((.0, .02, .70), "#d8742e"))]
@peca("cadeira", "cadeira", "Cadeira", "interior", medida=(.7, .7))
def _(P): cadeira(P, MV, almofada=["#7fa3a0"])
def boca(P, x, y, z, R): P.add(cil(R, .012, 24, .003), "#3a3c40", "ferro", T(x, y, z)); P.add(cil(R * .42, .03, 16, .006), "#26272a", "ferro", T(x, y, z + .01)); P.add(revol([(R * .55, .012), (R * .62, .022), (R * .55, .03)], 22, tampa=False), "#6a6c70", "metal", T(x, y, z)); [P.add(caixa(R * 1.9, .022, .02, .005), "#26272a", "ferro", T(x, y, z + .035) @ Rz(a)) for a in (.785, 2.356)]
@peca("fogao", "fogao", "Fogão", "interior", medida=(.8, .8))
def _(P): cx(P, 0, 0, 0, .78, .74, .50, LOU, "pintura", .025); cx(P, 0, .02, .49, .72, .62, .02, "#c4c6c6", "metal", .008); [boca(P, x, y, .505, r_) for x, y, r_ in ((-.18, .16, .13), (.18, .16, .105), (-.18, -.14, .105), (.18, -.14, .13))]; cx(P, 0, .35, .48, .78, .06, .16, LOU, "pintura", .015); [P.add(cil(.028, .05, 12), "#4a4c50", "metal", T(-.24 + i * .12, -.375, .42) @ Rx(math.pi / 2)) for i in range(5)]; P.add(tubo([(-.30, -.41, .34), (.30, -.41, .34)], .018, 7), MET, "metal"); P.add(revol([(.10, 0), (.115, .10), (.12, .11), (.105, .11), (.10, .04), (.001, .04)], 24), "#c9483a", "pintura", T(.18, -.14, .55)); P.add(cil(.10, .01, 20, .002), "#d8a04a", "liso", T(.18, -.14, .62)); P.add(tubo([(.25, -.21, .65), (.34, -.31, .66)], .02, 7), "#26272a", "liso")
@peca("pia", "pia", "Pia de cozinha", "interior", medida=(1.8, .8))
def _(P):
    cx(P, 0, 0, 0, 1.76, .72, .45, ["#d8d2c0"], "pintura", .02); P.add(caixa(1.8, .78, .06, .015), ["#8a8680", "#817d77"], "pedra", T(0, 0, .44)); [(P.add(bloco(.42, .46, .03, 3, .0, .2).t(T(x, -.02, .49)), "#c4c8c8", "metal"), P.add(bloco(.36, .40, .035, 3, .0, .2).t(T(x, -.02, .488)), "#84898b", "metal"), P.add(cil(.04, .01, 14, .002), "#3a3c40", "metal", T(x, -.02, .522))) for x in (-.12, .34)]; P.add(tubo(linha((.11, .29, .5), (.11, .27, .78), (.11, .10, .82), (.11, .02, .70), n=6), .026, 8), "#d8dada", "metal"); [P.add(cil(.03, .06, 10), "#d8dada", "metal", T(.11 + d, .30, .5)) for d in (-.10, .10)]; [P.add(tubo([(-.82 + i * .06, -.22, .53), (-.82 + i * .06, .22, .53)], .010, 5), "#c4c8c8", "metal") for i in range(8)]; [P.add(revol([(.10, 0), (.13, .015), (.10, .03), (.001, .03)], 22), ["#dddcd4"], "pintura", T(-.76 + i * .10, 0, .64) @ Ry(1.15)) for i in range(4)]; P.add(revol([(.035, 0), (.035, .13), (.012, .17)], 12), "#7fc34a", "vidro", T(.66, .28, .5)); P.add(caixa(.12, .08, .04, .012), "#e0c04a", "tecido", T(.68, .12, .5) @ Rz(.3))
@peca("geladeira", "geladeira", "Geladeira", "interior", medida=(.9, .9))
def _(P): cx(P, 0, .06, 0, .84, .72, 1.25, LOU, "pintura", .04); cx(P, 0, -.33, .05, .84, .10, 1.18, ["#d3d2ca"], "pintura", .03); P.add(tubo([(-.30, -.41, .5), (-.30, -.41, 1.1)], .025, 8), MET, "metal"); cx(P, 0, .10, 1.24, .70, .52, .015, ["#d8d7cf"], "pintura", .006); m = P.marca(); P.add(revol([(.13, 0), (.19, .12), (.17, .12), (.12, .03), (.001, .03)], 22), PINUS, "palha", T(-.16, .12, 1.255)); [P.add(bola(.06, sub=2).t(T(-.16 + dx, .12 + dy, 1.35)), c, "pintura") for dx, dy, c in ((-.05, .03, "#d8574a"), (.06, .03, "#8ab04a"), (0, -.06, "#e0a92e"))]; cx(P, .20, .14, 1.25, .26, .34, .12, ["#c9833a"], "liso", .015, .12); [cx(P, x, -.385, 1.18, .07, .03, .05, c, "pintura", .008) for x, c in ((.1, "#d8574a"), (.22, "#4a86b8"), (.31, "#e0b13c"))]
@peca("vaso", "vaso", "Vaso sanitário", "interior", medida=(.6, .8))
def _(P):
    cx(P, 0, .28, .25, .54, .20, .38, LOU, "pintura", .04); cx(P, 0, .28, .62, .57, .23, .05, ["#d3d2ca"], "pintura", .02); P.add(cil(.035, .02, 14), "#c4c8c8", "metal", T(0, .28, .67)); e = lambda a, b, y: np.stack([np.cos(np.arange(36) / 36 * TAU) * a, y + np.sin(np.arange(36) / 36 * TAU) * b], -1); P.add(extr(e(.20, .24, -.12), 0, .34, .04), LOU, "pintura"); P.add(extr(e(.235, .285, -.10), .32, .40, .035), ["#d3d2ca"], "pintura"); P.add(extr(e(.145, .19, -.12), .39, .408, .003), "#c9d6d8", "pintura"); P.add(extr(e(.105, .14, -.13), .40, .413, .003), "#7fb0bc", "agua"); cx(P, 0, .15, .38, .30, .06, .05, LOU, "pintura", .015)
@peca("banheira", "banheira", "Banheira", "interior", medida=(1, 2))
def _(P):
    q = lambda a, b, y=0, e=.55: np.array([(math.copysign(abs(math.cos(t)) ** e, math.cos(t)) * a, y + math.copysign(abs(math.sin(t)) ** e, math.sin(t)) * b) for t in np.arange(56) / 56 * TAU]); P.add(extr(q(.49, .99, 0, .3), 0, .42, .05), ["#d3d2ca"], "pintura"); P.add(extr(q(.37, .83, -.02), .40, .423, .002), "#b9cdd0", "pintura"); P.add(extr(q(.345, .80, -.02), .41, .427, .002), ["#8fd0dc"], "agua"); r = P.r
    for i in range(46): a = r.random() * TAU; k = math.sqrt(r.random()); x, y = math.cos(a) * k * .29, -.40 + math.sin(a) * k * .34; s = r.uniform(.03, .075); P.add(bola(s, s, s * .7, sub=2).t(T(x, y, .43)), "#f8f8f4", "liso", reflexo=.4)
    P.add(tubo(linha((0, .90, .42), (0, .88, .60), (0, .74, .60), (0, .70, .52), n=5), .03, 8), MET, "metal"); [P.add(cil(.035, .06, 12), MET, "metal", T(s * .12, .90, .42)) for s in (-1, 1)]; P.add(bola(.07, .085, .06).t(T(.12, .30, .46)), "#f0c030", "pintura"); P.add(bola(.045).t(T(.12, .235, .53)), "#f0c030", "pintura"); P.add(bola(.02, .03, .012, sub=1).t(T(.12, .185, .53)), "#e0742e", "pintura"); pano(P, .34, .52, -.2, .22, lambda X, Y: .435 + .008 * np.sin(Y * 30) - .1 * np.clip((X - .46) / .05, 0, 1), ["#d8785a"], None, 14, 20)
@peca("lavatorio", "lavatorio", "Lavatório", "interior", medida=(.8, .6))
def _(P): cx(P, 0, .02, 0, .76, .52, .42, MV, "madeira", .02); P.add(bloco(.80, .58, .07, 3, .0, .16).t(T(0, 0, .42)), ["#d3d2ca"], "pintura"); e = lambda a, b: np.stack([np.cos(np.arange(36) / 36 * TAU) * a, -.04 + np.sin(np.arange(36) / 36 * TAU) * b], -1); P.add(extr(e(.25, .17), .48, .515, .02), ["#d3d2ca"], "pintura"); P.add(extr(e(.21, .135), .50, .52, .002), "#b4c6ca", "pintura"); P.add(cil(.026, .012, 12, .002), "#6a6e70", "metal", T(0, -.04, .515)); P.add(tubo(linha((0, .21, .48), (0, .19, .66), (0, .06, .62), n=5), .026, 8), MET, "metal"); P.add(revol([(.035, 0), (.035, .10), (.012, .14)], 12), "#d8785a", "pintura", T(.31, .16, .49)); P.add(revol([(.04, 0), (.04, .09), (.03, .09), (.001, .02)], 12), "#7fa3a0", "pintura", T(-.31, .16, .49)); [P.add(tubo([(-.31, .16, .52), (-.31 + d, .20, .68)], .010, 5), c, "pintura") for d, c in ((-.03, "#d8574a"), (.04, "#4a86b8"))]
@peca("escrivaninha", "escrivaninha", "Escrivaninha", "interior", medida=(1.6, .8))
def _(P):
    P.add(caixa(1.6, .78, .06, .015), MV, "madeira", T(0, 0, .43)); [cx(P, s * .72, 0, 0, .10, .70, .43, BR, "pintura") for s in (-1, 1)]; m = P.marca(); cx(P, 0, 0, 0, .74, .40, .035, "#26282c", "liso", .012); cx(P, 0, .0, .03, .69, .35, .012, "#4f9ac8", "luz", .003, brilho=.7); [cx(P, -.18 + i * .02, .10 - i * .055, .04, .26 - .03 * (i % 3), .022, .006, "#d8eef8", "luz", .001, brilho=.8) for i in range(4)]; cx(P, .17, .02, .04, .22, .20, .006, "#e0a94a", "luz", .001, brilho=.6); P.move(T(0, .20, .66) @ Rx(.62), m); cx(P, 0, .28, .49, .24, .16, .02, "#3a3c40", "metal"); cx(P, 0, -.18, .49, .54, .17, .025, "#e8e6de", "liso", .01); P.inst(caixa(.036, .034, .015, .005), [T(-.23 + i * .046, -.235 + j * .045, .513) for i in range(11) for j in range(3)], ["#b9b7ae", "#cfcdc4"], "liso"); P.add(bola(.04, .06, .025).t(T(.37, -.18, .505)), "#e8e6de", "liso"); caneca(P, .60, -.02, .49, .055, ["#c9483a"], "#4a2c1c"); cx(P, -.56, -.12, .49, .24, .32, .02, ["#f2efe4"], "liso", .003, .12); cx(P, -.54, .22, .49, .28, .20, .10, ["#4a86b8"], "tecido", .01, -.1); cx(P, -.53, .22, .59, .24, .18, .06, ["#c98a3a"], "tecido", .01, .1); P.add(tubo([(-.60, -.05, .52), (-.50, -.22, .52)], .012, 6), "#d8574a", "liso")
@peca("estante", "estante", "Estante", "interior", medida=(2, .5))
def _(P): estante(P, 2, .5, MV, 0, caveira=False, lombos=["#c9584a", "#4a86b8", "#e0b13c", "#7fae6a", "#d6cfc2", "#8a5f9a", "#3f6f7a"]); m = P.marca(); vaso_planta(P, .20, ["#6a9a4a", "#5a8a40"], ["#cdc9bd"], "pintura", None, 9, .4); P.move(T(-.05, .10, 1.30), m)
@peca("tv", "tv", "Televisão", "interior", medida=(1.6, .4))
def _(P): cx(P, 0, .02, 0, 1.58, .34, .28, MV, "madeira", .015); m = P.marca(); cx(P, 0, 0, 0, 1.24, .26, .04, "#1f2125", "liso", .012); P.add(grade(-.59, .59, -.105, .105, 70, 14, lambda X, Y: X * 0 + .044), "#6fb8e0", "luz", brilho=.75, tinta=lambda v: np.where((v[:, 1] < -.02 + .035 * np.sin(v[:, 0] * 9) + .02 * np.sin(v[:, 0] * 23))[:, None], [.75, .85, .35], [1, 1, 1]) * (1 + .12 * ruido(np.c_[v[:, :2] * 6, v[:, :1] * 0], 3)[:, None])); P.move(T(0, .02, .50) @ Rx(.45), m); cx(P, 0, .06, .28, .34, .14, .2, "#2a2c30", "liso"); [cx(P, s * .69, .02, .28, .14, .20, .22, "#2f3135", "liso", .02) for s in (-1, 1)]; [P.add(cil(.045, .01, 14, .003), "#5a5c60", "metal", T(s * .69, .0, .50)) for s in (-1, 1)]; cx(P, .40, -.12, .28, .20, .06, .025, "#3a3c40", "liso", .01, .2)
@peca("planta", "planta", "Planta", "interior", medida=(.8, .8))
def _(P): vaso_planta(P, .40, ["#5f9a48", "#6dab52", "#52883e"], ["#e4ddcc"], "pintura", None, 17)
@peca("tapete", "tapete", "Tapete", "interior", medida=(2.2, 3), chato=True)
def _(P): tapete(P, 2.2, 3, ["#e4d9c0", "#d8785a", "#5f8fa8", "#d6cfc2", "#e0a94a"], 2, gasto=.15)
@peca("escada", "escada", "Escada", "interior", medida=(1.2, 2.6))
def _(P):
    n = 10; d = 2.6 / n; w = 1.02
    for i in range(n): y = -1.3 + (i + .5) * d; z = 1.7 * (i + 1) / n; P.add(caixa(w, d * 1.10, .06, .015), P.cores(MV, 1, .06)[0], "madeira", T(0, y - .015, z - .06), tinta=lambda v: np.interp((v[:, 1] - y) / d, [-.6, -.45, -.3, .1, .42, .55], [1.22, 1.16, 1.0, .94, .55, .45])); P.add(cubo(-w / 2, w / 2, y + d * .3, y + d * .5, 0, z - .06), BR, "pintura")
    for s in (-1, 1): viga(P, (s * .54, -1.28, .72), (s * .54, 1.28, 2.32), .08, .07, BR, "pintura", 0); [P.add(caixa(.05, .05, .5, .01), BR, "pintura", T(s * .54, -1.2 + i * .3, .1 + i * .19)) for i in range(9)]

import lugares; lugares.registra("moderno"); import interior; interior.registra("moderno"); import navio; navio.registra("moderno")
if __name__ == "__main__": roda("moderno")
