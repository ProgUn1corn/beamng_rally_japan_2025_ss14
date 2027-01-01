"""Optical variations in asphalt from stock BeamNG decal materials.
The coloured strips have no collision. Keep them in the painted-lines groups."""
from ohashi import *
from furnish import FAN
def surface(ms,work):
    rng=np.random.default_rng(20251114)
    def strip(m,l,tag,a,b,mid,width,tile,h,feather=True):
        where=l.samples(.35) if l is summit else l.stations
        s=np.r_[a,where[(where>a+1.e-6)&(where<b-1.e-6)],b]
        t=(s-a)/(b-a)
        fade=.055+.945*smooth(t/.117)*smooth((1.-t)/.142) if feather else 1.
        center=mid(s) if callable(mid) else np.full_like(s,mid)
        across=np.array([0.,.5,1.]) if tag=='sweep_rubber' else np.array([0.,1.])
        d=center[:,None]+(width*np.broadcast_to(fade,s.shape))[:,None]*(across-.5)[None,:]
        v=l.P(s[:,None],d)
        v[:,:,2]=work.surface(v)+h
        u=np.broadcast_to(across,d.shape)
        uv=np.stack((u,np.broadcast_to(((s-a)/tile+rng.random())[:,None],d.shape)),axis=-1)
        m.grid(tag,v,uv)
    # The patchwork follows the existing city lanes. Race-day asphalt is
    # nearly new, with only the sweep of tyres and occasional paved joins.
    m=Mesh('road_wear_town','None','ss14_paint');ms.append(m)
    for l,a,b,mid in [(main,0.,116.,1.35),(main,148.,211.,1.47),(main,274.,421.,1.44),
                      (main,472.,605.,1.71),(main,638.,748.,1.56),
                      (ramp,bank_out,193.,1.47),(bridge,8.,457.,2.17),(runout,51.,209.,2.1)]:
        for j in [-1.,1.]:
            for lower in np.arange(a+1.,b-14.,44.):
                upper=min(b,lower+rng.uniform(27.,42.))
                offset=j*(mid+rng.uniform(-.19,.19))
                width=min(rng.uniform(2.2,2.81),2.*abs(offset)-.026)
                strip(m,l,'asphalt_weather' if j<0 else 'asphalt_wash',lower,upper,offset,width,16.8,.0037)
        if l is main or l is ramp:
            for lower in np.arange(a+10.,b-12.,39.):
                strip(m,l,'asphalt_bond',lower,min(lower+rng.uniform(7.6,13.3),b),rng.uniform(-1.26,.62),1.123,7.79,.0054)
    m=Mesh('road_wear_park','None','ss14_paint');ms.append(m)
    for l,a,b in [(main,860.,917.),(main,1014.,1065.),(river,42.,112.),(north,93.,164.),
                  (north,218.,267.),(north,282.,301.),(north,359.,501.),(ramp,40.,69.)]:
        for side in (-1,1):
            strip(m,l,'asphalt_margin',a,b,lambda s:l.edge(s,side)-side*.258,.49,8.216,.0041)
    for a,b in [(39.,133.),(187.,282.)]:
        strip(m,ring,'asphalt_bond',a,b,-2.692,1.103,9.15,.0054)
        for w in [-.774,.774]:
            strip(m,ring,'sweep_rubber',a-8.,b+6.,lambda s:.32+1.805*np.sin((s-a+6)/(b-a+12)*np.pi)**2+w,.92,5.37,.006)
        strip(m,ring,'asphalt_wash',a+11.,b-5.,-1.34,2.26,13.7,.0037)
    # Narrow racing lines around the low-speed corners where tyre slip
    # colours the top course. The islands and blocked lane remain clean.
    for l,a,b in [(main,217.,258.),(main,782.,837.),(main,924.,966.),
                  (main,981.,1008.),(main,1120.,main.L-2.),(north,318.,365.),
                  (summit,.3,summit.L-.2),(ramp,188.,225.)]:
        if l is summit:
            # A tyre band cannot be swept across the centre of a tight pivot.
            strip(m,l,'sweep_rubber',a,b,lambda s:-.414*np.exp(-((s-10.35)/2.)**2),1.674,8.76,.0047)
        else:
            strip(m,l,'sweep_rubber',a,b,lambda s:.488*np.sin(.155*(s-a)),2.36,8.76,.0047)
