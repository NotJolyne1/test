from lib import *
F0=dict(refl=.09,amb=1.)
# ───────────────────────────────────────── 01 · CURSOR ─ Claude, 14 March 2023
_word=M.shape('serif','Claude')
def cursor(t):
    I=Inst(); S=1.7; w=_word[1]*S; x0=-w/2; gl=_word[0]; tk=TICKS[4:10]        # one letter per tick, 1.48s → 3.30s
    k=np.searchsorted(tk,t,side='right'); xs=[x0-.12]+[x0+(gl[i+1][1] if i<5 else _word[1])*S+.10 for i in range(6)]
    cx=xs[0]
    for i in range(6): cx=mix(cx,xs[i+1],eo(lin(t,tk[i]-.03,tk[i]+.13),7)) if t>tk[i]-.03 else cx
    lvl=.10+.9*hit(t,TICKS,.30)
    if t>TICKS[10]: lvl=.35+.65*hit(t,TICKS,.30)
    I.add('plane',trs([0,0,0],[90,1,90]),(.020,.019,.018),0,.34,pat=1)
    sl=trs([cx+.09,.72,.05],[.13,1.42,.13]); I.add('slab',sl,HOT*1.0,0,.4,lvl*4.2)
    for i,(g,x) in enumerate(gl):
        if t<tk[i]-.02: continue
        u=t-tk[i]; dy=.55*(1-eo(lin(u,-.02,.16),6)); a=.9*(1-eo(lin(u,-.02,.30),6))
        I.add(('serif',g,.16,.010),trs([x0+x*S,.03+dy,0],S,rx(a)),IVORY*.92,0,.38)
    key=ss(lin(t,2.6,4.0)); L=HOT*lvl
    eye=path(t,[(0,(cx*.0-w/2-.75,.34,1.55)),(1.40,(-w/2-.35,.42,2.3),ss),(3.3,(.55,.62,5.6),sss),(4.40,(.25,.95,8.2),ss)]); at=path(t,[(0,(-w/2-.02,.70,0)),(1.40,(-w/2+.15,.66,0),ss),(3.3,(.0,.66,0),sss),(4.4,(0,.80,0),ss)])
    return dict(inst=I,eye=eye+wob(t,.012),at=at,fov=36,ap=.028*(1-.5*key),focus=np.linalg.norm(eye-np.array([cx,.7,0])) if t<3.0 else np.linalg.norm(eye-at),
        lamps=[((cx+.09,.12,.16),(cx+.09,1.35,.16),L*1.25),((cx+.09,.12,-.16),(cx+.09,1.35,-.16),L*.9)],
        boxes=[((-5.5,4.6,5.5),(1.5,0,1.5),(0,1.1,-.6),np.array([1.,.93,.85])*(.15+9.5*key),.3),((4,5,-6),(2.6,0,.6),(0,.8,.6),np.array([1.,.72,.5])*(.8+6*key),.4)],
        skyT=(.010,.010,.011),skyH=(.012,.011,.010),fog=(.004,.0038,.0036),fogD=.045,sr=5,**F0,post=dict(bloom=.16,streak=.07,grain=.05,vig=.6,ca=.0016))
