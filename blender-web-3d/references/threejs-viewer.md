# The Three.js / Next.js viewer

One client component owns the whole scene inside a `useEffect`:
renderer + scene + camera + OrbitControls, GLTFLoader + DRACOLoader, procedural
starfield/planet dressing, HUD as plain fixed-position DOM over the canvas.

## Loading and driving the model

- Scale to viewport: fit the model's bounding box to ~20 scene units, center
  it. Keep 1 blend-unit = 1 m in Blender; scale only in the app.
- **Rotations that Blender drove with drivers**: find pivots by name
  (`getObjectByName("..._Pivot_...")`) and add `rotation.x += delta * radPerSec`
  in the animate loop. Counter-rotate paired rings for visual interest.
- **Exported actions**: `mixer = new AnimationMixer(model)`, play every clip,
  `mixer.update(delta)` each frame.
- Per-material polish on load (one traverse): envMapIntensity per material
  class, renderOrder for transparent glass, castShadow/receiveShadow off for
  transmissive meshes, and emissive trims (authored strengths often bloom too
  hot on the web — multiply down 0.35-0.5 for large lit strips).

## Postprocessing — the NaN-scrub rule

Composer chain: `RenderPass → NaN-scrub ShaderPass → UnrealBloomPass →
OutputPass`. The scrub pass is **not optional**: some lights/materials produce
isolated NaN fragments on Apple GPUs; a single NaN pixel entering bloom's
separable blur smears across the entire frame and renders it black. Direct
(no-composer) rendering hides the NaN because LDR output clamps it — which is
exactly why it ambushes you the day you add bloom.

```glsl
vec4 c = texture2D(tDiffuse, vUv);
if (c.r != c.r || c.g != c.g || c.b != c.b || c.a != c.a) c = vec4(0.,0.,0.,1.);
gl_FragColor = clamp(c, vec4(0.), vec4(1000.));
```

Bloom taste: strength ~0.3, radius ~0.34, threshold ~0.88 — only genuine
lights glow. Pair with per-material emissive trims rather than cranking bloom
down further; you want strobes to still punch through.

## Light animation (life without cost)

Animate `material.emissiveIntensity` on the few shared beacon materials —
collect them by material-name pattern in one traverse, snapshot base
intensities into `userData`, then in the loop:

- nav beacons: aircraft double-flash (`t = (elapsed+offset) % 2.6; on = t<0.09
  || (0.27<t<0.36)`), red/green offset against each other, boost ~6×;
- docking lights: single pulse every ~3.4 s;
- ambient beacons: slow sine breathing.

Materials are shared across meshes, so this costs a handful of uniform updates
per frame. Pausing the app freezes `elapsed` — strobes freeze too, which is
consistent, not a bug.

## Performance knobs

- The #1 lever is **draw calls in the GLB** — consolidate in Blender first
  (see blender-scripting.md). Everything else is secondary.
- `renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5))`,
  `renderer.transmissionResolutionScale ≈ 0.8`, frame-rate cap via timestamp
  check in the RAF loop (60 fps once draw calls are sane).
- `powerPreference: "high-performance"`; expose `renderer.info.render.calls` /
  `.triangles` on `canvas.dataset` for quick inspection from the console.

## The occluded-window trap (read before debugging "black canvas")

When the browser window is fully covered or minimized,
`document.visibilityState === "hidden"`, **requestAnimationFrame never fires**,
`THREE.Timer` pauses, and the canvas freezes on its first (black) frame. JS
still responds, WebGL still works, there are no errors. CDP screenshots also
won't show live canvas content for occluded windows. **Check
`document.visibilityState` before debugging any "nothing renders" report** —
this masqueraded convincingly as a code bug for a long session.

Antidote — a dev-only debug hook inside the effect:

```ts
if (process.env.NODE_ENV !== "production") {
  window.__debugFrame = (n = 1) => { for (let i = 0; i < n; i++) animate(performance.now() + i * 17); };
  window.__debug = { renderer, composer, scene, camera };
}
```

With it you can drive frames and verify pixels from the console/CDP regardless
of visibility: render, then `gl.readPixels` in the same synchronous task (no
preserveDrawingBuffer needed), or `renderer.readRenderTargetPixels` on the
composer's HalfFloat target to scan for NaN
(`(v & 0x7C00) === 0x7C00 && (v & 0x03FF) !== 0` on the Uint16 halves).

## Debugging playbook

- **Black frame only with bloom** → NaN. Scan the HDR target (above), then
  bisect: toggle scene children / lights / shadowMap and re-scan. Fix source
  if cheap; the scrub pass protects you regardless.
- **A part floats detached while another moves** → it lost its animated
  parent (usually a bad merge/export). Check the scene graph:
  `getObjectByName(<animated node>).children` must contain the part.
- **Invisible mesh** → inverted normals under backface culling, or an
  all-black material with no env intensity.
- **Glass invisible** → alpha too low (<0.3) or missing BLENDED/transparent
  flags; give glass tint + slight emissive.

## Lead-gen / branding overlay (when the demo is marketing)

Fixed-position DOM badge over the canvas, outside any hide-able HUD state:
logo + one-line descriptor + gradient CTA linking out with UTM params
(`?utm_source=<demo>&utm_medium=badge`). Pull exact brand hexes/logo from the
brand's own repo rather than approximating. Update page `metadata`
title/description to position the demo for SEO.
