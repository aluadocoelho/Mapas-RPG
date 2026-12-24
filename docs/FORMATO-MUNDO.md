# O arquivo .mundo

Um mapa ou um mundo inteiro num arquivo só, compacto e conferido. Quem lê e escreve é `js/pacote.js`. O formato antigo, `.mapa` (JSON), continua abrindo e ainda pode ser salvo na aba Guardar.

## O que vai dentro

O mesmo que o `.mapa` leva: terreno, paredes, peças, nomes, fichas, névoa, portais, andares; no mundo, também os planos, os lugares por dentro e só as quadras que a pessoa mexeu (o resto nasce de novo da semente). Além disso, uma capa pequena, uma ficha para mostrar antes de abrir e as preferências do mapa: grade, quanto vale o quadrado e os lugares favoritos.

Não vai: quem fez, data, aparelho, identificador do mundo no navegador, nem as preferências da pessoa (letra, contraste, qualidade).

## Bytes

Números em little-endian. Tudo em sequência, sem espaço entre as partes.

| Onde | Tamanho | O que é |
|---|---|---|
| 0 | 8 | Assinatura `89 4D 55 4E 44 4F 0D 0A` (0x89, "MUNDO", CR LF). O CR LF acusa quem trocou as quebras de linha no caminho |
| 8 | 1 | Versão que escreveu (hoje 1) |
| 9 | 1 | Versão mínima para ler (hoje 1) |
| 10 | 2 | Quantas seções, de 1 a 64 |
| 12 | 20 por seção | Índice |
| depois | 4 | CRC-32 de tudo o que veio antes |
| depois | | Os dados das seções, na ordem do índice |

Cada linha do índice:

| Onde | Tamanho | O que é |
|---|---|---|
| 0 | 4 | Nome, em ASCII |
| 4 | 1 | 0 como está, 1 comprimido com deflate puro |
| 5 | 3 | Livres, zero |
| 8 | 4 | Tamanho no arquivo |
| 12 | 4 | Tamanho aberto |
| 16 | 4 | CRC-32 dos bytes no arquivo |

## Seções

| Nome | Conteúdo |
|---|---|
| `FICH` | JSON curto: `nome`, `cenario`, `tipo`, `fichas` (quantas), e `larg`, `alt`, `andares` ou `planos`, `quadras`. Lê-se sem abrir o resto |
| `capa` | Imagem de 252 por 177, WebP ou JPEG |
| `pref` | JSON: `grade`, `gradeForca`, `quadrado`, `un`, `favoritos` |
| `MAPA` | JSON `{ tam, mapa }`. `mapa` é o mesmo objeto do `.mapa`, sem as camadas pesadas |
| `DADO` | As camadas pesadas, abertas e emendadas. `tam` diz o tamanho de cada uma |

No `.mapa` cada camada é gzip em base64 dentro do JSON. Aqui ela sai do texto, é aberta, e todas são comprimidas juntas uma vez. No lugar dela fica `"\0"` mais o número da camada. Um texto da pessoa que comece com `\0` ganha `\0s` na frente.

## Regras de leitura

- Versão mínima maior que a do leitor: avisa que foi feito numa versão mais nova e não abre.
- Seção desconhecida com nome começando em minúscula é enfeite e passa. Em maiúscula faz falta: mesmo aviso de versão mais nova.
- Soma que não bate em `FICH`, `MAPA` ou `DADO`: avisa que está estragado. Em `capa` ou `pref`: abre sem ela.
- Nada passa de 1 GB aberto, e nenhuma seção pode abrir maior do que o índice disse.
- O mapa que está na tela só sai depois que o arquivo inteiro foi lido e conferido.

## Como mudar o formato

Coisa nova que pode ser ignorada: seção nova em minúscula, sem mexer na versão. Coisa nova que faz falta: seção em maiúscula, ou versão mínima maior. Nunca mudar o sentido de um campo que já existe. A prova é `testes/pacote.py`.
