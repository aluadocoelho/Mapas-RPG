"""Teste de ponta a ponta no Chrome: gera, pinta, desfaz, salva, abre e exporta.
Uso: python testes/tudo.py <pc|cel> [pasta das fotos] [--so gera|edita|expande] [--cen dnd|cthulhu|cyberpunk|moderno]"""
import sys, io, json, tempfile, os, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); so = sys.argv.pop(sys.argv.index('--so') + 1) if '--so' in sys.argv else ''; sys.argv = [a for a in sys.argv if a != '--so']; so_cen = sys.argv.pop(sys.argv.index('--cen') + 1) if '--cen' in sys.argv else ''; sys.argv = [a for a in sys.argv if a != '--cen']; modo = sys.argv[1]; fotos = sys.argv[2] if len(sys.argv) > 2 else None; erros = []; falhas = 0
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, flush=True)
CONTA = "()=>{const m=M.app.mapa;let h=0,a=0,c={};for(let i=0;i<m.altura.length;i++)h+=m.altura[i];for(const k in M.CANAL){const [v,o]=M.CANAL[k];let s=0;for(let i=o;i<m[v].length;i+=4)s+=m[v][i];c[k]=s;}return {h:+h.toFixed(2),...c,pecas:m.pecas.length,paredes:m.paredes.length,portas:m.paredes.filter(w=>w.t).length,cen:m.cenario,tipo:m.tipo,sem:m.semente}}"
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    op = dict(viewport={'width': 1366, 'height': 768}) if modo == 'pc' else dict(viewport={'width': 390, 'height': 844}, device_scale_factor=2.5, has_touch=True, is_mobile=True)
    c = b.new_context(accept_downloads=True, **op); g = c.new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:500]))
    cdp = c.new_cdp_session(g)
    pronto = lambda: g.wait_for_function('M.app&&M.app.pronto', timeout=25000)
    def foto(n):
        if fotos: g.wait_for_timeout(450); g.screenshot(path=f'{fotos}/t_{modo}_{n}.png')
    def tela(x, y):  # quadrado do mapa para pixel da página
        return g.evaluate("([x,y])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V;return [r.left+(x-V.x)*V.z,r.top+(y-V.y)*V.z]}", [x, y])
    def traco(pts, espera=0):
        q = [tela(*t) for t in pts]
        if modo == 'pc':
            g.mouse.move(*q[0]); g.mouse.down(); g.wait_for_timeout(20 + espera)
            for t in q[1:]: g.mouse.move(*t, steps=6)
            g.mouse.up()
        else:
            tp = lambda t: [{'x': t[0], 'y': t[1], 'id': 1}]
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': tp(q[0])}); g.wait_for_timeout(110 + espera)
            for a, z in zip(q, q[1:]):
                for k in range(1, 7): cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': tp([a[0]+(z[0]-a[0])*k/6, a[1]+(z[1]-a[1])*k/6])})
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        g.wait_for_timeout(60)
    toca = lambda s: (g.click(s) if modo == 'pc' else g.tap(s))
    ferr = lambda n: (g.locator('#ferramentas button', has_text=n).first.click(), g.wait_for_timeout(60))
    t = time.time(); g.goto('file:///' + __import__('pathlib').Path(__file__).resolve().parents[1].as_posix() + '/index.html'); pronto(); diz('abre e gera o primeiro mapa', True, '%.1fs' % (time.time()-t))
    # quatro cenários x todos os lugares, com semente repetida; depois os ambientes
    for i, cen in enumerate(['dnd', 'cthulhu', 'cyberpunk', 'moderno']):
        if so in ('edita', 'expande') or (so_cen and so_cen != cen): continue
        g.locator('#cenarios button').nth(i).click(); g.wait_for_function("k=>M.app.pronto&&M.app.mapa.cenario===k", arg=cen, timeout=25000)
        for j in range(g.locator('#tipos button:not([data-v=mundo])').count()):
            g.locator('#tipos button:not([data-v=mundo])').nth(j).click(); g.wait_for_timeout(80); pronto(); g.fill('#semente', 'prova-7'); g.press('#semente', 'Enter'); g.wait_for_timeout(80); pronto(); a = g.evaluate(CONTA)
            g.locator('#gerar').click(); g.wait_for_timeout(80); pronto(); d = g.evaluate(CONTA); g.fill('#semente', 'prova-7'); toca('#usarSemente'); g.wait_for_timeout(80); pronto(); z = g.evaluate(CONTA)
            diz(f'{cen} / {a["tipo"]}: mesma semente repete, outra muda', a == z and a != d, f'{a["pecas"]} peças')
        g.locator('#tipos button:not([data-v=mundo])').nth(0).click(); g.wait_for_timeout(80); pronto(); soma = "()=>{let s=0;const c=M.app.mapa.clima;if(c)for(let i=0;i<c.length;i++)s+=c[i]*(i%7+1);return [M.app.mapa.ambiente,s]}"
        for q in ('Neve', 'Deserto', 'Selva', 'Vulcão'):
            g.locator('#ambientes button', has_text=q).click(); g.wait_for_timeout(120); pronto(); a = [g.evaluate(CONTA), g.evaluate(soma)]; g.fill('#semente', a[0]['sem']); toca('#usarSemente'); g.wait_for_timeout(80); pronto(); z = [g.evaluate(CONTA), g.evaluate(soma)]; diz(f'{cen} / {q}: semente repete', a == z and a[1][0] and a[1][1] > 0, str(a[1]))
        g.locator('#ambientes button').nth(0).click(); g.wait_for_timeout(100); pronto(); diz(f'{cen}: volta ao natural', not g.evaluate("M.app.mapa.ambiente"))
        masm = g.locator('#tipos button:not([data-v=mundo])', has_text={'dnd': 'Masmorra'}.get(cen, 'Reino')).first
        if cen == 'dnd': masm.click(); g.wait_for_timeout(80); pronto(); diz('lugar fechado esconde o ambiente', g.locator('#cxAmb').is_hidden())
    if so == 'gera': diz('sem erros no console', not erros, ' | '.join(erros[:5])); print('FALHAS:', falhas); b.close(); sys.exit(1 if falhas else 0)
    # abrir o mundo em volta
    dedo = lambda l: (l.click() if modo == 'pc' else l.tap())  # no celular tudo com o dedo: misturar com mouse engole toques
    def expande():
        dedo(g.locator('#cenarios button').nth(0)); g.wait_for_function("M.app.pronto&&M.app.mapa.cenario==='dnd'"); dedo(g.locator('#tipos button:not([data-v=mundo])', has_text='Masmorra')); g.wait_for_timeout(80); pronto(); g.fill('#semente', 'taverna-1'); g.press('#semente', 'Enter'); g.wait_for_timeout(80); pronto()
        dedo(g.locator('#abas button').nth(1)); g.wait_for_timeout(700); INFO = "()=>{const a=M.app,m=a.mapa;return {l:m.larg,a:m.alt,ox:m.ox,oy:m.oy,reg:m.regioes.map(r=>r.lugar),pecas:m.pecas.length,hora:m.luz.hora,pts:a.X.pts&&a.X.pts.length,lugar:a.E.lugar}}"
        info = lambda: g.evaluate(INFO); i0 = info(); caixa = lambda: g.evaluate("M.app.X.pts&&M.caixa(M.app.X.pts)"); vis = lambda: g.evaluate("()=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V,m=M.app.mapa;return [V.x,V.y,V.x+r.width/V.z,V.y+r.height/V.z,m.larg,m.alt]}")
        v = vis(); diz('expandir mostra espaço em volta', v[0] < -2 and v[2] > v[4] + 2, str([round(q, 1) for q in v])); foto('exp_vazio')
        def forma(n): dedo(g.locator('#formas button', has_text=n).first); g.wait_for_timeout(40)
        # toda forma vira área; no celular o mapa em pé tem mais lugar embaixo
        W, A = i0['l'], i0['a']; de, ate = ((W-3, 4), (W+10, 19)) if modo == 'pc' else ((8, A-1), (30, A+9))
        for n in ('Círculo', 'Triângulo', 'Hexágono', 'Quadrado', 'Disforme'):
            forma(n); traco([(W/2, -4.2), (W/2+.1, -4.1)]); traco([de, ate]); b = caixa(); diz('marca ' + n, b and abs(b['x1']-b['x0']-ate[0]+de[0]) < 1.3 and abs(b['y1']-b['y0']-ate[1]+de[1]) < 1.3, str(b and [round(b['x1']-b['x0'], 1), round(b['y1']-b['y0'], 1)])); foto('exp_' + n[:4]) if n in ('Hexágono', 'Disforme') else None
            dedo(g.locator('#area .fraco')); g.wait_for_timeout(30)
        forma('Lápis'); mx, my = (de[0]+ate[0])/2, (de[1]+ate[1])/2; traco([de, (mx, de[1]-.5), (ate[0], de[1]+1), (ate[0]-1, my), ate, (mx, ate[1]-1), (de[0]+.5, ate[1]), (de[0]-.5, my)]); diz('marca com o lápis', (info()['pts'] or 0) > 20, str(info()['pts'])); foto('exp_lapis')
        b = caixa(); traco([(mx, my), (mx+1, my+1)]); d = caixa(); diz('arrasta a área marcada', abs(d['x0']-b['x0']-1) < .3 and abs(d['y0']-b['y0']-1) < .3, f'{b} {d}')
        cab = g.evaluate("[...document.querySelectorAll('#area .lugares button')].map(b=>[b.innerText.split('\\n')[0],b.disabled])"); diz('só oferece o que cabe', len(cab) == 11 and any(not q[1] for q in cab), str(cab))
        dedo(g.locator('#area .lugares button:enabled', has_text='Mata fechada')); g.wait_for_timeout(50); tela0 = tela(5, 5); toca('#abrirArea'); g.wait_for_timeout(150); pronto(); g.wait_for_timeout(500); i1 = info(); diz('abre a área com o lugar escolhido', i1['reg'] == ['mata'] and i1['pecas'] > i0['pecas'], str(i1)); diz('masmorra ao lado do mundo lá fora ganha luz do dia', i1['hora'] == 16)
        k = [5+i0['ox']-i1['ox'], 5+i0['oy']-i1['oy']]; tela1 = tela(*k); diz('a tela não pula', max(abs(tela0[0]-tela1[0]), abs(tela0[1]-tela1[1])) < 1.5, f'{tela0} {tela1}'); foto('exp_aberta')
        a1 = g.evaluate("M.app.mapa.regioes[0].semente"); toca('#abrirArea'); g.wait_for_timeout(150); pronto(); i2 = info(); diz('outra versão troca só o pedaço', g.evaluate("M.app.mapa.regioes[0].semente") != a1 and len(i2['reg']) == 1 and i2['l'] == i1['l'])
        # outra para a esquerda: o canto do mapa muda de lugar
        esq = [(-10, 3), (2, 17)] if modo == 'pc' else [(6, -8), (22, 1)]; forma('Quadrado'); traco(esq); dedo(g.locator('#area .lugares button:enabled', has_text='Chão limpo')); g.wait_for_timeout(40); toca('#abrirArea'); g.wait_for_timeout(150); pronto(); i3 = info(); diz('segunda área para o outro lado', len(i3['reg']) == 2 and (i3['ox'] < 0 or i3['oy'] < 0), str(i3)); g.wait_for_timeout(450); foto('exp_duas')
        # pintar em cima do que abriu; fora do aberto, avisa
        dedo(g.locator('#abas button').nth(2)); g.wait_for_timeout(450); ferr('Relevo'); m = g.evaluate("()=>{const m=M.app.mapa,r=m.regioes[1].pts,b=M.caixa(r);return [(b.x0+b.x1)/2-m.ox,(b.y0+b.y1)/2-m.oy]}"); g.evaluate("([x,y])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V;V.x=x-r.width/V.z/2;V.y=y-r.height/V.z/2;}", m); h0 = g.evaluate(CONTA)['h']; traco([m, (m[0]+1, m[1]+1)], 400); diz('pincel funciona na área nova', g.evaluate(CONTA)['h'] > h0 + 5)
        for q in range(2): toca('#desfaz'); g.wait_for_timeout(200)
        i4 = info(); diz('desfaz a pintura e depois a área', i4['reg'] == ['mata'] and i4['ox'] == i2['ox'] and i4['pecas'] == i2['pecas'], str(i4))
        for q in range(1): toca('#desfaz'); g.wait_for_timeout(200)
        i5 = info(); diz('desfaz até a masmorra sozinha', i5['reg'] == [] and i5['pecas'] == i0['pecas'] and i5['l'] == i0['l'] and i5['hora'] == i0['hora'], str(i5))
        for q in range(3): toca('#refaz'); g.wait_for_timeout(200)
        i6 = info(); diz('refaz tudo', i6['reg'] == i3['reg'] == ['mata', 'campo'] and i6['pecas'] == i3['pecas'], f'{i6} {i3}')
        g.evaluate('M.app.salvaJa()'); g.wait_for_timeout(600); g.reload(); g.wait_for_timeout(200); pronto(); i7 = info(); diz('recarregar devolve o mundo aberto', i7['reg'] == i6['reg'] and i7['ox'] == i6['ox'] and i7['l'] == i6['l'] and g.evaluate("!!M.app.mapa.masc"))
        dedo(g.locator('#abas [data-aba=guardar]')); g.wait_for_timeout(200); pasta = tempfile.mkdtemp()
        with g.expect_download(timeout=50000) as dl: dedo(g.locator('#exportar'))
        png = os.path.join(pasta, 'x.png'); dl.value.save_as(png); from PIL import Image; im = Image.open(png); q = g.evaluate('M.app.E.px'); diz('exporta o mundo aberto', im.size == (i7['l']*q, i7['a']*q), str(im.size))
        if fotos: im.convert('RGB').resize((1200, int(1200*im.size[1]/im.size[0]))).save(f'{fotos}/t_{modo}_exp_export.jpg')
        # grande demais avisa e não abre
        dedo(g.locator('#abas button').nth(1)); g.wait_for_timeout(600); r = g.evaluate("()=>{const m=M.app.mapa;M.app.X.pts=M.contorno('quadrado',m.larg+m.ox-1,0,m.larg+m.ox+300,200);M.app.X.forma='quadrado';document.querySelector('#formas button').click();return 1}"); g.keyboard.press('Shift'); g.evaluate("M.app.aba('gerar');M.app.aba('expandir')"); diz('área grande demais avisa', 'grande demais' in g.inner_text('#area') and g.locator('#abrirArea').count() == 0)
    if so in ('', 'expande'): expande()
    if so == 'expande': sobra = g.evaluate("document.documentElement.scrollWidth-innerWidth"); diz('nada vaza para o lado', sobra <= 0); diz('sem erros no console', not erros, ' | '.join(erros[:5])); print('FALHAS:', falhas); b.close(); sys.exit(1 if falhas else 0)
    if so == '': g.locator('#abas button').nth(0).click()
    # mapa vazio e todos os pincéis
    g.locator('#cenarios button').nth(0).click(); g.wait_for_function("M.app.pronto&&M.app.mapa.cenario==='dnd'"); toca('#vazio'); g.wait_for_timeout(300); pronto(); v = g.evaluate(CONTA); diz('mapa vazio', v['h'] == 0 and v['pecas'] == 0 and v['paredes'] == 0)
    x0, y0, w, h = g.evaluate("()=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V,m=M.app.mapa;const a=Math.max(0,V.x)+1,b=Math.max(0,V.y)+3.2;return [a,b,Math.min(m.larg,V.x+r.width/V.z)-1-a,Math.min(m.alt,V.y+r.height/V.z)-1-b]}")
    P = lambda u, k: (x0 + w*u, y0 + h*k); ant = v
    def passo(n, f, teste):
        global ant; f(); e = g.evaluate(CONTA); diz(n, teste(ant, e)); ant = e
    ferr('Relevo'); passo('montanha soma altura', lambda: traco([P(.15, .2), P(.4, .3)], 500), lambda a, e: e['h'] > a['h'] + 20)
    alto = g.evaluate(f"M.alturaEm(M.app.mapa,{P(.15,.2)[0]},{P(.15,.2)[1]})"); passo('segurar no lugar sobe mais', lambda: traco([P(.15, .2), P(.151, .2)], 700), lambda a, e: g.evaluate(f"M.alturaEm(M.app.mapa,{P(.15,.2)[0]},{P(.15,.2)[1]})") > alto + .3)
    g.locator('#opcoes .trio button', has_text='Descer').click(); passo('descer cava', lambda: traco([P(.8, .2), P(.85, .25)], 300), lambda a, e: e['h'] < a['h'])
    g.locator('#opcoes .trio button', has_text='Suavizar').click(); passo('suavizar muda o relevo', lambda: traco([P(.2, .2), P(.4, .3)]), lambda a, e: e['h'] != a['h'])
    ferr('Água'); passo('água', lambda: traco([P(.22, .6), P(.5, .55), P(.95, .62)]), lambda a, e: e['agua'] > a['agua'])
    ferr('Estrada'); passo('estrada', lambda: traco([P(.6, .05), P(.62, .5), P(.6, .95)]), lambda a, e: e['estrada'] > a['estrada'])
    ferr('Terreno'); g.locator('.tintas button').nth(3).click(); passo('terreno (areia)', lambda: traco([P(.8, .8), P(.95, .85)]), lambda a, e: e['areia'] > a['areia'])
    ferr('Floresta'); passo('floresta planta árvores', lambda: traco([P(.1, .85), P(.4, .9)]), lambda a, e: e['pecas'] > a['pecas'] + 2)
    ferr('Sala'); passo('sala cria chão e paredes', lambda: traco([P(.7, .3), P(.95, .5)]), lambda a, e: e['paredes'] >= a['paredes'] + 6 and e['piso'] > a['piso'])
    foto('pintado')
    ferr('Parede'); g.locator('#opcoes .trio button', has_text='Porta').click(); par = g.evaluate("()=>{const w=M.app.mapa.paredes.find(w=>!w.t&&w.y1===w.y2);return [(w.x1+w.x2)/2,w.y1]}"); passo('porta entra na parede', lambda: traco([par, (par[0]+.01, par[1])]), lambda a, e: e['portas'] == a['portas'] + 1)
    g.locator('#opcoes .trio button', has_text='Parede').click(); passo('parede solta', lambda: traco([P(.3, .4), P(.5, .4)]), lambda a, e: e['paredes'] > a['paredes'])
    ferr('Peças'); g.locator('.grupos button', has_text='Construções').click(); passo('coloca uma peça', lambda: traco([P(.25, .7), P(.251, .7)]), lambda a, e: e['pecas'] == a['pecas'] + 1); foto('pecas')
    ferr('Ajustar'); u = g.evaluate("(()=>{const o=M.app.mapa.pecas.at(-1);return [o.x,o.y]})()"); traco([u, (u[0]+1.5, u[1])]); n = g.evaluate("(()=>{const o=M.app.mapa.pecas.at(-1);return [o.x,o.y]})()"); diz('arrasta a peça', abs(n[0]-u[0]-1.5) < .35, str(n)); foto('ajuste'); ant = g.evaluate(CONTA)
    passo('duplica pela bancada', lambda: g.locator('.acoes button', has_text='Duplicar').click(), lambda a, e: e['pecas'] == a['pecas'] + 1); passo('apaga pela bancada', lambda: g.locator('.acoes button', has_text='Apagar').click(), lambda a, e: e['pecas'] == a['pecas'] - 1)
    ferr('Apagar'); passo('apagar tira árvores', lambda: traco([P(.1, .85), P(.4, .9)]), lambda a, e: e['pecas'] < a['pecas'])
    nomes = lambda: g.evaluate("M.app.mapa.nomes.map(n=>[n.t,n.k,+n.x.toFixed(1),+n.y.toFixed(1)])")
    ferr('Nome'); pn = P(.5, .3); traco([pn, (pn[0]+.01, pn[1])]); toca('#txtNome'); g.fill('#txtNome', 'Porto Velho'); g.press('#txtNome', 'Enter'); g.wait_for_timeout(80); a = nomes(); diz('escreve um nome', len(a) == 1 and a[0][0] == 'Porto Velho', str(a)); g.locator('#ajusteNome .grupos button', has_text='Reino').click(); traco([pn, (pn[0]+1, pn[1]+1), (pn[0]+2, pn[1]+1)]); d = nomes(); diz('muda a letra e arrasta o nome', len(d) == 1 and d[0][1] == 'reino' and abs(d[0][2]-a[0][2]-2) < .3, str(d)); foto('nome')
    toca('#desfaz'); g.wait_for_timeout(60); diz('desfaz o arrasto', abs(nomes()[0][2]-a[0][2]) < .05); toca('#refaz'); g.wait_for_timeout(60); diz('refaz o arrasto', nomes() == d)
    cheio = g.evaluate(CONTA); k = 0
    while g.locator('#desfaz').is_enabled() and k < 60:
        toca('#desfaz'); g.wait_for_timeout(15); k += 1
        if g.evaluate(CONTA)['h'] == 0 and g.evaluate(CONTA)['pecas'] == 0 and g.evaluate(CONTA)['paredes'] == 0 and g.evaluate(CONTA)['agua'] == 0: break
    d = g.evaluate(CONTA); diz('desfaz tudo até o mapa vazio', d == v, f'{k} passos')
    k = 0
    while g.locator('#refaz').is_enabled() and k < 60: toca('#refaz'); g.wait_for_timeout(15); k += 1
    d = g.evaluate(CONTA); diz('refaz tudo de volta', d == cheio and len(nomes()) == 1)
    # clima, guardar, arquivo, exportar
    g.locator('#abas [data-aba=clima]').click(); g.evaluate("()=>{const h=document.querySelector('#hora');h.value=21;h.dispatchEvent(new Event('input'));}"); foto('noite'); diz('hora do dia muda', g.evaluate('M.app.mapa.luz.hora') == 21)
    g.locator('#abas [data-aba=guardar]').click(); g.fill('#nome', 'Mapa de prova'); g.locator('#guardar').click(); g.wait_for_selector('#lista .ab', timeout=8000); diz('guarda no navegador', g.locator('#lista .ab').count() == 1); foto('guardar')
    pasta = tempfile.mkdtemp()
    with g.expect_download(timeout=15000) as dl: g.locator('#baixar').click()
    arq = os.path.join(pasta, 'prova.mapa'); dl.value.save_as(arq); diz('salva arquivo do projeto', os.path.getsize(arq) > 2000, f'{dl.value.suggested_filename}, {os.path.getsize(arq)//1024} KB')
    with g.expect_download(timeout=50000) as dl: g.locator('#exportar').click()
    png = os.path.join(pasta, 'prova.png'); dl.value.save_as(png)
    from PIL import Image
    im = Image.open(png); m = g.evaluate('[M.app.mapa.larg,M.app.mapa.alt,M.app.E.px]'); ex = im.convert('L').resize((60, 42)); lo, hi = ex.getextrema(); diz('exporta PNG no tamanho certo e com conteúdo', im.size == (m[0]*m[2], m[1]*m[2]) and hi - lo > 40, f'{im.size}, {os.path.getsize(png)//1024} KB')
    if fotos: im.convert('RGB').resize((1400, 980)).save(f'{fotos}/t_{modo}_export.jpg')
    # abrir o arquivo num mapa diferente devolve o mesmo mapa
    g.locator('#abas button').nth(0).click(); g.locator('#gerar').click(); g.wait_for_timeout(100); pronto(); g.set_input_files('#arquivo', arq); g.wait_for_function("M.app.pronto&&M.app.mapa.nome==='Mapa de prova'", timeout=8000); d = g.evaluate(CONTA); dif = [k for k in d if d[k] != cheio[k] and not (k == 'h' and abs(d[k]-cheio[k]) < 40)]; diz('abre o arquivo com tudo igual', not dif and nomes()[0][0] == 'Porto Velho', str(dif))
    ruim = os.path.join(pasta, 'ruim.mapa'); open(ruim, 'w').write('{"a":1}'); g.set_input_files('#arquivo', ruim); g.wait_for_timeout(200); diz('arquivo errado avisa e não quebra', 'não é um mapa' in g.inner_text('#recado') and g.evaluate("M.app.mapa.nome") == 'Mapa de prova'); erros[:] = [e for e in erros if 'não é um mapa' not in e]
    g.evaluate('M.app.salvaJa()'); g.wait_for_timeout(400); g.reload(); g.wait_for_timeout(200); pronto(); d = g.evaluate(CONTA); diz('recarregar a página devolve o mapa', d['pecas'] == cheio['pecas'] and d['agua'] == cheio['agua'])
    # zoom
    g.wait_for_timeout(700)
    z = g.evaluate('M.app.V.z')
    if modo == 'pc': g.mouse.move(900, 400); g.mouse.wheel(0, -400)
    else:
        for i in range(12): cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart' if i == 0 else 'touchMove', 'touchPoints': [{'x': 180-i*8, 'y': 200, 'id': 1}, {'x': 210+i*8, 'y': 200, 'id': 2}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
    g.wait_for_timeout(300); diz('zoom com roda ou pinça', g.evaluate('M.app.V.z') > z * 1.2); foto('zoom')
    sobra = g.evaluate("document.documentElement.scrollWidth-innerWidth"); diz('nada vaza para o lado', sobra <= 0); diz('sem erros no console', not erros, ' | '.join(erros[:5])); print('FALHAS:', falhas); b.close()
sys.exit(1 if falhas else 0)
