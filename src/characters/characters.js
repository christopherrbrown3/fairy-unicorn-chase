import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { clone } from "three/addons/utils/SkeletonUtils.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { CHARACTER, LEVELS } from "../config/levels.js";

// Original sculpted storybook cast. Geometry is shared; skeletons, expressions,
// and palette materials belong to each instance. Source: blender_characters.py.
const templates = new Map();
let loading;
export function loadCharacterAssets(baseURL = document.baseURI) {
  if (!loading) {
    const loader = new GLTFLoader();
    loader.setMeshoptDecoder(MeshoptDecoder);
    loading = Promise.all(
      ["glender", "unicorn", "mia"].map(async (name) => {
        const { scene } = await loader.loadAsync(
          new URL(`assets/models/${name}.glb`, baseURL).href,
        );
        templates.set(name, scene);
      }),
    ).catch((error) => {
      loading = null;
      throw error;
    });
  }
  return loading;
}

// Broad studio reflections, computed once per renderer. Applied to characters
// only, preserving the existing lighting and palette of every world.
export function createCharacterEnvironment(renderer) {
  const room = new RoomEnvironment();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const environment = pmrem.fromScene(room, 0.06, 0.1, 100, { size: 128 });
  room.dispose();
  pmrem.dispose();
  return environment;
}

const surfaceMaps = new Map();
function fibers(kind) {
  if (surfaceMaps.has(kind)) return surfaceMaps.get(kind);
  const size = kind === "silk" ? 128 : 256,
    pixels = new Uint8Array(size * size * 4);
  // Periodic, unequal bands of hair with a finer filament running through
  // each. Both maps use the same curves so the shine follows the pigment.
  for (let y = 0; y < size; y++)
    for (let x = 0; x < size; x++) {
      const t = (2 * Math.PI * y) / size;
      const a = (2 * Math.PI * x) / size;
      const u =
        a + 0.018 * Math.sin(3 * a - t) + 0.012 * Math.sin(5 * a + 2 * t);
      const light =
        0.38 * Math.sin(11 * u + 0.4 * Math.cos(t)) +
        0.28 * Math.sin(29 * u) +
        0.21 * Math.sin(43 * u + 1.5) +
        0.13 * Math.sin(81 * u);
      const i = (y * size + x) * 4;
      if (kind === "glints") {
        pixels.set(
          [218 + 36 * light, 207 + 47 * light, 189 + 63 * light, 255],
          i,
        );
      } else if (kind === "hair") {
        const slope =
          14 * Math.cos(11 * u) +
          20 * Math.cos(29 * u) +
          22 * Math.cos(43 * u + 1.5) +
          18 * Math.cos(81 * u);
        pixels.set([128 + slope, 128 + 3 * Math.sin(t), 248, 255], i);
      } else {
        pixels.set(
          [128 + Math.sin(32 * a) * 10, 128 + Math.sin(32 * t) * 10, 253, 255],
          i,
        );
      }
    }
  const texture = new THREE.DataTexture(pixels, size, size);
  texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  texture.magFilter = THREE.LinearFilter;
  texture.minFilter = THREE.LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  if (kind === "silk") texture.repeat.set(6, 4);
  texture.needsUpdate = true;
  surfaceMaps.set(kind, texture);
  return texture;
}
const rainbow = ["#ed91b5", "#ffd476", "#9bd4b2", "#8acfe9", "#baa2e2"];
// The main lock keeps the original mane color. The highlight and shadow
// locks pick up a second hue, like ribbons woven through the mane.
const finery = {
  meadow: "garden",
  forest: "orchard",
  cloud: "frost",
  castle: "royal",
  candy: "garden",
  crystal: "frost",
  garden: "butterfly",
  night: "comet",
  mountain: "frost",
  palace: "royal",
  spooky: "comet",
  minecraft: "orchard",
  pokemon: "comet",
  carnival: "butterfly",
  underwater: "royal",
  christmas: "orchard",
  breakfast: "orchard",
  downtown: "royal",
  thundermans: "comet",
  fastfood: "garden",
  waterpark: "butterfly",
  savannah: "garden",
};
const shades = [0, -0.085, 0.06, -0.135, 0.12];
const hues = [0, -0.035, 0.03, -0.05, 0.065];
function makeMaterial(source, hair, environment, isUnicorn) {
  const name = source.name;
  const mat = new THREE.MeshPhysicalMaterial({
    name,
    color: source.color,
    vertexColors: source.vertexColors,
    roughness: source.roughness,
    metalness: source.metalness,
    opacity: source.opacity,
    transparent: source.transparent,
    side: source.side,
    envMap: environment,
    envMapIntensity: 0.42,
  });
  if (name.startsWith("Hair |")) {
    const index = Number(name.match(/strand (\d)/)?.[1] || 0);
    mat.color.set(hair === "rainbow" ? rainbow[index] : (hair ?? "#f1bf66"));
    if (hair !== "rainbow")
      mat.color.offsetHSL(
        isUnicorn ? hues[index] : hues[index] * 0.29,
        0.04,
        isUnicorn ? shades[index] : shades[index] * 0.73,
      );
    mat.roughness = 0.43;
    mat.metalness = 0.01;
    mat.sheen = 0.35;
    mat.sheenColor.copy(mat.color).lerp(new THREE.Color("#fff4db"), 0.65);
    mat.sheenRoughness = 0.43;
    mat.map = fibers("glints");
    mat.normalMap = fibers("hair");
    mat.normalScale.setScalar(0.51);
    mat.anisotropy = 0.45;
    mat.anisotropyRotation = Math.PI / 2;
  } else if (name.startsWith("Coat |") || name.startsWith("Skin |")) {
    mat.roughness = 0.58;
    mat.sheen = 0.22;
    mat.sheenColor.set("#f7d5c0");
    mat.sheenRoughness = 0.75;
    mat.envMapIntensity = 0.22;
  } else if (name.startsWith("Dress |")) {
    mat.sheen = 0.55;
    mat.sheenColor.set("#bbdef4");
    mat.sheenRoughness = 0.65;
    mat.normalMap = fibers("silk");
    mat.normalScale.setScalar(0.15);
    mat.side = THREE.DoubleSide;
  } else if (name.startsWith("Eyes |")) {
    mat.clearcoat = 1;
    mat.clearcoatRoughness = 0.23;
    mat.envMapIntensity = 0.34;
    if (name.includes("iris") && isUnicorn)
      mat.color
        .set("#7250b1")
        .lerp(new THREE.Color(hair === "rainbow" ? "#68ced8" : hair), 0.38);
  } else if (name.startsWith("Wings | opal")) {
    mat.side = THREE.DoubleSide;
    mat.depthWrite = false;
    mat.transparent = true;
    mat.color.set("#ffffff");
    mat.opacity = 0.74;
    mat.iridescence = 0.58;
    mat.emissive.set("#3655a0");
    mat.emissiveIntensity = 0.28;
    mat.iridescenceIOR = 1.3;
    mat.iridescenceThicknessRange = [180, 410];
    mat.roughness = 0.58;
    mat.clearcoat = 0.15;
    mat.clearcoatRoughness = 0.65;
    // Thin membranes catch the world's light without reflecting studio walls.
    mat.envMap = null;
    mat.envMapIntensity = 0;
  } else if (name.startsWith("Finery |")) {
    mat.clearcoat = 0.45;
    mat.envMapIntensity = 0.7;
  } else if (name.startsWith("Gold |")) mat.envMapIntensity = 0.9;
  else if (isUnicorn && name.startsWith("Hooves |"))
    mat.color
      .set("#9077a1")
      .lerp(new THREE.Color(hair === "rainbow" ? rainbow[2] : hair), 0.46);
  return mat;
}

