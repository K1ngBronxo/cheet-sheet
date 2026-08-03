# blender-web-3d — a Claude Code skill

Build, modify, and render 3D models with **headless Blender scripting**, then
publish them online as an **interactive Three.js/Next.js web app** — driven
entirely by [Claude Code](https://claude.com/claude-code).

![Aurora colony ship — Cycles render produced by this pipeline](docs/hero.jpg)

This skill was extracted from a real shipped project: a ~2 km colony ship
modelled through ~30 versioned Blender scripts, exported to an 11 MB
Draco+WebP GLB, and deployed as a live orbit-viewer on Vercel — every step
performed by Claude without opening the Blender GUI. The skill captures the
patterns that worked and, just as importantly, the failures that cost real
debugging time.

## What's inside

```
plugins/blender-web-3d/skills/blender-web-3d/
├── SKILL.md                       # workflow, MCP-vs-CLI decision, design lessons
└── references/
    ├── blender-scripting.md       # managed-script pattern, bmesh recipes, BVH
    │                              # cleanup, draw-call consolidation, Cycles renders
    ├── export-pipeline.md         # Draco+WebP GLB export, baking policy, gotchas
    └── threejs-viewer.md          # viewer architecture, bloom + NaN-scrub,
                                   # strobes, perf knobs, debugging playbook
```

Highlights — things you'd otherwise learn the hard way:

- **Managed-script pattern**: every Blender edit is a self-guarding,
  idempotent, self-validating Python script against a versioned `.blend`
  chain. Reproducible history, safe re-runs, easy bisecting.
- **Draw-call consolidation** that respects animation: merge meshes by
  (material, UV signature, animation root) — and never merge a mesh whose
  ancestor carries an action, or it freezes at rest pose while its parent
  animates. 4 800 → 1 200 draw calls on the reference project.
- **The NaN-scrub pass**: on some GPUs a single scene light produces isolated
  NaN fragments; UnrealBloom's blur smears one NaN pixel into a fully black
  frame. A 12-line ShaderPass makes the class of bug impossible.
- **The occluded-window trap**: a hidden browser window stops
  `requestAnimationFrame` entirely — the canvas freezes black with zero
  errors. Check `document.visibilityState` before debugging "nothing
  renders", and ship a dev-only hook that drives frames on demand.
- **BVH proximity cleanup**: find (and re-seat or delete) floating leftover
  parts geometrically instead of by name.
- Headless **Cycles beauty renders** on Metal GPU, glTF export gotchas
  (drivers, collection instances, normal-map chains), and a Blender-MCP vs
  headless-CLI decision guide.

![Habitat ring detail](docs/detail-habitat.jpg)

## Install

**As a Claude Code plugin (recommended):**

```
/plugin marketplace add czlonkowski/blender-web-3d-skill
/plugin install blender-web-3d@blender-web-3d
```

**Or copy the skill folder directly** (works with any
[Agent Skills](https://agentskills.io)-compatible client):

```bash
git clone https://github.com/czlonkowski/blender-web-3d-skill.git
cp -r blender-web-3d-skill/plugins/blender-web-3d/skills/blender-web-3d ~/.claude/skills/
```

Either way it triggers on requests like "improve the model", "render this in
Blender", "make a 3D web demo", "export to GLB", or "the model looks wrong in
the browser".

The skill follows the open [Agent Skills specification](https://agentskills.io/specification)
(frontmatter-validated; SKILL.md under 500 lines with progressive-disclosure
references).

Requirements: Blender on PATH (tested with 4.x/5.x), Node for the web viewer,
optionally the [BlenderMCP](https://github.com/ahujasid/blender-mcp) addon for
live-GUI sessions.

## Provenance

Written by [Claude Code](https://claude.com/claude-code) as a distillation of
an AI-driven modelling session, for [AiAdvisors](https://aiadvisors.pl/en).
The renders above are unedited Cycles output from the pipeline itself.

## License

MIT
