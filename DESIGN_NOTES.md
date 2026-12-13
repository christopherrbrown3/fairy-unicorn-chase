# Creative decisions

## Storybook graphics refresh

The clearest view during play is from behind Mia. The shape of her new
swallowtail wings, the bows in her hair and Glender’s tail, and the layered
golden curls are visible from that angle. The wider title and catch views
show the sculpted faces. Each of the 22 friends combines a distinct mane
palette with one of six headpieces. The finale uses three rows and leaves
a gap in the front row for Mia and Glender.

Glender and the unicorns have a more natural profile, with articulated
hooves, tapered muzzles, shaped ears and separate motion at the base and tip
of the tail. A shorter cut or a fuller plume changes each friend’s outline.
Mia’s irises, eyelids and freckles follow the sculpted curves of her face.

Water leaves Mia’s raised hand and separates into a central jet, two narrow
streams and a fan of drops. Each impact lifts a scalloped splash and sends
rings along the ground. Gentle motion keeps a single jet and ripple.

The two sides of each course have independent, repeatable layouts. Flower
beds leave openings around the cottages and windmills. Wildlife, floating
balloons, castle towers and rock formations provide landmarks at different
distances. The path takes its finish from the setting, including pavers at
the castle, planks in the water park and star inlays in Starlight Valley.
Ten swinging cabins follow a Ferris wheel in Candy Carnival. A turtle glides
through the kelp in Coral Lagoon. An alpine lodge, gingerbread shop, glass
conservatory and crooked clock tower distinguish the village skylines.
Gentle motion holds the scenery still.

A small star above the distant unicorn echoes the chase meter. It fades
away between 32 and 14 metres as the camera rises for the catch. The
chase speeds, save format, unlocks and trigger sizes stay the same.
Obstacles beyond the finish line no longer wrap into the opening view
without a working trigger.

[Rainbow Meadow](docs/screenshots/storybook-meadow.jpg) ·
[Enchanted Forest](docs/screenshots/storybook-snail.jpg) ·
[Starlight Valley](docs/screenshots/storybook-lamps.jpg) ·
[Character art](docs/CHARACTER_ART.md) · [Scenery](art/scenery/README.md)

## Zebra Savannah extension — October 24–25

World 22 / internal ID 21 appends Zebra Savannah and Aster, the protected white
sculpted unicorn with deep-orchid mane `#86539b`. The owner authorized this
world only; stop after Zebra. The first procedural zebra version was rejected.
The replacement uses six original Blender-authored adult/foal looking, grazing
and walking templates with four original 2K UV coat maps. Fresh independent
Astra review accepted the frozen art packet; fresh Luna full-game views accepted
its art, density, protected cast and finale. The accepted stylized savannah
keeps a broad warm path clear for Mia/Glender, Aster and blue potions, with
golden grasses, seed heads, shrubs, mounds, flat-topped branching trees and
rocky waterholes around 160 recognizable animals. Fine facial stripe waviness
and repeated template markings remain disclosed polish limits.

The asset contract at source freeze `026b5bbde8a31a7b347aa1a44061064f820ee349`
was verified through actual GLTFLoader decoding and world construction: six
shared skins, 160 placements in 80 skin batches across 16 chunks, four loaded
maps, correct disposal and successful re-entry. Lossless Meshopt/WebP preserves
decoded attributes, oriented triangles and coat pixels exactly. The GLB is
2,626,960 bytes (SHA-256
`38b4317489947bb2c38ff2ea13987a25bfe46178dc4cf5445de44a8b9a2b2fc8`); four
2K RGBA maps with mipmaps estimate 85.33 MiB. Source smoke reports 5,080,924
logical world triangles, not visible-frame cost. Twenty-seven unit tests and
the production build passed.