function instantiate(
  name,
  { hair = CHARACTER.hair, environment = null, style } = {},
) {
  const template = templates.get(name);
  if (!template) throw new Error(`Character asset ${name} has not loaded`);
  const root = new THREE.Group(),
    body = new THREE.Group(),
    model = clone(template);
  root.add(body);
  body.add(model);
  // All six pins are skinned to the same head. Keep just the selected mesh
  // before allocating instance materials or uploading any skeleton textures.
  const unused = [];
  model.traverse((o) => {
    if (
      o.isMesh &&
      o.material.name.startsWith("Finery |") &&
      o.material.name !== `Finery | ${style}`
    )
      unused.push(o);
  });
  unused.forEach((o) => o.removeFromParent());
  const materials = new Map(),
    bones = {},
    morphs = [],
    rests = new Map();
  model.updateMatrixWorld(true);
  model.traverse((o) => {
    if (o.isBone) {
      bones[o.name] = o;
      const basis = o.getWorldQuaternion(new THREE.Quaternion());
      rests.set(o, {
        quaternion: o.quaternion.clone(),
        basis,
        inverse: basis.clone().invert(),
      });
    }
    if (!o.isMesh) return;
    const source = o.material;
    if (!materials.has(source))
      materials.set(
        source,
        makeMaterial(source, hair, environment, name === "unicorn"),
      );
    o.material = materials.get(source);
    o.userData.ownedMaterial = true;
    o.castShadow = o.receiveShadow = !o.material.transparent;
    // Bind-pose bounds exclude galloping hooves and fluttering wings.
    o.frustumCulled = false;
    if (o.morphTargetDictionary?.Blink !== undefined) morphs.push(o);
  });
  root.userData = {
    body,
    bones,
    rests,
    morphs,
    model,
    asset: name,
    materials: [...materials.values()],
  };
  return root;
}

