# Bedroom for the home page

A 3.1 × 3.9 m attic bedroom, built entirely by script, shown by `src/ComicRoom` on the home page.

| File | What it does |
| --- | --- |
| `art_src/`, `make_art.py` | Draws every poster, book spine, the view from the window, the globe map and the Macintosh screens (SVG, rendered with headless Chrome) into `art/` |
| `props.py` | Objects: cat, Macintosh, television and console, record player, basketball hoop, boombox, plants, books, trainers and so on |
| `lib.py` | Small modelling toolkit on top of bmesh |
| `build_room.py` | Layout, walls, lamps, and the list of clickable spots with their camera positions. Writes `room.blend` |
| `render.py` | Quick Cycles previews with the walls that would block the view hidden |
| `overlaps.py` | Lists objects that sink into or pass through each other, with the line in `build_room.py` that placed them. `$B -b room.blend --python overlaps.py -- 10` shows those deeper than 10 mm |
| `bake.py` | Unwraps, bakes colour and light, removes faces no camera can see, exports `room.glb` and `room.json` |
| `bake_sun.py` | Bakes the low sun of the afternoon and the early morning onto the room that is already published, without unwrapping it again |
| `hpc/` | Runs `bake.py` on an A100 of NYU Abu Dhabi's Jubail cluster and brings the result back |
| `publish.py` | Compresses a bake into `public/room-cozy`, plus half-size textures for phones. Needs `cwebp` (`brew install webp`) for the smallest files |

## Change something

```bash
cd blender/cozy-room
B=/Applications/Blender.app/Contents/MacOS/Blender

# only when the artwork changed (add NE_JSON=<natural earth ne_110m_admin_0_countries.geojson> to redraw the globe)
python3 make_art.py /tmp/room-art
# only the book spines (BOOKS in art_src/bits.py) the corkboard cards (art_src/pins.py) and the small prints (art_src/extras.py: card game, medals, calendar page). The rest of the atlas stays as it is
python3 make_art.py /tmp/room-art pins
# only the view from the window (art_src/town.py). It is not part of the bake, so this is all it needs
python3 make_art.py /tmp/room-art street && python3 publish.py street

$B -b --factory-startup --python build_room.py
$B -b room.blend --python render.py -- 1 /tmp/front.png "0.1,-5,1.75,0,.45,1.4,42"   # x,y,z, look x,y,z, field of view. DAY=1 in front shows midday
$B -b room.blend --python bake.py -- 4096 2048 48 /tmp/bake                            # 12 to 30 minutes on an M1
python3 publish.py /tmp/bake
```

`bake.py -- 1024 512 4 /tmp/bake` makes a rough version in about two minutes.

The light of the afternoon and of the early morning is baked separately, onto the published room. A bake on the cluster includes it. After a bake on the Mac, do this with the same `room.blend` (about 2 minutes each):

```bash
$B -b room.blend --python bake_sun.py -- late 2048 48 /tmp/sun && $B -b room.blend --python bake_sun.py -- dawn 2048 48 /tmp/sun && python3 publish.py sun /tmp/sun
```

### Bake on the cluster instead

A full-quality bake takes about 2 minutes on an A100, and 2.5 minutes with the upload and download (plus any wait in the queue).

Sign in once and leave that terminal open. The bakes share its connection, so they need no password:

```bash
ssh -M -S ~/.ssh/jubail.sock -o ServerAliveInterval=60 -J <NetID>@hpc.abudhabi.nyu.edu:4410 <NetID>@jubail.abudhabi.nyu.edu
```

Then, after every `build_room.py`:

```bash
HPC_HOST=jubail HPC_SSH="-S $HOME/.ssh/jubail.sock" hpc/bake.sh /tmp/bake && python3 publish.py /tmp/bake
```

- `bake.sh` sends `room.blend` and `bake.py` to a new folder in `/scratch/$USER/room-bake` and starts `bake.sbatch`: one job that unwraps on the CPU, runs the light passes in four processes on the same GPU, exports, and bakes the low sun onto the result.
- The cluster has Blender 4.1. It ships no ready-made code for the A100, so the very first bake spent 4.5 minutes compiling it. The result is kept in `room-bake/cache`. If that is lost, or the GPU driver changes, one bake is slow again.
- Every bake leaves about 0.6 GB in its folder there. Delete old ones now and then, but keep `cache`.

To swap one picture for another of the same shape, save it as `art_src/pictures/<name>.webp` (names are in `art/atlas.json`) and run `python3 swap_art.py`. That needs no bake.

