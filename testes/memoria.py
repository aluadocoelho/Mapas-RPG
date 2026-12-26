"""Prova que passear pelo mundo não enche a memória: visita lugares seguidos e reprova se os dados em memória passam do teto ou não param de crescer.
Confere também que o lugar que foi solto volta inteiro: andar mexido continua mexido, e a escada continua levando.
Uso: python testes/memoria.py [--n 16] [--teto 220] [--pasta outra/copia]
Com MARCA=2 no ambiente, no mundo novo (T-076)."""
import sys, os, pathlib
from playwright.sync_api import sync_playwright
a = sys.argv[1:]; op = lambda k, v: type(v)(a[a.index(k) + 1]) if k in a else v
R = op('--pasta', pathlib.Path(__file__).resolve().parents[1].as_posix()); N, TETO, CRESCE = op('--n', 16), op('--teto', 220), 30;  # um andar mexido fica inteiro na memória: uns 40 MB a mais que só passear
ruins = []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'RUIM   ') + nome, extra, flush=True); (None if ok else ruins.append(nome))
VAI = "async i=>{M.app.sai();const L=M.app.Mu.D.lugares,o=L[(i*137+40)%L.length];await M.app.Mu.voa(o.x,o.y,M.app.Mu.zPara(20),120)}"
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--js-flags=--expose-gc']); g = b.new_page(viewport={'width': 1280, 'height': 800}); js = g.evaluate; g.add_init_script(f"self.MARCA={int(os.environ.get('MARCA', 0))}"); er = []; g.on('pageerror', lambda e: er.append(str(e)))
    g.goto(f'file:///{R}/index.html'); g.wait_for_function('window.M&&M.app&&M.app.pronto', timeout=90000)
    js("async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7',...(self.MARCA?{planeta:{continentes:7,gelo:true,relevo:true,cidades:self.MARCA}}:{})})})}"); g.wait_for_function('M.app.pronto&&M.app.Mu.quieto', timeout=90000); c = g.context.new_cdp_session(g)
    def mem(): js('gc()'); js('gc()'); return round((c.send('Runtime.getHeapUsage').get('backingStorageSize') or 0) / 1e6)
    def vai(i): js(VAI, i); g.wait_for_function("M.app.vista==='mesa'", timeout=60000); g.wait_for_timeout(300)
    l = [mem()]; andar = None
    for i in range(N):
        vai(i)
        # no primeiro lugar com escada, muda um andar de cima e vai embora
        if andar is None: andar = js("""async i=>{const d=M.app.mapa.mundo.dentros.find(d=>d.cj&&d.cj.janela===M.app.mapa); if(!d) return null; const z=(M.listaAndares({cj:d.cj,z:0}).find(a=>a.z)||{}).z; if(!z||!await M.levaAndar(d.id,z)) return null; const m=M.app.mapa; m.nomes=m.nomes.concat({k:Object.keys(M.LETRA)[0],x:3,y:3,t:'prova'}); M.voltaAoChao(); return {i,id:d.id,z}}""", i) if js("()=>!!M.levaAndar") else None
        if i % 4 == 3: l.append(mem())
    print('MB em arrays, de 4 em 4 lugares:', l)
    ve(f'com {N} lugares fica abaixo de {TETO} MB', l[-1] < TETO, f'{l[-1]} MB'); ve(f'da metade ao fim cresce menos de {CRESCE} MB', l[-1] - l[len(l) // 2] < CRESCE, f'{l[-1] - l[len(l) // 2]} MB')
    n = js("()=>M.app.mapa.mundo.dentros.filter(d=>d.cj&&d.cj.janela&&d.cj.janela.altura&&d.cj.janela!==M.app.mapa).length"); ve('nenhum lugar de trás segura a área editável', n == 0, n)
    if andar:
        vai(andar['i']); r = js("async o=>{const ok=await M.levaAndar(o.id,o.z),m=M.app.mapa,tem=m.nomes.some(n=>n.t==='prova'),z=m.z,de=!!(m.cj&&m.cj.janela&&m.cj.janela.altura);M.voltaAoChao();return {ok:!!ok,tem,z,de,mesa:M.app.vista}}", andar)
        ve('o andar mexido volta inteiro depois do passeio', r == {'ok': True, 'tem': True, 'z': andar['z'], 'de': True, 'mesa': 'mesa'}, r)
    else: ve('achou um lugar com escada para provar', False)
    ve('sem erro na página', not er, er[:3]); b.close()
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(bool(ruins))
