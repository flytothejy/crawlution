"""Generate the 16 UI icons (B sticker style) into src/client/icons/*.svg.

Each icon is one <g id="s"> drawn twice: a thick white stroke underneath (sticker border)
and the dark-brown outline on top. Inner shapes set only fill; stroke is inherited.
usage: python3 -I scripts/make-icons.py
"""
import math
import os

INK = '#3a2a14'
OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'client', 'icons')


def gear(cx, cy, r_out, r_in, teeth):
    pts = []
    for i in range(teeth * 4):
        a = i / (teeth * 4) * 2 * math.pi - math.pi / 2
        r = r_out if i % 4 in (1, 2) else r_in
        pts.append(f'{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}')
    return 'M' + ' L'.join(pts) + 'Z'


HL = 'stroke="#fff" fill="none" opacity=".6"'  # soft highlight line, no outline

ICONS = {
    'settings': f'<path d="{gear(32, 32, 25, 19, 8)}" fill="#b9c6cf"/><circle cx="32" cy="32" r="8" fill="#fff6dc"/>'
                f'<path d="M20 22a14 14 0 0 1 10-6" stroke-width="3" {HL}/>',
    'back': '<path d="M10 32 L30 12 V23 H52 a4 4 0 0 1 4 4 V37 a4 4 0 0 1 -4 4 H30 V52 Z" fill="#ffd23f"/>'
            f'<path d="M30 26 H50" stroke-width="3" {HL}/>',
    'codex': '<path d="M12 12 h18 a4 4 0 0 1 4 4 v36 a4 4 0 0 0 -4 -4 h-18 Z" fill="#6ac83a"/>'
             '<path d="M52 12 h-18 a4 4 0 0 0 -4 4 v36 a4 4 0 0 1 4 -4 h18 Z" fill="#8ad85a"/>'
             '<path d="M36 40 c0 -12 7 -17 15 -17 c0 12 -7 17 -15 17 Z" fill="#fff6dc" stroke-width="3"/>'
             '<path d="M38 38 L48 26" fill="none" stroke-width="2.5"/>',
    'records': '<rect x="10" y="34" width="12" height="20" rx="3" fill="#4ab8e8"/>'
               '<rect x="26" y="22" width="12" height="32" rx="3" fill="#ffd23f"/>'
               '<rect x="42" y="12" width="12" height="42" rx="3" fill="#e8483a"/>',
    'rank': '<rect x="23" y="16" width="18" height="38" rx="3" fill="#ffd23f"/>'
            '<rect x="8" y="28" width="15" height="26" rx="3" fill="#d8dfe6"/>'
            '<rect x="41" y="36" width="15" height="18" rx="3" fill="#e0955a"/>'
            '<path d="M32 22 l2 4 4 .5 -3 3 .8 4 -3.8 -2 -3.8 2 .8 -4 -3 -3 4 -.5 Z" fill="#fff6dc" stroke-width="2"/>',
    'challenge': '<rect x="12" y="8" width="6" height="48" rx="3" fill="#a07a4a"/>'
                 '<path d="M18 11 H52 L44 22 L52 33 H18 Z" fill="#e8483a"/>'
                 f'<path d="M22 15 H44" stroke-width="3" {HL}/>',
    'lock': '<path d="M20 28 V20 a12 12 0 0 1 24 0 V28" fill="none" stroke-width="7"/>'
            '<rect x="12" y="27" width="40" height="28" rx="6" fill="#ffd23f"/>'
            '<path d="M32 36 a4 4 0 0 1 2 7.5 V48 h-4 v-4.5 A4 4 0 0 1 32 36 Z" fill="' + INK + '" stroke="none"/>',
    'sound': '<path d="M8 25 H18 L32 13 V51 L18 39 H8 Z" fill="#fff6dc"/>'
             '<path d="M40 24 a10 10 0 0 1 0 16" fill="none"/><path d="M46 17 a19 19 0 0 1 0 30" fill="none"/>',
    'vibrate': '<rect x="20" y="8" width="24" height="48" rx="6" fill="#fff6dc"/>'
               '<rect x="25" y="15" width="14" height="28" rx="2" fill="#4ab8e8" stroke-width="2.5"/>'
               '<path d="M12 20 l-4 6 4 6 -4 6 4 6" fill="none" stroke-width="3.5"/>'
               '<path d="M52 20 l4 6 -4 6 4 6 -4 6" fill="none" stroke-width="3.5"/>',
    'map': '<path d="M8 14 L22 9 L42 15 L56 10 V50 L42 55 L22 49 L8 54 Z" fill="#f4e8c8"/>'
           '<path d="M22 9 V49 M42 15 V55" fill="none" stroke-width="3"/>'
           '<path d="M32 22 a7 7 0 0 1 7 7 c0 6 -7 13 -7 13 s-7 -7 -7 -13 a7 7 0 0 1 7 -7 Z" fill="#e8483a"/>',
    'close': '<path d="M16 10 L32 26 L48 10 L54 16 L38 32 L54 48 L48 54 L32 38 L16 54 L10 48 L26 32 L10 16 Z" fill="#e8483a"/>',
    'info': '<circle cx="32" cy="32" r="23" fill="#4ab8e8"/>'
            '<circle cx="32" cy="20" r="4" fill="#fff" stroke="none"/><rect x="28" y="28" width="8" height="18" rx="3" fill="#fff" stroke="none"/>',
    'swap': '<path d="M12 26 a20 20 0 0 1 34 -8 L50 12 L52 30 L36 28 L41 23 a13 13 0 0 0 -22 4 Z" fill="#6ac83a"/>'
            '<path d="M52 38 a20 20 0 0 1 -34 8 L14 52 L12 34 L28 36 L23 41 a13 13 0 0 0 22 -4 Z" fill="#ffd23f"/>',
    'hide': '<path d="M6 32 C16 16 48 16 58 32 C48 48 16 48 6 32 Z" fill="#fff6dc"/>'
            '<circle cx="32" cy="32" r="9" fill="#7a6ad8"/>'
            '<path d="M14 52 L50 12" fill="none" stroke-width="6"/>',
    'dash': '<path d="M36 6 L14 36 H30 L26 58 L50 26 H34 Z" fill="#ffd23f"/>'
            '<path d="M6 22 H14 M4 32 H10 M8 44 H16" fill="none" stroke-width="3.5"/>',
    'life': '<path d="M32 54 C10 40 6 28 10 20 C14 12 26 10 32 20 C38 10 50 12 54 20 C58 28 54 40 32 54 Z" fill="#e8483a"/>'
            f'<path d="M16 22 a7 7 0 0 1 8 -4" stroke-width="3.5" {HL}/>',
}

SVG = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 64 64">'
       '<defs><g id="s" stroke-linejoin="round" stroke-linecap="round">{body}</g></defs>'
       '<use href="#s" xlink:href="#s" stroke="#fff" stroke-width="11"/>'
       '<use href="#s" xlink:href="#s" stroke="' + INK + '" stroke-width="4"/></svg>')

os.makedirs(OUT, exist_ok=True)
for name, body in ICONS.items():
    with open(os.path.join(OUT, f'{name}.svg'), 'w') as f:
        f.write(SVG.format(body=body))
print(len(ICONS), 'icons ->', os.path.normpath(OUT))
