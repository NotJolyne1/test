"""Mesh lab: turns font outlines into bevelled 3D glyphs (via Blender's curve kernel) + primitives. Cached to disk."""
import numpy as np, os, hashlib
from functools import lru_cache
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.path.join(HERE,'cache'); os.makedirs(CACHE,exist_ok=True)
FONT=lambda n:os.path.join(HERE,'fonts',n+'.ttf')

@lru_cache(None)
def tt(n):
    from fontTools.ttLib import TTFont
    return TTFont(FONT(n))
@lru_cache(None)
def hb(n):
    import uharfbuzz as h
    f=h.Font(h.Face(h.Blob.from_file_path(FONT(n)))); return f

@lru_cache(4096)
def shape(font,text,track=0.0,tnum=False):
    """-> list of (glyphname, x) in em, total width, capheight"""
    import uharfbuzz as h
    f=hb(font); u=f.face.upem; b=h.Buffer(); b.add_str(text); b.guess_segment_properties(); h.shape(f,b,{'kern':True,'liga':False,'tnum':tnum})
    x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        out.append((tt(font).getGlyphName(i.codepoint),(x+p.x_offset)/u)); x+=p.x_advance+track*u
    return out,(x-track*u)/u

def cap(font): 
    o=tt(font)['OS/2']; return o.sCapHeight/tt(font)['head'].unitsPerEm

def _rings(font,g,res):
    """outline -> cleaned (overlap-free) polylines in em units"""
    import pathops
    gs=tt(font).getGlyphSet(); u=tt(font)['head'].unitsPerEm; path=pathops.Path(); gs[g].draw(path.getPen(glyphSet=gs)); path.simplify(fix_winding=True,keep_starting_points=False)
    out=[]; cur=[]; raw=[]
    for vb,pts in path:
        nm=vb.name; pts=[np.array(p,float) for p in pts]
        if nm=='MOVE': cur=[pts[0]]
        elif nm=='LINE': cur.append(pts[0])
        elif nm in('QUAD','CONIC'):
            p0=cur[-1]; o,e=pts[0],pts[1]; L=np.linalg.norm(e-p0); n=max(2,min(res*2,int(np.ceil(res*(.35+L/(u*.16)))))); cur+=[(1-t)**2*p0+2*t*(1-t)*o+t*t*e for t in np.linspace(0,1,n+1)[1:]]
        elif nm=='CUBIC':
            p0=cur[-1]; cur+=[(1-t)**3*p0+3*t*(1-t)**2*pts[0]+3*t*t*(1-t)*pts[1]+t**3*pts[2] for t in np.linspace(0,1,res*2+1)[1:]]
        elif nm=='CLOSE': raw.append(cur); cur=[]
    for cur in raw:
        c=[cur[0]]
        for p in cur[1:]:
            if np.abs(p-c[-1]).sum()>u*.0025: c.append(p)
        while len(c)>1 and np.abs(c[0]-c[-1]).sum()<=u*.0025: c.pop()
        if len(c)>2: out.append(np.array(c)/u)
    return out
def area(c): x,y=c[:,0],c[:,1]; return .5*np.sum(x*np.roll(y,-1)-np.roll(x,-1)*y)
def _glyph_build(font,g,ext,bev,res):
    R=_rings(font,g,res)
    if not R: return np.zeros((0,3),'f4'),np.zeros((0,3),'f4')
    return extrude(R,ext,bev)
def _merge(c,d):
    c=[p for p in c]; k=0
    while k<len(c) and len(c)>4:
        a,b=c[k],c[(k+1)%len(c)]; p,q=c[k-1],c[(k+2)%len(c)]
        u=(a-p)/(np.linalg.norm(a-p)+1e-9); v=(q-b)/(np.linalg.norm(q-b)+1e-9)
        if np.linalg.norm(a-b)<d and np.dot(u,v)<.8: c[k]=(a+b)/2; c.pop((k+1)%len(c))
        else: k+=1
    return np.array(c)
def extrude(R,ext,bev,K=3):
    for tr in range(6):
        P,N,ok=_extrude([_merge(c,bev*.72) for c in R],ext,bev*(.72**tr),K)
        if ok: break
    return P,N
