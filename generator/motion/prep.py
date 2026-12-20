from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
from pathlib import Path
import subprocess as sp, json,numpy as np,math,sys
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
W,H=960,540
files=json.load(open("names.json"))
titles=["Jingle Bell Rock","Silver","Coming to Town","Mr. Grinch","Santa Claus","Jingle Bells","Gilded Winter","Rudolph Red Nose","Only You Under My Tree","Gettin’ Nuttin’ for Christmas","Only You Under My Tree","Last December","Last Christmas","North Pole Bounce","Alone December","Dancing Around the Tree","Most Wonderful Time","Joy to the World","What’s This","Best for Him","Best 4 Him, Part 2","Let It Fall","Please Get Here"]
images=[[13,20,12,28],[39,35,39,3],[13,28,15,3],[8,5,6,3],[15,13,17,3],[28,20,13,15],[35,39,3,35],[13,28,3,13],[19,18,17,19],[5,5,5,5],[17,19,18,17],[20,18,30,33],[30,33,18,33],[6,8,20,8],[22,39,22,35],[0,20,0,35],[35,13,35,3],[3,18,35,3],[35,13,3,35],[25,25,25,25],[25,12,28,12],[35,39,35,39],[13,12,28,3]]
tints=['eea549','7acafb','f43e55','5ace71','efa34e','49d6d1','f7bd4f','f54063','df4063','62d694','42dab1','879dff','e94972','40e2e8','739ad2','f59044','e8a95f','ffd686','fb8549','59d6b5','be73fc','7ccfff','d069f3']
titles.append("This Christmas")
images.append([39,35,30,3])
tints.append("65c9ff")
def font(s,bold=False):
 path='fonts/'
 return ImageFont.truetype(path+('Montserrat_700Bold.ttf' if bold else 'PlayfairDisplay_400Regular_Italic.ttf'),s)
def color(s):return np.array(list(bytes.fromhex(s)),np.float32)
def write(im,path):
 Path(path).write_bytes(im.convert("RGBA").tobytes('raw','BGRA'))
