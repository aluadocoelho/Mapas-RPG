"""Prova dos Ajustes, da busca, dos favoritos, da volta e da régua: cada escolha muda alguma coisa na hora e continua lá depois de recarregar; no celular nada vaza da tela.
Uso: python testes/ajustes.py [pasta das fotos] [pc|celular]"""
import sys, pathlib
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); U = (pathlib.Path(__file__).resolve().parents[1] / 'index.html').as_uri(); fotos = sys.argv[1] if len(sys.argv) > 1 else None; ruins = []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'RUIM   ') + nome, extra, flush=True); (None if ok else ruins.append(nome))
# a tela do mapa em 40 x 30 tons, para saber se o desenho mudou
TOM = "()=>new Promise(k=>{M.app.pede();requestAnimationFrame(()=>requestAnimationFrame(()=>{const a=M.app.area(),z=M.app.V.z,r=M.app.mo.retrato({x:M.app.V.x,y:M.app.V.y,z:z*120/a.width,l:120,a:80},{...M.app.opcoes(),grade:0,tempo:0});let s=0;for(let i=0;i<r.b.length;i+=4)s+=r.b[i]+r.b[i+1]+r.b[i+2];k(s/(r.b.length/4))}))})"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for nome, op in (('pc', dict(viewport={'width': 1366, 'height': 768})), ('celular', dict(viewport={'width': 390, 'height': 800}, device_scale_factor=2, has_touch=True, is_mobile=True))):
        if len(sys.argv) > 2 and sys.argv[2] != nome: continue
        g = b.new_context(**op).new_page(); js = g.evaluate; er = []; g.on('pageerror', lambda e: er.append(str(e)[:300])); pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto&&!M.app.ocupado', timeout=90000)
        def mesa():
            try: g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=60000)
            except Exception: print('não chegou à mesa:', js("(()=>{const a=M.app,u=a.Mu,r=a.area();return JSON.stringify({vista:a.vista,quieto:u.quieto,parado:u.parado,porQ:u.porQ,zMesa:a.zMesa(),faltam:u.faltam,E:[u.E.x,u.E.y,u.E.z],pronto:a.pronto,ocupado:a.ocupado,gesto:!!a.gesto,area:[r.width,r.height],recado:document.querySelector('#recado').textContent})})()"), er[:3], flush=True); raise
        def foto(n): g.wait_for_timeout(350); fotos and g.screenshot(path=f'{fotos}/ajustes-{nome}-{n}.png')
        g.goto(U); pronto(); g.wait_for_timeout(600)
        js("async()=>{const m=await M.app.gera({cenario:'dnd',tipo:'habitado',semente:'prova'});M.app.mapa.luz.nevoa=.6;M.app.mapa.luz.hora=9;M.app.pede()}"); pronto(); js("M.app.aba('ajustes')"); g.wait_for_timeout(400); foto('1')
        chave = lambda t: g.locator('[data-tela=ajustes] .chave', has_text=t).first.click()
        if nome == 'pc':
            a = js(TOM); chave('Sombras'); c = js(TOM); ve('Sombras muda o desenho na hora', abs(a - c) > .5, f'{a:.1f} para {c:.1f}'); chave('Névoa e chuva'); d = js(TOM); ve('Névoa e chuva muda o desenho, e o mapa guarda o clima', abs(c - d) > 1 and js('M.app.mapa.luz.nevoa') == .6, f'{c:.1f} para {d:.1f}')
        w = js("document.querySelector('#tela').width"); g.locator('#desemp button', has_text='Alta').click(); g.wait_for_timeout(500); ve('Alta desenha com mais pontos', js("document.querySelector('#tela').width") > w, f"{w} para {js('document.querySelector(chr).width'.replace('chr', repr('#tela')))}")
        t0 = js("parseFloat(getComputedStyle(document.documentElement).fontSize)"); g.locator('[data-tela=ajustes] [aria-label="Tamanho da letra"] button', has_text='Maior').click(); g.wait_for_timeout(300); ve('Letra maior', js("parseFloat(getComputedStyle(document.documentElement).fontSize)") > t0 * 1.2)
        chave('Contraste forte'); g.wait_for_timeout(300); foto('letra'); vaza = js("()=>[...document.querySelectorAll('#painel *,#barra *,#abas *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&e.checkVisibility&&e.checkVisibility()&&(r.right>innerWidth+1||r.left<-1)&&!e.closest('.rola,.lugares,.tipos,#cenarios,#tipos')}).map(e=>e.id||e.className||e.tagName).slice(0,6)")
        ve('mexer lá embaixo no painel não rola a página', js("[document.documentElement.scrollTop,document.body.scrollTop,scrollY]") == [0, 0, 0] and js("document.querySelector('#palco').getBoundingClientRect().top") >= 0)
        ve('com a letra maior nada sai da tela', not vaza and js("document.documentElement.scrollWidth<=innerWidth"), vaza)
        g.locator('[data-tela=ajustes] [aria-label="Movimento"] button', has_text='Pouco').click(); g.locator('[data-tela=ajustes] [aria-label="Medida do quadrado"] button', has_text='5 pés').click(); ve('5 pés por quadrado', js("M.distancia(M.app.E,6)") == '30 pés', js("M.distancia(M.app.E,6)")); g.wait_for_timeout(300)
        g.reload(); pronto(); g.wait_for_timeout(400); ve('tudo continua depois de recarregar', js("(()=>{const c=M.cfg(M.app.E),r=document.documentElement;return c.letra===1.3&&c.contraste===1&&c.calmo===1&&c.un==='pés'&&M.app.E.desemp==='alta'&&r.hasAttribute('data-calmo')&&r.hasAttribute('data-contraste')&&matchMedia('(prefers-reduced-motion:reduce)').matches})()"))
        js("()=>{M.app.aba('ajustes')}"); g.locator('[data-tela=ajustes] [aria-label="Tamanho da letra"] button', has_text='Normal').click(); chave('Contraste forte'); g.locator('#desemp button', has_text='Automática').click()
        js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})}"); pronto(); g.wait_for_timeout(500)
        if nome == 'pc': g.keyboard.press('/')
        else: g.click('#abreBusca')
        g.wait_for_timeout(300); alvo = js("M.app.Mu.D.lugares.filter(o=>o.k===0)[1].n"); ve('a busca abre com o cursor no campo', js("document.activeElement.closest('#busca')!==null")); foto('busca'); g.keyboard.type(js("s=>s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()", alvo)); g.wait_for_timeout(200); ve('acha sem acento e sem maiúscula', js("document.querySelector('#busca li b').textContent") == alvo, alvo)
        g.keyboard.press('Enter'); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=60000); g.wait_for_timeout(2600); ve('a barra de escala usa a medida escolhida', js("/ (pés|mi)$/.test(document.querySelector('#escala').textContent.trim())"), js("document.querySelector('#escala').textContent")); ve('voa até a mesa do lugar', alvo in js("document.querySelector('#onde').textContent"), js("document.querySelector('#onde').textContent"))
        g.click('#favorita'); ve('favorita o lugar', js("M.rumo.favs().map(f=>f.n)") == [alvo]); foto('mesa')
        g.click('#medir'); r = js("(()=>{const r=document.querySelector('#palco').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()"); n = js("M.app.H.pode()[0]"); g.mouse.move(r[0] - 60, r[1]); g.mouse.down(); g.mouse.move(r[0] + 60, r[1], steps=4); g.mouse.up(); q = js("(()=>{const r=M.rumo.reta;return r?Math.hypot(r.b.x-r.a.x,r.b.y-r.a.y)*M.app.V.z:0})()"); ve('a régua mede o que foi arrastado e não mexe no mapa', abs(q - 120) < 3 and js("M.app.H.pode()[0]") == n, f'{q:.0f} de 120 pontos'); foto('regua'); g.click('#medir')
        js("async()=>{const o=M.app.Mu.D.lugares.filter(o=>o.k===0)[3];await M.rumo.vai(o)}"); mesa(); g.wait_for_timeout(2600); outro = js("document.querySelector('#onde').textContent"); g.click('#volta1'); g.wait_for_timeout(1200); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=60000); g.wait_for_timeout(600)
        ve('volta ao lugar anterior', alvo in js("document.querySelector('#onde').textContent") and alvo not in outro); ve(f'{nome}: sem erro na página', not er, er[:3]); g.context.close()
    b.close()
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(bool(ruins))
