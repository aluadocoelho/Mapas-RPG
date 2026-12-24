"""O mundo dentro do editor: pintar, passear, desfazer, abrir lugares, guardar e reabrir.
Uso: python testes/mundo.py <pinta|lugar|guarda|passeio|celular> [pasta das fotos] [--cen dnd|cthulhu|cyberpunk|moderno]"""
import sys, io, os, json, tempfile, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); cen = sys.argv.pop(sys.argv.index('--cen') + 1) if '--cen' in sys.argv else 'dnd'; sys.argv = [a for a in sys.argv if a != '--cen']; parte = sys.argv[1]; fotos = sys.argv[2] if len(sys.argv) > 2 else None; erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
# compara a área editável com a mesma área montada de novo a partir do que está guardado
CONFERE = """async()=>{const a=M.app,m=a.mapa,n=await a.Mu.mesa.junta(m.ox,m.oy,m.larg,m.alt);let h=0,c=0,f=0,cl=0;for(let i=0;i<m.altura.length;i++){h=Math.max(h,Math.abs(m.altura[i]-n.altura[i]));if(m.masc[i*2+1]!==n.masc[i*2+1])f++;}for(let i=0;i<m.chaoA.length;i++){if(m.chaoA[i]!==n.chaoA[i])c++;if(m.chaoB[i]!==n.chaoB[i])c++;}for(let i=0;i<m.clima.length;i++)if(m.clima[i]!==n.clima[i])cl++;
 const den=(x,y)=>x>=0&&y>=0&&x<m.larg&&y<m.alt,P=l=>l.filter(o=>den(o.x,o.y)).map(o=>[o.p,o.x.toFixed(2),o.y.toFixed(2),o.g.toFixed(2),o.e.toFixed(2)].join()).sort().join(';'),W=l=>l.filter(o=>den((o.x1+o.x2)/2,(o.y1+o.y2)/2)).map(o=>[o.x1.toFixed(2),o.y1.toFixed(2),o.x2.toFixed(2),o.y2.toFixed(2),o.t].join()).sort().join(';'),N=l=>l.map(o=>[o.t,o.k,o.x.toFixed(2),o.y.toFixed(2)].join()).sort().join(';');
 return {ok:h<.001&&!c&&!f&&!cl&&P(m.pecas)===P(n.pecas)&&W(m.paredes)===W(n.paredes)&&N(m.nomes)===N(n.nomes),h:+h.toFixed(4),c,f,cl,p:P(m.pecas)===P(n.pecas),w:W(m.paredes)===W(n.paredes),n:N(m.nomes)===N(n.nomes)}}"""
