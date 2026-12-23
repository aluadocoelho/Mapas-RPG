"""Gera imagens de prova dos mapas no Chrome.
Uso: python testes/imagens.py <pasta de saída> <cenario:tipo:semente[:hora]> ... [--zoom x,y,z] [--tam m] [--clima neve|deserto|selva|vulcao] [--chuva 0..1]"""
import sys, time, re
from playwright.sync_api import sync_playwright
args = sys.argv[1:]; out = args.pop(0); zoom = None; tam = 'm'; aj = '{}'; clima = ''; chuva = None
for f in ('--zoom', '--tam', '--aj', '--clima', '--chuva'):
    if f in args:
        i = args.index(f); v = args[i+1]; del args[i:i+2]
        if f == '--zoom': zoom = [float(t) for t in v.split(',')]
        elif f == '--tam': tam = v
        elif f == '--clima': clima = v
        elif f == '--chuva': chuva = float(v)
        else: aj = v
JS = '''async ([cen,tipo,sem,hora,zoom,tam,aj,clima,chuva])=>{ const mo=window.mo||(window.mo=M.Motor(document.getElementById('c'))); mo.tema=cen; const T=M.tamanhoDe(tipo,tam); let pac=null, t0=performance.now();
 if(!PAC[cen]) await new Promise(r=>{const s=document.createElement('script'); s.src='../pecas/'+cen+'.js'; s.onload=s.onerror=r; document.head.append(s);}); await mo.prepara(cen); if(PAC[cen]) pac=await mo.carregaPecas(cen,PAC[cen]);
 const t1=performance.now(); const m=M.gera({cenario:cen,tipo,semente:sem,larg:T[0],alt:T[1],clima,ajustes:JSON.parse(aj)},pac); const t2=performance.now(); mo.mapa(m); const z=Math.min(1400/m.larg,980/m.alt); const v=zoom?{x:zoom[0],y:zoom[1],z:zoom[2],l:1400,a:980}:{x:0,y:0,z,l:1400,a:Math.round(m.alt*z)};
 mo.quadro(v,{hora:hora===null?m.luz.hora:hora,nevoa:m.luz.nevoa,chuva:chuva===null?m.luz.chuva:chuva,grade:0}); const px=new Uint8Array(4); const nm=document.getElementById('nm'); nm.width=1400; nm.height=980; await document.fonts.load(M.fonteNomes(cen)); M.escreveNomes(nm.getContext('2d'),m,x=>(x-v.x)*v.z,y=>(y-v.y)*v.z,v.z); mo.gl.readPixels(0,0,1,1,mo.gl.RGBA,mo.gl.UNSIGNED_BYTE,px); return {carrega:Math.round(t1-t0),gera:Math.round(t2-t1),desenha:Math.round(performance.now()-t2),erro:mo.gl.getError(),rede:mo.temRede,pecas:m.pecas.length,...mo.info()}; }'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--allow-file-access-from-files'])
    g = b.new_page(viewport={'width': 1400, 'height': 980}); g.on('console', lambda m: print('C', m.text[:600])); g.on('pageerror', lambda e: print('E', str(e)[:900])); g.goto('file:///' + __import__('pathlib').Path(__file__).resolve().parents[1].as_posix() + '/testes/motor.html')
    for a in args:
        q = a.split(':'); r = g.evaluate(JS, [q[0], q[1], q[2], float(q[3]) if len(q) > 3 else None, zoom, tam, aj, clima, chuva]); print(a, r); g.screenshot(path=f"{out}/{q[0]}-{q[1]}-{q[2]}{'-' + clima if clima else ''}{'-z' if zoom else ''}.png")
    b.close()
