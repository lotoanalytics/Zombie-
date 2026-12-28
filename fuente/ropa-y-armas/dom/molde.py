"""Moldes de la ropa y paso de una pintura al personaje.
   Cada prenda se ve desde uno o varios lados, siempre al mismo tamaño y en el mismo sitio de la lámina.
   molde(prenda): la lámina en blanco.  viste(prenda, imagen, sexo): la textura que usa el juego."""
import json, os, numpy as np, cv2
from scipy.interpolate import RBFInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__))
MALLA = json.load(open(os.path.join(AQUI, 'malla.json')))
W, H = 3072, 2048                      # la lámina; las IA suelen devolverla a la mitad (1536 x 1024) y da igual
CROMA = np.array([0, 177, 64], 'f4')   # fondo verde
X, Y, Z = np.eye(3)
# prenda: piezas y vistas [nombre, hacia dónde mira la cámara, derecha de la imagen, centro en la lámina, centro 3D, píxeles por metro]
PRENDAS = {
    'camiseta': dict(piezas=['camisa', 'mangas'], vistas=[('frente', Z, X, (768, 1024), (0, .445, 0), 2200), ('espalda', -Z, -X, (2304, 1024), (0, .445, 0), 2200)]),
    'pantalon': dict(piezas=['cintura', 'pants'], vistas=[('frente', Z, X, (768, 1024), (0, -.26, 0), 1930), ('espalda', -Z, -X, (2304, 1024), (0, -.26, 0), 1930)]),
    'zapatos': dict(piezas=['zapatos'], vistas=[('lado', X, -Z, (800, 1024), (0, -.714, .09), 4900), ('arriba', Y, -Z, (2280, 1024), (.2, 0, .09), 4900)]),
    'sombrero': dict(piezas=['fedora'], vistas=[('frente', Z, X, (740, 460), (0, .944, 0), 5200), ('lado', X, -Z, (2200, 460), (0, .944, .06), 5200), ('arriba', Y, -Z, (1536, 1400), (0, 0, .06), 5200)]),
}
# El molde de la mujer: las mismas láminas, centradas en su cuerpo. Los zapatos y el sombrero son iguales para los dos.
CENTRO = {('m', 'camiseta'): ((0, .327, 0), 2400), ('m', 'pantalon'): ((0, -.313, 0), 2080)}
MOLDE = 'h'
def usa(sexo): global MOLDE; MOLDE = sexo
def vistas(prenda):
    c = CENTRO.get((MOLDE, prenda)); return [(*v[:4], *c) if c else v for v in PRENDAS[prenda]['vistas']]
