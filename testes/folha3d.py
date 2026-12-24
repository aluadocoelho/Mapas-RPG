"""Folha de fotos das peças na vista inclinada: cada peça de dois lados, a 25, 47 e 65 graus, com o motor de verdade.
  python testes/folha3d.py <cenario> <saida.jpg> [ids ou famílias...] [--modelos outro.js] [--colunas 2] [--notas notas.json] [--lado 230] [--vistas 25,47,65] [--giros 32,212]"""
import sys, os, io, json
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
a = sys.argv[1:]; op = {}
for k in ('--modelos', '--colunas', '--notas', '--lado', '--vistas', '--giros', '--z', '--cheio'):
    if k in a: i = a.index(k); op[k[2:]] = a[i + 1]; del a[i:i + 2]
CEN, SAIDA, IDS = a[0], a[1], a[2:]; LADO = int(op.get('lado', 230)); COL = int(op.get('colunas', 2)); NOTAS = json.load(open(op['notas'], encoding='utf-8')) if 'notas' in op else {}
VIS = [(float(g), float(i)) for g in op.get('giros', '32,212').split(',') for i in op.get('vistas', '25,47,65').split(',')]; erros = []; Z = float(op.get('z', 0)); CHEIO = op.get('cheio') == '1'
AQUI = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
def fotos(ids=None, modelos=None, cen=CEN, vistas=VIS, lado=LADO):
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1100, 'height': 900})
        g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:300]))
        if modelos: g.route('**/modelos/%s.js' % cen, lambda r: r.fulfill(body=open(modelos, encoding='utf-8').read(), content_type='text/javascript'))
        g.goto('file:///' + AQUI.replace('\\', '/') + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=30000)
        g.evaluate("""async c=>{const m=M.novoMapa({cenario:c,tipo:'aberto',semente:'folha',larg:40,alt:40});for(let i=0;i<m.chaoA.length;i+=4)m.chaoA[i+1]=255;await M.app.assume(m)}""", CEN if cen is None else cen); g.wait_for_function('M.app.pronto')
        g.click('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.7', timeout=30000); g.wait_for_timeout(500)
        g.add_style_tag(content='body>*:not(#palco):not(:has(#palco)){visibility:hidden!important} #palco *:not(canvas){visibility:hidden!important}')
        P = g.evaluate('()=>Object.values(M.app.pac.por).filter(q=>!q.chato).map(q=>[q.id,q.familia,q.lx,q.ly,q.altura])'); lista = [p for p in P if not ids or p[0] in ids or p[1] in ids]; r = {}
        for p in lista:
            t = max(p[2], p[3]) * 1.12 + p[4] * .7; z = Z or lado / t; g.evaluate('c=>{M.app.Vi.motor.cheio=c}', CHEIO)
            g.evaluate("([p,h])=>{const A=M.app;A.mapa.pecas=[{p,x:20,y:20+h*.0,g:0,e:1,f:0,t:[1,1,1]}];A.mo.sujaPecas&&A.mo.sujaPecas();A.mo.vez&&A.mo.vez.pecas++;}", [p[0], p[4]]); im = []
            for gi, inc in vistas:
                cx = g.evaluate("""([z,gi,inc,h])=>{const A=M.app,r=document.querySelector('#palco').getBoundingClientRect(),V=A.V,C=A.Vi.C,G=Math.PI/180;C.g=A.Vi.A.g=gi*G;C.i=A.Vi.A.i=inc*G;V.z=z;V.x=20-r.width/z/2;V.y=20-r.height/z/2;A.Vi.motor.sinc();A.desenha();const q=A.Vi.ponto(20,20,h*.45);return [r.left+q[0],r.top+q[1]]}""", [z, gi, inc, p[4]])
                g.wait_for_timeout(60); s = g.screenshot(clip=dict(x=cx[0] - lado / 2, y=cx[1] - lado / 2, width=lado, height=lado)); im.append(Image.open(io.BytesIO(s)).convert('RGB'))
            r[p[0]] = im
        b.close(); return r
def fonte(t):
    try: return ImageFont.truetype('segoeui.ttf', t)
    except OSError: return ImageFont.load_default()
def folha(r, saida, col=COL, notas=NOTAS):
    n = max(len(v) for v in r.values()); L = next(iter(r.values()))[0].width; W = n * L + 12; H = L + 26; lin = (len(r) + col - 1) // col; F = Image.new('RGB', (W * col, H * lin), '#211b16'); d = ImageDraw.Draw(F); f = fonte(15)
    for k, (i, im) in enumerate(r.items()):
        x, y = k % col * W, k // col * H; d.text((x + 6, y + 3), i + ('   ' + notas[i] if i in notas else ''), fill='#e8d9b8', font=f)
        for j, q in enumerate(im): F.paste(q, (x + j * L, y + 24))
    F.save(saida, quality=88)
if __name__ == '__main__':
    r = fotos(IDS, op.get('modelos')); folha(r, SAIDA); print(len(r), 'peças', SAIDA, 'erros:', erros[:3] or 'nenhum')
