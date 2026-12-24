# Mapas de RPG

Gerador e editor de mapas de mesa no navegador, com quatro cenários: **D&D**, **Cthulhu**, **Cyberpunk** e **Moderno**. Aperte um botão e nasce um mapa pronto; depois pinte por cima como se fosse desenho.

| D&D | Cthulhu |
|---|---|
| ![Aldeia](imagens/dnd.jpg) | ![Costa](imagens/cthulhu.jpg) |
| **Cyberpunk** | **Moderno** |
| ![Distrito](imagens/cyberpunk.jpg) | ![Bairro](imagens/moderno.jpg) |

![Reino](imagens/reino-dnd.jpg)

**Abra no navegador:** https://aluadocoelho.github.io/Mapas-RPG/

## Como abrir

Pelo endereço acima ou, com a pasta baixada, com dois cliques em `index.html`. Não precisa instalar nada nem ligar servidor. Precisa de um navegador atual com WebGL2, no computador ou no celular. Foi testado no Chrome, no Firefox e no motor do Safari (WebKit), no computador, e no Chrome de um Android 14 emulado. Exportar em vídeo depende do navegador; onde não dá, a opção não aparece.

## Como usar

1. **Gerar:** escolha o cenário, o lugar e o ambiente (natural, neve, deserto, selva ou vulcão) e aperte *Gerar outro mapa*. Há onze lugares por cenário, da taverna e do navio ao reino inteiro. A mesma semente devolve sempre o mesmo mapa. *Começar com um mapa vazio* abre um campo limpo.
2. **Expandir:** escolha uma forma (círculo, triângulo, hexágono, quadrado, disforme ou lápis), arraste ao lado do mapa, diga o que tem ali e abra. Rio, estrada e mar continuam na área nova, e a masmorra abre uma porta para ela. *Outra versão* sorteia de novo só aquele pedaço. Cada área pode ter o próprio ambiente. Mapa de reino cresce com mais reino, porque a escala é outra.
3. **Pintar:** em *Relevo*, clique e segure: quanto mais tempo, mais alta a montanha. Há também água, estrada, floresta, terreno, salas, paredes, portas, janelas e peças para colocar, girar e apagar. Em *Nome*, toque no mapa para escrever e arraste para mudar de lugar.
4. **Fichas:** personagens, monstros e pontos de teleporte. Clique ou arraste para o mapa; toque numa ficha para mudar nome, lado, vida e condições, ou usar sua própria imagem. Ligue dois pontos e a ficha que entra em um sai no outro. Em *Névoa*, cubra o mapa e abra por cômodo, pincel, retângulo ou laço; os heróis abrem o que enxergam ao andar. *Tela dos jogadores* é uma janela para a TV, só com o que já foi aberto.
5. **Clima:** hora do dia, névoa, chuva (ou neve e cinza, conforme o ambiente) e grade (quadrada, hexagonal ou nenhuma). Em *Desempenho*, escolha entre automático, leve e completo.
6. **Guardar:** baixe a imagem leve (WebP), sem perda (PNG) ou um vídeo curto que se repete (WebM), com o peso à vista antes de baixar; guarde no navegador ou salve o arquivo `.mapa`, que continua editável em outro aparelho.

Para caçar defeito de passagem entre as vistas, abra com `?depura` no endereço ou aperte `Ctrl+Shift+D`: o depurador vigia os últimos 15 s, aponta travada, tela lavada e névoa de carga, e salva uma tira de fotos.

No celular, um dedo pinta e dois dedos passeiam e aproximam. No teclado: `Ctrl+Z` desfaz, `Ctrl+Y` refaz e `P` recolhe o painel. No celular, a alça acima das abas fecha, abre ou estica o painel.

## O que tem por dentro

- **Tudo é altura.** Terreno, parede e peça têm relevo próprio, e uma luz só ilumina tudo. Por isso a hora do dia muda sombra e cor de verdade.
- **Rede neural de erosão.** Uma rede pequena (16.849 pesos, 45 KB), treinada aqui com simulações de chuva sobre montanhas, esculpe cristas e vales enquanto você pinta. Roda na placa de vídeo da pessoa, sem serviço externo. Dá para desligar em *Clima > Extras*.
- **Duas vistas.** De cima ou inclinada (tecla V), com o mapa em pé como maquete. Dá para pintar, mover peças e exportar nas duas. Q e E giram, o botão direito gira e inclina, e no celular são dois dedos.
- **Leve em computador simples.** A ferramenta percebe quando não há placa de vídeo, guarda o desenho pronto e propõe ficar na vista de cima (`js/leve.js`). Ali a rede de erosão roda no processador, em paralelo (`js/erosao.js`, escrita em `neural/erosao.rs`). Os mapas nascem fora da tela, num trabalhador (`js/obreiro.js`).
- **Peças próprias.** Árvores, telhados, pedras, móveis e carros foram modelados no Blender por receitas em Python (`oficina/`) e viram folhas de cor, relevo e brilho (`pecas/`).
- **Andares.** Castelo, navio, taverna, casa e masmorra têm mais de um piso, ligados por escadas. O prumo à esquerda do mapa, as teclas PageUp e PageDown ou um toque na escada mudam de piso; o de baixo aparece esmaecido. *Por dentro* levanta o telhado da construção em que você tocar. Cada prédio é uma receita pequena, e o andar nasce quando alguém entra (`js/andares.js`, `js/predios.js`, `js/navios.js`).
- **Geração procedural.** Onze lugares por cenário: os três primeiros em `js/geradores.js`, os seguintes em `js/lugares.js`, castelo e reino em `js/reino.js`, navios em `js/navios.js`. As cidades muradas de D&D ficam em `js/capitais.js`, e as lojas, preços e lendas, em `js/comercio.js`; a ficha que abre ao tocar numa porta é `js/ficha-lugar.js` (análise em `docs/IMERSAO-DND.md`). Os ambientes ficam em `js/climas.js`. As regiões novas nascem com eles e são coladas pela forma em `js/regioes.js`; `js/emendas.js` acha o que chega na borda e leva adiante.

## Pastas

| Pasta | Conteúdo |
|---|---|
| `js/` | motor de desenho, geradores, pincéis, interface e pesos da rede |
| `pecas/` | folhas de peças de cada cenário, carregadas quando o cenário abre |
| `oficina/` | receitas que fazem as peças no Blender 3.6; `modelos.sh` refaz as malhas da vista inclinada |
| `modelos/` | malhas das peças em pé, um arquivo por cenário |
| `neural/` | simulação de erosão, treino e exportação dos pesos |
| `testes/` | teste de ponta a ponta e gerador de imagens de prova |

## Testar

Precisa de Python com Playwright e do Chrome instalado.

```
python testes/tudo.py pc
python testes/tudo.py cel
python testes/mundo.py pinta
python testes/leve.py passeio
python testes/obreiro.py igual
python testes/seres.py
python testes/nevoa.py dentro
python testes/exporta.py
python testes/celular.py
python testes/navegadores.py firefox
python testes/castelos.py 7
python testes/portais.py
python testes/mundo.py lugar --cen cyberpunk
python testes/inclinado.py mundo
python testes/transicao.py dnd
python testes/regioes.py dados dnd moderno
python testes/regioes.py emendas dnd
python testes/regioes.py emendas --novos dnd
python testes/imagens.py pasta dnd:castelo:semente1 cthulhu:reino:semente2 --clima neve
```

## Privacidade

Os mapas ficam no navegador de quem usa. O único pedido externo é o das letras, no Google Fonts; sem internet, a página usa as letras do aparelho.
