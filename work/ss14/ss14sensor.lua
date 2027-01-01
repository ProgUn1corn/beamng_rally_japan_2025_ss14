-- Loaded only by the isolated SS14 QA profile, never shipped with the map.
local M = {}
local timer, interval, limit, nextSample = 0, 0, 0, 0
local wheelsByName, packets, active, filename
local function report(s)
  log('I','ss14sensor',tostring(s))
end
local probes, deb
local function note(id,kind,value)
  if not active then return end
  local b=v.data.beams[id] or {}
  local a=v.data.nodes[b.id1] or {}
  local c=v.data.nodes[b.id2] or {}
  if #packets.events<300 then table.insert(packets.events,{timer,kind,id,tostring(a.name),tostring(c.name),b.partOrigin or a.partOrigin,value}) end
end
M.onBeamBroke = function(id,e) note(id,'broken',e) end
M.onBeamDeformed = function(id,e) note(id,'deformed',e) end
local function finish(msg)
  active = false
  report(filename..' '..msg..' '..#packets.rows)
  jsonWriteFile('/'..filename..'.json',packets,false)
  obj:queueGameEngineLua('ss14qa.reportDone()')
end
M.start = function(idx)
  local run = jsonReadFile('/ss14_drive.json')[idx]
  filename = 'measured_'..run.name
  report('Starting '..filename)
  timer,interval,limit,nextSample = 0, 1/run.rate,run.duration,0.2
  wheelsByName = {}
  for _,w in pairs(wheels.wheels) do table.insert(wheelsByName,w) end
  table.sort(wheelsByName,function(a,b) return a.name<b.name end)
  packets = {head={'time','x','y','z','vx','vy','vz','dirX','dirY','dirZ','upX','upY','upZ','fx','fy','fz','dmg','throttle','brake','gear','rpm','az'},rows={},events={},contact={}}
  packets.materials={}
  for id,surface in pairs(particles.getMaterialsParticlesTable()) do
    packets.materials[tostring(id)]=surface.name
  end
  for _,w in ipairs(wheelsByName) do
    for _,n in ipairs({'load','mat1','mat2','wheelZ','isBroken'}) do table.insert(packets.head,w.name..'_'..n) end
  end
  probes = {}
  for k,n in pairs(v.data.nodes) do
    if not n.wheelID and n.collision~=false and n.pos.z<.45 then probes[#probes+1]=n end
  end
  deb=0
  active = true
  enablePhysicsStepHook()
  ai.startFollowing(run)
end
local function sample()
  nextSample = nextSample+interval
  local pos,vel,dir,up,fr = obj:getPosition(),obj:getVelocity(),obj:getDirectionVector(),obj:getDirectionVectorUp(),obj:getFrontPosition()
  local e = electrics.values
  local data = {timer,pos.x,pos.y,pos.z,vel.x,vel.y,vel.z,dir.x,dir.y,dir.z,up.x,up.y,up.z,fr.x,fr.y,fr.z,beamstate.damage or 0,e.throttle or 0,e.brake or 0,e.gearIndex or 0,e.rpm or 0,sensors.gz or 0}
  for _,w in ipairs(wheelsByName) do
    local wp = (obj:getNodePosition(w.node1)+obj:getNodePosition(w.node2))*.5
    data[#data+1]=w.downForceRaw or 0
    data[#data+1]=w.contactMaterialID1 or -1
    data[#data+1]=w.contactMaterialID2 or -1
    data[#data+1]=wp:dot(up)
    data[#data+1]=w.isBroken and 1 or 0
  end
  packets.rows[#packets.rows+1]=data
end
M.onPhysicsStep = function(dt)
  if not active then return end
  timer=timer+dt
  if timer>deb and timer>1 and #packets.contact<3000 then
    deb=timer+(interval>.01 and .008 or .00175)
    for _,n in ipairs(probes) do
      if obj:isNodeColliding(n.cid) then
        local wp=obj:getPosition()+obj:getNodePosition(n.cid)
        packets.contact[#packets.contact+1]={timer,n.name or n.cid,n.partOrigin or '?',n.nodeMaterial or -1,wp.x,wp.y,wp.z}
      end
    end
  end
  if timer>=nextSample then
    local ok,e=pcall(sample)
    if not ok then report('sample error '..tostring(e)) active=false end
  end
end
local still=0
M.updateGFX = function(dt)
  if not active then return end
  if timer>4 and obj:getVelocity():length()<.4 then still=still+dt else still=0 end
  if still>5.5 then finish('blocked') return end
  if active and (timer>=limit or (timer>2 and not ai.scriptState())) then finish('end') end
end
return M
