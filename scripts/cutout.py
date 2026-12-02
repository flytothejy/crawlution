"""Remove the flat light-gray background from sticker portraits.

The sticker has a white border, so its outer edge is a white-to-gray blend.
1. Flood-fill near-background pixels from the image border.
2. In a thin band next to that region, unmix the white/gray blend into alpha.
3. Crop to the content with a small margin and save a square RGBA PNG.

usage: python3 -I cutout.py in.png out.png [size]
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

src, dst = sys.argv[1], sys.argv[2]
size = int(sys.argv[3]) if len(sys.argv) > 3 else 512

im = np.array(Image.open(src).convert('RGB')).astype(np.float32)
h, w, _ = im.shape
edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
bg = np.median(edge, axis=0)
bgl = float(bg.mean())

diff = np.abs(im - bg).max(axis=2)
cand = diff < 9
lab, _ = ndimage.label(cand)
border_labels = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bgmask = np.isin(lab, list(border_labels))

alpha = np.where(bgmask, 0.0, 1.0)
band = ndimage.binary_dilation(bgmask, iterations=3) & ~bgmask
lum = im.mean(axis=2)
chroma = im.max(axis=2) - im.min(axis=2)
neutral = chroma < 18
a_band = np.clip((lum - bgl) / (255.0 - bgl), 0, 1)
use = band & neutral & (lum > bgl - 4)
alpha[use] = a_band[use]
rgb = im.copy()
rgb[use] = 255.0  # blended pixels belong to the white border

# Pixels in the band darker than bg are outline blends; keep them opaque.

out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
ys, xs = np.where(alpha > 0.05)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
side = int(max(y1 - y0, x1 - x0) * 1.04)
cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
canvas = np.zeros((side, side, 4), np.uint8)
sy, sx = cy - side // 2, cx - side // 2
ty0, tx0 = max(0, -sy), max(0, -sx)
fy0, fx0 = max(0, sy), max(0, sx)
fy1, fx1 = min(h, sy + side), min(w, sx + side)
canvas[ty0:ty0 + fy1 - fy0, tx0:tx0 + fx1 - fx0] = out[fy0:fy1, fx0:fx1]
Image.fromarray(canvas, 'RGBA').resize((size, size), Image.LANCZOS).save(dst, optimize=True)
print(dst, f'bg={bg.round(1)}', f'crop={side}px')
