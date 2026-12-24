from lib import *
# ───────────────────────────────────────── 05 · TRIAD ─ Claude 3. Three metals, three heights.
_t5=TICKS[61]
def triad(t):
    I=Inst(); T=[b(48),b(50),b(52)]; Hh=[2.15,3.35,4.9]; X=[-3.0,0,3.35]; Wd=[1.15,1.35,1.6]; nm=['Haiku','Sonnet','Opus']; Zz=[.9,0,-1.0]
    C=[BRASS*1.05,CLAY*1.5+.03,np.array([.115,.108,.10])]; R_=[.24,.27,.17]; P=[2,2,0]
    I.add('plane',trs([0,0,0],[120,1,120]),(.030,.024,.019),0,.22,pat=1)
    for k in range(3):
        u=t-T[k]+.06; r=eo(lin(u,0,.62),5.5); y=-Hh[k]-.3+(Hh[k]+.3)*r; yaw=(1-r)*1.1+[-.10,-.02,.12][k]; R=ry(yaw)
        I.add('slab',trs([X[k],y+Hh[k]/2,Zz[k]],[Wd[k],Hh[k],.42],R),C[k],1,R_[k],0,pat=P[k],ex=(k*3.1,0,0,0))
        # the name runs up the face of its own monolith
        s=Wd[k]*.80; w=M.shape('serif',nm[k])[1]*s; f=min(1,(Hh[k]*.86)/w); s*=f
        pos=np.array([X[k],y,Zz[k]])+R@np.array([s*.30,.18*Hh[k]**.5,.235]); g=eo(lin(t,T[k]+.18,T[k]+.75),4)
        text(I,'serif',nm[k],pos,s,IVORY*1.05 if k!=0 else SLATE*1.2,ext=.05,bev=.006,rot=R@rz(np.pi/2),align=0,rough=.35,metal=0.,per=lambda j,m:((0,0,-.10*(1-eo(lin(t,T[k]+.15+j*.035,T[k]+.45+j*.035),5))),1))
    sw=(t-_t5)/(b(56.5)-_t5); lx=-9+18*((t-_t5)/(2*B)%1)  # a light bar crosses the metals once per half bar
    eye=path(t,[(_t5-.02,(-5.6,.55,4.2)),(b(50),(-3.6,.85,6.0),'c'),(b(52),(-.4,1.15,7.6),'c'),(b(54),(1.3,1.5,8.6),'c'),(b(56.6),(.2,1.9,9.5),'c')]); at=path(t,[(_t5-.02,(-3.1,1.05,.5)),(b(50),(-1.4,1.6,.2),'c'),(b(52),(1.4,2.2,-.3),'c'),(b(54),(.6,2.15,-.2),'c'),(b(56.6),(.35,2.2,0),'c')])
    return dict(inst=I,eye=eye+wob(t,.02),at=at,fov=36,ap=.05,sr=8,sc=(0,2,0),refl=.05,amb=.8,floorEnv=.05,
        boxes=[((-6,7.5,7),(1.8,0,1.2),(0,1.6,-1.2),(15,13,10.6),.25),((lx,4.2,6.5),(.38,0,0),(0,4.5,0),np.array([1.,.86,.68])*8.,.5),((8.5,4,1.5),(0,0,2.2),(0,3.6,0),(3.4,2.5,1.7),.3),((0,9,-7),(7,0,0),(0,.9,.9),(3.2,2.7,2.3),.3)],
        skyT=(.045,.036,.028),skyH=(.03,.022,.016),skyB=(.015,.011,.008),fog=(.030,.021,.014),bgT=(.012,.009,.007),bgG=(.075,.043,.022),bgS=.75,bgP=(0,-.15),fogD=.030,post=dict(bloom=.10,streak=.07,grain=.035,vig=.55,shake=shk(t,.004,.12,np.array(T))))
