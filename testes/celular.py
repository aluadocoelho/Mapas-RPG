"""Prova num Android de verdade ou emulado, pelo cabo: Chrome do aparelho, com toques reais mandados pelo adb.
1. python -m http.server 8791 --bind 127.0.0.1   (na pasta do projeto)
2. python testes/celular.py [pasta das fotos]
Usa o adb do Android SDK e só abre a página local no aparelho."""
import json, os, subprocess, sys, time
from pathlib import Path
ADB = os.environ.get('ADB') or str(Path(os.environ['LOCALAPPDATA']) / 'Android/Sdk/platform-tools/adb.exe'); FOTOS = sys.argv[1] if len(sys.argv) > 1 else None; URL = 'http://localhost:8791/index.html'; falhas = []; t0 = time.time()
def adb(*a, bruto=False): r = subprocess.run([ADB, *a], capture_output=True); return r.stdout if bruto else r.stdout.decode('utf-8', 'replace').strip()
def ve(nome, ok, extra=''): print(('certo  ' if ok else 'FALHOU ') + nome, extra, f'{time.time()-t0:.0f}s', flush=True); ok or falhas.append(nome)
def foto(n):
    if FOTOS: open(f'{FOTOS}/cel_{n}.png', 'wb').write(adb('exec-out', 'screencap', '-p', bruto=True))
import urllib.request
adb('reverse', 'tcp:8791', 'tcp:8791'); adb('shell', 'am', 'force-stop', 'com.android.chrome'); adb('shell', 'am', 'start', '-n', 'com.android.chrome/com.google.android.apps.chrome.Main', '-a', 'android.intent.action.VIEW', '-d', URL); time.sleep(5); adb('forward', 'tcp:9333', 'localabstract:chrome_devtools_remote')
# o Chrome do Android fala o mesmo protocolo do computador, uma conversa por aba
import base64, socket, struct
class Fio: # o mínimo de WebSocket, para não pedir biblioteca nenhuma
    def __init__(s, url):
        _, _, casa, cam = url.split('/', 3); h, p = casa.split(':'); s.s = socket.create_connection((h, int(p)), 90); s.b = b''; s.s.sendall(f'GET /{cam} HTTP/1.1\r\nHost: {casa}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n'.encode())
        while b'\r\n\r\n' not in s.b: s.b += s.s.recv(4096)
        s.b = s.b.split(b'\r\n\r\n', 1)[1]
    def le(s, n):
        while len(s.b) < n: s.b += s.s.recv(65536)
        r, s.b = s.b[:n], s.b[n:]; return r
    def send(s, t): d = t.encode(); m = os.urandom(4); l = len(d); s.s.sendall(b'\x81' + (bytes([128 | l]) if l < 126 else b'\xfe' + struct.pack('>H', l) if l < 65536 else b'\xff' + struct.pack('>Q', l)) + m + bytes(c ^ m[i & 3] for i, c in enumerate(d)))
    def recv(s):
        r = b''
        while True:
            a, l = s.le(2); l &= 127; l = struct.unpack('>H', s.le(2))[0] if l == 126 else struct.unpack('>Q', s.le(8))[0] if l == 127 else l; d = s.le(l)
            if a & 15 in (0, 1): r += d
            if a & 128 and a & 15 in (0, 1): return r.decode()
for _ in range(30):
    try: L = [o for o in json.load(urllib.request.urlopen('http://127.0.0.1:9333/json')) if o['url'].startswith('http://localhost:8791') and o['type'] == 'page']
    except Exception: L = []
    if L: break
    time.sleep(.5)
w = Fio(L[0]['webSocketDebuggerUrl']); n = 0; erros = []
def cdp(m, **p):
    global n; n += 1; w.send(json.dumps({'id': n, 'method': m, 'params': p}))
    while True:
        d = json.loads(w.recv())
        if d.get('id') == n: return d.get('result', d)
        if d.get('method') == 'Runtime.exceptionThrown': e = d['params']['exceptionDetails']; erros.append((e.get('exception') or {}).get('description', e['text'])[:300])
        if d.get('method') == 'Runtime.consoleAPICalled' and d['params']['type'] == 'error': erros.append(' '.join(str(a.get('value') or a.get('description')) for a in d['params']['args'])[:300])
def js(x):
    r = cdp('Runtime.evaluate', expression=x, awaitPromise=True, returnByValue=True)
    if 'exceptionDetails' in r: raise SystemExit(r['exceptionDetails'].get('exception', {}).get('description', r))
    return r['result'].get('value')
def espera(q, t=90):
    f = time.time() + t
    while not js(f'!!({q})'):
        if time.time() > f: ve('esperou demais: ' + q, False); return
        time.sleep(.2)
