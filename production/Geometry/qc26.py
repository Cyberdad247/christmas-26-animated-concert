from pathlib import Path
import subprocess as sp,json,numpy as np,csv,hashlib
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,avg_frame_rate,nb_frames,duration,start_time:format_tags=title,artist','-of','json',str(f)],stderr=sp.DEVNULL))
def pcm(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(f),'-map','0:a','-ar','12000','-ac','1','-f','f32le','-']),np.float32)
def qc(i):
 if not __debug__: raise RuntimeError("Use Python without -O for validation")
 Path("work").mkdir(exist_ok=True)
 p=Path('films/T%02d.mp4'%i);s=Path('media')/json.load(open(f'packets/{i:02}.json'))['audio'];info=probe(s)['format']['tags'];t=json.load(open(f'packets/{i:02}.json'))
 v,a=probe(p)["streams"]
 x,y=pcm(s),pcm(p)
 assert v['avg_frame_rate']=='24/1' and v['start_time']==a['start_time']=='0.000000'
 assert abs(len(x)/12000-float(a['duration']))<.01
 assert 0<=int(v['nb_frames'])-len(x)/500<1.001
 assert info['artist']=='1vizionrecords' and ' '.join(info['title'].split()).lower()==' '.join(t['title'].split()).lower(),(info,t['title'])
 cs=[];lags=[]
 for frac in (.025,.25,.5,.75,.975):
  k=int(len(x)*frac);u=x[k:k+12000];w=y[k:k+12000];z=np.fft.irfft(np.fft.rfft(w,32768)*np.fft.rfft(u,32768).conj(),32768)
  lag=int(z.argmax());lags.append(min(lag,32768-lag));cs.append(round(float(z.max()/np.linalg.norm(u)/np.linalg.norm(w)),5))
 row=[i,info['title'],info['artist'],len(x)/12000,int(v['nb_frames']),max(lags),min(cs),hashlib.sha256(s.read_bytes()).hexdigest(),hashlib.sha256(p.read_bytes()).hexdigest()]
 Path(f'work/{i}.json').write_text(json.dumps(row));print(row[:7],flush=True);return row
if __name__=='__main__':
 import sys
 for i in map(int,sys.argv[1:]):
  row=qc(i)
  if row[5] or not np.isfinite(row[6]) or row[6]<.95:raise RuntimeError(row[:7])
