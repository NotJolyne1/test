"""Small type. One system: a cursor writes the line, and unwrites it."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont
from lib import B,b,TICKS,eo,ei,lin,cl
HERE=os.path.dirname(os.path.abspath(__file__)); D,L=(24,22,20),(240,234,220); CL=(217,119,87)
# start, end, ink, position, headline, detail
LAB=[
 (3.45,4.30,L,'bl','','MARCH 14, 2023'),
 (4.75,8.42,L,'bl','Context window, in tokens','CLAUDE  /  MAY 11, 2023'),
 (8.75,11.86,D,'bl','HumanEval, a Python coding test','CLAUDE 1.3 → CLAUDE 2  /  % SOLVED  /  JULY 11, 2023'),
 (12.25,16.75,D,'bl','Over 500 pages at once','CLAUDE 2.1  /  NOVEMBER 21, 2023'),
 (17.95,20.42,L,'tl','Three sizes, and the first with vision','CLAUDE 3  /  MARCH 4, 2024'),
 (20.80,23.15,L,'bl','Needle in a Haystack recall','CLAUDE 3 OPUS  /  REPORTED BY ANTHROPIC'),
 (24.45,26.42,L,'bl','SWE-bench Verified','CLAUDE 3.5 SONNET  /  JUNE → OCTOBER 2024  /  % OF ISSUES RESOLVED'),
 (26.62,27.52,L,'bl','Computer use, in public beta','OCTOBER 22, 2024'),
 (28.0,31.1,L,'bl','The first hybrid reasoning model','CLAUDE 3.7 SONNET  /  FEBRUARY 24, 2025'),
 (31.75,34.55,D,'bl','7 hours, on its own','CLAUDE OPUS 4  /  REPORTED BY RAKUTEN'),
 (35.0,36.98,L,'bl','30+ hours of focus, observed','CLAUDE SONNET 4.5  /  SEPTEMBER 29, 2025'),
 (37.45,40.46,L,'tr','One tile, one token','CONTEXT WINDOW, TO SCALE  /  2023 → 2026'),
 (41.35,44.1,L,'bl','A context window of one million tokens','CLAUDE OPUS 4.6, IN BETA  /  FEBRUARY 5, 2026'),
 (44.45,49.92,D,'tl','SWE-bench Verified','% OF ISSUES RESOLVED  /  REPORTED BY ANTHROPIC'),
 (54.95,55.76,L,'bl','Ten releases in seven months','APRIL → NOVEMBER 2026'),
 (56.0,58.14,D,'tl','Haiku input price, per million tokens','HAIKU 4.5 → HAIKU 5.5  /  PROMPTS UP TO 100K TOKENS'),
 (58.6,60.75,D,'tl','Major releases, spaced by true date','MARCH 14, 2023 → DECEMBER 21, 2026'),
 (66.42,66.90,L,'tl','','DECEMBER 21, 2026'),
 (67.0,67.72,L,'bl','Agentic coding','FRONTIERCODE 2.0 MAIN  /  OPUS 5.5 47.3 → OPUS 5.6 57.6'),
 (67.80,68.54,D,'bl','Business workflows','AUTOMATIONBENCH 1.5  /  OPUS 5.5 27.0 → OPUS 5.6 63.0'),
 (68.62,69.26,D,'bl','Robotics','ROBODOJO SIM  /  OPUS 5.5 39.4 → OPUS 5.6 82.2'),
 (69.34,70.36,L,'bl','Visual reasoning','BENCHCAD 2.1, WITH TOOLS  /  OPUS 5.5 65.3 → OPUS 5.6 91.4'),
 (70.44,71.44,L,'bl','Scientific research','TERMINAL-BENCH-SCIENCE 0.1  /  OPUS 5.5 58.7 → OPUS 5.6 79.3'),
]
_f={}
def F(n,s):
    if (n,s) not in _f: _f[n,s]=ImageFont.truetype(os.path.join(HERE,'fonts',n+'.ttf'),s)
    return _f[n,s]
def overlay(t,w,h):
    act=[x for x in LAB if x[0]<=t<=x[1]]
    if not act: return None
    t0,t1,ink,pos,hd,sb=act[-1]; k=h/1080; S=2 if k<.9 else 1; k*=S; W,H=w*S,h*S; al=Image.new('L',(W,H)); cr=Image.new('L',(W,H)); da,dc=ImageDraw.Draw(al),ImageDraw.Draw(cr)
    f1,f2=F('sans',int(round(46*k))),F('mono',int(round(25*k))); w1,w2=(da.textlength(hd,font=f1) if hd else 0),da.textlength(sb,font=f2); mx=int(100*k); full=max(w1,w2)
    x=mx if pos[1]=='l' else W-mx-full; y=H-int(172*k) if pos[0]=='b' else int(92*k)
    if not hd: y=y+int(40*k) if pos[0]=='b' else y-int(10*k)
    dur=min(.42,(t1-t0)*.40); p=float(eo(lin(t,t0,t0+dur),4)); q=float(eo(lin(t,t0+dur*.18,t0+dur*1.25),4)); out=float(ei(lin(t,t1-min(.20,(t1-t0)*.13),t1),3)); 
    def line(txt,font,yy,ww,pr,a):
        if not txt: return
        m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((x,yy),txt,font=font,fill=a); c0,c1=int(x-4*k+(ww+8*k)*out),int(x-4*k+(ww+8*k)*pr)
        y0,y1=max(yy-int(8*k),0),min(yy+int(60*k),H)
        if c1>c0: al.paste(m.crop((c0,y0,c1,y1)),(c0,y0))
        return c1 if out==0 else c0
    e1=line(hd,f1,y,w1,p,255); e2=line(sb,f2,y+int((64 if hd else 0)*k),w2,q,225)
    # the cursor that writes it
    c=e1 if hd else e2; yy=y+int((8 if hd else 0)*k); hh=int((44 if hd else 28)*k)
    vis=p<.995 or out>0 or ((t-t0)/(B*2))%1<.5
    if c is not None and vis: dc.rectangle([c+7*k,yy,c+(7+5)*k,yy+hh],fill=255)
    if S>1: al,cr=al.resize((w,h),Image.LANCZOS),cr.resize((w,h),Image.LANCZOS)
    A=np.asarray(al,float)/255; C=np.asarray(cr,float)/255; o=np.empty((h,w,4),'u1'); o[...,:3]=ink; o[C>0.02,:3]=CL; o[...,3]=(np.maximum(A,C)*255).astype('u1'); return o
