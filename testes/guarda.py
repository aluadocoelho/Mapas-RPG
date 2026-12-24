"""Prova do guardador (sw.js) num servidor local: abre sem internet na segunda vez, avisa e troca de versão sem perder mapa, desliga, ?semguarda, e limpar o site não encosta nos mapas.
Uso: python testes/guarda.py. Copia o site para uma pasta temporária, então pode mudar a versão à vontade."""
import sys, pathlib, shutil, subprocess, tempfile, time, socket, urllib.request
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); R = pathlib.Path(__file__).resolve().parents[1]; T = pathlib.Path(tempfile.mkdtemp(prefix='guarda-')); ruins = []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'RUIM   ') + nome, extra, flush=True); (None if ok else ruins.append(nome))
for n in ('index.html', 'estilo.css', 'sw.js', 'sw-lista.js'): shutil.copy2(R / n, T / n)
for n in ('css', 'js', 'pecas', 'oficina', 'neural'):
    if (R / n).is_dir(): shutil.copytree(R / n, T / n, ignore=shutil.ignore_patterns('*.blend*', '*.png', '__pycache__'))
# o servidor do Python recusa quem chega com mais de 5 na fila, e o navegador pede tudo de uma vez
SRV = 'import sys,functools,http.server as h;S=h.ThreadingHTTPServer;S.request_queue_size=256;S(("127.0.0.1",int(sys.argv[1])),functools.partial(h.SimpleHTTPRequestHandler,directory=sys.argv[2])).serve_forever()'
serve = lambda: subprocess.Popen([sys.executable, '-c', SRV, str(P), str(T)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
versao = lambda: subprocess.run([sys.executable, str(T / 'oficina/versao.py')], capture_output=True, text=True, check=True)
versao(); s = socket.socket(); s.bind(('127.0.0.1', 0)); P = s.getsockname()[1]; s.close()
srv = serve(); U = f'http://127.0.0.1:{P}/'
for _ in range(50):
    try: urllib.request.urlopen(U + 'sw.js').read(); break
    except OSError: time.sleep(.1)
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); c = b.new_context(viewport={'width': 1200, 'height': 760}); g = c.new_page(); er = []; g.on('pageerror', lambda e: er.append(str(e)[:300])); js = g.evaluate
        pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto&&!M.app.ocupado', timeout=90000)
        def abre(q=''): t = time.time(); g.goto(U + q); pronto(); return round(time.time() - t, 1)
        g.route('**/js/motor.js', lambda r: r.abort()); g.goto(U); g.wait_for_timeout(500); ve('pedaço que não veio: diz e oferece tentar de novo', js("document.querySelector('#esperaTxt').textContent+document.querySelector('#esperaQuanto button').textContent") == 'Parte da página não chegouTentar de novo'); g.unroute('**/js/motor.js'); er.clear()
        a = abre(); g.wait_for_function("navigator.serviceWorker.controller&&CARGA.ligado()", timeout=60000); g.wait_for_timeout(2500)
        js("async()=>{await M.guarda.poe({id:'prova',nome:'Mapa de prova',cenario:'dnd',quando:1,mini:'',mapa:await M.app.empacota()});localStorage.setItem('mapas-favoritos',JSON.stringify({x:[1]}))}")
        meu = "async()=>{const m=await M.guarda.pega('prova');return !!m&&m.nome==='Mapa de prova'&&!!m.mapa&&localStorage.getItem('mapas-favoritos')==='{\"x\":[1]}'}"
        p = js("async()=>CARGA.fala({t:'peso'})"); ve('guardou o site depois de abrir', p['peso'] > 1e6, f"{p['peso'] / 1e6:.1f} MB, falta {len(p['falta'])} pacotes")
        c.set_offline(True); srv.terminate(); srv.wait(); d = abre(); ve('abre sem internet na segunda vez', True, f'{a}s na primeira, {d}s sem rede'); ve('o mapa guardado continua', js(meu)); c.set_offline(False)
        srv = serve(); time.sleep(1)
        # versão nova: só um arquivo muda
        f = T / 'js/leve.js'; f.write_bytes(f.read_bytes() + b'\nwindow.VNOVA=1;\n'); versao(); abre(); ve('a versão velha segue até a pessoa aceitar', not js("!!window.VNOVA"))
        g.wait_for_function("/vers\u00e3o nova/.test(document.querySelector('#recado').innerText)", timeout=60000); ve('avisa que tem versão nova', True)
        with g.expect_navigation(timeout=60000): g.click('#recado button')
        pronto(); ve('Atualizar troca de verdade', js("!!window.VNOVA")); ve('o mapa guardado passou pela atualização', js(meu))
        # publicação pela metade: a lista diz uma coisa e o arquivo é outro
        f.write_bytes(f.read_bytes() + b'window.VMEIA=1;\n'); versao(); f.write_bytes(f.read_bytes() + b'//outra\n'); abre(); g.wait_for_timeout(5000); ve('publicação pela metade não entra', not js("/vers\u00e3o nova/.test(document.querySelector('#recado').innerText)") and js("!!window.VNOVA&&!window.VMEIA"))
        abre('?semguarda'); ve('?semguarda abre direto da rede', js("!!window.M.app.pronto"))
        abre(); js("async()=>{await CARGA.larga()}"); ve('limpar o site não encosta nos mapas', js(meu) and js("async()=>!(await caches.keys()).some(k=>/^mapas-/.test(k))"))
        abre(); js("async()=>{await CARGA.desliga()}"); abre(); g.wait_for_timeout(3500); ve('desligado continua desligado', js("async()=>!(await navigator.serviceWorker.getRegistrations()).length&&!CARGA.ligado()") and js(meu))
        js("localStorage.removeItem('mapas-semguarda')"); versao(); abre(); g.wait_for_function("navigator.serviceWorker.controller", timeout=60000)
        # o jeito de desligar para todo mundo
        k = T / 'sw.js'; k.write_text(k.read_text(encoding='utf8').replace('const DESLIGA = false', 'const DESLIGA = true'), encoding='utf8'); js("async()=>{for(const r of await navigator.serviceWorker.getRegistrations())await r.update()}"); g.wait_for_timeout(2500)
        ve('DESLIGA apaga o guardado e sai de cena', js("async()=>!(await caches.keys()).some(k=>/^mapas-/.test(k))") and js(meu)); ve('sem erro na página', not er, er[:3]); b.close()
finally: srv.terminate(); srv.wait(); print('a cópia da prova ficou em', T)
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(bool(ruins))