# ───────────────────────────────────────── 06 · NEEDLE ─ >99% recall, needle in a haystack
_t6=b(56.5); _q=np.random.RandomState(11); _N=5200
_np=np.c_[_q.uniform(-9,9,_N),_q.beta(1.2,2.2,_N)*7.5-.4,_q.uniform(-13,10,_N)]; _nr=np.einsum('nij,njk->nik',ry(_q.uniform(0,6.28,_N)),rx(_q.normal(np.pi/2,.55,_N))); _nl=_q.uniform(1.1,2.9,_N); _nc=_q.rand(_N)
_nd=np.array([.35,1.55,-4.2]); _keep=np.linalg.norm(_np-_nd,axis=1)>.75
def needle(t):
    I=Inst(); u=lin(t,_t6-.02,b(64)); g=b(60.0)
    eye=path(t,[(_t6-.02,(-3.4,4.4,11.5)),(b(59.2),(-.25,1.95,1.3),lambda x:sss(x)),(b(60),(.30,1.55,-1.75),lambda x:eo(x,5)),(b(64)+.05,(.62,1.50,-1.45),ss)]); at=_nd+np.array([0,0,0])+path(t,[(_t6,(0,.6,0)),(b(59.4),(0,0,0),ss),(b(64),(0.0,0,0))])
    # hay parts in front of the lens
    d=_np-eye; f=norm(at-eye); al=d@f; per=d-al[:,None]*f; pr=np.linalg.norm(per,axis=1); push=np.where((al>0)&(al<7),np.maximum(0,.95-pr)*1.0,0); P=_np+per/(pr[:,None]+1e-6)*push[:,None]
    sp=eo(lin(t,g-.05,g+.55),5); d2=P-_nd; r2=np.linalg.norm(d2,axis=1); P=P+d2/(r2[:,None]+1e-6)*(sp*1.9*np.exp(-r2/2.6))[:,None]
    R=_nr@ry(0)if False else _nr; k=_keep
    I.add('rod',trs(P,np.c_[np.full(_N,.017),_nl,np.full(_N,.017)],R)[k],(BRASS*(.35+.75*_nc[:,None]))[k],1,.34)
    h=.6+2.6*hit(t,np.array([b(58),b(59),b(60),b(61),b(62),b(63)]),.25); sc=1+.25*sp
    I.add('rod',trs(_nd,[.020*sc,1.9,.020*sc],rz(.35)@rx(.25)),HOT,0,.4,3.2*h)
    I.add('plane',trs([0,-.4,0],[120,1,120]),(.03,.022,.016),0,.5,pat=1)
    if t>g-.02:
        s=.86; pp=_nd+np.array([.10,-.33,.16])
        text(I,'num','>99%',pp,s,IVORY,ext=.10,rough=.24,rot=ry(.10),lift=False,per=lambda j,m:((0,0,-1.6*(1-eo(lin(t,g+j*.04-.02,g+j*.04+.35),6))),eo(lin(t,g+j*.04-.02,g+j*.04+.3),6)))
    return dict(inst=I,eye=eye+wob(t,.012,1.1),at=at,fov=path(t,[(_t6,(46,)),(b(60),(38,),ss)])[0],ap=.016,focus=np.linalg.norm(eye-_nd)-.1*sp,sr=7,sc=_nd,near=.04,lamps=[(_nd-np.array([.2,.8,0]),_nd+np.array([.2,.8,0]),HOT*1.5*h)],
        boxes=[((-7,8,4),(1.4,0,1.2),(0,1.2,-1.0),(10,7.8,5.4),.25),((6,5,-9),(2,0,1),(0,2,0),(7,4.6,2.6),.3)],skyT=(.05,.037,.025),skyH=(.04,.026,.015),fog=(.040,.025,.013),bgG=(.09,.05,.02),fogD=.045,amb=1.,refl=0,post=dict(bloom=.16,streak=.09,grain=.04,vig=.55))
# ───────────────────────────────────────── 07 · TILES ─ Claude 3.5 Sonnet, on a mechanical relief wall
_t7=b(64); TW,TH=88,50; _bm={k:bitmap(k,f,TW,TH,p) for k,f,p in(('3.5','serifb',.07),)}
def _arrow():
    from PIL import Image,ImageDraw
    im=Image.new('L',(TW*8,TH*8)); d=ImageDraw.Draw(im); P=np.array([(0,0),(0,17),(4.1,13.2),(6.9,19.6),(9.6,18.4),(6.9,12.2),(12.4,12.2)])*17+np.array([240,30]); d.polygon([tuple(p) for p in P],fill=255); return np.asarray(im.resize((TW,TH),Image.BOX),float)/255
