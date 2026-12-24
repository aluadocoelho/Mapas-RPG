# Cidade alta de pedra clara, latão e vidro, o asfalto do areal e as quadras baixas do entorno (T-062).
# A cidade alta é o contrário do lado de lá: fachada clara, janela em arco, cúpula acesa, telhado de cobre verde.
from megalopole import *
PEDRA, ARCO, ASFALTO = 19, 20, 21
LAT = 4            # COBRE tom 4: latão polido. tom 3: cobre verde

def cornija(o, p, z, h=.32, sai=.32): o.faixa(p, z, h, sai, PEDRA, 1); o.faixa(p, z + h, .1, sai * .55, COBRE, LAT)
def balaustre(o, p, z): o.mureta(p, z, .42, .2, PEDRA, 1)
def pilastras(o, p, z0, z1, cada=3.4): o.nervuras(p, z0, z1, cada, .24, .42, PEDRA, 1)
def cupula(o, x, y, z, r, h, n=20, tom=2, lanterna=True, gomos=8):
    """Cúpula de vidro com gomos de latão e lanterna em cima."""
    K = 7; pf = [(r * math.cos(k / K * math.pi / 2), z + h * math.sin(k / K * math.pi / 2)) for k in range(K)] + [(r * .12, z + h)]
    o.torno([(r + .3, z - .5), (r + .3, z), (r, z)], n, x, y, PEDRA, 1); o.torno(pf, n, x, y, ESTUFA, tom, 235); o.torno([(r + .36, z - .12), (r + .36, z + .1), (r - .02, z + .1)], n, x, y, COBRE, LAT)
    for g in range(gomos):
        a = g / gomos * TAU; q = [(x + (rr + .05) * math.cos(a), y + (rr + .05) * math.sin(a), zz + .02) for rr, zz in pf]
        for i in range(0, len(q) - 1): o.viga(q[i], q[i + 1], .16, COBRE, LAT)
    if lanterna: k = r * .17; o.torno([(k, z + h - .1), (k, z + h + k * 2), (k * 1.35, z + h + k * 2), (0, z + h + k * 4)], 10, x, y, mats=[(ESTUFA, 2, 255), (COBRE, LAT, 0), (COBRE, 3, 0)]); o.viga((x, y, z + h + k * 3.8), (x, y, z + h + k * 7), .1, COBRE, LAT)
def torreao(o, x, y, z, r, h, tom=3): o.torno([(r, z), (r, z + h), (r * 1.18, z + h), (r * .7, z + h + r * 1.1), (.1, z + h + r * 2.6), (0, z + h + r * 2.6)], 10, x, y, mats=[(ARCO, 0, 170), (COBRE, LAT, 0), (COBRE, tom, 0), (COBRE, tom, 0), (COBRE, tom, 0)])
def arcada(o, p, h=2.9, cor=QUENTE): o.prisma(folga(p, .5), 0, h, ARCO, None, 1, 240, passo=3); o.nervuras(folga(p, .3), 0, h, 1.9, .3, .4, PEDRA, 0); o.prisma(p, h, h + .5, PEDRA, PEDRA, 0, fundo=PEDRA); o.faixa(p, h + .5, .1, .12, COBRE, LAT); o.anel(p, h + .1, cor, .08, .05)

