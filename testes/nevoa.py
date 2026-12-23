"""Prova da névoa do mestre.  python testes/nevoa.py <dentro|mundo|leve|casa> [pasta das fotos] [--cen dnd]"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
PARTE = sys.argv[1]; CEN = sys.argv[sys.argv.index('--cen') + 1] if '--cen' in sys.argv else 'dnd'; FOTOS = next((a for a in sys.argv[2:] if not a.startswith('--') and a != CEN), None); falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, flush=True); ok or falhas.append(nome)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); c = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True); g = c.new_page(); js = g.evaluate
    if PARTE == 'leve': g.add_init_script("localStorage.setItem('mapas-prefs',JSON.stringify({desemp:'leve',mov:false}))")
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html')
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); pronto(); foto = lambda n, p=None: FOTOS and (p or g).screenshot(path=f'{FOTOS}/nv_{PARTE}_{n}.jpg', type='jpeg', quality=88); espera = g.wait_for_timeout
    ponto = lambda x, y: js("([x,y])=>{const A=M.app,r=A.area(),p=A.Vi.on()?A.Vi.ponto(x,y):[(x-A.V.x)*A.V.z,(y-A.V.y)*A.V.z];return [p[0]+r.left,p[1]+r.top]}", [x, y])
    abertas = lambda: js("()=>{const m=M.app.mapa;let n=0;for(let y=.25;y<m.alt;y+=.5)for(let x=.25;x<m.larg;x+=.5)n+=!M.encoberto(M.app,x,y);return n}"); on = lambda: js("()=>!!(M.lar(M.app).veu||{}).on"); botao = lambda t: g.locator('[data-tela=fichas] button', has_text=t).first.click()
    if PARTE == 'casa':  # no mundo, a casa muda de lugar e o que já foi visto no andar de cima vai junto
        js(Path(__file__).with_name('mudar.js').read_text(encoding='utf8')); js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", CEN); pronto(); h = None
        for q in js("()=>M.app.Mu.D.lugares.filter(o=>o.tipo==='habitado'&&!o.c).slice(0,12).map(o=>[o.x,o.y])"):
            js("async([x,y])=>{const u=M.app.Mu;M.app.vista==='mesa'&&M.app.sai();await u.voa(x,y,u.zPara(17),100)}", q); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=40000); espera(900)
            h = js("()=>{const A=M.app,m=A.mapa,P=A.pac;for(const o of m.pecas){if(o.t||!P.por[o.p]||!M.tipoDeCasa(m.cenario,P.por[o.p])||o.x<7||o.y<7||o.x>m.larg-7||o.y>m.alt-7)continue;const r=M.receitaCasa(m,o,P);if(!r||Object.keys(r.nomes).length<2)continue;MUDA.casa=o;MUDA.ver(o,17);if(MUDA.destino(o,'vago'))return [o.x+m.ox,o.y+m.oy]}return null}")
            if h: break
        ACHA = "([x,y])=>{const m=M.app.mapa;MUDA.casa=m.pecas.find(o=>o.t&&Math.hypot(o.x+m.ox-x,o.y+m.oy-y)<.6)||null;return !!MUDA.casa}"; js("()=>{M.app.aba('gerar',false);M.app.E.mov=false}"); espera(250); g.click('#telhado button:last-child'); e = js('MUDA.tela(MUDA.casa.x,MUDA.casa.y)'); g.mouse.click(*e); espera(700); ve('a casa abriu', js(ACHA, h))
        SOBE = "()=>{const m=M.app.mapa,e=m.portais.find(p=>p.la&&MUDA.em(MUDA.casa,p.x,p.y));M.vaiAoAndar(e.la.z);return e.la.z}"; z = js(SOBE); chega = lambda: (g.wait_for_function(f'M.app.mapa.z==={z}&&M.app.pronto'), espera(400)); chega()
        js("()=>M.app.aba('fichas')"); botao('Névoa'); g.locator('[data-tela=fichas] .chave').first.click(); espera(300); ve('andar todo coberto', on() and abertas() == 0)
        alvo = js("()=>{const m=M.app.mapa,p=m.portais[0];return [p.x,p.y]}"); botao('Cômodo'); g.mouse.click(*ponto(*alvo)); espera(500); n = abertas(); VISTO = "([x,y])=>{const m=M.app.mapa,s=[];for(let v=-8;v<8;v+=.5)for(let u=-8;u<8;u+=.5)s.push(+!M.encoberto(M.app,x+u-m.ox+.01,y+v-m.oy+.01));return s.join('')}"; v0 = js(VISTO, h); ve('abriu um cômodo do andar', n > 0 and '1' in v0 and '0' in v0, n); ve('o cômodo fecha nas paredes e janelas', 'Aqui não' not in js("document.getElementById('recado').textContent")); ve('em volta do andar também está coberto', js('M.encoberto(M.app,-3,-3)')); foto('andar')
        js('M.app.vaiAndar(0)'); g.wait_for_function('M.app.mapa.z===0&&M.app.pronto'); espera(500); js(ACHA, h); g.click('#telhado button:first-child'); espera(500); js(ACHA, h); js("()=>{M.app.E.ferr='mover';M.app.aba('pintar',false)}"); espera(250); js('MUDA.ver(MUDA.casa,17)'); espera(200)
        d = js("MUDA.destino(MUDA.casa,'vago')"); p, q = js('MUDA.tela(MUDA.casa.x,MUDA.casa.y)'), js('([x,y])=>MUDA.tela(MUDA.casa.x+x,MUDA.casa.y+y)', d); g.mouse.move(*p); g.mouse.down(); g.mouse.move(*q, steps=8); g.mouse.up(); espera(400); h2 = [h[0] + d[0], h[1] + d[1]]; ve('a casa mudou', js(ACHA, h2), d)
        js("()=>{M.app.aba('gerar',false);MUDA.ver(MUDA.casa,17)}"); espera(300); g.click('#telhado button:last-child'); js(ACHA, h2); espera(400); g.mouse.click(*js('MUDA.tela(MUDA.casa.x,MUDA.casa.y)')); espera(700); js(ACHA, h2); ve('a escada foi junto', js('z=>M.vaiAoAndar(z)', z)); chega(); v1 = js(VISTO, h2); ve('o que foi visto foi junto', on() and v1 == v0, [v0.count('1'), v1.count('1')]); foto('andar_mudado'); b.close(); print('erros:', erros[:4] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
    if PARTE == 'mundo':
        js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", CEN); pronto(); js("async()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);await M.app.Mu.voa(L.x+30,L.y,M.app.Mu.zPara(24),200)}"); g.wait_for_function("M.app.vista==='mesa'", timeout=30000); espera(1500)
    else: js("async([c,t])=>{M.app.E.tipo=t;await M.app.gera({cenario:c,semente:'a1'})}", [CEN, 'dentro']); pronto()
    js("()=>M.app.aba('fichas')"); botao('Névoa'); g.locator('[data-tela=fichas] .chave').first.click(); espera(300); ve('liga e cobre tudo', on() and abertas() == 0, abertas())
    # janela dos jogadores
    with c.expect_page() as pj: botao('Abrir a tela dos jogadores')
    j = pj.value; j.set_viewport_size({'width': 1280, 'height': 760}); espera(600)
    luz = lambda x, y: j.evaluate("([x,y])=>{const c=document.querySelector('canvas'),k=c.width/window.opener.M.app.area().width,q=c.getContext('2d').getImageData(Math.round(x*k)-6,Math.round(y*k)-6,13,13).data;let s=[0,0,0],v=0,m=0;for(let i=0;i<q.length;i+=4){const l=q[i]*.3+q[i+1]*.59+q[i+2]*.11;m+=l;v+=l*l}const n=q.length/4;m/=n;return [m,Math.sqrt(Math.max(0,v/n-m*m))]}", [x, y])
    if PARTE == 'mundo':
        P = js("()=>[M.app.V.x+22,M.app.V.y+14]")
        js("p=>{M.app.fichas.mesa='nevoa';}", P)
    else: P = [16.5, 5.0]
    dentro = lambda q: (lambda r: (q[0] - r[0], q[1] - r[1]))(js("()=>{const r=M.app.area();return [r.left,r.top]}"))
    q = ponto(*P); foto('coberto'); foto('jog_coberto', j); m0 = luz(*dentro(q)); ve('os jogadores não veem nada', m0[1] < 4, m0)
    g.mouse.click(*q); espera(700); n1 = abertas(); ve('abre com um toque', n1 > 30, n1); foto('comodo'); foto('jog_comodo', j); m1 = luz(*dentro(q)); ve('os jogadores veem o que abriu', m1[1] > m0[1] and abs(m1[0] - m0[0]) > 3, [m0, m1])
    g.keyboard.press('Control+z'); espera(500); ve('desfaz', abertas() == 0); g.keyboard.press('Control+y'); espera(500); ve('refaz', abertas() == n1)
    g.keyboard.down('Alt'); g.mouse.click(*q); g.keyboard.up('Alt'); espera(400); ve('Alt cobre', abertas() < n1, abertas()); g.keyboard.press('Control+z'); espera(300)
    for nome, faz in (('Pincel', 20), ('Retângulo', 6), ('Laço', 24)):
        a0 = abertas(); g.locator('[data-tela=fichas] .grade4 button', has_text=nome).click(); x, y = q[0] - 60, q[1] + 140; g.mouse.move(x, y); g.mouse.down()
        import math
        for i in range(faz + 1): u = i / faz; g.mouse.move(*((x + 260 * u, y + 40 * u) if nome != 'Laço' else (x + 90 - 90 * math.cos(6.1 * u), y + 60 * math.sin(6.1 * u) + 60)))
        nome == 'Pincel' and foto('pincel'); g.mouse.up(); espera(450); n = abertas(); ve(nome, n > a0, [a0, n]); g.keyboard.press('Control+z'); espera(300); ve(f'desfaz {nome.lower()}', abertas() == a0, abertas())
    # herói anda, inimigo no escuro não aparece
    js("p=>{const F=M.app.fichas,h=M.ACERVO[M.app.mapa.cenario];F.poe({...h.personagem[0],k:'personagem',l:'a'},{x:p[0],y:p[1]});F.poe({...h.monstro[0],k:'monstro',l:'i'},{x:p[0]+9,y:p[1]+4});}", P); espera(600); a1 = abertas(); esc = js("()=>M.app.mapa.seres.map(s=>[s.l,M.encoberto(M.app,s.x,s.y)])"); ve('o herói enxerga em volta, o inimigo fica no escuro', dict(map(tuple, esc)) == {'a': False, 'i': True}, [a1, esc])
    js("()=>{const F=M.app.fichas,m=M.app.mapa,s=M.lar(M.app).seres.find(s=>s.l==='a'),a=M.aqui(M.app,s);F.move(s,{x:a.x+2,y:a.y})}"); espera(700); a2 = abertas(); ve('andar abre caminho', a2 >= a1, [a1, a2]); foto('heroi'); foto('jog_heroi', j)
    # guardar e abrir
    r = js("async()=>{const A=M.app,d=A.noMundo(),v=(d?A.mapa.mundo:A.mapa).veu,j=JSON.parse(JSON.stringify(await (d?M.empacotaMundo(A.mapa.mundo):M.empacota(A.mapa)))),n=d?await M.desempacotaMundo(j):await M.desempacota(j);return [JSON.stringify(M.veuDisco(v))===JSON.stringify(M.veuDisco(n.veu)),JSON.stringify(j.veu).length]}"); ve('salva e abre igual', r[0], f'{r[1]} letras')
    if PARTE != 'leve':
        botao('Segurar a imagem'); antes = j.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.5).length"); js("()=>{M.app.V.x+=4;M.app.pede()}"); espera(400); ve('segura a imagem dos jogadores', j.evaluate("document.querySelector('canvas').toDataURL('image/jpeg',.5).length") == antes); botao('Voltar a acompanhar'); js("()=>{M.app.V.x-=4;M.app.pede()}"); espera(300)
        js("()=>M.app.Vi.para(true)"); g.wait_for_function('M.app.Vi.on()&&M.app.pronto', timeout=60000); espera(2200); foto('inclinada'); foto('jog_inclinada', j); t = js("async()=>{const f=[];let u=performance.now();for(let i=0;i<60;i++){M.app.pede();await new Promise(r=>requestAnimationFrame(r));const a=performance.now();f.push(a-u);u=a}f.sort((a,b)=>a-b);return [f[30],f[57]]}"); ve('inclinada com a janela dos jogadores não trava', t[0] < 40, t)
        js("()=>M.app.Vi.para(false)"); espera(1200)
    # exportar como os jogadores veem
    g.locator('[data-tela=fichas] .chave', has_text='Névoa na imagem').click(); js("()=>M.app.aba('guardar')"); espera(500)
    with g.expect_download(timeout=60000) as d: g.click('#exportar')
    pronto(); FOTOS and d.value.save_as(f'{FOTOS}/nv_{PARTE}_exporta.webp'); ve('exporta com a névoa', js('M.ultimaExportacao.bytes') > 3e4, js('M.ultimaExportacao'))
    if PARTE == 'dentro':
        js("()=>{M.app.X.pts=[[-12,2],[0,2],[0,14],[-12,14]];M.app.X.forma='quadrado';M.app.E.lugar='aberto';M.app.aba('expandir')}"); a = js("()=>{const m=M.app.mapa;return m.ox}"); n0 = abertas(); js('M.app.abreArea()'); pronto(); espera(600); ve('o mapa cresce e a névoa fica no lugar', js('M.app.mapa.ox') < a and abertas() == n0, [n0, abertas()])
        js("()=>M.app.aba('fichas')"); botao('Abrir tudo'); espera(400); L = js('4*M.app.mapa.larg*M.app.mapa.alt'); ve('abre tudo', abertas() == L); g.keyboard.press('Control+z'); espera(300); ve('desfaz abrir tudo', abertas() == n0)
    b.close()
print('erros:', erros[:4] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
