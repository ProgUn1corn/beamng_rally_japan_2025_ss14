-- Included only by Toyota City. A SpawnSphere places the vehicle's
-- reference node. Use the front centre of the car for the white mark.
local startMark, startAxis = ss14Mark, ss14Axis
local startLeft = vec3(-startAxis.y, startAxis.x, 0)
local staged, replacing, pending, spawned

local function frontCentre(car)
  local box = car:getSpawnWorldOOBB()
  return (vec3(box:getPoint(0)) + vec3(box:getPoint(3))) * 0.5
end

function M.onBeforeVehicleReplaced(id)
  replacing = nil
  if staged ~= id or be:getPlayerVehicleID(0) ~= id then return end
  local car = be:getPlayerVehicle(0)
  if car and car:getVelocity():length() < 0.1 then
    local gap = frontCentre(car) - startMark
    if math.abs(gap:dot(startAxis)) < 0.15 and math.abs(gap:dot(startLeft)) < 0.15 then
      replacing = id
    end
  end
end

function M.onVehicleSpawned(id)
  local obj = be:getObjectByID(id)
  local model = obj and obj:getJBeamFilename()
  if model == 'anticut' or model == 'cones' then return end
  -- BeamNG writes the final orientation after this hook. The first
  -- update still reads the old transform when replacing a vehicle.
  spawned = id
  pending = nil
end

local function positionStartCar()
  if spawned then
    pending, spawned = spawned, nil
    return
  end
  local id, wasStaged = pending, replacing == pending
  pending, replacing = nil, nil
  local car = be:getPlayerVehicle(0)
  if not car or car:getID() ~= id then return end
  staged = nil
  if core_replay and core_replay.state and core_replay.state.state == 'playback' then return end
  if car:getJBeamFilename() == 'unicycle' then return end
  local p = car:getPosition()
  local rel = p - startMark
  if math.abs(rel.z) > 2 or math.abs(rel:dot(startLeft)) > 1 or math.abs(rel:dot(startAxis)) > 5 then return end
  local anchor = scenetree.findObject('spawn_default')
  if not anchor then return end
  local offset = p - anchor:getPosition()
  if not wasStaged and offset.x*offset.x + offset.y*offset.y > 0.12*0.12 then return end
  if car:getDirectionVector():dot(startAxis) < 0.999 then return end
  local gap = startMark - frontCentre(car)
  gap.z = 0
  -- Park just inside the 81 mm stripe, allowing for suspension settling.
  gap = gap - startAxis*0.014
  if gap:length() > 3 then return end
  staged = id
  if gap:length() < 0.005 then return end
  local r = quat(anchor:getRotation())
  local target = p + gap
  -- The destination may be slightly higher across the crown of the lane.
  -- Keep it clear of the road during the initial placement.
  target.z = target.z + 0.035
  car:setPositionRotation(target.x, target.y, target.z, r.x, r.y, r.z, r.w)
end

