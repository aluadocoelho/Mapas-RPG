# Ajudante de campo.sh.  CAMPO=<cenario> python campo.py folha   |   CAMPO=<cenario> blender -b --factory-startup -P campo.py -- campo <pasta> [ids]
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True; QUAL = os.environ.get("CAMPO", "dnd")
if __name__ == "__main__" and sys.argv[-1] == "folha":
    t0 = open(os.path.join(AQUI, "sombrios.py"), encoding="utf-8").read().replace('"sombrios.js"', '"campo.js"').replace('A.carrega("sombrios")', 'A.carrega("campo")').replace('A.folha("sombrios"', 'A.folha("campo"').replace('PECAS_PACOTE("sombrios"', 'PECAS_PACOTE("campo"').replace("dnd_sombrios", QUAL + "_campo") # o mesmo empacotador de folha baixa e larga
    exec(compile(t0, os.path.join(AQUI, "sombrios.py"), "exec"))
elif __name__ == "__main__":
    import fachadas
    velha = fachadas.liga; fachadas.liga = lambda c: velha(QUAL if c == "campo" else c)
    exec(compile(open(os.path.join(AQUI, "modelos.py"), encoding="utf-8").read(), os.path.join(AQUI, "modelos.py"), "exec"))
