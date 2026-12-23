#!/bin/bash
# Uso: ./render.sh <cenario> [ids...]   (com processos=2 divide em lotes)
B="/c/Program Files/Blender Foundation/Blender 3.6/blender.exe"; cd "$(dirname "$0")"; c=$1; shift
f() { "$B" -b --factory-startup -P receitas_$c.py -- "$@" 2>&1 | grep -E "^OK|ERRO|Error|File|AJUSTE|sem placa" | grep -v "Not freed"; }
if [ -n "$processos" ]; then for i in $(seq 0 $((processos-1))); do f lote=$i/$processos "$@" & done; wait; else f "$@"; fi
