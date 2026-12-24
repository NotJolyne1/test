"""Accumulation renderer: every frame is N full renders at jittered time / lens / pixel / light positions, averaged in HDR.
That gives *real* motion blur, depth of field, area shadows, ambient occlusion and AA instead of post-process fakes."""
import numpy as np, moderngl, os
import meshes as M
W,H=1920,1080
CUR=dict(t=0.)   # frame time (not sub-frame): rolling counters read this so digits stay crisp
VS='''#version 430
in vec3 p; in vec3 n; in vec4 m0,m1,m2; in vec4 col; in vec4 mat; in vec4 ex;
uniform mat4 VP; uniform float flip;
out vec3 wp; out vec3 wn; out vec3 lp; flat out vec4 vc; flat out vec4 vm; flat out vec4 vx;
void main(){ vec4 h=vec4(p,1); wp=vec3(dot(m0,h),dot(m1,h),dot(m2,h));
 vec3 a=vec3(m0.x,m1.x,m2.x),b=vec3(m0.y,m1.y,m2.y),c=vec3(m0.z,m1.z,m2.z);
 wn=a*n.x/max(dot(a,a),1e-12)+b*n.y/max(dot(b,b),1e-12)+c*n.z/max(dot(c,c),1e-12);
 lp=p; vc=col; vm=mat; vx=ex; gl_ClipDistance[0]=flip>0.5?wp.y-0.0005:1.0;
 vec3 q=wp; if(flip>0.5)q.y=-q.y; gl_Position=VP*vec4(q,1); }'''
