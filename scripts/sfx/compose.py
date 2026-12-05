"""Layer generated foley into punchy game SFX.
Each layer is placed so its loudest point lands at time t (risers end into the hit, whooshes peak on it).
Bus: high-pass 70 Hz -> presence +4 dB @3 kHz -> glue compressor -> soft clip -> peak -1 dBFS."""
import sys, os, json, subprocess, numpy as np
from scipy.signal import butter, sosfilt, resample
sys.path.insert(0, os.path.dirname(__file__)); from lib import load, SR
PICK = dict(bass='B', bellRise='B', boom='A', chompBig='B', chomp='B', crackRock='A', crackWood='A', crunch='A', debris='B',
            flutter='B', gong='A', gust='B', march='A', riser='B', scrape='B', shatter='B', shing='B', skitter='A', slash='B',
            slashMulti='A', swarm='A', thump='A', twang='B', whip='A', whooshBig='B', whooshFast='B', wings='B')
OLD = os.path.join(os.path.dirname(__file__), 'base/')
_cache = {}
def layer(name):
    if name in _cache: return _cache[name]
    if name.startswith('old:'): a = load(OLD + name[4:] + '.mp3')
    else:
        base = 'slash' if name == 'slashMulti' else name
        a = load(f'raw/{base}_{PICK[name]}.mp3')
    a = a / (np.abs(a).max() + 1e-9); _cache[name] = a; return a
def filt(a, kind, f):
    return sosfilt(butter(2, f, kind, fs=SR, output='sos'), a)
def sat(a, db):
    d = 10 ** (db / 20); return np.tanh(a * d) / np.tanh(d)
def env_fade(a, fi=0, fo=0.03):
    n = len(a)
    if fi: k = min(n, int(fi * SR)); a[:k] *= np.linspace(0, 1, k) ** 2
    k = min(n, int(fo * SR)); a[n - k:] *= np.linspace(1, 0, k)
    return a
def place(name, t, gdb, o):
    a = layer(name).copy()
    if o.get('rate'): a = resample(a, int(len(a) / o['rate']))
    if o.get('hp'): a = filt(a, 'highpass', o['hp'])
    if o.get('lp'): a = filt(a, 'lowpass', o['lp'])
    if o.get('sat'): a = sat(a, o['sat']); a = filt(a, 'lowpass', 2500)
    env = np.convolve(np.abs(a), np.ones(441) / 441, 'same'); pk = int(np.argmax(env))
    if o.get('first'):  # use the first transient over half peak instead of the loudest point
        pk = int(np.argmax(np.abs(a) > 0.5))
    s = 0
    if o.get('first'): s = max(0, pk - 220)
    elif 'pre' in o: s = max(0, pk - int(o['pre'] * SR))
    else:
        idx = np.where(np.abs(a) > 0.01)[0]; s = max(0, idx[0] - 20) if len(idx) else 0
    e = len(a) if 'cut' not in o else min(len(a), pk + int(o['cut'] * SR))
    seg = env_fade(a[s:e].copy(), o.get('fi', 0), o.get('fo', 0.04 if 'cut' in o else 0.01))
    start = int(t * SR) - (pk - s)
    return start, seg * 10 ** (gdb / 20)
def comp(a, thr_db=-18, ratio=4, att=0.004, rel=0.08):
    env = np.zeros_like(a); x = np.abs(a); ca, cr = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR)); v = 0
    for i in range(len(a)):
        c = ca if x[i] > v else cr; v = c * v + (1 - c) * x[i]; env[i] = v
    lvl = 20 * np.log10(env + 1e-9); over = np.maximum(0, lvl - thr_db)
    return a * 10 ** (-over * (1 - 1 / ratio) / 20)
def render(recipe, hard=False, decay=None):
    parts = [place(n, t, g, (o[0] if o else {})) for n, t, g, *o in recipe]
    lo = min(s for s, _ in parts); hi = max(s + len(x) for s, x in parts)
    mix = np.zeros(hi - lo)
    for s, x in parts: mix[s - lo:s - lo + len(x)] += x
    mix = filt(mix, 'highpass', 70)
    # presence: add a band of 2-5 kHz back in (+4 dB-ish)
    mix = mix + 0.6 * filt(filt(mix, 'highpass', 2000), 'lowpass', 5000)
    mix /= np.abs(mix).max()
    mix = comp(mix, -20 if hard else -16, 5 if hard else 3)
    mix /= np.abs(mix).max(); mix = sat(mix, 4 if hard else 2); mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)
    idx = np.where(np.abs(mix) > 10 ** (-55 / 20))[0]; mix = mix[max(0, idx[0] - 20): idx[-1] + 400]
    if decay:
        pk = int(np.argmax(np.abs(mix) > 0.7)); t = np.maximum(0, np.arange(len(mix)) - pk) / SR
        mix = mix * np.exp(-t / decay); mix = mix[: pk + int(decay * 5 * SR)]
        mix = mix / np.abs(mix).max() * 10 ** (-1 / 20)
    return env_fade(mix, 0, 0.03)
def save(a, path):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-',
                    '-codec:a', 'libmp3lame', '-b:a', '96k', path], input=a.astype(np.float64).tobytes(), check=True)
