import numpy as np, soundfile as sf
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
print("shape", x.shape, "sr", sr, "dur", len(x)/sr)
m = x.mean(axis=1)
print("peak dBFS ch-max", 20*np.log10(np.max(np.abs(x))))
print("peak dBFS mono", 20*np.log10(np.max(np.abs(m))))
# exact zeros
nz = np.nonzero(m)[0]
print("first nonzero sample", nz[0], "%.6f s"%(nz[0]/sr))
print("last nonzero sample", nz[-1], "%.6f s"%(nz[-1]/sr))
# find long zero runs
z = (np.abs(m) < 1e-6).astype(int)
runs=[]; start=None
for i,v in enumerate(z):
    if v and start is None: start=i
    if not v and start is not None:
        runs.append((start,i)); start=None
if start is not None: runs.append((start,len(z)))
runs=[(a,b) for a,b in runs if (b-a)/sr > 0.005]
print("zero runs >5ms:", [(round(a/sr,4), round(b/sr,4)) for a,b in runs])
# envelope 1ms RMS
w=int(0.001*sr)
env=np.sqrt(np.convolve(m**2, np.ones(w)/w, mode='same'))
db=20*np.log10(np.maximum(env,1e-9))
# onsets: first sample above (max-40dB) after silence gaps
thr=-70
# print dB at times
for t in [0.0,0.35,0.38,0.39,0.40,0.41,0.45,0.5,1.0,1.5,2.0,2.5,2.55,2.58,2.60,2.62,2.65,2.7,3.0,4.0,5.0,5.4,5.55,5.58,5.59,5.60,5.61,5.65,5.9,6.1,6.15,6.18,6.199]:
    i=int(t*sr); print("t=%.3f  env=%6.1f dB"%(t, db[min(i,len(db)-1)]))
