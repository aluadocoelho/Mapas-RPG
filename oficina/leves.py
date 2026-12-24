# Refaz as miniaturas das folhas (pecas/<cenario>.leve.js) e a lista de tamanhos (pecas/tamanhos.js). Rode depois de mexer em qualquer pacote de pecas/ ou modelos/.
#   python oficina/leves.py            refaz o que mudou
#   python oficina/leves.py --confere  só diz se está em dia (sai com 1 se não estiver)
# A cor em miniatura é a mesma que o motor tira da folha inteira (16 pontos por quadrado, reduzida pelo próprio Chrome): o contorno das casas sai dela e tem que ser idêntico.
import sys, re, io, os, json, base64, hashlib, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; P = R / 'pecas'; SO_VE = '--confere' in sys.argv
marca = lambda t: hashlib.sha1(t.encode()).hexdigest()[:12]; cheios = {a.stem: a.read_text(encoding='utf-8') for a in sorted(P.glob('*.js')) if '.' not in a.stem and a.stem != 'tamanhos'}
tam = {f'{p}/{a.name}': len(a.read_bytes()) for p in ('pecas', 'modelos') for a in sorted((R / p).glob('*.js')) if '.' not in a.stem and a.stem != 'tamanhos'}; ruim = []
# as folhas extras (terras sombrias, terrenos, campo, cidade) só vêm depois, com o mapa já aberto: não precisam de miniatura
faltam = [c for c, t in cheios.items() if '_' not in c and f'"de":"{marca(t)}"' not in ((P / f'{c}.leve.js').read_text(encoding='utf-8')[:200] if (P / f'{c}.leve.js').exists() else '')]
if SO_VE: ruim += [f'miniatura velha: {c}' for c in faltam]
elif faltam:
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True); g = b.new_page()
        for c in faltam:
            t = cheios[c]; im = {k: re.search(r'"' + k + r'"\s*:\s*"(data:image/webp;base64,[^"]+)"', t)[1] for k in ('cor', 'relevo', 'brilho')}; dens = int(re.search(r'"densidade":(\d+)', t)[1]); sai = {}
            png = g.evaluate("""async([u,k])=>{const i=new Image();i.src=u;await i.decode();const b=await createImageBitmap(i,{resizeWidth:Math.round(i.width*k),resizeHeight:Math.round(i.height*k),resizeQuality:'medium'}),c=document.createElement('canvas');c.width=b.width;c.height=b.height;c.getContext('2d').drawImage(b,0,0);return c.toDataURL('image/png')}""", [im['cor'], 16 / dens]); cor = Image.open(io.BytesIO(base64.b64decode(png.split(',')[1]))).convert('RGBA'); w, h = cor.size
            for k, i, q in (('cor', cor, 62), ('relevo', None, 60), ('brilho', None, 60)):
                i = i or Image.open(io.BytesIO(base64.b64decode(im[k].split(',')[1]))).convert('RGB').resize((w, h) if k == 'relevo' else (w // 2, h // 2), Image.LANCZOS); f = io.BytesIO(); i.save(f, 'webp', quality=q, method=6, alpha_quality=100); f = f.getvalue(); sai[k] = 'data:image/webp;base64,' + base64.b64encode(f).decode()
                if k == 'cor': assert Image.open(io.BytesIO(f)).convert('RGBA').getchannel('A').tobytes() == cor.getchannel('A').tobytes(), 'o contorno mudou'
            n = t.replace(f'PECAS_PACOTE("{c}", {{', f'PECAS_PACOTE("{c}.leve", {{"leve":true,"de":"{marca(t)}",', 1); assert n != t
            for k in sai: n = n.replace(im[k], sai[k], 1)
            (P / f'{c}.leve.js').write_text(n, encoding='utf-8', newline='\n'); print(f'{c}: {len(t) / 1e6:.2f} MB, miniatura {len(n) / 1e3:.0f} KB')
        b.close()
txt = '/* Feito por oficina/leves.py: quanto pesa cada pacote, para a tela de espera contar sem inventar. */\nif (window.CARGA) CARGA.tamanho = ' + json.dumps(tam) + ';\n'; T = P / 'tamanhos.js'
if (T.read_text(encoding='utf-8') if T.exists() else '') != txt: ruim.append('tamanhos.js velho') if SO_VE else T.write_text(txt, encoding='utf-8', newline='\n')
print('RUIM: ' + '; '.join(ruim) if ruim else 'miniaturas e tamanhos em dia'); sys.exit(bool(ruim))