@obra("alta_estacao", "Estação da Cúpula", "alta", sem=701)
def _(o):
    """A estação de trem da cidade alta: arcada de pedra e uma cúpula de vidro acesa."""
    p = ret(15, 12, 1); arcada(o, p, 3.4); q = folga(p, .7); o.prisma(q, 3.9, 7.4, ARCO, PEDRA, 0, 190); pilastras(o, q, 3.9, 7.4); cornija(o, q, 7.4); balaustre(o, folga(q, -.1), 7.8)
    t = reg(16, 5, TAU / 32); o.prisma(t, 7.8, 9.6, ARCO, PEDRA, 0, 230); o.nervuras(t, 7.8, 9.6, 1.9, .2, .3, PEDRA, 1); o.faixa(t, 9.4, .3, .25, PEDRA, 1); cupula(o, 0, 0, 9.9, 4.7, 4.3, 24, gomos=12)
    for x in (-6, 6):
        for y in (-4.6, 4.6): torreao(o, x, y, 7.8, .95, 2.1)
    o.prisma(ret(4.6, 1.2, 0, 0, -6), 0, 4.6, PEDRA, PEDRA, 1)
    o.torno([(1.3, 4.6), (1.3, 5.9), (0, 5.9)], 14, 0, -6, mats=[(PEDRA, 1, 0), (COBRE, LAT, 0)]); o.pe(0, 7.8, 7.5, 6); o.pe(7.8, 14, 4.7, 4.7)
@obra("alta_relogio", "Torre do Relógio", "alta", sem=703)
def _(o):
    """Marca a hora do turno. Vê-se do outro lado da ponte."""
    p = ret(8, 8, .8); arcada(o, p, 3); q = ret(6.2, 6.2, .7); o.prisma(q, 3.5, 20, ARCO, PEDRA, 0, 120); pilastras(o, q, 3.5, 20, 2.4); cornija(o, q, 9.6); cornija(o, q, 15); cornija(o, q, 20, .5, .6); r = ret(6.6, 6.6, .7); o.prisma(r, 20.6, 25.4, PEDRA, PEDRA, 0); cornija(o, r, 25.4, .4, .5)
    for k in range(4):
        a = k / 4 * TAU; c, s = math.cos(a), math.sin(a)
        def M(P, c=c, s=s): x, y, z = P; X, Y, Z = x, -3.36 - z, 23 + y; return (c * X - s * Y, s * X + c * Y, Z)
        o.M = M; o.torno([(2, 0), (2, .22), (1.72, .22), (1.72, .12), (0, .12)], 28, mats=[(COBRE, LAT, 0), (COBRE, LAT, 0), (COBRE, LAT, 0), (NEON, QUENTE, 95)]); o.viga((0, 0, .2), (0, 1.35, .2), .15, METAL, 1); o.viga((0, 0, .2), (.95, -.35, .2), .18, METAL, 1)
        for h in range(12): b = h / 12 * TAU; o.viga((1.38 * math.cos(b), 1.38 * math.sin(b), .18), (1.6 * math.cos(b), 1.6 * math.sin(b), .18), .09, METAL, 1)
        o.M = None
    t = ret(5.8, 5.8, .6); o.prisma(t, 25.9, 28.6, ARCO, PEDRA, 0, 255); o.nervuras(t, 25.9, 28.6, 1.8, .25, .4, PEDRA, 1); cornija(o, t, 28.6, .3, .4); o.prisma(folga(t, -.2), 29, 34, COBRE, COBRE, 3, p2=ret(.5, .5, .1)); o.viga((0, 0, 33.8), (0, 0, 37), .16, COBRE, LAT); o.torno([(0, 35), (.35, 35.3), (0, 35.7)], 8, mat=COBRE, tom=LAT)
    for x in (-2.9, 2.9):
        for y in (-2.9, 2.9): o.prisma(reg(6, .4, 0, x, y), 25.9, 27.6, PEDRA, None, 1); o.prisma(reg(6, .5, 0, x, y), 27.6, 29.4, COBRE, COBRE, LAT, p2=reg(6, .04, 0, x, y))
    o.pe(0, 3.5, 4, 4); o.pe(3.5, 29, 3.3, 3.3)