const rotation = new THREE.Quaternion(),
  localRotation = new THREE.Quaternion();
const angles = new THREE.Euler();
function pose(character, bone, x = 0, y = 0, z = 0) {
  if (!bone) return;
  const rest = character.userData.rests.get(bone);
  rotation.setFromEuler(angles.set(x, y, z));
  localRotation.copy(rest.inverse).multiply(rotation).multiply(rest.basis);
  bone.quaternion.copy(rest.quaternion).multiply(localRotation);
}
function blink(character, time, offset) {
  const phase = (time + offset) % 4.8;
  const strength =
    phase < 4.58 ? 0 : Math.sin(((phase - 4.58) / 0.22) * Math.PI);
  for (const mesh of character.userData.morphs)
    mesh.morphTargetInfluences[mesh.morphTargetDictionary.Blink] = strength;
}

export function makePony({
  unicorn = false,
  hair = CHARACTER.hair,
  environment = null,
  style = "garden",
} = {}) {
  const root = instantiate(unicorn ? "unicorn" : "glender", {
    hair,
    environment,
    style,
  });
  root.name = unicorn ? "White unicorn" : "Glender";
  const u = root.userData,
    b = u.bones;
  Object.assign(u, {
    unicorn,
    head: b.head,
    mane: b.mane,
    tail: b.tail,
    hooves: [b.front_L_hoof, b.front_R_hoof, b.back_L_hoof, b.back_R_hoof],
    legs: [b.front_L, b.front_R, b.back_L, b.back_R],
    knees: [b.front_L_shin, b.front_R_shin, b.back_L_shin, b.back_R_shin],
  });
  return root;
}
export function makeMia(options) {
  const root = instantiate("mia", options);
  root.name = "Mia";
  const u = root.userData;
  Object.assign(u, {
    head: u.bones.head,
    arm: u.bones.arm_R,
    hand: u.bones.palm_R,
    wings: [u.bones.wing_L, u.bones.wing_R],
  });
  return root;
}
export function makeRider(options) {
  const pony = makePony(options),
    mia = makeMia(options);
  pony.userData.body.add(mia);
  pony.userData.mia = mia;
  return pony;
}
// Positive weights fan the locks out, negative ones shorten them into a bob.
// Hold this silhouette through the chase, collection portraits and finale.
const haircuts = {
  meadow: 0.32,
  forest: -0.74,
  cloud: 1,
  castle: 0.62,
  candy: -0.91,
  crystal: -0.35,
  garden: 0.83,
  night: 0.94,
  mountain: -0.84,
  palace: 1,
  spooky: 0.52,
  minecraft: -1,
  pokemon: -0.52,
  carnival: 0.68,
  underwater: 0.92,
  christmas: -0.38,
  breakfast: 0.28,
  downtown: -0.97,
  thundermans: 0.78,
  fastfood: -0.61,
  waterpark: -0.26,
  savannah: 0.48,
};
export function makeCollectionUnicorn(id, options = {}) {
  const { mane, theme } = LEVELS[id];
  const pony = makePony({
    ...options,
    unicorn: true,
    hair: mane,
    style: finery[theme],
  });
  const shape = haircuts[theme] ?? 0;
  for (const mesh of pony.userData.morphs) {
    const index = mesh.morphTargetDictionary[shape < 0 ? "Bob" : "Plume"];
    if (index !== undefined)
      mesh.morphTargetInfluences[index] = Math.abs(shape);
  }
  pony.userData.offset = (id + 1) * 1.73;
  return pony;
}

