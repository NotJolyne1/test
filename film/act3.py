from lib import *
F0=dict(refl=.12,floorEnv=.15)
# ───────────────────────────────────────── 11 · DROP ─ 1,000,000 stands up out of the field
_t11=40.73; K11=np.array([40.73,41.30,42.40,43.12]); C11=np.array([[-13.,2.],[13.,2.],[0.,3.],[-4.,6.]])
_gx,_gz=np.meshgrid(np.arange(-52,53),np.arange(-34,24)); _gx=_gx.ravel()*.86; _gz=_gz.ravel()*.86; _gr=rnd(len(_gx),5); _gs=rnd(len(_gx),6)
def million(t):
    I=Inst(); y=np.zeros(len(_gx)); gl=np.zeros(len(_gx))
    for k,c in zip(K11,C11):
        if t<k: continue
        d=np.hypot(_gx-c[0],_gz-c[1]); r=(t-k)*30; w=np.exp(-((d-r)/2.2)**2)*np.exp(-d/26.)*np.where(_gz>3.2,.45,1.)*(1.15 if k>41 else 1.9); y+=w*(1.2+.9*_gr); gl+=w
    y+=.16*_gr+.10*np.sin(_gx*.35+t*1.6)*np.cos(_gz*.4-t*1.1)
    em=np.clip(gl,0,1.6)*.75+1.7*(_gs>.982)*(.5+.5*np.sin(t*5+_gr*40)); col=np.where((_gs>.982)[:,None],HOT*.6,np.array([.052,.047,.042])*(.6+.9*_gr[:,None])); col=col+HOT*(np.clip(gl,0,1)*.28)[:,None]
    I.add('chip',trs(np.c_[_gx,y-.5,_gz],[.80,1.0,.80]),col,0,.30,em)
    up=lambda j,m:((0,-9.*(1-eo(lin(t,_t11-.10+j*.026,_t11+.20+j*.026),7))+.10*np.exp(-max(t-_t11-.2-j*.026,0)*6)*np.sin((t-_t11)*40+j),0),1)
    text(I,'numb','1,000,000',(0,.30,0),6.9,IVORY*1.08,ext=.24,bev=.012,rough=.20,per=up)
    sl=t if t<43.55 else 43.55+(t-43.55)*.42          # the dip in the track: time stretches
    eye=path(sl,[(_t11-.02,(-19.5,1.5,5.6)),(41.30,(-17.5,2.6,19.),lambda x:eo(x,3.2)),(42.40,(-2.0,6.4,33.),ss),(43.12,(5.0,4.2,31.),ss),(44.3,(8.5,2.2,27.5),lin1)])
    at=path(sl,[(_t11-.02,(-12.0,3.4,0)),(41.30,(-3.0,3.0,0),lambda x:eo(x,4)),(42.40,(0,2.4,0),ss),(43.12,(.4,2.7,0),ss),(44.3,(1.2,3.2,0),lin1)])
    rg=np.random.RandomState(3); n=420; p0=np.c_[rg.uniform(-26,26,n),rg.uniform(-1,1,n),rg.uniform(-12,10,n)]; v=np.c_[rg.normal(0,1.5,n),rg.uniform(3,13,n),rg.normal(0,1.5,n)]; a=max(sl-_t11,0); pp=p0+v*(1-np.exp(-1.5*a))/1.5; pp[:,1]-=1.1*a*a; life=np.clip(1.1-a/3.4,0,1)*(.5+.5*rg.rand(n))
    P=np.c_[pp,.05+.10*rg.rand(n),np.tile(HOT*5,(n,1)),life]
    h=hit(t,K11,.16)
    return dict(inst=I,eye=eye+wob(t,.05),at=at,fov=40,ap=.055,focus=np.linalg.norm(eye-np.array([np.clip(eye[0],-13,13),2.5,0])),sr=24,sc=(0,2,2),parts=P,refl=0,amb=.7,
        lamps=[((-13,-.3,3.4),(13,-.3,3.4),HOT*(9+20*h)),((-13,-.3,-3.4),(13,-.3,-3.4),HOT*(12+24*h))],
        boxes=[((-14,20,20),(7,0,5),(0,4,-4),(12.5,11.6,10.2),.25),((16,14,-18),(9,0,3),(0,3,2),(12,8.6,6.2),.3)],
        skyT=(.030,.026,.024),skyH=(.032,.022,.017),fog=(.020,.0125,.0085),bgG=(.16,.06,.025),bgS=.8,bgP=(0,-.2),fogD=.013,
        post=dict(bloom=.13,streak=.09,grain=.035,vig=.42,shake=shk(t,.010,.13,K11),flash=.85*np.exp(-max(t-_t11,0)*16) if t>=_t11-.02 else 0,ca=.0012+.006*h))
