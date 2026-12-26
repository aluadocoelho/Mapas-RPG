"""Prova das cenas do mestre: copiar o lugar, mexer sem tocar no mundo, voltar, reabrir, guardar no arquivo e sumir para o jogador.
Uso: python testes/cenas.py [dnd|castelo|cyberpunk] [toque] [pasta das fotos]"""
import sys, os, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['dnd', 'castelo', 'cyberpunk']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; toque = 'toque' in sys.argv; fotos = next((a for a in sys.argv[1:] if a not in PARTES + ['toque']), None); falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x if not ok or len(str(x)) < 110 else '', flush=True); ok or falhas.append(n)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    cx = b.new_context(viewport={'width': 412, 'height': 860}, has_touch=True, is_mobile=True, device_scale_factor=2) if toque else b.new_context(viewport={'width': 1280, 'height': 720}); g = cx.new_page(); js = g.evaluate
    g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None)
    espera = g.wait_for_timeout; pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
    def foto(n):
        if fotos: espera(600); g.screenshot(path=os.path.join(fotos, n + '.png'))
    def mesa(cen, onde, z=20):
        js("async c=>{M.app.E.tipo='mundo';await M.app.gera({cenario:c,semente:'aurora'})}", cen); pronto(); js("([f,z])=>{const u=M.app.Mu,q=(0,eval)('('+f+')')(u);u.poeCam(q[0],q[1],z);u.acorda()}", [onde, z]); g.wait_for_function("M.app.vista==='mesa'&&!M.app.mo.obras()&&(!M.app.Vi.quer||M.app.Vi.pronta()&&!M.app.Vi.aguarda)", timeout=60000); espera(1500)
    RES = "()=>{const m=M.app.mapa;return {p:m.pecas.length,w:m.paredes.length,s:m.seres.map(s=>s.n).sort(),mundo:!!m.mundo,cena:m.cena||'',l:m.larg,a:m.alt,an:M.listaAndares(m).map(a=>a.z)}}"
    CID = "u=>{const o=u.todos().filter(o=>o.k<=1)[0];return [o.x,o.y]}"
    g.goto(URL); pronto()
    for cen, onde in [('dnd', CID), ('cyberpunk', "u=>{const q=M.MEGA.trechoMega(u.doc.sem,3,60)[8];return [q[0]+30,q[1]]}")]:
        if cen not in so: continue
        mesa(cen, onde); js("()=>{const A=M.app,m=A.mapa,r=A.area(),x=A.V.x+r.width/A.V.z/2,y=A.V.y+r.height/A.V.z/2;for(const [k,n,d,e] of [['personagem','Ana',0,{}],['monstro','Mímico',2,{oc:1,nota:'está no baú'}]])A.fichas.poe({k,n,s:'',t:1,c:'#7a4fc0',l:'a',...e},{x:x+d,y})}"); espera(400)
        a = js(RES); js("M.app.aba('expandir')"); espera(300); foto(cen + '-antes'); ve(f'{cen}: a aba Lugares oferece preparar a cena', js("!!document.querySelector('#nomeCena')")); g.fill('#nomeCena', 'Emboscada'); js("[...document.querySelectorAll('#cenas button')].find(b=>b.textContent==='Preparar').click()"); g.wait_for_function("M.app.mapa.cena&&M.app.pronto", timeout=60000); espera(2200); c = js(RES)
        ve(f'{cen}: a cena é uma cópia igual', c['p'] == a['p'] and c['w'] == a['w'] and c['s'] == a['s'] and not c['mundo'] and c['l'] == a['l'], [a, c]); foto(cen + '-cena'); ve(f'{cen}: e avisa como voltar', js("!document.querySelector('#daCena').hidden"))
        js("()=>{const A=M.app,m=A.mapa;A.fichas.poe({k:'monstro',n:'Chefe',s:'',t:2,c:'#7a4fc0',l:'h',oc:1},{x:m.larg/2,y:m.alt/2});M.mexe(A,[{m,c:'pecas',a:m.pecas[0],d:null}])}"); espera(500); n = js("M.app.mapa.pecas.length")
        js("document.querySelector('#daCena').click()"); g.wait_for_function("M.app.mapa.mundo&&M.app.pronto&&M.app.vista==='mesa'&&!M.app.mo.obras()", timeout=60000); espera(1200); d = js(RES); ve(f'{cen}: o mundo ficou como estava', d['p'] == a['p'] and d['s'] == a['s'], [a, d]); ve(f'{cen}: a volta não deixa desfazer pendurado', js("M.app.trocas.tras.length") <= 1, js("M.app.trocas.tras.length")); foto(cen + '-volta')
        js("M.app.aba('expandir')"); espera(300); js("document.querySelector('#cenas .lista .ab').click()"); g.wait_for_function("M.app.mapa.cena&&M.app.pronto", timeout=60000); espera(1200); e = js(RES); ve(f'{cen}: reabrir traz o que foi mudado', 'Chefe' in e['s'] and e['p'] == n, [n, e]); js("document.querySelector('#daCena').click()"); g.wait_for_function("M.app.mapa.mundo&&M.app.pronto", timeout=60000); espera(900)
        t = js("async()=>{const j=JSON.parse(JSON.stringify(await M.app.empacota())),d=await M.desempacotaMundo(j),z=M.semSegredos(j);return [d.cenas.length,d.cenas[0].nome,!!z.cenas,JSON.stringify(j.cenas[0].j).length]}"); ve(f'{cen}: a cena vai no arquivo do mestre e não no dos jogadores', t[0] == 1 and t[1] == 'Emboscada' and not t[2], t)
        if cen == 'dnd':
            espera(1800); g.goto(URL + '?r'); pronto(); espera(1500); ve('recarregar mantém a cena na lista', js("M.cenas.lista().length") == 1); js("()=>{M.app.aba('expandir');document.querySelector('#papel').click();document.querySelector('#entrada .jogador').click()}"); espera(600); ve('o jogador não vê as cenas', js("document.querySelector('#cenas').hidden")); js("()=>{document.querySelector('#papel').click();document.querySelector('#entrada .mestre').click()}"); espera(500)
    if 'castelo' in so:
        mesa('dnd', "u=>{const o=u.todos().filter(o=>o.k===0)[0];return [o.x,o.y]}", 14); js("()=>{const m=M.app.mapa,c=m.castelos.sort((a,b)=>b.l*b.a-a.l*a.a)[0],u=M.app.Mu;M.app.sai();u.poeCam(m.ox+c.x,m.oy+c.y,14);u.acorda()}"); espera(600); g.wait_for_function("M.app.vista==='mesa'&&!M.app.mo.obras()", timeout=60000); espera(1500); a = js(RES); p = js("M.app.mapa.portais.filter(p=>p.la).map(p=>[p.id,p.la.z])"); ve('há escada para outro andar por aqui', len(p) > 0, len(p)); js("M.cenas.cria('Castelo')"); g.wait_for_function("M.app.mapa.cena&&M.app.pronto", timeout=60000); espera(1500); c = js(RES); ve('a cena leva os andares', len(c['an']) > 1, c['an']); z = [q for q in c['an'] if q > 0][:1] or [c['an'][0]]
        js("z=>{M.vaiAoAndar(z)}", z[0]); g.wait_for_function("z=>M.app.mapa.z===z&&M.app.pronto", arg=z[0], timeout=30000); espera(1500); foto('castelo-andar'); r = js(RES); ve('o andar de cima abre dentro da cena', r['cena'] == c['cena'] and r['p'] > 0, r); k = js("()=>{const A=M.app,m=A.mapa,r=A.area();return m.pecas.filter(p=>{const x=(p.x-A.V.x)*A.V.z,y=(p.y-A.V.y)*A.V.z;return x>0&&y>0&&x<r.width&&y<r.height}).length}"); ve('e ele está à vista', k > 0, k); js("()=>{const A=M.app,m=A.mapa;A.fichas.poe({k:'npc',n:'Rei',s:'',t:1,c:'#7a4fc0',l:'n'},{x:m.larg/2,y:m.alt/2})}"); espera(300); js("M.cenas.sai()"); g.wait_for_function("M.app.mapa.mundo&&M.app.pronto", timeout=60000); espera(900)
        js("M.cenas.abre(M.cenas.lista()[0])"); g.wait_for_function("M.app.mapa.cena&&M.app.pronto", timeout=60000); espera(900); ve('o que foi posto no andar continua lá', js("Object.values(M.app.mapa.cj.andares).some(m=>m.seres.some(s=>s.n==='Rei'))")); foto('castelo')
    ve('nenhum erro no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS {falhas}'); sys.exit(bool(falhas))
