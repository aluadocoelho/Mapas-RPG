# Guia de estilo das peças

Vale para tudo o que entra em cena, em qualquer cenário. Se uma peça parece ter vindo de outro jogo, está errada.

## Regras fixas

| Item | Regra |
|---|---|
| Ângulo | Zênite exato: câmera ortográfica olhando reto para baixo. Nada de fachada visível nem perspectiva. |
| Escala | 1 quadrado = 1,5 m = **96 px**. Uma porta tem 1 quadrado. Uma pessoa ocupa 1 quadrado. |
| Exagero | Detalhes que leem de longe: telha, folha e tábua cerca de 1,5x maiores que o real. Preferir 20 telhas boas a 300 fiapos. |
| Altura | Em quadrados, comprimida para a sombra não engolir o mapa: mesa 0,5; barril 0,7; arbusto 0,6; árvore 1,6 a 2,6; casa 2 a 2,8; torre e prédio no máximo 4,5. |
| Luz | **Nenhuma luz gravada na cor.** O site ilumina. Convenção da luz: alto e esquerda. |
| Cavidade | A cor já vem multiplicada por oclusão ambiente suave (cantos e frestas mais escuros). |
| Borda | Recorte limpo, silhueta irregular e orgânica. Nada de contorno desenhado: o traço de tinta é feito no site. |
| Cor | Pintada, com variação dentro da peça: 3 a 5 tons por material, manchas largas, topo um pouco mais claro e frio na base. Nunca cor chapada, nunca foto. |
| Forma | Nada perfeitamente reto nem simétrico em D&D e Cthulhu: cumeeira que cede, telha torta, tábua faltando. No cyberpunk e no moderno a geometria é reta, e a vida vem de sujeira, remendo e tralha. |
| Orientação | A frente (porta, para-choque, encosto) aponta para baixo na imagem, com giro zero. |

## Personalidade

- **D&D**: acolhedor e gasto. Palha grossa, telha de barro com musgo, madeira escura, pedra quente. Copas em tufos redondos, verde musgo ao oliva.
- **Cthulhu**: Nova Inglaterra de 1920 que apodreceu. Ripas cinza, telhado de ardósia faltando pedaço, árvores que se torcem, pedra verde e molhada, bronze oxidado. Os objetos do culto têm curvas erradas, orgânicas.
- **Cyberpunk**: lajes cheias de máquina, dutos, lonas, remendos de chapa. Base escura azulada; a cor vem do que brilha (ciano, magenta, âmbar, verde ácido).
- **Moderno**: subúrbio e cidade comuns. Telha limpa, laje clara, carro colorido, piscina. Um pouco de desordem: mangueira no quintal, roupa no varal.

## Formato de entrega

Cada cenário é um arquivo `pecas/<cenario>.js` (`dnd`, `cthulhu`, `cyberpunk`, `moderno`):

```js
PECAS_PACOTE("dnd", {
  densidade: 96,
  larg: 2048, alt: 2048,            // tamanho da folha, no máximo 4096
  pecas: [{
    id: "carvalho_1",               // único no cenário
    familia: "carvalho",            // variantes dividem a família
    nome: "Carvalho",               // em português, singular
    grupo: "natureza",              // natureza | construcoes | rua | interior | sinistro
    x: 0, y: 0, w: 288, h: 280,     // retângulo na folha, em px
    altura: 2.2,                    // altura máxima, em quadrados
    luz: false,                     // true se tem parte que brilha
    chato: false                    // true para o que é pintado no chão (faixa, tapete, círculo)
  }],
  cor:    "data:image/webp;base64,...",
  relevo: "data:image/webp;base64,...",
  brilho: "data:image/webp;base64,..."
});
```

- **cor**: RGBA, cor x oclusão, sem multiplicar pelo alfa, com a cor da borda estendida uns 4 px para fora do recorte.
- **relevo**: RGB opaco. R = nx·0,5+0,5 (x para a direita), G = ny·0,5+0,5 (y para **baixo**, como na imagem), B = altura / `altura` da peça. Superfície virada para cima = (128,128,·). Também estendido para fora do recorte.
- **brilho**: RGB opaco, metade da resolução da folha. R = quanto brilha por conta própria (0 a 1), G = quanto reflete (madeira 0,1; metal 0,7; vidro 1), B = 0.
- O centro do retângulo é o ponto de giro. Margem de 3 px entre peças.
- Alvo por cenário: até 4 MB já em base64.

