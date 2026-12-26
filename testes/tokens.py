"""Prova dos tokens no mundo grande: a câmera segue as setas, o arrasto leva o mapa, todos à vista de longe, em cima da rodovia, e o personagem vindo da ficha.
Uso: python testes/tokens.py [anda|longe|pista|ficha] [toque] [pasta das fotos]"""
import sys, os, json, base64, tempfile
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['anda', 'longe', 'pista', 'ficha']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; toque = 'toque' in sys.argv; fotos = next((a for a in sys.argv[1:] if a not in PARTES + ['toque']), None); falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x if not ok or len(str(x)) < 90 else '', flush=True); ok or falhas.append(n)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
FOTO = "()=>{const c=document.createElement('canvas');c.width=300;c.height=400;const g=c.getContext('2d');g.fillStyle='#2a5fae';g.fillRect(0,0,300,400);g.fillStyle='#f2a35b';g.beginPath();g.arc(150,150,90,0,7);g.fill();return c.toDataURL('image/jpeg',.8)}"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    cx = b.new_context(viewport={'width': 412, 'height': 860}, has_touch=True, is_mobile=True, device_scale_factor=2) if toque else b.new_context(viewport={'width': 1280, 'height': 720}); g = cx.new_page(); js = g.evaluate; cdp = cx.new_cdp_session(g)
    g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None)
    espera = g.wait_for_timeout; pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
    def foto(n):
        if fotos: espera(400); g.screenshot(path=os.path.join(fotos, n + '.png'))
    def mundo(cen): js("async c=>{M.app.E.tipo='mundo';await M.app.gera({cenario:c,semente:'aurora'})}", cen); pronto()
    def mesa(onde, z=20):
        js("([f,z])=>{const u=M.app.Mu,q=(0,eval)('('+f+')')(u);window.W0=q;u.poeCam(q[0],q[1],z);u.acorda()}", [onde, z]); g.wait_for_function("M.app.vista==='mesa'&&!M.app.mo.obras()&&(!M.app.Vi.quer||M.app.Vi.pronta()&&!M.app.Vi.aguarda)", timeout=60000); js("M.app.E.aba==='fichas'||M.app.aba('fichas')"); espera(1500)
    poe = lambda n, dx=0, dy=0, k='personagem', al=0: js("([n,dx,dy,k,al])=>{const A=M.app,p=M.aqui(A,{x:W0[0]+dx,y:W0[1]+dy});return A.fichas.poe({k,n,s:'',t:1,c:'#7a4fc0',l:'a',v:[8,10]},{...p,al}).id}", [n, dx, dy, k, al])
    onde = lambda i: js("i=>{const A=M.app,s=A.fichas.acha(i),p=M.aqui(A,s),r=A.area(),q=A.Vi.on()?A.Vi.ponto(p.x,p.y,s.al?A.fichas.pista(p.x,p.y).z:undefined):[(p.x-A.V.x)*A.V.z,(p.y-A.V.y)*A.V.z];return {x:r.left+q[0],y:r.top+q[1],wx:s.x-W0[0],wy:s.y-W0[1],al:s.al||0,ox:A.mapa.ox,r:[r.left,r.top,r.right,r.bottom],ve:M.seVe(A,M.lar(A),s),v:s.v}}", i)
    def dedo(t, x=0, y=0):
        if toque: cdp.send('Input.dispatchTouchEvent', {'type': {'d': 'touchStart', 'm': 'touchMove', 'u': 'touchEnd'}[t], 'touchPoints': [] if t == 'u' else [{'x': x, 'y': y}]})
        elif t == 'd': g.mouse.move(x, y); g.mouse.down()
        elif t == 'm': g.mouse.move(x, y)
        else: g.mouse.up()
    def puxa(de, ate, segura=0):
        dedo('d', *de)
        for i in range(1, 11): dedo('m', de[0] + (ate[0] - de[0]) * i / 10, de[1] + (ate[1] - de[1]) * i / 10); espera(16)
        espera(segura); dedo('u'); espera(500)
    CIDADE = "u=>{const q=M.MEGA.trechoMega(u.doc.sem,3,60)[8];return [q[0]+30,q[1]]}"; PISTA = "u=>M.MEGA.trechoMega(u.doc.sem,3,60)[8]"
    g.goto(URL); pronto()

    if 'anda' in so:
        mundo('cyberpunk'); mesa(CIDADE); i = poe('Ana'); a = onde(i); js("i=>M.app.fichas.escolhe(i)", i); jan = {a['ox']}; perdeu = 0
        for k in range(14):
            for _ in range(10): g.keyboard.press('ArrowRight'); espera(25)
            espera(120); q = onde(i); jan.add(q['ox']); perdeu += not js("i=>M.seVe(M.app,M.lar(M.app),M.app.fichas.acha(i),0)", i)
        espera(900); q = onde(i); ve('140 passos pelas setas andam 140 quadrados', abs(q['wx'] - a['wx'] - 140) < 1.1, q['wx'] - a['wx']); ve('e a câmera não perde o token', perdeu == 0 and q['ve'], perdeu); ve('a área editável foi junto', len(jan) > 1, len(jan)); foto('anda')
        js("()=>M.app.vaiPara(M.app.prende({...M.app.V}),0)"); q = onde(i); r = q['r']; meio = (r[1] + r[3]) / 2; puxa((q['x'], q['y'] - 7), (r[2] - 8, meio), 4500); espera(900); z = onde(i); ve('segurando na beira da tela o token segue viagem', z['wx'] - q['wx'] > 45, z['wx'] - q['wx']); ve('e termina debaixo do ponteiro', abs(z['x'] - (r[2] - 8)) < 40, z['x'] - r[2] + 8)
        js('M.app.H.volta?0:0'); g.click('#desfaz'); espera(1800); w = onde(i); ve('um desfazer devolve o arrasto inteiro', abs(w['wx'] - q['wx']) < .01 and w['ve'], [w['wx'], q['wx'], w['ve']])
    if 'longe' in so:
        mundo('dnd'); mesa("u=>[u.E.x,u.E.y]"); i = poe('Ana'); poe('Beto', 3, 1); poe('Lobo', 5, 5, 'animal')
        CHAMADO = "()=>new Promise(r=>{const u=M.app.Mu,f=u.fichas;const l=[];u.fichas=(g,o)=>{l.length=0;f(g,{...o,alvo:(c,q)=>{l.push(c);o.alvo(c,q)}})};u.acorda();setTimeout(()=>{u.fichas=f;u.acorda();r(l.length)},700)})"
        for z, quer in [(6, 1), (2, 1), (.3, 1), (.02, 1)]:
            js("([z,i])=>{const A=M.app,u=A.Mu;if(A.vista==='mesa')A.sai();const s=A.mapa.mundo.seres.find(q=>q.id===i);u.poeCam(s.x,s.y,z);u.acorda()}", [z, i]); espera(900); n = js(CHAMADO); ve(f'a {z} pixels por quadrado os personagens aparecem', n >= quer, n); foto(f'longe{z}')
        r = js("(()=>{const r=M.app.area();return [r.left+r.width/2,r.top+r.height/2]})()"); g.touchscreen.tap(*r) if toque else g.mouse.click(*r); g.wait_for_function("M.app.vista==='mesa'", timeout=20000); espera(1200); ve('um toque no token desce até ele', onde(i)['ve']); foto('desceu')
        js("()=>{const A=M.app,z=M.app.zMesa()*1.05,r=A.area(),p=M.aqui(A,A.mapa.mundo.seres[0]);A.vaiPara(A.prende({z,x:p.x-r.width/z/2,y:p.y-r.height/z/2}),0)}"); espera(600); foto('min')
    if 'pista' in so:
        mundo('cyberpunk'); js("M.app.Vi.para(true)"); mesa(PISTA, 14); g.wait_for_function("M.app.Vi.on()&&M.app.megalopole.Ca&&M.app.fichas.pista(...Object.values(M.aqui(M.app,{x:W0[0]+4,y:W0[1]})))", timeout=30000); js("()=>M.app.vaiPara(M.app.prende({...M.app.V,z:9}),0)"); espera(900)
        cl = js("()=>{const A=M.app,p=M.aqui(A,{x:W0[0]+5,y:W0[1]-4}),r=A.area(),z=A.fichas.pista(p.x,p.y);if(!z)return null;const q=A.Vi.ponto(p.x,p.y,z.z);return [r.left+q[0],r.top+q[1],z.z,p.x+A.mapa.ox-W0[0],z.a]}"); ve('a rodovia está à vista', bool(cl) and cl[2] > 15 and cl[4] > .5, cl)
        js("()=>{M.app.fichas.arma={s:{k:'personagem',n:'Na pista',s:'',t:1,c:'#7a4fc0',l:'a'}}}"); dedo('d', cl[0], cl[1]); dedo('m', cl[0] + 1, cl[1]); espera(60); dedo('u'); espera(600); i = js("M.app.fichas.sel"); q = onde(i); ve('tocar na pista põe o token em cima dela', q['al'] == 1 and abs(q['wx'] - cl[3]) < 1.2, [q['al'], q['wx'], cl[3]]); foto('pista')
        for _ in range(3): g.keyboard.press('ArrowDown'); espera(60)
        ve('andando pela pista ele continua em cima', onde(i)['al'] == 1); d = js("()=>{const A=M.app;for(let k=16;k<60;k++){const p=M.aqui(A,{x:W0[0]+k,y:W0[1]});if(!A.fichas.pista(p.x,p.y))return k}return 60}")
        for _ in range(int(d) + 6): g.keyboard.press('ArrowRight'); espera(25)
        ve('fora dela volta para a rua', onde(i)['al'] == 0, onde(i)); s = js("async i=>{const t=JSON.stringify(await M.app.empacota(M.app.mapa));return t.includes('\"seres\"')}", i); ve('o arquivo leva os tokens', s)
        js("()=>M.app.Vi.para(false)"); espera(900)
    if 'ficha' in so:
        im = js(FOTO); fi = lambda hp: json.dumps({'name': 'Teste da Silva', 'cls': 'Guerreiro', 'level': '5', 'race': 'Anão', 'ac': '17', 'hp': str(hp), 'hpMax': '44', 'hitDie': 'd10', 'photo': im, '_charId': 'c1'})
        js("([a,b])=>{localStorage.setItem('dndSheet',a);localStorage.setItem('dndChars',b);localStorage.setItem('rpgSheet',JSON.stringify({name:'Conserva',cls:'Lutador',level:'2',hp:'9',hpMax:'20',sp:'3',spMax:'5',attrs:{FOR:'1'},photo:'',_charId:'k1'}))}", [fi(31), json.dumps({'active': 'c1', 'list': [{'id': 'c1', 'name': 'Teste da Silva'}]})]); g.reload(); pronto()
        js("async()=>{M.app.E.tipo='habitado';await M.app.gera({cenario:'dnd',semente:'a1'})}"); pronto(); js("M.app.aba('fichas')"); espera(500); n = js("M.personagensDaqui().map(p=>[p.j,p.n,p.v,p.d,!!p.foto])"); ve('acha os personagens das duas fichas', n == [['dnd', 'Teste da Silva', [31, 44], 'Guerreiro 5 · CA 17', True], ['cons', 'Conserva', [9, 20], 'Lutador 2', False]], n)
        js("document.querySelector('.acervo button[title^=\"Guerreiro\"]').click()"); espera(400); r = js("(()=>{const r=M.app.area();return [r.left+r.width/2,r.top+r.height/2]})()"); dedo('d', *r); espera(30); dedo('u'); espera(600)
        s = js("(()=>{const s=M.app.mapa.seres.at(-1);return s&&[s.n,s.v,!!s.i,s.fi]})()"); ve('o toque põe o personagem com retrato e vida', bool(s) and s[0] == 'Teste da Silva' and s[1] == [31, 44] and s[2] and s[3]['id'] == 'c1', s); espera(300); foto('ficha')
        n = js("async()=>{const A=M.app,p=A.mapa.pecas.find(q=>M.comercio.tem(A.pac.por[q.p].familia));if(!p)return null;A.fichas.arma={s:{k:'npc',n:'Freguês',s:'',t:1,c:'#777777',l:'n'}};const r=A.area();A.vaiPara(A.prende({...A.V,x:p.x-r.width/A.V.z/2,y:p.y-r.height/A.V.z/2}),0);return [r.left+(p.x-A.V.x)*A.V.z,r.top+(p.y-A.V.y)*A.V.z]}"); dedo('d', *n); espera(40); dedo('u'); espera(700); ve('pôr em cima de uma loja não abre a loja', js("M.app.mapa.seres.at(-1).n") == 'Freguês' and not js("M.app.fichaLugar.aberta")); js("M.app.fichas.apaga(M.app.mapa.seres.at(-1).id)"); espera(300)
        # outra aba salva a ficha: a vida chega sozinha; o que mudou só no mapa fica se a vida da ficha não mudou
        o = cx.new_page(); o.goto('file:///' + os.path.abspath(__file__).replace('\\', '/')); o.evaluate("a=>localStorage.setItem('dndSheet',a)", fi(12)); espera(700); v = js("M.app.mapa.seres.at(-1).v"); ve('dano marcado na ficha chega ao token', v == [12, 44], v)
        js("(()=>{const m=M.app.mapa,s=m.seres.at(-1);M.mexe(M.app,[{m,a:s,d:{...s,v:[7,44]}}])})()"); o.evaluate("a=>localStorage.setItem('dndSheet',a)", fi(12).replace('"17"', '"18"')); espera(700); v = js("M.app.mapa.seres.at(-1).v"); ve('dano só do mapa não é apagado', v == [7, 44], v); ve('e a ficha não foi tocada', js("JSON.parse(localStorage.dndSheet).hp") == '12'); o.close()
        q = js("(()=>{const m=M.app.mapa;return m.seres.length})()"); js("M.app.fichas.escolhe(null)"); espera(200); js("document.querySelector('.acervo button.posto').click()"); espera(900); ve('quem já está no mapa não se repete', js("M.app.mapa.seres.length") == q and js("!!M.app.fichas.sel"))
        t = js("async()=>{const m=await M.app.desempacota(JSON.parse(JSON.stringify(await M.app.empacota(M.app.mapa))));const s=m.seres.at(-1);return [s.n,s.fi.id,s.v]}"); ve('o vínculo vai no arquivo do mapa', t == ['Teste da Silva', 'c1', [7, 44]], t)
        p = os.path.join(tempfile.mkdtemp(), 'personagem.json'); open(p, 'w', encoding='utf-8').write(fi(20).replace('"c1"', '"c9"').replace('Teste da Silva', 'Do arquivo')); g.set_input_files('#arquivo', p); espera(900); ve('abrir o arquivo da ficha já arma o personagem', js("M.app.fichas.arma&&M.app.fichas.arma.s.n") == 'Do arquivo'); foto('arquivo')
        js("()=>{for(const k of ['dndSheet','dndChars','rpgSheet'])localStorage.removeItem(k)}")
    ve('nenhum erro no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS {falhas}'); sys.exit(bool(falhas))
