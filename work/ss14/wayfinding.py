"""Original venue and temporary event type panels. One mipmapped atlas."""
from fabric import *
import os
paper='#f6f6ef';ink='#10233a';cherry='#cc2934';sea='#00677c'
# Graphic name, background, English text, Japanese line, accent.
signs=[
 ('hall','#31535e','SKY HALL TOYOTA','スカイホール豊田','#8ac7c3'),
 ('sub','#48616a','SUB HALL','サブホール','#b5c9b6'),
 ('arena','#28364a','TOYOTA STADIUM','豊田スタジアム','#cd4744'),
 ('regroup',ink,'REGROUP  OUT','リグループ出口',cherry),
 ('checkin',ink,'REGROUP  IN','リグループ入口',cherry),
 ('one',ink,'SERVICE PARK  1','サービスパーク  1     東駐車場',cherry),
 ('two',ink,'SERVICE PARK  2','サービスパーク  2     南駐車場','#0087ad'),
 ('three',ink,'SERVICE PARK  3','サービスパーク  3','#00a481'),
 ('gr','#181b23','TOYOTA   GAZOO   Racing','WORLD RALLY TEAM','#eb2c38'),
 ('hyundai','#11274e','HYUNDAI  MOTORSPORT','WORLD RALLY TEAM','#fa5828'),
 ('ford','#1b458a','M-SPORT   FORD','WORLD RALLY TEAM','#86c7e1'),
 ('assist','#166970','RALLY   SERVICE','WRC2     CUSTOMER RACING','#94d298'),
 ('japan','#18253e','RALLY JAPAN  2025','TOYOTA CITY      6 - 9 NOVEMBER',cherry),
 ('tc14','#20587c','TC 14','TOYOTA CITY  SSS','#f0b934'),
 ('entry','#12496b','SERVICE  IN','競技車両入口','#ffcb32'),
 ('exit','#174e77','SERVICE  OUT','競技車両出口','#e53442')]
def bounds(k):
    ix=next(i for i,x in enumerate(signs) if x[0]==k)
    x=1024*(ix%2);y=256*(ix//2)
    return x+12,y+9,x+1012,y+247
def generate():
    from PIL import Image,ImageDraw,ImageFont
    import subprocess
    a=Image.new('RGB',(2048,2048),ink)
    d=ImageDraw.Draw(a)
    def label(text,sz,x,y,w,secondary=False):
        font=Path(os.environ['WINDIR'])/'Fonts'/('BIZ-UDGothicB.ttc' if any(ord(t)>128 for t in text) else 'arialbd.ttf')
        f=ImageFont.truetype(str(font),sz)
        size=d.textlength(text,font=f)
        if size>w:f=ImageFont.truetype(str(font),int(sz*w/size))
        d.text((x,y),text,fill=paper,anchor='mm',font=f)
    for k,bg,en,ja,tint in signs:
        x,y,e,f=bounds(k)
        d.rectangle([x-12,y-9,e+11,f+8],fill=bg)
        d.rectangle((x-12,y-9,x+24,f+8),fill=tint)
        if k in ('gr','ford','hyundai','assist'):
            d.polygon([(x+31,f+8),(x+121,y-9),(x+154,y-9),(x+65,f+8)],fill=tint)
            label(en,90,x+565,y+86,783)
            label(ja,38,x+565,y+177,773)
        else:
            label(en,103,x+515,y+87,900)
            d.rectangle([x+97,y+147,e-73,y+151],fill=tint)
            label(ja,43,x+516,y+190,847,True)
    fn=Path('wayfinding.png')
    a.save(fn)
    subprocess.run(['../plateau/texconv.exe','-nogpu','-f','BC7_UNORM_SRGB','-srgb','-m','0','-y','-o','.',str(fn)],check=True)
def board(m,k,p,normal,w,h,frame='alloy'):
    n=unit(xyz(np.asarray(normal)[:2],0.));u=np.cross(Z,n)
    m.box(frame,p,u*(w+.074),-n*.074,Z*(h+.07))
    x,y,a,b=bounds(k)
    r,s=np.meshgrid([x+2.,a-2.],[b-2.,y+2.],indexing='ij')
    uv=np.stack([r/2048.,1.-s/2048.],axis=-1)
    q=p+.044*n+w*u*np.array([-.5,.5])[:,None,None]+h*Z*np.array([-.5,.5])[None,:,None]
    m.grid('venue_letters',q,uv)
def overhead(m,k,p,n,w=5.62,h=1.29,bottom=3.51):
    normal=unit(xyz(np.asarray(n)[:2],0.))
    t=np.cross(Z,normal)
    for s in (-1,1):
        c=p+t*(w*.5-.143)*s-normal*.146
        m.box('iron',c+Z*(bottom+h)*.5,t*.142,-normal*.18,Z*(bottom+h+.26))
        m.box('rubber',c+.107*Z,t*.61,-normal*.77,Z*.24)
        m.box('stake',c+.608*Z,t*.154,-normal*.195,Z*.425)
    board(m,k,p+(bottom+.5*h)*Z,normal,w,h,'iron')
if __name__=='__main__':generate()
