"""Fotos e conferência da cidade nas copas, várias numa abertura só do navegador.
Uso: python testes/floresta.py <pasta> <foto> [<foto>...]     cada foto: nome,chave=valor,...   chaves: qual, porte, nivel (0 copa, 1 casas, 2 chão), z, lado, i, g, hora, dx, dy, painel, grade, longe, sem"""
import sys, io, os, time, json
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); pasta, fotos = sys.argv[1], [dict(p.split('=') if '=' in p else ('nome', p) for p in f.split(',')) for f in sys.argv[2:]]
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/'); erros = []; t0 = time.time(); diz = lambda *a: print(*a, f'{time.time()-t0:.0f}s', flush=True); os.makedirs(pasta, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1400, 'height': 900}).new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); g.on('pageerror', lambda e: erros.append(str(e)[:400]))
    g.goto('file:///' + RAIZ + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); onde = sem = None
    for f in fotos:
        v = lambda n, p: type(p)(f.get(n, p))
        if sem != v('sem', '7'): sem = v('sem', '7'); onde = None; g.evaluate("s=>M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s,planeta:{continentes:7,gelo:true,relevo:true,cidades:1}})})", sem); g.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=90000)
        o = g.evaluate("([i,p])=>{const l=M.app.Mu.D.lugares.filter(o=>o.terreno==='floresta'&&o.porte===p).sort((a,b)=>a.k-b.k);const o=window.O=l[i%l.length];return [o.n,o.x,o.y]}", [v('qual', 0), v('porte', 'cidade')])
        g.evaluate("([p,q])=>{const r=document.body.classList.contains('recolhido');if(r===!!p)document.querySelector('#puxa').click();M.app.E.grade=q}", [v('painel', 0), v('grade', 0)]); g.wait_for_timeout(450)
        if v('longe', 0):
            g.evaluate("async z=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(z),200)}", v('z', 1.5)); g.wait_for_timeout(5000); onde = None
        else:
            if onde != o:
                g.evaluate("async()=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(24),200)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto&&(M.app.mapa.terrenos||[]).some(t=>Math.hypot(M.app.mapa.ox+t.x-O.x,M.app.mapa.oy+t.y-O.y)<4)", timeout=90000); g.wait_for_function("!M.app.mo.obras()", timeout=60000); onde = o
            g.evaluate("""([z,h,lado,gi,inc,dx,dy,nv])=>{const A=M.app,m=A.mapa,r=A.area(),t=m.terrenos[0];if(!!lado!==A.Vi.on())A.Vi.para(!!lado);if(m.mundo)m.mundo.luz.hora=h;m.luz.hora=h;A.V.z=z;A.V.x=t.x+dx-r.width/z/2;A.V.y=t.y+dy-r.height/z/2;if(lado){for(const C of [A.Vi.C,A.Vi.A]){C.g=gi*Math.PI/180;C.i=inc*Math.PI/180}}A.vaiPara(A.prende({...A.V}),0);M.copas.vai(nv);A.pede()}""", [v('z', 11.), v('hora', 13.), v('lado', 0), v('g', 20.), v('i', 48.), v('dx', 0.), v('dy', 0.), v('nivel', 0)]); g.wait_for_timeout(1700)
            try: g.wait_for_function("!M.app.mo.obras()&&(!M.app.Vi.on()||M.app.Vi.pronta())", timeout=60000)
            except Exception as e: diz('não assentou', str(e)[:80])
            g.wait_for_timeout(900)
        g.screenshot(path=os.path.join(pasta, f['nome'] + '.jpg'), type='jpeg', quality=88); diz('foto', f['nome'], o)
    diz('trocas sem alvo', g.evaluate('M.falhasTroca')); diz('erros', erros[:6]); b.close()
