-- Only for the isolated QA profile. Run the same ScriptAI entry used on
-- the course. Images are taken in slow motion, at measured simulation times.
-- Position and attitude come from BeamNG.
local M={}
local cfg, frames, pending=nil,{},{}
local ready, real, age, phase, lastY=0,0,0,0,-1e6
local done=false
local function report(s) log('I','ss14qa',s) end
local function clear()
  for _,id in ipairs(pending) do
    local job=screenshot.getScreenshotCompletion(id)
    if not job then return false end
    assert(job.phase=='done','write failed '..id)
  end
  screenshot.clearScreenshotJobs()
  pending={}
  return true
end
local function camera(o)
  local p=o:getPosition()
  local x,y,z=p.x,p.y,p.z
  local elev=math.min(4.25,math.max(0,(y-281.48)*.12))
  local eye=vec3(cfg.eye[1],cfg.eye[2],cfg.eye[3])
  -- The camera follows the line of the road. Do not follow pitch or heave.
  local target=vec3(x,y+.23,13.113+elev)
  local rot=quatFromDir((target-eye):normalized(),vec3(0,0,1))
  if not commands.isFreeCamera(0) then commands.setFreeCamera() end
  core_camera.setPosRot(0,eye.x,eye.y,eye.z,rot.x,rot.y,rot.z,rot.w)
  core_camera.setFOV(0,cfg.fov)
  return p
end
local function grab(o,p)
  local n=#frames
  local id=screenshot.createScreenshotTracked({
    filename=string.format('screenshots/%s/%05d',cfg.name,n),writeJPG=true,superSampling=cfg.ss,
    tiles=1,overlap=0,rescaleFactor=1,upload=false,bufferType='color',jobType='full',
    objectTypeWhitelistMask=0,objectTypeBlacklistMask=0,shadowCasterObjectTypeWhitelistMask=0,shadowCasterObjectTypeBlacklistMask=0
  })
  assert(id and id~=0,'frame could not be queued')
  pending[#pending+1]=id
  local speed=o:getVelocity():length()*3.6
  frames[n+1]={age,p.x,p.y,p.z,speed,o:getDirectionVector().z}
  if n%50==0 or n<5 then report('Side '..n..' at '..age..' y '..p.y..' km/h '..speed..' fov '..core_camera.getFovDeg()) end
  lastY=p.y
end
M.reportDone=function() done=true end
local function tick(dt,sim)
  real=real+dt
  if real>245 then report('Timeout '..phase) shutdown(0) return end
  local o=be:getPlayerVehicle(0)
  if not (o and scenetree.findObject('rj25_road_shirahama_0')) then return end
  ready=ready+1
  if ready<100 then return end
  if not cfg then
    cfg=jsonReadFile('/ss14_drive.json')[1]
    report('Side camera '..cfg.name..' '..tostring(o:getField('partConfig',0)))
    -- Identify a warning emitted by the vehicle loader separately from the level.
    local bundle=core_vehicle_manager.getVehicleData(o:getID())
    local data=bundle and bundle.vdata
    for key,part in pairs((data and data.flexbodies) or {}) do
      if part.mesh=='' or part.originalMesh=='' then
        report('Blank flexbody '..tostring(key)..' origin '..tostring(part.partOrigin)..' groups '..dumps(part.group)..' nodes '..tostring(#(part._group_nodes or {})))
      end
    end
    ui_visibility.set(false)
    camera(o)
    o:queueLuaCommand('if not ss14sensor then extensions.load("ss14sensor") end ss14sensor.start(1)')
    return
  end
  age=age+(sim or 0)
  local p=camera(o)
  if phase==0 and p.y>=cfg.from-3. and p.y<cfg.from+5 and p.x< -70 and o:getVelocity().y>8 then
    -- Physics stepping counts graphics updates in this build. Read the
    -- simulation clock in slow motion and check against the wheel log later.
    simTimeAuthority.setInstant(.045)
    report('Slow motion '..age..' pos '..tostring(p))
    phase=1
  end
  if phase==1 then
    if #pending>=30 and not clear() then return end
    if p.y>cfg.to or #frames>=cfg.limit then
      if not clear() then return end
      jsonWriteFile('/poses_'..cfg.name..'.json',frames,false)
      report('Side capture '..#frames..' done')
      phase=2
      simTimeAuthority.setInstant(1.)
      return
    end
    if p.y<cfg.from then return end
    local nextTime=frames[1] and (frames[1][1]+#frames/cfg.hz) or age
    if age>=nextTime-.00076 and p.y>lastY+.0001 then
      grab(o,p)
    end
    return
  end
  if done or age>cfg.duration+3 then
    report('Finished at '..age..' position '..tostring(p)..' frames '..#frames)
    shutdown(0)
  end
end
M.onUpdate=function(dt,sim)
  local ok,err=pcall(tick,dt,sim)
  if not ok then report('Capture stopped '..tostring(err)) shutdown(0) end
end
M.onExtensionLoaded=function() report('Side view loaded') end
return M
