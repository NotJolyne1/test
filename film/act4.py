from lib import *
from act3 import lone,lin1
# ───────────────────────────────────────── 17 · MACRO ─ three glimpses of something large
_t17=64.58
def _hero(I,t,col,**k): text(I,'serifb','Opus 5.6',(0,0,0),3.0,col,ext=.30,bev=.020,**k)
def macro(t):
    I=Inst(); _hero(I,t,np.array([.86,.80,.72]),metal=1.,rough=.17); c=int(np.searchsorted([64.85,65.12],CUR['t']+.012,side='right')); u=t-[64.58,64.85,65.12][c]; u=max(u,0)
    if c==0: eye=(-6.9+.9*u,.55,2.0); at=(-5.0+.4*u,1.25,0); s=-9+44*u; fov=30
    elif c==1: eye=(4.6-.5*u,3.15,1.55); at=(3.6,1.25,0.1); s=2+22*u; fov=34
    else: e=u/.55; eye=(.2,.42+.1*u,3.0+1.3*ei(e,3)); at=(1.6-1.0*u,1.1,0); s=-6+20*u; fov=40
    return dict(inst=I,eye=eye,at=at,fov=fov,ap=.035,sr=6,sc=(0,1,0),refl=0,amb=.25,near=.05,boxes=[((s,4.5,4.2),(.45,0,0),(0,3.2,-.9),(34,27,20),.35,(s*.6,1,0)),((-s*.6,3,-5),(.3,0,0),(0,4,0),(18,8,3.6),.4,(0,1,0))],
        skyT=(.006,.006,.006),skyH=(.010,.008,.007),fog=(.003,.003,.003),post=dict(bloom=.12,streak=.14,grain=.035,vig=.5,flash=.25*np.exp(-u*22),shake=shk(t,.006,.08,np.array([64.58,64.85,65.12]))))
# ───────────────────────────────────────── 18 · OPUS 5.6
_t18=65.67; _rg=np.random.RandomState(12); _nf=260; _fd=_rg.normal(0,1,(_nf,3))*np.array([1.5,1,.9]); _fd/=np.linalg.norm(_fd,axis=1,keepdims=True); _fv=_rg.uniform(5,26,_nf); _fr=_rg.uniform(-5,5,(_nf,2)); _fs=_rg.uniform(.05,.24,_nf)
def reveal(t):
    I=Inst(); u=max(t-_t18,0); p2=np.exp(-max(t-66.39,0)/.20)*(t>=66.39)+np.exp(-max(t-67.49,0)/.22)*(t>=67.49)
    I.add('plane',trs([0,0,0],[200,1,200]),(.030,.027,.025),0,.17,pat=1)
    ink=lambda j,m:((0,0,0),1)
    k=eo(lin(t,_t18-.04,_t18+.30),6); on=ss(lin(t,66.385,66.43))
    text(I,'serifb','Opus 5.6',(0,1.12,0),3.6,mix(SLATE,np.array([.95,.91,.84]),on),ext=.30,bev=.020,rough=.24,per=lambda j,m:((((j-3.5)*.9)*(1-k),0,-5*(1-k)),1))
    W_=(.42+33*eo(lin(t,_t18-.03,_t18+.50),2.6))*(1-on)+(16.5+1.2*p2)*on; Hd=17*(1-on)+6.5*on      # the cursor opens like a door until it is the whole horizon
    I.add('boxs',trs([.35,Hd/2,-6.4],[W_,Hd,.4]),mix(HOT*.62+IVORY*.38,CLAY*.62,on),0,.6,(.95+1.6*np.exp(-u*8))*(1-on)+on*(.42+1.3*p2))
    d=_fv*(1-np.exp(-2.1*u))/2.1; pos=_fd*d[:,None]+np.array([0,2.,-2.]); pos[:,1]=np.abs(pos[:,1])-.9*u*u; v=pos[:,1]>.05
    if u>0: I.add('slab',trs(pos,np.c_[_fs*.35,_fs*1.9,_fs*.35],ry(_fr[:,0]*u*2)@rx(_fr[:,1]*u*3))[v],(HOT*.5+IVORY*.4),0,.3,(1.1*np.exp(-u*1.2)+.05))
    eye=path(t,[(_t18-.03,(-2.2,.55,6.4)),(66.10,(-.9,1.35,13.6),lambda x:eo(x,4)),(67.49,(.8,1.6,12.3),lin1),(69.4,(-1.6,1.25,11.2),ss)]); at=path(t,[(_t18-.03,(-.8,2.4,0)),(66.10,(0,2.35,0),lambda x:eo(x,4)),(67.49,(.05,2.3,0),lin1),(69.4,(-.1,2.25,0),ss)])
    rg=np.random.RandomState(2); n=700; q=np.c_[rg.uniform(-14,14,n),rg.uniform(0,8,n),rg.uniform(-9,7,n)]; q[:,0]+=.25*u; P=np.c_[q,.012+.03*rg.rand(n),np.tile(np.array([1,.72,.45])*2.2,(n,1)),.3+.6*rg.rand(n)]
    return dict(inst=I,eye=eye+wob(t,.02),at=at,fov=44,ap=.026,sr=11,sc=(0,1.5,0),refl=.07,floorEnv=.12,amb=.5,parts=P,
        lamps=[((-W_*.4,2.,-5.),(W_*.4,2.,-5.),HOT*4*(1-on)),((-6,.25,-5.),(6,.25,-5.),HOT*3*on)],
        boxes=[((-7+3*u,8,10),(3,0,1),(0,1.6,-1.3),np.array([17,15.6,13.6])*(.05+.95*on+.5*p2),.25),((9,4,3),(0,0,2.5),(0,3,0),(5,3.2,2.0),.4)],
        skyT=(.012,.011,.011),skyH=(.05,.022,.011),fog=(.020,.0105,.0065),bgG=np.array([.16,.055,.020])*(1+1.2*p2),bgS=.62,bgP=(0,.12),fogD=.020,
        post=dict(bloom=.022+.05*on,streak=.03*on,grain=.03,vig=.45,rays=.05*on,rc=(.5,.6),flash=.95*np.exp(-u*13) if t>_t18-.02 else 0,shake=shk(t,.010,.14,np.array([65.67,66.39,67.49])),ca=.0012+.006*np.exp(-u*6)))
