import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { LEVELS, coursePoint, groundWave } from "../config/levels.js";
import {
  makeRider,
  makeCollectionUnicorn,
  animatePony,
  createCharacterEnvironment,
} from "../characters/characters.js";
import { World } from "../worlds/world.js";
import { Chase } from "./chase.js";
import { GuideStar } from "./guide-star.js";
import { Particles } from "./particles.js";
import { WaterMagic } from "./water-magic.js";
import { RainbowTrail } from "./rainbow-trail.js";
import {
  disposeTree,
  group,
  mesh,
  geometry,
  cylinder,
} from "../art/primitives.js";
import {
  Atmosphere,
  contactShadowMaterial,
  setStorybookLevel,
  terrainMaterial,
  paintDetail,
} from "../art/atmosphere.js";
import { rainbow } from "../worlds/props.js";
import { dressStage } from "../worlds/storybook.js";

export class GameScene {
  constructor(
    canvas,
    {
      onEvent,
      onFrame,
      onContextLoss,
      reducedMotion = false,
      quality = "auto",
    } = {},
  ) {
    this.canvas = canvas;
    this.onEvent = onEvent;
    this.onFrame = onFrame;
    this.reducedMotion = reducedMotion;
    this.quality = quality;
    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      powerPreference: "high-performance",
    });
    this.renderer.setPixelRatio(this.pixelRatio());
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    // Neutral tone mapping keeps authored pastels and character colours true;
    // ACES washed them toward grey and shifted the golden manes.
    this.renderer.toneMapping = THREE.NeutralToneMapping;
    this.renderer.toneMappingExposure = 1.05;
    this.renderer.shadowMap.enabled = quality !== "low";
    paintDetail.value = quality === "low" ? 0 : 1;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene();
    this.fill = new THREE.HemisphereLight("#fff5e8", "#668f91", 1.65);
    this.scene.add(this.fill);
    this.sun = new THREE.DirectionalLight("#fff0d5", 2.65);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(1024, 1024);
    Object.assign(this.sun.shadow.camera, {
      left: -26,
      right: 26,
      top: 26,
      bottom: -26,
      near: 1,
      far: 110,
    });
    this.sun.shadow.bias = -0.0003;
    this.sun.shadow.normalBias = 0.075;
    this.sun.shadow.radius = 2;
    this.scene.add(this.sun, this.sun.target);
    this.rim = new THREE.DirectionalLight("#c5e7ff", 0.9);
    this.rim.position.set(30, 12, -40);
    this.scene.add(this.rim);
    this.atmosphere = new Atmosphere(this.scene);
    this.camera = new THREE.PerspectiveCamera(52, 1, 0.1, 230);
    this.lastTime = performance.now();
    this.elapsed = 0;
    this.characterEnvironment = createCharacterEnvironment(this.renderer);
    this.characterOptions = { environment: this.characterEnvironment.texture };
    this.player = makeRider(this.characterOptions);
    this.scene.add(this.player);
    this.unicorn = makeCollectionUnicorn(0, this.characterOptions);
    this.scene.add(this.unicorn);
    this.sprayArt = new WaterMagic(this.scene);
    this.shadowRoot = group(this.scene);
    this.shadows = [0, 1].map(() => {
      const s = mesh(
        this.shadowRoot,
        geometry("shadow", () => new THREE.PlaneGeometry(2, 2)),
        "#344959",
        [0, 0, 0],
        [1.05, 1.65, 1],
        { transparent: true, opacity: 0.13, depthWrite: false },
      );
      s.material = contactShadowMaterial();
      s.rotation.x = -Math.PI / 2;
      return s;
    });
    this.particles = new Particles(this.scene);
    this.trail = new RainbowTrail(this.scene);
    this.guideStar = new GuideStar();
    this.scene.add(this.guideStar);
    this.steer = 0;
    this.mode = "title";
    this.state = null;
    this.friends = [];
    this.averageFrame = 16;
    this.frameCount = 0;
    this.uiTick = 0;
    canvas.addEventListener("webglcontextlost", (e) => {
      e.preventDefault();
      this.mode = "paused";
      onContextLoss?.();
    });
    this.resize = () => {
      this.renderer.setSize(innerWidth, innerHeight, false);
      this.camera.aspect = innerWidth / innerHeight;
      this.camera.updateProjectionMatrix();
      if (this.mode === "title" && this.level) this.setStageCamera(true);
      if (this.mode === "final" || this.mode === "celebrate")
        this.setStageCamera(false, true);
    };
    addEventListener("resize", this.resize);
    this.resize();
    this.showTitle();
    this.renderer.setAnimationLoop(() => this.frame());
  }
  pixelRatio() {
    return this.quality === "low"
      ? 1
      : this.quality === "high"
        ? Math.min(devicePixelRatio, 2)
        : Math.min(devicePixelRatio, 1.5);
  }
  setQuality(value) {
    this.quality = value;
    this.renderer.setPixelRatio(this.pixelRatio());
    this.setShadows(value !== "low");
    paintDetail.value = value === "low" ? 0 : 1;
    this.frameCount = 0;
    this.averageFrame = 16;
    this.resize();
  }
  setShadows(enabled) {
    this.renderer.shadowMap.enabled = enabled;
    this.scene.traverse((o) => {
      if (o.material) {
        const materials = Array.isArray(o.material) ? o.material : [o.material];
        materials.forEach((m) => (m.needsUpdate = true));
      }
    });
  }
  setWorld(id) {
    this.world?.dispose();
    if (this.celebrationArt) disposeTree(this.celebrationArt);
    this.celebrationArt = null;
    this.friends.forEach(disposeTree);
    this.friends = [];
    disposeTree(this.unicorn);
    this.unicorn = makeCollectionUnicorn(id, this.characterOptions);
    this.scene.add(this.unicorn);
    this.world = new World(this.scene, LEVELS[id]);
    this.level = LEVELS[id];
    const dark = ["night", "crystal", "spooky"].includes(this.level.theme);
    const horizon = this.atmosphere.setLevel(this.level);
    this.scene.fog.color.copy(horizon);
    this.scene.fog.near = dark ? 48 : 70;
    this.scene.fog.far = dark ? 150 : 185;
    setStorybookLevel(this.level, horizon, groundWave(this.level));
    // A warm key over a cool sky fill and a ground-tinted bounce: shade reads as
    // soft colour rather than grey, and every world's light matches its palette.
    this.fill.color
      .set(dark ? "#d2cff0" : "#f2f4ff")
      .lerp(new THREE.Color(this.level.sky), dark ? 0 : 0.25);
    this.fill.groundColor
      .set(this.level.ground)
      .multiplyScalar(dark ? 0.5 : 0.6);
    this.fill.intensity = dark ? 1.1 : 1.45;
    this.sun.color.set(dark ? "#c5d6ff" : "#fff5e8");
    this.sun.intensity = dark ? 1.7 : 3.05;
    this.rim.color.set(dark ? "#d6a6f1" : "#c5e7ff");
    if (this.level.theme === "underwater") {
      this.scene.fog.near = 50;
      this.scene.fog.far = 155;
      this.fill.color.set("#c7f4ee");
      this.fill.groundColor.set("#619ea9");
      this.fill.intensity = 1.75;
      this.sun.color.set("#ddfff3");
      this.sun.intensity = 2.1;
      this.rim.color.set("#8edbff");
    }
    this.particles.clear();
    this.trail.clear();
  }
  position(model, s, lane = 0, y = 0) {
    const p = coursePoint(this.level, s, lane);
    model.position.set(p.x, p.y + y, p.z);
    model.rotation.y = p.yaw;
    return p;
  }
  showTitle() {
    if (!this.world || this.level.id !== 0) this.setWorld(0);
    if (this.celebrationArt) {
      disposeTree(this.celebrationArt);
      this.celebrationArt = null;
    }
    this.world.root.visible = true;
    this.friends.forEach(disposeTree);
    this.friends = [];
    this.mode = "title";
    this.state = null;
    this.sprayArt.clear();
    this.trail.clear();
    this.position(this.player, 0, 0);
    this.player.visible = true;
    this.unicorn.visible = true;
    this.camera.fov = 48;
    this.camera.updateProjectionMatrix();
    this.setStageCamera(true);
  }
  start(id) {
    this.setWorld(id);
    this.state = new Chase(this.level);
    this.mode = "playing";
    this.steer = 0;
    this.sprayArt.clear();
    this.position(this.player, 0);
    this.position(this.unicorn, this.state.unicornS);
    this.camera.fov = 52;
    this.updateChaseCamera(1, true);
    this.lastTime = performance.now();
  }
  pause() {
    if (this.mode === "playing") {
      this.mode = "paused";
      this.steer = 0;
    }
  }
  resume() {
    if (this.mode === "paused") {
      this.mode = "playing";
      this.lastTime = performance.now();
    }
  }
  spray() {
    return this.mode === "playing" && this.state.spray();
  }
  celebrate(final = false) {
    this.mode = final ? "final" : "celebrate";
    this.guideStar.visible = false;
    this.trail.clear();
    this.steer = 0;
    this.sprayArt.clear();
    const s = this.state.s;
    this.camera.fov = 52;
    this.camera.updateProjectionMatrix();
    this.setStageCamera(false, false);
    // Keep the whole cast on a level stage even when the catch was on
    // a slope or bend. All positions use the same frame as the portrait.
    this.world.root.visible = false;
    this.celebrationArt = group(this.scene);
    const base = coursePoint(this.level, s);
    const stage = group(this.celebrationArt, [base.x, base.y, base.z]);
    stage.rotation.y = base.yaw + (final ? 0.08 : 0.46);
    const island = cylinder(
      stage,
      this.level.ground,
      [0, -0.6, 0],
      [32, 1, 32],
    );
    island.material = terrainMaterial(this.level.ground);
    island.userData.ownedMaterial = true;
    if (final) {
      this.unicorn.visible = false;
      const rows = Math.ceil(LEVELS.length / 9);
      const columns = Math.ceil(LEVELS.length / rows);
      const placeOnStage = (model, x, y, z, turn) => {
        model.position
          .set(x, y, z)
          .applyQuaternion(stage.quaternion)
          .add(stage.position);
        model.rotation.y = stage.rotation.y + turn;
      };
      for (let row = 0; row < rows; row++) {
        const count = Math.min(columns, LEVELS.length - row * columns);
        const rise = (rows - row - 1) * 0.94;
        const z = row * 4.1 - 1.35;
        const width = (count - 1) * 2.7 + 3.25;
        if (rise > 0) {
          const block = geometry(
            "risers-" + width + "-" + rise,
            () => new RoundedBoxGeometry(width, rise + 0.07, 4.1, 2, 0.18),
          );
          const step = mesh(stage, block, "#f9efdb", [0, rise / 2 - 0.085, z]);
          step.name = "Friend celebration riser";
          const ribbon = geometry(
            "trim-" + width,
            () => new RoundedBoxGeometry(width + 0.02, 0.105, 4.12, 2, 0.05),
          );
          mesh(stage, ribbon, "#eda954", [0, rise - 0.31, z]);
        }
        for (let col = 0; col < count; col++) {
          const u = makeCollectionUnicorn(
            row * columns + col,
            this.characterOptions,
          );
          this.scene.add(u);
          const x = (col - (count - 1) / 2) * 2.7;
          const gap = rise === 0 ? Math.sign(x) * 0.98 : 0;
          placeOnStage(
            u,
            x + gap,
            rise,
            z,
            -0.033 * x + (col % 2 ? 0.18 : -0.18),
          );
          u.scale.setScalar(0.82);
          this.friends.push(u);
        }
      }
      placeOnStage(this.player, 0, 0, rows * 4.1 - 0.3, -0.18);
    } else {
      const disc = geometry(
        "stage disc",
        () => new THREE.CylinderGeometry(1, 1, 1, 72),
      );
      mesh(stage, disc, "#ffdc8e", [0, -0.12, 0], [4.2, 0.17, 3.15]);
      mesh(stage, disc, this.level.road, [0, -0.103, 0], [4.05, 0.17, 3.0]);
    }
    dressStage(stage, this.level.theme, final);
    const arc = rainbow(stage, final ? 1.74 : 1.06);
    arc.position.set(0, 0.35, final ? -9 : -6.3);
    const heartShape = new THREE.Shape();
    heartShape.moveTo(0, -0.45);
    heartShape.bezierCurveTo(-0.9, 0.05, -0.75, 0.8, 0, 0.4);
    heartShape.bezierCurveTo(0.75, 0.8, 0.9, 0.05, 0, -0.45);
    const heartGeo = geometry(
      "celebration-heart",
      () => new THREE.ShapeGeometry(heartShape, 8),
    );
    for (let i = 0; i < 12; i++) {
      // Hearts face the camera, away from the sun, so they carry their own soft light.
      const color = ["#ed9ab6", "#ffce7e", "#a5dbe5"][i % 3];
      const heart = mesh(
        this.celebrationArt,
        heartGeo,
        color,
        [0, 0, 0],
        [0.32, 0.32, 0.32],
        { side: THREE.DoubleSide, emissive: color, emissiveIntensity: 0.55 },
      );
      const side = i % 2 ? -1 : 1;
      heart.position.set(
        side * (3.24 + (i % 3) * 0.79),
        2.04 + Math.floor(i / 2) * 0.59,
        -1 - (i % 3),
      );
      if (final) heart.position.multiplyScalar(2.6);
      heart.position.applyQuaternion(stage.quaternion).add(stage.position);
      heart.userData.baseY = heart.position.y;
      heart.userData.phase = i;
    }
    this.particles.emit(
      this.player.position.clone().add(new THREE.Vector3(0, 4, 0)),
      "#ffe194",
      65,
    );
  }
  setStageCamera(title = false, snap = false) {
    const s = this.state?.s ?? 0;
    const p = coursePoint(this.level, s);
    const base = new THREE.Vector3(p.x, p.y, p.z);
    const aspect = this.camera.aspect;
    const portrait = title && aspect <= 1;
    const final = this.mode === "final";
    const yaw = p.yaw + (title ? 0.67 : final ? 0.08 : 0.46);
    const front = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw));
    const across = new THREE.Vector3(front.z, 0, -front.x);
    const look = base.clone();
    let distance, rise;
    if (title) {
      distance = portrait ? 16 : 9.35 * Math.max(1, 1.26 / aspect);
      rise = portrait ? 2 : 2.73;
      look.y += portrait ? 5.6 : 1.73;
      if (!portrait) look.addScaledVector(across, -distance * 0.257 * aspect);
      this.unicorn.position
        .copy(base)
        .addScaledVector(across, -2.82)
        .addScaledVector(front, -0.51);
      this.unicorn.rotation.y = yaw + 0.76;
      // The landscape menu pushes the camera to one side. Compensate for
      // that viewing angle so both friends keep a three-quarter silhouette.
      this.player.rotation.y = yaw - 0.43 - (portrait ? 0 : Math.atan(0.257 * aspect));
      if (portrait) look.addScaledVector(across, -1.41);
    } else if (final) {
      const fit = Math.max(1, 1.32 / aspect);
      distance = 23.8 * fit;
      rise = 10.75 * fit;
      look.addScaledVector(front, 4.25);
      look.y += 2.65;
    } else {
      distance = (innerHeight < 450 ? 9.65 : 8.65) * Math.max(1, 1.04 / aspect);
      rise = 2.22;
      look.y += 1.94;
      this.player.position.copy(base).addScaledVector(across, -1.47);
      this.unicorn.position.copy(base).addScaledVector(across, 1.47);
      this.player.rotation.y = yaw + 0.48;
      this.unicorn.rotation.y = yaw - 0.68;
    }
    this.stageLook = look;
    this.stageCam = look.clone().addScaledVector(front, distance);
    this.stageCam.y += rise;
    // Cut to the front of the stage, then ease in. Interpolating from the
    // chase camera would fly right through the characters and the rainbow.
    const pullback = title || snap || this.reducedMotion ? 1 : 1.12;
    this.camera.position.lerpVectors(look, this.stageCam, pullback);
    this.camera.lookAt(look);
  }
  updateChaseCamera(dt, snap = false) {
    const c = this.state,
      p = coursePoint(this.level, c.s),
      f = new THREE.Vector3(p.fx, 0, p.fz),
      base = new THREE.Vector3(p.x, p.y, p.z);
    // Look a little farther into bends. Rise above Mia’s wings for the
    // last few metres so the two ponies stay distinct as the gap closes.
    const close = 1 - THREE.MathUtils.smoothstep(c.distance, 5, 24);
    const cam = base
      .clone()
      .addScaledVector(f, -10.8)
      .add(new THREE.Vector3(0, 6.55 + 1.65 * close, 0));
    const side = new THREE.Vector3(-p.fz, 0, p.fx);
    cam.addScaledVector(side, c.lane * 0.28);
    const ahead = coursePoint(this.level, c.s + 12 - 4 * close, c.lane * 0.2),
      look = new THREE.Vector3(ahead.x, ahead.y + 0.46 + close * 0.56, ahead.z);
    this.camera.position.lerp(cam, snap ? 1 : 1 - Math.exp(-dt * 6));
    this.camera.lookAt(look);
    const target = 52 + (c.boost > 0 && !this.reducedMotion ? 3 : 0);
    this.camera.fov += (target - this.camera.fov) * (1 - Math.exp(-dt * 3));
    this.camera.updateProjectionMatrix();
  }
  frame() {
    const now = performance.now(),
      raw = (now - this.lastTime) / 1000,
      dt = Math.min(raw, 0.05);
    this.lastTime = now;
    if (this.mode !== "paused") this.elapsed += dt;
    const time = this.elapsed;
    if (this.mode === "playing") {
      const c = this.state;
      c.step(dt, this.steer);
      this.position(this.player, c.s, c.lane, c.jumpHeight);
      this.trail.update(dt, this.player, c.boost > 0 && !this.reducedMotion);
      this.position(this.unicorn, c.unicornS, c.unicornLane);
      animatePony(this.player, time, {
        boost: c.boost > 0,
        jump: c.jumpHeight,
        steer: this.steer,
        water: c.water,
        reduced: this.reducedMotion,
      });
      animatePony(this.unicorn, time, { reduced: this.reducedMotion });
      this.updateChaseCamera(dt);
      if (
        !this.reducedMotion &&
        Math.floor(c.time * 16) !== Math.floor((c.time - dt) * 16)
      ) {
        const tail = this.unicorn.localToWorld(
          new THREE.Vector3(0, 1.35, -1.4),
        );
        this.particles.emit(
          tail,
          Math.floor(c.time * 16) % 2 ? "#ffe17b" : "#fff7ee",
          1,
        );
      }
      this.sprayArt.update(dt, c, this.player, this.level, this.reducedMotion);
      if (c.boost > 0 && !this.reducedMotion)
        this.particles.emit(
          this.player.position.clone().add(new THREE.Vector3(0, 0.6, 0)),
          "#ffe49e",
          2,
        );
      for (const event of c.drainEvents()) this.onEvent?.(event, c);
      this.uiTick += dt;
      if (this.uiTick > 0.1) {
        this.uiTick = 0;
        this.onFrame?.(c);
      }
    } else if (this.mode !== "paused") {
      if (["celebrate", "final"].includes(this.mode)) {
        this.camera.position.lerp(this.stageCam, 1 - Math.exp(-dt * 3));
        this.camera.lookAt(this.stageLook);
        this.celebrationArt?.children
          .filter((o) => o.userData.baseY !== undefined)
          .forEach((h) => {
            if (!this.reducedMotion)
              h.position.y =
                h.userData.baseY + Math.sin(time * 2 + h.userData.phase) * 0.18;
            h.quaternion.copy(this.camera.quaternion);
          });
      }
      animatePony(this.player, time, {
        running: false,
        celebrate: this.mode !== "title",
        reduced: this.reducedMotion,
      });
      animatePony(this.unicorn, time, {
        running: false,
        reduced: this.reducedMotion,
      });
      this.friends.forEach((u) =>
        animatePony(u, time, {
          running: false,
          celebrate: true,
          reduced: this.reducedMotion,
        }),
      );
      if (
        ["celebrate", "final"].includes(this.mode) &&
        Math.random() < 0.3 &&
        !this.reducedMotion
      ) {
        const pos = this.player.position
          .clone()
          .add(
            new THREE.Vector3(
              (Math.random() - 0.5) * 10,
              4 + Math.random() * 3,
              (Math.random() - 0.5) * 8,
            ),
          );
        this.particles.emit(
          pos,
          ["#ffe49e", "#f6b4cc", "#a9e2ed"][Math.floor(Math.random() * 3)],
          4,
        );
      }
    }
    const c = this.state;
    [this.player, this.unicorn].forEach((m, i) => {
      const sh = this.shadows[i];
      const jumping =
        i === 0 && (this.mode === "playing" || this.mode === "paused");
      const jump = jumping ? (c?.jumpHeight ?? 0) : 0;
      sh.position.copy(m.position);
      sh.position.y += 0.035 - jump;
      sh.rotation.z = m.rotation.y;
      sh.visible = m.visible;
      sh.material.uniforms.opacity.value = 0.24 / (1 + jump * 0.6);
      sh.scale.set(1.05 + jump * 0.18, 1.65 + jump * 0.18, 1);
    });
    if (this.mode !== "paused") {
      if (this.world.root.visible)
        this.world.update(
          this.reducedMotion ? 0 : time,
          c,
          this.camera,
          this.player.position,
        );
      this.particles.step(dt);
    }
    if (this.mode === "playing")
      this.guideStar.follow(
        this.unicorn,
        this.camera,
        c.distance,
        this.reducedMotion ? 0 : time,
      );
    else if (this.mode !== "paused") this.guideStar.visible = false;
    this.atmosphere.update(this.camera, this.reducedMotion ? 0 : time);
    const focus = this.player.position;
    this.sun.target.position.copy(focus);
    this.sun.position.copy(focus).add(new THREE.Vector3(-18, 32, 14));
    this.renderer.render(this.scene, this.camera);
    if (this.quality === "auto" && this.mode === "playing") {
      this.averageFrame = this.averageFrame * 0.97 + raw * 1000 * 0.03;
      if (++this.frameCount === 300 && this.averageFrame > 24) {
        this.renderer.setPixelRatio(1);
        this.setShadows(false);
        paintDetail.value = 0;
        this.resize();
      }
    }
  }
  dispose() {
    this.renderer.setAnimationLoop(null);
    removeEventListener("resize", this.resize);
    this.world?.dispose();
    this.atmosphere.dispose();
    this.trail.dispose();
    this.sprayArt.dispose();
    this.particles.dispose();
    this.guideStar.dispose();
    if (this.celebrationArt) disposeTree(this.celebrationArt);
    this.shadows.forEach((s) => s.material.dispose());
    disposeTree(this.player);
    disposeTree(this.unicorn);
    this.friends.forEach(disposeTree);
    this.characterEnvironment.dispose();
    this.renderer.dispose();
  }
}

export function renderPortraits() {
  const renderer = new THREE.WebGLRenderer({
    alpha: true,
    antialias: true,
    preserveDrawingBuffer: true,
  });
  renderer.setSize(220, 180);
  renderer.setPixelRatio(1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.05;
  const environment = createCharacterEnvironment(renderer);
  const scene = new THREE.Scene();
  scene.add(new THREE.HemisphereLight("#ffffff", "#9d8fac", 1.8));
  const sun = new THREE.DirectionalLight("#fff4e5", 3);
  sun.position.set(3, 8, 5);
  scene.add(sun);
  const camera = new THREE.PerspectiveCamera(35, 220 / 180, 0.1, 30);
  camera.position.set(4, 3.3, 6);
  camera.lookAt(0, 1.3, 0);
  const images = [];
  for (let i = 0; i < LEVELS.length; i++) {
    const u = makeCollectionUnicorn(i, { environment: environment.texture });
    u.rotation.y = [-0.18, 0.09, -0.27, 0.19][i % 4];
    scene.add(u);
    renderer.render(scene, camera);
    images.push(renderer.domElement.toDataURL("image/png"));
    disposeTree(u);
  }
  environment.dispose();
  renderer.dispose();
  renderer.forceContextLoss();
  return images;
}
