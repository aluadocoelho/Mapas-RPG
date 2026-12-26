"""O que a pessoa mexeu é solto da memória quando ela vai longe e volta igual, com desfazer e refazer.
Uso: python testes/volta.py <chao|desfaz|andar|solta> [--cen dnd|cthulhu|cyberpunk|moderno] [--pasta outra cópia do site]"""
import sys, io, pathlib, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); a = sys.argv[1:]; tira = lambda n, v: (a.pop(a.index(n) + 1), a.remove(n))[0] if n in a else v
cen = tira('--cen', 'dnd'); R = tira('--pasta', pathlib.Path(__file__).resolve().parents[1].as_posix()); parte = a[0] if a else 'chao'; erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
SOMA = """async([x,y])=>{const m=await M.app.Mu.mesa.junta(x-32,y-32,64,64),d=o=>o.x>=0&&o.y>=0&&o.x<64&&o.y<64;let c=0,h=0;for(let i=0;i<m.chaoA.length;i++)c+=m.chaoA[i]*(i%7+1)+m.chaoB[i]*(i%5+1);window.ALT=window.ALT||[];ALT.push(m.altura.slice());return [ALT.length-1,c,m.pecas.filter(d).length,m.paredes.length,m.nomes.length]}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1366, 'height': 768}); js = g.evaluate
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:500]))
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=40000); mesa = lambda: (g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=40000), g.wait_for_timeout(500))
    voa = lambda x, y, z=24: js("async([x,y,z])=>{M.app.sai();const u=M.app.Mu;await u.voa(x,y,u.zPara(z),250)}", [x, y, z])
    px = lambda x, y: js("([x,y])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V,m=M.app.mapa;return [r.left+(x-m.ox-V.x)*V.z,r.top+(y-m.oy-V.y)*V.z]}", [x, y])
    def traco(*pts):
        q = [px(*t) for t in pts]; g.mouse.move(*q[0]); g.mouse.down(); g.wait_for_timeout(30)
        for t in q[1:]: g.mouse.move(*t, steps=6)
        g.mouse.up(); g.wait_for_timeout(60)
    soma = lambda x, y: js(SOMA, [x, y]); alt = lambda s, t: js("([a,b])=>{let m=0;for(let i=0;i<ALT[a].length;i++)m=Math.max(m,Math.abs(ALT[a][i]-ALT[b][i]));return m}", [s[0], t[0]]); igual = lambda s, t: s[1:] == t[1:] and alt(s, t) < .0006
    conta = lambda: {q['nome']: q for q in js('CARGA.arredor.conta')}
    def some(nome, expr, seg=25):
        try: g.wait_for_function(expr, timeout=seg * 1000); ok = True
        except Exception: ok = False
        diz(nome, ok, js("JSON.stringify(CARGA.arredor.conta.map(q=>[q.nome,q.n,q.soltos]))"))
    g.goto(f'file:///{R}/index.html'); pronto(); js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", cen); pronto()
    X, Y = js("""async()=>{const u=M.app.Mu;for(const o of u.D.lugares.filter(o=>o.k===1&&!o.c)){const x=o.x+150,y=o.y+90;const m=await u.mesa.junta(x-32,y-32,64,64);let s=0;for(let i=3;i<m.chaoB.length;i+=64)s=Math.max(s,m.chaoB[i]);if(s<20&&m.pecas.length<700)return [x,y]}}"""); LX, LY = js("([x,y])=>{const o=M.app.Mu.D.lugares.filter(o=>o.k===1&&o.tipo==='habitado'&&Math.hypot(o.x-x,o.y-y)>3000)[0];return [o.x,o.y]}", [X, Y])
    if parte in ('chao', 'desfaz'):
        s0 = soma(X, Y); voa(X, Y); mesa(); g.click('#abas [data-aba=pintar]'); g.click('#ferramentas button[data-v=agua]'); traco((X - 8, Y), (X + 8, Y + 3)); g.click('#ferramentas button[data-v=sala]'); traco((X - 4, Y - 9), (X + 3, Y - 3)); s1 = soma(X, Y); diz('mexeu no chão e pôs uma sala', not igual(s0, s1), [s0[1:], s1[1:]]); VIVA = f"[...M.app.Mu.mesa.quadrasVivas()].some(q=>Math.hypot((q.k&16383)*16+8-{X},Math.floor(q.k/16384)*16+8-{Y})<40)"; diz('o que ela mexeu está vivo na memória', js(VIVA))
        if parte == 'chao':
            voa(LX, LY); mesa(); some('longe dali, o que ela mexeu é solto', f'!({VIVA})'); diz('e continua no documento', js('M.app.mapa.mundo.quadras.size') > 0, js('M.app.mapa.mundo.quadras.size'))
            s2 = soma(X, Y); diz('volta igual', igual(s1, s2), [s1[1:], s2[1:], alt(s1, s2)]); voa(X, Y); mesa(); diz('e a mesa também', js("async()=>{const m=M.app.mapa,n=await M.app.Mu.mesa.junta(m.ox,m.oy,m.larg,m.alt);let c=0;for(let i=0;i<m.chaoA.length;i++)c+=m.chaoA[i]!==n.chaoA[i]||m.chaoB[i]!==n.chaoB[i];return !c&&m.paredes.length===n.paredes.length}"))
            js('M.app.salvaJa()'); g.wait_for_timeout(2500); g.reload(); pronto(); s = js("()=>{window.ALT=window.ALT||[];return 0}"); s = soma(X, Y); diz('reabre do navegador igual', s[1:] == s1[1:], [s1[1:], s[1:]])
        else:
            js("()=>{M.app.sai();return M.app.Mu.voa(M.app.Mu.E.x,M.app.Mu.E.y,M.app.Mu.zMin(),300)}"); some('do planeta, a mesa e o que ela mexeu são soltos', f'M.app.mapa.vazio&&!({VIVA})')
            for passo, alvo, nome in ((-1, None, 'desfazer a sala de longe'), (-1, s0, 'desfazer a água de longe'), (1, None, 'refazer a água'), (1, s1, 'refazer a sala')):
                js(f'M.app.historico({passo})'); g.wait_for_timeout(1500); pronto(); s = soma(X, Y); diz(nome, alvo is None or igual(s, alvo), s[1:])
    else:
        L = js("()=>{const o=M.app.Mu.D.lugares.find(o=>o.tipo==='castelo'&&!o.c);return [o.x,o.y]}"); voa(*L); mesa(); c = js("()=>{const d=M.app.mapa.mundo.dentros[0],p=d.ps[0],a=M.caixaPredio(p);return [(a.x0+a.x1)/2,(a.y0+a.y1)/2,d.id]}"); LX, LY = js("([x,y])=>{const o=M.app.Mu.D.lugares.filter(o=>o.k===1&&o.tipo==='habitado'&&Math.hypot(o.x-x,o.y-y)>3000)[0];return [o.x,o.y]}", L); CJ = f"(()=>{{const m=M.app.mapa,d=(m.mundo||m.cj.mundo).dentros.find(d=>d.id==='{c[2]}');return !!(d&&d.cj&&Object.keys(d.cj.andares).length)}})()"
        sobe = lambda: (voa(c[0], c[1], 22), mesa(), g.keyboard.press('PageUp'), g.wait_for_function('M.app.mapa.z===1&&M.app.pronto', timeout=20000), g.wait_for_timeout(900)); desceu = lambda: (g.keyboard.press('PageDown'), g.wait_for_function('M.app.mapa.z===0&&M.app.pronto', timeout=20000), g.wait_for_timeout(700)); sobe(); FT = "(()=>{const m=M.app.mapa;let c=0;for(let i=0;i<m.chaoA.length;i++)c+=m.chaoA[i]*(i%7+1)+m.chaoB[i]*(i%5+1);return [m.z,m.pecas.length,m.paredes.length,m.portais.length,c].join()})()"; f0 = js(FT)
        js("()=>{const A=M.app,m=A.mapa,H=A.H;H.abre(m);m.pecas.push({p:A.pac.lista[0].id,x:m.larg/2,y:m.alt/2,g:0,e:1,f:false});H.marca({x0:0,y0:0,x1:24,y1:24});for(let i=0;i<9;i++)m.chaoB[i*4]=77;H.fecha();A.marcaEdicao()}"); f1 = js(FT); diz('mexeu no andar de cima', f1 != f0 and f1[0] == '1', [f0, f1])
        if parte == 'andar':
            desceu(); voa(LX, LY); mesa(); g.wait_for_timeout(9000); js('M.app.historico(-1)'); g.wait_for_function('M.app.mapa.z===1&&M.app.pronto', timeout=30000); g.wait_for_timeout(800); diz('desfazer de longe leva ao andar', js(FT) == f0, [f0, js(FT)]); js('M.app.historico(1)'); g.wait_for_timeout(900); diz('refazer também', js(FT) == f1, js(FT))
        else:
            js('M.app.H.limpa()'); diz('está na memória', js(CJ)); desceu(); voa(LX, LY); mesa(); some('longe dali, os andares são soltos', f'!{CJ}'); sobe(); diz('o andar mexido volta igual', js(FT) == f1, [f1, js(FT)])
    diz('sem erro na página', not erros, erros[:3]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS: {falhas}'); sys.exit(bool(falhas))
