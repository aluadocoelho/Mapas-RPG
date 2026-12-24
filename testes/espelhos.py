"""Vidro e espelho no aperto.  python testes/espelhos.py <muitos|leve|sem|exporta|primeira> [pasta das fotos]
muitos: 60 espelhos no mesmo mapa, só dois refletem a cena e o quadro não dispara. leve: modo leve com placa, igual ao completo. sem: desenho pelo processador. exporta: imagem das duas vistas com vidro e espelho. primeira: a primeira foto depois de abrir, em ladeira, igual à segunda."""
import sys, statistics as st
from pathlib import Path
from playwright.sync_api import sync_playwright
PARTE = sys.argv[1]; FOTOS = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2][:2] != '--' else None; falhas, erros = [], []
def ve(n, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + n, extra, flush=True); ok or falhas.append(n)
# a casa de prova: seis materiais com face de fora, chão encerado, vidro, vitral e dois espelhos
CASA = """async([cen,n])=>{const A=M.app,m=M.novoMapa({cenario:cen,tipo:'aberto',semente:'casa',larg:30,alt:22}),P=M.pincel,q=M.peleDe({dnd:5,cthulhu:15,cyberpunk:31,moderno:42}[cen]),c={dnd:[3,5,1],cthulhu:[7,8,11],cyberpunk:[13,18,110],moderno:[22,20,111]}[cen];P.enche(m,3,3,27,19,q.canal,false,q.id);[[3,3,27,3],[3,19,27,19],[3,3,3,19],[27,3,27,19]].forEach((l,i)=>P.parede(m,...l,0,c[i%3]));P.parede(m,6,8,12,8,0,101);P.parede(m,18,8,24,8,0,103);
 if(n===2){P.parede(m,6,14,12,14,0,106);P.parede(m,15,5,15,17,0,106)}else for(let i=0;i<n;i++){const x=5+i%10*2.2,y=5+Math.floor(i/10)*2.3,g=i*.7;m.paredes.push({x1:x,y1:y,x2:x+Math.cos(g)*1.5,y2:y+Math.sin(g)*1.5,t:0,m:106})}
 const pac=A.mo.pecas(),b=pac.fam.barril;if(b)for(let i=0;i<6;i++)m.pecas.push({p:b[0].id,x:7+i*3,y:15.2,g:0,e:1,f:false});P.poca(m,20,14,1.6);await A.assume(m)}"""
