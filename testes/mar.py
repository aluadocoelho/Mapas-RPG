"""Cidade no fundo do mar (js/cidade-mar.js) dentro do mundo: chega, olha, mexe, guarda e vai embora.
Uso: python testes/mar.py <pasta> <parte ou foto> [...]
  partes: longe, chega, inclina, noite, guarda, memoria, cena, mestre, celular
  foto: nome,chave=valor,...   chaves: sem, qual, z, lado, i, g, hora, dx, dy, painel, grade, longe (zoom do mundo), inteira (pontos por quadrado: a cidade toda pelo motor, sem a tela), globo (1, com longe), lugar (palacio, praca, templo, mercado, naufragio, jardim, cupula)"""
import sys, io, os, time, json, base64
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8', line_buffering=True); pasta, pede = sys.argv[1], sys.argv[2:] or ['longe', 'chega', 'inclina', 'noite', 'guarda', 'memoria']; os.makedirs(pasta, exist_ok=True)
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')).replace('\\', '/'); erros, falhas = [], 0; t0 = time.time(); PARTES = {}
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
ABRE = "s=>M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s,planeta:{continentes:7,gelo:true,relevo:true,cidades:2,mar:1}})})"
INFO = "()=>{const t=(M.app.mapa.terrenos||[]).find(t=>t.id==='mar');if(!t)return '';const i=t.planta.dados.mar.info;return [i.plano,'casas '+i.casas,'cúpulas '+i.cup,'peças '+i.pecas,(M.app.Mu.mesa.tempos.terreno||[]).map(Math.round)].join(', ')}"
# compara a área editável com a mesma área montada de novo a partir do que está guardado (a mesma conta de testes/mundo.py)
CONFERE = """async()=>{const a=M.app,m=a.mapa,n=await a.Mu.mesa.junta(m.ox,m.oy,m.larg,m.alt);let h=0,c=0;for(let i=0;i<m.altura.length;i++)h=Math.max(h,Math.abs(m.altura[i]-n.altura[i]));for(let i=0;i<m.chaoA.length;i++){if(m.chaoA[i]!==n.chaoA[i])c++;if(m.chaoB[i]!==n.chaoB[i])c++}
 const den=(x,y)=>x>=0&&y>=0&&x<m.larg&&y<m.alt,P=l=>l.filter(o=>den(o.x,o.y)).map(o=>[o.p,o.x.toFixed(2),o.y.toFixed(2),o.g.toFixed(2),o.e.toFixed(2)].join()).sort().join(';');return {ok:h<.001&&!c&&P(m.pecas)===P(n.pecas),h:+h.toFixed(4),c,p:P(m.pecas)===P(n.pecas)}}"""
