"""Todo mapa se guarda sozinho e reabre igual: cada tipo, nos quatro cenários. Uso: python testes/salva.py [cenario ...]"""
import sys, pathlib
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parents[1].as_posix(); cens = sys.argv[1:] or ['dnd', 'cthulhu', 'cyberpunk', 'moderno']; ruim = 0
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1280, 'height': 800}); er = []
    g.on('pageerror', lambda e: er.append(str(e)[:200])); g.goto('file:///' + R + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
    for c in cens:
        for t in g.evaluate('c=>M.TEMAS[c].tipos.map(t=>t.id)', c):
            n = len(er); r = g.evaluate("""async([c,t])=>{const A=M.app;Object.assign(A.E,{tipo:t,tam:'p',ajustes:{}});await A.gera({cenario:c,semente:'salva-'+c+t});const m=A.mapa;if(m.mundo)return null;
              await A.salvaJa();const u=await M.guarda.pega('ultimo');if(!u||!u.mapa)return ['nada guardado'];const v=await M.desempacota(u.mapa);
              const b=document.querySelector('#subir'),sobra=!!b&&!b.hidden;return [v.semente===m.semente&&v.pecas.length===m.pecas.length&&v.cenario===c?'':'guardou outro mapa: '+v.semente,sobra?'botão de subir ao mundo sobrando':'',m.pecas.length].filter(x=>x!=='')}""", [c, t]); g.wait_for_timeout(80)
            if r is None: continue
            ok = len(r) == 1 and isinstance(r[0], int) and len(er) == n; ruim += not ok; print('certo ' if ok else 'RUIM  ', c, t, r, er[n:][:1], flush=True)
    b.close()
print(ruim, 'RUINS'); sys.exit(1 if ruim else 0)
