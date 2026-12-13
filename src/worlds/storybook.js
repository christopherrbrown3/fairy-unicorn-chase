import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { coursePoint } from "../config/levels.js";
import { geometry } from "../art/primitives.js";
import { contactShadowMaterial, storybookShading } from "../art/atmosphere.js";

// Keep the quantization transform on the template. Each placement applies it
// last, after the pivot rotation, including on the windmill's moving sails.
const templates = new Map();
export async function loadStorybook(base = document.baseURI) {
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const packs = await Promise.all(
    ["storybook", "landmarks"].map((key) =>
      loader.loadAsync(new URL(`assets/models/scenery/${key}.glb`, base).href),
    ),
  );
  for (const { scene } of packs) registerStorybook(scene);
}

export function registerStorybook(scene) {
  const painted = storybookShading(
    new THREE.MeshStandardMaterial({
      vertexColors: true,
      roughness: 0.84,
      side: THREE.DoubleSide,
    }),
  );
  const luminous = painted.clone();
  luminous.emissive.set("#ffb931");
  luminous.emissiveIntensity = 0.68;
  scene.updateMatrixWorld(true);
  scene.traverse((node) => {
    if (!node.isMesh) return;
    node.material = node.name === "moon" ? luminous : painted;
    templates.set(node.name, node);
  });
}

// The key is a stable course address. Revisiting a world preserves its
// landmarks, and changing one side of the road never reshuffles the other.
export function sample(n) {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
}

const pi = Math.PI;

// Ground footprints use metres before instance scaling. These remain visible
// on devices where real-time shadow maps are too expensive.
const footprints = {
  "winter-lodge": 5.74,
  "sugar-house": 5.67,
  "bell-tower": 5.74,
  "wheel-base": 4.82,
  glasshouse: 7.61,
  "ribbon-kelp": 2.68,
  marigolds: 1.94,
  apple: 3.7,
  cherry: 3.7,
  lantern: 3.7,
  fir: 2.74,
  "frost-fir": 2.74,
  snail: 1.42,
  "bell-lamp": 1.17,
  bunny: 1.04,
  toadstool: 4.2,
  mill: 3.95,
  palms: 4.33,
  swirl: 1.6,
  keep: 7.1,
  "sun-palace": 7.1,
  shortcake: 5.56,
  jellies: 2.2,
  heather: 2.6,
  hedge: 2.6,
  geode: 5.3,
  reef: 4.9,
};
const shade = contactShadowMaterial();

const treeLines = {
  meadow: ["apple", "apple", "cherry", "hedge", "fir"],
  forest: ["lantern", "fir", "lantern", "fir", "heather"],
  castle: ["cherry", "fir", "apple", "hedge"],
  garden: ["cherry", "cherry", "hedge", "apple"],
  mountain: ["fir", "fir", "frost-fir"],
  palace: ["cherry", "fir", "heather"],
  night: ["fir", "lantern", "heather"],
  spooky: ["fir", "lantern", "heather"],
  christmas: ["frost-fir", "frost-fir", "fir"],
  thundermans: ["apple", "fir", "cherry"],
  breakfast: ["apple", "hedge"],
  candy: ["shortcake", "swirl", "jellies"],
  carnival: ["swirl", "jellies", "shortcake"],
  waterpark: ["palms"],
  fastfood: ["palms"],
  downtown: ["cherry", "apple"],
  underwater: ["reef", "ribbon-kelp", "reef", "ribbon-kelp"],
  savannah: ["mesa"],
  crystal: ["geode"],
};
const flowerBeds = {
  meadow: ["poppies", "daisies", "lupines", "daisies"],
  forest: ["lupines", "heather", "poppies"],
  garden: ["poppies", "marigolds", "lupines", "daisies"],
  castle: ["poppies", "hedge", "daisies"],
  palace: ["lupines", "daisies", "heather", "marigolds"],
  night: ["heather", "lupines"],
  pokemon: ["daisies", "poppies"],
  breakfast: ["daisies", "marigolds"],
  carnival: ["jellies"],
  candy: ["jellies"],
  thundermans: ["hedge", "poppies", "daisies"],
};
const skies = {
  meadow: ["rose-balloon", "sky-balloon"],
  cloud: ["sky-balloon", "rose-balloon"],
  carnival: ["rose-balloon", "sky-balloon"],
  castle: ["rose-balloon"],
  candy: ["rose-balloon"],
  mountain: ["sky-balloon"],
  night: ["moon"],
  palace: ["sky-balloon", "rose-balloon"],
  waterpark: ["sky-balloon"],
};
const pick = (list, seed) => list[Math.floor(sample(seed) * list.length)];

