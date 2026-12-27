# Performance and the experimental G31 driver

Analysis date: 2026-12-27. This is a design note, not a benchmark.

## Rust and efficiency compared with a PortMaster-style port

Rust does not itself make an app faster. Pocket Native and the Gizlet OS
components are both AArch64 native code; the language is not a runtime
optimization. On this handheld the meaningful difference is **how** the 3DS
game runs:

- Pocket Native recompiles a title's 3DS ARM code ahead of time into AArch64
  code, then loads that native shared library for the game. The display path
  is KMS, and the app receives Gizlet's virtual gamepad directly.
- A PortMaster-style approach normally depends on a shared compatibility
  runtime (or an interpreter/JIT emulator) and several wrapper layers
  (`runtime-pm` is now frozen for new packages). Those layers add startup
  work and another handler between the input and the game.

The likely big win is therefore the ahead-of-time recompiler, with a small
extra win from being a first-class Gizlet package instead of an old runtime
wrapper. It is not guaranteed for every game: GPU work is still translated
to GLES, the first build costs time, and compatibility is title-specific.
We have not measured frame time against a PortMaster version; a fair
comparison needs the same title, settings, frame cap and scene on the same
device.

## Can the Rust G31 driver replace Mesa?

Conceptually yes: `gizlet/g31` exposes EGL/GLES, GBM and Vulkan libraries,
so an app should not need engine changes if the driver implements the GLES
features it uses. In practice the current driver is **experimental**:

- `gizlet/g31` at commit `568c222` says it has "no qualified graphics API or
  board" and should stay out of production images, OTA and application
  dependencies. Its P0 qualification matrix is still empty/pending.
- On this device we tried the Gizlet G31 driver with Pocket Native. It
  failed at shader setup with `missing vertex attribute`; that is why
  `gizlet/launch.c` requests Mesa for this app only.
- Its GLSL compiler is a subset: the source (checked 2026-12-27) rejects
  nonzero attribute locations and expects a single `vec2` vertex position.
  Pocket Native needs several vertex attributes, uniforms, textures and
  normal 3D draw states, so this is not a one-line compatibility fix.

Making G31 run this app would be driver work: first shrink it to a failing
shader fixture, then implement or correct the missing GLES features and
validate both images and timing on the H700. That is a multi-day to
multi-week driver project, with uncertain results, not a prerequisite for
this Store release. Revisit it only after Gizlet's own P0 matrix passes and
the experimental warning is removed. Keep Mesa/Panfrost as the shipping
path for Pocket Native for now.
