"""Simulação de erosão que serve de professora para a rede.

Cada exemplo é um ladrilho periódico de N x N amostras (12 por quadrado do mapa).
Entrada: altura lisa, como sai do pincel, e um ruído. Saída: a mesma altura depois
que a água escavou vales e deixou cristas (lei de potência de rio + deslizamento).
Uso: python simulacao.py <semente> <quantos> <saida.npz>
"""
import sys, numpy as np

N = 96
VIZ = [(0,1,1.),(1,0,1.),(0,-1,1.),(-1,0,1.),(1,1,1.4142),(1,-1,1.4142),(-1,1,1.4142),(-1,-1,1.4142)]

def ruido_per(R, b, n, freq):
    """Ruído de gradiente periódico, freq células por ladrilho."""
    a = R.random((b, freq, freq)) * 2*np.pi
    gx, gy = np.cos(a), np.sin(a)
    t = np.arange(n) / n * freq
    i = t.astype(int); f = t - i
    u = f*f*f*(f*(f*6-15)+10)
    i1 = (i+1) % freq
    def c(iy, ix, fy, fx): return gx[:, iy][:, :, ix]*fx[None,None,:] + gy[:, iy][:, :, ix]*fy[None,:,None]
    n00=c(i,i,f,f); n01=c(i,i1,f,f-1); n10=c(i1,i,f-1,f); n11=c(i1,i1,f-1,f-1)
    ux=u[None,None,:]; uy=u[None,:,None]
    return ((n00*(1-ux)+n01*ux)*(1-uy)+(n10*(1-ux)+n11*ux)*uy)*1.41

def fbm(R, b, n, freq, oct=4, g=.5):
    o = 0; a = 1; s = 0
    for k in range(oct):
        o = o + a*ruido_per(R, b, n, freq*2**k); s += a; a *= g
    return (o/s).astype(np.float32)

def entradas(R, b):
    """Morros como o pincel faz: somas de pinceladas, platôs, cordilheiras e fundo ondulado."""
    y, x = np.mgrid[:N,:N].astype(np.float32)
    H = np.zeros((b, N, N), np.float32)
    for k in range(b):
        for _ in range(R.integers(1, 4)):
            px, py, ang = R.random()*N, R.random()*N, R.random()*6.28
            raio = R.uniform(12, 40); alt = R.uniform(.6, 4.5) * min(1, raio/26)
            m = np.zeros((N, N), np.float32); passos = R.integers(1, 9)
            for _ in range(passos):
                dx = (x-px+N/2) % N - N/2; dy = (y-py+N/2) % N - N/2
                d = np.sqrt(dx*dx+dy*dy)/raio
                m = np.maximum(m, np.clip(1-d*d, 0, 1)**R.choice([1.5, 2, 3]))
                ang += R.normal()*.5; px += np.cos(ang)*raio*.5; py += np.sin(ang)*raio*.5
            H[k] += alt*m
    H += np.clip(fbm(R, b, N, 2, 3), 0, 1) * R.uniform(0, 3, (b,1,1)).astype(np.float32)
    return np.minimum(H, 6)

def rol(a, dy, dx): return np.roll(a, (dy, dx), (1, 2))

def erode(H, ru, passos=420, K=.052, m=.44, dif=.03, talude=.42):
    corpo = np.clip(H/.8, 0, 1)
    h = H + ru*.8*corpo*(.35+.65*np.clip(H/3, 0, 1))
    alvo = h.copy()
    A = np.ones_like(h)
    for t in range(passos):
        S = [np.maximum((h - rol(h, -dy, -dx))/d, 0) for dy, dx, d in VIZ]
        P = [s**3 for s in S]
        tot = sum(P) + 1e-9
        ent = 0
        for (dy, dx, d), p in zip(VIZ, P): ent = ent + rol(A*p/tot, dy, dx)
        A = 1 + ent*.985
        smax = np.maximum.reduce(S)
        cava = K*A**m*smax
        h = h - np.minimum(cava, smax*.45)
        lap = (rol(h,1,0)+rol(h,-1,0)+rol(h,0,1)+rol(h,0,-1))/4 - h
        h = h + dif*lap
        # encosta íngreme demais desliza
        if t % 3 == 0:
            for dy, dx, d in VIZ:
                q = np.maximum((h - rol(h, -dy, -dx)) - talude*d, 0)*.12
                h = h - q + rol(q, dy, dx)
        h = h + .02*(alvo - h)          # a montanha que a pessoa pintou continua lá
    return h.astype(np.float32), A.astype(np.float32)

def lote(sem, b):
    R = np.random.default_rng(sem)
    H = entradas(R, b)
    ru = fbm(R, b, N, 6, 4, .55)*1.6
    h, A = erode(H, ru)
    return H, ru.astype(np.float32), h, A

if __name__ == '__main__':
    sem, q, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    H, ru, h, A = lote(sem, q)
    np.savez(out, H=H, ru=ru, h=h, A=A)
