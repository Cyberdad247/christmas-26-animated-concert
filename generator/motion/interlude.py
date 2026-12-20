from pathlib import Path
import math,json,subprocess as sp
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import re
p=Path('filmwork');p.mkdir(exist_ok=True)
sections=Path('backstage.md').read_text().split('## S')[1:]
def font(size,italic=False):
 return ImageFont.truetype('fonts/'+('PlayfairDisplay_400Regular_Italic.ttf' if italic else 'Montserrat_700Bold.ttf'),size)
def label(d,txt,y,w,sz,col,ital=False):
 while font(sz,ital).getlength(txt)>w:sz-=1
 d.text((480,y),txt,anchor='mm',font=font(sz,ital),fill=col)
def score(n,dur):
 sr=48000
 a=np.zeros((sr*dur,2))
 tones=[[0,4,7,11,14],[5,9,12,16,19],[-3,0,4,7,11],[7,11,14,17,21]][n%4]
 for j,tone in enumerate(tones):
  x=np.arange(len(a))/sr;hz=220*2**(tone/12)
  a+=((.039*np.sin(2*np.pi*x*hz)+.011*np.sin(4*np.pi*x*hz))*(1-np.exp(-x*3))*np.exp(-x*.35))[:,None]
 for j,i in enumerate([0,2,1,3,4,2,3,1,0,2,4,3,1,2,0,1]):
  offset=int(sr*(.07+j*.49));x=np.arange(len(a)-offset)/sr;omega=2*math.pi*440*2**(tones[i]/12)*x
  y=(.17*np.sin(omega)+.046*np.sin(2.002*omega)+.026*np.sin(3.015*omega)*np.exp(-x*6))*np.exp(-x*2.25)*(1-np.exp(-x*130))
  a[offset:]+=y[:,None]*np.array([1,.62] if j%2 else [.62,1])
 a*=np.minimum(1,(len(a)-np.arange(len(a)))/(sr*1.2))[:,None]
 (np.clip(a,-1,1)*32767).astype('<i2').tofile(p/f's{n:02}.pcm')
def card(n):
 dest=p/f's{n:02}.mp4'
 if dest.exists():return
 dur=12 if n in (0,23,24) else 9
 score(n,dur)
 img=Image.new('RGB',(960,540));d=ImageDraw.Draw(img)
 for j in range(540):
  l=math.sin(math.pi*j/540);d.line((0,j,960,j),fill=(7+int(7*l),12+int(16*l),27+int(26*l)))
 rng=np.random.default_rng(n)
 for i in range(250):
  x,y=rng.integers(0,960),rng.integers(0,540)
  if 98<x<862 and 70<y<465:continue
  r=rng.choice([1,1,2]);d.ellipse((x-r,y-r,x+r,y+r),fill=['#436283','#967749','#e5c377'][i%3])
 gold='#f6ce83';cream='#fff4dd';blue='#9fc8df'
 for y in [127,405]:
  d.line((315,y,459,y),fill='#986c3a');d.line((501,y,645,y),fill='#986c3a')
  d.polygon([(480,y-10),(484,y-2),(493,y),(484,y+2),(480,y+10),(476,y+2),(467,y),(476,y-2)],fill=gold)
 if n==24:
  label(d,'1 V I Z I O N R E C O R D S',78,760,18,gold)
  label(d,'Christmas 26',209,800,77,cream,True)
  label(d,'Made by Invisioned Marketing Inc.',301,810,27,gold)
  label(d,'Dreams don’t come true. Visions do.',355,810,21,blue)
  label(d,'T H E   E N D',464,800,16,gold)
 else:
  s=sections[n];setup=re.search(r'Setup\*\* — (.*)',s)[1]
  speaker,quote=re.search(r'Performance cue\*\* — (.*)',s)[1].split(' — ',1)
  if n==4:quote='Clearance?     Maya — One napkin.'
  heading={0:'CHRISTMAS 26    /    CALL TIME',6:'ACT II    /    HEARTS',12:'ACT III    /    THE LONG NIGHT',17:'ACT IV    /    DAWN',23:'CURTAIN CALL    /    ENCORE'}.get(n,'B A C K S T A G E     /     '+str(n).zfill(2))
  label(d,heading,76,810,19,gold)
  label(d,setup,192,820,30,cream,True)
  label(d,speaker.upper(),266,790,16,blue)
  label(d,'“'+quote+'”',333,826,34,cream)
  title=json.load(open(f'work/{n+1:02}.json'))['title']
  label(d,f'{n+1:02}    /    '+title.upper(),466,800,18,gold)
 img.save(p/'card.png')
 sp.run(['ffmpeg','-y','-v','error','-filter_threads','1','-i',p/'card.png','-vf',f"zoompan=z='1+0.00019*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={dur*24}:fps=24:s=960x540,fade=in:d=0.48,fade=out:st={dur-.64}:d=0.6,format=yuv420p",'-c:v','libx264','-threads','2','-preset','veryfast','-crf','18','-video_track_timescale','24000',p/'card.mp4'],check=True)
 (p/'card.mp4').replace(dest)
 print(n,flush=True)
if __name__=='__main__':
 for n in range(25):card(n)
