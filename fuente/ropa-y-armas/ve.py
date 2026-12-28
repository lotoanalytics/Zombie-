import numpy as np,cv2
def ve(G,T,giros,nom,col=None,e=520,alto=900,inc=.12,cy=.05):
    o=[]
    for a in giros:
        c,s=np.cos(a),np.sin(a);x=G[:,0]*c-G[:,2]*s;z=G[:,0]*s+G[:,2]*c;y=G[:,1];ci,si=np.cos(inc),np.sin(inc);y,z=y*ci-z*si,y*si+z*ci;p=np.stack([340+x*e,alto/2-(y-cy)*e],1);q=np.stack([x,y,z],1);n=np.cross(q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;f=n[:,2]>0;l=.35+.65*np.clip(n@np.array([.4,.5,.77]),0,1);od=np.argsort(z[T].mean(1));im=np.full((alto,680,3),60,'u1');k=np.round(p[T]*8).astype(np.int32);C=np.full((len(T),3),200.) if col is None else col
        for t in od:
            if f[t]:cv2.fillConvexPoly(im,k[t],tuple(float(v) for v in C[t]*l[t]),shift=3)
        o.append(im)
    cv2.imwrite(nom,np.hstack(o))
