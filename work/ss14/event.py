"""SS14 temporary layout. See ref, i20 roof 00:29, 00:46, 01:15, 01:53, 02:07."""
from water import *
from furnish import CONTROL,place,marker,cone
from ohashi import ellipse
def south(w):
    w.xy('close_south',[(-60.78,-551.97),(-56.54,-550.62),(-53.33,-549.48)],15.99,'levee')
    w.xy('close_fork',[(-103.62,-322.62),(-96.43,-324.16)],16.26,'levee')
    w.xy('close_t',[(-135.04,1.26),(-126.96,2.11),(-123.,1.49)],16.55,'levee')
    w.line('t_outside',main,780.,791.5,-1,'levee',.29)
    w.line('t_return',main,817.,827.,1,'levee',.345,first=1)
    w.line('gate_apron',main,833.5,846.3,1,'levee',.375)
    w.line('gate_west',main,835.82,843.32,-1,'levee',.55,first=1)
    w.across('gate_turn',main,843.35,-2.57,846.5,-2.2)
    w.line('drop_chute',main,857.1,860.,1)
    w.line('drop_chute_w',main,871.5,874.28,-1)
    w.line('drop_bend',main,897.1,899.8,-1)
    # Retain the road width right through the foot of the descent.
    # The outside wall starts where the concrete revetment ends.
    w.line('south_outer',main,940.0,1010.13,-1,setback=.254)
    w.line('south_inner',main,939.84,1009.4,1,setback=.252,first=1)
    w.line('back_kink',main,1035.74,1074.,1,setback=.285)
    # i20 roof 43.35 to 46.46, Yaris roof 42.60 to 45.60.
    # The left row begins just before the left turn. The low arrow is
    # on the far apron, separate from the end of the white block.
    w.line('back_merge',main,1072.,main.L,-1,setback=lambda s:np.interp(s,[1072,1086,1110,1130,1153,1167],[.3,.47,.488,.53,.42,.34]))
    w.line('first_gate',main,1152.44,main.L,1,setback=.35)
def courts(w):
    w.line('oval_inner',ring,0.,ring.L,1,'courts',.372)
    w.line('oval_outer_top',ring,41.92,56.26,-1,'courts',.336,first=1)
    w.line('oval_outer_west',ring,116.5,189.92,-1,'courts',.316)
    w.line('oval_outer_bottom',ring,244.33,277.43,-1,'courts',.33,first=1)
    # The back of the arrow passes on the left well before the exit.
    # Reopen the two parallel streets onto the east straight 42 m apart.
    w.court('oval_in_l',[(54.844,-31.7762),(54.55,-28.88),(53.63,-26.73),(51.12,-25.45),(37.11,-25.21),(35.26,-26.03),(34.4,-28.54),(34.21,-31.22)])
    w.court('oval_in_r',[(55.73,-16.86),(41.37,-16.86),(38.61,-15.78),(36.02,-12.72)],first=1)
    w.court('oval_divider',[(36.02,-12.72),(34.53,-9.56),(34.45,10.35),(35.37,13.42),(37.98,15.86),(41.33,16.75),(54.35,16.78),(58.99,17.96),(62.56,21.22),(63.19,24.82),(63.1831,31.7748)])
    w.court('oval_gate_close',[(63.1661,-32.2243),(63.15,-21.33),(63.16,-16.44),(62.22,-14.28),(62.08,12.96),(60.96,15.87),(58.99,17.96)])
    w.court('oval_out_l',[(34.32,29.96),(34.64,27.39),(36.83,25.15),(50.46,25.24),(53.48,26.43),(54.67,28.74),(54.8139,32.2254)])
    w.line('riverside_east',river,0,river.L,-1,'courts',.323)
    w.line('riverside_west',river,0,10.8,1,'courts',.32,first=1)
    w.line('riverside_entry',river,river.L-8.89,river.L,1,'courts',.31)
