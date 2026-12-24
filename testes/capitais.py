"""Cidades grandes: planta repetível, ruas que chegam a tudo, nada na água nem encavalado, chegada sem emenda e ficha de loja.
Uso: python testes/capitais.py <planta|mundo|ficha|vila> [pasta das fotos]"""
import sys, io, os, time
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); parte = sys.argv[1]; fotos = sys.argv[2] if len(sys.argv) > 2 else None; erros = []; falhas = 0; t0 = time.time()
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, f'{time.time()-t0:.0f}s', flush=True)
# anda pela cidade a partir da praça, em passos de meio quadrado, e diz a que porta não chega; confere também água e encontro de peças
ANDA = """c=>{const pac=M.app.pac,G=2,B=c.B,n=2*B*G,ob=new Uint8Array(n*n),K=(x,y)=>Math.floor((y+B)*G)*n+Math.floor((x+B)*G),por=c.pecas.map(p=>[p,pac.por[p.p]]),miudo=/^(natureza|detalhes)$/;
 const cada=(p,q,k,f)=>{const a=q.lx*p.e*k,b=q.ly*p.e*k,co=Math.cos(p.g),s=Math.sin(p.g);for(let v=-b;v<=b;v+=.25)for(let u=-a;u<=a;u+=.25)f(K(p.x+co*u-s*v,p.y+s*u+co*v));};
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const x=(i+.5)/G-B,y=(j+.5)/G-B;if(c.muro(x,y)<-6||c.agua(x,y)<.1)ob[j*n+i]=1;}
 for(const [p,q] of por)if(q.familia==='ponte_pedra')cada(p,q,.42,k=>ob[k]=0);
 const casa=q=>q.grupo==='construcoes'&&!['ponte_pedra','portao','pier','barco','cerca','lampiao'].includes(q.familia);
 for(const [p,q] of por){if(!casa(q)||c.pal&&Math.abs(p.x-c.pal.cx)<c.pal.hw&&Math.abs(p.y-c.pal.cy)<c.pal.hh)continue;cada(p,q,.44,k=>ob[k]=1);}
 for(const w of c.paredes)if(w.t!==1)for(let i=0;i<=8;i++)ob[K(w.x1+(w.x2-w.x1)*i/8,w.y1+(w.y2-w.y1)*i/8)]=1;
 const pr=c.sitios.find(s=>s.tipo==='mercado');let f=[];const ve=new Uint8Array(n*n);for(let a=0;a<6.28;a+=.3){const k=K(pr.x+Math.cos(a)*3.2,pr.y+Math.sin(a)*3.2);if(!ob[k]&&!ve[k]){ve[k]=1;f.push(k)}}for(let i=0;i<f.length;i++)for(const d of [1,-1,n,-n]){const k=f[i]+d;if(k>0&&k<n*n&&!ob[k]&&!ve[k]){ve[k]=1;f.push(k)}}
 const chega=(x,y)=>{for(let b=-2;b<=2;b++)for(let a=-2;a<=2;a++)if(ve[K(x+a*.5,y+b*.5)])return true;return false};
 const semRua=[];for(const [p,q] of por){if(!M.comercio.tem(q.familia)||/^(est|deus|banca)_|barraca|carrocao|moinho|guindaste|fonte|obelisco|mausoleu|capela/.test(q.familia)||c.muro(p.x,p.y)<0)continue;if(q.familia==='portao'){if(!chega(p.x-Math.cos(p.g+Math.PI/2)*2.6,p.y-Math.sin(p.g+Math.PI/2)*2.6)||!chega(p.x+Math.cos(p.g+Math.PI/2)*2.6,p.y+Math.sin(p.g+Math.PI/2)*2.6))semRua.push(q.familia);continue;}const h=q.ly*p.e/2+.5,x=p.x-Math.sin(p.g)*h,y=p.y+Math.cos(p.g)*h;if(!chega(x,y))semRua.push(q.familia+' '+x.toFixed()+','+y.toFixed());}
 const pal=c.pal?chega(c.pal.gx,c.pal.gy+.8):null,naAgua=[];for(const [p,q] of por){if(!casa(q)||/guindaste|torre_muro|muralha/.test(q.familia))continue;let m=0;cada(p,q,.4,()=>0);for(const [u,v] of [[0,0],[1,1],[-1,1],[1,-1],[-1,-1]]){const co=Math.cos(p.g),s=Math.sin(p.g),a=u*q.lx*p.e*.4,b=v*q.ly*p.e*.4;if(c.agua(p.x+co*a-s*b,p.y+s*a+co*b)<0)m++;}if(m)naAgua.push(q.familia);}
 // encontro: retângulos encolhidos, só entre construções
 const L=por.filter(([p,q])=>casa(q)&&!/muralha|torre_muro/.test(q.familia)),pt=(p,q)=>[[-1,-1],[1,-1],[1,1],[-1,1]].map(([a,b])=>{const u=a*q.lx*p.e*.42,v=b*q.ly*p.e*.42;return [p.x+Math.cos(p.g)*u-Math.sin(p.g)*v,p.y+Math.sin(p.g)*u+Math.cos(p.g)*v]}),bate=(a,b,g)=>{for(const w of g){let p=1e9,q=-1e9,u=1e9,v=-1e9;for(const z of a){const k=z[0]*Math.cos(w)+z[1]*Math.sin(w);p=Math.min(p,k);q=Math.max(q,k)}for(const z of b){const k=z[0]*Math.cos(w)+z[1]*Math.sin(w);u=Math.min(u,k);v=Math.max(v,k)}if(q<=u||v<=p)return false}return true},enc=[];
 for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const [a,qa]=L[i],[b,qb]=L[j];if(Math.hypot(a.x-b.x,a.y-b.y)>10)continue;if(bate(pt(a,qa),pt(b,qb),[a.g,a.g+Math.PI/2,b.g,b.g+Math.PI/2]))enc.push(qa.familia+'/'+qb.familia);}
 const fam={};for(const [p,q] of por)fam[q.familia]=(fam[q.familia]||0)+1;return {semRua,pal,naAgua,enc,portas:c.portoes.length,lojas:c.lojas.length,familias:Object.keys(fam).length,casas:L.length,pecas:c.pecas.length,soma:c.pecas.reduce((s,p)=>(s*31+p.x*97+p.y*13+p.g*7)%1e9,7)}}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1366, 'height': 768})
    g.on('console', lambda m: erros.append(m.text[:300]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: erros.append('PAGINA ' + str(e)[:500]))
    g.goto('file:///' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html')).replace('\\', '/')); pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=40000); pronto(); g.evaluate('()=>{M.guardaPlanta=true;M.obreiro=async(s,pac,...a)=>M.OFICIOS[s](pac,...a)}')
    def foto(n):
        if fotos: g.wait_for_timeout(500); g.screenshot(path=f'{fotos}/c_{parte}_{n}.png')
    def solta(tam, tipo, sem): g.evaluate("async([a,t,s])=>{M.app.E.tam=a;M.app.E.tipo=t;await M.app.gera({semente:s})}", [tam, tipo, sem]); pronto()
    def mundo(sem): g.evaluate("async s=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:s})})}", sem); pronto()
    def julga(n, r):
        diz(n + ': ruas chegam a lojas e portões', not r['semRua'] and r['pal'] is not False, [r['semRua'], r['pal']] if r['semRua'] or r['pal'] is False else f"{r['lojas']} lojas, {r['portas']} portões"); diz(n + ': nada na água', not r['naAgua'], r['naAgua'][:6]); diz(n + ': nada encavalado', not r['enc'], r['enc'][:6] or f"{r['casas']} construções, {r['pecas']} peças"); diz(n + ': portões', r['portas'] >= 1, r['portas'])

    if parte == 'planta':
        for tam, tipo, sem in [('e', 'habitado', 'p1'), ('e', 'habitado', 'p2'), ('i', 'habitado', 'p3'), ('i', 'habitado', 'p4'), ('i', 'castelo', 'p5'), ('i', 'habitado', 'p6')]:
            solta(tam, tipo, sem)
            if tipo == 'castelo': diz(f'{tam} {tipo} {sem}: tem palácio', g.evaluate('!!(M.app.mapa.planta.c.pal&&M.app.mapa.planta.c.pal.grande)'))
            r = g.evaluate('()=>(' + ANDA + ')(M.app.mapa.planta.c)'); julga(f'{tam} {tipo} {sem}', r); foto(sem); solta(tam, tipo, 'outra'); solta(tam, tipo, sem); z = g.evaluate('()=>(' + ANDA + ')(M.app.mapa.planta.c)'); diz('mesma semente repete', z['soma'] == r['soma'])

        for i in range(6): solta('i', 'castelo', f'q{i}'); diz(f'castelo q{i}: tem palácio', g.evaluate('!!(M.app.mapa.planta.c.pal&&M.app.mapa.planta.c.pal.grande)'))
        solta('e', 'castelo', 'p7'); diz('castelo Enorme continua sendo um castelo', g.evaluate("!M.app.mapa.planta&&M.app.mapa.paredes.length>80")); foto('p7')

    if parte == 'mundo':
        for sem in ['7', 'aurora', 'prova-7', 'eldora']:
            mundo(sem); c = g.evaluate("()=>{const L=M.app.Mu.D.lugares,k=[0,0,0];L.forEach(o=>k[o.g||0]++);return k}"); diz(f'{sem}: três escalas de lugar', min(c) > 0, c); g.evaluate("M.app.Mu.liga(false)")
            for t in (2, 1):
                r = g.evaluate("async t=>{const u=M.app.Mu,L=u.D.lugares.filter(o=>o.g===t),o=L[1]||L[0],a=performance.now(),c=await u.mesa.planta(o),dt=performance.now()-a;window.O=o;window.C=c;return [Math.round(dt),o.n]}", t); julga(f'{sem} {r[1]} ({t})', g.evaluate('()=>(' + ANDA + ')(C)')); print('      planta em', r[0], 'ms')
            # a mesma área, chegando por quatro lados, com as plantas esquecidas entre uma vinda e outra
            q = g.evaluate("""async()=>{const u=M.app.Mu,o=O,D=u.D.lugares,doc=M.app.mapa.mundo,X=o.x-24,Y=o.y-24,R=[];const pega=async(dx,dy)=>{u.mesa.abre(doc,D);const m=await u.mesa.junta(X+dx,Y+dy,96,96);let s=0;const Q=M.POR_Q;for(let j=0;j<32*Q;j++)for(let i=0;i<32*Q;i++){const k=((j-dy*Q)*m.l+i-dx*Q);s=(s*31+m.chaoA[k*4]+m.chaoA[k*4+1]*3+m.chaoA[k*4+3]*5+m.chaoB[k*4]*7+m.chaoB[k*4+3]*11+Math.round(m.altura[k]*1e4))%1000000007}const pe=m.pecas.map(p=>[p.p,(p.x+dx).toFixed(3),(p.y+dy).toFixed(3),p.g.toFixed(3)]).filter(p=>p[1]>0&&p[2]>0&&p[1]<32&&p[2]<32).map(p=>p.join()).sort().join(';');return s+'|'+pe};for(const [a,b] of [[0,0],[-48,0],[0,-48],[-32,-32]])R.push(await pega(a,b));return [R.every(r=>r===R[0]),R[0].split(';').length,R.map(r=>r.split('|')[0]),(()=>{for(let i=1;i<4;i++){const A=new Set(R[0].split('|')[1].split(';')),d=R[i].split('|')[1].split(';').filter(x=>!A.has(x));if(d.length)return [i,d.slice(0,4)]}return ''})()]}"""); diz(f'{sem}: chegar por outro lado dá o mesmo chão', q[0], q[1:]); g.evaluate("M.app.Mu.liga(true)")
        # tempo até ver a cidade, com a tela viva: maior pausa entre quadros
        mundo('aurora'); r = g.evaluate("""async()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.g===2);let pior=0,ult=performance.now(),vai=true;const f=t=>{const a=performance.now();pior=Math.max(pior,a-ult);ult=a;if(vai)requestAnimationFrame(f)};requestAnimationFrame(f);const t=performance.now();await u.mesa.junta(o.x-64,o.y-48,128,96);const dt=performance.now()-t;vai=false;return [Math.round(dt),Math.round(pior),Math.round(u.mesa.tempos.junta.slice(-1)[0])]}"""); diz('chegada sem travar', r[1] < 600, f'área pronta em {r[0]} ms, maior pausa {r[1]} ms, montagem {r[2]} ms')
        g.evaluate("async()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.g===2);await u.voa(o.x,o.y,u.zPara(16),300)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=30000); foto('mesa'); diz('sem lugar que não coube', not g.evaluate("M.app.Mu.mesa.erros.length"))

    if parte == 'ficha':
        def toca(fam):
            q = g.evaluate("""f=>{const a=M.app,m=a.mapa,r=document.querySelector('#palco').getBoundingClientRect(),l=m.pecas.filter(p=>new RegExp(f).test(a.pac.por[p.p].familia)&&p.x>8&&p.y>8&&p.x<m.larg-8&&p.y<m.alt-8);if(!l.length)return null;const o=l[0];a.V.z=24;a.V.x=o.x-r.width/48;a.V.y=o.y-r.height/48;a.desenha();const c=a.Vi?null:1;return [r.left+(o.x-a.V.x)*24,r.top+(o.y-a.V.y)*24]}""", fam)
            if not q: return None
            g.wait_for_function('([x,y])=>(document.elementFromPoint(x,y)||{}).id==="tela"', arg=q, timeout=20000)  # o desenho de espera ainda pode estar saindo
            g.mouse.click(*q); g.wait_for_timeout(450); g.evaluate("async()=>{const f=document.querySelector('#fichaLugar');for(let i=0;i<60&&f.classList.contains('on')&&!f.innerText;i++)await new Promise(r=>setTimeout(r,50))}"); return g.evaluate("()=>{const f=document.querySelector('#fichaLugar');return f.classList.contains('on')?f.innerText:''}")
        solta('i', 'habitado', 'p3')
        for fam in ['^ferraria$', '^taverna$', '^templo_', '^deus_', '^est_', '^loja_magia$', '^banca_', '^portao$', '^estalagem$']:
            t = toca(fam); diz('ficha de ' + fam, bool(t) and 'undefined' not in t and 'NaN' not in t and '{' not in t, (t or '').replace('\n', ' | ')[:260]); foto(fam.strip('^$_')); g.keyboard.press('Escape'); g.wait_for_timeout(300); u = toca(fam); g.keyboard.press('Escape'); g.wait_for_timeout(350); diz('mesma porta, mesma ficha, e fecha no Esc', u == t and g.evaluate("!document.querySelector('#fichaLugar').classList.contains('on')"))
        # nenhuma ficha com buraco no texto, em muitas sementes
        r = g.evaluate("""()=>{const fs=[...new Set(Object.keys(M.app.pac.fam))].filter(M.comercio.tem),ru=[];let n=0;for(const f of fs)for(let i=0;i<60;i++){const x={sem:i,X:i*7.3,Y:i*3.1,familia:f,g:i%3,bairro:['nobre','mercado','templos','oficios','porto','cortico','casas'][i%7],cidade:i%5?'Corvelha':'',reino:'3',vizinho:i%4?'Lume':''},a=M.comercio(x),b=M.comercio(x);n++;if(!a||JSON.stringify(a)!==JSON.stringify(b)||/undefined|NaN|null|\\{|\\}|  /.test(Object.values(a).flat(3).join('/'))||!a.nome)ru.push(f+' '+JSON.stringify(a))}return [n,fs.length,ru.length,ru.slice(0,3)]}"""); diz('textos inteiros e repetíveis', r[2] == 0, r)
        mundo('aurora'); g.evaluate("async()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.g===2);await u.voa(o.x,o.y,u.zPara(24),200)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=30000); t = toca('^(taverna|ferraria|padaria|alfaiate|boticario|guilda|quartel|joalheiro)$'); diz('ficha no mundo traz a cidade', bool(t) and g.evaluate("M.app.Mu.D.lugares.find(o=>o.g===2).n") in t, (t or '').replace('\n', ' | ')[:300]); foto('mundo')

    if parte == 'vila':
        for sem in ['v1', 'v2', 'v3', 'v4']:
            solta('g', 'habitado', sem); f = g.evaluate("()=>[...new Set(M.app.mapa.pecas.map(p=>M.app.pac.por[p.p].familia).filter(f=>M.comercio.tem(f)))]"); diz(f'{sem}: vila com comércio', len(f) >= 3, f); foto(sem)
        mundo('7'); g.evaluate("async()=>{const u=M.app.Mu;for(const o of u.D.lugares.filter(o=>!o.g&&o.tipo==='habitado').slice(0,20))await u.mesa.junta(o.x-20,o.y-20,40,40)}"); diz('vilas do mundo cabem', not g.evaluate("M.app.Mu.mesa.erros.length"), g.evaluate("M.app.Mu.mesa.erros.slice(0,3)"))
    diz('sem erros no console', not erros, erros[:4]); b.close()
print('TUDO CERTO' if not falhas else 'FALHAS', falhas); sys.exit(1 if falhas else 0)
