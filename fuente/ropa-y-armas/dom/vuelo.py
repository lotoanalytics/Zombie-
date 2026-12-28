"""Ropa con su propia forma: ancha, corta, larga o de manga larga.
   maniqui(prenda, sexo): la lámina que se le da a la IA: el cuerpo en fucsia, visto de frente y de espalda.
   La IA viste al maniquí. Lo que queda fucsia es cuerpo, lo verde es fondo y lo demás es la prenda.
   hace(...): mide la silueta de la prenda, le da ese vuelo a la malla del juego y le pasa la pintura.
   Uso: python3 vuelo.py moldes                      (vuelve a dibujar los maniquíes)
        python3 vuelo.py laminas/<nombre> <nombre>   (camiseta.jpg y/o pantalon.jpg pintados sobre el maniquí)"""
import sys, os, json, glob, base64, numpy as np, cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import molde as M
SAL = os.path.join(M.AQUI, '..', '..', 'publico', 'm'); MQ = json.load(open(os.path.join(M.AQUI, 'maniqui.json'))); W, H = M.W, M.H; FUC = np.array([232, 0, 200], 'f4')
PIEZAS = {'camiseta': ['camisa', 'mangas'], 'pantalon': ['cintura', 'pants'], 'zapatos': ['zapato0']}   # los zapatos se pintan sobre el maniquí de pantalón de mujer y sirven para los dos
# centro 3D y píxeles por metro de cada maniquí
CAM = {('h', 'camiseta'): ((0, .36, 0), 1240), ('m', 'camiseta'): ((0, .27, 0), 1480), ('h', 'pantalon'): ((0, -.27, 0), 1720), ('m', 'pantalon'): ((0, -.33, 0), 1860)}
son = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(np.clip((np.asarray(x, 'f8') - a) / (b - a), 0, 1))
DOS = False   # las láminas de pantalón de mujer hechas antes de la vista de lado: ajustes.json con "vistas": 2
def vistas(s, p):
    p = 'pantalon' if p == 'zapatos' else p
    if (s, p) == ('m', 'pantalon') and not DOS: c, e = (0, -.33, 0), 1560; return [('frente', M.Z, M.X, (600, 1024), c, e), ('espalda', -M.Z, -M.X, (1800, 1024), c, e), ('lado', M.X, -M.Z, (2740, 1024), (0, -.33, .02), e)]
    if (s, p) == ('h', 'pantalon'): c, e = (0, -.27, 0), 1560; return [('frente', M.Z, M.X, (600, 1024), c, e), ('espalda', -M.Z, -M.X, (1800, 1024), c, e), ('lado', M.X, -M.Z, (2740, 1024), (0, -.27, .02), e)]
    c, e = CAM[s, p]; return [('frente', M.Z, M.X, (768, 1024), c, e), ('espalda', -M.Z, -M.X, (2304, 1024), c, e)]
def franja(s, p, i): p = 'pantalon' if p == 'zapatos' else p; c = [v[3][0] for v in vistas(s, p)]; b = [0, 1200, 2400, W] if len(c) == 3 else [0, W // 2, W]; return b[i], b[i + 1]
def pieza(s, n):
    m = MQ[s][n]; P = np.array(m['p'], 'f8').reshape(-1, 3); N = np.array(m['n'], 'f8').reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; U = np.array(m['u'], 'f8').reshape(-1, 2); return P, N, np.stack([U[:, 0], 1 - U[:, 1]], 1), np.array(m['i']).reshape(-1, 3)
def junta(s, ns):
    r = [[], [], [], [], []]; k = 0
    for q, n in enumerate(ns):
        P, N, U, T = pieza(s, n)
        for l, v in zip(r, (P, N, U, T + k, np.full(len(P), q))): l.append(v)
        k += len(P)
    return [np.concatenate(l) for l in r]
_c = {}
def cuerpo(s, p, i):
    """El maniquí en la lámina: normales y silueta."""
    p = 'pantalon' if p == 'zapatos' else p
    if (s, p, i) not in _c:
        P, N, U, T, B = junta(s, ['torso', 'camisa', 'mangas', 'cintura', 'pants'] + (['zapatos'] if p == 'pantalon' else ['brazos'])); y0, y1 = (-9, .31 if s == 'h' else .19) if p == 'pantalon' else (-.12 if s == 'h' else -.2, .768 if s == 'h' else .645)
        T = T[P[T][:, :, 1].max(1) < .8 if p == 'pantalon' else ~((P[T][:, :, 1].max(1) > y1 - .02) & (B[T[:, 0]] == 0) & (np.abs(P[T][:, :, 0]).max(1) < .042) & (N[T][:, :, 2].max(1) < .3) & (P[T][:, :, 2].min(1) > .0))]; v = vistas(s, p)[i]; xy, z = M.camara(v, P); A, _, ok = M.pinta(xy, T, W, H, N, z)
        yy = v[4][1] - (np.arange(H) - v[3][1]) / v[5]; ok &= ((yy > y0) & (yy < y1))[:, None]; g = cv2.morphologyEx(ok.astype('u1'), cv2.MORPH_CLOSE, np.ones((31, 31), 'u1')); g = (cv2.GaussianBlur(g.astype('f4'), (0, 0), 7) > .5) & ((yy > y0) & (yy < y1))[:, None]   # sin los escalones de la ropa que trae puesta
        A = cv2.GaussianBlur(A, (0, 0), 9) / (cv2.GaussianBlur(ok.astype('f4'), (0, 0), 9)[..., None] + 1e-4); _c[s, p, i] = A, g
    return _c[s, p, i]
def maniqui(p, s):
    im = np.ones((H, W, 3), 'f4') * M.CROMA
    for i, v in enumerate(vistas(s, p)):
        N, ok = cuerpo(s, p, i); n = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9); f = np.abs(n @ v[1]); up = np.cross(v[1], v[2]); s_ = .6 + .32 * f + .1 * np.clip(n @ (up * .8 - v[2] * .6), -1, 1); im[ok] = (FUC * np.clip(s_, 0, 1.05)[..., None])[ok]
        c = cv2.morphologyEx(ok.astype('u1'), cv2.MORPH_GRADIENT, np.ones((5, 5), 'u1')) > 0; im[c & ok] *= .75
    return np.clip(im, 0, 255).astype('u1')