function transform(p, scale, yaw, rise) {
  return new THREE.Matrix4()
    .makeRotationY(p.yaw + yaw)
    .scale(new THREE.Vector3(scale, scale, scale))
    .setPosition(p.x, p.y + rise, p.z);
}

export class Storybook {
  constructor(level) {
    this.level = level;
    this.span = (2 * pi * level.radius) / 16;
    this.openings = [];
    this.moving = [];
    this.stationary = [];
    this.shadows = [];
    this.frustum = new THREE.Frustum();
    this.batches = new Map();
    this.matrix = new THREE.Matrix4();
    this.motion = new THREE.Matrix4();
  }

  add(key, s, lane, scale, yaw, rise = -0.14) {
    const matrix = transform(coursePoint(this.level, s, lane), scale, yaw, rise);
    this.queue(key, matrix, s);
    if (footprints[key]) {
      const size = footprints[key];
      const stamp = matrix
        .clone()
        .scale(new THREE.Vector3(size, 1, key === "hedge" || key === "heather" ? size * 0.59 : size));
      stamp.elements[13] += 0.072;
      this.shadows.push(stamp);
    }
    if (key === "mill") {
      const pivot = matrix.clone().multiply(new THREE.Matrix4().makeTranslation(0, 6.06, 2.8));
      this.queue("sails", pivot, s);
    }
    return matrix;
  }

  queue(key, matrix, phase) {
    if (!this.batches.has(key)) this.batches.set(key, []);
    this.batches.get(key).push({ matrix, phase });
  }

  // Give each big set piece one clear approach, with a foreground gap
  // instead of planting a tree directly in the doorway.
  landmarks(j, glow) {
    const { theme, id, width } = this.level;
    const seed = 8921 + id * 67 + j * 247;
    const side = j % 2 ? -1 : 1;
    const at = (fraction) => (j + fraction) * this.span;
    const building = (key, station, bank, lane, size, angle = 0.62) => {
      const s = at(station);
      this.openings.push({ s, bank });
      return this.add(key, s, bank * lane, size, pi - bank * angle);
    };
    const wheel =
      (theme === "carnival" && [0, 3, 6, 10, 13].includes(j)) ||
      (theme === "waterpark" && [3, 11].includes(j)) ||
      (theme === "downtown" && [2, 9].includes(j));
    if (wheel) {
      const base = building(
        "wheel-base",
        0.49,
        -side,
        theme === "carnival" ? 16 : 32,
        theme === "carnival" ? 1.14 : 1.9,
        0.49,
      );
      const hub = base.clone().multiply(new THREE.Matrix4().makeTranslation(0, 8.74, 0));
      this.queue("wheel", hub, 0);
      for (let k = 0; k < 10; k++) this.queue(k % 2 ? "cabin" : "berry-cabin", hub, (2 * pi * k) / 10);
    }
    if ((theme === "garden" && j % 3 === 0) || (theme === "palace" && j % 4 === 2))
      building("glasshouse", 0.45, side, 18.9, 1.21, 0.51);
    if (
      (theme === "candy" && [0, 2, 5, 7, 11, 14].includes(j)) ||
      (theme === "carnival" && !wheel && j % 2 === 1) ||
      (theme === "breakfast" && j % 4 === 1)
    )
      building("sugar-house", 0.373, side, 15.6, 1.18 + sample(seed) * 0.28);
    if ((theme === "mountain" && j % 3 === 0) || (theme === "christmas" && j % 4 !== 2)) {
      building("winter-lodge", 0.28, side, 16.2, 1.14 + sample(seed) * 0.34);
      if (theme === "christmas" && j % 3 === 0) building("sugar-house", 0.72, -side, 15.3, 1.07, 0.76);
    }
    if (theme === "spooky") {
      if (j % 3 !== 2) {
        const tower = building("bell-tower", 0.37, side, 16.2, 1.04 + sample(seed) * 0.17);
        for (const x of [-2.39, 0, 2.39])
          glow?.add(new THREE.Vector3(x, 5.21, 2.84).applyMatrix4(tower), "#ffc153", 3.42, 0.38);
      }
      if (j % 2 === 0 && j % 8 !== 6) {
        const gate = this.add("night-bridge", at(0.52), 0, 1, pi);
        for (const x of [-7.915, 7.915])
          glow?.add(new THREE.Vector3(x, 3.64, 1.2).applyMatrix4(gate), "#ffcf6b", 4.3, 0.62);
      }
    }
    if (theme === "underwater") {
      if (j % 3 !== 1)
        this.add(
          "turtle",
          at(0.165 + 0.2 * sample(seed)),
          side * (width / 2 + 1.25),
          0.84 + 0.27 * sample(seed + 1),
          pi - side * 0.88,
          2.19 + 1.05 * sample(seed + 2),
        );
      const count = j % 3 === 1 ? 4 : 2;
      for (let k = 0; k < count; k++) {
        const t = sample(seed + 15 * k);
        this.add(
          "jelly",
          at(0.493 + k * 0.099),
          -side * (8 + t * 4.78),
          0.65 + t * 0.37,
          pi + side * 0.22,
          3.11 + t * 2.18,
        );
      }
    }
  }