lin1=lambda x:x
# ───────────────────────────────────────── 12 · STAIRCASE ─ SWE-bench Verified, true zero baseline, one slab per kick
SWE=[(33.4,'3.5 Sonnet','JUN 2024',CLAY,.0),(49.0,'3.5 Sonnet','OCT 2024',CLAY*1.35,.0),(62.3,'3.7 Sonnet','FEB 2025',OLIVE*1.4,.0),(72.5,'Opus 4','MAY 2025',SKY*1.0,.0),(77.2,'Sonnet 4.5','SEP 2025',FIG*.85,.0),(80.9,'Opus 4.5','NOV 2025',BRASS,1.),(87.6,'Opus 4.7','APR 2026',SLATE*4,.0),(95.0,'Fable 5','JUN 2026',IVORY,.0)]
K12=np.array([44.21,44.76,45.30,46.03,46.55,47.12,48.21,48.94]); _bw,_bs=2.5,2.86
def stairs(t):
    I=Inst(); sc=.095
    I.add('plane',trs([10,0,0],[300,1,160]),(.62,.60,.555),0,.34,pat=1)
    xs=np.arange(8)*_bs
    for i,(v,nm,dt,c,mt) in enumerate(SWE):
        if t<K12[i]-.06: continue
        k=float(spring(t-K12[i]+.06,15,8.5)) if t>K12[i]-.06 else 0; h=v*sc*k; g=np.exp(-max(t-K12[i],0)/.22)
        I.add('slab',trs([xs[i],h/2,0],[_bw,max(h,.02),1.5]),np.asarray(c)*(.62 if i<7 else 1.05),mt,.30 if mt else .36,.9*g if i<7 else .5*g,pat=2 if mt else 0)
        cv=v*eo(lin(CUR['t'],K12[i]-.06,K12[i]+.24),5); dark=SLATE*.9
        text(I,'numb',f'{cv:.1f}',(xs[i],h+.14,.25),1.02,dark,ext=.20,bev=.012,rough=.3,tnum=True)
        ink=IVORY*1.05 if i not in(5,7) else SLATE
        text(I,'serif',nm,(xs[i]+.02,.34,.752),min(1.12,(v*sc-.62)/M.shape('serif',nm)[1]),ink,ext=.04,bev=.004,rot=rz(np.pi/2),align=0,rough=.45,per=lambda j,m:((0,0,-.12*(1-eo(lin(t,K12[i]+.04+j*.012,K12[i]+.25+j*.012),4))),1)) if h>1 else None
        if h>1: text(I,'mono',dt,(xs[i]+.86,.36,.752),.30,ink,ext=.03,bev=.003,rot=rz(np.pi/2),align=0,track=.06,rough=.5)
    # the 100 % line
    q=eo(lin(t,47.4,48.3),4)
    if q>0: I.add('cube',trs([-1.6+q*9.9,100*sc,-.7],[19.8*q,.035,.035]),CLAY,0,.5,.1); text(I,'mono','100 %',(-1.6,100*sc+.16,-.7),.42,CLAY,ext=.04,bev=.004,align=0,rough=.5)
    f=np.interp(t,np.r_[K12-.10,49.2],np.r_[np.arange(8),7.]); i=int(np.searchsorted(K12,t+.05)-1); i=max(i,0); u=eo(lin(t,K12[i]-.05,K12[i]+.40),4); fx=(max(i-1,0)+(i-max(i-1,0))*u); fx+=.25*lin(t,K12[i]+.1,K12[i]+1.0); tp=np.interp(fx,np.arange(8),[s[0]*sc for s in SWE])
    wd=sss(lin(t,48.80,49.45)); X=fx*_bs
    yaw=.42-.62*lin(t,44.2,48.9); d=10.0+2.6*lin(t,44.2,48.8)
    e1=np.array([X-1.4+d*np.sin(yaw),1.2+tp*.42,d*np.cos(yaw)+1.]); a1=np.array([X-1.0,tp*.66+1.25,0])
    eye=mix(e1,(8.4,3.4,22.6),wd); at=mix(a1,(10.0,5.7,0),wd)
    return dict(inst=I,eye=eye+wob(t,.03),at=at,fov=44-4*wd,ap=.05*(1-wd)+.02,focus=np.linalg.norm(eye-np.array([at[0],at[1],.7])),sr=15,sc=mix((X,3,0),(10,4,0),wd),amb=.50,refl=.10,floorEnv=.5,
        boxes=[((X-9,15,12),(3.4,0,2.2),(0,2.4,-2.2),(11,10.2,9.0),.2),((26,9,9),(0,0,4),(0,4,0),(4.6,4.0,3.4),.4)],
        skyT=(.88,.86,.81),skyH=(.76,.735,.69),skyB=(.45,.42,.38),fog=(.56,.525,.47),bgT=(.60,.565,.51),bgG=(.12,.10,.08),bgS=.9,fogD=.0045,post=dict(bloom=.05,streak=.0,grain=.025,vig=.38,expo=1.0,shake=shk(t,.006,.10,K12)))
