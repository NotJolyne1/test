"""python3 render.py out.mp4 [--scale .35] [--n 0.5] [--fps 30] [--from s --to s]   — chunked, resumable, multi-process"""
import argparse,os,sys,subprocess,time,importlib,hashlib
os.environ.setdefault('LP_NUM_THREADS','1')
import numpy as np, multiprocessing as mp
from lib import *
END=78.6
SHOTS=[(0,'act1.cursor',18),(TICKS[12],'act1.row',18),(TICKS[24],'act1.paper2',16),(TICKS[36],'act1.pages',14),(TICKS[61],'act2.triad',18),(b(56.5),'act2.needle',18),(b(64),'act2.tiles',14),(b(76),'act2.thought',18),(b(86),'act2.dial',16),(b(102),'act2.field',18),(b(111.55),None,0),
 (40.73,'act3.million',16),(44.21,'act3.stairs',18),(50.03,'act3.drum',18),(55.85,'act3.tenth',16),(58.24,'act3.road',18),(63.49,None,0),(63.85,'act3.lone',24),(64.58,'act4.macro',24),(65.67,'act4.reveal',24),(66.95,'act4.hundred',16),(71.49,'act4.spark',18)]
LEAD=.012   # picture may lead sound by at most a third of a frame, never trail it
def shot(t):
    r=SHOTS[0]
    for s in SHOTS:
        if t+LEAD>=s[0]: r=s
    return r
def enc(path,w,h,fps): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-preset','veryfast','-crf','7','-pix_fmt','yuv444p','-threads','1',path],stdin=subprocess.PIPE)
def work(q,a,w,h):
    from engine import Engine; from labels import overlay
    e=Engine(w,h)
    while True:
        try: c0,c1,p=q.get(timeout=1)
        except Exception: return
        t0=time.time(); ff=enc(p+'.tmp.mkv',w,h,a.fps)
        for f in range(c0,c1):
            t=f/a.fps; s=shot(t); ov=overlay(t,w,h)
            if s[1] is None: im=np.zeros((h,w,3),'u1')
            else: m,fn=s[1].split('.'); im=e.frame(getattr(importlib.import_module(m),fn),t,a.fps,max(3,int(round(s[2]*a.n))),seed=f,overlay=ov)
            ff.stdin.write(im.tobytes())
        ff.stdin.close(); ff.wait(); os.replace(p+'.tmp.mkv',p); print(f'{c0/a.fps:6.2f}s  {shot(c0/a.fps)[1]}  {(time.time()-t0)/(c1-c0):.2f} s/frame',flush=True)
if __name__=='__main__':
    P=argparse.ArgumentParser(); P.add_argument('out'); P.add_argument('--scale',type=float,default=1); P.add_argument('--n',type=float,default=1); P.add_argument('--fps',type=int,default=30); P.add_argument('--start',type=float,default=0); P.add_argument('--stop',type=float,default=END); P.add_argument('--jobs',type=int,default=4); P.add_argument('--work',default='chunks'); P.add_argument('--audio',default=''); P.add_argument('--crf',default='15'); a=P.parse_args()
    w,h=int(1920*a.scale)//2*2,int(1080*a.scale)//2*2; os.makedirs(a.work,exist_ok=True); F0_,F1_=int(round(a.start*a.fps)),int(round(a.stop*a.fps)); q=mp.Queue(); L=[]; n=a.fps
    for c in range(F0_//n*n,F1_,n):
        p=f'{a.work}/{w}_{a.fps}_{c:05d}.mkv'; L.append(p)
        if not os.path.exists(p): q.put((c,min(c+n,F1_),p))
    W_=[mp.Process(target=work,args=(q,a,w,h)) for _ in range(a.jobs)]; [x.start() for x in W_]; [x.join() for x in W_]
    miss=[p for p in L if not os.path.exists(p)]
    if miss: sys.exit(f'missing {len(miss)} chunks')
    open(a.work+'/list.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in L)); s0=F0_//n*n/a.fps; D=F1_/a.fps-s0
    A=['-ss',str(s0),'-t',str(D),'-i',a.audio] if a.audio else []
    subprocess.check_call(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',a.work+'/list.txt',*A,'-map','0:v',*(['-map','1:a','-af',f'afade=t=out:st={D-.55:.3f}:d=0.55','-c:a','aac','-b:a','320k'] if A else []),'-c:v','libx264','-preset','slow','-crf',a.crf,'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',a.out]); print('ok',a.out)
