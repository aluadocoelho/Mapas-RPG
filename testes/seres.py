"""Prova das fichas: pôr, arrastar, desfazer, duplicar, retrato, ocultar, vida, marcas, grade, mundo, inclinada e celular.
Uso: python testes/seres.py [mesa|ficha|inclina|mundo|celular] [pasta das fotos]. Sem parte, roda todas."""
import os, sys, base64
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['mesa', 'ficha', 'inclina', 'mundo', 'celular']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; fotos = next((a for a in sys.argv[1:] if a not in PARTES), None); falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra if not ok or isinstance(extra, str) else '', flush=True); ok or falhas.append(nome)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
# um quadro de teste desenhado na hora: metade azul, metade laranja
RETRATO = "()=>{const c=document.createElement('canvas');c.width=640;c.height=900;const g=c.getContext('2d');g.fillStyle='#2a5fae';g.fillRect(0,0,640,900);g.fillStyle='#f2a35b';g.beginPath();g.arc(320,330,190,0,7);g.fill();g.fillStyle='#20140c';g.fillRect(240,290,40,40);g.fillRect(360,290,40,40);return c.toDataURL('image/png').split(',')[1]}"
# espera a câmera parar de descer: com a máquina cheia isso passa de dois segundos e meio
ASSENTA = '''() => new Promise(r => { let u = '', n = 0; const t0 = performance.now(), v = () => { const A = M.app; try { const q = A.Vi.on() ? A.Vi.ponto(5, 5).map(k => k.toFixed(1)).join() : ''; const ar = A.area(), e = document.elementFromPoint(ar.left + ar.width / 2, ar.top + ar.height / 2), k = q && (a => Math.hypot(a[1][0] - a[0][0], a[1][1] - a[0][1]) / Math.hypot(a[2][0] - a[0][0], a[2][1] - a[0][1]))([A.Vi.ponto(5, 5), A.Vi.ponto(5, 6), A.Vi.ponto(6, 5)]); n = q && q === u && !A.Vi.aguarda && e && e.id === 'tela' && Math.abs(k - 1) > .03 ? n + 1 : 0; u = q; n > 12 || performance.now() - t0 > 25000 ? r(1) : setTimeout(v, 40); } catch (e) { performance.now() - t0 > 25000 ? r(0) : setTimeout(v, 100); } }; v(); })'''
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def abre(cel=False):
        global g, js, c
        op = dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True) if cel else dict(viewport={'width': 1440, 'height': 900})
        c = b.new_context(accept_downloads=True, **op); g = c.new_page(); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto(URL); js = g.evaluate; pronto()
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=30000)
    def espera(n=320): g.wait_for_timeout(n)
    def foto(n):
        if fotos: espera(350); g.screenshot(path=os.path.join(fotos, n + '.png'))
    def mapa(cen='dnd', tipo='habitado', sem='a1'): js("async([c,t,s])=>{M.app.E.tipo=t;await M.app.gera({cenario:c,semente:s})}", [cen, tipo, sem]); pronto(); espera(450)
    def perto(z): js("z=>{const V=M.app.V,r=M.app.area();V.x+=r.width/V.z/2-r.width/z/2;V.y+=r.height/V.z/2-r.height/z/2;V.z=z;M.app.prende();M.app.pede()}", z); espera(120)
    # do quadrado do mapa para o pixel da página
    def px(x, y): return js("([x,y])=>{const r=M.app.area(),V=M.app.V;if(M.app.Vi.on()){const p=M.app.Vi.ponto(x,y);return [r.left+p[0],r.top+p[1]]}return [r.left+(x-V.x)*V.z,r.top+(y-V.y)*V.z]}", [x, y])
    meio = lambda: js("(()=>{const r=M.app.area(),V=M.app.V;return [Math.floor(V.x+r.width/V.z/2)+.5,Math.floor(V.y+r.height/V.z/2)+.5]})()")
    def poe(grupo, nome, x, y, i=0):
        if js('!!(M.app.fichas.sel||M.app.fichas.selP)'): g.keyboard.press('Escape'); espera(40)
        g.click(f'[data-tela=fichas] .grupos button:has-text("{grupo}")'); g.click(f'.acervo button:text-is("{nome}")'); g.mouse.click(*px(x, y)); espera(60)
    def arrasta(de, ate, solta=True):
        a, d = px(*de), px(*ate); g.mouse.move(*a); g.mouse.down(); g.mouse.move((a[0] + d[0]) / 2, (a[1] + d[1]) / 2, steps=5); g.mouse.move(*d, steps=5)
        if solta: g.mouse.up(); espera(260)
    S = lambda n: js("n=>{const s=M.app.mapa.seres.find(q=>q.n===n);return s?[s.x,s.y]:null}", n); N = lambda: js('M.app.mapa.seres.map(s=>s.n)')

    if 'mesa' in so:
        abre(); mapa(); g.click('[data-aba=fichas]'); perto(46); X, Y = meio(); poe('Monstros', 'Goblin', X + .2, Y - .3); ve('põe com clique, no meio do quadrado', S('Goblin') == [X, Y], [S('Goblin'), X, Y]); ve('ficha nova fica escolhida', js('M.app.fichas.sel') == js('M.app.mapa.seres[0].id'))
        poe('Monstros', 'Goblin', X + 2, Y); ve('segundo goblin ganha número', N() == ['Goblin', 'Goblin 2'], N()); poe('Monstros', 'Ogro', X - 4.1, Y + .9); s = S('Ogro'); ve('ficha de 2 cai no cruzamento', s and s[0] % 1 == 0 and s[1] % 1 == 0, s); poe('Animais', 'Corvo', X, Y - 3); s = S('Corvo'); ve('miúdo cai em meio quadrado', s and s[0] % .5 == .25, s)
        g.keyboard.press('Escape'); g.click('[data-tela=fichas] .grupos button:has-text("Personagens")'); q = g.locator('.acervo button:text-is("Mago")').bounding_box(); d = px(X - 3, Y - 2); g.mouse.move(q['x'] + 30, q['y'] + 30); g.mouse.down(); g.mouse.move(q['x'] + 80, q['y'] + 40, steps=4); foto('mesa_puxando'); g.mouse.move(*d, steps=8); g.mouse.up(); espera(); ve('põe puxando do acervo', S('Mago') == [X - 3, Y - 2], S('Mago'))
        n = js('M.app.H.pode()'); arrasta((X, Y), (X + 3.2, Y + 2.1), False); espera(80); foto('mesa_arrasto'); g.mouse.up(); espera(); ve('arrasta e encaixa', S('Goblin') == [X + 3, Y + 2], S('Goblin')); g.keyboard.press('Control+z'); espera(); ve('desfaz o arrasto num passo', S('Goblin') == [X, Y], S('Goblin')); g.keyboard.press('Control+y'); espera(); ve('refaz', S('Goblin') == [X + 3, Y + 2], S('Goblin')); g.keyboard.press('Control+z'); espera()
        a = {'x': X, 'y': Y}; ve('diagonal conta como no livro', js("a=>M.passos(M.app,a,{x:a.x+3,y:a.y+2})", a) == 3); ve('distância em quadrados e metros', js("M.distTexto(M.app,6)") == '6 quadrados, 9 m')
        g.mouse.click(*px(X, Y)); espera(80); g.keyboard.press('ArrowRight'); espera(); ve('seta anda um quadrado', S('Goblin') == [X + 1, Y]); g.keyboard.press('d'); espera(); ve('D duplica com o número certo e ao lado', 'Goblin 3' in N() and S('Goblin 3') != S('Goblin'), N()); g.keyboard.press('Delete'); espera(); ve('Delete apaga', 'Goblin 3' not in N()); g.keyboard.press('Control+z'); espera(); ve('desfaz o apagar', 'Goblin 3' in N())
        g.keyboard.press('Escape'); espera(60); g.click('[data-tela=fichas] .grupos button:has-text("Animais")'); g.click('.acervo button:text-is("Rato")'); k = len(N()); g.keyboard.down('Shift')
        for i in range(3): g.mouse.click(*px(X - 6 + i, Y + 4)); espera(60)
        g.keyboard.up('Shift'); g.keyboard.press('Escape'); espera(60); ve('Shift põe vários', len(N()) == k + 3 and N()[-1] == 'Rato 3', N())
        ve('dado estranho não trava o desenho', js("()=>{const m=M.app.mapa,s=m.seres,p=m.portais;m.seres=s.concat(M.limpaSer({id:'z',s:'constructor',m:['toString','caido'],x:3,y:3}));m.portais=[M.limpaPortal({id:'y',k:'constructor',x:5,y:5,t:2})];const c=document.createElement('canvas').getContext('2d');try{for(const q of M.app.partes())q.desenha&&q.desenha(c,{T:(x,y)=>[x*40,y*40],z:40,k:1});return true}catch(e){return String(e)}finally{m.seres=s;m.portais=p}}") is True)
        v0 = js('[M.app.V.x,M.app.V.y]'); arrasta((X + 6.5, Y - 4.5), (X + 5, Y - 4)); ve('arrastar o vazio passeia', js('[M.app.V.x,M.app.V.y]') != v0); g.mouse.click(*px(X + 6.5, Y - 4.5)); espera(80); ve('clique no vazio desmarca', js('M.app.fichas.sel') is None); foto('mesa_lista')
        ve('lista mostra todos', g.locator('.elenco button').count() == len(N())); js("()=>{M.app.V.x=0;M.app.V.y=0;M.app.V.z=70;M.app.prende();M.app.pede()}"); espera(80); g.click('.elenco button:has-text("Mago")'); espera(500); p = px(*S('Mago')); ve('a lista leva até a ficha', 320 < p[0] < 1440 and 0 < p[1] < 900 and js('M.app.fichas.sel') == js("M.app.mapa.seres.find(s=>s.n==='Mago').id"), p)
        # hexagonal
        js("()=>{M.app.E.grade=2;M.app.pede()}"); e = js("()=>{const p=M.encaixa(M.app,10.3,7.9,1),m=M.app.mapa,X=p.x+m.ox,Y=(p.y+m.oy)/Math.sqrt(3);return [X%1,Y%1]}"); ve('encaixa no hexágono', (abs(e[0]) < 1e-6 and min(abs(e[1]), 1 - abs(e[1])) < 1e-6) or (abs(e[0] - .5) < 1e-6 and abs(e[1] - .5) < 1e-6), e); ve('hexágonos vizinhos distam 1', js("(()=>{const p=M.encaixa(M.app,10.3,7.9,1);return [M.passos(M.app,p,{x:p.x+1,y:p.y}),M.passos(M.app,p,{x:p.x+.5,y:p.y+Math.sqrt(3)/2}),M.passos(M.app,p,{x:p.x+3,y:p.y})]})()") == [1, 1, 3]); js("()=>{M.app.E.grade=1;M.app.pede()}")
        # outras abas não mudam
        n = len(N()); g.click('[data-aba=pintar]'); espera(200); s = S('Mago'); arrasta(s, (s[0] + 2, s[1])); ve('em Pintar a ficha não se mexe', S('Mago') == s and len(N()) == n)
        # 200 fichas
        js("()=>{const A=M.app,m=A.mapa,l=Object.values(M.ACERVO.dnd).flat();m.seres=Array.from({length:200},(_,i)=>{const q=l[i%l.length];return M.limpaSer({id:'t'+i,k:'monstro',n:q.n,s:q.s,c:q.c,t:q.t,x:1.5+i%20*(m.larg-3)/20,y:1.5+Math.floor(i/20)*(m.alt-3)/10,l:'ain'[i%3],v:[i%9,8]})});A.trocaMapa(m)}"); g.click('[data-aba=fichas]'); js('M.app.inteiro(0)'); espera(700); foto('mesa_200')
        r = js("async()=>{const c=document.querySelector('#guia')||document.createElement('canvas'),k=[];for(const z of [M.app.V.z,46,90]){M.app.V.z=z;M.app.pede();await new Promise(q=>setTimeout(q,400));const p=M.app.partes(),cv=document.createElement('canvas');cv.width=1120;cv.height=900;const g=cv.getContext('2d'),V=M.app.V,d={T:(x,y)=>[(x-V.x)*V.z,(y-V.y)*V.z],z:V.z,k:1};for(const q of p)q.desenha&&q.desenha(g,d);const l=[];for(let i=0;i<41;i++){const t=performance.now();for(const q of p)q.desenha&&q.desenha(g,d);l.push(performance.now()-t)}l.sort((a,b)=>a-b);k.push(+l[20].toFixed(2))}return k}"); ve('200 fichas em menos de 6 ms por quadro', max(r) < 6, str(r)); js('M.app.fichas.sel=null'); c.close()

    if 'ficha' in so:
        abre(); mapa(); g.click('[data-aba=fichas]'); perto(56); X, Y = meio(); poe('Personagens', 'Guerreira', X, Y); espera(200); A = "M.app.mapa.seres.find(s=>s.id===M.app.fichas.sel)"; n = js('M.app.H.pode()')
        g.fill('.retrato input', 'Dona Brasa'); g.locator('.retrato input').blur(); ve('muda o nome', js(A + '.n') == 'Dona Brasa'); g.fill('.vida [aria-label="Vida total"]', '24'); g.locator('.vida [aria-label="Vida total"]').press('Enter'); ve('vida total enche a atual', js(A + '.v') == [24, 24], js(A + '.v')); g.fill('.vida [aria-label="Vida atual"]', '9'); g.click('.marcas [data-m=envenenado]'); ve('clicar em outra coisa guarda a vida e a marca juntas', js(f'[{A}.v[0],{A}.m]') == [9, ['envenenado']], js(f'[{A}.v,{A}.m]')); g.click('.marcas [data-m=queimando]'); g.click('.vida button >> nth=0'); ve('menos tira 1', js(A + '.v[0]') == 8)
        g.fill('[data-tela=fichas] textarea', 'Guarda a chave do porão.'); g.click('.lados button:has-text("Neutro")'); ve('nota e lado', js(f'[{A}.nota,{A}.l]') == ['Guarda a chave do porão.', 'n']); g.click('[data-tela=fichas] .trio button:text-is("Grande")'); ve('tamanho reencaixa', js(f'[{A}.t,{A}.x%1]') == [2, 0], js(f'[{A}.t,{A}.x]')); r = g.locator('[data-tela=fichas] .linha input'); r.focus(); r.press('ArrowRight'); r.press('ArrowRight'); r.press('ArrowRight'); r.blur(); ve('olha para um lado', abs(js(A + '.g') - .785) < .01, js(A + '.g'))
        ve('anda com a seta no controle sem mexer na ficha', js(A + '.x%1') == 0); foto('ficha_editor'); dado = base64.b64decode(js(RETRATO)); f = os.path.join(os.environ.get('TEMP', '.'), 'prova-retrato.png'); open(f, 'wb').write(dado)
        with g.expect_file_chooser() as fc: g.click('.ligas button:has-text("Usar imagem")')
        fc.value.set_files(f); g.wait_for_function(A + '.i'); i = js(A + '.i'); t = js("async s=>{const i=new Image();i.src=s;await i.decode();return [i.width,i.height]}", i); ve('retrato reduzido', t == [256, 256] and len(i) < 60000, f'{t} {len(i) // 1024} KB'); foto('ficha_retrato')
        # soltar um arquivo no vazio cria uma ficha, sem abrir como mapa
        p = px(X + 4, Y - 2); js("([d,x,y])=>{const b=Uint8Array.from(atob(d),c=>c.charCodeAt(0)),t=new DataTransfer();t.items.add(new File([b],'Seu Zé.png',{type:'image/png'}));document.elementFromPoint(x,y).dispatchEvent(new DragEvent('drop',{dataTransfer:t,clientX:x,clientY:y,bubbles:true,cancelable:true}))}", [base64.b64encode(dado).decode(), *p]); g.wait_for_function("M.app.mapa.seres.length===2"); espera(300); ve('imagem solta no mapa vira ficha', 'Seu Zé' in N() and S('Seu Zé') == [X + 4, Y - 2], [N(), S('Seu Zé')])
        # ocultar: some da imagem, fica na mesa
        def pixel(): return js("""async()=>{const A=M.app,s=A.mapa.seres.find(q=>q.n==='Seu Zé'),c=document.createElement('canvas');c.width=c.height=80;const g=c.getContext('2d');for(const p of A.partes())p.desenha&&p.desenha(g,{T:(x,y)=>[(x-s.x)*60+40,(y-s.y)*60+40],z:60,k:1,foto:true});return g.getImageData(40,40,1,1).data[3]}""")
        ve('sai na imagem', pixel() == 255, pixel()); g.click('.acoes button:has-text("Ocultar")'); ve('oculta não sai na imagem', js(A + '.oc') == 1 and pixel() == 0); espera(200); foto('ficha_oculta'); g.click('.acoes button:has-text("Mostrar")'); ve('mostrar de volta', pixel() == 255 and not js(A + '.oc')); js("()=>{M.app.fichas.P.sai=false}"); ve('opção tira as fichas da imagem', pixel() == 0); js("()=>{M.app.fichas.P.sai=true}")
        n0 = js('JSON.stringify(M.app.mapa.seres.map(s=>Object.entries(s).sort()))'); r = js("async()=>{const j=JSON.parse(JSON.stringify(await M.empacota(M.app.mapa))),n=await M.desempacota(j);return JSON.stringify(n.seres.map(s=>Object.entries(s).sort()))}"); ve('salva e abre igual', r == n0, [r[:300], n0[:300]] if r != n0 else '')
        g.keyboard.press('Escape'); espera(80); k = 0
        while js('M.app.H.pode()[0]') and k < 60: g.keyboard.press('Control+z'); g.wait_for_timeout(30); k += 1
        ve('desfaz tudo até o mapa limpo', N() == [], f'{k} passos'); c.close()

    if 'inclina' in so:
        abre(); mapa(); g.click('[data-aba=fichas]'); perto(46); X, Y = meio()
        for a in [('Personagens', 'Guerreira', X - 4, Y), ('Personagens', 'Mago', X - 5, Y + 2), ('Monstros', 'Goblin', X - 1, Y + 1), ('Monstros', 'Dragão adulto', X + 4, Y - 1), ('Monstros', 'Ogro', X + 1, Y + 4)]: poe(*a)
        g.keyboard.press('Escape'); g.click('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()'); js(ASSENTA); espera(150); ve('ligou a inclinada', js('M.app.Vi.on()')); foto('inclina_1'); p = js("n=>{const s=M.app.mapa.seres.find(q=>q.n===n),r=M.app.area(),q=M.app.Vi.ponto(s.x,s.y);return [r.left+q[0],r.top+q[1]]}", 'Goblin')
        g.mouse.move(p[0], p[1] - 12); g.mouse.down(); g.mouse.move(p[0] + 60, p[1] - 6, steps=4); g.mouse.move(p[0] + 130, p[1] + 10, steps=6); espera(100); foto('inclina_2'); s = S('Goblin'); g.mouse.up(); espera(); ve('arrasta na inclinada', S('Goblin') != s and S('Goblin')[0] % 1 == .5, [s, S('Goblin')]); g.keyboard.press('Control+z'); espera(); ve('desfaz na inclinada', S('Goblin') == s); g.click('#olhar [data-v=cima]') if g.locator('#olhar [data-v=cima]').count() else js('M.app.Vi.quer=false'); c.close()

    if 'mundo' in so:
        abre(); js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})}"); pronto(); g.click('[data-aba=fichas]'); espera(200); ve('de longe avisa que é preciso chegar perto', g.locator('.acervo').count() == 0); js("async()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);await M.app.Mu.voa(L.x+30,L.y,M.app.Mu.zPara(30),200)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=30000); espera(500)
        X, Y = meio(); poe('Monstros', 'Orc', X, Y); W = lambda: js("(()=>{const m=M.app.mapa,s=m.mundo.seres[0];return s&&[s.n,s.x,s.y,m.seres.length]})()"); w = W(); ve('põe no mundo', w and w[0] == 'Orc' and w[3] == 1, w); foto('mundo_ficha'); arrasta((X, Y), (X + 2, Y + 1)); v = W(); ve('arrasta no mundo', v[1] - w[1] == 2 and v[2] - w[2] == 1, [w, v]); g.keyboard.press('Control+z'); espera(500); ve('desfaz no mundo', W() == w, W()); js('M.app.V.x+=45'); js('M.app.pede()'); espera(2600); g.keyboard.press('Control+y'); espera(2500); ve('refaz e a câmera vai até lá', W()[1] == v[1] and js("M.seVe(M.app,M.app.mapa.mundo,M.app.mapa.mundo.seres[0])"), W())
        r = js("async()=>{const d=await M.desempacotaMundo(JSON.parse(JSON.stringify(await M.empacotaMundo(M.app.mapa.mundo))));return d.seres.map(s=>s.n)}"); ve('mundo salva e abre com a ficha', r == ['Orc'], r); c.close()

    if 'celular' in so:
        abre(True); mapa(); cdp = c.new_cdp_session(g); g.tap('[data-aba=fichas]'); espera(500); foto('cel_acervo'); perto(40); X, Y = meio(); toque = lambda t, pts: cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': p[0], 'y': p[1], 'id': i} for i, p in enumerate(pts)]})
        def dedo(a, z, n=8, solta=True):
            toque('touchStart', [a]); espera(40)
            for i in range(1, n + 1): toque('touchMove', [[a[0] + (z[0] - a[0]) * i / n, a[1] + (z[1] - a[1]) * i / n]]); espera(12)
            if solta: toque('touchEnd', []); espera(300)
        g.tap('.acervo button:text-is("Mago")'); espera(100); g.touchscreen.tap(*px(X, Y - 2)); espera(300); ve('toca no acervo e no mapa', S('Mago') == [X, Y - 2], S('Mago')); foto('cel_ficha'); dedo(px(X, Y - 2), px(X + 2, Y)); ve('um dedo arrasta a ficha', S('Mago') == [X + 2, Y], S('Mago'))
        g.locator('[data-tela=fichas] .volta').tap(); espera(200); q = g.locator('.acervo button:text-is("Guerreira")'); q.evaluate("b=>{b.parentElement.scrollLeft=b.offsetLeft-60}"); espera(200); q = q.bounding_box(); dedo([q['x'] + 30, q['y'] + 30], px(X - 2, Y - 3), 14); ve('puxa do acervo para o mapa', S('Guerreira') == [X - 2, Y - 3], [S('Guerreira'), N()])
        s = S('Mago'); v = js('[M.app.V.x,M.app.V.y]'); a = px(*s); d = [a[0] - 60, a[1] - 60]; toque('touchStart', [a]); espera(30); toque('touchStart', [a, d]); espera(30)
        for i in range(1, 9): toque('touchMove', [[a[0] - i * 6, a[1] - i * 5], [d[0] - i * 6, d[1] - i * 5]]); espera(14)
        toque('touchEnd', []); espera(300); ve('dois dedos passeiam sem levar a ficha', S('Mago') == s and js('[M.app.V.x,M.app.V.y]') != v, [S('Mago'), s]); c.close()
    b.close()
print('erros:', erros[:4] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