def separa(im):
    """Qué es fondo y qué es maniquí."""
    f = im.astype('f4'); r, g, b = f[..., 0], f[..., 1], f[..., 2]; mx = f.max(2) + 1; verde = (g - np.maximum(r, b) > .22 * mx) & (g > 60); fuc = (np.minimum(r, b) - g > .33 * mx) & (np.abs(r - b) < .42 * mx) & (mx > 60); return verde, fuc
def acomoda(im, s, p):
    """La IA puede devolver la lámina un poco corrida o de otro tamaño: se busca la posición en que su maniquí cae sobre el nuestro."""
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_CUBIC); q = 8; ver, fu = [cv2.resize(m.astype('f4'), (W // q, H // q), interpolation=cv2.INTER_AREA) for m in separa(im)]; cu = cv2.resize(np.any([cuerpo(s, p, i)[1] for i in range(len(vistas(s, p)))], 0).astype('f4'), (W // q, H // q), interpolation=cv2.INTER_AREA)
    def costo(e, x, y): A = np.float32([[e, 0, x + (1 - e) * W / q / 2], [0, e, y + (1 - e) * H / q / 2]]); f = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP; g = cv2.warpAffine(ver, A, cu.shape[::-1], flags=f, borderValue=1); m = cv2.warpAffine(fu, A, cu.shape[::-1], flags=f); return float((g * cu).sum() + 1.5 * (m * (1 - cu)).sum())
    b = (1., 0., 0.); c = costo(*b)
    for de, dx in ((.04, 8), (.02, 4), (.01, 2), (.005, 1), (.0025, .5), (.0012, .25)):
        for _ in range(12):
            l = [(costo(b[0] + i * de, b[1] + j * dx, b[2] + k * dx), (b[0] + i * de, b[1] + j * dx, b[2] + k * dx)) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]; m = min(l)
            if m[0] >= c - 1e-6: break
            c, b = m
    e, x, y = b; A = np.float32([[e, 0, x * q + (1 - e) * W / 2], [0, e, y * q + (1 - e) * H / 2]]); print(f'   acomodo: tamaño {1 / e:.3f}, corrido {-x * q / 2:.0f},{-y * q / 2:.0f}; sobra {100 * c / cu.sum():.1f} %')
    return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderValue=tuple(M.CROMA.tolist()))
def prenda(im, s, p, limpio=None):
    """Por vista: la pintura sin fondo (extendida hacia afuera), la silueta y dónde es firme."""
    ver, fu = separa(im); m = (~ver & ~fu).astype('u1')
    if limpio is not None: m = (np.abs(im.astype('f4') - limpio).max(2) > 26).astype('u1'); m = cv2.erode(m, np.ones((3, 3), 'u1'))   # lámina hecha aquí: lo que cambió sobre el maniquí es la tela, aunque sea roja
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), 'u1')); R = []
    for i in range(len(vistas(s, p))):
        q = np.zeros_like(m); a, b = franja(s, p, i); q[:, a:b] = m[:, a:b]; nc, l, st, _ = cv2.connectedComponentsWithStats(q); q = np.isin(l, [j for j in range(1, nc) if st[j, 4] > 6000]).astype('u1')
        lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype('f4'); ho = cv2.distanceTransform(q, cv2.DIST_L2, 5); f = im.astype('f4'); gn, mg = f[..., 1] - np.maximum(f[..., 0], f[..., 2]), np.minimum(f[..., 0], f[..., 2]) - f[..., 1]; _, eh = cv2.distanceTransformWithLabels((ho <= 30).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(ho > 30); tg, tm = np.zeros((2, eh.max() + 1), 'f4'); tg[eh[yy, xx]] = cv2.GaussianBlur(gn, (0, 0), 4)[yy, xx]; tm[eh[yy, xx]] = cv2.GaussianBlur(mg, (0, 0), 4)[yy, xx]; tinte = (ho <= 30) & ((gn > np.maximum(tg[eh], -20) + 9) & (gn > -4) | (mg > np.maximum(tm[eh], -8) + 10)) & (limpio is None)   # reflejo del fondo o del maniquí en la orilla
        bien = cv2.erode((q > 0).astype('u1') & ~tinte, np.ones((9, 9), 'u1')); _, et = cv2.distanceTransformWithLabels(1 - bien, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(bien > 0); tab = np.zeros((et.max() + 1, 2), int); tab[et[yy, xx]] = np.stack([yy, xx], 1); src = tab[et]
        R.append((f[src[..., 0], src[..., 1]], cv2.morphologyEx(q, cv2.MORPH_CLOSE, np.ones((25, 25), 'u1')) > 0, cv2.GaussianBlur(cv2.erode(bien, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))).astype('f4'), (0, 0), 2.5)))
    return R

YG = np.linspace(.9, -.95, 926)   # alturas, cada 2 mm
def perfil(v, m, centro=False):
    """Para cada altura y cada lado: orilla de adentro y de afuera (metros). centro: solo el tramo pegado al medio (el torso, sin las mangas)."""
    _, d, r, c, o, e = v; R = np.full((2, len(YG), 2), np.nan)
    for k, y in enumerate(YG):
        j = int(round(c[1] - (y - o[1]) * e))
        if not 0 <= j < H: continue
        x = (np.where(m[j])[0] - c[0]) / e * r[0]
        for l, s in enumerate((1, -1)):
            a = np.sort(x[x * s >= 0] * s)
            if len(a) < .02 * e: continue
            co = np.where(np.diff(a) > .014)[0]; t = np.split(a, co + 1); t = [u for u in t if len(u) > .015 * e]
            if not t: continue
            if centro: 
                if t[0][0] < .03: R[l, k] = 0, t[0][-1]
            else: R[l, k] = (0 if t[0][0] < .008 else t[0][0]), t[-1][-1]
    return R
