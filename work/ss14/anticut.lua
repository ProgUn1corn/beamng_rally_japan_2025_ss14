-- Keep the stock anti-cut device's breakaway beams and fixed anchors.
local postIndex = 1
local function placeCoursePost()
  local site = ss14Posts[postIndex]
  if not site or not be:getPlayerVehicle(0) or pending or spawned then return end
  if core_replay and core_replay.state and core_replay.state.state == 'playing' then return end
  postIndex = postIndex + 1
  local name = site[1]
  if scenetree.findObject(name) then return end
  local pos = vec3(site[2],site[3],site[4])
  local hit = castRayStatic(pos + vec3(0,0,.65),vec3(0,0,-1),1.4)
  if hit < 1.4 then pos.z = pos.z + .65 - hit end
  -- The game spawns at node 1d, one corner of the 22 cm base.
  -- Centre its four anchors on the surveyed point in the local road frame.
  pos.x = pos.x + .11 * (site[5] + site[6])
  pos.y = pos.y + .11 * (site[6] - site[5])
  pos.z = pos.z + .006
  local prop = core_vehicles.spawnNewVehicle('anticut',{
    vehicleName=name, config='vehicles/anticut/default.pc',
    pos=pos, rot=quatFromDir(vec3(site[5],site[6],0),vec3(0,0,1)),
    autoEnterVehicle=false, safeSpawn=false, cling=false
  })
  if prop then
    prop.playerUsable = false
    prop.canSave = false
  else
    log('W','SS14','Could not place '..name)
  end
end