def une(sexo, prenda):
    P, N, U, T, B = [], [], [], [], []; k = 0
    for q, n in enumerate(PRENDAS[prenda]['piezas']):
        m = MALLA[sexo][n]; p = np.array(m['p'], 'f8').reshape(-1, 3); P.append(p); N.append(np.array(m['n'], 'f8').reshape(-1, 3)); U.append(np.array(m['u'], 'f8').reshape(-1, 2)); T.append(np.array(m['i']).reshape(-1, 3) + k); B.append(np.full(len(p), q)); k += len(p)
    P, N, U, T, B = map(np.concatenate, (P, N, U, T, B)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    if prenda == 'zapatos': T = T[P[T][:, :, 0].mean(1) > 0]   # los dos zapatos comparten el dibujo
    U = np.stack([U[:, 0], 1 - U[:, 1]], 1); return P, N, U, T, B
def camara(v, P):
    _, d, r, c, o, s = v; up = np.cross(d, r); q = P - np.array(o); return np.stack([c[0] + q @ r * s, c[1] - q @ up * s], 1), q @ d
def pinta(xy, T, w, h, A, z=None):
    """Rellena triángulos: devuelve los datos A de cada vértice repartidos por píxel, el fondo y qué píxeles tocó."""
    out = np.zeros((h, w, A.shape[1]), 'f4'); zb = np.full((h, w), -1e9, 'f4'); ok = np.zeros((h, w), bool)
    for t in T:
        a, b, c = xy[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1; x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w - 1), min(y1, h - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x1 < x0 or y1 < y0 or abs(d) < 1e-9: continue
        yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]; u = ((xx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (yy - a[1])) / d; v = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / d; e = 1e-3; m = (u >= -e) & (v >= -e) & (u + v <= 1 + e)
        if not m.any(): continue
        zz = 0 if z is None else (1 - u - v) * z[t[0]] + u * z[t[1]] + v * z[t[2]]; m &= zz > zb[y0:y1 + 1, x0:x1 + 1]; q = (1 - u - v)[m][:, None] * A[t[0]] + u[m][:, None] * A[t[1]] + v[m][:, None] * A[t[2]]
        out[y0:y1 + 1, x0:x1 + 1][m] = q; zb[y0:y1 + 1, x0:x1 + 1][m] = zz if z is None else zz[m]; ok[y0:y1 + 1, x0:x1 + 1] |= m
    return out, zb, ok
_v = {}
def vista(prenda, i):
    """Por píxel de la lámina: punto 3D, normal, profundidad y silueta de esa vista (del molde del hombre, que es el que se usa siempre)."""
    k = (MOLDE, prenda, i)
    if k not in _v:
        P, N, U, T, B = une(MOLDE, prenda); v = vistas(prenda)[i]; xy, z = camara(v, P); A, zb, ok = pinta(xy, T, W, H, np.concatenate([P, N], 1), z); _v[k] = A[..., :3], A[..., 3:], zb, ok
    return _v[k]
def molde(prenda, tela=(236, 234, 230)):
    im = np.ones((H, W, 3), 'f4') * CROMA
    for i, v in enumerate(vistas(prenda)):
        P, N, z, ok = vista(prenda, i); d, r = v[1], v[2]; up = np.cross(d, r); n = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9); f = n @ d; dentro = f < -.05; n = np.where(dentro[..., None], -n, n)
        s = .62 + .3 * np.clip(n @ d, 0, 1) + .12 * np.clip(n @ (up * .8 - r * .6), -1, 1); s = np.where(dentro, s * .55, s); im[ok] = (np.array(tela, 'f4') * np.clip(s, 0, 1.03)[..., None])[ok]
        c = cv2.morphologyEx(ok.astype('u1'), cv2.MORPH_GRADIENT, np.ones((3, 3), 'u1')) > 0; im[c & ok] *= .72
    return np.clip(im, 0, 255).astype('u1')
def bordes(P, T):
    k = np.unique(np.round(P * 8e3).astype(int), axis=0, return_inverse=True)[1].reshape(-1); uso = {}
    for t in k[T]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): e = (min(a, b), max(a, b)); uso[e] = uso.get(e, 0) + 1
    vec = {}; [(vec.setdefault(a, []).append(b), vec.setdefault(b, []).append(a)) for (a, b), n in uso.items() if n == 1]; pos = np.zeros((k.max() + 1, 3)); pos[k] = P; visto, l = set(), []
    for a in vec:
        if a in visto: continue
        q, c = [a], []
        while q:
            x = q.pop()
            if x in visto: continue
            visto.add(x); c.append(x); q += vec[x]
        if len(c) > 8: l.append(pos[c])
    return l
def _anillo(q, o, ex, ey, n):
    a = np.arctan2((q - o) @ ey, (q - o) @ ex); r = []
    for t in np.arange(n) / n * 2 * np.pi - np.pi: d = np.abs((a - t + np.pi) % (2 * np.pi) - np.pi); j = np.argsort(d)[:3]; w = 1 / (d[j] + .02); r.append((q[j] * w[:, None]).sum(0) / w.sum())
    F = np.fft.fft(np.array(r), axis=0); F[5:-4] = 0; return np.fft.ifft(F, axis=0).real   # sin los brincos de punto a punto
