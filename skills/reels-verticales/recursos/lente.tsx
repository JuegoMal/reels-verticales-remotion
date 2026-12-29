import {useFrame, useThree} from '@react-three/fiber';
import {useEffect, useMemo} from 'react';
import * as THREE from 'three';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';

// Acabado de cámara dentro de <ThreeCanvas>: escena → profundidad de campo → brillo → salida.

/** Los halos y motas transparentes no deben contar como superficie al medir la profundidad. */
class Enfoque extends BokehPass {
  render(...a: Parameters<BokehPass['render']>) {
    const ocultos: THREE.Object3D[] = [];
    this.scene.traverse((o) => {
      const m = (o as THREE.Mesh).material as THREE.Material | undefined;
      if (o.visible && m && !Array.isArray(m) && m.transparent) {
        o.visible = false;
        ocultos.push(o);
      }
    });
    super.render(...a);
    for (const o of ocultos) o.visible = true;
  }
}

/** `foco`: distancia nítida; `abre`: cuánto se desenfoca el resto; `brillo`: fuerza del resplandor. */
export const Lente: React.FC<{foco: number; abre: number; brillo: number}> = ({foco, abre, brillo}) => {
  const {gl, scene, camera, size} = useThree();
  const c = useMemo(() => {
    const t = gl.getDrawingBufferSize(new THREE.Vector2());
    const composer = new EffectComposer(gl, new THREE.WebGLRenderTarget(t.x, t.y, {type: THREE.HalfFloatType, samples: 4}));
    composer.setPixelRatio(gl.getPixelRatio());
    composer.setSize(size.width, size.height);
    const enfoque = new Enfoque(scene, camera, {focus: 7, aperture: 0.001, maxblur: 0.004});
    const bloom = new UnrealBloomPass(new THREE.Vector2(t.x, t.y), 0.4, 0.55, 1);
    // Solo brillan las luces de color: los reflejos blancos del metal quedan limpios
    const filtro = (bloom as unknown as {materialHighPassFilter: THREE.ShaderMaterial}).materialHighPassFilter;
    filtro.fragmentShader = `uniform sampler2D tDiffuse; varying vec2 vUv;
      void main(){ vec3 c = min(texture2D(tDiffuse, vUv).rgb, vec3(3.)); float a = max(c.r, max(c.g, c.b)); float b = min(c.r, min(c.g, c.b));
        float k = smoothstep(.45, .7, (a - b) / max(a, .001)) * smoothstep(.7, 1., a); gl_FragColor = vec4(c * k, 1.); }`;
    filtro.needsUpdate = true;
    composer.addPass(new RenderPass(scene, camera));
    composer.addPass(enfoque);
    composer.addPass(bloom);
    composer.addPass(new OutputPass());
    return {composer, enfoque, bloom};
  }, [gl, scene, camera, size.width, size.height]);
  useEffect(() => () => c.composer.dispose(), [c]);
  useFrame(() => {
    gl.toneMapping = THREE.NeutralToneMapping; // conserva el tono del rojo y el cian de la escena
    const u = c.enfoque.uniforms as Record<string, {value: number}>;
    u.focus.value = foco;
    u.aperture.value = abre;
    c.bloom.strength = brillo;
    c.composer.render(0);
  }, 1);
  return null;
};
