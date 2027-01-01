-- Load one stock prop per frame without taking control from the player.
local deviceIndex = 1
local function placeCourseProp()
  local site = ss14Devices[deviceIndex]
  if not site or not be:getPlayerVehicle(0) or pending or spawned then return end
  if core_replay and core_replay.state and core_replay.state.state == 'playing' then return end
  deviceIndex = deviceIndex + 1
  local name = site[1]
  if scenetree.findObject(name) then return end
  local pos = vec3(site[2],site[3],site[4])
  local hit = castRayStatic(pos + vec3(0,0,.65),vec3(0,0,-1),1.4)
  if hit < 1.4 then pos.z = pos.z + .65 - hit end
  -- Both stock models use a corner reference node. Offset it so the
  -- centre of the base lands on the marker. Allow the cone to settle.
  local model, config = site[7], site[8]
  local half = model == 'cones' and .15 or .11
  pos.x = pos.x + half * (site[5] + site[6])
  pos.y = pos.y + half * (site[6] - site[5])
  pos.z = pos.z + (model == 'cones' and .035 or .006)
  local prop = core_vehicles.spawnNewVehicle(model,{
    vehicleName=name, config=config,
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
