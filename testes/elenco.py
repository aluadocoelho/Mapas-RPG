"""Prova do elenco: os retratos chegam ao acervo de personagens, vão ao mapa com imagem e voltam no arquivo. Uso: python testes/elenco.py [toque] [pasta das fotos]"""
import sys, os
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); toque = 'toque' in sys.argv; fotos = next((a for a in sys.argv[1:] if a != 'toque'), None); falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x if not ok or len(str(x)) < 110 else '', flush=True); ok or falhas.append(n)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); cx = b.new_context(viewport={'width': 412, 'height': 860}, has_touch=True, is_mobile=True, device_scale_factor=2) if toque else b.new_context(viewport={'width': 1280, 'height': 720}); g = cx.new_page(); js = g.evaluate
    g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); pronto()
    js("async()=>{M.app.E.tipo='habitado';await M.app.gera({cenario:'dnd',semente:'a1'})}"); pronto(); ve('o pacote não desce antes da hora', not js("!!M.ELENCO")); js("M.app.aba('fichas')"); g.wait_for_function("M.ELENCO", timeout=10000); g.wait_for_timeout(500); L = js("[...((M.ELENCO_MEU||{}).dnd||[]),...M.ELENCO.dnd].filter(q=>!q.k).map(q=>q.n)"); q = js("[...document.querySelectorAll('.catalogo.acervo button')].map(b=>b.title.split(',')[0])"); ve('os retratos abrem o acervo de personagens', q[:len(L)] == L and len(q) > len(L), q)
    if fotos: g.screenshot(path=fotos + '/elenco-painel.png')
    for i, n in enumerate(L):
        js("n=>[...document.querySelectorAll('.catalogo.acervo button')].find(b=>b.title.startsWith(n+',')).click()", n); g.wait_for_timeout(150); p = js("i=>{const A=M.app,m=A.mapa,r=A.area();A.vaiPara(A.prende({z:46,x:m.larg/2-r.width/92,y:m.alt/2-r.height/92}),0);const x=m.larg/2-2.5+i%3*2.5,y=m.alt/2-1+(i/3|0)*2.5;return [r.left+(x-A.V.x)*A.V.z,r.top+(y-A.V.y)*A.V.z]}", i); g.touchscreen.tap(*p) if toque else g.mouse.click(*p); g.wait_for_timeout(350); js("M.app.fichas.escolhe(null)"); g.wait_for_timeout(150)
    s = js("M.app.mapa.seres.map(s=>[s.n,s.k,!!s.i,s.t])"); ve('cada um vai ao mapa com o retrato', s == [[n, 'personagem', True, 1] for n in L], s); r = js("async()=>{const m=await M.app.desempacota(JSON.parse(JSON.stringify(await M.app.empacota(M.app.mapa))));return m.seres.filter(s=>s.i&&s.i.startsWith('data:image/webp')).length}"); ve('e volta no arquivo', r == len(L), r); g.wait_for_timeout(600)
    if fotos: g.screenshot(path=fotos + '/elenco-mapa.png')
    todos = js("()=>Object.entries(M.ELENCO).flatMap(([c,l])=>l.map(q=>[c,q.k||'personagem',q.n]))")
    for cen, tipo, nome in sorted(todos, key=lambda q: q[0]):
        if js("M.app.mapa.cenario") != cen: js("async c=>{await M.app.gera({cenario:c,semente:'a1'})}", cen); pronto()
        js("t=>{M.app.fichas.sel=null;M.app.fichas.tipo=t;M.app.fichas.monta(true)}", tipo); g.wait_for_timeout(120); q = js("n=>[...document.querySelectorAll('.catalogo.acervo button')].filter(b=>b.title.startsWith(n+',')).length", nome); ve(f'{cen}: {nome} em {tipo}, uma vez só', q == 1, q)
    if fotos: g.screenshot(path=fotos + '/elenco-outro.png')
    js("()=>{M.app.fichas.tipo='personagem'}")
    js("async()=>{await M.app.gera({cenario:'moderno',semente:'a1'})}"); pronto(); g.wait_for_timeout(400); ve('outro cenário não mistura o elenco', not js("[...document.querySelectorAll('.catalogo.acervo button')].some(b=>b.title.startsWith('Ladina tabaxi'))")); ve('nenhum erro no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS {falhas}'); sys.exit(bool(falhas))
