import time,numpy as np; from engine import *
def mk(n=2000,refl=.1,txt=True,floor=True):
    def sc(t):
        I=Inst()
        if floor: I.add('plane',trs([0,0,0],[60,1,60]),(.03,.028,.026),0,.35,pat=1)
        if txt: text(I,'serif','Claude 2',(0,0,0),1.6,(.85,.84,.80),rough=.35)
        if n: r=np.random.RandomState(1); I.add('slab',trs(np.c_[r.uniform(-9,9,n),np.full(n,.1),r.uniform(-14,-2,n)],[.1,.2,.05]),(.85,.35,.2),1,.3)
        return dict(inst=I,eye=(-1.5+t,1.1,5.5),at=(0,.6,0),fov=38,ap=.03,boxes=[((-4,6,4),(1.5,0,1.5),(0,1.2,-1.2),(9,8.4,7.6)),((6,3,1),(0,0,2),(0,2,0),(1.6,1.2,1.))],refl=refl,sr=6)
    return sc
e=Engine()
for nm,k in dict(full={},noslab=dict(n=0),norefl=dict(n=0,refl=0),onlyfloor=dict(n=0,refl=0,txt=False),empty=dict(n=0,refl=0,txt=False,floor=False)).items():
    s=mk(**k); e.frame(s,0,30,1); t=time.time(); e.frame(s,0.2,30,4); a=time.time()-t; t=time.time(); e.frame(s,0.2,30,8); b=time.time()-t; print(nm,'per-sub',round((b-a)/4,3),'fixed',round(2*a-b,3),flush=True)
