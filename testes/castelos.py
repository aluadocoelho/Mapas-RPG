"""Toda cidade murada tem castelo. Uso: python testes/castelos.py <semente> [semente...]  (cerca de 1 min por semente)"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); ruim = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(); g.goto('file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto')
    for s in sys.argv[1:] or ['7']:
        g.evaluate("async s=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s})})}", s)
        n, tam, falta = g.evaluate("""async()=>{const u=M.app.Mu,L=u.D.lugares.filter(o=>o.g),tam={},falta=[],t0=performance.now();let n=0;for(const o of L){if(performance.now()-t0>80000)break;n++;const c=await u.mesa.planta(o);if(c.pal)tam[c.pal.L]=(tam[c.pal.L]||0)+1;else falta.push([o.n,o.k,o.g,o.x,o.y])}return [n+' de '+L.length,tam,falta]}""")
        ruim += len(falta); print('certo  ' if not falta else 'FALHOU ', 'semente', s, 'cidades vistas', n, 'castelos por largura', tam, 'sem castelo', falta, flush=True)
    b.close()
sys.exit(1 if ruim else 0)