def de_lado(v, m):   # de la vista de lado: dónde empieza (atrás) y termina (al frente) la tela a cada altura
    R = np.full((len(YG), 2), np.nan)
    for k, y in enumerate(YG):
        j = int(round(v[3][1] - (y - v[4][1]) * v[5]))
        if 0 <= j < H:
            x = np.where(m[j])[0]
            if len(x) > .03 * v[5]: z = v[4][2] - (x - v[3][0]) / v[5]; R[k] = z.min(), z.max()
    return R
def media(l): 
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); return np.nanmean(np.stack(l), 0)
def lleno(a, sg=4):   # tapa huecos y suaviza a lo largo
    i = np.arange(len(a)); ok = ~np.isnan(a); return gaussian_filter1d(np.interp(i, i[ok], a[ok]), sg, mode='nearest')
en = lambda y, a: np.interp(-np.asarray(y), -YG, a)
def silueta(s, p, ns, i):
    P, N, U, T, B = junta(s, ns); xy, z = M.camara(vistas(s, p)[i], P); return M.pinta(xy, T, W, H, N[:, :1], z)[2]
def fondo(P, y, a=.012):   # de dónde a dónde llega en z a cada altura
    o = np.argsort(P[:, 1]); q = P[o]; r = []
    for h in y: i, j = np.searchsorted(q[:, 1], (h - a, h + a)); r.append((q[i:j, 2].min(), q[i:j, 2].max()) if j - i > 4 else (np.nan, np.nan))
    r = np.array(r); return lleno(r[:, 0], 3), lleno(r[:, 1], 3)

def por_angulo(a, v, x, an=.12):   # promedio suave de v (en los ángulos a) visto desde los ángulos x
    d = np.abs((x[:, None] - a + np.pi) % (2 * np.pi) - np.pi); w = np.exp(-(d / an) ** 2) + 1e-9; return (w * v).sum(1) / w.sum(1)
def tope(v, m):   # la orilla de arriba de la prenda en la imagen, columna por columna
    c = np.where(m.any(0))[0]; c = c[6:-6]; x = (c - v[3][0]) / v[5] * v[2][0]; y = v[4][1] - (m[:, c].argmax(0) - v[3][1]) / v[5]; o = np.argsort(x); x, y = x[o], y[o]; y = gaussian_filter1d(y, .006 * v[5], mode='nearest'); return lambda q: np.interp(q, x, y)
def da_pantalon(s, G):
    ns = PIEZAS['pantalon']; P, N, U, T, B = junta(s, ns); V = vistas(s, 'pantalon'); f = lambda ms: (lambda q: np.stack([media([q[0], q[1]])] * 2))(media([perfil(V[i], ms(i)) for i in (0, 1)])); b = f(lambda i: silueta(s, 'pantalon', ns, i)); c = f(lambda i: silueta(s, 'pantalon', ns + ['camisa'], i)); g = media([perfil(V[i], G[i][1]) for i in (0, 1)])
    y = P[:, 1]; cen = P[np.abs(P[:, 0]) < .01]; yc = cen[:, 1].min(); yb = y.min(); vale = YG[~np.isnan(g[..., 1]).all(0)]; yg = max(vale.min() + .004, MQ_PISO[s] + .006); ga = np.where((np.nan_to_num(g[..., 0]).min(0) > .012))[0]; gc = YG[ga].max() if len(ga) > 8 and YG[ga].max() > yc - .16 else yc - .015; gc = float(np.clip(gc, yc - .14, yc + .005))
    # la cintura, por cada lado del cuerpo: dónde está la orilla de la malla y dónde la de la imagen
    ci = max(M.bordes(P, T), key=lambda l: l[:, 1].mean()); zc0 = ci[:, 2].mean(); an = np.arctan2(P[:, 0], P[:, 2] - zc0); Rb = por_angulo(np.arctan2(ci[:, 0], ci[:, 2] - zc0), ci[:, 1], an); t = [tope(V[i], G[i][1]) for i in (0, 1)]; wf = son(-.35, .35, np.cos(an)); Rg = t[0](P[:, 0]) * wf + t[1](P[:, 0]) * (1 - wf); Rg = np.clip(Rg - .003, Rb - .008, Rb + .075); alza = float(np.mean((Rg - Rb)[y > Rb - .03]))
    ab = y < yc; Y = np.where(ab, yg + (y - yb) / (yc - yb) * (gc - yg), gc + np.clip((y - yc) / (Rb - yc), 0, 1.02) * (Rg - gc)); print(f'   ruedo {yb:.3f} -> {yg:.3f}, entrepierna {yc:.3f} -> {gc:.3f}, cintura sube {alza:.3f}')
    b[:, YG < yb + .03] = np.nan; c[:, YG < yb + .03] = np.nan; g[:, YG < yg + .016] = np.nan   # en el ruedo la medida se corta: se sigue con la de arriba
    apr = 1 - np.clip((gc - yg) / (yc - yb), 0, 1); liso = son(.12, .45, apr)   # cuánto se encoge la pierna: en un short los pliegues del tobillo no pintan nada
    sh = MQ_CAMISA[s]; lib = 1 - son(sh - .06, sh + .0, Y); Q = P.copy(); lad = None
    if len(V) == 3:
        lad = [de_lado(V[2], silueta(s, 'pantalon', n_, 2)) for n_ in (ns, ns + ['camisa'])] + [de_lado(V[2], G[2][1])]
        for a, h in zip(lad, (yb + .03, yb + .03, yg + .016)): a[YG < h] = np.nan
        lad = [np.stack([lleno(a[:, e], 5) for e in (0, 1)], 1) for a in lad]
    for l, sg in enumerate((1, -1)):
        k = P[:, 0] * sg >= 0; bo, bi = lleno(b[l, :, 1]), lleno(np.where(YG > yc + .004, 0, b[l, :, 0]), 2); co, ci_ = lleno(c[l, :, 1]), bi; go = lleno(g[l, :, 1], 5); gi = lleno(np.where(YG > gc, 0, np.maximum(g[l, :, 0], .003)), 3) * (1 - son(gc - .035, gc - .004, YG)); gi = gi - .012 * (1 - son(.008, .02, gi)) * (1 - son(gc - .03, gc - .006, YG)); X = np.abs(P[k, 0]); yk, Yk = y[k], Y[k]; BO, BI, GO, GI, CO = en(yk, bo), en(yk, bi), en(Yk, go), en(Yk, gi), en(Yk, co)
        GO = np.maximum(GO, CO + .004 * lib[k] - .001); GO = np.minimum(GO, CO + .003 + .4 * lib[k]); u = np.clip((X - BI) / np.maximum(BO - BI, .02), -.06, 1.06)
        z0, z1 = [en(yk, a) for a in fondo(P[k], YG)]; ce = (z0 + z1) / 2; hz = np.maximum((z1 - z0) / 2, .01); w = (P[k, 2] - ce) / hz
        if liso > 0:   # el contorno de la pierna, promediado a lo largo
            m = yk < yc - .02; e, h = u * 2 - 1, w; ra, th = np.hypot(e, h), np.arctan2(h, e); q = np.random.default_rng(1).permutation(np.where(m)[0])[:900]; r2 = por_angulo(th[q], ra[q], th, .25); p = liso * (1 - son(yc - .05, yc + .0, yk)); r2 = ra + (r2 - ra) * p; u, w = (r2 * np.cos(th) + 1) / 2, r2 * np.sin(th)
        Q[k, 0] = sg * np.maximum(GI + u * (GO - GI), np.minimum(GI, 0))
        if lad:   # con la vista de lado no hay que adivinar el fondo
            c0, c1, g0, g1 = en(Yk, lad[1][:, 0]), en(Yk, lad[1][:, 1]), en(Yk, lad[2][:, 0]), en(Yk, lad[2][:, 1]); g0 = np.minimum(g0, c0 + .001 - .005 * lib[k]); g1 = np.maximum(g1, c1 - .001 + .005 * lib[k]); lm = .003 + .22 * lib[k]; g0, g1 = np.maximum(g0, c0 - lm), np.minimum(g1, c1 + lm); Q[k, 2] = (g0 + g1) / 2 + w * (g1 - g0) / 2
        else:
            z0, z1 = [en(Yk, a) for a in fondo(P[k], YG)]; ce, hz = (z0 + z1) / 2, (z1 - z0) / 2; CI = en(Yk, bi); ra = np.maximum((GO - GI) / np.maximum(CO - CI, .02) - 1, 0); pi = 1 - son(yc - .06, yc + .06, Yk); kz = 1 + ra * (.3 + .4 * pi); kz = np.minimum(kz, np.maximum(1, .56 * (GO - GI) / hz * pi + 9 * (1 - pi))); Q[k, 2] = ce + w * hz * kz
    Q[:, 1] = Y; return P, Q, U, T, B, dict(piernas=round(yg, 4) if yg > yb + .06 else 0, alza=round(max(alza, 0), 4))
