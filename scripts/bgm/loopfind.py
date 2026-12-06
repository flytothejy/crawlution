"""Find a seamless whole-bar loop in a take and render padded loop files for the mix and stems.
Padded layout: [last PAD s of loop] + loop + [first PAD s of loop], so loopStart/loopEnd stay correct
even if a browser's mp3 decoder shifts everything by its priming delay (< PAD)."""
import librosa, numpy as np, soundfile as sf, json, sys, os, subprocess
from scipy.signal import correlate
PAD = 0.5; XF = 0.15
def env_of(y, sr, hop):
    return librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
def best_loop(t, bars_options=(32, 24)):
    y, sr = librosa.load(f'raw/{t}.mp3', sr=22050, mono=True); hop = 128
    env = env_of(y, sr, hop); fr = sr / hop
    chroma = librosa.feature.chroma_cqt(y=y, sr=sr, hop_length=512); cfr = sr / 512
    rms = librosa.feature.rms(y=y, hop_length=512)[0]
    beat = 60 / 112.35; res = []
    # exact beat period from long-lag self-similarity of the onset envelope
    def sim_env(a, L, w):  # correlation of onset env around a and a+L
        i, j, n = int(a * fr), int((a + L) * fr), int(w * fr)
        if j + n > len(env) or i < 0: return -1
        x, z = env[i:i + n], env[j:j + n]; return float(np.corrcoef(x, z)[0, 1])
    for bars in bars_options:
        L0 = bars * 4 * beat
        Ls = np.arange(L0 - 0.25, L0 + 0.25, 1 / fr)
        sc = [sim_env(2, L, len(y) / sr - L - 2.5) for L in Ls]
        L = float(Ls[int(np.argmax(sc))]); bp = L / (bars * 4)
        # downbeat phase: beats from librosa, then the phase (0-3) with strongest low-band onsets
        _, bt = librosa.beat.beat_track(y=y, sr=sr, start_bpm=112, units='time', tightness=400)
        lo = env_of(librosa.effects.preemphasis(y, coef=-0.97), sr, hop)  # bass-weighted
        ph = max(range(4), key=lambda p: sum(lo[int(b * fr)] for b in bt[p::4] if int(b * fr) < len(lo)))
        downs = [b for b in bt[ph::4] if b >= 2 and b + L + 2 * bp * 4 < len(y) / sr]
        for s in downs:
            w = 4 * bp  # one bar on each side of the seam
            e1 = sim_env(s - w, L, 2 * w)
            ci, cj, cn = int((s - w) * cfr), int((s - w + L) * cfr), int(2 * w * cfr)
            c1 = float(np.mean(np.sum(chroma[:, ci:ci + cn] * chroma[:, cj:cj + cn], 0) / (np.linalg.norm(chroma[:, ci:ci + cn], axis=0) * np.linalg.norm(chroma[:, cj:cj + cn], axis=0) + 1e-9)))
            r1 = abs(20 * np.log10(rms[ci:ci + cn].mean() / rms[cj:cj + cn].mean()))
            res.append(dict(bars=bars, L=round(L, 4), start=round(float(s), 3), env=round(e1, 3), chroma=round(c1, 3), db_jump=round(float(r1), 2),
                            score=round(float(e1 + c1 - 0.15 * r1 + (0.05 if bars == 32 else 0)), 3)))
    res.sort(key=lambda r: -r['score']); return res
def render(t, r, outdir):
    os.makedirs(outdir, exist_ok=True)
    srcs = {'mix': f'stems/htdemucs/{t}/sum.wav'}
    sd = f'stems/htdemucs/{t}'
    if os.path.isdir(sd): srcs.update({k: f'{sd}/{k}.wav' for k in ['drums', 'bass', 'other', 'vocals']})
    # sample-accurate seam: refine start offset of the loop end against the loop start on the mix
    y, sr = librosa.load(srcs['mix'], sr=48000, mono=False)
    s = int(r['start'] * sr); L = int(r['L'] * sr); n = int(0.06 * sr)
    m = y.mean(0); a = m[s - n:s + n]; best, off = -1, 0
    for d in range(-int(0.012 * sr), int(0.012 * sr)):
        b = m[s + L + d - n:s + L + d + n]; c = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        if c > best: best, off = c, d
    L += off; P, X = int(PAD * sr), int(XF * sr); info = dict(r, L_samples=int(L), sr=int(sr), seam_corr=round(best, 3), pad=PAD)
    for k, p in srcs.items():
        z, _ = librosa.load(p, sr=sr, mono=False)
        if z.ndim == 1: z = np.stack([z, z])
        loop = z[:, s:s + L].copy()
        fi = np.sin(np.linspace(0, np.pi / 2, X)) ** 2
        loop[:, L - X:] = z[:, s + L - X:s + L] * (1 - fi) + z[:, s - X:s] * fi  # tail fades into what precedes the start
        padded = np.concatenate([loop[:, L - P:], loop, loop[:, :P]], 1)
        sf.write(f'{outdir}/{k}.wav', padded.T, sr)
    if 'drums' in srcs:
        g = sf.read(f'{outdir}/drums.wav')[0] + sf.read(f'{outdir}/bass.wav')[0]
        b = sf.read(f'{outdir}/other.wav')[0] + sf.read(f'{outdir}/vocals.wav')[0]
        sf.write(f'{outdir}/groove.wav', g, sr); sf.write(f'{outdir}/base.wav', b, sr)
    json.dump(info, open(f'{outdir}/loop.json', 'w'), indent=1); return info
if __name__ == '__main__':
    for t in sys.argv[1:]:
        r = best_loop(t); print(t, r[:3])
