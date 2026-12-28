"""python tools/snaps.py <film.mp4>: single pictures that differ far more from the one before than their neighbors do, away from the cuts."""
import sys,subprocess,numpy as np,imageio_ffmpeg,json; sys.path.insert(0,__file__.replace('snaps.py','')); import timing as T
AT=T.AT
r=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-threads','3','-skip_loop_filter','all','-i',sys.argv[1],'-vf','scale=128:72:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
x=np.frombuffer(r,np.uint8).reshape(-1,72,128,3).astype(np.int16); D=np.array([0]+[np.abs(b-a).mean() for a,b in zip(x,x[1:])]); M=np.array([0]+[np.sort(np.abs(b-a).mean(2).ravel())[-120:].mean() for a,b in zip(x,x[1:])]); cut=[round(v*24) for v in AT.values()]
print(len(x),'pictures'); out=[]
for f in range(4,len(x)-4):
    if min(abs(f-c) for c in cut)<=1: continue
    n=np.r_[M[f-3:f],M[f+1:f+4]]; m=np.sort(n)[-2]
    if M[f]>1.6*m+6: out.append((round(float(M[f]/(m+1)),1),f))
for q,f in sorted(out,key=lambda z:z[1]): n=max((v,k) for k,v in AT.items() if v<=f/24+1e-6); print(f'{f} {int(f/24)//60}:{f/24%60:05.2f} {n[1]} +{f/24-n[0]:.2f}s  change {M[f]:.0f}, neighbors {np.sort(np.r_[M[f-3:f],M[f+1:f+4]])[-2]:.0f}')
