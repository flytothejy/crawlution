import subprocess, numpy as np
SR=44100
def load(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',path,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).astype(np.float64)
def trim(a,db=-40):
    thr=10**(db/20)*np.abs(a).max()
    idx=np.where(np.abs(a)>thr)[0]
    return a[max(0,idx[0]-20):idx[-1]+1] if len(idx) else a
def metrics(a):
    a=trim(a); a=a/np.abs(a).max()
    n=len(a); head=a[:int(.04*SR)]
    rms=np.sqrt(np.mean(a**2))+1e-9
    attack=np.argmax(np.abs(a)>0.5)/SR
    # spectral centroid
    sp=np.abs(np.fft.rfft(a)); f=np.fft.rfftfreq(n,1/SR); cen=(sp*f).sum()/sp.sum()
    return dict(dur=round(n/SR,2),rms=round(20*np.log10(rms),1),attack_ms=round(attack*1000),cen=int(cen))