const gaitOffsets = [0, 0.87, Math.PI - 0.21, Math.PI + 0.7];
export function animatePony(
  pony,
  time,
  {
    running = true,
    boost = false,
    jump = 0,
    steer = 0,
    water = 0,
    celebrate = false,
    reduced = false,
  } = {},
) {
  const u = pony.userData;
  time += u.offset ?? 0;
  const dt = Math.max(0, time - (u.lastPose ?? time));
  u.lastPose = time;
  // Integrate cadence. Crossing into a boost mid-stride must preserve which
  // foot is on the ground and the direction it was travelling.
  const phase = (u.stride =
    (u.stride ?? time * 10.5) + dt * (boost ? 14 : 10.5));
  const tuck = THREE.MathUtils.smoothstep(jump, 0, 0.7);
  let sole = Infinity;
  u.legs.forEach((leg, i) => {
    const stride = phase + gaitOffsets[i];
    const front = i < 2;
    // In stance the feet move towards the tail. Knees fold back and hocks
    // forward on the return stroke. The pastern rolls over the toe at lift.
    const recover = running ? Math.max(0, -Math.cos(stride)) : 0;
    const flex = recover * recover * (front ? 1.12 : -0.83);
    const swing = running ? Math.sin(stride) * (front ? 0.57 : 0.5) : 0;
    const thigh = THREE.MathUtils.lerp(
      swing - 0.4 * flex,
      front ? -0.84 : 0.6,
      tuck,
    );
    const knee = THREE.MathUtils.lerp(flex, front ? 1.28 : -0.85, tuck);
    const hoof = THREE.MathUtils.lerp(
      -0.68 * swing + recover * (front ? 0.36 : 0.73),
      0.62,
      tuck,
    );
    pose(pony, leg, thigh);
    pose(pony, u.knees[i], knee);
    pose(pony, u.hooves[i], hoof);
    // Project both ends of the sole down the articulated leg. These pivot
    // offsets correspond to the fetlock, cannon and toe in the Blender rig.
    if (running) {
      const offset = front ? 0.044 : -0.126,
        shin = thigh + knee,
        foot = shin + hoof;
      const height =
        1.396 -
        0.67 * Math.cos(thigh) -
        offset * Math.sin(thigh) -
        0.42 * Math.cos(shin) +
        (0.014 + offset) * Math.sin(shin) -
        0.297 * Math.cos(foot) -
        0.118 * Math.sin(foot) -
        0.172 * Math.abs(Math.sin(foot));
      sole = Math.min(sole, height);
    }
  });
  pose(
    pony,
    u.bones.neck,
    running ? Math.sin(phase) * 0.025 : Math.sin(time * 1.5) * 0.012,
  );
  pose(
    pony,
    u.head,
    running ? Math.sin(phase + 0.5) * 0.035 : Math.sin(time * 1.4) * 0.02,
    reduced ? 0 : Math.sin(time * 0.85) * 0.045,
  );
  pose(
    pony,
    u.mane,
    reduced ? 0 : Math.sin(time * 3.4) * 0.025,
    0,
    steer * 0.025,
  );
  pose(
    pony,
    u.tail,
    reduced ? 0 : (running ? 0.13 : 0) + Math.sin(time * 4.2) * 0.085,
    reduced ? 0 : Math.sin(time * 2.3) * 0.17,
    reduced ? 0 : steer * 0.15 + Math.sin(time * 3.1) * 0.11,
  );
  pose(
    pony,
    u.bones.tail_tip,
    reduced ? 0 : (running ? 0.17 : 0) + Math.sin(time * 4.2 - 1.2) * 0.095,
    reduced ? 0 : Math.sin(time * 2.3 - 1.1) * 0.18,
    reduced ? 0 : steer * 0.19 + Math.sin(time * 3.1 - 1.6) * 0.12,
  );
  // A single suspended phase as the legs gather under the belly.
  const airborne = 0.208 * Math.max(0, Math.sin(phase + 0.36)) ** 4;
  u.body.position.y = running
    ? (1 - tuck) * THREE.MathUtils.clamp(0.006 + airborne - sole, -0.142, 0.102)
    : Math.sin(time * 1.7) * 0.008;
  u.body.rotation.set(
    jump > 0 ? -0.07 : celebrate && !reduced ? Math.sin(time * 2.5) * 0.035 : 0,
    0,
    -steer * 0.075,
  );
  blink(pony, time, u.unicorn ? 1.3 : 0);
  if (u.mia) {
    const mia = u.mia,
      m = mia.userData;
    blink(mia, time, 0.8);
    pose(
      mia,
      m.bones.spine,
      jump > 0
        ? -0.08
        : boost
          ? 0.055
          : running
            ? Math.sin(phase + 0.7) * 0.018
            : 0,
    );
    pose(mia, m.head, 0, reduced ? 0 : Math.sin(time * 1.25) * 0.055);
    pose(
      mia,
      m.bones.hair,
      reduced ? 0 : Math.sin(time * 3.7) * 0.045,
      0,
      reduced ? 0 : Math.sin(time * 2.8) * 0.065 + steer * 0.11,
    );
    // A held spray can retrigger before the first one ends. Use a continuous
    // gesture so it keeps flowing through the hand across those retriggers.
    const target = THREE.MathUtils.smoothstep(water, 0, 0.24);
    m.cast = running ? THREE.MathUtils.damp(m.cast ?? 0, target, 16, dt) : 0;
    const reach = m.cast;
    const wave = reduced ? 0 : Math.sin(time * 4.7);
    pose(mia, m.arm, -0.88 * reach, (0.12 + 0.12 * wave) * reach, 0.76 * reach);
    pose(mia, m.bones.forearm_R, (0.34 + wave * 0.09) * reach, 0.65 * reach);
    pose(mia, m.hand, -0.16 * reach, 0, 0.42 * reach);
    m.wings.forEach((wing, i) =>
      pose(
        mia,
        wing,
        0,
        (i ? 1 : -1) *
          (0.12 + (reduced ? 0 : Math.sin(time * (running ? 6 : 3)) * 0.26)),
      ),
    );
  }
}
