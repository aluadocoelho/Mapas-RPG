#!/bin/bash
# Uso: ./floresta.sh <pasta de trabalho> [folha|modelos] [ids...]   refaz a folha e os modelos da cidade nas copas
# Saem pecas/dnd_floresta.js e modelos/dnd_floresta.js; nada das peças comuns é tocado. Com ids, só eles são desenhados de novo.
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; S="$1"; O="$2"; shift; shift; export PECAS_TMP="$S"; mkdir -p "$S/cidade_floresta"
if [ "$O" != modelos ]; then
  "$B" -b --factory-startup -t 3 -P receitas_cidade_floresta.py -- a=32 "$@" 2>&1 | grep -E "^OK|ERRO|Error|File" | grep -v "Not freed"
  "$B" -b --factory-startup -t 3 -P floresta.py -- centros 2>&1 | grep -E "^OK|ERRO|Error|line "; python floresta.py folha
fi
if [ "$O" != folha ]; then
  "$B" -b --factory-startup -t 3 -P floresta.py -- cidade_floresta "$S/malhas" "$@" 2>&1 | grep -E "^OK|ERRO|Error|line " | grep -v "Not freed"
  python floresta.py modelos "$S/malhas"
fi
