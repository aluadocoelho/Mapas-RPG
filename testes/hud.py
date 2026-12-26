"""Prova da tela: em cada situação do jogo, no computador e no celular, nada por cima de nada, nada cortado, tudo do tamanho do dedo.
Uso: python testes/hud.py [temas|solto|mundo|mesa|inclinada|loja|cena|jogador|ficha] [pc|cel|deitado|estreito] [--cen dnd] [pasta das fotos]"""
import sys, os, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); PARTES = ['temas', 'solto', 'mundo', 'mesa', 'inclinada', 'loja', 'cena', 'jogador', 'ficha']; TELAS = {'pc': (1280, 720, 0), 'cel': (412, 860, 1), 'deitado': (860, 412, 1), 'estreito': (360, 640, 1), 'largo': (1920, 1080, 0)}
a = sys.argv[1:]; cen = a.pop(a.index('--cen') + 1) if '--cen' in a else 'dnd'; so = [q for q in a if q in PARTES] or PARTES; telas = [q for q in a if q in TELAS] or ['pc', 'cel']; fotos = next((q for q in a if q not in PARTES + list(TELAS) + ['--cen']), None); falhas, erros = [], []
def ve(n, ok, x=''): print(('certo  ' if ok else 'FALHOU ') + n, x if not ok else '', flush=True); ok or falhas.append(n)
URL = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')
# olha a tela: cada peça flutuante contra as outras, contra a borda, e o tamanho do que se toca
OLHA = """toque=>{const ve=e=>{const s=getComputedStyle(e),r=e.getBoundingClientRect();if(s.visibility==='hidden'||s.display==='none'||r.width<2||r.height<2)return null;for(let q=e;q;q=q.parentElement)if(+getComputedStyle(q).opacity<.05)return null;return r},nome=e=>e.id?'#'+e.id:(e.className&&e.className.baseVal===undefined?'.'+String(e.className).split(' ')[0]:e.tagName)+(e.title?'['+e.title.slice(0,24)+']':e.textContent?'['+e.textContent.trim().slice(0,18)+']':'');
 const soltas=[...document.querySelectorAll('#palco>*, #palco>div>*, #olhar .mais')].filter(e=>e.tagName!=='CANVAS'&&!['mundo','beira','espera'].includes(e.id)&&getComputedStyle(e).position==='absolute'&&getComputedStyle(e).pointerEvents!=='none').map(e=>[e,ve(e)]).filter(q=>q[1]),P=document.querySelector('#palco').getBoundingClientRect(),bate=[],fora=[];
 for(let i=0;i<soltas.length;i++){const [e,r]=soltas[i];if(r.left<P.left-1||r.top<P.top-1||r.right>P.right+1||r.bottom>P.bottom+1)fora.push(nome(e));for(let j=i+1;j<soltas.length;j++){const [f,s]=soltas[j];if(e.contains(f)||f.contains(e))continue;const w=Math.min(r.right,s.right)-Math.max(r.left,s.left),h=Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top);if(w>2&&h>2)bate.push(nome(e)+' x '+nome(f))}}
 const F=document.querySelector('#faixa').getBoundingClientRect();for(const e of document.querySelectorAll('#faixa button')){const r=ve(e);if(r&&(r.right>F.right+1||r.left<F.left-1))fora.push(nome(e))}const miudo=[],corta=[];for(const e of document.querySelectorAll('button,a[href],input:not([type=file]):not([type=range]),[role=button]')){const r=ve(e);if(!r||e.disabled||r.bottom<0||r.top>innerHeight||r.right<0||r.left>innerWidth)continue;if(e.id==='puxa')continue;if((toque?Math.min(r.width,r.height)<34||r.width*r.height<1480:r.width<22||r.height<22)&&!e.closest('p'))miudo.push(nome(e)+' '+Math.round(r.width)+'x'+Math.round(r.height));if(e.scrollWidth>e.clientWidth+2&&e.tagName==='BUTTON'&&getComputedStyle(e).overflow!=='visible')corta.push(nome(e))}
 return {bate,fora,miudo:[...new Set(miudo)],corta:[...new Set(corta)],rola:document.documentElement.scrollWidth>innerWidth+1}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for tn in telas:
        L, A, toque = TELAS[tn]; cx = b.new_context(viewport={'width': L, 'height': A}, has_touch=bool(toque), is_mobile=bool(toque), device_scale_factor=2 if toque else 1); g = cx.new_page(); js = g.evaluate; espera = g.wait_for_timeout
        g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); toca = lambda x, y: g.touchscreen.tap(x, y) if toque else g.mouse.click(x, y)
        def olha(n):
            espera(500); r = js(OLHA, bool(toque)); q = f'{tn} {n}: '; ve(q + 'nada por cima de nada', not r['bate'], r['bate']); ve(q + 'nada fora da tela', not r['fora'] and not r['rola'], r['fora']); ve(q + 'tudo do tamanho do dedo', not r['miudo'], r['miudo'][:14]); ve(q + 'nenhum rótulo cortado', not r['corta'], r['corta'])
            if fotos: g.screenshot(path=f'{fotos}/{tn}-{n}.png')
        def mesa():
            if js("M.app.vista") == 'mesa': return
            js("async c=>{M.app.E.tipo='mundo';await M.app.gera({cenario:c,semente:'aurora'})}", cen); pronto(); olha_mundo(); js("()=>{const u=M.app.Mu,o=u.todos().filter(o=>o.k<=1)[0];u.poeCam(o.x,o.y,26);u.acorda()}"); g.wait_for_function("M.app.vista==='mesa'&&!M.app.mo.obras()", timeout=60000); espera(900)
        def olha_mundo():
            if 'mundo' in so: olha('mundo')
        g.goto(URL, wait_until='commit'); pronto(); espera(600)
        if 'temas' in so:
            for c in ('dnd', 'cthulhu', 'cyberpunk', 'moderno'):
                js("async c=>{M.app.E.tipo='habitado';await M.app.gera({cenario:c,semente:'a1'})}", c); pronto(); espera(900)
                for papel in ('jogador', 'mestre'):
                    js("p=>{document.querySelector('#papel').click();document.querySelector('#entrada .'+p).click()}", papel); espera(500); q = js("()=>{const h=document.querySelector('h1'),b=document.querySelector('#papel').getBoundingClientRect(),r=document.createRange();r.selectNodeContents(h);const t=r.getBoundingClientRect();return t.width?b.left-t.right:99}"); ve(f'{tn} {c}: o título não encosta em "{papel}"', q >= 6, q); js("M.app.aba('fichas')"); olha(f'{c} {papel}')
        if 'solto' in so: olha('primeira visita'); js("()=>{const e=document.querySelector('#gestos button');e&&e.click()}"); espera(500); [(js("n=>M.app.aba(n)", n), olha('aba ' + n)) for n in ('gerar', 'pintar', 'clima', 'guardar', 'ajustes')]
        js("()=>{const e=document.querySelector('#gestos button');e&&e.click()}")
        if set(so) - {'solto', 'temas'}: mesa(); js("M.app.aba('gerar')")
        if 'mesa' in so: olha('mesa')
        if 'loja' in so:
            q = js("()=>{const A=M.app,m=A.mapa,p=m.pecas.map(p=>[Math.hypot(p.x-m.larg/2,p.y-m.alt/2),p]).sort((a,b)=>a[0]-b[0]).map(q=>q[1]).find(q=>M.comercio.tem(A.pac.por[q.p].familia));if(!p)return null;const r=A.area();A.vaiPara(A.prende({...A.V,x:p.x-r.width/A.V.z/2,y:p.y-r.height/A.V.z/2}),0);return [r.left+(p.x-A.V.x)*A.V.z,r.top+(p.y-A.V.y)*A.V.z]}")
            if q: espera(300); toca(*q); espera(900); ve(f'{tn}: o cartão da loja abriu', js("!!M.app.fichaLugar.aberta")); olha('loja'); g.keyboard.press('Escape'); espera(400)
        if 'ficha' in so: js("()=>{const A=M.app,r=A.area(),x=A.V.x+r.width/A.V.z/2,y=A.V.y+r.height/A.V.z/2;A.aba('fichas');const s=A.fichas.poe({k:'personagem',n:'Ana',s:'',t:1,c:'#7a4fc0',l:'a',v:[8,10]},{x,y});A.fichas.escolhe(null)}"); olha('aba fichas'); js("()=>{const A=M.app;A.fichas.escolhe(M.lar(A).seres.at(-1).id)}"); olha('ficha aberta'); js("()=>{const A=M.app;A.fichas.escolhe(null);A.fichas.mesa='tesouro';A.fichas.monta(true)}"); olha('tesouros'); js("()=>{const A=M.app,m=A.mapa,s=M.limpaSer({k:'bau',n:'Baú',oc:1,pf:'bau',te:{it:[{n:'Espada longa',i:'espada-longa',q:1}]},...M.deLa(A,m.larg/2,m.alt/2)});M.mexe(A,[{m:M.lar(A),d:s}]);A.fichas.escolhe(s.id)}"); olha('tesouro aberto'); js("()=>{const A=M.app;A.fichas.mesa='fichas';A.fichas.escolhe(null)}")
        if 'inclinada' in so: g.click('#olhar [data-v=lado]'); g.wait_for_function("M.app.Vi.on()&&M.app.Vi.pronta()&&!M.app.Vi.aguarda", timeout=60000); espera(800); olha('inclinada'); g.click('#olhar [data-v=cima]') if js("!!document.querySelector('#olhar [data-v=cima]')") else js("M.app.Vi.para(false)"); espera(700)
        if 'cena' in so: js("M.app.aba('guardar')"); js("()=>{M.cenas.cria('Emboscada')}"); g.wait_for_function("M.app.mapa.cena&&M.app.pronto", timeout=60000); espera(6500); olha('cena'); js("M.cenas.sai()"); g.wait_for_function("M.app.mapa.mundo&&M.app.pronto", timeout=60000); espera(800)
        if 'jogador' in so: js("()=>{document.querySelector('#papel').click()}"); olha('entrada'); js("()=>document.querySelector('#entrada .jogador').click()"); espera(500); olha('jogador')
        cx.close()
    ve('nenhum erro no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else f'FALHAS {len(falhas)}'); sys.exit(bool(falhas))
