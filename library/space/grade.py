"""Merge the two exposures into HDR, add lens bloom, tone-map. usage: grade.py base out.jpg"""
import sys, numpy as np
from PIL import Image
t, out = sys.argv[1:3]; EX = float(sys.argv[3]) if len(sys.argv) > 3 else .95; L = lambda f: (np.asarray(Image.open(f).convert('RGB'), float) / 255) ** 2.2
a, b = L(t + '.lo.png'), L(t + '.hi.png') * 12; m = np.clip((a.max(2, keepdims=True) - .75) / .2, 0, 1); c = a * (1 - m) + b * m; H, W = c.shape[:2]
def blur(x, k):
    s = (max(2, W // k), max(2, H // k)); r = np.stack([np.asarray(Image.fromarray(x[..., i].astype('f4')).resize(s, Image.BOX).resize((W, H), Image.BICUBIC)) for i in range(3)], 2); return np.maximum(r, 0)
br = np.maximum(c - .7, 0); g = sum(blur(br, k) * w for k, w in ((4, .10), (10, .08), (24, .07), (60, .07), (150, .06)))
c = (c + g) * EX; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14)
c = np.clip(c, 0, 1) ** (1 / 2.2); c += (np.random.default_rng(1).random((H, W, 1)) - .5) / 90
Image.fromarray((np.clip(c, 0, 1) * 255).astype('uint8')).save(out, quality=95)
