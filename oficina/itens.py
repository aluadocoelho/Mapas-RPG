# Monta modelos/itens.js, o pacote da vitrine das lojas: kit, motor, modelos, lista e os dados do catálogo, num arquivo só que desce quando a primeira loja abre.
#   python oficina/itens.py [pasta das fontes]   sem pasta, usa oficina/itens; com pasta, copia as fontes de lá para oficina/itens antes
# Item sem dado no catálogo entra só com o modelo; item do catálogo sem modelo fica de fora, e a loja mostra a linha sem retrato.
import sys, re, json, shutil, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; F = R / 'oficina/itens'
if len(sys.argv) > 1:
    O = pathlib.Path(sys.argv[1]); F.mkdir(exist_ok=True)
    for a in [*O.glob('*.js'), *O.glob('*.html'), *O.glob('*.py'), *O.glob('*.md')]: shutil.copyfile(a, F / a.name)
    shutil.copyfile(O.parent / 'catalogo.json', F / 'catalogo.json')
le = lambda n: (F / n).read_text(encoding='utf-8').replace('\r', ''); lista = le('lista.js'); mais = re.findall(r"'([^']+\.js)'", re.search(r'MODELOS_MAIS\s*=\s*\[(.*?)\]', lista, re.S).group(1)); mais = [m for m in mais if m != 'lista-prova.js']  # essa é só da bancada
C = json.loads(le('catalogo.json'))['itens']; D = {}
for q in C:
    d = [q['cenario'], q['nome'], q.get('tipo') or '', [l for l in q.get('dados') or [] if not l[0].lower().startswith('preço') and 'confirmar' not in l[1]], q.get('resumo') or '', q.get('lojas') or [], q.get('minimo') or 0, 1 if q.get('especial') else 0, q.get('raridade') or '', q.get('preco'), q.get('moeda') or '', q.get('na_loja') or [], q.get('forma') or '', q.get('detalhe') or '']; D[q['id']] = d
JUNTA = """(function (M) { 'use strict';
  const D = M.DADOS_ITENS, por = new Map(); for (const k in D) for (const n of D[k][11]) por.set(D[k][0] + '|' + n, k); // o nome que está na loja vale mais que o id
  for (const q of M.ITENS_3D) { const k = por.get(q.cenario + '|' + q.nome) || q.id, d = D[k] && D[k][0] === q.cenario ? D[k] : null; if (!d) continue; const e = { catalogo: k, tipo: d[2], dados: d[3], resumo: d[4], lojas: d[5], minimo: d[6], raridade: d[8], preco: d[9], moeda: d[10], nomes: d[11] }; if (d[7]) q.especial = q.especial === undefined ? true : q.especial; for (const c in e) if (q[c] === undefined) q[c] = e[c]; } const ja = new Set(M.ITENS_3D.map(q => q.catalogo || q.id)); // quem não tem modelo feito à mão ganha o do molde, só na hora em que for preciso
  M.ITENS_MOLDE = Object.keys(D).filter(k => !ja.has(k)).map(k => { const d = D[k]; return { id: k, catalogo: k, nome: d[1], cenario: d[0], especial: !!d[7], tipo: d[2], dados: d[3], resumo: d[4], lojas: d[5], minimo: d[6], raridade: d[8], preco: d[9], moeda: d[10], nomes: d[11], molde: { id: k, nome: d[1], cenario: d[0], especial: !!d[7], forma: d[12], detalhe: d[13] } }; }); M.DADOS_ITENS = null;
  const faz = M.fazItem; M.fazItem = q => { if (q.molde && !q.forma) { const r = M.doCatalogo(q.molde); q.forma = r.forma; q.p = r.p; if (r.rot) q.rot = r.rot; } return faz(q); }; })(window.M);"""
partes = ['/* Feito por oficina/itens.py a partir de oficina/itens. Não edite aqui. */', le('kit.js'), le('desenho.js'), le('modelos-espadas.js'), *[le(m) for m in mais], lista, 'window.M.DADOS_ITENS = ' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ';', JUNTA, le('da-casa.js')]
# só grava pacote que carrega inteiro e monta todos os itens: a fonte pode estar no meio de uma edição
import subprocess, tempfile, os
PROVA = r'''const fs = require('fs'), vm = require('vm'); global.window = global; global.M = {}; const g = new Proxy({}, { get: (t, k) => k in t ? t[k] : () => g, set: (t, k, v) => { t[k] = v; return true; } }); global.document = { createElement: () => ({ getContext: () => g, width: 0, height: 0 }) };
const b = fs.readFileSync(process.argv[2], 'utf8').replace(/\r/g, ''); vm.runInThisContext('(function (M) {\n' + b.slice(b.indexOf('  // texto ou número vira semente'), b.indexOf('  // ruído de gradiente 2D')) + '})(window.M); M.lim = (x, a, b) => Math.max(a, Math.min(b, x));'); vm.runInThisContext(fs.readFileSync(process.argv[3], 'utf8')); let n = 0; const ruim = []; for (const q of M.ITENS_3D.concat(M.ITENS_MOLDE)) try { M.fazItem(q); n++; } catch (e) { ruim.push(q.id + ': ' + e.message); } console.log(n + ' itens montados'); if (ruim.length) { console.log(ruim.slice(0, 12).join('\n')); process.exit(1); }'''
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td); (td / 'p.js').write_text(PROVA, encoding='utf-8'); (td / 'itens.js').write_text('\n'.join(partes) + '\n', encoding='utf-8', newline='\n'); r = subprocess.run(['node', str(td / 'p.js'), str(R / 'js/base.js'), str(td / 'itens.js')], capture_output=True, text=True, encoding='utf-8')
if r.returncode: print('NÃO GRAVOU: o pacote não monta.\n' + (r.stdout + r.stderr)[-1500:]); sys.exit(1)
print(r.stdout.strip()); S = R / 'modelos/itens.js'; S.write_text('\n'.join(partes) + '\n', encoding='utf-8', newline='\n'); print('modelos/itens.js', S.stat().st_size // 1024, 'KB,', len(mais) + 1, 'arquivos de modelo,', len(D), 'itens no catálogo')
