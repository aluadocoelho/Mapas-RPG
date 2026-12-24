"""Muros da vista inclinada: nada encavalado, nada solto, alto sem degrau na ladeira, vão fechado por cima e pé dentro do chão.
Uso: python testes/paredes.py [--raiz pasta do projeto]    com --raiz numa cópia antiga ele tem de falhar"""
import sys, io, os
from playwright.sync_api import sync_playwright
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf8'); raiz = sys.argv[sys.argv.index('--raiz') + 1] if '--raiz' in sys.argv else os.path.join(os.path.dirname(__file__), '..'); falhas = 0; erros = []
def diz(n, ok, extra=''):
    global falhas; falhas += (not ok); print(('ok    ' if ok else 'FALHA ') + n, extra, flush=True)
# guarda tudo o que vai para a placa: a malha dos muros é a única com x,y dentro do mapa e o nível do ponto (inteiro) na terceira casa
GANCHO = "(()=>{const P=WebGL2RenderingContext.prototype,f=P.bufferData;window.GUARDA=[];P.bufferData=function(a,d,...r){if(d instanceof Float32Array&&d.length>200)GUARDA.push(d.slice());return f.call(this,a,d,...r)};const u=P.getUniformLocation,v=P.uniform1f,L=new Set();P.getUniformLocation=function(p,n){const l=u.call(this,p,n);if(l&&n==='uFinca')L.add(l);return l};P.uniform1f=function(l,x){return v.call(this,l,window.SEMPE&&L.has(l)?0:x)}})()"
MEDE = """async([cen,caso])=>{const A=M.app,I=A.Vi.motor,mo=A.mo,m=M.novoMapa({cenario:cen,tipo:'aberto',semente:'muros',larg:30,alt:24}),P=M.pincel,IDS=M.murosDe?M.murosDe(cen).filter(q=>q.id<100).map(q=>q.id):[],p=(...a)=>P.parede(m,...a),t=(x,y,k)=>P.trocaParede(m,P.paredeEm(m,x,y,.3),k),Q=M.POR_Q,portas=[];
 if(caso==='casa'||caso==='ladeira'){p(4,4,12,4);p(4,10,12,10);p(4,4,4,10);p(12,4,12,10);p(9,4,9,10);p(9,7,12,7);for(const [x,y,k] of [[6.5,10,1],[10.5,10,2],[9,5.5,3],[4,6.5,2]]){t(x,y,k);portas.push([x,y,k])}}
 if(caso==='misto'){p(4,4,9,4,0,IDS[0]);p(9,4,14,4,0,IDS[1]);p(4,4,4,10,0,IDS[1]);p(4,10,14,10);p(14,4,14,10,0,IDS[0]);p(9,4,9,10,0,IDS[1])}
 if(caso==='vidro'){p(4,4,14,4,0,101);p(4,10,14,10,0,IDS[0]);p(4,4,4,10,0,IDS[0]);p(14,4,14,10);p(9,4,9,10,0,103)}
 if(caso==='redonda')P.redonda(m,15,12,4);
 if(caso==='torta'){p(4,8,9,12);p(9,12,14,8);p(9,12,9,16);p(14,8,20,10);p(17,4,17,9)}
 if(caso==='ladeira')for(let y=0;y<m.a;y++)for(let x=0;x<m.l;x++){const X=x/Q,Y=y/Q;m.altura[y*m.l+x]=1.1*Math.sin(X*.42)+.8*Math.sin(Y*.5+X*.15)+2}
 GUARDA.length=0;mo.tema=cen;mo.mapa(m);mo.termina&&mo.termina();I.sinc();const bx=m.paredes.flatMap(w=>[w.x1,w.x2]),by=m.paredes.flatMap(w=>[w.y1,w.y2]),lo=[Math.min(...bx),Math.min(...by)],hi=[Math.max(...bx),Math.max(...by)];
 const TODAS=new Map();let V=null,s=0;for(const d of GUARDA)for(const k of [8,11]){if(d.length%(k*3))continue;let ok=true;for(let i=0;i<d.length&&ok;i+=k)ok=d[i]>lo[0]-.6&&d[i]<hi[0]+.6&&d[i+1]>lo[1]-.6&&d[i+1]<hi[1]+.6&&(Number.isInteger(d[i+2])||Math.abs(d[i+2]+.4)<1e-4||Math.abs(d[i+2]-.8)<1e-4)&&d[i+2]>=-1&&d[i+2]<=8&&Math.abs(Math.hypot(d[i+3],d[i+4],d[i+5])-1)<.05;if(ok){const ch=d.length+'_'+d.slice(0,66).join();if(caso!=='misto'&&caso!=='vidro'){V=d;s=k}else if(k===11&&!TODAS.has(ch)){TODAS.set(ch,d);s=k}}}if(TODAS.size){V=[...TODAS.values()].flatMap(d=>[...d])}
 if(!V)return {erro:'malha não encontrada'};
 const alt=(x,y)=>I.chao(x,y),H=M.TEMAS[cen].parede.alt,ass=(x,y)=>{const c=alt(x,y);let z=c*2;for(const [a,b] of [[-1,0],[1,0],[0,-1],[0,1]])z+=alt(x+a*.7,y+b*.7)+alt(x+a*1.4,y+b*1.4)*.5;return Math.max(z/8,c-.4)},T=[];
 for(let i=0;i<V.length;i+=s*3)T.push([0,1,2].map(j=>{const o=i+j*s;return {x:V[o],y:V[o+1],k:V[o+2],nz:V[o+5],z:V[o+2]<1?null:s===8?alt(V[o],V[o+1])+H:ass(V[o+8],V[o+9])+H}}));
 // 1. chapas de cima: a área somada tem de ser a área coberta
 const alto=T.filter(q=>q.every(v=>(v.k===1||v.k===2)&&v.nz>.9)&&Math.abs((q[1].x-q[0].x)*(q[2].y-q[0].y)-(q[2].x-q[0].x)*(q[1].y-q[0].y))>1e-7),N=100,R=new Uint8Array((hi[0]-lo[0]+2)*N*(hi[1]-lo[1]+2)*N|0),W=(hi[0]-lo[0]+2)*N|0;let duas=0,uma=0;
 for(const q of alto){const X=q.map(v=>(v.x-lo[0]+1)*N),Y=q.map(v=>(v.y-lo[1]+1)*N),ar=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);for(let j=Math.floor(Math.min(...Y));j<=Math.max(...Y);j++)for(let i=Math.floor(Math.min(...X));i<=Math.max(...X);i++){const x=i+.503,y=j+.497,e=[0,1,2].map(k=>((X[(k+1)%3]-X[k])*(y-Y[k])-(x-X[k])*(Y[(k+1)%3]-Y[k]))/ar);if(e.every(v=>v>1e-4)){if(R[j*W+i]++)duas++;else uma++}}}
 // buraco: por cima da linha de toda parede tem de haver alto, até no nó onde dois materiais se encontram
 let buraco=[];for(const q of T.filter(q=>q.every(v=>Math.abs(v.k-.8)<1e-4))){const X=q.map(v=>(v.x-lo[0]+1)*N),Y=q.map(v=>(v.y-lo[1]+1)*N);for(let j=Math.floor(Math.min(...Y));j<=Math.max(...Y);j++)for(let i=Math.floor(Math.min(...X));i<=Math.max(...X);i++)R[j*W+i]=1}for(const w of m.paredes){const C=Math.hypot(w.x2-w.x1,w.y2-w.y1);for(let k=.02;k<C;k+=.04){const x=w.x1+(w.x2-w.x1)*k/C,y=w.y1+(w.y2-w.y1)*k/C;if(!R[((y-lo[1]+1)*N|0)*W+((x-lo[0]+1)*N|0)])buraco.push([+x.toFixed(2),+y.toFixed(2)])}}
 // 2. degrau: no mesmo lugar, dois altos diferentes; e entre pontos vizinhos do alto, salto maior que a ladeira pede
 const pt=alto.flat();let degrau=0;for(const a of pt)for(const b of pt){const d=Math.hypot(a.x-b.x,a.y-b.y);if(d<.32)degrau=Math.max(degrau,Math.abs(a.z-b.z))}
 // 3. vão: em cima de cada porta e janela tem de haver muro
 const sem=portas.filter(([x,y])=>{const i=((y-lo[1]+1)*N|0)*W+((x-lo[0]+1)*N|0);let n=0;for(const d of [-3,3])for(const e of [-3,3])n+=R[i+d+e*W];return !n}).length;
 // 4. verga: o fundo dela fica acima da cabeça de quem passa
 const vg=s===11?Math.min(...T.flat().map((v,i)=>v.k===4?V[Math.floor(i)*s+10]:9)):0;
 return {buraco,pilhas:TODAS.size,encavala:duas/uma,degrau,sem,portas:portas.length,verga:vg,tri:T.length}}"""
