"""Tempo de quadro da vista inclinada numa cidade grande com dois pacotes de modelos, intercalados.
python testes/tempo_modelos.py <antes.js> <depois.js> [idas]    mediana de 40 quadros girando, com a placa esvaziada a cada quadro"""
import sys, os, statistics as st
from playwright.sync_api import sync_playwright
PAC = [os.path.abspath(x) for x in sys.argv[1:3]]; IDAS = int(sys.argv[3]) if len(sys.argv) > 3 else 2; R = [{}, {}]; T = [{}, {}]
RAIZ = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
MEDE = """async z=>{const A=M.app,V=A.Vi,m=A.mapa,P=document.querySelector('#palco'),r=[],gl=A.mo.gl,px=new Uint8Array(4);A.V.z=z;A.V.x=m.larg/2-P.clientWidth/2/z;A.V.y=m.alt/2-P.clientHeight/2/z;
 let tri=0;const f=gl.drawElementsInstanced.bind(gl);gl.drawElementsInstanced=(a,n,b,c,k)=>{tri+=n/3*k;f(a,n,b,c,k)};
 for(let i=0;i<52;i++){V.C.g+=.03;if(i===20)tri=0;const t=performance.now();A.desenha();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);if(i===20)r.tri=tri;if(i>11)r.push(performance.now()-t);if(i%8===7)await new Promise(f=>setTimeout(f))}
 delete gl.drawElementsInstanced;return [r,r.tri]}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for k in [0, 1] * IDAS:
        g = b.new_page(viewport={'width': 1366, 'height': 768}); g.route('**/modelos/dnd.js*', lambda r, _, k=k: r.fulfill(path=PAC[k], content_type='text/javascript')); g.goto(RAIZ); pr = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); pr()
        for tam, tipo, sem in (('i', 'habitado', 'p3'), ('i', 'castelo', 'p5')):
            g.evaluate("async([a,t,s])=>{M.app.E.tam=a;M.app.E.tipo=t;await M.app.gera({semente:s})}", [tam, tipo, sem]); pr()
            if not g.evaluate('M.app.Vi.on()'): g.evaluate("document.querySelector('#olhar [data-v=lado]').click()")
            g.wait_for_function('M.app.Vi.on()&&Math.abs(M.app.Vi.C.i-M.app.Vi.A.i)<1e-4&&M.app.Vi.C.i>.5', timeout=60000); g.wait_for_timeout(700)
            for z in (10, 18, 40):
                q, t = g.evaluate(MEDE, z); c = f'{tipo} {sem}, {z} px por quadrado'; R[k].setdefault(c, []).append(st.median(q)); T[k][c] = t
        g.close()
    b.close()
for c in R[0]: a, d = min(R[0][c]), min(R[1][c]); print('%-38s antes %5.1f ms, depois %5.1f ms (%+.0f%%)   triângulos no quadro %.2f mi e %.2f mi' % (c, a, d, 100 * (d / a - 1), (T[0][c] or 0) / 1e6, (T[1][c] or 0) / 1e6))
