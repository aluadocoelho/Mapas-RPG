# A ponte do Cyberpunk: a de concreto do Moderno (pecas/moderno.js e modelos/moderno.js), escurecida e fria.
#   python oficina/ponte_cyber.py      põe a ponte em pecas/cyberpunk_cidade.js e modelos/cyberpunk_cidade.js
# Sem ela, o rio que corta uma cidade do Cyberpunk fica sem travessia. Os prédios que já estiverem nos dois pacotes (metropole.sh) ficam como estão.
import json, base64, gzip, io, pathlib, sys
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True; import empacota
R = pathlib.Path(__file__).resolve().parents[1]; TOM = np.array([.50, .57, .68]); FP, FM = R / 'pecas/cyberpunk_cidade.js', R / 'modelos/cyberpunk_cidade.js'
def le(p): s = (R / p).read_text(encoding='utf-8'); return json.loads(s[s.index('{', s.index('(')):s.rindex('}') + 1])
def abre(u): return Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1])))
def uri(i): b = io.BytesIO(); i.save(b, 'WEBP', quality=88, method=6, exact=True); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()

# ---------------------------------------------------------------- folha: a ponte entra numa faixa por baixo do que houver
P = le('pecas/moderno.js'); q = next(x for x in P['pecas'] if x['id'] == 'ponte'); M = 16
velho = le('pecas/cyberpunk_cidade.js') if FP.exists() else None
if velho and all(x['id'] == 'ponte' for x in velho['pecas']): velho = None      # pacote só de ponte: refaz do zero
if velho and any(x['id'] == 'ponte' for x in velho['pecas']): print('folha: a ponte já está lá')
else:
    L, A = velho['larg'] if velho else -(-(q['w'] + 2 * M) // 16) * 16, -(-(q['h'] + 2 * M) // 16) * 16; H0 = velho['alt'] if velho else 0; F = {}
    for k in ('cor', 'relevo', 'brilho'):
        i = abre(P[k]); e = i.width / P['larg']; modo = 'RGBA' if k == 'cor' else 'RGB'; i = i.convert(modo)
        n = Image.new(modo, (round(L * e), round((H0 + A) * e)), (128, 128, 0) if k == 'relevo' else 0)
        if velho: n.paste(abre(velho[k]).convert(modo), (0, 0))
        c = i.crop(tuple(round(v * e) for v in (q['x'], q['y'], q['x'] + q['w'], q['y'] + q['h'])))
        if k == 'cor': a = np.asarray(c).astype(float).copy(); a[..., :3] *= TOM; c = Image.fromarray(a.astype('uint8'), modo)
        n.paste(c, (round(M * e), round((H0 + M) * e))); F[k] = uri(n)
    pecas = (velho['pecas'] if velho else []) + [{**q, 'nome': 'Ponte de serviço', 'x': M, 'y': H0 + M}]
    assert H0 + A <= 4096, 'a folha passou de 4096'
    FP.write_text('PECAS_PACOTE("cyberpunk_cidade", {"densidade":%d,"larg":%d,"alt":%d,\n"pecas":[\n' % (P['densidade'], L, H0 + A) + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in pecas) + '\n],\n"cor":"%s",\n"relevo":"%s",\n"brilho":"%s"\n});\n' % (F['cor'], F['relevo'], F['brilho']), encoding='utf-8', newline='\n')

# ---------------------------------------------------------------- modelo: os onze canais da ponte no fim dos que já existem
D, C = empacota.abre(R / 'modelos/moderno.js'); m = next(x for x in D['pecas'] if x['id'] == 'ponte'); v, t = slice(m['ov'], m['ov'] + m['v']), slice(m['oi'], m['oi'] + m['t'] * 3)
S = [C[k][:, t if k == 10 else v] for k in range(11)]
for c in range(3): x = (np.cumsum(S[5 + c][0].astype(int)) & 255) * TOM[c]; S[5 + c] = (np.diff(x.astype(int), prepend=0) & 255).astype('uint8')[None]
E, V = empacota.abre(FM) if FM.exists() else ({'nv': 0, 'ni': 0, 'pecas': []}, None)
if [x['id'] for x in E['pecas']] == ['ponte']: E, V = {'nv': 0, 'ni': 0, 'pecas': []}, None
if any(x['id'] == 'ponte' for x in E['pecas']): print('modelo: a ponte já está lá'); sys.exit(0)
ps = E['pecas'] + [{**m, 'ov': E['nv'], 'oi': E['ni']}]
dados = base64.b64encode(gzip.compress(b''.join((np.concatenate([V[k], S[k]], 1) if V else S[k]).tobytes() for k in range(11)), 9, mtime=0)).decode()
FM.write_text('MODELOS_PACOTE("cyberpunk_cidade",{"nv":%d,"ni":%d,"pecas":[\n%s\n],\n"dados":"%s"});\n' % (E['nv'] + m['v'], E['ni'] + m['t'] * 3, ',\n'.join(json.dumps(x, separators=(',', ':')) for x in ps), dados), encoding='utf-8', newline='\n')
print('modelo: ponte posta, peças', len(ps))
