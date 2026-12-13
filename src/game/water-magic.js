import * as THREE from "three";
import { coursePoint } from "../config/levels.js";

const flight = 0.74,
  sampleRate = 60,
  step = 1 / sampleRate;
const capacity = Math.ceil(flight * sampleRate) + 4;
const tau = 2 * Math.PI;
const up = new THREE.Vector3(0, 1, 0);
const { sin, cos } = Math;
const { lerp, smoothstep } = THREE.MathUtils;

// Camera-facing reflections on the moving column and on the little drops.
// The sky strip and bright rim keep clear water readable over grass and snow.
function waterSurface() {
  return new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    vertexShader: `
      #ifndef USE_INSTANCING
        attribute vec3 axis;
      #endif
      varying vec3 eyeNormal;
      varying vec3 toEye;
      void main() {
        vec4 p = vec4(position, 1.0);
        vec3 n = normal;
        #ifdef USE_INSTANCING
          p = instanceMatrix * p;
          mat3 basis = mat3(instanceMatrix);
          n = basis * (n / vec3(dot(basis[0],basis[0]), dot(basis[1],basis[1]), dot(basis[2],basis[2])));
        #endif
        eyeNormal = normalMatrix * n;
        vec4 view = modelViewMatrix * p;
        toEye = -view.xyz;
        #ifndef USE_INSTANCING
          // Project onto the stream's cross-section. The chase camera looks
          // down the jet, where an uncorrected rim washes out the whole arc.
          vec3 along = normalize(normalMatrix * axis);
          toEye -= along * dot(along,toEye) * 0.982;
        #endif
        gl_Position = projectionMatrix * view;
      }
    `,
    fragmentShader: `
      varying vec3 eyeNormal;
      varying vec3 toEye;
      void main() {
        vec3 n = normalize(eyeNormal);
        vec3 eye = normalize(toEye);
        float rim = pow(1.0 - clamp(dot(n,eye),0.0,1.0), 2.3);
        float sun = max(dot(n,normalize(vec3(-0.37,0.58,0.94))),0.0);
        vec3 refl = reflect(-eye,n);
        float stripe = smoothstep(0.63,0.94,refl.y) + 0.6 * smoothstep(0.88,1.0,-refl.y);
        vec3 tint = mix(vec3(0.002,0.16,0.81),vec3(0.01,0.84,0.97),smoothstep(-0.45,0.50,n.y));
        tint = mix(tint,vec3(0.92,1.0,1.0),min(1.0,0.97*rim + 0.46*stripe + pow(sun,30.0)));
        gl_FragColor = vec4(tint,0.91 + 0.09*rim);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }
    `,
  });
}

function packet() {
  return {
    origin: new THREE.Vector3(),
    end: new THREE.Vector3(),
    born: 0,
    force: 1,
  };
}

// One continuously flowing stream. Each cross-section travels in world space
// after release. Changes of direction bend the stream first at the fingertips.
class Jet {
  constructor() {
    const geom = (this.geometry = new THREE.BufferGeometry());
    const count = (capacity + 1) * 26;
    for (const name of ["position", "normal", "axis"])
      geom.setAttribute(
        name,
        new THREE.BufferAttribute(new Float32Array(3 * count), 3).setUsage(
          THREE.DynamicDrawUsage,
        ),
      );
    geom.setIndex(
      new THREE.BufferAttribute(new Uint16Array(count * 6), 1).setUsage(
        THREE.DynamicDrawUsage,
      ),
    );
    this.tangent = new THREE.Vector3();
    this.side = new THREE.Vector3();
    this.vertical = new THREE.Vector3();
    this.center = new THREE.Vector3();
    this.n = new THREE.Vector3();
    this.indices = 0;
  }

