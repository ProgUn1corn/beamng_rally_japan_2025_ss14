"""Build an offline location index. All local recordings remain outside the page."""
import base64, json
from urllib.parse import quote
import stations as st
from pathlib import Path
import numpy as np
from shots import q as capture
from frames import vids,driver_vids
from yahagi import limits
from skyhall import pregrid
from site_data import geo
from surfaces import bridge,main,ramp,finish,start,dist
from collections import Counter
names=['i20 N Rally1   车内','i20 N Rally1   车顶','Puma Rally1   车内','Puma Rally1   车头','GR Yaris Rally1   车内','GR Yaris Rally1   车顶','GR Yaris Rally2   车顶','GR Yaris Rally2   车侧']
groups=[(0,'起点与沿堤道路'),(7,'下堤与南场'),(12,'椭圆场'),(19,'桥下绕桶'),(25,'北场与折返'),(30,'回头弯与上堤'),(35,'大桥与终点')]
notes={
0:'Sky Hall 南侧。发车线估在过街天桥立柱中心以西约 1.4 m，仍有数米误差。点「路肩对照」查看发车线两侧的路缘。部分车载从起步后才开始。',
1:'学校围栏到头，进入较窄的右弯。对照渠边、反光柱和转弯角度。',
2:'在河堤南端向左回头。留意弯心、分隔岛和第一段上坡。',
3:'沿左侧通道直行，车道右边出现导流区。标线位置参考国土地理院航拍。',
4:'久澄桥从上方横跨。核对桥底遮挡、坡底标高和桥后减速标线。',
5:'经人行横道继续上坡，过斑马线再向右转入公园。',
6:'向右回头进入下堤路。以弯外指向牌和护栏开口为准。',
7:'对照挡墙开始的位置、路宽和下坡的结束点。过薄板缝时不应有连续跳动。',
8:'下堤后向左。挡墙末端的柏油从约 5.6 米过渡到 5.9 米，水马沿弯道延伸。',
9:'第二次向左前，路面先低一点，再抬起。位置参照几组车载和地形，高差是估算值。',
10:'核对树丛和路口。草地上的比赛通道采用单独的沥青面。',
11:'沿右边一排水马向北开。左边水马到头时，看前方低矮的左箭头，从白色水马前左转。',
12:'前方照明灯下有一块高位右箭头牌。在这里右转，逆时针绕场一周。第二次到岔口时出场。',
15:'弧线外围和内圈都是低矮的红白隔离设施。可对比内外边线和轮迹。',
16:'从南弧线向前看。回到直道后，先经过朝向另一侧的入口牌，再向右离场。',
17:'先经过入口箭头的背面，沿内侧水马继续直行，再向右出场。模型中两处路口中心相距约 42 米。',
18:'从外侧切回沿河窄路。桥墩和楼梯将从正前方出现。',
19:'从沿河窄路进入桥底。进场前路面先缓降，再向东侧楼梯抬起。',
20:'朝左进入桥底。去程和回程共用柏油场地，车内听音点进桥后进入混响区。',
21:'绕 13 号桶组一圈半。夜间可对照两侧移动灯、桶身和桥底反光。',
22:'看左边黄旗下的 13 号牌。继续绕完最后半圈，沿桥的另一侧离开。',
23:'从桥下向东加速。看地面的横坡怎样过渡到北行窄路。',
24:'左转去北场。打开「路面实测」里的「绕桶出口高差」，可对照新旧路面和国土地理院高程。',
25:'到左边的球形灯之前，北场直道有一处长起伏。再看前方的红白路桩和两处水马。',
26:'左边有红白相间的路桩。右边水马沿树丛转入停车场一侧。',
27:'左侧水马一直延伸到弯心，出弯露出草地。右边的临时灯在箭头牌外侧。',
28:'从北端折返后沿河堤向南。对照行车方向右侧堤坡和左侧球场。',
29:'两侧水马逐渐收窄。按左、右顺序通过减速弯。',
30:'第二次进入桥下，这次在西端。路面离上层桥面还有明显的高度差。',
31:'双桶位置保留。按现场照片重排观众侧水马，两者相距约 16.7 米。点「现场核对」可看当晚的草地视角。',
32:'前方是上堤坡脚。模型坡度从约 0.3% 转到 12.4%。按 1 米高程数据估算，过渡长约 3.25 m。',
33:'经过左侧 21 号牌和细横架，再向左转。对照坡顶的视野和外侧水马。',
34:'在坡顶拉手刹向左掉头，沿两排白护栏直接驶向丰田大桥。点「弯口对照」可比较岔口改动前后的俯视图。',
35:'左侧是蓝色指示牌，右侧悬臂上是倒三角停车标志。路上的停车线属于普通道路。',
36:'左转上桥。弯内有花坛和路锥，外侧由连续水马封住。花坛尺寸按画面比例估算。',
37:'丰田大桥沿左侧直行。夜间留意桥面弯杆灯、拱内灯和拱脚的暖色照明。',
38:'黄色终点预告牌在计时线前约 100 m。这张对照拍在接近预告牌的位置。',
39:'红旗牌为飞行终点。按三组车顶画面估算，在桥面「50」前约 24 至 28 m。取 27 m，右图在终点前约 6 m。',
40:'比赛计时已经结束，沿桥缓行到控制点。此段不计入赛段长度。',
41:'STOP 棚在行进方向左边，与飞行终点相距约 221 m。棚位和右侧弯杆灯的位置由车载估算。'}
def line(p):
    return [[round(float(x),2),round(float(-y),2)] for x,y,*_ in p]
