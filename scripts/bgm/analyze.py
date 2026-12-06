import librosa, numpy as np, json, sys
MAJ=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); MIN=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
def key(y,sr):
    c=librosa.feature.chroma_cqt(y=y,sr=sr).mean(1); best=[]
    for i in range(12):
        best.append((np.corrcoef(np.roll(MAJ,i),c)[0,1],N[i]+' major')); best.append((np.corrcoef(np.roll(MIN,i),c)[0,1],N[i]+' minor'))
    best.sort(reverse=True); return best[0][1], round(best[0][0],2), best[1][1]
out={}
for t in sys.argv[1:]:
    y,sr=librosa.load(f'raw/{t}.mp3',sr=22050,mono=True)
    tempo,beats=librosa.beat.beat_track(y=y,sr=sr,start_bpm=112,units='time',tightness=400)
    ibi=np.diff(beats); mid=ibi[(ibi>0.3)&(ibi<0.8)]
    # local tempo drift: tempo in 8-beat windows
    loc=[60/np.median(mid[i:i+8]) for i in range(0,len(mid)-8,8)]
    rms=librosa.feature.rms(y=y,frame_length=4096,hop_length=2048)[0]; db=20*np.log10(rms+1e-6)
    sec=lambda a,b: db[int(a*sr/2048):int(b*sr/2048)].mean()
    k=key(y,sr)
    out[t]=dict(tempo=round(float(np.atleast_1d(tempo)[0]),2),ibi_med=round(float(np.median(mid)),4),ibi_std_ms=round(float(mid.std()*1000),1),
        local_tempo_range=[round(min(loc),1),round(max(loc),1)],key=k[0],key_r=k[1],key2=k[2],
        db_first5=round(sec(0,5),1),db_mid=round(sec(10,75),1),db_last5=round(sec(80,85),1),db_std_mid=round(float(db[int(10*sr/2048):int(75*sr/2048)].std()),1),
        first_beat=round(float(beats[0]),3))
    print(t,out[t])
json.dump(out,open('analysis.json','w'),indent=1)
