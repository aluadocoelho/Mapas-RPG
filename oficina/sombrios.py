# Ajudante de sombrios.sh.  python sombrios.py folha   |   blender -b --factory-startup -P sombrios.py -- sombrios <pasta> [ids]
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
if __name__ == "__main__" and sys.argv[-1] == "folha":
    import acabamento as A
    # folha baixa e larga: ela é colada por baixo da folha comum, que tem 4096 de largura
    class Um:
        def __init__(s, *a): pass
        def __enter__(s): return s
        def __exit__(s, *a): pass
        def map(s, f, l): return map(f, l)
    velho, ps, n = A.empacota, A.carrega("sombrios"), [0]
    def largo(tam, W, o):
        if W < 4096 or n[0] > 40: return None, 1 << 30
        n[0] += 1; return velho(tam, W, o)
    N = os.path.join(A.PROJ, "pecas", "dnd_sombrios.js"); A.PROJ = A.RAIZ; os.makedirs(os.path.join(A.RAIZ, "pecas"), exist_ok=True); A.empacota, A.ProcessPoolExecutor = largo, Um; A.folha("sombrios", ps); V = os.path.join(A.RAIZ, "pecas", "sombrios.js")
    t = open(V, encoding="utf-8").read().replace('PECAS_PACOTE("sombrios"', 'PECAS_PACOTE("dnd_sombrios"', 1); open(N, "w", encoding="utf-8", newline="\n").write(t)
elif __name__ == "__main__":
    import fachadas
    velha = fachadas.liga; fachadas.liga = lambda c: velha("dnd" if c == "sombrios" else c)      # mesmas paredes do D&D
    exec(compile(open(os.path.join(AQUI, "modelos.py"), encoding="utf-8").read(), os.path.join(AQUI, "modelos.py"), "exec"))
