-- Isolated QA only. Run the same level list and waypoint conversion as Quick Race.
local M={}
local items,results,ready,age,index,elapsed,waiting={},{},0,0,0,0,false
local function report(s) log('I','ss14qa',s) end
local function enqueue(name,p,r,forward,reset)
  items[#items+1]={name=name,pos=p,rot=r,forward=forward,reset=reset}
end
local function setup(o)
  extensions.load('scenario_quickRaceLoader')
  extensions.load('scenario_scenariosLoader')
  local grid=require('ge/extensions/ui/oneshotRaceSelector/quickRaceTrackDescriptor').build('quickraceSelector')
  local list=grid.getLevels()
  local level
  for _,entry in ipairs(list) do
    if entry.levelName=='rally_japan_2025_ss14' then assert(not level) level=entry end
  end
  assert(level and #grid.getMiddleItems(level)==1,'Missing in menu level list')
  local track=level.tracks[1]
  local tile=grid.levelToTile(level)
  local trackTile=grid.middleToTile(track,level.levelName)
  local details=grid.getMiddleDetails(track,level.levelName)
  report('Menu '..tile.name..' / '..trackTile.name..' / '..tostring(trackTile.preview)..' / '..details.middleName)
  assert(FS:fileExists(trackTile.preview) and not track.reversible and not track.closed and track.lapCount==1)
  local sc=scenario_quickRaceLoader.loadQuickrace(nil,level,track,nil,nil)
  assert(sc and sc.track and sc.track.raceFile)
  -- Use the already loaded test vehicle. Only request the game's generated start transform.
  local quick=require('/lua/ge/extensions/scenario/quickRace')
  sc.vehicle=nil
  quick.onLoadCustomPrefabs(sc)
  local slots=sc.path.startPositions.sorted
  local t=sc.track.startTransform
  enqueue('Quick Race',t.pos,t.rot,slots[1].rot*vec3(0,1,0))
  for i,slot in ipairs(slots) do
    enqueue(slot.name,slot.pos,nil,slot.rot*vec3(0,1,0),slot)
  end
  sc.nodes=sc.nodes or {}
  quick.onCustomWaypoints(sc)
  assert(#sc.lapConfig==39 and sc.nodes[sc.startTimerCheckpoint])
  local expected=jsonReadFile(track.raceFile)
  for i,key in ipairs(sc.lapConfig) do
    local n=sc.nodes[key]
    local p=expected.pathnodes[i+1]
    assert(n and n.rot and n.pos:distance(vec3(p.pos))<.002 and n.rot:dot(vec3(p.normal))>.999)
  end
  report('Menu conversion matches all '..#sc.lapConfig..' checkpoints with normals')
  for _,sp in ipairs(core_levels.getLevelByName('rally_japan_2025_ss14').spawnPoints) do
    local sphere=scenetree.findObject(sp.objectname)
    local rot=quat(sphere:getRotation())
    enqueue(sp.objectname,sphere:getPosition(),rot,(quat(0,0,1,0)*rot)*vec3(0,1,0))
  end
  report('Preparing '..#items..' vehicle placements')
end
-- Read all four contact materials after the suspension settles.
local readWheels=[[
local hits=0
local minForce=1.e9
local mat=particles.getMaterialsParticlesTable()
for _,wh in pairs(wheels.wheels) do
 local a=(mat[wh.contactMaterialID1] or {}).name
 local b=(mat[wh.contactMaterialID2] or {}).name
 if a=='ASPHALT' or b=='ASPHALT' then hits=hits+1 end
 minForce=math.min(minForce,wh.downForceRaw or 0)
end
obj:queueGameEngineLua(string.format('ss14qa.result(%d,%.3f,%.4f)',hits,minForce,beamstate.damage or 0))
]]
function M.result(n,load,dmg)
  local o=be:getPlayerVehicle(0)
  local a=items[index]
  local p,dir,up=o:getPosition(),o:getDirectionVector(),o:getDirectionVectorUp()
  local label=a.name
  local row={name=label,asphalt=n,minimum=load,damage=dmg,dot=dir:dot(a.forward),vertical=up.z,
    speed=o:getVelocity():length(),distance=p:distance(a.pos),pos={p.x,p.y,p.z}}
  results[#results+1]=row
  report(string.format('Placement %s tires %d min %.1f N damage %.2f alignment %.5f up %.4f drift %.3f distance %.2f',label,n,load,dmg,row.dot,up.z,row.speed,row.distance))
  waiting=false
  elapsed=0
end
local function tick(dt,sim)
  local o=be:getPlayerVehicle(0)
  age=age+dt
  if age>180 then report('Timed out') shutdown(0) return end
  if not (o and scenetree.findObject('rj25_road_shirahama_0')) then return end
  ready=ready+1
  if ready<100 then return end
  if ready==100 then setup(o) end
  if waiting then return end
  if index==#results then
    if index==#items then
      jsonWriteFile('/ss14_slots.json',results,true)
      report('Finished '..#results..' placements')
      shutdown(0)
      return
    end
    index=index+1
    local a=items[index]
    if a.reset then
      a.reset:moveResetVehicleTo(o:getID(),false,true)
    else
      local p,r=a.pos,a.rot
      o:setPositionRotation(p.x,p.y,p.z,r.x,r.y,r.z,r.w)
    end
    o:queueLuaCommand('input.event("parkingbrake",1,1)')
    elapsed=0
    return
  end
  elapsed=elapsed+(sim or 0)
  if elapsed>1.9 then
    waiting=true
    o:queueLuaCommand(readWheels)
  end
end
M.onUpdate=function(dt,sim)
  local ok,err=pcall(tick,dt,sim)
  if not ok then report('Placement error '..tostring(err)) shutdown(0) end
end
return M