def da_zapatos(s, G):
    """Zapato, bota o tenis con su media: a cada altura se llevan el ancho (frente y espalda) y el fondo (lado) de la malla a los de la imagen."""
    P, N, U, T, B = junta(s, ['zapato0']); V = vistas(s, 'zapatos'); f = lambda ms: media([perfil(V[i], ms(i)) for i in (0, 1)]); b, g = f(lambda i: silueta(s, 'zapatos', ['zapato0'], i)), f(lambda i: G[i][1]); lb, lg = de_lado(V[2], silueta(s, 'zapatos', ['zapato0'], 2)), de_lado(V[2], G[2][1])
    y = P[:, 1]; b0, b1 = y.min(), y.max(); v = YG[~np.isnan(lg[:, 0])]; g0, g1 = v.min(), v.max(); print(f'   suela {b0:.3f} -> {g0:.3f}, tope {b1:.3f} -> {g1:.3f}'); Y = np.interp(y, [b0, b1], [min(g0, b0 + .004), g1]); Q = P.copy(); Q[:, 1] = Y
    for a, lo, hi in ((b, b0, b1), (g, g0, g1)): a[:, (YG < lo + .004) | (YG > hi - .006)] = np.nan
    for a, lo, hi in ((lb, b0, b1), (lg, g0, g1)): a[(YG < lo + .004) | (YG > hi - .006)] = np.nan
    e = [[lleno(a[:, i], 1.5) for i in (0, 1)] for a in (lb, lg)]; k = (P[:, 2] - en(y, e[0][0])) / np.maximum(en(y, e[0][1]) - en(y, e[0][0]), .01); Q[:, 2] = en(Y, e[1][0]) + np.clip(k, -.04, 1.04) * (en(Y, e[1][1]) - en(Y, e[1][0]))
    for l, sg in enumerate((1, -1)): m = P[:, 0] * sg > 0; r = [[lleno(media([a[0, :, i], a[1, :, i]]), 1.5) for i in (0, 1)] for a in (b, g)]; k = (np.abs(P[m, 0]) - en(y[m], r[0][0])) / np.maximum(en(y[m], r[0][1]) - en(y[m], r[0][0]), .01); Q[m, 0] = sg * (en(Y[m], r[1][0]) + np.clip(k, -.04, 1.04) * (en(Y[m], r[1][1]) - en(Y[m], r[1][0])))
    return P, Q, U, T, B, dict(tope=round(g1, 4))
def eje(s):
    h = MQ[s]['h']; return [np.array(h[n + '.L']) for n in ('upperarm01', 'lowerarm01', 'wrist')]
