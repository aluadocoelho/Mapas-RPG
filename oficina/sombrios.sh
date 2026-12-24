#!/bin/bash
# Uso: ./sombrios.sh <pasta de trabalho> [folha|modelos]   refaz a folha e os modelos dos domínios sombrios de D&D
# Saem pecas/dnd_sombrios.js e modelos/dnd_sombrios.js; nada das peças comuns é tocado.
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; S="$1"; export PECAS_TMP="$S/pecas"; mkdir -p "$PECAS_TMP"
if [ "$2" != modelos ]; then
  "$B" -b --factory-startup -t 3 -P receitas_sombrios.py -- a=32 2>&1 | grep -E "^OK|ERRO|Error|File" | grep -v "Not freed"
  python sombrios.py folha
fi
if [ "$2" != folha ]; then
  "$B" -b --factory-startup -t 3 -P sombrios.py -- sombrios "$S/modelos" 2>&1 | grep -E "^OK|ERRO|Error|line " | grep -v "Not freed"
  python empacota.py modelos dnd_sombrios "$S/modelos" ../modelos/dnd_sombrios.js
fi
