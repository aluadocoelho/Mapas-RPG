"""Compara a rede na placa de vídeo com a mesma rede em numpy. Uso: python testes/rede.py"""
import re, json, base64, sys, numpy as np
from playwright.sync_api import sync_playwright
sys.path.insert(0, 'neural'); import treino
o = json.loads(re.search(r'M.PESOS_EROSAO=(.*);', open('js/pesos-erosao.js', encoding='utf8').read()).group(1)); q = np.frombuffer(base64.b64decode(o['b']), '<i2'); P = []; i = 0
for l, c, e in o['f']: P.append((q[i:i+l*c]*e).reshape(l, c).astype('f4')); i += l*c
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--allow-file-access-from-files']); g = b.new_page(); g.goto('file:///' + __import__('pathlib').Path(__file__).resolve().parents[1].as_posix() + '/testes/motor.html')
    r = g.evaluate("""async()=>{const mo=M.Motor(document.getElementById('c'));mo.tema='dnd';await mo.prepara('dnd');const m=M.gera({cenario:'dnd',tipo:'aberto',semente:'rede',larg:28,alt:20,ajustes:{relevo:.9}},null);mo.mapa(m);mo.quadro({x:0,y:0,z:20,l:560,a:400},{hora:16});const [e,s]=mo.confereRede();const X=M.Erosao,p=new Float32Array(m.l*m.a),T=192,t0=performance.now();X.viva();for(let y=0;y<m.a;y+=T)for(let x=0;x<m.l;x+=T){const r={x0:x,y0:y,x1:Math.min(m.l,x+T),y1:Math.min(m.a,y+T)},k=x+','+y,o={altura:m.altura,l:m.l,a:m.a};while(!X.vaga())await new Promise(f=>setTimeout(f,2));X.pede(k,o,r,[m.ox*M.POR_Q,m.oy*M.POR_Q],m.semNum%9973);while(!X.tem(k))await new Promise(f=>setTimeout(f,2));const v=X.pega(k,o,r),l=r.x1-r.x0;for(let j=r.y0;j<r.y1;j++)p.set(v.subarray((j-r.y0)*l,(j-r.y0+1)*l),j*m.l+x)}
    return {l:m.l,a:m.a,e,s,p:Array.from(p),h:Array.from(m.altura)}}"""); b.close()
l, a = r['l'], r['a']; X = np.array(r['e'], 'f4').reshape(1, a, l, 4); S = np.array(r['s'], 'f4').reshape(a, l, 4)[..., 0]; H = np.array(r['h'], 'f4').reshape(a, l)
Y = treino.frente(P, X); Y = np.asarray(Y[0] if isinstance(Y, tuple) else Y).reshape(a, l); t = np.clip((H-.02)/.33, 0, 1); Y = Y*t*t*(3-2*t)
d = np.abs(Y-S)[12:-12, 12:-12]; print('maior erosão', round(float(np.abs(S).max()), 3), 'diferença média', float(d.mean()), 'maior', float(d.max())); C = np.array(r['p'], 'f4').reshape(a, l); c = np.abs(C-S); print('no processador, por quadras: diferença média para a placa', float(c.mean()), 'maior', float(c.max())); sys.exit(0 if d.mean() < .01 and c.mean() < .003 and c.max() < .05 else 1)