  // Compose a foreground border, then alternate open views with groves
  // and landmarks. The first mill and rainbow are visible from the start.
  district(j, glow) {
    const { theme, width, id } = this.level;
    this.openings.length = 0;
    this.landmarks(j, glow);
    const span = this.span;
    const offset = span * j;
    const bank = width / 2;
    const seed = 5701 * id + j * 127;
    const trees = treeLines[theme],
      beds = flowerBeds[theme],
      sky = skies[theme];
    if (
      ["carnival", "waterpark", "fastfood", "garden", "castle", "breakfast", "candy"].includes(theme) &&
      j % 2 === 1
    )
      this.add("pennants", offset + span * 0.28, 0, 1, pi);
    if (sky && (j % 2 === 0 || theme === "cloud")) {
      const side = j % 4 === 0 ? -1 : 1;
      const moon = theme === "night";
      this.add(
        sky[(j >> 1) % sky.length],
        offset + 57 + sample(seed) * 16,
        side * (moon ? 19 : 24),
        moon ? 1.52 : 1.05 + sample(seed + 3) * 0.65,
        pi + side * 0.21,
        moon ? 12 : 6.6 + sample(seed + 2) * 4,
      );
      if (theme === "cloud" || (theme === "meadow" && j % 4 === 0))
        this.add(sky[1 - ((j >> 1) % 2)], offset + 78, -side * 32, 0.84, pi, 14);
    }
    if (
      ["meadow", "forest", "garden", "castle", "mountain", "breakfast", "christmas", "thundermans"].includes(
        theme,
      )
    ) {
      // Stage little encounters in the clear strip beside the player.
      const side = sample(seed + 61) < 0.5 ? -1 : 1;
      const s = offset + (j ? (0.21 + sample(seed + 7) * 0.57) * span : 12);
      if (j % 3 !== 1) {
        const snail = ["forest", "garden", "meadow"].includes(theme) && (j + id) % 2 === 1;
        this.add(
          snail ? "snail" : "bunny",
          s,
          side * (bank + 1.54),
          snail ? 0.94 : 0.83,
          pi - side * (snail ? 0.26 : 0.72),
        );
      }
      if (j % 3 !== 0 || j === 0)
        this.add("bluebird", s + 9, -side * (bank + 1.62), 0.81, pi + side * 0.57, 1.09);
    }
    if (["night", "forest", "palace", "spooky"].includes(theme)) {
      const count = theme === "night" ? 4 : 2;
      for (let i = 0; i < count; i++) {
        const side = (j + i) % 2 ? 1 : -1;
        const s = offset + ((i + 0.34 + 0.24 * sample(seed + i)) * span) / count;
        const tilt = (side < 0 ? pi : 0) + 0.23;
        const lamp = this.add("bell-lamp", s, side * (bank + 1.94), 1.07, tilt);
        glow?.add(new THREE.Vector3(1.28, 3.16, 0).applyMatrix4(lamp), "#ffb350", 4.86, 0.72);
      }
    }
    if (theme === "meadow" && j % 3 === 0) {
      const side = j % 2 ? -1 : 1;
      this.add("mill", offset + 38, side * 17, 1.32, pi - side * 0.71);
    }
    if (["garden", "forest", "meadow"].includes(theme) && j % 3 !== 2) {
      const side = j % 2 ? 1 : -1;
      this.add(
        "toadstool",
        offset + span * 0.43,
        side * 13.8,
        1.04 + sample(seed + 4) * 0.38,
        pi - side * 0.75,
      );
    }
    for (const side of [-1, 1]) {
      const key = seed + side * 31;
      if (trees) {
        const counts = { forest: 14, meadow: 7, savannah: 2, thundermans: 3, downtown: 3, crystal: 9 };
        const count = counts[theme] ?? 5;
        for (let i = 0; i < count; i++) {
          const k = key + 17 * i;
          const s = offset + ((i + 0.2 + sample(k) * 0.58) * span) / count;
          const name = pick(trees, k + 1);
          const scale =
            (0.86 + sample(k + 5) * 0.74) *
            (theme === "forest" ? 1.33 : name === "mesa" || name === "geode" ? 1.87 : 1);
          const lane =
            (name === "mesa"
              ? 48
              : theme === "waterpark"
                ? 22
                : theme === "fastfood"
                  ? 34
                  : theme === "downtown"
                    ? 12
                    : 26) +
            sample(k + 3) * 8;
          this.add(name, s, side * lane, scale, sample(k + 2) * 2 * pi);
        }
      }
      if (beds) {
        // Offset clusters between banks and leave breaks between drifts.
        const count = theme === "garden" ? 15 : theme === "meadow" ? 12 : 8;
        for (let i = 0; i < count; i++) {
          const k = key + 13 * i;
          const s = offset + ((i + sample(k + 1) * 0.79) * span) / count;
          const kind = pick(beds, k + 2);
          const low = ["hedge", "heather", "jellies"].includes(kind);
          if (kind === "jellies" && sample(k + 11) > 0.45) continue;
          const lane = bank + (low ? 2.65 : 0.95) + sample(k + 3) * 1.15;
          const scale = (0.56 + sample(k + 4) * 0.61) * (theme === "garden" ? 1.26 : 1);
          this.add(kind, s, side * lane, scale, pi - side * (0.28 + sample(k + 5)));
          if (!low && sample(k + 6) > 0.39)
            this.add(pick(beds, k + 7), s + 1.82, side * (bank + 2.3), scale * 0.74, pi - side * 0.7);
        }
      }
    }
  }

