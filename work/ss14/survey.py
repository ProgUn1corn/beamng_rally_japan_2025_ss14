"""Registered overview for field checks. All coordinates are estimates in the model."""
from pathlib import Path
import numpy as np
import json,shapely as sh
import xml.etree.ElementTree as ET
from site_data import geo
from stations import measure
from surfaces import stageparts,main,start,finish,bridge,ramp,summit,river,br,base_z,turn,return_hub,hub,entry,ring
from skyhall import pregrid

def light_positions():
    """Read the placed game assets and bridge bases in map projection."""
    from ohashi import lamps
    from night_scene import arch_lamps
    source=json.loads(Path('source_assembly.json').read_text())
    data=source['objects']
    points=[]
    for ob in data.values():
        shape=Path(ob.get('shapeName','')).stem
        if shape not in ('pole_light_single','floodlight_portable'):continue
        x,y,z=ob['position']
        kind='portable' if shape=='floodlight_portable' else 'fixed'
        points.append([kind,round(x,3),round(-y,3),round(z,3)])
    meshes=[]
    lamps(meshes)
    for material,verts,*_ in meshes[0].parts:
        if material=='iron':
            x,y,z=np.mean(verts,axis=0)
            points.append(['swan',round(float(x),3),round(float(-y),3),round(float(z)-.094,3)])
    arches=[]
    arch_lamps(arches)
    for material,verts,*_ in arches[0].parts:
        if material=='swan_lens':
            x,y,z=np.mean(verts,axis=0)
            points.append(['arch',round(float(x),3),round(float(-y),3),round(float(z),3)])
    for name,obj in source['environment'].items():
        if '_LGT_passage_' in name:
            x,y,z=obj['position']
            points.append(['tunnel',round(x,3),round(-y,3),round(z,3)])
    return points

def overview():
    import paving
    assembly=json.loads(Path('source_assembly.json').read_text())['objects']
    groups=['ground','deck']
    regions={k:[] for k in groups}
    # Streets and aprons are generated as quads. Dissolve the seams in
    # plan, keeping the bridge and ground projections independent.
    for part in paving.make():
        if part.group!='ss14_surface' or part.name=='road_south_promenade':continue
        k='deck' if part.name.startswith(('road_toyota_ohashi','road_stadium_exit')) else 'ground'
        for mat,v,f,n,uv in part.parts:
            poly=sh.polygons(v[f,:2])
            regions[k].extend(poly.tolist())
    blocks=json.loads(Path('block_layout.json').read_text())
    result={}
    def project(xy):
        return (xy[:,:2]*[1.,-1.]).round(3)
    for group in groups:
        area=sh.union_all(regions[group],grid_size=.001)
        parts=[]
        for p in sh.get_parts(sh.simplify(area,tolerance=.03)):
            if p.area<.5:continue
            parts.append([project(np.asarray(loop.coords)[:-1]).tolist() for loop in sh.get_rings(p) if loop.length>1.])
        bars=[[],[]]
        for name,x,y,z,a,b,c,length in blocks:
            ob=assembly['rj25_'+name]
            if (ob['__parent']=='ss14_ohashi_line')!=(group=='deck'):continue
            color=int('water_white' in ob['shapeName'])
            pt=np.array([x,y])+np.array([[-.5],[.5]])*(length-.012)*np.array([a,b])
            bars[color].append(project(pt).ravel().tolist())
        if group=='deck':assert sum(map(len,bars))>90
        result[group]=dict(area=parts,blocks=bars)
    return result

def arrival():
    p=pregrid.P(pregrid.samples(.8))
    # Continue the arrival line through the queue to the timing line.
    # The physical starting lane is offset from the street centre.
    a=np.linspace(33.,start,18)[1:]
    return np.vstack((p,main.P(a,1.49*(start-a)/(start-33.))))

