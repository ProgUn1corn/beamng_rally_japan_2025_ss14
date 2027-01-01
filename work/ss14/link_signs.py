"""Temporary wayfinding on the free-roam service connection.
The Japanese and English destination share one mipmapped type sheet.
"""
from fabric import *
import os
from wayfinding import paper,ink,cherry

labels=('right','left','ahead','road')
def draw():
    from PIL import Image,ImageFont,ImageDraw
    import subprocess
    img=Image.new('RGB',(1024,1024),ink)
    d=ImageDraw.Draw(img)
    folder=Path(os.environ['WINDIR'])/'Fonts'
    def line(text,x,y,sz,colour=paper,japanese=False):
        font=ImageFont.truetype(str(folder/('BIZ-UDGothicB.ttc' if japanese else 'arialbd.ttf')),sz)
        d.text((x,y),text,fill=colour,font=font,anchor='mm')
    for j,direction in enumerate(labels):
        y=256*j
        if direction=='road':
            d.rectangle((0,y,1024,y+256),fill='#164590')
            d.rounded_rectangle((17,y+14,1007,y+242),radius=19,outline=paper,width=5)
            # Rounded triangular national highway shield and venue name.
            vertices=[(72,y+55),(257,y+55),(237,y+128),(174,y+210),(155,y+210),(91,y+128),(72,y+55)]
            d.line(vertices,paper,width=6,joint='curve')
            line('301',164,y+105,58)
            line('久澄橋',603,y+83,80,japanese=True)
            line('Kuzumi Bridge',604,y+177,62)
            continue
        d.rectangle((0,y+8,1024,y+248),fill=ink)
        x=130 if direction!='right' else 894
        c=625 if direction!='right' else 365
        d.rounded_rectangle((14,y+12,1010,y+244),radius=14,outline=paper,width=5)
        d.rounded_rectangle((x-99,y+29,x+99,y+227),radius=11,fill=cherry)
        arrow=np.array([[-78,-18],[6,-18],[-23,-50],[2,-75],[79,0],[2,75],[-23,50],[6,18],[-78,18]])
        if direction=='left':arrow[:,0]*=-1
        if direction=='ahead':arrow=arrow[:,[1,0]]*[1,-1]
        d.polygon([tuple(v) for v in arrow+[x,y+128]],fill=paper)
        line('REGROUP',c,y+89,117)
        line('スカイホール豊田',c,y+186,54,'#d1edf6',True)
        for offset in [-299.,299.]:
            d.rectangle((c+offset-40,y+183,c+offset+40,y+190),fill='#76bdc8')
    img.save('link_signs.png')
    subprocess.run(['../plateau/texconv.exe','-nogpu','-f','BC7_UNORM_SRGB','-srgb','-m','0',
                    '-y','-o','.','link_signs.png'],check=True)

def panel(m,key,p,normal,width=2.66,base=1.36):
    n=unit(xyz(normal[:2],0.));u=np.cross(Z,n)
    h=width*.252
    v=p+Z*(base+h*.5)
    m.box('iron',v,width*u,-.051*n,(h+.025)*Z)
    for s in [-1.,1.]:
        post=p+u*(s*width*.344)-.071*n
        m.box('alloy',post+Z*(.46*(base+h)-.113),u*.061,-n*.068,Z*(.92*(base+h)+.32))
        m.box('rubber',post+.049*Z,u*.259,-.45*n,.146*Z)
        m.box('reflector',post+.74*Z,u*.065,-.078*n,Z*.115)
    iy=labels.index(key)*256
    x,y=np.meshgrid([10.,1014.],[iy+247.,iy+9.],indexing='ij')
    uv=np.stack([x/1024.,1.-y/1024.],axis=-1)
    q=v+n*.031+width*u*np.array([-.5,.5])[:,None,None]+h*Z*np.array([-.5,.5])[None,:,None]
    m.grid('link_print',q,uv)

if __name__=='__main__':draw()

