#!/bin/bash
# Uso: ./campo.sh <pasta de trabalho> <cenario> [folha|modelos] [amostras] [ids...]   refaz as peças do campo (T-070) de um cenário
# Saem pecas/<cenario>_campo.js e modelos/<cenario>_campo.js; nada das peças comuns é tocado.
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; S="$1"; export CAMPO="$2" PECAS_TMP="$S/pecas_$2"; Q="$3"; A="${4:-32}"; shift 4; mkdir -p "$PECAS_TMP"
if [ "$Q" != modelos ]; then
  "$B" -b --factory-startup -t 3 -P receitas_campo.py -- a=$A "$@" 2>&1 | grep -E "^OK|AJUSTE|ERRO|Error|File" | grep -v "Not freed"
  python campo.py folha
fi
if [ "$Q" != folha ]; then
  "$B" -b --factory-startup -t 3 -P campo.py -- campo "$S/modelos_$CAMPO" "$@" 2>&1 | grep -E "^OK|ERRO|Error|line " | grep -v "Not freed"
  python empacota.py modelos ${CAMPO}_campo "$S/modelos_$CAMPO" ../modelos/${CAMPO}_campo.js
fi
