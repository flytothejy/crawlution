import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from compose import render, save, load, SR
from recipes import R, DECAY
import numpy as np
os.makedirs('out', exist_ok=True); q = {}
only = sys.argv[1:]
for n, (hard, rec) in R.items():
    if only and n not in only: continue
    a = render(rec, hard, DECAY.get(n)); save(a, f'out/{n}.mp3')
    w=2205; rms = max(20*np.log10(np.sqrt(np.mean(a[i:i+w]**2))+1e-9) for i in range(0,max(1,len(a)-w),441))
    q[n] = (round(len(a) / SR, 2), round(rms, 1))
for k, v in q.items(): print(k, v)
