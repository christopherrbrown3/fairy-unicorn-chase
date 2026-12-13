# Character art

Mia rides Glender alongside 22 white unicorns. The three original Blender
rigs support the chase, collection portraits and group celebration. Each
friend keeps its own mane palette and wears one of six enamel headpieces.

![Mia, Glender and Sunny in Fairy Castle](screenshots/storybook-sunny.jpg)

[Chase view](screenshots/storybook-meadow.jpg) ·
[Water magic](screenshots/storybook-spray.jpg) ·
[All 22 friends](screenshots/storybook-party.jpg) ·
[Scenery sources](../art/scenery/README.md) · [Release history](RELEASES.md)

## Inspect the models

Run `npm run dev`, then open
`http://127.0.0.1:5173/art/characters/preview.html` (use the port Vite prints if it
differs). Drag to rotate, scroll or pinch to zoom, select Mia and Glender or a
unicorn, and toggle Gallop or Jump. The studio uses the same GLBs, materials and
animation code as the game. It is a development tool and is not included in the
production build.

The pictures below are 1024 × 768 Playwright captures from the local studio.

| Glender’s profile | Mia’s face |
| --- | --- |
| ![Glender’s new silhouette, stirrups and bridle](screenshots/storybook-profile.jpg) | ![Mia’s eyes, freckles and flower crown](screenshots/storybook-face.jpg) |

The earlier [studio view](screenshots/character-cast.png) and
[Mia close-up](screenshots/character-mia.png) document the previous design.

## Editable source and rebuilding

- `art/characters/character-masters.blend` contains the three original rigs,
  editable meshes, vertex colors, materials, face shapes, camera and lights.
- `tools/blender_characters.py` is the procedural authoring source.
- `tools/build-art.mjs` runs Blender separately and compresses the exports.
- `public/assets/models/{glender,mia,unicorn}.glb` are the shipped assets.
- `src/characters/characters.js` supplies the browser materials, palettes,
  skeleton cloning, blinking and procedural motion.

Run these commands from the project root.

```bash
npm run art:characters
npm test
npm run build
```

The art build requires Blender 5.x and was tested with Blender 5.2.1. On macOS it
finds `/Applications/Blender.app`. Elsewhere it uses `blender` on PATH. Set
`BLENDER_BIN` to override the executable. The build runs with factory startup in
a separate process, so an open Blender project is preserved.

Regeneration overwrites the master and three generated GLBs. Put durable changes
in the Python authoring source, or save manual Blender edits separately before
running it. Uncompressed intermediate files and the generated Python runner go
under ignored `output/characters/`. Compression uses the pinned
`@gltf-transform/cli@4.3.0` via npx. Its first use needs network access. Normal
game builds use the committed GLBs and do not require Blender or that CLI.

## Runtime design

Glender has a dappled chestnut coat, an ivory blaze, individually marked
socks and a golden mane and tail. The sculpt joins the barrel, croup, neck,
head and legs. The nostrils, eyelids, flank stars, bridle and quilted saddle
cloth follow the finished surface. The knees and hocks bend in opposite
directions. Each hoof rolls independently and a second tail joint follows the
dock with a delay. Mia wears a flower crown, a layered dress and a matching bow.
Her four curved swallowtail wing lobes have painted gradients, pearly
branching veins and star details.

The unicorn's five hair bands use a base color with hue and lightness
variations or a five-color rainbow. Each world selects a flower cluster,
berries, a butterfly, a star pin, an ice crest or a crown. All six options
are bound to the head in the master. The game removes five before creating
the instance's materials. Each friend has its own timing for idle movement
and blinking. The `Plume` and `Bob` shape keys blend a fuller or shorter
haircut into the same rig. The styling stays consistent in portraits and play.

The loader shares mesh geometry and gives each instance its own skeleton,
expression state and materials. Limb motion uses the imported bone bases, so
mesh compression and glTF coordinate conversion do not detach body parts.
Glender and Mia share the same body suspension. Separate wing membranes sort
independently. Their surface has interior rings to keep curved faces smooth.

Mia has sculpted cheeks, a shaped nose and lips, freckles and layered eyes.
The iris, limbal ring and eyelids conform to the face. Each arm has a forearm
and hand joint. The right palm is the origin of the water effect.

[Water magic](../src/game/water-magic.js) samples that palm and computes a
landing on the curving road for each section of the jet. Released water keeps
its own trajectory when Glender turns or jumps. The stream, instanced droplets
and splash crowns reuse three meshes. Gentle motion shows one arc and a quiet
ripple. The effect does not change speed, collection, collisions or the cooldown.

Coats and skin use soft sheen. Hair uses matching pigment and normal maps
along the strands. A second normal map gives the dress a woven surface.
Eyes and metal details receive a small shared environment map. Wings use the
world's lights and iridescence without reflecting the studio environment.
Gentle motion suppresses secondary hair, tail and wing animation. Pausing still
freezes the scene through the game's existing clock.

World replacement releases instance materials and skeleton textures while
retaining reusable geometry and tiny surface maps. Portrait rendering uses the
same character assets and disposes its own environment target afterward.

## Asset and performance boundaries

All three compressed GLBs together remain below 2 MB. The character unit test
guards that download budget, isolated scenes, skeleton joints, painted colors,
blink shapes and material counts. The decoder is bundled locally with Three.js.
Models and code join the existing complete-build offline cache.

| Asset | Triangles | Compressed bytes |
| --- | ---: | ---: |
| Glender | 75,668 | 588,480 |
| Unicorn, including all six headpieces | 77,180 | 767,776 |
| Mia | 89,958 | 596,608 |
| Total download | | 1,952,864 |

The table counts every primitive in each export. A running unicorn uses
only the selected headpiece. The two new scenery packs total 1,283,584 bytes.
The browser suite checks animated bounds, blink poses, resource cleanup,
all 22 chases, progress, menu flows, offline starts and updates. Tablet-sized
browser checks leave sustained performance on a physical iPad unverified.