FS='''#version 430
in vec3 wp; in vec3 wn; in vec3 lp; flat in vec4 vc; flat in vec4 vm; flat in vec4 vx; out vec4 o;
uniform vec3 eye; uniform float flip; uniform int nb; uniform vec3 bc[8],bu[8],bv[8],bn[8],bl[8]; uniform float bsoft[8];
uniform vec3 skyT,skyH,skyB,fogC; uniform float fogD,fogH; uniform vec3 domeD; uniform mat4 SK,SD; uniform sampler2DShadow tk,td; uniform sampler2D tr;
uniform vec3 keyP; uniform float hasRefl,reflBlur,seed,ambK; uniform int nl; uniform vec3 la[6],lb[6],lc[6]; uniform vec2 res; uniform float time; uniform float shadowK,floorEnv; uniform vec4 fl;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float hash3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(hash3(i),hash3(i+vec3(1,0,0)),f.x),mix(hash3(i+vec3(0,1,0)),hash3(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash3(i+vec3(0,0,1)),hash3(i+vec3(1,0,1)),f.x),mix(hash3(i+vec3(0,1,1)),hash3(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 sky(vec3 d,float r){float y=d.y;float k=.12+r*.9;vec3 c=mix(skyH,skyT,smoothstep(-k*.3,k+.35,y));return mix(c,skyB,smoothstep(k*.3,-k-.12,y));}
vec3 env(vec3 P,vec3 d,float r){vec3 c=sky(d,r);
 for(int i=0;i<nb;i++){float dn=dot(d,bn[i]);float t=dot(bc[i]-P,bn[i])/(abs(dn)<1e-4?1e-4:dn); if(t<=0.||dn>=0.)continue; vec3 h=P+d*t-bc[i];
  float lu=dot(bu[i],bu[i]),lv=dot(bv[i],bv[i]); float u=abs(dot(h,bu[i])/lu),v=abs(dot(h,bv[i])/lv);
  float eu=(r*r*1.6*t+.01*t)/sqrt(lu)+bsoft[i], ev=(r*r*1.6*t+.01*t)/sqrt(lv)+bsoft[i];
  float a=smoothstep(1.+eu,1.-eu,u)*smoothstep(1.+ev,1.-ev,v); a*=1./((1.+.25*eu)*(1.+.25*ev)); c+=bl[i]*a;}
 return c;}
float sh(sampler2DShadow s,mat4 S,vec3 P,vec3 N,float rnd,float nb_,float rad){vec4 q=S*vec4(P+N*nb_,1);vec3 c=q.xyz/q.w*.5+.5; if(c.x<0.||c.y<0.||c.x>1.||c.y>1.||c.z>1.||q.w<0.)return 1.;
 float a=rnd*6.2831;vec2 e=vec2(cos(a),sin(a))*rad; return .5*(texture(s,c+vec3(e,-.0006))+texture(s,c+vec3(-e,-.0006)));}
void main(){
 vec3 N=normalize(wn),V=normalize(eye-wp); if(flip>.5){V=normalize(vec3(eye.x,-eye.y,eye.z)-wp);} if(dot(N,V)<0.)N=N-1.02*dot(N,V)*V,N=normalize(N);
 vec3 c=vc.rgb; float metal=vm.x,rough=vm.y,em=vm.z; int pat=int(vm.w+.5); float rnd=hash(gl_FragCoord.xy+seed*57.); float rf=hasRefl;
 if(pat==1){ // floor: fine stone + optional fade
   float g=vn(wp*3.)*.5+vn(wp*11.)*.3+vn(wp*41.)*.2; c*=.82+.36*g; rough=clamp(rough+(g-.5)*.25,.03,1.);}
 else if(pat==2){ // brushed metal
   float g=vn(vec3(lp.x*3.+vx.x,lp.y*220.,lp.z*220.)); rough=clamp(rough+(g-.5)*.22,.05,1.); N=normalize(N+vec3(0,(g-.5)*.05,0));}
 else if(pat==3){ // plaster / paper fibre
   float g=vn(wp*38.)*.6+vn(wp*120.)*.4; c*=.94+.1*g; N=normalize(N+(vec3(vn(wp*90.),vn(wp*90.+7.),vn(wp*90.+13.))-.5)*.10);}
 else if(pat==4){ // raw basalt
   float g=vn(lp*vec3(6,9,6)+vx.x)*.5+vn(lp*31.+vx.x)*.3+vn(lp*90.)*.2; c*=.55+.9*g; rough=clamp(.35+.6*g,.1,1.); N=normalize(N+(vec3(vn(lp*24.),vn(lp*24.+5.),vn(lp*24.+9.))-.5)*.35);}
 else if(pat==5){ // vertical emissive gradient (heat rising through the body); ex.y=level
   float l=smoothstep(vx.y+.02,vx.y-.02,lp.y+.5); em*=l*(.55+.9*pow(clamp((lp.y+.5)/max(vx.y,.01),0.,1.),3.));}
 else if(pat==7){ // one tile = one token. Regions are nested squares of 95², 316², 447², 1000² tiles.
   vec2 q=wp.xz; vec2 id=floor(q); vec2 f=fract(q); float w=max(fwidth(q.x),fwidth(q.y)); float m=max(id.x,id.y); bool inside=min(q.x,q.y)>=0.&&m<1000.;
   float h1=hash(id*.731+3.1),h2=hash(id*1.37+9.7); vec3 cr=m<95.?vec3(.78,.235,.115):m<316.?vec3(.60,.335,.19):m<447.?vec3(.80,.775,.71):vec3(.105,.098,.088);
   vec2 g2=smoothstep(vec2(.0),vec2(.07+w),min(f,1.-f)); float g=mix(g2.x*g2.y,.86,clamp(w*1.3-.25,0.,1.)); float fa=clamp(1.3-w*.9,0.12,1.);
   float th=m<95.?0.:m<316.?95.:m<447.?316.:447.; float al=vx.x; float lit=m<95.?1.:smoothstep(0.,1.,(al*1.55-th-(m-th)*.55)/(th*.35+6.)); // wave front of new capacity
   float bl=pow(h2,22.)*step(.5,fract(h1*7.+vx.y*(.8+h1)));  c=inside?cr*(1.+(h1-.5)*.55*fa)*g:vec3(.012); c=mix(vec3(.010,.0095,.009)*(.6+.4*g),c,inside?lit:1.);
   float edge=inside?exp(-abs(lit-.5)*9.)*step(95.,m):0.; em=0.; c+=vec3(1.,.42,.17)*(edge*.8+bl*.9*lit*fa*(inside?1.:0.));
   vec2 lm=vec2(m); float bd=min(min(abs(max(q.x,q.y)-95.),abs(max(q.x,q.y)-316.)),min(abs(max(q.x,q.y)-447.),abs(max(q.x,q.y)-1000.))); if(min(q.x,q.y)>-1.&&max(q.x,q.y)<1001.) c=mix(c,vec3(.9,.87,.8)*lit,.75*smoothstep(1.8*w+.12,.6*w,bd));
   N=normalize(N+vec3(h1-.5,0.,h2-.5)*.10*fa); rough=.34+.4*h2;}
 float a2=max(rough*rough,.0016); vec3 F0=mix(vec3(.04),c,metal); float nv=max(dot(N,V),.001);
 // stochastic micro-roughness on the reflection vector, resolved by the accumulation buffer
 vec3 j=vec3(hash(gl_FragCoord.xy+seed*13.),hash(gl_FragCoord.yx+seed*29.),hash(gl_FragCoord.xy*1.3+seed*41.))-.5; vec3 R=reflect(-V,normalize(N+j*a2*.7));
 vec3 F=F0+(max(vec3(1.-rough),F0)-F0)*pow(1.-nv,5.);
 float kv=sh(tk,SK,wp,N,rnd,.012,.0016), dv=sh(td,SD,wp,N,rnd,.02,.003);
 vec3 spec=env(wp,R,rough); if(pat==1) spec=mix(sky(R,rough),spec,floorEnv);
 vec3 dif=vec3(0);
 for(int i=0;i<nb;i++){vec3 L=(i==0?keyP:bc[i])-wp;float d2=dot(L,L);L/=sqrt(d2);float A=4.*length(bu[i])*length(bv[i]);float nl_=max(dot(N,L)*.96+.04,0.),cl=max(dot(-L,bn[i]),0.);float e=nl_*cl*A/(3.1416*d2+A); dif+=bl[i]*e*(i==0?mix(1.,kv,shadowK):mix(1.,dv,.35));}
 float dw=max(dot(N,domeD),0.)/max(domeD.y,.15); dif+=ambK*mix(skyH,skyT,.6)*dw*dv; dif+=ambK*skyB*max(-N.y,0.)*.5;
 for(int i=0;i<nl;i++){vec3 ab=lb[i]-la[i];float t=clamp(dot(wp-la[i],ab)/max(dot(ab,ab),1e-6),0.,1.);vec3 L=la[i]+ab*t-wp;float d2=dot(L,L)+.02;L/=sqrt(d2); dif+=lc[i]*max(dot(N,L)*.9+.1,0.)/d2; 
   vec3 Hh=normalize(L+V);float nh=max(dot(N,Hh),0.);float al=a2+.06;float D=al*al/(3.14*pow(nh*nh*(al*al-1.)+1.,2.)); spec+=lc[i]*D*.12*max(dot(N,L),0.)/d2/max(F0.g,.04)*.25*(pat==1?.2:1.);}
 float so=mix(1.,.35+.65*dv,.7); vec3 out_;
 if(rf>.5&&wp.y<.002&&N.y>.9&&flip<.5&&pat==1){ vec2 uv=gl_FragCoord.xy/res; vec3 j2=j*reflBlur*(.15+rough); vec3 r=texture(tr,uv+j2.xy*vec2(.6,1.6)).rgb; float al=texture(tr,uv+j2.xy*vec2(.6,1.6)).a; spec=mix(spec,r,al);so=1.; }
 out_=c*(1.-metal)*dif*(1.-F)+spec*F*so;
 if(metal>.5) out_+=c*dif*.18*metal;
 out_+=vc.rgb*em; 
 if(pat==6){ // glass: fresnel shell + tinted see-through approximation of environment
   vec3 T=refract(-V,N,.66); out_=spec*F*1.2+env(wp,T,rough+.05)*vc.rgb*.9+vc.rgb*em+vc.rgb*dif*.05;}
 float dist=length(eye-wp); float fg=1.-exp(-pow(dist*fogD,1.5)); fg*=exp(-max(wp.y,0.)*fogH);
 out_=mix(out_,fogC,clamp(fg,0.,1.));
 float L=max(out_.r,max(out_.g,out_.b)); if(L>14.)out_*=14./L;
 if(any(isnan(out_)))out_=vec3(0);
 o=vec4(out_,1);}'''