# texturas na placa, por tamanho pedido (a mesma conta de testes/memoria_floresta.py)
CONTA = """(()=>{const G=WebGL2RenderingContext.prototype,B={0x8058:4,0x8229:1,0x822B:2,0x881A:8,0x822D:2,0x822F:4,0x822E:4,0x8230:8,0x8814:16,0x81A6:4,0x1908:4,0x8C43:4,0x8C3A:4},t=new Map(),at={};window.TEX=t;
const bi=G.bindTexture;G.bindTexture=function(a,x){at[a]=x;return bi.call(this,a,x)};const p=(a,v)=>{const x=at[a>=0x8515&&a<=0x851A?0x8513:a];if(x)t.set(x,Math.max(v,t.get(x)||0))};
const s2=G.texStorage2D;G.texStorage2D=function(a,n,f,l,h){p(a,l*h*(B[f]||4)*(n>1?1.334:1));return s2.call(this,a,n,f,l,h)};const s3=G.texStorage3D;G.texStorage3D=function(a,n,f,l,h,d){p(a,l*h*d*(B[f]||4)*(n>1?1.334:1));return s3.call(this,a,n,f,l,h,d)};
const i2=G.texImage2D;G.texImage2D=function(...a){const im=a.length<8?a[5]:null;p(a[0],(im?(im.width||0)*(im.height||0):a[3]*a[4])*(B[a[2]]||4));return i2.apply(this,a)};const d=G.deleteTexture;G.deleteTexture=function(x){t.delete(x);return d.call(this,x)}})()"""
# quadros: a maior espera entre dois quadros, para saber se a página parou
QUADROS = "()=>{const q=window.QD={l:[],on:1};let u=performance.now();const f=t=>{const n=performance.now();q.l.push([n-u,n]);u=n;if(q.on)requestAnimationFrame(f)};requestAnimationFrame(f)}"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--enable-precise-memory-info', '--js-flags=--expose-gc']); g = b.new_context(viewport={'width': 1400, 'height': 900}, accept_downloads=True).new_page(); js = g.evaluate
    def ouve(p): p.on('console', lambda m: erros.append(m.text[:700]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text and 'GL Driver' not in m.text else None); p.on('pageerror', lambda e: erros.append((str(e) + ' @ ' + str(e.stack or ''))[:900]))
    ouve(g); estado = {'sem': None, 'onde': None}; pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000)
    def espera(e, t=60000, n=''):
        try: g.wait_for_function(e, timeout=t); return True
        except Exception: print('ERROS', erros[:6], js("()=>[M.app.vista,M.app.pronto,M.app.ocupado,!!(M.app.mapa&&M.app.mapa.terrenos),M.falhasTroca,M.app.mo.gl.isContextLost()]")); diz('esperava ' + (n or e[:90]), False); return False
    def mundo(sem):
        if estado['sem'] != sem: js(ABRE, sem); espera("M.app.pronto&&M.app.vista==='mundo'", 90000); estado.update(sem=sem, onde=None)
    def acha(i): return js("i=>{const l=M.app.Mu.D.lugares.filter(o=>o.terreno==='mar');const o=window.O=l[i%l.length];return o&&[o.n,o.porte,o.x,o.y,l.length]}", i)
    def vai():
        js("async()=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(24),200)}"); ok = espera("M.app.vista==='mesa'&&M.app.pronto&&(M.app.mapa.terrenos||[]).some(t=>Math.hypot(M.app.mapa.ox+t.x-O.x,M.app.mapa.oy+t.y-O.y)<4)", 50000, "a cidade na mesa"); return ok and espera("!M.app.mo.obras()", 60000, 'o relevo pronto')
    ASSENTA = "!M.app.mo.obras()&&(!M.app.Vi.on()||M.app.Vi.pronta())"
    def poe(z=11., hora=13., lado=0, g_=20., i=47., dx=0., dy=0., lugar=''):
        js("""([z,h,lado,gi,inc,dx,dy,lu])=>{const A=M.app,m=A.mapa,r=A.area(),t=m.terrenos.find(t=>t.id==='mar');if(lu){const q=t.planta.dados.mar.lugares.find(l=>l.tipo===lu);if(q){dx+=q.x;dy+=q.y}}if(!!lado!==A.Vi.on())A.Vi.para(!!lado);if(m.mundo)m.mundo.luz.hora=h;m.luz.hora=h;A.V.z=z;A.V.x=t.x+dx-r.width/z/2;A.V.y=t.y+dy-r.height/z/2;if(lado){for(const C of [A.Vi.C,A.Vi.A]){C.g=gi*Math.PI/180;C.i=inc*Math.PI/180}}A.vaiPara(A.prende({...A.V}),0);A.pede();window.ALVO=[m.ox+t.x+dx,m.oy+t.y+dy,z]}""", [z, hora, lado, g_, i, dx, dy, lugar]); g.wait_for_timeout(900)
        for _ in range(8):  # a área da mesa anda atrás da câmera: repete até o alvo ficar no meio
            if js("()=>{const A=M.app,r=A.area(),m=A.mapa,[x,y,z]=ALVO,X=x-m.ox-r.width/z/2,Y=y-m.oy-r.height/z/2;A.V.z=z;const q=A.prende({x:X,y:Y,z}),ok=Math.hypot(q.x-X,q.y-Y)<1;A.vaiPara(q,0);A.pede();return ok}"): break
            g.wait_for_timeout(700)
        g.wait_for_timeout(1300); espera(ASSENTA, 60000, 'a vista assentar'); g.wait_for_timeout(900)
    def painel(v, grade=0): js("([p,q])=>{const r=document.body.classList.contains('recolhido');if(r===!!p)document.querySelector('#puxa').click();M.app.E.grade=q}", [v, grade]); g.wait_for_timeout(450)
    foto = lambda n: g.screenshot(path=os.path.join(pasta, n + '.jpg'), type='jpeg', quality=88)
    def tira(f):
        v = lambda n, p: type(p)(f.get(n, p)); mundo(v('sem', '7')); o = acha(v('qual', 0)); painel(v('painel', 0), v('grade', 0))
        if v('inteira', 0.):
            if estado['onde'] != o:
                if not vai(): return
                estado['onde'] = o
            u = js("""async([z,h,L])=>{const A=M.app,mo=A.mo,n=await A.Mu.mesa.junta(O.x-L/2,O.y-L/2,L,L),t=A.opcoes();mo.mapa(n,false,true);if(mo.termina)mo.termina();const r=mo.retrato({x:0,y:0,z,l:L*z,a:L*z},{...t,hora:h,tempo:9,grade:0,beira:0,veu:null,mundo:false});mo.mapa(A.mapa);A.pede();const c=document.createElement('canvas');c.width=c.height=L*z;c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(r.b.buffer||r.b),L*z,L*z),0,0);return c.toDataURL('image/jpeg',.88)}""", [v('inteira', 0.), v('hora', 13.), int(v('lado_', 176))]); open(os.path.join(pasta, f['nome'] + '.jpg'), 'wb').write(base64.b64decode(u.split(',')[1])); print('foto  ', f['nome'], o, js(INFO), f'{time.time()-t0:.0f}s'); return
        if v('longe', 0.): js("g=>document.querySelector('#modo [data-m=\"'+g+'\"]').click()", v('globo', 0)); js("async z=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,z<0?u.zMin():u.zPara(z),200)}", v('longe', 0.)); g.wait_for_timeout(int(v('espera', 5000))); estado['onde'] = None
        else:
            if estado['onde'] != o:
                if not vai(): return
                estado['onde'] = o
            poe(v('z', 11.), v('hora', 13.), v('lado', 0), v('g', 20.), v('i', 47.), v('dx', 0.), v('dy', 0.), v('lugar', ''))
        foto(f['nome']); print('foto  ', f['nome'], o, js(INFO), f'{time.time()-t0:.0f}s')

    # ---------- partes
    luz = lambda: js("()=>{M.app.desenha();const c=document.createElement('canvas');c.width=140;c.height=90;const x=c.getContext('2d');x.drawImage(document.querySelector('#tela'),0,0,140,90);const d=x.getImageData(0,0,140,90).data;let s=0,m=0;for(let i=0;i<d.length;i+=4){const v=.3*d[i]+.59*d[i+1]+.11*d[i+2];s+=v;if(v>150)m++}return [s/(d.length/4),m]}")
    def longe():
        mundo('7'); n = js("()=>M.app.Mu.D.lugares.filter(o=>o.terreno==='mar').map(o=>[o.n,o.porte,o.x,o.y])"); diz('de três a seis no planeta', 3 <= len(n) <= 6, n); acha(1); painel(0)
        for nome, z in (('longe-regiao', .3), ('longe-pais', .03), ('longe-arredores', 5.)):
            js("async z=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(z),200)}", z); g.wait_for_timeout(7000); foto(nome)
        js("async()=>{const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(.012),200)}"); js("document.querySelector('#modo [data-m=\"1\"]').click()"); g.wait_for_timeout(3500); foto('longe-globo'); js("document.querySelector('#modo [data-m=\"0\"]').click()"); g.wait_for_timeout(600); estado['onde'] = None
    def chega():
        mundo('7'); o = acha(1); painel(0); js("async()=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x+4000,O.y,u.zPara(.4),200)}"); g.wait_for_timeout(2500)
        for vez in ('primeira', 'segunda'):
            js(QUADROS); js("async()=>{const u=M.app.Mu;window.T0=performance.now();await u.voa(O.x,O.y,u.zPara(24),1600);window.T1=performance.now()}"); espera("M.app.vista==='mesa'&&M.app.pronto&&(M.app.mapa.terrenos||[]).some(t=>t.id==='mar')", 60000, 'a cidade'); a = js('performance.now()'); espera('!M.app.mo.obras()', 60000, 'o relevo'); g.wait_for_timeout(1500)
            r = js("([a])=>{QD.on=0;const v=QD.l.map(q=>q[0]).sort((x,y)=>y-x);return {fim_do_voo:Math.round(T1-T0),cidade_na_mesa:Math.round(a-T1),piores:v.slice(0,5).map(Math.round),quadros:v.length,planta:(M.app.Mu.mesa.tempos.terreno||[]).map(Math.round)}}", [a]); diz(f'chegada, {vez} vez: na mesa em até 3 s depois do voo', r['cidade_na_mesa'] < 3000, json.dumps(r)); diz(f'chegada, {vez} vez: nenhum quadro acima de 150 ms', r['piores'][0] < 150, r['piores'])
            if vez == 'primeira': foto('chegada'); js("async()=>{M.app.sai();const u=M.app.Mu;await u.voa(O.x+4000,O.y,u.zPara(.4),200)}"); g.wait_for_timeout(1500)
        estado['onde'] = o; poe(); foto('perto-10')
        # quadro com a placa esperando: de cima e inclinada
        for lado, z in ((0, 11.), (0, 26.), (1, 9.), (1, 20.)):
            poe(z, 13., lado); q = js("async()=>{const gl=M.app.mo.gl,px=new Uint8Array(4),l=[];for(let i=0;i<40;i++){const t=performance.now();M.app.desenha();gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);l.push(performance.now()-t);await new Promise(r=>requestAnimationFrame(r))}l.sort((a,b)=>a-b);return [l[20],l[37]].map(v=>+v.toFixed(1))}"); diz(f"quadro {'inclinado' if lado else 'de cima'} a {z:.0f} pontos por quadrado", q[0] < 40, f'metade {q[0]} ms, 95% {q[1]} ms')
    def inclina():
        mundo('7'); o = acha(1); painel(0); vai(); estado['onde'] = o; poe(9., 13., 1); foto('inclinada'); r = js("()=>{const m=M.app.mapa,t=m.terrenos.find(t=>t.id==='mar'),d=t.planta.dados,l=d.mar.lugares[0];return [M.chaoTerreno(m,t.x+l.x,t.y+l.y,0),d.mar.fundo,M.chaoTerreno(m,t.x+d.L/2+4,t.y,0)]}"); diz('o fundo desce, e fora da cidade não', abs(r[0] + r[1]) < .3 and r[2] == 0, r)
        js("()=>{const A=M.app,m=A.mapa,t=m.terrenos[0],l=t.planta.dados.mar.lugares.find(l=>l.tipo==='praca');A.fichas.poe({k:'personagem',n:'Nadadora',s:'',t:1,c:'#c04f4f',l:'a'},{x:t.x+l.x+2,y:t.y+l.y+2})}"); poe(18., 13., 1, lugar='praca'); foto('inclinada-ficha'); diz('a ficha ficou', js("M.app.mapa.seres.some(s=>s.n==='Nadadora')")); js("()=>{M.app.H&&document.querySelector('#desfaz').click()}"); g.wait_for_timeout(500)
    def noite():
        mundo('7'); o = acha(1); painel(0); vai(); estado['onde'] = o; poe(9., 13.); a = luz(); poe(9., 23.); c = luz(); foto('noite'); diz('de noite escurece, e as luzes ficam', c[0] < a[0] * .75 and c[1] > 20, [a, c]); poe(9., 23., 1); foto('noite-inclinada'); poe(9., 13.)
    def guarda():
        mundo('7'); o = acha(0); painel(1); vai(); estado['onde'] = o; poe(14., 13., lugar='praca'); g.click('#abas [data-aba=pintar]'); confere = lambda n: (lambda r: diz(n, r['ok'], '' if r['ok'] else r))(js(CONFERE)); confere('área editável igual ao mundo')
        px = lambda dx, dy: js("([a,b])=>{const r=document.querySelector('#palco').getBoundingClientRect(),V=M.app.V,m=M.app.mapa,t=m.terrenos.find(t=>t.id==='mar'),l=t.planta.dados.mar.lugares.find(l=>l.tipo==='praca');return [r.left+(t.x+l.x+a-V.x)*V.z,r.top+(t.y+l.y+b-V.y)*V.z]}", [dx, dy])
        def traco(*pts):
            q = [px(*p) for p in pts]; g.mouse.move(*q[0]); g.mouse.down(); g.wait_for_timeout(40)
            for p in q[1:]: g.mouse.move(*p, steps=6)
            g.mouse.up(); g.wait_for_timeout(120)
        soma = lambda: js("()=>{const m=M.app.mapa;let s=0;for(let i=0;i<m.altura.length;i++)s+=Math.round(m.altura[i]*2000)*(i%7+1)+m.chaoA[i*4]*(i%5+1)+m.chaoB[i*4+3]*(i%3+1);return [s,m.pecas.length]}"); antes = soma()
        for f, tr in (('relevo', ((-14, -8), (-9, -9))), ('estrada', ((-12, 9), (0, 11), (12, 9))), ('floresta', ((13, -10), (16, -7)))): g.click(f'#ferramentas button[data-v={f}]'); traco(*tr); confere('pintou ' + f)
        depois = soma(); diz('mudou de verdade', depois != antes); foto('pintado')
        for _ in range(3): g.keyboard.press('Control+z'); g.wait_for_timeout(200)
        confere('desfez'); diz('voltou ao que era', soma() == antes, [soma(), antes])
        for _ in range(3): g.keyboard.press('Control+y'); g.wait_for_timeout(200)
        diz('refez', soma() == depois); js('M.app.salvaJa()'); g.wait_for_timeout(1500); cam = js("[M.app.mapa.ox,M.app.mapa.oy]"); g.reload(); pronto(); espera("M.app.vista==='mesa'&&M.app.pronto&&(M.app.mapa.terrenos||[]).length>0", 90000, 'reabrir na cidade'); espera('!M.app.mo.obras()'); confere('reabriu e confere'); diz('com a marca', js("M.app.mapa.mundo.planeta.mar") == 1); fim = js("([x,y])=>M.app.Mu.mesa.junta(x,y,M.app.mapa.larg,M.app.mapa.alt).then(m=>{let s=0;for(let i=0;i<m.altura.length;i++)s+=Math.round(m.altura[i]*2000)*(i%7+1)+m.chaoA[i*4]*(i%5+1)+m.chaoB[i*4+3]*(i%3+1);return s})", cam); diz('desenho guardado', fim == depois[0], [fim, depois[0]]); foto('reaberto')
        # um lugar novo aberto em cima da cidade, e desfeito
        poe(13., 13., lugar='praca'); antes = soma(); g.click('#abas [data-aba=expandir]'); g.wait_for_timeout(300); g.click('#formas button[data-v=circulo]'); traco((-15, -13), (15, 13)); g.click('#area [data-v=habitado]'); g.click('#abrirArea'); espera('M.app.pronto&&!M.app.X.pts', 40000, 'abrir um lugar ali'); g.wait_for_timeout(600); confere('lugar novo dentro da cidade confere'); foto('lugar-novo'); g.keyboard.press('Control+z'); g.wait_for_timeout(500); espera('M.app.pronto'); diz('desfez o lugar novo', soma() == antes, [soma(), antes])
        g.click('#abas [data-aba=guardar]'); g.wait_for_timeout(400)
        with g.expect_download(timeout=60000) as d: g.click('#exportar')
        d.value.save_as(os.path.join(pasta, 'exportado' + os.path.splitext(d.value.suggested_filename)[1])); r = js('M.ultimaExportacao'); diz('exportou', r['l'] > 1000, r)
        r = js("()=>{const p=M.app.mo.pecas(),m=M.app.mapa,f=M.MOVEIS;return [...new Set(m.pecas.map(o=>(p.por[o.p]||{}).familia))].filter(x=>f[x])}"); diz('há onde esconder tesouro', len(r) > 0, r); estado.update(sem=None, onde=None)
    def cena():
        mundo('7'); o = acha(1); painel(0); vai(); estado['onde'] = o; poe(12., 13., lugar='praca'); foto('cena-mundo'); js("()=>{M.app.cenaPronta=0;M.cenas.cria('No fundo do mar')}"); ok = espera("M.app.mapa.cena&&M.app.pronto", 60000, 'a cena'); g.wait_for_timeout(2500); foto('cena-copia'); diz('a cena continua debaixo da água', ok and js("!!(M.app.mapa.terrenos||[]).length&&!M.app.mapa.mundo"))
        js("M.app.Vi.para(true)"); espera(ASSENTA); g.wait_for_timeout(2500); foto('cena-inclinada'); js("M.app.Vi.para(false)"); g.wait_for_timeout(800)
        # a cena cresce para um lado: a cidade continua no lugar e debaixo da água
        a = js("()=>{const m=M.app.mapa,t=m.terrenos[0];return [m.larg,m.alt,t.x,t.y,m.ox||0,m.oy||0]}"); js("()=>{const A=M.app,m=A.mapa;A.aba('expandir');A.E.lugar='aberto';A.X.pts=[[m.larg-8,20],[m.larg+22,20],[m.larg+22,50],[m.larg-8,50]].map(p=>[p[0]+m.ox,p[1]+m.oy]);A.X.forma='quadrado'}"); r = js("async()=>{try{await M.app.abreArea();return 'ok'}catch(e){return String(e)}}"); g.wait_for_timeout(2500); espera('M.app.pronto'); c = js("()=>{const m=M.app.mapa,t=(m.terrenos||[])[0];return t?[m.larg,m.alt,t.x,t.y,m.ox||0,m.oy||0]:null}"); diz('a cena cresceu e continua no mar', bool(c) and c[0] > a[0], [r, a, c]); js('M.app.inteiro(0)'); g.wait_for_timeout(1500); foto('cena-crescida'); js("M.cenas.sai()"); espera("M.app.mapa.mundo&&M.app.pronto", 60000, 'voltar ao mundo'); g.wait_for_timeout(800); r = js("M.cenas.lista().map(c=>[c.nome,JSON.stringify(c.j.terrenos||0).length,Math.round(JSON.stringify(c.j).length/1024)])"); diz('guardou só a receita', r and r[0][1] < 300, r); estado['onde'] = None
    def mestre():
        mundo('7'); o = acha(1); painel(1); vai(); estado['onde'] = o; poe(13., 13., lugar='praca'); js("()=>{const A=M.app,m=A.mapa,t=m.terrenos[0],l=t.planta.dados.mar.lugares.find(l=>l.tipo==='praca');for(const [k,n,d] of [['personagem','Nadadora',2],['monstro','Sereia',-3]])A.fichas.poe({k,n,s:'',t:1,c:'#c04f4f',l:'a'},{x:t.x+l.x+d,y:t.y+l.y+d})}"); g.wait_for_timeout(400)
        n = js("()=>M.app.mapa.pecas.filter(o=>o.p==='bau'||o.p==='barril').length"); diz('baús e barris na cidade', n > 0, n)
        js("()=>{const F=M.app.fichas;F.sel=null;M.app.aba('fichas');F.monta(true)}"); g.wait_for_timeout(300); g.locator('[data-tela=fichas] button', has_text='Névoa').first.click(); g.locator('[data-tela=fichas] .chave').first.click(); g.wait_for_timeout(900); diz('névoa do mestre ligada', js("()=>!!(M.lar(M.app).veu||{}).on")); foto('nevoa'); js("M.app.Vi.para(true)"); espera(ASSENTA); g.wait_for_timeout(2000); foto('nevoa-inclinada'); js("M.app.Vi.para(false)"); g.wait_for_timeout(700); g.locator('[data-tela=fichas] .chave').first.click(); painel(0); estado['onde'] = None
    def memoria():
        c2 = b.new_context(viewport={'width': 1400, 'height': 900}); h = c2.new_page(); h.add_init_script(CONTA); ouve(h); h.goto('file:///' + RAIZ + '/index.html'); h.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); h.evaluate(ABRE, '7'); h.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=90000)
        h.evaluate("()=>{const l=M.app.Mu.D.lugares,f=l.filter(o=>o.terreno==='mar');window.A1=f[1];window.B1=l.filter(o=>!o.terreno&&f.every(q=>Math.hypot(q.x-o.x,q.y-o.y)>1500)).sort((a,b)=>Math.hypot(a.x-A1.x,a.y-A1.y)-Math.hypot(b.x-A1.x,b.y-A1.y))[0]}"); R = []
        def mede(n, folga=2500):
            h.wait_for_timeout(folga); v = h.evaluate("async()=>{for(let i=0;i<4;i++){gc();await new Promise(r=>setTimeout(r,150))}let t=0;for(const v of TEX.values())t+=v;const p=M.app.mo.pecas();return [performance.memory.usedJSHeapSize/1e6,t/1e6,TEX.size,(p.partes||[]).map(q=>q.nome||'base').join('+'),p.a]}"); print(f'      {n:28s} JS {v[0]:5.0f} MB   texturas {v[1]:5.0f} MB em {v[2]}   folhas {v[3]} ({v[4]})   {time.time()-t0:.0f}s', flush=True); return v
        mede('mundo, antes de entrar')
        for i in range(3):
            for lado, d in (('A1', True), ('B1', False)):
                h.evaluate("async o=>{M.app.sai();const u=M.app.Mu;await u.voa(window[o].x,window[o].y,u.zPara(24),200)}", lado); h.wait_for_function("d=>M.app.vista==='mesa'&&!!(M.app.mapa.terrenos&&M.app.mapa.terrenos.length)===d&&M.app.pronto", arg=d, timeout=90000); h.wait_for_function('!M.app.mo.obras()', timeout=60000); R.append(mede(f"volta {i + 1}, {'na cidade' if d else 'longe dela'}", 2500 if d else 14000))
        a, z, u, w = R[2], R[4], R[1], R[5]; diz('não cresce de uma visita para a outra', z[0] - a[0] < 40 and z[1] - a[1] < 40 and w[0] - u[0] < 25 and w[1] - u[1] < 25, f'na cidade, da 2ª para a 3ª: JS {z[0]-a[0]:+.0f} MB, texturas {z[1]-a[1]:+.0f} MB; longe dela, da 1ª para a 3ª: JS {w[0]-u[0]:+.0f} MB, texturas {w[1]-u[1]:+.0f} MB'); diz('longe dela a folha sai da placa', 'mar' not in R[-1][3], R[-1][3]); c2.close()
    def celular():
        c2 = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2.5, has_touch=True, is_mobile=True); h = c2.new_page(); ouve(h); h.goto('file:///' + RAIZ + '/index.html'); h.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000); h.evaluate(ABRE, '7'); h.wait_for_function("M.app.pronto&&M.app.vista==='mundo'", timeout=90000)
        for nivel in (0, 1):
            if nivel: h.evaluate("()=>{const A=M.app;A.E.desemp=1;A.mo.nivel=1}")
            h.evaluate("async i=>{const l=M.app.Mu.D.lugares.filter(o=>o.terreno==='mar'),O=l[i];M.app.sai();const u=M.app.Mu;await u.voa(O.x,O.y,u.zPara(24),200)}", nivel + 1); h.wait_for_function("M.app.vista==='mesa'&&M.app.pronto&&(M.app.mapa.terrenos||[]).length", timeout=90000); h.wait_for_function('!M.app.mo.obras()', timeout=90000); h.wait_for_timeout(2500); h.screenshot(path=os.path.join(pasta, f'celular-{nivel}.jpg'), type='jpeg', quality=88); diz(f"celular{', placa simples' if nivel else ''}", True)
        c2.close()
    PARTES.update(longe=longe, chega=chega, inclina=inclina, noite=noite, guarda=guarda, cena=cena, mestre=mestre, memoria=memoria, celular=celular)

    g.goto('file:///' + RAIZ + '/index.html'); pronto()
    for p in pede:
        if p in PARTES:
            try: PARTES[p]()
            except Exception as e: diz('a parte ' + p + ' parou', False, str(e)[:400]); foto('parou-' + p)
        else: tira(dict(q.split('=', 1) if '=' in q else ('nome', q) for q in p.split(',')))
    diz('trocas com alvo', not js('M.falhasTroca'), js('M.falhasTroca')); diz('sem erro na tela', not erros, erros[:5]); b.close()
print('falhas', falhas); sys.exit(1 if falhas else 0)