  // Replace the former rows of single, identical trees and giant flowers.
  // Return false where a world has its own foreground prop at this station.
  verge(s, side, seed, slot) {
    const { theme, width } = this.level;
    const trees = treeLines[theme];
    if (this.openings.some(({ s: centre, bank }) => side === bank && Math.abs(s - centre) < 9.5)) return true;
    if (theme === "spooky" && slot % 4 === 0 && slot !== 4) {
      this.add(
        slot === 0 ? "lantern" : "heather",
        s,
        side * (9.47 + sample(seed) * 3.3),
        0.98 + sample(seed + 6) * 0.41,
        seed,
      );
      return true;
    }
    if (theme === "underwater" && [1, 4, 7].includes(slot)) {
      this.add("ribbon-kelp", s, side * (8.1 + sample(seed) * 3.4), 0.65 + sample(seed + 8) * 0.77, seed);
      return true;
    }
    if (theme === "cloud" && (slot === 0 || (slot === 6 && sample(seed + 3) > 0.66))) {
      this.add(
        "cloudlet",
        s,
        side * (11 + sample(seed) * 6),
        0.82 + sample(seed + 2) * 0.5,
        pi - side * 0.56,
        3.21 + sample(seed + 3) * 3.34,
      );
      return true;
    }
    if (theme === "candy" && slot % 3 !== 2) {
      const cake = slot === 0;
      this.add(
        cake ? "shortcake" : "swirl",
        s,
        side * (cake ? 16 : 10 + sample(seed) * 4),
        0.65 + sample(seed + 7) * 0.55,
        pi - side * 0.66,
      );
      return true;
    }
    if (theme === "crystal" && slot % 3 === 0) {
      this.add("geode", s, side * (14 + sample(seed) * 4), 0.62 + sample(seed + 2) * 0.63, seed);
      return true;
    }
    if (!["meadow", "forest", "garden", "castle", "palace", "mountain", "night"].includes(theme))
      return false;
    if (["castle", "palace"].includes(theme) && slot === 0) {
      const palace = theme === "palace";
      this.add(
        palace ? "sun-palace" : "keep",
        s,
        side * (20 + sample(seed) * 3),
        0.91 + sample(seed + 22) * 0.38,
        pi - side * 0.66,
      );
      return true;
    }
    if (theme === "mountain" && slot % 3 === 0) {
      this.add(
        "alpine",
        s,
        side * (43 + sample(seed) * 13),
        1.09 + sample(seed + 22) * 0.94,
        pi - side * 0.92,
      );
      return true;
    }
    // Reserve the sightlines to the cottage and mill, including on bends.
    const span = this.span;
    const local = s % span;
    const section = Math.floor(s / span);
    const cottage =
      ["meadow", "garden", "forest"].includes(theme) && section % 3 !== 2 && side === (section % 2 ? 1 : -1);
    const mill = theme === "meadow" && section % 3 === 0 && side === (section % 2 ? -1 : 1);
    if ((cottage && Math.abs(local - span * 0.43) < 11) || (mill && Math.abs(local - 38) < 13)) return true;
    if (["night", "forest", "garden"].includes(theme) && slot % 3 === 0) return false;
    const deep = theme === "forest";
    const chooseTree = deep || theme === "mountain" || sample(seed + 10) < 0.56;
    const type = chooseTree ? pick(trees, seed + 26) : pick(flowerBeds[theme], seed + 6);
    const shrub = ["heather", "hedge"].includes(type);
    const large = chooseTree && !shrub;
    const lane = width / 2 + (large ? 6.4 : 3.8) + sample(seed) * (large ? 6 : 3);
    const size = (large ? 0.78 : 0.92) + sample(seed + 9) * (deep ? 0.98 : 0.56);
    this.add(type, s, side * lane, size, large ? sample(seed + 3) * 2 * pi : pi - side * 0.65);
    return true;
  }

