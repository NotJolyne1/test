import sys,importlib,numpy as np,time; from engine import *; from PIL import Image; from labels import overlay
# usage: prev.py out.png N scale mod.func:t,t,t ...
out,N,sc=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); w,h=int(1920*sc)//2*2,int(1080*sc)//2*2; e=Engine(w,h); ims=[]
for a in sys.argv[4:]:
    m,ts=a.split(':'); mod,fn=m.split('.'); f=getattr(importlib.import_module(mod),fn)
    for t in ts.split(','): q=time.time(); ims.append(Image.fromarray(e.frame(f,float(t),30,N,seed=int(float(t)*30),overlay=overlay(float(t),w,h)))); print(m,t,round(time.time()-q,2),flush=True)
c=int(np.ceil(np.sqrt(len(ims)))); r=-(-len(ims)//c); s=Image.new('RGB',(w*c,h*r))
for i,im in enumerate(ims): s.paste(im,((i%c)*w,(i//c)*h))
s.save(out)
