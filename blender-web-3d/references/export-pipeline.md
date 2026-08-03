# Exporting Blender scenes to web-ready GLB

Keep one export script with versioned path constants (working blend, RAW_GLB,
RUNTIME_GLB) and an env-selected action (`EXPORT_ACTION=export|runtime|bake|...`
style). Each model version bumps the constants and adds the new blend to an
allowed-files set — the script refuses to touch anything else.

## Two-stage export

**Raw GLB** (uncompressed archive of the exact export):

```python
bpy.ops.export_scene.gltf(
    filepath=..., export_format="GLB", use_selection=True,  # select root tree only
    export_apply=False, export_animations=True, export_nla_strips=True,
    export_cameras=False, export_lights=False,
    export_draco_mesh_compression_enable=False)
```

**Runtime GLB** (what the site serves — Draco + WebP):

```python
bpy.ops.export_scene.gltf(
    ..., export_extras=True,
    export_image_format="WEBP", export_image_add_webp=False,
    export_image_webp_fallback=False, export_image_quality=90,
    export_draco_mesh_compression_enable=True,
    export_draco_mesh_compression_level=6,
    export_draco_position_quantization=14,
    export_draco_normal_quantization=10,
    export_draco_texcoord_quantization=12)
```

Scope the export by selecting one root object's hierarchy (walk children,
select, set active) — never export the whole scene (lights, cameras, helper
junk would leak in). A ~70 MB raw scene compresses to ~11 MB runtime.

## What needs baking, what doesn't

- **Procedural node materials** (noise, brick, color ramps): bake once to
  basecolor/ORM/normal PNG textures on a UV plane (Cycles EMIT bakes per
  channel), rebuild as image-textured Principled materials, reassign to all
  users. This is a one-time migration; later versions reuse the baked set.
- **Constant Principled materials**: export natively. New geometry with plain
  materials needs zero pipeline work.
- **Glass**: Transmission Weight + IOR export as KHR_materials_transmission /
  KHR_materials_ior; alpha + BLENDED render method → alpha BLEND. Both work in
  Three.js GLTFLoader out of the box.
- **Emission**: Emission Color/Strength → KHR_materials_emissive_strength ✓.

## Export gotchas (each cost real debugging time)

- **Drivers don't export.** Constantly-rotating parts (centrifuge rings): keep
  a named pivot Empty in the hierarchy and re-drive the rotation in
  JavaScript. Keyframed **actions** (radar sweeps, sensor pans) DO export —
  play them via `AnimationMixer`.
- **Collection instances export as expanded node trees** sharing mesh data —
  draw calls multiply by instance count even though the file stays small.
  Consolidate the source collection's objects (see blender-scripting.md).
- **Normal Map chained through a Bump node** is unsupported: in WebP mode it
  produces a texture entry without a source and GLTFLoader refuses the whole
  file. Temporarily rewire the normal map directly for export, restore after.
- Meshes with image-textured materials but **no UV layer** export broken UVs —
  give them a deterministic box-projected UV0 first.
- If the exporter must not overwrite prior exports, guard with a
  `require_new_path` + explicit `ALLOW_REBUILD=1` env override.

## Wiring into the app

- Copy runtime GLB → `public/models/<name>-vNNN.glb` (keep old versions for
  instant rollback), bump the path string in the viewer component, update
  README asset notes.
- Draco decoder files live in `public/draco/`; `DRACOLoader.setDecoderPath("/draco/")`.
- Deploy: `npx vercel deploy --prod --yes` from the app directory (project
  linked via `.vercel/project.json`). Session permission classifiers may block
  deploys — hand the exact command to the user instead of retrying.
