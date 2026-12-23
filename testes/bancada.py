"""Prova da bancada: recolher o painel, puxar a folha no celular, enquadramento e telas de vários tamanhos.  python testes/bancada.py [pasta das fotos]"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
FOTOS=sys.argv[1] if len(sys.argv)>1 else None; URL='file:///'+Path(__file__).resolve().parents[1].as_posix()+'/index.html'; ruim=0
def ve(n,c,x=''):
    global ruim; ruim+=not c; print('certo' if c else 'ERRO ',n,x)
def foto(g,n):
    if FOTOS: Path(FOTOS).mkdir(parents=True,exist_ok=True); g.screenshot(path=FOTOS+'/'+n)
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome',headless=True,args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist'])
    def abre(w,h,cel,n):
        c=b.new_context(viewport={'width':w,'height':h},has_touch=cel,is_mobile=cel,device_scale_factor=2 if cel else 1); g=c.new_page(); g.on('pageerror',lambda e:ve('sem erro',0,e)); g.goto(URL); W=lambda:g.wait_for_function('window.M&&M.app&&M.app.pronto'); W(); g.evaluate("async()=>{M.app.E.tipo='habitado';await M.app.gera({cenario:'dnd',semente:'a1'})}"); W(); g.wait_for_timeout(500); return c,g
    J="()=>{const r=M.app.area(),V=M.app.V,m=M.app.mapa;return {w:r.width,h:r.height,cx:+((V.x+r.width/V.z/2)/m.larg).toFixed(3),cy:+((V.y+r.height/V.z/2)/m.alt).toFixed(3),z:V.z,vaza:document.documentElement.scrollWidth>innerWidth||document.querySelector('#faixa').scrollWidth>innerWidth,fora:[...document.querySelectorAll('#faixa button')].filter(b=>b.offsetParent&&b.getBoundingClientRect().right>innerWidth+1).length}}"
    # celular
    c,g=abre(360,640,True,'cel'); a=g.evaluate(J); d=c.new_cdp_session(g)
    def arrasta(y0,y1,n=8):
        d.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=180,y=y0)]))
        for i in range(1,n+1): d.send('Input.dispatchTouchEvent',dict(type='touchMove',touchPoints=[dict(x=180,y=y0+(y1-y0)*i/n)])); g.wait_for_timeout(16)
        d.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[])); g.wait_for_timeout(450)
    y=lambda:g.evaluate("()=>{const r=document.querySelector('#puxa').getBoundingClientRect();return r.top+r.height/2}")
    arrasta(y(),y()+190); f=g.evaluate(J); ve('puxar para baixo fecha',f['h']>a['h']+150,(a['h'],f['h'])); ve('mapa cresce junto e fica no meio',f['z']>a['z']*1.3 and abs(f['cx']-.5)<.02 and abs(f['cy']-.5)<.02,(a['z'],f)); foto(g,'c_fechada.png')
    arrasta(y(),y()-200); ve('puxar para cima abre',abs(g.evaluate(J)['h']-a['h'])<3); arrasta(y(),y()-190); t=g.evaluate(J); ve('puxar mais deixa alta',t['h']<a['h']-120,t['h']); foto(g,'c_alta.png')
    g.tap('#puxa'); g.wait_for_timeout(450); ve('tocar na alça fecha',g.evaluate(J)['h']>a['h']+150); g.tap('#abas [data-aba=pintar]'); g.wait_for_timeout(450); ve('tocar na aba abre',abs(g.evaluate(J)['h']-a['h'])<3)
    g.tap('#abas [data-aba=gerar]'); g.wait_for_timeout(300); g.tap('#ajusta'); g.wait_for_timeout(450); ve('ajustes abre a folha',g.evaluate(J)['h']<a['h']-120); g.tap('#ajusta'); g.wait_for_timeout(400)
    g.tap('#abas [data-aba=expandir]'); g.wait_for_timeout(700); g.tap('#abas [data-aba=clima]'); g.wait_for_timeout(700); k=g.evaluate(J); ve('sair de Expandir devolve o mapa cheio',abs(k['z']-a['z'])<.1,k['z']); g.tap('#abas [data-aba=gerar]')
    g.tap('#olhar [data-v=lado]'); g.wait_for_timeout(2500); g.tap('#puxa'); g.wait_for_timeout(500); foto(g,'c_incl.png'); ve('nada vaza',not g.evaluate(J)['vaza']); c.close()
    for w,h,cel,n in [(320,568,True,'p320'),(740,360,True,'deitado'),(768,1024,True,'tablet'),(1024,640,False,'mini')]:
        c,g=abre(w,h,cel,n); g.evaluate("()=>M.app.Vi.troca()"); g.wait_for_timeout(2200); k=g.evaluate(J); ve(n+' cabe',not k['vaza'] and not k['fora'],k); foto(g,f'c_{n}.png'); c.close()
    c,g=abre(1366,768,False,'pc'); a=g.evaluate(J); g.click('#puxa'); g.wait_for_timeout(500); f=g.evaluate(J); ve('recolher no computador',f['w']>a['w']+290 and abs(f['cx']-.5)<.01,(a,f)); foto(g,'c_pcfechado.png'); ve('foco não entra no painel fechado',g.evaluate("document.querySelector('#corpo').inert")); g.keyboard.press('p'); g.wait_for_timeout(450); ve('P abre',abs(g.evaluate(J)['w']-a['w'])<2)
    b.close()
print('erros',ruim)
sys.exit(1 if ruim else 0)
