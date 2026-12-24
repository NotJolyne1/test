import meshes as m,time
t=time.time()
for c in 'Claude': 
    g=m.shape('serif',c)[0][0][0]; P,N=m.glyph('serif',g); print(c,g,P.shape,P.min(0),P.max(0),N[:2])
print(time.time()-t, m.shape('serif','Claude'),m.cap('serif'),m.cap('num'))
for k,f in m.PRIM.items(): P,N=f(); import numpy as np; T=P.reshape(-1,3,3); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); print(k,P.shape,'winding ok',np.mean(np.einsum('ij,ij->i',fn,N.reshape(-1,3,3).mean(1))>=0))
P,N=m.glyph('serif','a');T=P.reshape(-1,3,3); fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); print('glyph',np.mean(np.einsum('ij,ij->i',fn,N.reshape(-1,3,3).mean(1))>=0))