Local Chromium Metal on Apple M2 and WebKit checks passed, including 21-to-22
save migration and a fresh isolated cold-offline catch through the 22-friend
finale. Eight normal-flow desktop and iPad-sized Chromium captures cover opening,
route midpoint, near chase and settled finales. The iPad-sized viewport is not a
physical iPad. CPU submission samples (35 warmup plus 180 synchronous
`game.frame()` submissions) measured near Auto 262 calls / 1,895,216 triangles,
median 1.5 ms and p95 3.3 ms; near Low 175 / 1,138,102, median 1.0 ms and p95
2.9 ms. Settled finale Auto measured 1,271 / 3,190,070, median 5.9 ms and p95
7.3 ms; Low 836 / 1,628,640, median 4.1 ms and p95 5.4 ms. These are CPU-side
submission timings, not GPU frame rate or device performance.

The independent full-game finish review found one iPad-sized near-chase defect:
duplicate “Sparkle speed!” encouragement. Targeted UI fix `a18846107d84311bcac9369513a40fdc8712decc` removes the duplicate encouragement
and makes the persistent boost pill's live announcement update only on state
transitions; it changes no art, world, camera, saves or gameplay. Luna's fresh
same-reviewer recaptures resolved this single material fix and returned
`disposition: ship`: both ordinary near-chase frames (1440×900 desktop and
1180×820 iPad-sized) show one persistent boost pill and separate “Wheee!”
encouragement at natural active-boost values, with no capture errors. The fix
verdict identified no regressions in those two recaptures; it scores this fix
only, and the earlier full-game review remains binding for other states. This
closes the local gameplay-fix review, not the public release gates. PWA
cache/offline and public-release verification against the retained v1.14 profile
remain pending. Evidence is in
`output/qa-zebra/final-browser/gameplay-finish-review.md`,
`output/qa-zebra/final-browser/gameplay-fix-verdict.md`,
`output/qa-zebra/final-browser/focused-qa-report.json`,
`output/qa-zebra/final-browser/offline-zebra-report.json`,
`output/qa-zebra/final-browser/performance-report.json`, and
`output/qa-zebra/captures-blender-final/capture-report.json`.

The existing app-wide palette, typography, controls and design rules in
`DESIGN.md` and `.impeccable/design.json` remain authoritative; this extension
adds scenery and the configured friend without changing global design files.
The detector reported no primary findings and three advisory colors, all
confirmed preexisting outside changed lines (`world.js:583`, `water.js:23`
for `#557baa` and `#66b9c4`). They are recorded as existing drift, not repaired
as part of this extension. The protected cast and prior World 21 definitions
and mane colors matched exactly. Existing controls, camera, finale behavior,
saves, preferences and offline behavior remain the product contract.

## Splash Water Park extension — October 23

World 21 / internal ID20 appends Splash Water Park and Dipper, the existing
white sculpted unicorn with a unique saffron mane (`#e89936`). Names and palette
are original provisional choices. The owner authorized this next level only:
finish its independent release, then stop. That historical gate is now complete; the subsequent Zebra-only authorization is recorded above.

