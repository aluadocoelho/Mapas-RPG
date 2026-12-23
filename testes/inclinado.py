"""Prova da vista inclinada no editor.  python testes/inclinado.py <pinta|move|guarda|mundo|desliza|celular|cenarios> [pasta das fotos] [--cen dnd]
Cada parte leva menos de um minuto e pode rodar ao lado das outras."""
import sys, time
from playwright.sync_api import sync_playwright
PARTE = sys.argv[1]; FOTOS = next((a for a in sys.argv[2:] if not a.startswith('--') and sys.argv[sys.argv.index(a) - 1] != '--cen'), None); CEN = sys.argv[sys.argv.index('--cen') + 1] if '--cen' in sys.argv else 'dnd'
falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra); ok or falhas.append(nome)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); cel = PARTE == 'celular'
    c = b.new_context(accept_downloads=True, **(dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2, has_touch=True, is_mobile=True) if cel else dict(viewport={'width': 1440, 'height': 900}))); g = c.new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400]))
    g.goto('file:///E:/github/Mapas-RPG/index.html'.replace('E:/github/Mapas-RPG', __import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__), '..')).replace('\\', '/')))
    js = g.evaluate; pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=30000); foto = lambda n: FOTOS and g.screenshot(path=f'{FOTOS}/inc_{n}.jpg', type='jpeg', quality=86); espera = g.wait_for_timeout
    gera = lambda tipo, sem='a1', cen=CEN, amb='': (js("async([c,t,s,a])=>{const A=M.app;A.E.tipo=t;A.E.ambiente=a;await A.gera({cenario:c,semente:s})}", [cen, tipo, sem, amb]), pronto())
    def inclina(): g.click('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()&&Math.abs(M.app.Vi.C.i-M.app.Vi.A.i)<1e-4&&M.app.Vi.C.i>.5', timeout=20000); espera(250)
    def deita(): g.click('#olhar [data-v=cima]'); g.wait_for_function('!M.app.Vi.on()', timeout=8000); espera(250)
    na = lambda x, y: js("([x,y])=>{const r=document.querySelector('#palco').getBoundingClientRect(),p=M.app.Vi.on()?M.app.Vi.ponto(x,y):[(x-M.app.V.x)*M.app.V.z,(y-M.app.V.y)*M.app.V.z];return [r.left+p[0],r.top+p[1]]}", [x, y])
    pronto()
    if PARTE == 'pinta':
        gera('aberto', 'a3'); inclina(); g.click('#abas [data-aba=pintar]'); m = js('[M.app.mapa.larg/2,M.app.mapa.alt/2]')
        p = na(*m); q = js('p=>M.app.Vi.chao(p[0],p[1])', p); ve('o cursor acha o mesmo ponto do chão', abs(q['x'] - m[0]) < .12 and abs(q['y'] - m[1]) < .12, q)
        alt = lambda: js('M.alturaEm(M.app.mapa,%f,%f)' % tuple(m)); a0 = alt(); g.mouse.move(*p); g.mouse.down(); espera(700); foto('pinta'); g.mouse.up(); espera(400); a1 = alt(); ve('montanha sobe onde o cursor está', a1 > a0 + .25, f'{a0:.2f} -> {a1:.2f}')
        ch = 'M.app.Vi.motor.chao(%f,%f)' % tuple(m); h0 = js(ch); js('()=>{M.app.mo.mapa(M.app.mapa);M.app.Vi.motor.sinc()}'); h1 = js(ch); ve('a malha acompanha', h0 > .2 and abs(h0 - h1) < .02, f'{h0:.2f}, do zero {h1:.2f}')
        g.keyboard.press('Control+z'); espera(500); ve('desfazer', abs(alt() - a0) < .01); ve('a malha também desfaz', js('M.app.Vi.motor.falta') is False)
        g.evaluate("document.querySelector('#ferramentas [data-v=agua]').click()"); a = na(m[0] - 6, m[1] + 4); z = na(m[0] + 5, m[1] + 6); g.mouse.move(*a); g.mouse.down(); g.mouse.move(*z, steps=14); g.mouse.up(); espera(500); ve('rio pintado inclinado', js("M.canalEm(M.app.mapa,'agua',%f,%f)" % (m[0], m[1] + 5.1)) > .4); foto('rio')
        g.evaluate("document.querySelector('#ferramentas [data-v=sala]').click()"); a = na(m[0] - 9, m[1] - 5); z = na(m[0] - 3, m[1] - 1); n = js('M.app.mapa.paredes.length'); g.mouse.move(*a); g.mouse.down(); g.mouse.move(*z, steps=8); espera(80); foto('sala_guia'); g.mouse.up(); espera(500); ve('sala feita inclinada', js('M.app.mapa.paredes.length') > n, js('M.app.mapa.paredes.length')); foto('sala')
        t = js("""async()=>{const A=M.app,V=A.Vi,r=[];for(let i=0;i<24;i++){V.C.g+=.03;const t=performance.now();A.desenha();const gl=A.mo.gl,p=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,p);r.push(performance.now()-t);await new Promise(q=>requestAnimationFrame(q))}r.sort((a,b)=>a-b);return [r[12],r[22]]}"""); ve('quadro inclinado leve', t[0] < 24, f'{t[0]:.1f} ms, pior {t[1]:.1f}')
        deita(); foto('pinta_cima'); ve('voltou para cima', js('M.app.Vi.C.i') == 0)
    elif PARTE == 'move':
        gera('habitado'); inclina(); g.click('#abas [data-aba=pintar]'); g.evaluate("document.querySelector('#ferramentas [data-v=mover]').click()"); o = js("(()=>{const A=M.app,o=A.mapa.pecas.find(q=>/^capela/.test(q.p))||A.mapa.pecas.find(q=>/^casa/.test(q.p));return [o.x,o.y,A.pac.por[o.p].altura*o.e,o.p,A.mapa.pecas.indexOf(o)]})()")
        topo = js("([x,y,h])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.Vi,p=V.ponto(x,y,V.motor.chao(x,y)+h*.8);return [r.left+p[0],r.top+p[1]]}", o[:3]); g.mouse.move(*topo); g.mouse.down(); espera(60); foto('escolhe'); g.mouse.move(topo[0] + 70, topo[1] + 30, steps=10); espera(80); g.mouse.up(); espera(300); n = js(f'(o=>[o.p,o.x,o.y])(M.app.mapa.pecas[{o[4]}])'); ve('pega a construção pelo telhado e arrasta', n[0] == o[3] and abs(n[1] - o[0]) + abs(n[2] - o[1]) > 1.5, n); foto('moveu')
        g.keyboard.press('Control+z'); espera(300); n = js(f'(o=>[o.x,o.y])(M.app.mapa.pecas[{o[4]}])'); ve('desfaz o arrasto', abs(n[0] - o[0]) < .01)
        g.evaluate("document.querySelector('#ferramentas [data-v=pecas]').click()"); espera(400); p = na(6, 20); k = js('M.app.mapa.pecas.length'); g.mouse.move(*p); espera(200); foto('fantasma'); g.mouse.down(); g.mouse.up(); espera(200); ve('põe peça nova', js('M.app.mapa.pecas.length') == k + 1)
        g.evaluate("document.querySelector('#ferramentas [data-v=nome]').click()"); p = na(20, 10); g.mouse.move(*p); g.mouse.down(); g.mouse.up(); espera(300); ve('nome em pé', js('M.app.mapa.nomes.length') > 0); foto('nome')
        g0 = js('M.app.Vi.C.g'); g.mouse.move(700, 450); g.mouse.down(button='right'); g.mouse.move(820, 400, steps=6); g.mouse.up(button='right'); ve('botão direito gira', abs(js('M.app.Vi.C.g') - g0) > .3); g.keyboard.press('e'); espera(600); foto('girou')
        x0 = js('M.app.V.x'); p = na(20, 14); g.mouse.move(*p); g.mouse.down(button='middle'); g.mouse.move(p[0] + 80, p[1] + 40, steps=6); q = na(20, 14); g.mouse.up(button='middle'); ve('o chão acompanha a mão no passeio', abs(q[0] - p[0] - 80) < 14 and abs(q[1] - p[1] - 40) < 14, (round(q[0] - p[0]), round(q[1] - p[1])))
        p = na(14, 14); g.mouse.move(*p); g.mouse.wheel(0, -300); espera(400); q = na(14, 14); ve('a roda aproxima no cursor', abs(q[0] - p[0]) < 14 and abs(q[1] - p[1]) < 14, (round(q[0] - p[0]), round(q[1] - p[1])))
    elif PARTE == 'guarda':
        gera('dentro'); inclina(); g.click('#muros'); espera(500); foto('cortadas'); ve('paredes cortadas', abs(js('M.app.Vi.motor.corte') - .3) < .01); g.click('#muros')
        g.click('#abas [data-aba=guardar]'); espera(200); ve('o painel fala da vista inclinada', 'inclinada' in g.inner_text('#qualTxt'), g.inner_text('#qualTxt'))
        with g.expect_download(timeout=40000) as d: g.click('#exportar')
        espera(300); e = js('M.ultimaExportacao'); ve('exporta a vista inclinada', e['l'] > 2000 and e["bytes"] > 3e5, e); FOTOS and d.value.save_as(FOTOS + '/inc_exporta.webp')
        g.click('#abas [data-aba=expandir]'); espera(700); ve('para abrir terreno o mapa deita', not js('M.app.Vi.on()')); g.click('#abas [data-aba=gerar]'); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.7', timeout=6000); ve('e volta a inclinar', True)
        gera('habitado', 'b7'); ve('mapa novo continua inclinado', js('M.app.Vi.on()')); espera(500); foto('novo')
        js("M.app.X.pts=[[42,4],[58,4],[62,16],[52,26],[42,24]]"); js("M.app.X.forma='lapis'"); js("M.app.abreArea()"); espera(900); pronto(); espera(900); ve('mapa sem forma de retângulo', js('!!M.app.mapa.masc')); js("M.app.Vi.motor.sinc();M.app.inteiro()"); espera(900); foto('regiao')
        js('M.app.salvaJa()'); espera(500); g.reload(); pronto(); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.7', timeout=15000); ve('abre de novo já inclinado', True)
    elif PARTE == 'mundo':
        js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", CEN); pronto(); g.click('#olhar [data-v=lado]'); espera(1500); ve('de longe continua de cima', not js('M.app.Vi.on()'))
        js("async()=>{const Mu=M.app.Mu,o=Mu.D.lugares.find(l=>l.tipo==='habitado')||Mu.D.lugares[0];await Mu.voa(o.x,o.y,Mu.zPara(26),500)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.Vi.on()&&M.app.Vi.C.i>.8", timeout=25000); espera(900); ve('ao chegar na mesa a câmera inclina', True, js('M.app.Vi.motor.info')); foto('mundo')
        o0 = js('[M.app.mapa.ox,M.app.mapa.oy]'); t = js("""async()=>{const A=M.app,r=[];let u=performance.now();for(let i=0;i<150;i++){A.V.x+=.22;A.V.y+=.05;A.V.x=A.V.x;await new Promise(q=>requestAnimationFrame(q));A.desenha();const t=performance.now();r.push(t-u);u=t}r.sort((a,b)=>a-b);return [r[75],r[142],r[149]]}"""); espera(600); o1 = js('[M.app.mapa.ox,M.app.mapa.oy]'); ve('a janela anda junto', o1 != o0, (o0, o1)); ve('passeio sem travar', t[0] < 24 and t[2] < 180, [round(x) for x in t]); ve('só o pedaço novo é repintado', js('M.app.Vi.motor.info.andou') is True, js('M.app.Vi.motor.info')); foto('mundo_andou')
        g.click('#abas [data-aba=pintar]'); m = js('[M.app.V.x+document.querySelector("#palco").clientWidth/M.app.V.z/2,M.app.V.y+document.querySelector("#palco").clientHeight/M.app.V.z/2]'); p = na(*m); a0 = js('M.alturaEm(M.app.mapa,%f,%f)' % tuple(m)); g.mouse.move(*p); g.mouse.down(); espera(500); g.mouse.up(); espera(500); ve('pinta no mundo inclinado', js('M.alturaEm(M.app.mapa,%f,%f)' % tuple(m)) > a0 + .1 and js('M.app.mapa.mundo.quadras.size') > 0)
        g.mouse.move(800, 450)
        for _ in range(14): g.mouse.wheel(0, 240); espera(60)
        espera(900); ve('afastar volta ao mundo de cima', js('M.app.vista') == 'mundo' and not js('M.app.Vi.on()')); foto('mundo_longe')
        js("()=>M.app.Mu.voa(M.app.Mu.E.x,M.app.Mu.E.y,M.app.Mu.zPara(26),400)"); g.wait_for_function("M.app.vista==='mesa'&&M.app.Vi.on()&&M.app.Vi.C.i>.8", timeout=25000); ve('e aproximar inclina de novo', True)
    elif PARTE == 'desliza':
        # o chão tem de estar pintado por inteiro e igual ao de uma pintura feita do zero, para onde quer que se ande
        LE = """()=>{const v=M.app.Vi.motor,D=v.dados(),gl=M.app.mo.gl,l=D.at.l>>4,a=D.at.a>>4,r=[];for(let k=0;k<2;k++){const f=gl.createFramebuffer(),t=gl.createTexture();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,l,a);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.bindFramebuffer(gl.READ_FRAMEBUFFER,D.at.fb);gl.readBuffer(gl.COLOR_ATTACHMENT0+k);gl.blitFramebuffer(0,0,l<<4,a<<4,0,0,l,a,gl.COLOR_BUFFER_BIT,gl.NEAREST);gl.readBuffer(gl.COLOR_ATTACHMENT0);gl.bindFramebuffer(gl.FRAMEBUFFER,f);const b=new Uint8Array(l*a*4);gl.readPixels(0,0,l,a,gl.RGBA,gl.UNSIGNED_BYTE,b);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.deleteFramebuffer(f);gl.deleteTexture(t);r.push(b)}return r}"""
        g.set_viewport_size({'width': 1908, 'height': 919}); js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'sombra-verde-722'})})}", CEN); pronto(); g.click('[data-m="1"]') if '--globo' in sys.argv else None; g.click('#olhar [data-v=lado]'); espera(900)
        js("async()=>{const Mu=M.app.Mu,o=Mu.D.lugares.find(l=>l.tipo==='castelo')||Mu.D.lugares[0];await Mu.voa(o.x,o.y,Mu.zPara(26),400)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.Vi.on()&&M.app.Vi.C.i>.8", timeout=25000); espera(300); andou = 0
        for k, (x, y) in enumerate([(-160, 330), (160, 330), (-420, -40), (420, 200), (-300, -330), (0, -330), (500, 60)]):
            o = js('[M.app.mapa.ox,M.app.mapa.oy]'); g.mouse.move(1100, 520); g.mouse.down(); g.mouse.move(1100 + x, 520 + y, steps=12); g.mouse.up(); espera(450); andou += js('[M.app.mapa.ox,M.app.mapa.oy]') != o
            d = js("()=>{const le=" + LE + ",v=M.app.Vi.motor,mo=M.app.mo;v.sinc();const a=le();mo.mapa(M.app.mapa);v.sinc();const b=le();let vazio=0,dif=0;for(let i=0;i<a[0].length;i+=4){if(a[0][i]+a[0][i+1]+a[0][i+2]<4)vazio++;let e=0;for(let k=0;k<2;k++)for(let c=0;c<3;c++)e=Math.max(e,Math.abs(a[k][i+c]-b[k][i+c]));if(e>24)dif++}const n=a[0].length/400;M.app.desenha();return [vazio/n,dif/n]}"); ve(f'chão inteiro depois do passo {k + 1}', d[0] < .5 and d[1] < 1, [round(z, 2) for z in d])
        ve('a janela andou de verdade', andou >= 3, andou); foto('desliza')
    elif PARTE == 'celular':
        gera('habitado'); g.tap('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.8', timeout=20000); espera(800); foto('cel'); d = c.new_cdp_session(g); T = lambda t, l: d.send('Input.dispatchTouchEvent', dict(type=t, touchPoints=[dict(x=x, y=y, id=i) for i, (x, y) in enumerate(l)]))
        a = js('[M.app.Vi.C.g,M.app.V.z]'); T('touchStart', [(120, 250), (260, 250)])
        for i in range(1, 11): T('touchMove', [(120 - 3 * i, 250 - 5 * i), (260 + 3 * i, 250 + 5 * i)]); espera(16)
        T('touchEnd', []); espera(300); z = js('[M.app.Vi.C.g,M.app.V.z]'); ve('dois dedos giram e aproximam', abs(z[0] - a[0]) > .2 and z[1] > a[1] * 1.2, (a, z)); foto('cel_girou')
        g.tap('#abas [data-aba=pintar]'); espera(500); h = js('M.app.H.pode()[0]'); T('touchStart', [(190, 240)]); espera(450); T('touchEnd', []); espera(500); ve('um dedo pinta', js('M.app.H.pode()[0]') and not h); foto('cel_pinta')
        ve('botões com tamanho de dedo', js("[...document.querySelectorAll('#olhar button')].filter(b=>b.offsetParent).every(b=>b.offsetHeight>=43&&b.offsetWidth>=36)")); ve('nada passa da largura', js('document.documentElement.scrollWidth<=innerWidth'))
    elif PARTE == 'cenarios':
        for cen, tipo, sem, amb in [('cthulhu', 'habitado', 'a1', ''), ('cyberpunk', 'habitado', 'a1', ''), ('moderno', 'habitado', 'a1', ''), ('dnd', 'castelo', 'a1', 'neve'), ('dnd', 'reino', 'a1', ''), ('moderno', 'taverna', 'a1', '')]:
            gera(tipo, sem, cen, amb); js('M.app.Vi.on()') or inclina(); espera(700)
            d = js("""()=>{const A=M.app,I=A.Vi.motor,gl=A.mo.gl,q=A.Vi.desenha,le=c=>{I.cheio=c;A.Vi.desenha=(k,o)=>q(k,{...o,tempo:0});A.desenha();const n=I.info.tri,l=gl.canvas.width,a=gl.canvas.height,b=new Uint8Array(l*a*4);gl.readPixels(0,0,l,a,gl.RGBA,gl.UNSIGNED_BYTE,b);return [b,n]};const [x,n]=le(true),[y,m]=le(false);A.Vi.desenha=q;let s=0,g=0;for(let i=0;i<x.length;i+=4){const e=Math.abs(x[i]-y[i])+Math.abs(x[i+1]-y[i+1])+Math.abs(x[i+2]-y[i+2]);s+=e;if(e>120)g++}return [s/x.length*4/3,g/x.length*400,n,m]}"""); ve(f'{cen} {tipo}: peça magra igual à inteira', d[0] < 1.5 and d[1] < 1, [round(x, 2) for x in d]); ve(f'{cen} {tipo} {amb}', js('M.app.Vi.on()&&!!M.app.Vi.motor.modelos[M.app.mapa.cenario]'), js('M.app.Vi.motor.info')); foto(f'{cen}_{tipo}')
    ve('sem erros no console', not erros, list(dict.fromkeys(erros))[:4]); b.close()
print('falhas:', falhas or 'nenhuma'); sys.exit(1 if falhas else 0)
