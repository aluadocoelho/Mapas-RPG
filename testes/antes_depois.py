"""Prévia lado a lado: a mesma peça com dois pacotes de modelos.  python testes/antes_depois.py <cenario> <saida.jpg> <antes.js> <depois.js> ids... [--lado 330] [--vistas 47] [--giros 32,212]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folha3d import fotos, fonte, a, VIS, LADO
from PIL import Image, ImageDraw
cen, saida, A, B, ids = a[0], a[1], a[2], a[3], a[4:]
x, y = (fotos(ids, m, cen) for m in (A, B)); n = len(VIS); W, H = LADO * n, LADO + 26; F = Image.new('RGB', (W * 2 + 14, H * len(x)), '#211b16'); d = ImageDraw.Draw(F); f = fonte(16)
for k, i in enumerate([i for i in ids if i in x] + [i for i in x if i not in ids]):
    for c, (r, t) in enumerate(((x, 'antes'), (y, 'depois'))):
        d.text((c * (W + 14) + 6, k * H + 2), i + ', ' + t, fill='#e8d9b8', font=f)
        for j, q in enumerate(r[i]): F.paste(q, (c * (W + 14) + j * LADO, k * H + 24))
F.thumbnail((1400, 4000), Image.LANCZOS); F.save(saida, quality=88); print(saida, F.size)
