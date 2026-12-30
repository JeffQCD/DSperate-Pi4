# The Pi 4 build and the original

Everything this fork adds to DSperate's own files is compiled only with
`-DDSPERATE_PI4=ON`. The option is off by default, and with it off the sources
are the original's to the byte: `tools/pi4/isolation.py check` takes our blocks
out and compares every file, and CI does so on each push.

- In C++, `#if DSPERATE_PI4`, with the original's lines untouched in `#else`
  where ours replace them. In `lean.vert`, `DS_V3D`. In CMake, `if(DSPERATE_PI4)`.
- What stands by itself is in files of its own: `tex_upscale`, `lean_hide.h`,
  `pi4_layout.h`, `gpu_present_pi4.inc`, `config_pi4.h`, the `*_v3d*` shaders,
  `tools/pi4`, `.github/workflows/pi4.yml`.
- `vk_layout.h` takes no block: the OpenGL ES raster links its text in.
- Outside the rule, as they are not compiled in: this fork's `README.md`, the
  release guard in `ci.yml` and the generated `po/dsperate.pot`.

## Taking a new version of the original

```bash
git fetch --no-tags upstream
git merge upstream/main
tools/pi4/isolation.py check upstream/main
tools/pi4/isolation.py drift ORIG_HEAD
```

1. A conflict is where the original changed lines beside one of our blocks: its
   new text goes in `#else` or outside, ours in `#if`. For `po/dsperate.pot`,
   take either side and run `tools/i18n_extract.py`.
2. `check` must end in 0: the original's code is all there, unchanged.
3. `drift` lists the original's code that changed where a block of ours stands
   in for it. Git merges those without a word, and the Pi build goes on with
   the older logic: look at each, and make the same change on our side.
4. `tools/pi4/gen_shaders.sh` if a shader or `vk_layout.h` changed.
5. Move the `4.6.0` of `tools/pi4/build.sh` and the READMEs to the new version.
6. Build and test with the option and without it.
