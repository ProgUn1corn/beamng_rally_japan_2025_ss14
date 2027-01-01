"""Roadside notice boards on the bank and in the park.
The frames establish the outlines and colours. Text below is illustrative.
The rendered road and competition signage use separate, original artwork.
"""
from fabric import *
from surfaces import *
from ohashi import ellipse,slab,spacing
from directions import panel
from functools import lru_cache
# Source pixels. Leave space round each panel for the low resolution mips.
atlas=(2048,1024)
regions={'limit':(12,12,324,1012),'slow':(348,12,660,1012),
    'park':(684,12,996,1012),'caution':(1020,12,1500,332),
    'people':(1536,12,2016,332),'entry':(1020,360,2016,678),
    'river':(1020,708,2016,1012)}
def artwork():
    from PIL import Image,ImageDraw,ImageFont
    import os,subprocess
    @lru_cache(None)
    def font(s):
        return ImageFont.truetype(str(Path(os.environ['WINDIR'])/'Fonts/BIZ-UDGothicB.ttc'),s)
    red='#cf3442';blue='#134880';ink='#202434';dim='#687481';amber='#f4c315';paper='#fbfaf3';jade='#1d755f'
    image=Image.new('RGB',atlas,paper)
    for label,(a,b,c,d) in regions.items():
        w,h=c-a,d-b
        part=Image.new('RGB',(w,h),paper);g=ImageDraw.Draw(part)
        def line(y,t,size,fg=ink,x=None):
            g.text((x if x is not None else w*.5,y),t,font=font(size),anchor='mm',fill=fg)
        def box(y,z,bg):
            g.rectangle((0,y,w,z),fill=bg)
        def rim(fg,thick=9):
            g.rectangle((0,0,w-1,h-1),outline=fg,width=thick)
        if label=='limit':
            box(0,83,red);line(42,'お願い',46,paper)
            g.ellipse([38,124,274,360],outline=red,width=18)
            line(243,'徐行',76)
            line(423,'公園内',54,red)
            line(495,'歩行者優先',45)
            g.line([29,547,w-30,547],fill=dim,width=3)
            line(600,'スピードを',39)
            line(656,'落としてください',33)
            line(855,'白浜公園',40,dim)
            rim(red)
        elif label=='slow':
            g.ellipse([30,40,282,292],outline=red,width=17)
            line(168,'徐行',83)
            line(362,'この先',49,red)
            line(431,'交差点あり',43)
            box(526,831,blue)
            line(588,'左右を',50,paper);line(677,'よく見て',52,amber)
            line(761,'安全確認',50,paper)
            rim(blue)
        elif label=='park':
            box(0,112,jade);line(56,'白浜公園',54,paper)
            line(192,'園内では',49)
            line(267,'子どもに',49)
            line(342,'注意',61,red)
            for i in range(5):
                g.rectangle((42,439+i*57,270,460+i*57),fill=jade)
            box(728,794,jade)
            line(762,'歩行者に注意',38,paper)
            line(898,'SHIRAHAMA',35,jade)
            rim(jade)
        elif label=='caution':
            part.paste(amber,(0,0,w,h))
            line(92,'注 意',93)
            line(228,'急な坂道',78)
            rim(ink,12)
        elif label=='people':
            box(0,86,red);line(44,'歩行者優先',56,paper)
            line(191,'徐 行',106,red)
            rim(red,12)
        else:
            fg=jade if label=='entry' else blue
            box(0,h,fg)
            for dy in (-1,1):
                g.line([(59,h*.50+dy*57),(126,h*.50)],fill=paper,width=21)
            line(116,('白 浜 公 園' if label=='entry' else '矢 作 川'),107,paper,560)
            line(240,('Shirahama Park' if label=='entry' else 'Yahagi River'),51,paper,560)
            rim(paper,12)
        # Extend border texels to minimise colour bleeding.
        image.paste(part,(a,b))
        for src,dst in [((0,0,1,h),(a-10,b,a,d)),((w-1,0,w,h),(c,b,c+10,d)),((0,0,w,1),(a,b-10,c,b)),((0,h-1,w,h),(a,d,c,d+10))]:
            p,q,r,s=dst
            image.paste(part.crop(src).resize((r-p,s-q)),(p,q))
    image.save('notice_board.png')
    image.resize((600,300),Image.Resampling.LANCZOS).save('notice_check.png')
    subprocess.run(['../plateau/texconv.exe','-gpu','0','-f','BC7_UNORM_SRGB','-srgb','-m','0','-y','-o','.','notice_board.png'],check=True)
def billboard(m,label,c,n,width,height,side='aluminium'):
    n=unit(xyz(n[:2],0.));x=np.cross(Z,n)
    # Use the printed face as the front of the panel, with no substrate
    # facing the same way immediately behind it.
    front=c+n*.0205
    back=c-n*.0205
    l=x*width*.5
    h=Z*height*.5
    m.patch(side,back-l-h,back-l+h,back+l+h,back+l-h)
    rim=[-l-h,l-h,l+h,-l+h]
    for v,u in zip(rim,rim[1:]+rim[:1]):
        m.patch(side,back+v,back+u,front+u,front+v)
    p=front
    a,b,r,t=regions[label]
    u,v=np.meshgrid([a+2.,r-2.],[t-2.,b+2.],indexing='ij')
    tex=np.stack((u/atlas[0],1.-v/atlas[1]),axis=-1)
    verts=p+x*width*np.array([-.5,.5])[:,None,None]+Z*height*np.array([-.5,.5])[None,:,None]
    m.grid('notice',verts,tex)
    if width>.5:
        for h in [-.372,.372]:m.box('alloy',c+h*height*Z-.036*n,(width-.02)*x,-.038*n,.021*Z)
