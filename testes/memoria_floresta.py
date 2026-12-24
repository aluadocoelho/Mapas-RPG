"""Memória da cidade nas copas: entra, sai para longe e entra de novo, três vezes. Mede o JavaScript (depois da faxina), os vetores e as texturas da placa.
Uso: python testes/memoria_floresta.py [semente] [voltas]"""
import sys, io, os, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); sem = sys.argv[1] if len(sys.argv) > 1 else '7'; voltas = int(sys.argv[2]) if len(sys.argv) > 2 else 3
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/'); erros = []; t0 = time.time()
CONTA = """(()=>{const G=WebGL2RenderingContext.prototype,B={0x8058:4,0x8229:1,0x822B:2,0x881A:8,0x822D:2,0x822F:4,0x822E:4,0x8230:8,0x8814:16,0x81A6:4,0x1908:4,0x8C43:4,0x8C3A:4},t=new Map(),at={};window.TEX=t;
const bi=G.bindTexture;G.bindTexture=function(a,x){at[a]=x;return bi.call(this,a,x)};const p=(a,v)=>{const x=at[a>=0x8515&&a<=0x851A?0x8513:a];if(x)t.set(x,Math.max(v,t.get(x)||0))};
const s2=G.texStorage2D;G.texStorage2D=function(a,n,f,l,h){p(a,l*h*(B[f]||4)*(n>1?1.334:1));return s2.call(this,a,n,f,l,h)};const s3=G.texStorage3D;G.texStorage3D=function(a,n,f,l,h,d){p(a,l*h*d*(B[f]||4)*(n>1?1.334:1));return s3.call(this,a,n,f,l,h,d)};
const i2=G.texImage2D;G.texImage2D=function(...a){const im=a.length<8?a[5]:null;p(a[0],(im?(im.width||0)*(im.height||0):a[3]*a[4])*(B[a[2]]||4));return i2.apply(this,a)};const d=G.deleteTexture;G.deleteTexture=function(x){t.delete(x);return d.call(this,x)}})()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--js-flags=--expose-gc', '--enable-precise-memory-info']); g = b.new_context(viewport={'width': 1400, 'height': 900}).new_page(); g.add_init_script(CONTA); g.on('pageerror', lambda e: erros.append(str(e)[:300]))
    g.goto('file:///' + RAIZ + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); g.evaluate("s=>M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s,planeta:{continentes:7,gelo:true,relevo:true,cidades:1}})})", sem); g.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=90000)
    # duas cidades nas copas e, longe delas, um vilarejo comum
    g.evaluate("()=>{const l=M.app.Mu.D.lugares,f=l.filter(o=>o.terreno==='floresta'&&o.porte==='cidade').sort((a,b)=>a.k-b.k);window.A1=f[0];window.B1=l.filter(o=>!o.terreno&&f.every(q=>Math.hypot(q.x-o.x,q.y-o.y)>1500)).sort((a,b)=>Math.hypot(a.x-A1.x,a.y-A1.y)-Math.hypot(b.x-A1.x,b.y-A1.y))[0]}")
    def mede(n):
        g.wait_for_timeout(2500); v = g.evaluate("async()=>{for(let i=0;i<4;i++){gc();await new Promise(r=>setTimeout(r,150))}const m=performance.memory;let t=0;for(const v of TEX.values())t+=v;return [m.usedJSHeapSize/1e6,t/1e6,TEX.size]}"); print(f"{n:26s} JS {v[0]:6.0f} MB   texturas {v[1]:6.0f} MB em {v[2]}   {time.time()-t0:.0f}s", flush=True); return v
    def vai(o, dentro):
        g.evaluate("async o=>{M.app.sai();const u=M.app.Mu;await u.voa(window[o].x,window[o].y,u.zPara(24),200)}", o); g.wait_for_function("d=>M.app.vista==='mesa'&&!!(M.app.mapa.terrenos&&M.app.mapa.terrenos.length)===d&&M.app.pronto", arg=dentro, timeout=90000); g.wait_for_function("!M.app.mo.obras()", timeout=60000)
    mede('mundo, antes de entrar'); R = []
    for i in range(voltas):
        for lado, d in (('A1', True), ('B1', False)):
            vai(lado, d); R.append(mede(f"volta {i + 1}, {'na cidade' if d else 'longe dela'}"))
    a, z = R[0], R[-2]; print(f"da primeira à última entrada: JS {z[0]-a[0]:+.0f} MB, texturas {z[1]-a[1]:+.0f} MB"); print('erros', erros[:5]); b.close()
