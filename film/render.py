"""python3 render.py out.mp4 [--scale .35] [--n 0.5] [--fps 30] [--from s --to s]   — chunked, resumable, multi-process"""
import argparse,os,sys,subprocess,time,importlib,hashlib
os.environ.setdefault('LP_NUM_THREADS','1')
import numpy as np, multiprocessing as mp
from lib import *
from groove import warp,groove,cut,busy
END=78.6
T=TICKS
# start, scene, samples, (headroom, widen), time map [(film time, scene time), ...], groove (yaw, zoom, punch), way in, way out.
# Scenes keep their own clock; the map pins their events to the music.
G1,G2,G3=(.17,.10,1.),(.24,.13,1.2),(.10,.06,.8)
SHOTS=[(0,'act6.song',18,(-.10,1.06),None,(.08,.05,1.),None,'push'),
 (T[16],'act1.cursor',18,(.14,1.10),[(T[16],1.22),(T[17],1.48),(T[18],1.85),(T[19],2.21),(T[20],2.58),(T[21],2.94),(T[22],3.30),(T[25],4.45)],G3,'push','pan+'),
 (T[25],'act1.row',18,(.22,1.12),[(T[25],4.39),(T[29],T[16]),(T[32],6.85),(T[36],8.5)],(.10,.08,1.),'pan+','pan+'),
 (T[36],'act1.paper2',16,(.24,1.18),[(T[36],8.50),(T[40],T[29]),(T[43],T[33]),(T[46],11.9)],G1,'pan+','tilt+'),
 (T[46],'act1.pages',14,(.20,1.14),[(T[46],T[36]),(T[56],T[53]),(T[57],T[54]),(T[61],T[61])],G3,'tilt+','push'),
 (T[61],'act2.triad',18,(.33,1.34),[(T[61],T[61]),(b(52),b(52)),(b(56),b(56.5))],G1,'push','pan-'),
 (b(56),'act2.needle',18,(.10,1.05),[(b(56),b(56.5)),(b(60),b(60)),(b(64),b(64))],(.12,.08,1.),'pan-','spin+'),
 (b(64),'act2.tiles',14,(.27,1.42),None,G2,'spin+','pan+'),
 (b(72),'act2.thought',18,(.26,1.14),[(b(72),b(76)),(b(80),b(86))],G1,'pan+','spin-'),
 (b(80),'act2.dial',16,(.27,1.32),[(b(80),b(86.2)),(b(81),b(88)),(b(83.5),b(93)),(b(84),b(95.5)),(b(88),b(102))],(.12,.08,1.),'spin-','push'),
 (b(88),'act3.million',16,(.20,1.12),[(b(88),40.73),(b(90),41.60),(b(94),43.95)],G1,'push','pan-'),
 (b(94),'act3.stairs',18,(.20,1.14),[(b(94+.75*i),k) for i,k in enumerate([44.21,44.76,45.30,46.03,46.55,47.12,48.21,48.94])]+[(b(102),49.95)],(.10,.07,1.),'pan-','tilt-'),
 (b(102),'act3.drum',18,(.40,1.24),[(b(102),50.03),(b(103.2),50.58),(b(104.3),51.12),(b(105.3),51.49),(b(106.2),51.85),(b(107),52.40),(b(107.8),52.94),(b(108.5),53.49),(b(109.2),54.03),(b(109.8),54.76),(b(111),55.60)],(.13,.06,1.),'tilt-','push'),
 (b(111),None,0,(0,1),None,None,None,None),
 (40.73,'act4.reveal',24,(.22,1.20),[(40.73,65.67),(41.30,66.39),(44.21,69.30)],G1,None,'spin+'),
 (44.21,'act2.feat',14,(.27,1.42),None,G2,'spin+','pan+'),
 (47.12,'act5.faceoff',20,(.20,1.13),None,G3,'pan+','push'),
 (48.94,'act5.duel',18,(.21,1.28),None,(.11,.04,1.),'push','tilt+'),
 (52.94,'act5.board',18,(.24,1.17),[(52.94,52.94+5*B),(57.67,57.67+5*B)],(.09,.035,.8),'tilt+','pan-'),
 (57.67,'act5.price',18,(.22,1.20),[(57.67,60.58),(60.58,63.49)],G1,'pan-','push'),
 (60.58,'act6.mythos',18,(.22,1.24),None,G1,'push',None),
 (63.49,'act6.breath',18,(0,1),None,(.05,.03,1.),None,'push'),
 (64.58,'act6.quote1',18,(-.13,1.06),None,(.08,.03,.5),None,'spin-'),(67.49,'act6.quote2',18,(-.13,1.06),None,(.07,.03,.5),'spin-','push'),
 (71.49,'act6.rays',18,(.24,1.14),None,G3,'push',None),(76.18,'act6.rays',18,(-.02,1.05),None,(.03,.02,.5),None,None)]
LEAD=.012   # picture may lead sound by at most a third of a frame, never trail it
def shot(t):
    r=SHOTS[0]
    for s in SHOTS:
        if t+LEAD>=s[0]: r=s
    return r
def scene(s,t):
    """→ callable for the engine: the scene on its own clock, moved by the song"""
    m,fn=s[1].split('.'); f=getattr(importlib.import_module(m),fn); K=s[4]; i=SHOTS.index(s); stop=SHOTS[i+1][0] if i+1<len(SHOTS) else END
    if K: X,Y=np.array(K,float).T
    def mp_(x):
        if not K: return x
        if x<X[0]: return Y[0]+(x-X[0])*(Y[1]-Y[0])/(X[1]-X[0])
        return Y[-1]+(x-X[-1])*(Y[-1]-Y[-2])/(X[-1]-X[-2]) if x>X[-1] else float(np.interp(x,X,Y))
    def g(ts):
        CUR['t']=mp_(warp(t)); S=f(mp_(warp(ts)))
        if s[5]: S=groove(S,ts,s[5])
        return cut(S,ts,s[0],stop,s[6],s[7])
    return g
def samples(s,t,k=1.):
    i=SHOTS.index(s); stop=SHOTS[i+1][0] if i+1<len(SHOTS) else END; return max(3,int(round(s[2]*k*(1.6 if busy(t,s[0],stop,s[6],s[7]) else 1))))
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
            else: im=e.frame(scene(s,t),t,a.fps,samples(s,t,a.n),seed=f,overlay=ov,frame=s[3])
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