class Brazo:
    """El brazo como un tubo: t a lo largo (hombro 0, codo LB, muñeca LT), g alrededor (0 = al frente, 90 grados = arriba)."""
    def __init__(b, s, sg):
        S, C, Mu = [v * [sg, 1, 1] for v in eje(s)]; b.sg = sg; b.S, b.C, b.M = S, C, Mu; b.LB = np.linalg.norm(C - S); b.LT = b.LB + np.linalg.norm(Mu - C); t = np.linspace(-.1, b.LT + .1, 300); d1, d2 = (C - S) / b.LB, (Mu - C) / (b.LT - b.LB); k = son(b.LB - .05, b.LB + .05, t)[:, None]; D = d1 * (1 - k) + d2 * k; D /= np.linalg.norm(D, axis=1, keepdims=True); p = np.where((t < b.LB)[:, None], S + d1 * t[:, None], C + d2 * (t - b.LB)[:, None]); b.t = t; b.p = np.stack([gaussian_filter1d(p[:, e], 8, mode='nearest') if 0 else p[:, e] for e in range(3)], 1); b.D = D; e1 = M.Z - D * D[:, 2:3]; b.e1 = e1 / np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(b.e1, D); e2 *= np.sign(e2[:, 1:2]); b.e2 = e2
    def _i(b, a, t): return np.stack([np.interp(t, b.t, a[:, e]) for e in range(3)], -1)
    def mide(b, P):
        j = cKDTree(b.p).query(P)[1]; t = b.t[j]; 
        for _ in range(3): t = np.clip(t + ((P - b._i(b.p, t)) * b._i(b.D, t)).sum(1), b.t[0], b.t[-1])
        q = P - b._i(b.p, t); a, c = (q * b._i(b.e1, t)).sum(1), (q * b._i(b.e2, t)).sum(1); return t, np.hypot(a, c), np.arctan2(c, a)
    def punto(b, t, z, a): return b._i(b.p, t) + b._i(b.e1, t) * np.asarray(z)[..., None] + b._i(b.e2, t) * np.asarray(a)[..., None]
    def orillas(b, v, m, ts):
        """Hasta dónde llega la tela por encima y por debajo del eje, y si lo tapa."""
        r = []
        for t in ts:
            w = np.linspace(-.3, .3, 601); xy, _ = M.camara(v, b.punto(np.full(601, t), np.zeros(601), w)); x, y = np.round(xy).astype(int).T; x = np.clip(x, 0, W - 1); y = np.clip(y, 0, H - 1); k = m[y, x]; c = 300
            if not k[c - 6:c + 7].any(): r.append((np.nan, np.nan)); continue
            c = c + (np.where(k[c - 6:c + 7])[0] - 6)[0]; h = np.where(~k[c:])[0]; l = np.where(~k[:c + 1][::-1])[0]; r.append((w[c + (h[0] if len(h) else 300)], -w[c - (l[0] if len(l) else 300)]))
        return np.array(r)
def ovalo(u, d, g):   # radio de la manga por cada lado, si por arriba llega a u y por abajo a d
    u, d = np.maximum(u, .025), np.maximum(d, .025); d = np.clip(d, u * .5, u * 2); c = (u - d) / 2; a = (u + d) / 2; m = a * .92; e = c * np.sin(g) / a ** 2; q = (np.cos(g) / m) ** 2 + (np.sin(g) / a) ** 2; return (e + np.sqrt(e ** 2 + q * (1 - (c / a) ** 2))) / q
def da_camiseta(s, G):
    ns = PIEZAS['camiseta']; P, N, U, T, B = junta(s, ns); V = vistas(s, 'camiseta'); S = eje(s)[0]; ya = S[1] - .12; hb = P[B == 0][:, 1].min(); Q = P.copy(); Pj = junta(s, PIEZAS['pantalon'])[0]
    b = media([perfil(V[i], silueta(s, 'camiseta', ['camisa'], i), True) for i in (0, 1)]); gs = [perfil(V[i], G[i][1], True) for i in (0, 1)]
    for g in gs:   # donde el torso se junta con la manga ya no se sabe cuál es cuál: ahí se deja de medir
        for l in (0, 1):
            f = g[l, :, 1]; k = np.where(~np.isnan(f) & (YG < ya + .03))[0][::-1]
            for a, c in zip(k[:-6], k[6:]):
                if f[c] - f[a] > .022 and YG[a] > ya - .06: f[:a + 1] = np.nan; break
            f[YG > ya + .03] = np.nan
    g = media(gs); med = [np.where(~np.isnan(np.stack([x[l, :, 1] for l in (0, 1)])).any(0))[0] for x in gs]; hg = float(np.mean([YG[m].min() for m in med if len(m)])) + .003; print(f'   ruedo {hb:.3f} -> {hg:.3f}')
    b[:, YG < hb + .036] = np.nan; g[:, YG < hg + .016] = np.nan
    wt = np.zeros(len(P)); D = np.zeros_like(P); br = [Brazo(s, 1), Brazo(s, -1)]; y = P[:, 1]; Y = np.interp(y, [hb, ya, 2], [min(hg, ya - .05), ya, 2]); a0, a1 = fondo(P[(B == 0)], YG); j0, j1 = fondo(Pj, YG); jt = Pj[:, 1].max(); pj = media([perfil(V[i], silueta(s, 'camiseta', PIEZAS['pantalon'], i)) for i in (0, 1)]); Tt = P.copy()
    for l, sg in enumerate((1, -1)):
        k = P[:, 0] * sg >= 0; X = np.abs(P[k, 0]); bo = lleno(b[l, :, 1]); go = lleno(g[l, :, 1], 6); yk, Yk = y[k], Y[k]; BO, GO = en(yk, bo), en(Yk, go); f = 1 - son(ya - .01, ya + .11, yk); ba = Yk < jt; pw = en(Yk, lleno(pj[l, :, 1])); GO = np.where(ba, np.maximum(GO, pw + .007), GO); BY = en(Yk, bo); GO = np.maximum(GO, BY * .98); ra = GO / BO; ra = 1 + (ra - 1) * f; Tt[k, 0] = sg * np.minimum(X, BO * 1.05) * ra; ra = 1 + np.maximum(GO / BY - 1, 0) * f
        z0, z1 = en(yk, a0), en(yk, a1); c = (z0 + z1) / 2; kz = 1 + np.maximum(ra - 1, 0) * .55; q0, q1 = en(Yk, a0), en(Yk, a1); c2, h2 = (q0 + q1) / 2, (q1 - q0) / 2; zz = c2 + (P[k, 2] - c) / np.maximum((z1 - z0) / 2, .01) * h2 * kz; fr = P[k, 2] > c; lim = np.where(fr, (en(Yk, j1) + .008 - c) / np.maximum(z1 - c, .02), (c - en(Yk, j0) + .008) / np.maximum(c - z0, .02)); Tt[k, 2] = np.where(ba, c + (P[k, 2] - c) * np.maximum(kz, lim), zz)
    Tt[:, 1] = Y; meta = {}; Mg = Tt.copy(); w = np.zeros(len(P)); largos = []; tubo = []
    for l, b_ in enumerate(br):
        ts = np.arange(0, b_.LT + .03, .006); ga = media([b_.orillas(V[i], G[i][1], ts) for i in (0, 1)]); ba = media([b_.orillas(V[i], silueta(s, 'camiseta', ['camisa', 'mangas'], i), ts) for i in (0, 1)]); hay = np.where(~np.isnan(ga[:, 0]))[0]; L = ts[hay.max()] if len(hay) else 0; hm = ts[~np.isnan(ba[:, 0])].max(); ga[(ts > L - .03) & (ts > .09)] = np.nan; ga[:, 1] = np.minimum(ga[:, 1], ga[:, 0] * 1.35 + .008)
        u, d = lleno(ga[:, 0], 4), lleno(ga[:, 1], 4); d[ts < .13] = np.interp(.13, ts, d); largo = L > hm + .035; largos.append((L, hm, largo)); k = P[:, 0] * b_.sg > 0; t, r, a = b_.mide(P[k]); w[k] = son(.0, .07, t) * (1 - son(.09, .13, r)) * (P[k, 0] * b_.sg > S[0] * .85); w[k] = np.where(B[k] == 1, np.maximum(w[k], son(.02, .07, t)), w[k])
        tn = t if largo else np.where(t > .02, .02 + (t - .02) * max(L - .02, .03) / (hm - .02), t); R = ovalo(np.interp(tn, ts, u), np.interp(tn, ts, d), a); f = son(.02, .085, t); rn = np.maximum(r * (1 - f) + R * f, r * .97); Mg[k] = b_.punto(tn, rn * np.cos(a), rn * np.sin(a))
        if largo: tubo.append((b_, ts, u, d, min(L, b_.LT - .022)))
    Q = Tt * (1 - w[:, None]) + Mg * w[:, None]; meta['manga'] = round(float(np.mean([a - c for a, c, _ in largos])), 4); meta['panza'] = round(hg, 4) if hg > hb + .03 else 0; print('   mangas', [(round(float(a), 3), round(float(c), 3), bool(e)) for a, c, e in largos])
    return P, Q, U, T, B, meta, tubo
