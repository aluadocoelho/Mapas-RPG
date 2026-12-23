"""Prova em outros navegadores.  python testes/navegadores.py <firefox|webkit|chrome> [pasta das fotos] [--url endereço] [--so gera pinta inclina nevoa exporta guarda mundo]
Precisa de: python -m playwright install firefox webkit"""
import sys, time
from urllib.parse import unquote
from pathlib import Path
from playwright.sync_api import sync_playwright
Q = sys.argv[1]; URL = sys.argv[sys.argv.index('--url') + 1] if '--url' in sys.argv else 'file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'; FOTOS = next((a for a in sys.argv[2:] if not a.startswith('--') and a != URL and a not in ('gera', 'pinta', 'inclina', 'nevoa', 'exporta', 'guarda', 'mundo')), None); falhas, erros = [], []; t0 = time.time()
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, f'{time.time() - t0:.0f}s', flush=True); ok or falhas.append(nome)
def tenta(nome, f):
    try: f()
    except Exception as e: ve(nome, False, str(e)[:300])
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']) if Q == 'chrome' else getattr(pw, Q).launch(headless=True)
    c = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True); g = c.new_page(); js = g.evaluate; g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' and 'access control checks' not in m.text else None); g.on('pageerror', lambda e: erros.append(str(e)[:400]))
    foto = lambda n: FOTOS and g.screenshot(path=f'{FOTOS}/{Q}_{n}.jpg', type='jpeg', quality=85); pronto = lambda t=60000: g.wait_for_function('()=>window.M&&M.app&&M.app.pronto', timeout=t)
    g.goto(URL); g.wait_for_timeout(1500); print(js("()=>{const x=document.createElement('canvas').getContext('webgl2');if(!x)return 'sem webgl2';const e=x.getExtension('WEBGL_debug_renderer_info');return [e&&x.getParameter(e.UNMASKED_RENDERER_WEBGL),!!x.getExtension('EXT_color_buffer_float'),!!x.getExtension('OES_texture_float_linear'),typeof VideoEncoder,typeof OffscreenCanvas,navigator.userAgent]}"))
    try: pronto(); ve('abre', True)
    except Exception as e: foto('abre'); ve('abre', False, [str(e)[:120], js("()=>document.body.innerText.slice(0,300)"), erros[:4]]); b.close(); sys.exit(1)
    # placa simples: a página pergunta se quer ficar na vista de cima
    print('leve', js("()=>[M.app.E.desemp,document.getElementById('recado').textContent]"))
    def gera():
        for cen in ('dnd', 'cthulhu', 'cyberpunk', 'moderno'): js("async c=>{M.app.E.tipo='habitado';await M.app.gera({cenario:c,semente:'a1'})}", cen); pronto(); g.wait_for_timeout(700); foto(cen)
        ve('gera os quatro cenários', js('M.app.mapa.pecas.length') > 20)
    def pinta():
        js("()=>{M.app.E.ferr='relevo';M.app.aba('pintar',false)}"); g.wait_for_timeout(300); h = "()=>{let s=0;for(const v of M.app.mapa.altura)s+=v;return s}"; a = js(h); g.mouse.move(760, 420); g.mouse.down(); g.mouse.move(900, 500, steps=12); g.mouse.up(); g.wait_for_timeout(400); d = js(h); g.keyboard.press('Control+z'); g.wait_for_timeout(400); ve('pinta e desfaz', d != a and abs(js(h) - a) < .01, [a, d]); 
    def inclina():
        js("()=>M.app.Vi.troca()"); g.wait_for_timeout(6000); n = g.locator('dialog[open] button, .convite button'); print('convite', n.count(), js('M.app.Vi.on()')); foto('inclinada'); ve('vista inclinada', js('M.app.Vi.on()'))
        r = js("async()=>{const A=M.app,t=[];let u=performance.now();for(let i=0;i<40;i++){A.Vi.motor&&A.pede();await new Promise(requestAnimationFrame);const n=performance.now();t.push(n-u);u=n}t.sort((a,b)=>a-b);return Math.round(t[20])}"); print('ms por quadro', r); js("()=>M.app.Vi.para(false)"); g.wait_for_timeout(500)
    def exporta():
        for f in ('png', 'video', 'leve'):
            js("()=>M.app.aba('guardar')"); g.wait_for_timeout(500); q = g.locator(f'#formatos [data-v={f}]')
            if not q.count() or not q.is_enabled(): print('sem o formato', f, js("()=>document.querySelector('#qualTxt').textContent")); continue
            q.click(); g.wait_for_function("()=>/Uns/.test(document.querySelector('#qualTxt').textContent)", timeout=30000)
            # o Firefox salva webp e já abre numa aba: vale como baixado, e o arquivo é lido de onde ele o pôs
            achou = []; ob = lambda d: achou.append((d.suggested_filename, d.path())); op = lambda p: achou.append((unquote(p.url.split('/')[-1]), unquote(p.url[8:]))) if p.url.startswith('file:') else None; g.on('download', ob); c.on('page', op); g.click('#exportar'); pronto(150000)
            for _ in range(80):
                if achou: break
                g.wait_for_timeout(250)
            g.remove_listener('download', ob); c.remove_listener('page', op); nome, onde = achou[0] if achou else ('', None); u = js('M.ultimaExportacao'); k = Path(onde).read_bytes()[:12] if onde else b''; tipo = 'png' if k[1:4] == b'PNG' else 'webp' if k[8:12] == b'WEBP' else 'jpg' if k[:2] == b'\xff\xd8' else 'webm' if k[:4] == b'\x1a\x45\xdf\xa3' else 'mp4' if k[4:8] == b'ftyp' else str(k); ve('exporta ' + f, u['bytes'] > 3e4 and nome.endswith(tipo), [nome, tipo, u])
    def nevoa():
        js("()=>M.app.aba('fichas')"); g.locator('[data-tela=fichas] button', has_text='Névoa').first.click(); g.locator('[data-tela=fichas] .chave').first.click(); g.wait_for_timeout(600); ve('névoa do mestre', js('M.app.veu.ativo()')); foto('nevoa'); g.locator('[data-tela=fichas] .chave').first.click()
    def guarda():
        n = js('M.app.mapa.pecas.length'); js('M.app.salvaJa()'); g.wait_for_timeout(1500); g.reload(); pronto(); g.wait_for_timeout(500); ve('reabre o que estava guardado', js('M.app.mapa.pecas.length') == n, [n, js('M.app.mapa.pecas.length')])
    def mundo():
        js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})}"); g.wait_for_timeout(4000); foto('mundo'); js("async()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);await M.app.Mu.voa(L.x+30,L.y,M.app.Mu.zPara(24),200)}"); g.wait_for_function("()=>M.app.vista==='mesa'", timeout=40000); g.wait_for_timeout(5000); foto('mesa'); ve('mundo, do planeta à mesa', js('M.app.mapa.pecas.length') > 20)
    for n, f in (('gera', gera), ('pinta', pinta), ('inclina', inclina), ('nevoa', nevoa), ('exporta', exporta), ('guarda', guarda), ('mundo', mundo)):
        if '--so' not in sys.argv or n in sys.argv: tenta(n, f)
    b.close()
print('erros:', erros[:6] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
