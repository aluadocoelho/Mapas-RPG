"""Treina a rede de erosão com numpy puro (convoluções 3x3 dilatadas, periódicas).

Entra: altura lisa e ruído. Sai: quanto somar ou tirar em cada ponto.
Uso: python treino.py <pasta dos exemplos> <pesos.npz> [segundos]
"""
import sys, glob, time, numpy as np
C = 16; DIL = [1, 1, 2, 4, 8, 4, 2, 1]
F = np.float32

def feats(H, ru):
    gx = (np.roll(H,-1,2)-np.roll(H,1,2))/2; gy = (np.roll(H,-1,1)-np.roll(H,1,1))/2
    return np.stack([H/3, ru, gx*6, gy*6], -1).astype(F)

def vizinhos(x, d):
    return np.concatenate([np.roll(x, (-dy*d, -dx*d), (1, 2)) for dy in (-1,0,1) for dx in (-1,0,1)], -1)

def frente(P, x, guarda=False):
    mem = []; h = x
    for k, d in enumerate(DIL):
        W, b = P[2*k], P[2*k+1]
        X = vizinhos(h, d); s = X @ W + b
        if k: s = s + h                       # resíduo
        y = np.where(s > 0, s, s*.1)
        if guarda: mem.append((X, s > 0))
        h = y
    o = h @ P[-2] + P[-1]
    return (o[..., 0], mem, h) if guarda else o[..., 0]

def tras(P, x, mem, h, go):
    G = [None]*len(P); go = go[..., None]
    G[-2] = h.reshape(-1, C).T @ go.reshape(-1, 1); G[-1] = go.sum((0,1,2))
    g = go @ P[-2].T
    for k in range(len(DIL)-1, -1, -1):
        X, pos = mem[k]; d = DIL[k]
        gs = np.where(pos, g, g*.1)
        G[2*k] = X.reshape(-1, X.shape[-1]).T @ gs.reshape(-1, C); G[2*k+1] = gs.sum((0,1,2))
        if k:
            gX = gs @ P[2*k].T; g = gs.copy(); i = 0
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    g += np.roll(gX[..., i*C:(i+1)*C], (dy*d, dx*d), (1, 2)); i += 1
    return G

def perda(pred, alvo):
    e = pred - alvo; n = e.size
    def hub(v, t=.03): a = np.abs(v); return np.where(a < t, a*a/(2*t), a-t/2), np.clip(v/t, -1, 1)
    L, g = hub(e); L = L.mean(); g = g/n
    for ax in (1, 2):
        for p in (1, 2):
            de = np.roll(e, -p, ax) - e; l, q = hub(de, .02); w = 3./p
            L += w*l.mean(); q = q*w/n; g = g + np.roll(q, p, ax) - q
    return L, g

def main():
    pasta, out = sys.argv[1], sys.argv[2]; limite = float(sys.argv[3]) if len(sys.argv) > 3 else 1500
    Z = [np.load(f) for f in sorted(glob.glob(pasta + '/ex*.npz'))]
    H, ru, h = (np.concatenate([z[k] for z in Z]) for k in ('H', 'ru', 'h'))
    X = feats(H, ru); Y = (h - H).astype(F); nt = 48
    R = np.random.default_rng(7); P = []
    for k in range(len(DIL)):
        ci = (4 if k == 0 else C)*9
        P += [(R.normal(size=(ci, C))*np.sqrt(2/ci)*(1 if k == 0 else .35)).astype(F), np.zeros(C, F)]
    P += [(R.normal(size=(C, 1))*.1).astype(F), np.zeros(1, F)]
    print('exemplos', len(X), 'pesos', sum(p.size for p in P), flush=True)
    M = [np.zeros_like(p) for p in P]; V = [np.zeros_like(p) for p in P]
    t0 = time.time(); it = 0; med = None; B = 4
    while time.time() - t0 < limite:
        it += 1; fr = (time.time()-t0)/limite
        lr = 3e-3*min(1, it/200)*(.5*(1+np.cos(np.pi*fr))+.01)
        i = R.integers(nt, len(X), B); x, y = X[i], Y[i]
        o, mem, hh = frente(P, x, True); L, g = perda(o, y); G = tras(P, x, mem, hh, g.astype(F))
        gn = np.sqrt(sum(float((q*q).sum()) for q in G)); cl = min(1, 1/(gn+1e-9))
        for p, q, m, v in zip(P, G, M, V):
            q = q*cl; m *= .9; m += .1*q; v *= .999; v += .001*q*q
            p -= (lr*(m/(1-.9**it))/(np.sqrt(v/(1-.999**it))+1e-8)).astype(F)
        med = L if med is None else med*.99+L*.01
        if it % 250 == 0:
            Lv = perda(frente(P, X[:nt]), Y[:nt])[0]; Lz = perda(Y[:nt]*0, Y[:nt])[0]
            print(it, int(time.time()-t0), 'treino %.4f prova %.4f (sem rede %.4f)' % (med, Lv, Lz), flush=True)
            np.savez(out, *P)
    np.savez(out, *P)
    np.savez(out.replace('.npz', '-prova.npz'), H=H[:8], h=h[:8], p=H[:8]+frente(P, X[:8]))
if __name__ == "__main__": main()
