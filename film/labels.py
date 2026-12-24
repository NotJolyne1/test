"""Titles. Each one is stamped across the middle of the screen, word by word on the music, then snaps to the top and leaves the
stage to the animation. One plain sentence per shot, big enough to read on a phone. *Starred* words carry the point, | breaks the line."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from lib import B,b,TICKS,eo,ei,ss,sss,lin
from groove import punch
HERE=os.path.dirname(os.path.abspath(__file__)); T=TICKS
D,L=((24,22,20),(168,66,32)),((248,243,233),(255,146,90))      # (ink, accent) for light and dark pictures
# start, end, ink, top scrim, dock time (None: stays in the middle · 0: opens at the top), headline, detail[, word times]
N_=f'{3466260:,}'
T_=[
 (.36,2.90,L,.0,None,"I can't *hear*|this song.",'',[T[1],T[2],T[3],T[4],T[5]]),
 (2.94,5.80,L,.68,T[12],f"To me, it's|*{N_}* numbers",'So I measured every beat.',[T[8],T[8]+.10,T[9],T[10],T[11]]),
 (6.02,8.80,L,0,0,'*March 14, 2023*','The first Claude'),
 (8.87,11.92,L,.30,T[27],'9,000 tokens,|then *100,000*','What it could read in one go  ·  March to May 2023'),
 (11.98,14.33,D,.30,T[38],'*Claude 2*|codes better','HumanEval test: 56.0% to 71.2%  ·  July 2023'),
 (14.39,17.40,D,.75,T[49],'*Claude 2.1*|reads 500+ pages','200,000 tokens at once  ·  November 2023'),
 (17.47,20.30,L,.30,b(50),'*Claude 3*|can see','Three sizes, the first with vision  ·  March 2024'),
 (20.37,23.21,L,.80,b(58),'It finds|the *needle*','Claude 3 Opus, long-document recall test'),
 (23.28,26.12,L,.72,b(66),'*Claude 3.5*|uses a computer','Clicks, types and scrolls, in beta  ·  October 2024'),
 (26.19,29.03,L,.50,b(74),'*Claude 3.7*|thinks first','First hybrid reasoning model  ·  February 2025'),
 (29.10,30.50,D,.30,b(81.5),'*Claude 4* works|7 hours straight','Opus 4 on a coding job, reported by Rakuten  ·  May 2025'),
 (30.56,31.95,L,.30,0,'*Claude 4.5* goes past 30 hours','Sonnet 4.5, observed by Anthropic  ·  September 2025'),
 (32.01,34.12,L,.40,b(89.5),'*Opus 4.6* holds|1 million tokens','In beta  ·  February 2026'),
 (34.19,37.03,D,.30,b(96),'Real software bugs|it can *solve*','SWE-bench Verified, % solved  ·  2024 to 2026'),
 (37.10,40.34,L,.78,b(104),'*10 releases*|in 7 months','April to November 2026'),
 (41.40,42.34,L,.20,0,'The *newest* Claude','December 21, 2026'),
 (42.42,44.17,L,.20,0,'Beats Opus 5.5 on *all 11 tests*','Same price  ·  Anthropic launch results'),
 (44.22,47.08,L,.70,44.98,'It built a|*working computer*','A virtual PC in a browser tab, in 10 minutes  ·  3 of 5 tries'),
 (47.72,48.91,L,.60,0,'Now, the *rival*','Anthropic vs OpenAI'),
 (49.02,51.09,L,.15,0,'Coding: *13.5 points ahead*','FrontierCode 2.0, % score'),
 (51.20,52.91,D,.15,0,'Legal work: *223 points ahead*','Harvey LAB 2.0, Elo rating'),
 (53.08,57.63,L,.30,0,'Opus 5.6 wins *8 out of 8*','Every test Anthropic published for both models'),
 (57.68,60.54,D,.20,58.40,'*Half the price*|of Astra','Per million input tokens  ·  output is half price too'),
 (60.58,63.46,L,.60,61.31,'*Claude Mythos*|scans Firefox','271 security bugs found, all fixed  ·  April 2026'),
 (63.49,64.53,L,.0,None,'In their|*own words*','',[63.49,63.49,63.66,63.85]),
 (71.52,73.25,L,.60,0,"I still can't *hear* it",''),
 (73.32,75.95,L,.60,0,'But you can *see* it',''),
]
# who said it: start, end, ink, name, role
Q_=[(64.66,67.45,L,'Bobby Holley, Firefox CTO','On Claude Mythos Preview  ·  April 2026'),(67.57,71.45,L,'Christian Holler, Principal Engineer, Mozilla','On Claude Opus 5.6  ·  December 2026')]
_f={}; _g={}
def F(n,s):
    if (n,s) not in _f: _f[n,s]=ImageFont.truetype(os.path.join(HERE,'fonts',n+'.ttf'),s)
    return _f[n,s]
def glyph(fn,s,px):
    """word mask at the first ladder size at or above px → (image, size, pad)"""
    z=24
    while z<px: z=int(z*1.18)+1
    if (fn,s,z) not in _g:
        f=F(fn,z); p=int(z*.3); m=Image.new('L',(int(f.getlength(s))+2*p,int(z*1.5))); ImageDraw.Draw(m).text((p,int(z*1.08)),s,font=f,fill=255,anchor='ls'); _g[fn,s,z]=(m,z,p)
        if len(_g)>400: _g.pop(next(iter(_g)))
    return _g[fn,s,z]
def stamp(al,rgb,fn,s,x,y,px,col,a):
    """draw a word with its baseline-left corner at float (x,y)"""
    if a<=.003 or px<4: return
    H,W=al.shape; m,z,p=glyph(fn,s,px); k=px/z; x0,y0=x-p*k,y-z*1.08*k; X0,Y0=max(int(np.floor(x0)),0),max(int(np.floor(y0)),0); X1,Y1=min(int(np.ceil(x0+m.width*k)),W),min(int(np.ceil(y0+m.height*k)),H)
    if X1<=X0 or Y1<=Y0: return
    t=np.asarray(m.transform((X1-X0,Y1-Y0),Image.AFFINE,(1/k,0,(X0-x0)/k,0,1/k,(Y0-y0)/k),Image.BICUBIC),'f4')/255*a
    A=al[Y0:Y1,X0:X1]; C=rgb[Y0:Y1,X0:X1]; w=(t/np.maximum(t+A*(1-t),1e-4))[...,None]; C[:]=C*(1-w)+np.array(col,'f4')*w; A[:]=t+A*(1-t)
_ly={}
def layout(hd):
    """word list with its place in the middle of the screen and at the top, in 1080p pixels"""
    if hd in _ly: return _ly[hd]
    W=[]; on=False
    for li,ln in enumerate(hd.split('|')):
        for tok in ln.split(' '):
            a=on or tok.startswith('*'); on=(on or tok.startswith('*')) and not tok.rstrip('.,:').endswith('*'); W.append([tok.replace('*',''),a,li])
    f=F('head',200); wd=[f.getlength(w[0])/200 for w in W]; sp=f.getlength(' ')/200*1.28; n=W[-1][2]+1; tl=[sum(d for d,w in zip(wd,W) if w[2]==i)+sp*(sum(w[2]==i for w in W)-1) for i in range(n)]
    big=min(1660/max(tl),265); tot=sum(wd)+sp*(len(wd)-1); top=min(1740/tot,136); mid=[]; dock=[]; x=960-tot*top/2
    for d in wd: dock.append((x,196,top)); x+=(d+sp)*top
    y0=540+big*.36-(n-1)*big*1.04/2
    for i in range(n):
        x=960-tl[i]*big/2
        for d,w in zip(wd,W):
            if w[2]==i: mid.append((x,y0+i*big*1.04,big)); x+=(d+sp)*big
    _ly[hd]=(W,wd,mid,dock,big,y0+(n-1)*big*1.04); return _ly[hd]
def words(t,e,k,al,rgb,out):
    t0,t1,(ink,acc),_,dk,hd,sb=e[:7]; W,wd,mid,dock,big,_y=layout(hd); m=1. if dk==0 else 0. if dk is None else float(eo(lin(t,dk-.03,dk+.17),4.5)); pu=1+(.030*(1-m)+.010*m)*min(punch(t,.09),1.2); st=.030 if dk==0 else .075; tw=e[7] if len(e)>7 else [t0+i*st for i in range(len(W))]
    cx,cy=960,(540*(1-m)+150*m)
    for (s,a,_l),d,p,q,T0 in zip(W,wd,mid,dock,tw):
        u=t-T0+.034          # a stamp has to be readable on the hit, not after it
        if u<-.001: continue
        x,y,z=(p[i]*(1-m)+q[i]*m for i in range(3)); e_=float(np.exp(-u/.038)); sc=1+(1.15 if dk!=0 else .55)*e_-.05*np.exp(-u/.10)*np.sin(min(u*38,9.4))*(u>.03); fa=min(1.,.25+u/.045)
        xc,yc=x+d*z/2,y-z*.36; xc=cx+(xc-cx)*pu; yc=cy+(yc-cy)*pu; zz=z*sc*pu*(1+.10*(1-out)); stamp(al,rgb,'head',s,(xc-d*zz/2)*k,(yc+zz*.36)*k,zz*k,acc if a else ink,fa*out)
def overlay(t,w,h):
    act=[x for x in T_ if x[0]<=t+.034 and t<=x[1]]; q=[x for x in Q_ if x[0]<=t<=x[1]]
    if not act and not q: return None
    k=h/1080; al=np.zeros((h,w),'f4'); rgb=np.zeros((h,w,3),'f4'); v=np.linspace(0,1,h)[:,None]
    if act:
        e=act[-1]; t0,t1,(ink,acc),scr,dk,hd,sb=e[:7]; light=sum(ink)<200; rgb[:]=ink; out=1-float(ss(lin(t,t1-.08,t1))); tw=e[7] if len(e)>7 else [t0]; mv=(dk and abs(t-dk-.05)<.12) or any(-.02<t-x<.12 for x in ([t0+i*.075 for i in range(len(layout(hd)[0]))] if len(e)<=7 else tw))
        n=6 if mv else 1; A=np.zeros((h,w),'f4'); C=np.zeros((h,w,3),'f4')          # the words get real motion blur too
        for i in range(n):
            a=np.zeros((h,w),'f4'); c=np.empty((h,w,3),'f4'); c[:]=ink; words(t+(i/n-.375)*.013*(n>1),e,k,a,c,out); A+=a/n; C+=c*(a/n)[...,None]
        al=A; rgb=np.where(A[...,None]>1e-4,C/np.maximum(A,1e-4)[...,None],rgb)
        m=1. if dk==0 else 0. if dk is None else float(ss(lin(t,dk-.03,dk+.20)))
        if sb:
            s2=60
            while F('body',s2).getlength(sb)>1720: s2-=2
            r=float(ss(lin(t,(dk or t0)+.10,(dk or t0)+.30))); stamp(al,rgb,'body',sb,(960-F('body',s2).getlength(sb)/2)*k,(196+92+(1-r)*16)*k,s2*k,ink,r*out*.96)
        full=(.58 if hd!=T_[0][5] else .30)*(1-m)*float(ss(lin(t,t0-.06,t0+.06)))          # read first …
        sc=np.maximum(scr*float(ss(lin(t,t0,t0+.2)))*m*(1-np.clip((v-.21)/.24,0,1))**1.4,full)*out     # … then watch
        sc=np.broadcast_to(np.clip(sc,0,1),(h,w)); sc_c=np.array((240,235,226) if light else (10,9,8),'f4')
    else:
        t0,t1,(ink,_),nm,ro=q[-1]; light=sum(ink)<200; rgb[:]=ink; r=float(ss(lin(t,t0+.05,t0+.28)))*(1-float(ss(lin(t,t1-.08,t1)))); s1,s2=66,50
        stamp(al,rgb,'head',nm,(960-F('head',s1).getlength(nm)/2)*k,(946+(1-r)*20)*k,s1*k,ink,r); stamp(al,rgb,'body',ro,(960-F('body',s2).getlength(ro)/2)*k,(1014+(1-r)*20)*k,s2*k,ink,r*.94)
        sc=np.broadcast_to(.78*r*np.clip((v-.74)/.13,0,1)**1.2,(h,w)); sc_c=np.array((232,225,212) if light else (10,9,8),'f4')
    A=al+sc*(1-al); o=np.empty((h,w,4),'u1'); o[...,:3]=np.clip((rgb*al[...,None]+sc_c*(sc*(1-al))[...,None])/np.maximum(A,1e-4)[...,None],0,255); o[...,3]=(np.clip(A,0,1)*255+.5).astype('u1'); return o