def marcas(sexo, prenda):
    """Puntos que significan lo mismo en los dos cuerpos: orillas y anillos a la misma altura."""
    P, N, U, T, B = une(sexo, prenda); L = bordes(P, T); r = []
    if prenda == 'camiseta':
        S, C = np.array(MALLA[sexo]['hombro']), np.array(MALLA[sexo]['codo']); d = (C - S) / np.linalg.norm(C - S)
        cu = max((l for l in L if abs(l[:, 0].mean()) < .03), key=lambda l: l[:, 1].mean()); ba = min((l for l in L if abs(l[:, 0].mean()) < .03), key=lambda l: l[:, 1].mean())
        r += [_anillo(cu, cu.mean(0), Z, X, 28), _anillo(ba, ba.mean(0), Z, X, 28)]; y0 = ba[:, 1].mean(); y1 = S[1] - .1; tor = P[(B == 0)]
        for f in (.2, .4, .6, .8, .97):
            y = y0 + (y1 - y0) * f; q = tor[np.abs(tor[:, 1] - y) < .016]; q = q.copy(); q[:, 1] = y; r.append(_anillo(q, np.array([0, y, .03]), Z, X, 20))
        for s in (1, -1):
            m = np.array([s, 1, 1]); D = d * m; O = S * m; h = next(l for l in L if l[:, 0].mean() * s > .1); e1 = Z - D * D[2]; e1 /= np.linalg.norm(e1); e2 = np.cross(D, e1) * s; r.append(_anillo(h, h.mean(0), e1, e2, 16)); th = ((h - O) @ D).mean(); br = P[P[:, 0] * s > S[0] * .8]; t = (br - O) @ D
            for f in (.25, .6): q = br[np.abs(t - th * f) < .014]; q = q - np.outer((q - O) @ D - th * f, D); r.append(_anillo(q, O + D * th * f, e1, e2, 12))
    elif prenda == 'pantalon':
        ci = max(L, key=lambda l: l[:, 1].mean()); r.append(_anillo(ci, ci.mean(0), Z, X, 28)); cen = P[np.abs(P[:, 0]) < .012]; en = cen[np.argmin(cen[:, 1])]; r.append(en[None]); y1 = ci[:, 1].mean()
        for f in (.3, .65): y = y1 + (en[1] + .02 - y1) * f; q = P[np.abs(P[:, 1] - y) < .016].copy(); q[:, 1] = y; r.append(_anillo(q, np.array([0, y, .03]), Z, X, 24))
        for s in (1, -1):
            b = min((l for l in L if l[:, 0].mean() * s > .05), key=lambda l: l[:, 1].mean()); r.append(_anillo(b, b.mean(0), Z, X * s, 16)); yb = b[:, 1].mean()
            for f in (.12, .35, .6, .82): y = en[1] - .03 + (yb - en[1] + .03) * f; q = P[(np.abs(P[:, 1] - y) < .016) & (P[:, 0] * s > .0)].copy(); q[:, 1] = y; r.append(_anillo(q, q.mean(0), Z, X * s, 14))
    return np.concatenate(r)
def a_molde(sexo, prenda, Q):
    if sexo == MOLDE: return Q
    if prenda in ('zapatos', 'sombrero'):   # zapatos y sombrero son la misma pieza: solo cambian de sitio
        a, b = une(sexo, prenda)[0], une(MOLDE, prenda)[0]; return (Q - a.min(0)) / np.ptp(a, 0) * np.ptp(b, 0) + b.min(0)
    a, b = marcas(sexo, prenda), marcas(MOLDE, prenda); R = RBFInterpolator(a, b, kernel='thin_plate_spline', smoothing=1e-3)(Q)
    if prenda == 'camiseta':   # cerca del borde de la manga se mide desde el borde: así un ribete sale del mismo ancho aunque la manga sea más larga
        for s in (1, -1):
            fm, fh = _manga(sexo, s), _manga(MOLDE, s); O, D, e1, e2, bo = fm; q = Q - O; t = q @ D; g = np.arctan2(q @ e2, q @ e1); dt = bo(g) - t; k = np.clip((.1 - dt) / .05, 0, 1); k = k * k * (3 - 2 * k) * (Q[:, 0] * s > .12) * (np.linalg.norm(q - np.outer(t, D), axis=1) < .11) * (t > .02)
            O, D, e1, e2, bo = fh; X2 = O + np.outer(bo(g) - dt, D) + .058 * (np.outer(np.cos(g), e1) + np.outer(np.sin(g), e2)); R = R * (1 - k[:, None]) + X2 * k[:, None]
    return R