_bm['arrow']=_arrow()
_ix,_iy=np.meshgrid(np.arange(TW),np.arange(TH)); _tx=(_ix-TW/2+.5).ravel(); _ty=(TH/2-.5-_iy).ravel(); _tn=np.random.RandomState(5).rand(TW*TH)
def glyphs():
    from PIL import Image,ImageDraw
    k=8; im=Image.new('L',(TW*k,TH*k)); d=ImageDraw.Draw(im); R=lambda a,b_,c,e,f:d.rounded_rectangle([a*k,b_*k,c*k,e*k],radius=2*k,fill=f)
    R(18,3,70,38,255); R(21,6,67,35,0); d.rectangle([39*k,38*k,49*k,43*k],fill=255); R(30,43,58,47,255); g=Image.new('L',im.size); q=ImageDraw.Draw(g)      # a computer
    q.line([(28*k,13*k),(36*k,20*k),(28*k,27*k)],fill=255,width=4*k,joint='curve'); q.rectangle([40*k,25*k,52*k,28*k],fill=255)                              # its prompt
    f=lambda x:np.asarray(x.resize((TW,TH),Image.BOX),float)/255; return f(im),f(g)
_bm['pc'],_scr=glyphs(); _bm['10 min']=bitmap('10 min','numb',TW,TH,.06)
def wall(t,seq,rings,T0,T1,ground,face,glow=None,world=None,light=1.):
    I=Inst(); s=.2; h=np.zeros(TW*TH); spin=np.zeros(TW*TH); edge=np.zeros(TW*TH)
    for T,k,c in seq:
        d=np.hypot(_tx-c[0],_ty-c[1]); loc=T-.10+d*.0062+_tn*.03; x=cl((t-loc)/.34); e=np.where(x>0,1-np.exp(-6*x)*np.cos(9*x),0); e=np.where(x>=1,1,e); tgt=_bm[k].ravel()
        h=h*(1-e)+tgt*e; w=np.where((x>0)&(x<1),np.sin(np.pi*x),0); spin+=w*.9; edge=np.maximum(edge,w)
    for T,cx,cy in rings:            # a click sends a ring through the wall
        if t>T: d=np.hypot(_tx-cx,_ty-cy); q=(t-T)*62; h=h+.75*np.exp(-((d-q)/2.6)**2)*np.exp(-(t-T)*1.7)
    br=.05*np.sin(_tx*.21+t*2.6)*np.sin(_ty*.27-t*2.1); em=np.zeros(TW*TH)
    if glow: em=_scr.ravel()*ss(lin(t,glow,glow+.10))*(1.5+2.2*np.exp(-max(t-glow,0)*5)); h=np.maximum(h,_scr.ravel()*ss(lin(t,glow,glow+.10))*.8)
    z=.95*h+br+.30*edge; on=cl(h)[:,None]; col=ground*(.86+.22*_tn[:,None])*(1-on)+face*on; g_=cl(em)[:,None]; col=col*(1-g_)+HOT*g_
    I.add('chip',trs(np.c_[_tx*s,_ty*s,z],[s*.955,s*.955,1.2],ry(spin*.55)),col,0,.46,em)
    u=(t-T0)/(T1-T0); K=lambda x:T0+(T1-T0)*x
    eye=path(t,[(T0-.02,(-7.5,-3.2,9.0)),(K(.25),(-3.2,-1.6,13.6),'c'),(K(.5),(2.6,.6,14.2),'c'),(K(1.)+.05,(3.8,1.2,12.6),'c')]); at=path(t,[(T0-.02,(-1.8,-.4,0)),(K(.25),(0,0,0),'c'),(K(1.)+.05,(.2,0,0),'c')])
    W_=world or ((.32,.24,.18),(.26,.17,.115),(.16,.08,.05),(.25,.08,.045))
    return dict(inst=I,eye=eye,at=at,fov=40,ap=.05,focus=np.linalg.norm(eye-at)-.6,sr=11,sc=(0,0,0),roll=path(t,[(T0,(-.05,)),(K(.5),(.02,),ss),(T1,(0,))])[0],boxes=[((-13,8,7.5),(0,1.6,0),(1.3,0,1.6),np.array([19,17.4,15])*light,.25),((10,-6,9),(2,0,-2),(0,2,0),(1.5,1.15,.9),.4)],
        skyT=W_[0],skyH=W_[1],skyB=W_[2],fog=W_[3],amb=.62,shadow=1.,refl=0,post=dict(bloom=.04 if not glow else .10,streak=0. if not glow else .04,grain=.03,vig=.38,th=2. if not glow else 1.,expo=1.05,shake=shk(t,.003,.1,np.array([x[0] for x in seq]))))
