import test from "node:test";
import assert from "node:assert/strict";
import * as THREE from "three";
import { WaterMagic } from "../src/game/water-magic.js";
import { LEVELS, coursePoint } from "../src/config/levels.js";
import { Chase } from "../src/game/chase.js";

function setup(gentle = false) {
  const scene = new THREE.Scene();
  const art = new WaterMagic(scene);
  const level = LEVELS.find((l) => l.theme === "mountain");
  const chase = new Chase(level);
  const player = new THREE.Group();
  const hand = new THREE.Bone();
  player.add(hand);
  player.userData.mia = { userData: { hand, cast: 1 } };
  hand.position.set(0.67, 2.82, 0.28);
  scene.add(player);
  function tick(dt = 1 / 60) {
    chase.step(dt, Math.sin(chase.time * 7));
    const p = coursePoint(level, chase.s, chase.lane);
    player.position.set(p.x, p.y + Math.max(0, Math.sin(9 * chase.time)), p.z);
    player.rotation.y = p.yaw;
    art.update(dt, chase, player, level, gentle);
  }
  return { art, scene, chase, tick, hand };
}

test("water follows the palm at release and stays in the world during a jump or turn", () => {
  const { art, tick, hand, chase } = setup();
  assert.equal(art.root.visible, false);
  chase.spray();
  tick();
  const first = art.history[0];
  const landing = first.end.clone();
  const start = first.origin.clone();
  for (let i = 0; i < 18; i++) tick();
  assert.deepEqual(first.origin, start);
  assert.deepEqual(first.end, landing);
  const atHand = hand.getWorldPosition(new THREE.Vector3());
  assert.ok(atHand.distanceTo(start) > 1);
  const position = art.jet.geometry.attributes.position;
  const mean = new THREE.Vector3();
  for (let i = 0; i < 12; i++) mean.add(new THREE.Vector3().fromBufferAttribute(position, i));
  assert.ok(mean.divideScalar(12).distanceTo(atHand) < 0.0001);
  for (let i = 0; i < 29; i++) tick();
  assert.ok(art.impacts.pool.some((p) => p.center.distanceTo(landing) < 0.001));
  assert.ok(art.beads.count > 0);
  assert.ok(art.splashes.geometry.drawRange.count > 0);
  assert.equal(chase.stats.sprays, 1);
  while (chase.water > 0) tick();
  assert.ok(art.root.visible, "the tail still has to fall");
  for (let i = 0; i < 97; i++) tick();
  assert.equal(art.root.visible, false);
  assert.equal(art.stream.geometry.drawRange.count, 0);
  assert.equal(art.beads.count, 0);
});

test("held water reuses its buffers, an interrupted burst leaves a gap, and cleanup releases all meshes", () => {
  const { art, tick, chase, scene } = setup();
  const original = art.stream.geometry.attributes.position;
  chase.spray();
  for (let i = 0; i < 170; i++) {
    if (i === 12 || i === 72) chase.spray();
    tick(i % 2 ? 0.013 : 0.048);
    const geometry = art.stream.geometry;
    assert.equal(geometry.attributes.position, original);
    assert.ok(geometry.drawRange.count <= geometry.index.count);
    assert.ok(art.beads.count <= art.beads.instanceMatrix.count);
    if (i % 12 === 3) {
      assert.ok(original.array.every(Number.isFinite));
      assert.ok(art.beads.instanceMatrix.array.every(Number.isFinite));
      assert.ok(art.splashes.geometry.attributes.position.array.every(Number.isFinite));
    }
    if (i === 52) {
      const old = geometry.drawRange.count;
      chase.spray();
      tick();
      // The new burst has only one row. There is no face to the previous one.
      assert.ok(geometry.drawRange.count <= old);
    }
  }
  let released = 0;
  for (const part of art.root.children) part.geometry.addEventListener("dispose", () => released++);
  art.clear();
  assert.equal(art.root.visible, false);
  assert.equal(art.count, 0);
  assert.equal(art.splashes.geometry.drawRange.count, 0);
  art.dispose();
  assert.equal(released, 3);
  assert.equal(scene.children.includes(art.root), false);
});

test("Gentle motion keeps one quiet jet and a ripple without the droplet fan", () => {
  const { art, tick, chase } = setup(true);
  chase.spray();
  for (let i = 0; i < 60; i++) tick();
  assert.equal(art.beads.count, 0);
  assert.ok(art.splashes.geometry.drawRange.count > 0);
  assert.equal(art.stream.geometry.drawRange.count, (art.count - 1) * 12 * 6);
  art.clear();
  assert.equal(art.root.visible, false);
});
