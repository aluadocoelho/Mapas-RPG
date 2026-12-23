"""Transforma os pesos treinados em js/pesos-erosao.js (inteiros de 16 bits em base64)."""
import sys, base64, json, numpy as np
z = np.load(sys.argv[1]); P = [z['arr_%d' % i] for i in range(len(z.files))]
b = b''; f = []
for p in P:
    p = np.atleast_2d(p); e = float(np.abs(p).max())/32767 or 1.; b += np.round(p/e).astype('<i2').tobytes(); f.append([p.shape[0], p.shape[1], e])
o = {'d': [1, 1, 2, 4, 8, 4, 2, 1], 'f': f, 'b': base64.b64encode(b).decode()}
open('js/pesos-erosao.js', 'w', encoding='utf8', newline='\n').write('/* Pesos da rede de erosão (%d números), treinada em neural/treino.py com exemplos da nossa simulação. */\nM.PESOS_EROSAO=%s;\n' % (sum(p.size for p in P), json.dumps(o, separators=(',', ':'))))
print('pesos', sum(p.size for p in P), 'bytes', len(b))