def _manga(sexo, s):
    P, N, U, T, B = une(sexo, 'camiseta'); m = np.array([s, 1, 1]); S, C = np.array(MALLA[sexo]['hombro']), np.array(MALLA[sexo]['codo']); D = (C - S) / np.linalg.norm(C - S) * m; O = S * m; e1 = Z - D * D[2]; e1 /= np.linalg.norm(e1); e2 = np.cross(D, e1) * s
    h = next(l for l in bordes(P, T) if l[:, 0].mean() * s > .1) - O; g = np.arctan2(h @ e2, h @ e1); t = h @ D; A = lambda g: np.stack([np.ones_like(g), np.cos(g), np.sin(g), np.cos(2 * g), np.sin(2 * g)], 1); c = np.linalg.lstsq(A(g), t, rcond=None)[0]; return O, D, e1, e2, lambda g: A(g) @ c
def pega(prenda, Q):
    """Lleva cada punto a la superficie del molde, para que el frente y la espalda digan lo mismo en los costados."""
    from scipy.spatial import cKDTree
    P, N, U, T, B = une(MOLDE, prenda); k = 7; g = [(a / k, b / k) for a in range(k + 1) for b in range(k + 1 - a)]; S = np.concatenate([P[T[:, 0]] * (1 - a - b) + P[T[:, 1]] * a + P[T[:, 2]] * b for a, b in g]); d, j = cKDTree(S).query(Q, k=6); w = 1 / (d + 1e-4); return (S[j] * w[..., None]).sum(1) / w.sum(1, keepdims=True)
