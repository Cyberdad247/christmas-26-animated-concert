from PIL import Image,ImageDraw,ImageFont,ImageChops
import random,math,numpy as np,subprocess as sp,wave,functools,sys
from pathlib import Path
from math import sin,cos,pi
random.seed(81)
@functools.cache
def font(n,b=False):
 return ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
def label(x,y,s,size,col,b=False):d.text((x,y),s,font=font(size,b),anchor='mm',fill=col)
def box(x,y,X,Y,c,r=0):d.rounded_rectangle((x,y,X,Y),r,fill=c)
def line(p,c,w=1):d.line(p,c,w)
def clip(a):return min(1,max(0,a))
def fade(t):u=clip(t);return u*u*(3-2*u)
white='#fff6e6';amber='#ffc477';steel='#92b9d7'
bg=Image.new('RGB',(960,540));d=ImageDraw.Draw(bg)
for y in range(540):line((0,y,960,y),(8+y//20,19+y//10,43+y//6))
for i in range(130):
 x=random.randrange(960);y=random.randrange(180);d.point((x,y),white)
d.ellipse((755,34,831,110),fill='#e1ebeb')
for i in range(28):
 x=i*37;y=random.randrange(117,210);box(x,y,x+35,350,'#223a5a');box(x+9,y-10,x+14,y,'#203654')
 for j in range(4):
  for k in range(3):
   if random.random()<.37:box(x+4+k*10,y+10+20*j,x+7+k*10,y+17+20*j,'#b99377')
for i in range(8):
 x=i*128-30;y=random.randrange(175,227);c=random.choice(['#16243e','#203657','#274368'])
 box(x,y,x+124,336,c);d.polygon([(x-7,y),(x+60,y-54),(x+128,y)],fill=c);line((x-7,y,x+60,y-54,x+128,y),'#a7bed4',6)
 for k in range(3):
  box(x+13+k*38,y+12,x+32+k*38,y+44,'#101a35')
  box(x+15+k*38,y+14,x+30+k*38,y+42,random.choice(['#f9bc7d','#536987','#a88577']))
  line((x+22+k*38,y+12,x+22+k*38,y+43),c,2);line((x+13+k*38,y+26,x+32+k*38,y+26),c,2)
 box(x+42,282,x+80,334,'#111e35');box(x+49,287,x+73,304,'#ae8760')
box(0,331,960,540,'#7d9ebe')
for j in range(170):
 x=random.randrange(960);y=random.randrange(333,405);line((x,y,x+random.randrange(2,48),y),'#abc1d0')
for x in [210,480,750]:
 box(x-5,166,x+5,364,'#0a1628');box(x-13,323,x+13,366,'#0b172c',4);box(x-24,360,x+24,372,'#0a1628',5)
 d.polygon([(x-50,95),(x,52),(x+50,95),(x+30,183),(x-30,183)],fill='#08152a')
 line((x-49,94,x,53,x+49,94),'#ced9e3',5)
 box(x-7,39,x+7,56,'#101e34',6)
 box(x-56,92,x+56,100,'#0a1424',3);box(x-35,174,x+35,184,'#091323',4)
snow=[(random.randrange(960),random.randrange(450),random.random()) for _ in range(230)]
yy,xx=np.mgrid[-135:136,-135:136];g=np.exp(-(xx*xx+yy*yy)/6100)
@functools.cache
def halo(k,blue):
 return Image.fromarray((g[:,:,None]*np.array([72,130,185] if blue else [204,123,37])*k/28).astype('uint8'))
notes=[(10,587.33),(15,739.99),(23.5,587.33),(24.2,739.99),(24.9,880)]
lines=[(0,2.7,'LIGHTING WING','The boulevard, between numbers.'),(2.7,5.1,'HOODED BOY','Director wants two-a.m. quiet.'),(5.1,6.7,'ORANGE BOMBER','One more light?'),(6.7,9.1,'DENIM BOY','That’s the other way on the fader.'),(11.1,13.7,'DENIM BOY','Did you patch her into our board?'),(16,17.9,'SHORT-HAIRED BOY','She’s acoustic.'),(18,21.6,'ORANGE BOMBER','That’s a very advanced acoustic.'),(26.4,29.6,'HOODED BOY','Fine. She IS the lighting design.'),(30,34,'DENIM BOY  /  HEADSET','Violin gets the street. We’re on standby.')]
p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','24','-i','-','-preset','veryfast','-pix_fmt','yuv420p','-crf','17','-c:v','libx264','stage.mp4'],stdin=sp.PIPE)
for f in range(960):
 t=f/24;im=bg.copy();d=ImageDraw.Draw(im)
 for i,x in enumerate([210,480,750]):
  off=[9.1,14.1,22][i];on=[10,15,24.9][i];level=1-fade((t-off)*4)
  v=(level+(1-level)*fade((t-on)*5))*(1-fade((t-22)*5))+fade((t-23.5-.7*i)*6)
  v*=1-fade((t-34-i*.85)*.48);blue=t>on
  col=tuple(int(a*(1-v)+b*v) for a,b in zip([22,41,67],[193,229,255] if blue else [255,199,94]))
  d.polygon([(x-39,102),(x+39,102),(x+26,172),(x-26,172)],fill=col)
  line((x,100,x,175),'#0e1e33',4);line((x-35,140,x+35,140),'#0e1e33',3)
  im.paste(ImageChops.add(im.crop((x-135,0,x+136,271)),halo(round(28*v),blue)),(x-135,0))
  d=ImageDraw.Draw(im)
 for x,y,k in snow:
  X=x+20*sin(t*.75+x);Y=(y+t*(15+k*38))%440-20;r=k*1.75
  d.ellipse((X-r,Y-r,X+r,Y+r),fill='#e5edf7')
 box(0,392,960,540,'#081222');line((0,392,960,392),steel)
 for i,x in enumerate([64,112,160]):
  box(x-3,425,x+3,502,'#2b4259',3)
  v=1-fade((t-[9.1,14.1,22][i])*4)
  y=500-70*v;box(x-14,y-6,x+14,y+6,'#bcd0e3',2);line((x-11,y,x+11,y),'#1d324b')
 line((211,415,211,518),'#344e69')
 for a,z,s,l in lines:
  if a<=t<z:label(575,433,s,15,amber,True);label(575,478,l,28,white)
 if 34<=t:label(575,457,'S T A N D B Y',15,steel)
 if 0<=t<2.7:label(480,34,'S 0 1     /     T H E   L I G H T I N G   D E S I G N',16,white,True)
 p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
rate=48000
def audio(file):return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',file,'-map','0:a','-ac','2','-ar','48000','-f','f32le','-']),np.float32).reshape(-1,2)
a=np.zeros(40*rate);rng=np.random.default_rng(1)
for t,f in notes:
 x=np.arange(rate*2)/rate
 q=sum(np.sin(2*pi*f*k*x+.36*k*np.sin(34*x))/k**1.45 for k in range(1,10))
 a[int(t*rate):int(t*rate)+len(x)]+=.155*q*np.minimum(1,x*13)*np.exp(-x*1.64)
for t in [9.1,14.1,22]:
 x=np.arange(4800)/rate;a[int(t*rate):int(t*rate)+4800]+=.11*rng.normal(size=4800)*np.exp(-x*78)
z=np.vstack((audio(sys.argv[1])[-5*rate:],np.stack([a,a],1),audio(sys.argv[2])[:8*rate]))
z[:9600]*=np.linspace(0,1,9600)[:,None];z[-24000:]*=np.linspace(1,0,24000)[:,None]
with wave.open('transition.wav','wb') as w:w.setparams((2,2,rate,0,'NONE',''));w.writeframes((np.clip(z,-1,1)*32767).astype('<i2').tobytes())