def post(m,label,p,n,w,h,top,mat='aluminium',count=1):
    x=np.cross(Z,n)
    for t in np.linspace(-.357,.357,count) if count>1 else [0.]:
        a=p+x*w*t-n*.092
        m.tube(mat,a-.348*Z,a+(top-.075)*Z,.033,8)
    billboard(m,label,p+(top-.5*h)*Z,n,w,h,mat)
def make(ms,props,work):
    work.files[ART+'notice_board.color.dds']=Path('notice_board.dds').read_bytes()
    m=Mesh('access_lane_info','None','ss14_directions');ms.append(m)
    def verge(s,sign,extra):
        p=ramp.P(s,ramp.edge(s,sign)+sign*extra)
        p[2]=min(p[2]+.038,work.surface(p))
        return p
    def front(s,side,amount):
        return xyz(unit(-ramp.T(s)-side*ramp.N(s)*amount),0.)
    post(m,'people',verge(27.84,1,.384),front(27.8,1,.21),.408,.272,1.088,'porcelain')
    post(m,'caution',verge(28.84,1,.482),front(28.85,1,.09),.477,.318,1.548,'porcelain')
    from bank_corner import arch
    for s,label,angle,tone in [(68.41,'limit',1.07,'red_sign'),(69.95,'slow',1.07,'blue_sign'),(73.82,'park',1.44,'alloy')]:
        post(m,label,verge(s,-1,.78),front(s,-1,angle),.691,2.215,2.312,tone,2)
    # Slim green and white guides visible in front of the poles.
    for s,side,d in [(71.01,-1,.447),(73.39,1,.329)]:
        a=verge(s,side,d)
        m.tube('porcelain',a-.187*Z,a+1.78*Z,.068)
        for h in [.177,.645,1.124,1.593]:m.tube('green_rail',a+(h-.15)*Z,a+(h+.127)*Z,.071)
        for h in [.381,1.432]:m.tube('reflector',a+h*Z,a+(h+.047)*Z,.075)
        m.box('porcelain',a+1.79*Z,[.119,0,0],[0,.119,0],.045*Z)
    # The narrow inner grass nose has the green guide and the first
    # white post. The old transverse gate would obstruct this opening.
    post(m,'entry',verge(73.36,-1,2.12),front(73.36,-1,.626),1.174,.378,1.83,'aluminium',2)
    # The spectator photographs resolve the two slim uprights separately
    # from the green guides. The cross rail is about one clear width high.
    from directions import stroke
    a=verge(arch,1,.149);b=verge(arch,-1,.149)
    f=xyz(ramp.T(arch),0.);r=xyz(-ramp.N(arch),0.)
    top=(a[2]+b[2])*.5+4.68
    for base,side in ((a,-1),(b,1)):
        tip=base.copy();tip[2]=top
        m.tube('iron',base-.26*Z,tip+.036*Z,.031,8)
        m.tube('alloy',tip-.172*Z,tip+.052*Z,.046,8)
        m.tube('alloy',base-.107*Z,base+.174*Z,.082,8)
        for h in (.94,2.78):
            m.tube('reflector',base+h*Z,base+(h+.041)*Z,.034,8)
        foot=base+side*.601*r-.93*f-.063*Z
        m.tube('alloy',foot-.112*Z,base+2.74*Z,.021,6)
    bar=(a+b)*.5;bar[2]=top
    m.tube('iron',bar-r*2.84,bar+r*2.84,.028,8)
    # Folding A-frame on the left bank. Point 21 sits below the chevrons.
    o=verge(69.42,1,1.04)
    for d in (-.36,.36):
        for k in (-1.,1.):
            m.beam('porcelain',o+r*d+f*k*.341-.077*Z,o+r*d+f*k*.022+1.13*Z,.044,.045)
    for k in (-1.,1.):
        m.beam('porcelain',o-r*.46+f*k*.208+.431*Z,o+r*.46+f*k*.208+.431*Z,.049,.067)
    c=o+1.131*Z
    m.box('white_sign',c,r*.976,f*.049,.146*Z)
    for v in (-.32,0,.32):
        x=c+r*v-f*.028
        panel(m,'red_sign',x,unit(r+.45*Z),unit(Z-.45*r),.116,.132)
    c=o+.651*r+.753*Z
    m.tube('blue_sign',c-.968*Z,c+.297*Z,.022,7)
    m.box('white_sign',c,.302*r,.035*f,.337*Z)
    panel(m,'rubber',c-.019*f,r,Z,.271,.297)
    for u,path in [(-.061,[(-.043,.061),(-.024,.087),(.027,.087),(.043,.061),(.035,.027),(-.043,-.078),(.044,-.078)]),
                   (.064,[(-.032,.037),(.011,.084),(.011,-.079)])]:
        stroke(m,'white_sign',c-.022*f+r*u,r,Z,path,.024)
    m.grid('flag_yellow',[[c+.185*Z,c+.304*Z],[c+.132*r+.237*Z,c+.132*r+.25*Z]])
    # Asphalt work joint at the bottom, flush kerb joints along the flank.
    for side in (-1,1):
        for s in np.arange(30.9,73.9,2.55):
            a=np.array([s-.008,s+.008])[:,None]
            xy=ramp(a,ramp.edge(a,side)+side*np.array([[.015,.226]]))
            z=work.surface(xy,ramp.Z(a))
            m.grid('seam',xyz(xy,z+.0046),reverse=side<0)
if __name__=='__main__':artwork()
