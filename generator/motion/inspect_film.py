import json,sys,subprocess as sp,numpy as np
from pathlib import Path
from assemble import probe,digest,p,wait
def check(name):
 f=Path(name+'.mp4');wait(f)
 starts=json.loads((p/'starts.json').read_text())
 info=probe(f);v,a=info['streams'][:2]
 assert len(starts)==24 and len(info['chapters'])==25
 assert abs(float(v['duration'])-float(a['duration']))<.05
 # Sample every song at opening, midpoint and tail against the input PCM.
 scores=[];offsets=[]
 for n,frame in enumerate(starts,1):
  raw=np.memmap(p/f'{n:02}.pcm',dtype='<i2',mode='r').reshape(-1,2)
  for second in (6,len(raw)//96000,len(raw)//48000-9):
   ref=raw[second*48000:(second+1)*48000].mean(axis=1)[::4]
   start=frame/24+second-.01
   out=sp.check_output(['ffmpeg','-v','error','-ss',f'{start:.8f}','-i',f,'-t','1.02','-map','0:a:0','-ar','48000','-ac','2','-f','s16le','-'])
   buf=np.frombuffer(out,dtype='<i2').reshape(-1,2).mean(axis=1)[::4]
   lag=int(np.correlate(buf,ref,'valid').argmax())
   sc=np.corrcoef(ref,buf[lag:lag+len(ref)])[0,1]
   scores.append(float(sc));offsets.append(abs(lag-120))
   assert sc>.93 and abs(lag-120)<10,(n,second,sc,lag)
  print(n,round(min(scores),4),max(offsets),flush=True)
 sp.run(['ffmpeg','-v','error','-xerror','-threads','4','-i',f,'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
 result=dict(file=f.name,frames=int(v['nb_frames']),duration=v['duration'],width=v['width'],height=v['height'],chapters=len(info['chapters']),audio_windows=len(scores),min_correlation=min(scores),max_offset_samples_12khz=max(offsets),sha256=digest(f))
 Path(name+'.json').write_text(json.dumps(result,indent=2));print(result)
if __name__=='__main__':check(sys.argv[1])
