-- Offline only. Alternate identical camera moves with and without the
-- map's own SFXSpace in range. No changes to the saved level or system mixer.
local M={}
local test,t,slot,epoch,frame,instances,at={},0,0,0,0,{},0
local reference=false
local marks={}
local function report(s) log('I','ss14pulse',s) end
local function toggle(task)
  local o=scenetree.findObject(task.name)
  local pos=instances[task.name]
  local z=task.phase==2 and 180 or 0
  if math.abs(o:getPosition().z-(pos.z+z))>.01 then
    o:preApply()
    o:setPosition(vec3(pos.x,pos.y,pos.z+z))
    o:postApply()
  end
  assert(math.abs(o:getPosition().z-pos.z-z)<.01)
  report(task.handle..' phase '..task.phase..' z '..o:getPosition().z..' '..o:getField('soundAmbience',0))
end
local function setup()
  local o=scenetree.findObject('rj25_ohashi_under') or scenetree.findObject('Level_Tunnel_B')
  if not o then return false end
  reference=o:getName()=='Level_Tunnel_B'
  local function record(handle,box,inPt,outPt)
    local obj=scenetree.findObject(box)
    instances[box]=vec3(obj:getPosition())
    for phase=1,3 do
      for j=0,6 do
        local pt=j%2==1 and inPt or outPt
        test[#test+1]={name=box,handle=handle,phase=phase,step=j,x=pt.x,y=pt.y,z=pt.z}
      end
    end
  end
  if reference then
    local pos=o:getPosition()
    record('stock','Level_Tunnel_B',pos,pos+vec3(0,0,27))
  else
    -- Inside at driver height, then directly on the upper deck or
    -- beyond the short tunnel. Keep the same listener locations for A/B/A.
    record('donut','rj25_ohashi_under',vec3(-4.5608,212.3366,13.3302),vec3(-20.934,209.6032,19.4661))
    record('turn','rj25_ohashi_under',vec3(-65.1809,208.6884,13.6813),vec3(-69.7801,213.484,19.3224))
    record('kuzumi','rj25_kuzumi_under',vec3(-139.9644,-178.2782,12.832),vec3(-140.4387,-152.2827,13.0645))
  end
  local extra={}
  for _,tag in ipairs({'snapshot:>Level Bridge A','snapshot:>Level Under Bridge','event:>Snapshot_Trigger'}) do
    local d=scenetree.findObject(tag)
    if d then
      extra[tag]={name=d:getName(),class=d:getClassName(),id=d:getId()}
      pcall(function() extra[tag].fields=d:serialize(true,0) end)
    end
  end
  extra.audio=Engine.Audio.getEnvironmentRaycastInfo()
  pcall(function() jsonWriteFile('/ss14_sound_capabilities.json',extra,false) end)
  return true
end
local function tick(dt)
  t=t+dt
  if t>200 then shutdown(0) return end
  if slot==0 then
    if not be:getPlayerVehicle(0) then return end
    frame=frame+1
    if frame<105 or not setup() then return end
    slot=1;epoch=t
    commands.setFreeCamera()
  end
  local s=test[slot]
  if not s then return end
  if not s.data then
    if s.step==0 then toggle(s) end
    s.data={}
  end
  local q=quatFromDir(vec3(0,1,0),vec3(0,0,1))
  core_camera.setPosRot(0,s.x,s.y,s.z,q.x,q.y,q.z,q.w)
  local ell=t-epoch
  if ell-at>=.028 then
    local st=Engine.Audio.getAudioStats()
    local x,y,z=SFXSystem.getPositionXYZ()
    local gap=math.sqrt((x-s.x)^2+(y-s.y)^2+(z-s.z)^2)
    s.data[#s.data+1]={ell,st.memCurrent,st.channels,st.realChannels,st.cpuDsp,gap}
    at=ell
  end
  if ell>(s.step==0 and 2.63 or 1.39) then
    local a=s.data[#s.data]
    report(s.handle..' '..s.phase..' '..s.step..' FMOD '..a[2]..' '..a[3]..' '..a[4]..' offset '..a[6])
    marks[#marks+1]=s
    slot=slot+1;epoch=t;at=0
    if not test[slot] or s.step==6 then
      jsonWriteFile(reference and '/ss14_pulse_stock.json' or '/ss14_pulse_map.json',marks,false)
      if not test[slot] then
        report('Completed '..#marks)
        shutdown(0)
      end
    end
  end
end
M.onUpdate=function(dt)
  local ok,err=pcall(tick,dt)
  if not ok then report('Error '..tostring(err));shutdown(0) end
end
return M