def _extrude(R,ext,bev,K=3):
    good=True
    import mapbox_earcut as ec
    from shapely.geometry import Polygon
    polys=[Polygon(c).buffer(0) for c in R]; dep=[sum(1 for j,q in enumerate(polys) if j!=i and q.area>polys[i].area and q.contains(polys[i].representative_point())) for i in range(len(R))]
    R=[c if (area(c)>0)==(d%2==0) else c[::-1] for c,d in zip(R,dep)]
    P=[];N=[];E=ext/2; th=np.linspace(0,np.pi/2,K+1); prof=[(bev*(1-np.cos(a)),E-bev+bev*np.sin(a),np.cos(a),np.sin(a)) for a in th]
    prof=[(i,-z,c,-s) for i,z,c,s in prof[::-1]]+prof; ins=[]
    for c in R:
        e=np.roll(c,-1,0)-c; e/=np.linalg.norm(e,axis=1,keepdims=True)+1e-12; ne=np.c_[e[:,1],-e[:,0]]; np_=np.roll(ne,1,0); dt=np.sum(ne*np_,1)
        mi=(ne+np_)/np.maximum(1+dt,.38)[:,None]; sm=dt>np.cos(np.radians(34)); av=ne+np_; av/=np.linalg.norm(av,axis=1,keepdims=True)+1e-9
        n0=np.where(sm[:,None],av,ne); n1=np.where(sm[:,None],av,np_)
        rows=[np.c_[c-mi*i,np.full(len(c),z)] for i,z,_,_ in prof]; ins.append(c-mi*bev); n1e=np.roll(n1,-1,0)
        for k in range(len(prof)-1):
            a,b=rows[k],rows[k+1]; a2,b2=np.roll(a,-1,0),np.roll(b,-1,0); f=lambda n,q:np.c_[n*q[2],np.full(len(n),q[3])]
            q=np.stack([a,a2,b2,a,b2,b],1); m=np.stack([f(n0,prof[k]),f(n1e,prof[k]),f(n1e,prof[k+1]),f(n0,prof[k]),f(n1e,prof[k+1]),f(n0,prof[k+1])],1); P.append(q.reshape(-1,3));N.append(m.reshape(-1,3))
    for i,c in enumerate(R):
        if dep[i]%2: continue
        rs=[ins[i]]+[ins[j] for j in range(len(R)) if dep[j]==dep[i]+1 and polys[i].contains(polys[j].representative_point())]
        v=np.concatenate(rs); v0=np.concatenate([c]+[R[j] for j in range(len(R)) if dep[j]==dep[i]+1 and polys[i].contains(polys[j].representative_point())]); t=ec.triangulate_float64(v,np.cumsum([len(r) for r in rs]).astype('u4')).reshape(-1,3).copy()
        T=v[t]; cr=(T[:,1,0]-T[:,0,0])*(T[:,2,1]-T[:,0,1])-(T[:,1,1]-T[:,0,1])*(T[:,2,0]-T[:,0,0]); A=abs(area(rs[0]))-sum(abs(area(r)) for r in rs[1:]); good&=abs(np.abs(cr).sum()/2-A)<A*2e-3; t[cr<0]=t[cr<0][:,::-1]; T=v[t]
        for sg in(1,-1):
            q=T if sg>0 else T[:,::-1]; q=q.reshape(-1,2); P.append(np.c_[q,np.full(len(q),sg*E)]); N.append(np.tile([[0,0,sg]],(len(q),1)))
    return np.concatenate(P).astype('f4'),np.concatenate(N).astype('f4'),good

@lru_cache(None)
def glyph(font,g,ext=.12,bev=.008,res=7):
    k=hashlib.md5(f'{font}{g}{ext}{bev}{res}v10'.encode()).hexdigest()[:16]; p=f'{CACHE}/{k}.npz'
    if os.path.exists(p):
        z=np.load(p); return z['p'],z['n']
    P,N=_glyph_build(font,g,ext,bev,res); np.savez(p[:-4]+f'.{os.getpid()}.npz',p=P,n=N); os.replace(p[:-4]+f'.{os.getpid()}.npz',p); return P,N

def box(b=.06,seg=3):
    """unit cube [-.5,.5]^3 with rounded edges; b is the radius (in unit space)"""
    s=[];n=[]
    # build by projecting a subdivided cube: clamp inner + normal*radius
    g=np.concatenate([np.linspace(-1,-.0001,seg+1)*1.0,np.linspace(.0001,1,seg+1)])
    def face(ax,sg):
        P=[];
        for i in range(len(g)-1):
            for j in range(len(g)-1):
                a=[(g[i],g[j]),(g[i+1],g[j]),(g[i+1],g[j+1]),(g[i],g[j+1])]
                P+= [a[0],a[1],a[2],a[0],a[2],a[3]]
        P=np.array(P); o=np.zeros((len(P),3)); o[:,ax]=sg; o[:,(ax+1)%3]=P[:,0]; o[:,(ax+2)%3]=P[:,1]*1
        if sg<0:
            o=o.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        return o
    out=np.concatenate([face(a,s) for a in range(3) for s in(1,-1)])
    # out: per-axis value in[-1,1]; |v|<1 parts between 0..1 map onto the arc
    d=np.where(np.abs(out)>=1,np.sign(out),out)
    ang=np.tan(np.abs(d)*np.pi/4)*np.sign(d); nn=ang/np.linalg.norm(ang,axis=1,keepdims=True)
    P=np.sign(out)*(.5-b)+nn*b
    return P.astype('f4'),nn.astype('f4')

