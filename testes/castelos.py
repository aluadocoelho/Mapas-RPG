"""Toda cidade murada tem castelo. Uso: python testes/castelos.py [marca=2] <semente> [semente...]  (cerca de 1 min por semente)
marca=2 (ou MARCA=2 no ambiente): no mundo novo, em que a cidade e o castelo crescem com o império (T-076)."""
import sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); ruim = 0; marca = next((int(a[6:]) for a in sys.argv[1:] if a.startswith('marca=')), int(os.environ.get('MARCA', 0))); sems = [a for a in sys.argv[1:] if not a.startswith('marca=')]  # marca: doc.planeta.cidades; com 2 o castelo cresce com o império
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(); g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto')
    for s in sems or ['7']:
        g.evaluate("async([s,n])=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s,...(n?{planeta:{continentes:7,gelo:true,relevo:true,cidades:n}}:{})})})}", [s, marca])
        n, tam, falta = g.evaluate("""async()=>{const u=M.app.Mu,L=u.D.lugares.filter(o=>o.g&&!M.terrenoDe(o)),tam={},falta=[],t0=performance.now();let n=0;for(const o of L){if(performance.now()-t0>80000)break;n++;const c=await u.mesa.planta(o);if(c.pal)tam[c.pal.L]=(tam[c.pal.L]||0)+1;else falta.push([o.n,o.k,o.g,o.x,o.y])}return [n+' de '+L.length,tam,falta]}""")
        ruim += len(falta); print('certo  ' if not falta else 'FALHOU ', 'semente', s, 'cidades vistas', n, 'castelos por largura', tam, 'sem castelo', falta, flush=True)
    b.close()
sys.exit(1 if ruim else 0)