SVS='''#version 430
in vec3 p; in vec4 m0,m1,m2; uniform mat4 VP; void main(){vec4 h=vec4(p,1);gl_Position=VP*vec4(dot(m0,h),dot(m1,h),dot(m2,h),1);}'''
SFS='''#version 430
void main(){}'''
BGV='''#version 430
in vec2 q; out vec2 uv; void main(){uv=q;gl_Position=vec4(q,.99999,1);}'''
BGF='''#version 430
in vec2 uv; out vec4 o; uniform vec3 fogC,bgT,bgG; uniform float bgY,bgS,asp; uniform vec2 bgP; 
void main(){vec2 d=(uv-bgP)*vec2(asp,1.);float g=exp(-dot(d,d)/(bgS*bgS)); o=vec4(mix(fogC,bgT,smoothstep(bgY-.8,bgY+1.2,uv.y))+bgG*g,1);}'''
# particles: world-space sprites, additive
PVS='''#version 430
in vec3 pos; in float size; in vec4 pc; uniform mat4 VP; uniform float ph; out vec4 v;
void main(){gl_Position=VP*vec4(pos,1); float w=gl_Position.w; float s=size*ph/max(w,.01); float t=max(s,3.0); gl_PointSize=min(t,220.); v=pc; v.a*=min((s*s)/(t*t),1.);}'''
PFS='''#version 430
in vec4 v; out vec4 o; void main(){vec2 d=gl_PointCoord*2.-1.;float r=dot(d,d); if(r>1.)discard; o=vec4(v.rgb*v.a*(1.-r)*1.8,0);}'''
FSQ='''#version 430
in vec2 q; out vec2 uv; void main(){uv=q*.5+.5;gl_Position=vec4(q,0,1);}'''
ACC='''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a; uniform float k; void main(){o=vec4(texture(a,uv).rgb*k,1);}'''
DOWN='''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a; uniform vec2 px; uniform float th; 
void main(){vec3 c=vec3(0);float w=0.; for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++){float g=exp(-float(x*x+y*y)/3.2);vec3 s=texture(a,uv+vec2(x,y)*px).rgb; if(th>0.){float l=max(s.r,max(s.g,s.b));s*=smoothstep(th*.5,th*2.2,l);} c+=s*g;w+=g;} o=vec4(c/w,1);}'''
UP='''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a,b; uniform vec2 px; uniform float k; 
void main(){vec3 c=vec3(0);float w=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){float g=(2.-abs(float(x)))*(2.-abs(float(y)));c+=texture(b,uv+vec2(x,y)*px).rgb*g;w+=g;} o=vec4(texture(a,uv).rgb+c/w*k,1);}'''
STREAK='''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a; uniform float l; void main(){vec3 c=vec3(0);float w=0.;for(int i=-24;i<=24;i++){float x=float(i)/24.;float g=exp(-x*x*5.);c+=texture(a,uv+vec2(x*l,0)).rgb*g;w+=g;}o=vec4(c/w,1);}'''
FINAL='''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a,b,st,ov; uniform float bloom,streak,ca,vig,grain,seed,expo,fade,flash,sat,ink; uniform vec3 tint,flashC; uniform vec2 shake; uniform float rays; uniform vec2 rc;
float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 tm(vec3 x){ // filmic curve, per-channel with luminance preservation mix
 vec3 c=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); float l=dot(x,vec3(.2126,.7152,.0722)); float m=(l*(2.51*l+.03))/(l*(2.43*l+.59)+.14); vec3 k=x*(m/max(l,1e-5)); return clamp(mix(c,min(k,1.),.45),0.,1.);}
void main(){vec2 u=uv+shake; vec2 d=u-.5; vec3 c; c.r=texture(a,u-d*ca).r; c.g=texture(a,u).g; c.b=texture(a,u+d*ca).b;
 vec3 g=texture(b,u).rgb; c+=g*bloom*vec3(1.05,.98,.92); c+=texture(st,u).rgb*streak*.45*vec3(1.1,.85,.7);
 if(rays>0.){vec3 r=vec3(0);vec2 q=u;vec2 s=(rc-u)/40.;float w=1.;float j=hash(gl_FragCoord.xy+seed);q+=s*j;for(int i=0;i<40;i++){r+=texture(b,q).rgb*w;q+=s;w*=.955;}c+=r/40.*rays;}
 c*=expo*tint; float v=dot(d*vec2(1.1,1.),d*vec2(1.1,1.)); c*=1.-vig*smoothstep(.08,.62,v)*1.; 
 c=tm(c); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,sat); c=pow(c,vec3(1./2.2));
 vec4 t=texture(ov,vec2(uv.x,1.-uv.y)); c=mix(c,t.rgb,t.a);
 float n=hash(gl_FragCoord.xy*1.01+seed*91.7)+hash(gl_FragCoord.yx*.97+seed*47.3)-1.; c+=n*grain*.55*(1.-.55*abs(2.*l-1.));
 c=mix(c,flashC,flash); c*=fade; o=vec4(c,1);}'''