# ───────────────────────────────────────── 02 · ROW ─ 9 slabs → 100 slabs. One slab = 1,000 tokens.
_t2=TICKS[12]
def row(t):
    I=Inst(); u=t-_t2; g=TICKS[16]; n=100; i=np.arange(n); sp=.62; X=i*sp
    # ignition times: nine on the first four ticks, ninety-one racing down the row after the downbeat
    ig=np.where(i<9,_t2+.02+i*.055,g+.03+np.clip(i-9,0,None)**.86/47**.86*0+(np.clip(i-9,0,90)/91)**.5*1.0)
    up=spring(t-ig,17,8); up=np.where(t<ig,0,up); hot=np.exp(-np.maximum(t-ig,0)/.40)*(t>=ig)
    H=1.42; m=trs(np.c_[X,H/2*np.maximum(up,.02)-.0,np.zeros(n)],np.c_[np.full(n,.13),H*np.maximum(up,.012),np.full(n,.52)])
    k=up>.01
    first=i<9
    col=np.where(first[:,None],HOT,IVORY*.9); em=np.where(first,.55+1.5*hot,0.02+1.5*hot); colh=np.where(first[:,None],HOT,mix(IVORY,HOT,.0))
    # hot slabs glow clay then cool to ivory
    cc=np.where(first[:,None],HOT,IVORY*(1-hot[:,None])+HOT*hot[:,None])
    I.add('slab',m[k],cc[k],0,.36,em[k])
    I.add('plane',trs([30,0,0],[260,1,90]),(.022,.021,.020),0,.30,pat=1)
    head=np.interp(t,ig[9:],X[9:]) if t>g else X[8]
    a=ss(lin(u,0,.35)); s1=1.25
    text(I,'num','9,000',(X[8]+.75,.02-1.7*ei(lin(t,g-.12,g+.12),3),.1),1.72,IVORY,ext=.16,rough=.32,align=0,per=lambda j,m:((0,-1.7*(1-eo(lin(t,_t2+.38+j*.05,_t2+.78+j*.05),7)),0),1))
    e=t-(g+.95); ec=CUR['t']-(g+.95)
    if e>0:
        v=100000 if ec>.62 else int(9000+91000*eo(ec/.62,4)//1)
        text(I,'num',f'{v:,}',(X[99]+.9,.02,.0),2.35,IVORY,ext=.16,rough=.32,align=0,per=lambda j,m:((0,-3.*(1-eo(lin(e,j*.03,.40+j*.03),7)),0),1))
    hd=X[8]+56.4*cl(t-g-.03)**2; w=sss(lin(t,g+.62,TICKS[24]-.25)); v0=ss(lin(t,g-.05,g+.4))      # chase the ignition front, then overtake it to the number
    e0=path(t,[(_t2,(-1.2,.55,3.1)),(g-.05,(5.6,1.05,10.6),ss)]); a0=path(t,[(_t2,(2.0,.72,0)),(g-.05,(6.1,.80,0),ss)])
    eye=mix(mix(e0,(hd-6.5,1.35,5.4),v0),(X[99]+9.6,1.9,12.4),w); at=mix(mix(a0,(hd-1.2,.9,-.4),v0),(X[99]+3.6,1.25,0),w)
    act=[j for j in range(n) if ig[j]<=t]; Ls=[]
    if act:
        c=np.average(X[act],weights=hot[act]+1e-3); Ls=[((max(c-2.2,0),.7,.5),(c+1.2,.7,.5),HOT*(2.5*hot.max()+.3)),((0,.7,.4),(X[8],.7,.4),HOT*.9)]
    return dict(inst=I,eye=eye+wob(t,.01),at=at,fov=path(t,[(g,(36,)),(g+.6,(50,),ss),(TICKS[23],(38,),ss)])[0],ap=.03,lamps=Ls,sc=(at[0],.6,-1),sr=11,
        boxes=[((at[0]-6,6.5,9),(3,0,1.5),(0,1.4,-.8),np.array([8.5,7.9,7.1])*(1+1.5*w),.25),((at[0]+5,7,-7),(4,0,0),(0,1.2,1.0),(4.6,3.6,2.8),.4)],
        skyT=(.014,.014,.015),skyH=(.014,.013,.012),fog=(.005,.0047,.0044),fogD=.028,**F0,post=dict(bloom=.13,streak=.06,grain=.045,vig=.5,shake=shk(t,.0035,.10,np.array([g]))))
# ───────────────────────────────────────── 03 · PAPER ─ Claude 2. The numeral is cut from forty sheets.
_t3=TICKS[24]
CYC=dict(skyT=(.95,.93,.88),skyH=(.80,.77,.71),skyB=(.55,.50,.44),fog=(.70,.665,.60),bgT=(.78,.75,.69),bgG=(.10,.09,.07),bgS=.8,bgP=(-.4,.3),fogD=.016)
def paper2(t):
    I=Inst(); u=t-_t3; n=40; S=4.1; g=M.shape('serif','2')[0][0][0]; w=M.shape('serif','2')[1]*S; i=np.arange(n)
    land=_t3-.10+i*.0155; arr=np.array([eo(lin(t,l,l+.42),6) for l in land]); side=np.where(i%2==0,1,-1)
    fan=sss(lin(t,TICKS[29],TICKS[31]))*(1-sss(lin(t,TICKS[31]+.02,TICKS[33])))                      # riffle on the ticks
    shift=-2.35*sss(lin(t,TICKS[27],TICKS[29]))
    z=(i-n/2)*.034*(1+2.8*fan); ang=side*(1-arr)*1.5+(i/n-.5)*fan*1.9
    x=side*(1-arr)*9; y=.05+(1-arr)*(.6+.5*np.sin(i*2.1)); R=ry(ang)
    base=np.stack([x+shift,y,z],-1); off=np.einsum('nij,j->ni',R,np.array([-w/2,0,0]))
    clay=np.isin(i,[39,38,30,21,12]); col=np.where(clay[:,None],CLAY*1.15,IVORY*(.97-.05*(i%3==0))[:,None])
    I.add(('serif',g,.0062,.0010),trs(base+off,S,R),col,0,.8,pat=3)
    I.add('plane',trs([0,0,0],[160,1,160]),(.80,.765,.70),0,.75,pat=3)
    # HumanEval: 56.0 → 71.2
    e=t-TICKS[29]; 
    if e>0:
        r=eo(lin(t,TICKS[30],TICKS[33]),5); vv=56.0+15.2*eo(lin(CUR['t'],TICKS[30],TICKS[33]),5); v=56.0+15.2*r; s=1.62
        text(I,'num',f'{vv:.1f}%',(1.75,.02,.55),s*min(1.,spring(e*1.4,14,9)),CLAY*1.05,ext=.24,bev=.010,rough=.42,tnum=True)
        # the honest ruler underneath: full width = 100 %
        W0=5.2; x0=-.55; I.add('boxs',trs([x0+W0/2,.035,2.35],[W0*eo(lin(e,0,.4)),.05,.10]),IVORY*.62,0,.6); I.add('boxs',trs([x0+W0*v/200*eo(lin(e,0,.4)),.075,2.35],[W0*v/100*eo(lin(e,0,.4)),.12,.12]),CLAY,0,.4)
        I.add('boxs',trs([x0+W0*.56,.16,2.35],[.03,.32,.16]),SLATE*2,0,.4)
    eye=path(t,[(_t3-.05,(-3.6,3.1,8.6)),(TICKS[27],(-1.6,2.1,9.2),lambda x:eo(x,3)),(TICKS[30],(.9,2.0,10.2),ss),(TICKS[36]+.05,(2.5,1.9,9.7),ss)])
    at=path(t,[(_t3-.05,(0,1.5,0)),(TICKS[27],(0,1.42,0),ss),(TICKS[36],(.35,1.35,0),ss)])
    return dict(inst=I,eye=eye,at=at,fov=34,ap=.03,sr=8,sc=(0,1,0),amb=.62,shadow=.95,boxes=[((-7,9,6),(1.6,0,1.6),(0,1.4,-1.4),(9.5,8.9,7.9),.2),((8,5,2),(0,0,3),(0,2.5,0),(.8,.78,.74),.4)],**{k:np.array(v)*.62 if k[:3] in('sky','fog','bgT') and k!='fogD' else v for k,v in CYC.items()},refl=0,post=dict(expo=1.14,bloom=.05,streak=0.,grain=.03,vig=.30,th=2.2,ca=.0008))
# ───────────────────────────────────────── 04 · FIVE HUNDRED SHEETS ─ Claude 2.1, 200K tokens ≈ "over 500 pages"
_t4=TICKS[36]
_r=np.random.RandomState(4); _sh=dict(a=_r.rand(500)*6.28,r=3.5+_r.rand(500)*5,h=_r.rand(500),s=_r.rand((500)),jx=_r.normal(0,.014,500),jr=_r.normal(0,.02,500))
def pages(t):
    I=Inst(); n=500; i=np.arange(n); T0=_t4-.25; T1=TICKS[53]; q=(i/n)**.62                                  # stack accelerates with the ticks
    ld=T0+q*(T1-T0); d=.62; p=np.clip((t-(ld-d))/d,0,1); e=sss(p); th=.0145
    a=_sh['a']+t*1.1+3.2*(1-e); r=(_sh['r'])*(1-e); y1=.01+i*th; y=y1+(1-e)*(1.2+_sh['h']*3.2-0.0)
    ex=ei(lin(t,TICKS[54],TICKS[61]+.05),4.5)                                                               # and then the tower lets go
    aa=_sh['a']+ex*3.+t*.6*ex; rr=ex*(4+16*_sh['s']); yy=ex*(_sh['h']-.35)*9
    pos=np.stack([r*np.cos(a)+_sh['jx']*e+rr*np.cos(aa),y+yy,r*np.sin(a)+rr*np.sin(aa)],-1)
    tum=(1-e)+ex*1.6; R=np.einsum('nij,njk->nik',ry(_sh['jr']+tum*(_sh['s']*5)),np.einsum('nij,njk->nik',rx(tum*np.sin(_sh['a']*3)*1.5),rz(tum*np.cos(_sh['a']*2)*1.3)))
    vis=(t>ld-d)
    col=np.where((i%100==99)[:,None],CLAY*1.2,IVORY*(.93+.07*_sh['s'])[:,None])
    eye=path(t,[(_t4-.02,(-1.3,.9,8.0)),(TICKS[46],(1.9,2.6,13.4),'c'),(TICKS[53],(5.4,5.6,15.4),'c'),(TICKS[61]+.05,(3.2,8.4,6.6),'c')])
    vis=vis&((np.linalg.norm(pos-eye,axis=1)>6.8)|(e>.97))        # nothing flaps against the lens
    I.add('chip',trs(pos,[1.55,.0118,2.1],R)[vis],col[vis],0,.82,pat=0)
    cnt=int(np.sum(t>ld)); cc=int(np.sum(CUR['t']>ld)); top=.01+cnt*th
    I.add('plane',trs([0,0,0],[160,1,160]),(.80,.765,.70),0,.75,pat=3)
    k=200000 if cc>=490 else 100000+200*cc; f=eo(lin(t,_t4-.05,_t4+.5),6)
    if ex<.97: text(I,'numb',f'{k:,}',(1.75,.12+.60*top,-1.2-ex*8),2.45,CLAY*1.02,align=0,ext=.10,rough=.5,tnum=True,per=lambda j,m:((0,(1-eo(lin(t,_t4+j*.03-.05,_t4+j*.03+.45),7))*-4.2,0),1))
    at=path(t,[(_t4-.02,(3.0,1.0,0)),(TICKS[46],(3.7,2.0,-.8),'c'),(TICKS[53],(3.6,3.9,-1.0),'c'),(TICKS[61],(0,4.6,-.5),'c')])
    return dict(inst=I,eye=eye,at=at,fov=40,ap=.045,focus=np.linalg.norm(eye-np.array([0,min(top,at[1]),.8])),sr=11,sc=(0,3,0),amb=.62,boxes=[((-9,13,8),(2,0,2),(0,1.8,-1.8),(10,9.3,8.3),.2),((10,6,3),(0,0,3),(0,2.5,0),(.8,.78,.74),.4)],**{k:np.array(v)*.62 if k[:3] in('sky','fog','bgT') and k!='fogD' else v for k,v in CYC.items()},refl=0,
        post=dict(expo=1.14,bloom=.05,streak=0.,grain=.03,vig=.30,th=2.2,ca=.0008,flash=float(ei(lin(t,17.05,17.44),4))*.9,flashC=(.93,.90,.84)))
