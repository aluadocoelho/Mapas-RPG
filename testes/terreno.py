"""Prova de um terreno especial (js/terrenos.js): acha o lugar num mundo novo, voa até ele e confere o que chegou na mesa.
Uso: python testes/terreno.py <id> [foto.jpg] [--porte cidade] [--sem 20261] [--cen dnd] [--lado] [--hora 13] [--zoom 11] [--gira 0] [--incl graus] [--dx 0] [--dy 0] [--limpo] [--qual 0]"""
import sys, io, os, time, json
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); A = sys.argv[1:]
def op(n, v): return A[A.index('--' + n) + 1] if '--' + n in A else v
tem = lambda n: '--' + n in A
id_ = A[0]; foto = A[1] if len(A) > 1 and not A[1].startswith('--') else None; RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/'); erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1400, 'height': 900}).new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); g.on('pageerror', lambda e: erros.append((str(e) + ' @ ' + str(e.stack or ''))[:600]))
    g.goto('file:///' + RAIZ + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
    g.evaluate("([s,c])=>M.app.assume({mundo:M.novoMundo({cenario:c,semente:s,planeta:{continentes:7,gelo:true,relevo:true,cidades:1}})})", [op('sem', '7'), op('cen', 'dnd')]); g.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=60000)
    n = g.evaluate("([id,p])=>{const l=M.app.Mu.D.lugares.filter(o=>o.terreno===id),c={};l.forEach(o=>c[o.porte]=(c[o.porte]||0)+1);window.LUG=l.filter(o=>!p||o.porte===p).sort((a,b)=>a.k-b.k);return c}", [id_, op('porte', '')]); diz('lugares no mundo', bool(n), json.dumps(n))
    o = g.evaluate("i=>{const o=window.O=LUG[i];return o&&[o.n,o.porte,o.x,o.y,o.c]}", int(op('qual', 0)))
    if o:
        if tem('lado'): g.evaluate('M.app.Vi.para(true)'); g.wait_for_timeout(300)
        g.evaluate("()=>{M.app.Mu.voa(O.x,O.y,M.app.Mu.zPara(24),200)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=60000)
        g.wait_for_function("M.app.mapa.terrenos&&M.app.mapa.terrenos.length&&!M.app.mo.obras()", timeout=60000); print('na mesa', o, f'{time.time()-t0:.0f}s')
        z = float(op('zoom', 11)); g.evaluate("([z,h,gi,inc,dx,dy])=>{const A=M.app,m=A.mapa,r=A.area(),t=m.terrenos[0];if(m.mundo)m.mundo.luz.hora=h;m.luz.hora=h;A.V.z=z;A.V.x=t.x+dx-r.width/z/2;A.V.y=t.y+dy-r.height/z/2;if(inc!==null){A.Vi.C.i=A.Vi.A.i=inc*Math.PI/180}if(gi!==null){A.Vi.C.g=A.Vi.A.g=gi*Math.PI/180}A.prende&&A.vaiPara(A.prende({...A.V}),0);A.pede()}", [z, float(op('hora', 13)), float(op('gira', 0)) if tem('gira') else None, float(op('incl', 0)) if tem('incl') else None, float(op('dx', 0)), float(op('dy', 0))])
        g.wait_for_timeout(1500)
        try: g.wait_for_function("!M.app.mo.obras()&&(!M.app.Vi.on()||M.app.Vi.pronta())", timeout=30000)
        except Exception as e: diz('assentou', False, str(e)[:80])
        g.wait_for_timeout(1200)
        r = g.evaluate("""()=>{const m=M.app.mapa,t=m.terrenos[0],d=t.planta.dados,p=m.pecas,P=M.app.mo.pecas(),Q=12,x={pecas:t.planta.pecas.length,noMapa:p.length,semFigura:t.planta.pecas.filter(q=>!P.por[q.p]).length,trocas:M.falhasTroca,larg:m.larg,alt:m.alt};let mx=0,topo=-9;for(let j=0;j<m.a;j++)for(let i=0;i<m.l;i++)topo=Math.max(topo,m.altura[j*m.l+i]);x.topo=+topo.toFixed(2);
          // a borda: na volta da janela do lugar a altura não pode saltar entre duas amostras vizinhas
          const C=d.L/2;for(let k=0;k<d.L*Q;k++)for(const [a,b,c,e] of [[k,0,k,-1],[k,d.L*Q-1,k,d.L*Q],[0,k,-1,k],[d.L*Q-1,k,d.L*Q,k]]){const f=(u,v)=>{const X=Math.round((t.x-C)*Q)+u,Y=Math.round((t.y-C)*Q)+v;return X<0||Y<0||X>=m.l||Y>=m.a?null:m.altura[Y*m.l+X]},h=f(a,b),w=f(c,e);if(h!==null&&w!==null)mx=Math.max(mx,Math.abs(h-w))}x.degrau=+mx.toFixed(3);x.tempo=M.app.Mu.mesa&&M.app.Mu.mesa.tempos.terreno;return x}""")
        diz('peças com figura', r['semFigura'] == 0, r['semFigura']); diz('borda sem degrau', r['degrau'] < .3, r['degrau']); diz('trocas com alvo', not r['trocas'], r['trocas']); diz('altura cabe ao salvar', r['topo'] < 15.6, r['topo']); print(json.dumps(r, ensure_ascii=False))
        if foto: g.screenshot(path=foto, type='jpeg', quality=88, clip=None)
        s = g.evaluate("""async()=>{const p=[{p:'x',x:1,y:2,g:0,e:1,f:false,z:2.5}];const m=M.novoMapa({cenario:'dnd',tipo:'aberto',semente:'z',larg:16,alt:16});m.pecas=p;const e=M.empacota?await M.empacota(m):null;if(!e)return 'sem empacota';const v=await M.desempacota(e);return v.pecas[0].z}"""); diz('a altura da peça volta do arquivo', s == 2.5, s)
    diz('sem erro na tela', not erros, erros[:6]); b.close()
print('falhas', falhas); sys.exit(1 if falhas else 0)
