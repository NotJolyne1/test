"""Opus 5.6 against GPT-6.3 Astra. One rule for the eye: Opus is always clay and always on the left, Astra always steel and on the right."""
from lib import *
COOL=np.array([.200,.250,.310]); COOLD=np.array([.105,.135,.170])
NAMES=('Opus 5.6','GPT-6.3 Astra')
_rq=np.random.RandomState(21); _ns=340; _sv=np.c_[_rq.normal(0,3.6,_ns),_rq.uniform(1,15,_ns),_rq.normal(1.5,5,_ns)]; _sy=_rq.uniform(.2,4.8,_ns); _sz=_rq.uniform(.03,.10,_ns)
# ───────────────────────────────────────── FACE-OFF
KF=np.array([47.12,47.67,48.21])
def faceoff(t):
    I=Inst(); I.add('plane',trs([0,0,0],[200,1,200]),(.030,.027,.025),0,.18,pat=1); gap=.16+.10*lin(t,48.21,48.94); h3=np.exp(-max(t-48.21,0)/.22)*(t>=48.21)
    for sd,T,col,ln in((-1,KF[0],CLAY*1.15,('Opus','5.6')),(1,KF[1],COOL,('GPT-6.3','Astra'))):
        k=eo(lin(t,T-.16,T+.05),3.2); rec=.22*np.exp(-max(t-T,0)*9)*np.sin(max(t-T,0)*30)*(t>T)
        x=sd*(4.45+gap+22*(1-k)+rec); R=ry(-sd*(.16+.5*(1-k))); c=np.array([x,2.75,0]); I.add('slab',trs(c,[8.3,5.5,1.3],R),col,0,.33,.22*np.exp(-max(t-T,0)/.2)*(t>T))
        for r,w in enumerate(ln):
            s=min(2.75,6.9/M.shape('serifb',w)[1]); p=c+R@np.array([-3.55,.42-2.30*r,.66]); text(I,'serifb',w,p,s,IVORY*1.08,ext=.10,bev=.010,rot=R,align=0,rough=.3)
    u=max(t-48.21,0); P=None
    if t>48.21:
        pos=np.c_[np.zeros(_ns),_sy,np.full(_ns,.7)]+_sv*(1-np.exp(-2.2*u))/2.2; pos[:,1]-=5*u*u; P=np.c_[pos,_sz,np.tile(HOT*7,(_ns,1)),np.clip(1.15-u*1.1,0,1)*np.ones(_ns)][pos[:,1]>.03]
        I.add('slab',trs([0,2.75,-.1],[.10+gap*1.2,5.5,.5]),HOT*.7+IVORY*.3,0,.4,3.2+9*h3)
    eye=path(t,[(47.0,(-3.6,1.1,10.8)),(47.67,(-1.4,1.5,14.6),lambda x:eo(x,3)),(48.21,(.5,1.9,15.8),ss),(48.96,(.2,2.1,14.9),ss)])
    return dict(inst=I,eye=eye+wob(t,.03),at=(eye[0]*.25,2.75,0),fov=42,ap=.04,sr=12,sc=(0,2.5,0),refl=.08,floorEnv=.14,amb=.5,parts=P,lamps=[((0,.3,1.),(0,5,1.),HOT*(5*(t>48.21)+26*h3))],
        boxes=[((-9,11,11),(3,0,1.4),(0,1.8,-1.5),(15,13.8,12),.22),((11,8,8),(2.4,0,-1.4),(0,2.2,0),(6.5,7.4,8.6),.3)],skyT=(.022,.021,.021),skyH=(.03,.022,.017),fog=(.014,.011,.009),bgG=np.array([.10,.042,.018])*(1+2*h3),bgS=.7,bgP=(0,-.2),fogD=.018,
        post=dict(bloom=.10,streak=.08+.10*h3,grain=.03,vig=.45,shake=shk(t,.013,.12,KF),flash=.45*h3**3,ca=.0012+.006*h3))
