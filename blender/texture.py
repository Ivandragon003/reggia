"""Marmo portoro, pavimento con fili d'oro, damasco. python texture.py <risorse>"""
import sys, numpy as np; from PIL import Image
S = sys.argv[1]; rng = np.random.default_rng(4); n = 1024
def fbm(c, o=6, g=.55):
    a = np.zeros((n, n), np.float32); k = 1.
    for i in range(o):
        q = c * 2 ** i; r = np.pad(rng.normal(0, 1, (q, q)).astype(np.float32), 3, mode='wrap'); d = round(n * (q + 6) / q); im = np.asarray(Image.fromarray(r).resize((d, d), Image.BICUBIC)); o0 = (d - n) // 2; a += k * im[o0:o0 + n, o0:o0 + n]; k *= g
    return a / np.sqrt(sum(g ** (2 * i) for i in range(o)))
y, x = np.mgrid[0:n, 0:n]
def warp(a, dx, dy): return a[(y + dy.astype(int)) % n, (x + dx.astype(int)) % n]
w1, w2 = fbm(3), fbm(3); base = fbm(4); ven = warp(fbm(3, 7, .6), w1 * 70, w2 * 70)
v = np.exp(-(np.abs(ven) / .035)) * np.clip(fbm(3, 3) * .7 + .55, 0, 1); v2 = np.exp(-(np.abs(warp(fbm(6, 6), w2 * 50, w1 * 50)) / .02)) * np.clip(fbm(4, 3) * .6 + .2, 0, 1)
c = np.clip(np.array([.011, .0100, .0115]) * (1 + .45 * base[..., None]), 0, 1); c = c + (np.array([.62, .38, .12]) - c) * np.clip(v, 0, 1)[..., None] * .85; c = c + (np.array([.55, .50, .44]) - c) * np.clip(v2, 0, 1)[..., None] * .35
def srgb(l): l = np.clip(l, 0, 1); return (np.where(l <= .0031308, l * 12.92, 1.055 * np.maximum(l, 1e-6) ** (1 / 2.4) - .055) * 255).astype(np.uint8)
def salva(a, nome): im = Image.fromarray(srgb(a)); im.save(f'reggia/tex/{nome}.webp', quality=90); im.save(f'{S}/{nome}.png')
salva(c, 'portoro'); d = np.minimum(x % 512, 511 - x % 512); e = np.minimum(y % 512, 511 - y % 512); m = (np.minimum(d, e) < 4)[..., None]; salva(np.where(m, np.array([.80, .50, .16]), np.roll(c, (300, 170), (0, 1))), 'pavimento')
u = (x / n * 2) % 1 - .5; q = ((y / n * 2 + .5 * ((x // 512) % 2)) % 1) - .5; r = np.hypot(u * 1.35, q); t = np.arctan2(q, u * 1.35); p = .27 + .085 * np.cos(4 * t) + .05 * np.cos(8 * t); f = lambda k: np.clip((p * k - r) / .012, 0, 1)
dm = np.clip(f(1) - f(.72) + f(.45), 0, 1)[..., None]; salva(np.array([.105, .004, .012]) * (1 - dm) + np.array([.27, .016, .026]) * dm, 'damasco'); Image.fromarray((np.repeat(.92 - .45 * dm, 3, 2) * 255).astype(np.uint8)).save('reggia/tex/damasco-r.webp', quality=85)
