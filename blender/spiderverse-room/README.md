# Comic-style NYC bedroom

Everything in the room is built by script, so it can be changed and rebaked. View it at `/room-draft`.

| File | What it does |
|---|---|
| `make_art.py` | Draws the posters, rug, globe, city view and screens into `art/` (Python + Pillow) |
| `lib.py` | Modelling helpers: boxes, tubes, lathes, cloth simulation, painterly materials |
| `build_room.py` | Places every object and light, then saves `room.blend` |
| `render.py` | Quick preview renders |
| `bake.py` | Unwraps, bakes colour and lighting separately, exports `room.glb` |
| `publish.py` | Compresses a bake into `public/room/` |

```bash
B=/Applications/Blender.app/Contents/MacOS/Blender
python3 make_art.py
$B -b --factory-startup --python build_room.py
$B -b room.blend --python render.py -- day /tmp/day.png -
$B -b room.blend --python bake.py -- 1024 512 12 /tmp/bake    # quick test
$B -b room.blend --python bake.py -- 4096 2048 48 /tmp/bake   # final
python3 publish.py /tmp/bake
```

`build_room.py` overwrites `room.blend`, so save hand edits under another name and bake that file instead.

Lighting is stored as `sqrt(light / 4)`. In `light_lamps`, red is the desk lamp, green the screens, blue the string lights and bedside lamp.
The comic look lives in `src/ComicRoom/shaders.js`.
