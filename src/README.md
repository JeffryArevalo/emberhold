# Emberhold: Survive the Frost

A complete survival settlement game in 3D, in one HTML file. No ads, no payments, no waiting timers, works offline after loading. It runs on phones, tablets and computers in every browser with WebGL2.

You are the Keeper of the Great Furnace. Six people have made it over the pass. Keep them warm, build a home in the snow, survive the Great Frost and light the Aurora Beacon. Afterwards an endless winter.

## Build
`node src/build.mjs` puts everything into `index.html`. Never edit `index.html` by hand. `index.html?test` lets test scripts reach the parts of the game through `window.EH`.

The page is ordered so that something happens at once: loading picture, then the code, then the large parts in small pieces (`Parts` in `js/util.js`). The loading bar grows with every piece, and the drawing programs are prepared while the rest still arrives.

`node src/test/bots.mjs` plays 120 whole winters without a screen and shows whether the game is fair: careful players win, careless ones struggle, doing nothing loses on day 4.

## Code (`js/`)
| file | what |
|---|---|
| util, data, story | helpers, every number and word of the rules, the stories |
| sim | the rules. Knows nothing about the screen, runs in Node. `Sim.read` checks a saved settlement before it is used |
| nav | roads and finding the way |
| paint | the painter: WebGL2, own small engine. One picture is one list of numbers |
| stage | the canvas and the beat. When a phone saves power, a helper (worker) draws and keeps 60 pictures per second. If the chip is slow the picture gets a little coarser instead of slower |
| world, sky | land, trodden snow, long shadows of the Furnace, light and weather |
| scene, crowd, folk | what stands where, what everybody does, how people and animals move |
| cam | the camera and the fingers |
| show, realm, atlas | living stories in the settlement, the map as a land of its own |
| ui, tale, sheet, faces | panels, stories and questions, signs above houses, portraits |
| score, audio | the music written as text, and the band that plays it live |
| main | start, saving, the clock, what fingers do |
| models, detail, peaks, icons, pics, samples, voice | made by the tools below, not by hand |

## Art (`art/`), needs Blender 4.5 (path in `BLENDER`) and Python with numpy and Pillow
- `python src/art/make.py [names]` builds the models (kit, parts, models to models4, folk, places, icons) and packs them.
- `python src/art/detail.py` surface structures, `python src/art/peaks.py` the mountains.
- `node src/art/photo.mjs icons|houses|heads`, then `python src/art/pics.py`: the pictures of the interface, taken by the game's own painter.
- `python src/art/logo.py` the name, `python src/art/logo.py icon` the sign of the game.
- `node src/art/first.mjs` the picture behind the loading bar, `node src/art/cards.mjs [folder]` the preview picture for links and the website card. Both take their pictures from the finished game, so build first.

The `.mjs` tools need Chrome and playwright-core (`PLAYWRIGHT` = path of a file next to its `node_modules`).

## Sound (`audio/`)
`python src/audio/make.py [names]` calculates all instruments and noises. `python src/audio/voice.py <folder of the voice model>` speaks the storyteller and the people. Both need numpy and ffmpeg.

## Rules for new things
- Own names and own shapes. Chunky bevelled pieces, thick snow, warm windows, blue shadows. The sign for health is a heart with a leaf, never a red cross.
- No long dashes in texts. No text may promise something the rules do not do.
- Look at new things on a small phone (320 wide), a normal phone, sideways, on a tablet and on a computer.

## Licences of things from others
Fonts: Kreon and Cabin (SIL Open Font License, texts in `fonts/`). Voices: spoken with the open Kokoro voice model (Apache 2.0). Everything else was made for this game.
