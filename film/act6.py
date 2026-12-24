"""The song itself, the two quotes, and the signature."""
from lib import *
import act4
_D=np.load(os.path.join(HERE,'song_data.npz')); BARS,SPEC,RAYS=_D['bars'],_D['spec'],_D['rays']; NUMBERS=int(_D['samples'])   # measured from the track, see SOURCES.md
# ───────────────────────────────────────── OPEN ─ the song as Claude gets it: first a row of peaks, then the whole track as a landscape
_nb=len(BARS); _bx=(np.arange(_nb)-_nb//2)*.125; _bc=np.abs(np.arange(_nb)-_nb//2); _bo=TICKS[0]+0*_bc
_fz,_tx=np.meshgrid(np.arange(36),np.arange(168),indexing='ij'); _sx=((_tx-83.5)*.18).ravel(); _sz=(-_fz*.36-.55).ravel(); _sh=SPEC.ravel(); _sr=rnd(len(_sh),8)
def song(t):
    I=Inst(); I.add('plane',trs([0,0,0],[200,1,200]),(.017,.016,.015),0,.20,pat=1); T2=TICKS[8]; n=max(int(np.searchsorted(TICKS,t,side='right')),0)
    # each tick throws a pulse outward; bars it has passed stay standing
    age=np.full(_nb,-9.); gl=np.zeros(_nb)
    for k in range(max(n-4,0),n):
        r=(t-TICKS[k])*150; gl+=np.exp(-((_bc-r)/9.)**2)*np.exp(-_bc/110)
    reach=(t-TICKS[0])*78; up=ss((reach-_bc)/10.); h=BARS*(1.05+.55*np.minimum(gl,1.4))*up*(1.9+.5*aud(t,2)); lit=(.10+1.1*np.minimum(gl,1.2))*(1-.75*ss((t-T2)/.8)); h=h*(1-.62*sss((t-T2)/1.0))
    m=h>.01; col=mix(IVORY*.7,HOT,np.minimum(gl,1)[:,None]); I.add('slab',trs(np.c_[_bx,h/2,np.zeros(_nb)],np.c_[np.full(_nb,.078),np.maximum(h,.01),np.full(_nb,.16)])[m],col[m],0,.35,lit[m])
    if t>T2-.05:            # and then every frequency of all 78.6 seconds
        w=(t-T2)/(TICKS[16]-T2); fr=(t-T2)*30-_fz.ravel()*1.05-np.abs(_tx.ravel()-83.5)*.045+1.5; g=spring(fr*.16,9,6); g=np.where(fr<0,0,g); ph=(_tx.ravel()/167.); play=ss((w-.36)/.05)*np.exp(-((ph-(w-.36)*1.75)/.012)**2); tr=ss((w-.36)/.05)*(ph<(w-.36)*1.75)
        hh=_sh*2.5*g*(1+.8*play); wv=np.exp(-((fr-2)/3.)**2); em=(.04+.62*_sh**2.2*(.30+.70*tr))*g+1.9*play+.8*wv*_sh; c=mix(np.array([.12,.085,.065]),HOT,np.clip(_sh*1.05,0,1)[:,None]); c=c*(1-.5*play[:,None])+IVORY*.5*play[:,None]; v=hh>.015
        I.add('chip',trs(np.c_[_sx,hh/2,_sz],np.c_[np.full(len(hh),.145),np.maximum(hh,.01),np.full(len(hh),.30)])[v],c[v],0,.38,em[v])
    eye=path(t,[(0,(0,.35,2.2)),(TICKS[4],(1.3,1.1,7.6),lambda x:eo(x,3)),(TICKS[8],(-1.6,1.7,10.6),ss),(TICKS[12],(-9.0,9.6,8.4),sss),(TICKS[16],(5.5,11.0,6.4),ss)]); at=path(t,[(0,(0,.75,0)),(TICKS[4],(0,2.2,0),lambda x:eo(x,3)),(TICKS[8],(0,2.6,0),ss),(TICKS[12],(-.8,.4,-5.2),sss),(TICKS[16],(.6,.2,-5.4),ss)])
    return dict(inst=I,eye=eye+wob(t,.02),at=at,fov=44,ap=.03,sr=13,sc=(0,1,-3),refl=.06,floorEnv=.10,amb=.5,lamps=[((-2,.6,1.),(2,.6,1.),HOT*(1.+5*hit(t,TICKS,.12)))],
        boxes=[((-9,11,6),(3,0,1.2),(0,1.6,-1.4),(7.5,6.8,5.8),.25),((11,6,-12),(3,0,2),(0,2.4,0),(6,3.6,2.2),.4)],skyT=(.012,.011,.011),skyH=(.018,.013,.011),fog=(.006,.0052,.0048),bgG=(.05,.021,.010),bgS=.7,bgP=(0,-.35),fogD=.022,post=dict(bloom=.13,streak=.06,grain=.035,vig=.5))
# ───────────────────────────────────────── MYTHOS ─ a globe of 3,000 panels; exactly 271 of them give way
_ng=3000; _gi=np.arange(_ng)+.5; _gp=np.arccos(1-2*_gi/_ng); _ga=np.pi*(1+5**.5)*_gi; _gn=np.c_[np.sin(_gp)*np.cos(_ga),np.cos(_gp),np.sin(_gp)*np.sin(_ga)]
_gR=np.stack([np.c_[-np.sin(_ga),np.zeros(_ng),np.cos(_ga)],np.c_[np.cos(_gp)*np.cos(_ga),-np.sin(_gp),np.cos(_gp)*np.sin(_ga)],_gn],-1); _gb=np.zeros(_ng,bool); _gb[np.random.RandomState(271).permutation(_ng)[:271]]=True; _gq=rnd(_ng,15)
_bugs=np.where(_gb)[0]; _T0,_T1,_TF=60.58,62.21,62.76; _gt=np.full(_ng,99.); _gt[_bugs]=_T0+.10+(_T1-_T0-.12)*(np.arange(271)/270)**.85
def mythos(t):
    I=Inst(); C=np.array([-4.5,3.9,0]); R0=ry(-.9*(t-_T0)-.5*np.sin((t-_T0)*1.2))@rx(.28); u=t-_gt; pop=np.where(u>0,spring(u,20,8),0.); fx=eo(lin(t,_TF-.10,_TF+.05),3); aft=np.exp(-max(t-_TF,0)/.28)*(t>=_TF); born=float(eo(lin(t,_T0-.06,_T0+.32),5))
    sc=np.exp(-((_gi/_ng-lin(t,_T0,_T1))/.018)**2)*(t<_T1); out=pop*(1-fx)*(.95+.5*_gq); r=3.35*born+out+.10*sc+.35*aft*(.3+_gq)*.5+(1-born)*7*_gq
    glow=np.where(u>0,(1.1+2.6*np.exp(-np.maximum(u,0)/.12))*(1-fx),0.); col=np.where(_gb[:,None],HOT*(1-fx)+IVORY*fx,np.array([.060,.054,.048])*(.7+.7*_gq[:,None])); col=np.where((_gb&(u<=0))[:,None],np.array([.060,.054,.048]),col)+HOT*(.5*sc)[:,None]
    n=_gn@R0.T; I.add('chip',trs(C+n*r[:,None],np.c_[np.full(_ng,.205),np.full(_ng,.205),.16+.55*out],np.einsum('ij,njk->nik',R0,_gR)),col,0,.34,glow+1.3*sc+.9*aft*_gb+.05)
    I.add('sphere',trs(C,[3.08*born]*3),SLATE*2,0,.6)
    I.add('plane',trs([0,0,0],[200,1,200]),(.024,.021,.019),0,.20,pat=1)
    n_=int((CUR['t']>=_gt[_bugs]).sum()); done=CUR['t']>=_T1-.03; p=hit(t,np.array([62.21,62.76]),.14) if t>=62.21 else 0
    text(I,'numb',str(271 if done else n_),(-.35,2.15,1.2),4.35*(1+.05*p),mix(IVORY,HOT,.0+.55*p),ext=.20,bev=.012,align=0,tnum=True,rough=.25,emis=.04+.5*p,per=lambda j,m:((0,0,4*(1-eo(lin(t,_T0,_T0+.3),6))),1))
    eye=path(t,[(60.54,(-5.2,4.2,7.0)),(61.2,(-1.2,3.4,14.2),lambda x:eo(x,3)),(62.21,(.9,3.2,15.6),ss),(63.5,(-.6,3.5,13.9),ss)]); at=path(t,[(60.54,(-4.,3.9,0)),(61.2,(-.4,3.6,0),lambda x:eo(x,3)),(63.5,(.1,3.6,0),ss)])
    return dict(inst=I,eye=eye+wob(t,.03),at=at,fov=42,ap=.04,sr=11,sc=(-1,3,0),refl=.08,floorEnv=.12,amb=.55,lamps=[(C+np.array([-1,0,3.9]),C+np.array([1,0,3.9]),HOT*(2.5*(1-float(fx))*lin(t,60.7,62.2)+8*aft))],
        boxes=[((-9,13,10),(3,0,1.5),(0,1.8,-1.6),(16,14.6,12.6),.22),((11,6,8),(0,0,3),(0,3.2,0),(5.5,4.0,3.0),.4)],skyT=(.024,.021,.020),skyH=(.03,.022,.018),fog=(.013,.0095,.0080),bgG=np.array([.085,.034,.015])*(1+1.2*aft),bgS=.8,bgP=(-.35,.0),fogD=.014,post=dict(bloom=.11,streak=.05,grain=.03,vig=.44,flash=.18*aft**2,shake=shk(t,.008,.10,np.array([60.58,61.67,62.21,62.76]))))
# ───────────────────────────────────────── QUOTES ─ real people, word for word. Every word lands like a stamp and the wall behind takes the hit.
Q1=dict(T0=64.58,T1=67.49,dark=True,lines=[[('“Defenders',64.58),('finally',64.85)],[('have',65.12),('a',65.21),('chance',65.30)],[('to',65.67),('win,',65.76,1),('decisively.”',66.39,1)]],W=16.4)
Q2=dict(T0=67.49,T1=71.49,dark=False,lines=[[('“Claude',67.49,1),('Opus',67.60,1),('5.6',67.71,1),('found',67.85)],[('new',68.03,1),('security',68.16,1),('bugs',68.58,1)],[('in',68.76),('Firefox',68.85),('code',68.98),('we',69.10),('had',69.18)],[('already',69.30),('extensively',69.44),('scanned.”',69.60)]],W=16.4)
def _lay(Q,f='serifb'):
    L=[]; sp=.23; H=[]
    for ln in Q['lines']:
        w=[M.shape(f,x[0])[1] for x in ln]; tot=sum(w)+sp*(len(w)-1); H.append((min(Q['W']/tot,2.9),w,tot))
    y=0; ys=[]
    for s,_,_ in H: y-=s*.80; ys.append(y); y-=s*.20
    mid=(ys[-1]+H[0][0]*0-.0)/2
    for (s,w,tot),ln,yy in zip(H,Q['lines'],ys):
        x=-tot*s/2
        for a,wd in zip(ln,w): L.append((a[0],a[1],len(a)>2,x+wd*s/2,yy-mid,s,wd*s)); x+=(wd+sp)*s
    return L
for q_ in(Q1,Q2): q_['L']=_lay(q_)
_wx,_wy=np.meshgrid((np.arange(76)-37.5)*.50,(np.arange(44)-21.5)*.50); _wx=_wx.ravel(); _wy=_wy.ravel(); _wr=rnd(len(_wx),9)
def quote(t,Q):
    I=Inst(); dk=Q['dark']; L=Q['L']; z=np.zeros(len(_wx)); g=np.zeros(len(_wx)); last=L[0]
    for a in L:
        u=t-a[1]
        if u<0: continue
        last=a; d=np.hypot((_wx-a[3])/1.5,_wy-a[4]); r=u*17; w=np.exp(-((d-r)/1.3)**2)*np.exp(-u*3.0)*(.6+.4*a[5]/2); z-=w*1.5; g+=w
    for k in KICKS[(KICKS>L[-1][1]+.2)&(KICKS<=t)]: u=t-k; d=np.hypot(_wx,_wy); w=np.exp(-((d-u*20)/1.6)**2)*np.exp(-u*3); z-=w*1.1; g+=w*.7
    base=np.array([.050,.043,.038])*(.55+.8*_wr[:,None]) if dk else np.array([.47,.115,.055])*(.86+.18*_wr[:,None]); hot=np.minimum(g,1)[:,None]; bc=base*(1-hot*.7)+HOT*hot*.7
    I.add('chip',trs(np.c_[_wx,_wy,z-(2.0 if dk else 3.0)+(.25 if dk else .12)*_wr+.10*np.sin(_wx*.6+t*2.2)*np.cos(_wy*.7-t*1.8)],[.47,.47,1.2]),bc,0,.42 if dk else .6,(1.5 if dk else .55)*np.minimum(g,1.2))
    I.add('cube',trs([0,0,-3.1 if dk else -4.1],[60,40,.5]),base.min(0)*.6,0,.8)      # backing, so no light leaks between the blocks
    for w,T,ac,x,y,s,wd in L:
        if t<T-.13: continue
        k=float(ei(lin(t,T-.13,T),2.0)); e=max(t-T,0)*(t>=T); sq=1+.14*np.exp(-e*13)*np.cos(e*34)*(t>=T); zz=9.5*(1-k); tilt=(1-k)*(.5 if x<0 else -.5)
        c=(HOT*.95 if dk else np.array([1.,.74,.36])) if ac else IVORY*1.08; em=(.55 if ac else .20) if dk else (.40 if ac else .32)+1.8*np.exp(-e/.09)*(t>=T)*(1. if dk else .25)
        text(I,'serifb',w,(x*(1+.0*k),y+.0,zz),s*sq,c,ext=.12,bev=.010,rot=ry(tilt),rough=.30,emis=em,lift=False)
    # camera rides from word to word, then steps back so the whole sentence can be read
    T_=np.array([a[1] for a in L]); i=max(int(np.searchsorted(T_,t+.03,side='right')-1),0); u=float(eo(lin(t,T_[i]-.03,T_[i]+.26),4)); p=lambda j:np.array([L[max(j,0)][3]*.34,L[max(j,0)][4]*.42]); xy=p(i-1)*(1-u)+p(i)*u; w=sss(lin(t,Q['T0']+.10,T_[-1]+.10)); D=10.9+2.0*w-.55*lin(t,T_[-1]+.15,Q['T1']); xy=xy*(1-w); yw=.20*np.sin((t-Q['T0'])*1.5+.6)*(1-.65*w)
    eye=np.array([xy[0]+np.sin(yw)*D,xy[1]+.25,np.cos(yw)*D]); f=np.array([.010,.0085,.0075]) if dk else np.array([.20,.05,.026])
    return dict(inst=I,eye=eye,at=(xy[0]*.9,xy[1],0),fov=46,ap=.035,focus=D-.1,sr=11,sc=(0,0,0),refl=0,shadow=1. if dk else .7,amb=.55 if dk else .70,lamps=[((last[3]-.5,last[4]+.3,1.6),(last[3]+.5,last[4]+.3,1.6),HOT*10*np.exp(-max(t-last[1],0)/.12))] if dk else [],
        boxes=[((-9,9,10),(2.4,0,1.2),(0,1.6,-1.4),np.array([15,13.8,12])*(1. if dk else .85),.22),((10,-4,9),(0,0,2.6),(0,2.6,0),np.array([5.5,3.4,2.2]) if dk else np.array([2.4,2.0,1.6]),.4)],skyT=f*1.4+.01,skyH=f*1.3+.01,skyB=f*.6,fog=f,bgG=f*.4,fogD=0,
        post=dict(bloom=.10 if dk else .04,streak=.05*dk,grain=.028,vig=.42 if dk else .32,shake=shk(t,.007,.08,T_)))
def quote1(t): return quote(t,Q1)
def quote2(t): return quote(t,Q2)
# ───────────────────────────────────────── SIGNATURE ─ twelve hits of the song, each drawn as its own sound, become the Claude spark
K20,_t21,GEN,_ln,_th,_dir=act4.K20,act4._t21,act4.GEN,act4._ln,act4._th,act4._dir
def rays(t):
    if CUR['t']+.012>=_t21: return sign(t)
    I=Inst(); R=rz(_th-np.pi/2); m=26; j=np.arange(m); h=hit(t,K20,.14) if t>=K20[0] else 0; dim=1-.72*sss(lin(t,75.35,76.05)); mel=sss(lin(t,75.55,76.14)); lo=aud(t,1)
    for i in range(12):
        e=t-K20[i]
        if e<-.16: continue
        k=1-eo(lin(t,K20[i]-.16,K20[i]),1.2) if e<0 else -.05*np.exp(-e*11)*np.sin(e*42); L=_ln[i]*1.06; st=.42+(j+.5)/m*L+k*(13+j*.22); live=1+.35*lo*np.sin(j*.9-t*22+i)*np.exp(-max(e,0)*.55); w=(.16+1.02*RAYS[i])*np.clip(live,.5,1.6)*(1-mel)+.62*mel; w=w*(1+.5*np.exp(-max(e,0)/.12)*(e>=0))
        pos=_dir[i]*st[:,None]; pos[:,2]=.0; run=np.exp(-((j-max(e,0)*70)/3.)**2)*(e>=0); c=GEN[i][1]; c=c if c.max()>.2 else IVORY*.45
        I.add('slab',trs(pos,np.c_[w,np.full(m,L/m*.70),np.full(m,.42)],R[i]),mix(c,HOT,.0)*(1-run[:,None])+IVORY*run[:,None],0,.34,1.1*np.exp(-max(e,0)/.10)*(e>=0)+1.8*run+.10)
    n=int((t>=K20).sum()); f=np.interp(t,np.r_[71.30,K20+.02],np.r_[-.25,np.arange(12.)]); th=np.pi/2-f*np.pi/6; z=sss(lin(t,71.6,74.7)); r=2.3*(1-z); d=7.4+4.6*z
    at=np.array([r*np.cos(th),r*np.sin(th),0]); eye=at+np.array([2.6*np.sin(t*1.3)*(1-.35*z),-1.5*(1-z)+.8*np.cos(t*.9),d]); roll=.14*(1-z)*np.sin(t*1.3)-.10*sss(lin(t,74.6,76.18)); core=.25+.10*n/12+1.4*h
    I.add('ball',trs([0,0,.0],[core*.30]*3),HOT*.6+IVORY*.4,0,.4,(2.2+5*h)*max(dim,.35)*(1+.4*np.sin(t*40)*lin(t,75.4,76.1)))
    return dict(inst=I,eye=eye,at=at,roll=roll,fov=42,ap=.06,focus=np.linalg.norm(eye-at),sr=6,sc=(0,0,0),refl=0,amb=.5*dim,lamps=[((0,0,.9),(.05,0,.9),HOT*(.9+3.2*h)*dim),((0,0,-1.),(.05,0,-1.),HOT*(1.2+4*h)*dim)],
        boxes=[((-6,7,8),(2.6,0,1),(0,1.8,-1.6),np.array([16,15,13.5])*dim,.22),((8,-3,5),(0,0,2.4),(0,3,0),np.array([6,3.6,2.2])*dim,.4),((0,8,-7),(4,0,0),(0,0,2),np.array([9,6,4])*dim,.3)],
        skyT=(.014,.013,.013),skyH=(.016,.013,.011),fog=(.0065,.0055,.005),bgG=np.array([.070,.030,.013])*(1+1.2*h)*dim,bgS=.75,fogD=0,post=dict(bloom=.10,streak=.06,grain=.032,vig=.5,shake=shk(t,.010,.10,K20),rays=.02+.04*h))
def sign(t):
    I=Inst(); u=max(t-_t21,0); R=rz(_th-np.pi/2); CL=act4.CLAUDE; Cc=np.array([0,1.15,0])
    for i in range(12):
        off=.30*(1-eo(u/.35,3))+.02; m=trs(Cc+_dir[i]*off,[.66,_ln[i]*(1+.05*np.exp(-u*5))*(1+.02*np.sin(u*2+i)),.50],R[i]); I.add('blade',m,CL,0,.40,.05+3.0*np.exp(-u*5))
    flip=lambda d,sp:(lambda j,m:((0,-.9*(1-eo(lin(t,_t21+d+j*sp,_t21+d+.42+j*sp),5)),0),1,rx(-1.3*(1-eo(lin(t,_t21+d+j*sp,_t21+d+.46+j*sp),5)))))
    text(I,'sans','Created by',(0,-2.95,-.62),1.02,SLATE*2.4,ext=.08,bev=.006,rough=.4,per=flip(.06,.012)); tx='Claude Opus 5.6'; sz=2.02; ty=-4.86; wd=M.shape('serifb',tx)[1]*sz; text(I,'serifb',tx,(-.16,ty,-.62),sz,CLAY*.95,ext=.12,bev=.010,rough=.4,per=flip(.22,.012))
    if u>.6 and (t-_t21)/(2*B)%1<.55: I.add('slab',trs([-.16+wd/2+.32,ty+.66,-.56],[.18,1.58,.12]),SLATE*2,0,.4,0)
    I.add('plane',trs([0,0,-.95],[90,1,90],rx(np.pi/2)),(.88,.80,.68),0,.75,pat=3)
    N_=110; sl=slice(0,N_); d=(act4._fv[sl]*.8+4)*u; pos=Cc+act4._fd[sl]*d[:,None]; pos[:,2]=np.abs(pos[:,2])*1.5+.5; kp=(pos[:,2]<12.5)&(np.abs(pos[:,0])<17)&(np.abs(pos[:,1])<12)&~((np.abs(pos[:,0])<8)&(pos[:,1]<-1.6)&(u>.12))
    if kp.any(): fs,fr=act4._fs[sl],act4._fr[sl]; I.add('slab',trs(pos,np.c_[fs*.5,fs*2.6,fs*.5],rz(fr[:,0]*(1+u))@rx(fr[:,1]*(1+u*1.6)))[kp],np.where((np.arange(N_)%2==0)[:,None],CL,IVORY)[kp],0,.35)
    eye=np.array([1.1-1.1*ss(u/2.2),-.6-.35*ss(u/2),8.0+5.3*eo(u/1.3,3)]); at=np.array([0,.6-1.55*eo(u/.8,3),0]); q=np.exp(-u*3.2)
    return dict(inst=I,eye=eye,at=at,fov=44,ap=.045,sr=9,sc=(0,-1,0),refl=0,amb=.60,boxes=[((-6.5+.5*u,8.5,8.5),(1.7,0,1),(0,1.3,-1.2),np.array([17,15.8,13.8])*(1+1.5*q),.2),((9,0,9),(0,0,3),(0,4,0),(3.6,3.2,2.8),.4)],lamps=[((0,1.15,1.4),(.05,1.15,1.4),HOT*26*q)],
        skyT=(.80,.77,.71),skyH=(.70,.665,.60),skyB=(.55,.50,.44),fog=(.72,.685,.61),fogD=0,post=dict(bloom=.05+.25*q,streak=.12*q,grain=.022,vig=.22,flash=np.exp(-u*7),rays=.5*q,rc=(.5,.60),shake=shk(t,.010,.18,np.array([_t21])),fade=1-sss(lin(t,78.05,78.57))))
# ───────────────────────────────────────── BREATH ─ three hits, then nothing: the wall of the quotes, waking up in the dark
def breath(t):
    I=Inst(); g=np.zeros(len(_wx)); z=g.copy()
    for T,x,y in((63.49,-5,1.),(63.66,0,-1.),(63.85,5,-1.)):
        u=t-T
        if u>=0: d=np.hypot((_wx-x)/1.4,_wy-y); w=np.exp(-((d-u*19)/1.2)**2)*np.exp(-u*2.6); g+=w; z-=1.4*w
    pull=ei(lin(t,64.0,64.58),4); d0=np.hypot(_wx,_wy); base=np.array([.040,.034,.030])*(.55+.8*_wr[:,None]); h=np.minimum(g,1)[:,None]
    I.add('chip',trs(np.c_[_wx,_wy,z-2.+.25*_wr+pull*2.4*np.exp(-d0/5.)+.10*np.sin(_wx*.6+t*2.2)*np.cos(_wy*.7-t*1.8)],[.47,.47,1.2]),base*(1-h*.7)+HOT*h*.7,0,.42,1.3*np.minimum(g,1.2)+pull*.5*np.exp(-d0/3.5))
    I.add('cube',trs([0,0,-3.6],[60,40,.5]),base.min(0)*.6,0,.8)
    f=np.array([.008,.007,.0062]); return dict(inst=I,eye=(.5*np.sin(t*2),.3,13.4-1.8*pull),at=(0,0,0),fov=46,ap=.03,sr=11,sc=(0,0,0),refl=0,amb=.45,boxes=[((-9,9,10),(2.4,0,1.2),(0,1.6,-1.4),(9,8,6.8),.22),((10,-4,9),(0,0,2.6),(0,2.6,0),(4,2.4,1.5),.4)],skyT=f*1.4,skyH=f*1.3,skyB=f*.6,fog=f,fogD=0,post=dict(bloom=.10,streak=.05,grain=.03,vig=.5))