cdp('Runtime.enable'); espera("document.readyState==='complete'&&window.M&&M.app&&M.app.pronto"); ve('abre', True, js("[navigator.userAgent.match(/Android[^;]*|Chrome.[0-9]+/g).join(' '),M.app.aparelho.nome,M.app.mo.nivel,innerWidth+'x'+innerHeight].join(' | ')"))
# do ponto da página para o vidro: a barra do navegador fica em cima
tela = [int(v) for v in adb('shell', 'wm', 'size').split()[-1].split('x')]; dpr = js('devicePixelRatio')
js("window.__t=null;addEventListener('pointerdown',e=>{__t=[e.clientX,e.clientY,e.pointerType]},true);1"); 
TOPO = None
def vidro(x, y): return str(round(x * dpr)), str(round(y * dpr + (TOPO or 0)))
adb('shell', 'input', 'tap', str(tela[0] // 2), str(int(tela[1] * .22))); time.sleep(.5); p = js('__t'); TOPO = int(tela[1] * .22) - p[1] * dpr; ve('o toque chega como toque', p[2] == 'touch', p)
def toca(sel): x, y = js(f"(()=>{{const q={sel};q.scrollIntoView({{block:'nearest'}});const r=q.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}})()"); time.sleep(.15); x, y = js(f"(()=>{{const r={sel}.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}})()"); adb('shell', 'input', 'tap', *vidro(x, y)); time.sleep(.6)
def risca(a, b, ms=700): adb('shell', 'input', 'swipe', *vidro(*a), *vidro(*b), str(ms)); time.sleep(.5)
ritmo = lambda faz: js("new Promise(r=>{let u=performance.now(),f=[];const q=()=>{const a=performance.now();f.push(a-u);u=a;" + faz + ";M.app.pede();f.length<60?requestAnimationFrame(q):r([f.sort((a,b)=>a-b)[30],f[56]].map(Math.round))};requestAnimationFrame(q)})")
R = js("(()=>{const r=M.app.area();return [r.left,r.top,r.width,r.height]})()"); C = [R[0] + R[2] / 2, R[1] + R[3] / 2]; r = ritmo('M.app.V.x+=.02'); ve('passeia de cima', r[0] < 70, r); foto('cima')
js("M.app.aba('pintar')"); time.sleep(.6); h0 = js('M.app.mapa.altura.reduce((a,b)=>a+b,0)'); risca((C[0] - 60, C[1]), (C[0] + 60, C[1] + 20), 1200); time.sleep(1); ve('pinta com o dedo', js('M.app.mapa.altura.reduce((a,b)=>a+b,0)') != h0 or js("!document.querySelector('#desfaz,[id*=desf]').disabled")); foto('pinta')
js("M.app.aba('fichas')"); time.sleep(.6); toca("[...document.querySelectorAll('[data-tela=fichas] button')].find(b=>b.textContent==='Névoa')"); toca("document.querySelector('[data-tela=fichas] .chave')"); ve('liga a névoa pelo toque', js("!!(M.lar(M.app).veu||{}).on")); toca("[...document.querySelectorAll('[data-tela=fichas] .grade4 button')].find(b=>b.textContent==='Pincel')"); risca((C[0] - 80, C[1] - 40), (C[0] + 60, C[1] + 30)); time.sleep(.6)
ve('abre a névoa com o dedo', js("Object.keys(M.lar(M.app).veu.q).length") > 0); foto('nevoa'); toca("document.querySelector('[data-tela=fichas] .chave')")
js("document.querySelector('#olhar [data-v=lado]').click()"); time.sleep(.6); simples = js("document.querySelector('#convite').classList.contains('on')"); print('       a ferramenta ' + ('avisou que a placa é simples' if simples else 'não viu problema na placa')); simples and js("[...document.querySelectorAll('#convite button')].find(b=>/Inclinar/.test(b.textContent)).click()"); espera('M.app.Vi.on()&&M.app.pronto'); time.sleep(3); r = ritmo('0'); ve('vista inclinada', r[0] < 120, r); foto('inclinada'); js("M.app.Vi.para(false)"); time.sleep(1.5)
js("M.app.assume({mundo:M.novoMundo({cenario:'dnd',semente:'7'})})"); espera('M.app.pronto'); time.sleep(1); foto('planeta'); js("(()=>{const L=M.app.Mu.D.lugares.find(o=>o.k===1);M.app.Mu.voa(L.x,L.y,M.app.Mu.zPara(22),300)})()"); espera("M.app.vista==='mesa'"); time.sleep(4); r = ritmo('M.app.V.x+=.05;M.app.prende()'); ve('anda no mundo', r[0] < 90, r); foto('mundo')
js("M.app.aba('guardar')"); time.sleep(.8); foto('guardar'); js("window.M.ultimaExportacao=null;1"); toca("document.querySelector('#exportar')"); espera('M.ultimaExportacao', 40); ve('exporta', True, js('M.ultimaExportacao')); foto('exportou')
ve('a placa não caiu', not js('M.app.mo.gl.isContextLost()'), js('performance.memory?Math.round(performance.memory.usedJSHeapSize/1e6)+" MB":""')); print('erros:', erros[:5] or 'nenhum'); sys.exit(1 if falhas or erros else 0)
