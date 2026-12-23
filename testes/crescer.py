"""Prova de viabilidade do mapa que cresce. Não faz parte do site.
Uso: python testes/crescer.py tamanhos            mede mapas cada vez maiores
     python testes/crescer.py regioes <saida.png>  cola regiões de formas diferentes num mapa só"""
import sys, json
from playwright.sync_api import sync_playwright
BASE = '''const gl=()=>mo.gl, fim=()=>{const p=new Uint8Array(4);mo.gl.readPixels(0,0,1,1,mo.gl.RGBA,mo.gl.UNSIGNED_BYTE,p);};
 const mo=window.mo||(window.mo=M.Motor(document.getElementById('c'))); mo.tema='dnd';
 if(!PAC.dnd) await new Promise(r=>{const s=document.createElement('script');s.src='../pecas/dnd.js';s.onload=s.onerror=r;document.head.append(s);}); await mo.prepara('dnd'); const pac=await mo.carregaPecas('dnd',PAC.dnd);'''
TAM = 'async ([L,A])=>{' + BASE + '''
 const t=[performance.now()],m=M.gera({cenario:'dnd',tipo:'aberto',semente:'mede',larg:L,alt:A,ajustes:{}},pac); t.push(performance.now()); mo.mapa(m); const op={hora:16,nevoa:0,chuva:0,grade:0};
 const z=Math.min(1400/L,980/A); mo.quadro({x:0,y:0,z,l:1400,a:980},op); fim(); t.push(performance.now()); let q=0; for(let i=0;i<10;i++){mo.quadro({x:L/2-10,y:A/2-7,z:70,l:1400,a:980},op);} fim(); t.push(performance.now());
 const H=M.Historia(()=>{}); const g0=performance.now(); H.abre(m); const g1=performance.now(); H.fecha(); const p0=performance.now(); for(let i=0;i<10;i++){mo.suja({x0:m.l/2-40,y0:m.a/2-40,x1:m.l/2+40,y1:m.a/2+40}); mo.quadro({x:L/2-10,y:A/2-7,z:70,l:1400,a:980},op);} fim(); const p1=performance.now(); const j=await M.empacota(m),p2=performance.now();
 const n=m.l*m.a; return {quadrados:L+'x'+A,pecas:m.pecas.length,gera:Math.round(t[1]-t[0]),abre:Math.round(t[2]-t[1]),quadro:+((t[3]-t[2])/10).toFixed(1),copiaPorGesto:+(g1-g0).toFixed(1),pincelada:+((p1-p0)/10).toFixed(1),salvar:Math.round(p2-p1),arquivoMB:+(JSON.stringify(j).length/1e6).toFixed(2),placaMB:Math.round(n*(4+4+4+8+64+2+4*(4+8+1))/1e6),erro:mo.gl.getError(),maxTextura:mo.gl.getParameter(mo.gl.MAX_TEXTURE_SIZE)}; }'''
REG = 'async ()=>{' + BASE + '''
 const Q=M.POR_Q,W=M.novoMapa({cenario:'dnd',tipo:'aberto',semente:'mundo',larg:84,alt:59}),N=M.Ruido(77);
 const poli=P=>(x,y)=>{let d=1e9,s=-1;for(let i=0,j=P.length-1;i<P.length;j=i++){const [ax,ay]=P[j],[bx,by]=P[i],ex=bx-ax,ey=by-ay,wx=x-ax,wy=y-ay,t=Math.max(0,Math.min(1,(wx*ex+wy*ey)/(ex*ex+ey*ey)));d=Math.min(d,Math.hypot(wx-ex*t,wy-ey*t));if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)s=-s;}return s*d;};
 const circ=(cx,cy,r)=>(x,y)=>r-Math.hypot(x-cx,y-cy), hexa=(cx,cy,r)=>poli([0,1,2,3,4,5].map(i=>[cx+r*Math.cos(i*Math.PI/3),cy+r*Math.sin(i*Math.PI/3)]));
 const cola=(tipo,sem,x0,y0,L,A,f,aj)=>{const m=M.gera({cenario:'dnd',tipo,semente:sem,larg:L,alt:A,ajustes:aj||{}},pac);
  for(let j=0;j<m.a;j++)for(let i=0;i<m.l;i++){const X=i+x0*Q,Y=j+y0*Q;if(X<0||Y<0||X>=W.l||Y>=W.a)continue;const x=(X+.5)/Q,y=(Y+.5)/Q,d=f(x,y);if(d<-1)continue;const k=j*m.l+i,q=Y*W.l+X,s=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t);},h=s(d/3),c=s((d+N.fbm(x*.5,y*.5,3)*1.6)/1.1);W.altura[q]+=(m.altura[k]-W.altura[q])*h;for(let e=0;e<4;e++){W.chaoA[q*4+e]+=(m.chaoA[k*4+e]-W.chaoA[q*4+e])*c;W.chaoB[q*4+e]+=(m.chaoB[k*4+e]-W.chaoB[q*4+e])*c;}}
  let corta=0;for(const o of m.pecas){const p=pac.por[o.p],r=Math.max(p.lx,p.ly)*o.e/2;if(f(o.x+x0,o.y+y0)>r*.8)W.pecas.push({...o,x:o.x+x0,y:o.y+y0});else corta++;}for(const w of m.paredes)if(f(w.x1+x0,w.y1+y0)>0&&f(w.x2+x0,w.y2+y0)>0)W.paredes.push({...w,x1:w.x1+x0,y1:w.y1+y0,x2:w.x2+x0,y2:w.y2+y0});return corta;};
 const t=performance.now();
 cola('dentro','a1',1,3,34,24,circ(18,15,14)); cola('habitado','c4',24,20,40,28,poli([[26,30],[33,24],[43,26],[50,22],[60,27],[62,38],[56,46],[44,44],[36,47],[28,41]])); cola('aberto','m5',50,1,34,26,hexa(67,14,13),{relevo:.9}); cola('aberto','k2',2,34,28,24,poli([[3,57],[15,36],[27,57]]),{mata:.95,agua:.7});
 const ms=performance.now()-t; mo.mapa(W); const z=1400/W.larg; mo.quadro({x:0,y:0,z,l:1400,a:980},{hora:16,nevoa:0,chuva:0,grade:0}); fim(); return {ms:Math.round(ms),pecas:W.pecas.length,erro:mo.gl.getError()}; }'''
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--allow-file-access-from-files']); g = b.new_page(viewport={'width': 1400, 'height': 980}); g.on('pageerror', lambda e: print('E', str(e)[:500])); g.on('console', lambda m: print('C', m.text[:300])); g.goto('file:///' + __import__('pathlib').Path(__file__).resolve().parents[1].as_posix() + '/testes/motor.html')
    if sys.argv[1] == 'regioes': print(g.evaluate(REG)); g.screenshot(path=sys.argv[2])
    else:
        for t in ([40, 28], [80, 56], [120, 84], [160, 112], [220, 154]): print(json.dumps(g.evaluate(TAM, t)), flush=True)
    b.close()
