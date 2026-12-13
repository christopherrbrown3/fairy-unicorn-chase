import * as THREE from "three";

// A small enamel star echoes the end of the chase meter. White coats can
// otherwise disappear into a bright road or behind the scenery on a bend.
export class GuideStar extends THREE.Sprite {
  constructor() {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = 128;
    const ctx = canvas.getContext("2d");
    ctx.translate(64, 64);
    ctx.beginPath();
    for (let i = 0; i < 10; i++) {
      const a = (i * Math.PI) / 5;
      const r = i % 2 ? 24 : 52;
      ctx.lineTo(Math.sin(a) * r, -Math.cos(a) * r);
    }
    ctx.closePath();
    ctx.lineJoin = "round";
    ctx.lineWidth = 21;
    ctx.strokeStyle = "#fffcea";
    ctx.stroke();
    const fill = ctx.createLinearGradient(0, -30, 0, 40);
    fill.addColorStop(0, "#fff68f");
    fill.addColorStop(1, "#ffaf33");
    ctx.fillStyle = fill;
    ctx.fill();
    ctx.lineWidth = 10;
    ctx.strokeStyle = "#975439";
    ctx.stroke();
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    super(
      new THREE.SpriteMaterial({ map, fog: false, toneMapped: false, depthWrite: false, depthTest: false }),
    );
    this.name = "Unicorn guide star";
    this.renderOrder = 3;
    this.visible = false;
  }

  follow(unicorn, camera, gap, time) {
    this.visible = gap > 14;
    if (!this.visible) return;
    this.material.opacity = THREE.MathUtils.smoothstep(gap, 14, 32);
    const size = camera.position.distanceTo(unicorn.position) * 0.037;
    this.scale.setScalar(size);
    this.position.copy(unicorn.position);
    this.position.y += 3.65 + size * 0.62 + 0.14 * Math.sin(time * 3);
  }

  dispose() {
    this.material.map.dispose();
    this.material.dispose();
    this.removeFromParent();
  }
}
