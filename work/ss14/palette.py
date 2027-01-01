from fabric import *
def palette():
    materials={}
    def create(n,c,ground='ASPHALT',rough=.88,metal=0,tex=None,ao=True,opacity=1,texrough=False,glow=0):
        i=key(n)
        if isinstance(c,(int,float)):c=[c]*3
        stage=dict(baseColorFactor=[*c,opacity],roughnessFactor=rough,metallicFactor=metal)
        o=dict(name=i,mapTo=i,persistentId=uid('mat_'+i),version=1.5,groundType=ground,annotation=ground,Stages=[stage,{},{},{}],translucentBlendOp='None',materialTag0='RoadAndPath' if ground=='ASPHALT' else 'SS14')
        o['class']='Material'
        if tex:
            addr='/assets/materials/'+tex
            stage.update(baseColorMap=addr+'_b.color.dds',normalMap=addr+'_nm.normal.dds')
            if ao:stage.update(ambientOcclusionMap=addr+'_ao.data.dds')
            if texrough:stage.update(roughnessMap=addr+'_r.data.dds')
        if n in ('paint','yellow','old_paint','vermilion','seam'):o['castShadows']=False
        if opacity<1:
            o.update(translucent=True,translucentBlendOp='LerpAlpha',castShadows=False,translucentZWrite=False)
            stage.update(opacityFactor=opacity)
            if tex:stage.update(opacityMap=addr+'_o.data.dds')
        if glow:stage.update(emissiveFactor=[v*glow for v in c])
        materials[i]=o
    fresh='tileable/road/m_asphalt_new_01/t_asphalt_02'
    worn='tileable/road/eca_asphalt/t_asphalt'
    concrete='tileable/concrete/concrete_plain/t_concrete_plain'
    steel='tileable/metal/metal_paint/t_metal_paint'
    create('city',[.74,.744,.75],tex=worn,texrough=True)
    create('deck',[.44,.454,.47],tex=fresh,rough=.76)
    create('event',[.39,.405,.416],tex=fresh,rough=.83)
    create('asphalt_edge',[.302,.313,.324],tex=fresh,rough=.774)
    create('asphalt_centre',[.413,.426,.421],tex=fresh,rough=.816)
    create('asphalt_wash',[.61,.614,.622],tex='decalroad/asphalt/AsphaltRoad_variation_01/t_asphalt_variation_01',texrough=True,opacity=.54)
    create('asphalt_weather',[.77,.759,.741],tex='decalroad/asphalt/AsphaltRoad_variation_02/t_asphalt_variation_02',texrough=True,opacity=.56)
    create('asphalt_bond',[.49,.47,.467],tex='decalroad/asphalt/AsphaltRoad_joint_02/t_asphalt_repair_joint_02',texrough=True,opacity=.57)
    create('asphalt_margin',[.53,.481,.412],tex='decalroad/asphalt/road_edge/t_asphalt_dirt_edge',texrough=True,opacity=.58)
    create('sweep_rubber',[.032,.029,.028],rough=.794,opacity=.308)
    tyre='/assets/materials/decalroad/treadmark/m_asphalt_rubber/t_asphalt_rubber'
    materials[key('sweep_rubber')]['Stages'][0].update(opacityMap=tyre+'_o.data.dds',roughnessMap=tyre+'_r.data.dds')
    create('public_worn',[.85,.854,.86],tex=worn,texrough=True)
    create('apron',[.88,.86,.84],tex=worn,texrough=True)
    create('path',[.88,.875,.849],tex='tileable/road/m_road_asphalt_rough_01/t_road_asphalt_rough_01',texrough=True)
    create('gutter',[.92,.92,.88],tex=worn,texrough=True)
    create('grit',[.93,.82,.69],'GRAVEL',tex='tileable/road/m_road_asphalt_rough_01/t_road_asphalt_rough_01',texrough=True)
    create('skid',.43,tex='decalroad/treadmark/m_asphalt_skidmarks_01/t_asphalt_skidmarks_01',texrough=True,opacity=.66)
    create('track_rubber',.315,tex='decalroad/treadmark/m_asphalt_skidmarks_01/t_asphalt_skidmarks_01',texrough=True,opacity=.58)
    create('paint',[.685,.68,.62],rough=.79)
    create('old_paint',[.44,.44,.418],rough=.9)
    create('yellow',[.93,.452,.034],rough=.69)
    create('vermilion',[.42,.062,.026])
    create('seam',[.042,.046,.048],rough=.79)
    create('concrete',[.74,.736,.72],'CONCRETE',tex=concrete,texrough=True)
    create('concrete_dim',[.44,.445,.454],'CONCRETE',tex=concrete,texrough=True)
    create('parapet',[.92,.907,.864],'CONCRETE',tex=concrete,texrough=True)
    create('arch',[.85,.887,.93],'METAL',rough=.47,metal=.21,tex=steel,ao=False,texrough=True)
    create('underside',[.574,.593,.604],'METAL',rough=.686,metal=.15,tex=steel,ao=False,texrough=True)
    create('porcelain',[.76,.76,.726],'METAL',.48,.12)
    create('alloy',[.44,.477,.50],'METAL',.53,.47)
    create('iron',[.165,.187,.194],'METAL',.47,.32)
    create('cable',[.307,.329,.355],'METAL',.44,.41)
    create('stake',[.855,.247,.047],'PLASTIC',.62)
    create('spectator_green',[.013,.269,.095],'PLASTIC',.55)
    create('green_rail',[.076,.199,.156],'METAL',.64,.15)
    create('port_glass',[.031,.061,.074],'METAL',.18,.28)
    create('red_shell',[.77,.033,.012],'PLASTIC',.43,.01)
    create('white_shell',[.84,.836,.75],'PLASTIC',.48,.01)
    create('reflector',[1.,.694,.041],'PLASTIC',.25,.09,glow=.24)
    create('blue_sign',[.012,.079,.345],'METAL',.39,.16)
    create('red_sign',[.705,.034,.019],'METAL',.39,.16)
    create('white_sign',[.858,.845,.797],'METAL',.29,.16,glow=.105)
    create('lime',[.379,.83,.056],'PLASTIC',.39,.04,glow=.18)
    create('flag_yellow',[.92,.716,.065],'PLASTIC',.68,.0)
    materials[key('flag_yellow')]['doubleSided']=True
    create('rubber',.025,'RUBBER',.82)
    create('service_blue',[.011,.105,.47],'METAL',.47,.21)
    create('service_navy',[.012,.034,.113],'METAL',.55,.13)
    create('service_ink',[.018,.019,.033],'METAL',.48,.09)
    create('service_teal',[.025,.269,.196],'PLASTIC',.657)
    create('service_pale',[.38,.545,.73],'METAL',.49,.15)
    create('service_cloth',[.835,.81,.761],'PLASTIC',.78)
    create('service_lining',[.39,.391,.401],'PLASTIC',.835)
    create('service_mat',[.224,.242,.263],'PLASTIC',.47)
    create('workstrip',[.93,.94,.97],'METAL',.23,.03,glow=1.35)
    create('lens',[.86,.841,.74],'METAL',.3,.13,glow=.12)
    create('bronze_rail',[.197,.133,.09],'METAL',.52,.18)
    create('chalk',[.94,.897,.79],'CONCRETE',.89,tex=concrete,texrough=True)
    create('gym_wall',[.728,.744,.719],'CONCRETE',.83,tex=concrete,texrough=True)
    create('jamb',[.43,.449,.419],'CONCRETE',.82)
    create('school_roof',[.238,.317,.32],'METAL',.61,.26)
    create('window_border',[.099,.123,.128],'METAL',.42,.26)
    create('window_glass',[.073,.111,.137],'METAL',.192,.51)
    create('curtain_warm',[.231,.254,.241],'METAL',.37,.16)
    create('curtain_sky',[.153,.213,.237],'METAL',.28,.28)
    create('curtain_slate',[.108,.147,.172],'METAL',.229,.32)
    create('aluminium',[.663,.667,.654],'METAL',.41,.32)
    create('brown',[.235,.16,.123],'CONCRETE',.82)
    create('court_surface',[.415,.55,.47],'ASPHALT',tex=worn,texrough=True)
    create('court_border',[.68,.646,.552],'CONCRETE',tex=concrete,texrough=True)
    create('ochre',[.775,.703,.562],'GRAVEL',tex=concrete,texrough=True)
    create('verge_turf',[.68,.706,.517],'DIRT',tex='tileable/grass/grass_clumpy/t_grass_clumpy',texrough=True)
    create('rivergrass',[.121,.183,.068],'DIRT',rough=1)
    create('sandbarrel',1.,'PLASTIC',.58,.19,tex='baked_props/wca_objects_construction/t_wca_objects_construction',texrough=True)
    create('painted_guardrail',1.,'METAL',.63,.30,tex='baked_props/guardrail_painted/t_guardrail',texrough=True)
    paint=materials[key('painted_guardrail')]
    paint['mapTo']='guardrail_painted'
    paint['Stages'][0].update(vertColor=True,metallicMap='/assets/materials/baked_props/guardrail_painted/t_guardrail_m.data.dds')
    create('white_tent',.93,'PLASTIC',.72)
    tent=materials[key('white_tent')]
    tent['mapTo']='gazebo_square'
    tent['doubleSided']=True
    tent['Stages'][0].update(baseColorMap='/assets/materials/atlas/gazebo_square/gazebo_square_d.dds',normalMap='/assets/materials/atlas/gazebo_square/gazebo_square_n.dds')
    native=materials[key('sandbarrel')]
    native['mapTo']='wca_objects_construction'
    native['Stages'][0]['metallicMap']='/assets/materials/baked_props/wca_objects_construction/t_wca_objects_construction_m.data.dds'
    for n,v in {'city':.42,'path':.49,'gutter':.58,'apron':.54,'event':.63,'asphalt_edge':.6,'asphalt_centre':.6,'asphalt_wash':.35,'asphalt_weather':.33,'asphalt_bond':.39,'asphalt_margin':.28,'deck':.55}.items():
        materials[key(n)]['Stages'][0]['normalMapStrength']=v
    create('tower',.94,'METAL',.53,.22,tex='baked_props/floodlight/t_floodlight',texrough=True)
    tower=materials[key('tower')]
    tower['mapTo']='floodlight'
    tower['Stages'][0].update(metallicMap='/assets/materials/baked_props/floodlight/t_floodlight_m.data.dds',
        emissiveMap='/assets/materials/baked_props/floodlight/t_floodlight_e.color.dds',
        emissiveFactor=[1.,1.,1.],instanceEmissive=True,emissiveIntensityNits=2900)
    # These surfaces use nightEmissive instance colour. Keep painted white
    # metal, the reflector caps and the static amber lenses independent.
    for tag,tint,cd,rough in [('lantern_fabric',[.79,.778,.733],2960,.62),
                             ('swan_lens',[.86,.841,.74],3100,.29),
                             ('eave_light',[.507,.534,.602],116,.46),
                             ('strip_cover',[.72,.755,.785],68,.51)]:
        create(tag,tint,'PLASTIC',rough)
        o=materials[key(tag)]
        o['castShadows']=False
        o['Stages'][0].update(emissiveFactor=[1.,1.,1.],instanceEmissive=True,emissiveIntensityNits=cd)
    create('slate_roof',[.39,.433,.461],'CONCRETE',tex='tileable/roofing/m_roof_slates_square/t_roof_slates_square',texrough=True)
    create('metal_roof',[.487,.596,.66],'METAL',tex='tileable/metal/m_si_metal_roof/t_si_metal_roof',texrough=True,metal=.31)
    create('membrane_roof',[.857,.882,.884],'CONCRETE',tex='tileable/roofing/asphalt_roof/t_asphalt_roof',texrough=True)
    for kind,c in [('ivory',[.907,.895,.838]),('sand',[.75,.643,.525]),('ash',[.452,.481,.486]),('cool',[.828,.867,.889])]:
        name='render_'+kind
        create(name,c,'CONCRETE',.91)
        base='/assets/materials/tileable/plaster/eca_bld_modernwall/eca_bld_modernwall'
        materials[key(name)]['Stages'][0].update(baseColorMap=base+'_d.dds',normalMap=base+'_n.dds')
    create('doors',.85,'METAL',.65,.14,tex='atlas/eca_doors_windows/eca_doors_windows',ao=False,texrough=True)
    create('notice',.94,'METAL',.51,.07)
    materials[key('notice')]['Stages'][0]['baseColorMap']='/'+ART+'notice_board.color.dds'
    create('atrium_glass',[.073,.172,.184],'METAL',.21,.42)
    create('hall_metal',[.419,.49,.458],'METAL',.51,.31,tex='tileable/metal/m_si_metal_roof/t_si_metal_roof',texrough=True)
    create('hall_cladding',[.38,.44,.436],'METAL',.49,.27,tex=steel,ao=False,texrough=True)
    create('hall_trim',[.572,.641,.638],'METAL',.44,.41)
    create('stadium_silver',[.83,.853,.838],'METAL',.497,.235,tex=steel,ao=False,texrough=True)
    create('stadium_shadow',[.142,.197,.224],'METAL',.324,.284)
    create('stadium_membrane',[.855,.865,.856],'METAL',.62,.21,tex=steel,ao=False,texrough=True)
    create('stadium_sliding',[.792,.851,.86],'METAL',.49,.22,tex='tileable/metal/m_si_metal_roof/t_si_metal_roof',texrough=True)
    create('seat_wine',[.298,.056,.047],'PLASTIC',.72)
    create('seat_dark',[.109,.052,.057],'PLASTIC',.74)
    create('pitch_a',[.081,.193,.076],'DIRT',.95)
    create('pitch_b',[.107,.236,.086],'DIRT',.95)
    create('link_print',[.962,.973,.991],'METAL',.49,.083)
    materials[key('link_print')]['Stages'][0].update(baseColorMap='/'+ART+'link_signs.color.dds',
        emissiveMap='/'+ART+'link_signs.color.dds',emissiveFactor=[.132,.136,.149])
    create('kamo_sign',[.04,.385,.57],'METAL',.465,.155)
    create('link_go',[.02,.57,.376],'METAL',.43,.09,glow=2.6)
    create('link_stop',[.752,.009,.006],'METAL',.43,.09,glow=2.4)
    create('venue_letters',[.979,.985,.973],'METAL',.58,.08)
    materials[key('venue_letters')]['Stages'][0]['baseColorMap']='/'+ART+'wayfinding.color.dds'
    create('venue_display',[.97,.97,.96],'METAL',.44)
    materials[key('venue_display')]['Stages'][0].update(
        baseColorMap='/'+ART+'wayfinding.color.dds',
        emissiveMap='/'+ART+'wayfinding.color.dds',
        emissiveFactor=[1.,1.,1.],emissiveIntensityNits=360.)
    create('summer_flower',[1.,.94,.51],'PLASTIC',tex='foliage/grass/t_utah_dry_grass/t_utah_dry_grass',texrough=True)
    m=materials[key('summer_flower')]
    m.update(mapTo='m_utah_dry_grass',doubleSided=True,alphaTest=True,alphaRef=90)
    m['Stages'][0].update(opacityMap='/assets/materials/foliage/grass/t_utah_dry_grass/t_utah_dry_grass_o.data.dds')
    create('fan_fabric',1.,'PLASTIC',.825)
    materials[key('fan_fabric')]['Stages'][0]['baseColorMap']='/'+ART+'stands.color.dds'
    return materials
if __name__=='__main__':
    from site_data import game
    avail={p.lower() for f,p in json.loads(Path('resources.json').read_text())}
    for m,o in palette().items():
        for k,v in o['Stages'][0].items():
            if k.endswith('Map') and v[1:].lower() not in avail:print(m,k,v)
