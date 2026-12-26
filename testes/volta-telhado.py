"""Casa aberta na vista inclinada: a pessoa vai longe, a mesa é solta da memória e da placa, e na volta a casa está aberta e igual.
Uso: python testes/volta-telhado.py [cenario] [pasta das fotos]"""
import sys, io, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageFilter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); cen = sys.argv[1] if len(sys.argv) > 1 else 'dnd'; pasta = sys.argv[2] if len(sys.argv) > 2 else None; R = pathlib.Path(__file__).resolve().parents[1].as_posix(); ruins = []; erros = []
def ve(n, ok, x=''): print('certo ' if ok else 'RUIM  ', n, x, flush=True); ok or ruins.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1366, 'height': 768}); js = g.evaluate
    g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None)
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); mesa = lambda: (g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto&&(!M.app.Vi.on()||M.app.Vi.pronta())", timeout=60000), g.wait_for_timeout(1500))
    voa = lambda x, y, z=26: js("async([x,y,z])=>{M.app.sai();const u=M.app.Mu;await u.voa(x,y,u.zPara(z),250)}", [x, y, z])
    g.goto(f'file:///{R}/index.html'); pronto(); g.add_style_tag(content='#gestos,.dica,.vai-passear{display:none!important}'); js("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7',planeta:{continentes:7,gelo:true,relevo:true,cidades:2}})})}", cen); pronto()
    L = js("()=>{const l=M.app.Mu.D.lugares.filter(o=>o.k===1&&o.tipo==='habitado'&&!o.c&&!o.terreno),a=l[0],f=l.find(o=>Math.hypot(o.x-a.x,o.y-a.y)>3000);return [[a.x,a.y],[f.x,f.y]]}")
    voa(*L[0]); mesa(); js("()=>M.app.Vi.para(true)"); g.wait_for_timeout(1500); mesa()
    c = js("""()=>{const A=M.app,m=A.mapa,P=A.pac,l=m.pecas.filter(o=>!o.t&&P.por[o.p]&&M.tipoDeCasa(m.cenario,P.por[o.p])&&o.x>14&&o.y>14&&o.x<m.larg-14&&o.y<m.alt-14).sort((a,b)=>Math.hypot(a.x-m.larg/2,a.y-m.alt/2)-Math.hypot(b.x-m.larg/2,b.y-m.alt/2));for(const o of l){A.H.abre(m);const r=M.levanta(m,o,P);if(r){A.H.marca(r.faixa);A.H.fecha();A.marcaEdicao();A.mo.sujaPecas();A.pede();return [r.o.p,r.o.x+m.ox,r.o.y+m.oy]}A.H.fecha()}return null}"""); ve('abriu uma casa', bool(c), c)
    EST = f"(()=>{{const m=M.app.mapa,o=m.pecas.find(o=>o.p==='{c[0]}'&&Math.abs(o.x+m.ox-{c[1]})<.01&&Math.abs(o.y+m.oy-{c[2]})<.01),d=(x,y)=>Math.hypot(x+m.ox-{c[1]},y+m.oy-{c[2]})<4;return o?[o.t,m.paredes.filter(w=>d((w.x1+w.x2)/2,(w.y1+w.y2)/2)).length,m.pecas.filter(q=>d(q.x,q.y)).length].join():'sumiu'}})()"
    def foto(n):
        voa(c[1], c[2], 34); mesa(); g.wait_for_timeout(1500); r = js("()=>{const r=M.app.area();return {x:r.left,y:r.top,width:r.width,height:r.height}}"); i = Image.open(io.BytesIO(g.screenshot(clip=r))).convert('RGB'); i.save(f'{pasta}/{cen}_{n}.png') if pasta else None; return i
    foto('0'); a = foto('antes'); e0 = js(EST); ve('casa aberta, com parede dentro', e0.startswith('1,'), e0)
    voa(*L[1]); mesa(); js("()=>{M.app.sai();return M.app.Mu.voa(M.app.Mu.E.x,M.app.Mu.E.y,M.app.Mu.zMin(),300)}")
    try: g.wait_for_function('M.app.mapa.vazio', timeout=40000); s = True
    except Exception: s = False
    g.wait_for_timeout(7000); ve('do planeta, a mesa foi solta', s, js("JSON.stringify(CARGA.arredor.conta.map(q=>[q.nome,q.n,q.soltos]))"))
    d = foto('depois'); e1 = js(EST); ve('na volta a casa está como ficou', e0 == e1, [e0, e1]); q = ImageChops.difference(*[i.filter(ImageFilter.GaussianBlur(3)) for i in (a, d)]).convert('L'); n = sum(q.histogram()[24:]) / (q.width * q.height); ve('e com a mesma cara', n < .02, f'{n:.2%}')
    ve('sem erro na página', not erros, erros[:3]); b.close()
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(1 if ruins else 0)
