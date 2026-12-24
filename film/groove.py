"""The beat engine. Three things here follow the measured hits of the song, for every shot:
 warp   time itself surges on a hit and relaxes before the next one (hits stay exactly where they are)
 groove the camera snaps to a new angle, punches in and rolls on the hits
 cut    shots are joined by whip-pans, push-throughs and spins that land on the hit"""
from lib import *
def _anchors():
    A=[(x,.75) for x in TICKS[:-1]]+[(b(n),1. if n%4==0 else .7) for n in range(48,111)]
    for i,k in enumerate(KICKS):
        A.append((k,1.15)); nx=KICKS[i+1] if i+1<len(KICKS) else 78.6; j=1
        while k+j*B<nx-.6*B: A.append((k+j*B,.45)); j+=1
    A=sorted(A); return np.array([a[0] for a in A]),np.array([a[1] for a in A])
AT,AS=_anchors()
def warp(t,k=.5):
    i=int(np.searchsorted(AT,t,side='right')-1)
    if i<0 or i+1>=len(AT): return t
    a,c=AT[i],AT[i+1]
    if c-a>1.0: return t
    p=(t-a)/(c-a); return a+(c-a)*(p*(1-k)+float(eo(p,3.))*k)
def punch(t,dec=.11):
    i=int(np.searchsorted(AT,t,side='right')-1); return float(sum(AS[j]*np.exp(-(t-AT[j])/dec) for j in range(max(i-2,0),i+1))) if i>=0 else 0.
# camera poses: a new one every other tick / beat in the build, on every real kick after the drop
_m=[TICKS[i] for i in range(0,61,2)]+[b(n) for n in range(48,111,2)]+list(KICKS); MT=np.array(sorted(_m)); _r=np.random.RandomState(31); _s=np.where(np.arange(len(MT))%2==0,1,-1)
YAW=_s*_r.uniform(.45,1.,len(MT)); PIT=_r.uniform(-.3,1.,len(MT)); ZOM=np.where(np.arange(len(MT))%3==1,-1.,1.)*_r.uniform(.3,1.,len(MT))
def groove(S,t,g):
    """S: scene dict. g=(yaw rad, zoom, punch) amounts for this shot"""
    gy,gz,gp=g; i=int(np.searchsorted(MT,t,side='right')-1); j=max(i,0); u=t-MT[j]; e=float(eo(u/.30,5)); q=lambda A:A[max(j-1,0)]*(1-e)+A[j]*e
    dr=u*.10*_s[j]; yaw=gy*(q(YAW)+dr*3); z=1+gz*q(ZOM)-gz*.35*min(u,1.); at=np.array(S['at'],float); d=np.array(S['eye'],float)-at; D=np.linalg.norm(d)
    d=ry(yaw)@d*z; d[1]+=gy*.30*D*q(PIT); S['eye']=at+d; 
    if 'focus' in S: S['focus']=S['focus']*np.linalg.norm(d)/D
    p=min(punch(t),1.3)*gp; S['fov']=S.get('fov',35)*(1-.075*p); S['roll']=S.get('roll',0)+.026*p*_s[j]
    P=S['post']=dict(S.get('post',{})); lo=aud(t,0)*gp; P['bloom']=P.get('bloom',.1)*(1+.45*lo); P['ca']=P.get('ca',.0012)+.0030*p; sh=P.get('shake',(0,0)); P['shake']=(sh[0]+.0035*p*np.sin(t*151),sh[1]+.0035*p*np.cos(t*127)); return S
OUT,IN=.13,.24
def cut(S,t,start,stop,kin,kout):
    """kin / kout: how this shot arrives and leaves. pan± = whip, in/out = push through, spin± = roll"""
    for kind,x in ((kout,-float(ei(lin(t,stop-OUT,stop),3.2))),(kin,1-float(eo(lin(t,start-.045,start+IN-.045),5.5)))):
        if not kind or abs(x)<1e-4: continue
        sg=-1 if kind[-1]=='-' else 1; k=kind.rstrip('+-')
        if k=='pan': e=np.array(S['eye'],float); S['at']=e+ry(-sg*x*.95)@(np.array(S['at'],float)-e)
        elif k=='push': S['fov']=2*np.degrees(np.arctan(np.tan(np.radians(S['fov'])/2)*(1+1.5*x if x>0 else 1/(1-4.5*x)))); S['roll']=S.get('roll',0)+.10*x
        elif k=='spin': S['roll']=S.get('roll',0)+sg*x*1.25; S['fov']=min(S['fov']*(1+.45*abs(x)),110)
        elif k=='tilt': e=np.array(S['eye'],float); a=np.array(S['at'],float); a[1]+=sg*x*np.linalg.norm(a-e)*1.15; S['at']=a
    return S
def busy(t,start,stop,kin,kout): return (kin and t<start+.15) or (kout and t>stop-.10)