def norm(v): v=np.asarray(v,float); return v/(np.linalg.norm(v)+1e-12)
def persp(fov,asp,n,f,sx=0,sy=0):
    t=1/np.tan(np.radians(fov)/2); m=np.zeros((4,4)); m[0,0]=t/asp;m[1,1]=t;m[0,2]=-sx;m[1,2]=-sy;m[2,2]=-(f+n)/(f-n);m[2,3]=-2*f*n/(f-n);m[3,2]=-1; return m
def view(e,t,up=(0,1,0),roll=0):
    e=np.asarray(e,float); f=norm(np.asarray(t,float)-e); 
    if abs(np.dot(f,norm(up)))>.9995: up=(0,0,-1) if abs(f[1])>.9 else (0,1,0)
    r=norm(np.cross(f,up)); u=np.cross(r,f)
    if roll: c,s=np.cos(roll),np.sin(roll); r,u=r*c+u*s,-r*s+u*c
    m=np.eye(4); m[0,:3]=r;m[1,:3]=u;m[2,:3]=-f; m[:3,3]=-m[:3,:3]@e; return m,r,u,f
class Inst:
    """instance batch: per-object transforms + materials, 24 floats each"""
    def __init__(s): s.d={}; s.parts=[]
    def add(s,mesh,mats,col,metal=0,rough=.5,emis=0,pat=0,ex=(0,0,0,0)):
        mats=np.asarray(mats,'f4').reshape(-1,3,4); n=len(mats); a=np.empty((n,24),'f4'); a[:,:12]=mats.reshape(n,12); a[:,12:15]=np.asarray(col,'f4'); a[:,15]=1; a[:,16]=metal;a[:,17]=rough;a[:,18]=emis;a[:,19]=pat;a[:,20:]=np.asarray(ex,'f4'); s.d.setdefault(mesh,[]).append(a)
