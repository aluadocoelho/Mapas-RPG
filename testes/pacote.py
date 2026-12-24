"""Prova do pacote .mundo no navegador: três mapas de tipos diferentes indo e voltando iguais, comparação de tamanho com o .mapa, arquivo estragado, cortado e de versão futura,
.mapa antigo, capa antes de abrir, arrastar para a janela, e nada pessoal dentro. Uso: python testes/pacote.py [pasta das fotos]"""
import sys, json, pathlib, base64
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf8'); R = pathlib.Path(__file__).resolve().parents[1]; fotos = sys.argv[1] if len(sys.argv) > 1 else None; ruins = []
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'RUIM   ') + nome, extra, flush=True); (None if ok else ruins.append(nome))
# igualdade do que interessa: o .mapa feito antes e o feito depois de passar pelo pacote, sem o que nasce de novo em cada abertura
JS = """window.PV={igual(a,b){const q=v=>JSON.stringify(v,(k,x)=>k==='id'||k==='cam'?undefined:x);return q(a)===q(b)},
 dif(a,b){const q=v=>JSON.stringify(v,(k,x)=>k==='id'||k==='cam'?undefined:x),r=[];for(const k of new Set([...Object.keys(a),...Object.keys(b)]))if(q(a[k])!==q(b[k])){const x=a[k],y=b[k];r.push(k+': '+(Array.isArray(x)&&Array.isArray(y)?x.length+' e '+y.length+', '+q(y.find((v,i)=>q(v)!==q(x[i]))||x.find((v,i)=>q(v)!==q(y[i]))).slice(0,160):q(x)?.slice(0,120)+' e '+q(y)?.slice(0,120)))}return r},
 async vira(j){const u=await M.fazPacote({mapa:j,ficha:{}}),p=await M.espiaPacote(u);return p.abre()},
 f(u,n){return new File([u],n||'prova.mundo')}, dorme:t=>new Promise(k=>setTimeout(k,t)), recado:()=>document.querySelector('#recado')?.innerText||''}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(channel='chrome', headless=True, args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(viewport={'width': 1280, 'height': 800}, accept_downloads=True); js = g.evaluate; er = []; g.on('pageerror', lambda e: er.append(str(e)[:300]))
    pronto = lambda: g.wait_for_function('window.M&&M.app&&M.app.pronto&&!M.app.ocupado', timeout=90000)
    g.goto((R / 'index.html').as_uri()); pronto(); js(JS)
    def baixa(bt):
        js("M.app.aba('guardar')"); g.wait_for_timeout(300)
        with g.expect_download(timeout=60000) as d: g.click(bt)
        return d.value.suggested_filename, pathlib.Path(d.value.path()).read_bytes()
    def abre(nome, dados): g.set_input_files('#arquivo', {'name': nome, 'mimeType': 'application/octet-stream', 'buffer': dados}); g.wait_for_timeout(500)
    empac = "async()=>{window.J=await M.app.empacota();return J.cenario}"
    tam, capas = [], []; capa = "async()=>{const p=await M.espiaPacote(await M.pacoteDaqui());return (p.capa||[]).length}"
    for nome, arq in [('castelo dnd', 'antes-dnd-castelo.json'), ('taverna cyberpunk', 'antes-cyberpunk-taverna.json')]:
        velho = (R / 'testes/dados' / arq).read_bytes(); doc = json.loads(velho); doc = doc.get('mapa', doc) if doc.get('formato') is None else doc
        abre('velho.mapa', json.dumps(doc).encode()); pronto(); js(empac); n, u = baixa('#baixarPacote'); _, m = baixa('#baixar'); capas.append(js(capa)); tam.append((nome, len(u), len(m)))
        ve(f'{nome}: o .mapa antigo abre e sai como .mundo', n.endswith('.mundo') and u[:8] == b'\x89MUNDO\r\n', n)
        abre('x.mundo', u); ve(f'{nome}: mostra a capa antes de abrir', js("!!document.querySelector('#capaPacote.on img')")); g.wait_for_timeout(300)
        if fotos: g.screenshot(path=f'{fotos}/pacote-{arq[6:-5]}.png')
        g.click('#capaPacote .forte'); g.wait_for_timeout(600); pronto(); ve(f'{nome}: volta igual', js("async()=>PV.igual(J,await M.app.empacota())"))
    js("""async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})}"""); pronto()
    js("async()=>{const u=M.app.Mu,o=u.D.lugares.find(o=>o.k===0);await u.voa(o.x,o.y,u.zPara(22),150)}"); g.wait_for_function("M.app.vista==='mesa'&&M.app.pronto", timeout=60000); g.wait_for_timeout(500)
    js("M.app.aba('pintar')"); g.click('#ferramentas button[data-v=agua]'); r = js("(()=>{const r=document.querySelector('#palco').getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]})()")
    g.mouse.move(*r); g.mouse.down(); g.mouse.move(r[0] + 140, r[1] + 30, steps=6); g.mouse.up(); g.wait_for_timeout(500); js("M.rumo.poeFavs([{n:'Lugar de prova',x:10,y:20,k:1,t:''}])"); js(empac)
    q = js("J.quadras.length"); n, u = baixa('#baixarPacote'); _, m = baixa('#baixar'); capas.append(js(capa)); tam.append(('mundo dnd mexido', len(u), len(m))); js("M.rumo.poeFavs([])")
    cx = js("""async()=>{await M.app.assume({mundo:M.novoMundo({cenario:'cthulhu',semente:'3'})})}"""); pronto(); abre('x.mundo', u); g.wait_for_timeout(300)
    if fotos: g.screenshot(path=f'{fotos}/pacote-mundo.png')
    g.click('#capaPacote .forte'); g.wait_for_function("M.app.mapa.mundo&&M.app.mapa.mundo.cenario==='dnd'&&M.app.pronto&&!M.app.ocupado", timeout=90000)
    g.wait_for_function("/Mapa aberto/.test(document.querySelector('#recado').textContent)", timeout=60000)
    # dentro do arquivo tem de estar tudo igual; e abrir pelo .mundo tem de dar o mesmo que abrir pelo .mapa, que é como sempre foi
    sai = js("async s=>{const b=atob(s),v=new Uint8Array(b.length);for(let i=0;i<b.length;i++)v[i]=b.charCodeAt(i);return PV.dif(J,await (await M.espiaPacote(v)).abre()).filter(t=>!t.startsWith('id:'))}", base64.b64encode(u).decode()); ve('mundo mexido: o que sai do arquivo é igual ao que entrou', q > 0 and not sai, sai or f'{q} quadra')
    aberto = js("async()=>{window.K=await M.app.empacota();const t=PV.dif(J,K).filter(t=>!t.startsWith('id:'));return [t.filter(x=>!x.startsWith('dentros:')),JSON.stringify(J.dentros),JSON.stringify(K.dentros)]}"); print('dentros antes ', aberto[1][:600]); print('dentros depois', aberto[2][:600]); ve('mundo mexido aberto: quadras, nomes, fichas e portais iguais', not aberto[0], aberto[0]); ve('os favoritos do mundo vieram junto', js("M.rumo.favs().map(f=>f.n)") == ['Lugar de prova'])
    print('tamanho em bytes:', '; '.join(f'{a}: .mundo {x}, .mapa {y}, {100 * x // y}%' for a, x, y in tam)); ve('tirando a capa, sempre menor que o .mapa', all(x - c < y for (_, x, y), c in zip(tam, capas)), f'capas de {capas} bytes')
    # arquivos ruins: avisa, não derruba e o que estava aberto continua
    antes = js("M.app.mapa.mundo.semente+M.app.mapa.mundo.cenario")
    def ruim(nome, dados, quer):
        js("document.querySelector('#recado')&&(document.querySelector('#recado').textContent='')"); abre('r.mundo', dados)
        if js("!!document.querySelector('#capaPacote.on .forte')"): g.click('#capaPacote .forte'); g.wait_for_timeout(700)
        t = js("PV.recado()"); ve(nome, quer in t and js("M.app.pronto&&M.app.mapa.mundo.semente+M.app.mapa.mundo.cenario") == antes, repr(t))
    x = bytearray(u); x[len(x) // 2] ^= 255; ruim('arquivo estragado no meio avisa', bytes(x), 'estragado'); x = bytearray(u); x[20] ^= 1; ruim('índice estragado avisa', bytes(x), 'estragado'); ruim('arquivo cortado avisa', u[:len(u) // 2], 'incompleto'); ruim('só a marca avisa', u[:12], 'estragado')
    x = bytearray(u); x[9] = 99; ruim('versão futura avisa', bytes(x), 'mais nova'); ruim('outro tipo de arquivo avisa', b'GIF89a' + b'\0' * 400, 'não é um mapa')
    # nada de quem fez, de onde ou quando
    lim = js("async s=>{const b=atob(s),v=new Uint8Array(b.length);for(let i=0;i<b.length;i++)v[i]=b.charCodeAt(i);const p=await M.espiaPacote(v),j=await p.abre();return JSON.stringify([p.ficha,p.prefs,Object.keys(j)])+'|'+(j.id||'')+'|'+(navigator.userAgent.slice(0,20))}", base64.b64encode(u).decode()); ve('sem data, aparelho ou identificador do mundo', lim.split('|')[1] == '' and lim.split('|')[2] not in lim.split('|')[0], lim.split('|')[0][:300])
    # arrastar para a janela
    js("""s=>{const b=atob(s),v=new Uint8Array(b.length);for(let i=0;i<b.length;i++)v[i]=b.charCodeAt(i);const d=new DataTransfer();d.items.add(PV.f(v));const P=document.querySelector('#palco');for(const t of ['dragenter','dragover'])P.dispatchEvent(new DragEvent(t,{dataTransfer:d,bubbles:true,cancelable:true}));window.D1=d}""", base64.b64encode(u).decode()); g.wait_for_timeout(300)
    ve('arrastando, mostra onde soltar', js("document.querySelector('#solta').classList.contains('on')")); js("document.querySelector('#palco').dispatchEvent(new DragEvent('drop',{dataTransfer:D1,bubbles:true,cancelable:true}))"); g.wait_for_timeout(700)
    ve('soltar abre a capa', js("!!document.querySelector('#capaPacote.on')&&!document.querySelector('#solta').classList.contains('on')")); g.keyboard.press('Escape'); g.wait_for_timeout(400); ve('Esc fecha a capa sem abrir', js("!document.querySelector('#capaPacote')"))
    ve('sem erro na página', not er, er[:3]); b.close()
print('RUINS:', ruins if ruins else 'nenhum'); sys.exit(bool(ruins))
