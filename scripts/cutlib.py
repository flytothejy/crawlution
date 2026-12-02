"""Background keying for flat-gray sticker art, plus sheet slicing and tight crops.

usage:
  python3 -I cutlib.py slice sheet.png outdir name1,name2,... size   # grid of icons, reading order
  python3 -I cutlib.py tight in.png out.png maxw                     # non-square tight crop (logos)
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage


def key(im):
    """Return RGBA float array with the border-connected flat background removed."""
    edge = np.concatenate([im[0], im[-1], im[:, 0], im[:, -1]])
    bg = np.median(edge, axis=0)
    bgl = float(bg.mean())
    diff = np.abs(im - bg).max(axis=2)
    lab, _ = ndimage.label(diff < 9)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgmask = np.isin(lab, list(border))
    alpha = np.where(bgmask, 0.0, 1.0)
    band = ndimage.binary_dilation(bgmask, iterations=3) & ~bgmask
    lum = im.mean(axis=2)
    neutral = (im.max(axis=2) - im.min(axis=2)) < 18
    use = band & neutral & (lum > bgl - 4)
    alpha[use] = np.clip((lum[use] - bgl) / (255.0 - bgl), 0, 1)
    rgb = im.copy()
    rgb[use] = 255.0
    return np.dstack([rgb, alpha * 255]), bgmask


def load(p):
    return np.array(Image.open(p).convert('RGB')).astype(np.float32)


def save(arr, p, size=None):
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGBA')
    if size:
        img = img.resize(size, Image.LANCZOS)
    if p.endswith('.webp'):
        img.save(p, 'WEBP', quality=88, method=6)
    else:
        img.save(p, optimize=True)


def square(rgba, y0, y1, x0, x1, pad=1.06):
    side = int(max(y1 - y0, x1 - x0) * pad)
    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    h, w = rgba.shape[:2]
    out = np.zeros((side, side, 4), np.float32)
    sy, sx = cy - side // 2, cx - side // 2
    fy0, fx0, fy1, fx1 = max(0, sy), max(0, sx), min(h, sy + side), min(w, sx + side)
    out[fy0 - sy:fy1 - sy, fx0 - sx:fx1 - sx] = rgba[fy0:fy1, fx0:fx1]
    return out


def slice_sheet(src, outdir, names, size):
    rgba, bgmask = key(load(src))
    lab, n = ndimage.label(~bgmask)
    objs = ndimage.find_objects(lab)
    areas = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    keep = sorted(range(n), key=lambda i: -areas[i])[:len(names)]
    H = rgba.shape[0]
    keep.sort(key=lambda i: (int((objs[i][0].start + objs[i][0].stop) / 2 // (H / 2)), objs[i][1].start))
    for name, i in zip(names, keep):
        b = objs[i]
        part = rgba.copy()
        part[lab != i + 1, 3] = 0  # only this icon
        sq = square(part, b[0].start, b[0].stop, b[1].start, b[1].stop)
        save(sq, f'{outdir}/{name}.webp', (size, size))
        print(name, b[0].start, b[1].start)


def tight(src, dst, maxw):
    rgba, _ = key(load(src))
    ys, xs = np.where(rgba[..., 3] > 12)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    p = 6
    crop = rgba[max(0, y0 - p):y1 + p, max(0, x0 - p):x1 + p]
    h, w = crop.shape[:2]
    save(crop, dst, (maxw, round(maxw * h / w)))
    print(dst, w, h)


if __name__ == '__main__':
    if sys.argv[1] == 'slice':
        slice_sheet(sys.argv[2], sys.argv[3], sys.argv[4].split(','), int(sys.argv[5]))
    else:
        tight(sys.argv[2], sys.argv[3], int(sys.argv[4]))
