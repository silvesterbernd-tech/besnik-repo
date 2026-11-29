import numpy as np, soundfile as sf
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
def env(t0,t1,step=0.005,w=0.005):
    for t in np.arange(t0,t1,step):
        a=int(t*sr); b=int((t+w)*sr)
        seg=m[a:b]
        r=np.sqrt(np.mean(seg**2)) if len(seg) else 0
        print("t=%.3f  %6.1f dB"%(t, 20*np.log10(max(r,1e-9))))
print("--- onset region 2.55-2.75 (5ms windows)")
env(2.55,2.75)
print("--- 2.75-3.30")
env(2.75,3.30,0.05,0.05)
print("--- near cut 5.45-5.60 (2ms windows)")
env(5.45,5.6001,0.002,0.002)
print("--- raw samples 5.575-5.600")
a=int(5.575*sr); b=int(5.600*sr)
seg=m[a:b]
print("max abs in final 25ms: %.6f (%.1f dBFS)"%(np.max(np.abs(seg)), 20*np.log10(np.max(np.abs(seg)))))
print("last 10 samples:", np.array2string(m[b-10:b], precision=5))
print("--- raw samples 0.395-0.420 clap onset")
a=int(0.395*sr); b=int(0.420*sr)
print("first 40 after onset:", np.array2string(m[int(0.4*sr):int(0.4*sr)+40], precision=5))