def assets(n):
 p=f'work/{n:02}';title=titles[n-1];tint=color(tints[n-1]);data=json.load(open(next(Path('../packets').glob(f'{n:02}-*.json'))))
 acts={"london_frost":"London Frost  /  1vizionrecords",'julian_sol':'Sir Julián Sol','tri':'TRI','mr_g':'Mr. G','resonance':'Resonance','breakout_boyz':'Breakout Boyz','vizion_wealth':'Vizion Wealth'}
 artists='   ×   '.join(acts[k] for k in data['headline_cast'])
 m=next(Path('../../audio').glob(f'{n:02}*'))
 wav=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',m,'-vn','-ar','12000','-ac','1','-f','f32le','-']),np.float32)
 N=math.ceil(len(wav)/500);L=(N+1)//2
 x=np.pad(wav,(0,L*1000-len(wav))).reshape(-1,1000)
 spec=abs(np.fft.rfft(x*np.hanning(1000)))
 def norm(v):return np.clip((v-np.percentile(v,6))/(np.percentile(v,95)-np.percentile(v,6)+1e-9),0,1)
 bass=norm(np.log1p(spec[:,3:15].sum(1)));voice=norm(np.log1p(spec[:,25:220].sum(1)))
 flux=norm(np.maximum(np.diff(np.sqrt(spec),axis=0,prepend=0),0).sum(1))
 env=gaussian_filter1d(bass,.65)
 onset=.6*flux+.4*bass
 ac=np.correlate(onset-onset.mean(),onset-onset.mean(),'full')[L-1:]
 period=int(np.argmax(ac[5:10])+5)
 beats,_=find_peaks(onset,distance=period*.72,prominence=.14)
 beats=np.unique(np.r_[0,beats,L]);beats=np.unique(np.r_[beats,*[np.arange(a+period,b-2,period) for a,b in zip(beats,beats[1:]) if b-a>period*1.6]]).astype(int)
 phase=np.interp(np.arange(L),beats,np.arange(len(beats)))
 bands=np.array([norm(np.log1p(spec[:,i:j].mean(1))) for i,j in zip([2,6,10,16,24,40,60,90,130,190,265,360],[6,10,16,24,40,60,90,130,190,265,360,490])])
 np.savetxt(p+'.cue',np.c_[phase,env,flux,voice,bands.T],fmt='%.4f')
 Path(p+'.json').write_text(json.dumps(dict(track=n,title=title,artist=artists,frames=N,tint=tints[n-1],file=m.name,pulses=beats.tolist())))
 y,x=np.mgrid[:H,:W].astype(np.float32)
 for j,idx in enumerate(images[n-1]):
  im=Image.open(files[idx]).convert('RGB'); canvas=Image.new('RGB',(W,H))
  if j==1:
   im=ImageOps.fit(im,(W,540),centering=(.5,.35))
   arr=np.asarray(im)*np.clip((y+35)/135,.32,1)[:,:,None]*np.clip((565-y)/180,.12,1)[:,:,None]
  else:
   canvas.paste(ImageOps.fit(im,(864,408),centering=(.5,.38)),(48,18))
   arr=np.asarray(canvas)*np.clip(np.minimum((x-42)/110,(919-x)/110),0,1)[:,:,None]*np.clip((420-y)/145,0,1)[:,:,None]*.76
   if j==2:
    arr=arr*.27
    for k in range(-5,6):
     xx=480+k*73
     r=((x-xx)/24)**2+((y-174)/250)**2
     arr+=np.exp(-r)[:,:,None]*tint*.58
   arr+=np.array([5.,6.,16.])
   floor=np.exp(-((x-480)/380)**2-((y-441)/78)**2)
   arr[y>=420]=(np.array([7,8,20])+floor[:,:,None]*tint*.27)[y>=420]
   arr+=np.exp(-((x-480)/325)**2-((y-400)/29)**2)[:,:,None]*tint*.42
   if j==3:
    arr*=.35
    arr+=np.exp(-((x-480)/274)**2-((y-222)/156)**2)[:,:,None]*tint*.72
  pic=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
  d=ImageDraw.Draw(pic)
  if j!=1:
   for a in range(3):
    d.line((0,417+a*4,960,417+a*4),fill=['#e0a94c','#42291b','#ffeda9'][a],width=1)
   for k in range(-10,11):
    d.line((480+k*77,428,480+k*135,540),fill='#4f4145')
   for yy in [439,456,482,523]:d.line((0,yy,960,yy),fill='#52424a')
   for xx in [24,33,926,935]:
    d.line((xx,0,xx,414),fill='#ba9554',width=2)
   for xx in [45,914]:
    for yy in range(13,408,34):d.ellipse((xx-2,yy-2,xx+2,yy+2),fill='#ffe391')
  write(pic,p+str(j)+'.bg')
 art=Image.open(files[images[n-1][0]]).convert('RGB')
 base=ImageOps.fit(art,(W,H)).filter(ImageFilter.GaussianBlur(3))
 arr=np.asarray(base)*(.20+.38*(x/W)**3)[:,:,None]+np.array([3,7,17])
 img=Image.fromarray(np.uint8(arr));d=ImageDraw.Draw(img)
 def label(y,t,f,c):d.text((480,y),t,anchor='mm',font=f,fill=c,stroke_fill='#100c19',stroke_width=1)
 label(99,'1 V I Z I O N R E C O R D S     /     C H R I S T M A S    2 6',font(13,True),'#ffdb8a')
 label(173,('S P E C I A L' if n==24 else 'A C T   '+str(data['act']))+'      •      '+data['act_title'].upper()+'      /      '+f'{n:02}',font(14,True),'#f4e7d2')
 sz=74
 while font(sz).getlength(title)>845:sz-=2
 label(252,title,font(sz),'#fff4d7')
 label(331,artists.upper()+('    /    REMIX' if n in [10,11,14,21] else ''),font(17,True),'#ffcf7b')
 d.line((369,387,591,387),fill='#d4a352',width=1)
 label(448,'Made by Invisioned Marketing Inc.',font(14,True),'#f1e4cb')
 write(img,p+'4.bg')
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):assets(n);print(n,flush=True)
