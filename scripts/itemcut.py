"""Cut a 2x2 sheet of item pickups into 256x256 RGBA webp, item fitted to 220 px and centred (scripts/itemcut.py)."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, '/home/claude/art'); from cutlib import key, load
S, FIT = 256, 220
def item(rgba, name, out):
    a = rgba[..., 3] > 100
    lab, n = ndimage.label(ndimage.binary_dilation(a, iterations=8))  # wings / legs that barely touch stay with the item
    sizes = ndimage.sum(a, lab, range(1, n + 1)); keep = (lab == 1 + int(np.argmax(sizes))) & (rgba[..., 3] > 0)
    rgba = rgba * keep[..., None]
    ys, xs = np.where(rgba[..., 3] > 20); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    im = Image.fromarray(rgba[y0:y1, x0:x1].clip(0, 255).astype(np.uint8), 'RGBA')
    s = FIT / max(im.size); im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    c = Image.new('RGBA', (S, S), (0, 0, 0, 0)); c.alpha_composite(im, ((S - im.width) // 2, (S - im.height) // 2))
    c.save(f'{out}/{name}.webp', 'WEBP', quality=90, method=6); print(name, im.size)
if __name__ == '__main__':
    src, out, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
    os.makedirs(out, exist_ok=True); rgba, _ = key(load(src)); h, w = rgba.shape[:2]
    for i, nm in enumerate(names):
        r, c = divmod(i, 2); item(rgba[r * h // 2:(r + 1) * h // 2, c * w // 2:(c + 1) * w // 2].copy(), nm, out)
