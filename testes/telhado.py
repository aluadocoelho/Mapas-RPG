"""Prova que a casa continua a mesma casa quando o telhado sai e volta: todas as construções do cenário numa folha só, vistas de perto na inclinada.
Confere, por casa: as paredes de fora seguem o contorno dela, a porta fica onde está a da casa, móvel nenhum fora, a casca aparece; e a foto com o telhado de volta é igual à de antes.
Uso: python testes/telhado.py [dnd|cthulhu|cyberpunk|moderno ...] [--fotos pasta] [--parte i/n]"""
import sys, io, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image, ImageChops, ImageFilter
R = pathlib.Path(__file__).resolve().parents[1].as_posix(); a = sys.argv[1:]; cens = [q for q in a if q in ('dnd', 'cthulhu', 'cyberpunk', 'moderno')] or ['dnd', 'cthulhu', 'cyberpunk', 'moderno']; pasta = a[a.index('--fotos') + 1] if '--fotos' in a else None; parte, partes = map(int, a[a.index('--parte') + 1].split('/')) if '--parte' in a else (0, 1); ruins = []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'RUIM   ') + nome, extra, flush=True); (None if ok else ruins.append(nome))
MONTA = r'''async ([cen, de, quantos])=>{const A=M.app;await A.gera({cenario:cen,tipo:'aberto',semente:'telhado'});if(M.COM_CIDADE[cen]&&!window.CIDADE){const c=M.novoMapa({cenario:cen,tipo:'aberto',semente:'x',larg:24,alt:24});c.pecas.push({p:'chama_a_folha_da_cidade',x:9,y:9,g:0,e:1,f:false});await A.assume(c);}const P=A.pac,V=P.lista.filter(q=>M.tipoDeCasa(cen,q)),L=V.slice(de,de+quantos),m=M.novoMapa({cenario:cen,tipo:'aberto',semente:'telhado',larg:46,alt:36});for(let i=0;i<m.l*m.a;i++)m.chaoA[i*4]=255;window.OS=[];
 let x=2,y=3,h=0,n=0;for(const q of L){const e=1,w=q.lx,a=q.ly;if(x+w>m.larg-1){x=2;y+=h+1.4;h=0}if(y+a>m.alt)break;const o={p:q.id,x:x+w/2,y:y+a/2,g:[0,.35,-.25][n%3]*(w<8?1:0),e,f:n%4===3};m.pecas.push(o);x+=w+1.6+(o.g?1:0);h=Math.max(h,a);n++;}
 await A.assume(m,{enquadra:true});return {usou:n,total:V.length};}'''
ABRE = r'''()=>{const A=M.app,m=A.mapa,P=A.pac,R=[];for(const o of m.pecas.slice()){const q=P.por[o.p];if(!M.tipoDeCasa(m.cenario,q))continue;const n0=m.paredes.length,co=M.corpoDa(m,o,q),np=m.pecas.length,r=M.levanta(m,o,P);if(!r||!r.novo){R.push({p:o.p,sem:1});continue;}
  const W=m.paredes.slice(n0),c=Math.cos(o.g),s=Math.sin(o.g),L=(x,y)=>[c*(x-o.x)+s*(y-o.y),-s*(x-o.x)+c*(y-o.y)],t={p:o.p,co:!!co,m:co&&co.m};if(co){t.longe=Math.max(...W.map(w=>Math.max(...[[w.x1,w.y1],[w.x2,w.y2]].map(p=>{const z=L(...p);return M.dentroDe(co.c,...z)?0:M.daBeira(co.c,...z)}))));
   const pts=new Map();for(const w of m.paredes)for(const p of [[w.x1,w.y1],[w.x2,w.y2]]){const k=Math.floor(p[0]*2)+','+Math.floor(p[1]*2);pts.set(k,[...(pts.get(k)||[]),p])}t.inteira=M.cascaInteira(o,co.c,pts);
   const pt=W.filter(w=>w.t===1).map(w=>L((w.x1+w.x2)/2,(w.y1+w.y2)/2)).filter(z=>M.daBeira(co.c,...z)<.05);t.portas=pt.length;t.porta=co.pt&&pt.length?+Math.min(...pt.map(z=>Math.hypot(z[0]-co.pt[0],z[1]-co.pt[1]))).toFixed(2):null;t.fora=m.pecas.slice(np).filter(z=>!M.dentroDe(co.c,...L(z.x,z.y))).map(z=>z.p);t.moveis=m.pecas.length-np;t.k=M.contornoDa(m,o,q).c.length}R.push(t);A.mudou(r.faixa);}A.mo.sujaPecas();A.pede();return R;}'''
