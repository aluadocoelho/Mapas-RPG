"""Os outros mundos do Cyberpunk: abre cada um, olha o globo, desce até a mesa e confere que nada reclamou.
Uso: python testes/planetas.py <pasta das fotos ou -> [ids separados por vírgula ou todos] [sementes separadas por vírgula] [globo|desce]"""
import sys, io, os, json, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); a = sys.argv[1:] + [''] * 4; pasta = a[0] if a[0] not in ('', '-') else None; ids = [i for i in a[1].split(',') if i and i != 'todos']; sems = (a[2] or '7,90210,31337').split(','); modo = a[3] or 'desce'
erros, ruim, cen = [], 0, os.environ.get('CENARIO', 'cyberpunk'); t0 = time.time()
def diz(n, ok, x=''):
    global ruim; ruim += not ok; print(('ok    ' if ok else 'FALHA ') + n, x, f'{time.time() - t0:.0f}s', flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1366, 'height': 860}).new_page(); js = g.evaluate
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:400]))
    g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); pronto()
    def foto(n):
        if pasta: r = js("(r=>[r.left,r.top,r.width,r.height])(document.querySelector('#palco').getBoundingClientRect())"); g.screenshot(path=f'{pasta}/{n}.png', clip=dict(x=r[0], y=r[1], width=r[2], height=r[3]))
    def quieto(s=25):
        try: g.wait_for_function('M.app.Mu.parado&&M.app.Mu.quieto', timeout=s * 1000); return True
        except Exception: return False
    voa = lambda x, y, z: js("async([x,y,z])=>{M.app.sai();const u=M.app.Mu;await u.voa(x,y,z?u.zPara(z):u.zMin(),250)}", [x, y, z])
    for i in ids or js(f"M.planosDe('{cen}').filter(p=>p.id!=='base').map(p=>p.id)"):
        for s in sems:
            sf = '-c' + os.environ['CIDADE'] if os.environ.get('CIDADE', '0') != '0' else ''; n0 = len(erros); t = time.time(); js("async([s,i,c])=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:s,plano:i})})}", [s, i, cen]); pronto(); nasceu = time.time() - t; js("M.app.Mu.poeModo(1)"); quieto(); js("async()=>{const u=M.app.Mu,d=u.doc,p=M.planoDe(d.cenario,d.plano),v=p.vista||p.foco;if(!Array.isArray(v))return;const W=262144,y=W/2*(1-Math.asinh(Math.tan(v[1]))/Math.PI);await u.voa((v[0]+Math.PI)/2/Math.PI*W,y,u.zMin()+Math.log2(Math.cos(v[1])),200)}"); q = quieto(); foto(f'{i}-{s}{sf}-globo'); D = js("(d=>({terra:+(d.terra*100).toFixed(0),lugares:d.lugares.length,cap:d.lugares.filter(o=>!o.k).map(o=>o.n).slice(0,4),rot:d.rotulos.slice(0,3).map(r=>r.t)}))(M.app.Mu.D)"); ok = js("M.app.Mu.doc.plano") == i
            diz(f'{i} semente {s}: globo', ok and q and len(erros) == n0, f'nasce {nasceu:.1f}s ' + json.dumps(D, ensure_ascii=False))
            if modo == 'desce':
                l = js("n=>{const L=M.app.Mu.D.lugares.filter(o=>o.tipo==='habitado'),o=L.filter(o=>o.k===0)[n]||L[n]||L[0];return [o.x,o.y,o.n]}", int(os.environ.get('CIDADE', '0'))); js("M.app.Mu.poeModo(0)"); voa(l[0], l[1], .06); quieto(); g.wait_for_timeout(1500); q1 = quieto(); foto(f'{i}-{s}{sf}-regiao'); voa(l[0], l[1], 24)
                try: g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=40000); m = True
                except Exception: m = False
                g.wait_for_timeout(1500); m and (voa(l[0], l[1], 17), g.wait_for_timeout(2200)); foto(f'{i}-{s}{sf}-mesa'); c = js("(m=>({pecas:m.pecas.length,paredes:m.paredes.length}))(M.app.mapa)") if m else {}
                if m: voa(l[0] + 170, l[1] + 90, 24); g.wait_for_timeout(2500); foto(f'{i}-{s}{sf}-campo')
                inc = False
                if m:
                    voa(l[0], l[1], 24); g.wait_for_timeout(1200); g.click('#olhar [data-v=lado]')
                    try: g.wait_for_function('M.app.Vi.on()&&M.app.pronto', timeout=60000); inc = True
                    except Exception: pass
                    g.wait_for_timeout(3500); foto(f'{i}-{s}{sf}-inclinada'); js("()=>M.app.Vi.para(false)"); g.wait_for_timeout(900); diz(f'{i} semente {s}: inclinada', inc and len(erros) == n0)
                diz(f'{i} semente {s}: mesa em {l[2]}', m and q1 and len(erros) == n0, json.dumps(c))
            for e in erros[n0:n0 + 4]: print('   ', e)
    b.close()
print('erros no console:', len(erros)); print('tudo certo' if not ruim else f'{ruim} falha(s)'); sys.exit(1 if ruim else 0)