# ───────────────────────────────────────── 19 · ONE HUNDRED ─ the same 100 slabs re-form for each benchmark; lit slabs = score
K19=np.array([65.67,67.76,69.30]); ID19=[4,2,3]; E19=71.49
ST=[(47.3,57.6),(27.0,63.0),(39.4,82.2),(65.3,91.4),(58.7,79.3)]
_i=np.arange(100)
def _lay(k):
    """→ pos, scale, euler(y,x,z)"""
    o=np.zeros(100); I1=np.ones(100)
    if k==0: return np.c_[-6.9+(_i%10)*.66,.55+(_i//10)*.66,o],np.c_[I1*.56,I1*.56,I1*.40],np.c_[o,o,o]
    if k==1: return np.c_[-8.6+_i*.174,I1*1.2,o],np.c_[I1*.118,I1*2.4,I1*1.2],np.c_[o,o,o]
    if k==2: a=np.pi/2-_i/100*2*np.pi-np.pi/100; return np.c_[4.05*np.cos(a),4.4+4.05*np.sin(a),o],np.c_[I1*.165,I1*1.15,I1*.6],np.c_[o,o,a-np.pi/2]
    if k==3: return np.c_[I1*-3.9,.05+_i*.078,o],np.c_[3.3-_i*.014,I1*.060,3.3-_i*.014],np.c_[_i*.030,o,o]
    a=np.pi-(_i+.5)/100*np.pi; return np.c_[6.1*np.cos(a),.2+6.1*np.sin(a),o],np.c_[I1*.125,I1*2.7,I1*.5],np.c_[o,o,a-np.pi/2]
LAY=[_lay(k) for k in range(5)]
#      world        old        new(+em)        rest        type
WLD=[((.018,.017,.016),KRAFT*.75,HOT,1.5,np.array([.055,.052,.048]),IVORY),
     ((.56,.165,.080),SLATE*3,IVORY,.25,np.array([.40,.105,.050]),IVORY),
     ((.74,.71,.645),SLATE*2,CLAY*.72,.10,np.array([.54,.51,.45]),SLATE),
     ((.060,.082,.036),OLIVE*1.7,IVORY,.35,np.array([.045,.060,.028]),IVORY),
     ((.018,.017,.016),KRAFT*.75,HOT*.6+IVORY*.4,2.6,np.array([.055,.052,.048]),IVORY)]
CAM19=[((-4.5,2.2,9.5),(-2.5,3.0,0),(-.2,3.5,14.6),(.25,3.55,0)),((-13.5,1.0,4.6),(-6,1.6,0),(-3.1,3.2,15.2),(-.35,3.0,0)),((0,4.4,6.0),(0,4.4,0),(0,4.7,16.6),(0,4.75,0)),((-7.6,10.5,6.6),(-3.6,3.5,0),(-.6,4.6,14.6),(.2,3.9,0)),((0,.7,6.2),(0,3.2,0),(0,2.9,14.0),(0,3.55,0))]
NUM=[((.55,2.05,.0),3.5,0),((0,3.15,.0),3.5,.5),((0,3.52,0),2.35,.5),((-1.15,2.0,.3),3.6,0),((0,.45,.6),3.0,.5)]
def hundred(t):
    I=Inst(); j_=max(int(np.searchsorted(K19,CUR['t']+.012,side='right')-1),0); k=ID19[j_]; T=K19[j_]-.03; bg,co,cn,en,cr,ct=WLD[k]; old,new=ST[k]
    p,s,a=LAY[k]
    if j_: 
        m=np.array(eo(lin(t,T+_i*.0011,T+.27+_i*.0011),4))[:,None]; p0,s0,a0=LAY[ID19[j_-1]]; arc=np.sin(m[:,0]*np.pi); p=p0*(1-m)+p*m+np.c_[arc*0,arc*.8*np.sin(_i*2.1),arc*2.2*np.cos(_i*1.7)]; s=s0*(1-m)+s*m; a=a0*(1-m)+a*m
    else: m=np.array(eo(lin(t,T+_i*.0014,T+.24+_i*.0014),5))[:,None]; p=p+np.array([0,0,9.])*(1-m)*((_i%7)/6.+.3)[:,None]
    q=eo(lin(t,T+.16,T+.50),3.2); val=old+(new-old)*q; lo=cl(old-_i); ln=cl(val-_i)*(1-lo); fr=np.exp(-np.maximum(val-_i,0)*.25)*(ln>0)*(1-lin(t,T+.5,T+.8))
    col=cr*(1-lo-ln)[:,None]+co*lo[:,None]+cn*ln[:,None]; em=en*ln+2.2*fr; R=ry(a[:,0])@rx(a[:,1])@rz(a[:,2])
    s=s*np.c_[np.ones(100),1+0*ln,1+.55*ln+.6*fr]
    I.add('slab',trs(p,s,R),col,0,.32,em)
    dk=k==2; fl=np.array(bg)*(1.0 if k in(1,2) else 1.5); I.add('plane',trs([0,0,0],[260,1,260]),fl,0,.30 if k in(0,4) else .5,pat=1 if k in(0,4) else 3)
    cv=old+(new-old)*eo(lin(CUR['t'],T+.16,T+.50),3.2); np_,ns,al=NUM[k]
    text(I,'numb',f'{cv:.1f}',np_,ns,ct,ext=.22,bev=.012,align=al,tnum=True,rough=.28,emis=.03 if not dk else 0,per=lambda j,m_:((0,0,3.5*(1-eo(lin(t,T+.01+j*.018,T+.24+j*.018),6))),1) if t>T else None)
    e0,a0_,e1,a1=CAM19[k]; w=eo(lin(t,T,T+.42),4); dr=(t-T); eye=mix(e0,e1,w)+np.array([.55*dr*(1 if k%2 else -1),.10*dr,-.75*dr]); at=mix(a0_,a1,w)
    dark=k in(0,4,3)
    bx=[((-8,12,10),(2.6,0,1.6),(0,1.8,-1.8),np.array([15,13.8,12.2])*(1. if k!=2 else .72),.22),((10,6,8),(0,0,3),(0,3.5,0),np.array([5.5,4.4,3.4]),.4)]
    lp=[]
    if en>1:
        c=p[int(min(val,99))]; lp=[(c+np.array([0,0,1.2]),c+np.array([.1,0,1.2]),HOT*7)]
    f=np.array(bg)
    return dict(inst=I,eye=eye,at=at,roll=.035*(1-w)*(1 if k%2 else -1),fov=42,ap=.045,sr=13,sc=(0,3,0),refl=.10 if k in(0,4) else 0,floorEnv=.15,amb=.55,boxes=bx,lamps=lp,
        skyT=f*1.3+.03,skyH=f*1.2+.02,skyB=f*.6,fog=f*.92,bgT=f*1.05,bgG=f*.35+np.array([.05,.02,.008])*(k in(0,4)),bgS=.8,fogD=.016 if k!=2 else .006,post=dict(bloom=.12 if dark else .04,streak=.08 if dark else 0,grain=.03,vig=.42,shake=shk(t,.007,.09,K19),flash=.35*np.exp(-max(t-T,0)*28)))
# ───────────────────────────────────────── 20 · SPARK ─ twelve generations, twelve rays
K20=np.array([71.49,71.85,72.21,72.49,72.76,73.03,73.31,73.58,73.85,74.40,74.76,75.12]); _t21=76.18
GEN=[('1',HOT*.8,0,0),('2',IVORY,0,3),('3',BRASS,1,2),('3.5',CLAY,0,0),('3.7',OLIVE*1.1,0,0),('4',SKY*.8,0,0),('4.5',np.array([.36,.060,.085]),0,0),('4.6',KRAFT,0,0),('4.7',SLATE*5,0,4),('4.8',STEEL,1,2),('5',IVORY*.9,0,0),('5.5',np.array([.9,.62,.36]),1,0)]
_ln=np.array([1.0,.93,1.03,.90,1.0,.95,1.04,.92,1.0,.94,1.02,.91])*2.75; _th=np.pi/2-np.arange(12)*np.pi/6+np.array([0,.03,-.02,.04,0,-.03,.02,.03,-.02,0,.03,-.03]); _dir=np.c_[np.cos(_th),np.sin(_th),np.zeros(12)]
CLAUDE=np.array([.694,.170,.082])*.95
def spark(t):
    I=Inst(); lit=CUR['t']+.012>=_t21; u=max(t-_t21,0); C=np.array([0,0,0.])
    R=rz(_th-np.pi/2)
    for i,(nm,c,mt,pt) in enumerate(GEN):
        e=t-K20[i]
        if e<-.16: continue
        k=1-eo(lin(t,K20[i]-.16,K20[i]),1.2) if e<0 else -.05*np.exp(-e*11)*np.sin(e*42); off=.30*(1-eo(u/.35,3))+.02+k*13.
        pulse=1+.05*np.exp(-u*5)*lit; L=_ln[i]*pulse*(1+.02*np.sin(u*2+i)*lit); w=.66
        m=trs(_dir[i]*off,[w,L,.50],R[i])
        if not lit: I.add('blade',m,c,mt,.26 if mt else .34,(.12 if i==0 else 0)+.9*np.exp(-max(e,0)/.10)*(e>=0),pat=pt,ex=(i*3.1,0,0,0))
        else: I.add('blade',m,CLAUDE,0,.40,.05+3.0*np.exp(-u*5))
        if not lit and e>-.02:
            q=eo(lin(e,0,.22),5); w_=M.shape('serif',nm)[1]*.62; text(I,'serif',nm,_dir[i]*(_ln[i]+.30+.52+.10*len(nm))+np.array([0,-.21,.0]),.62*q,IVORY,ext=.10,bev=.01,rough=.3,emis=.10)
    n=int((t>=K20).sum()); h=hit(t,K20,.14) if n else 0; dim=1-.80*sss(lin(t,75.35,76.05)) if not lit else 1.
    if not lit:
        # follow the slams round the dial, spiralling out until the whole figure is in frame
        f=np.interp(t,np.r_[71.30,K20+.02],np.r_[-.25,np.arange(12.)]); th=np.pi/2-f*np.pi/6; z=sss(lin(t,71.6,75.0)); r=3.0*(1-z); d=4.6+7.9*z
        at=np.array([r*np.cos(th),r*np.sin(th),0]); eye=at+np.array([1.9*np.sin(t*1.1)*(1-.55*z),-1.5*(1-z)+.4*np.cos(t*.9),d]); roll=.10*(1-z)*np.sin(t*1.3); fov=42
        core=.25+.10*n/12+1.4*h; I.add('ball',trs([0,0,.0],[core*.30]*3),HOT*.6+IVORY*.4,0,.4,(2.2+5*h)*max(dim,.35)*(1+.4*np.sin(t*40)*lin(t,75.4,76.1)))
        return dict(inst=I,eye=eye,at=at,roll=roll,fov=fov,ap=.06,focus=np.linalg.norm(eye-at),sr=6,sc=(0,0,0),refl=0,amb=.45*dim,lamps=[((0,0,.75),(.05,0,.75),HOT*(.7+2.6*h)*dim),((0,0,-1.),(.05,0,-1.),HOT*(1.2+4*h)*dim)],
            boxes=[((-6,7,8),(2.6,0,1),(0,1.8,-1.6),np.array([16,15,13.5])*dim,.22),((8,-3,5),(0,0,2.4),(0,3,0),np.array([6,3.6,2.2])*dim,.4),((0,8,-7),(4,0,0),(0,0,2),np.array([9,6,4])*dim,.3)],
            skyT=(.014,.013,.013),skyH=(.016,.013,.011),fog=(.0065,.0055,.005),bgG=np.array([.060,.026,.012])*(1+1.0*h)*dim,bgS=.75,fogD=0,post=dict(bloom=.09,streak=.06,grain=.032,vig=.5,shake=shk(t,.009,.10,K20),expo=1.0,rays=.02+.03*h))
    # ignition: the dark floods to daylight; the figure is Claude
    s0=1.; y0=.0
    txt='Claude Opus 5.6'; sz=1.80; wd=M.shape('serif',txt)[1]*sz; up=lambda j,m:((0,-.9*(1-eo(lin(t,_t21+.10+j*.012,_t21+.55+j*.012),5)),0),1,rx(-1.3*(1-eo(lin(t,_t21+.10+j*.012,_t21+.60+j*.012),5))))
    ty=-4.72; text(I,'serif',txt,(-.16,ty,-.62),sz,SLATE*1.6,ext=.10,bev=.008,rough=.4,per=up)
    beat=(t-_t21)/(2*B)%1; 
    if u>.5 and beat<.55: I.add('slab',trs([-.16+wd/2+.30,ty+.60,-.56],[.17,1.42,.12]),CLAY,0,.4,.1)
    I.add('plane',trs([0,0,-.95],[90,1,90],rx(np.pi/2)),(.88,.80,.68),0,.75,pat=3)          # wall
    N_=70; sl=slice(0,N_); d=(_fv[sl]*.8+4)*u; pos=_fd[sl]*d[:,None]; pos[:,2]=np.abs(pos[:,2])*1.5+.5; kp=(pos[:,2]<12.5)&(np.abs(pos[:,0])<16)&(np.abs(pos[:,1])<12)&~((np.abs(pos[:,0])<6.5)&(pos[:,1]<-2.6)&(u>.15))
    if kp.any(): I.add('slab',trs(pos,np.c_[_fs[sl]*.5,_fs[sl]*2.6,_fs[sl]*.5],rz(_fr[sl,0]*(1+u))@rx(_fr[sl,1]*(1+u*1.6)))[kp],np.where((np.arange(N_)%2==0)[:,None],CLAUDE,IVORY)[kp],0,.35)
    eye=np.array([.9-.9*ss(u/2.4),-.5-.25*ss(u/2),8.2+5.0*eo(u/1.5,3)]); at=np.array([0,-.95*eo(u/.8,3),0]); q=np.exp(-u*3.2)
    return dict(inst=I,eye=eye,at=at,fov=42,ap=.05,sr=8,sc=(0,-1,0),refl=0,amb=.60,boxes=[((-6.5+.5*u,8.5,8.5),(1.7,0,1),(0,1.3,-1.2),np.array([17,15.8,13.8])*(1+1.5*q),.2),((9,0,9),(0,0,3),(0,4,0),(3.6,3.2,2.8),.4)],lamps=[((0,0,1.4),(.05,0,1.4),HOT*26*q)],
        skyT=(.80,.77,.71),skyH=(.70,.665,.60),skyB=(.55,.50,.44),fog=(.72,.685,.61),fogD=0,post=dict(bloom=.05+.25*q,streak=.12*q,grain=.022,vig=.22,expo=1.0,flash=np.exp(-u*7),rays=.5*q,rc=(.5,.55),shake=shk(t,.010,.18,np.array([_t21])),fade=1-sss(lin(t,77.95,78.55))))
