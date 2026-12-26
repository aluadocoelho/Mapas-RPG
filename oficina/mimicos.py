"""Mímicos do mapa: tira os retratos dos modelos de oficina/mimicos e monta um pacote por estilo (modelos/mimicos-<estilo>.js), mais os modelos para ver em 3D (modelos/mimicos.js).
python oficina/mimicos.py ; depois python oficina/versao.py. Usa a placa de vídeo por um Chrome sem janela."""
import sys, os, io, base64, json, tempfile, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); R = pathlib.Path(__file__).resolve().parents[1]; FORMAS = ['bau', 'barril', 'estante', 'porta', 'venda', 'geladeira']; ESTILOS = ['guloso', 'carne', 'predador']
# c: de cima, para o mapa; f: de frente e um pouco do alto, para a vista inclinada e as listas
POSES = {'c': ({'cima': True}, [1.31, 0, 0]), 'f': ({}, [.42, -.42, 0])}
pag = '<!doctype html><meta charset="utf-8"><body>' + ''.join(f'<script src="{(R / "oficina" / a).as_uri()}"></script>' for a in ('itens/sorte.js', 'itens/kit.js', 'itens/desenho.js', 'mimicos/modelos-mimicos.js')) + '''<script>const mo=M.MotorItem(document.createElement('canvas'));window.png=(n,p,rot,l)=>mo.retrato({id:'mimico_'+n,forma:'mimico_'+n,cenario:'dnd',p,rot},l).toDataURL();window.PRONTO=1</script>'''
with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
    f = pathlib.Path(td) / 'm.html'; f.write_text(pag, encoding='utf8'); b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--allow-file-access-from-files']); g = b.new_page(); g.on('pageerror', lambda e: print('ERRO', str(e)[:400])); g.goto(f.as_uri()); g.wait_for_function('window.PRONTO', timeout=30000)
    for e in ESTILOS:
        d = {}
        for n in FORMAS:
            d[n] = {}
            for k, (p, rot) in POSES.items():
                im = Image.open(io.BytesIO(base64.b64decode(g.evaluate('([n,p,r,l])=>png(n,p,r,l)', [n, {'estilo': e, 'aberto': True, **p}, rot, 256]).split(',')[1]))).convert('RGBA'); s = io.BytesIO(); im.save(s, 'WEBP', lossless=True, method=6); d[n][k] = 'data:image/webp;base64,' + base64.b64encode(s.getvalue()).decode()
        q = R / f'modelos/mimicos-{e}.js'; q.write_text(f'/* Feito por oficina/mimicos.py */\n(window.M.MIMICOS=window.M.MIMICOS||{{}}).{e}=' + json.dumps(d, separators=(',', ':')) + ';\n', encoding='utf8', newline='\n'); print(q.name, q.stat().st_size // 1024, 'KB')
    b.close()
q = R / 'modelos/mimicos.js'; q.write_text('/* Feito por oficina/mimicos.py a partir de oficina/mimicos. Não edite aqui. */\n' + (R / 'oficina/mimicos/modelos-mimicos.js').read_text(encoding='utf8').replace('\r', ''), encoding='utf8', newline='\n'); print(q.name, q.stat().st_size // 1024, 'KB')