# ───────────────────────────────────────── 13 · DRUM ─ ten releases in seven months, one face each
REL=[('Opus 4.7','APR 16',SLATE*3,IVORY,0),('Opus 4.8','MAY 28',KRAFT*.9,SLATE,0),('Fable 5','JUN 9',IVORY,CLAY,0),('Sonnet 5','JUN 30',CLAY,IVORY,0),('Opus 5','JUL 24',SKY*.85,IVORY,0),('Fable 5.1','SEP 1',OLIVE,IVORY,0),('Opus 5.5','SEP 22',BRASS,SLATE,1),('Sonnet 5.5','SEP 28',FIG*.72,IVORY,0),('Haiku 5.5','OCT 7',IVORY*.92,SLATE,0),('Fable 5.2','NOV 9',SLATE*1.2,HOT,0)]
K13=np.array([50.03,50.58,51.12,51.49,51.85,52.40,52.94,53.49,54.03,54.76]); _n13=10; _R13=6.4; _H13=2*_R13*np.tan(np.pi/_n13)*.985
CAM13=[(0,0,0),(-.26,.10,.03),(.24,-.08,-.03),(0,.16,0),(-.30,-.05,-.04),(.28,.06,.04),(-.12,.0,0),(.26,.12,.03),(-.24,-.08,-.03),(0,0,0)]
def drum(t):
    I=Inst(); i=max(int(np.searchsorted(K13,t+.09)-1),0); u=eo(lin(t,K13[i]-.09,K13[i]+.20),5) if i else 1.; idx=(i-1+u if i else 0.); idx+=.05*np.sin(np.clip(t-K13[i],0,1)*18)*np.exp(-max(t-K13[i],0)*9)
    if i==0: idx=-1.6*(1-eo(lin(t,K13[0]-.04,K13[0]+.24),4))
    stp=2*np.pi/_n13
    out=sss(lin(t,54.86,55.55))
    for j,(nm,dt,bc_,ink,mt) in enumerate(REL):
        a=(j-idx)*stp; Rj=rx(-a); c=Rj@np.array([0,0,_R13]); I.add('boxs',trs(c-Rj@np.array([0,0,.45]),[17.5,_H13,.9],Rj),bc_,mt,.28 if mt else .42,0,pat=2 if mt else 3)
        if abs(((j-idx)+5)%10-5)<2.6:
            w=M.shape('serif',nm)[1]; s=min(13.0/w,3.55); text(I,'serif',nm,c+Rj@np.array([0,-.33*s-.16,.0]),s,ink,ext=.10,bev=.007,rot=Rj,rough=.3,metal=0,emis=.25 if j==9 else 0)
            text(I,'mono',dt+', 2026',c+Rj@np.array([-w*s/2,_H13/2-.60,.0]),.40,ink,ext=.03,bev=.003,rot=Rj,align=0,track=.08,rough=.5)
    I.add('cyl',trs([0,0,0],[5.6,8.6,5.6],rz(np.pi/2)),SLATE*3,.0,.4)
    cx=np.array(CAM13[i-1] if i else CAM13[0],float)*(1-u)+np.array(CAM13[i],float)*u; dr=t-K13[i]
    dst=8.9-.45*dr; e1=np.array([np.sin(cx[0])*dst,cx[1]*dst,_R13+np.cos(cx[0])*dst]); e2=np.array([-13.5,6.4,17.])
    eye=mix(e1,e2,out); at=mix((cx[0]*-.6,0,_R13),(0,0,0),out)
    return dict(inst=I,eye=eye,at=at,roll=cx[2]*(1-out),fov=54,ap=.05,focus=np.linalg.norm(eye-np.array([0,0,_R13]))*(1-out)+out*19,sr=13,sc=(0,0,_R13*.4),amb=.55,refl=0,
        boxes=[((-9,11,19),(3,0,1.2),(0,1.6,-1.6),(12,11.2,10),.2),((14,2,15),(0,0,2),(0,6,0),(5,4.4,3.8),.35),((-15,-7,10),(0,0,3),(0,2,0),(3,2,1.4),.4)],
        skyT=(.20,.185,.17),skyH=(.13,.12,.11),skyB=(.05,.045,.04),fog=(.040,.034,.029),fogD=.0,bgG=(.10,.065,.04),bgS=.8,post=dict(bloom=.05,streak=.02,grain=.03,vig=.42,shake=shk(t,.007,.09,K13)))
