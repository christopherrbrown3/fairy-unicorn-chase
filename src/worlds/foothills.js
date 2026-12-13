import * as THREE from "three";
import { coursePoint } from "../config/levels.js";
import { material } from "../art/primitives.js";

// A continuous, painted landscape on either side of the loop. Using integral
// frequencies around the track closes the seam, including on inclined courses.
// The inner edge starts below the verge so the riding surface stays untouched.
export function foothills(parent, level) {
  if (["cloud", "minecraft", "downtown"].includes(level.theme)) return;
  const rows = 22,
    segments = 384;
  const ground = new THREE.Color(level.ground);
  const light = new THREE.Color(level.sky);
  const ridge = new THREE.Color(level.foliage);
  const { sin, cos, PI } = Math;
  const height =
    {
      mountain: 1.3,
      forest: 1.11,
      night: 1.27,
      savannah: 0.54,
      waterpark: 0.74,
      underwater: 1.5,
      crystal: 1.8,
      fastfood: 0.64,
    }[level.theme] ?? 0.92;
  for (const side of [-1, 1]) {
    const positions = [],
      colors = [],
      indices = [];
    const phase = side * 4.62 + level.id * 1.8;
    for (let i = 0; i < segments; i++) {
      const a = (2 * PI * i) / segments;
      for (let j = 0; j <= rows; j++) {
        const t = j / rows;
        const p = coursePoint(level, a * level.radius, side * (30 + t * 107));
        const low =
          0.5 +
          0.24 * sin(11 * a + 4 * t + phase) +
          0.16 * cos(21 * a - 2 * t) +
          0.11 * sin(37 * a + phase + 5 * t);
        const high =
          0.57 + 0.21 * cos(9 * a - 7 * t) + 0.16 * sin(17 * a + phase) + 0.06 * cos(40 * a + phase + 2 * t);
        const rise =
          15 * low * Math.exp(-(((t - 0.25) / 0.16) ** 2)) +
          40 * high * Math.exp(-(((t - 0.68) / 0.21) ** 2));
        positions.push(p.x, -2.4 + height * rise + p.y * (1 - t), p.z);
        const tone = ground
          .clone()
          .lerp(ridge, Math.min(1, t * 2.1))
          .lerp(light, 0.05 + 0.51 * t)
          .multiplyScalar(0.77 + 0.23 * low);
        colors.push(tone.r, tone.g, tone.b);
        if (j === rows) continue;
        const k = i * (rows + 1) + j;
        const l = ((i + 1) % segments) * (rows + 1) + j;
        if (side > 0) indices.push(k, k + 1, l, l, k + 1, l + 1);
        else indices.push(k, l, k + 1, l, l + 1, k + 1);
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute("color", new THREE.Float32BufferAttribute(colors, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, material("#ffffff", { vertexColors: true, roughness: 1 }));
    mesh.name = "Rolling foothills";
    mesh.userData.ownedGeometry = true;
    parent.add(mesh);
  }
}
