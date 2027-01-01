# Rally Japan 2025 SS14

An unofficial reconstruction of Toyota City SSS on 8 November 2025 for BeamNG.drive. The default start is 16:00 JST. The course and bridge lights switch on automatically at dusk. The bridge reverb works at any time of day. The start and flying finish are estimates. See the [sources](work/ss14/sources.txt).

Start at **Sky Hall start** in Free Roam or select **SS14  Toyota City SSS** in Time Trials. Drive one counterclockwise lap of the oval. Circle the drums under Toyota Ohashi counterclockwise one and a half times. Return up the embankment and finish in the left lane on the bridge.

In Free Roam, **Service Park 1** starts at the factory bays beside Toyota Stadium. **Service Park 2** starts between the customer team tents in the south lot. Turn right onto the stadium road. Follow the REGROUP signs via Route 301 and Kuzumi Bridge. The untimed drive is 1.45 km from Park 1 or 1.10 km from Park 2. Choose **Sky Hall regroup** to start inside the holding area.

At the last pass under Toyota Ohashi, make a right hairpin around the chequered drums and use the same opening to reach the climb. The flying finish is between the red flag boards on the bridge. The STOP tent is about 221 m farther east.

The minimap shows the routes from both service parks through regroup to STOP. City traffic is disabled. Beyond the main area, the city uses terrain imagery and simplified scenery. The spectator locations follow the event plan and photographs. The crowd size is an estimate.

[Open the estimated route in Google Earth](work/ss14/ss14_toyota_city.kml). The optional folder shows the timing lines and nearby landmarks.

![Toyota Ohashi and the stadium](work/ss14/extra_preview.jpg)

## Replay performance

All 130 traffic cones are static markers with no collision. Six stock BeamNG anti-cut posts cover 32 locations. As you drive, the map moves these posts to cover the locations within 25 m of your car. A post resets when the map reuses it. The post behind the south barrier always stays static.

Earlier builds used 33 physical posts. On one PC, short Rally2 replay samples ran at 127–151 FPS with those posts alone and 31–33 FPS with 77 physical cones added. BeamNG records each physical prop as a separate vehicle.

Older replays keep the props they recorded. Reload the updated map and record a new run to test playback performance.

## Local development

Keep the repository in `mods/unpacked/beamng_rally_japan_2025_ss14`. BeamNG loads `levels/rally_japan_2025_ss14/` directly from this repository. To change the time, edit `startTime` and `time` in `main/MissionGroup/sky_and_sun/items.level.json` under that level. Reload the level to see the change.

Run the following from `work/ss14` with Python 3.12 and [these dependencies](work/ss14/requirements.txt).

```powershell
python package.py --source
python install_ss14.py
```

The first command builds, checks and installs the loose files. The second checks the installed level. The builder keeps manual edits when the generated file is unchanged. If both versions changed the same file, resolve the conflict before rebuilding. The builder removes temporary copies after a successful build.

Double-click `ss14_release.cmd` at the project root or run `python release_ss14.py` from `work/ss14` to package the current level without rebuilding it. The ZIP at `release/beamng_rally_japan_2025_ss14.zip` contains the playable level, `mainLevel.lua` and source credits. Build scripts, Blender files and reference recordings stay in the project. Use only one copy of the map in `mods`.

Keep `work/sources/mapng_city.zip` and `work/sources/last_build.json` in this project. The archive holds the original 4096 m MapNG city with PLATEAU venues. The JSON file lets the builder detect manual edits. Keep the PLATEAU building tiles `52374193`, `52374194`, `52375103` and `52375104` in `work/plateau` and `23211-bldg-188847.dds` in `work/ss14`.

[The Blender file](work/ss14/ss14_quads.blend) contains editable geometry and placeholders for installed game assets. The generator reads the Python definitions. Save Blender edits separately before regenerating the scene.

Open `work/ss14/ss14_review.html` in a local browser. Select a landmark and switch between day and night. The page reads eight race videos and two optional Astral recordings from `ref/`. The Astral videos show the previous road. The comparison page predates the dense crowd and the revised return under the bridge. The videos, telemetry and comparison page stay local.

Select **现场核对** to compare the spectator views. In **路面实测**, select **绕桶出口高差** to compare the old and new roads with the elevation survey. Drag the chart to see the corresponding race footage. Select view 33 for the ramp. In **放大地图**, use **灯位** to locate the fixtures.
