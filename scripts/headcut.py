"""Cut a 2x2 sheet (names in reading order, each optionally name:r90 / name:r-90 / name:flip to turn it to face right) of top-down heads into game head plates.
Each plate: 720x440 RGBA webp, head capsule centre at (220,220), capsule radius 84 px (= 42 units at resolution 2),
facing right - the same frame as the code-drawn head plate in src/client/heads.ts (FW 220, FH 160, C 80, HR 40)."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0, '/home/claude/art'); from cutlib import key, load
W, H, CX, CY, R = 720, 440, 220, 220, 84
def plate(rgba, name, out, op=''):
    if op:  # turn the cell so the head faces right: r90 = 90 deg counter-clockwise, r-90 = clockwise, flip = mirror left-right
        im0 = Image.fromarray(rgba.clip(0, 255).astype(np.uint8), 'RGBA')
        im0 = im0.transpose(Image.FLIP_LEFT_RIGHT) if op == 'flip' else im0.rotate(int(op[1:]), expand=True)
        rgba = np.array(im0).astype(np.float32)
    a = rgba[..., 3] > 128
    lab, n = ndimage.label(a)
    if n == 0: raise SystemExit(f'{name}: empty')
    sizes = ndimage.sum(a, lab, range(1, n + 1)); keep = lab == (1 + int(np.argmax(sizes)))
    keep = ndimage.binary_dilation(keep, iterations=6) & a  # keep tiny parts touching the head
    rgba = rgba * keep[..., None]
    dt = ndimage.distance_transform_edt(keep); rin = dt.max()
    core = ndimage.binary_opening(keep, structure=np.ones((3, 3)), iterations=max(1, int(rin * 0.5)))  # drops thin horns
    cy, cx = ndimage.center_of_mass(core); r = np.sqrt(core.sum() / np.pi)
    s = R / r
    im = Image.fromarray(rgba.clip(0, 255).astype(np.uint8), 'RGBA')
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(im, (round(CX - cx * s), round(CY - cy * s))) if CX - cx * s >= 0 and CY - cy * s >= 0 else canvas.paste(im, (round(CX - cx * s), round(CY - cy * s)), im)
    bb = canvas.getbbox(); clip = bb[0] <= 0 or bb[1] <= 0 or bb[2] >= W or bb[3] >= H
    canvas.save(f'{out}/{name}.webp', 'WEBP', quality=90, method=6)
    print(f'{name}: core r {r:.0f}px -> x{s:.2f}, bbox {bb}{"  CLIPPED" if clip else ""}')
if __name__ == '__main__':
    src, out, names = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
    os.makedirs(out, exist_ok=True)
    rgba, _ = key(load(src)); h, w = rgba.shape[:2]
    for i, nm in enumerate(names):
        if nm == '-': continue
        nm, _, op = nm.partition(':')
        r, c = divmod(i, 2)
        plate(rgba[r * h // 2:(r + 1) * h // 2, c * w // 2:(c + 1) * w // 2].copy(), nm, out, op)