def tiles(t): return wall(t,[(b(64),'3.5',(-20,0)),(b(67.5),'arrow',(0,-28))],[(b(69.5),-13,20),(b(70.5),-13,20)],b(64),b(72),CLAY,IVORY*1.02)
def feat(t):
    """Opus 5.6 builds a working virtual computer in ten minutes"""
    return wall(t,[(44.21,'10 min',(-30,0)),(45.30,'pc',(0,-25))],[(46.03,-4,2)],44.21,47.12,np.array([.050,.046,.042]),IVORY*.95,glow=46.03,world=((.06,.05,.045),(.05,.038,.03),(.03,.02,.015),(.02,.014,.010)),light=1.15)
# ───────────────────────────────────────── 08 · THOUGHT ─ Claude 3.7 Sonnet, hybrid reasoning
_t8=b(76)
def _tree():
    r=np.random.RandomState(23); segs=[]  # p0,p1,t0,t1,win,depth
    goal=np.array([5.4,1.35,0.]); 
    def grow(p,d,t0,dep,win):
        L=r.uniform(.55,1.0)*(1.0 if dep<3 else .8); n=5; q=p.copy(); dt=.16+.05*r.rand()
        for i in range(n):
            d=norm(d+r.normal(0,.13,3)+(norm(goal-q)*.32 if win else np.array([.03,0,0]))); q2=q+d*L/n*1.25; segs.append((q,q2,t0+dt*i/n,t0+dt*(i+1)/n,win,dep)); q=q2
        if win:
            if q[0]>goal[0]-.7: segs.append((q,goal,t0+dt,t0+dt+.12,True,dep)); return
            grow(q,d,t0+dt,dep+1,True)
            for _ in range(2): grow(q,norm(d+r.normal(0,.95,3)*np.array([.5,1.1,1.1])),t0+dt+r.uniform(0,.05),3,False)
            return
        if dep<7:
            for _ in range(2 if dep<4 else r.randint(0,3)): grow(q,norm(d+r.normal(0,.75,3)*np.array([.6,1,1.])),t0+dt+r.uniform(0,.05),dep+1,False)
    grow(np.array([-5.6,1.35,0.]),np.array([1.,.1,0]),0.,0,True); return segs
_sg=_tree(); _s0=np.array([s[0] for s in _sg]); _s1=np.array([s[1] for s in _sg]); _st=np.array([(s[2],s[3]) for s in _sg]); _sw=np.array([s[4] for s in _sg]); _sd=np.array([s[5] for s in _sg]); _tmax=_st[_sw].max(); _st=_st/_tmax
def segs(p0,p1,r):
    d=p1-p0; L=np.linalg.norm(d,axis=1)+1e-9; y=d/L[:,None]; a=np.where(np.abs(y[:,1:2])<.9,np.array([[0,1,0]]),np.array([[1,0,0]])); x=np.cross(a,y); x/=np.linalg.norm(x,axis=1,keepdims=True); z=np.cross(x,y); m=np.zeros((len(d),3,4)); m[:,:,0]=x*r[:,None]; m[:,:,1]=d; m[:,:,2]=z*r[:,None]; m[:,:,3]=(p0+p1)/2; return m
