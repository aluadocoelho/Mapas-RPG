"""Prova das mesas separadas da megalópole (pontes colossais, cratera e lugares mudados antes da T-077; a cidade contínua tem testes/semfim.py): nascer, chegar pela seta, descer do globo com a roda e com o toque, voltar, mudar uma mesa, salvar e abrir de novo, mundo antigo e mapa comum.
Uso: python testes/megalopole.py [desce|guarda|seta|antigo|pontes] [pasta das fotos]. Sem parte, roda todas."""
import os, sys, time
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['desce', 'guarda', 'seta', 'antigo', 'pontes']; so = [a for a in sys.argv[1:] if a in PARTES] or PARTES; fotos = next((a for a in sys.argv[1:] if a not in PARTES), None); falhas, erros = [], []; t0 = time.time()
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, f'{time.time() - t0:.0f}s', flush=True); ok or falhas.append(nome)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    def abre(c=None):
        global g, js
        c = c or b.new_context(viewport={'width': 1366, 'height': 768}); g = c.new_page(); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' and 'ERR_FAILED' not in m.text or 'Obreiro parado' in m.text else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.route('**/fonts.g*/**', lambda r: r.abort()); g.goto(URL); js = g.evaluate; pronto(); return c
    pronto = lambda: (g.wait_for_function('window.M&&M.app&&M.app.pronto&&!M.app.ocupado&&!M.app.megalopole.indo', timeout=90000), g.wait_for_timeout(300))
    naMesa = lambda: (g.wait_for_function("M.app.vista==='mapa'&&!M.app.megalopole.indo&&!M.app.ocupado", timeout=60000), g.wait_for_timeout(700))
    novo = lambda s: (js("async s=>{M.app.E.tipo='mundo';await M.app.gera({cenario:'cyberpunk',semente:s})}", s), pronto())
    def foto(n):
        if fotos: g.wait_for_timeout(1200); g.screenshot(path=os.path.join(fotos, 'mega_' + n + '.png'))
    lugar = lambda n: js("n=>{const q=M.app.megalopole.marcos(M.app.mapa.mundo).find(o=>o.nome===n);return q&&[q.x,q.y]}", n)
    desce = lambda p: (js("async p=>{await M.app.megalopole.desce(...p)}", p), naMesa())
    volta = lambda: (g.click('#subir'), g.wait_for_function("M.app.vista==='mundo'", timeout=60000), pronto())

    if 'desce' in so:
        abre(); novo('lua-rubra-204'); ve('mundo novo do Cyberpunk nasce no Sem-Fim', js("M.app.mapa.mundo.plano") == 'semfim')
        t = js('performance.now()'); P = "!!M.app.megalopole.pac&&!!M.app.Vi.motor"
        try: g.wait_for_function(P, timeout=25000)
        except Exception: pass
        ve('as torres descem enquanto a pessoa olha o globo', js(P), f"{js('performance.now()') - t:.0f} ms"); g.wait_for_timeout(max(0, 9000 - (js('performance.now()') - t)))
        js("()=>{const A=M.app,c=A.megalopole.marcos(A.mapa.mundo).find(q=>q.nome==='Ponte Rubra');A.Mu.voa(c.x,c.y,A.Mu.zPara(A.megalopole.teto()*.9),600)}"); g.wait_for_timeout(1000); g.wait_for_function('M.app.Mu.quieto')
        js("()=>{window.MAIOR=0;let u=performance.now();const f=t=>{MAIOR=Math.max(MAIOR,t-u);u=t;requestAnimationFrame(f)};requestAnimationFrame(f)}"); g.mouse.move(820, 380)
        for _ in range(6): g.mouse.wheel(0, -120); g.wait_for_timeout(60)
        naMesa(); d, m = js("[M.app.tempoMega.pronta,Math.round(MAIOR)]"); ve('a roda desce do globo até a ponte', js("M.app.mapa.nome") == 'Ponte Rubra', f'{d} ms, maior quadro {m} ms'); ve('a descida não trava', d < 5000 and m < 500, f'{d} ms, {m} ms')
        ve('a mesa abre inclinada, com as torres', js("M.app.Vi.quer&&M.app.megalopole.Ca.info.tri>50000"), js("JSON.stringify(M.app.megalopole.Ca.info)")); foto('rubra1')
        g.mouse.move(820, 380)
        for _ in range(40):
            g.mouse.wheel(0, 240); g.wait_for_timeout(120)
            if js("M.app.vista") == 'mundo': break
        pronto(); ve('afastar volta ao planeta', js("M.app.vista") == 'mundo'); g.wait_for_timeout(1500); ve('e não cai na mesa de novo', js("M.app.vista") == 'mundo'); ve('sem inclinar o que não pediu', js("!M.app.Vi.quer")); g.context.close()

    if 'guarda' in so:
        c = abre(); novo('lua-rubra-204'); p = lugar('Ponte Rubra'); desce(p); n = js("M.app.mapa.pecas.length"); ve('desce até a Ponte Rubra', js("M.app.mapa.nome") == 'Ponte Rubra')
        js("async()=>{const m=M.app.mapa;m.pecas.pop();m.nome='Ponte do Teste';await M.guardaMesa(m,true)}"); volta(); ve('a mesa mudada fica no mundo', js("Object.keys(M.app.mapa.mundo.mesas||{}).length") == 1)
        j = js("()=>{const a=M.cabecaMundo(M.app.mapa.mundo);return JSON.stringify(a)}"); r = js("j=>{const e=M.mundoDe(JSON.parse(j),[]);return [e.plano,Object.keys(e.mesas||{}).length]}", j); ve('o arquivo leva a mesa mudada', r == ['semfim', 1], f'{r} {len(j) // 1024} KB')
        js("async()=>{await M.app.salvaJa()}"); g.wait_for_timeout(1500); g.close(); abre(c); ve('recarregar volta ao mesmo planeta', js("M.app.mapa.mundo&&M.app.mapa.mundo.plano") == 'semfim'); ve('com a mesa mudada', js("Object.keys((M.app.mapa.mundo||{}).mesas||{}).length") == 1)
        desce(p); r = js("[M.app.mapa.nome,M.app.mapa.pecas.length,M.app.mapa.alt]"); ve('a mesa mudada reabre como ficou', r == ['Ponte do Teste', n - 1, 33], r); c.close()

    if 'seta' in so:
        c = abre(); js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'cyberpunk',semente:'terra-9'})})}"); pronto(); ve('a Terra continua na lista', not js("M.app.mapa.mundo.plano"))
        js("async()=>{await M.app.viaja('semfim',1)}"); pronto(); ve('a seta chega ao Sem-Fim', js("M.app.mapa.mundo.plano") == 'semfim'); desce(lugar('Sem-Fim')); ve('e a mesa abre com as torres', js("M.app.megalopole.Ca.info.tri>50000")); volta(); ve('a volta é para o Sem-Fim', js("M.app.mapa.mundo.plano") == 'semfim'); c.close()

    if 'antigo' in so:
        c = abre(); r = js("async()=>{const j=JSON.parse(JSON.stringify(M.cabecaMundo(M.novoMundo({cenario:'cyberpunk',semente:'velho-1'}))));delete j.plano;const e=M.mundoDe(j,[]);await M.app.assumeMundo(e,{});await new Promise(r=>setTimeout(r,1500));return [e.plano||'',M.app.Mu.teto,M.app.Mu.toque===null,M.app.Mu.D.lugares.length>50]}"); pronto(); ve('mundo antigo abre na Terra de sempre', r == ['', 0, True, True], r); foto('antigo')
        js("()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.k===1);u.voa(o.x,o.y,u.zPara(24),300)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=90000); ve('e a mesa dele continua a do mundo', True)
        js("async()=>{const m=await M.obreiro('gera',M.app.mo.pecas(),{cenario:'cyberpunk',tipo:'habitado',semente:'comum-7',larg:48,alt:36});await M.app.assume(m)}"); g.wait_for_timeout(1200); ve('mapa comum abre sem botão de voltar', js("M.app.vista==='mapa'&&document.getElementById('subir').hidden")); c.close()

    if 'pontes' in so:
        c = abre(); novo('lua-rubra-204')
        for n in ('Ponte Rubra', 'Ponte da Vela'):
            p = lugar(n); js("p=>M.app.Mu.voa(...p,M.app.Mu.zPara(M.app.megalopole.teto()*.6),500)", p); g.wait_for_timeout(900); g.wait_for_function('M.app.Mu.quieto'); g.wait_for_timeout(500); r = js("()=>{const q=document.getElementById('palco').getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]}"); g.mouse.click(*r)
            naMesa(); ve(f'toque na {n} abre a ponte', js("[M.app.mapa.nome,M.app.mapa.alt]") == [n, 33], js("[M.app.mapa.nome,M.app.mapa.alt]")); foto(n.split()[-1].lower()); volta()
        c.close()
    b.close()
ve('nenhum erro no console', not erros, erros[:4]); print('tudo certo' if not falhas else f'{len(falhas)} falhas: {falhas}'); sys.exit(bool(falhas))