def trs(pos,scale=1,rot=None):
    """vectorised TRS → (n,3,4). rot: (n,3,3) or (3,3) or None"""
    pos=np.atleast_2d(np.asarray(pos,float)); n=len(pos); sc=np.broadcast_to(np.asarray(scale,float).reshape(-1,1) if np.ndim(scale)==1 and len(np.atleast_1d(scale))==n and n!=3 else np.asarray(scale,float),(n,3)); m=np.zeros((n,3,4))
    if rot is None: m[:,[0,1,2],[0,1,2]]=sc
    else: m[:,:,:3]=np.broadcast_to(rot,(n,3,3))*sc[:,None,:]
    m[:,:,3]=pos; return m
def rx(a): a=np.asarray(a,float);c,s=np.cos(a),np.sin(a);o,z=np.ones_like(a),np.zeros_like(a);return np.stack([np.stack([o,z,z],-1),np.stack([z,c,-s],-1),np.stack([z,s,c],-1)],-2)
def ry(a): a=np.asarray(a,float);c,s=np.cos(a),np.sin(a);o,z=np.ones_like(a),np.zeros_like(a);return np.stack([np.stack([c,z,s],-1),np.stack([z,o,z],-1),np.stack([-s,z,c],-1)],-2)
def rz(a): a=np.asarray(a,float);c,s=np.cos(a),np.sin(a);o,z=np.ones_like(a),np.zeros_like(a);return np.stack([np.stack([c,-s,z],-1),np.stack([s,c,z],-1),np.stack([z,z,o],-1)],-2)

