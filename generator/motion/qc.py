from pathlib import Path
import json,subprocess as sp,sys,numpy as np,time,hashlib,csv
def audio(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ar','12000','-ac','1','-f','f32le','-']),np.float32)
def test(f):
 k=f.name[:2];n=int(k);d=json.load(open('work/'+k+'.json'))
 v,a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))['streams'][:2]
 p=Path('../../audio')/d['file']
 x=audio(f);y=audio(p)
 corr=np.corrcoef(x[:min(len(x),len(y))],y[:min(len(x),len(y))])[0,1]
 scores=[];lags=[]
 for j in np.linspace(36000,min(len(x),len(y))-60000,7,dtype=int):
  seg=x[j:j+24000];buf=y[j-96:j+24096]
  off=int(np.correlate(buf,seg,'valid').argmax());lags.append(abs(off-96))
  scores.append(np.corrcoef(seg,buf[off:off+24000])[0,1])
 cnt=int(v['nb_frames']);av=abs(float(v['duration'])-float(a['duration']))
 ok=abs(cnt-d['frames'])<=1 and av<.043 and corr>.96 and min(scores)>.96 and max(lags)<=1 and v['r_frame_rate']=='24/1'
 pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time','-of','csv=p=0',f]).decode()
 pts=sorted(float(l.split(',')[0]) for l in pts.splitlines() if l.strip())
 ok=ok and len(pts)==cnt and max(abs(t-i/24) for i,t in enumerate(pts))<.0001
 rec=[k,d['title'],d['artist'],f.name,'stage + pilot' if n in (8,19) else 'stage + prior footage' if n in (1,4) else 'stage',v['width'],v['height'],24,cnt,round(float(v['duration']),4),round(float(a['duration']),4),round(av*1000,2),round(float(corr),6),round(float(min(scores)),6),max(lags),hashlib.file_digest(f.open('rb'),'sha256').hexdigest(),'PASS' if ok else 'REVIEW']
 print(rec[:2],rec[-5:-2],rec[-1],flush=True)
 Path('work/'+k+'.qc').write_text(json.dumps(rec))
if __name__=='__main__':
 for arg in sys.argv[1:]:
  f=Path(arg)
  test(f)
  if json.loads(Path('work/'+f.name[:2]+'.qc').read_text())[-1]!='PASS':raise SystemExit('Review required')