def thought(t):
    I=Inst(); T1=b(78.); T2=b(83.6); q=lin(t,T1,T2); sel=ss(lin(t,b(83.3),b(84.2)))
    y0=.0; I.add('plane',trs([0,-1.7,0],[120,1,120]),(.016,.020,.012),0,.40,pat=1)
    # fast mode: one straight line, instantly
    f=eo(lin(t,_t8-.03,_t8+.26),4); fd=1-.97*ss(lin(t,b(77.4),b(79)))
    x0=-5.6+13*ei(lin(t,b(77.3),b(78.3)),3); x1=-5.6+13*f
    if x0<x1-.02: I.add('rod',segs(np.array([[x0,1.35,0.]]),np.array([[x1,1.35,0]]),np.array([.022])),HOT,0,.4,4.5)
    g=cl((q-_st[:,0])/(_st[:,1]-_st[:,0]+1e-9)); v=g>0; e1=_s0+(_s1-_s0)*g[:,None]; tip=np.exp(-np.maximum(q-_st[:,1],0)*16)
    rad=(.022-.0018*np.minimum(_sd,8))*np.where(_sw,1.15+.9*sel,1-.35*sel); lum=np.where(_sw,.55+2.2*tip+5.5*sel,(.20+2.0*tip)*(1-.93*sel)); C=np.where(_sw[:,None],HOT*.5*(1-sel)+HOT*sel+np.array([.32,.42,.16])*(1-sel)*.6,np.array([.50,.52,.36]))
    I.add('rod',segs(_s0[v],e1[v],rad[v]),C[v],0,.4,lum[v])
    joint=v&(np.arange(len(_sd))%5==4); I.add('ball',trs(e1[joint],np.repeat((rad[joint]*2.1)[:,None],3,1)),C[joint],.0,.3,(lum*1.1)[joint])
    pop=lambda j,m:((0,-3.2*(1-eo(lin(t,_t8+.05+j*.05,_t8+.55+j*.05),6)),0),1)
    on=eo(lin(t,b(84.1),b(84.9)),4); s=3.35
    text(I,'serif','3.7',(-.1,.1,-1.9),s,IVORY*(1-.25*on)+HOT*.25*on,ext=.16,bev=.012,metal=0,rough=.24,emis=.02+.5*on,per=pop)
    eye=path(t,[(_t8-.02,(-6.4,1.5,3.0)),(b(77.6),(-4.4,1.7,6.0),lambda x:eo(x,3)),(b(83.),(1.1,2.1,8.2),ss),(b(86)+.03,(3.2,1.75,7.0),ss)]); at=path(t,[(_t8-.02,(-3.0,1.35,0)),(b(77.6),(-1.6,1.3,-.4),ss),(b(83.),(.2,1.25,-.5),ss),(b(86),(1.2,1.25,-.5),ss)])
    c=_s0[np.argmin(np.abs(_st[:,0]-q)+(~_sw)*9)]; Lp=[((x0,1.35,.3),(max(x1,x0+.01),1.35,.3),HOT*1.6*(x0<x1-.02)),(c,c+np.array([.1,0,0]),np.array([.8,.78,.5])*1.8*(1-sel)*(q>0)),((-5,1.35,.5),(5.2,1.35,.5),HOT*1.3*sel)]
    return dict(inst=I,eye=eye+wob(t,.015),at=at,fov=40,ap=.045,focus=np.linalg.norm(eye-np.array([at[0],1.3,-.6])),sr=7,sc=(0,1,-1),lamps=Lp,refl=.035,floorEnv=.1,boxes=[((-5,7,5),(2,0,1),(0,1.2,-1),(4.6,4.8,3.6),.3),((7,5,-6),(2,0,1),(0,1.6,0),(4.2,5.0,2.6),.35)],skyT=(.022,.028,.015),skyH=(.016,.021,.011),fog=(.0125,.017,.0085),bgG=(.022,.030,.013),bgS=.8,fogD=.030,post=dict(bloom=.15,streak=.06,grain=.04,vig=.5))

