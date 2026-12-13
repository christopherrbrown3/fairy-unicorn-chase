import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { LEVELS, courseItems, coursePoint } from "../src/config/levels.js";
import { disposeTree } from "../src/art/primitives.js";
import { dressStage, registerStorybook, Storybook } from "../src/worlds/storybook.js";
import { foothills } from "../src/worlds/foothills.js";

const templates = [];
for (const [pack, count, limit] of [
  ["storybook", 35, 900_000],
  ["landmarks", 13, 550_000],
]) {
  const bytes = await readFile(new URL(`../public/assets/models/scenery/${pack}.glb`, import.meta.url));
  const gltf = await new GLTFLoader()
    .setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength), "");
  registerStorybook(gltf.scene);
  templates.push(...gltf.scene.children);
  test(`${pack} exports one self-contained, vertex-painted mesh per prop`, () => {
    const manifest = JSON.parse(bytes.subarray(20, 20 + bytes.readUInt32LE(12)));
    assert.ok(bytes.length < limit);
    assert.ok(manifest.extensionsRequired.includes("EXT_meshopt_compression"));
    assert.ok(manifest.buffers.every((buffer) => !buffer.uri));
    assert.equal(manifest.images?.length ?? 0, 0);
    assert.equal(gltf.scene.children.length, count);
    assert.equal(new Set(templates.map((p) => p.name)).size, templates.length);
    for (const prop of gltf.scene.children) {
      assert.ok(prop.isMesh, prop.name);
      const { position, normal, color } = prop.geometry.attributes;
      assert.equal(color.count, position.count);
      assert.equal(normal.count, position.count);
      assert.ok(prop.geometry.index.count > 0);
      assert.ok(prop.matrixWorld.elements.every(Number.isFinite));
    }
  });
}

test("every world can dress its chase and victory stage with the shipped templates", () => {
  const used = new Set();
  for (const level of LEVELS) {
    const book = new Storybook(level);
    const group = new THREE.Group();
    for (let i = 0; i < 16; i++) {
      book.district(i);
      for (const side of [-1, 1])
        for (let k = 0; k < 9; k++) {
          const s = (i + (k + 0.5) / 9) * book.span;
          book.verge(s, side, level.id * 731 + 40 * i + 2 * k + (side + 1) / 2, k);
        }
      book.finishChunk(group);
    }
    for (const item of courseItems(level)) {
      const consumed = book.obstacle(item);
      if (item.kind === "potion") assert.equal(consumed, false);
      if (item.kind === "puddle" || item.kind === "log") {
        assert.ok(consumed);
        const expected = coursePoint(level, item.s, item.lane);
        const entry = [...book.batches.values()].flat().find(({ phase }) => phase === item.s);
        assert.ok(entry);
        const position = new THREE.Vector3().setFromMatrixPosition(entry.matrix);
        assert.equal(position.x, expected.x);
        assert.equal(position.z, expected.z);
      }
    }
    book.finishChunk(group);
    book.update(5.1);
    for (const mesh of group.children) {
      assert.ok(mesh.isInstancedMesh);
      assert.ok(mesh.instanceMatrix.array.every(Number.isFinite));
      if (mesh.name.startsWith("Storybook | ")) used.add(mesh.name.split(" | ")[1]);
    }
    dressStage(group, level.theme, false);
    disposeTree(group);
  }
  assert.deepEqual(used, new Set(templates.map((p) => p.name)));
});

