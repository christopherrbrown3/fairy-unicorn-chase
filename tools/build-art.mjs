// Rebuild original art in a separate Blender process; never changes an open file.
import { readFile, writeFile, mkdir, copyFile, access } from "node:fs/promises";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const pack = process.argv[2];
if (!["characters", "storybook", "landmarks"].includes(pack))
  throw new Error("Choose characters, storybook or landmarks");
const cast = pack === "characters";
const master = cast
  ? "art/characters/character-masters.blend"
  : `art/scenery/${pack}.blend`;
const models = cast ? ["glender", "unicorn", "mia"] : [`scenery/${pack}`];
const output = resolve(root, "output", pack);
const assets = "public/assets/models";
for (const file of [
  master,
  ...models.map((name) => assets + "/" + name + ".glb"),
]) {
  await mkdir(resolve(output, dirname(file)), { recursive: true });
  await mkdir(resolve(root, dirname(file)), { recursive: true });
}
let blender = process.env.BLENDER_BIN || "blender";
if (!process.env.BLENDER_BIN && process.platform === "darwin") {
  const app = "/Applications/Blender.app/Contents/MacOS/Blender";
  try {
    await access(app);
    blender = app;
  } catch {
    /* Use PATH. */
  }
}
let source = await readFile(resolve(root, `tools/blender_${pack}.py`), "utf8");
if (!cast) {
  const library = await readFile(resolve(root, "tools/blender_scenery.py"), "utf8");
  source = library.replace(/^PACK = .*$/m, `PACK = "${pack}"`) + "\n" + source;
}
source = source.replace(
  /^PROJECT_DIR = .*$/m,
  `PROJECT_DIR = ${JSON.stringify(output)}`,
);
source += `
# This suffix runs only in a fresh factory-startup Blender process.
bpy.context.window.scene=scene
for obj in list(previous_scene.objects):
    bpy.data.objects.remove(obj,do_unlink=True)
bpy.data.scenes.remove(previous_scene)
`;
if (cast)
  source += `
camera_data=bpy.data.cameras.new('Character master camera')
camera=bpy.data.objects.new('Character master camera',camera_data)
scene.collection.objects.link(camera)
camera.location=(3.88,-11.37,4.32)
camera.rotation_euler=(Vector((0,0,1.876))-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.lens=58
scene.render.resolution_x=1550
scene.render.resolution_y=1024
scene.camera=camera
bpy.ops.object.select_all(action='DESELECT')
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.overlay.show_overlays=False
for name,location,power,size in [('Key',(-4,-5,7),950,5),('Fill',(5,-2,4),650,4),('Rim',(0,4,6),1100,3)]:
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    light=bpy.data.objects.new(name,data)
    scene.collection.objects.link(light)
    light.location=location
    light.rotation_euler=(Vector((0,0,1.7))-light.location).to_track_quat('-Z','Y').to_euler()
`;
source += `bpy.ops.wm.save_as_mainfile(filepath=PROJECT_DIR+'/${master}',compress=True)
`;
const script = resolve(output, "build.py");
await writeFile(script, source);
function run(command, args) {
  const result = spawnSync(command, args, { cwd: root, stdio: "inherit" });
  if (result.error) throw result.error;
  if (result.status !== 0)
    throw new Error(`${command} exited ${result.status}`);
}
run(blender, [
  "--background",
  "--factory-startup",
  "--threads",
  "2",
  "--python-exit-code",
  "1",
  "--python",
  script,
]);
// Keep uncompressed and partially generated files out of the running game.
for (const name of models) {
  run("npx", [
    "--yes",
    "@gltf-transform/cli@4.3.0",
    "meshopt",
    resolve(output, assets, name + ".glb"),
    resolve(output, assets, name + ".packed.glb"),
    "--level",
    "high",
  ]);
}
await copyFile(resolve(output, master), resolve(root, master));
for (const name of models) {
  await copyFile(
    resolve(output, assets, name + ".packed.glb"),
    resolve(root, assets, name + ".glb"),
  );
}
