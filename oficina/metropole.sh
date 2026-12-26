#!/bin/bash
# Uso: ./metropole.sh <pasta de trabalho> <cthulhu|moderno|cyberpunk> [folha|modelos]   refaz os prédios das cidades grandes
# Saem pecas/<cenario>_cidade.js e modelos/<cenario>_cidade.js; nada das peças comuns é tocado.
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; S="$1"; c="$2"; export PECAS_TMP="$S/pecas"; mkdir -p "$PECAS_TMP"
if [ "$3" != modelos ]; then
  "$B" -b --factory-startup -t 3 -P metropole_faz.py -- folha $c a=${AMOSTRAS:-32} $IDS 2>&1 | grep -E "^OK|ERRO|Error|File|AJUSTE|line " | grep -v "Not freed"
  python metropole_faz.py junta $c
fi
if [ "$3" != folha ]; then
  "$B" -b --factory-startup -t 3 -P metropole_faz.py -- modelos $c "$S/modelos/$c" $IDS 2>&1 | grep -E "^OK|ERRO|Error|line " | grep -v "Not freed"
  python empacota.py modelos ${c}_cidade "$S/modelos/$c" ../modelos/${c}_cidade.js
fi
[ "$c" = cyberpunk ] && python ponte_cyber.py      # a ponte do Cyberpunk vem do Moderno e entra por último