  // Keep jump art on the same centre line and inside the existing trigger.
  obstacle(item) {
    const { theme, id } = this.level;
    if (item.kind === "puddle") {
      this.add("splash", item.s, item.lane, 1, pi + 0.36 * Math.sin(item.s), 0.034);
    } else if (item.kind === "log") {
      const birch = (Math.floor(Number(item.id.slice(1)) / 6) + id) % 2;
      this.add(birch ? "birch" : "oak", item.s, item.lane, 1, pi + (birch ? 0.22 : -0.24), 0);
    } else if (
      item.kind === "tree" &&
      ["meadow", "forest", "castle", "garden", "night", "mountain", "palace", "spooky"].includes(theme)
    ) {
      const grove = {
        forest: "lantern",
        night: "lantern",
        mountain: "frost-fir",
        spooky: "fir",
        meadow: "apple",
      };
      this.add(grove[theme] ?? "cherry", item.s, item.lane, 0.42, pi + item.s, 0);
    } else return false;
    return true;
  }

  finishChunk(parent) {
    if (this.shadows.length) {
      const plane = geometry("footprint", () => new THREE.PlaneGeometry(2, 2).rotateX(-pi / 2));
      const patches = new THREE.InstancedMesh(plane, shade, this.shadows.length);
      patches.name = "Soft ground shadows";
      this.shadows.forEach((stamp, i) => patches.setMatrixAt(i, stamp));
      this.shadows.length = 0;
      parent.add(patches);
    }
    for (const [key, entries] of this.batches) {
      const template = templates.get(key);
      const mesh = new THREE.InstancedMesh(template.geometry, template.material, entries.length);
      mesh.name = "Storybook | " + key;
      const aerial =
        key.endsWith("-balloon") ||
        key === "moon" ||
        key === "cloudlet" ||
        key === "bluebird" ||
        key === "jelly" ||
        key === "turtle";
      mesh.receiveShadow = !aerial;
      mesh.castShadow = !aerial && !["daisies", "lupines", "poppies", "splash"].includes(key);
      for (const [index, entry] of entries.entries()) {
        mesh.setMatrixAt(index, this.matrix.multiplyMatrices(entry.matrix, template.matrixWorld));
      }
      mesh.computeBoundingSphere();
      const gondola = key === "cabin" || key === "berry-cabin";
      if (key === "wheel" || gondola || key === "sails" || aerial || key === "bunny" || key === "snail") {
        mesh.boundingSphere.radius += gondola ? 14 : 3;
        this.moving.push({ mesh, entries, pivot: template.matrixWorld, key });
      } else if (entries.length > 1) {
        const instances = entries.map(({ matrix }) => {
          matrix.multiply(template.matrixWorld);
          const bounds = mesh.geometry.boundingSphere.clone().applyMatrix4(matrix);
          return { matrix, bounds };
        });
        mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
        this.stationary.push({ mesh, instances });
      }
      parent.add(mesh);
    }
    this.batches.clear();
  }

