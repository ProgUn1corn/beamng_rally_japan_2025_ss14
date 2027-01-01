# Rally Japan 2025 SS14

An unofficial reconstruction of Toyota City SSS on 8 November 2025 for BeamNG.drive. The default start is 17:45:36 JST, as saved in the World Editor. The course and bridge lights switch on automatically at dusk. The bridge reverb works at any time of day. The start and flying finish are estimates. See the [sources](work/ss14/sources.txt).

Start at **Sky Hall start** in Free Roam or select **SS14  Toyota City SSS** in Time Trials. Drive one counterclockwise lap of the oval. Circle the drums under Toyota Ohashi counterclockwise one and a half times. Return up the embankment and finish in the left lane on the bridge.

In Free Roam, **Service Park 1** starts at the factory bays beside Toyota Stadium. **Service Park 2** starts between the customer team tents in the south lot. Turn right onto the stadium road. Follow the REGROUP signs via Route 301 and Kuzumi Bridge. The untimed drive is 1.45 km from Park 1 or 1.10 km from Park 2. Choose **Sky Hall regroup** to start inside the holding area.

At the last pass under Toyota Ohashi, make a right hairpin around the chequered drums and use the same opening to reach the climb. The flying finish is between the red flag boards on the bridge. The STOP tent is about 221 m farther east.

The minimap shows the routes from both service parks through regroup to STOP. City traffic is disabled. Beyond the main area, the city uses terrain imagery and simplified scenery. The spectator locations follow the event plan and photographs. The crowd size is an estimate.

[Open the estimated route in Google Earth](work/ss14/ss14_toyota_city.kml). The optional folder shows the timing lines and nearby landmarks.

![Toyota Ohashi and the stadium](work/ss14/extra_preview.jpg)

## Local development

Keep the repository in `mods/unpacked/beamng_rallyjapan2025_ss14`. The playable level is in `mods/toyota_city_4k.zip`. The original `levels/` scaffold stays hidden.

Run the following from `work/ss14` with Python 3.12 and [these dependencies](work/ss14/requirements.txt).

```powershell
python package.py --source
python install_ss14.py
```

The first command builds a candidate under `BeamNG_Userdata/temp/ss14_qa/current/mods`. The second verifies it. Add `--install` to the second command to replace the active ZIP.

Local inputs include the original 4096 m MapNG city with PLATEAU venues or the installed SS14 ZIP with its matching `original_entries.delta`. Keep the PLATEAU building tiles `52374193`, `52374194`, `52375103` and `52375104` in `work/plateau` and `23211-bldg-188847.dds` in `work/ss14`.

[The Blender file](work/ss14/ss14_quads.blend) contains editable geometry and placeholders for installed game assets. The generator reads the Python definitions. Save Blender edits separately before regenerating the scene.

Open `work/ss14/ss14_review.html` in a local browser. Select a landmark and switch between day and night. The page reads eight race videos and two optional Astral recordings from `ref/`. The Astral videos show the previous road. The comparison page predates the dense crowd and the revised return under the bridge. The videos, telemetry and comparison page stay local.

Select **现场核对** to compare the spectator views. In **路面实测**, select **绕桶出口高差** to compare the old and new roads with the elevation survey. Drag the chart to see the corresponding race footage. Select view 33 for the ramp. In **放大地图**, use **灯位** to locate the fixtures.