The [opened primary-image observations and construction contract](docs/WORLD_THEME_RESEARCH.md#world-21-visual-inspection-and-implementation--october-23)
anchor real concave thick flumes, open-ended collared tubes, supported curves,
connected stairs/landings/rails and receiving pools. Original compact slide
towers alternate curved coral, winding blue tube and twin yellow layouts.
Foreground striped lounge sets, umbrellas, drinks tables, ring/towel racks and
planting lead into shallow bucket/wheel/mini-slide play pools, with higher slide
complexes behind. Density must be visible across all three chase stages; raw
object counts do not substitute for opened desktop/iPad views.

The 10.5-unit warm-stone route stays dry and clear for Mia/Glender, white Dipper
and blue potions. Large structures stay beyond the low foreground layer. All new
scenery is static and baked by material in 16 spatial chunks with shared source
geometry. There is no slide gameplay, new failure state, UI redesign, camera or
character change. Existing pause, Gentle motion, saves/preferences, 20 prior
worlds, dynamic 21-friend finale and PWA behavior remain intact. Final desktop
and iPad-landscape viewport captures received an independent visual SHIP review.
Geometry inventory is not frame-rate evidence; physical iPad testing and
live-release verification remain outstanding.


## Fast Food Land extension — October 23

World 20 appends Fast Food Land and Sesame, a white sculpted unicorn with a
unique toasted-rose mane (`#b96d80`). Names and palette remain provisional.
The [inspected primary-image observations](docs/WORLD_THEME_RESEARCH.md#world-20-visual-inspection-and-implementation--october-23)
anchor ingredient shapes and dimensional food detail; the diners themselves are
original storybook scenery. Golden sesame burgers have drooping cheese, wavy
lettuce and single/double patties. Thick-crust pizzas and separate slices carry
raised toppings; open fry cartons are full; three shake flavors have rim/base
and rib detail, cream coils, straws and cherries.

The first viewport and every route third should read as an abundant food
boulevard: low meal trays/dips/napkins and herb planters in front, booths and
three-flavor counters in the middle, larger round burger diners or pizza-roof
kitchens behind. Stools, windows, striped awnings, squeeze bottles and checker
trim make coherent restaurant scenes. Shape/scale/ingredient/grouping variation
is required; a sparse ring of giant food tokens would not meet the contract.
The quiet warm-rose road stays broad and clear, with blue potions and white
Sesame distinct from the food. Mia/Glender remain the foreground anchor.

All new scenery is static, shared and material-baked into 16 spatial chunks,
including the restaurants. No new controls, failure state, animation system,
player model, camera/finale or PWA change. Acceptance requires opened desktop
and iPad landscape opening/middle/near-catch views, measured render cost, all
20 friends in the finale and genuine previous-release progress/offline checks.
The owner explicitly requested stopping after this release. Water Park and all
later worlds remain unimplemented until new human authorization.

## Thundermans Town extension — October 22

### October 23 research and density revision

The [nine-world research brief](docs/WORLD_THEME_RESEARCH.md) is part of the
visual contract. Both twins share heat, freeze and telekinesis; the warm/cool
exhibits do not assign an exclusive power to either twin. The house architecture
is an original suburban interpretation, not a claimed replica of the show set.

The stronger density request adds coherent planted yards, three house variants,
finished side walls/dormers/porches/garages, a staggered middle garden/tree layer,
telekinesis still-life exhibits and detailed lab shelves, gauges and pipework.
A varied nine-slot sequence replaces two-thirds of the repeated mailboxes.
The broad warm lane and existing sculpted cast remain the focal point. All new
scenery is static and spatially material-batched; no motion or shared UI changes.
Acceptance now requires opened desktop and iPad landscape views at the opening,
middle chase and near catch, judging actual density, dimensional detail, varied
silhouettes, layered depth, pursuit readability and measured render cost. Prior
visual approval does not establish completion of this stronger requirement.


World 19 appends Thundermans Town and Bolt, a white sculpted unicorn with an
electric-blue mane; names and palette remain provisional. This original fan
scenery takes its specific cues from a suburban super-family, Phoebe and Max's
paired powers, Max's secret gadgets and a friendly Dr. Colosso-inspired rabbit.
A two-story home with siding, porch, paired windows and attached garage anchors
the neighborhood. Open secret-laboratory pavilions expose potion benches,
control screens and warm/cool coil towers. Rabbit pedestals, twin-power exhibits
and mailbox lightning badges connect the smaller scenery to those landmarks.

The visual contract keeps the sculpted Mia, Glender and Bolt prominent on a warm,
clear route. Homes and labs stand back from the road; paired lightning pylons
stand beyond its edges with no crossbar to hide the chased friend. Cool cyan and
warm amber identify the twin motifs, while navy equipment, cream trim and green
lawns inherit the storybook palette. New scenery is static, shared procedural
geometry baked into the existing spatial material batches. No downloaded show
assets, human-character replacements, combat, flashing effect or new controls.

The existing sculpted character GLBs, rigs and runtime remain unchanged. Above
18 friends, the finale uses bounded rows, physical risers and a wider camera
with portrait adjustment; the 18-or-fewer arrangement remains unchanged. The
nine-world plan records the growing-cast review requirement for every release.

Research: Nickelodeon's official [Max profile](https://www.nick.com/info-page/ouml5i/max)
describes his subterranean lair, gadgets, potions and Dr. Colosso, the rabbit.
The official [Phoebe profile](https://www.nick.com/info-page/zu00oa/phoebe)
describes her powers; Max's profile lists the same telekinesis, heat breath and
freeze breath. The original [2013 series announcement](https://ir.paramount.com/static-files/bd566100-e1ce-45ab-9519-063923ebaad7)
establishes the secret-superhero-family premise. These sources guide the
original family-home and open-lab interpretation; the scenery is not a replica
of a verified show set.

## Big City Downtown extension

World 18 appends Big City Downtown and Metro, a white unicorn with deep periwinkle hair. These names and colors are provisional. A broad blue-slate boulevard with pale sidewalks and restrained lane dashes runs through a layered pastel skyline. Tall office blocks have repeated window grids and stepped skyscrapers rise farther back. Striped shop awnings, parked yellow taxis, streetlights, planters and benches establish the street-level scale; station clock towers act as major urban landmarks.

The visual contract makes this a recognizable big-city downtown within the same gentle storybook. Tower footprints and parked taxis sit outside the boulevard and sidewalks, shopfronts face the route, and the clear road keeps Mia, Glender, Metro and potions visible. There is no moving traffic or new control system. Shared procedural geometry and the existing spatial material batches bound the static scenery. All 17 previous worlds and saved IDs, plus install/offline/update/share-preview behavior, remain intact.

## Pancake Picnic extension

World 17 appends Pancake Picnic and Maple, a white unicorn with maple-brown hair; these names and colors are provisional. A cool blue table-runner trail crosses a warm cream breakfast landscape, contrasting with the rider, white unicorn and golden food scenery. Butter-and-syrup pancake stacks, waffles with raised grids, giant strawberries, sunny-side-up eggs, orange halves and jam-toast cottages line the route. Giant pancake towers and fork-and-spoon gateways establish the playful breakfast-table scale.

The visual contract extends the existing storybook with recognizable breakfast silhouettes and a clear chase corridor. Gateway utensils sit beyond the road and the overhead pancake sign clears the characters; giant stacks and cottages sit farther back. Shared low-resolution geometry and static material batching bound the scene, with no new animation or control system. All previous 16 worlds and saved IDs remain intact, along with the current install, offline, update and share-preview features.

## Christmas Village extension

World 16 appends Christmas Village and Holly, a white unicorn with cranberry-red hair. These names and colors are provisional. A biscuit-colored trail stays distinct from snow-blue ground, with decorated snowy evergreens, striped candy canes, wrapped presents, scarf-wearing snowpeople and cozy cottages with warm windows. Large garland gateways and village Christmas trees create festive landmarks without closing the playable road.

The visual contract keeps the storybook's Mia, Glender, white unicorn and potion pickups readable in a snowy holiday setting. Green fir silhouettes, cranberry ornaments, gold stars and warm cottage windows supply contrast against the snow. Ninety-six small instanced snowflakes use the existing scene clock, freeze with Gentle motion and pause, and are disposed with the world. All static art shares low-resolution shapes and joins the existing material batches. There are no new controls, penalties or character changes, and the previous 15 worlds and saved IDs remain intact.

## Coral Lagoon extension

World 15 appends Coral Lagoon and Pearl, a white unicorn with sea-blue hair; these names and colors are provisional. The underwater storybook keeps Mia and Glender's familiar chase on a pale sand trail. Rose branching coral, kelp fronds, lavender tube sponges, gold sea stars and open pearl shells surround the route. Broad coral gateways and giant shells set the scale; striped fish and rising bubble rings make the submerged setting legible from the chase camera.

The visual contract keeps the trail, characters and potion pickups clear against a turquoise water volume. Only this theme replaces the cloud canopy and warm sun with a gently rippled aquatic canopy, shorter turquoise fog and cool fill. A fixed school of 24 small fish and 64 instanced bubble rings use the existing scene clock; Gentle motion holds their animation still and pause freezes it. Coral supports and large shells stay outside the playable road. Shared low-resolution geometry, static material batching and existing world disposal bound resource use. All 14 earlier worlds, saves, controls and preferences retain their existing behavior.

## Candy Carnival extension

World 14 appends Candy Carnival and Taffy, a white unicorn with coral-pink hair. These names and palette are provisional. Candy Wonderland and Clover remain world 5 with their original scenery and saved IDs. The new setting is a confectionery fairground: peppermint pinwheels, wrapped sweets, mint gummy bears, cupcake stalls, macaron stacks and gumdrops line a biscuit-colored road. Strawberry-frosted donut gateways and tiered cake pavilions create large recognizable landmarks against a mint ground and strawberry sky. A cupcake icon identifies the world in the existing menus.

The visual contract extends the current playable storybook: Mia and Glender lead the frame; a clear, broad road shows the next potion and chased friend; confectionery silhouettes establish the theme immediately. Donut supports stand beyond the playable corridor and cake pavilions sit back from the road. Shared low-resolution shapes and material-baked scenery keep the new static artwork bounded. The existing gentle-motion scene clock, forgiving chase, water magic and preferences are unchanged. Collection, unlocks and the finale derive their totals from the appended configuration.

## Confirmed by the child — preserve
Fairy Unicorn Chase. Mia has blonde hair, a blue dress, fairy wings and water-spray powers; she rides Glender. Glender has yellow hair and stars on her body. Ten white unicorns have different-colored hair. Friendly chase, one unicorn in each of ten different magical settings; catch to advance and catch all ten to win. Sparkly potions are speed-ups. Automatic jumps over suitable obstacles. Simple iPad steering with a gentle arcade racing rhythm.

## Provisional — easy to change
- Glender's coat: warm peach/apricot, with golden star markings.
- Mia's look: round storybook proportions, long sculpted blonde locks, translucent blue wings, blue petal skirt and small flower crown.
- World names and mane assignments follow the suggested ten-world table.
- Unicorn nicknames: Blossom, Violet, Skye, Sunny, Clover, Amber, Rosie, Ripple, Lilac and Prism. These are suggestions, not child-confirmed names.
- Water is joyful cosmetic magic only. It never hurts or slows the unicorn, and is optional to win.
- Chase tuning: auto-run, generous lanes and boundaries, four-second potion boosts, subtle assistance after a longer chase. Catch always depends on real distance and lane alignment.
- UI: illustrated storybook adventure with large soft blue controls, paper menus, pink accents and original icon artwork. All visual choices can be revised by the creative director.
- Music and effects: original synthesized chimes, hoofbeats and gentle melodic accompaniment. No downloaded game sounds.

## Artistic ownership
Models and scenery are original procedural artwork, with a Blender-authored potion asset. No copyrighted racing-game characters, artwork, sounds or tracks are used.

## Tuning and implementation choices
Current baseline speed is 10 world units/second. A potion adds 4.6 in the introductory meadow and 2.5 in later worlds, for four seconds; lane limits stay generous during boosts. The first lead is 54 units; later leads 67.5–79.5. Assistance starts at 30 seconds in the meadow and 45 in later worlds, gradually easing unicorn speed. Capture requires absolute along-course separation at most 3.8 units plus generous lane alignment. If the rider overtakes without lining up, the unicorn adjusts its speed to stay alongside within reach; positions are never teleported. Looped courses prevent unwinnable endpoints. Deterministic no-steering play catches the first unicorn in about 23 seconds and later friends in 61–70 seconds; steering toward more bottles can finish sooner.

White unicorns have soft lilac hooves, friendly pink muzzles and gold horns. Mane and tail color both vary; Prism has rainbow locks. Celebrations gather Mia, Glender and the caught friend on a flower-ringed island, with hearts, sparkles and an actual 3D rainbow. This clear presentation prevents nearby course scenery from obscuring the portrait camera. The finale adds all ten unicorns.

Asset reuse licensing for original code/art/audio remains unassigned. Third-party software and the self-hosted Baloo 2 font retain their licenses in docs/CREDITS.md.

## Graphics refinement — October 2026

The owner requested improved graphics within the existing playable storybook. Characters now have tapered flowing locks, layered eyes, a scalloped dress and blue/lilac butterfly wings with pearl-colored veins. The ten mane assignments and confirmed child character traits remain the visual anchors.

Worlds use textured soil and grass, feathered path edges, layered hills, grass clumps and pebbles, clustered flowers, branching trees, faceted quartz, arched castle windows and floating cloud islands. A continuous horizon sky and level-specific key/fill/rim lighting distinguish daytime and moonlit worlds. Fairy lights drift beside the route; Gentle motion holds them still.

One 1024 px directional shadow map adds character and nearby scenery shadows in Automatic/Crisp. Gentle uses soft contact shadows; Automatic can drop the shadow map and resolution after a sustained slow frame sample. Instanced grass and stones are split into spatial chunks. No postprocessing or external texture downloads are required. Physical iPad performance still needs a device check.

## Further graphics refinement — living scenery

The second graphics request adds drifting billowed clouds, a soft aurora in Starlight Valley, wind-bent grass and rippling lily ponds with reeds and stones. Ponds appear in the meadow, forest, castle, crystal, garden, night and palace settings. They are scenery outside the playable path. Flowers have eight cupped petals and detailed centers.

Mia has layered blonde hair down her back, a pale embroidered hem, tiny dress stars and a small nose and eyebrows. Mia and the ponies blink at staggered intervals. The ponies have bending knees, subtle head movement and spiral gold horns on the unicorns. These are provisional additions to the confirmed character traits.

Potion speed leaves a six-color ribbon following Glender's actual travelled path, including turns and jumps. It fades over 0.65 seconds and keeps at most 40 samples. Magic particles have a soft four-point sparkle and individual lifetime fades. Gentle motion freezes the sky, wind and water and omits the ribbon. Pause freezes the scene clock. The sky, ponds and ribbon each use one rendering pass rather than extra reflection or postprocessing passes.

The owner's butterfly feedback prompted a separate model replacement. Garden butterflies now have scalloped upper and lower lobes, thin patterned wings, radial veins, contrasting borders, cream edge spots and paired eyespots. Small bodies, eyes and curled antennae complete their silhouettes. Four coordinated color varieties flutter on separate hinges and drift along the verges; two garden butterflies accompany the rider so their patterns remain visible during play. Smaller butterflies appear in the meadow, forest, castle and palace. Mia's blue/lilac wings gain delicate eyespot motifs and a pearlescent material whose sheen changes with the viewing angle.

The finish review identified intersecting butterfly wing layers and a dark mirrored fairy wing. Butterfly panels now remain parallel through their hinged flutter; mirroring Mia’s entire finished wing preserves its face winding and blue/lilac lighting. These changes retain the same character palette and controls.

## October 14 additions

The creative director requested Spooky House, Minecraft, and Pokémon, in that order. Each is a separate task and release; publish and verify one before implementing the next. Spooky House is gentle: smiling pumpkins, friendly ghosts, moonlit purple houses, and a wide illuminated hallway. Boo and the pale-green mane are provisional. Existing ten-world saves retain their collected friends and unlock world 11.

Minecraft Meadow is world 12, released only after Spooky House was published and verified. Its blocks, oaks, diamond ore, pigs, creepers, and mine gateways use custom procedural geometry. Pixel and the emerald-green mane are provisional. No mining, combat, or new control is introduced.

Pokémon Park is world 13, implemented after Minecraft Meadow v1.2.0 was published and live-verified. It includes custom procedural Pikachu, Bulbasaur, Squirtle, Poké Balls, garden gateways, and Pokémon Centers. Spark and the cobalt-blue mane are provisional. Pokémon are friendly scenery; the unicorn chase, existing controls, and saved collection continue.
