from pathlib import Path
import subprocess as sp,json,time,csv,hashlib,zipfile
p=Path('filmwork')
def wait(f):
 while not f.exists():time.sleep(3)
def ff(*args):
 sp.run(['ffmpeg','-nostdin','-y','-v','error','-filter_threads','1','-threads','2',*args],check=True)
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
def digest(f):
 with f.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def compact(f,key):
 dest=p/(key+'-small.mp4')
 if not dest.exists():
  ff('-i',f,'-map','0:v','-an','-vf','scale=640:360:flags=bicubic,setsar=1','-c:v','libx264','-threads','3','-preset','veryfast','-b:v','454k','-maxrate','740k','-bufsize','1480k','-pix_fmt','yuv420p','-video_track_timescale','24000',p/'proxy.mp4')
  (p/'proxy.mp4').replace(dest)
 assert int(probe(dest)['streams'][0]['nb_frames'])==int(probe(f)['streams'][0]['nb_frames'])
 return dest
def pack(rows):
 a,b=rows[0][0],rows[-1][0];dest=Path('Christmas26-3D-'+a+'-'+b+'.zip')
 if dest.exists():return
 tmp=dest.with_suffix('.tmp')
 with zipfile.ZipFile(tmp,'w') as z:
  for r in rows:z.write('out/'+r[3],r[3])
  z.writestr('Checksums.sha256',''.join(r[-2]+'  '+r[3]+'\n' for r in rows))
 with zipfile.ZipFile(tmp) as z:
  for r in rows:
   with z.open(r[3]) as stream:assert hashlib.file_digest(stream,'sha256').hexdigest()==r[-2]
 tmp.replace(dest);print(dest,dest.stat().st_size,flush=True)
def build():
 rows=[];total=0;meta=[';FFMETADATA1','title=Christmas 26 • Sculta Concert','artist=1vizionrecords','album=Christmas 26'];files=[];starts=[]
 for i in range(25):
  s='s%02d'%i
  card=p/(s+'.mp4');wait(card);frames=int(probe(card)['streams'][0]['nb_frames'])
  files.append((card,compact(card,s),p/(s+'.pcm'),frames))
  if i==24:
   meta+=['[CHAPTER]','TIMEBASE=1/24','START='+str(total),'END='+str(total+frames),'title=Credits']
   total+=frames;break
  k='%02d'%(i+1);wait(Path('work/'+k+'.done'))
  row=json.load(open('work/'+k+'.qc'));row[4]='Sculta 3D + footage' if i+1 in [1,4,8,19] else 'Sculta 3D';rows.append(row);f=Path('out')/row[3]
  assert row[-1]=='PASS' and digest(f)==row[-2]
  if len(rows)%3==0:pack(rows[-3:])
  data=json.load(open('work/'+k+'.json'))
  source=Path('../../audio')/data['file']
  raw=p/(k+'.pcm');cnt=int(row[8])
  if not raw.exists():
   ff('-i',source,'-vn','-ar','48000','-ac','2','-f','s16le',raw)
   assert abs(raw.stat().st_size-cnt*8000)<=8200
   with raw.open('ab') as fh:fh.truncate(cnt*8000)
  master=p/(k+'.mp4')
  if not master.exists():ff('-i',f,'-an','-map','0:v','-c:v','copy','-video_track_timescale','24000',master)
  files.append((master,compact(master,k),raw,cnt))
  starts.append(total+frames)
  meta+=['[CHAPTER]','TIMEBASE=1/24','START='+str(total),'END='+str(total+frames+cnt),'title='+k+' • '+row[1]+(' (Remix)' if i+1 in [10,11,14,21] else '')]
  total+=frames+cnt
  print('assembled',k,total,flush=True)
 with open('Christmas26-3D-QC.csv','w') as stream:
  writer=csv.writer(stream);writer.writerow(next(csv.reader(open('results.csv'))));writer.writerows(rows)
 (p/'chapters.txt').write_text('\n'.join(meta)+'\n')
 (p/'starts.json').write_text(json.dumps(starts))
 with (p/'mixed.pcm').open('wb') as mix:
  for _,__,raw,frames in files:
   assert raw.stat().st_size==frames*8000,raw
   mix.write(raw.read_bytes())
 for v,name,rate in [(1,'Christmas26-Film','132k'),(0,'Christmas26-Full-540p','192k')]:
  final=Path(name+'.mp4')
  if final.exists():continue
  (p/'order.txt').write_text(''.join("file '"+entry[v].name+"'\n" for entry in files))
  ff('-f','concat','-safe','0','-i',p/'order.txt','-f','s16le','-ar','48000','-ac','2','-i',p/'mixed.pcm','-i',p/'chapters.txt','-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a',rate,'-movflags','+faststart',p/'film.mp4')
  info=probe(p/'film.mp4');video,audio=info['streams'][:2]
  print(name,total,video['nb_frames'],video['duration'],audio['duration'],len(info['chapters']),flush=True)
  assert int(video['nb_frames'])==total and len(info['chapters'])==25 and abs(float(video['duration'])-float(audio['duration']))<.05
  (p/'film.mp4').replace(final)
if __name__=='__main__':build()
