from pathlib import Path
from PIL import Image,ImageDraw
import sys
q=Path('../../../../../../temp/ss14_qa/current/screenshots')
def get(names=None,w=760,out='game_',cols=0):
    pic=[];files=[]
    for name in (names or sorted(p.stem for p in q.glob('ss_*.jpg'))):
        f=q/(name+'.jpg')
        if not f.is_file():continue
        img=Image.open(f)
        if img.getextrema()[0][1]<5:print(name,'empty');continue
        img.thumbnail((w,w));pic.append(img);files.append(f.stem)
        if cols==0:img.save(out+f.name,quality=94)
    if cols and len(pic):
        h=pic[0].height+18
        grid=Image.new('RGB',(w*cols,((len(pic)+cols-1)//cols)*h),'black')
        draw=ImageDraw.Draw(grid)
        for i,(img,fn) in enumerate(zip(pic,files)):
            x=(i%cols)*w;y=(i//cols)*h
            grid.paste(img,(x,y+17));draw.text((x+3,y+1),fn)
        grid.save(out+'.jpg',quality=91)
if __name__=='__main__':get(sys.argv[1:])
