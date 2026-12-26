"""A cidade contínua do Sem-Fim na tela (T-077). Uso: python testes/semfim.py [desce|anda|muda] [pasta das fotos]   (sem parte, as três; cerca de 1 min cada)
desce: do globo à rua com a roda, sem cortina, e a volta. anda: a janela troca e a cidade não. muda: tirar uma torre, desfazer, guardar e reabrir."""
import sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['desce', 'anda', 'muda']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; fotos = next((a for a in sys.argv[1:] if a not in PARTES), None); ruins = []; URL = 'file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'
def ve(t, ok, x=''): print('certo  ' if ok else 'RUIM   ', t, x, flush=True); ok or ruins.append(t)
CENTRO = "const u=M.app.Mu,c=M.MEGA.centro(u.doc.sem),W=1<<18,cx=(c[0]+Math.PI)/2/Math.PI*W,cy=W/2*(1-Math.asinh(Math.tan(c[1]))/Math.PI);"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def abre(cx=None, nasce=True):
        cx = cx or b.new_context(viewport={'width': 1366, 'height': 768}); g = cx.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e)[:300])); g.on('console', lambda m: er.append(m.text[:300]) if m.type == 'error' and 'ERR_' not in m.text else None)
        g.add_init_script("(()=>{window.CORTINA=0;setInterval(()=>{const q=document.getElementById('mergulho');if(q&&q.classList.contains('on'))CORTINA++},30)})()"); g.goto(URL); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
        if nasce: g.evaluate("async()=>{M.app.E.tipo='mundo';await M.app.gera({cenario:'cyberpunk',semente:'lua-rubra-204'})}"); g.wait_for_function('M.app.pronto&&M.app.Mu.quieto', timeout=60000)
        return cx, g, er
    def ate(g, dx, dy, z=22):
        g.evaluate("([dx,dy,z])=>{" + CENTRO + "M.app.sai();return u.voa(cx+dx,cy+dy,u.zPara(z),900)}", [dx, dy, z]); g.wait_for_function("M.app.vista==='mesa'", timeout=45000)
    inclinou = lambda g: (g.wait_for_function("M.app.Vi.quer&&M.app.Vi.pronta()&&!M.app.Vi.aguarda&&M.app.megalopole.Ca&&M.app.megalopole.Ca.info.tri", timeout=60000), g.wait_for_timeout(900))
    foto = lambda g, n: fotos and g.screenshot(path=os.path.join(fotos, 'semfim_' + n + '.png'))

    if 'desce' in so:
        cx, g, er = abre(); js = g.evaluate; ve('mundo novo do Cyberpunk nasce no Sem-Fim', js('M.app.Mu.doc.plano') == 'semfim'); g.wait_for_timeout(5000); js("()=>{" + CENTRO + "return u.voa(cx+420,cy+260,u.zPara(.02),500)}"); g.mouse.move(866, 380)
        for _ in range(60):
            g.mouse.wheel(0, -240); g.wait_for_timeout(90)
            if js("M.app.vista") == 'mesa': break
            if js("M.app.Mu.porQ") > 14: g.wait_for_timeout(500)
        g.wait_for_function("M.app.vista==='mesa'", timeout=30000); inclinou(g); ve('a roda leva do globo à rua', True, js("M.app.Mu.mesa.cidade.bairroEm(M.app.mapa.ox+64,M.app.mapa.oy+48)[0]")); ve('sem cortina', js('CORTINA') == 0); ve('a mesa inclina sozinha, com as torres', js("M.app.megalopole.Ca.info.tri") > 50000, js("JSON.stringify(M.app.megalopole.Ca.info)")); foto(g, 'rua')
        ve('a cidade continua fora da janela', js("M.app.megalopole.Ca.info.viz") > 20)
        for _ in range(60):
            g.mouse.wheel(0, 260); g.wait_for_timeout(80)
            if js("M.app.vista==='mundo'&&M.app.Mu.porQ<.02"): break
        ve('afastar volta ao globo sem parar em lugar nenhum', js("M.app.vista") == 'mundo' and js("M.app.Mu.porQ") < .02 and js('CORTINA') == 0); g.wait_for_timeout(600); ve('sem erro na página', not er, er[:3]); cx.close()

    if 'anda' in so:
        cx, g, er = abre(); js = g.evaluate; ate(g, 420, 260); inclinou(g)
        r = js("""async()=>{const A=M.app,me=A.Mu.mesa,X=A.mapa.ox,Y=A.mapa.oy,a=await me.junta(X,Y,128,96),b=await me.junta(X+48,Y+32,128,96),so=(m,x0,y0)=>{let h=0;for(let y=0;y<60*12;y+=5)for(let x=0;x<76*12;x+=5){const k=(y+y0*12)*m.l+x+x0*12;for(let c=0;c<4;c++)h=Math.imul(h^m.chaoA[k*4+c]^m.chaoB[k*4+c]<<8,16777619)}const p=m.pecas.filter(p=>p.x>x0+.01&&p.y>y0+.01&&p.x<x0+75.9&&p.y<y0+59.9).map(p=>p.p+Math.round((p.x-x0)*50)+'.'+Math.round((p.y-y0)*50)).sort().join();return [h,p?p.split(',').length:0,p]};const u=so(a,48,32),v=so(b,0,0);return [u[0]===v[0],u[2]===v[2],u[1]]}"""); ve('duas janelas mostram o mesmo chão onde se cruzam', r[0]); ve('e as mesmas peças', r[1] and r[2] > 150, r[2])
        r = js("""async()=>{const A=M.app;let ox=A.mapa.ox,n=0,pior=0,vazia=0;const o0=ox,t0=performance.now();let u=t0;while(performance.now()-t0<11000){await new Promise(requestAnimationFrame);const t=performance.now(),d=t-u;u=t;pior=Math.max(pior,d);A.V.x+=.026*Math.min(50,d);A.prende();A.pede();if(A.mapa.ox!==ox){ox=A.mapa.ox;n++;if(A.mapa.pecas.length<80)vazia++}}return [n,Math.round(ox-o0),Math.round(pior),vazia,A.vista]}"""); ve('anda pela cidade sem borda', r[0] >= 4 and r[1] > 90 and r[4] == 'mesa', r); ve('nenhuma janela vem vazia', r[3] == 0); ve('andar não trava', r[2] < 400, f'{r[2]} ms'); foto(g, 'anda'); ve('sem erro na página', not er, er[:3]); cx.close()

    if 'muda' in so:
        cx, g, er = abre(); js = g.evaluate; ate(g, 420, 260); inclinou(g)
        t = js("""()=>{const A=M.app,m=A.mapa,H=A.H,P=A.mo.pecas().por,q=m.pecas.filter(p=>P[p.p].mega&&!P[p.p].raso).sort((a,b)=>Math.hypot(a.x-64,a.y-48)-Math.hypot(b.x-64,b.y-48))[0];H.abre(m);m.pecas.splice(m.pecas.indexOf(q),1);H.fecha();A.marcaEdicao();A.mudou({x0:0,y0:0,x1:1,y1:1});return [q.p,q.x+m.ox,q.y+m.oy]}"""); TEM = "([p,x,y])=>M.app.mapa.pecas.some(q=>q.p===p&&Math.hypot(q.x+M.app.mapa.ox-x,q.y+M.app.mapa.oy-y)<.05)"; g.wait_for_timeout(600); ve('tirou uma torre', not js(TEM, t), t[0]); ve('só as quadras mexidas são guardadas', 0 < js("M.app.mapa.mundo.quadras.size") < 12, js("M.app.mapa.mundo.quadras.size"))
        js("M.app.historico(-1)"); g.wait_for_timeout(1200); ve('desfazer devolve a torre', js(TEM, t)); js("M.app.historico(1)"); g.wait_for_timeout(1200); ve('refazer tira de novo', not js(TEM, t)); js("async()=>{await M.app.salvaJa()}"); g.wait_for_timeout(800); g.close()
        _, g, er2 = abre(cx, False); js = g.evaluate; ve('reabrir volta ao Sem-Fim', js("M.app.Mu&&M.app.Mu.doc.plano") == 'semfim'); js("([p,x,y])=>{M.app.sai();return M.app.Mu.voa(x,y,M.app.Mu.zPara(22),600)}", t); g.wait_for_function("M.app.vista==='mesa'", timeout=45000); ve('a torre continua fora', not js(TEM, t)); ve('e a cidade em volta está de pé', js("M.app.mapa.pecas.length") > 200, js("M.app.mapa.pecas.length")); ve('sem erro na página', not er + er2, (er + er2)[:3]); cx.close()
    b.close()
print('TUDO CERTO' if not ruins else f'{len(ruins)} RUINS: {ruins}'); sys.exit(bool(ruins))