@obra("alta_galeria", "Galeria de Vidro", "alta", sem=705)
def _(o):
    """Loja cara dos dois lados e um corredor de vidro no meio."""
    for y in (-4, 4): p = ret(16, 4.2, .4, 0, y); arcada(o, p, 2.9); q = folga(p, .3); o.prisma(q, 3.4, 7.6, ARCO, PEDRA, 0, 200); pilastras(o, q, 3.4, 7.6, 3.2); cornija(o, q, 7.6); balaustre(o, q, 8)
    n = 9; R = 2.5; pt = [(R * math.cos(math.pi * k / n), 5.6 + R * 1.25 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for (a, za), (b, zb) in zip(pt, pt[1:]): o.quadra((-7.9, -a, za), (7.9, -a, za), (7.9, -b, zb), (-7.9, -b, zb), ESTUFA, 2, 240, passo=8)
    for i in range(8):
        x = -7.9 + i * 15.8 / 7
        for (a, za), (b, zb) in zip(pt, pt[1:]): o.viga((x, -a, za + .04), (x, -b, zb + .04), .18, COBRE, LAT)
    for x in (-7.9, 7.9): s = 1 if x > 0 else -1; f = [(x, a, z) for a, z in pt]; o.face(f if s > 0 else f[::-1], [(a, z) for a, z in (pt if s > 0 else pt[::-1])], ESTUFA, 2, 255); o.caixa(x, 0, .3, 4, 0, 5.7, ARCO, tom=1, ext=255)
    for x in (-6.4, 6.4):
        for y in (-4, 4): cupula(o, x, y, 8.4, 1.25, 1.2, 12, gomos=6)
    o.pe(0, 8, 8, 6)
@obra("alta_terracos", "Casa dos Terraços", "alta", sem=707)
def _(o):
    """Cada andar que recua vira jardim. Quem mora no último não desce."""
    z = 0; p = ret(12, 10, 1.4); arcada(o, p, 3); z = 3.5
    for k, h in enumerate((5.1, 5.1, 4.25, 3.4)):
        q = folga(ret(12, 10, 1.4), .5 + k * .95); o.prisma(q, z, z + h, ARCO, PEDRA, 0, 170 + k * 15); pilastras(o, q, z, z + h, 2.8); cornija(o, q, z + h); z += h + .4
        w = folga(q, .15); o.prisma(w, z, z + .34, VERDE, VERDE, 0, tt=0); balaustre(o, folga(q, -.05), z)
    cupula(o, 0, 0, z + .7, 2.1, 2.3, 16, gomos=8); o.pe(0, 8.6, 5.5, 4.5); o.pe(8.6, 18, 4.4, 3.4); o.pe(18, z, 3.2, 2.2)
@obra("alta_palacete", "Palacete do Cobre", "alta", sem=709)
def _(o):
    """Telhado de mansarda e torreão de esquina."""
    p = ret(9.5, 8.5); arcada(o, p, 2.9); q = folga(p, .3); o.prisma(q, 3.4, 9.35, ARCO, PEDRA, 0, 165); pilastras(o, q, 3.4, 9.35, 3); cornija(o, q, 6.3, .2, .2); cornija(o, q, 9.35, .35, .45); t = folga(q, .1); o.prisma(t, 9.8, 12.6, COBRE, LAJE, 3, p2=folga(t, 1.3)); o.mureta(folga(t, 1.3), 12.6, .3, .16, COBRE, LAT)
    for i in range(3):
        for s in (-1, 1): x = -2.7 + i * 2.7; o.caixa(x, s * 3.35, 1.1, 1.2, 9.9, 11.6, ARCO, COBRE, tom=1, ext=235, tt=3)
    for s in (-1, 1): o.caixa(s * 3.9, 0, 1.2, 1.1, 9.9, 11.6, ARCO, COBRE, tom=1, ext=235, tt=3); o.caixa(s * 2.4, 1.2, .8, .8, 11.5, 14.2, PEDRA, tom=1)
    o.torno([(1.5, 3.4), (1.5, 11), (1.75, 11), (1.75, 11.3)], 14, -4.2, -3.7, mats=[(ARCO, 0, 215), (COBRE, LAT, 0), (COBRE, LAT, 0)]); cupula(o, -4.2, -3.7, 11.5, 1.45, 2, 14, tom=2, gomos=7); o.pe(0, 9.8, 4.8, 4.3)
@obra("alta_coluna", "Torre da Companhia", "alta", sem=711)
def _(o):
    """Pedra embaixo, vidro claro em cima, latão em todas as quinas. O lado bonito do contrato."""
    p = ret(11, 11, 2); arcada(o, p, 3.4); q = ret(9.6, 9.6, 1.9); o.prisma(q, 3.9, 12, ARCO, PEDRA, 0, 190); pilastras(o, q, 3.9, 12, 2.6); cornija(o, q, 12, .5, .5); r = ret(8.4, 8.4, 1.8); o.prisma(r, 12.6, 28, VIDRO, PEDRA, 8, 200); o.nervuras(r, 12.6, 28.4, 1.6, .26, .2, COBRE, LAT); cornija(o, r, 20, .3, .4); cornija(o, r, 28, .6, .6)
    t = ret(6.4, 6.4, 1.6); o.prisma(t, 28.7, 32, ARCO, PEDRA, 0, 235); pilastras(o, t, 28.7, 32, 2.2); cornija(o, t, 32); cupula(o, 0, 0, 32.9, 2.5, 3.6, 16, gomos=8); o.pe(0, 12, 5, 5); o.pe(12, 28.6, 4.3, 4.3)
@obra("alta_quiosque", "Coreto de Vidro", "alta", sem=713, raso=1)
def _(o):
    o.torno([(1.7, 0), (1.7, .3), (0, .3)], 10, mat=PEDRA, tom=1)
    for k in range(6): a = k / 6 * TAU; o.viga((1.35 * math.cos(a), 1.35 * math.sin(a), .3), (1.35 * math.cos(a), 1.35 * math.sin(a), 2), .14, COBRE, LAT)
    cupula(o, 0, 0, 2.1, 1.35, 1.1, 12, gomos=6, lanterna=False)

# ---------- asfalto velho do areal: só a pista; a areia por cima é pintada na hora, com a cor do chão
@obra("areal_pista", "Asfalto velho", "deserto", sem=721, raso=1)
def _(o):
    for i in range(3): x0, x1 = -3.1 + i * 6.2 / 3, -3.1 + (i + 1) * 6.2 / 3; o.face([(x0, -2.4, .15), (x1, -2.4, .15), (x1, 2.4, .15), (x0, 2.4, .15)], [(x0 + 16, 0), (x1 + 16, 0), (x1 + 16, 4.8), (x0 + 16, 4.8)], ASFALTO)

# ---------- quadras baixas: a cidade que continua fora da mesa. Poucas faces, silhueta quebrada
def quadra_baixa(o, W, D, alt, mats, telhas, dens=.92, passo=(4.4, 3.8), luz=None):
    nx, ny = max(1, round(W / passo[0])), max(1, round(D / passo[1])); w, d = W / nx, D / ny
    for i in range(nx):
        for j in range(ny):
            if o.r.random() > dens: continue
            x, y = -W / 2 + (i + .5) * w, -D / 2 + (j + .5) * d; a, b = w * o.r.uniform(.8, .98), d * o.r.uniform(.8, .98); h = o.r.uniform(*alt) * (1 + .5 * (o.r.random() < .12)); m, t, e = o.r.choice(mats); q = ret(a, b, 0, x, y); c = o.r.random(); tm, tt = o.r.choice(telhas)
            if c < .30 and tm in (CHAPA, COBRE):      # duas águas
                o.prisma(q, 0, h, m, None, t, e, passo=99); X, Y = a / 2 + .15, b / 2 + .15; k = h + b * .32
                o.quadra((x - X, y - Y, h), (x + X, y - Y, h), (x + X, y, k), (x - X, y, k), tm, tt, passo=99); o.quadra((x + X, y + Y, h), (x - X, y + Y, h), (x - X, y, k), (x + X, y, k), tm, tt, passo=99)
                for s in (-1, 1): f = [(x + s * a / 2, y - s * b / 2, h), (x + s * a / 2, y + s * b / 2, h), (x + s * a / 2, y, k)]; o.face(f, [(0, 0), (b, 0), (b / 2, 1)], m, t, 0)
            else:
                o.prisma(q, 0, h, m, tm, t, e, tt=tt, passo=99)
                if luz and c > .45: o.faixa(q, h - .32, .14, .05, NEON, o.r.choice(luz), 150)
                if c > .5: o.caixa(x + a * o.r.uniform(-.2, .2), y + b * o.r.uniform(-.2, .2), a * .4, b * .4, h, h + o.r.uniform(.5, 1.5), m, tm, tom=t, ext=e, tt=tt)
                if c > .8: o.caixadagua(x - a * .28, y + b * .25, h, .45, .8)
for _k, _s in (("a", 801), ("b", 803), ("c", 805)):
    obra("fundo_nucleo_" + _k, "Quadra baixa", "ar", sem=_s)(lambda o: quadra_baixa(o, 21, 17, (3.4, 8.5), [(VIDRO, 2, 190), (JANELA, 1, 170), (JANELA, 0, 150), (METAL, 2, 0), (VIDRO, 1, 180)], [(LAJE, 0), (LAJE, 0), (METAL, 1)], .95, (5.4, 5.6), (CIANO, MAGENTA, VIOLETA, AMBAR)))
    obra("fundo_alta_" + _k, "Quadra baixa", "ar", sem=_s + 20)(lambda o: quadra_baixa(o, 21, 17, (3.4, 6.8), [(ARCO, 0, 150), (ARCO, 0, 110), (ARCO, 0, 180), (PEDRA, 0, 0)], [(PEDRA, 0), (COBRE, 3), (COBRE, 3), (LAJE, 0)], .92, (5.2, 5.6)))
    obra("fundo_ponte_" + _k, "Quadra baixa", "ar", sem=_s + 40)(lambda o: quadra_baixa(o, 11.4, 8.8, (2.2, 5.6), [(TIJOLO, 0, 0), (JANELA, 2, 130), (TIJOLO, 1, 0), (JANELA, 2, 90), (CHAPA, 1, 0)], [(CHAPA, 0), (CHAPA, 1), (CHAPA, 2), (LAJE, 0)], .95, (3.6, 2.9)))
    obra("fundo_periferia_" + _k, "Quadra baixa", "ar", sem=_s + 60)(lambda o: quadra_baixa(o, 11.4, 8.8, (1.7, 3.2), [(JANELA, 2, 100), (TIJOLO, 0, 0), (JANELA, 3, 80), (TIJOLO, 3, 0)], [(CHAPA, 2), (CHAPA, 0), (LAJE, 0), (CONC, 2)], .92, (2.9, 2.9)))

# ---------- a ponte: um pórtico em cada margem, e cada um é da sua cidade
@obra("ponte_alta", "Pórtico de cá", "ponte", sem=741)
def _(o):
    """Pedra, latão e luz quente: a cidade alta recebe quem paga."""
    for s in (-1, 1):
        p = mov(ret(3.8, 4.6, .5), s * 6.7, 0); o.prisma(mov(ret(4.8, 5.6, .6), s * 6.7, 0), 0, 1.6, PEDRA, PEDRA, 0); o.prisma(p, 1.6, 17, ARCO, PEDRA, 0, 150); o.nervuras(p, 1.6, 17, 2.2, .22, .4, PEDRA, 1); cornija(o, p, 8.6); cornija(o, p, 17, .45, .5); q = mov(ret(2.9, 3.6, .5), s * 6.7, 0); o.prisma(q, 17.6, 21, ARCO, PEDRA, 0, 240); o.nervuras(q, 17.6, 21, 1.6, .2, .3, PEDRA, 1); cornija(o, q, 21, .3, .35); cupula(o, s * 6.7, 0, 21.9, 1.45, 2, 14, gomos=7)
        for y in (-1, 1): o.torno([(.3, 2), (.45, 2.9), (0, 3.2)], 8, s * 4.55, y * 1.8, mat=NEON, tom=QUENTE, ext=230)
    n = 12; R = 4.8; z0 = 8.4; ar = [(R * math.cos(math.pi * k / n), z0 + R * .92 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for (a, za), (b, zb) in zip(ar, ar[1:]):
        o.face([(a, -1.5, za), (a, -1.5, 14.6), (b, -1.5, 14.6), (b, -1.5, zb)], [(a, za), (a, 14.6), (b, 14.6), (b, zb)], PEDRA, 0); o.face([(b, 1.5, zb), (b, 1.5, 14.6), (a, 1.5, 14.6), (a, 1.5, za)], [(b, zb), (b, 14.6), (a, 14.6), (a, za)], PEDRA, 0); o.quadra((a, 1.5, za), (a, -1.5, za), (b, -1.5, zb), (b, 1.5, zb), PEDRA, 1)
        for y in (-1.58, 1.58): o.viga((a, y, za + .16), (b, y, zb + .16), .3, COBRE, LAT)
    v = ret(9.8, 3.4); cornija(o, v, 14.5, .4, .3); o.prisma(v, 14.9, 15.7, PEDRA, PEDRA, 1); balaustre(o, v, 15.7)
    o.pe(0, 21, 9, 2.6)
@obra("ponte_baixa", "Pórtico de lá", "ponte", sem=743)
def _(o):
    """Ferro rebitado, cano e lâmpada verde. É aqui que cobram a volta."""
    for s in (-1, 1):
        x = s * 6.7; o.prisma(mov(ret(5, 5.8, .4), x, 0), 0, 3.4, TIJOLO, LAJE, 1); o.faixa(mov(ret(5, 5.8, .4), x, 0), 3.2, .3, .15, METAL, 1); c = [(x + a * 1.5, b * 1.9) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; t = [(x - s * .3 + a * 1., b * 1.3) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Z = [3.4, 7, 10.6, 14.2, 17.8, 21]
        P = lambda i, z: tuple(c[i][k] + (t[i][k] - c[i][k]) * (z - 3.4) / 17.6 for k in (0, 1)) + (z,)
        for i in range(4):
            o.viga(P(i, 3.4), P(i, 21.4), .46, CHAPA, 0); j = (i + 1) % 4
            for a, b in zip(Z, Z[1:]): o.viga(P(i, a), P(j, b), .2, METAL, 1); o.viga(P(j, a), P(i, b), .2, METAL, 1); o.viga(P(i, b), P(j, b), .3, CHAPA, 0)
        o.tubo([(x + s * 1.9, -1.2, 0), (x + s * 1.9, -1.2, 9), (x + s * 1.2, -1.2, 10), (x + s * 1.2, -1.2, 19)], .34, COBRE, 0); o.tubo([(x + s * 1.9, .6, 0), (x + s * 1.9, .6, 14.5), (x, .6, 15.4)], .24, COBRE, 3); o.prisma(mov(ret(3.4, 3.6), x - s * .3, 0), 21.2, 21.6, METAL, METAL, 1, fundo=METAL); o.caixa(x - s * .3, 0, 2.3, 2.4, 21.6, 23.6, JANELA, tom=2, ext=230); o.prisma(mov(ret(2.9, 3), x - s * .3, 0), 23.6, 24.9, CHAPA, CHAPA, 0, p2=mov(ret(.3, .3), x - s * .3, 0)); o.torno([(.22, 24.8), (.22, 27.6), (.34, 27.6), (0, 27.6)], 7, x - s * .3, .7, mat=CHAPA, tom=0); o.fumo(x - s * .3, .7, 27.8, .7, 2)
        for z in (7, 14.2): o.torno([(.26, z), (.36, z + .5), (0, z + .7)], 7, x - s * 1.7, -2.1, mat=NEON, tom=ACIDO, ext=230)
    for z, h in ((9.6, 1.2), (17.4, 1)):
        for y in (-1.1, 1.1):
            o.caixa(0, y, 11, .3, z, z + .28, CHAPA, tom=0, fundo=True); o.caixa(0, y, 11, .3, z + h, z + h + .28, CHAPA, tom=0, fundo=True)
            for k in range(7): x = -5 + k * 10 / 7; o.viga((x, y, z + .2), (x + 10 / 14, y, z + h), .16, METAL, 1); o.viga((x + 10 / 14, y, z + h), (x + 10 / 7, y, z + .2), .16, METAL, 1)
        o.caixa(0, 0, 11, 2.1, z + .1, z + .22, GRADE, METAL, fundo=True)
    o.placa(0, 1.3, 11.4, 0, 1, 8.4, 3.6, 36, fora=.4, cor=5); o.placa(0, -1.3, 11.4, 0, -1, 8.4, 3.6, 35, fora=.4, cor=2); o.tubo([(-5.4, 0, 12.2), (5.4, 0, 12.2)], .4, COBRE, 0); o.pe(0, 21, 9, 2.8)
@obra("ponte_corrente", "Correntes da ponte", "ar", sem=745, trecho=26)
def _(o):
    """Ao longo de x, de -13 (lado de cá) a 13; o motor estica até a distância entre os pórticos."""
    n = 16
    for y in (-5.2, 5.2):
        q = [(-13 + 26 * k / n, y, 4.6 + 13.2 * (2 * k / n - 1) ** 2) for k in range(n + 1)]
        for k in range(n): o.viga(q[k], q[k + 1], .34, COBRE if k < n // 2 else CHAPA, LAT if k < n // 2 else 0)
        for k in range(1, n): o.viga((q[k][0], y, .4), q[k], .11, METAL, 1); o.torno([(.13, q[k][2] - .45), (.18, q[k][2] - .25), (0, q[k][2] - .12)], 6, q[k][0], y, mat=NEON, tom=QUENTE if k < n // 2 + 1 else ACIDO, ext=225)
@obra("ponte_pedra", "Guarda da ponte", "ponte", sem=747, trecho=8, raso=1)
def _(o):
    o.prisma(ret(8, 1), -1.6, .25, PEDRA, PEDRA, 0, fundo=PEDRA); o.caixa(0, 0, 8, .5, 1.25, 1.5, PEDRA, tom=1, fundo=True)
    for k in range(12): o.caixa(-3.7 + k * 7.4 / 11, 0, .26, .26, .25, 1.25, PEDRA, tom=1)
    for x in (-2, 2): o.caixa(x, 0, .8, .8, .25, 1.8, PEDRA, tom=0); o.viga((x, 0, 1.8), (x, 0, 3.5), .14, COBRE, LAT); o.torno([(.2, 3.5), (.32, 4), (0, 4.3)], 8, x, 0, mat=NEON, tom=QUENTE, ext=235)
@obra("alta_passa", "Passagem de vidro", "ar", sem=749, trecho=8)
def _(o):
    n = 6; o.prisma(ret(8, 2), -.35, .1, PEDRA, None, 1, fundo=PEDRA); pt = [(.95 * math.cos(math.pi * k / n), .55 + 1.05 * math.sin(math.pi * k / n)) for k in range(n + 1)]
    for s in (-1, 1): o.quadra((-4 * s, .95 * -s, .1), (4 * s, .95 * -s, .1), (4 * s, .95 * -s, .55), (-4 * s, .95 * -s, .55), PEDRA, 0, passo=9)
    for (a, za), (b, zb) in zip(pt, pt[1:]):
        o.quadra((-4, -a, za), (4, -a, za), (4, -b, zb), (-4, -b, zb), ESTUFA, 2, 215, passo=9)
        for x in (-3.9, -1.3, 1.3, 3.9): o.viga((x, -a, za + .03), (x, -b, zb + .03), .14, COBRE, LAT)
    for y in (-1.02, 1.02): o.viga((-4, y, .12), (4, y, .12), .12, COBRE, LAT)