test("a repeated visit restores placements and Gentle motion restores the still pose", () => {
  const level = LEVELS[0];
  const build = () => {
    const group = new THREE.Group();
    const book = new Storybook(level);
    book.district(0);
    book.finishChunk(group);
    book.update(0);
    return { group, book };
  };
  const { group, book } = build();
  const again = build();
  const copy = (root) => root.children.map((o) => o.instanceMatrix.array.slice());
  const original = copy(group);
  assert.deepEqual(original, copy(again.group));
  book.update(0.32);
  for (const type of ["sails", "bunny", "bluebird", "rose-balloon"]) {
    const name = "Storybook | " + type;
    assert.notDeepEqual(
      group.getObjectByName(name).instanceMatrix.array,
      again.group.getObjectByName(name).instanceMatrix.array,
    );
  }
  book.update(0);
  assert.deepEqual(original, copy(group));
  let instances = 0,
    templatesReleased = 0;
  for (const mesh of group.children) {
    mesh.addEventListener("dispose", () => instances++);
    mesh.geometry.addEventListener("dispose", () => templatesReleased++);
  }
  const count = group.children.length;
  disposeTree(group);
  assert.equal(instances, count);
  assert.equal(templatesReleased, 0);
  disposeTree(again.group);
});

test("individual trees come back into view after turning a corner", () => {
  const level = LEVELS[0];
  const book = new Storybook(level);
  const group = new THREE.Group();
  for (const s of [0, 54, 125]) book.add("cherry", s, 12, 1, 0);
  book.finishChunk(group);
  const trees = group.getObjectByName("Storybook | cherry");
  const camera = new THREE.PerspectiveCamera(52, 4 / 3, 0.1, 230);
  const view = (s) => {
    const p = coursePoint(level, s, 12);
    camera.position.set(p.x, p.y + 4, p.z);
    camera.lookAt(p.x + p.fx, p.y + 4, p.z + p.fz);
    book.cull(camera, camera.position, 90);
  };
  view(0);
  assert.equal(trees.count, 2);
  const first = trees.instanceMatrix.array.slice(0, 32);
  view(54);
  assert.equal(trees.count, 2);
  assert.notDeepEqual(first, trees.instanceMatrix.array.slice(0, 32));
  view(0);
  assert.deepEqual(first, trees.instanceMatrix.array.slice(0, 32));
  disposeTree(group);
});

test("the two rolling hills loop without a split seam and release their geometry", () => {
  const group = new THREE.Group();
  foothills(
    group,
    LEVELS.find((l) => l.theme === "mountain"),
  );
  assert.equal(group.children.length, 2);
  let released = 0;
  for (const { geometry } of group.children) {
    geometry.addEventListener("dispose", () => released++);
    assert.ok(geometry.attributes.position.array.every(Number.isFinite));
    assert.ok(geometry.attributes.normal.array.every(Number.isFinite));
    const indices = geometry.index.array;
    assert.ok(indices.slice(-150).includes(0), "final strip joins the first column");
    assert.ok(indices.every((i) => i < geometry.attributes.position.count));
  }
  disposeTree(group);
  assert.equal(released, 2);
});

test("the wheel carries ten upright gondolas at the attachment points on its rim", () => {
  const book = new Storybook(LEVELS.find((l) => l.theme === "carnival"));
  const group = new THREE.Group();
  book.district(0);
  book.finishChunk(group);
  const rim = book.moving.find((m) => m.key === "wheel");
  function placement(item, index) {
    const m = new THREE.Matrix4();
    item.mesh.getMatrixAt(index, m);
    return m.multiply(item.pivot.clone().invert());
  }
  for (const time of [0, 0.72, 4.4, 11, 0]) {
    book.update(time);
    const hub = placement(rim, 0);
    let seen = 0;
    for (const batch of book.moving.filter((m) => m.key.endsWith("cabin"))) {
      for (const [i, { phase }] of batch.entries.entries()) {
        const transform = placement(batch, i);
        const position = new THREE.Vector3().setFromMatrixPosition(transform);
        const hook = new THREE.Vector3(5.62 * Math.cos(phase), 5.62 * Math.sin(phase), 0).applyMatrix4(hub);
        assert.ok(position.distanceTo(hook) < 0.0001);
        assert.ok(new THREE.Vector3(0, 1, 0).transformDirection(transform).y > 0.999);
        seen++;
      }
    }
    assert.equal(seen, 10);
  }
  disposeTree(group);
});