# ───────────────────────────────────────── DUEL ─ two towers, one slab per point, true zero; the lead is what glows
KD=np.array([48.94,51.12,52.94,54.76]); DU=[(57.6,44.1,1,'{:.1f}'),(2219,1996,40,'{:.0f}'),(65,61,1,'{:.0f}')]
#      ground,fog                 opus        lead           em   astra      rest(ink)
DW=[(np.array([.021,.019,.018]),CLAY*1.05,HOT,2.4,COOL,IVORY),
    (np.array([.70,.67,.605]),CLAY*.95,CLAY*.4+HOT*.6,.42,COOLD*1.3,SLATE*1.3),
    (np.array([.060,.022,.034]),CLAY*1.15,HOT*.8+IVORY*.2,1.7,COOL*1.15,IVORY)]
_j=np.arange(100); _fx=_rq.uniform(-1,1,(200,3))
def _tw(k,sd,x):
    """100-slab tower: positions, scales, yaw for a given duel"""
    hgt=.085; y=(_j+.5)*hgt
    if k==0: return np.c_[np.full(100,x),y,np.zeros(100)],np.tile([2.1,.067,2.1],(100,1)),np.zeros(100)
    if k==1: return np.c_[np.full(100,x),y,np.zeros(100)],np.c_[np.full(100,2.0),np.full(100,.070),np.full(100,2.0)],_j*.022*sd*-1
    return np.c_[x+.42*np.sin(_j*.12)*1.,y,.42*np.cos(_j*.12)],np.tile([1.9,.070,1.9],(100,1)),_j*.045
def duel(t):
    I=Inst(); k=int(np.clip(np.searchsorted(KD,CUR['t']+.012,side='right')-1,0,2)); T=KD[k]-.03; bg,co,cl_,ce,ca_,ink=DW[k]; A,Bv,un,fm=DU[k]; light=k==1
    g=eo(lin(t,T+.20,T+.80),3.4); gc=eo(lin(CUR['t'],T+.20,T+.80),3.4); XT=(-8.1,2.0); XN=(-6.35,3.72)
    for n,(v,x) in enumerate(zip((A,Bv),XT)):
        p,s,a=_tw(k,1-2*n,x); vis=v/un; m=np.array(eo(lin(t,T+_j*.0035,T+.30+_j*.0035),4))
        if k: p0,s0,a0=_tw(k-1,1-2*n,x); ex=np.sin(np.pi*m)[:,None]*_fx[n*100:n*100+100]*np.array([2.2,1.0,3.0]); p=p0*(1-m[:,None])+p*m[:,None]+ex; s=s0*(1-m[:,None])+s*m[:,None]; a=a0*(1-m)+a*m
        else: p=p+np.c_[_fx[n*100:n*100+100,0]*3,9+_j*.05,_fx[n*100:n*100+100,2]*3]*(1-m[:,None])
        # number of standing slabs grows from the previous duel's height
        pv=(DU[k-1][n]/DU[k-1][2]) if k else vis; val=pv+(vis-pv)*g; on=_j<val-1e-6
        lead=np.zeros(100) if n else ((_j>=Bv/un)*ss(lin(t,T+.62+(_j-Bv/un)*.012,T+.74+(_j-Bv/un)*.012)))
        base=ca_ if n else co; col=base*(1-lead[:,None])*(.90+.10*np.cos(_j*2.4))[:,None]+cl_*lead[:,None]; em=lead*ce*(1+1.6*np.exp(-max(t-T-.8,0)*4)); s=s*np.c_[1+.10*lead,np.ones(100),1+.10*lead]
        I.add('slab',trs(p,s,ry(a))[on],col[on],0,.34,em[on])
        # name over number, always in the same place
        nm=NAMES[n]; pop=lambda i,m_:((0,0,2.5*(1-eo(lin(t,T+.02+i*.010,T+.26+i*.010),6))),1)
        text(I,'serif',nm,(XN[n]+.10,3.42,.9),(1.42 if n==0 else 1.06),ink,ext=.10,bev=.008,align=0,rough=.35,per=pop if k==0 else None)
        cv=v*gc; text(I,'numb',fm.format(cv),(XN[n],.45,.9),3.0 if k!=1 else 2.5,(mix(cl_,co,.35) if n==0 else (ca_*1.7 if not light else COOLD)),ext=.18,bev=.012,align=0,tnum=True,rough=.28,emis=(.30 if not light else .05)*(n==0)*ss(lin(t,T+.6,T+.8)))
    yl=Bv/un*.085
    I.add('plane',trs([0,0,0],[240,1,240]),bg*(1.5 if not light else 1.),0,.24 if not light else .6,pat=1 if not light else 3)
    w=eo(lin(t,T,T+.45),4); sg=(1,-1,1)[k]; dr=t-T; eye=mix((-7.5*sg,1.6,9.0),(-.9*sg+.50*sg*dr,2.7,15.2-.35*dr),w); at=mix((-4.5*sg,2.2,0),(.55,2.45,0),w); f=bg
    return dict(inst=I,eye=eye,at=at,roll=.03*sg*(1-w),fov=42,ap=.035,focus=np.linalg.norm(eye-np.array([at[0],2.5,.8])),sr=12,sc=(0,2.5,0),refl=.10 if not light else 0,floorEnv=.14,amb=.55,
        lamps=[((XT[0],yl+.3,1.9),(XT[0]+.1,A/un*.085,1.9),HOT*3.5*ss(lin(t,T+.62,T+.8)))] if not light else [],
        boxes=[((-8,12,11),(2.8,0,1.6),(0,1.8,-1.8),np.array([16,14.6,12.8])*(.72 if light else 1),.22),((11,6,8),(0,0,3),(0,3.5,0),np.array([5.0,5.2,5.6])*(.5 if light else 1),.4)],
        skyT=f*1.3+.03,skyH=f*1.2+.02,skyB=f*.6,fog=f*.92,bgT=f*1.05,bgG=f*.35+np.array([.05,.02,.010])*(not light),bgS=.8,fogD=.016 if not light else .008,
        post=dict(bloom=.10 if not light else .04,streak=.05 if not light else 0,grain=.03,vig=.42,shake=shk(t,.007,.09,np.r_[KD,KD+.70]),flash=.32*np.exp(-max(t-T,0)*26)))
