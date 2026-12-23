"""Prova da névoa e da chegada por fases no mundo.  python testes/fases.py <igual|bruma|passeio> [pasta das fotos] [--inc] [--cen dnd]
igual: a área que andou fica igual à feita do zero. bruma: fotos e contas do que a pessoa vê no caminho. passeio: buracos entre quadros."""
import json, os, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
arg = lambda n, d=None: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
PARTE = sys.argv[1]; INC = '--inc' in sys.argv; CEN = arg('--cen', 'dnd'); FOTOS = next((a for a in sys.argv[2:] if not a.startswith('--') and a != CEN), None); falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra); ok or falhas.append(nome)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1440, 'height': 900}).new_page(); js = g.evaluate
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html')
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); foto = lambda n: FOTOS and g.screenshot(path=f'{FOTOS}/fase_{"inc" if INC else "cima"}_{n}.jpg', type='jpeg', quality=86); pronto()
    js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", CEN); pronto()
    if INC: js("()=>{M.app.Vi.para(true)}"); g.wait_for_function('M.app.Vi.motor&&M.app.pronto', timeout=60000)
    js("async()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);await M.app.Mu.voa(L.x-60,L.y-10,M.app.Mu.zPara(26),200)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=30000); quieto = lambda: g.wait_for_function('!M.app.mo.obras()', timeout=20000); g.wait_for_timeout(2200); quieto()
    if PARTE == 'igual':
        js("""()=>{window.TIRA=()=>{const A=M.app,m=A.mapa,z=16,L=1024,H=1024,r=A.mo.retrato({x:32,y:16,z,l:L,a:H},{...{hora:14,nevoa:0,chuva:0,grade:0,tempo:0},mundo:1});return Uint8Array.from(r.b)};window.DIF=()=>{const a=TIRA();M.app.mo.mapa(M.app.mapa);const b=TIRA();let s=0,n=0,x=0;for(let i=0;i<a.length;i++){const d=Math.abs(a[i]-b[i]);s+=d;if(d>12)n++;if(d>x)x=d}return [+(s/a.length).toFixed(4),n,x]}}""")
        for dx, dy in ((34, 0), (-52, 0), (0, 30), (30, -28), (-36, 22)):
            o = js('[M.app.mapa.ox,M.app.mapa.oy]'); js("([x,y])=>{const A=M.app;A.V.x+=x;A.V.y+=y;A.pede()}", [dx, dy]); g.wait_for_function('([x,y])=>M.app.mapa.ox!==x||M.app.mapa.oy!==y', arg=o, timeout=20000); g.wait_for_timeout(900); quieto(); d = js('DIF()'); ve(f'andou {dx},{dy}', d[0] < .02 and d[1] < 60, d); g.wait_for_timeout(300)
    if PARTE == 'bruma':
        js("()=>{const A=M.app,j=A.Mu.mesa.junta;A.Mu.mesa.junta=async(...a)=>{const r=await j(...a);await new Promise(q=>setTimeout(q,600));return r}}"); foto('0parado'); js("()=>{M.app.V.x+=40;M.app.pede()}"); g.wait_for_timeout(150); foto('1esperando'); o = js('M.app.mapa.ox'); g.wait_for_function('o=>M.app.mapa.ox!==o', arg=o, timeout=9000)
        for i in range(5): g.wait_for_timeout(60); foto(f'2chegando{i}')
        quieto(); g.wait_for_timeout(200); foto('3pronto'); ve('a bruma saiu', js('M.app.mo.brumaMedia()') > .999)
    if PARTE == 'passeio':
        r = js("""async()=>{const A=M.app,V=A.V,f=[],mapa=A.mo.mapa;let n=0;A.mo.mapa=(...a)=>{n++;return mapa(...a)};let u=performance.now(),x0=A.mapa.ox+V.x,preso=0;const t0=u;await new Promise(ok=>{const q=()=>{const a=performance.now();f.push(a-u);u=a;const k=A.mapa.ox+V.x;V.x+=16*Math.min(50,f[f.length-1])/1000;A.prende();if(A.mapa.ox+V.x-k<.001)preso++;A.pede();a-t0<12000?requestAnimationFrame(q):ok()};requestAnimationFrame(q)});A.mo.mapa=mapa;f.sort((a,b)=>b-a);return {quadros:f.length,trocas:n,piores:f.slice(0,10).map(v=>Math.round(v)),acima50:f.filter(v=>v>50).length,preso,andou:Math.round(A.mapa.ox+V.x-x0)}}""")
        ve('andou sem parar', r['trocas'] > 2 and r['preso'] < 4, json.dumps(r)); ve('nenhuma travada grande', r['piores'][0] < 120 and r['acima50'] < 6)
    b.close()
print('erros:', erros[:3] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