SEM = {'templo_bosque', 'posto'}
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1700, 'height': 1000}); erros = []; g.on('pageerror', lambda e: erros.append(str(e)[:300])); g.on('console', lambda m: erros.append(m.text[:300]) if m.type == 'error' or 'Troca de terreno' in m.text else None)
    g.goto('file:///' + R + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); g.add_style_tag(content='#gestos,.dica,.vai-passear{display:none!important}'); g.evaluate("()=>{const c=document.querySelector('#mov');c.checked=false;c.onchange({target:c})}")  # neblina parada: ela anda sozinha entre a foto de antes e a de depois
    def foto(nome):
        g.wait_for_function('M.app.Vi.pronta&&M.app.Vi.pronta()', timeout=60000); g.wait_for_timeout(1300); r = g.evaluate("()=>{const r=M.app.area();return {x:r.left,y:r.top,width:r.width,height:r.height}}"); i = Image.open(io.BytesIO(g.screenshot(clip=r))).convert('RGB'); (i.save(f'{pasta}/{nome}.jpg', quality=88) if pasta else None); return i
    for cen in cens:
        de = 0; k = 0
        while True:
            r = g.evaluate(MONTA, [cen, de, 40]); 
            if k % partes == parte:
                g.evaluate("()=>{M.app.Vi.para(true);M.app.pede()}"); g.wait_for_timeout(700); antes = foto(f'{cen}{k}_1antes')
                for _ in range(8):  # na primeira folha a imagem ainda está assentando: espera duas fotos iguais
                    de2, antes = antes, foto(f'{cen}{k}_1antes')
                    if sum(ImageChops.difference(antes, de2).convert('L').histogram()[8:]) < 40: break
                L = g.evaluate(ABRE); aberta = foto(f'{cen}{k}_2aberta')
                for i, (fx, fy) in enumerate([(.27, .3), (.73, .3), (.27, .72), (.73, .72)] if pasta else []): g.evaluate("([x,y])=>{const A=M.app,m=A.mapa,r=A.area(),V=A.V;window.VA=window.VA||[V.x,V.y,V.z];const z=VA[2]*2.1;Object.assign(V,{z,x:m.larg*x-r.width/z/2,y:m.alt*y-r.height/z/2});A.pede()}", [fx, fy]); foto(f'{cen}{k}_2perto{i}')
                g.evaluate('()=>{if(window.VA){const [x,y,z]=VA;Object.assign(M.app.V,{x,y,z});VA=null;M.app.pede()}}')
                g.evaluate("()=>{const A=M.app;for(const o of A.mapa.pecas)if(o.t)o.t=2;A.mo.sujaPecas();A.pede()}"); volta = foto(f'{cen}{k}_3volta')
                for t in L:
                    if t.get('sem'): print('       ', cen, t['p'], 'pequena demais, sem lado de dentro'); continue
                    if not t['co']: ve(f"{cen} {t['p']}", t['p'] in SEM, 'sem contorno'); continue
                    ve(f"{cen} {t['p']}", t['longe'] < .06 and t['inteira'] and t['portas'] >= 1 and (t['porta'] is None or t['porta'] < .6) and not t['fora'], t)
                d = ImageChops.difference(*[i.filter(ImageFilter.GaussianBlur(3)) for i in (antes, volta)]).convert('L'); n = sum(d.histogram()[14:]) / (d.width * d.height); ve(f'{cen} folha {k}: com o telhado de volta, igual a antes', n < .002, f'{n:.2%} da tela mudou')
            de += r['usou']; k += 1
            if de >= r['total'] or not r['usou']: break
    ve('sem erro na página', not erros, erros[:4]); b.close()
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(1 if ruins else 0)
