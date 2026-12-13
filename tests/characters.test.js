import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { Vector3 } from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

test("character GLBs are isolated, compressed, skinned, and contain expressive faces", async () => {
  let bytes = 0;
  for (const name of ["glender", "unicorn", "mia"]) {
    const buffer = await readFile(
      new URL(`../public/assets/models/${name}.glb`, import.meta.url),
    );
    bytes += buffer.length;
    assert.equal(buffer.readUInt32LE(0), 0x46546c67);
    const gltf = JSON.parse(buffer.subarray(20, 20 + buffer.readUInt32LE(12)));
    assert.equal(
      gltf.scenes.length,
      1,
      "Never export other open Blender scenes",
    );
    assert.equal(
      gltf.scenes[0].nodes.length,
      1,
      "Only the character rig belongs in each asset",
    );
    const root = gltf.nodes[gltf.scenes[0].nodes[0]];
    assert.match(root.name, new RegExp(`^${name} rig`, "i"));
    assert.ok(gltf.extensionsRequired.includes("EXT_meshopt_compression"));
    assert.ok(
      gltf.buffers.every((b) => !b.uri),
      "No external model dependencies",
    );
    const bones = new Set(
      gltf.skins.flatMap((skin) => skin.joints.map((i) => gltf.nodes[i].name)),
    );
    for (const bone of name === "mia"
      ? [
          "spine",
          "head",
          "hair",
          "wing_L",
          "wing_R",
          "arm_R",
          "forearm_R",
          "palm_R",
        ]
      : [
          "head",
          "neck",
          "tail",
          "mane",
          "front_L_shin",
          "back_R_shin",
          "tail_tip",
          "front_L_hoof",
          "back_R_hoof",
        ])
      assert.ok(bones.has(bone), `${name} needs animation joint ${bone}`);
    assert.ok(
      gltf.meshes.some((m) => m.extras?.targetNames?.includes("Blink")),
    );
    if (name === "unicorn") {
      const styles = gltf.meshes.flatMap((m) => m.extras?.targetNames ?? []);
      assert.ok(styles.includes("Plume") && styles.includes("Bob"));
      const pins = gltf.materials
        .filter((m) => m.name.startsWith("Finery | "))
        .map((m) => m.name.slice("Finery | ".length));
      assert.deepEqual(pins.sort(), [
        "butterfly",
        "comet",
        "frost",
        "garden",
        "orchard",
        "royal",
      ]);
    }
    const primitives = gltf.meshes.flatMap((m) => m.primitives);
    assert.ok(
      primitives.length <= 24,
      `${name} exceeds the material/draw budget`,
    );
    for (const p of primitives) {
      assert.notEqual(p.attributes.JOINTS_0, undefined);
      assert.notEqual(p.attributes.WEIGHTS_0, undefined);
      assert.notEqual(
        p.attributes.COLOR_0,
        undefined,
        "Painted coat/skin colors must survive export",
      );
    }
    const triangles = primitives.reduce(
      (n, p) => n + gltf.accessors[p.indices].count / 3,
      0,
    );
    assert.ok(
      triangles > 20000 && triangles < 95000,
      `${name}: unexpected topology ${triangles}`,
    );
  }
  assert.ok(bytes < 2_000_000, `Character download budget exceeded: ${bytes}`);
});

test("extending a leg leaves the low center of the barrel attached to the torso", async () => {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  for (const name of ["glender", "unicorn"]) {
    const bytes = await readFile(
      new URL(`../public/assets/models/${name}.glb`, import.meta.url),
    );
    const { scene } = await loader.parseAsync(
      bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),
      "",
    );
    scene.updateMatrixWorld(true);
    let checked = 0;
    const point = new Vector3();
    scene.traverse((mesh) => {
      if (!mesh.isSkinnedMesh || !mesh.material.name.startsWith("Coat |"))
        return;
      const { position, skinIndex, skinWeight } = mesh.geometry.attributes;
      for (let i = 0; i < position.count; i++) {
        mesh.getVertexPosition(i, point).applyMatrix4(mesh.matrixWorld);
        if (Math.abs(point.z) > 0.3 || point.y > 1.22) continue;
        for (let j = 0; j < 4; j++) {
          if (skinWeight.getComponent(i, j) === 0) continue;
          const bone = mesh.skeleton.bones[skinIndex.getComponent(i, j)];
          assert.equal(
            bone.name,
            "root",
            `${name} barrel vertex ${i} follows ${bone.name}`,
          );
        }
        checked++;
      }
    });
    assert.ok(checked > 100, `${name} belly was missing`);
  }
});