  // A whole grove spans both sides of a bend. Cull individual plants before
  // submitting it, keeping nearby shadow casters outside the camera frame.
  cull(camera, focus, fogFar) {
    camera.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(
      this.matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
    );
    for (const { mesh, instances } of this.stationary) {
      const cluster = mesh.boundingSphere;
      mesh.visible = this.frustum.intersectsSphere(cluster) || cluster.distanceToPoint(focus) < 28;
      if (!mesh.visible) continue;
      let count = 0;
      for (const { matrix, bounds } of instances) {
        if (bounds.distanceToPoint(camera.position) > fogFar) continue;
        if (
          !this.frustum.intersectsSphere(bounds) &&
          (!mesh.castShadow || bounds.distanceToPoint(focus) > 23)
        )
          continue;
        mesh.setMatrixAt(count++, matrix);
      }
      mesh.visible = count > 0;
      mesh.count = count;
      mesh.instanceMatrix.needsUpdate = true;
    }
  }

  update(time) {
    for (const { mesh, entries, pivot, key } of this.moving) {
      for (let i = 0; i < entries.length; i++) {
        const { matrix, phase } = entries[i];
        if (key === "sails") this.motion.makeRotationZ(phase + time * 0.67);
        else if (key === "wheel") this.motion.makeRotationZ(time * 0.32);
        else if (key === "cabin" || key === "berry-cabin") {
          // The pivot follows the rim, but gravity keeps the floor level.
          const a = phase + time * 0.32;
          this.motion.makeRotationZ(0.035 * Math.sin(a * 2));
          this.motion.setPosition(5.62 * Math.cos(a), 5.62 * Math.sin(a), 0);
        } else if (key === "turtle") {
          const a = 1.52 * time + phase;
          this.motion.makeRotationZ(0.155 * Math.sin(a));
          this.motion.setPosition(1.07 * Math.sin(0.63 * time + phase), 0.546 * Math.sin(a), 0);
        } else if (key === "jelly") {
          const a = time * 2.31 + phase;
          const lift = Math.sin(a);
          this.motion.makeScale(1 + 0.07 * lift, 1 - 0.1 * lift, 1 + 0.07 * lift);
          this.motion.setPosition(0.41 * Math.cos(0.65 * time + phase), 0.38 * lift, 0);
        } else if (key === "bluebird") {
          this.motion.makeRotationZ(0.14 * Math.sin(time * 3.2 + phase));
          this.motion.setPosition(0, 0.68 * Math.sin(time * 2.8 + phase), 0);
        } else if (key === "snail") {
          this.motion.makeTranslation(0.46 * Math.sin(0.68 * time + phase), 0, 0);
        } else if (key === "bunny") {
          // A pair of quick hops, then a rest. Start grounded for Gentle motion.
          const hop = (time + Math.floor(phase) * 3) % 6;
          this.motion.makeTranslation(0, hop < 1 ? 0.49 * Math.abs(Math.sin(2 * pi * hop)) : 0, 0);
        } else this.motion.makeTranslation(0, Math.sin(time * 0.64 + phase) * 0.52, 0);
        mesh.setMatrixAt(i, this.matrix.multiplyMatrices(matrix, this.motion).multiply(pivot));
      }
      mesh.instanceMatrix.needsUpdate = true;
    }
  }
}