MEDE = """async n=>{const A=M.app,V=A.Vi,r=[],gl=A.mo.gl,px=new Uint8Array(4);for(let i=0;i<n+12;i++){V.C.g+=.03;const t=performance.now();A.desenha();gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);if(i>11)r.push(performance.now()-t);if(i%8===7)await new Promise(f=>setTimeout(f))}r.sort((a,b)=>a-b);return r[r.length>>1]}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] if PARTE == 'sem' else ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1280, 'height': 760}, accept_downloads=True).new_page(); js = g.evaluate
    if PARTE == 'leve': g.add_init_script("localStorage.setItem('mapas-prefs',JSON.stringify({desemp:'leve',mov:false}))")
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400])); g.goto('file:///' + (sys.argv[sys.argv.index('--raiz') + 1] if '--raiz' in sys.argv else Path(__file__).resolve().parents[1].as_posix()) + '/index.html')
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=240000); pronto(); foto = lambda n: FOTOS and g.screenshot(path=f'{FOTOS}/esp_{n}.jpg', type='jpeg', quality=88, timeout=120000)
    def lado(v):
        if js('M.app.Vi.on()') != v: g.click(f"#olhar [data-v={'lado' if v else 'cima'}]", timeout=120000); g.wait_for_timeout(500)
        if v and not js('M.app.Vi.on()') and g.locator('#convite.on').count(): g.locator('#convite button:not(.forte)').first.click(timeout=60000) # em placa simples a página pergunta antes
        g.wait_for_function('s=>M.app.Vi.on()===s&&(!s||(Math.abs(M.app.Vi.C.i-M.app.Vi.A.i)<1e-3&&M.app.Vi.C.i>.4))', arg=v, timeout=240000); g.wait_for_timeout(1500); pronto()
    def casa(cen, n): lado(False); js(CASA, [cen, n]); pronto(); g.wait_for_timeout(1500)
    if PARTE == 'muitos':
        T = {}
        for volta in range(3):
            for n in (0, 2, 60): casa('dnd', n); lado(True); js(MEDE, 6); T.setdefault(n, []).append(js(MEDE, 40)); k = js('M.app.Vi.motor.reflexos()'); volta or (ve(f'{n} espelhos: no máximo dois refletem a cena', k <= 2 and (n < 60 or k > 0), k), foto(f'muitos_{n}'))
        a, d, s = (st.median(T[n]) for n in (0, 2, 60)); print('quadro inclinado, sem espelho, com 2 e com 60:', *(f'{x:.1f} ms' for x in (a, d, s)), T); ve('60 espelhos custam como dois', s < d * 1.35, f'{s/d:.2f} vez'); ve('ordem do vidro intacta', js("(l=>l.every((v,i)=>!i||l[i-1]>=v-1e-6))(M.app.Vi.motor.ordemVidro().map(v=>typeof v==='number'?v:v.d))"))
    if PARTE == 'leve':
        CMP = """async()=>{const A=M.app,gl=A.mo.gl,le=()=>{const l=gl.drawingBufferWidth,a=gl.drawingBufferHeight,b=new Uint8Array(l*a*4);gl.readPixels(0,0,l,a,gl.RGBA,gl.UNSIGNED_BYTE,b);return b};A.desenha();const p=le(),r=A.area(),c=gl.canvas,k=c.width/r.width,V=A.V;A.mo.quadro({x:Math.round((V.x+A.mapa.ox)*V.z*k)/(V.z*k)-A.mapa.ox,y:Math.round((V.y+A.mapa.oy)*V.z*k)/(V.z*k)-A.mapa.oy,z:V.z*k,l:c.width,a:c.height},{...A.opcoes(),beira:0,tempo:0});const q=le();let s=0,n=0;for(let i=0;i<p.length;i+=4){const d=Math.abs(p[i]-q[i])+Math.abs(p[i+1]-q[i+1])+Math.abs(p[i+2]-q[i+2]);s+=d;if(d>40)n++}return [+(s/p.length).toFixed(3),+(n/p.length*400).toFixed(3)]}"""
        ve('modo leve ligado', js('M.app.mo.nivel') == 1)
        for cen in ('dnd', 'cthulhu', 'cyberpunk', 'moderno'):
            casa(cen, 2); g.wait_for_function('M.app.folha.pronta()', timeout=60000); g.wait_for_timeout(400); d = js(CMP); ve(f'{cen}: folhas do modo leve iguais ao desenho completo', d[0] < 1.2 and d[1] < .6, d); foto('leve_' + cen)
            js("()=>{const A=M.app,m=A.mapa,P=M.pincel;A.H.abre(m);const q=M.pelesDe(m.cenario)[7],r=P.enche(m,8,9,13,13,q.canal,false,q.id);P.parede(m,20,10,24,10,0,M.murosDe(m.cenario)[4].id);A.H.marca(r);A.mo.suja(r);A.H.fecha();A.mo.sujaPecas();A.marcaEdicao()}"); g.wait_for_timeout(1500); g.wait_for_function('M.app.folha.pronta()', timeout=60000); g.wait_for_timeout(400); d = js(CMP); ve(f'{cen}: depois de pintar material novo', d[0] < 1.2 and d[1] < .6, d)
        lado(True); ve('no leve o espelho devolve o céu', js('M.app.Vi.motor.reflexos()') == 0); foto('leve_inclinada')
    if PARTE == 'sem':
        print('aparelho', js('[M.app.aparelho.nome,M.app.mo.nivel]')); casa('dnd', 2); g.wait_for_function('M.app.folha.pronta()', timeout=240000); foto('sem_cima'); ve('de cima abre sem placa', not erros, erros[:2])
        if g.locator('#olhar [data-v=lado]').is_enabled(): lado(True); g.wait_for_timeout(6000); ve('inclinada abre sem placa, espelho com o céu', js('M.app.Vi.motor.reflexos()') == 0 and not erros, erros[:2]); foto('sem_inclinada')
    if PARTE == 'exporta':
        for cen in ('dnd', 'cyberpunk'):
            for v in (False, True):
                casa(cen, 2); lado(v); js("M.app.aba('guardar')"); g.wait_for_timeout(500); g.click('#formatos [data-v=png]')
                with g.expect_download(timeout=300000) as d: g.click('#exportar')
                pronto(); u = js('M.ultimaExportacao'); c = Path(FOTOS or '.') / f"export_{cen}_{'inclinada' if v else 'cima'}.png"; FOTOS and d.value.save_as(c); ve(f"{cen}, {'inclinada' if v else 'de cima'}: exporta com vidro e espelho", u['bytes'] > 2e5 and u['l'] > 500, u)
    if PARTE == 'primeira':
        d = js("""async()=>{const A=M.app;A.parado=true;await A.Vi.prepara('dnd');const I=A.Vi.motor;const m=M.novoMapa({cenario:'dnd',tipo:'aberto',semente:'lad',larg:20,alt:16}),Q=M.POR_Q;m.luz.nevoa=0;for(let y=0;y<m.a;y++)for(let x=0;x<m.l;x++)m.altura[y*m.l+x]=2.4-1.2*Math.sin(y/Q*.33);[106,107,101,103].forEach((k,i)=>M.pincel.parede(m,3+i*3,8,6+i*3,8,0,k));A.mo.tema='dnd';A.mo.mapa(m);A.mo.termina();I.sinc();const f=async()=>{const c=await I.foto({x:9,y:8,z:50,g:.4,i:.95,h:2,fov:.42},{hora:12,nevoa:0,chuva:0,grade:0,tempo:0,fundo:'#1d1a16',linha:'#3a362c'},700,460);return c.getContext('2d').getImageData(0,0,700,460).data};const a=await f(),b=await f();let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>24)n++;return [n,I.reflexos()]}"""); ve('a primeira foto já sai com espelho, metal e vidro', d[0] < 60 and d[1] > 0, d)
    ve('sem erro na página', not erros, erros[:4]); b.close(); print('falhas:', falhas or 'nenhuma'); sys.exit(len(falhas))
