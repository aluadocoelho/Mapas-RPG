# Oficina dos itens

Cada item é um objeto 3D de verdade, montado com o kit e pintado como pixel art. Quem abre na loja gira na mão.

| Arquivo | O que é |
|---|---|
| `kit.js` | `M.TINTAS` (rampas de sete tons), `M.MATERIAIS`, `M.Kit` (peças e formas), `M.fazItem` |
| `desenho.js` | o motor: `M.MotorItem(tela)` com `poe`, `retrato`, `vai`, `liga`, `gira` |
| `modelos-*.js` | os modelos: `M.MODELOS['familia'] = (k, p) => {...}` |
| `lista.js` | `M.ITENS_3D` (id do catálogo, nome, cenário, forma, parâmetros) e `MODELOS_MAIS` (arquivos novos) |
| `bancada.html`, `foto.py` | ver um item ou a folha de retratos |

## Regras do modelo

- Em pé: y para cima, x para os lados, z para quem olha. Use a medida que for cômoda; no fim tudo é centrado e posto na mesma escala.
- Peça de verdade, uma por uma: `k.peca(material, tinta, { movel, gravura })` antes de cada parte. O contorno escuro nasce entre números de peça.
- Formas: `torno`, `tubo`, `curva`, `toro`, `anel`, `caixa`, `placa`, `lamina`, `gema`, `estrela`, `esfera`, `superficie`, `tri`, `quad`; lugar com `k.em({ x, y, z, rx, ry, rz, e }, f)` e `k.gira(n, f)`. Faltou uma forma? Acrescente ao kit, sem mudar as que existem.
- Faces viradas para fora. Vidro é furado em xadrez: ponha o que há dentro antes.
- Gravura: uma folha por item, `k.gravura(l, a, g => ...)`, nas peças com `{ gravura: true }`, onde o par `u` vai de 0 a 1.
- O modelo devolve, se quiser: `rot` (pose), `vistas: [{ n, c, h, rot }]` (até 3, nos pontos bonitos), `moveis` (partes que se mexem, sem parar ou quando acesas), `acende` (texto do botão), `luz` (tinta do brilho), `estrelas`.
- De 2 a 20 mil vértices. Uma família cobre muitos itens por parâmetros, e irmãos precisam se distinguir a dois passos: silhueta primeiro, depois material e cor.
- Especial (`especial: true`) ganha parede de céu gravado, poeira de estrela e, quase sempre, um estado aceso. Comum fica sóbrio.

## Como olhar

`python foto.py saida.png folha=espada-reta,frasco` e `python foto.py saida.png item=adaga item=espada-longa`. Olhe a imagem, de frente e nas vistas, e conserte o que estiver feio, confuso ou flutuando.

## Lote das lojas

- `lista.js` tem os itens feitos à mão (toda a mercadoria de D&D que as lojas vendem hoje), com os ids do `catalogo.json`.
- `modelos-catalogo.js` cobre o resto: `M.doCatalogo({ id, nome, cenario, especial, forma, detalhe })` devolve um item pronto, escolhendo família e parâmetros pela forma sugerida, pelas palavras do nome e do detalhe e pela semente do id. `encantado` põe faíscas e estado aceso num modelo comum.
- `lista-prova.js` é só da bancada: o catálogo resumido, para ver os automáticos em `?folha=cyberpunk` e afins. Não precisa ir para a loja.
- Atalhos novos no kit: `cil`, `haste`, `bola`, `arcoPts`, `corrente`, `chama`, `monte`. Um modelo entra em outro com `M.usa(k, forma, p, lugar)`.
