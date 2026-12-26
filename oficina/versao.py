# Refaz sw-lista.js: a versão do site e a marca de cada arquivo, para o guardador (sw.js) saber o que mudou. Rode por último, antes de publicar.
#   python oficina/versao.py            refaz
#   python oficina/versao.py --confere  só diz se está em dia (sai com 1 se não estiver)
# Lista velha não quebra o site: o arquivo que não bate com a marca vem sempre da rede e só deixa de abrir sem internet.
import sys, json, hashlib, pathlib, datetime
R = pathlib.Path(__file__).resolve().parents[1]; F = R / 'sw-lista.js'
def marca(a): return hashlib.sha1(a.read_bytes().replace(b'\r', b'')).hexdigest()[:16]  # sem o \r: no Windows o arquivo local tem, o publicado não
base = [R / 'index.html', R / 'estilo.css', *sorted((R / 'css').glob('*.css')), *sorted((R / 'js').rglob('*.js')), R / 'pecas/tamanhos.js']; peso = [a for p in ('pecas', 'modelos') for a in sorted((R / p).glob('*.js')) if a.name not in ('tamanhos.js', 'elenco-meu.js')]
nome = lambda a: a.relative_to(R).as_posix(); B, P = {nome(a): marca(a) for a in base}, {nome(a): marca(a) for a in peso}; v = hashlib.sha1(json.dumps([B, P]).encode()).hexdigest()[:8]
velho = F.read_text(encoding='utf-8') if F.exists() else ''
if f'"versao": "{v}"' in velho: print('sw-lista.js em dia, versão', v); sys.exit(0)
if '--confere' in sys.argv: print('RUIM: sw-lista.js velho. Rode python oficina/versao.py'); sys.exit(1)
F.write_text('/* Feito por oficina/versao.py. base: o que a página precisa para abrir; peso: os pacotes, guardados conforme o uso. */\nself.LISTA = ' + json.dumps({'versao': v, 'data': datetime.date.today().isoformat(), 'base': B, 'peso': P}, indent=0) + ';\n', encoding='utf-8', newline='\n'); print('versão', v, len(B), 'arquivos na base,', len(P), 'pacotes')