def towers(ms,props,work):
    # Native mobile generators and poles, with their fabric covers controlled
    # by the game's night-light manager.
    # A single native mobile light assembly carries the generator, wheels,
    # telescopic mast and head. The oval fabric cover is specific to the rally.
    from furnish import ground
    m=Mesh('park_lanterns','None','ss14_directions');ms.append(m)
    path='/'+ART+'wca/floodlight_portable.dae'
    def tower(name,xy,toward,covered=False):
        x=unit(np.array(toward,dtype=float))
        p=ground(xy,work)
        if covered:p=xyz(xy,base_z(xy))
        # Keep the diffuser below the two longitudinal beams of the bridge.
        sc=.257 if covered else .324
        props.append(shape('tower_'+name,path,p-.013*Z,orient(x),[.369,.37,sc],group=FAN))
        c=p-xyz(x,0.)*.358+(12.10*sc-.013)*Z
        # Ellipsoidal translucent textile envelope with a stitched band.
        a=np.linspace(0.,2*np.pi,17)
        r=np.stack((np.cos(a),np.sin(a),0*a),axis=-1)
        sec=np.array([[.051,-.315],[.257,-.297],[.409,-.242],[.517,-.122],
             [.538,-.016],[.536,.067],[.463,.211],[.31,.282],[.067,.316]])
        v=c+r[:,None,:]*sec[None,:,0:1]+Z*sec[None,:,1:]
        m.grid('lantern_fabric',v,smooth=True)
        m.grid('aluminium',c+.543*r[:,None,:]+Z*np.array([[[-.014],[.004]]]),smooth=True)
        m.tube('aluminium',c-.355*Z,c-.301*Z,.115,10)
        m.tube('lantern_fabric',c+.308*Z,c+.323*Z,.074,12)
    # Fixed landmarks on the roof recordings, in running order. The two
    # pairs under the bridge are also visible in the south-bank footage.
    def side(name,l,s,d):
        tower(name,l(s,d),l.N(s)*np.sign(d))
    side('descent',main,915.3,7.18)
    side('south',main,978.4,5.92)
    tower('approach',[-39.86,-97.6],[.71,.65])
    tower('court_entry',court(21.95,-20.92),[-1,0])
    tower('court_west',[-92.14,-10.23],[-1.,0])
    tower('court_north',[-82.21,85.31],[-.66,.75])
    tower('court_exit',court(21.91,18.72),[-1,0])
    tower('court_east',[15.9,56.4],[1,0])
    # Portable balloon luminaires behind the galleries and by the gates.
    # The bases stay clear of the closed course and the access paths.
    for i,(x,y,dx,dy) in enumerate([
        (-48.,-70.,.2,1.),(-73.,-83.,-.7,-.6),(-63.,-110.3,.66,-.84),
        (-52.,111.,-.2,-1.),(-16.,113.6,.4,-1.),(-49.,147.,-1.,-.45),
        (-13.1,155.7,.12,1.),(-32.2,273.7,.1,-1.),(15.,271.,.11,-1.),
        (29.,307.,1.,-.22),(-39.,308.,-.9,.4),(-18.,361.,-1.,.1),
        (46.8,368.,1.,0.),(54.,416.,1.,0.),(15.,459.,-.9,.3)]):
        tower('gallery_'+str(i),[x,y],[dx,dy])
    for name,u,v,t in [('drum_pier',-46.65,-6.89,-bd),('drum_steps',11.84,8.41,bd),
                       ('drum_north',-33.5,18.34,bn),('drum_south',-5.16,-19.54,-bn),
                       ('turn_pier',-55.27,-2.40,bd),('turn_steps',-83.76,-11.57,-bd)]:
        tower(name,br(u,v),t,abs(v)<10.)
    side('north_straight',north,190.21,6.56)
    side('ball_field',north,276.63,8.69)
    # Beyond the white kerb at the outside of the north left, just
    # right of the chevrons when approached from the baseball field.
    tower('lot',[18.95,518.72],[.33,.94])
def make(ms,props,work):
    surface(ms,work)
    towers(ms,props,work)