def normal(P, T):
    k = np.unique(np.round(P * 8e3).astype(int), axis=0, return_inverse=True)[1].reshape(-1); return k
def normales(Q, T, k):
    f = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); A = np.zeros((k.max() + 1, 3)); [np.add.at(A, k[T[:, e]], f) for e in range(3)]; A /= np.linalg.norm(A, axis=1, keepdims=True) + 1e-12; return A[k]
NG, NT = 40, 34
def tubos(s, P, Q, T, B, tubo):
    """La parte larga de la manga: sale del borde de la manga corta y llega hasta el puño."""
    if not tubo: return None
    Bz = MQ[s]['brazos']; bp = np.array(Bz['p'], 'f8').reshape(-1, 3); si = np.array(Bz['si']).reshape(-1, 4); sw = np.array(Bz['sw'], 'f8').reshape(-1, 4); sw /= sw.sum(1, keepdims=True); nh = len(MQ[s]['huesos']); WW = np.zeros((len(bp), nh)); [np.add.at(WW, (np.arange(len(bp)), si[:, e]), sw[:, e]) for e in range(4)]; dl = [np.array(Bz[k], 'f8').reshape(-1, 3) for k in ('cuerpo-', 'cuerpo+')]; R = [[] for _ in range(6)]; n0 = 0
    for l, (b, ts, u, d, L) in enumerate(tubo):
        man = B == 1; bo = max((q for q in M.bordes(Q[man], T[man[T].all(1)] - np.where(man)[0][0]) if q[:, 0].mean() * b.sg > 0), key=lambda q: np.abs(q[:, 0]).mean()); th, rh, gh = b.mide(bo); g = np.linspace(-np.pi, np.pi, NG + 1); dg = np.abs((g[:, None] - gh + np.pi) % (2 * np.pi) - np.pi); wg = np.exp(-(dg / .12) ** 2) + 1e-9; t0 = (wg * th).sum(1) / wg.sum(1) - .005; r0 = (wg * rh).sum(1) / wg.sum(1) - .0008
        k = bp[:, 0] * b.sg > 0; tb, rb, gb = b.mide(bp[k]); q = np.linspace(0, 1, NT); tt = t0[None] + (L - t0[None]) * q[:, None]; gg = np.broadcast_to(g, tt.shape); up = np.interp(tt, ts, u); dn = np.interp(tt, ts, d); r = ovalo(up, dn, gg)
        ar = cKDTree(np.stack([tb * 8, np.cos(gb), np.sin(gb)], 1)); piel = rb[ar.query(np.stack([tt * 8, np.cos(gg), np.sin(gg)], 2).reshape(-1, 3), k=6)[1]].max(1).reshape(tt.shape); piel = np.minimum(piel, .06); r = np.maximum(r, piel + .005); f = son(0, .16, q)[:, None]; r = r0 * (1 - f) + r * f; r = np.maximum(r, np.where(q[:, None] > 0, piel + .004, 0)); X = b.punto(tt.ravel(), (r * np.cos(gg)).ravel(), (r * np.sin(gg)).ravel())
        j = cKDTree(bp[k]).query(X, k=20)[1]; w = WW[k][j].mean(1); o = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, o, 1); v = np.round(v / v.sum(1, keepdims=True) * 255); v[:, 0] = 255 - v[:, 1:].sum(1); uv = np.stack([(np.broadcast_to(np.linspace(.02, .98, NG + 1), tt.shape).ravel() + l) / len(tubo), np.repeat(.02 + .96 * q, NG + 1)], 1)
        c = np.arange(NT * (NG + 1)).reshape(NT, NG + 1); a_, b_, c_, d_ = c[:-1, :-1].ravel(), c[:-1, 1:].ravel(), c[1:, :-1].ravel(), c[1:, 1:].ravel(); tr = np.concatenate([np.stack([a_, c_, b_], 1), np.stack([b_, c_, d_], 1)]); fn = np.cross(X[tr[:, 1]] - X[tr[:, 0]], X[tr[:, 2]] - X[tr[:, 0]]); ce = b._i(b.p, np.repeat(tt.mean(1), NG + 1)); tr = tr if (fn * (X[tr[:, 0]] - ce[tr[:, 0]])).sum() > 0 else tr[:, [0, 2, 1]]
        for z, v_ in zip(R, (X, uv, tr + n0, o, v, np.stack([d_[k][j].mean(1) for d_ in dl], 1))): z.append(v_)
        n0 += len(X)
    X, uv, tr, I, V, dc = map(np.concatenate, R); return dict(P=X, U=uv, T=tr, I=I, W=V, R=dc, N=normales(X, tr, normal(X, tr)))
