"""Prova da cara das casas (js/casas*.js): peças nos mesmos lugares, variedade, mesma casa na volta, as duas vistas sem erro de placa.
python testes/aparencia.py [raiz de uma versão antiga, para comparar o que nasce da semente]"""
import os, sys
from playwright.sync_api import sync_playwright
RZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/'); VELHA = sys.argv[1].replace('\\', '/') if len(sys.argv) > 1 else ''; falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, flush=True); ok or falhas.append(nome)
GERA = "async c=>{const A=M.app;A.E.tipo='habitado';A.E.tam='m';await A.gera({cenario:c,semente:'a1'});return JSON.stringify(A.mapa.pecas)}"
CARAS = "()=>{const A=M.app,m=A.mapa,P=A.mo.pecas(),r={n:0,ch:[],pal:[],re:[]};for(const o of m.pecas){const q=P.por[o.p];if(!q||!(M.CASAS.nova(m,o,q)||M.CASAS.tempele(m.cenario,q)))continue;delete o[M.CASAS.CARA];const nv=M.CASAS.nova(m,o,q),c=nv?M.CASAS.cara(m,o,q):M.CASAS.pele(m,o,q);r.n++;r.ch.push(nv?c.chave:o.p+c.feitos);r.pal.push(JSON.stringify(c.pal))}return r}"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def abre(r):
        g = b.new_context(viewport={'width': 1200, 'height': 800}).new_page(); g.on('console', lambda m: erros.append(m.text[:400]) if m.type == 'error' or 'GL_INVALID' in m.text else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto('file:///' + r + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); return g
    g = abre(RZ); v = abre(VELHA) if VELHA else None; pronto = lambda x: x.wait_for_function('M.app.pronto', timeout=60000)
    for c in ('dnd', 'cthulhu', 'cyberpunk', 'moderno'):
        if g.evaluate('M.app.Vi.on()'): g.click('#olhar [data-v=cima]'); g.wait_for_function('!M.app.Vi.on()')
        p = g.evaluate(GERA, c); pronto(g)
        if v: q = v.evaluate(GERA, c); pronto(v); ve(f'{c}: as mesmas peças da versão antiga', p == q, len(p))
        a, d = g.evaluate(CARAS), g.evaluate(CARAS)
        if c == 'cyberpunk': ve(f'{c}: fica com as peças de sempre', a['n'] == 0)
        else: ve(f'{c}: mesma casa na volta', a == d and a['n'] > 0, f"{a['n']} casas"); ve(f'{c}: casas diferentes', len(set(zip(a['ch'], a['pal']))) >= min(3, a['n']), f"{len(set(a['ch']))} desenhos, {len(set(a['pal']))} paletas")
        r = g.evaluate("async()=>{const A=M.app,x=A.mapa,j=await M.empacota(x),n=await M.desempacota(JSON.parse(JSON.stringify(j)));const P=A.mo.pecas(),K=M.CASAS,f=m=>m.pecas.map(o=>{const q=P.por[o.p];if(q)delete o[K.CARA];const c=!q?0:K.nova(m,o,q)?K.cara(m,o,q).chave:K.tempele(m.cenario,q)?K.pele(m,o,q).pal:0;return [o.p,c]}),u=(a,b)=>Math.abs(a-b)<.002,s=n.pecas.length===x.pecas.length&&n.pecas.every((o,i)=>{const z=x.pecas[i];return o.p===z.p&&u(o.x,z.x)&&u(o.y,z.y)&&u(o.g,z.g)&&u(o.e,z.e)});return s&&JSON.stringify(f(n))===JSON.stringify(f(x))}"); ve(f'{c}: salva e abre com as mesmas peças e as mesmas casas', r)
        g.evaluate('M.app.desenha()'); ve(f'{c}: de cima sem erro', g.evaluate('M.app.mo.gl.getError()') == 0)
        g.click('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()&&Math.abs(M.app.Vi.C.i-M.app.Vi.A.i)<1e-4&&M.app.Vi.C.i>.5', timeout=60000); g.evaluate('M.app.desenha()'); ve(f'{c}: inclinada sem erro', g.evaluate('M.app.mo.gl.getError()') == 0, g.evaluate('M.app.Vi.motor.info.tri'))
    b.close()
print('erros:', erros[:4] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
