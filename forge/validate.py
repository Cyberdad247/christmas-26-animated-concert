import json, hashlib, math, pathlib, wave, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
def require(ok,msg):
 if not ok: raise ValueError(msg)
def main():
 timeline=json.loads((ROOT/'generator/motion/timeline.json').read_text())
 tracks=timeline['tracks'];require(timeline['fps']==24,'FPS');require([t['n'] for t in tracks]==list(range(1,25)),'track sequence')
 previous=0
 for t in tracks:
  require(abs(t['chapter']*24-previous)<0.01,'chapter discontinuity')
  require(t['performance']>t['chapter'],'empty slot')
  previous=round(t['performance']*24)+t['frames']
 require(previous<=timeline['frames'],'timeline overflow')
 if '--source-only' in sys.argv:return
 out=ROOT/'output'; jobs=json.loads((out/'jobs.json').read_text());require(len(jobs)==24,'job count')
 for i,(j,t) in enumerate(zip(jobs,tracks)):
  require(j['id']==f'S{i:02}' and j['track']==t['n'],'job identity')
  require(j['frames']==round((t['performance']-t['chapter'])*24),'slot mismatch')
  p=out/j['id'];r=json.loads((p/'receipt.json').read_text());wav=p/'dialogue.wav'
  with wav.open('rb') as f:require(hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'],'checksum')
  with wave.open(str(wav)) as w:require((w.getnchannels(),w.getsampwidth(),w.getframerate(),w.getnframes())==(1,2,48000,j['frames']*2000),'PCM format or duration')
  env=json.loads((p/'mouth-envelope.json').read_text());require(len(env['values'])==j['frames'],'envelope length')
  require(all(math.isfinite(x) and 0<=x<=1 for x in env['values']),'envelope bounds')
  require(any(x>0 for x in env['values']),'silent dialogue')
  require(all(0<=c['start_frame']<c['end_frame']<=j['frames'] for c in env['dialogue']),'cue bounds')
  print(j['id'],'PASS')
 print('24 draft dialogue artifacts validated; not cinematic release approval')
if __name__=='__main__':main()
