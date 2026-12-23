"""Prova da exportação: imagem leve, sem perda e vídeo, com o peso previsto antes.
python testes/exporta.py [pasta das fotos] [--cen dnd]"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
CEN = sys.argv[sys.argv.index('--cen') + 1] if '--cen' in sys.argv else 'dnd'; FOTOS = next((a for a in sys.argv[1:] if not a.startswith('--') and a != CEN), None); falhas, erros = [], []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, flush=True); ok or falhas.append(nome)
VE = """async u=>{const v=document.createElement('video');v.muted=true;v.src=u;await new Promise((ok,no)=>{v.onloadeddata=ok;v.onerror=()=>no(new Error('video nao abre'))});const c=document.createElement('canvas'),n=c.width=160;c.height=100;const g=c.getContext('2d'),le=async t=>{const veio=new Promise(r=>v.requestVideoFrameCallback(r));v.currentTime=t;await veio;g.drawImage(v,0,0,160,100);return g.getImageData(0,0,160,100).data},df=(a,b)=>{let s=0;for(let i=0;i<a.length;i++)s+=Math.abs(a[i]-b[i]);return s/a.length};await le(1);const a=await le(.001),b=await le(1.5/24),m=await le(2.5),z=await le(143.5/24);return {l:v.videoWidth,a:v.videoHeight,dura:v.duration,vizinho:df(a,b),meio:df(a,m),emenda:df(a,z)}}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True).new_page(); js = g.evaluate
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html')
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); pronto()
    peso = lambda: (g.wait_for_function("/Uns [0-9]/.test(document.querySelector('#qualTxt').textContent)", timeout=30000), js("(t=>{const q=t.match(/Uns ([0-9,]+) (KB|MB)/);return +q[1].replace(',','.')*(q[2]==='MB'?1e6:1e3)})(document.querySelector('#qualTxt').textContent)"))[1]
    def sai(formato, px=None):
        g.click(f'#formatos [data-v={formato}]'); px and g.click(f'#qualidades [data-v="{px}"]'); g.wait_for_timeout(100); p = peso()
        with g.expect_download(timeout=300000) as d: g.click('#exportar')
        pronto(); u = js('M.ultimaExportacao'); FOTOS and d.value.save_as(f'{FOTOS}/{formato}_{d.value.suggested_filename}'); return p, u, d.value
    js("async c=>{M.app.E.tipo='lago';await M.app.gera({cenario:c,semente:'a1'});M.app.aba('guardar')}", CEN); pronto(); g.wait_for_timeout(500)
    pl, ul, d = sai('leve', 100); ve('imagem leve', ul['tipo'] == 'image/webp' and d.suggested_filename.endswith('.webp'), ul); ve('peso previsto perto do real', .6 < pl / ul['bytes'] < 1.6, f"{pl/1e6:.1f} e {ul['bytes']/1e6:.1f} MB"); FOTOS and g.screenshot(path=f'{FOTOS}/tela.png')
    pp, up, d = sai('png', 100); ve('imagem sem perda', up['tipo'] == 'image/png' and up['l'] == ul['l'], up); ve('peso previsto perto do real', .7 < pp / up['bytes'] < 1.4, f"{pp/1e6:.1f} e {up['bytes']/1e6:.1f} MB"); ve('a leve pesa menos de um quarto', ul['bytes'] < up['bytes'] / 4, f"{up['bytes']/ul['bytes']:.1f} vezes menor")
    pv, uv, d = sai('video'); ve('vídeo', uv['tipo'] == 'video/webm' and uv['quadros'] == 144, uv); print('peso previsto', pv / 1e6, 'real', uv['bytes'] / 1e6)
    cam = d.path(); h = b.new_context().new_page(); destino = Path(FOTOS or cam.parent) / ('video_' + CEN + '.webm'); FOTOS and d.save_as(destino)
    import http.server, threading, functools
    class S(http.server.BaseHTTPRequestHandler):
        def do_GET(s):
            if s.path == '/': s.send_response(200); s.send_header('Content-Type', 'text/html'); s.end_headers(); s.wfile.write(b'<body>'); return
            c = Path(cam).read_bytes(); a, z = 0, len(c) - 1; r = s.headers.get('Range')
            if r: p = r.split('=')[1].split('-'); a = int(p[0]); z = int(p[1]) if p[1] else z
            s.send_response(206 if r else 200); s.send_header('Content-Type', 'video/webm'); s.send_header('Accept-Ranges', 'bytes'); r and s.send_header('Content-Range', f'bytes {a}-{z}/{len(c)}'); s.send_header('Content-Length', str(z - a + 1)); s.end_headers()
            try: s.wfile.write(c[a:z + 1])
            except OSError: pass
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), S); threading.Thread(target=srv.serve_forever, daemon=True).start(); h.goto(f'http://127.0.0.1:{srv.server_port}/'); r = h.evaluate(VE, '/v.webm'); ve('o vídeo abre, com o tamanho e a duração certos', abs(r['dura'] - 6) < .1 and r['l'] == uv['l'] and r['a'] == uv['a'], json.dumps(r)); ve('a cena se mexe e emenda', r['meio'] > .15 and r['emenda'] < r['meio'] * .8, ''); srv.shutdown()
    ve('a tela voltou ao normal', js("(t=>{const r=M.app.area();return Math.abs(t.width/t.height-r.width/r.height)<.02})(document.querySelector('#tela'))"))
    # inclinada
    js("()=>M.app.Vi.para(true)"); g.wait_for_function('M.app.Vi.on()&&M.app.pronto', timeout=60000); g.wait_for_timeout(1500); p, u, d = sai('leve'); ve('inclinada leve', u['tipo'] == 'image/webp', [p / 1e6, u]); p, u, d = sai('video'); ve('inclinada em vídeo', u['quadros'] == 144, [p / 1e6, u]); FOTOS and g.screenshot(path=f'{FOTOS}/inclinada.png')
    # o planeta
    js("()=>M.app.Vi.para(false)"); js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})});M.app.aba('guardar')}", CEN); g.wait_for_function("/Uns/.test(document.querySelector('#qualTxt').textContent)", timeout=20000); t = js("document.querySelector('#qualTxt').textContent"); p, u, d = sai('leve'); ve('planeta: o peso previsto aparece e chega perto', 'Uns ' in t and .4 < p / u['bytes'] < 2.5, [t[-40:], p / 1e6, u])
    b.close()
print('erros:', erros[:4] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
