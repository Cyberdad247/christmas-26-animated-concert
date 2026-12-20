from pathlib import Path
import json,subprocess as sp,sys,re,concurrent.futures as cf,time
def render(n):
 p=f'work/{n:02}';d=json.load(open(p+'.json'));title=re.sub('[^A-Za-z0-9]+','-',d['title']).strip('-')
 dest=Path(f"out/{n:02}-{title}.mp4")
 if dest.exists():return
 begin=time.time();print('Start',n,flush=True)
 src=sp.Popen(['./show',str(n),d['tint']],stdout=sp.PIPE)
 args=['ffmpeg','-y','-v','error','-filter_complex_threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','bgra','-s','960x540','-framerate','24','-i','-','-i','../../audio/'+d['file']]
 vf=f"[0:v]fps=24,trim=end_frame={d['frames']},format=yuv420p"
 if n==1:
  args+=['-threads','2','-i','../../Christmas26-Bifrost.mp4']
  vf+="[a];[2:v]scale=960:540:flags=lanczos,setpts=PTS-STARTPTS+2091/24/TB[b];[a][b]overlay=eof_action=pass:enable='between(n,2091,2819)'"
 tmp=p+'-render.mp4'
 if n in (8,19):
  args+=['-threads','1','-i',p.replace('work/','work/pilot')+'.mp4']
  vf+=",scale=1280:720[a];[2:v]scale=1280:720,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];[a][b]overlay=eof_action=pass:enable='between(t,15,61)+between(t,77,126)+between(t,142,188)+between(t,201,216)'"
 if n==4:
  for j,(start,stop) in enumerate([(96,648),(1416,1944),(3840,4392)]):
   args+=['-threads','1','-reinit_filter','0','-ss',str(start/24),'-t',str((stop-start)/24),'-i','work/pilot04.mp4']
   vf+=f"[a{j}];[{j+2}:v]scale=960:540:flags=lanczos,format=yuv420p,setpts=PTS-STARTPTS+{start}/24/TB[b{j}];[a{j}][b{j}]overlay=eof_action=pass:enable='between(n,{start},{stop-1})'"
 args+=['-filter_complex',vf+'[v]','-map','[v]','-map','1:a:0','-c:v','libx264','-preset','veryfast','-threads','3','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-ar','48000','-b:a','192k','-metadata','title='+d['title']+' | Christmas 26','-metadata','artist=1vizionrecords','-metadata','track='+str(n)+'/24','-movflags','+faststart',tmp]
 r=sp.run(args,stdin=src.stdout);src.stdout.close();assert src.wait()==r.returncode==0
 Path(tmp).rename(dest);print('Done',n,round(time.time()-begin,2),dest.stat().st_size,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(3) as pool:list(pool.map(render,map(int,sys.argv[1:])))
