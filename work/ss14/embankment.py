"""The road over the portal and the inclined, jointed revetment in Shirahama.
The upper public road and the racing descent meet only at the north fork.
"""
from surfaces import main,smooth
from fabric import *
def upper(ms):
    return next(t.edgepos.transpose(1,0,2) for t in ms if t.name=='road_side_kuzumi_crest')
def at_y(line,y):
    if line[0,1]>line[-1,1]:line=line[::-1]
    return np.stack([np.interp(y,line[:,1],col) for col in line.T],axis=-1)
def pave(ms,mapping):
    v=upper(ms)
    # Reuse all of the shoulder vertices and interpolate the edge of the
    # through street. Keep the original racing surface and its camber.
    s=main.stations[(main.stations>=842.)&(main.stations<=941.0)]
    wid=np.interp(s,[815.,990.],[.50,.55])
    a=main.P(s,main.edge(s,-1)-wid)-.065*Z
    b=at_y(v[:,-1],a[:,1])
    assert np.all(b[:,0]<a[:,0]-.07)
    def lerp(u):return a+(b-a)*np.asarray(u).reshape(-1,1)
    span=a[:,0]-b[:,0]
    w=np.minimum(.35/span,.32)
    c=lerp(1.-w)
    c[:,2]=b[:,2]-.022
    emb=Mesh('shirahama_batter','Visible Mesh','ss14_surface')
    line=Mesh('shirahama_joints','None','ss14_paint')
    ms.extend([emb,line])
    cross=np.array([0.,.051,.29,.535,.765,.958,1.])
    mat=a[:,None,:]+(c-a)[:,None,:]*cross[None,:,None]
    # With station increasing southwards and the bank to the west, flip
    # the panels to expose the face on the east.
    emb.grid('concrete_dim',mat,mapping(mat,4.4),reverse=True)
    rim=np.stack((c,b),axis=1)
    emb.grid('concrete',rim,mapping(rim),reverse=True)
    for d in [.095,.29,.49,.69,.89]:
        f=a[:,None,:]+(c-a)[:,None,:]*(d+np.array([-.018,.018])[None,:,None]/span[:,None,None])
        line.grid('seam',f[span>1.1]+.012*Z,reverse=True)
    for j in range(1,len(a)-1):
        if np.floor((s[j]-850.)/1.55)==np.floor((s[j-1]-850.)/1.55):continue
        r=.033/(s[j+1]-s[j])
        p=mat[j:j+1]+(mat[j+1:j+2]-mat[j:j+1])*np.array([0.,r])[:,None,None]
        line.grid('cable',p+.017*Z,reverse=True)
    # South return. From the bend the block facing terminates at the crest
    # and the lower grass fan absorbs the change of direction at the toe.
    y=np.linspace(a[-1,1],-164.55,13)
    t=(y-y[0])/(y[-1]-y[0])
    high=at_y(v[:,-1],y)
    foot=np.c_[a[-1,0]-.42*t-2.45*smooth(t),y,a[-1,2]-.4*smooth(t)]
    apron=foot[:,None,:]+(high-foot)[:,None,:]*cross[None,:,None]
    apron[0]=mat[-1]
    apron[0,-1]=b[-1]
    emb.grid('verge_turf',apron,mapping(apron,4.35),reverse=True)
    for d in [.3,.64,.90]:
        f=foot[:,None,:]+(high-foot)[:,None,:]*(d+np.array([-.004,.004])[None,:,None])
        line.grid('concrete_dim',f[1:]+.022*Z,reverse=True)
    # Pedestrian crossing on the upper street, before the bridge sidewalk.
    for i in range(8):
        def pt(y,u):
            p=at_y(v[:,0],y)
            q=at_y(v[:,-1],y)
            return p+(q-p)*u+Z*(.012+.056*min(u,1.-u))
        u=.10+i*.102
        line.grid('paint',[[pt(y,t) for t in (u,u+.054)] for y in [-164.6,-162.04]],reverse=True)
    # Return a solid end face at the abutment to close the rear of the bank.
    facing=Mesh('kuzumi_east_cap','None','ss14_crossings')
    ms.append(facing)
    for side in (0,-1):
        p=v[-5:,side]
        for target in [facing,facing.col]:
            target.grid('concrete_dim',np.stack([p-6.91*Z,p],axis=1),reverse=side==-1)
def formation(ground,layers,D,X,Y,meshes):
    v=upper(meshes)
    m=(X>=-141.)&(X<=-95.)&(Y>=-169.)&(Y<=-26.)
    x,y=X[m],Y[m]
    low=main.P(np.arange(625.,777.,.4),main.edge(np.arange(625.,777.,.4),-1))
    a=at_y(low,y)
    b=at_y(v[:,0],y)
    s=(x-a[:,0])/(b[:,0]-a[:,0])
    lev=np.clip((s-.105)/.81,0.,1.)
    lev=.7*lev+.3*smooth(lev)
    ramp=a[:,2]+(b[:,2]-a[:,2])*lev-.073
    alpha=smooth((-y-26.)/17.)*smooth((y+172.)/11.)*((s>=0.)&(s<=1.))
    rules=ground[m]
    rules+=(ramp-rules)*alpha
    ground[m]=rules
    layer=layers[m]
    layer[(alpha>.16)&(D[m]>1.5)]=9
    layers[m]=layer

