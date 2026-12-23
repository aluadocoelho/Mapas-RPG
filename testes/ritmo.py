"""Mede o ritmo da tela enquanto se pinta e enquanto a água se move, no mapa grande. Uso: python testes/ritmo.py"""
import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1920, 'height': 1080}); g.on('pageerror', lambda e: print('ERRO', str(e)[:300]))
    g.goto('file:///' + __import__('pathlib').Path(__file__).resolve().parents[1].as_posix() + '/index.html'); g.wait_for_function('M.app&&M.app.pronto', timeout=30000)
    g.locator('#tamanhos button').last.click(); g.wait_for_timeout(300); g.wait_for_function('M.app.pronto'); print('mapa', g.evaluate('[M.app.mapa.larg,M.app.mapa.alt,M.app.mapa.pecas.length]'))
    MEDE = "ms=>new Promise(ok=>{const t=[];let a=performance.now(),f=a+ms;const q=n=>{t.push(n-a);a=n;n<f?requestAnimationFrame(q):ok({quadros:t.length,media:+(t.reduce((x,y)=>x+y,0)/t.length).toFixed(1),pior:+Math.max(...t).toFixed(1)})};requestAnimationFrame(q)})"
    print('parado, água em movimento', g.evaluate(MEDE, 2000)); g.locator('#abas button').nth(2).click()
    for f in ('Relevo', 'Floresta', 'Água', 'Estrada'):
        g.locator('#ferramentas button', has_text=f).first.click(); g.evaluate("window.__m=null;(" + MEDE + ")(2500).then(r=>window.__m=r)"); g.mouse.move(700, 300); g.mouse.down()
        for i in range(30): g.mouse.move(700 + i*20, 300 + (i % 10)*25, steps=2)
        g.mouse.up(); g.wait_for_function('window.__m'); print('pintando', f, g.evaluate('window.__m'))
    b.close()