// Catches have their own small diorama. Local X runs across the stage, so
// the plants frame the friends even if the chase ended on a tight turn.
export function dressStage(stage, theme, finale) {
  const props = {
    meadow: ["cherry", "toadstool"],
    forest: ["lantern", "fir"],
    cloud: ["cloudlet", "sky-balloon"],
    castle: ["keep", "cherry"],
    candy: ["swirl", "sugar-house"],
    crystal: ["geode", "geode"],
    garden: ["glasshouse", "bluebird"],
    night: ["lantern", "moon"],
    mountain: ["alpine", "frost-fir"],
    palace: ["cherry", "sun-palace"],
    spooky: ["bell-tower", "moon"],
    minecraft: ["fir", "alpine"],
    pokemon: ["apple", "cherry"],
    carnival: ["rose-balloon", "swirl"],
    underwater: ["reef", "turtle"],
    christmas: ["winter-lodge", "frost-fir"],
    breakfast: ["apple", "mill"],
    downtown: ["cherry", "sky-balloon"],
    thundermans: ["apple", "bluebird"],
    fastfood: ["palms", "shortcake"],
    waterpark: ["palms", "palms"],
    savannah: ["mesa", "mesa"],
  };
  const scale = finale ? 1.88 : 1;
  const add = (name, x, y, z, size, turn) => {
    const prop = templates.get(name).clone();
    const anchor = new THREE.Group();
    anchor.position.set(x * scale, y * scale, z * scale);
    anchor.rotation.y = turn;
    anchor.scale.setScalar(size * scale);
    prop.castShadow = prop.receiveShadow = true;
    anchor.add(prop);
    stage.add(anchor);
  };
  props[theme].forEach((name, i) => {
    const side = i ? 1 : -1;
    const floating = name === "moon" || name === "cloudlet" || name === "bluebird" || name === "turtle";
    const large = [
      "alpine",
      "sun-palace",
      "keep",
      "glasshouse",
      "winter-lodge",
      "bell-tower",
      "sugar-house",
    ].includes(name);
    add(name, side * 8.7, floating ? 4.3 : -0.12, -6.6, large ? 0.49 : 0.95, -side * 0.54);
    for (let k = 0; k < 5; k++) {
      const seed = 7 * k + side;
      const planting = flowerBeds[theme] || ["poppies", "daisies", "lupines"];
      add(
        pick(planting, seed),
        side * (3.78 + sample(seed + 1) * 2.3),
        -0.1,
        1.6 - k * 1.82,
        0.53 + sample(seed + 2) * 0.76,
        -side * 0.6,
      );
    }
  });
}
