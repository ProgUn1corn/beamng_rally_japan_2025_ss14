"""Survey the camera view from the spectator grass. Pixel observations use
small local previews, independent of the player's game camera settings."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from surfaces import br,return_hub,base_z,ramp,bd,bn,inv

def points():
    p=br(*return_hub)
    z=base_z(p)
    drums=[[*p,z+.823], [*(p-.59*bd),z+.823], [*(p+.59*bd),z+.823]]
    from bank_corner import arch
    posts=[ramp.P(arch,ramp.edge(arch,s)+s*.149) for s in [1,-1]]
    stop=ramp.P(126.5,ramp.edge(126.5,1)+.56)+[0.,0.,2.478]
    return np.array(drums+posts+[p+[0,0,4.68] for p in posts]+[stop])

def project(v,w,h):
    x,y,z,a,b,f=v
    f=h*.5/np.tan(np.deg2rad(.5*f))
    look=np.array([np.sin(a)*np.cos(b),np.cos(a)*np.cos(b),np.sin(b)])
    side=np.array([np.cos(a),-np.sin(a),0.])
    up=np.cross(side,look)
    d=points()-[x,y,z]
    return np.stack([w/2+f*(d@side)/(d@look),h/2-f*(d@up)/(d@look)],-1)

def solve(name,w,h,target,guess,weights,scale=1.):
    target=np.array(target)
    v0=np.array(guess)
    # The foreground barrier is much closer than the portal, so it
    # constrains camera height separately from optical tilt. Compare the
    # moulded top edge, not the taller interlocking connector.
    tops={'fit_day':455.,'fit_pair':582.,'fit_tele':751.}
    def errors(v):
        residual=(project(v,w,h)-target)*np.array(weights)[:,None]
        prior=(v-v0)/[.95,1.3,.32,.1,.1,.71]
        e=[]
        if name in tops:
            x,y,z,a,b,f=v
            forward=np.array([np.sin(a),np.cos(a)])
            distance=(-14.49-inv(np.array([x,y]))[1])/(forward@bn)
            p=np.array([x,y])+distance*forward
            dz=base_z(p)+.744-z
            yy=h*.5-h*.5/np.tan(np.deg2rad(f*.5))*np.tan(np.arctan2(dz,distance)-b)
            e=[1.47*(yy-tops[name]*w/1250.)]
        return np.r_[residual.ravel(),prior,e]
    v=least_squares(errors,v0,bounds=([-69.,170.,13.21,-.38,-.13,4.6],[-59.,184.,14.57,.06,.2,30.]),loss='soft_l1',f_scale=5.).x
    print(name,np.round(v,4),np.round(project(v,w,h),1).tolist())
    x,y,z,a,b,f=v
    aim=[x+145*np.sin(a),y+145*np.cos(a),z+145*np.tan(b)]
    render=2*np.rad2deg(np.arctan(scale*np.tan(np.deg2rad(f*.5))))
    return [name,*np.round(v[:3],6),*np.round(aim,6),round(render,6),5 if scale>1 else 4]

def shots():
    # Lid centre and ends, frame bases and tips, stop sign.
    return [
      solve('fit_day',650,433,[[193,218],[174,218],[213,218],[211,161],[252,161],[210,116],[254,116],[132,138]],[-64.5,178.,13.75,-.055,-.017,17.22],[2,.9,.9,.85,.85,1,1,.65]),
      solve('fit_tele',650,433,[[284,323],[231,323],[337,323],[329,163],[443,163],[329,49],[443,49],[134,102]],[-64.,175.,13.92,-.137,.007,6.68],[2,1,1,1,1,1,1,.58],1.78),
      solve('fit_pair',650,433,[[415,254],[376,254],[453,254],[423,134],[517,134],[0,0],[0,0],[285,96]],[-65.,175.,13.82,-.172,-.004,9.06],[2,1,1,1,1,0,0,.9],1.34),
      solve('fit_phone',850,478,[[475,248],[449,248],[500,248],[499,166],[554,166],[0,0],[0,0],[403,136]],[-64.,177.,13.67,-.163,-.013,15.5],[2,1,1,1,1,0,0,.9])]
def setup():
    import shutil
    from zipfile import ZipFile
    q=Path('../../../../../../temp/ss14_qa/current')
    lights=[]
    cfg=shots()
    with ZipFile(q/'mods/toyota_city_4k.zip') as z:
        for name in z.namelist():
            if 'ss14_' not in name or not name.endswith('items.level.json'):continue
            for line in z.read(name).splitlines():
                row=json.loads(line)
                if Path(row.get('shapeName','')).stem not in ('pole_light_single','floodlight_portable','rj25_ohashi_swan_necks','rj25_park_lanterns'):continue
                oid=row['name']
                lights.append([oid,*row['position']])
                if oid in ('rj25_ohashi_swan_necks','rj25_park_lanterns'):continue
                x,y,z0=row['position']
                tx,ty=row['rotationMatrix'][:2]
                vx,vy=tx*5.-2.6*ty,ty*5.+2.6*tx
                cfg.append(['pole_'+oid[5:],x+vx,y+vy,z0+1.4,x,y,z0+1.33,67.,1])
    assert len(lights)==55 and any(item[0].endswith('swan_necks') for item in lights)
    cfg+=[
     ['field_line',-70.71,186.,13.7,-71.,214.55,12.93,17.65,3],
     ['field_overhead',-70.3,195.5,16.41,-72.4,217.,11.78,68.,3],
     ['field_entry',-48.8,201.1,13.7,-9.1,208.,12.4,50.5,3],
     ['field_chute',-83.2,307.9,15.67,-74.1,209.,12.4,20.7,3],
     ['field_pan',-64.352,177.6,14.1,-90.1,316.,19.11,31.8,4]]
    (q/'qa_views.json').write_text(json.dumps(dict(fixtures=lights,views=cfg)))
    shutil.copyfile('ss14qa.lua',q/'lua/ge/extensions/ss14qa.lua')
    print('Local camera views',len(cfg),'light assemblies',len(lights))

if __name__=='__main__':
    setup()


