"""python3 prev.py out.png N scale t,t,t,...   contact sheet of finished frames (picture + titles), split over 4 processes"""
import sys,os; os.environ.setdefault('LP_NUM_THREADS','1')
import numpy as np, multiprocessing as mp
from PIL import Image
from lib import *; from render import shot,scene; from labels import overlay
out,N,sc=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); TT=[float(x) for x in sys.argv[4].split(',')]; w,h=int(1920*sc)//2*2,int(1080*sc)//2*2; col=int(sys.argv[5]) if len(sys.argv)>5 else 4
def go(j):
    from engine import Engine; e=Engine(w,h); r=[]
    for i in range(j,len(TT),4):
        t=TT[i]; s=shot(t); r.append((i,e.frame(scene(s,t),t,30,max(3,int(round(s[2]*N))),seed=i,overlay=overlay(t,w,h),frame=s[3]).copy() if s[1] else np.zeros((h,w,3),'u1')))
    return r
if __name__=='__main__':
    with mp.get_context('spawn').Pool(4) as p: R=dict(sum(p.map(go,range(4),chunksize=1),[]))
    r=-(-len(TT)//col); S=Image.new('RGB',(w*col,h*r)); [S.paste(Image.fromarray(R[i]),((i%col)*w,(i//col)*h)) for i in range(len(TT))]; S.save(out)