The mirror by the door is not a picture: its glass is exported as `mirror__S`, and `src/ComicRoom/Mirror.js` draws the room a second time from behind it whenever it is in view.

The loading screen sketches the room before it arrives. After moving large things, capture the lines again with `sketch_capture.js` (instructions inside) and run `python3 sketch.py <folder with the two pictures>`.

## How the pieces fit

- Everything belongs to a wall group (`N`, `E`, `S`, `W`, ceiling `C`) or `core`. A wall dissolves when the camera is outside it.
- Lamps are baked one group at a time as brightness only (`light_lamps`: lamps, fairy lights, bedside; `light_extra`: room fill, neon, Macintosh and television). The site colours, dims and switches them (`src/ComicRoom/room.js`).
- Which lamp is in which group (`build_room.py`, `light(...)`): wall, desk and floor lamp in `lamps`; the garlands and the tiny lights on the bookcase in `fairy`; salt lamp, mushroom lamp on the ladder shelf and lava lamp between the books in `bedside`.
- Every lamp in `lamps` and `bedside` also has its own switch. `bake.py` bakes them one by one (`OWN`, by the name of their light), adds up the ones that start switched on for `light_lamps` (so not the floor lamp), and stores them apart in `light_each1` (wall, desk, floor) and `light_each2` (salt, mushroom, lava). The site fetches those two a few seconds after the room appears, or on the first click on a lamp. The order is the order of `on` in `room.js`.
- When only lights changed, `STAGE=pass PASSES=<names>` and then `STAGE=lights` on the `prep.blend` of the last bake is enough. The model and its unwrap stay as they are.
- Stickers on the Macintosh: `art_src/pictures/sticker_*.webp` with a transparent background. `python3 art_src/stickers.py` finds their outlines, `swap_art.py` puts the pictures in the atlas, and `sticker(...)` in `props.py` places them. A new outline or place needs a new bake.
- The sunny times are the exception. `light_day` (midday) holds the sun and sky in colour and replaces the window light. `light_late` (afternoon) holds a lower sun, its bounced light and the glow of the window as brightness only, coloured by `low.late` in `room.js`. `light_dawn` (early morning) is the same with the sun from the other side, coloured by `low.dawn`. They and `street_day` are only downloaded when they are needed.
- The room opens at the time of day it is in Abu Dhabi, worked out from sunrise and sunset in `src/components/Room/daytime.js`, and follows it until somebody picks another time.
- The view from the window is five flat sheets behind the glass: the far city, the town, the big house, the garden, and a tree close by (`art_src/town.py`). The houses are drawn as solids at an angle. `art_src/street.py` has the drawing tools and an earlier view, a street with a big tree. `streetFragment` in `shaders.js` looks each up where the line of sight meets it, so they shift as the room turns, sways the leaves and adds snow, rain and night. Dusk and the day share one mask (`street_mask`): what is solid, and where snow settles. `python3 art_src/town.py <folder>` previews it from two places. Sizes and distances are in `LAYERS`, and repeated in the shader.
- The page of the wall calendar (`wallcalendar` in `props.py`) is printed by the site: `src/ComicRoom/Calendar.js` draws this month and crosses out the days that have passed. Its place in the atlas is `calendar` in `room.js`; change that if the atlas is packed again. The hands of the alarm clock follow the wall clock.
- The wax in the lava lamp is `lavaFragment` in `src/ComicRoom/shaders.js`. The lamp itself is baked still.
- A corkboard card is a drawing in `art_src/pins.py`, a place on the board in `props.py` and a link in `src/data/pinnedProjects.js`, all under the same name.
- `with sway(...)` and `with breathe(...)` store how much each point moves; `with part(name, pivot)` exports a piece that moves by itself (clock hands, record, football, basketball and its net, and the paper planes with their threads, and the blades and paper strips of the fan: `src/ComicRoom/Net.js`, `PaperPlanes.js` and `Fan.js`).
- `spot(name, lo, hi, cam, look)` marks something clickable. What a click does lives in `src/components/Room/RoomHero.js`.
- Glowing things are `glow(kind, ...)` with `emit='<kind>__<group>'`. Lamps are listed under `glow` in `room.js`; the window (`city`, after the first view it had), skylight (`sky`), Macintosh (`screen`) and television (`tv`) have their own shaders. The game on the television is `src/ComicRoom/TvScreen.js`.
- The first version of this room is on the branch `feature/cozy-room-v1`.
