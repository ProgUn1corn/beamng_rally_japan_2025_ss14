-- QA profile only. Re-render recorded roof poses without any driving aids.
local M={}
local c,frame,age,ready,index,nextFrame=nil,0,0,0,1,0
local function report(s) log('I','ss14qa',s) end
-- Keep a small set of jobs. The screenshot UI receives its entire queue on
-- every progress update, even when the interface is hidden.
local batch={}
local function flush()
  for _,id in ipairs(batch) do
    local job=screenshot.getScreenshotCompletion(id)
    if not job then
      if frame>nextFrame+360 then error('timeout waiting for image '..id) end
      return false
    end
    assert(job.phase=='done','write failure '..id)
  end
  screenshot.clearScreenshotJobs()
  batch={}
  return true
end
local function place(v)
  if not commands.isFreeCamera(0) then commands.setFreeCamera() end
  local dir=vec3(v[4],v[5],v[6])
  local up=vec3(v[7],v[8],v[9])
  local r=quatFromDir(dir:normalized(),up:normalized())
  core_camera.setPosRot(0,v[1],v[2],v[3],r.x,r.y,r.z,r.w)
  core_camera.setFOV(0,c.fov)
end
local function tick(dt)
  age=age+dt
  frame=frame+1
  if age>1750 then report('Timeout') shutdown(0) return end
  if not c then
    local o=be:getPlayerVehicle(0)
    if not (scenetree.findObject('rj25_road_shirahama_0') and o) then return end
    ready=ready+1
    if ready<92 then return end
    if ui_visibility then ui_visibility.set(false) end
    c=jsonReadFile('/roof.json')
    commands.setFreeCamera()
    o:setPositionRotation(-350,-389,14,0,0,0,1)
    if o.setActive then o:setActive(0) end
    report('Roof preview '..c.folder..' frames '..#c.views)
    nextFrame=frame+42
  end
  if #batch>=40 or (index>#c.views and #batch>0) then
    if not flush() then return end
  end
  if index>#c.views then
    if frame>nextFrame+55 then report('Finished') shutdown(0) end
    return
  end
  local v=c.views[index]
  place(v)
  if frame<nextFrame then return end
  local filename=string.format('screenshots/%s/%05d',c.folder,index-1+(c.offset or 0))
  local id=screenshot.createScreenshotTracked({filename=filename,writeJPG=true,superSampling=c.ss,tiles=1,overlap=0,rescaleFactor=1,upload=false,bufferType='color',jobType='full',objectTypeWhitelistMask=0,objectTypeBlacklistMask=0,shadowCasterObjectTypeWhitelistMask=0,shadowCasterObjectTypeBlacklistMask=0})
  assert(id and id~=0,'screenshot could not be queued')
  batch[#batch+1]=id
  if index<4 or index%100==0 or index==#c.views then
    report('Roof '..index..' of '..#c.views..' job '..tostring(id)..' '..tostring(core_camera.getPosition()))
  end
  index=index+1
  nextFrame=frame+c.interval
  if c.settle[tostring(index)] then nextFrame=nextFrame+24 end
end
M.onUpdate=function(dt)
  local ok,err=pcall(tick,dt)
  if not ok then report('Roof render error '..tostring(err)) shutdown(0) end
end
M.onExtensionLoaded=function() report('SS14 motion preview loaded') end
return M
