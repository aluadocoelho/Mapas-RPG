# Como as partes se encaixam

Base comum de T-014, T-019 a T-022, T-026, T-034 e T-035. Quem mexe nessas tarefas parte daqui e não muda o formato sem avisar o moderador.

## O que o mapa guarda

| Campo | O que é |
|---|---|
| `m.seres` | Fichas de personagens, monstros, NPCs e outros. `{ id, k, n, x, y, t, s, c, g, i?, v?, m?, nota?, oc? }`: tipo, nome, posição, lado em quadrados, símbolo, cor, giro, imagem em data URL, vida `[atual, total]`, marcas, anotação, oculto dos jogadores. `te`, `pf` e `mim`: tesouro, móvel e mímico (js/tesouros.js); `do`: o jogador dono (js/papel.js) |
| `m.portais` | Pontos que levam a outro ponto. `{ id, k, n, x, y, t, c, g, par, la }`. `par` é o id do outro lado. `la` diz onde ele mora quando não é neste andar: `{ d: id do lugar por dentro, z: andar }` |
| `m.z`, `m.andar`, `m.cj` | Andar (0 é o chão), nome do andar e o conjunto `{ id, nome, andares: { 0: mapa, 1: mapa, '-1': mapa } }` |

- `m.terrenos`: os lugares especiais que tocam o mapa (`js/terrenos.js`). Na mesa do mundo quem põe é `js/mesa.js`. Num mapa solto, só a cidade do fundo do mar, que viaja no arquivo como `terrenos: [{ id, x, y, e }]` e nasce de novo ao abrir.
- `doc.planeta`: `cidades` (1 ou 2) e `mar` (1) dizem que cidades o mundo tem. Mundo guardado sem a marca continua como nasceu.
- Seres e portais já entram em desfazer, crescer, salvar, abrir e no mundo (`doc.seres` e `doc.portais`, em quadrados do mundo). Os filtros de arquivo estão em `M.limpaSer` e `M.limpaPortal`: campo novo só passa se for posto lá.
- Cada andar é um mapa comum. Eles se alinham por `ox` e `oy`, então podem ter tamanhos diferentes. `app.vaiAndar(z)` troca de andar sem a tela pular, e o desfazer vai ao andar certo antes de agir.
- Para mudar um dado: `H.abre(mapa)`, trocar o objeto por outro (nunca mudar por dentro), `H.fecha()`, `app.marcaEdicao()`.

## Como uma parte entra na tela

Cada parte mora em arquivo próprio, carregado antes de `js/interface.js`:

```js
(M.partes = M.partes || []).push(app => ({ comeca, paira, tecla, desenha, aba, mapa, mudou }));
```

Os ganchos estão explicados no começo de `js/interface.js`. O estilo de cada parte fica em arquivo próprio (`css/<parte>.css`), para ninguém disputar o fim de `estilo.css`.

## Quem mexe em quê nesta rodada

| Frente | Arquivos |
|---|---|
| Seres e teleporte (T-026, T-034) | `js/seres.js`, `js/portais.js`, `css/seres.css`, `testes/seres.py` |
| Andares e interiores (T-014, T-019, T-020, T-022, T-035) | `js/andares.js`, `js/predios.js`, `css/andares.css`, `testes/andares.py`, `js/geradores.js`, `js/lugares.js`, `js/reino.js`, `js/regioes.js` |
| Navios e peças de dentro (T-021, T-036) | `js/navios.js`, `oficina/`, `pecas/`, `modelos/`, `testes/navios.py` |
| Capitais (T-031) | `js/capitais.js`, `js/comercio.js`, `js/ficha-lugar.js`, `testes/capitais.py` |
| Névoa, fases e computador fraco (T-030, T-032, T-033) | `js/motor.js`, `js/inclinado.js`, `js/vista.js`, `js/mesa.js`, `js/mundo.js`, `js/interface.js` |