# ───────────────────────────────────────── 14 · ONE TENTH ─ Haiku input price $1.00 → $0.10
_t14=55.85
def tenth(t):
    I=Inst(); I.add('plane',trs([0,0,0],[160,1,160]),(.60,.235,.125),0,.55,pat=3); th=.50
    lv=[56.40+i*.045 for i in range(9)]                                 # nine plates leave, top first
    drop=eo(lin(t,_t14-.10,_t14+.18),4)
    for i in range(10):
        y=th*(i+.5)*1.02+6*(1-eo(lin(t,_t14-.14+i*.018,_t14+.12+i*.018),4)); x=-3.7; R=ry(.10*np.sin(i*2.3)); al=0
        if i>0:
            e=t-lv[9-i]
            if e>0: d=1 if i%2 else -1; x+=d*(30*e*e+5*e)*1.2; y+=2.2*e-3*e*e+.3*np.sin(i)*e; R=ry(.10*np.sin(i*2.3)+d*e*3.0)@rz(-d*e*1.4)
        if abs(x)<26: I.add('slab',trs([x,max(y,th*.5),0],[4.0,th*.97,2.5],R),IVORY if i else BRASS,1. if i==0 else 0,.26 if i==0 else .45,0,pat=2 if i==0 else 3)
    cv=1.-.9*lin(CUR['t'],56.42,56.86); s=4.1
    if t>_t14-.05: text(I,'numb',f'${cv:.2f}',(-1.0,.03,.2),s*.80,IVORY*1.05,ext=.22,bev=.012,align=0,tnum=True,rough=.3,per=lambda j,m:((0,-4*(1-eo(lin(t,_t14+j*.03,_t14+.25+j*.03),5)),0),1))
    eye=path(t,[(_t14-.05,(-4.5,2.6,8.4)),(56.35,(-1.4,3.0,12.4),lambda x:eo(x,3)),(57.1,(.6,2.0,12.4),ss),(58.25,(1.5,1.7,11.7),ss)]); at=path(t,[(_t14-.05,(-3.4,2.8,0)),(56.35,(.1,2.35,0),lambda x:eo(x,3)),(57.1,(.5,1.7,0),ss),(58.25,(.9,1.55,0),ss)])
    return dict(inst=I,eye=eye+wob(t,.02),at=at,fov=44,ap=.05,sr=9,sc=(0,2,0),amb=.62,refl=0,boxes=[((-8,11,8),(2.2,0,1.6),(0,1.8,-1.6),(13,12.2,10.8),.2),((5,5,16),(4,0,0),(0,2.6,0),(8.5,7.8,6.6),.4)],
        skyT=(.62,.40,.30),skyH=(.52,.27,.17),skyB=(.30,.12,.07),fog=(.50,.20,.105),bgT=(.56,.235,.125),bgG=(.08,.05,.03),fogD=.014,post=dict(bloom=.05,streak=0,grain=.028,vig=.4,shake=shk(t,.006,.10,np.array([55.85,56.40]))))
