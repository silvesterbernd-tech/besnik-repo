import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, sosfilt
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
print("=== zero crossings in the last 15 ms before the cut ===")
a=int(5.585*sr); b=int(5.600*sr)
seg=m[a:b]
zc=np.where(np.diff(np.sign(seg))!=0)[0]
for i in zc:
    print(f"  zero crossing at {5.585+i/sr:.6f} s  (value {seg[i]:.5f} -> {seg[i+1]:.5f})")
print("samples to cut from last crossing:", (5.600-5.585-zc[-1]/sr)*1000 if len(zc) else None, "ms")
print("\n=== click peak level ===")
sos=butter(4,6000,btype='high',fs=sr,output='sos')
h=sosfiltfilt(sos,sosfiltfilt(sos,m))
print(f"peak |h| in 5.570-5.600: {20*np.log10(np.max(np.abs(h[int(5.57*sr):int(5.6*sr)]))):6.1f} dBFS")
print(f"peak |h| in 5.380-5.570: {20*np.log10(np.max(np.abs(h[int(5.38*sr):int(5.57*sr)]))):6.1f} dBFS")
print("\n=== strum spread, refined (0.5ms windows, first > -30 dB rel to each band peak) ===")
def bp(lo,hi,order=4):
    s=butter(order,[lo,hi],btype='band',fs=sr,output='sos'); return sosfilt(s,m)
res={}
for lo,hi in [(2000,4000),(1000,2000),(500,1000),(250,500),(160,200),(120,130),(78,88)]:
    y=bp(lo,hi)
    env=[]
    for i in np.arange(2.596,2.640,0.0005):
        a=int(i*sr); b=a+int(0.0005*sr)
        env.append((i,20*np.log10(max(np.sqrt(np.mean(y[a:b]**2)),1e-12))))
    env=np.array(env)
    mx=env[:,1].max()
    hit=env[env[:,1]>mx-30][0,0]
    res[(lo,hi)]=hit
    print(f"  {lo:5d}-{hi:5d} Hz: -30dB-of-peak at {hit*1000:.2f} ms ; band peak {mx:.1f} dB")
print("spread first->last:", f"{(max(res.values())-min(res.values()))*1000:.2f} ms")
