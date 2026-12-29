"""Mappa della luce: toglie il rumore e la prepara per il sito. python luce.py <uscita di sala.py>"""
import sys, json, numpy as np; from PIL import Image
S = sys.argv[1]; a = np.load(S + '/luce.npy'); c, al = a[..., :3].astype(np.float32), a[..., 3] > .5; sh = lambda z, i, j: np.roll(z, (i, j), (0, 1))
m = np.median(np.stack([sh(c, i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]), 0); g = sum(sh(m, i, j) * (2 - abs(i)) * (2 - abs(j)) / 16 for i in (-1, 0, 1) for j in (-1, 0, 1))
r = float(np.percentile(g[al], 99.8)); f = np.clip(g / r, 0, 1)[::-1]; s = np.where(f <= .0031308, f * 12.92, 1.055 * np.maximum(f, 1e-7) ** (1 / 2.4) - .055)
Image.fromarray((s * 255 + .5).astype(np.uint8)).save('reggia/luce/luce.webp', quality=92, method=5); json.dump({'scala': r}, open('reggia/luce/luce.json', 'w')); print('scala', r, 'copertura', al.mean())
json.dump([[n, *[round(v, 3) for v in q]] for n, *q in json.load(open(S + '/arredi.json'))], open('reggia/src/arredi.json', 'w'))
