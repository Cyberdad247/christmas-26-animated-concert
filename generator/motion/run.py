from pathlib import Path
import json,subprocess as sp,time,sys
import render,qc
for n in range(1,25):
 k=f'{n:02}'; tag=Path('work/'+k+'.done')
 if tag.exists():continue
 render.render(n)
 dest=next(Path('out').glob(k+'-*.mp4'))
 qc.test(dest)
 row=json.load(open('work/'+k+'.qc'))
 assert row[-1]=='PASS',row
 sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',dest,'-f','null','-'],check=True)
 tag.touch();print(k,'verified',flush=True)
