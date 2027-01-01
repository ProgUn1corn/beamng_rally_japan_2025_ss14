"""Indexed quad surfaces in world metres, editable OBJ and BeamNG DAE output.
Only the runtime writer splits each quad along a single diagonal. No subdivision.
"""
import numpy as np
from pathlib import Path
from collections import defaultdict
from math import pi
import uuid, json
from install_ss14 import LEVEL
ART=f'levels/{LEVEL}/art/shapes/ss14/'
NS=uuid.UUID('6d74d8d3-6636-4f52-a6ae-f279bbc53951')
def uid(s):return str(uuid.uuid5(NS,'ss14/'+s))
def key(s):return 'rj25_'+s
def unit(v):return np.asarray(v)/np.maximum(1.e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def xyz(p,z):
    p=np.asarray(p);z=np.broadcast_to(np.asarray(z),p.shape[:-1])
    return np.concatenate([p,z[...,None]],axis=-1)
Z=np.array([0.,0.,1.])
def row(a):return [round(float(x),6) for x in a]
def orient(x,y=None,z=None):
    a=np.asarray(x,dtype=float)
    if a.size==2:a=np.r_[a,0.]
    if y is None:y=np.cross(Z,a)
    if z is None:z=np.cross(a,y)
    return row(np.stack((unit(a),unit(y),unit(z))).ravel())
def shape(name,ref,pos,rot=None,scale=None,col='None',group='ss14',**opts):
    o=dict(__parent=group,name=key(name),persistentId=uid(name),position=row(pos),shapeName=ref,collisionType=col,decalType='None',useInstanceRenderData=True)
    o['class']='TSStatic'
    if rot is not None:o['rotationMatrix']=rot
    if scale is not None:o['scale']=row(scale)
    o.update(opts)
    return o

class Mesh:
    def __init__(self,name,mode='None',group='ss14'):
        self.name=name;self.mode=mode;self.group=group
        self.parts=[];self._collision=None
    @property
    def col(self):
        if self._collision is None:self._collision=Mesh('Colmesh-1')
        return self._collision
    def __len__(self):return sum(len(f) for m,p,f,n,u in self.parts)
    def add(self,mat,p,f,uv=None,smooth=True):
        p=np.array(p,dtype=float).reshape(-1,3)
        f=np.array(f,dtype=np.int32).reshape(-1,4)
        if not len(f):return
        a,b,c,d=p[f].transpose(1,0,2)
        cr=np.cross(b-a,c-a)+np.cross(c-a,d-a)
        if np.any(np.linalg.norm(cr,axis=1)<1.e-10):raise ValueError(('null face',mat,p[f[np.linalg.norm(cr,axis=1).argmin()]]))
        if uv is None:uv=p[:,:2]/4.
        uv=np.array(uv,dtype=float).reshape(-1,2)
        if smooth:
            n=np.zeros_like(p)
            np.add.at(n,f.ravel(),np.repeat(unit(cr),4,axis=0))
            n=unit(n)
        else:
            p=p[f.ravel()];uv=uv[f.ravel()];n=np.repeat(unit(cr),4,axis=0);f=np.arange(len(p)).reshape(-1,4)
        if not (np.isfinite(p).all() and np.isfinite(n).all() and len(uv)==len(p)):raise ValueError(mat)
        self.parts.append((mat,p,f,n,uv))
    def grid(self,mat,p,uv=None,reverse=False,smooth=True):
        # row direction cross column direction is the visible normal
        p=np.asarray(p)
        k=np.arange(p.shape[0]*p.shape[1]).reshape(p.shape[:2])
        f=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[:-1,1:]],axis=-1).reshape(-1,4)
        self.add(mat,p,f[:,::-1] if reverse else f,uv,smooth)
    def patch(self,mat,a,b,c,d,reverse=False):
        self.grid(mat,[[a,d],[b,c]],[[[0,0],[0,1]],[[1,0],[1,1]]],reverse)
    def box(self,mat,center,x,y,z,cap=True):
        # x,y,z are full right-handed edge vectors. Supports batched boxes.
        o,x,y,z=np.broadcast_arrays(*[np.array(q,dtype=float).reshape(-1,3) for q in (center,x,y,z)])
        pts=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
        p=o[:,None,:]+pts@np.stack((x,y,z),axis=1)
        quads=np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]])[:6 if cap else 4]
        f=quads+8*np.arange(len(o))[:,None,None]
        v=p[:,quads].reshape(-1,4,3)
        size=np.stack((np.linalg.norm(v[:,1]-v[:,0],axis=-1),np.linalg.norm(v[:,3]-v[:,0],axis=-1)),axis=-1)
        uv=np.array([[0.,0.],[1,0],[1,1],[0,1]])*size[:,None,:]/3.
        self.add(mat,v,np.arange(v.shape[0]*4).reshape(-1,4),uv,False)
    def beam(self,mat,a,b,w,h=None,up=Z):
        a,b=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float));v=b-a
        t=np.cross(up,v)
        t=np.where((np.linalg.norm(t,axis=-1)<1e-8)[...,None],np.cross([1,0,0],v),t)
        self.box(mat,(a+b)*.5,v,unit(t)*w,unit(np.cross(v,t))*(h or w))
    def tube(self,mat,a,b,r,sides=8):
        a,b=np.broadcast_arrays(np.array(a).reshape(-1,3),np.array(b).reshape(-1,3));v=b-a
        t=np.cross(Z,v)
        t=np.where((np.linalg.norm(t,axis=-1)<1e-8)[...,None],np.cross([1,0,0],v),t)
        t=unit(t);u=unit(np.cross(v,t))
        angles=np.arange(sides)*(2*pi/sides)
        offset=r*(np.cos(angles)[None,:,None]*t[:,None,:]+np.sin(angles)[None,:,None]*u[:,None,:])
        p=np.stack([a,b],axis=1)[:,:,None,:]+offset[:,None,:,:]
        i=np.arange(sides);j=np.roll(i,-1)
        f=np.stack([i,j,j+sides,i+sides],axis=-1)+np.arange(len(a))[:,None,None]*sides*2
        self.add(mat,p,f)
    def sweep(self,mat,center,lateral,vertical,section,closed=True,caps=False,smooth=False):
        # section is CCW in (left,up) looking from the positive longitudinal end
        c=np.asarray(center);n=np.broadcast_to(lateral,c.shape);u=np.broadcast_to(vertical,c.shape)
        q=np.array(section,float)
        if q.ndim==2:q=np.broadcast_to(q,(len(c),*q.shape))
        p=c[:,None,:]+q[:,:,0:1]*n[:,None,:]+q[:,:,1:2]*u[:,None,:]
        if closed:p=np.concatenate((p,p[:,0:1]),axis=1)
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
        t=np.c_[np.zeros(len(c)),np.cumsum(np.linalg.norm(np.diff(p,axis=1),axis=-1),axis=1)]
        uv=np.stack([np.broadcast_to(s[:,None],t.shape),t],axis=-1)/3
        self.grid(mat,p,uv,reverse=True,smooth=smooth)
        if closed and smooth:
            # Separate UVs meet on the rear meridian of a closed tube.
            # Share only the normal so the meridian does not catch light.
            ns=self.parts[-1][3].reshape(p.shape)
            joint=unit(ns[:,0]+ns[:,-1])
            ns[:,0]=joint
            ns[:,-1]=joint
        if caps:
            assert q.shape[1]==4
            self.patch(mat,*p[0,:4],reverse=True);self.patch(mat,*p[-1,:4])
    def collect(self):
        v=[];n=[];uv=[];faces=defaultdict(list);k=0
        for mat,ps,fs,ns,us in self.parts:
            v.append(ps);n.append(ns);uv.append(us);faces[mat].append(fs+k);k+=len(ps)
        return np.vstack(v),np.vstack(n),np.vstack(uv),{k:np.vstack(x) for k,x in faces.items()}
    def obj(self,f,offsets):
        p,n,uv,faces=self.collect()
        # weld coordinates for the editable source, preserve hard normals and UVs
        verts,idx=np.unique(p.round(6),axis=0,return_inverse=True)
        idx=idx.ravel()
        f.write('o '+key(self.name)+'\n')
        f.writelines('v %.6f %.6f %.6f\n'%tuple(v) for v in verts)
        f.writelines('vt %.6f %.6f\n'%tuple(v) for v in uv)
        f.writelines('vn %.6f %.6f %.6f\n'%tuple(v) for v in n)
        i,j=offsets
        ref=['%d/%d/%d'%(i+1+k,j+1+m,j+1+m) for m,k in enumerate(idx)]
        for mat,fs in faces.items():
            f.write('usemtl '+key(mat)+'\n')
            f.writelines('f '+' '.join(ref[a] for a in face)+'\n' for face in fs)
        return i+len(verts),j+len(p)
    def dae(self):
        body=[(key(self.name)+'_a2',self.collect())]
        if getattr(self,'lod',None):
            body=[(key(self.name)+'_a'+str(getattr(self,'threshold',46)),self.collect())]
            if getattr(self,'medium',None):
                body.append((key(self.name)+'_a'+str(self.medium_threshold),self.medium.collect()))
            body.append((key(self.name)+'_a2',self.lod.collect()))
        if self._collision is not None and len(self.col):body.append(('Colmesh-1',self.col.collect()))
        v=body[0][1][0];origin=np.round(.5*(v.min(axis=0)+v.max(axis=0)))
        mats=list(dict.fromkeys(m for _,(_,_,_,ff) in body for m in ff))
        a=['<?xml version="1.0" encoding="utf-8"?>','<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1"><asset><contributor><authoring_tool>SS14 road builder</authoring_tool></contributor><created>2026-12-31T18:13:32Z</created><modified>2026-12-31T18:13:32Z</modified><unit name="meter" meter="1"/><up_axis>Z_UP</up_axis></asset>','<library_effects>']
        for m in mats:a.append(f'<effect id="{key(m)}-fx"><profile_COMMON><technique sid="common"><lambert><diffuse><color>0.5 0.5 0.5 1</color></diffuse></lambert></technique></profile_COMMON></effect>')
        a.append('</library_effects><library_materials>')
        for m in mats:a.append(f'<material id="{key(m)}-material" name="{key(m)}"><instance_effect url="#{key(m)}-fx"/></material>')
        a.append('</library_materials><library_geometries>')
        for name,(p,n,uv,faces) in body:
            mid=name+'-mesh'
            a.append(f'<geometry id="{mid}" name="{name}"><mesh>')
            # Use exactly representable shared boundaries in the engine's
            # single precision world. All section origins are whole metres.
            k=np.array([16384.,16384.,65536.])
            p=np.rint(p*k)/k
            for typ,x,params in [('pos',p-origin,'XYZ'),('norm',n,'XYZ'),('uv',uv,'ST')]:
                src=mid+'-'+typ
                a.append(f'<source id="{src}"><float_array id="{src}-array" count="{x.size}">'+ ' '.join('%.9g'%v for v in x.ravel())+f'</float_array><technique_common><accessor source="#{src}-array" count="{len(x)}" stride="{len(params)}">'+''.join(f'<param name="{c}" type="float"/>' for c in params)+'</accessor></technique_common></source>')
            a.append(f'<vertices id="{mid}-verts"><input semantic="POSITION" source="#{mid}-pos"/></vertices>')
            for m,fs in faces.items():
                # Export the same diagonal for visible and contact surfaces.
                tris=fs[:,[0,1,2,0,2,3]].ravel()
                indices=' '.join(('%d %d %d'%(i,i,i)) for i in tris)
                a.append(f'<triangles material="{key(m)}-material" count="{len(tris)//3}"><input semantic="VERTEX" source="#{mid}-verts" offset="0"/><input semantic="NORMAL" source="#{mid}-norm" offset="1"/><input semantic="TEXCOORD" source="#{mid}-uv" offset="2" set="0"/><p>{indices}</p></triangles>')
            a.append('</mesh></geometry>')
        mat='<matrix sid="transform">1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1</matrix>'
        a.append(f'</library_geometries><library_visual_scenes><visual_scene id="Scene" name="Scene"><node id="base00" name="base00" type="NODE">{mat}<node id="start01" name="start01" type="NODE">{mat}')
        for name,(_,_,_,faces) in body:
            a.append(f'<node id="{name}" name="{name}" type="NODE">{mat}<instance_geometry name="{name}" url="#{name}-mesh"><bind_material><technique_common>')
            for m in faces:
                k=key(m)+'-material'
                a.append(f'<instance_material symbol="{k}" target="#{k}"><bind_vertex_input semantic="UVMap" input_semantic="TEXCOORD" input_set="0"/></instance_material>')
            a.append('</technique_common></bind_material></instance_geometry></node>')
        a.append('</node></node></visual_scene></library_visual_scenes><scene><instance_visual_scene url="#Scene"/></scene></COLLADA>')
        fn=ART+key(self.name)+'.dae'
        mode='Collision Mesh' if self._collision else ('Visible Mesh Final' if self.mode=='Visible Mesh' else self.mode)
        info=shape(self.name,'/'+fn,origin,col=mode,group=self.group,prebuildCollisionData=0)
        if self.group=='ss14_surface':info['decalType']='Visible Mesh Final'
        return fn,'\n'.join(a).encode(),info

