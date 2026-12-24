"""Domínios sombrios: mapas soltos, continentes do mundo, guardar e reabrir, inclinado.
Uso: python testes/sombrios.py <soltos|mundo|todos>"""
import sys, io, os, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); parte = sys.argv[1] if len(sys.argv) > 1 else 'todos'; erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
DOM = ['lava', 'trevas', 'ossos', 'podre', 'fungos', 'abismo']
# o mundo sem a marca não pode sentir que o domínio existe: mesma conta com nada, com null e com um planeta sem a chave
IGUAL = """()=>{const G=GENESE(),h=o=>{let s=7;const v=ArrayBuffer.isView(o)?new Uint8Array(o.buffer,o.byteOffset,o.byteLength):new TextEncoder().encode(JSON.stringify(o===undefined?null:o));for(let i=0;i<v.length;i++)s=Math.imul(s^v[i],16777619)>>>0;return s},f=(...a)=>{const D=G.nasce(...a),r=['pais','beira','paises','rios','vias','lugares','rotulos'].map(k=>h(D[k])),o=D.lugares[40],b=G.pedaco(o.x-16,o.y+40,32);r.push(h(G.ladrilho(2,1,1,64).im),h(b.altura),h(b.chaoA),h(b.chaoB),h(b.plantas),'sombra' in b);return r.join()};const a=f(77,null,'dnd');return [a===f(77,null,'dnd',null),a===f(77,null,'dnd',M.limpaPlaneta({})),a!==f(77,null,'dnd',{sombrios:true}),a.endsWith('false')]}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1200, 'height': 760})
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:400]))
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=120000); g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); pronto()
    if parte in ('soltos', 'todos'):
        for i, d in enumerate(DOM):
            t = ['habitado', 'aberto', 'castelo', 'mata', 'habitado', 'aberto'][i]; r = g.evaluate("""async([d,t])=>{const A=M.app;A.E.tipo=t;A.E.ambiente=d;await A.gera({cenario:'dnd',semente:'prova-'+d});const m=A.mapa,pac=A.pac||M.app.mo.pecas();
              return {s:!!m.sombra&&m.sombra[0]===M.SOMBRA_ORD.indexOf(d)&&m.sombra[1]===255,som:m.pecas.filter(p=>pac.por[p.p]&&pac.por[p.p].img).length,orfas:m.pecas.filter(p=>!pac.por[p.p]).length,n:m.pecas.length}}""", [d, t]); pronto(); diz(d + ' ' + t, r['s'] and r['som'] > 3 and not r['orfas'], r)
        g.evaluate("M.app.Vi.para(true)"); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.7', timeout=120000); diz('inclinado abre', True); g.evaluate("M.app.Vi.para(false)")
    if parte in ('mundo', 'todos'):
        diz('sem a marca nada muda', all(g.evaluate(IGUAL)))
        g.evaluate("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7',planeta:{sombrios:%s}})})}" % DOM); pronto()
        r = g.evaluate("()=>{const D=M.app.Mu.D,c={};for(const l of D.lugares)if(l.c)c[l.c]=(c[l.c]||0)+1;return c}"); diz('os seis domínios têm lugares', all(r.get(d, 0) > 0 for d in DOM), r)
        for d in DOM:
            r = g.evaluate("""async d=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.c===d&&!o.g&&o.tipo==='habitado')||u.D.lugares.find(o=>o.c===d),m=await u.mesa.junta(o.x-32,o.y-32,64,64),k=M.SOMBRA_ORD.indexOf(d);let n=0;for(let i=0;i<m.sombra.length;i+=2)if(m.sombra[i]===k&&m.sombra[i+1]>127)n++;const pac=u.mesa.pac;return {parte:+(n/(m.sombra.length/2)).toFixed(2),orfas:m.pecas.filter(p=>!pac.por[p.p]).length,n:m.pecas.length,nome:o.n}}""", d); diz('vila de ' + d, r['parte'] > .5 and not r['orfas'], r)
        r = g.evaluate("""async()=>{const d=M.app.Mu.doc,j=JSON.parse(JSON.stringify(await M.empacotaMundo(d))),e=await M.desempacotaMundo(j),v=await M.desempacotaMundo((({planeta,...r})=>r)(j));return [JSON.stringify(e.planeta)===JSON.stringify(d.planeta),!v.planeta]}"""); diz('arquivo guarda o planeta', all(r), r)
    diz('sem erro no console', not erros, erros[:3]); b.close()
print('FALHAS', falhas); sys.exit(1 if falhas else 0)
