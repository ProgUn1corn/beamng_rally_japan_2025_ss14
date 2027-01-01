local M={}
local t,dtTotal,idx,count = 0,0,0,0
local done=false
local runs,limit
local function report(s) log('I','ss14qa',tostring(s)) end
local race, lastGate, stamps
local function beginRace(o)
  local filename = '/levels/rally_japan_2025_ss14/quickrace/toyota_ss14.race.json'
  local qr = require('/lua/ge/extensions/scenario/quickRaceLoader')
  local tracks = qr.getTracks({filename},'rally_japan_2025_ss14','rally_japan_2025_ss14')
  assert(#tracks==1 and tracks[1].raceFile and not tracks[1].closed and tracks[1].lapCount==1)
  report('Time Trial '..tracks[1].name..'  '..tracks[1].raceFile)
  race=require('/lua/ge/extensions/gameplay/race/race')()
  race:setPathFile(filename)
  local st=race.path.startPositions.objects[race.path.defaultStartPosition]
  local y=st.rot*vec3(0,1,0)
  report('Time Trial spawn '..tostring(st.pos)..' forward '..tostring(y))
  assert(y.x>.97 and y.y>.158 and y.y<.18)
  race.useLapTimesApp=false
  race.useWaypointAudio=false
  race:setVehicleIds({o:getID()})
  race:startRace()
  lastGate=-1
  stamps={}
end
local function watchRace(o,dt)
  if not race then return end
  race:onUpdate(dt)
  local state=race.states[o:getID()]
  local id=state.currentSegments[1]
  if state.complete or id~=lastGate then
    local to=id and race.path.config.graph[id].targetNode
    local gate=to and race.path.pathnodes.objects[to].name or ''
    if state.complete then gate='COMPLETE' end
    report('Time Trial '..#stamps..' next '..gate..' at '..race.time)
    stamps[#stamps+1]={t=race.time,target=gate}
    lastGate=id
    if state.complete then
      jsonWriteFile('/trial_'..(runs[idx].qaTag or '')..'pass.json',stamps,true)
      race=nil
    end
  end
end
M.reportDone = function() done=true end
local function tick(dt,sim)
  t=t+dt
  if t>630 then report('Timeout') shutdown(0) return end
  local o=be:getPlayerVehicle(0)
  if not (o and scenetree.findObject('rj25_road_shirahama_0')) then return end
  count=count+1
  if count<82 then return end
  if not runs then
    ui_visibility.set(false)
    runs=jsonReadFile('/ss14_drive.json')
    report('Loaded '..#runs..' tests, '..tostring(o:getField('partConfig',0)))
    if runs[1].timeOfDay then
      core_environment.setTimeOfDay({time=runs[1].timeOfDay,play=false})
    end
    local config=runs[1].expectedConfig
    if config then
      assert(tostring(o:getField('partConfig',0)):find(config,1,true),'Unexpected test car')
    end
    done=true
  end
  dtTotal=dtTotal+(sim or 0)
  if idx>0 and runs[idx].timed and dtTotal>0.95 and not runs[idx].timerStarted then
    beginRace(o)
    runs[idx].timerStarted=true
  end
  if race then watchRace(o,sim or 0) end
  if done or dtTotal > limit+3 then
    if race then
      report('Unfinished Time Trial, gates '..#stamps)
      jsonWriteFile('/trial_'..(runs[idx].qaTag or '')..'missing.json',stamps,true)
      race=nil
    end
    if not done then report('Incomplete '..runs[idx].name) end
    done=false
    idx=idx+1
    if idx>#runs then report('Finished') shutdown(0) return end
    local run=runs[idx]
    dtTotal,limit=0,run.duration
    report('Driving '..run.name..' duration '..limit)
    o:queueLuaCommand('if not ss14sensor then extensions.load("ss14sensor") end ss14sensor.start('..idx..')')
  end
  if count%180==0 then report('Progress '..dtTotal..' pos '..tostring(o:getPosition())..' km/h '..o:getVelocity():length()*3.6) end
end
M.onUpdate=function(dt,sim)
  local ok,err=pcall(tick,dt,sim)
  if not ok then report('Error '..tostring(err)) shutdown(0) end
end
M.onExtensionLoaded=function() report('Drive test loaded') end
return M
