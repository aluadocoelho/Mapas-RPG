"""Mundo guardado pronto e planta feita longe, na tela (T-081). Uso: python testes/gargalos.py [cenario]   (cerca de 1 min)
Reabrir não calcula o planeta de novo e devolve o mesmo; sem disco e sem o trabalhador das plantas, tudo segue funcionando."""
import sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); cen = sys.argv[1] if len(sys.argv) > 1 else 'dnd'; ruim = []; R = 'file:///' + Path(__file__).resolve().parents[1].as_posix() + '/index.html'
CONTA = "(()=>{window.PE={};const P=Worker.prototype.postMessage;Worker.prototype.postMessage=function(m,...a){const k=m&&(m.t==='nasce'&&!('antes' in m)?'vizinho':m.t||m.s);if(k)PE[k]=(PE[k]||0)+1;return P.call(this,m,...a)}})()"
SOMA = "()=>{const D=M.app.Mu.D;let h=0;for(const v of [D.pais,D.beira,D.vale,D.rios,D.vias])for(let i=0;i<v.length;i+=7)h=Math.imul(h^(v[i]*64|0),16777619);return h+'|'+JSON.stringify(D.lugares.slice(0,400))+D.paises}"
MUNDO = "([c,s])=>M.app.assume({mundo:M.novoMundo({cenario:c,semente:s,planeta:{continentes:7,gelo:true,relevo:true,cidades:2}})})"
PLANTA = "async()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.g===3&&!o.terreno&&o.imp<.6),c=await u.mesa.planta(o);return [c.pecas.length,Math.round(c.muro(0,0)*100),!!c.pal]}"
def ok(c, t):
    print('certo  ' if c else 'FALHOU ', t, flush=True); ruim.append(t) if not c else None
with sync_playwright() as pw:
    pasta = tempfile.mkdtemp(); s1 = p1 = None
    for vez in (1, 2, 3):  # 3: sem disco e sem trabalhador de planta
        cx = pw.chromium.launch_persistent_context(pasta if vez < 3 else tempfile.mkdtemp(), channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'], viewport={'width': 1200, 'height': 760}); g = cx.pages[0]; er = []; g.on('pageerror', lambda e: er.append(str(e)[:200])); g.add_init_script(CONTA)
        if vez == 3: g.add_init_script("(()=>{const o=IDBFactory.prototype.open;IDBFactory.prototype.open=function(n,...a){if(/mundos/.test(n))throw new Error('sem disco');return o.call(this,n,...a)};const P=Worker.prototype.postMessage;Worker.prototype.postMessage=function(m,...a){if(m&&m.s==='planta'){setTimeout(()=>this.onmessage({data:{n:m.n,x:'de propósito'}}),5);return}return P.call(this,m,...a)}})()")
        g.goto(R); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=60000)
        if vez != 2: g.evaluate(MUNDO, [cen, 'aurora']); g.wait_for_function('M.app.pronto', timeout=90000); g.wait_for_timeout(2500)
        c = g.evaluate('PE'); s = g.evaluate(SOMA); p = g.evaluate(PLANTA)
        if vez == 1: ok(c.get('nasce') == 1 and c.get('faixa', 0) > 1, 'a primeira vez calcula, em faixas'); s1, p1 = s, p; ok(p[2], 'a capital tem sede')
        if vez == 2: ok(g.evaluate('M.app.vista') == 'mundo' and not c.get('nasce'), 'reabrir não calcula o planeta de novo'); ok(s == s1, 'e é o mesmo planeta'); ok(p == p1, 'com a mesma capital'); g.evaluate('M.mundos.limpa()'); g.wait_for_timeout(300); ok(g.evaluate('M.mundos.quantos()') == 0, 'limpar esvazia')
        if vez == 3: ok(s == s1, 'sem disco nasce o mesmo planeta'); ok(p == p1, 'sem o trabalhador, a página faz a mesma planta')
        if vez == 1:  # os terrenos especiais têm planta própria e não podem ser atropelados pela da cidade comum
            t = g.evaluate("async()=>{const u=M.app.Mu,r=[];for(const t of ['floresta','montanha','ilhas']){const o=u.D.lugares.find(o=>o.terreno===t);if(o)r.push(t+' '+await u.mesa.planta(o).then(c=>c&&c.pecas.length?'ok':'vazia',e=>'erro '+e))}return r}"); ok(all(q.endswith('ok') for q in t), 'cidades em terreno especial: ' + ', '.join(t))
        ok(not er, 'sem erro na página ' + ' | '.join(er[:3])); cx.close()
print('TUDO CERTO' if not ruim else f'{len(ruim)} RUINS'); sys.exit(1 if ruim else 0)
