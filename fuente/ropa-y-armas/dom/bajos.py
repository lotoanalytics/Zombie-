"""Tenis bajos pintados sobre la plantilla de pies (cinco lados). Se trazan a mano sobre la imagen cuatro líneas (filo de la suela, orilla de los ojales,
   lengüeta y cuello, y el borde visto desde arriba) y con ellas se arma el zapato rebanada por rebanada: así la vista de arriba y la de lado empatan solas.
   La pintura es la imagen misma. Aparte sale una máscara que dice qué parte es cuero, para poder cambiarle el color en el juego."""
import os, json, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
import molde as M
from vuelo import son
W, HS, HU, HM = 1536, 96, 416, 256; HZ = HS + HU; H = HZ + HM; hw = W // 2; ES = 3
def llena(a, s): i = np.arange(len(a)); ok = ~np.isnan(a); return gaussian_filter1d(np.interp(i, i[ok], a[ok]), s, mode='nearest')
def agranda(im, hay):
    """La imagen tres veces más grande, sin escalones de píxel, y con el color de la orilla extendido hacia afuera."""
    e = cv2.erode(hay.astype('u1'), np.ones((3, 3), 'u1')); d, lab = cv2.distanceTransformWithLabels(1 - e, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.where(e); t = np.zeros((lab.max() + 1, 2), int); t[lab[yy, xx]] = np.stack([yy, xx], 1); J = im.astype('f4')[t[lab][..., 0], t[lab][..., 1]]; J = cv2.resize(J, None, fx=ES, fy=ES, interpolation=cv2.INTER_LANCZOS4).clip(0, 255)
    l = cv2.GaussianBlur(J, (0, 0), 1.4); l = cv2.bilateralFilter(l, 9, 18, 4); k = np.ones((7, 7), 'u1'); a, b = cv2.dilate(l, k), cv2.erode(l, k); g = np.clip(l + (l - cv2.GaussianBlur(l, (0, 0), 3)) * 1.8, b, a); return (g + np.clip(J - l, -20, 20) * .8).clip(0, 255)
def hace(im, aj):
    import tela; B = tela.cuerpo(); D = json.load(open(os.path.join(M.AQUI, 'moldes', 'plantillas.json' if tela.SX == 'm' else 'plantillas-hombre.json')))['pies']; Vv = D['vistas']; f = im.shape[1] / 1536; k = Vv[0]['escala'] * f; zc, y0 = Vv[0]['centro'][2], Vv[0]['centro'][1]; cx = [v['centro_px'][0] * f for v in Vv]; cy = [v['centro_px'][1] * f for v in Vv]
    I = im.astype('f4'); r, g, b = I[..., 0], I[..., 1], I[..., 2]; fon = g - np.maximum(r, b) > 30; fuc = np.minimum(r, b) - g > 50; hay = cv2.morphologyEx((~fon & ~fuc).astype('u1'), cv2.MORPH_OPEN, np.ones((3, 3), 'u1')) > 0; mitad = im.shape[1] // 2; TR = aj['trazos']
    Zx = lambda i, x: zc + (x - cx[i]) / k * (-1 if i == 0 else 1); Yy = lambda i, y: (cy[i] - y) / k
    # líneas trazadas, en metros y en función de z
    def curva(i, pts, s=.0035):
        p = np.array(pts, float); z, y = Zx(i, p[:, 0]), Yy(i, p[:, 1]); o = np.argsort(z); z, y = z[o], y[o]; return z, y
    zz = np.linspace(zc - .16, zc + .17, 1600); dz = zz[1] - zz[0]; ev = lambda c, z: np.interp(z, zz, c)
    def en(c, s=.002): z, y = c; o = np.r_[True, np.diff(z) > 1e-6]; return gaussian_filter1d(np.where(zz < z[0], y[0], np.where(zz > z[-1], y[-1], PchipInterpolator(z[o], y[o])(np.clip(zz, z[0], z[-1])))), s / dz, mode='nearest')
    ys_ = [en(curva(i, TR['suela'][i])) for i in (0, 1)]; ye_ = [en(curva(i, TR['ojal'][i])) for i in (0, 1)]; rim = [en(curva(i, TR['cuello'][i]), .0012) for i in (0, 1)]
    # siluetas de lado: por debajo la suela, por arriba el empeine
    def perf(i):
        a, b_ = (0, mitad - 30) if i == 0 else (mitad + 30, im.shape[1]); t, u, zs = [], [], []
        for x in range(a, b_):
            q = np.where(hay[: int(cy[i]) + 12, x])[0]
            if len(q) > 6: zs.append(Zx(i, x + .5)); t.append(Yy(i, q[0])); u.append(Yy(i, q[-1] + 1))
        o = np.argsort(zs); zs, t, u = np.array(zs)[o], np.array(t)[o], np.array(u)[o]; return zs, t, u
    pf = [perf(i) for i in (0, 1)]; zt = np.mean([Zx(i, TR['lengua'][i][0]) for i in (0, 1)]); ar = [gaussian_filter1d(np.interp(zz, p[0], p[1]), .0012 / dz) for p in pf]; ba = [gaussian_filter1d(np.interp(zz, p[0], p[2]), .002 / dz) for p in pf]; top = [np.where(zz > zt, a, c) for a, c in zip(ar, rim)]; top = [gaussian_filter1d(t, .0010 / dz) for t in top]
    YS, YE, TO, YB = [np.mean(q, 0) for q in (ys_, ye_, top, ba)]; YB = np.minimum(YB, YS - .012); pz = [max(p[0].max() for p in pf), min(p[0].min() for p in pf)]; ia, ib = np.searchsorted(zz, [pz[0] - .034, pz[1] + .022]); YB[ia:] = np.minimum(YB[ia:], YB[ia] + .0035 * son(0, .034, zz[ia:] - zz[ia])); YB[:ib] = np.minimum(YB[:ib], YB[ib] + .0012)   # la esquina redonda de la foto es de la punta, no de toda la suela
    if aj.get('oro'): ia, ib = np.searchsorted(zz, [pz[0] - .003, pz[1] + .003]); YB[ia:], YB[:ib] = YB[ia], YB[ib]   # sin la muesca en el puro medio de la punta y del talón
    # talón: cuánto se mete hacia adelante según la altura
    ha = np.linspace(.0, .13, 261); tl = []
    for i in (0, 1):
        L = []
        for h in ha: q = np.where(hay[int(round(cy[i] - h * k)), (0 if i == 0 else mitad + 30):(mitad - 30 if i == 0 else None)])[0]; L.append(np.nan if len(q) < 9 else Zx(i, q[-1] + 1 if i == 0 else q[0] + mitad + 30))
        tl.append(llena(np.array(L), 3))
    tl = np.mean(tl, 0); hr = min(ev(TO, Zx(4, TR['borde'][0][0][0])), .118); z00 = np.interp(.018, ha, tl); lean = lambda y: (np.interp(np.minimum(y, hr), ha, tl) - z00) * LE[0]; LE = [1.]
    # desde arriba: contorno de la suela, borde del cuello, orilla de los ojales y línea del medio
    m4 = np.zeros_like(hay); m4[int(cy[4] - 130 * f):int(cy[4] + 130 * f), int(cx[4] - 270 * f):] = ~fon[int(cy[4] - 130 * f):int(cy[4] + 130 * f), int(cx[4] - 270 * f):]; q = np.where(cv2.morphologyEx(m4.astype('u1'), cv2.MORPH_OPEN, np.ones((5, 5), 'u1')).any(0))[0]; z0, z1 = Zx(4, q[0]), Zx(4, q[-1] + 1); xo = np.full(len(zz), np.nan); xi = xo.copy()
    for n, z in enumerate(zz):
        c = int(cx[4] + (z - zc) * k)
        if q[0] <= c <= q[-1]: w = np.where(m4[:, c])[0]; xo[n], xi[n] = Yy(4, w[0]), Yy(4, w[-1] + 1)
    te = TR.get('talon_entra', .0032); LE[0] = (Zx(4, TR['borde'][0][0][0]) + .0002 - z0 - te) / lean(hr); print('   el talón entra', round(float(lean(hr) * 1000), 1), 'mm')   # el borde de atrás cae donde lo enseña la vista de arriba
    xi_ = xi.copy(); xo, xi = llena(xo, 6), llena(xi, 6)
    # las puntas cierran redondas
    cen = (xo + xi) / 2; print('   largo', round(z1 - z0, 4), 'ancho', round(float((xo - xi).max()), 4)); 
    def cie(z, a, c): r_ = .005; u = np.clip(np.minimum(z - z0, z1 - z) / r_, 0, 1); return c + (a - c) * np.sqrt(1 - (1 - u) ** 2) 
    rb = [en(curva(4, [p for p in TR['borde'][s]]), .0006) for s in (0, 1)]; oj = [en(curva(4, TR['ojal_arriba'][s]), .002) for s in (0, 1)]; ME = en(curva(4, TR['medio']), .004); zf0, zf1 = [Zx(4, x) for x in TR['ojal_frente']]; za0, za1 = [Zx(4, x) for x in TR['ojal_atras']]; zl = Zx(4, TR['borde'][0][-1][0])
    # columnas: las dos caras usan las mismas rebanadas
    u = np.linspace(0, 1, 4000); zq = z0 + (z1 - z0) * (1 - np.cos(u * np.pi)) / 2; per = np.r_[0, np.cumsum(np.hypot(np.diff(zq), np.diff(cie(zq, ev(xo, zq), ev(cen, zq)))))]; zb = np.interp(np.linspace(0, per[-1], hw), per, zq)
    P = np.zeros((HZ, W, 3)); EO = np.zeros(W); ZM = np.zeros(W); FI = np.zeros((HZ, W)); YG = np.zeros((4, W))
    for c in range(W):
        s = 1 if c >= hw else 0; j = W - 1 - c if s else c; z = zb[j]; sg = 1 if s else -1; xb = float(cie(z, ev(xo if s else xi, z), ev(cen, z))); y_s, y_b = float(ev(YS, z)), float(ev(YB, z)); cn = float(ev(cen, z)); v = np.linspace(0, 1, HS); ro = 1 - .0035 / max(abs(xb - cn), .012) * (son(.12, 0, v) + .5 * son(.93, 1, v)); yy = y_b + (y_s - y_b) * v; ro = ro - (son(.55, 1, v) * .0045 / max(z1 - z0, .1) * 2 * son(z1 - .03, z1 - .004, z) if aj.get('oro') else 0); P[:HS, c] = np.stack([cn + (xb - cn) * ro, yy, zc + (z - zc) * (1 - .012 * son(.12, 0, v) - (.026 * son(.62, 1, v) * son(z1 - .04, z1 - .004, z) if aj.get('oro') else 0))], 1)
        zi = z0 + te + (z - z0) / (z1 - z0) * (z1 - z0 - te - .003); xb2 = float(ev(cen, zi) + (xb - cn) * (1 - .0030 / max(abs(xb - cn), .0045) if abs(xb - cn) > .0045 else .33)); fa = son(z0 + .085, z0 + .004, zi); zm = zi + lean(hr) * fa; T_ = max(float(ev(TO, zm)), y_s + .0015); al = T_ - y_s; cerrado = zm >= zt; xr = float(ev(ME, zm)) if cerrado else float(ev(rb[0 if s else 1], zm)); lz = float(son(zt - .001, zt - .014, zm)); 
        if not cerrado: a_ = np.sqrt(np.clip((zt - zm) / .017, 0, 1)); mr = float(ev(ME, zt)); xr = mr + (float(ev(rb[0 if s else 1], min(zm, zt - .017))) - mr) * a_ if zm > zt - .017 else xr
        # punto por donde pasa la orilla de los ojales; en la punta y en el talón, una curva normal
        xe, ye = float(ev(oj[0 if s else 1], zm)), float(ev(YE, zm)); ye = min(max(ye, y_s + .1 * al), y_s + .93 * al); kf, kt = son(zf1, zf0, zm), son(za0, za1, zm); q_ = kf * kt; m0 = float(ev(ME, zm)); gx, gy = (m0 + (xb2 - m0) * .84, y_s + al * .56) if zm > zf0 - .02 else (xb2 + (xr - xb2) * .30, y_s + al * .52); xe, ye = xe * q_ + gx * (1 - q_), ye * q_ + gy * (1 - q_)
        pts = [(xb2, y_s - .0004), (xb2 + (xe - xb2) * .10, y_s + (ye - y_s) * .42), (xe, ye)]; pts += [(xe + (xr - xe) * .48, ye + (T_ - ye) * (.76 if cerrado else .76 * (1 - lz) + .52 * lz)), (xr, T_)]; pts = np.array(pts); l = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T) + 1e-6)]; tt = np.linspace(0, l[-1], 160); X, Y = PchipInterpolator(l, pts[:, 0])(tt), PchipInterpolator(l, pts[:, 1])(tt); l2 = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]; tv = np.linspace(0, l2[-1], HU); X, Y = np.interp(tv, l2, X), np.interp(tv, l2, Y); P[HS:, c] = np.stack([X, Y, zi + lean(Y) * fa], 1); EO[c] = HS + HU * np.interp(ye, Y, np.linspace(0, 1, HU)); ZM[c] = zm; YG[:, c] = y_b, y_s, ye, T_
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; ce = np.array([cen.mean(), .03, zc]); N *= np.sign((N[HS // 2] * (P[HS // 2] - ce)).sum()); Ns = np.stack([np.concatenate([gaussian_filter(N[a:b_, :, c], (5, 9), mode=('nearest', 'wrap')) for a, b_ in ((0, HS), (HS, HZ))]) for c in range(3)], -1); Ns /= np.linalg.norm(Ns, axis=2, keepdims=True) + 1e-9
    # pintura
    J = agranda(im, hay & (np.minimum(r, b) - g < 9)) if aj.get('oro') else agranda(im, hay | fuc)
    if aj.get('todo') or aj.get('oro'):   # tenis de un solo color: cada foto trae su propia sombra en la orilla; se emparejan para que no se vean las uniones
        gr = J.mean(2); bl = ((J.max(2) - J.min(2) < 34) & (gr > 95)).astype('f4'); ni = cv2.GaussianBlur(gr * bl, (0, 0), 22) / (cv2.GaussianBlur(bl, (0, 0), 22) + 1e-3); kj = np.where(cv2.GaussianBlur(bl, (0, 0), 22) > .02, np.clip(224 / np.maximum(ni, 60), .85, 1.5) ** .8, 1); kj = 1 + (kj - 1) * (cv2.GaussianBlur(bl, (0, 0), 3) if aj.get('oro') else 1); J = (J * kj[..., None]).clip(0, 250)
    toma = lambda i, qx, qy: cv2.remap(J, (qx * ES).astype('f4'), (qy * ES).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); x, y, z = P[..., 0], P[..., 1], P[..., 2]; C = []
    for i in (0, 1):   # cada vista de lado tiene sus líneas a su altura: se empatan con las del zapato
        q = np.zeros((HZ, W)); kn = [np.interp(ZM if n > 1 else z[0], zz, a) for n, a in enumerate((ba[i], ys_[i], ye_[i], top[i]))]
        for c in range(W):
            a = YG[:, c].copy(); b_ = np.array([kn[0][c] + (.0020 if aj.get('oro') else 0), kn[1][c], a[2] + (kn[2][c] - ev(YE, ZM[c])), kn[3][c]]); a = np.maximum.accumulate(a + np.arange(4) * 1e-5); q[:, c] = np.interp(y[:, c], a, b_)
        zs = np.clip(z, z0 + .0012, z1 - .0012); C.append(toma(i, cx[i] + (zs - zc) * k * (-1 if i == 0 else 1), cy[i] - np.clip(q, None, None) * k))
    J4 = J.copy(); hu = np.zeros(J.shape[:2], 'u1'); [cv2.fillPoly(hu, [np.round(np.array(p) * ES).astype(int)], 1) for p in TR['sombras']]; hu = hu & (J.mean(2) < TR.get('umbral', 196)) & ~((J[..., 2] - J[..., 0] > 12) & (J.mean(2) < 110)); hu = cv2.dilate(hu.astype('u1'), np.ones((9, 9), 'u1')); y_, x_ = int((cy[4] - 130 * f) * ES), int((cx[4] - 270 * f) * ES); J4[y_:, x_:] = cv2.inpaint(J4[y_:, x_:].astype('u1'), hu[y_:, x_:], 9, cv2.INPAINT_TELEA)   # el huequito oscuro al lado de la lengüeta no es cuero
    bl = ((J4.max(2) - J4.min(2) < 30) & (J4.min(2) > 95)).astype('f4'); lu = J4.mean(2) * bl; J4 = J4 * (1 - bl[..., None]) + J4.mean(2, keepdims=True) * [.997, 1., 1.008] * bl[..., None]; a_, b_ = cv2.GaussianBlur(lu, (0, 0), 16), cv2.GaussianBlur(bl, (0, 0), 16); ni = a_ / (b_ + 1e-3); J4 = np.where((b_ > .05)[..., None], J4 * (1 + (np.clip(229 / np.maximum(ni, 60), .9, 1.7) - 1) * bl)[..., None], J4).clip(0, 252)   # la foto de arriba trae la sombra del costado de adentro: se empareja
    yd = np.interp(y, [0, *TR['atras'][0]], [0, *TR['atras'][1]]); yf = np.clip((y - YG[0]) / (YG[1] - YG[0]), 0, 1) * (TR['frente'] - TR.get('frente0', .003)) + TR.get('frente0', .003) + np.maximum(y - YG[1], 0); nzc = gaussian_filter1d(N[HS // 2, :, 2], 6, mode='wrap')[None]
    C += [toma(2, cx[2] + x * k, cy[2] - yf * k), toma(3, cx[3] - x * k, cy[3] - yd * k), cv2.remap(J4.astype('f4'), ((cx[4] + (z - zc) * k) * ES).astype('f4'), ((cy[4] - x * k) * ES).astype('f4'), cv2.INTER_CUBIC)]; nx, ny, nz = Ns[..., 0], Ns[..., 1], Ns[..., 2]; fil = np.arange(HZ)[:, None]; cu = fil >= HS
    lace = cu * son(-2, 3, fil - EO[None] - np.where(np.arange(W) >= hw, 7, 17)[None]) * son(zf1 + .001, zf0 - .001, ZM)[None] * son(za0 - .001, za1 + .001, ZM)[None]; frente = cu * son(zf0 - .004, zf0 + .004, ZM)[None]
    si = np.where(np.arange(W) >= hw, 1., 0.)[None] * np.ones((HZ, 1)); wt = np.clip(lace + frente * son(.45, .72, ny), 0, 1); wf = son(.74, .84, nzc) * np.where(cu, son(.008, .004, y - YG[1]), 1 - wt); wb = son(.80, .92, -nzc) * (1 - wt); wt = wt * (1 - wf); re = np.clip(1 - wt - wf - wb, 0, 1); w = np.stack([re * si, re * (1 - si), wf, wb, wt]); w = np.stack([gaussian_filter(q, (1.2, 13 if aj.get('todo') or aj.get('oro') else 2.5), mode=('nearest', 'wrap')) for q in w]); w /= w.sum(0); tex = sum(c * q[..., None] for c, q in zip(C, w))
    v = tex[..., 1] - np.maximum(tex[..., 0], tex[..., 2]); tex[..., 1] -= np.maximum(v, 0); tex = tex * .97; tex = np.repeat(tex.mean(2, keepdims=True), 3, 2) if aj.get('todo') else tex   # sin el verde del fondo en las orillas
    if aj.get('oro'):   # tenis blanco con detalles dorados: lo blanco queda blanco limpio y lo dorado, tal cual
        zu = np.interp(np.clip((y - YG[1]) / np.maximum(YG[3] - YG[1], .004), 0, 1), [0, 1], [Zx(4, x_) for x_ in TR['puntera']]); lp = cu * son(-.0012, .0022, ZM[None] - zu); lp = gaussian_filter(lp, 1.5); tex = tex * (1 - lp[..., None]) + 224 * lp[..., None]   # la puntera es cuero liso, sin la sombra que trae cada foto
        tx, ty = cx[4] + (z - zc) * k, cy[4] - x * k; ot = np.zeros((HZ, W))
        for ox, oy in TR['ojetes']: ot = np.maximum(ot, son(8.5, 7, np.hypot(tx - ox, (ty - oy) * 1.15)) * cu * (fil > EO[None] - 8) * (lace > .5))
        mc = np.zeros((im.shape[0] * 6, im.shape[1] * 6), 'u1')   # los cordones, trazados sobre la vista de arriba: se quedan blancos en todos los colores
        for p_ in TR['cordones']:
            p_ = np.array(p_, float); [cv2.circle(mc, (int((u_[0]) * 96), int((u_[1]) * 96)), int(u_[2] * 48), 1, -1, cv2.LINE_8, 4) for a_, b_ in zip(p_[:-1], p_[1:]) for u_ in a_ + (b_ - a_) * np.linspace(0, 1, 24)[:, None]]
        lc = cv2.remap(mc.astype('f4'), (tx * 6).astype('f4'), (ty * 6).astype('f4'), cv2.INTER_LINEAR) * cu * son(.3, .6, lace)
        lm = tex.mean(2); ot = gaussian_filter(ot * son(205, 175, lm), .7); tex = tex * (1 - ot[..., None]) + (np.clip(lm * 1.22 + 14, 0, 225)[..., None] * [1.09, .98, .80]) * ot[..., None]
        gd = tex[..., 0] - tex[..., 2]; g_ = cv2.morphologyEx((np.concatenate([gd[:, -200:], gd, gd[:, :200]], 1) > 12).astype('u1'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))); g_ = cv2.erode(cv2.morphologyEx(g_, cv2.MORPH_OPEN, np.ones((45, 45), 'u1')), np.ones((13, 13), 'u1'), borderValue=1)[:, 200:-200].astype('f4'); g_ = gaussian_filter(g_, 3)[..., None]; tex = tex * (1 - g_) + np.stack([gaussian_filter(tex[..., e], (5, 10), mode=('nearest', 'wrap')) for e in range(3)], -1) * g_   # el talón dorado, sin manchas donde se juntan las fotos
        ri = (son(HZ - 9, HZ - 5, fil) * (ZM < zt - .001)[None])[..., None]; tex = tex * (1 - ri) + 230 * ri   # el filo blanco del cuello
        mo = np.minimum(tex[..., 0], tex[..., 2]) - tex[..., 1]; tex[..., 0] -= np.maximum(mo, 0); tex[..., 2] -= np.maximum(mo, 0); oro = son(8, 17, gaussian_filter(tex[..., 0] - tex[..., 2], 1.5)); ct = np.concatenate([oro[:, -200:], oro, oro[:, :200]], 1); gr_ = cv2.morphologyEx((ct > .5).astype('u1'), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (61, 61))); gr_ = cv2.morphologyEx(gr_, cv2.MORPH_OPEN, np.ones((45, 45), 'u1')); oro = np.maximum(np.maximum(oro * (gr_[:, 200:-200] > 0), gaussian_filter(gr_[:, 200:-200].astype('f4'), 1)), ot); tex = tex * oro[..., None] + tex.mean(2, keepdims=True) * [1.002, 1., .996] * (1 - oro[..., None])
    if os.environ.get('VER'): [cv2.imwrite(f'/tmp/k/v{n}.jpg', c[..., ::-1].clip(0, 255)) for n, c in enumerate(C + [tex])]; np.save('/tmp/k/P.npy', P)
    # qué es cuero blanco: lo que se tiñe
    s_ = tex.max(2) - tex.min(2); lu = tex.min(2); os_ = ((s_ > 26) | (lu < 120)).astype('u1'); os_ = cv2.morphologyEx(os_, cv2.MORPH_OPEN, np.ones((3, 3), 'u1')); os_ = cv2.dilate(os_, np.ones((5, 5), 'u1')); cue = cu * (1 - cu * son(-2, 2, fil - EO[None]) * (ZM < zf0)[None] * (ZM > za1)[None]) * (1 - os_); pc = TR['cuero_no']
    for i, po in pc:   # pedazos que se quedan como en la foto (estampado, cordones)
        m = np.zeros(im.shape[:2], 'u1'); cv2.fillPoly(m, [np.round(np.array(po) * 4).astype(int)], 1, shift=2); m = cv2.GaussianBlur(cv2.resize(m.astype('f4'), None, fx=ES, fy=ES), (0, 0), 1.2)
        qx, qy = (cx[i] + (z - zc) * k * (-1 if i == 0 else 1), cy[i] - y * k) if i < 2 else (cx[4] + (z - zc) * k, cy[4] - x * k); v = cv2.remap(m, (qx * ES).astype('f4'), (qy * ES).astype('f4'), 1); v = v * np.where(ZM[None] < zf0 + .004, son(-1.5, 1.5, fil - EO[None]), 1) if i == 4 else v; cue = cue * (1 - v * (si if i == 0 else 1 - si if i == 1 else 1))
    cue = gaussian_filter(cue.astype('f4'), .8)
    if aj.get('todo'): cue[:] = 1   # el tenis entero cambia de color
    if aj.get('oro'): cue = cu * (1 - gaussian_filter(np.maximum(oro, cv2.dilate((oro > .5).astype('f4'), np.ones((5, 5), 'u1'))), .8)) * (1 - gaussian_filter(lc, .8))   # cambia de color todo el cuero; la suela y los cordones quedan blancos y lo dorado, dorado
    pata = aj.get('descalzo')
    # media: tubo por dentro
    ar_ = zb[None]; alto = np.mean([Yy(i, TR['media'][i]) for i in (0, 1)]) if not pata else float(YG[3].max()) + .03; ys = np.arange(.05, .19, 1 / k); lados = {}
    def ancho(i, a, b_): L = []; [L.append((lambda q: (q[0] + a, q[-1] + a + 1) if len(q) > 8 else (np.nan, np.nan))(np.where(hay[int(round(cy[i] - h * k)), a:b_])[0])) for h in ys]; return np.array(L)
    a_, d_, fr, es = ancho(0, 0, mitad - 30), ancho(1, mitad + 30, im.shape[1]), ancho(2, 0, int(cx[2] + 180 * f)), ancho(3, int(cx[3] - 170 * f), int(cx[3] + 170 * f)); hb = float(YG[3].max()) + .006; ht = alto - .006; at = lambda q: (lambda e: (lambda h: np.interp(np.clip(h, hb, ht), ys, e)))(llena(q, 2)); Z0, Z1, FO, FI_ = at(np.nanmean([Zx(0, a_[:, 1]), Zx(1, d_[:, 0])], 0)), at(np.nanmean([Zx(0, a_[:, 0]), Zx(1, d_[:, 1])], 0)), at(np.nanmean([(fr[:, 1] - cx[2]) / k, (cx[3] - es[:, 0]) / k], 0)), at(np.nanmean([(fr[:, 0] - cx[2]) / k, (cx[3] - es[:, 1]) / k], 0))
    am = np.linspace(-np.pi, np.pi, W); Ym = np.linspace(.045, alto, HM)[:, None] * np.ones((1, W)); PM = np.stack([(FO(Ym) + FI_(Ym)) / 2 + (FO(Ym) - FI_(Ym)) / 2 * np.sin(am), Ym, (Z0(Ym) + Z1(Ym)) / 2 + (Z1(Ym) - Z0(Ym)) / 2 * np.cos(am)], -1)
    ab = ZM < zt; R_ = P[-1][ab]; ej = np.array([R_[:, 0].mean(), 0, (R_[:, 2].min() + R_[:, 2].max()) / 2]); fr_ = R_ - ej; an = np.arctan2(fr_[:, 0], fr_[:, 2]); o_ = np.argsort(an); rd = np.hypot(fr_[:, 0], fr_[:, 2]); dm = PM - ej; a2 = np.arctan2(dm[..., 0], dm[..., 2]); rm = np.hypot(dm[..., 0], dm[..., 2]); lim = np.interp(a2, an[o_], rd[o_], period=2 * np.pi); yr = np.interp(a2, an[o_], R_[o_, 1], period=2 * np.pi); lim = lim - .0058 + np.maximum(Ym - yr - .002, 0) * .7; q = gaussian_filter(np.minimum(1, lim / rm), (3, 10), mode=('nearest', 'wrap')); PM[..., 0] = ej[0] + dm[..., 0] * q; PM[..., 2] = ej[2] + dm[..., 2] * q
    hq = np.clip(Ym, hb + .004, alto - .0015); qa = .82; TM = np.where((np.sin(am) > 0)[None, :, None], toma(0, cx[0] - ((Z0(hq) + Z1(hq)) / 2 + (Z1(hq) - Z0(hq)) / 2 * qa * np.cos(am) - zc) * k, cy[0] - hq * k), toma(1, cx[1] + ((Z0(hq) + Z1(hq)) / 2 + (Z1(hq) - Z0(hq)) / 2 * qa * np.cos(am) - zc) * k, cy[1] - hq * k)); TM = np.repeat(TM.mean(2, keepdims=True), 3, 2) * [1, .998, .995]; fm_ = TM[int(HM * .9)].mean(); lo = cv2.GaussianBlur(TM.astype('f4'), (0, 0), 30); TM = 222 + (TM - lo) * 1.1; TM *= (1 - .5 * son(.012, -.003, Ym - yr))[..., None]; TM *= (1 - .14 * np.exp(-((Ym - alto + .012) / .0010) ** 2))[..., None]
    if pata: TM[:] = tex[-1]
    if aj.get('oro'): TM[:] = np.where((ZM < zt)[None, :, None], 218, tex[-1])
    TM[:10] = tex[-1] if not aj.get('oro') else np.where((ZM < zt)[None, :, None], 224, tex[-1]); tex = np.concatenate([tex, TM]).clip(0, 255).astype('u1'); masc = np.concatenate([cue, np.zeros((HM, W))]).clip(0, 1); masc[HZ - 2: HZ + 10] = cue[-4]
    if aj.get('oro'): masc[HZ:, ZM >= zt] = cue[-4][ZM >= zt]   # donde el cuero cierra en el medio, el color sigue: si no, de lejos se ve una rayita
    # malla
    cs = np.unique(np.round(np.r_[np.linspace(0, hw - 1, 49)]).astype(int)); jt = int(np.where(ZM[:hw] < zt)[0].max()); cs = np.unique(np.r_[cs[np.abs(cs - jt) > 5], *[jt + 1 + e for e in (0, 2, 5, 9, 14, 20, 27)], *[jt - e for e in (0, 1, 3, 6, 10, 15, 21, 28)]]); cs = np.r_[cs, (W - 1 - cs)[::-1]]; NC = len(cs); rs = np.round(np.linspace(0, HS - 1, 6)).astype(int); ru = HS + np.round(np.linspace(0, HU - 1, 30)).astype(int); uvd = lambda rr: np.stack(np.meshgrid((cs + .5) / W, (rr + .5) / H), -1); rej = lambda a, b_, o: np.concatenate([np.stack([(i * b_ + np.arange(b_ - 1)) + o for i in range(a - 1)]).ravel()[:, None] + np.array(t) for t in ((0, b_, 1), (1, b_, b_ + 1))]); Pm, Um, Tm = [], [], []
    def pon(A, U): o = sum(len(q) for q in Pm); a, b_ = A.shape[:2]; Pm.append(A.reshape(-1, 3)); Um.append(U.reshape(-1, 2)); t = rej(a, b_, o); Tm.append(t); return o
    def vuelta(A): return np.concatenate([A, A[:, :1]], 1)
    cub = lambda U: np.concatenate([U, U[:, -1:]], 1)
    A = P[np.ix_(rs, cs)]; ce = A[0].mean(0); ce[1] = A[0][:, 1].mean(); bajo = np.stack([(lambda e: np.stack([ce[0] + (A[0][:, 0] - ce[0]) * e, A[0][:, 1] * 1 + (0), A[0][:, 2] * e + ce[2] * (1 - e)], 1))(e) for e in (.02, .5, .9)]); pon(vuelta(np.concatenate([bajo, A])), cub(np.concatenate([np.repeat(uvd(rs[:1]), 3, 0), uvd(rs)])))
    A = P[np.ix_(ru, cs)]; pon(vuelta(np.concatenate([P[HS - 1][cs][None], A])), cub(np.concatenate([uvd(np.array([HS])), uvd(ru)])))   # el cuero sale de la suela
    ci = np.where(ZM[cs] < zt - .0002)[0]; e0 = ci[ci >= NC // 2]; e1 = ci[ci < NC // 2]; ord_ = np.r_[e0, e1, e0[:1]]; bo = P[-1][cs[ord_]]; me = bo * [1, 0, 1]; di = np.array([ej[0], 0, ej[2]]) - me; di /= np.linalg.norm(di, axis=1, keepdims=True); lb = np.stack([bo + di * a + np.array([0, b_, 0]) for a, b_ in ((0, 0), (.0018, .0011), (.0042, .0002), (.0056, -.004), (.0060, -.05))]); ul = np.stack([np.stack([(cs[ord_] + .5) / W, np.full(len(ord_), ((HZ + 30 + q) if aj.get('oro') else (HZ - 9 - q)) / H)], -1) for q in (0, 3, 7, 12, 40)]); pon(lb, ul)
    n_z = sum(len(q) for q in Pm); fm = np.round(np.linspace(0, HM - 1, 18)).astype(int); cb = np.round(np.linspace(0, W - 1, 41)).astype(int); A = PM[np.ix_(fm, cb)]; A[:, -1] = A[:, 0]; 0 if pata else pon(A, np.stack(np.meshgrid((cb + .5) / W, (fm + HZ + .5) / H), -1)); P1, U1 = np.concatenate(Pm), np.concatenate(Um)
    for n, t in enumerate(Tm):   # cada pedazo mirando hacia afuera
        nn = np.cross(P1[t[:, 1]] - P1[t[:, 0]], P1[t[:, 2]] - P1[t[:, 0]]); c_ = P1[t].mean(1); ref = (c_ - [cen.mean(), .03, zc]) if n < 2 else (c_ * [1, 0, 1] - ej) * (-1 if n == 2 else 1); nn = nn * (c_[:, 1] < c_[:, 1].max() - .012)[:, None] if n == 2 else nn
        if (nn * ref).sum() < 0: Tm[n] = t[:, [0, 2, 1]]
    T1 = np.concatenate(Tm); gi = D['giro']; co, si_ = np.cos(gi), np.sin(gi); gira = lambda q: np.stack([q[:, 0] * co + q[:, 2] * si_ + D['eje'][0], q[:, 1] + y0, -q[:, 0] * si_ + q[:, 2] * co + D['eje'][1]], 1); P1 = gira(P1)
    q = P1[n_z:]; kb = son(-.002, .010, q[:, 1] - y0 - hb)[:, None]; P1[n_z:] = q + (tela.afuera(q, cKDTree(B.V), .0030) - q) * kb if len(q) else q
    gr = np.concatenate([np.full(len(q), n if n != 2 else 1) for n, q in enumerate(Pm)]); _, iv = np.unique(np.c_[np.round(P1 * 2e4).astype(int), gr], axis=0, return_inverse=True); iv = iv.ravel(); fn = np.cross(P1[T1[:, 1]] - P1[T1[:, 0]], P1[T1[:, 2]] - P1[T1[:, 0]]); An = np.zeros((iv.max() + 1, 3)); [np.add.at(An, iv[T1[:, c]], fn) for c in range(3)]; N1 = An[iv]; N1 /= np.linalg.norm(N1, axis=1, keepdims=True) + 1e-12
    es_ = np.array([-1, 1, 1]); P2 = np.concatenate([P1, P1 * es_]); U2 = np.concatenate([U1, U1]); T2 = np.concatenate([T1, T1[:, [0, 2, 1]] + len(P1)]); L = [P2]
    for a_ in (B.W, B.R['cuerpo-'], B.R['cuerpo+'], B.bra): d, jj = cKDTree(B.V).query(P2, k=8); q = 1 / (d + .004); q /= q.sum(1, keepdims=True); L.append((a_[jj] * (q[..., None] if a_.ndim > 1 else q)).sum(1))
    pie = [tela.K_['foot.L'], tela.K_['foot.R']]; F = np.zeros_like(L[1]); F[P2[:, 0] > 0, pie[0]] = 1; F[P2[:, 0] <= 0, pie[1]] = 1; kk = son(y0 + .125, y0 + .085, P2[:, 1])[:, None]; L[1] = L[1] * (1 - kk) + F * kk
    import pies; q = P[-1][ab]; pies.CANA = gira(q); pies.HM, pies.H = HM, H; hace.masc = (masc * 255).astype('u1'); print(f'   tenis: {len(P2)} puntos, {len(T2)} triángulos, boca {float(YG[3][ab].min()):.3f} a {float(YG[3].max()):.3f}, media {alto:.3f}'); return P2, np.concatenate([N1, N1 * es_]), T2, L, U2, tex, float(y0 + YG[3][:20].mean())
