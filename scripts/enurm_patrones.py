#!/usr/bin/env python3
"""OráculoENURM · lee las hojas «PATRON» (plantilla de respuestas en hoja óptica) que publica la FCS-UASD.

    python3 scripts/enurm_patrones.py PATRON-A.png PATRON-B.png …  > data/raw/<año>/patrones.json

Busca las 400 burbujas (100 preguntas × a-d, en 5 columnas de 20) por su contorno de color y, en cada fila,
toma la burbuja más oscura por dentro (rellena a lápiz o en negro). Si una fila no tiene una burbuja claramente
más oscura que las demás, la deja sin respuesta."""
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage


def lee(path):
    im = np.asarray(Image.open(path).convert('RGB')).astype(int)
    H, W, _ = im.shape
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    oscuro = (im.max(axis=2) < 150) & (abs(r - g) < 60)
    # 1) relleno negro grande (hojas generadas en ordenador)
    lab, n = ndimage.label(oscuro & (np.arange(H)[:, None] > H * 0.33))
    ds = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 0.022 * W < w < 0.05 * W and 0.7 < h / max(w, 1) < 1.4 and (lab[sl] == i + 1).sum() > 0.47 * h * w:
            ds.append(((sl[1].start + sl[1].stop) / 2, (sl[0].start + sl[0].stop) / 2))
    # 2) contornos de las burbujas (tinta roja de la hoja) para la rejilla
    rojo = (r > 140) & (r - g > 22) & (r - b > 22)
    lab2, _ = ndimage.label(ndimage.binary_fill_holes(ndimage.binary_closing(rojo | oscuro, iterations=2)))
    burb = []
    for i, sl in enumerate(ndimage.find_objects(lab2)):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 0.012 * W < w < 0.03 * W and 0.75 < h / max(w, 1) < 1.3 and sl[0].start > H * 0.33:
            burb.append(((sl[1].start + sl[1].stop) / 2, (sl[0].start + sl[0].stop) / 2, max(h, w)))
    # rejilla: 20 filas y 20 columnas de burbujas (5 grupos × 4)
    def grupos(vals, n, tol):
        vals = sorted(vals); gs = [[vals[0]]]
        for v in vals[1:]:
            (gs[-1].append(v) if v - gs[-1][-1] < tol else gs.append([v]))
        gs = sorted(gs, key=len, reverse=True)[:n]
        return sorted(float(np.median(g)) for g in gs)
    pts = burb + [(x, y, 0) for x, y in ds]
    d = float(np.median([b[2] for b in burb])) if burb else 0.025 * W
    xs = grupos([p[0] for p in pts], 20, d * 0.5); ys = grupos([p[1] for p in pts], 20, d * 0.5)
    if len(xs) != 20 or len(ys) != 20: raise ValueError(f'rejilla incompleta: {len(xs)} columnas, {len(ys)} filas')
    out = {}
    for c in range(5):
        for f in range(20):
            vals = []
            for k in range(4):
                x, y = xs[c * 4 + k], ys[f]; rr = d * 0.32
                win = oscuro[int(y - rr):int(y + rr), int(x - rr):int(x + rr)]
                vals.append(win.mean() if win.size else 0)
            o = sorted(range(4), key=lambda k: -vals[k])
            if vals[o[0]] > 0.18 and vals[o[0]] > 1.8 * vals[o[1]]: out[c * 20 + f + 1] = o[0] + 1
    return out


if __name__ == '__main__':
    r = {}
    for p in sys.argv[1:]:
        letra = next((ch for ch in p.split('/')[-1].replace('PATRON', '').replace('Patron', '') if ch in 'ABCDE'), p)
        r[letra] = lee(p)
    print(json.dumps(r))