# ───────────────────────────────────────── BOARD ─ all eight shared tests, flipped over one per beat
ROWS=[('Coding','57.6%','44.1%'),('Terminal work','73.0%','67.3%'),('Science research','79.3%','78.9%'),('Legal work','2219','1996'),('Overall intelligence','65','61'),('Business workflows','63.0%','45.0%'),('Healthcare','76.7%','72.0%'),('Robotics','82.2%','75.5%')]
KB=54.76+np.arange(8)*B; KP=np.array([57.67,58.76])
def board(t):
    I=Inst(); rh=.75; top=7.0; pu=hit(t,KP,.22) if t>=KP[0] else 0.
    I.add('plane',trs([0,0,0],[240,1,240]),(.030,.027,.025),0,.20,pat=1); XO,XA=3.05,6.95
    q=eo(lin(t,54.76,55.1),5); text(I,'serifb','Opus 5.6',(XO,top+.30-.5*(1-q),.2),.80,HOT*.85+IVORY*.15,ext=.06,bev=.006,rough=.35,emis=.25); text(I,'serif','GPT-6.3 Astra',(XA+.05,top+.30-.5*(1-q),.2),.60,COOL*2.6,ext=.06,bev=.006,rough=.35,emis=.10)
    for i,(nm,a,c) in enumerate(ROWS):
        T=KB[i]; y=top-.40-i*rh-.02; e=t-T+.10
        k=float(spring(e,13,8)) if e>0 else 0.; g=np.exp(-max(t-T,0)/.25)*(t>=T); R=rx(-np.pi/2*(1-k)); C=np.array([0,y,0]); P=lambda x,yy,z:C+R@np.array([x,yy,z])
        I.add('slab',trs(P(-3.75,0,0),[9.3,rh*.90,.30],R),SLATE*4.5,0,.34)
        I.add('slab',trs(P(XO,0,.03),[3.75,rh*.90,.36],R),CLAY*(1.05),0,.32,.9*g+.55*pu+.06); I.add('slab',trs(P(XA,0,0),[3.75,rh*.90,.30],R),COOLD*.85,0,.34)
        if k>.25:
            text(I,'sans',nm,P(-8.1,-.225,.155),.66,IVORY*1.05,ext=.03,bev=.003,rot=R,align=0,rough=.4,emis=.10)
            text(I,'numb',a,P(XO,-.245,.215),.70,IVORY*1.1,ext=.04,bev=.004,rot=R,rough=.35,emis=.22); text(I,'numb',c,P(XA,-.235,.155),.66,COOL*2.9,ext=.03,bev=.003,rot=R,rough=.4,emis=.06)
    w=ss(lin(t,54.7,57.7)); eye=path(t,[(54.74,(-4.6,3.4,11.0)),(55.4,(-3.0,3.9,13.3),lambda x:eo(x,3)),(57.67,(.9,4.2,13.9),ss),(60.6,(-.3,4.3,13.1),ss)]); at=path(t,[(54.74,(-1.2,4.9,0)),(55.4,(-.2,4.5,0),lambda x:eo(x,3)),(57.67,(.0,4.45,0),ss),(60.6,(.0,4.45,0),ss)])
    return dict(inst=I,eye=eye+wob(t,.03),at=at,fov=42,ap=.02,sr=13,sc=(0,4,0),refl=.09,floorEnv=.12,amb=.6,boxes=[((-8,14,13),(3.4,0,1.6),(0,1.8,-1.8),(17,15.6,13.6),.22),((12,6,11),(2.0,0,-1.6),(0,3,0),(6,6.2,6.6),.4)],
        skyT=(.03,.028,.027),skyH=(.035,.027,.022),fog=(.015,.012,.010),bgG=np.array([.085,.034,.015])*(1+1.6*pu),bgS=.9,bgP=(.1,-.1),fogD=.012,post=dict(bloom=.07,streak=.03+.05*pu,grain=.028,vig=.42,shake=shk(t,.0045,.08,np.r_[KB,KP])))
