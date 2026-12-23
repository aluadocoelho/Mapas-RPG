#!/bin/bash
# Uso: ./modelos.sh <pasta de trabalho>   refaz os modelos 3D dos quatro cenários (uns 40 minutos) e grava em modelos/
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; export B S="$1"
um() { "$B" -b --factory-startup -P modelos.py -- $1 "$S/$1" lote=$2 2>&1 | grep -E "^OK|ERRO|Error|line " | grep -v "Not freed"; }; export -f um
for c in dnd cthulhu cyberpunk moderno; do for l in 0/3 1/3 2/3; do echo "$c $l"; done; done | xargs -P 5 -L 1 bash -c 'um $0 $1'
# o que uma cidade grande repete às centenas sai com metade do orçamento
magro() { QUANTOS=$1 "$B" -b --factory-startup -P modelos.py -- dnd "$S/dnd" "${@:2}" 2>&1 | grep -E "^OK|ERRO|line "; }
magro .42 sobrado & (magro .45 muralha; magro .6 armazem) & wait
# para acrescentar só peças novas a um pacote pronto, sem mexer nas antigas: python empacota.py junta <cenario> <pasta> ../modelos/<cenario>.js
mkdir -p ../modelos; for c in dnd cthulhu cyberpunk moderno; do python empacota.py modelos $c "$S/$c" ../modelos/$c.js; done
