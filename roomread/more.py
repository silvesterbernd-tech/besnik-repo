import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
def bp(lo,hi,order=4):
    sos = butter(order,[lo,hi],btype='band',fs=sr,output='sos'); return sosfilt(sos,m)
def slope(y,t0,t1,w=0.100,hop=0.050,floor=-85):
    ts=[];db=[]
    for t in np.arange(t0,t1-w,hop):
        a=int(t*sr); b=int((t+w)*sr)
        ts.append(t+w/2); db.append(20*np.log10(max(np.sqrt(np.mean(y[a:b]**2)),1e-12)))
    ts=np.array(ts);db=np.array(db); ok=db>floor
    if ok.sum()<5: return None
    A=np.vstack([ts[ok],np.ones(ok.sum())]).T
    s,i=np.linalg.lstsq(A,db[ok],rcond=None)[0]
    sd=np.std(db[ok]-(A@np.array([s,i])))
    return s,sd,db[ok][0],db[ok][-1],ok.sum()

print("=== clap band levels (0.400-0.500 RMS) ===")
for lo,hi in [(40,63),(63,125),(125,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]:
    y=bp(lo,hi)
    a=int(0.400*sr); b=int(0.500*sr)
    w=20*np.log10(max(np.sqrt(np.mean(y[a:b]**2)),1e-12))
    # peak of clap band
    p=20*np.log10(max(np.max(np.abs(y[int(0.39*sr):int(0.60*sr)])),1e-12))
    print(f"clap {lo:5d}-{hi:5d}: rms50ms {w:6.1f} dB, band peak {p:6.1f} dB")

print("\n=== string tail: early vs late slope, per band ===")
print(f"{'band':>13} {'2.70-3.80':>22} {'4.10-5.50':>22}")
for lo,hi in [(63,125),(125,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]:
    y=bp(lo,hi)
    e=slope(y,2.70,3.80); l=slope(y,4.10,5.50)
    f=lambda r: f"{r[0]:7.2f} sd{r[1]:4.1f} ({r[2]:5.1f}->{r[3]:5.1f})" if r else "no fit"
    print(f"{lo:5d}-{hi:5d} {f(e):>24} {f(l):>24}")

print("\n=== room clap: early vs late slope ===")
for lo,hi in [(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]:
    y=bp(lo,hi)
    e=slope(y,0.45,1.40); l=slope(y,1.50,2.45)
    f=lambda r: f"{r[0]:7.2f} sd{r[1]:4.1f} ({r[2]:5.1f}->{r[3]:5.1f})" if r else "no fit"
    print(f"{lo:5d}-{hi:5d} {f(e):>24} {f(l):>24}")

print("\n=== narrow-band envelope periodicity (beating) ===")
from scipy.signal import hilbert
for lo,hi in [(78,88),(160,172),(245,252)]:
    y=bp(lo,hi)
    seg=y[int(2.62*sr):int(5.598*sr)]
    an=hilbert(seg); lg=np.log(np.maximum(np.abs(an),1e-12))
    print(f"-- {lo}-{hi} Hz")
    for t0 in np.arange(0,2.7,0.30):
        a=int(t0*sr); b=min(int((t0+0.30)*sr),len(lg))
        if b-a<1000: continue
        z=lg[a:b]-np.mean(lg[a:b])
        ac=np.correlate(z,z,'full')[len(z)-1:]
        ac/=ac[0]
        # max |ac| for lags 30ms-400ms
        l0=int(0.03*sr); l1=int(0.40*sr)
        pk=np.max(ac[l0:l1]) if l1<len(ac) else 0
        lvl=np.mean(20/np.log(10)*np.mean(lg[a:b]))
        print(f"   {2.62+t0:.2f}-{2.62+t0+0.30:.2f}: lvl {20/np.log(10)*np.mean(lg[a:b]):6.1f} dB, env autocorr max {pk:5.2f}")
