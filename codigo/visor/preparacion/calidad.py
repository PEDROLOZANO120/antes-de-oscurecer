# Control de calidad de cada pasada: una imagen mala sube Y baja en todas partes a la vez. calidad.py parte partes
import sqlite3, zlib, pickle, numpy as np, os, sys, time
p, n = int(sys.argv[1]), int(sys.argv[2])
Z = pickle.load(open('datos/zona.pkl', 'rb'))
R = pickle.load(open('datos/ref.pkl', 'rb'))
B = sorted(Z)[p::n]
DB = {k: sqlite3.connect(f'file:datos/{f}.db?mode=ro', uri=True) for k, f in (('nino', 's1_nino'), ('h1', 's1_h1'), ('h2', 's1_h2')) if os.path.exists(f'datos/{f}.db')}
S = {}
t0 = time.time()
for b in B:
    for k, D in DB.items():
        for o, d, ok, q in D.execute('select o,d,ok,q from r where b=? and ok>.05', (b,)):
            if o not in R[b]:
                continue
            a = np.frombuffer(zlib.decompress(q), 'int8').astype('int16')
            me = R[b][o]['med'].astype('int16')
            s = (a != -128) & (me != -128)
            f = a[s] - me[s]
            v = S.setdefault((d, o, b[:3]), [0, 0, 0, 0])
            v[0] += len(f)
            v[1] += int((f <= -12).sum())
            v[2] += int((f >= 12).sum())
            v[3] += float(f.sum()) / 4
pickle.dump(S, open(f'datos/cal_{p}.pkl', 'wb'))
print(p, len(S), '%.0f s' % (time.time() - t0))