class Engine:
    def __init__(s,w=W,h=H,sm=1024):
        s.w,s.h=w,h; c=s.c=moderngl.create_context(standalone=True,backend='egl'); s.sm=sm
        P=lambda v,f:c.program(vertex_shader=v,fragment_shader=f)
        s.main=P(VS,FS); s.shad=P(SVS,SFS); s.bg=P(BGV,BGF); s.part=P(PVS,PFS); s.acc=P(FSQ,ACC); s.down=P(FSQ,DOWN); s.up=P(FSQ,UP); s.stk=P(FSQ,STREAK); s.fin=P(FSQ,FINAL)
        s.q=c.buffer(np.array([-1,-1,3,-1,-1,3],'f4').tobytes()); s.fsq={k:c.vertex_array(k,[(s.q,'2f','q')]) for k in(s.bg,s.acc,s.down,s.up,s.stk,s.fin)}
        T=lambda w,h,n=4:c.texture((w,h),n,dtype='f2')
        s.hdr=T(w,h); s.fb=c.framebuffer([s.hdr],c.depth_renderbuffer((w,h))); s.at=c.texture((w,h),4,dtype='f4'); s.af=c.framebuffer([s.at])
        s.rt=T(w//2,h//2); s.rf=c.framebuffer([s.rt],c.depth_renderbuffer((w//2,h//2)))
        s.sh=[]
        for _ in range(2):
            t=c.depth_texture((sm,sm)); t.compare_func='<='; t.repeat_x=t.repeat_y=False; s.sh.append((t,c.framebuffer(depth_attachment=t)))
        s.mips=[]; a,b=w//2,h//2
        for i in range(7):
            t=[T(a,b),T(a,b)]; 
            for x in t: x.repeat_x=x.repeat_y=False
            s.mips.append([(x,c.framebuffer([x])) for x in t]); a,b=max(a//2,2),max(b//2,2)
        s.st=T(w//4,h//4); s.st.repeat_x=False; s.sf=c.framebuffer([s.st]); s.ov=c.texture((w,h),4); s.of=c.framebuffer([c.texture((w,h),4)]); s.rt.repeat_x=s.rt.repeat_y=False; s.at.repeat_x=s.at.repeat_y=False
        s.at.filter=(moderngl.LINEAR,moderngl.LINEAR)
        s.meshes={}
    def mesh(s,k):
        if k not in s.meshes:
            P,N=M.PRIM[k]() if isinstance(k,str) else M.glyph(*k)
            v=s.c.buffer(np.concatenate([P,N],1).astype('f4').tobytes()) if len(P) else None; ib=s.c.buffer(reserve=24*4*16,dynamic=True); s.meshes[k]=[v,ib,len(P),None,None,None]; s._vao(k)
        return s.meshes[k]
    def _vao(s,k):
        m=s.meshes[k]
        if m[0] is None: return
        F='4f 4f 4f 4f 4f 4f/i'; A=('m0','m1','m2','col','mat','ex'); 
        m[3]=s.c.vertex_array(s.main,[(m[0],'3f 3f','p','n'),(m[1],F,*A)]); m[4]=s.c.vertex_array(s.shad,[(m[0],'3f 12x','p'),(m[1],'4f 4f 4f 48x/i','m0','m1','m2')])
        if k=='chip': q=s.mesh('cube'); m[5]=s.c.vertex_array(s.shad,[(q[0],'3f 12x','p'),(m[1],'4f 4f 4f 48x/i','m0','m1','m2')])   # crowds cast 12-triangle shadows
    def upload(s,inst):
        L=[]
        for k,a in inst.d.items():
            a=np.concatenate(a) if len(a)>1 else a[0]; m=s.mesh(k)
            if m[0] is None or not len(a): continue
            if m[1].size<a.nbytes: m[1].release(); m[1]=s.c.buffer(reserve=int(a.nbytes*1.5),dynamic=True); s._vao(k)
            m[1].write(a.tobytes()); L.append((m,len(a)))
        return L
    def set(s,p,**k):
        for n,v in k.items():
            if n in p: 
                u=p[n]; u.value=tuple(np.asarray(v,float).ravel().tolist()) if np.ndim(v) else v
    def frame(s,scene,t,fps,N=12,shutter=.5,seed=0,overlay=None,frame=None):
        """scene(t)->dict(cam=..,inst=Inst,...)"""
        CUR['t']=t; c=s.c; s.af.use(); s.af.clear(0,0,0,0); rs=np.random.RandomState(7); 
        px=[((i+.5)/N, (i*0.61803399+.5)%1) for i in range(N)]
        last=None
        ty,fz=frame if frame else (0,1)
        for i in range(N):
            ts=t+shutter/fps*((i+.5)/N-.5); S=dict(scene(ts)); S['shift']=(S.get('shift',(0,0))[0]/fz,S.get('shift',(0,0))[1]+ty); S['fov']=np.degrees(2*np.arctan(np.tan(np.radians(S.get('fov',35))/2)*fz)); last=S; I=S['inst']; L=s.upload(I)
            ang=2*np.pi*((i*0.61803399)%1); rad=np.sqrt((i+.5)/N); lens=np.array([np.cos(ang),np.sin(ang)])*rad*S.get('ap',0)
            e=np.array(S['eye'],float); f=S.get('fov',35); foc=S.get('focus',np.linalg.norm(np.array(S['at'],float)-e))
            V,r,u,fw=view(e,S['at'],S.get('up',(0,1,0)),S.get('roll',0)); e2=e+r*lens[0]+u*lens[1]
            V2=V.copy(); V2[:3,3]=-V2[:3,:3]@e2; asp=s.w/s.h; tt=1/np.tan(np.radians(f)/2)
            jx=(px[(i*5)%N][0]-.5)*2/s.w*1.2; jy=(px[(i*5)%N][1]-.5)*2/s.h*1.2
            sh_=S.get('shift',(0,0)); 
            Pm=persp(f,asp,S.get('near',.05),S.get('far',400)); Pm[0,2]=-(lens[0]*tt/asp/foc)+sh_[0]+jx; Pm[1,2]=-(lens[1]*tt/foc)+sh_[1]+jy; VP=Pm@V2
            bx=S.get('boxes',[]); p=s.main
            # shadow maps: key = random point on softbox 0, dome = cosine-weighted sky direction
            sc=np.array(S.get('sc',S['at']),float); sr=S.get('sr',6.)
            if bx:
                bc,bu,bv,_=[np.asarray(x,float) for x in bx[0][:4]]; jr=((i*0.7548776662)%1*2-1,(i*0.5698402910)%1*2-1); kp=bc+bu*jr[0]*.8+bv*jr[1]*.8
            else: kp=sc+np.array([0,10,0])
            d=np.linalg.norm(kp-sc); SK=persp(np.degrees(2*np.arctan(min(sr/d,2.5))),1,max(d-sr*2.5,.1),d+sr*3)@view(kp,sc)[0]
            a1=2*np.pi*((i*0.381966+.13)%1); r1=np.sqrt((i+.5)/N)*.97; dd=np.array([np.cos(a1)*r1,np.sqrt(1-r1*r1),np.sin(a1)*r1])
            O=np.eye(4); O[0,0]=O[1,1]=1/sr; O[2,2]=-1/(sr*3); SD=O@view(sc+dd*sr*1.5,sc)[0]; SD[2]-=SD[3]*.5*0
            c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND); c.disable(moderngl.CULL_FACE)
            for (tx,fb),Sm in zip(s.sh,(SK,SD)):
                fb.use(); fb.clear(depth=1.0); s.shad['VP'].write(Sm.T.astype('f4').tobytes())
                for m,n in L: (m[5] if m[5] is not None else m[4]).render(instances=n)
            s.sh[0][0].use(0); s.sh[1][0].use(1); 
            for nme,v in(('tk',0),('td',1),('tr',2)):
                if nme in p: p[nme].value=v
            p['SK'].write(SK.T.astype('f4').tobytes()); p['SD'].write(SD.T.astype('f4').tobytes())
            nb=min(len(bx),8); 
            if nb:
                C=np.zeros((8,3),'f4');U=C.copy();Vv=C.copy();Nn=C.copy();Lc=C.copy();sf=np.zeros(8,'f4')
                for k,b in enumerate(bx[:8]):
                    C[k],U[k],Vv[k]=b[0],b[1],b[2]; Lc[k]=b[3]; sf[k]=b[4] if len(b)>4 else .08; nn=np.cross(b[1],b[2]); nn=norm(nn); tg=np.array(b[5] if len(b)>5 else sc)-np.array(b[0]); Nn[k]=nn if np.dot(nn,tg)>0 else -nn
                for nme,v in(('bc',C),('bu',U),('bv',Vv),('bn',Nn),('bl',Lc),('bsoft',sf)): p[nme].write(v.tobytes())
            li=S.get('lamps',[])[:6]
            if li:
                A=np.zeros((6,3),'f4');B=A.copy();C2=A.copy()
                for k,l in enumerate(li): A[k],B[k],C2[k]=l
                p['la'].write(A.tobytes());p['lb'].write(B.tobytes());p['lc'].write(C2.tobytes())
            fogC=S.get('fog',(0,0,0)); refl=S.get('refl',0)
            s.set(p,nb=nb,nl=len(li),eye=e2,skyT=S.get('skyT',(.02,.02,.02)),skyH=S.get('skyH',(.02,.02,.02)),skyB=S.get('skyB',(0,0,0)),fogC=fogC,fogD=S.get('fogD',0.),fogH=S.get('fogH',0.),domeD=dd,keyP=kp,hasRefl=1. if refl else 0.,reflBlur=float(refl),seed=float((i*1.37+seed*.731)%97),ambK=S.get('amb',1.),res=(s.w,s.h),time=ts,shadowK=S.get('shadow',1.),floorEnv=S.get('floorEnv',.12))
            bgk=dict(fogC=fogC,bgT=S.get('bgT',fogC),bgG=S.get('bgG',(0,0,0)),bgY=S.get('bgY',0.),bgS=S.get('bgS',.7),asp=asp,bgP=S.get('bgP',(0,0)))
            pt=S.get('parts')
            def parts(VPx,h):
                if pt is None: return
                c.enable(moderngl.BLEND|moderngl.PROGRAM_POINT_SIZE); c.blend_func=moderngl.ONE,moderngl.ONE; fb=c.fbo; c.depth_mask=False if hasattr(c,'depth_mask') else None
                b=c.buffer(pt.astype('f4').tobytes()); va=c.vertex_array(s.part,[(b,'3f 1f 4f','pos','size','pc')]); s.part['VP'].write(VPx.T.astype('f4').tobytes()); s.set(s.part,ph=h*tt); va.render(moderngl.POINTS); va.release(); b.release(); c.disable(moderngl.BLEND)
            if refl:
                s.rf.use(); s.rf.clear(0,0,0,0,depth=1.); p['VP'].write(VP.T.astype('f4').tobytes()); p['flip'].value=1.; s.rt.use(5); p['tr'].value=5; c.enable_direct(0x3000)
                for m,n in L: m[3].render(instances=n)
                c.disable_direct(0x3000)
            s.fb.use(); s.fb.clear(depth=1.); c.disable(moderngl.DEPTH_TEST); s.set(s.bg,**bgk); s.fsq[s.bg].render(); c.enable(moderngl.DEPTH_TEST)
            p['VP'].write(VP.T.astype('f4').tobytes()); p['flip'].value=0.; s.rt.use(2) if refl else None; p['tr'].value=2
            for m,n in L: m[3].render(instances=n)
            parts(VP,s.h/2)
            s.af.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func=moderngl.ONE,moderngl.ONE; s.hdr.use(0); s.acc['a'].value=0; s.acc['k'].value=1./N; s.fsq[s.acc].render(); c.disable(moderngl.BLEND)
        return s.post(last,seed,overlay)
    def post(s,S,seed,overlay):
        c=s.c; c.disable(moderngl.DEPTH_TEST); src=s.at; g=S.get('post',{})
        for i,m in enumerate(s.mips):
            t,f=m[0]; f.use(); src.use(0); s.set(s.down,a=0,px=(1/src.width,1/src.height),th=g.get('th',.9) if i==0 else 0.); s.fsq[s.down].render(); src=t
        n=len(s.mips); src=s.mips[-1][0][0]
        for i in range(n-2,-1,-1):
            t,f=s.mips[i][1]; f.use(); s.mips[i][0][0].use(0); src.use(1); s.set(s.up,a=0,b=1,px=(1/src.width,1/src.height),k=.92); s.fsq[s.up].render(); src=t
        s.sf.use(); s.mips[2][1][0].use(0); s.set(s.stk,a=0,l=.22); s.fsq[s.stk].render()
        if overlay is None: overlay=np.zeros((s.h,s.w,4),'u1')
        s.ov.write(overlay.tobytes()); s.of.use(); s.at.use(0); src.use(1); s.st.use(3); s.ov.use(4)
        d=dict(bloom=.10,streak=.05,ca=.0012,vig=.45,grain=.035,expo=1.,fade=1.,flash=0.,sat=1.05,tint=(1,1,1),flashC=(1,.97,.92),shake=(0,0),rays=0.,rc=(.5,.5)); d.update({k:v for k,v in g.items() if k!='th'})
        s.set(s.fin,a=0,b=1,st=3,ov=4,seed=float(seed%997)*.37+.11,**d); s.fsq[s.fin].render()
        return np.frombuffer(s.of.read(components=3),'u1').reshape(s.h,s.w,3)[::-1]
def text(I,font,txt,pos,size,col,ext=.12,bev=.008,rot=None,align=.5,track=0.,per=None,tnum=False,lift=True,**mat):
    """3D typeset text. per(i,n)->(offset3, scale3, rot3x3|None) animates each letter. pos = baseline anchor."""
    gl,w=M.shape(font,txt,track,tnum); n=len(gl); R0=np.eye(3) if rot is None else rot; pos=np.asarray(pos,float)
    for i,(g,x) in enumerate(gl):
        k=(font,g,ext,bev); 
        if g=='space': continue
        o=np.array([(x-w*align)*size,.115*size if lift and g=='comma' else 0,0]); s_=np.ones(3); r=None; cc=col; mm=mat
        if per is not None:
            q=per(i,n)
            if q is None: continue
            o=o+np.asarray(q[0],float); s_=s_*np.asarray(q[1],float); r=q[2] if len(q)>2 else None
            if len(q)>3 and q[3]: mm={**mat,**q[3]}; cc=mm.pop('col',col)
        if np.abs(s_).max()<1e-4: continue
        R=R0 if r is None else R0@r; I.add(k,trs(pos+R0@o,s_*size,R),cc,**mm)
    return w*size
