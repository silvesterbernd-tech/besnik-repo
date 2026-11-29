import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
def bp(lo,hi,order=4):
    sos = butter(order, [lo, hi], btype='band', fs=sr, output='sos')
    return sosfilt(sos, m)
def bandsig(m):
    sos = butter(4, m, btype='band', fs=sr, output='sos'); return sosfilt(sos, 'a')
def fit_slope(y, sr, t0, t1, w=0.100, hop=0.050):
    ts=[]; db=[]
    for t in np.arange(t0, t1-w, hop):
        a=int(t*sr); b=int((t+w)*sr)
        seg=y[a:b]
        r=np.sqrt(np.mean(seg**2))
        ts.append(t+w/2); db.append(20*np.log10(max(r,1e-12)))
    ts=np.array(ts); db=np.array(db)
    # keep above floor -85 dB and drop first 30ms after onset if applicable
    ok=db>-85
    if ok.sum()<4: return None, ts, db
    A=np.vstack([ts[ok], np.ones(ok.sum())]).T
    slope, icept = np.linalg.lstsq(A, db[ok], rcond=None)[0]
    pred=A@np.array([slope,icept])
    resid=db[ok]-pred
    return (slope, icept, np.std(resid), ok.sum()), ts, db
bands=[(63,125),(125,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000)]
print("ROOM (clap tail), fit 0.50-2.50 s, 100ms windows")
rooms={}
for lo,hi in bands:
    y=bp(lo,hi)
    r,ts,db=fit_slope(y,sr,0.50,2.50)
    if r is None: print(f"{lo:5d}-{hi:5d} : no fit"); continue
    s,ic,sd,n=r
    rooms[(lo,hi)]=s
    print(f"{lo:5d}-{hi:5d} : {s:8.2f} dB/s  T60={60/abs(s):6.2f}s  resid_sd={sd:4.1f}  lead={db[0]:6.1f}  end={db[-1]:6.1f}  n={n}")
print("\nSTRINGS (2.75-5.50 s), same bands")
for lo,hi in bands:
    y=bp(lo,hi)
    r,ts,db=fit_slope(y,sr,2.75,5.45)
    if r is None: print(f"{lo:5d}-{hi:5d} : no fit"); continue
    s,ic,sd,n=r
    print(f"{lo:5d}-{hi:5d} : {s:8.2f} dB/s  T60={60/abs(s):6.2f}s  resid_sd={sd:4.1f}  lead={db[0]:6.1f}  end={db[-1]:6.1f}  n={n}   room={rooms.get((lo,hi),float('nan')):7.2f}")
