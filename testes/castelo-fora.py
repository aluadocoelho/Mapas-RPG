"""Castelo por fora (js/castelo-fora.js): o que se ve de fora e o que ha dentro, e abrir e fechar.
   python testes/castelo-fora.py planta     cada porta, janela e torre da malha existe no andar de dentro; o contrato (cabe, medidas, poe)
   python testes/castelo-fora.py tela       fecha, clica, 'Por dentro', andar, 'Telhados', de cima e inclinado; o mapa nao muda
   python testes/castelo-fora.py mundo [2] [cenario]  o mesmo num castelo de cidade do mundo, ou na sede da capital dos outros cenarios; o arquivo do mundo nao muda"""
import os, sys, json
from playwright.sync_api import sync_playwright
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/'); ruim = []
def ok(c, t):
    print(('  ok    ' if c else '  RUIM  ') + t, flush=True)
    if not c: ruim.append(t)
FERR = r"""()=>{window.pr={h(s){let a=2166136261;for(let i=0;i<s.length;i++)a=Math.imul(a^(s.charCodeAt?s.charCodeAt(i):s[i]),16777619);return a>>>0},
marca(m){return [pr.h(new Uint8Array(m.altura.buffer)),pr.h(m.chaoA),pr.h(m.chaoB),pr.h(JSON.stringify([m.pecas,m.paredes,m.portais,m.nomes]))].join()},
centro(){const A=M.app,p=M.fora.receitas(A.mapa)[0],r=A.area();A.V.x=p.x-r.width/A.V.z/2;A.V.y=p.y-r.height/A.V.z/2;A.pede()},
fechado(){return M.fora.lista(M.app.mapa).length},
ponto(){const A=M.app,p=M.fora.receitas(A.mapa)[0],q=M.CASTELO.planta(p),v=M.castelo.ponto(p,q.kx+q.kw*.3,q.ky+q.kh/2),r=document.getElementById('palco').getBoundingClientRect(),In=A.Vi.on()&&A.Vi.motor;if(In&&In.cam){const k=In.cam.l/r.width,z=M.fora.lista(A.mapa),s=In.cam.proj([v.x,v.y,(z[0]?z[0].z:0)+5]);return [r.left+s[0]/k,r.top+s[1]/k]}return [r.left+(v.x-A.V.x)*A.V.z,r.top+(v.y-A.V.y)*A.V.z]}}}"""
PLANTA = r"""async([c,t,s,tipo,imp])=>{const A=M.app;A.E.tipo='castelo';A.E.tam='p';if(!A.mapa||A.mapa.cenario!==c||!A.mo.pecas())await A.gera({cenario:c,semente:'x'});const pac=A.mo.pecas(),T=M.tamanhoDe('castelo',t),m=M.gera({cenario:c,tipo:'castelo',semente:s,larg:T[0],alt:T[1],...(imp===null?{}:{imp}),ajustes:{}},pac);m.cj.andares[0]=m;const l=M.fora.lista(m);if(l.length!==1)return {n:l.length};const o=l[0],p=o.p,ch={},falta=[];let k=0;
for(const u of o.r.usados){const a=M.abreAndar(m.cj,u.n,pac);if(!a){falta.push(['sem andar',u.n]);continue}const v=M.castelo.ponto(p,u.x,u.y),x=v.x+m.ox-a.ox,y=v.y+m.oy-a.oy;k++;const vão=a.paredes.some(w=>w.t&&Math.hypot((w.x1+w.x2)/2-x,(w.y1+w.y2)/2-y)<.6),livre=u.t===1&&!a.paredes.some(w=>!w.t&&Math.hypot((w.x1+w.x2)/2-x,(w.y1+w.y2)/2-y)<.3);if(!vão&&!livre)falta.push([u.n,+u.x.toFixed(2),+u.y.toFixed(2),u.t])}
const zs=M.listaAndares(m).map(q=>q.z),q=o.r.q,me=M.castelo.medidas(p),bug=[];for(let i=0;i<o.r.V.length;i++)if(!isFinite(o.r.V[i])){bug.push(i);break}
return {n:1,k,falta,topo:Math.max(...zs),nk:q.alto||q.nk+(q.mega?0:1),imp:p.op.imp,torres:q.TO.length,tri:o.r.n/3|0,alto:+o.r.alto.toFixed(1),me:+me.altura.toFixed(1),bug,op:[p.op.W,p.op.H]}}"""
CONTRATO = r"""async(hc)=>{const A=M.app,pac=A.mo.pecas(),R=[];for(const cen of ['dnd'])for(const [r,imp] of [[8.5],[10],[12],[14],[20],[19,0],[22,.5],[27,1]])for(const g of [0,.7,2.3,-1.1]){const c=M.castelo.cabe(r,1.25,cen,imp),m=M.novoMapa({cenario:cen,tipo:'aberto',semente:'q',larg:60,alt:60});m.altura.fill(hc);const p=M.castelo.receita({cen,s:'c'+r+g,...c,x:30,y:30,g,...(imp===undefined?{}:{imp})}),a=JSON.stringify(p),me=M.castelo.poe(m,p,pac,{h:hc}),l=M.fora.lista(m),po=me.portao,Q=M.POR_Q,h=m.altura[Math.floor(p.y*Q)*m.l+Math.floor(p.x*Q)];R.push({r,g,c,imp:imp===undefined?null:imp,raio:me.raio,n:l.length,z:l[0]&&l[0].z,h,po:[Math.hypot(po.x-30,po.y-30),Math.hypot(po.dx,po.dy)],portais:m.portais.length,peg:Math.max(...me.pegada.map(q=>Math.hypot(q.x-30,q.y-30))),alto:l[0]&&l[0].r.alto,me:me.altura})}return R}"""
que = sys.argv[1] if len(sys.argv) > 1 else 'planta'
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1300, 'height': 820}); er = []
    g.on('pageerror', lambda e: er.append(str(e))); g.on('console', lambda m: m.type == 'error' and er.append(m.text[:300]))
    g.goto('file:///' + RAIZ + '/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000); g.evaluate(FERR)
    if que == 'planta':
        for c in ('dnd', 'cthulhu', 'cyberpunk', 'moderno'):
            for s, t, imp in (('b1', 'p', None), ('b2', 'm', None), ('b3', 'g', None), ('b4', 'e', None), ('b2', 'm', -1), ('b4', 'e', -1)):  # -1: mundo guardado antes da T-076, planta de sempre
                r = g.evaluate(PLANTA, [c, t, s, 'castelo', imp]); ok(r['n'] == 1 and not r['falta'] and r['topo'] == r['nk'] and not r['bug'], f"{c} {t} {r.get('op')} imp {r.get('imp')}: {r.get('k')} vaos de fora existem dentro, {r.get('torres')} torres, topo {r.get('topo')}, {r.get('tri')} triangulos, alto {r.get('alto')} (medida {r.get('me')}) {(r.get('falta') or '')}")
        c8 = g.evaluate('M.castelo.cabe(8)'); ok(c8['W'] == 11 and c8['H'] == 9 and 8 < c8['raio'] < 8.5, f"disco 8 e pequeno demais, e cabe() avisa: {c8}")
        for hc in (3, 12):
          for r in g.evaluate(CONTRATO, hc): ok(r['raio'] <= r['r'] and r['n'] == 1 and abs(r['z'] - hc) < .1 and r['portais'] > 0 and abs(r['po'][1] - 1) < 1e-6 and abs(r['alto'] - r['me']) < (4 if r['imp'] is None else 8), f"disco {r['r']} giro {r['g']} imp {r['imp']}: {r['c']} raio {r['raio']:.1f} portao a {r['po'][0]:.1f} do centro, chao {r['z']}, alto {r['alto']:.1f} (medida {r['me']:.1f})")
    esp = lambda t=700: g.wait_for_timeout(t); fora, dentro = '#telhado button:nth-child(1)', '#telhado button:nth-child(2)'
    def espera(js):
        try: g.wait_for_function(js, timeout=3000); return True
        except Exception: return False
    def piso(z):
        """clica no andar z pelo prumo, abrindo-o antes se estiver recolhido"""
        g.mouse.move(700, 30); esp(200)
        if g.evaluate("document.getElementById('andares').classList.contains('dobra')"): r = g.locator('#puxaAndares').bounding_box(); g.mouse.move(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); esp(700)
        i = g.evaluate("z=>[...document.querySelectorAll('#pisos .piso b')].findIndex(b=>b.textContent===(z?String(z):'T'))", z); g.locator('#pisos .piso button').nth(i).click(); esp(900)
    if que == 'tela':
        g.evaluate("async()=>{M.app.E.tipo='castelo';M.app.E.tam='m';await M.app.gera({cenario:'dnd',semente:'b2'})}"); esp(900); a0 = g.evaluate('pr.marca(M.app.mapa)')
        for modo in ('cima', 'lado'):
            if modo == 'lado': g.click('#olhar [data-v=lado]'); g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.5', timeout=30000)
            g.evaluate('pr.centro()'); esp(900); ok(g.evaluate('pr.fechado()') == 1, modo + ': comeca fechado'); ok(g.locator('#telhado').is_visible(), modo + ': o controle Telhados aparece'); ok(g.locator('#puxaAndares').is_visible() and not g.locator('#pisos').is_visible(), modo + ': o prumo fica recolhido')
            x, y = g.evaluate('pr.ponto()'); g.mouse.move(x, y); g.wait_for_timeout(100); g.mouse.move(x + 2, y + 1); ok(espera("document.getElementById('palco').style.cursor==='pointer'"), modo + ': o cursor avisa'); g.mouse.click(x, y); esp(); ok(g.evaluate('pr.fechado()') == 0, modo + ': clicar abre'); ok(g.locator('#pisos').is_visible(), modo + ': aberto, o prumo aparece inteiro')
            g.click(fora); esp(); ok(g.evaluate('pr.fechado()') == 1, modo + ': Telhados fecha'); g.click(dentro); esp(); ok(g.evaluate('pr.fechado()') == 0, modo + ': Por dentro abre'); g.click(fora); esp()
            r = g.locator('#puxaAndares').bounding_box(); g.mouse.move(700, 30); esp(300); g.mouse.click(r['x'] + r['width'] / 2, r['y'] + r['height'] / 2); esp(900); ok(g.evaluate('M.app.mapa.z') == 0 and g.evaluate('pr.fechado()') == 1 and g.locator('#pisos').is_visible(), modo + ': apontar e clicar logo no botao so abre o painel')
            piso(2); ok(g.evaluate('M.app.mapa.z') == 2, modo + ': escolher um andar leva a ele'); g.click(fora); esp(900); ok(g.evaluate('M.app.mapa.z') == 0 and g.evaluate('pr.fechado()') == 1, modo + ': Telhados, de um andar alto, volta e fecha')
            piso(0); ok(g.evaluate('pr.fechado()') == 0 and g.evaluate('M.app.mapa.z') == 0, modo + ': escolher o terreo abre'); g.click(fora); esp()
        ok(g.evaluate('pr.marca(M.app.mapa)') == a0, 'abrir e fechar nao mudou o mapa')
        # castelo no alto (montanha, T-067): o clique tem de acertar com o chao a 12, girado
        g.evaluate("async()=>{const m=M.novoMapa({cenario:'dnd',tipo:'aberto',semente:'alto',larg:60,alt:60});m.altura.fill(12);const p=M.castelo.receita({cen:'dnd',s:'alto',...M.castelo.cabe(10),x:30,y:30,g:.9});M.castelo.poe(m,p,M.app.pac,{h:12});await M.app.assume(m,{enquadra:true})}"); esp(1200)
        if not g.evaluate('M.app.Vi.on()'): g.click('#olhar [data-v=lado]')
        g.wait_for_function('M.app.Vi.on()&&M.app.Vi.C.i>.5', timeout=30000); g.evaluate('pr.centro()'); esp(900); ok(g.evaluate('pr.fechado()') == 1 and abs(g.evaluate('M.fora.lista(M.app.mapa)[0].z') - 12) < .1, 'a 12 de altura: fechado, com o pe no chao alto')
        x, y = g.evaluate('pr.ponto()'); g.mouse.move(x, y); g.mouse.click(x, y); esp(900); ok(g.evaluate('pr.fechado()') == 0, 'a 12 de altura: clicar abre'); g.click(fora); esp(); ok(g.evaluate('pr.fechado()') == 1, 'a 12 de altura: Telhados fecha')
    if que == 'mundo':
        marca = int(sys.argv[2]) if len(sys.argv) > 2 else 0; cen = sys.argv[3] if len(sys.argv) > 3 else 'dnd'; g.evaluate("([n,cen])=>M.app.assume({mundo:M.novoMundo({cenario:cen,semente:'7',...(n?{planeta:{continentes:7,gelo:true,relevo:true,cidades:n}}:{})})})", [marca, cen]); g.wait_for_function('M.app.pronto', timeout=60000)
        o = g.evaluate("async sede=>{const u=M.app.Mu;if(!sede){const o=u.D.lugares.find(o=>o.tipo==='castelo'&&!o.c);return [o.x,o.y]}const o=u.D.lugares.find(o=>o.k===0&&!o.terreno&&o.imp<.6&&o.imp>.4),p=(await u.mesa.planta(o)).pal;return [o.x+p.cx,o.y+p.cy]}", cen != 'dnd'); g.evaluate("async([x,y])=>{const u=M.app.Mu;await u.voa(x,y,u.zPara(22),200)}", o); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=60000); esp(1500); g.evaluate('pr.centro()'); esp(900)
        doc = "()=>{const d=M.app.mapa.mundo||M.app.mapa.cj.mundo;return JSON.stringify([M.dentrosDisco(d),d.portais,d.quadras.size])}"; q0 = g.evaluate("()=>{const m=M.app.mapa,p=M.fora.receitas(m)[0];return [p.x+m.ox,p.y+m.oy]}")
        # o mesmo pedaço de mundo em volta do castelo, em coordenadas do mundo: a mesa pode deslizar entre as duas leituras, e o recorte dela muda sozinho
        perto = "([X,Y])=>{const m=M.app.mapa,R=26,v=n=>n.toFixed(2),d=(x,y)=>Math.max(Math.abs(x+m.ox-X),Math.abs(y+m.oy-Y))<R,al=[],F=m.pecas.filter(o=>d(o.x,o.y)).map(o=>[o.p,v(o.x+m.ox),v(o.y+m.oy),v(o.g||0),v(o.e||1),o.t||0].join()).sort();for(let j=-R;j<=R;j++)for(let i=-R;i<=R;i++)al.push(v(M.alturaEm(m,X-m.ox+i,Y-m.oy+j)));const W=m.paredes.filter(w=>d((w.x1+w.x2)/2,(w.y1+w.y2)/2)).map(w=>[w.t||0,v(w.x1+m.ox),v(w.y1+m.oy),v(w.x2+m.ox),v(w.y2+m.oy)].join()).sort();return [F.length,W.length,X-R>m.ox&&Y-R>m.oy&&X+R<m.ox+m.larg&&Y+R<m.oy+m.alt,F,W,al]}"
        for _ in range(60):
            if g.evaluate(perto, q0)[2]: break  # a mesa ainda não cobre a volta toda
            esp(200)
        d0 = g.evaluate(doc); a0 = g.evaluate(perto, q0)
        ok(g.evaluate('pr.fechado()') >= 1, 'castelo da cidade nasce fechado'); t = g.evaluate("async()=>{const m=M.app.mapa,p=M.fora.receitas(m)[0],b=await M.app.Mu.mesa.bloco(Math.floor((p.x+m.ox)/32),Math.floor((p.y+m.oy)/32));return M.fora.lista(b).length}"); ok(t >= 1, 'no bloco de longe ele tambem esta fechado')
        x, y = g.evaluate('pr.ponto()'); g.mouse.move(x, y); g.mouse.click(x, y); esp(900); ok(g.evaluate('M.fora.aberto(M.fora.receitas(M.app.mapa)[0])'), 'clicar abre'); a1 = g.evaluate(perto, q0); print('       pecas e paredes em volta', a0[:3], a1[:3], 'mudou:', [k for k, u, v in zip(('pecas', 'paredes', 'altura'), a0[3:], a1[3:]) if u != v]); ok(g.evaluate(doc) == d0 and a0[2] and a0[0] > 0 and a1 == a0, 'abrir nao mudou o arquivo do mundo'); g.click(fora); esp(); ok(g.evaluate('pr.fechado()') >= 1, 'Telhados fecha')
        piso(1); ok(g.evaluate('M.app.mapa.z') == 1, 'escolher um andar leva a ele'); g.click(fora); esp(1200); ok(g.evaluate("M.app.vista") == 'mesa' and g.evaluate('pr.fechado()') >= 1, 'Telhados volta para a mesa e fecha')
    ok(not er, 'nenhum erro na pagina ' + ' | '.join(er[:3])); b.close()
print('TUDO CERTO' if not ruim else f'{len(ruim)} RUINS'); sys.exit(1 if ruim else 0)
