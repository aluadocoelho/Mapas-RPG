"""Prova das passagens entre mundo, mesa e vista inclinada, com o depurador vigiando.  python testes/transicao.py [cenario] [pc|cel]"""
import os, sys
from playwright.sync_api import sync_playwright
falhas, erros = [], []; cen = sys.argv[1] if len(sys.argv) > 1 else 'dnd'; cel = 'cel' in sys.argv; raiz = os.environ.get('RAIZ') or os.path.join(os.path.dirname(__file__), '..')
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra); ok or falhas.append(nome)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    g = b.new_context(**(dict(viewport={'width': 390, 'height': 780}, device_scale_factor=2, has_touch=True, is_mobile=True) if cel else dict(viewport={'width': 1366, 'height': 768}))).new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); js = g.evaluate
    g.goto('file:///' + os.path.abspath(os.path.join(raiz, 'index.html')).replace('\\', '/') + '?depura'); g.wait_for_function('window.M&&M.app&&M.app.pronto&&M.depura', timeout=30000)
    js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", cen); g.wait_for_function('M.app.pronto')
    js('()=>M.depura.limpa()'); js("async()=>{const Mu=M.app.Mu,L=Mu.D.lugares.find(o=>o.k===1);window.CEGO=0;let d=0;setInterval(()=>{const t=performance.now();if(M.app.vista==='mundo'&&Mu.porQ>7.4&&Mu.faltam>1)CEGO+=d?t-d:0;d=t},50);await Mu.voa(L.x,L.y,M.app.Mu.zPara(24),200)}"); mesa = lambda: g.wait_for_function("M.app.vista==='mesa'", timeout=20000); mesa(); g.wait_for_timeout(800)
    ve('voa direto num mundo recém-aberto', not [q for q in js('M.depura.AV') if q['k'] in ('lavada', 'nevoa', 'erro')], [q['txt'] for q in js('M.depura.AV')])
    ce = js('CEGO'); ve('chega com o chão já pintado', ce < 700, '%d ms de perto sem chão' % ce)  # o depurador não vê espera acima de 3 s
    js('()=>M.app.Vi.para(true)'); g.wait_for_function('M.app.Vi.C.i>.7', timeout=40000); g.wait_for_timeout(600); m = g.evaluate("(r=>[r.left+r.width/2,r.top+r.height/2])(document.querySelector('#palco').getBoundingClientRect())")
    def olha(nome, f, fim="M.app.Vi.C.i>.7&&!M.app.Vi.aguarda"):
        js('()=>M.depura.limpa()'); f(); g.wait_for_function(fim, timeout=15000); g.wait_for_timeout(900)
        a = [q for q in js('M.depura.AV') if q['k'] in ('lavada', 'nevoa', 'erro')]; ve(nome, not a, [q['txt'] for q in a] or '%d ms no pior quadro' % js('Math.max(...M.depura.Q.map(q=>q.d))'))
        if a and os.environ.get('FOTOS'): open(os.path.join(os.environ['FOTOS'], f'{cen}-{nome[:12]}.txt'), 'w').write(js("M.depura.folha().toDataURL('image/jpeg',.8)"))
    zoom = lambda f, n: [(js("([f,x,y])=>{const A=M.app;A.vista==='mundo'?A.Mu.zoom(Math.log2(f)):document.querySelector('#tela').dispatchEvent(new WheelEvent('wheel',{deltaY:-Math.log(f)/.0022,clientX:x,clientY:y,bubbles:true,cancelable:true}))}", [f, *m]), g.wait_for_timeout(35)) for _ in range(n)]
    for alvo in (12, 30, 90):   # chega em três alturas
        olha(f'afasta de {alvo}', lambda: zoom(.78, 18), "M.app.vista==='mundo'&&M.app.Mu.quieto"); olha(f'aproxima até {alvo}', lambda: (js('z=>M.app.Mu.zoom(M.app.Mu.zPara(z)-M.app.Mu.E.z)', alvo), mesa()))
    for z in (10, 40, 120, 190):  # liga e desliga a inclinação parado em cada altura
        js("z=>{const A=M.app,r=A.area(),x=A.V.x+r.width/A.V.z/2,y=A.V.y+r.height/A.V.z/2;A.V.z=z;A.V.x=x-r.width/z/2;A.V.y=y-r.height/z/2;A.prende();A.pede()}", z); g.wait_for_timeout(150)
        olha(f'deita em {z}', lambda: js('()=>M.app.Vi.para(false)'), 'M.app.Vi.C.i===0'); olha(f'inclina em {z}', lambda: js('()=>M.app.Vi.para(true)'))
    # desiste no meio: afasta enquanto a mesa ainda está chegando
    zoom(.6, 14); g.wait_for_function("M.app.vista==='mundo'&&M.app.Mu.quieto"); js('()=>M.app.Mu.zoom(M.app.Mu.zPara(24)-M.app.Mu.E.z)'); mesa(); olha('desiste no meio', lambda: zoom(.7, 12), "M.app.vista==='mundo'&&M.app.Mu.quieto")
    ve('nada fica por cima do mundo', js("getComputedStyle(document.querySelector('#antigo')).opacity") == '0'); b.close()
print('erros:', erros[:3] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
