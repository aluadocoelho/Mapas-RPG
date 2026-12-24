# A ponte do Cyberpunk: a de concreto do Moderno (pecas/moderno.js e modelos/moderno.js), escurecida e fria, num pacotinho só dela.
#   python oficina/ponte_cyber.py      grava pecas/cyberpunk_cidade.js e modelos/cyberpunk_cidade.js
# Sem ela, o rio que corta uma cidade do Cyberpunk fica sem travessia. Vem com os mundos da marca doc.planeta.cidades, como os prédios do Moderno.
import json, base64, gzip, io, pathlib
import numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; TOM = np.array([.50, .57, .68])
def le(p): s = (R / p).read_text(encoding='utf-8'); return json.loads(s[s.index('{', s.index('(')):s.rindex('}') + 1])
P = le('pecas/moderno.js'); q = next(x for x in P['pecas'] if x['id'] == 'ponte'); M = 16; L, A = -(-(q['w'] + 2 * M) // 16) * 16, -(-(q['h'] + 2 * M) // 16) * 16; F = {}
for k in ('cor', 'relevo', 'brilho'):
    i = Image.open(io.BytesIO(base64.b64decode(P[k].split(',', 1)[1]))); modo = i.mode; n = Image.new(modo, (L, A), (128, 128, 0) if k == 'relevo' and modo == 'RGB' else 0); n.paste(i.crop((q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'])), (M, M))
    if k == 'cor': a = np.asarray(n).astype(float).copy(); a[..., :3] *= TOM; n = Image.fromarray(a.astype('uint8'), modo)
    b = io.BytesIO(); n.save(b, 'WEBP', quality=88, method=6, exact=True); F[k] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
(R / 'pecas/cyberpunk_cidade.js').write_text('PECAS_PACOTE("cyberpunk_cidade", ' + json.dumps({'densidade': P['densidade'], 'larg': L, 'alt': A, 'pecas': [{**q, 'nome': 'Ponte de serviço', 'x': M, 'y': M}], **F}, ensure_ascii=False, separators=(',', ':')) + ');\n', encoding='utf-8')
D = le('modelos/moderno.js'); m = next(x for x in D['pecas'] if x['id'] == 'ponte'); B = np.frombuffer(gzip.decompress(base64.b64decode(D['dados'])), 'uint8'); n, v, t = D['nv'], slice(m['ov'], m['ov'] + m['v']), slice(m['oi'], m['oi'] + m['t'] * 3); o, S = 0, []
def pega(tam, s):  # cada número é a diferença para o anterior da mesma peça: o recorte vale sozinho
    global o; r = B[o:o + tam][s]; o += tam; return r
for _ in range(3): S += [pega(n, v), pega(n, v)]
S += [pega(n, v), pega(n, v)]
for c in range(3): x = (np.cumsum(pega(n, v).astype(int)) & 255) * TOM[c]; x = x.astype(int); S.append((np.diff(x, prepend=0) & 255).astype('uint8'))
S += [pega(n, v), pega(n, v)]; ni = D['ni']; S += [pega(ni, t), pega(ni, t)]
dados = base64.b64encode(gzip.compress(b''.join(x.tobytes() for x in S), 9)).decode()
(R / 'modelos/cyberpunk_cidade.js').write_text('MODELOS_PACOTE("cyberpunk_cidade",' + json.dumps({'nv': m['v'], 'ni': m['t'] * 3, 'pecas': [{**m, 'ov': 0, 'oi': 0}], 'dados': dados}, separators=(',', ':')) + ');\n', encoding='utf-8'); print('pronta', L, A, len(B), o)