def chip(b=.035):
    h=.5;i=.5-b;P=[];N=[]
    def tri(vs,n):
        vs=[np.array(v,float) for v in vs]; n=np.array(n,float); n/=np.linalg.norm(n)
        if np.dot(np.cross(vs[1]-vs[0],vs[2]-vs[0]),n)<0: vs=vs[::-1]
        for k in range(1,len(vs)-1): P.extend([vs[0],vs[k],vs[k+1]]); N.extend([n]*3)
    for a in range(3):
        for s in(1,-1):
            f=lambda u,v:np.roll(np.array([s*h,u*i,v*i]),a); n=np.roll([s,0,0],a); tri([f(1,1),f(-1,1),f(-1,-1),f(1,-1)],n)
            for s2 in(1,-1): g=lambda p,w:np.roll(np.array(p+[w*i]),a); tri([g([s*h,s2*i],1),g([s*i,s2*h],1),g([s*i,s2*h],-1),g([s*h,s2*i],-1)],np.roll([s,s2,0],a))
            for s2 in(1,-1):
                if a==0:
                    for s3 in(1,-1): tri([[s*h,s2*i,s3*i],[s*i,s2*h,s3*i],[s*i,s2*i,s3*h]],[s,s2,s3])
    return np.array(P,'f4'),np.array(N,'f4')
def quadbox():
    P=[];N=[]
    for a in range(3):
        for s in(1,-1):
            f=lambda u,v:np.roll(np.array([s*.5,u*.5,v*.5]),a); q=[f(1,1),f(-1,1),f(-1,-1),f(1,-1)]; n=np.roll([s,0,0],a)
            if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),n)<0: q=q[::-1]
            for k in(0,1,2,0,2,3): P.append(q[k]);N.append(n)
    return np.array(P,'f4'),np.array(N,'f4')
def cyl(n=20):
    a=np.linspace(0,2*np.pi,n+1); P=[];N=[]
    for i in range(n):
        p=[np.array([np.cos(a[k]),0,np.sin(a[k])]) for k in(i,i+1)]
        q=[(p[0],-.5),(p[1],.5),(p[1],-.5),(p[0],-.5),(p[0],.5),(p[1],.5)]
        for v,y in q: P.append([v[0],y,v[2]]); N.append(v)
        for y in(.5,-.5):
            t=[[0,y,0],[p[1][0],y,p[1][2]],[p[0][0],y,p[0][2]]]
            if y<0: t=t[::-1]
            P+=t; N+=[[0,np.sign(y),0]]*3
    return np.array(P,'f4'),np.array(N,'f4')
def sphere(n=16):
    P=[]
    for i in range(n):
        for j in range(2*n):
            f=lambda a,b:[np.sin(np.pi*a/n)*np.cos(np.pi*b/n),np.cos(np.pi*a/n),np.sin(np.pi*a/n)*np.sin(np.pi*b/n)]
            a,b,c,d=f(i,j),f(i+1,j),f(i+1,j+1),f(i,j+1); P+=[a,c,b,a,d,c]
    P=np.array(P,'f4'); return P,P.copy()
def plane():
    P=np.array([[-.5,0,-.5],[.5,0,.5],[.5,0,-.5],[-.5,0,-.5],[-.5,0,.5],[.5,0,.5]],'f4'); return P,np.tile(np.array([[0,1,0]],'f4'),(6,1))
def blade():
    """a tapered, rounded petal of the spark: root at origin, tip at y=1; width profile swells toward the tip"""
    m=28; k=20; P=[];N=[]
    ys=np.linspace(0,1,m+1); w=lambda y: .5*(0.62+0.38*y)*np.sqrt(np.clip(1-np.clip((y-.9)/.1,0,1)**2,0,1))*np.sqrt(np.clip(1-np.clip((.05-y)/.05,0,1)**2,0,1))
    def pt(y,a):
        r=w(y); c,s=np.cos(a),np.sin(a); e=.55; return np.array([r*np.sign(c)*abs(c)**e,y,r*np.sign(s)*abs(s)**e])
    A=np.linspace(0,2*np.pi,k*2+1)
    ys=np.concatenate([np.linspace(0,.05,8),np.linspace(.05,.9,10)[1:],.9+.1*np.sin(np.linspace(0,np.pi/2,10)[1:])])
    for i in range(len(ys)-1):
        for j in range(len(A)-1):
            a,b,c,d=pt(ys[i],A[j]),pt(ys[i+1],A[j]),pt(ys[i+1],A[j+1]),pt(ys[i],A[j+1]); P+=[a,b,c,a,c,d]
    P=np.array(P,'f8'); 
    # smooth normals by position merge
    T=P.reshape(-1,3,3); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); fn=np.repeat(fn,3,0); key=np.round(P,5); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel()
    ac=np.zeros((inv.max()+1,3)); np.add.at(ac,inv,fn); nn=ac[inv]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-12
    return P.astype('f4'),nn.astype('f4')
PRIM=dict(box=lambda:box(.06),boxs=lambda:box(.02,1),slab=lambda:box(.10,3),cube=quadbox,chip=chip,rod=lambda:cyl(8),ball=lambda:sphere(6),field=plane,cyl=cyl,sphere=sphere,plane=plane,blade=blade)
