import time,numpy as np,sys; from engine import *; from PIL import Image
def sc(t):
    I=Inst(); I.add('plane',trs([0,0,0],[60,1,60]),(.03,.028,.026),0,.35,pat=1)
    text(I,'serif','Claude 2',(0,0,0),1.6,(.85,.84,.80),rough=.35)
    n=2000; r=np.random.RandomState(1); I.add('chip',trs(np.c_[r.uniform(-9,9,n),np.full(n,.1),r.uniform(-14,-2,n)],[.1,.2,.05]),(.85,.35,.2),1,.3)
    return dict(inst=I,eye=(-1.5+t,1.1,5.5),at=(0,.6,0),fov=38,ap=.03,boxes=[((-4,6,4),(1.5,0,1.5),(0,1.2,-1.2),(9,8.4,7.6)),((6,3,1),(0,0,2),(0,2,0),(1.6,1.2,1.))],skyT=(.05,.05,.055),skyH=(.03,.028,.026),fog=(.01,.009,.008),fogD=.05,refl=.1,sr=6)
e=Engine(); e.frame(sc,0,30,1)
for N in(4,12):
    t=time.time(); im=e.frame(sc,0.2,30,N); print(N,time.time()-t)
Image.fromarray(im).save('/tmp/b.png')
