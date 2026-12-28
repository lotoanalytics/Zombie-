"""Botines de caña (tipo Chelsea) pintados sobre la plantilla de pies de cinco lados.
   La forma sale de las siluetas: el perfil de lado da el empeine, el talón y la boca; de frente y de atrás salen los anchos de la caña; desde arriba, el contorno.
   La suela va aparte, con el tacón separado; la orejita de atrás es una tira. La pintura es la imagen misma."""
import os, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.spatial import cKDTree
import molde as M
from vuelo import son
from bajos import agranda, llena
W, HU, HS, HE = 1536, 700, 120, 60; H = HU + HS + HE; ES = 3
def hace(im, aj):
    import tela, pies; B = tela.cuerpo(); D = json.load(open(os.path.join(M.AQUI, 'moldes', 'plantillas-hombre.json' if tela.SX == 'h' else 'plantillas.json')))['pies']; Vv = D['vistas']; f = im.shape[1] / 1536; k = Vv[0]['escala'] * f; zc, y0 = Vv[0]['centro'][2], Vv[0]['centro'][1]; cx = [v['centro_px'][0] * f for v in Vv]; cy = [v['centro_px'][1] * f for v in Vv]; T = aj['bota']
    I = im.astype('f4'); r, g, b = I[..., 0], I[..., 1], I[..., 2]; fon = g - np.maximum(r, b) > 30; fuc = np.minimum(r, b) - g > 50; hay = cv2.morphologyEx((~fon & ~fuc).astype('u1'), cv2.MORPH_OPEN, np.ones((3, 3), 'u1')) > 0
    for q_ in T.get('borra', []): m_ = cv2.fillPoly(np.zeros(im.shape[:2], 'u1'), [np.round(np.array(q_) * 16).astype(np.int32)], 1, shift=4) > 0; hay &= ~m_; fon |= m_   # los lazos sueltos de los cordones no cuentan para la forma
    Zx = lambda i, x: zc + (np.asarray(x, float) - cx[i]) / k * (-1 if i == 0 else 1); Yy = lambda i, y: (cy[i] - np.asarray(y, float)) / k; zz = np.linspace(zc - .17, zc + .18, 1401); dz = zz[1] - zz[0]
    def linea(q, s=.0015): p = np.array(q, float); z, y = Zx(0, p[:, 0]), Yy(0, p[:, 1]); o = np.argsort(z); return gaussian_filter1d(np.interp(zz, z[o], y[o]), s / dz, mode='nearest')
    ev = lambda c, z: np.interp(z, zz, c); YW, RIM = linea(T['vira'], .003), linea(T['boca'], .0012)   # donde el cuero entra en la suela, y la orilla de la boca
    # perfil: por cada altura, hasta dónde llega por delante y por detrás (promedio de los dos lados)
    ys = np.arange(.0, .20, .0005); mi = im.shape[1] // 2
    def ex(i, a, b_, g_): L = []; [L.append((lambda q: (q[0] + a, q[-1] + a + 1) if len(q) > 8 else (np.nan, np.nan))(np.where(hay[int(round(cy[i] - h * k)), a:b_])[0])) for h in g_]; return np.array(L)
    a_, d_ = ex(0, 0, mi - 30, ys), ex(1, mi + 30, im.shape[1], ys); ZF = llena(np.nanmean([Zx(0, a_[:, 0]), Zx(1, d_[:, 1])], 0), 2); ZB = np.nanmean([Zx(0, a_[:, 1]), Zx(1, d_[:, 0])], 0); top = Yy(0, T['boca'][0][1]); ZB[ys > Yy(0, T.get('talon_y', [128, 297])[0])] = np.nan; ZB[(ys < Yy(0, T.get('talon_y', [128, 297])[1]))] = np.nan; ZB = llena(ZB, 4); zfw = Zx(0, T['punta']); ZF = np.where(ys < Yy(0, T.get('punta_y', 303)), zfw, ZF); ZF = gaussian_filter1d(np.minimum.accumulate(ZF), 2)
    fr, es = ex(2, 0, int(cx[2] + 180 * f), ys), ex(3, int(cx[3] - 170 * f), int(cx[3] + 170 * f), ys); WO = np.nanmean([(fr[:, 1] - cx[2]) / k, (cx[3] - es[:, 0]) / k], 0); WI = np.nanmean([(fr[:, 0] - cx[2]) / k, (cx[3] - es[:, 1]) / k], 0); ta = Yy(2, T['talon'][0]); bo = Yy(2, T.get('cana_y', 592))
    for q in (WO, WI): q[(ys < ta) | (ys > bo)] = np.nan
    t1, t0 = [(cx[3] - x) / k for x in T['talon'][1:]]; lo = ys < ta - .012; WO[lo], WI[lo] = t1, t0; WO, WI = llena(WO, 6), llena(WI, 6)
    # contorno desde arriba
    m4 = np.zeros(im.shape[:2], 'u1'); y_, x_ = int(cy[4] - 130 * f), int(cx[4] - 270 * f); m4[y_:, x_:] = ~fon[y_:, x_:]; m4 = cv2.morphologyEx(m4, cv2.MORPH_OPEN, np.ones((5, 5), 'u1')); co = max(cv2.findContours(m4, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0].astype(float); co = np.stack([(cy[4] - co[:, 1]) / k, Zx(4, co[:, 0] + .5)], 1); l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.r_[co, co[:1]], axis=0).T))]; u = np.linspace(0, l[-1], 4000, endpoint=False); co = np.stack([np.interp(u, l, np.r_[co[:, e], co[:1, e]]) for e in (0, 1)], 1); co = np.stack([gaussian_filter1d(co[:, e], 26, mode='wrap') for e in (0, 1)], 1)
    def lados(c):   # x de cada lado en función de z
        ia, ib = c[:, 1].argmax(), c[:, 1].argmin(); c = np.roll(c, -ia, 0); ib = (ib - ia) % len(c); A, Bb = c[:ib + 1], np.r_[c[ib:], c[:1]]; A, Bb = (A, Bb[::-1]) if A[:, 0].mean() > Bb[:, 0].mean() else (Bb[::-1], A); return [np.interp(zz, q[::-1, 1], q[::-1, 0]) for q in (A, Bb)], (c[ib, 1], c[0, 1])
    (XO, XI), (z0, z1) = lados(co); ME = (XO + XI) / 2; print('   largo', round(z1 - z0, 4), 'ancho', round(float((XO - XI).max()), 4), 'alto', round(float(top), 4))
    # hilera por hilera: la mitad de abajo sigue la línea de la suela, la de arriba la boca
    AL = lambda q, z: (lambda b_: b_ + (q - .0) * 1.)(0) ; yb = float(YW.min()); sube = lambda q, z: np.where(q < .055, q + (ev(YW, z) - yb) * np.clip((.055 - q) / (.055 - yb), 0, 1), np.where(q > .095, .095 + (q - .095) * (ev(RIM, z) - .095) / (top - .095), q))
    # el lomo del empeine en función de z
    HZ = np.interp(zz, ZF[::-1] + np.arange(len(ZF)) * 1e-9, ys[::-1]); HZ = np.where(zz > zfw, ev(YW, zfw), HZ)
    q_ = np.linspace(yb, top, 3000); zf_ = np.interp(q_, ys, ZF); paso = np.hypot(np.gradient(zf_), np.gradient(q_)) + .8 * np.gradient(q_); s_ = np.r_[0, np.cumsum(paso[1:])]; qs = np.interp(np.linspace(0, s_[-1], HU), s_, q_)
    hw = W // 2; P = np.zeros((HU, W, 3)); u = np.linspace(0, 1, 1400); za_ = Zx(0, T['cana'])   # frente de la caña hacia abajo
    for r, q in enumerate(qs):
        zb = float(np.interp(q, ys, ZB)); zf = float(np.interp(q, ys, ZF)); z = zb + (zf - zb) * (1 - np.cos(u * np.pi)) / 2; y = sube(q, z); yw = ev(YW, z); hz = np.maximum(ev(HZ, z), yw + .002); s = np.clip((q - yb) / np.maximum(hz - yb, .002), 0, 1); H_ = []
        en = .0024 * son(z0 + .05, z0 + .10, z)   # el cuero nace un poquito adentro de la vira
        zs = min(zf, float(np.interp(q, [yb, .05, .09, top], [za_, za_, np.interp(.09, ys, ZF), zf]))) if q < .09 else zf; c = (zb + zs) / 2; a = (zs - zb) / 2; v = np.clip((z - c) / a, -1, 1); pe = 2.25; el = np.where(np.abs(z - c) < a, (1 - np.abs(v) ** pe) ** (1 / pe), 0); pz = 2.35
        cie = np.sqrt(np.clip(1 - (1 - np.clip((zf - z) / .016, 0, 1)) ** 2, 0, 1)) if q < .05 else 1; re = np.sqrt(np.clip(1 - (1 - np.clip((z - zb) / .030, 0, 1)) ** 2, 0, 1))
        baja = 1 - son(.018, .060, q - yb)   # más arriba, atrás manda la caña
        for sg, X, Wd in ((1, XO, WO), (-1, XI, WI)):
            m = ev(ME, z); me = float(np.interp(c, zz, ME)); wd = float(np.interp(q, ys, Wd)); mw = (float(np.interp(q, ys, WO)) + float(np.interp(q, ys, WI))) / 2; F = np.maximum((ev(X, z) - m) * sg - en, 0) * (1 - s ** pz) ** (1 / pz) * re; F = F * (son(za_ - .03, za_ + .02, z) * (1 - baja) + baja); ca = mw * sg + (wd - mw) * sg * el; F = F + m * sg; C = np.where(el > 0, ca, -9); d = F - C; kk = .007; G = np.where(el > 0, (F + C + np.sqrt(d * d + kk * kk * el)) / 2, F); H_.append(G * sg)
        z_ = z; ml = (H_[0] + H_[1]) / 2
        for n, X in enumerate(H_):   # la columna se reparte por largo, del talón (afuera) a la punta (centro)
            X = X.copy(); ma = ml[-1]; X[-1] = ma; X[0] = ml[0]; l = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(z_)))]; t = np.linspace(0, l[-1], hw); xx, zx, yx = [np.interp(t, l, e) for e in (X, z_, y)]; fila = np.stack([xx, yx, zx], 1); P[r, hw:] = fila[::-1] if n == 0 else P[r, hw:]; P[r, :hw] = fila if n == 1 else P[r, :hw]
    a = P.copy(); P = np.stack([gaussian_filter(P[..., e], (5, 7), mode=('nearest', 'wrap')) for e in range(3)], -1); P[..., 1] = a[..., 1]; w_ = son(0, 14, np.arange(HU))[:, None, None]; P = P * w_ + a * (1 - w_)
    # suela: de la vira al piso, con el tacón separado
    cl = co[np.argsort(-co[:, 1])[:1]]; i0 = co[:, 1].argmin(); c = np.roll(co, -i0, 0); c = c if c[:1000, 0].mean() < c[-1000:, 0].mean() else np.roll(c[::-1], 1, 0); so = c[np.round(np.linspace(0, len(c), W, endpoint=False)).astype(int)]; ce = np.array([ME.mean(), (z0 + z1) / 2])
    pb = np.array(T['piso'], float); zp, yp = Zx(0, pb[:, 0]), Yy(0, pb[:, 1]); o = np.argsort(zp); YB = np.interp(zz, zp[o], yp[o]); vs = np.linspace(0, 1, HS); atr = son(z0 + .05, z0 + .015, so[:, 1]); yt, yb_ = ev(YW, so[:, 1]) + .0012, ev(YB, so[:, 1]); S = np.zeros((HS, W, 3)); S[..., 0], S[..., 2] = so[:, 0], so[:, 1]; S[..., 1] = yt + (yb_ - yt) * vs[:, None]
    n2 = np.stack([np.gradient(so[:, 1]), -np.gradient(so[:, 0])], 1); n2 /= np.linalg.norm(n2, axis=1, keepdims=True); n2 *= np.sign(((so - ce) * n2).sum()); red = .0016 * (son(.12, 0, vs) + son(.9, 1, vs)); S[..., 0] -= n2[:, 0] * red[:, None]; S[..., 2] -= n2[:, 1] * red[:, None]
    def normales(P, dentro): du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; N *= np.sign((N * (P - dentro)).sum()); return N
    N = normales(P, np.array([ME.mean(), .03, zc])); N = np.stack([gaussian_filter(N[..., e], (4, 6), mode=('nearest', 'wrap')) for e in range(3)], -1); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; Ns = np.repeat(np.stack([n2[:, 0], 0 * n2[:, 0], n2[:, 1]], 1)[None], HS, 0)
    # pintura: cada pedazo toma la vista que lo mira de frente
    J = agranda(im, hay)
    if T.get('claro'):   # tenis blanco: la sombra de cada foto se empareja, para que las vistas empaten
        gr = J.mean(2); bl = ((J.max(2) - J.min(2) < 34) & (gr > 95)).astype('f4'); w_ = cv2.GaussianBlur(bl, (0, 0), 26); ni = cv2.GaussianBlur(gr * bl, (0, 0), 26) / (w_ + 1e-3); J = np.where((w_ > .02)[..., None], J * np.clip(T['claro'] / np.maximum(ni, 60), .85, 1.6)[..., None] ** .6, J).clip(0, 250); J = np.where((bl > 0)[..., None], J * .35 + J.mean(2, keepdims=True) * [1., .998, .99] * .65, J)
    toma = lambda i, x, y: cv2.remap(J, (x * ES).astype('f4'), (y * ES).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    def pinta(P, N, suela):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]; zs = np.clip(z, z0 + .0012, z1 - .0012); C = [toma(0, cx[0] - (zs - zc) * k, cy[0] - y * k), toma(1, cx[1] + (zs - zc) * k, cy[1] - y * k), toma(2, cx[2] + x * k, cy[2] - y * k), toma(3, cx[3] - x * k, cy[3] - y * k), toma(4, cx[4] + (zs - zc) * k, cy[4] - x * k)]; nx, ny, nz = N[..., 0], N[..., 1], N[..., 2]; si = np.repeat((np.arange(W) >= hw)[None], len(P), 0).astype(float)
        wt = son(.62, .84, ny) * (not suela); wf = son(.76, .90, nz) * (1 - wt); wb = son(.80, .93, -nz) * (1 - wt); 
        if 'ojales' in T:   # los cordones y la lengüeta se toman de la vista de frente; los ojales, de los lados
            lo_ = np.array(T['ojales'], float); xl = np.interp(cy[0] - y * k, lo_[:, 1], lo_[:, 0]); xs_ = cx[0] - (z - zc) * k; ad = son(4, -4, xs_ - xl) * (cy[0] - y * k < lo_[-1, 1] + 4) * (not suela); wt = np.maximum(wt * son(T['puntera'] + 14, T['puntera'] - 4, xs_), ad * son(322, 310, xs_));   # los de abajo, desde arriba
            wf = np.maximum(wf * (1 - wt), ad * (1 - wt))
            if not suela:   # a cada altura, lo que hay de ojal a ojal en el zapato es lo que hay de ojal a ojal en la foto de frente
                fx = []; ho = np.linspace(.03, .121, 60)
                for s_ in (0, 1):
                    q = (np.abs(ad - .5) < .35) & (si > .5 if s_ else si < .5); yy_, xx_ = y[q], x[q]; o = np.argsort(yy_); b_ = [np.median(xx_[np.abs(yy_ - h_) < .004]) if (np.abs(yy_ - h_) < .004).sum() > 3 else np.nan for h_ in ho]; fx.append(np.interp(y, ho, llena(np.array(b_), 2)))
                pl = [np.interp(cy[2] - y * k, *np.array(T['ojales_frente'][s_], float).T[::-1]) for s_ in (0, 1)]; u_ = (x - fx[0]) / np.maximum(fx[1] - fx[0], .01); C[2] = np.where((ad > .02)[..., None], toma(2, pl[0] + np.clip(u_, 0, 1) * (pl[1] - pl[0]), cy[2] - y * k), C[2])
        re = np.clip(1 - wt - wf - wb, 0, 1); w = np.stack([re * si, re * (1 - si), wf, wb, wt]); w = np.stack([gaussian_filter(q, (4, 9), mode=('nearest', 'wrap')) for q in w]); w /= w.sum(0); t = sum(c * q[..., None] for c, q in zip(C, w)); v = t[..., 1] - np.maximum(t[..., 0], t[..., 2]); t[..., 1] -= np.maximum(v, 0); v = np.minimum(t[..., 0], t[..., 2]) - t[..., 1]; t[..., 0] -= np.maximum(v, 0); t[..., 2] -= np.maximum(v, 0); return t
    # la orilla de la suela en la foto de lado tiene su propia altura: se empata
    tex = np.concatenate([pinta(P, N, 0), pinta(S, Ns, 1), np.zeros((HE, W, 3))])
    # orejita y forro
    e0 = HU + HS; tex[e0:, :hw] = T.get('forro', (17, 15, 14)); tex[e0:, hw:] = tex[e0:, :hw]
    if 'oreja' in T: ox, oy = np.meshgrid(np.linspace(T['oreja'][0], T['oreja'][1], W - hw - 40), np.linspace(T['oreja'][2], T['oreja'][3], HE)); tex[e0:, hw + 40:] = toma(3, ox, oy); tex[e0:, hw:hw + 40] = tex[e0:, hw + 40:hw + 41]
    Pm, Um, Tm, Nm = [], [], [], []; H2 = H; uvd = lambda rr, cc: np.stack(np.meshgrid((np.asarray(cc) + .5) / W, (np.asarray(rr) + .5) / H2), -1)
    def pon(A, U, ref): a, b_ = A.shape[:2]; o = sum(len(q) for q in Pm); t = np.concatenate([np.stack([(i * b_ + np.arange(b_ - 1)) + o for i in range(a - 1)]).ravel()[:, None] + np.array(t) for t in ((0, b_, 1), (1, b_, b_ + 1))]); Q = A.reshape(-1, 3); t_ = t - o; nn = np.cross(Q[t_[:, 1]] - Q[t_[:, 0]], Q[t_[:, 2]] - Q[t_[:, 0]]); t = t if (nn * ref(Q[t_].mean(1))).sum() > 0 else t[:, [0, 2, 1]]; Pm.append(Q); Um.append(U.reshape(-1, 2)); Tm.append(t)
    vu = lambda A: np.concatenate([A, A[:, :1]], 1); cub = lambda U: np.concatenate([U, U[:, -1:]], 1); cs = np.unique(np.round(np.r_[np.linspace(0, hw - 1, 46), hw - 1 - np.array([1, 3, 6, 10, 16]), [2, 5, 10, 17]]).astype(int)); cs = np.r_[cs, (W - 1 - cs)[::-1]]; ru = np.round(np.linspace(0, HU - 1, 44)).astype(int); ejeP = np.array([ME.mean(), .03, zc])
    A0 = P[0][cs] * 1.; A0[:, 1] -= .006; A0[:, [0, 2]] += (ce - A0[:, [0, 2]]) / np.linalg.norm(ce - A0[:, [0, 2]], axis=1, keepdims=True) * .0045; pon(vu(np.concatenate([A0[None], P[np.ix_(ru, cs)]])), cub(np.concatenate([uvd([0], cs), uvd(ru, cs)])), lambda c: c - [ejeP[0], .02, zc])
    zc_ = Zx(0, T.get('tacon', 330)); cs2 = list(np.unique(np.round(np.linspace(0, W - 1, 92)).astype(int)))   # columnas extra donde empieza el tacón, para que el escalón quede derecho
    for sg in (0, 1): h_ = np.arange(W // 2) if sg == 0 else np.arange(W // 2, W); j = h_[np.abs(so[h_, 1] - zc_).argmin()]; cs2 += [j - 2, j - 1, j, j + 1, j + 2]
    cs2 = np.unique(np.clip(cs2, 0, W - 1)); rs = np.round(np.linspace(0, HS - 1, 7)).astype(int); SA = S[np.ix_(rs, cs2)]; ins = SA[:1].copy(); ins[..., [0, 2]] = ins[..., [0, 2]] * .93 + ce * .07; ins[..., 1] += .0006; pon(vu(np.concatenate([ins, SA])), cub(np.concatenate([uvd([HU + 3], cs2), uvd(rs + HU, cs2)])), lambda c: c - [ce[0], c[:, 1].mean(), ce[1]])
    q = S[-1]; zt = np.sort(np.r_[np.linspace(q[:, 2].min() + 1e-4, q[:, 2].max() - 1e-4, 40), zc_ - .0004, zc_ + .0004]); lado = lambda h_: (lambda o: [np.interp(zt, q[h_][o, 2], q[h_][o, e]) for e in (0, 1)])(np.argsort(q[h_, 2])); a, b_ = lado(np.arange(W // 2)), lado(np.arange(W // 2, W)); A = np.stack([np.stack([a[0] * (1 - e) + b_[0] * e, a[1] * (1 - e) + b_[1] * e, zt], 1) for e in (0, .5, 1)]); pon(A, np.full((*A.shape[:2], 2), 0) + [(.2), (HU + HS - 4) / H2], lambda c: np.array([0, -1., 0]))
    bo = P[-1][cs]; ej = np.array([bo[:, 0].mean(), 0, (bo[:, 2].min() + bo[:, 2].max()) / 2]); di = ej - bo * [1, 0, 1]; di /= np.linalg.norm(di, axis=1, keepdims=True); lb = np.stack([bo + di * a_ + [0, h_, 0] for a_, h_ in ((0, 0), (.0012, .0007), (.0026, -.0006), (.0032, -.008), (.0040, -.045))]); ul = np.stack([np.stack([(cs + .5) / W, np.full(len(cs), (HU - 5) / H2)], 1), np.stack([(cs + .5) / W, np.full(len(cs), (HU - 9) / H2)], 1), *[np.stack([np.full(len(cs), .2), np.full(len(cs), (e0 + 30) / H2)], 1)] * 3]); pon(vu(lb), cub(ul), lambda c: (c * [1, 0, 1] - ej) * -1 + [0, .01, 0])
    if 'tira' in T:
        tr = np.array(T['tira'], float); tz, ty = Zx(0, tr[:, 0]), Yy(0, tr[:, 1]); l = np.r_[0, np.cumsum(np.hypot(np.diff(tz), np.diff(ty)))]; t = np.linspace(0, l[-1], 22); tz, ty = np.interp(t, l, tz), np.interp(t, l, ty); an = [(cx[3] - x) / k for x in T['oreja'][:2]]; A = np.stack([np.stack([np.full(22, x), ty, tz], 1) for x in np.linspace(an[0], an[1], 4)], 1); tt = 1 - np.abs(np.linspace(-1, 1, 22)); U = np.stack(np.broadcast_arrays(((hw + 44 + np.linspace(0, W - hw - 50, 4)) / W)[None], (e0 + 3 + (1 - tt[:, None]) * (HE - 8)) / H2), -1); pon(A, U, lambda c: c * 0 + [0, 0, -1.] * np.sign(tz.mean() - c[:, 2:3]))
        cz, cy_ = tz[4:-4].mean(), ty[4:-4].mean(); gr_ = np.minimum(1, .0022 / np.maximum(np.hypot(tz - cz, ty - cy_), .001)); iz, iy = tz + (cz - tz) * gr_, ty + (cy_ - ty) * gr_   # el grueso de la tira
        for x in an: A = np.stack([np.stack([np.full(22, x), ty, tz], 1), np.stack([np.full(22, x), iy, iz], 1)], 1); pon(A, np.full((22, 2, 2), 0) + [(hw + 60) / W, (e0 + 40) / H2], lambda c, x=x: c * 0 + [np.sign(x - np.mean(an)), 0, 0])
        A = np.stack([np.stack([np.full(22, x), iy, iz], 1) for x in an], 1); pon(A, np.full((22, 2, 2), 0) + [(hw + 60) / W, (e0 + 40) / H2], lambda c: np.stack([0 * c[:, 0], cy_ - c[:, 1], cz - c[:, 2]], 1))
    P1, U1, T1 = np.concatenate(Pm), np.concatenate(Um), np.concatenate(Tm); gi = D['giro']; c_, s_ = np.cos(gi), np.sin(gi); gira = lambda q: np.stack([q[:, 0] * c_ + q[:, 2] * s_ + D['eje'][0], q[:, 1] + y0, -q[:, 0] * s_ + q[:, 2] * c_ + D['eje'][1]], 1); P1 = gira(P1)
    gr = np.concatenate([np.full(len(q), n) for n, q in enumerate(Pm)]); _, iv = np.unique(np.c_[np.round(P1 * 2e4).astype(int), gr], axis=0, return_inverse=True); iv = iv.ravel(); fn = np.cross(P1[T1[:, 1]] - P1[T1[:, 0]], P1[T1[:, 2]] - P1[T1[:, 0]]); An = np.zeros((iv.max() + 1, 3)); [np.add.at(An, iv[T1[:, e]], fn) for e in range(3)]; N1 = An[iv]; N1 /= np.linalg.norm(N1, axis=1, keepdims=True) + 1e-12
    es_ = np.array([-1, 1, 1]); P2 = np.concatenate([P1, P1 * es_]); T2 = np.concatenate([T1, T1[:, [0, 2, 1]] + len(P1)]); L = [P2]
    for a_ in (B.W, B.R['cuerpo-'], B.R['cuerpo+'], B.bra): d, jj = cKDTree(B.V).query(P2, k=8); q = 1 / (d + .004); q /= q.sum(1, keepdims=True); L.append((a_[jj] * (q[..., None] if a_.ndim > 1 else q)).sum(1))
    pie = [tela.K_['foot.L'], tela.K_['foot.R']]; F = np.zeros_like(L[1]); F[P2[:, 0] > 0, pie[0]] = 1; F[P2[:, 0] <= 0, pie[1]] = 1; kk = son(y0 + .135, y0 + .095, P2[:, 1])[:, None]; L[1] = L[1] * (1 - kk) + F * kk; pies.CANA = gira(P[-1]); pies.HM, pies.H = 1, H
    print(f'   bota: {len(P2)} puntos, {len(T2)} triángulos'); return P2, np.concatenate([N1, N1 * es_]), T2, L, np.concatenate([U1, U1]), tex.clip(0, 255).astype('u1'), -.8