# ───────────────────────────────────────── PRICE ─ one plate = one dollar per million input tokens
_tp=60.58
def price(t):
    I=Inst(); th=.56; bg=np.array([.36,.40,.44])
    I.add('plane',trs([0,0,0],[200,1,200]),(.40,.435,.47),0,.45,pat=3)
    for n,(cnt,x,col,T0,xn,nm) in enumerate(((8,2.3,COOL,60.58,4.3,'GPT-6.3 Astra'),(4,-7.9,CLAY*1.1,61.67,-5.95,'Opus 5.6'))):
        for i in range(cnt):
            T=T0+i*(.095 if n==0 else .14); k=eo(lin(t,T-.16,T+.02),2.2); sq=1-.10*np.exp(-max(t-T,0)*14)*(t>T)
            if t>T-.16: I.add('slab',trs([x+.05*np.sin(i*2.3+n),th*(i+.5)*1.02+8*(1-k),0],[3.2,th*.96*sq,2.5],ry(.07*np.sin(i*2.7+n))),col*(.92+.08*(i%2)),0,.36)
        s=4.1; ck=KP; c_=(CLAY*1.05 if n else COOLD); q=lambda i,m:((0,-5*(1-eo(lin(t,T0+i*.04,T0+.32+i*.04),6)),0),1)
        text(I,'numb','$4' if n else '$8',(xn,.05,.5),s,c_,ext=.20,bev=.012,align=0,rough=.34,per=q); text(I,'serif',nm,(xn+.10,s*.93+.12,.5),1.45 if n else 1.08,SLATE*1.6,ext=.08,bev=.006,align=0,rough=.4,per=q)
    eye=path(t,[(60.5,(4.6,2.6,11.0)),(61.2,(1.8,3.0,15.2),lambda x:eo(x,3)),(61.67,(.3,3.0,16.6),ss),(63.5,(-.7,2.9,15.9),ss)]); at=path(t,[(60.5,(4.0,2.6,0)),(61.2,(.9,2.6,0),lambda x:eo(x,3)),(61.67,(.25,2.5,0),ss),(63.5,(.1,2.5,0),ss)])
    return dict(inst=I,eye=eye+wob(t,.02),at=at,fov=42,ap=.04,sr=11,sc=(-1,2,0),refl=0,amb=.60,boxes=[((-8,12,9),(2.2,0,1.6),(0,1.8,-1.6),(13,12.4,11.8),.2),((10,6,8),(0,0,3),(0,2.6,0),(2.6,2.3,2.0),.4)],
        skyT=(.50,.54,.58),skyH=(.42,.45,.48),skyB=(.2,.2,.21),fog=bg,bgT=bg*1.05,bgG=(.06,.06,.055),fogD=.012,post=dict(bloom=.05,streak=0,grain=.028,vig=.40,expo=1.04,shake=shk(t,.006,.10,np.array([60.58,61.67,62.21])),flash=.3*np.exp(-max(t-60.58,0)*26)))
