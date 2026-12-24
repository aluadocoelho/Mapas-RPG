"""Prova do relevo: onde há serra, se ela é a mesma em todo zoom e na mesa, e se o globo tem altura de verdade.
Uso: python testes/relevo.py <igual|terreno|fila|globo|passagem> [pasta das fotos] [--cen dnd] [--velho]
--velho roda com o código de antes do relevo: terreno, globo e passagem têm de reprovar o que era chapado."""
import re, sys, io, os, subprocess, time, json, math
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); A = sys.argv[1:]; velho = '--velho' in A; A = [a for a in A if a != '--velho']
cen = A.pop(A.index('--cen') + 1) if '--cen' in A else 'dnd'; A = [a for a in A if a != '--cen']; parte = A[0]; fotos = A[1] if len(A) > 1 else None
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); ANTES = 'df46296'; erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
le = lambda f: open(f'{RAIZ}/js/{f}.js', encoding='utf8').read()
de = lambda f: subprocess.run(['git', '-C', RAIZ, 'show', f'{ANTES}:js/{f}.js'], capture_output=True, check=True).stdout.decode('utf8')
corpo = lambda t: t[t.index('function GENESE'):]
ABRE = "s=>eval('('+s+')')()"
HASH = "const h=v=>{let a=5381;const u=v.buffer?new Uint8Array(v.buffer,v.byteOffset,v.byteLength):new TextEncoder().encode(JSON.stringify(v));for(let i=0;i<u.length;i++)a=(Math.imul(a,33)^u[i])|0;return a};"
# o código com uma porta para o campo, só na prova
def comPorta(t): return re.sub(r'return \{ (?=[^\n]{0,80}?\bestilo: c =>)', 'return { _campo: (x,y,p,n)=>campo(x,y,p,n,4), ', corpo(t), count=1)
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_context(viewport={'width': 1366, 'height': 860}).new_page()
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' else None); g.on('pageerror', lambda e: erros.append(str(e)[:400]))
    # o desenho aceita até 6 níveis em 255: a junção com os continentes mudou 170 pontos de um ladrilho em no máximo 5, o que não se vê
    if parte == 'igual':
        g.goto('about:blank')
        for s, c in [[7, 'dnd'], [123456, 'moderno'], [99, 'cthulhu']]:
            r = g.evaluate("([v,n,s,c])=>{" + HASH + """const A=eval('('+v+')')(),B=eval('('+n+')')(),a=A.nasce(s,null,c),b=B.nasce(s,null,c,null),x=[];for(const k of ['pais','beira','rios','vias','lugares','rotulos','paises','vulcoes'])if(h(a[k])!==h(b[k]))x.push(k);
             for(const o of [a.lugares[0],a.lugares[90],a.lugares[260]]){const p=A.pedaco(o.x-16,o.y-16,40),q=B.pedaco(o.x-16,o.y-16,40);for(const k in p)if(p[k]!==null&&h(p[k])!==h(q[k]))x.push('mesa '+k);
              const t=(1<<18)/32,O=window.OffscreenCanvas;window.OffscreenCanvas=undefined;const u=A.ladrilho(5,Math.floor(o.x/t),Math.floor(o.y/t)),w=B.ladrilho(5,Math.floor(o.x/t),Math.floor(o.y/t));window.OffscreenCanvas=O;let d=0;(w.im||w).forEach((c,i)=>{d=Math.max(d,Math.abs(c-u[i]))});if(d>6)x.push('ladrilho '+d);}return x}""", [corpo(de('genese')), corpo(le('genese')), s, c])
            diz(f'mundo sem marca igual ao de antes, semente {s} {c}', not r, r)
    if parte == 'terreno':
        g.goto('about:blank'); g.evaluate("([s,m])=>{window.OffscreenCanvas=undefined;window.G=eval('('+s+')')();window.D=G.nasce(20261,null,'" + cen + "',m?{relevo:1}:null)}", [comPorta(de('genese') if velho else le('genese')), not velho])
        r = g.evaluate("""()=>{const n=512,p=512,c=G._campo(0,0,p,n),A=c.A||c.H,R=c.R||c.S,S=c.S,L=c.L,t=[0,0,0,0],vis=new Uint8Array(n*n),fa=[];let te=0,cal=0;
          for(let j=70;j<442;j++)for(let i=0;i<n;i++){const q=j*n+i;if(L[q]<=.03)continue;te++;const g=Math.hypot(A[q+1]-A[q-1],A[q+n]-A[q-n]);if(g<.006)cal++;}
          for(let j=70;j<442;j++)for(let i=0;i<n;i++){const q0=j*n+i;if(vis[q0]||R[q0]<.3||L[q0]<=0)continue;const f=[q0];vis[q0]=1;let x0=i,x1=i,y0=j,y1=j;for(let k=0;k<f.length;k++){const q=f[k],x=q%n,y=q/n|0;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y);for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const X=x+a,Y=y+b,z=Y*n+X;if(X<0||X>=n||Y<70||Y>=442||vis[z]||R[z]<.3||L[z]<=0)continue;vis[z]=1;f.push(z);}}const co=Math.hypot(x1-x0,y1-y0);fa.push([co*p,f.length,co*co/f.length]);}
          fa.sort((a,b)=>b[1]-a[1]);return {plano:cal/te,fa:fa.slice(0,8).map(v=>v.map(x=>+x.toFixed(1)))}}""")
        lon = [f for f in r['fa'] if f[0] > 14000]; diz('há planície de verdade: mais de um terço da terra quase sem declive', r['plano'] > .33, round(r['plano'], 2)); diz('cordilheiras compridas, e não manchas', len(lon) >= 3 and sum(f[2] > 2 for f in lon) >= 2, r['fa'][:5])
        r = g.evaluate("()=>D.rotulos.filter(r=>r.k==='pico'||r.k==='serra').map(r=>[r.k,r.t,r.x,r.y])"); pi = [v for v in r if v[0] == 'pico']; diz('cordilheiras e picos têm nome', len(pi) >= 8 and len(r) - len(pi) >= 5, [v[1] for v in r[:3]] + [v[1] for v in pi[:3]])
        if not pi: pi = g.evaluate("()=>{const n=512,p=512,c=G._campo(0,0,p,n),l=[];for(let j=90;j<420;j+=2)for(let i=0;i<n;i+=2){const q=j*n+i;if(c.L[q]>.05)l.push([c.H[q],i*p,j*p]);}return l.sort((a,b)=>b[0]-a[0]).filter((_,i)=>i%40===0).slice(0,10).map(v=>['pico','',v[1],v[2]])}")
        r = g.evaluate("""l=>{const o=[];for(const [,,x,y] of l){const v=[];for(const p of [256,64,16,4,1]){const c=G._campo(x-p*8,y-p*8,p,17),A=c.A||c.H;v.push(+A[8*17+8].toFixed(3));}const m=G.pedaco(Math.round(x)-20,Math.round(y)-20,40);let s=0,ch=0,al=0,mx=0;for(const a of m.altura){s+=a;ch+=a<.1;al+=a>1;mx=Math.max(mx,a);}let ne=0;if(m.clima)for(let i=0;i<m.clima.length;i+=4)ne+=m.clima[i]>127;o.push({v,pared:+(al/m.altura.length).toFixed(2),mx:+mx.toFixed(1),alt:+(s/m.altura.length).toFixed(2),chao:+(ch/m.altura.length).toFixed(2),neve:+(m.clima?ne*4/m.clima.length:0).toFixed(2)})}return o}""", pi[:10])
        diz('o pico é alto em todo zoom, do continente à mesa', all(max(o['v']) > 0 and min(o['v']) > .5 * max(o['v']) for o in r), [o['v'] for o in r[:3]]); diz('quem desce no pico acha rocha alta na mesa', all(o['pared'] > .12 and o['mx'] > 2.5 for o in r), [[o['pared'], o['mx']] for o in r]); diz('e ainda sobra chão para jogar', all(o['chao'] > .2 for o in r), [o['chao'] for o in r]); diz('o pico tem neve na mesa', sum(o['neve'] > .5 for o in r) >= len(r) * .7, [o['neve'] for o in r])
        r = g.evaluate("""()=>{const n=512,p=512,c=G._campo(0,0,p,n),A=c.R||c.S,o=[];for(let j=120;j<400&&o.length<12;j+=9)for(let i=5;i<n-5;i+=13){const q=j*n+i;let ok=c.L[q]>.12;for(let b=-3;b<=3&&ok;b++)for(let a=-3;a<=3;a++)if(A[q+b*n+a]>.001||c.S[q+b*n+a]>.001)ok=0;if(ok){const m=G.pedaco(i*p,j*p,40);let s=0;for(const a of m.altura)s=Math.max(s,a);o.push(+s.toFixed(2));break;}}return o}"""); diz('a planície do mapa é plana na mesa', len(r) > 5 and max(r) < .3, r)
        r = g.evaluate("""l=>l.map(([,,x,y])=>[6,8,10,11].map(z=>{const t=(1<<18)/2**z,q=G.ladrilho(z,Math.floor(x/t),Math.floor(y/t)),i=q.im||q;let m=0,v=0;for(let k=0;k<i.length;k+=4){m+=i[k];v+=i[k]*i[k];}const n=i.length/4;m/=n;return Math.round(Math.sqrt(v/n-m*m))}))""", pi[:5]); diz('a serra tem luz e sombra em todo zoom', all(min(v) > 9 for v in r), r)
        r = g.evaluate("""l=>l.map(([,,x,y])=>{const S=112,Q=S*12,h=G.pedaco(Math.round(x)-56,Math.round(y)-56,S).altura,n=S*2,g=new Uint8Array(n*n);for(let j=0;j<n;j++)for(let i=0;i<n;i++){let a=0;for(let b=0;b<6;b+=2)for(let c=0;c<6;c+=2)a=Math.max(a,h[(j*6+b)*Q+i*6+c]);g[j*n+i]=a<.6?1:0;}let t=0,m=0;for(const v of g)t+=v;for(let q=0;q<n*n;q++)if(g[q]===1){const f=[q];g[q]=2;for(let k=0;k<f.length;k++){const w=f[k],x=w%n;for(const v of [w-n,w+n,x?w-1:-1,x<n-1?w+1:-1])if(v>=0&&v<n*n&&g[v]===1){g[v]=2;f.push(v);}}m=Math.max(m,f.length);}return +(t?m/t:0).toFixed(2)})""", pi[:10]); diz('há passagem entre os vales do pico', all(v > .8 for v in r), r)
        r = g.evaluate("""()=>{const o=[];for(const l of D.lugares){const c=G._campo(l.x-8,l.y-8,8,3);if(c.S[4]<.3)continue;const h=G.pedaco(Math.round(l.x)-8,Math.round(l.y)-8,16).altura;let m=0;for(const a of h)m=Math.max(m,a);o.push(+m.toFixed(2));if(o.length>39)break;}let v=0,t=0;for(let i=0;i<D.vias.length;i+=8*41){t++;v+=G._campo(D.vias[i+2]-8,D.vias[i+3]-8,8,3).S[4]>.5;}return [o,v/t]}"""); diz('nenhuma cidade em cima de penhasco', len(r[0]) > 0 and max(r[0]) < .3, [len(r[0]), max(r[0] or [0])]); diz('estrada quase nunca cruza pedra alta', r[1] < .05, round(r[1], 3))
        r = g.evaluate("""()=>{const o=[0,0,0];for(const [z,x,y] of [[3,2,3],[4,5,6],[5,11,11],[6,20,22],[8,90,88]]){const a=G.ladrilho(z,x,y).alt,b=G.ladrilho(z,x+1,y).alt,c=G.ladrilho(z,x,y+1).alt;if(!a)return null;for(let i=0;i<65;i++){o[0]=Math.max(o[0],Math.abs(a[i*65+64]-b[i*65]),Math.abs(a[64*65+i]-c[i]));o[1]=Math.max(o[1],a[i*65+64]);}}return o}"""); diz('ladrilhos vizinhos têm a mesma altura na beira', bool(r) and r[0] < 1e-4, r)
        r = g.evaluate("""()=>{const v=D.rios;let d=0,n=0;const al=(x,y)=>{const c=G._campo(x-1024,y-1024,512,5);return (c.A||c.H)[12]};for(let i=0;i<v.length;i+=8*37){if(v[i+7]<1)continue;n++;d+=al(v[i],v[i+1])>=al(v[i+4],v[i+5])-.02;}return [d/n,n]}"""); diz('os rios descem', r[0] > .85, r)
    if parte == 'fila':
        # serra constante em toda a terra: sem arredondar o custo como a fila guarda, a mesma casa volta dezenas de vezes e o nascimento não acaba
        f = corpo(le('genese')); g.goto('about:blank')
        def poe(a, b):
            global f
            assert a in f, a; f = f.replace(a, b, 1)
        poe('S[q] = rochaDe(A, s, pl); T[q]', 'S[q] = .05; T[q]'); poe('fc.poe(n, v); }', 'fc.poe(n, v); if (++self.VEZES > 6e6) throw new Error("fila sem fim"); }')
        roda = lambda c: g.evaluate("c=>{self.VEZES=0;try{const D=eval('('+c+')')().nasce(4242,null,'dnd',{relevo:1});return ['terminou',self.VEZES,D.lugares.length]}catch(e){return [e.message,self.VEZES]}}", c)
        r = roda(f); diz('serra constante: o mundo termina de nascer', r[0] == 'terminou' and r[1] < 3e6, r); poe('const c32 = pl ? Math.fround : v => v', 'const c32 = v => v'); r = roda(f); diz('a prova pega o defeito: sem o conserto a fila não acaba', r[0] == 'fila sem fim', r)
    if parte in ('globo', 'passagem'):
        from PIL import Image
        if velho:
            for f in ('genese', 'mundo', 'mesa'):
                def poe(f=f): g.route(f'**/js/{f}.js', lambda r: r.fulfill(body=de(f), content_type='text/javascript; charset=utf-8'))
                poe()
        g.goto('file:///' + RAIZ.replace('\\', '/') + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); g.evaluate("async c=>{await M.app.assume({mundo:M.novoMundo({cenario:c,semente:'7'})})}", cen); g.wait_for_function('M.app.pronto', timeout=60000)
        def vai(x, y, z, m=1):
            g.evaluate("async([x,y,z,m])=>{const u=M.app.Mu;u.poeModo(m);u.E.m=m;await u.voa(x,y,z===null?u.zMin():z,60)}", [x, y, z, m]); g.wait_for_timeout(300); g.wait_for_function("M.app.Mu.parado&&![...M.app.Mu.LA.values()].some(q=>q.est===1)", timeout=60000); g.wait_for_timeout(200)
        def tira(nome=None):
            c = g.evaluate("()=>{document.querySelector('#nomesMundo').style.visibility='hidden';const r=document.querySelector('#telaMundo').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}"); d = g.screenshot(clip=c); im = Image.open(io.BytesIO(d)).convert('RGB')
            if fotos and nome: im.save(f'{fotos}/{nome}.jpg', quality=88)
            return im
    if parte == 'globo':
        pior = 0; todos = []
        for x in (20000, 85000, 150000, 215000):
            vai(x, 131072, None); im = tira(f'globo-{x}'); px = im.load(); L, H = im.size; cx, cy, R = g.evaluate("()=>{const u=M.app.Mu,C=u.C,d=u.E.dpr;return [u.E.L/2/d,u.E.A/2/d,C.R/Math.sqrt(1-(C.R/(C.R+C.f))**2)*C.f/(C.R+C.f)*0+C.R/d]}"); raio = []
            for k in range(720):
                a = k / 720 * 2 * math.pi; ant = None; r0 = None
                for r in range(int(R * 1.16), int(R * .8), -1):
                    X, Y = int(cx + math.cos(a) * r), int(cy + math.sin(a) * r)
                    if not (0 <= X < L and 0 <= Y < H): ant = None; continue
                    c = px[X, Y]; v = c[0] - c[2] * .6 + c[1] * .4
                    if ant is not None and abs(v - ant) > 14: r0 = r; break
                    ant = v
                raio.append(r0)
            # quanto a borda foge do vizinho médio: esfera lisa quase não foge
            d = []
            for i in range(720):
                j = [raio[(i + t) % 720] for t in range(-14, 15)]; j = [v for v in j if v]
                if raio[i] and len(j) > 20: d.append(raio[i] - sorted(j)[len(j) // 2])
            alto = sum(2 <= v < 40 for v in d); todos.append(alto)
        diz('a borda do planeta é recortada pelas serras', sum(todos) / len(todos) >= 28, todos) # antes do relevo a média era 16, só de costa e nuvem de cor; com ele, 41
        h = g.evaluate("()=>{const u=M.app.Mu;if(!u.chaoEm)return null;const p=u.D.rotulos.filter(r=>r.k==='pico');return p.length}"); diz('a malha do globo tem altura', bool(h), h)
        q = g.evaluate("""async()=>{const u=M.app.Mu,E=u.E,f=[],gl=M.app.mo.gl,p=new Uint8Array(4);for(let i=0;i<60;i++){E.x+=300;u.acorda();const t=performance.now();await new Promise(r=>requestAnimationFrame(r));f.push(performance.now()-t);}f.sort((a,b)=>a-b);return [f[30],f[56]]}"""); print('      quadro no globo, ms (mediana, p95):', [round(v, 1) for v in q])
    if parte == 'passagem':
        # sobe o zoom de 1 em 1 centésimo em volta das trocas de nível: nenhum passo pode mudar a imagem muito mais que os outros
        from PIL import ImageChops, ImageStat
        x, y = g.evaluate("()=>{const r=M.app.Mu.D.rotulos.find(r=>r.k==='pico')||{x:60000,y:165000};return [r.x,r.y]}"); d = []; ant = None
        for i in range(34):
            z = 3.1 + i * .035; vai(x, y, z); im = tira(); L, H = im.size; c = (L // 2 - 220, H // 2 - 170, L // 2 + 220, H // 2 + 170)
            if ant: f = 2 ** .035; w, h = L / f / 2, H / f / 2; q = ant.transform((L, H), Image.EXTENT, (L / 2 - w, H / 2 - h, L / 2 + w, H / 2 + h), Image.BICUBIC); d.append(ImageStat.Stat(ImageChops.difference(im.crop(c), q.crop(c)).convert('L')).mean[0]) # o quadro de antes, ampliado para o zoom de agora
            ant = im
        m = sorted(d)[len(d) // 2]; diz('aproximar não dá salto na troca de nível', max(d) < m * 1.7 + 1, [round(m, 2), round(max(d), 2)])
    b.close()
print('erros:', erros[:3] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
