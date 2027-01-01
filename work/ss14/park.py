"""Shirahama Park paving, paths and sports grounds from the GSI orthophoto.
Use the terrain layers for the infield. Never lay overlapping mesh slabs on the road.
"""
from surfaces import *
import cv2 as cv
def mark_fields(X,Y,U,V,D,ground,layers,source,sm):
    # Colours here use BGR, the same order as the native terrain texture.
    cu=X+55-.054*(Y-28)
    cvv=Y-28.
    xy=np.stack((X,Y),axis=-1)
    def patch(mask,kind,color,relief=.0,site=None,blend=1.):
        mask=mask&(D>1.65)
        if not mask.any():return
        layers[mask]=kind
        source[mask]=(1-blend)*source[mask]+blend*(np.asarray(color)+sm[mask,None])
        if site is not None:
            w=relief*smooth((D[mask]-2)/4.)
            ground[mask]=ground[mask]*(1-w)+site[mask]*w
    def rectangle(x,y,w,h):
        return (abs(cu-x)<w*.5)&(abs(cvv-y)<h*.5)
    def stripe(points,width,kind=7,color=(141,148,149)):
        a=np.zeros_like(layers,dtype=np.uint8)
        pts=np.round(np.array(points)-[X.min(),Y.min()]).astype(np.int32)
        cv.polylines(a,[pts],False,1,width)
        patch(a>0,kind,color)
    # Sky Hall surroundings. Only the uncovered islands and footpaths are
    # written to the terrain. Asphalt and parking paint use separate quads.
    from skyhall import local
    mask=(X>-351)&(X<-142)&(Y>-476)&(Y<-320)
    u,v=np.moveaxis(local(xy),-1,0)
    patch(mask&(u>-78.)&(u<21.)&(v>35.4)&(v<74.),7,(141,151,166))
    patch(mask&(u>24.)&(u<92.)&(v>22.)&(v<42.),7,(123,128,124))
    patch(mask&(abs(u-95.)<7.6)&(v>13.),5,(99,101,104))
    patch(mask&(u>-77.)&(u<-7.3)&(v>35.54)&(v<41.4),9,(59,87,75))
    patch(mask&(u>4.51)&(u<22.2)&(v>=-37.9)&(v<24.2),9,(54,92,80))
    patch(mask&(u>20.8)&(u<110.)&(v>=-40.8)&(v<-14.)&(Y<-430.),9,(54,92,80))
    patch(mask&(u>-79.14)&(u<-6.)&(v<-39.)&(v> -44.7+.265*u),9,(55,92,76))
    stripe([(-262.,-366.),(-258.,-360.),(-256.,-344.)],2,7,(137,149,167))
    stripe([(-269.,-450.),(-264.,-438.),(-262.,-426.)],2,7)
    # Sixteen gateball courts. The competition access cross-over masks
    # parts of the eastern row of courts on rally day.
    field=oval_z(xy)
    mask=(cu**2+np.maximum(abs(cvv)-27,0)**2<27.5**2)
    patch(mask,6,(137,154,160),.78,field)
    patch(rectangle(45.8,-22,27.,178.),6,(136,150,156))
    for i,(x,y) in enumerate([(0,-40.),(0,40.)]+[(x,y) for x in (-11.8,11.8) for y in (-20.6,0,20.6)]+[(45.7,52-20.5*k) for k in range(8)]):
        sz=20.4 if x==0 else 20.8
        shade=6 if x>20 or x<0 else 9
        patch(rectangle(x,y,sz+1.,17.98),7,(132,140,142))
        patch(rectangle(x,y,sz,16.9),shade,(110,125,119) if i%3 else (122,137,128))
        patch(rectangle(x,y,sz-.94,15.98),shade,(99+(i*17)%20,121+(i*13)%17,114+(i*11)%16))
    # Keep the broad bare-earth baseball fields clear of MapNG grass.
    v=unit([.323,1]);n=left(v)
    x,y=(xy-[10,388])@n,(xy-[10,388])@v
    base=np.hypot(np.maximum(abs(x)-33.5,0),np.maximum(abs(y)-74,0))
    patch((base<10.1),8,(88,127,137))
    patch((base<8.4),6,(128,161,177))
    patch((abs(x)>33.0)&(abs(x)<33.8)&(abs(y)<71.),6,(154,177,185))
    # Jogging paths, spectator walkways and park maintenance roads.
    stripe([(-99,-150),(-96,-131),(-97,-89),(-98,-37),(-94,2),(-92,54),(-88,97)],3)
    stripe([(-127,3),(-88,3)],3)
    stripe([(-96,-32),(-86,-31),(-37,-34),(25,-36)],2,6,(94,114,121))
    # The twin ramp and stair flights are separate graded meshes.
    stripe([(-88,96),(-86,112),(-86,116)],3)
    stripe([(2,74),(1,97),(6,166),(11,183),(13,211)],3)
    stripe([(-54,343),(-84,340),(-94,342)],4)
    stripe([(15,510),(38,560)],4)
    stripe([(9,509),(-40,402),(-66,353),(-77,345)],2)
    stripe([(-96,341),(-68,342),(-54,341)],3)
    stripe([(29,517),(79,499),(87,484)],3)
    # Paved bays beside the abutments and above the northern hairpin.
    patch((U>-70)&(U<1)&(V>35.5)&(V<41),5,(90,91,94))
    patch((U>-73)&(U<1)&(V>15.6)&(V<36)&(D>0),5,(90,91,94))
    # Stabilise the paved gore at the secondary bridge approach. The
    # pedestrian bridge in front of the stadium spans the recessed carriageway.
    pad=(U>-84.7)&(U<-66.6)&(V>30.)&(V<48.-.62*abs(U+75.))
    patch(pad,5,(91,92,94),.86,base_z(xy))
    o=runout(116.3)
    e=(xy-o)@runout.T(116.3)
    f=(xy-o)@runout.N(116.3)
    # Meet the concrete terrace within 4 cm at its ends. Blend into the
    # adjoining slopes, never across the roadway itself.
    w=smooth((21.6-abs(e))/9.)*smooth((36.-abs(f+.8))/9.2)*smooth((abs(f)-6.2)/2.2)
    w*=smooth((D-1.)/2.1)
    ground+=w*(17.39-ground)
    patch((abs(e)<13.6)&(abs(f+.8)<29.),7,(125,133,137))
    patch((abs(e+14)<80)&(abs(f-.0008*e**2)<9.4),7,(108,119,121))
    # The public ring road now continues across the old STOP terrain seam.
    a,b=(xy-[45,533])@unit([.419,1]),(xy-[45,533])@unit([-1,.419])
    patch((abs(b)<19)&(a>-14)&(a<30),5,(100,101,102))
    patch((X>-99)&(X<-35)&(Y<-149)&(Y>-168),6,(137,152,166))
    from crossroads import elevation
    # Carry the slope across the end of the south side road.
    mask=(abs(V+106.)<9.)&(abs(U+115.97)<7.6)
    w=smooth((V[mask]+115.)/7)*smooth((-V[mask]-100.)/4.)*smooth((7.5-abs(U[mask]+115.97))/2.3)
    ground[mask]+=w*(elevation(U[mask],106.)-.00172-ground[mask])
    patch((abs(U+115.97)<3.4)&(V<-105.7)&(V>-114.),5,(95,95,97))
    # A discontinuous gravel verge, pale and narrow on the right of the climb.
    stripe([(-76,279),(-76.7,283),(-79,293),(-79.3,313),(-79.8,327)],2,6,(100,120,121))

