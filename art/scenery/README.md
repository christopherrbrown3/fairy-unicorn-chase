# Storybook scenery

The two editable Blender files contain 48 original meshes. Each mesh
has its own origin and a point color attribute called `Pigment`. Use Material
Preview or Solid with Vertex color enabled. The display positions, lights and
camera belong only to the editable masters.

| Editable master | Models | Game file | Rebuild |
| --- | ---: | --- | --- |
| [storybook.blend](storybook.blend) | 35 | [808,104 bytes](../../public/assets/models/scenery/storybook.glb) | `npm run art:storybook` |
| [landmarks.blend](landmarks.blend) | 13 | [475,480 bytes](../../public/assets/models/scenery/landmarks.glb) | `npm run art:landmarks` |

| Candy Carnival | Coral Lagoon |
| --- | --- |
| ![Ferris wheel and sweets on the opening stretch](../../docs/screenshots/storybook-carnival.jpg) | ![A turtle gliding past the reef](../../docs/screenshots/storybook-underwater.jpg) |

## Rebuild

Run the corresponding command from the repository root with Blender 5.x installed.
Set `BLENDER_BIN` if Blender is outside the usual macOS application directory
or executable search path. The first compression run needs network access for
`@gltf-transform/cli@4.3.0`.

The builder combines [the shared geometry helpers](../../tools/blender_scenery.py)
with [storybook](../../tools/blender_storybook.py) or
[landmarks](../../tools/blender_landmarks.py) and runs the result in a separate
Blender process. The landmark script bakes local occlusion into the painted
colors with short rays cast around each vertex.

It stages the files under ignored `output/` and replaces the master and game
pack on success. Keep permanent edits in the authoring script or save manual
Blender changes under a separate name. Ordinary game builds read the compressed
packs directly.

## Placement and motion

- The authoring helpers use metres with Y up and positive Z facing the viewer. The exporter writes each mesh at its local pivot before arranging the Blender display. The `sails` mesh rotates around its own hub on the mill.
- The Ferris wheel turns around a hub 8.74 metres above its base. Ten cabins hang 5.62 metres from the hub. Their centers follow the rotating hooks while the cabin floors stay nearly level.
- Sea turtles bank as they glide. Jellyfish pulse and drift among kelp fronds. The snow lodge and gingerbread shop use different roof trim, windows and porch details.
- [Storybook](../../src/worlds/storybook.js) loads shared templates and keeps the glTF quantization transform. Each track section owns its instance buffers. A seeded layout gives each bank distinct groves, open spaces and landmarks on every visit.
- Camera culling skips distant and off-screen plants while keeping nearby shadow casters. The dark patches below buildings and trees remain in Gentle picture quality.
- Gentle motion gives the scenery clock a fixed time. Visibility and the guide star still follow the chase. The logs and lily-pad puddles use the course's existing jump triggers.
- [The original zebra models](zebra/) remain in their own pack.

Run `npm test` after changes. The tests decode both production GLBs, exercise every template and check colors, placement, motion, culling and disposal. Use `npm run build` and `npm run test:browser` to check the complete game.