Fontes ficam em `oficina/`. Rodar de novo precisa dar o mesmo resultado (semente fixa).

## Peças por cenário

Número entre parênteses: variantes. Medida: quadrados (largura x altura na imagem). Os ids de família abaixo são usados pelos geradores; não renomear.

### D&D
- natureza: `carvalho`(4, 2,6 a 3,4) `pinheiro`(3, 1,8 a 2,4) `arvore_seca`(2, 2,4) `arbusto`(3, 0,9 a 1,3) `flores`(2, 0,9) `junco`(2, 0,9) `tronco`(1, 2,4x0,6) `toco`(1, 0,8) `pedra`(3, 1,2 a 2) `pedrinhas`(2, 1) `cogumelos`(1, 0,8)
- construcoes: `cabana`(2, palha, 4,5x4) `casa`(3, telha, 6x5; uma em L 7x6,5) `torre`(1, redonda, 4,2) `moinho`(1, 6x6 com pás) `capela`(1, 5x8) `tenda`(2, 2,6) `ponte`(1, madeira, 2,4x5, para atravessar rio no eixo vertical) `muralha_torre`(1, 2,4)
- rua: `poco`(1, 1,5) `carroca`(1, 1,6x3) `barril`(1, 0,8) `caixote`(1, 0,9) `feno`(1, 1,4) `fogueira`(1, 1,2, luz) `cerca`(1, 2x0,3) `barco`(1, 1,5x3,6) `estatua`(1, 1,5) `barraca`(2, feira com lona listrada, 2,6x2) `lampiao`(1, poste, 0,6, luz)
- interior: `porta`(1, 1x0,4) `porta_aberta`(1, 1x1) `janela`(1, 1x0,3) `mesa`(1, 2,2x1,2) `cadeira`(1, 0,7) `bau`(1, 1x0,7) `cama`(1, 1,2x2,1) `estante`(1, 2x0,6) `altar`(1, 2x1,1) `coluna`(1, 0,9) `tocha`(1, de parede, 0,5, luz) `braseiro`(1, 0,9, luz) `escada`(1, 1,6x2) `sarcofago`(1, 1,2x2,3) `ossos`(1, 0,9) `escombros`(2, 1,4) `tapete`(1, 2x3, chato) `armadilha`(1, espinhos, 1,8, chato)

### Cthulhu
- natureza: `arvore_torta`(4, 2,4 a 3,2, copa rala e doente) `arvore_seca`(3, 2,4) `pinheiro`(2, 2,2) `arbusto`(2, 1) `junco`(2, 1) `pedra`(3, 1,2 a 2) `pedrinhas`(1, 1) `tronco`(1, 2,4x0,6) `ossada`(1, baleia, 2,4x5)
- construcoes: `casarao`(3, telhado gambrel de ardósia, 6,5x5,5) `casebre`(2, 4,5x3,6) `igreja`(1, 5,5x9, torre com agulha) `farol`(1, 3,6, luz no topo) `cripta`(1, 2,6x3,2) `galpao`(1, de pesca, 5x4) `pier`(1, trecho 2x3, para emendar) `ponte`(1, 2,4x5)
- rua: `lapide`(3, 0,7) `poste`(1, gás, 0,6, luz) `carro`(2, anos 1920, 1,6x3) `barco`(1, pesca, 1,8x4) `barril`(1) `caixote`(1) `cerca`(1, ferro, 2x0,25) `redes`(1, rede de pesca, 1,6) `poco`(1, 1,5) `lampiao`(1, 0,5, luz)
- sinistro: `monolito`(3, 1,2 a 1,8) `idolo`(1, 1,8) `tentaculo`(3, 1,6 a 2,6) `circulo`(1, ritual, 3,4, chato, luz verde fraca) `olho`(1, abertura no chão, 2, luz) `altar`(1, 2,2x1,3) `ovos`(1, 1,2, luz fraca)
- interior: `porta`(1x0,4) `porta_aberta`(1x1) `janela`(1x0,3) `estante`(2x0,6) `escrivaninha`(1,8x1) `cama`(1,3x2,1) `mesa`(2,4x1,3) `cadeira`(0,7) `poltrona`(1) `piano`(1,8x1,9) `tapete`(2,2x3,2 chato) `lareira`(1,8x0,7 luz) `relogio`(0,7x0,5) `velas`(0,6 luz) `bau`(1x0,7) `caixao`(1x2,2) `escada`(1,6x2) `planta`(0,8)

