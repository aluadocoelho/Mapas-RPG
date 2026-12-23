"""Prova da base comum: seres, portais e andares no desfazer, no crescer, no arquivo e no mundo.  python testes/base.py"""
import os, sys
from playwright.sync_api import sync_playwright
falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra); ok or falhas.append(nome)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1440, 'height': 900}).new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400]))
    g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); js = g.evaluate; pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=30000); pronto()
    POE = """()=>{const A=M.app,m=A.mapa,c=[A.V.x+15,A.V.y+9];A.H.abre(m);m.seres.push(M.limpaSer({id:'s1',k:'monstro',n:'Dragão',x:c[0],y:c[1],t:4,c:'#aa3322'}));const a=M.limpaPortal({id:'p1',n:'Ida',x:c[0]+2,y:c[1]}),b=M.limpaPortal({id:'p2',n:'Volta',x:c[0]+6,y:c[1]+2});a.par='p2';b.par='p1';m.portais.push(a,b);A.H.fecha();A.marcaEdicao();return [m.ox+c[0],m.oy+c[1]]}"""
    N = '[M.app.mapa.seres.length,M.app.mapa.portais.length]'
    js("async()=>{M.app.E.tipo='habitado';await M.app.gera({cenario:'dnd',semente:'a1'})}"); pronto(); p = js(POE); ve('põe no mapa', js(N) == [1, 2])
    js('M.app.historico(-1)'); ve('desfaz', js(N) == [0, 0]); js('M.app.historico(1)'); ve('refaz', js(N) == [1, 2])
    js("M.app.X.pts=[[-12,2],[0,2],[0,16],[-12,16]];M.app.X.forma='quadrado';M.app.E.lugar='aberto'"); js('M.app.abreArea()'); pronto(); q = js('(m=>[m.ox+m.seres[0].x,m.oy+m.seres[0].y,m.ox])(M.app.mapa)'); ve('mapa cresce e a ficha fica no lugar', q[2] < 0 and abs(q[0] - p[0]) + abs(q[1] - p[1]) < .01, q)
    r = js("async()=>{const j=JSON.parse(JSON.stringify(await M.empacota(M.app.mapa))),n=await M.desempacota(j);return [n.seres[0].n,n.seres[0].t,n.portais[0].par,j.andares===undefined,n.cj]}"); ve('salva e abre sem andares', r == ['Dragão', 4, 'p2', True, None], r)
    ve('arquivo antigo abre', js("async()=>{const j=await M.empacota(M.app.mapa);delete j.seres;delete j.portais;const n=await M.desempacota(j);return n.seres.length===0&&n.z===0}"))
    ve('dado estranho é barrado', js("(()=>{const s=M.limpaSer({n:{},x:'a',t:99,c:'red;x',i:'javascript:1'});return s.x===0&&s.t===12&&s.c===''&&!s.i})()"))
    # andares
    js("""()=>{const A=M.app,m=A.mapa,n=M.novoMapa({cenario:m.cenario,tipo:'dentro',semente:'x',larg:20,alt:16});n.ox=4;n.oy=4;n.z=1;n.andar='Primeiro andar';const cj={id:'c1',nome:'Torre',andares:{0:m,1:n}};m.cj=n.cj=cj;A.vaiAndar(1)}"""); ve('sobe um andar', js('M.app.mapa.z') == 1)
    js(POE); js('M.app.vaiAndar(0)'); js('M.app.historico(-1)'); ve('desfazer volta ao andar certo', js('[M.app.mapa.z,M.app.mapa.seres.length]') == [1, 0]); js('M.app.historico(1)')
    r = js("async()=>{const j=JSON.parse(JSON.stringify(await M.empacota(M.app.mapa))),n=await M.desempacota(j);await M.app.assume(n);return [n.z,n.andar,n.seres.length,Object.keys(n.cj.andares).length,n.cj.andares[0].seres.length,n.cj.andares[1]===n,n.ox]}"); pronto(); ve('salva e abre com andares', r == [1, 'Primeiro andar', 1, 2, 1, True, 4], r)
    # partes
    js("()=>{window.V1=[];M.app.partes().push({desenha:(g,d)=>V1.push(d.T(1,1).length),comeca:(p,ev)=>({livre:true,move:q=>V1.push('m'),fim:()=>V1.push('f')})});M.app.pede()}"); g.wait_for_timeout(200); g.mouse.move(700, 400); g.mouse.down(); g.mouse.move(720, 420); g.mouse.up(); v = js('V1'); ve('uma parte desenha e toma o ponteiro', 2 in v and 'm' in v and 'f' in v); js('M.app.partes().pop()')
    # mundo
    js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})}"); pronto(); js("async()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);await M.app.Mu.voa(L.x+90,L.y,M.app.Mu.zPara(24),200)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=30000)
    w = js(POE); ve('põe no mundo', js('[M.app.mapa.mundo.seres.length,M.app.mapa.mundo.portais.length]') == [1, 2]); js('M.app.historico(-1)'); g.wait_for_timeout(400); ve('desfaz no mundo', js('M.app.mapa.mundo.seres.length') == 0); js('M.app.historico(1)'); g.wait_for_timeout(400)
    js('M.app.V.x+=40'); js('M.app.pede()'); g.wait_for_timeout(2500); q = js('(m=>[m.ox+m.seres[0].x,m.oy+m.seres[0].y,m.seres.length])(M.app.mapa)'); ve('a área do mundo anda e a ficha fica', abs(q[0] - w[0]) + abs(q[1] - w[1]) < .01 and q[2] == 1, q)
    r = js("async()=>{const d=await M.desempacotaMundo(JSON.parse(JSON.stringify(await M.empacotaMundo(M.app.mapa.mundo))));return [d.seres[0].n,d.portais.length]}"); ve('mundo salva e abre', r == ['Dragão', 2], r)
    b.close()
print('erros:', erros[:3] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
