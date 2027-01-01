-- Local QA only. Read existing replay wheel axes, don't drive or record a video.
local M={}
local stage,time,ready=0,0,0
local last,prev,logged,deadline=-1,-1,-1,0
local run,logdata={},{}
local function report(s) log('I','ss14trace',s) end
local function finish(s)
  report('Trace result '..s..' samples '..#run)
  if #run>0 then jsonWriteFile('/ss14_trace.json',run,false) end
  jsonWriteFile('/ss14_audio_marks.json',logdata,false)
  stage=3
  shutdown(0)
end
local function audio(at)
  local p=vec3(core_camera.getPosition())
  local a={pos={p.x,p.y,p.z},t=at}
  -- Query the engine's own active sound list, without capturing system audio.
  local ok,s=pcall(Engine.Audio.getActiveSources)
  if ok then
    local names={}
    local k=0
    if type(s)=='table' then
      for key,v in pairs(s) do
        k=k+1
        local str=dumps(v)
        if k<=2 and #logdata<3 then a.sample=string.sub(str,1,1500) end
        if (str..tostring(key)):lower():find('snapshot') or (str..tostring(key)):lower():find('bridge') then
          names[#names+1]=tostring(key)..' '..string.sub(str,1,760)
        end
      end
    end
    a.active=names
    a.count=k
    a.sourceType=type(s)
  else a.failed=tostring(s) end
  logdata[#logdata+1]=a
end
local function tick(dt)
  if stage==3 then return end
  time=time+dt
  if time>275 then finish('watchdog') return end
  if stage==0 then
    if not (scenetree.findObject('rj25_road_shirahama_0') and be:getPlayerVehicle(0)) then return end
    ready=ready+1
    if ready<93 then return end
    stage=1
    deadline=time+28
    local r=core_replay.loadFile('/replays/ss14_reference.rpl',true)
    report('Opening replay '..dumps(r))
    return
  end
  local st=core_replay.state
  if st.state~='playback' then
    if stage==2 then finish('end of playback') return end
    if time>deadline then finish('failed to load') return end
    if time+25>deadline then core_replay.onUiWaitingState(true) end
    return
  end
  local t=st.framePositionSeconds or st.positionSeconds
  local veh=be:getPlayerVehicle(0)
  if not veh or veh:getWheelCount()<4 then
    if time>deadline and stage==1 then finish('no wheels') end
    return
  end
  if stage==1 then
    report('Model '..tostring(veh:getJBeamFilename())..' wheels '..veh:getWheelCount()..' duration '..st.totalSeconds..' position '..st.positionSeconds..' frame '..tostring(t))
    for i=0,3 do report('axis '..i..' '..dumps(veh:getWheelAxisNodes(i))) end
    stage=2
    core_replay.pause(false)
    core_replay.setSpeed(1.5)
  end
  if st.paused and t<st.totalSeconds-.2 then core_replay.pause(false) end
  if t>=st.totalSeconds-.065 then finish('complete') return end
  if t-last<.009 then return end
  local o=vec3(veh:getPosition())
  local f=vec3(veh:getDirectionVector())
  local v={t,st.positionSeconds,o.x,o.y,o.z,f.x,f.y,f.z}
  for i=0,3 do
    local ax=veh:getWheelAxisNodes(i)
    local p=(vec3(veh:getNodePosition(ax[1]))+vec3(veh:getNodePosition(ax[2])))*.5+o
    v[#v+1]=p.x;v[#v+1]=p.y;v[#v+1]=p.z
    v[#v+1]=p.z+.25-castRayStatic(p+vec3(0,0,.25),vec3(0,0,-1),2.)
  end
  run[#run+1]=v
  if t-prev>.45 then audio(t) prev=t end
  if math.floor(t/12)>logged then
    logged=math.floor(t/12)
    report('At '..t..' s, '..#run..' samples, vehicle '..tostring(o))
  end
  last=t
end
M.onUpdate=function(dt)
  local ok,err=pcall(tick,dt)
  if not ok then finish(tostring(err)) end
end
M.onExtensionLoaded=function() report('Replay wheel reader ready') end
return M
