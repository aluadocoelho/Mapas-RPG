"""Prova das fichas em cima e embaixo: plataforma e passarela da cidade nas copas, ponte, castelo por fora, e a entrada numa casa até o andar de cima.
Uso: python testes/pisos.py [copas|ponte|castelo|casa] [toque] [pasta das fotos]"""
import sys, os
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['copas', 'ponte', 'castelo', 'casa']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; toque = 'toque' in sys.argv; fotos = next((a for a in sys.argv[1:] if a not in PARTES + ['toque']), None); falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x if not ok or len(str(x)) < 90 else '', flush=True); ok or falhas.append(n)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    cx = b.new_context(viewport={'width': 412, 'height': 860}, has_touch=True, is_mobile=True, device_scale_factor=2) if toque else b.new_context(viewport={'width': 1400, 'height': 900}); g = cx.new_page(); js = g.evaluate; cdp = cx.new_cdp_session(g); espera = g.wait_for_timeout
    g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None)
    def foto(n):
        if fotos: espera(500); g.screenshot(path=os.path.join(fotos, ('cel_' if toque else '') + n + '.jpg'), type='jpeg', quality=85)
    def dedo(t, x=0, y=0):
        if toque: cdp.send('Input.dispatchTouchEvent', {'type': {'d': 'touchStart', 'm': 'touchMove', 'u': 'touchEnd'}[t], 'touchPoints': [] if t == 'u' else [{'x': x, 'y': y}]})
        elif t == 'd': g.mouse.move(x, y); g.mouse.down()
        elif t == 'm': g.mouse.move(x, y)
        else: g.mouse.up()
    def puxa(de, ate):
        dedo('d', *de)
        for i in range(1, 9): dedo('m', de[0] + (ate[0] - de[0]) * i / 8, de[1] + (ate[1] - de[1]) * i / 8); espera(16)
        dedo('u'); espera(500)
    def toca(q): dedo('d', *q); espera(40); dedo('u'); espera(400)
    # na tela: a ficha, ou um ponto do mapa (alto=1: em cima do piso de lá)
    tela = lambda x, y, alto=0: js("([X,Y,al])=>{const A=M.app,{x,y}=M.aqui(A,{x:X,y:Y}),r=A.area(),p=al&&A.fichas.pisos.em(x,y),q=A.Vi.on()?A.Vi.ponto(x,y,p?p.z:undefined):[(x-A.V.x)*A.V.z,(y-A.V.y)*A.V.z];return [r.left+q[0],r.top+q[1]]}", [x, y, alto])
    ser = lambda i: js("i=>{const A=M.app,s=A.fichas.acha(i),p=M.aqui(A,s),q=A.fichas.pisos.em(p.x,p.y);return {x:s.x,y:s.y,al:s.al||0,z:q&&+q.z.toFixed(2),n:q&&q.n}}", i)
    def pega(i): s = ser(i); q = tela(s['x'], s['y'], s['al']); return (q[0], q[1] - (6 if js("M.app.Vi.on()") else 0))
    poe = lambda n, x, y, al=0: js("([n,X,Y,al])=>{const F=M.app.fichas,{x,y}=M.aqui(M.app,{x:X,y:Y}),s=F.poe({k:'personagem',n,s:'',t:1,c:'#7a4fc0',l:'a'},{x,y,al});F.escolhe(null);return s.id}", [n, x, y, al])
    def mira(x, y, z=30): js("([X,Y,z])=>{const A=M.app,r=A.area(),{x,y}=M.aqui(A,{x:X,y:Y});A.vaiPara(A.prende({z,x:x-r.width/z/2,y:y-r.height/z/2}),0)}", [x, y, z]); espera(500); g.wait_for_function("([X,Y])=>{const A=M.app,m=A.mapa,p=M.aqui(A,{x:X,y:Y});return p.x>1&&p.y>1&&p.x<m.larg-1&&p.y<m.alt-1&&!A.mo.obras()}", arg=[x, y], timeout=60000)  # a janela da mesa anda atrás da vista: antes disso o ponto fica fora dela
    def inclina(on): js("on=>M.app.Vi.para(on)", on); g.wait_for_function("on=>on?M.app.Vi.on()&&M.app.Vi.pronta()&&!M.app.Vi.aguarda:!M.app.Vi.on()", arg=on, timeout=60000); espera(1200)
    def mundo(acha):
        g.goto(URL); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); js("()=>M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7',planeta:{continentes:7,gelo:true,relevo:true,cidades:2,mar:1}})})"); g.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=60000)
        js("f=>{const o=(0,eval)(f)(M.app.Mu.D.lugares);window.O=o;M.app.Mu.voa(o.x,o.y,M.app.Mu.zPara(24),200)}", acha); g.wait_for_function("M.app.vista==='mesa'&&!M.app.mo.obras()", timeout=90000); js("M.app.aba('fichas')"); espera(1500)

    if 'copas' in so:
        mundo("l=>l.filter(o=>o.terreno==='floresta').sort((a,b)=>a.k-b.k)[0]"); g.wait_for_function("M.app.mapa.terrenos&&M.app.mapa.terrenos.length&&!M.app.mo.obras()", timeout=60000)
        # uma plataforma de casa e o chão livre perto dela
        d = js("""()=>{const A=M.app,m=A.mapa,t=m.terrenos[0],P=A.fichas.pisos,l=m.pecas.filter(o=>/^deque_menor/.test(o.p)&&o.e>1).sort((a,b)=>Math.hypot(a.x-t.x,a.y-t.y)-Math.hypot(b.x-t.x,b.y-t.y));for(const o of l)for(let k=0;k<16;k++){const a=k*.393,x=Math.floor(o.x+Math.cos(a)*1.5)+.5,y=Math.floor(o.y+Math.sin(a)*1.5)+.5,X=Math.floor(o.x+Math.cos(a)*4.4)+.5,Y=Math.floor(o.y+Math.sin(a)*4.4)+.5;if(P.em(x,y)&&!P.em(X,Y)&&!P.em(X+.4,Y)&&!P.em(X-.4,Y)&&!P.em(X,Y+.4)&&!P.em(X,Y-.4)){const a=M.deLa(A,x,y),b=M.deLa(A,X,Y);return {x:a.x,y:a.y,X:b.x,Y:b.y}}}}"""); mira(d['x'], d['y']); js("M.copas.vai(1)"); espera(700)
        i = poe('Kirara', d['X'], d['Y']); ve('posta na grama fica no chão', ser(i)['al'] == 0, ser(i)); foto('copas_chao')
        puxa(pega(i), tela(d['x'], d['y'])); s = ser(i); ve('de cima, puxada para a plataforma ela sobe', s['al'] == 1 and s['n'] == 'a plataforma' and s['z'] > 2.5, s); foto('copas_cima')
        g.click('#desfaz'); espera(500); ve('desfazer devolve ao chão', ser(i)['al'] == 0, ser(i))
        inclina(True); js("M.copas.vai(1)"); espera(700); foto('copas_incl_antes'); puxa(pega(i), tela(d['x'], d['y'], 1)); s = ser(i); ve('inclinada, sobe do mesmo jeito', s['al'] == 1 and abs(s['x'] - d['x']) < 1.2 and abs(s['y'] - d['y']) < 1.2, [s, d]); foto('copas_incl')
        toca(pega(i)); t = js("(()=>{const c=document.querySelector('#travessia');return c.classList.contains('on')&&c.querySelector('.sim').textContent})()"); ve('tocar nela oferece descer', t == 'Descer ao chão', t); foto('copas_botao')
        g.click('#travessia .sim'); espera(500); ve('o botão desce no mesmo ponto', ser(i)['al'] == 0 and ser(i)['x'] == s['x'], ser(i)); foto('copas_embaixo'); toca(pega(i)); t = js("document.querySelector('#travessia .sim').textContent"); ve('e oferece subir', t == 'Subir na plataforma', t); g.click('#travessia .sim'); espera(400); ve('subiu', ser(i)['al'] == 1)
        if not toque:
            js("i=>M.app.fichas.escolhe(i)", i); g.keyboard.press('PageDown'); espera(200); a = ser(i)['al']; g.keyboard.press('PageUp'); espera(200); ve('PageDown e PageUp descem e sobem', a == 0 and ser(i)['al'] == 1, [a, ser(i)['al']])
            caiu = 0
            for k in ['ArrowRight'] * 9: g.keyboard.press(k); espera(60); caiu += ser(i)['al'] == 0
            ve('pelas setas não cai da beira', caiu == 0, ser(i)); foto('copas_beira')
        # numa passarela torta a grade cede e a ficha não cai
        q = js("""()=>{const A=M.app,m=A.mapa,P=A.fichas.pisos,l=m.pecas.filter(o=>/^passarela_[12]/.test(o.p));let n=0,ruim=[];for(const o of l){n++;const e=A.fichas.pousa({x:o.x,y:o.y},1,1);if(!e.al||Math.hypot(e.x-o.x,e.y-o.y)>1.1)ruim.push([o.x,o.y,e])}return [n,ruim.length,ruim.slice(0,2)]}"""); ve('em toda passarela a ficha para em pé', q[0] > 20 and q[1] == 0, q)
        inclina(False); js("M.copas.vai(2)"); espera(700); foto('copas_nivel_chao'); d2 = tela(d['X'], d['Y']); puxa(pega(i), d2); ve('com o chão à vista, ela pousa no chão', ser(i)['al'] == 0); puxa(pega(i), tela(d['x'], d['y'])); s = ser(i); ve('e passa por baixo da plataforma recolhida', s['al'] == 0 and abs(s['x'] - d['x']) < 1.2, s); js("M.copas.vai(1)"); espera(700); foto('copas_sombra')
        r = js("async()=>{const A=M.app,F=A.fichas,s=M.lar(A).seres[0];if(!s.al)F.troca(s);const t=await A.empacota(A.mapa),m=await A.desempacota(JSON.parse(JSON.stringify(t)));return (m.mundo||m).seres.map(q=>q.al||0)}"); ve('o arquivo guarda quem está em cima', r == [1], r)
    if 'ponte' in so:
        mundo("l=>l.filter(o=>o.terreno==='montanha').sort((a,b)=>a.k-b.k)[0]"); d = js("()=>{const A=M.app,o=A.mapa.pecas.filter(o=>o.p==='ponte_pedra')[0];return o&&M.deLa(A,o.x,o.y)}"); mira(d['x'], d['y'], 40); i = poe('Ponte', d['x'], d['y'], 1); s = ser(i); ve('na ponte de pedra fica no piso dela', s['al'] == 1 and s['n'] == 'a ponte', s); inclina(True); foto('ponte')
        t = js("()=>M.app.fichas.degrau(M.app.fichas.acha(M.lar(M.app).seres[0].id))"); ve('ponte baixa não pergunta nada', t is None, t)
        if not toque: js("i=>M.app.fichas.escolhe(i)", i); v = []; [(g.keyboard.press('ArrowRight'), espera(80), v.append(ser(i)['al'])) for _ in range(5)]; ve('andando, sai da ponte para a rua sozinha', v[-1] == 0 and ser(i)['x'] > d['x'] + 4, [v, ser(i)]); v = []; [(g.keyboard.press('ArrowLeft'), espera(80), v.append(ser(i)['al'])) for _ in range(5)]; ve('e volta a subir nela', 1 in v, v)
    if 'castelo' in so:
        mundo("l=>l.filter(o=>o.k===0&&!o.terreno)[0]"); d = js("()=>{const A=M.app,l=M.fora.lista(A.mapa);if(!l.length)return null;const o=l[0];return {x:o.p.x,y:o.p.y,l:o.p.l,a:o.p.a,g:o.p.g}}"); ve('há um castelo fechado à vista', bool(d), d)
        t = js("""()=>{const A=M.app,o=M.fora.lista(A.mapa)[0],P=A.fichas.pisos,w=(u,v)=>{const x=u-o.p.l/2,y=v-o.p.a/2;return [o.p.x+o.c*x-o.s*y,o.p.y+o.s*x+o.c*y]},de=p=>{const q=M.deLa(A,...p);return [q.x,q.y]};const r={};for(let v=0;v<o.p.a;v+=.5)for(let u=0;u<o.p.l;u+=.5){const [x,y]=w(u,v),q=P.em(x,y);if(q){const k=(q.z-o.z).toFixed(1);(r[k]=r[k]||[]).push([x,y])}}const l=Object.entries(r).sort((a,b)=>b[1].length-a[1].length);return l.slice(0,6).map(([k,p])=>[+k,p.length,de(p[p.length>>1])])}"""); print('alturas', t); ve('o castelo tem muralha e torre onde pisar', len(t) > 2)
        baixo = min((q for q in t if q[0] > 1.5), key=lambda q: q[0]); mira(baixo[2][0], baixo[2][1], 26); t0 = js("()=>{const t=performance.now();for(let k=0;k<200;k++)M.app.fichas.pisos.em(M.app.mapa.larg/2+k*.1,M.app.mapa.alt/2);return performance.now()-t}"); ve('perguntar o piso é barato', t0 < 40, round(t0, 1))
        i = poe('Vigia', baixo[2][0], baixo[2][1], 1); ve('fica em cima da muralha', ser(i)['al'] == 1 and ser(i)['n'] == 'o castelo', ser(i)); foto('castelo_cima'); inclina(True); foto('castelo_incl')
    if 'casa' in so:
        mundo("l=>l.filter(o=>o.k===1&&!o.terreno)[0]"); d = js("()=>{const A=M.app,m=A.mapa,P=A.mo.pecas(),o=m.pecas.filter(o=>/taverna|estalagem/.test(o.p)&&M.receitaCasa(m,o,P)).sort((a,b)=>Math.hypot(a.x-m.larg/2,a.y-m.alt/2)-Math.hypot(b.x-m.larg/2,b.y-m.alt/2))[0];return M.deLa(A,o.x,o.y)}"); mira(d['x'], d['y'], 40)
        i = poe('Kirara', d['x'], d['y']); s = ser(i); ve('posta numa casa fechada fica do lado de dentro', js("i=>{const A=M.app,p=M.aqui(A,A.fichas.acha(i));return !!A.fichas.pisos.casa(p.x,p.y)}", i) and not s['al'], s); foto('casa_fechada')
        toca(pega(i)); t = js("(()=>{const c=document.querySelector('#travessia');return c.classList.contains('on')&&c.querySelector('.sim').textContent})()"); ve('tocar nela oferece ver a casa por dentro', t == 'Ver a casa por dentro', t); g.click('#travessia .sim'); espera(1800); ve('o telhado saiu e a ficha ficou no lugar', not js("i=>{const A=M.app,p=M.aqui(A,A.fichas.acha(i));return !!A.fichas.pisos.casa(p.x,p.y)}", i) and ser(i)['x'] == s['x'])
        e = js("d=>{const A=M.app,q=M.aqui(A,d),o=A.mapa.portais.filter(o=>o.la&&o.la.z>0&&Math.hypot(o.x-q.x,o.y-q.y)<8)[0];return o&&M.deLa(A,o.x,o.y)}", d); puxa(pega(i), tela(e['x'], e['y'])); t = js("document.querySelector('#travessia.on .sim')&&document.querySelector('#travessia .sim').textContent"); ve('na escada oferece subir', bool(t) and t.startswith('Subir para'), t); g.click('#travessia .sim'); espera(2000); ve('e sobe junto com a vista', js("[M.app.mapa.z,M.app.mapa.seres.map(s=>s.n)]") == [1, ['Kirara']]); foto('casa_quartos')
    ve('nenhum erro no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS {falhas}'); sys.exit(bool(falhas))
