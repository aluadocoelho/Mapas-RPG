# Ajudante de metropole.sh.
#   blender -b --factory-startup -P metropole_faz.py -- folha <cenario> [ids...]            renderiza as peças vistas de cima
#   blender -b --factory-startup -P metropole_faz.py -- modelos <cenario> <pasta> [ids...]  faz os modelos 3D
#   python metropole_faz.py junta <cenario>                                                 cola a folha em pecas/<cenario>_cidade.js
import os, sys, types
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.dont_write_bytecode = True
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; modo, cen = a[0], a[1]; nome = cen + "_cidade"
    if modo == "folha":
        import metropole, base; metropole.registra(cen); sys.argv = sys.argv[:sys.argv.index("--") + 1] + a[2:]; base.roda(nome)
    elif modo == "modelos":
        import fachadas
        velha = fachadas.liga; fachadas.liga = lambda c: velha(cen); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [nome] + a[2:]
        class Acha:                                   # modelos.py pede "receitas_<cenario>_cidade": a receita só pode nascer depois das fachadas
            def find_spec(s, n, *k):
                if n == "receitas_" + nome:
                    import importlib.util
                    return importlib.util.spec_from_loader(n, s)
            def create_module(s, sp): return types.ModuleType(sp.name)
            def exec_module(s, m): import metropole; metropole.registra(cen)
        sys.meta_path.insert(0, Acha()); exec(compile(open(os.path.join(AQUI, "modelos.py"), encoding="utf-8").read(), os.path.join(AQUI, "modelos.py"), "exec"))
    elif modo in ("junta", "ver"):
        import acabamento as A
        # folha baixa e larga: ela é colada por baixo da folha comum
        class Um:
            def __init__(s, *a): pass
            def __enter__(s): return s
            def __exit__(s, *a): pass
            def map(s, f, l): return map(f, l)
        t = open(os.path.join(A.PROJ, "pecas", cen + ".js"), encoding="utf-8").read(200); L = int(t.split('"larg":')[1].split(",")[0]); velho, n = A.empacota, [0]
        A.ProcessPoolExecutor = Um; ps = A.carrega(nome)
        if modo == "ver": A.prova(cen, ps, os.path.join(A.RAIZ, nome, "ver.png"), larg=2300)
        else:
            def largo(tam, W, o):
                if W != L or n[0] > 40: return None, 1 << 30
                n[0] += 1; return velho(tam, W, o)
            A.empacota = largo; A.folha(nome, ps)
