from pathlib import Path
import math,numpy as np,cv2 as cv,json,urllib.request,time,concurrent.futures
from urllib.error import HTTPError
b=json.loads(Path('../mapng/scratch/areas/toyota_4k/meta.json').read_text())['bounds']
x0,x1,y0,y1=-400,400,-600,600
def pix(x,y,z=18):
    lon=b['west']+(x+2048)*(b['east']-b['west'])/4096
    lat=b['south']+(y+2048)*(b['north']-b['south'])/4096
    return ((lon+180)/360*256*(1<<z)-0.5,(1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)*128*(1<<z)-0.5)
def make(z=18):
    d=Path('gsi');d.mkdir(exist_ok=True)
    u,v=pix(np.arange(x0,x1,0.5),np.arange(y1,y0,-0.5),z)
    a,b=int(u.min()//256),int(v.min()//256)
    w,h=int(u.max()//256)-a+1,int(v.max()//256)-b+1
    img=np.zeros((h*256,w*256,3),np.uint8)
    def fetch(ij):
        i,j=ij;f=d/f'{z}_{a+i}_{b+j}.jpg'
        for k in range(3):
            try:
                if not f.exists():
                    url=f'https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{a+i}/{b+j}.jpg'
                    with urllib.request.urlopen(url,timeout=12) as r:data=r.read()
                    f.write_bytes(data);time.sleep(.3)
                img[j*256:(j+1)*256,i*256:(i+1)*256]=cv.imread(str(f))
                return 1
            except HTTPError as e:
                if e.code==404:return 0
                if k==2:print(str(e));return 0
            except Exception as e:
                if k==2:print(str(e));return 0
            time.sleep(1)
    if not fetch((2,4)):print('No data',z);return False
    with concurrent.futures.ThreadPoolExecutor(3) as ex:print('GSI',z,sum(ex.map(fetch,[(i,j) for i in range(w) for j in range(h)])),w*h)
    X,Y=np.meshgrid(np.float32(u-256*a),np.float32(v-256*b))
    p=cv.remap(img,X,Y,cv.INTER_CUBIC)
    cv.imwrite('ortho.png',p)
    cv.imwrite('ortho_small.jpg',cv.resize(p,(800,1200)))
    return True
if __name__=='__main__':make() or make(17)
