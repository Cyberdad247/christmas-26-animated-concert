from pathlib import Path
import numpy as np,subprocess as sp,json,math,sys,os
from PIL import Image,ImageFilter,ImageDraw,ImageOps,ImageFont
art=[[56,57,27,55],[58,59],[54],[4],[52,53],[50,51],[7],[8],[47,61,46],[48,49],[62,63],[12],[40,41,44],[42,43,45],[35,36],[37,38],[33,34],[32,31],[28,29],[26],[25],[23],[24]]
def font(sz,it=False):
 return ImageFont.truetype('Geometry/fonts/'+('playfair-display/PlayfairDisplay_400Regular_Italic' if it else 'montserrat/Montserrat_400Regular')+'.ttf',sz)
def run(i):
 d=f'work/{i}';t=json.load(open(f'packets/{i:02}.json'));src=Path('media')/t['audio'];title=t['title']
 x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',src,'-map','0:a','-ac','1','-ar','24000','-f','f32le','-']),np.float32)
 n=math.ceil(len(x)/1000)
 s=np.abs(np.fft.rfft(np.pad(x,(0,1000*n-len(x))).reshape(-1,1000)*np.hanning(1000)))
 edges=np.r_[np.arange(1,12),np.round(np.geomspace(12,460,25)).astype(int)]
 a=np.stack([np.linalg.norm(s[:,lo:hi],axis=1) for lo,hi in zip(edges,edges[1:])],1)
 np.clip(a/(np.percentile(a,98,axis=0)+.00001),0,1).astype('f').tofile(d+'.env')
 print(i,len(x)/24000,n,flush=True)
 for num,ref in enumerate(art[i-1]):
  im=Image.open(Path('references')/json.load(open('Geometry/names.json'))[str(ref)] if ref>=22 else f'art/{ref:02}.jpg').convert('RGB')
  bg=Image.blend(Image.new('RGB',(960,540),(2,7,22)),ImageOps.fit(im,(960,540)).filter(ImageFilter.GaussianBlur(24)),.29)
  g=ImageDraw.Draw(bg);gold='#f0c881'
  for cx,top,sub in [(150,'CHRISTMAS 26',f'ACT {t["act"]}    /    TRACK {i:02}'),(810,'1vizionrecords','Made by Invisioned Marketing Inc.')]:
   g.text((cx,59),top,font=font(17),anchor='mm',fill=gold)
   g.text((cx,461),sub,font=font(12),anchor='mm',fill='#f4eae1')
   g.line((cx-82,87,cx+82,87),fill='#987955')
   g.polygon([(cx,82),(cx+4,87),(cx,92),(cx-4,87)],fill=gold)
  m=ImageOps.contain(im,(368,489));X=480-m.width//2;Y=265-m.height//2
  if m.height<395:
   size=30
   while font(size,True).getlength(title)>380:size-=1
   g.text((480,470),title,font=font(size,True),fill='#fff1dc',anchor='mm')
   Y=min(Y,433-m.height)
  g.rectangle((X-4,Y-4,X+m.width+3,Y+m.height+3),outline=gold)
  bg.paste(m,(X,Y));g.line((28,519,932,519),fill='#755f44')
  if num==0:bg.save(d+'.jpg')
  sp.run(['ffmpeg','-y','-v','error','-f','rawvideo','-s','960x540','-pix_fmt','rgb24','-i','-','-threads','1','-pix_fmt','yuv420p','-f','rawvideo',d+f'-{num}.yuv'],input=bg.tobytes(),check=True)
 p=sp.Popen(['./stream',str(i),str(n),str(len(art[i-1]))],stdout=sp.PIPE)
 sp.run(['ffmpeg','-y','-v','error','-f','rawvideo','-s','960x540','-pix_fmt','yuv420p','-r','24','-i','-','-i',src,'-map','0:v','-map','1:a','-map_metadata','-1','-metadata','title='+title,'-metadata','artist=1vizionrecords','-c:v','libx264','-crf','20','-preset','veryfast','-threads','2','-c:a','aac','-b:a','192k','-movflags','+faststart',f'films/T{i:02}.mp4'],stdin=p.stdout,check=True)
 assert p.wait()==0
if __name__=='__main__':
 Path('films').mkdir(exist_ok=True)
 Path('work').mkdir(exist_ok=True)
 for n in map(int,sys.argv[1:]):
  if not 1<=n<=23:raise ValueError(n)
  run(n)