def rellena(Q, n, c, fi, g, lado=.3, cint=9, fuera=None):
    """Los costados, que la imagen no enseña: la tela de al lado, a la misma altura, pasando poco a poco del frente a la espalda."""
    f = np.where(g == 0, np.maximum(np.abs(n[:, 2]), np.abs(n[:, 2]) / np.maximum(np.hypot(n[:, 0], n[:, 2]), .35)), np.abs(n[:, 2])); f = f if fuera is None else np.maximum(f, fuera); k = np.clip((lado - f) / (lado * .7), 0, 1); k = k * k * (3 - 2 * k); k = np.maximum(k, np.where(f < .75, 1 - fi, 0)); r = c.copy(); rng = np.random.default_rng(3); grano = cv2.GaussianBlur(rng.normal(0, 1, (1500, 1500)).astype('f4'), (0, 0), sigmaX=.8, sigmaY=1.6); grano /= grano.std()
    alt = Q[:, 1] * 3 + np.maximum(Q[:, 1] - cint, 0) * 25   # en la cintura cada franja (correa, pretina) sigue a su altura
    z = lambda i: np.concatenate([Q[i], alt[i][:, None]], 1)
    for j in np.unique(g):
        a = np.where((g == j) & (k > 0))[0]; L = []
        if not len(a): continue
        for s in (1, -1):
            b = np.where((g == j) & (n[:, 2] * s > .3) & (n[:, 2] * s < .78) & (fi > .95))[0]
            if len(b) < 300: L.append(None); continue
            b = b[rng.permutation(len(b))[:16000]]; v = cKDTree(z(b)).query(z(a), k=120)[1]; o = np.argsort(c[b].sum(1)[v], 1)[:, 36:84]; L.append(c[b][np.take_along_axis(v, o, 1)].mean(1))
        if L[0] is None and L[1] is None: continue
        A, C = L[0] if L[0] is not None else L[1], L[1] if L[1] is not None else L[0]; h = np.clip(n[a, 2] / 1.1 + .5, 0, 1)[:, None]; h = h * h * (3 - 2 * h); m = A * h + C * (1 - h); q = k[a][:, None]; gr = grano[(np.abs(Q[a, 1]) * 1800).astype(int) % 1500, (np.abs(Q[a, 2] + Q[a, 0] + 1) * 1800).astype(int) % 1500][:, None] * 3.2; r[a] = c[a] * (1 - q) + (m + gr) * q
    return r