# ───────────────────────────────────────── 09 · DIAL → HELIX ─ 7 hours (Opus 4) becomes 30+ hours (Sonnet 4.5)
_t9=b(86); _tb=b(95.5)
def dial(t):
    I=Inst(); per=60; n=150; i=np.arange(n); ang=np.pi/2-i/per*2*np.pi; R0=4.3   # 60 slabs = 12 h, so 5 slabs = 1 h; 150 slabs = 30 h
    T7a,T7b=b(87.5),b(93); q=35*sss(lin(t,T7a,T7b))+115*eo(lin(t,_tb,b(101)),2.6); lift=sss(lin(t,_tb-.1,b(98.5)))
    y=.0+lift*(i*.052); rr=R0*(1-.0*lift); inn=eo(lin(t,_t9-.02+np.minimum(i,per)*.004,_t9+.35+np.minimum(i,per)*.004),6); vis=(i<per)|(q>i-1)
    on=cl(q-i); big=(i%5==0); L=np.where(big,1.5,1.0); grow=np.where(i<per,1.,on)
    R=np.einsum('nij,njk->nik',ry(ang),np.broadcast_to(np.eye(3),(n,3,3)))
    pos=np.stack([rr*np.cos(ang),y+.16*inn-.5*(1-inn),-rr*np.sin(ang)],-1)*np.array([1,1,1.])
    base=np.array([.62,.66,.70]); hotc=mix(CLAY*1.2,np.array([.36,.060,.085]),ss(lin(t,_tb,b(98)))); fr=np.exp(-np.maximum(q-i,0)*.35)*on*(q<n-.5)
    col=base*(1-on[:,None])+hotc*on[:,None]; I.add('slab',trs(pos,np.c_[L*grow,.34+.55*on,np.full(n,.17)],R)[vis],col[vis],0,.30,(2.6*fr+.05*on)[vis])
    fl=mix([.42,.455,.49],[.20,.135,.14],lift); I.add('plane',trs([0,0,0],[160,1,160]),fl,0,.42,pat=3)
    # hand
    a=np.pi/2-q/per*2*np.pi; hy=.42+lift*q*.052; Rh=ry(a); I.add('slab',trs(np.array([0,hy,0])+Rh@np.array([1.55,0,0]),[3.5,.10,.10],Rh),SLATE*2,0,.25); I.add('cyl',trs([0,hy*.5+.02,0],[.17,hy+.12,.17]),SLATE*2.4,0,.25)
    z=lin(t,_tb-.05,_tb+.4); s=2.5
    if z<1: text(I,'serifb','4',(0,.03-1.2*ei(z,3),1.02),3.1,IVORY*1.05,ext=.16,bev=.012,rot=rx(-np.pi/2),rough=.4,per=lambda j,m:((-1.35,0,.12*(eo(lin(t,_t9+.1,_t9+.6))-1)),1))
    if t>_tb+.1:
        k=eo(lin(t,_tb+.15,_tb+.8),5); Rc=ry(np.arctan2(eyeh(t)[0],eyeh(t)[2])); text(I,'serifb','4.5',(0,hy+.30-4*(1-k),0),3.0,IVORY*1.05,ext=.16,bev=.012,rot=Rc,rough=.35)
    eye=eyeh(t); at=path(t,[(_t9,(0,0,.3)),(b(90),(0,0,.35),ss),(_tb,(0,.0,.35),ss),(b(98.3),(0,5.0,0),ss),(b(102)+.05,(0,6.3,0),ss)])
    up=(0,1,0)
    return dict(inst=I,eye=eye,at=at,fov=42,ap=.05,sr=8.5,sc=(0,1.5,0),refl=0,amb=.60,boxes=[((-8,11,5),(1.6,0,1.2),(0,1.4,-1.2),(13,12.6,12.2),.2),((9,6,-5),(0,0,3),(0,2.6,0),(2.6,1.9,1.7),.4),(eye*1.1+np.array([0,5,0]),np.cross(norm(eye),[0,1,0])*4,(0,3,0),np.array([9,8.4,7.6])*lift,.4,(0,7,0))],
        skyT=mix([.50,.54,.58],[.20,.13,.135],lift),skyH=mix([.42,.45,.48],[.15,.09,.095],lift),skyB=(.12,.12,.12),fog=mix([.36,.39,.42],[.11,.060,.062],lift),fogD=.018,post=dict(bloom=.07,streak=.02,grain=.03,vig=.42,expo=1.05,rays=0))
