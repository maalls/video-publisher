import numpy as np, math
import fbx
KT=46186158000.0
def rot(order_xyz, deg):
    x,y,z=[math.radians(v) for v in deg]
    cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
    Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Rz@Ry@Rx
def load(path):
    r=fbx.parse(path); ob=fbx.find(r,'Objects')[0]; cn=fbx.find(r,'Connections')[0]
    models={}
    for k in ob.kids:
        if k.name=='Model' and k.props[1].startswith('mixamorig:'):
            nm=k.props[1].split('\x00')[0][10:]
            pr={p.props[0]:p.props[4:] for p in fbx.find(k,'Properties70')[0].kids}
            models[k.props[0]]=dict(name=nm,T=list(pr.get('Lcl Translation',[0,0,0])),R=list(pr.get('Lcl Rotation',[0,0,0])),PR=list(pr.get('PreRotation',[0,0,0])),parent=None)
    curves={}; nodes={}
    for k in ob.kids:
        if k.name=='AnimationCurve':
            kt=np.array([x for x in fbx.find(k,'KeyTime')[0].props[0]])/KT; kv=np.array(fbx.find(k,'KeyValueFloat')[0].props[0]); curves[k.props[0]]=(kt,kv)
        if k.name=='AnimationCurveNode': nodes[k.props[0]]=dict(name=k.props[1].split('\x00')[0],ch={})
    node_model={}
    for c in cn.kids:
        p=c.props
        if p[0]=='OO' and p[1] in models and p[2] in models: models[p[1]]['parent']=p[2]
        if p[0]=='OP' and p[1] in curves and p[2] in nodes: nodes[p[2]]['ch'][p[3]]=p[1]
        if p[0]=='OP' and p[1] in nodes and p[2] in models: node_model[p[1]]=(p[2],p[3])
    anim={}
    for nid,(mid,prop) in node_model.items():
        for ax,cid in nodes[nid]['ch'].items():
            anim.setdefault(mid,{})[(prop,ax[-1])]=curves[cid]
    return models,anim
def evaluate(models,anim,t):
    cache={}
    def world(mid):
        if mid in cache: return cache[mid]
        m=models[mid]; T=np.array(m['T'],float); R=np.array(m['R'],float)
        for (prop,ax),(kt,kv) in anim.get(mid,{}).items():
            v=np.interp(t%kt[-1] if kt[-1]>0 else 0,kt,kv); i='XYZ'.index(ax)
            if prop=='Lcl Translation': T[i]=v
            elif prop=='Lcl Rotation': R[i]=v
        L=np.eye(4); L[:3,:3]=rot('xyz',m['PR'])@rot('xyz',R); L[:3,3]=T
        W=world(m['parent'])@L if m['parent'] in models else L
        cache[mid]=W; return W
    return {models[i]['name']:world(i)[:3,3].copy() for i in models}
