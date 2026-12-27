# Cozy bedroom at dusk

The room shown at `/room-cozy`. It is modelled in code, baked in Blender 3.4 and drawn by `src/ComicRoom`. Shared modelling helpers live in `../spiderverse-room/lib.py`.

Run these from this folder, with `B=/Applications/Blender.app/Contents/MacOS/Blender`:

1. `python3 make_art.py` draws the posters, book spines, rug and city into `art/` (needs Pillow and numpy).
2. `$B -b --factory-startup --python build_room.py` builds the room and saves `room.blend`.
3. `$B -b room.blend --python render.py -- .85 out.png "0.1,-5.0,1.75,0,.6,1.45,42"` renders a quick preview.
4. `$B -b room.blend --python bake.py -- 4096 2048 40 <folder>` bakes the textures. Use `2048 1024 12` for a fast test.
5. `python3 publish.py <folder>` compresses the result into `public/room-cozy/`.

## Walls that disappear

Every object belongs to a group: `N`, `E`, `S`, `W` (a wall and whatever stands against it), `C` (ceiling) or `core` (always visible). Use `with group('E'):` in `build_room.py` to add something to a wall.

The viewer hides a group when the camera is outside that wall. The wall positions are in both `build_room.py` and `src/ComicRoom/rooms.js`, so change them together.

`bake.py` uses the same rule to delete faces that no camera angle can see. If you widen the camera limits in `rooms.js`, widen `cams` in `bake.py` and bake again.