def kml():
    root=ET.Element('kml',xmlns='http://www.opengis.net/kml/2.2')
    add=ET.SubElement
    doc=add(root,'Document')
    add(doc,'name').text='SS14  Toyota City SSS   2025'
    add(doc,'description').text='按日本国土地理院航拍、赛会交通管制图和车载估算。用于核对历史赛道位置。临时铺装和比赛围栏仅在活动期间使用。'
    def coords(p):
        return ' '.join(f'{lon:.8f},{lat:.8f},0' for lat,lon in [geo(*v[:2]) for v in p])
    def line(name,p,c,parent=doc):
        placemark=add(parent,'Placemark')
        add(placemark,'name').text=name
        style=add(add(placemark,'Style'),'LineStyle')
        add(style,'color').text=c
        add(style,'width').text='4'
        geom=add(placemark,'LineString')
        add(geom,'tessellate').text='1'
        add(geom,'coordinates').text=coords(p)
    pts,ds,tags,ff=measure()
    def piece(a,b):
        p=pts[(ds>=a-.001)&(ds<=b+.001)]
        use=(p[:,1]>310.)&(p[:,1]<340.)&(p[:,0]>-100.)&(p[:,0]<-75.)
        use[::3]=True
        use[-1]=True
        return p[use]
    from liaison import link,customer
    line('维修区 2 至公路汇合点',customer.P(customer.samples(.7)),'ff758921')
    line('维修区 1 至集结区  自由驾驶联络路',link.P(link.samples(1.2)),'ff758921')
    line('赛前集结区',arrival(),'ff7e7669')
    line('计时路段　经公园和桥下',piece(0.,ff-finish),'ff1840da')
    line('计时路段　丰田大桥桥面',piece(ff-finish,ff),'ff0d87c0')
    line('飞行终点后至 STOP',piece(ff,ds[-1]),'ff9e691b')
    for name,p,note in [
        ('Sky Hall 发车线',main.P(start),'车头停在过街天桥立柱中心以西约 1.4 m，距柱身西缘约 1.1 m。向东偏北起步。现场照片估算，可能相差数米。'),
        ('白浜公园入口',main.P(797.),'在堤上右转。'),
        ('南场低位左箭头',entry.P(12.),'从白色水马前左转。'),
        ('椭圆场',ring.P(93.),'绕场一周，逆时针。'),
        ('13 号桶组',br(*hub),'第一处桥下，逆时针绕一圈半。'),
        ('第二次桥下折返',br(*return_hub),'绕棋盘格桶右掉头。'),
        ('上堤坡脚',ramp.P(30.),'坡度突变。'),
        ('堤顶回头弯',summit.P(10.),'向左转上堤顶道路。'),
        ('飞行终点',bridge.P(finish,2.15),'丰田大桥中墩以东约 2 m，桥面 50 字样前约 27 m。'),
        ('STOP 控制点',bridge.P(96+372.11,2.15),'在飞行终点以东约 221 m。')]:
        item=add(doc,'Placemark')
        add(item,'name').text=name;add(item,'description').text=note
        add(add(item,'Point'),'coordinates').text=coords([p])
    # Make the transverse lines optional to keep the four driving sections
    # easy to follow on a small display. Use the same offsets as the 2D plan.
    from timing_plan import data as plans
    folder=add(doc,'Folder')
    add(folder,'name').text='计时线和现场参照物（估算）'
    add(folder,'visibility').text='0'
    for j,(endpoint,road) in enumerate(zip(plans(),[main,bridge])):
        tangent=np.array(endpoint['axis'])
        normal=np.array([-tangent[1],tangent[0]])
        def world(p):
            return np.array(endpoint['origin'])+np.array(p)@np.stack((tangent,normal))
        line('飞行终点红旗牌' if j else '发车白线',world(endpoint['mark']),'ff13d2ff',folder)
        line('中墩伸缩缝轴线' if j else '过街天桥柱中线',world(endpoint['posts']),'ffd4ca13',folder)
        if j==0:
            line('红色发车牌',world(endpoint['boards']),'ff223cd6',folder)
            line('计时传感器',world(endpoint['sensors']),'ffd4ca13',folder)
        else:
            u,v=endpoint['fifty']
            line('桥面「50」中心',world([[u,v-.76],[u,v+.76]]),'ff13d2ff',folder)
    ET.indent(root,space='  ')
    ET.ElementTree(root).write('ss14_toyota_city.kml',encoding='utf-8',xml_declaration=True)
if __name__=='__main__':
    kml()
    data=overview()
    print([(k,len(v['area']),list(map(len,v['blocks']))) for k,v in data.items()])