def quay(w):
    # Facing north, turn between the stairs, circle the yellow barrels,
    # use the same span to head east, then leave on the riverside track.
    # Open floor between the twin piers. Barriers wrap behind the
    # columns, leaving both directions of travel on the same plaza.
    w.uv('arch_south',[(22.65,-17.),(20.22,-12.81),(15.66,-11.9),(10.55,-12.45),(6.28,-12.43),(-1.28,-14.87),(-10.74,-16.11),(-25.2,-16.35),(-36.4,-14.39),(-42.3,-10.76),(-45.68,-5.41),(-45.38,5.81),(-43.26,11.36),(-37.96,15.82),(-27.76,17.14),(-14.6,17.24),(-7.97,16.48),(-1.24,14.26),(5.15,12.91),(10.53,12.58),(19.45,12.61),(26.75,13.43),(30.52,15.22),(33.76,17.95)])
    w.uv('arch_east',[(31.36,-16.97),(34.15,-12.20),(40.23,-9.18),(43.74,-5.02),(44.97,1.62),(44.82,9.75),(42.20,17.95)],first=1)
    w.line('riverside_north',north,0.,191.6,-1,'north',.291,first=1)
    w.line('riverside_exit',north,0.,17.25,1,'north',.33)
    w.line('reeds_kink',north,210.31,214.57,1,'north',.368)
    w.line('reeds_kink_l',north,217.6,219.85,-1,'north',.282,first=1)
    w.line('reeds_curve',north,234.06,285.52,-1,'north',.273)
    # The Puma front lens still passes a red/white row at turn-in, then
    # sees grass just after the apex (102.2-103.2 s). Leave its exit open.
    w.line('north_guard',north,316.08,339.73,1,'north',.314)
    w.line('north_l',north,333.96,356.11,-1,'north',.229)
    w.line('north_out',north,358.58,365.27,1,'north',.273,first=1)
    w.line('north_gate',north,511.21,542.22,1,'north',.332)
    w.line('north_gate_2',north,521.11,546.45,-1,'north',.293)
    # The south lawn view places the short end on the corner of the first
    # dark parking bay. The longer west leg follows the grass above the
    # steps. Chain the entire perimeter once, including the two former joins.
    # Both passes share the open aisle. See return_survey.py.
    w.uv('return_wall',[(-71.93,32.65),(-70.07,29.06),(-65.7,23.82),
        (-61.65,18.53),(-58.83,13.64),(-57.35,8.24),(-56.82,2.72),
        (-56.84,-4.87),(-57.47,-8.42),(-59.01,-11.74),(-61.93,-13.83),
        (-65.5,-14.48),(-76.88,-14.52),(-78.52,-13.81),(-80.13,-11.95),
        (-82.35,-8.),(-84.37,-1.45),(-85.38,5.6),(-85.86,12.88),
        (-85.39,19.48),(-84.1,26.91),(-82.29,35.8),(-82.12,41.54),
        (-82.14,47.33)],'return',first=1,pitch=1.445)
    # Short exterior guard in front of the officials at the pier. Neither
    # end continues into the two-pass approach. The portable lamp stands
    # in the service opening between this row and the main perimeter.
    w.uv('return_pier',[(-53.33,1.87),(-53.27,-5.64),(-52.83,-9.74),
                        (-51.48,-13.46),(-49.26,-15.79)],'return',pitch=1.445)
def bridgehead(w):
    from bank_corner import closure
    # Turn the row once at the western traffic island, then close the
    # through road. Keep the marker at the same end as the white rail.
    w.xy('bank_close',closure[:2],16.79,'bridgehead')
    w.xy('bank_north',closure[1:3],16.78,'bridgehead',first=1)
    w.xy('bank_end',closure[2:],16.78,'bridgehead',first=1)
    w.line('approach_out',ramp,199.5,205.06,-1,'bridgehead',.567)
    w.line('planter_entry',ramp,193.91,207.75,1,'bridgehead',.285)
    w.uv('city_close',[(-116.85,9.32),(-117.52,4.48),(-117.38,.526),(-113.32,.38),(-109.58,.63),tuple(inv(ramp(217.52,-2.15)))],'bridgehead')
    # End of the diagonal closes off the downhill road and guides the car
    # directly onto the north carriageway.
    s=spacing(217.52,ramp.L,.47)
    w.run('island_start',ramp.P(s,np.full_like(s,-2.15)),'bridgehead')
    w.run('center_first',bridge.P(spacing(0,24.,.95),0.),'ohashi_line',pitch=1.32)
    for i,(s,t) in enumerate([(25.2,finish-102.4),(finish-97.79,finish-2.38),(finish+2.28,458.2)]):
        # The intermittent line on the deck leaves gaps, as in the onboards.
        w.run('center_'+str(i),bridge.P(spacing(s,t,2.14),0.),'ohashi_line',pitch=1.315,gap=2.43,first=i%2)
def make(ms,props,work):
    w=Blocks(ms,props,work)
    south(w);courts(w);quay(w);bridgehead(w)
    from skyhall import lot
    q=np.array([(-4.28,10.),(-4.31,31.),(-3.6,38.4),(-1.01,44.94),(3.27,47.83),
        (8.,48.845),(16.54,48.92),(20.74,47.51),(23.75,43.1),(23.86,33.22),
        (22.26,29.1),(18.89,25.96),(14.11,24.56),(9.55,24.20),(5.85,22.86),
        (4.18,19.1),(4.18,13.3)])
    w.run('warm_oval',lot(*q.T),'paddock')
    w.run('warm_apron',lot(np.array([-69.,-52.]),np.array([48.75,48.75])),'paddock')
    contacts(ms,w.layout)
    print('water barriers',w.count,'in',w.runs,'runs',flush=True)
    Path('block_layout.json').write_text(json.dumps(w.layout))
if __name__=='__main__':
    import paving,contact
    meshes=paving.make()
    import civil,earthwork
    h=earthwork.grid[earthwork.sy,earthwork.sx].copy()
    from package import OUT,z,b,zipfile
    if OUT.exists():
        q=zipfile.ZipFile(OUT)
        h=np.frombuffer(q.read(b+'art/terrains/terrain.ter'),offset=5,dtype='<u2',count=4096**2).reshape(4096,4096)[earthwork.sy,earthwork.sx]*70./65536
    work=SimpleNamespace(h=h)
    civil.west_end(meshes)
    work.surface=contact.Surface(meshes,work)
    props=[]
    make(meshes,props,work)

