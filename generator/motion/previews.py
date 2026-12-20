from pathlib import Path
import subprocess as sp,time,json
out=Path('previews');out.mkdir(exist_ok=True)
for i in range(1,25):
 k=f'{i:02}'
 while not Path('work/'+k+'.done').exists():time.sleep(5)
 if (out/(k+'.webm')).exists():continue
 f=next(Path('out').glob(k+'-*.mp4'))
 t={1:4.5,4:29,8:5,19:6,24:7}.get(i,5.0)
 sp.run(['ffmpeg','-v','error','-y','-threads','1','-filter_threads','1','-ss',str(t),'-i',f,'-t','7','-vf','scale=480:270,fps=24','-an','-c:v','libvpx-vp9','-threads','2','-cpu-used','5','-b:v','235k','-crf','34',out/'tmp.webm'],check=True)
 (out/'tmp.webm').replace(out/(k+'.webm'))
 print(k,flush=True)
