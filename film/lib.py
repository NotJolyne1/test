import numpy as np, os
from engine import *
B=60/165; b=lambda n:n*B
HERE=os.path.dirname(os.path.abspath(__file__))
# measured transients (see kicks.py). The intro is an accelerando, so it gets real tick times rather than a grid.
TICKS=np.array([.05,.41,.76,1.12,1.48,1.85,2.21,2.58,2.94,3.30,3.66,4.03,4.39,4.76,5.12,5.48,5.84,6.21,6.56,6.91,7.25,7.59,7.91,8.24,8.55,8.87,9.17,9.48,9.77,10.06,10.35,10.63,10.91,11.18,11.45,11.72,11.98,12.23,12.50,12.73,12.97,13.22,13.45,13.68,13.93,14.17,14.39,14.60,14.82,15.04,15.25,15.47,15.68,15.89,16.09,16.29,16.49,16.69,16.88,17.08,17.28,17.47])
KICKS=np.array([40.73,41.30,42.40,43.12,44.21,44.76,45.30,46.03,47.12,48.21,48.94,50.03,50.58,51.12,51.85,52.94,54.03,54.76,55.85,56.40,56.94,57.67,58.76,60.58,61.67,62.21,62.76,63.49,64.58,64.85,65.12,65.67,66.39,66.95,67.49,67.76,68.03,68.58,69.30,70.40,70.67,70.94,71.49,72.21,72.76,73.31,73.58,73.85,74.40,75.12,76.18])
IVORY=np.array([.87,.845,.78]); CLAY=np.array([.694,.184,.095]); KRAFT=np.array([.66,.37,.21]); SLATE=np.array([.0070,.0068,.0060]); OLIVE=np.array([.188,.262,.109]); SKY=np.array([.144,.328,.604]); FIG=np.array([.552,.133,.238]); BRASS=np.array([.80,.52,.24]); STEEL=np.array([.56,.57,.58]); HOT=np.array([1.0,.42,.17])
_env=np.load(os.path.join(HERE,'audio_env.npy'))
def aud(t,ch=0): 
    x=np.clip(t*240,0,_env.shape[1]-1.001); i=int(x); f=x-i; return float(_env[ch,i]*(1-f)+_env[ch,i+1]*f)
cl=lambda x,a=0.,b_=1.:np.clip(x,a,b_)
def lin(t,a,b_): return cl((t-a)/(b_-a+1e-12))
def ss(x): x=cl(x); return x*x*(3-2*x)
def sss(x): x=cl(x); return x**3*(x*(x*6-15)+10)
def eo(x,k=9.): x=cl(x); return (1-np.exp(-k*x))/(1-np.exp(-k))
def ei(x,k=6.): x=cl(x); return (np.exp(k*x)-1)/(np.exp(k)-1)
def eio(x,k=3.): x=cl(x); return np.where(x<.5,.5*(2*x)**k,1-.5*(2-2*x)**k)
def spring(x,w=16.,d=7.): x=np.maximum(x,0); return 1-np.exp(-d*x)*(np.cos(w*x)+d/w*np.sin(w*x))
def mix(a,b_,k): return np.asarray(a,float)*(1-k)+np.asarray(b_,float)*k
def hit(t,times=KICKS,dec=.12): 
    d=t-times[times<=t]; return float(np.exp(-d[-1]/dec)) if len(d) else 0.
def path(t,keys):
    """keys: [(time, vec, ease)] piecewise with per-segment easing (Catmull tangents for 'c')"""
    T=[k[0] for k in keys]
    if t<=T[0]: return np.array(keys[0][1],float)
    if t>=T[-1]: return np.array(keys[-1][1],float)
    i=int(np.searchsorted(T,t)-1); a,b_=keys[i],keys[i+1]; x=(t-a[0])/(b_[0]-a[0]); e=b_[2] if len(b_)>2 else ss
    if e=='c':
        p=lambda j:np.array(keys[min(max(j,0),len(keys)-1)][1],float); q=lambda j:keys[min(max(j,0),len(keys)-1)][0]
        m0=(p(i+1)-p(i-1))/max(q(i+1)-q(i-1),1e-6)*(b_[0]-a[0]); m1=(p(i+2)-p(i))/max(q(i+2)-q(i),1e-6)*(b_[0]-a[0]); x2,x3=x*x,x*x*x
        return (2*x3-3*x2+1)*p(i)+(x3-2*x2+x)*m0+(-2*x3+3*x2)*p(i+1)+(x3-x2)*m1
    return mix(a[1],b_[1],e(x))
def wob(t,s=1.,f=.6): return s*np.array([np.sin(t*f*6.28+1.3)*.5+np.sin(t*f*2.7*2+.4)*.3,np.sin(t*f*5.1+2.1)*.5+np.sin(t*f*8.3)*.25,np.sin(t*f*4.4+.7)*.4])
def shk(t,amt=.004,dec=.10,times=KICKS):
    h=hit(t,times,dec); return (amt*h*np.sin(t*171.),amt*h*np.cos(t*143.))
def rnd(n,s): return np.random.RandomState(s).rand(n)
def bitmap(txt,font,w,h,pad=.1,fit=None):
    """rasterise text to a w×h coverage grid (for mechanical displays)"""
    from PIL import Image,ImageDraw,ImageFont
    k=8; im=Image.new('L',(w*k,h*k)); d=ImageDraw.Draw(im); s=10
    while True:
        f=ImageFont.truetype(M.FONT(font),s); bb=d.textbbox((0,0),txt,font=f)
        if bb[2]-bb[0]>w*k*(1-2*pad) or bb[3]-bb[1]>h*k*(1-2*pad): break
        s+=4
    d.text((w*k/2-(bb[0]+bb[2])/2,h*k/2-(bb[1]+bb[3])/2),txt,font=f,fill=255)
    return np.asarray(im.resize((w,h),Image.BOX),float)/255
