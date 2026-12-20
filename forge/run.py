import argparse, hashlib, json, pathlib, re, subprocess, sqlite3, wave, array, math, shutil
ROOT=pathlib.Path(__file__).resolve().parents[1]; M=ROOT/'generator/motion'; OUT=ROOT/'output'; OUT.mkdir(exist_ok=True)
def call(*args): subprocess.run([str(a) for a in args],check=True)
def digest(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,x):
 t=p.with_suffix('.tmp');t.write_text(json.dumps(x,indent=2));t.replace(p)
voices={'Mr. G':('en-us',28,145),'Denim':('en-us',42,165),'Ife':('en-us+f3',58,165),'Chloe':('en-us+f2',66,165),'Maya':('en-us+f4',70,160),'Tayo':('en-us',32,140),'Vizion':('en-us',38,145),'Gold':('en-us+f3',52,150),'Julián':('en-us',45,145),'Grandma':('en-us+f2',42,135),'Gray':('en-us',49,150)}
def compile_jobs():
 tracks=json.loads((M/'timeline.json').read_text())['tracks']; sections=(M/'backstage.md').read_text().split('## S')[1:]; jobs=[]
 for i,(track,section) in enumerate(zip(tracks,sections)):
  cue=re.search(r'Performance cue\*\* — (.*)',section)[1]; speaker,line=cue.split(' — ',1);speaker=speaker.split(',')[0]; lines=[(speaker,line)]
  if i==4:lines=[('Chloe','Clearance?'),('Maya','One napkin.')]
  if i==18:lines=[('Gray','I like this one.'),('Julián','Keep it. Let’s see where it goes.')]
  frames=round((track['performance']-track['chapter'])*24)
  jobs.append(dict(id=f'S{i:02}',track=track['n'],title=track['title'],frames=frames,lines=lines,source_sha256=digest(M/'backstage.md')))
 assert len(jobs)==24 and all(j['frames']>0 for j in jobs)
 save(OUT/'jobs.json',jobs);return jobs
def render(j):
 folder=OUT/j['id'];folder.mkdir(exist_ok=True); wav=folder/'dialogue.wav'; receipt=folder/'receipt.json'; key=hashlib.sha256(json.dumps([j,voices],sort_keys=True).encode()).hexdigest()
 if receipt.exists() and wav.exists():
  old=json.loads(receipt.read_text())
  if old['key']==key and old['sha256']==digest(wav):return old
 sr=48000; samples=array.array('h',[0])*round(j['frames']*sr/24); pos=sr//2; cues=[]
 for i,(speaker,line) in enumerate(j['lines']):
  v,p,s=voices[speaker]; raw=folder/f'line{i}.wav'; pcm=folder/f'line{i}.pcm';call('espeak','-v',v,'-p',p,'-s',s,'-w',raw,line);call('ffmpeg','-v','error','-y','-i',raw,'-ar',sr,'-ac',1,'-f','s16le',pcm)
  a=array.array('h');a.frombytes(pcm.read_bytes());end=pos+len(a)
  if end>len(samples)-sr//4:raise ValueError(f'{j["id"]}: dialogue exceeds slot')
  samples[pos:end]=a;cues.append(dict(speaker=speaker,start_frame=round(pos*24/sr),end_frame=round(end*24/sr),text=line));pos=end+sr//3;raw.unlink();pcm.unlink()
 with wave.open(str(wav),'wb') as w:w.setparams((1,2,sr,0,'NONE','not compressed'));w.writeframes(samples.tobytes())
 step=sr//24; env=[round(math.sqrt(sum(x*x for x in samples[k:k+step])/step)/32768,5) for k in range(0,len(samples),step)]
 save(folder/'mouth-envelope.json',{'type':'amplitude-only','fps':24,'values':env,'dialogue':cues})
 r={'id':j['id'],'key':key,'sha256':digest(wav),'frames':j['frames'],'G0':'source hashed','G1':'synthetic voice; rights review pending','G2':'speaker names preserved; voice approval pending','G3':'slot duration passed','G4':'phoneme alignment pending','G5':'scene render pending'};save(receipt,r);return r
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--scene');a=p.parse_args();jobs=compile_jobs();db=sqlite3.connect(OUT/'queue.sqlite');db.execute('create table if not exists jobs(id text primary key,status text,detail text)')
 for j in jobs:
  if a.scene and a.scene!=j['id']:continue
  try:r=render(j);status='voice_draft';detail=json.dumps(r)
  except Exception as e:status='failed';detail=str(e)
  db.execute('insert or replace into jobs values(?,?,?)',(j['id'],status,detail));db.commit();print(j['id'],status,flush=True)
 save(OUT/'voice-passports.json',{k:{'engine':'espeak','voice':v[0],'pitch':v[1],'speed':v[2],'approval':'draft'} for k,v in voices.items()})
 if db.execute("select count(*) from jobs where status='failed'").fetchone()[0]:raise SystemExit(1)