def eyeh(t):
    a=.55-1.0*(t-_t9)/(b(96)-_t9)-1.9*sss(lin(t,_tb,b(102.5))); r=path(t,[(_t9-.02,(4.2,)),(b(89.5),(5.6,),ss),(_tb,(6.0,),ss),(b(98.3),(17.5,),ss),(b(102)+.05,(19.0,),ss)])[0]; h=path(t,[(_t9-.02,(6.0,)),(b(89.5),(11.6,),ss),(_tb,(12.2,),ss),(b(98.5),(5.2,),ss),(b(102)+.05,(8.8,),ss)])[0]; return np.array([r*np.sin(a),h,r*np.cos(a)])
# ───────────────────────────────────────── 10 · A MILLION ─ true-to-scale field, one tile per token
_t10=b(102)
def field(t):
    I=Inst(); T1=b(111.55); u=lin(t,_t10,T1); lg=path(t,[(_t10,(np.log(9.),),'c'),(b(104.3),(np.log(108.),),'c'),(b(106.8),(np.log(352.),),'c'),(b(108.8),(np.log(560.),),'c'),(T1,(np.log(1420.),),ss)])[0]; alt=np.exp(lg)
    # reveal radius per region (tile side: 95²≈9K · 316²≈100K · 447²≈200K · 1000²=1M)
    I.add('field',trs([500,0,500],[3000,1,3000]),IVORY,0,.5,pat=7,ex=(alt,t,u,0))
    # typography lies in each region, sized to it
    for txt,side,inn,c,thr in(('9K',95,0,IVORY,26),('100K',316,95,SLATE*1.5,105),('200K',447,316,SLATE*1.5,300),('1M',1000,447,IVORY,560)):
        k=eo(lin(np.log(alt),np.log(thr*.62),np.log(thr*1.15)),4)
        if k<=0: continue
        w=(side-inn)*(.80 if inn else .62); gw=M.shape('numb',txt)[1]; s=min(w/gw,(side-inn)*.55) if inn<316 else (95/gw*.0+ (side-inn)*.62/.73 if txt!='1M' else 300)
        if txt=='9K': p=(side/2,.4,side*.66); al=.5
        elif txt=='100K': s=74; p=(206,.6,198); al=.5
        elif txt=='200K': s=88; p=(224,.8,417); al=.5
        else: s=330; p=(500,1.2,850); al=.5
        text(I,'numb',txt,(p[0],p[1]-.02*s*(1-k),p[2]),s,c,ext=.05,bev=.006,rot=rx(-np.pi/2),align=al,rough=.5,per=lambda j,m:((0,0,-.06*s*(1-k)),1))
    c0=path(t,[(_t10,(47,0,47)),(b(104.3),(50,0,50),ss),(b(106.8),(158,0,160),ss),(b(108.8),(240,0,250),ss),(T1,(500,0,500),ss)]); az=.62-.66*ss(u); tilt=path(u,[(0,(1.05,)),(.5,(.42,),ss),(1,(.16,),ss)])[0]
    eye=c0+alt*np.array([np.sin(az)*np.sin(tilt),np.cos(tilt),np.cos(az)*np.sin(tilt)])
    return dict(inst=I,eye=eye,at=c0,up=(np.sin(-az)*1.,0,-np.cos(az)),fov=46,shift=(.30*ss(lin(u,.62,.95)),0),ap=.012*alt,near=.02*alt,far=30*alt,sr=alt*.9,sc=c0,refl=0,amb=.45,floorEnv=.3,boxes=[(c0+alt*np.array([-1.1,1.0,-.7]),alt*np.array([.25,0,-.2]),alt*np.array([.1,.2,.1]),(17,15.2,12.6),.3)],skyT=(.10,.095,.09),skyH=(.06,.055,.05),fog=(.008,.0075,.007),fogD=0.,post=dict(bloom=.09,streak=.03,grain=.035,vig=.5,ca=.001+.004*u**4))