  section(i, p, t, arc, gentle) {
    const { tangent, side, vertical, center, n } = this;
    tangent.subVectors(p.end, p.origin);
    tangent.y += arc * (1 - 2 * t);
    tangent.normalize();
    side.crossVectors(tangent, up).normalize();
    vertical.crossVectors(tangent, side);
    const twist = (gentle ? 0 : 14 * p.born) + 10 * t;
    const widen = gentle ? 0 : t;
    const radius =
      (0.071 + 0.102 * sin(t * 2.67)) *
      (0.64 + 0.36 * p.force) *
      (1 + 0.12 * sin(28 * p.born) + 0.21 * sin(51 * p.born) * widen);
    const { position, normal, axis } = this.geometry.attributes;
    const indices = this.geometry.index.array;
    // A quick second tap can start before the first jet has landed. Leave a
    // gap in the index buffer instead of stretching a triangle between them.
    const connect = i > 0 && this.lastTime - p.born < 1.25 * step;
    this.lastTime = p.born;
    let start = i * 26;
    for (let stream = 0; stream < (gentle ? 1 : 3); stream++) {
      center.lerpVectors(p.origin, p.end, t);
      center.y += arc * t * (1 - t);
      center.addScaledVector(side, 0.056 * widen * cos(twist));
      center.addScaledVector(vertical, 0.051 * widen * sin(twist));
      let width = radius;
      const sides = stream === 0 ? 12 : 7;
      if (stream !== 0) {
        // Two slender ribbons unwind at different rates as surface tension
        // breaks the outside of the jet into beads.
        const phase = twist * 0.57 + Math.PI * stream;
        const drift = (0.37 + 0.16 * stream) * sin(Math.PI * t);
        center.addScaledVector(side, drift * cos(phase));
        center.addScaledVector(vertical, drift * sin(phase));
        width *= 0.28 * (1 - 0.56 * cos(29 * p.born + stream * 2.5));
      }
      for (let j = 0; j < sides; j++) {
        const a = (tau * j) / sides,
          k = start + j;
        n.copy(side).multiplyScalar(cos(a)).addScaledVector(vertical, sin(a));
        const r = width * (1 + 0.16 * cos(3 * a + twist));
        position.setXYZ(
          k,
          center.x + r * n.x,
          center.y + r * n.y,
          center.z + r * n.z,
        );
        normal.setXYZ(k, n.x, n.y, n.z);
        axis.setXYZ(k, tangent.x, tangent.y, tangent.z);
        if (connect) {
          const next = start + ((j + 1) % sides);
          indices[this.indices++] = k - 26;
          indices[this.indices++] = next - 26;
          indices[this.indices++] = k;
          indices[this.indices++] = next - 26;
          indices[this.indices++] = next;
          indices[this.indices++] = k;
        }
      }
      start += sides;
    }
  }
  finish() {
    this.geometry.setDrawRange(0, this.indices);
    this.indices = 0;
    this.geometry.index.needsUpdate = true;
    const { position, normal, axis } = this.geometry.attributes;
    position.needsUpdate = normal.needsUpdate = axis.needsUpdate = true;
  }
}
// Ripples and scalloped, flaring splash crowns share a single dynamic mesh.
const splashCount = 6,
  sectors = 44,
  waves = 3;
class Impacts {
  constructor() {
    this.pool = Array.from({ length: splashCount }, () => ({
      center: new THREE.Vector3(),
      born: -10,
    }));
    const g = (this.geometry = new THREE.BufferGeometry());
    const count = splashCount * waves * 2 * sectors;
    g.setAttribute(
      "position",
      new THREE.BufferAttribute(new Float32Array(count * 3), 3).setUsage(
        THREE.DynamicDrawUsage,
      ),
    );
    g.setAttribute(
      "color",
      new THREE.BufferAttribute(new Float32Array(count * 4), 4).setUsage(
        THREE.DynamicDrawUsage,
      ),
    );
    const indices = [];
    for (let i = 0; i < splashCount * waves; i++)
      for (let j = 0; j < sectors; j++) {
        const a = (i * sectors + j) * 2,
          b = (i * sectors + ((j + 1) % sectors)) * 2;
        indices.push(a, a + 1, b, b, a + 1, b + 1);
      }
    g.setIndex(indices);
    this.cursor = 0;
  }
  add(point, time) {
    const puff = this.pool[this.cursor++ % splashCount];
    puff.center.copy(point);
    puff.born = time;
  }
  draw(time, gentle) {
    let k = 0;
    const { position, color } = this.geometry.attributes;
    for (const puff of this.pool) {
      const age = time - puff.born;
      if (age > 0.68) continue;
      for (let i = 0; i < waves; i++) {
        const crown = i === 0;
        const t = crown ? age / 0.32 : (age - (i - 1) * 0.11) / 0.57;
        if (t < 0 || t > 1 || (gentle && i !== 1)) continue;
        const radius = crown ? 0.09 + 0.58 * t : 0.17 + 1.49 * t;
        const opacity = (1 - t * t) * (crown ? 0.98 : 0.96);
        for (let j = 0; j < sectors; j++) {
          const a = (tau * j) / sectors;
          const crest = 0.5 + 0.3 * cos(9 * a + puff.born) + 0.2 * sin(5 * a);
          const r = radius * (1 + 0.047 * sin(5 * a + 0.8 * puff.born));
          const edge = crown
            ? r + sin(Math.PI * t) * (0.15 + 0.26 * crest)
            : r + 0.17 * (1 - t);
          const height = crown
            ? sin(Math.PI * t) * (0.165 + 0.91 * crest ** 2)
            : 0.019;
          const { x, y, z } = puff.center;
          position.setXYZ(k, x + r * cos(a), y + 0.046, z + r * sin(a));
          position.setXYZ(
            k + 1,
            x + edge * cos(a),
            y + 0.046 + height,
            z + edge * sin(a),
          );
          color.setXYZW(k, 0.001, 0.38, 0.88, opacity * 0.97);
          color.setXYZW(k + 1, 0.82, 1, 1, opacity);
          k += 2;
        }
      }
    }
    this.geometry.setDrawRange(0, k * 3);
    position.needsUpdate = color.needsUpdate = true;
    return k;
  }
}

