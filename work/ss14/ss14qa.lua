local M={}
local frame=0
local timer=0
local phase=0
local nextFrame=0
local startCount=0
local cfg
local function report(msg)
  log('I','ss14qa',tostring(msg))
end
local nightCfg
local applied=-1
local lastCheck=-1
local function auditScene(why)
  if not nightCfg then return end
  local state=core_environment.getLightState()
  local res={why=why,state=state,beams={},heads={},zones={}}
  local count,lit,missing,glow=0,0,0,0
  for _,name in ipairs(nightCfg.beams) do
    local ob=scenetree.findObject(name)
    if ob then
      count=count+1
      local enable=ob:getField('isEnabled',0)
      if ob.getLightEnabled then enable=tostring(ob:getLightEnabled()) end
      if enable=='1' or enable=='true' then lit=lit+1 end
      res.beams[name]={enable,ob:getField('intensity',0),ob:getField('nightLight',0)}
    else missing=missing+1 end
  end
  for _,name in ipairs(nightCfg.heads) do
    local ob=scenetree.findObject(name)
    if ob then
      local c=ob:getField('instanceColor',0)
      local first=tonumber(c:match('^[%d%.]+')) or 0
      if first>0 then glow=glow+1 end
      res.heads[name]=c
    else missing=missing+1 end
  end
  for _,rec in ipairs(nightCfg.zones) do
    local ob=scenetree.findObject(rec.name)
    if ob then
      local a=ob:getField('soundAmbience',0)
      local snd=scenetree.findObject(rec.preset)
      local bb=ob:getWorldBox()
      local p=ob:getPosition()
      local hit={};local inside=0
      local tr=ob:getTransform()
      local x=vec3(tr:getColumn(0)):normalized()
      local y=vec3(tr:getColumn(1)):normalized()
      local z=vec3(tr:getColumn(2)):normalized()
      local s=ob:getScale()
      for i,v in ipairs(rec.samples) do
        local d=vec3(v[1],v[2],v[3])-p
        hit[i]=math.abs(d:dot(x))*2<=s.x and math.abs(d:dot(y))*2<=s.y and math.abs(d:dot(z))*2<=s.z
        if hit[i] then inside=inside+1 end
      end
      local track=snd and snd:getField('soundTrack',0) or ''
      local desc={}
      if snd then
        pcall(function() desc.src=tostring(snd.soundTrack) end)
        pcall(function() desc.ref=tostring(snd:getField('soundTrack','')) end)
        pcall(function() desc.info=snd:serialize(true,0) end)
      end
      res.zones[rec.name]={preset=a,presetClass=snd and snd:getClassName() or 'missing',track=track,detail=desc,
        bounds={bb.minExtents.z,bb.maxExtents.z},position={p.x,p.y,p.z},scale={s.x,s.y,s.z},axis={x.x,x.y,x.z},hit=hit}
      report('Sound '..rec.name..' '..a..' '..res.zones[rec.name].track..' z '..bb.minExtents.z..' .. '..bb.maxExtents.z..' hit '..inside..'/'..#hit..' '..tostring(hit[1]))
    else missing=missing+1 end
  end
  report('Cycle '..why..' '..state.phase..' auto '..tostring(state.nightLightsActive)..' active '..lit..'/'..count..' emissive '..glow..'/'..#nightCfg.heads..' missing '..missing)
  if why=='default' then
    local options={}
    pcall(function() for name,fn in pairs(Engine.Audio) do options[name]=type(fn) end end)
    jsonWriteFile('/qa_audio.json',options,false)
  end
  jsonWriteFile('/night_'..why..'.json',res,false)
end
local function checkLamps(rows)
  local out={}
  local down=vec3(0,0,-1)
  for i,v in ipairs(rows) do
    local o=scenetree.findObject(v[1])
    if o and o:getClassName()=='TSStatic' then
      local p=o:getPosition()
      local b=o:getWorldBox()
      local delta=(p-vec3(v[2],v[3],v[4])):length()
      local z=p.z+1.15-castRayStatic(p+vec3(0,0,1.15),down,3.7)
      out[i]={v[1],delta,p.z-z,b.minExtents.z-z,b.maxExtents.z-z}
    else
      out[i]={v[1],-1}
    end
  end
  jsonWriteFile('/fixture_check.json',out,false)
  report('Lighting nodes '..#out)
end
local function check()
  local probes=jsonReadFile('/test_points.json') or {}
  local out={}
  local pos=vec3()
  local down=vec3(0,0,-1)
  local err=0
  for i,v in ipairs(probes) do
    pos:set(v[1],v[2],v[3]+1.65)
    local len=castRayStatic(pos,down,4.25)
    local dz=1.65-len
    out[i]=dz
    if math.abs(dz)>0.035 then err=err+1 end
  end
  jsonWriteFile('/road_test.json',out,false)
  report('Rays '..#out..' above tolerance '..err)
  local clear=jsonReadFile('/clearance.json') or {}
  local r={}
  for i,v in ipairs(clear) do
    pos:set(v[1],v[2],v[3])
    local dir=vec3(v[4],v[5],v[6])
    r[i]=castRayStatic(pos,dir,v[7])
  end
  jsonWriteFile('/clearance_test.json',r,false)
  report('Other tests '..#r..' native clock '..tostring(gameplay_rallyStartClock~=nil))
  for _,id in ipairs({'rj25_road_shirahama_0','rj25_road_bank_1','rj25_stadium_structure','rj25_sky_hall_entry','rj25_service_gr','rj25_service_customer_1','rj25_lawn_stage','rj25_city','rj25_arch','rj25_deck'}) do
    local o=scenetree.findObject(id)
    report(id..' '..(o and o:getClassName() or 'missing'))
  end
  for _,name in ipairs({'eca_bld_cleanmetal','eca_bld_concrete','eca_genericsigns','rj25_concrete','rj25_parapet','rj25_gutter'}) do
    local mat=scenetree.findObject(name)
    report('Material '..name..' '..(mat and mat:getClassName() or 'missing'))
  end
  local level=core_levels.getLevelByName('rally_japan_2025_ss14')
  assert(level and #level.spawnPoints==4, 'Expected start, regroup and both service parks')
  assert(level.spawnPoints[1].objectname=='spawn_default' and level.spawnPoints[2].objectname=='ss14_regroup' and level.spawnPoints[3].objectname=='ss14_service_1' and level.spawnPoints[4].objectname=='ss14_service_2', 'Unexpected spawn order')
  for _,v in ipairs(level.spawnPoints) do
    local o=scenetree.findObject(v.objectname)
    assert(o and o:getClassName()=='SpawnSphere', 'Invalid spawn '..v.objectname)
    local p=o:getPosition()
    local d=(quat(0,0,1,0)*o:getRotation())*vec3(0,1,0)
    local dz=castRayStatic(p,down,3.1)
    report('Spawn '..v.objectname..' '..tostring(p)..' '..tostring(d)..' above road '..string.format('%.4f',dz)..' image '..tostring(v.previews and v.previews[1]))
    assert(dz>.32 and dz<.41, 'Invalid spawn height')
    if v.objectname=='ss14_service_1' then assert(d.y<-.999, 'Service exit is south') end
    if v.objectname=='ss14_service_2' then assert(d.x>.939 and d.y<-.341, 'Service Park 2 must face its gate') end
  end
  assert(not scenetree.findObject('gasStations'), 'Unexpected filling stations')
  local qr=require('/lua/ge/extensions/scenario/quickRaceLoader')
  local q=qr.getQuickraceList({'rally_japan_2025_ss14'})
  assert(#q==1 and q[1].trackCount==1, 'Quickrace list missing')
  local t=q[1].tracks[1]
  report('Native Time Trial '..q[1].levelName..' : '..t.name..' image '..tostring(t.previews and t.previews[1]))
  assert(t.raceFile and not t.closed)
  local veh=be:getPlayerVehicle(0)
  if veh then report('vehicle '..tostring(veh:getPosition())..' '..tostring(veh:getDirectionVector())) end
end
local function auditVenue()
  local nav=map.getMap().nodes
  local data={}
  local nodeCount,linkCount=0,0
  for id,node in pairs(nav) do
    local p=node.pos
    local edges={}
    for to,edge in pairs(node.links) do
      linkCount=linkCount+1
      edges[to]={edge.inNode,edge.outNode,edge.oneWay or false,edge.hiddenInNavi or false}
    end
    data[id]={p.x,p.y,p.z,node.radius,edges}
    nodeCount=nodeCount+1
  end
  jsonWriteFile('/native_route.json',data,false)
  report('Native graph '..nodeCount..' nodes and '..linkCount..' links')
  local feet=jsonReadFile('/venue_feet.json') or {}
  local down=vec3(0,0,-1)
  local contact={}
  for i,v in ipairs(feet) do
    local z=castRayStatic(vec3(v[1],v[2],v[3]+v[4]),down,v[4]+3.5)
    contact[i]=v[4]-z
  end
  jsonWriteFile('/venue_floor.json',contact,false)
  report('Venue contact '..#contact)
end
local function place(v)
  local pos=vec3(v[2],v[3],v[4])
  local dir=vec3(v[5],v[6],v[7])-pos
  local rot=quatFromDir(dir:normalized(),vec3(0,0,1))
  if not commands.isFreeCamera(0) then commands.setFreeCamera() end
  core_camera.setPosRot(0,pos.x,pos.y,pos.z,rot.x,rot.y,rot.z,rot.w)
  local fov=v[8] or 60
  core_camera.setFOV(0,fov)
  if fov<10 then
    local free=core_camera.getGlobalCameras().free
    if free and free.manualzoom then free.manualzoom:init(fov,3,120) end
  end
end
local displayMap=nil
local function watchRoads(tag)
  local module=ui_apps_minimap_roads
  local native=module.drawRoads
  local frames=0
  module.drawRoads=function(prof,r,td,opts,center,scale,dpi)
    local lines={}
    local function traceLine(_,x0,y0,x1,y1,w,bg,c1,c2,xx,xy,yx,yy,u,v,a,b)
      td:lineRoundEndWithBackground(x0,y0,x1,y1,w,bg,c1,c2,xx,xy,yx,yy,u,v,a,b)
      lines[#lines+1]={x0,y0,x1,y1,w,bg,xx,xy,yx,yy,u,v}
    end
    native(prof,r,{lineRoundEndWithBackground=traceLine},opts,center,scale,dpi)
    if #lines>0 then
      frames=frames+1
      if frames==3 or frames==40 then
        report('HUD roads '..#lines..' centre '..tostring(center)..' radius '..r)
        jsonWriteFile('/visible_roads_'..tag..'.json',{p={center.x,center.y},reach=r,lines=lines},false)
      end
      if frames>=40 then module.drawRoads=native end
    end
  end
end
local function showRoute(tag)
  if displayMap~=tag then
    if ui_visibility then ui_visibility.set(true) end
    if not ui_apps_minimap_minimap then extensions.load('ui_apps_minimap_minimap') end
    displayMap=tag
    watchRoads(tag)
    report('HUD mode '..tostring(ui_apps_minimap_minimap.getMode()))
  end
end
local function tick(dt)
  frame=frame+1
  timer=timer+dt
  if timer>330 then report('timeout') shutdown(0) return end
  if phase==0 then
    if not (scenetree.findObject('rj25_road_shirahama_0') and be:getPlayerVehicle(0)) then return end
    startCount=startCount+1
    if startCount<88 then return end
    if ui_visibility then ui_visibility.set(false) end
    cfg=jsonReadFile('/qa_views.json') or {}
    if cfg.venue then auditVenue() end
    if cfg.link then
      local samples=jsonReadFile('/link_grid.json')
      local r={}
      local d=vec3(0,0,-1)
      for i,v in ipairs(samples) do
        r[i]=2.64-castRayStatic(vec3(v[1],v[2],v[3]+2.64),d,5.25)
      end
      jsonWriteFile('/link_actual.json',r,false)
      report('Liaison collision grid '..#samples)
    end
    if cfg.night then
      nightCfg=cfg.night
      if cfg.physical then check() end
      cfg=cfg.views
      auditScene('default')
    elseif cfg.fixtures then
      checkLamps(cfg.fixtures)
      cfg=cfg.views
    else
      check()
    end
    report('Ready, number of views '..#cfg)
    phase=1
    nextFrame=frame
  end
  if phase>#cfg then
    if frame>nextFrame+35 then report('Finished') shutdown(0) end
    return
  end
  local v=cfg[phase]
  local hud=v[1]:sub(1,9)=="venue_hud"
  if hud then showRoute(v[1]) end
  if nightCfg and v[10] and applied~=v[10] then
    core_environment.setTimeOfDay({time=v[10],play=false})
    applied=v[10]
    nextFrame=frame+40
    place(v)
  end
  if frame>=nextFrame then
    place(v)
    if frame>=nextFrame+(hud and 150 or 24) then
      if nightCfg and lastCheck~=applied then
        auditScene(v[10]==.5 and 'dark' or 'return')
        lastCheck=applied
      end
      local filename='screenshots/'..v[1]
      local id=screenshot.createScreenshotTracked({filename=filename,writeJPG=true,superSampling=v[9] or 1,tiles=1,overlap=0,rescaleFactor=1,upload=false,bufferType='color',jobType='full',objectTypeWhitelistMask=0,objectTypeBlacklistMask=0,shadowCasterObjectTypeWhitelistMask=0,shadowCasterObjectTypeBlacklistMask=0})
      report('Shot '..filename..' '..tostring(id)..' '..tostring(core_camera.getPosition())..' fov '..tostring(core_camera.getFovDeg()))
      phase=phase+1
      nextFrame=frame+10
    end
  end
end
M.onUpdate=function(dt)
  local ok,err=pcall(tick,dt)
  if not ok then report('QA error '..tostring(err)) shutdown(0) end
end
M.onExtensionLoaded=function() report('QA extension loaded') end
return M

