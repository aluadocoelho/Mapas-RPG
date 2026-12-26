"""O trabalhador gera o mesmo mapa que a página geraria, e a vila do mundo chega sem engasgo.
Uso: python testes/obreiro.py <igual|vila> [cenário]
Com MARCA=2 no ambiente, vila no mundo novo (T-076)."""
import sys, io, os, json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); parte = sys.argv[1]; cens = sys.argv[2:3] or ['dnd', 'cthulhu', 'cyberpunk', 'moderno']; falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x, flush=True); ok or falhas.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1366, 'height': 800}).new_page()
    g.add_init_script(f"self.MARCA={int(os.environ.get('MARCA', 0))}"); g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') and 'Obreiro' in m.text + m.type or m.type == 'error' else None)
    g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
    g.evaluate("""()=>{window.SOMA=m=>{let h=0;const v=x=>{for(let i=0;i<x.length;i+=3)h=(h*31+Math.round(x[i]*1000))|0};for(const k of ['altura','chaoA','chaoB','masc','clima'])m[k]&&v(m[k]);const un=a=>JSON.stringify(a,(k,x)=>typeof x==='number'?+x.toFixed(6):x);return [h,un(m.pecas||0).length,un([m.pecas,m.paredes,m.nomes,m.regioes,m.portais,m.predios||0]).split('').reduce((a,c)=>(a*33+c.charCodeAt(0))|0,5)].join()}}""")
    if parte == 'igual':
        for c in cens:
            r = g.evaluate("""async c=>{await M.app.gera({cenario:c,semente:'z1'});const pac=M.app.mo.pecas(),o=[];for(const LA of c==='dnd'?[[40,28],[88,64]]:[[40,28]])for(const t of M.TEMAS[c].tipos){const q={cenario:c,tipo:t.id,semente:'k7',larg:LA[0],alt:LA[1],ajustes:{},clima:''},a=SOMA(M.gera({...q,ajustes:{}},pac)),t0=performance.now(),b=SOMA(await M.obreiro('gera',pac,q));o.push([t.id,a===b,Math.round(performance.now()-t0),a,b])}return o}""", c)
            ve(f'{c}: {len(r)} lugares iguais', all(q[1] for q in r), [q for q in r if not q[1]] or [f'{q[0]} {q[2]} ms' for q in r])
    if parte == 'vila':
        for c in cens:
            g.evaluate("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7',...(self.MARCA?{planeta:{continentes:7,gelo:true,relevo:true,cidades:self.MARCA}}:{})})})}", c); g.wait_for_function('M.app.pronto'); g.wait_for_timeout(900)
            g.evaluate("()=>{window.TL=[];window.ObsTL=window.ObsTL||new PerformanceObserver(l=>l.getEntries().forEach(e=>TL.push(Math.round(e.duration))));ObsTL.observe({entryTypes:['longtask']});const L=M.app.Mu.D.lugares.filter(o=>!o.g&&o.k===1)[2]||M.app.Mu.D.lugares.filter(o=>!o.g&&o.tipo==='habitado')[2];M.app.Mu.voa(L.x-6,L.y-6,M.app.Mu.zPara(26),900)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=40000); g.wait_for_timeout(1500)
            t = g.evaluate("[TL.sort((a,b)=>b-a).slice(0,6),M.app.Mu.mesa.erros,M.app.mapa.pecas.length]"); ve(f'{c}: vila chega sem engasgo', (t[0] or [0])[0] < 260 and not t[1], json.dumps(t))
    ve('sem erros no console', not erros, erros[:3]); b.close()
print('falhas:', falhas or 'nenhuma'); sys.exit(1 if falhas else 0)
