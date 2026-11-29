import numpy as np, soundfile as sf
x, sr = sf.read('one_chord_one_room.wav', always_2d=True)
m = x.mean(axis=1)
w=int(0.0005*sr)
print("=== broadband envelope, 0.5 ms windows, 2.596-2.640 ===")
for t in np.arange(2.596,2.640,0.0005):
    a=int(t*sr); seg=m[a:a+w]
    print(f"{t*1000:8.2f} ms: {20*np.log10(max(np.sqrt(np.mean(seg**2)),1e-12)):6.1f} dB")
