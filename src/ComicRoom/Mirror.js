import * as THREE from 'three';

/**
 * The mirror by the door. The room is drawn a second time by a camera standing behind the glass, with the glass as its window:
 * the near plane is the mirror itself, so nothing behind the wall gets in. Colour and drawing data are both kept, and the comic
 * print then inks the reflection like everything else.
 */
export default class Mirror {
  constructor(mesh, { lite }) {
    this.mesh = mesh;
    mesh.updateWorldMatrix(true, false);
    mesh.geometry.computeBoundingBox();
    this.box = mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrixWorld);
    const { min, max } = this.box, w = max.x - min.x, h = max.y - min.y, wide = lite ? 192 : 400;
    this.z = min.z; // the glass faces -z
    this.target = new THREE.WebGLRenderTarget(wide, Math.round((wide * h) / w), { count: 2, samples: lite ? 0 : 4 });
    this.uniforms = { tSeen: { value: this.target.textures[0] }, tDrawn: { value: this.target.textures[1] }, uPane: { value: new THREE.Vector4(min.x, min.y, w, h) } };
    this.target.textures[1].minFilter = this.target.textures[1].magFilter = THREE.NearestFilter; // object numbers must not be mixed
    this.camera = new THREE.PerspectiveCamera();
    this.camera.matrixAutoUpdate = false;
    this.frustum = new THREE.Frustum();
    this.matrix = new THREE.Matrix4();
  }

  /** Can this camera see the glass from the front? */
  seen(camera) {
    if (!this.mesh.visible || camera.position.z > this.z - 0.02) return false;
    return this.frustum.setFromProjectionMatrix(this.matrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)).intersectsBox(this.box);
  }

  /** Every wall is there in the reflection, even the ones that are dissolved for the viewer. */
  render(renderer, scene, viewer, walls) {
    if (!this.seen(viewer)) return;
    const { x, y, z } = viewer.position, { min, max } = this.box, near = this.z - z, c = this.camera, shown = [];
    c.near = near;
    c.far = near + 12;
    c.projectionMatrix.makePerspective(min.x - x, max.x - x, max.y - y, min.y - y, near, c.far);
    c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    c.position.set(x, y, 2 * this.z - z);
    c.matrix.makeTranslation(c.position);
    c.matrixWorldNeedsUpdate = true;
    c.updateMatrixWorld();
    for (const { fade, meshes } of Object.values(walls)) {
      shown.push([fade, fade.value, meshes.map((m) => m.visible)]);
      fade.value = 1;
      for (const m of meshes) m.visible = true;
    }
    this.mesh.visible = false;
    renderer.setRenderTarget(this.target);
    renderer.render(scene, c);
    Object.values(walls).forEach(({ meshes }, i) => {
      const [fade, value, visible] = shown[i];
      fade.value = value;
      meshes.forEach((m, k) => { m.visible = visible[k]; });
    });
  }

  dispose() {
    this.target.dispose();
  }
}
