-- Six stock posts cover all SS14 locations within 25 m of the player.
-- Keep each one at its last site until another site needs it. This keeps
-- a stable set of vehicle IDs throughout recording, even between corners.
local postLimit, reach2 = 6, 25 * 25
local pool, ready, wasPlaying = {}, false, false

local function preparePosts()
  for _,s in ipairs(ss14Devices) do
    local pos = vec3(s[2],s[3],s[4])
    local hit = castRayStatic(pos + vec3(0,0,.65),vec3(0,0,-1),1.4)
    if hit < 1.4 then pos.z = pos.z + .65 - hit end
    s.center = pos
    -- Node 1d is one corner of the 22 cm base.
    s.anchor = pos + vec3(.11*(s[5]+s[6]),.11*(s[6]-s[5]),.006)
    s.rot = quatFromDir(vec3(s[5],s[6],0),vec3(0,0,1))
  end
  ready = true
end

local function showPhysical(s, physical)
  if s.hidden == physical then return end
  local mesh = scenetree.findObject(s[1])
  if mesh then mesh:setHidden(physical) end
  s.hidden = physical
end

-- The base can break away. The stock post's fixed 0d node stays at the site.
local anchorNode
local function postOrigin(obj)
  if not anchorNode then
    local data = core_vehicle_manager.getVehicleData(obj:getID())
    for _,node in pairs(data and data.vdata and data.vdata.nodes or {}) do
      if node.name == '0d' then anchorNode = node.cid break end
    end
  end
  local p = obj:getPosition()
  if anchorNode then p = p + obj:getNodePosition(anchorNode) end
  return p
end

-- Replay interpolates even a teleport between sites. Hide the post in
-- transit and show both static meshes until it reaches the next anchor.
local inTransit = {}
function M.onPreRender()
  if not ready or not core_replay or core_replay.state.state ~= 'playback' then return end
  wasPlaying = true
  for _,s in ipairs(ss14Devices) do s.occupied = false end
  for i=0,be:getObjectCount()-1 do
    local obj = be:getObject(i)
    if obj:getJBeamFilename() == 'anticut' then
      local pos, id = postOrigin(obj), obj:getID()
      local atSite = false
      for _,s in ipairs(ss14Devices) do
        if pos:squaredDistance(s.anchor) < .64 then
          s.occupied, atSite = true, true
          break
        end
      end
      if atSite and inTransit[id] then
        obj:setMeshAlpha(1,'')
        inTransit[id] = nil
      elseif not atSite and (obj:getName() or ''):match('^rj25_anticut_%d+_physical$') then
        -- Replay writes the recorded alpha back each frame.
        obj:setMeshAlpha(0,'')
        inTransit[id] = true
      end
    end
  end
  for _,s in ipairs(ss14Devices) do showPhysical(s,s.occupied) end
end

local function updateCoursePosts()
  if not ready then preparePosts() end
  if core_replay and core_replay.state and core_replay.state.state == 'playback' then return end
  if wasPlaying then
    for id in pairs(inTransit) do
      local obj = be:getObjectByID(id)
      if obj and obj:getJBeamFilename() == 'anticut' then obj:setMeshAlpha(1,'') end
    end
    inTransit = {}
    for _,s in ipairs(ss14Devices) do showPhysical(s,false) end
    wasPlaying = false
  end
  local player = be:getPlayerVehicle(0)
  if not player or pending or spawned then return end
  local pos = player:getPosition()
  for _,s in ipairs(ss14Devices) do s.dist = pos:squaredDistance(s.center) end
  local far
  for i=#pool,1,-1 do
    local slot = pool[i]
    local obj = be:getObjectByID(slot.id)
    if not obj or obj:getJBeamFilename() ~= 'anticut' then
      -- BeamNG can assign new IDs when restoring vehicles after a replay.
      obj = scenetree.findObject(slot.name)
      if obj then slot.id = obj:getID() end
    end
    if obj then
      showPhysical(slot.site,true)
      if not far or slot.site.dist > far.site.dist then far = slot end
    else
      showPhysical(slot.site,false)
      table.remove(pool,i)
    end
  end
  local nextSite
  for _,s in ipairs(ss14Devices) do
    if not s[7] and not s.hidden and (not nextSite or s.dist < nextSite.dist) then nextSite = s end
  end
  if not nextSite then return end
  if #pool < postLimit then
    local name = nextSite[1]..'_physical'
    local obj = core_vehicles.spawnNewVehicle('anticut',{
      vehicleName=name, config='vehicles/anticut/default.pc',
      pos=nextSite.anchor, rot=nextSite.rot, autoEnterVehicle=false,
      safeSpawn=false, cling=false
    })
    if not obj then return end
    obj.playerUsable = false
    obj.canSave = false
    pool[#pool+1] = {id=obj:getID(),site=nextSite,name=name}
    showPhysical(nextSite,true)
  elseif nextSite.dist <= reach2 and far.site.dist > reach2 then
    local obj = be:getObjectByID(far.id)
    -- setPositionRotation uses the raw vehicle rotation, unlike spawnNewVehicle.
    local p, r = nextSite.anchor, quat(0,0,1,0) * nextSite.rot
    obj:resetBrokenFlexMesh()
    obj:setPositionRotation(p.x,p.y,p.z,r.x,r.y,r.z,r.w)
    showPhysical(far.site,false)
    far.site = nextSite
    showPhysical(nextSite,true)
  end
end