const maxDrops = 168;
export class WaterMagic {
  constructor(scene) {
    this.root = new THREE.Group();
    this.root.name = "Mia water magic";
    scene.add(this.root);
    this.jet = new Jet();
    this.impacts = new Impacts();
    const water = waterSurface();
    this.stream = new THREE.Mesh(this.jet.geometry, water);
    this.splashes = new THREE.Mesh(
      this.impacts.geometry,
      new THREE.MeshBasicMaterial({
        color: 0xffffff,
        transparent: true,
        vertexColors: true,
        depthWrite: false,
        side: THREE.DoubleSide,
      }),
    );
    this.splashes.material.forceSinglePass = true;
    this.beads = new THREE.InstancedMesh(
      new THREE.SphereGeometry(1, 9, 7),
      water,
      maxDrops,
    );
    this.beads.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.root.add(this.stream, this.splashes, this.beads);
    // World-space vertices move every frame; their bind-pose bounds are obsolete.
    this.root.children.forEach((obj) => {
      obj.frustumCulled = false;
      obj.renderOrder = 4;
    });
    this.history = Array.from({ length: capacity }, packet);
    this.now = packet();
    this.last = packet();
    this.drops = Array.from({ length: maxDrops }, () => ({
      pos: new THREE.Vector3(),
      vel: new THREE.Vector3(),
      age: 0,
      life: 0,
      size: 0,
    }));
    this.dummy = new THREE.Object3D();
    this.direction = new THREE.Vector3();
    this.clear();
  }

  clear() {
    this.root.visible = false;
    this.clock = this.serial = this.count = this.cursor = 0;
    this.lastImpact = -1;
    this.emitting = false;
    this.next = 0;
    for (const p of this.impacts.pool) p.born = -10;
    for (const d of this.drops) d.life = 0;
    this.jet.finish();
    this.impacts.draw(0, false);
    this.beads.count = 0;
  }

  drop(pos, vx, vy, vz, size, life) {
    const d = this.drops[this.cursor++ % maxDrops];
    d.pos.copy(pos);
    d.vel.set(vx, vy, vz);
    d.size = size;
    d.age = 0;
    d.life = life;
  }

  sample(fraction, gentle) {
    const p = this.history[this.serial % capacity];
    p.born = this.next;
    p.origin.lerpVectors(this.last.origin, this.now.origin, fraction);
    p.end.lerpVectors(this.last.end, this.now.end, fraction);
    p.force = lerp(this.last.force, this.now.force, fraction);
    // A fine fan breaks away from the centreline. Each drop inherits the
    // forward motion and lift of its own packet, then falls under gravity.
    for (let i = 0; i < (gentle ? 0 : 2); i++) {
      const a = this.serial * 2.4 + i * 3.1;
      const v = this.direction.subVectors(p.end, p.origin).divideScalar(flight);
      const spread = 1.07 + 0.69 * sin(a * 7.3);
      const vy = v.y + this.arc / flight + 1.85 * sin(a);
      const life =
        (vy + Math.sqrt(vy * vy + 2 * this.gravity * (p.origin.y - p.end.y))) /
        this.gravity;
      this.drop(
        p.origin,
        v.x + spread * cos(a),
        vy,
        v.z + spread * sin(a * 3),
        0.055 + 0.038 * sin(12.1 * a),
        life,
      );
    }
    this.serial++;
    this.count = Math.min(this.count + 1, capacity);
    this.next += step;
  }