### Cyberpunk
- construcoes: `predio`(6, lajes com máquinas, heliponto, jardim suspenso, letreiro na borda; 7x7, 8x6, 6x8, 9x7, 6x6, 5x5; alturas de 2,8 a 4,5, luz) `barraco`(3, chapa e lona, 3,2x3) `conteiner`(3 cores, 1,7x4) `antena`(1, 2,2, luz) `tanque`(1, químico, 2,4)
- natureza: `palmeira`(2, 2, sintética, com luz) `arvore_seca`(2, 2,2) `arbusto`(2, em canteiro, 1,2) `sucata`(4, 1,4 a 2,4) `pneus`(1, 1,1) `pedra`(2, bloco de concreto quebrado, 1,4)
- rua: `carro`(4, 1,7x3,2, faróis) `van`(1, 1,9x3,8) `moto`(1, 0,7x1,6) `poste`(2, neon, 0,8, luz) `letreiro`(3, haste com placa que brilha, 1,6x0,5, luz) `barraca`(2, comida, toldo e luz, 2,4x1,8) `maquina`(1, venda, 0,9x0,7, luz) `lixeira`(1, caçamba, 1,8x1) `barreira`(1, 1,8x0,4) `drone`(1, 1, luz) `faixa`(1, tracejada, 0,2x1,2, chato) `pedestre`(1, faixa de pedestre, 3x1,6, chato) `bueiro`(1, vapor, 0,8, chato)
- interior: `porta`(1x0,4 deslizante, luz) `porta_aberta`(1x0,4) `janela`(1x0,3 luz) `servidor`(1x0,8 luz) `mesa_holo`(1,8, luz) `mesa`(2x1) `cadeira`(0,8) `cama`(1,2x2,2 cápsula, luz) `sofa`(2,2x0,9) `balcao`(3x0,9 luz) `tubo`(1,1 tanque com corpo, luz) `bancada`(2,2x0,9 luz) `robo`(1) `caixote`(0,9) `planta`(0,8) `tapete`(2x3 chato)

### Moderno
- natureza: `arvore`(4, 2,4 a 3,2) `pinheiro`(1, 2,2) `palmeira`(1, 2,2) `arbusto`(2, 1) `cerca_viva`(1, 2x0,7) `flores`(2, 1) `pedra`(2, 1,2) `pedrinhas`(1, 1)
- construcoes: `casa`(4, telhado de duas e quatro águas, 7x6; uma em L 8x7; uma com painel solar) `predio`(3, laje com caixa d'água e ar, 7x7, 8x6, 9x8) `garagem`(1, 3,6x4) `loja`(2, laje e toldo na frente, 6x5) `posto`(1, cobertura do posto de gasolina, 6x4,5) `celeiro`(1, 6x8) `silo`(1, 2,4) `piscina`(2, 3x4,5) `ponte`(1, concreto, 3,4x5)
- rua: `carro`(5 cores e formas, 1,6x3) `caminhonete`(1, 1,7x3,4) `onibus`(1, 1,9x6) `caminhao`(1, 1,9x5) `poste`(1, 0,8, luz) `banco`(1, 1,5x0,5) `lixeira`(1, 0,6) `hidrante`(1, 0,5) `semaforo`(1, 0,8 luz) `cerca`(1, madeira, 2x0,2) `faixa`(1, tracejada, 0,2x1,2 chato) `pedestre`(1, 3x1,6 chato) `trampolim`(1, cama elástica, 2) `mesa_jardim`(1, com guarda-sol, 1,8) `trator`(1, 1,8x3) `feno`(1, rolo, 1,2)
- interior: `porta`(1x0,4) `porta_aberta`(1x1) `janela`(1x0,3) `cama`(1,7x2,1) `sofa`(2,2x1) `poltrona`(1) `mesa`(2x1,2) `cadeira`(0,7) `fogao`(0,8) `pia`(1,8x0,8) `geladeira`(0,9) `vaso`(0,6x0,8) `banheira`(1x2) `lavatorio`(0,8x0,6) `escrivaninha`(1,6x0,8 com computador, luz) `estante`(2x0,5) `tv`(1,6x0,4 luz) `planta`(0,8) `tapete`(2,2x3 chato) `escada`(1,2x2,6)