def data():
    pts,ds,tags,ff=st.measure()
    t=st.clocks()
    assert len(vids)==len(names)==8 and len(tags)==len(t)==42
    files=list(vids)
    cameras=list(names)
    from road_profile import exit_comparison
    trace=exit_comparison()
    if len(driver_vids)==2:
        from driver_reference import laps
        if laps():
            from trace_match import positions
            t=np.column_stack((t,positions()))
            files.extend(driver_vids)
            cameras+=['Astral Rally2   旧版机盖','Astral Rally2   旧版车内']
    images=[];night=[]
    g=[]
    for i,item in enumerate(st.places):
        l,s,d,look,bias,title=item
        p=l.P(s,d)
        a,b=geo(*p[:2])
        for prefix,storage in [('day_',images),('night_',night)]:
            path=capture/(prefix+'%02d.jpg'%i)
            jpeg=path.read_bytes()
            assert jpeg.startswith(b'\xff\xd8') and len(jpeg)>6000,path
            storage.append(base64.b64encode(jpeg).decode())
        g.append(dict(title=title,cam=t[i].tolist(),part=sum(i>=start for start,_ in groups)-1,
            s=round(tags[i],1),xy=line([p])[0],loc=[round(a,6),round(b,6)],
            note=notes.get(i,'依据航拍和车载对齐。可以切换车辆核对弯道、路肩和障碍物的位置。')))
    path=pts[ds<=ff+1.e-6]
    post=pts[ds>=ff-1.e-6]
    b0=main.P(start,0)
    b1=bridge.P(finish,2.15)
    from survey import arrival,overview,light_positions
    a=arrival()
    under=pts[ds<=ff-finish+.001]
    # The handbrake turn can be shorter than a single two-metre interval.
    # Keep its original samples on the plan and on the distance slider.
    def fork_mask(p):
        return (p[:,1]>310.)&(p[:,1]<340.)&(p[:,0]>-100.)&(p[:,0]<-75.)
    def plan(p):
        use=fork_mask(p)
        use[::5]=True
        use[-1]=True
        return line(p[use])
    A=np.unique(np.r_[np.arange(0.,ds[-1],2.),ds[fork_mask(pts)],ff,ds[-1]].round(5))
    heights=np.interp(A,ds,pts[:,2])
    route=np.vstack([A,np.interp(A,ds,pts[:,0]),-np.interp(A,ds,pts[:,1]),heights]).T.round(3).tolist()
    r=Path('roof_markers.json')
    # Never align the previous route's movie to new photographs or timing.
    movie=json.loads(r.read_text()) if r.is_file() and Path('ss14_day_run.mp4').is_file() else {}
    run=movie.get('marks') if movie.get('tag')=='revision' else None
    if run:
        assert len(run)==len(g) and np.all(np.diff(run)>0.)
        from ramp_data import results
        tests=results(movie)
    else:
        from ramp_data import current_runs
        tests=current_runs() or None
    # Local ortho.py tiles are registered at half-metre sample centres.
    # SVG's origin is the corner, so offset the layers by half a pixel.
    ortho=[]
    for f,x,y,width,height in [('ortho.png',-400,-600,800,1200),('east_ortho.png',285,-324,435,595)]:
        if Path(f).is_file():
            from PIL import Image
            with Image.open(f) as im:assert im.size==(width*2,height*2)
            ortho.append([x-.25,y-.25,width,height,base64.b64encode(Path(f).read_bytes()).decode()])
    corners=[geo(-2048,-2048),geo(2048,2048)]
    cuesfile=Path('ramp_cues.json')
    cues=json.loads(cuesfile.read_text()) if run and cuesfile.is_file() else None
    if cues:
        assert cues['fps']==60
        assert abs(cues['game']['start']/60-run[32])<.55
    from road_profile import data as profiles
    from timing_plan import data as timing
    # Photo previews are only embedded in the local, ignored review file.
    field=[]
    pairs=[('course_8080','fit_day',1.,'白天全景','从前往后看第一排水马、棋盘格桶、回程通道和上坡。远处的楼房和山线仍用简化背景。','3/2'),
           ('course_8296','fit_tele',1.78,'坡顶长焦','用两只棋盘格桶和坡顶立柱对齐机位。桥底轮廓和左侧停车牌的高度仍有差异。','3/2'),
           ('course_8170','fit_pair',1.34,'绕桶出弯','看车从双桶左边驶出时的方向，再沿左右两边的水马看向坡脚。','3/2'),
           ('mob7481','fit_phone',1.,'手机视频帧','用双桶和上坡入口看车道方向。右侧为游戏白天画面，可看清水马和路肩。','16/9'),
           ('mob6472','fit_wide',1.,'夜间全景','先看两盏移动灯和水马的两端，再看中间的双桶。机位按三帧手机画面估算，桥梁仍为简化模型。','16/9'),
           ('mob6471','fit_lawn',1.,'观众草地','双桶中心至前排水马中心线约 16.7 m。游戏固定机位没有赛车大灯，观众未建模。','16/9'),
           ('mob6470','fit_pier',1.,'桥墩一侧','右边的灯在水马和桥墩之间。对照桥底受光、灯架和地面的亮区。','16/9')]
    for real,game,k,name,note,aspect in pairs:
        original=Path(real+'.jpg')
        shot=capture/(game+'.jpg')
        if original.is_file() and shot.is_file():
            field.append(dict(real=base64.b64encode(original.read_bytes()).decode(),
                              game=base64.b64encode(shot.read_bytes()).decode(),scale=k,
                              name=name,note=note,aspect=aspect))
    kerb={}
    for label,name in [('before','rd_00'),('left','kerb_left0'),('left2','kerb_left1'),
                       ('right','kerb_right0'),('right2','kerb_right1')]:
        pic=capture/(name+'.jpg')
        if pic.is_file():kerb[label]=base64.b64encode(pic.read_bytes()).decode()
    corner={}
    for label,name in [('top','fork_top'),('before','corner_aerial'),('after','fork_aerial'),('exit','fork_exit'),('wide','fork_wide')]:
        pic=capture/(name+'.jpg')
        if pic.is_file():corner[label]=base64.b64encode(pic.read_bytes()).decode()
    return dict(trace=trace,kerb=kerb,corner=corner,archive=Path('ss14_review_v1.html').is_file(),lamps=light_positions(),field=field,timing=timing(),profiles=profiles(),cues=cues,layers=overview(),under=plan(under),ortho=ortho,corners=corners,run=run,tests=tests,sections=groups,labels=g,images=images,night=night,cameras=cameras,files=['../../ref/'+quote(Path(f).name) for f in files],
         river=line(np.vstack([limits[:,[1,0]],limits[::-1,[2,0]]])),arrival=line(a),
         road=plan(path),post=line(np.vstack([post[::6],post[-1]])),course=route,ff=round(ff,2),start=geo(*b0[:2]),end=geo(*b1[:2]))
if __name__=='__main__':
    content=data()
    out=Path('ss14_review.html')
    src=Path('review_layout.html').read_text(encoding='utf8')
    out.write_text(src.replace('/*OFFLINE_DATA*/null',json.dumps(content,separators=(',',':'),ensure_ascii=False)),encoding='utf8')
    print(out,round(out.stat().st_size/1.e6,2),'MB',len(content['labels']),'stops',len(content['files']),'video links')

