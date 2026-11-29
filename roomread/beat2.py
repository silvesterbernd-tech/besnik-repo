import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, hilbert
from scipy.signal import savgol_filter
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
def bp(lo,hi,order=6):
    sos = butter(order,[lo,hi],btype='band',fs=sr,output='sos'); return sosfilt(sos,m)
def logenv(y, t0, t1, ds=1000):
    seg=y[int(t0*sr):int(t1*sr)]
    e=np.abs(hilbert(seg))
    d=int(sr/ds); n=len(e)//d; e=e[:n*d].reshape(-1,d).mean(axis=1)
    return 20*np.log10(np.maximum(e,1e-12))
def resid_rms(lg, esr=1000, win=0.60, smooth=0.80):
    k=int(smooth*esr); k=k if k%2==1 else k+1
    k=min(k, len(lg)//3*2+1)
    sm=savgol_filter(lg, k, 2)
    r=lg-sm
    out=[]
    W=int(win*esr)
    for a in range(0,len(r)-W, int(W/2)):
        out.append((a/esr, np.sqrt(np.mean(r[a:a+W]**2))))
    return out
print("=== INSTRUMENT CHECK ===")
esr=1000; T=3.0; t=np.arange(int(T*esr))/esr
# negative: pure exponential, no wiggle
neg=-10*t
print("neg (pure exp):", [f"{tt:.2f}:{v:.2f}" for tt,v in resid_rms(neg)[1:6]])
# positive: exponential + 1.5 Hz modulation at 3 dB amplitude, constant -> resid should ~3/sqrt2*? measure
pos=-10*t+3*np.sin(2*np.pi*1.5*t)
print("pos (exp+3dB@1.5Hz):", [f"{tt:.2f}:{v:.2f}" for tt,v in resid_rms(pos)[1:6]])
# positive that dies: modulation 3 dB at t<1.2 then 0
pos2=-10*t+np.where(t<1.2,3*np.sin(2*np.pi*1.5*t),0)
print("pos2 (mod dies at 1.2s):", [f"{tt:.2f}:{v:.2f}" for tt,v in resid_rms(pos2)[1:8]])

print("\n=== FILE: residual (wiggle) in low bands ===")
for lo,hi in [(78,88),(120,128),(160,172),(243,252),(300,400)]:
    lg=logenv(bp(lo,hi),2.62,5.598)
    print(f"-- {lo}-{hi} Hz: residual RMS (dB) per 0.6s window")
    for tt,v in resid_rms(lg)[1:]:
        print(f"    abs t={2.62+tt:5.2f}: {v:4.2f} dB", end="")
    print()
print("\n=== band level, 78-88 and 120-128, 0.3s ===")
for lo,hi in [(78,88),(120,128)]:
    lg=logenv(bp(lo,hi),2.62,5.598)
    print(f"-- {lo}-{hi}: ", end="")
    W=int(0.3*esr)
    for a in range(0,len(lg)-W,int(W)):
        print(f"{2.62+a/esr:5.2f}:{np.median(lg[a:a+W]):6.1f}", end="  ")
    print()