  impact(p, gentle) {
    if (p.born - this.lastImpact < (gentle ? 0.305 : 0.128)) return;
    this.lastImpact = p.born;
    this.impacts.add(p.end, this.clock);
    if (gentle) return;
    for (let j = 0; j < 13; j++) {
      const a = (tau * j) / 13 + 3 * p.born,
        speed = 1.65 + 1.19 * sin(4.7 * a) ** 2;
      const lift = 2.7 + 3.45 * sin(7.1 * a) ** 2;
      this.drop(
        p.end,
        speed * cos(a),
        lift,
        speed * sin(a),
        0.058 + 0.047 * cos(2.62 * a) ** 2,
        (2 * lift) / this.gravity,
      );
    }
  }

  flyDrops(dt) {
    let k = 0;
    const { dummy, direction } = this;
    for (const d of this.drops) {
      if (d.age >= d.life) continue;
      d.age += dt;
      if (d.age >= d.life) continue;
      const t = d.age / d.life;
      dummy.position.copy(d.pos).addScaledVector(d.vel, d.age);
      dummy.position.y -= this.gravity * d.age * d.age * 0.5;
      direction.copy(d.vel);
      direction.y -= this.gravity * d.age;
      const stretch = 1.02 + Math.min(1.65, direction.length() * 0.082);
      dummy.quaternion.setFromUnitVectors(up, direction.normalize());
      const r = d.size * Math.min(1, 6 * t, 7 * (1 - t));
      dummy.scale.set(r, r * stretch, r);
      dummy.updateMatrix();
      this.beads.setMatrixAt(k++, dummy.matrix);
    }
    this.beads.count = k;
    this.beads.instanceMatrix.needsUpdate = true;
    return k;
  }

  update(dt, chase, player, level, gentle = false) {
    const active = chase.water > 0;
    if (!active && !this.root.visible) return;
    this.clock += dt;
    this.arc = gentle ? 7 : 13.2;
    this.gravity = (2 * this.arc) / (flight * flight);
    if (active) {
      const { now, last } = this;
      const mia = player.userData.mia.userData;
      mia.hand.getWorldPosition(now.origin);
      now.force = mia.cast;
      // Aim off the racing line. Project onto the bend and the terrain at
      // launch, so a jump or a later turn cannot pull a splash off the ground.
      const offset = gentle ? 0 : Math.sin(this.clock * 4.7) * 1.18;
      const target = coursePoint(
        level,
        chase.s + flight * chase.speed + 9.6,
        chase.lane - 4.0 - offset,
      );
      now.end.set(target.x, target.y + 0.055, target.z);
      now.born = this.clock;
      if (!this.emitting) this.next = this.clock;
      while (this.next <= this.clock) {
        const f =
          this.emitting && dt > 0 ? 1 - (this.clock - this.next) / dt : 1;
        this.sample(f, gentle);
      }
      last.origin.copy(now.origin);
      last.end.copy(now.end);
      last.force = now.force;
    }
    this.emitting = active;
    let rows = 0;
    if (active && this.clock - this.next + step > 0.0001)
      this.jet.section(rows++, this.now, 0, this.arc, gentle);
    const recent = this.count;
    for (let i = 1; i <= recent; i++) {
      const p = this.history[(this.serial - i) % capacity];
      const t = (this.clock - p.born) / flight;
      if (t >= 1) {
        this.impact(p, gentle);
        this.count--;
      } else this.jet.section(rows++, p, t, this.arc, gentle);
    }
    this.jet.finish();
    const impacts = this.impacts.draw(this.clock, gentle);
    const drops = this.flyDrops(dt);
    this.root.visible = active || rows > 0 || impacts > 0 || drops > 0;
  }

  dispose() {
    this.root.removeFromParent();
    this.beads.dispose();
    this.beads.geometry.dispose();
    this.jet.geometry.dispose();
    this.impacts.geometry.dispose();
    this.stream.material.dispose();
    this.splashes.material.dispose();
  }
}
