import numpy as np
class Cam:
    def __init__(s,f=1000.,vp=(1450.,490.),Hc=150.,cx=800.,cy=446.5):
        s.f,s.Hc,s.cx,s.cy=f,Hc,cx,cy
        r=np.array([(vp[0]-cx)/f,(vp[1]-cy)/f,1.]); r/=np.linalg.norm(r)
        up=np.array([0,-1.,0]); u=up-up.dot(r)*r; u/=np.linalg.norm(u)
        s.Zw,s.Yw,s.Xw=r,u,np.cross(r,u)
    def proj(s,P):
        P=np.atleast_2d(np.array(P,float)); d=P-np.array([0,s.Hc,0.])
        v=np.outer(d[:,0],s.Xw)+np.outer(d[:,1],s.Yw)+np.outer(d[:,2],s.Zw)
        return np.stack([s.cx+s.f*v[:,0]/v[:,2], s.cy+s.f*v[:,1]/v[:,2]],1), v[:,2]
    def hit(s,px,py):
        q=np.array([(px-s.cx)/s.f,(py-s.cy)/s.f,1.]); a,b,c=q@s.Xw,q@s.Yw,q@s.Zw
        t=-s.Hc/b; return t*a,t*c
