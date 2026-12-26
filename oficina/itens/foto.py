"""Fotos da bancada. Uso: python foto.py saida.png folha=espada-reta,frasco [de=0 n=60]   ou   python foto.py saida.png item=adaga [item=outro ...] [vista=1] [acesa] [celular]
Mostra os erros de cada modelo e o tempo por retrato. Termina em poucos segundos."""
import sys, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); a = sys.argv[2:]; its = [q[5:] for q in a if q.startswith('item=')]; mais = [q for q in a if not q.startswith('item=') and q != 'celular']; cel = 'celular' in a; W, H = (412, 860) if cel else (960, 640) if len(its) > 1 else (1280, 720)
U = 'file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), 'bancada.html')).replace('\\', '/')
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': W, 'height': H}); g.on('pageerror', lambda e: print('ERRO', str(e)[:600])); g.on('console', lambda m: print(m.type, m.text[:400]) if m.type == 'error' else None); F = []
    for i in its or [None]:
        g.goto(U + '?' + '&'.join(([f'item={i}', 't=5'] + ([] if cel or len(its) == 1 else ['meio'])) if i else ['x=1']) + ''.join('&' + q for q in mais)); g.wait_for_function('window.PRONTO', timeout=60000)
        if i: g.wait_for_timeout(1100 if any(q.startswith('vista') for q in mais) else 450); print(i, g.evaluate('window.INFO&&[INFO.vertices,INFO.pecas,INFO.vistas,INFO.acende]')); F.append(Image.open(io.BytesIO(g.screenshot())).convert('RGB'))
        else: print('ms por retrato', g.evaluate('window.TEMPO'), 'erros', g.evaluate('window.ERROS')); F.append(Image.open(io.BytesIO(g.screenshot(full_page=True))).convert('RGB'))
    n = min(3, len(F)); w, h = F[0].size; T = Image.new('RGB', (w * n, h * -(-len(F) // n))); [T.paste(f, (i % n * w, i // n * h)) for i, f in enumerate(F)]; T.save(sys.argv[1]); b.close()