def pasa(s, p, G, capas):
    """Pinta varias telas a la vez: [(posiciones, normales, dibujo, triángulos, ancho, alto, región de cada punto)] -> imágenes."""
    D = []
    for Q, N, U, T, w, h, g in capas: A, _, ok = M.pinta(U * [w, h] - .5, T, w, h, np.concatenate([Q, N, g[:, None]], 1)); D.append((A, ok))
    X = np.concatenate([A[ok] for A, ok in D]).astype('f8'); Q, n, g = X[:, :3], X[:, 3:6], np.round(X[:, 6]); n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9); c = np.zeros((len(Q), 3)); t = np.zeros(len(Q)); fi = np.zeros(len(Q))
    for i, v in enumerate(vistas(s, p)):
        la = v[0] == 'lado'; sg = np.where(Q[:, 0:1] < 0, -1., 1.) * [1, 0, 0] + [0, 1, 1]; xy, _ = M.camara(v, Q * sg if la else Q); mx, my = xy.astype('f4').T; f = np.maximum((n * sg if la else n) @ v[1], 0) if not la or p != 'zapatos' else np.abs(n[:, 0]); w = (f + .02) ** (6 if la else 4) if not la else np.where(f > .1, (f + .02) ** 6, 1e-9); c += M._lee(G[i][0], mx, my, cv2.INTER_CUBIC) * w[:, None]; fi += M._lee(G[i][2], mx, my, cv2.INTER_LINEAR) * w; t += w
    c = rellena(Q, n, np.clip(c / t[:, None], 0, 255), fi / t, g, cint=Q[:, 1].max() - .075 if p == 'pantalon' else 9, fuera=(np.abs(n[:, 0]) if p == 'zapatos' else n[:, 0] * np.sign(Q[:, 0])) if len(vistas(s, p)) == 3 else None); R = []; k = 0
    for A, ok in D:
        q = np.zeros((*ok.shape, 3), 'f4'); m = int(ok.sum()); q[ok] = c[k:k + m]; k += m; _, et = cv2.distanceTransformWithLabels((~ok).astype('u1'), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(ok); tab = np.zeros((et.max() + 1, 2), int); tab[et[yy, xx]] = np.stack([yy, xx], 1); R.append(np.clip(q[tab[et][..., 0], tab[et][..., 1]], 0, 255).astype('u1'))
    return R
MQ_PISO = {s: min(MQ[s]['zapatos']['p'][1::3]) for s in MQ}; MQ_CAMISA = {s: min(MQ[s]['camisa']['p'][1::3]) for s in MQ}; TAM = {'camiseta': 2240, 'pantalon': 2458, 'zapatos': 1536}
def hace(im, s, p, nom, K):
    print(p, s); im = acomoda(im, s, p); G = prenda(im, s, p); r = {'pantalon': da_pantalon, 'camiseta': da_camiseta, 'zapatos': da_zapatos}[p](s, G); P, Q, U, T, B, meta = r[:6]; N = normales(Q, T, normal(P, T)); tu = tubos(s, P, Q, T, B, r[6]) if len(r) > 6 else None
    u0 = np.maximum(U[T].reshape(-1, 2).min(0) - .012, 0); u1 = np.minimum(U[T].reshape(-1, 2).max(0) + .012, 1); w, h = [int(round((u1[e] - u0[e]) * TAM[p] / 4)) * 4 for e in (0, 1)]; reg = ((P[:, 0] > 0) + 1.) * (P[:, 1] < -.05) if p == 'pantalon' else np.where(B == 1, np.where(P[:, 0] > 0, 1., 2.), 0.); reg = np.zeros(len(P)) if p == 'zapatos' else reg
    capas = [(Q, N, (U - u0) / (u1 - u0), T, w, h, reg)]
    if tu: capas.append((tu['P'], tu['N'], tu['U'], tu['T'], 1536, 768, np.where(tu['P'][:, 0] > 0, 1., 2.)))
    I = pasa(s, p, G, capas); f = f'kit_{nom}_{p}_{s}'; Image.fromarray(I[0]).save(os.path.join(SAL, f + '.webp'), quality=92, method=6); K[f + '.webp'] = [round(float(x), 5) for x in (*u0, *(u1 - u0))]
    bin_ = b''; partes = {}
    def mete(a):
        nonlocal bin_; bin_ += b'\0' * (-len(bin_) % 4); o = len(bin_); bin_ += a.tobytes(); return o
    for q, n in enumerate(PIEZAS[p]): partes[n] = mete(np.round((Q - P)[B == q] * 20000).astype('<i2'))
    meta['d'] = partes
    if p != 'zapatos' and np.abs(Q[:, 1] - P[:, 1]).max() > .03:   # si la tela sube o baja mucho, cada punto pasa a seguir al hueso que ahora le queda al lado
        a = [MQ[s][n] for n in PIEZAS[p]]; Hu = np.concatenate([np.array(m['si']).reshape(-1, 4) for m in a]); V = np.concatenate([np.array(m['sw'], 'f8').reshape(-1, 4) for m in a]); V /= V.sum(1, keepdims=True); nh = len(MQ[s]['huesos']); F = np.zeros((len(P), nh)); [np.add.at(F, (np.arange(len(P)), Hu[:, e]), V[:, e]) for e in range(4)]
        z = np.array([1, 3, 1]); lim = Q.copy(); lim[:, 1] = np.clip(lim[:, 1], P[:, 1].min(), P[:, 1].max()); L = [np.where(P[:, 0] * g >= -.004)[0] for g in (1, -1)]; X = np.zeros_like(F)
        for g, k in zip((1, -1), L): m = Q[:, 0] * g >= 0; X[m] = F[k][cKDTree(P[k] * z).query(lim[m] * z, k=8)[1]].mean(1)
        mz = son(.01, .04, np.abs(Q[:, 1] - P[:, 1]))[:, None] * (1 if p == 'pantalon' else (B == 0)[:, None]); X = F * (1 - mz) + X * mz; o = np.argsort(-X, 1)[:, :4]; v = np.take_along_axis(X, o, 1); v = np.round(v / v.sum(1, keepdims=True) * 255); v[:, 0] = 255 - v[:, 1:].sum(1); meta['w'] = {n: [mete(o[B == q].astype('u1')), mete(v[B == q].astype('u1'))] for q, n in enumerate(PIEZAS[p])}
    if tu:
        x = tu['U'].copy(); x[:, 1] = 1 - x[:, 1]; meta['tubo'] = dict(name='mangaL', mat='manga', nv=len(x), ni=tu['T'].size, o=dict(pos=mete(tu['P'].astype('<f4')), nor=mete(np.round(np.c_[tu['N'], np.zeros(len(x))][:, :3] * 127).astype('i1')), uv=mete(x.astype('<f4')), si=mete(tu['I'].astype('u1')), sw=mete(tu['W'].astype('u1')), idx=mete(tu['T'].astype('<u2')), **{'t_cuerpo-': mete(np.round(tu['R'][:, 0]).astype('<i2')), 't_cuerpo+': mete(np.round(tu['R'][:, 1]).astype('<i2'))})); Image.fromarray(I[1]).save(os.path.join(SAL, f + '_mangas.webp'), quality=92, method=6)
    json.dump(base64.b64encode(bin_).decode(), open(os.path.join(SAL, f + '.json'), 'w')); K[f + '.json'] = meta; print('  ', f, I[0].shape[1::-1], os.path.getsize(os.path.join(SAL, f + '.webp')) // 1024, 'KB; vuelo', len(bin_) // 1024, 'KB')
    q = G[0][1]; ys, xs = np.where(q); c = np.dstack([G[0][0], q * 255.]).astype('u1')[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; i = Image.fromarray(c); i.thumbnail((148, 148), Image.LANCZOS); z = Image.new('RGBA', (160, 160)); z.paste(i, ((160 - i.width) // 2, (160 - i.height) // 2)); z.save(os.path.join(SAL, f'kit_{nom}_ico_{p}.webp'), quality=88)
if __name__ == '__main__':
    if sys.argv[1] == 'moldes':
        for p in ('camiseta', 'pantalon'):
            for s, n in (('h', 'hombre'), ('m', 'mujer')): Image.fromarray(cv2.resize(maniqui(p, s), (1536, 1024), interpolation=cv2.INTER_AREA)).save(os.path.join(M.AQUI, 'moldes', f'maniqui-{p}-{n}.png'))
    else:
        de, nom = sys.argv[1:3]; f = os.path.join(SAL, 'kits.json'); K = json.load(open(f)); aj = json.load(open(os.path.join(de, 'ajustes.json'))); DOS = aj.get('vistas') == 2
        for p in PIEZAS:
            for a in [x for e in ('png', 'jpg', 'jpeg', 'webp') for x in glob.glob(f'{de}/{p}.{e}')][:1]:
                for s in aj['sexos']: hace(np.array(Image.open(a).convert('RGB')), s, p, nom, K)
        json.dump(K, open(f, 'w'), separators=(',', ':'))
