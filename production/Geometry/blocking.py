"""Track 1. Floor marks are design choices, not estimates of real performer locations."""
import numpy as np, math, subprocess as sp,csv,sys,json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from itertools import combinations
from math import sin,cos,pi,sqrt
src=sys.argv[1] if len(sys.argv)>1 else 'incoming/0.mp3'
start=2424; nf=960
names=['Jide','Tayo','Ife','B1','B2','B3','B4']
def ease(v):
 v=max(0,min(v,1));return v*v*(3-2*v)
def position(t,k):
 # Opposing flanks unwrap into a single ring without changing cyclic order
 left=[-151,-180,-209,-300,-325,-355,-380]
 a=(left[k]*(1-ease((t-102)/6))+(-116-k*360/7)*ease((t-102)/6))*pi/180
 # Coasting turn with a second loop of slower travel
 a+=2.9*ease((t-108)/14)+1.7*ease((t-123)/10)
 r=12/sqrt(2)-1.65*ease((t-113)/3)+1.7*ease((t-120)/3)-1.35*ease((t-130)/4)
 return np.array([r*cos(a),r*sin(a)])
P=np.array([[position((start+j)/24,k) for k in range(7)] for j in range(nf)])
def test(P):
 mins=[]
 for theta in [-5,0,5]:
  a=math.radians(theta);p=P@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])
  gap=min(np.linalg.norm(p[:,i]-p[:,j],axis=1).min() for i,j in combinations(range(7),2))
  # Each center can shift up to 0.2 m. Reserve 1 m for personal reach.
  bound=[gap-2.4,12-abs(p).max()-1.2,np.linalg.norm(p,axis=-1).min()-3.7]
  if not all(x>0 for x in bound):raise ValueError('Insufficient clearance')
  mins.append([theta,*map(float,bound)])
 return mins
m=test(P)
bad=P.copy();bad[0,0]=bad[0,1]
try:test(bad)
except ValueError:pass
else:raise RuntimeError('missed deliberate collision')
Path('clearance.json').write_text(json.dumps({'columns':['yaw_deg','reach_gap_m','edge_gap_m','tree_gap_m'],'bounds':m,'collision_fixture':'rejected','speed_max_m_s':float(np.linalg.norm(np.diff(P,axis=0),axis=-1).max()*24)},indent=2))
with open('marks.csv','w') as fh:
 w=csv.writer(fh);w.writerow(['source_frame','source_second','role','x_m','z_m'])
 for f,poses in enumerate(P):
  for name,pt in zip(names,poses):w.writerow([start+f,round((start+f)/24,6),name,*np.round(pt,5)])
if '--test' in sys.argv:sys.exit()
x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',src,'-map','0:a','-ar','24000','-ac','1','-f','f32le','-']),np.float32)
v=x.reshape(-1,1000) if len(x)%1000==0 else np.pad(x,(0,1000-len(x)%1000)).reshape(-1,1000)
b=np.abs(np.fft.rfft(v[start:start+nf]*np.hanning(1000)))[:,1:7].sum(1);b=np.clip(b/np.percentile(b,97),0,1)
from functools import lru_cache
@lru_cache(None)
def font(s):return ImageFont.truetype('DejaVuSans.ttf',s)
def tx(d,x,y,s,sz=16,c='#ffebc0',anc='la'):d.text((x,y),s,font=font(sz),fill=c,anchor=anc)
gold='#ffc966';ice='#75d9ff'
def circle(d,x,y,r,c,width=1):d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=width)
def screen(p):return tuple(np.array([679,264])+np.asarray(p)*18)
bg=Image.new('RGB',(960,540),'#081529');d=ImageDraw.Draw(bg)
for i in range(-12,13,2):
 for k in range(2):d.line([screen([i,j] if k else [j,i]) for j in [-12,12]],fill='#152e45')
d.rectangle((463,48,895,480),outline='#62738a')
r=216*(sqrt(2)-1)
for a in [-r,r]:
 d.line([679+a,48,679+a,480],fill='#375064');d.line([463,264+a,895,264+a],fill='#375064')
circle(d,679,264,216/sqrt(2),'#536176')
for i in range(97):
 a=i*2.4;rad=4.05*sqrt(i);x,y=679+rad*cos(a),264+rad*sin(a);d.ellipse((x-2,y-2,x+2,y+2),fill=gold)
tx(d,46,45,'1VIZIONRECORDS    /    01',15,gold)
tx(d,44,86,'jingle bell rock',39,'white')
tx(d,46,149,'CHORUS   /   FLOOR PLAN',16,'#a3c3da')
tx(d,46,290,'Resonance',19,gold);tx(d,46,322,'Breakout Boyz    B1 – B4',19,ice)
tx(d,46,372,'24 m square   ·   2 m grid',15,'#c3d3e3')
tx(d,46,397,'Gold Tree   ·   2.5 m radius',15,'#c3d3e3')
tx(d,46,493,'Made by Invisioned Marketing Inc.',14,'#9eb2c4')
tx(d,679,506,'AUDIENCE',13,'#b7c8da','mm')
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','24','-i','-','-ss','101','-t','40','-i',src,'-map','0:v','-map','1:a','-map_metadata','-1','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','Christmas26-Blocking.mp4'],stdin=sp.PIPE)
for j,row in enumerate(P):
 im=bg.copy();d=ImageDraw.Draw(im);t=101+j/24
 tx(d,46,202,next(title for end,title in [(105.23,'Opposing crews'),(108,'Open the ring'),(115,'Turn together'),(122,'Close in'),(130,'Open out'),(138,'Settle the circle'),(142,'Rap handoff')] if t<end),27)
 tx(d,46,248,'%02d:%02d:%02d    /    24 fps'%(t//60,t%60,j%24),16,'#c6d5e5')
 circle(d,679,264,48+38*b[j],gold,2)
 for i,v in enumerate(row):
  c=gold if i<3 else ice
  if j:d.line([screen(pt) for pt in P[max(0,j-22):j+1,i]],fill=c,width=2)
  x,y=screen(v);d.ellipse((x-20,y-20,x+20,y+20),fill='#0b2037',outline=c,width=2)
  tx(d,x,y,names[i],13,c,'mm')
 for k in range(70):
  z=b[min(nf-1,max(0,j+k-35))];d.line((46+5*k,457,46+5*k,457-24*z),fill=gold if k==35 else '#437997',width=3)
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
