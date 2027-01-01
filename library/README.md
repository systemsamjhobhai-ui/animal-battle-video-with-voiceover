# 7X 3D library

People, props and a golden-hour beach set for vertical 3D shorts. Everything renders with three.js in headless Chromium.

- `models/people/*.glb`: 10 rigged people in metres, Y up. They open in Blender and other glTF tools.
- `src/props.js`: 6 firearm display props (outside shape only, no working parts) and 25 everyday objects, built in code.
- `src/props2.js`: 13 more objects (rocket, robot, treasure chest, bicycle and others).
- `brand/`: channel picture, banner (with and without text) and a mobile preview. Built by `src/brand.js` and `tools/art.mjs` with the Anton font (SIL OFL).
- `src/people.js`: poses. Arm and leg IK, palm direction, finger curl, holding a prop.
- `src/mat.js`: procedural PBR materials with wear, scratches and dirt.
- `src/stage.js`: lighting, shadows, ambient occlusion, volumetric fog, bloom, grade, planar-reflection floor.
- `src/beach.js`: eroded headland, animated reflective sea, foam, instanced grass and palms.

## Render

    npm install
    node tools/render.mjs "s=people&w=1920&h=1080" renders/people.jpg
    node tools/render.mjs "s=beach&w=720&h=1280" "frames/#.jpg" 0 6 24

Scenes (`s=`): `people`, `guns`, `objects`, `objects2`, `beach`, `pfp`, `banner`, `person&n=girl` (add `&view=face`), `gun&n=akRifle`, `object&n=autoRickshaw`.
Playwright with Chromium is needed.

## Sources

- The people are exports built by `tools/people.py` from MakeHuman data: npm `makehuman-data` 0.0.2 (body, clothes, hair, skins) and PyPI `makehuman` 1.3.2 (shape targets). The `makehuman-data` package labels its source files AGPL3. MakeHuman publishes its own terms for exported characters; read them before selling or redistributing the GLB files themselves.
- The source data is not stored in this repository.
- Props, materials, terrain and sea are original code. three.js is MIT.

## Black hole

    node library/space/blackhole.mjs /tmp/bh.jpg 1080 1920 && python3 library/space/grade.py /tmp/bh library/renders/space/blackhole.jpg

Traces light paths around a non-rotating (Schwarzschild) black hole. Disk colours and the nebula are artistic.

## Space images

    cd library/space && node space.mjs saturn /tmp/saturn 1080 1920 2 && python3 grade.py /tmp/saturn saturn.jpg .68

Scenes: `earth`, `saturn`, `sun`, `galaxy`, `nebula`, `planets`. `label.mjs` adds the planet names. `land.png` is made from Natural Earth public-domain data (npm `world-atlas`). In `planets`, planet sizes are to scale; distances and the Sun are not.

## Earth stops spinning (storyboard)

Shots in `src/stop.js`: `?s=stop&n=hook|body|chaos|tsunami`. The Earth shots are `space.mjs spin|ruined`. `tools/storyboard.mjs` adds the spin arrow and builds the sheet. Output is in `renders/earth-stop/`.

## Film: Earth achanak ruk gayi (37 s, 23 shots)

Shots are in `src/film.js`, acting in `src/act.js`, cut times in `tools/cut.mjs`, caption times in `tools/captions.py`.

    node library/tools/film.mjs /tmp/f 1080 1920 --workers 4      # all frames, resumes if stopped; --only a,b and --probe n for checks
    python3 library/tools/captions.py cap.ass cap.srt
    ffmpeg -framerate 30 -i /tmp/f/%04d.jpg -i library/assets/earth-stop-voice.mp3 -vf "scale=1080:1920:flags=lanczos,ass=cap.ass" -t 37 out.mp4

Captions use the Anton font as a TTF (convert `assets/anton.woff2`, pass it with `fontsdir`). Finished files are in `renders/earth-stop/film/`; the caption-free MP4 is not committed because of its size.

### Effects

`src/fx.js` holds the visual effects (smoke and fire, blasts, sparks, glass, dust ring, rain, lightning, lens pass); the `FX` table in `src/film.js` layers them on each shot, and `SUB` sets how many sub-frames are averaged for motion blur.
`tools/sfx.py voice.mp3 mix.wav sfx.wav` synthesises the sound effects and mixes them under the voice. Event times are written by hand from `tools/cut.mjs`, so change both together.

`src/hd.js` upgrades each film scene after it is built: asphalt with cracks and mirror puddles, ray-traced rooms behind windows, cloth folds and skin glow. `LOOK` in `src/film.js` sets how many windows are lit and how wet the road is.

### Buildings

`src/arch.js` has six designs (heritage, flats, brick, tower, deco, modern). A `City` collects buildings, draws each kind of part as one instanced mesh, and ties every detail to a room cell so it stays attached when the building breaks up.
Preview one with `?s=arch&film=1&n=heritage` (leave out `n` for all six). Stills are in `renders/buildings/`.
