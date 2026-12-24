#!/bin/bash
# Uso: ./modelos.sh <pasta de trabalho> [blenders ao mesmo tempo, padrão 1]   refaz os modelos 3D dos quatro cenários e grava em modelos/
# Dá para parar e retomar: com RETOMA=1 a peça que já está na pasta não é refeita. GRUPO=construcoes faz só elas; GRUPO=-construcoes, todas menos elas.
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; export B S="$1"
um() { "$B" -b -t 3 --factory-startup -P modelos.py -- $1 "$S/$1" lote=$2 2>&1 | grep --line-buffered -E "^OK|ERRO|Error|line " | grep --line-buffered -v "Not freed"; }; export -f um
for c in dnd cthulhu cyberpunk moderno; do for l in 0/3 1/3 2/3; do echo "$c $l"; done; done | xargs -P ${2:-1} -L 1 bash -c 'um $0 $1'
# prova de furo, sobra e avesso:  blender -b --factory-startup -P prova_modelos.py -- <cenario> <pasta>/<cenario>
# para acrescentar só peças novas a um pacote pronto, sem mexer nas antigas: python empacota.py junta <cenario> <pasta> ../modelos/<cenario>.js
mkdir -p ../modelos; for c in dnd cthulhu cyberpunk moderno; do python empacota.py modelos $c "$S/$c" ../modelos/$c.js; done
