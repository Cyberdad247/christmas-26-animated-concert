import numpy as np,subprocess as sp
x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i','song.mp3','-ar','24000','-ac','1','-f','f32le','-']),np.float32)
print(len(x)/24000)
a=np.pad(x,(0,-len(x)%1000)).reshape(-1,1000)
s=abs(np.fft.rfft(a*np.hanning(1000)))
b=np.array([np.linalg.norm(s[:,l:h],axis=1) for l,h in [(1,5),(6,120),(140,400)]]).T
b=np.clip(b/np.percentile(b,97,axis=0),0,1)
b.astype('f').tofile('env')
print(' '.join('%d:%d%d%d'%(i//24,*np.round(9*b[i:i+120].mean(axis=0))) for i in range(0,len(b),120)))