# ───────────────────────────────────────── 15 · THE ROAD ─ every release at its true date
import datetime as _dt
_D=lambda y,m,d:(_dt.date(y,m,d)-_dt.date(2023,3,14)).days
ROAD=[((2023,3,14),'Claude',HOT*.55),((2023,7,11),'Claude 2',IVORY),((2023,11,21),'Claude 2.1',IVORY*.9),((2024,3,4),'Claude 3',BRASS),((2024,6,21),'3.5 Sonnet',CLAY),((2024,10,22),'3.5 Haiku',CLAY*1.3),((2025,2,24),'3.7 Sonnet',OLIVE*1.3),((2025,5,22),'Claude 4',SKY),((2025,8,5),'Opus 4.1',SKY*.8),((2025,9,29),'Sonnet 4.5',FIG),((2025,10,15),'Haiku 4.5',FIG*1.2),((2025,11,24),'Opus 4.5',FIG*.8),((2026,2,5),'Opus 4.6',KRAFT),((2026,2,17),'Sonnet 4.6',KRAFT*1.2),((2026,4,16),'Opus 4.7',SLATE*5),((2026,5,28),'Opus 4.8',KRAFT*.9),((2026,6,9),'Fable 5',IVORY),((2026,6,30),'Sonnet 5',CLAY),((2026,7,24),'Opus 5',SKY*.85),((2026,9,1),'Fable 5.1',OLIVE),((2026,9,22),'Opus 5.5',BRASS),((2026,9,28),'Sonnet 5.5',FIG*.72),((2026,10,7),'Haiku 5.5',IVORY*.92),((2026,11,9),'Fable 5.2',SLATE*3)]
_zs=.17; _END=_D(2026,12,21)*_zs; _t15=58.24
def road(t):
    """dawn on a salt flat: one standing stone per release, spaced by real dates, and a light where the newest will be"""
    I=Inst(); I.add('plane',trs([0,0,-_END/2],[900,1,900]),(.50,.41,.335),0,.50,pat=1)
    zc=path(t,[(_t15-.02,(17.,)),(58.76,(6.5,),lambda x:eo(x,2)),(60.58,(-_END*.50,),lambda x:ei(x,1.5)),(61.0,(-_END*.60,),lin1),(61.67,(-_END*.645,),lin1),(63.49,(-_END+7.,),lambda x:ei(x,2.2))])[0]
    for i,(d,nm,c) in enumerate(ROAD):
        z=-_D(*d)*_zs; sd=-1 if i%2 else 1; near=zc-z
        if near<-3 or near>150: continue
        h=6.8+1.1*np.sin(i*1.7); up=eo(lin(near,140,95),3); x=sd*(3.5+.25*np.cos(i*2.1))
        I.add('slab',trs([x,h/2*up,z],[.55,h*up+.01,2.6]),np.asarray(c)*(.8 if c is not None and np.max(c)>.5 else 1.1),1. if nm in('Claude 3','Opus 5.5') else 0,.34)
        k=eo(lin(near,33,21),5); s=1.9
        if k>0: text(I,'serif',nm,(x+sd*.75,.44-2.3*(1-k),z+1.4),s,SLATE*2,ext=.14,bev=.01,align=0 if sd>0 else 1,rough=.35)
    for y in(2024,2025,2026):
        z=-_D(y,1,1)*_zs; near=zc-z
        if -3<near<130: text(I,'numb',str(y),(0,.03,z+1.0),2.9,CLAY*.9,ext=.02,bev=.002,rot=rx(-np.pi/2),rough=.6,per=lambda j,m_:((0,0,0),(1,4.2,1))); I.add('cube',trs([0,.012,z-1.7],[6.2,.03,.10]),CLAY)
    m=np.arange(0,46); zz=-m*30.4375*_zs; I.add('cube',trs(np.c_[np.zeros(len(m)),np.full(len(m),.012),zz],[.08,.03,.8]),SLATE*3,0,.5)
    k=lin(-zc,0,_END); I.add('slab',trs([0,5.5,-_END-4],[.60,11.,.60]),IVORY,0,.4,16)
    y=2.5+1.3*np.exp(-((t-61.3)/.35)**2); eye=np.array([.5*np.sin(t*1.9),y,zc]); at=np.array([.2*np.sin(t*1.9+.6),2.5,zc-14])
    fv=path(t,[(58.8,(50,)),(60.5,(70,),ss),(61.1,(46,),ss),(61.67,(48,),ss),(63.3,(84,),ss)])[0]
    g=.35+.9*k**2
    return dict(inst=I,eye=eye,at=at,roll=.04*np.sin(t*1.9),fov=fv,ap=.03,focus=11,near=.08,far=700,sr=20,sc=(0,1.5,zc-12),refl=.12,floorEnv=.35,amb=.30,
        boxes=[((3.,10.5,zc-46),(3.2,0,0),(0,1.9,.6),np.array([44,27,14.5]),.25,(0,1,zc-9)),((-9,9,zc+7),(5,0,2),(0,3.5,-1),(4.4,4.2,4.6),.4,(0,2,zc-12))],
        skyT=(.30,.31,.37),skyH=(.72,.44,.28),skyB=(.20,.15,.12),fog=(.74,.42,.245),bgT=(.225,.235,.30),bgY=.1,bgG=np.array([.9,.52,.26])*g,bgS=.40+.4*k**3,bgP=(0,.0),fogD=.0098,
        post=dict(bloom=.09,streak=.04,grain=.03,vig=.45,expo=.92,rays=.05+.25*k**4,shake=shk(t,.004,.1),ca=.001+.004*lin(t,62.2,63.49),flash=ei(lin(t,63.22,63.49),4)*.95))
def lone(t):
    """silence: the cursor from the first frame, alone"""
    I=Inst(); on=1. if (t<64.02 or 64.24<t<64.44) and t>=63.85 else 0.
    I.add('plane',trs([0,0,0],[200,1,200]),(.012,.0115,.011),0,.22,pat=1)
    if on: I.add('slab',trs([0,.80,0],[.20,1.42,.20]),HOT*.55+IVORY*.45,0,.4,5.)
    return dict(inst=I,eye=(0,.95,9.5-.5*(t-63.85)),at=(0,.85,0),fov=34,ap=.03,sr=4,sc=(0,.8,0),refl=.12,floorEnv=.1,boxes=[],lamps=[((0,.2,0.),(0,1.4,0.),HOT*1.6*on)],fog=(.002,.002,.002),fogD=.03,post=dict(bloom=.16,streak=.10,grain=.035,vig=.5))
