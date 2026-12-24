"""Titles. One plain sentence per shot, always top centre, big enough to read on a phone. *Starred* words carry the point."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from lib import B,b,TICKS,eo,ss,lin
HERE=os.path.dirname(os.path.abspath(__file__))
D,L=((24,22,20),(168,66,32)),((246,241,230),(255,152,98))      # (ink, accent) for light and dark pictures
# start, end, ink, scrim, headline, detail
T_=[
 (2.94,4.36,L,0,'*March 14, 2023*','The first Claude'),
 (4.50,5.80,L,.25,'It reads *9,000* tokens at once','Claude, launch version'),
 (5.94,8.51,L,.25,'Two months later: *100,000*','A whole novel in one go  ·  May 2023'),
 (8.62,11.94,D,.25,'*Claude 2* gets better at code','HumanEval coding test  ·  July 2023'),
 (12.02,14.76,D,.75,'*Claude 2.1* reads 500+ pages','200,000 tokens at once  ·  November 2023'),
 (14.90,17.42,L,.25,'*Claude 3* can see','Three sizes, the first with vision  ·  March 2024'),
 (17.56,20.32,L,.80,'It finds the *needle* in the haystack','Claude 3 Opus, long-document recall test'),
 (20.44,23.23,L,.72,'*Claude 3.5* uses a computer','Clicks, types and scrolls, in beta  ·  October 2024'),
 (23.36,26.14,L,.45,'*Claude 3.7* thinks before it answers','First hybrid reasoning model  ·  February 2025'),
 (26.26,28.34,D,.25,'*Claude 4* works 7 hours straight','Opus 4 on a coding job, reported by Rakuten  ·  May 2025'),
 (28.48,30.50,L,.25,'*Claude 4.5* goes past 30 hours','Sonnet 4.5, observed by Anthropic  ·  September 2025'),
 (30.70,33.41,L,.35,'*Opus 4.6* holds 1 million tokens','In beta  ·  February 2026'),
 (33.52,37.05,D,.25,'Real software bugs it can *solve*','SWE-bench Verified, % solved  ·  2024 to 2026'),
 (37.16,40.34,L,.75,'*10 releases* in 7 months','April to November 2026'),
 (41.40,42.34,L,.20,'The *newest* Claude','December 21, 2026'),
 (42.42,44.17,L,.20,'Beats Opus 5.5 on *all 11 tests*','Same price  ·  Anthropic launch results'),
 (44.30,47.08,L,.70,'It built a *working computer*','A virtual PC in a browser tab, in 10 minutes  ·  3 of 5 tries'),
 (47.72,48.91,L,.60,'Now, the *rival*','Anthropic vs OpenAI'),
 (49.02,51.09,L,.15,'Coding: *13.5 points ahead*','FrontierCode 2.0, % score'),
 (51.20,52.91,D,.15,'Legal work: *223 points ahead*','Harvey LAB 2.0, Elo rating'),
 (53.02,54.73,L,.15,'Overall intelligence: *ahead*','Artificial Analysis Intelligence Index v5.1'),
 (54.90,60.55,L,.30,'Opus 5.6 wins *8 out of 8*','Every test Anthropic published for both models'),
 (60.72,63.46,D,.20,'*Half the price* of Astra','Per million input tokens  ·  output is half price too'),
 (64.62,65.64,L,.85,'And in just *3 months*...','Opus 5.5 to Opus 5.6'),
 (65.76,67.73,L,.45,'Science: *58.7 to 79.3*','Opus 5.5 to Opus 5.6  ·  Terminal-Bench-Science'),
 (67.86,69.27,D,.25,'Robotics: *more than doubled*','39.4 to 82.2  ·  RoboDojo Sim, run by Anthropic'),
 (69.40,71.46,L,.25,'Visual reasoning: *65.3 to 91.4*','Opus 5.5 to Opus 5.6  ·  BenchCAD, with tools'),
 (73.34,75.60,L,.60,'Every Claude *led here*',''),
]
_f={}
def F(n,s):
    if (n,s) not in _f: _f[n,s]=ImageFont.truetype(os.path.join(HERE,'fonts',n+'.ttf'),s)
    return _f[n,s]
def overlay(t,w,h):
    act=[x for x in T_ if x[0]<=t<=x[1]]
    if not act: return None
    t0,t1,(ink,acc),scr,hd,sb=act[-1]; k=h/1080; S=2 if k<.9 else 1; k*=S; W,H=w*S,h*S; light=sum(ink)<200
    # headline: words rise out of a mask, one after another
    words=[]; on=False
    for tok in hd.split(' '):
        a=on or tok.startswith('*'); on=(on or tok.startswith('*')) and not tok.rstrip('.,:').endswith('*'); words.append((tok.replace('*',''),a))
    sz=136
    while True:
        f=F('head',int(round(sz*k))); sp=f.getlength(' ')*1.02; wd=[f.getlength(x) for x,_ in words]; tot=sum(wd)+sp*(len(wd)-1)
        if tot<=1740*k or sz<84: break
        sz-=3
    out=1-ss(lin(t,t1-.09,t1)); al=np.zeros((H,W),'f4'); rgb=np.empty((H,W,3),'f4'); rgb[:]=ink; x=(W-tot)/2; base=int(196*k); asc,top=int(sz*1.0*k),int(196*k)-int(sz*1.02*k); hh=int(sz*1.36*k)
    for i,((s,a),ww) in enumerate(zip(words,wd)):
        q=float(eo(lin(t,t0+i*.030,t0+.24+i*.030),6)); 
        if q>0:
            pad=int(8*k); m=Image.new('L',(int(ww)+2*pad,hh)); ImageDraw.Draw(m).text((pad,int(sz*1.02*k)+int((1-q)*sz*1.15*k)),s,font=f,fill=255,anchor='ls'); m=np.asarray(m,'f4')/255; x0=int(x)-pad; X0,X1=max(x0,0),min(x0+m.shape[1],W); al[top:top+hh,X0:X1]=np.maximum(al[top:top+hh,X0:X1],m[:,X0-x0:X1-x0]); rgb[top:top+hh,max(X0+pad//2,0):X1-pad//2]=acc if a else ink
        x+=ww+sp
    if sb:
        s2=56
        while F('body',int(round(s2*k))).getlength(sb)>1700*k: s2-=2
        g=F('body',int(round(s2*k))); q=float(ss(lin(t,t0+.12,t0+.34))); m=Image.new('L',(W,int(90*k))); ImageDraw.Draw(m).text((W/2,60*k+(1-q)*14*k),sb,font=g,fill=255,anchor='ms'); y=base+int(26*k); m=np.asarray(m,'f4')/255*q*.94; al[y:y+m.shape[0]]=np.maximum(al[y:y+m.shape[0]],m); rgb[y+int(6*k):y+m.shape[0]]=ink
    if S>1:
        al=np.asarray(Image.fromarray((al*255).astype('u1')).resize((w,h),Image.LANCZOS),'f4')/255; rgb=np.asarray(Image.fromarray(rgb.astype('u1')).resize((w,h),Image.BOX),'f4')
    # a soft exposure falloff behind the words so they never compete with the picture
    v=np.linspace(0,1,h)[:,None]; sc=scr*float(ss(lin(t,t0-.0,t0+.22)))*(1-np.clip((v-.20)/.24,0,1)**1.0*1.); sc=np.broadcast_to(sc*sc*(3-2*sc)/max(scr*(3-2*scr),1e-6) if scr else sc,(h,w)); sc=np.clip(sc,0,1); sc_c=np.array((236,231,221) if light else (10,9,8),'f4')
    al=al*out; sc=sc*out; A=al+sc*(1-al); o=np.empty((h,w,4),'u1'); o[...,:3]=np.clip((rgb*al[...,None]+sc_c*(sc*(1-al))[...,None])/np.maximum(A,1e-4)[...,None],0,255); o[...,3]=(A*255+.5).astype('u1'); return o