FIRME = {}   # dónde la foto es tela de verdad, sin la raya oscura de la orilla
def limpia(im, prenda):
    """Encaja la pintura en el molde: la lleva a su tamaño, corrige corrimientos y extiende la tela más allá de la orilla para que nunca se cuele el fondo."""
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC).astype('f4'); lab = cv2.cvtColor(np.clip(im, 0, 255).astype('u1'), cv2.COLOR_RGB2LAB).astype('f4'); fondo = np.median(np.concatenate([lab[:20].reshape(-1, 3), lab[-20:].reshape(-1, 3)]), 0); m = np.linalg.norm(lab - fondo, axis=2) > 26; r = []
    m = cv2.morphologyEx(m.astype('u1'), cv2.MORPH_OPEN, np.ones((7, 7), 'u1')); nc, man, st, _ = cv2.connectedComponentsWithStats(m); V = vistas(prenda); T = np.stack([np.bincount(man.ravel(), (vista(prenda, i)[3] & (man > 0)).ravel(), nc) for i in range(len(V))]); due = np.where((T.max(0) > 0) & (st[:, 4] > 3000), T.argmax(0), -1); due[0] = -1   # cada mancha es de la vista que más tapa
    for i, v in enumerate(vistas(prenda)):
        ok = vista(prenda, i)[3]; ys, xs = np.where(ok); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); q = due[man] == i; yy, xx = np.where(q); a0, a1, b0, b1 = xx.min(), xx.max(), yy.min(), yy.max()
        A = np.array([[(a1 - a0) / (x1 - x0), 0, a0 - x0 * (a1 - a0) / (x1 - x0)], [0, (b1 - b0) / (y1 - y0), b0 - y0 * (b1 - b0) / (y1 - y0)]], 'f4'); f = cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP; J = cv2.warpAffine(im, A, (W, H), flags=f, borderMode=cv2.BORDER_REPLICATE); Mk = cv2.warpAffine(q.astype('u1'), A, (W, H), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
        print(f'  {v[0]}: coincide {100 * (Mk & ok).sum() / (Mk | ok).sum():.1f} % con el molde')
        dentro = (Mk & ok).astype('u1'); ab = cv2.cvtColor(np.clip(J, 0, 255).astype('u1'), cv2.COLOR_RGB2LAB)[..., 1].astype('f4') - 128
        hondo = cv2.distanceTransform(dentro, cv2.DIST_L2, 5); _, eh = cv2.distanceTransformWithLabels((hondo <= 34).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(hondo > 34); tb = np.zeros(eh.max() + 1, 'f4'); tb[eh[yy, xx]] = ab[yy, xx]
        verde = (hondo <= 34) & (ab < -5) & (ab < tb[eh] - 5)   # reflejo del fondo en la orilla: no es de la prenda
        bien = cv2.erode(((dentro > 0) & ~verde).astype('u1'), np.ones((7, 7), 'u1')); _, et = cv2.distanceTransformWithLabels(1 - bien, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(bien > 0); tab = np.zeros((et.max() + 1, 2), int); tab[et[yy, xx]] = np.stack([yy, xx], 1); src = tab[et]; FIRME[prenda, i] = cv2.GaussianBlur(cv2.erode(bien, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))).astype('f4'), (0, 0), 2.5); r.append(J[src[..., 0], src[..., 1]])
    return r
def hilo(l):
    """El tejido de los costados: hebras finas a lo largo, con la misma fuerza que tiene el grano en el muslo de la foto, para que no salgan lisos."""
    p = l[300:460, 278:328].mean(2); fu = (p - cv2.GaussianBlur(p, (0, 0), 3)).std(); r = np.random.default_rng(5).normal(0, 1, (2200, 900)).astype('f4'); g = cv2.GaussianBlur(r, (0, 0), sigmaX=.8, sigmaY=2.2) ; g = g / g.std() + .22 * (lambda q: q / q.std())(cv2.GaussianBlur(r[::-1], (0, 0), sigmaX=5, sigmaY=16)); return (g * fu).astype('f4')
def costados(prenda, Q, n, c, lado=.62, firme=None, hilo=None):
    """La lámina solo enseña frente y espalda. En los costados se pone la tela de los lados que sí se ven, a la misma altura: así siguen los ribetes y no quedan manchas."""
    from scipy.spatial import cKDTree
    f = np.abs(n[:, 2]); alt = Q[:, 1].copy(); g = np.zeros(len(Q), int)
    if prenda == 'camiseta':
        S = np.array(MALLA[MOLDE]['hombro']); P, N, U, T, B = une(MOLDE, prenda); cu = max((l for l in bordes(P, T) if abs(l[:, 0].mean()) < .03), key=lambda l: l[:, 1].mean()); arr = Q[:, 1] > S[1] - .075; alt[arr] = -cKDTree(cu).query(Q[arr])[0]; g[arr] = 1
        for s in (1, -1):
            O, D, e1, e2, bo = _manga(MOLDE, s); q = Q - O; t = q @ D; r = np.linalg.norm(q - np.outer(t, D), axis=1); m = (Q[:, 0] * s > .17) & (t > -.015) & (r < .1) & ((q @ e2) * 1 > -9); dt = bo(np.arctan2(q @ e2, q @ e1)) - t; m &= dt < .16; alt[m] = dt[m]; g[m] = 2 if s > 0 else 3
    else: g = (Q[:, 0] > 0).astype(int); en = Q[:, 1] > -.05; g[en] = 2; ar = Q[:, 1].max() - .075; alt = np.where(alt > ar, ar + (alt - ar) * 6, alt) if firme is not None else alt   # en la cintura, cada franja (correa, pretina) sigue a su altura
    if prenda == 'camiseta': hz = np.abs(n[:, 2]) / np.maximum(np.hypot(n[:, 0], n[:, 2]), .35); f = np.where(g == 0, np.maximum(f, hz), f)   # debajo del busto la tela mira hacia abajo, pero sigue siendo frente
    k = np.clip((lado - f) / min(.3, lado * .7), 0, 1); k = k * k * (3 - 2 * k); k = k if firme is None else np.maximum(k, np.where(f < .75, 1 - firme, 0)); r = c.copy(); rng = np.random.default_rng(3)
    for j in np.unique(g):
        a = np.where((g == j) & (k > 0))[0]
        if not len(a): continue
        L = []
        for s in (1, -1):   # el frente y la espalda por separado, y se pasa de uno a otro poco a poco
            b = np.where((g == j) & ((n[:, 2] * s > .6) if firme is None else (n[:, 2] * s > .3) & (n[:, 2] * s < .72) & (firme > .95)))[0]   # en una foto, la tela de al lado: así no se nota dónde empieza el relleno
            if len(b) < 300: L.append(None); continue
            b = b[rng.permutation(len(b))[:14000]]; z = lambda i: np.concatenate([Q[i], alt[i][:, None] * (9 if firme is None else 3)], 1); v = cKDTree(z(b)).query(z(a), k=160)[1]; o = np.argsort(c[b].sum(1)[v], 1)[:, 48:112]; L.append(c[b][np.take_along_axis(v, o, 1)].mean(1))   # el promedio sin los extremos: un dibujo cercano no mancha
        if L[0] is None and L[1] is None: continue
        L = [L[1] if x is None else x for x in L[:1]] + [L[0] if L[1] is None else L[1]]; h = np.clip(n[a, 2] / 1.1 + .5, 0, 1)[:, None]; h = h * h * (3 - 2 * h); dif = np.linalg.norm(L[0] - L[1], axis=1, keepdims=True); q = np.clip((dif - 45) / 30, 0, 1); h = h * (1 - q) + np.clip((h - .5) * 14 + .5, 0, 1) * q; m = L[0] * h + L[1] * (1 - h)
        grano = rng.normal(0, 1, (len(a), 1)) * 5 if hilo is None else _lee(hilo, *[np.abs((v.astype('f4') * 2000 + 450) % (2 * w - 2) - (w - 1)) for v, w in ((Q[a, 2], hilo.shape[1]), (Q[a, 1], hilo.shape[0]))], cv2.INTER_LINEAR)[:, None] * 2.5; r[a] = c[a] * (1 - k[a][:, None]) + (m + np.clip(grano, -7 if hilo is None else -60, 7 if hilo is None else 60) * .4) * k[a][:, None]
    return r
def _lee(im, mx, my, f, fondo=0):   # cv2 no acepta listas de más de 32 mil puntos: se leen por filas
    n = len(mx); w = 4096; k = -n % w; a, b = [np.pad(v, (0, k)).reshape(-1, w) for v in (mx, my)]; r = cv2.remap(im, a, b, f, borderMode=cv2.BORDER_REPLICATE if fondo == 0 else cv2.BORDER_CONSTANT, borderValue=fondo); return r.reshape(-1, *r.shape[2:])[:n]
def viste(prenda, im, sexo, tam, fuerza=4, lado=.62, laminas=None):
    """Textura final. Devuelve la imagen y su recuadro dentro del dibujo completo [x, y, ancho, alto]."""
    P, N, U, T, B = une(sexo, prenda); u0 = np.maximum(U[T].reshape(-1, 2).min(0) - .012, 0); u1 = np.minimum(U[T].reshape(-1, 2).max(0) + .012, 1); w = int(round((u1[0] - u0[0]) * tam / 4)) * 4; h = int(round((u1[1] - u0[1]) * tam / 4)) * 4
    M = a_molde(sexo, prenda, P); M = pega(prenda, M) if sexo != MOLDE and prenda in ('camiseta', 'pantalon') else M; A, _, ok = pinta((U - u0) / (u1 - u0) * [w, h] - .5, T, w, h, np.concatenate([M, N], 1)); L = laminas or limpia(im, prenda); col = np.zeros((h, w, 3), 'f4'); pes = np.zeros((h, w), 'f4'); Q = A[ok][:, :3].astype('f8'); n = A[ok][:, 3:]; n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); c = np.zeros((len(Q), 3)); s = np.zeros(len(Q)); fi = np.zeros(len(Q))
    for i, v in enumerate(vistas(prenda)):
        xy, z = camara(v, Q); f = n @ v[1]; f = np.abs(f) if v[0] in ('lado',) else np.maximum(f, 0)
        if prenda == 'sombrero' and v[0] in ('frente', 'arriba'): f = np.abs(f)
        mx, my = xy.astype('f4').T; k = _lee(L[i], mx, my, cv2.INTER_LINEAR); zb = _lee(vista(prenda, i)[2], mx, my, cv2.INTER_NEAREST, -1e9); tapa = (zb - z > .03) & (v[0] not in ('lado',)); p = (f + .02) ** fuerza * np.where(tapa, .001, 1); c += k * p[:, None]; s += p; fi += (_lee(FIRME[prenda, i], mx, my, cv2.INTER_LINEAR) if lado < .6 else 1) * p
    c = c / s[:, None]
    if prenda in ('camiseta', 'pantalon'): c = costados(prenda, Q, n, c, lado, fi / s if lado < .6 else None, hilo(L[0]) if prenda == 'pantalon' and lado < .6 else None)
    col[ok] = c; _, et = cv2.distanceTransformWithLabels((~ok).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(ok); tab = np.zeros((et.max() + 1, 2), int); tab[et[yy, xx]] = np.stack([yy, xx], 1); col = col[tab[et][..., 0], tab[et][..., 1]]
    return np.clip(col, 0, 255).astype('u1'), [round(float(x), 5) for x in (*u0, *(u1 - u0))]