# o pé das construções: a mesma foto com e sem ele. No plano nada pode mudar (nem a areia rasa da arena); na ladeira tem de descer
PE = """async([cen,torto])=>{const V=M.app.Vi.motor,mo=M.app.mo,Q=M.POR_Q,L=Object.values(M.app.pac.por).filter(q=>!q.chato&&q.grupo==='construcoes'&&!/^(ponte|pier|barco|piscina)/.test(q.familia)),r={mexe:0,quem:[],n:L.length};
 for(let k=0;k<L.length;k+=16){const m=M.novoMapa({cenario:cen,tipo:'aberto',semente:'pe',larg:60,alt:60});m.luz.nevoa=0;L.slice(k,k+16).forEach((q,i)=>m.pecas.push({p:q.id,x:8+i%4*14.6,y:8+(i>>2)*14.6,g:0,e:1,f:false}));if(torto)for(let y=0;y<m.a;y++)for(let x=0;x<m.l;x++)m.altura[y*m.l+x]=1.1*Math.sin(x/Q*.5)+.8*Math.sin(y/Q*.55)+2;
  mo.tema=cen;mo.mapa(m);mo.termina&&mo.termina();V.sinc();const foto=async s=>{window.SEMPE=s;const c=await V.foto({x:30,y:30,h:0,z:15,g:.6,i:.95,fov:.42},{hora:m.luz.hora,nevoa:0,chuva:0,grade:0,tempo:0,fundo:'#2a2721',linha:'#3a362c'},1000,900),d=document.createElement('canvas');d.width=c.width;d.height=c.height;const e=d.getContext('2d');e.drawImage(c,0,0);return e.getImageData(0,0,d.width,d.height).data};
  await foto(false);const a=await foto(false),b=await foto(true);let n=0;for(let i=0;i<a.length;i+=4)if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])>24)n++;r.mexe+=n;if(n)r.quem.push(k/16)}window.SEMPE=false;return r}"""
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 900, 'height': 600}); g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: m.type == 'error' and erros.append(m.text[:300])); g.add_init_script(GANCHO)
    g.goto('file:///' + os.path.abspath(raiz).replace('\\', '/') + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=40000); g.evaluate("()=>{M.app.parado=true}")
    for cen in (sys.argv[sys.argv.index('--cen') + 1],) if '--cen' in sys.argv else ('dnd', 'cthulhu', 'cyberpunk', 'moderno'):
        g.evaluate("async c=>{const A=M.app;A.E.tipo='aberto';await A.gera({cenario:c,semente:'a1'});await A.Vi.prepara(c)}", cen)
        for caso in ('casa', 'redonda', 'torta', 'ladeira', 'misto', 'vidro'):
            r = g.evaluate(MEDE, [cen, caso]); n = f'{cen} {caso}: '
            if r.get('erro'): diz(n + 'malha', False, r['erro']); continue
            diz(n + 'nada encavalado', r['encavala'] < .002, f"{r['encavala'] * 100:.2f}% do alto coberto duas vezes, {r['tri']} triângulos")
            if caso in ('misto', 'vidro'): diz(n + 'sem buraco no encontro', not r['buraco'] and r['pilhas'] > 2, f"{len(r['buraco'])} pontos descobertos {r['buraco'][:4]}, {r['pilhas']} malhas")
            if caso == 'ladeira': diz(n + 'alto sem degrau', r['degrau'] < .12, f"{r['degrau']:.3f}")
            if r['portas']: diz(n + 'vão com muro por cima', r['sem'] == 0, f"{r['sem']} de {r['portas']} abertos"); diz(n + 'verga acima da passagem', r['verga'] > .6, f"{r['verga']:.2f}")
        r = g.evaluate(PE, [cen, False]); diz(f'{cen}: no plano o pé não mexe em nada', r['mexe'] == 0, f"{r['mexe']} pontos, {r['n']} construções, grupos {r['quem']}")
        r = g.evaluate(PE, [cen, True]); diz(f'{cen}: na ladeira o pé desce até o chão', r['mexe'] > 300, f"{r['mexe']} pontos")
    b.close()
diz('sem erro na página', not erros, erros[:3]); print('falhas:', falhas); sys.exit(falhas > 0)