# resumo de um pedaço fixo do mundo
SOMA = """async([x,y])=>{const m=await M.app.Mu.mesa.junta(x,y,64,64);let c=0;for(let i=0;i<m.chaoA.length;i++)c+=m.chaoA[i]*(i%7+1)+m.chaoB[i]*(i%5+1);const d=o=>o.x>=0&&o.y>=0&&o.x<64&&o.y<64;window.ALT=window.ALT||[];ALT.push(m.altura.slice());return [ALT.length-1,c,m.pecas.filter(d).length,m.paredes.length,m.nomes.length]}"""
# igual quando o resto bate e a altura difere só pelo arredondamento da gravação (1/2000 de quadrado)
class Soma(list):
    def __eq__(a, b): return a[1:] == b[1:] and alt(a, b) < .0006
    def __ne__(a, b): return not a == b
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-precise-memory-info', '--js-flags=--expose-gc'])
    cel = parte == 'celular'; c = b.new_context(accept_downloads=True, **(dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2.5, has_touch=True, is_mobile=True) if cel else dict(viewport={'width': 1366, 'height': 768}))); g = c.new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:500]))
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=30000)
    mesa = lambda: g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=25000)
    def foto(n):
        if fotos: g.wait_for_timeout(400); g.screenshot(path=f'{fotos}/w_{parte}_{cen}_{n}.jpg', type='jpeg', quality=86)
    def abre(sem='7'): g.evaluate("async([a,c])=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:a})})}", [sem, cen]); pronto()
    def voa(x, y, z=24, ms=250): g.evaluate("async([x,y,z,ms])=>{M.app.sai();const u=M.app.Mu;await u.voa(x,y,z?u.zPara(z):u.zMin(),ms)}", [x, y, z, ms])
    def px(x, y): return g.evaluate("([x,y])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V,m=M.app.mapa;return [r.left+(x-m.ox-V.x)*V.z,r.top+(y-m.oy-V.y)*V.z]}", [x, y])
    def traco(*pts, espera=0):
        q = [px(*t) for t in pts]; g.mouse.move(*q[0]); g.mouse.down(); g.wait_for_timeout(30 + espera)
        for t in q[1:]: g.mouse.move(*t, steps=6)
        g.mouse.up(); g.wait_for_timeout(40)
    def ferr(n): g.click(f'#ferramentas button[data-v={n}]')
    def confere(n): r = g.evaluate(CONFERE); diz(n, r['ok'], '' if r['ok'] else r)
    soma = lambda x, y: Soma(g.evaluate(SOMA, [x - 32, y - 32]))
    alt = lambda a, b: g.evaluate("([a,b])=>{let m=0;for(let i=0;i<ALT[a].length;i++)m=Math.max(m,Math.abs(ALT[a][i]-ALT[b][i]));return m}", [a[0], b[0]])
    g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); pronto(); abre(); diz('mundo nasceu', g.evaluate("M.app.vista") == 'mundo')
    vila = g.evaluate("()=>{const L=M.app.Mu.D.lugares,o=L.find(o=>o.k===1&&o.tipo==='habitado'&&!o.c);return [o.x,o.y]}"); campo = g.evaluate("""async()=>{const u=M.app.Mu;for(const o of u.D.lugares.filter(o=>o.k===1&&!o.c)){const x=o.x+150,y=o.y+90;const m=await u.mesa.junta(x-32,y-32,64,64);let s=0;for(let i=3;i<m.chaoB.length;i+=64)s=Math.max(s,m.chaoB[i]);if(s<20&&m.pecas.length<700)return [x,y]}}""")

    if parte == 'pinta':
        X, Y = campo; antes = soma(X, Y); voa(X, Y); mesa(); g.click('#abas [data-aba=pintar]'); confere('área editável igual ao mundo'); n = 0
        for f, tr in [('relevo', ((X - 9, Y - 6), (X - 5, Y - 8))), ('agua', ((X + 4, Y - 8), (X + 9, Y - 3), (X + 10, Y + 5))), ('estrada', ((X - 14, Y + 6), (X, Y + 5), (X + 14, Y + 9))), ('terreno', ((X - 12, Y + 1), (X - 7, Y + 2))), ('floresta', ((X + 12, Y - 9), (X + 15, Y - 5))), ('sala', ((X - 4, Y - 4), (X + 3, Y + 2)))]:
            ferr(f); traco(*tr); confere(f); n += 1
        ferr('parede'); g.click('#opcoes .trio button[data-v="1"]'); q = px(X - .5, Y + 2); g.mouse.click(*q); confere('porta'); n += 1
        ferr('pecas'); q = px(X + 7, Y + 11); g.mouse.click(*q); g.mouse.move(q[0] + 80, q[1]); confere('peça'); n += 1
        ferr('nome'); q = px(X - 9, Y - 11); g.mouse.click(*q); g.wait_for_timeout(80); g.keyboard.type('Morro do Teste'); g.keyboard.press('Enter'); g.wait_for_timeout(80); confere('nome'); n += 1
        diz('nome guardado', 'Morro do Teste' in g.evaluate("JSON.stringify(M.app.mapa.mundo.nomes)")); foto('pintado')
        ferr('apagar'); traco((X + 13, Y - 8), (X + 14, Y - 6)); confere('apagar'); n += 1; depois = soma(X, Y); diz('mudou de verdade', depois != antes, g.evaluate("[M.app.mapa.mundo.quadras.size,Math.max(...M.app.Mu.mesa.tempos.junta)|0].join(' quadras, junta ms ')"))
        voa(X, Y, 1.2, 200); g.wait_for_timeout(900); foto('longe'); voa(X, Y, 9.6, 200); g.wait_for_timeout(1200); foto('blocos'); voa(X, Y, None, 200); g.wait_for_timeout(200); voa(X, Y); mesa(); confere('volta do planeta'); diz('mesmo desenho ao voltar', soma(X, Y) == depois)
        # arrastar com a área editável andando junto
        g.click('#abas [data-aba=pintar]'); ferr('mao')
        for _ in range(9): g.mouse.move(1200, 500); g.mouse.down(); g.mouse.move(420, 430, steps=12); g.mouse.up(); g.wait_for_timeout(260)
        d = g.evaluate("([x])=>{const m=M.app.mapa,V=M.app.V;return [m.ox+V.x-x,M.app.vista]}", [X]); diz('andou sem sair da mesa', d[0] > 120 and d[1] == 'mesa', d); confere('área nova confere'); foto('andou')
        ferr('agua'); q = g.evaluate("()=>{const m=M.app.mapa,V=M.app.V;return [m.ox+V.x+20,m.oy+V.y+12]}"); traco((q[0], q[1]), (q[0] + 6, q[1] + 2)); confere('pinta na área nova'); n += 1
        # desfazer tudo de longe: a tela vai até cada mudança
        voa(X + 90000, Y - 20000, 6, 200)
        passos = 0
        for _ in range(40):
            if not g.evaluate('!!M.app.H.alcance(-1)'): break
            passos += 1
            g.keyboard.press('Control+z'); g.wait_for_timeout(60); g.wait_for_function('M.app.pronto', timeout=15000)
        confere('desfez tudo'); fim = soma(X, Y); diz('voltou ao mundo original', fim == antes, '' if fim == antes else [antes, fim]); diz('sem mais passos', not g.evaluate('!!M.app.H.alcance(-1)') and passos >= n, f'{passos} passos, {n} ações')
        for _ in range(passos): g.keyboard.press('Control+y'); g.wait_for_timeout(60); g.wait_for_function('M.app.pronto', timeout=15000)
        fim = soma(X, Y); diz('refez tudo', fim == depois, '' if fim == depois else [depois, fim]); confere('refeito confere')

    if parte == 'lugar':
        X, Y = campo; antes = soma(X, Y); g.click('#abas [data-aba=expandir]'); foto('longe'); voa(X, Y, 14); mesa(); g.wait_for_timeout(200)
        for lug, forma, r in [('habitado', 'circulo', 15), ('castelo', 'quadrado', 17), ('subterraneo', 'circulo', 12)]:
            g.click(f'#formas button[data-v={forma}]'); traco((X - r, Y - r * .8), (X + r, Y + r * .8)); g.click(f'#area [data-v={lug}]'); foto(lug + '_marca'); g.click('#abrirArea'); g.wait_for_function("M.app.pronto&&!M.app.X.pts", timeout=25000); g.wait_for_timeout(200); confere('abriu ' + lug); L = g.evaluate("M.app.mapa.mundo.lugares.map(o=>o.n+'/'+o.tipo)"); diz('ganhou nome', len(L) == 1, L); foto(lug)
            if lug == 'habitado': g.click('#abrirArea'); g.wait_for_timeout(100); g.wait_for_function("M.app.pronto", timeout=25000); g.wait_for_timeout(200); confere('outra versão'); L = g.evaluate("M.app.mapa.mundo.lugares.length"); diz('continua um lugar só', L == 1, L); voa(X, Y, 1.5); g.wait_for_timeout(1200); foto('de_longe'); voa(X, Y, 14); mesa(); confere('voltou')
            g.keyboard.press('Control+z'); g.wait_for_timeout(100); g.wait_for_function("M.app.pronto", timeout=15000); L = g.evaluate("M.app.mapa.mundo.lugares.length"); fim = soma(X, Y); diz('desfez ' + lug, fim == antes and L == 0, [antes, fim, L] if fim != antes or L else '')

    if parte == 'guarda':
        X, Y = campo; voa(X, Y); mesa(); g.click('#abas [data-aba=pintar]'); ferr('agua'); traco((X - 8, Y), (X + 8, Y + 3)); ferr('sala'); traco((X - 4, Y - 9), (X + 3, Y - 3)); depois = soma(X, Y); base = g.evaluate("Array.from(ALT[ALT.length-1],v=>Math.round(v*2000))"); cam = g.evaluate("(()=>{const m=M.app.mapa,V=M.app.V;return [m.ox+V.x,m.oy+V.y,V.z]})()"); g.wait_for_timeout(2600); g.reload(); pronto(); diz('reabriu no mundo', g.evaluate("!!M.app.mapa.mundo")); mesa(); g.evaluate("b=>{window.ALT=[Float32Array.from(b,v=>v/2000)]}", base); depois[0] = 0; diz('desenho guardado', soma(X, Y) == depois); c2 = g.evaluate("(()=>{const m=M.app.mapa,V=M.app.V;return [m.ox+V.x,m.oy+V.y,V.z]})()"); diz('mesmo lugar na tela', max(abs(a - b) for a, b in zip(cam, c2)) < .05, [round(a - b, 3) for a, b in zip(cam, c2)])
        g.click('#abas [data-aba=guardar]'); g.fill('#nome', 'Mundo de prova'); g.click('#guardar'); g.wait_for_selector('#lista .ab', timeout=8000); foto('guardado')
        with g.expect_download() as d: g.click('#baixar')
        f = os.path.join(tempfile.gettempdir(), 'prova-mundo.mapa'); d.value.save_as(f); diz('arquivo pequeno', os.path.getsize(f) < 1.5e6, f'{os.path.getsize(f)/1024:.0f} KB')
        with g.expect_download(timeout=40000) as d: g.click('#exportar')
        r = g.evaluate("M.ultimaExportacao"); diz('imagem de perto', r['l'] > 1500, r); g.wait_for_timeout(300)
        if fotos: d.value.save_as(f'{fotos}/w_exporta_perto.png')
        voa(X, Y, .02); g.wait_for_timeout(1200)
        with g.expect_download(timeout=40000) as d: g.click('#exportar')
        r2 = g.evaluate("M.ultimaExportacao"); diz('imagem do mundo', r2['l'] > 1500 and r2 != r, r2)
        if fotos: d.value.save_as(f'{fotos}/w_exporta_longe.png')
        g.click('#abas [data-aba=gerar]'); g.click('#tipos [data-v=aberto]'); g.wait_for_timeout(200); pronto(); diz('saiu para um mapa comum', g.evaluate("M.app.vista+!!M.app.mapa.mundo") == 'mapafalse'); foto('comum'); g.click('#desfaz'); g.wait_for_timeout(200); g.wait_for_function("M.app.pronto&&M.app.mapa.mundo", timeout=20000); diz('desfazer volta ao mundo', soma(X, Y) == depois)
        abre('99'); g.wait_for_timeout(200); g.set_input_files('#arquivo', f); g.wait_for_function("M.app.pronto&&M.app.mapa.mundo&&M.app.mapa.mundo.semente==='7'", timeout=20000); diz('arquivo reaberto', soma(X, Y) == depois and g.evaluate("M.app.mapa.mundo.nome") == 'Mundo de prova')
        abre('98'); g.click('#abas [data-aba=guardar]'); g.click('#lista .ab'); g.wait_for_function("M.app.pronto&&M.app.mapa.mundo&&M.app.mapa.mundo.semente==='7'", timeout=20000); diz('guardado reaberto', soma(X, Y) == depois)
        chaves = lambda: g.evaluate("()=>new Promise(ok=>{const r=indexedDB.open('mapas-rpg');r.onsuccess=()=>{const q=r.result.transaction('quadras').objectStore('quadras').getAllKeys();q.onsuccess=()=>ok(q.result.map(k=>k.split('/')[0]))}})"); q0 = time.time()
        while True:  # a gravação é adiada: com a máquina cheia demora mais de 2 s
            n = chaves(); certo = len(set(n)) == 1 and len(n) == g.evaluate("M.app.mapa.mundo.quadras.size")
            if certo or time.time() - q0 > 15: break
            g.wait_for_timeout(200)
        diz('sem sobra de outros mundos', certo, [len(n), len(set(n)), f'{time.time() - q0:.1f} s'])

    if parte == 'passeio':
        X, Y = vila; g.evaluate("()=>{window.Q=[];let u=0;const f=t=>{if(u)Q.push(t-u);u=t;requestAnimationFrame(f)};requestAnimationFrame(f)}"); mem = lambda: g.evaluate("(gc(),performance.memory.usedJSHeapSize/1048576|0)"); voa(X, Y); mesa(); m0 = mem()
        g.mouse.move(843, 384)
        for _ in range(60): g.mouse.wheel(0, 240); g.wait_for_timeout(12)
        g.wait_for_timeout(700); diz('roda leva ao planeta', g.evaluate("M.app.vista==='mundo'&&M.app.Mu.E.z<3"), g.evaluate("M.app.Mu.E.z")); g.evaluate("([x,y])=>M.app.Mu.voa(x,y,M.app.Mu.zPara(3),300)", [X, Y]); g.wait_for_timeout(200)
        for _ in range(16): g.mouse.wheel(0, -200); g.wait_for_timeout(16)
        mesa(); diz('roda leva à mesa', True, g.evaluate("M.app.V.z.toFixed(1)")); voa(X, Y, 24); mesa(); g.evaluate("Q.length=0"); g.click('#abas [data-aba=pintar]'); ferr('mao')
        for k in range(22): g.mouse.move(1250, 600); g.mouse.down(); g.mouse.move(380, 250 if k % 2 else 560, steps=14); g.mouse.up(); g.wait_for_timeout(120)
        q = sorted(g.evaluate("Q")); an = g.evaluate("([x])=>M.app.mapa.ox+M.app.V.x-x", [X]); diz('andou muito', an > 400, f'{an:.0f} quadrados'); print('      quadros ms: metade', round(q[len(q) // 2], 1), '| 95%', round(q[int(len(q) * .95)], 1), '| pior', round(q[-1])); g.wait_for_timeout(800); m1 = mem()
        for i in range(14): o = g.evaluate("i=>{const L=M.app.Mu.D.lugares,o=L[(i*137+40)%L.length];return [o.x,o.y]}", i); voa(*o, 20, 120); mesa()
        m2 = mem(); diz('memória estável', m2 - m0 < 160, f'{m0} MB no começo, {m1} andando, {m2} depois de 14 lugares'); confere('ainda confere')
        voa(X, Y, .05); g.click('#modo [data-m="1"]'); g.wait_for_timeout(1500); foto('globo'); voa(X, Y, 20); mesa(); diz('mesa pelo globo', True); confere('confere pelo globo'); foto('mesa_globo')

    if cel:
        X, Y = campo; foto('planeta'); diz('não vaza largura', g.evaluate("document.documentElement.scrollWidth<=innerWidth")); g.tap('#abas [data-aba=pintar]'); g.wait_for_timeout(350); foto('pintar_longe'); voa(X, Y, 16); mesa(); g.wait_for_timeout(300); g.tap('#ferramentas button[data-v=agua]'); cdp = c.new_cdp_session(g); tp = lambda *l: [{'x': a, 'y': d, 'id': i} for i, (a, d) in enumerate(l)]
        def toque(t, *l): cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': tp(*l)})
        toque('touchStart', (100, 180)); g.wait_for_timeout(120)
        for i in range(10): toque('touchMove', (100 + i * 16, 180 + i * 5))
        toque('touchEnd'); g.wait_for_timeout(200); confere('dedo pinta'); diz('ficou guardado', g.evaluate("M.app.mapa.mundo.quadras.size") > 0); foto('pintado')
        toque('touchStart', (60, 200), (330, 200))
        for i in range(14): toque('touchMove', (60 + i * 9, 200), (330 - i * 9, 200)); g.wait_for_timeout(16)
        toque('touchEnd'); g.wait_for_timeout(700); diz('pinça sai da mesa', g.evaluate("M.app.vista") == 'mundo', g.evaluate("M.app.Mu.porQ.toFixed(1)")); foto('pinca'); g.tap('#desfaz'); g.wait_for_timeout(300); g.wait_for_function("M.app.pronto&&M.app.vista==='mesa'", timeout=15000); confere('desfez pelo botão'); g.tap('#abas [data-aba=expandir]'); g.wait_for_timeout(400); foto('lugares')
    diz('sem erros no console', not erros, list(dict.fromkeys(erros))[:4]); print('FALHAS' if falhas else 'TUDO CERTO', falhas); b.close()
sys.exit(1 if falhas else 0)
