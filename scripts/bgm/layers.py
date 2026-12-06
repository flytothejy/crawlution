import librosa, numpy as np, soundfile as sf, sys, json
from loopfind import best_loop, render
for t in sys.argv[1:]:
    r = best_loop(t)[0]; info = render(t, r, f'loops/{t}')
    o, sr = sf.read(f'loops/{t}/other.wav'); v, _ = sf.read(f'loops/{t}/vocals.wav'); d, _ = sf.read(f'loops/{t}/drums.wav')
    o = o + v + d  # everything that is not bass
    perc = np.zeros_like(o); tonal = np.zeros_like(o)
    for c in range(2):
        S = librosa.stft(o[:, c], n_fft=2048, hop_length=512)
        H, P = librosa.decompose.hpss(S, margin=1.0)   # soft masks: H + P == S
        p = librosa.istft(P, hop_length=512, length=len(o)); perc[:, c] = p; tonal[:, c] = o[:, c] - p   # exact remainder
    sf.write(f'loops/{t}/perc.wav', perc, sr); sf.write(f'loops/{t}/tonal.wav', tonal, sr)
    mix, _ = sf.read(f'loops/{t}/mix.wav'); bass, _ = sf.read(f'loops/{t}/bass.wav')
    err = 20 * np.log10(np.sqrt(np.mean((tonal + perc + bass - mix) ** 2)) / np.sqrt(np.mean(mix ** 2)))
    e = lambda x: np.mean(x ** 2); tot = e(tonal) + e(perc) + e(bass)
    info.update(share={k: round(100 * e(x) / tot) for k, x in [('tonal', tonal), ('perc', perc), ('bass', bass)]}, recon_err_db=round(float(err), 1))
    json.dump(info, open(f'loops/{t}/loop.json', 'w'), indent=1); print(t, {k: info[k] for k in ['bars', 'start', 'L_samples', 'seam_corr', 'share', 'recon_err_db']})
