# Test evidence — osa-t16 — cduck/drawsvg #16

- Task: osa-t16 — "Transparent gifs" (opt-in `gif_transparency` / `gif_alpha_threshold`)
- Developer: developer-2 (Claude, deepseek-flash[1m])
- Upstream: https://github.com/cduck/drawsvg/issues/16
- Branch: `osa/osa-t16` commit `f5c5fae0` (base `eadf725b`, master 2.5.1)
- Local clone: `G:\test\work\upstream\drawsvg`; tester clone: `G:\test\work\tester-osa-t16`
- Date: 2026-12-30
- Environment: Windows 11, Python 3.13.7 venv `G:/test/work/venvs/drawsvg` (Pillow 13.0.0,
  imageio 2.39.0, CairoSVG 2.9.1, pytest 9.2.0)

## API note

The issue was filed against drawSvg 1.x (`animate_video`); on current 2.5.1 master the function is
`frame_animate_video`, which forwards keyword arguments to `drawsvg.video.save_video`. The new options
are implemented in `save_video` and are therefore available via `frame_animate_video`,
`FrameAnimation.save_video` and `RasterVideo.from_frames(video_args=...)`.

## Change summary

- `drawsvg/video.py` (+129): `save_video` accepts `gif_transparency=False` and `gif_alpha_threshold=None`.
  When enabled, RGBA frames are converted to P-mode with 255 adaptive colours, pixels with alpha == 0
  (or alpha < threshold when given) are mapped to palette index 255, and `info['transparency'] = 255` is set;
  frames are saved via Pillow (`save_all`, `disposal=2`, `optimize=False`, duration in ms from seconds).
  Non-GIF targets raise `ValueError`; default path (`imageio.mimsave`) unchanged when the flag is off.
  `delay_import_pil()` gives a clear ImportError if Pillow is missing.
- `setup.py` (+2): adds `Pillow>=8.0` to the `raster` and `all` extras.
- `test/test_gif_transparency.py` (+129): 5 tests — array frames, file-like sink with threshold,
  threshold semantics, default-off behaviour, end-to-end `frame_animate_video` with CairoSVG.

## Verification

Developer (from `dev-report.md`):

```
pytest -q  -> 6 passed (before changes: baseline suite passes; new tests 5 + existing 1)
```

Independent tester (fresh clone of branch `osa/osa-t16`, editable install into the venv):

```
$ git clone --branch osa/osa-t16 G:/test/work/upstream/drawsvg G:/test/work/tester-osa-t16
$ git log --oneline -1
f5c5fae Add optional transparent GIF output to save_video
$ pytest -q
6 passed, 3 warnings in 1.68s

$ git diff --check eadf725..HEAD
# clean (exit 0)
```

## Not verified / notes

- Only Windows 11 / Python 3.13 / Pillow 13.0.0 was tested; older Pillow versions and other platforms were not.
- The warning in the test run is the pre-existing imageio `imread` deprecation in `drawsvg/video.py`.
- No upstream push/PR/comment made from this task yet.

## Review round 1 (Codex REQUEST_CHANGES) and fix — commit `49541d31`

Codex review (ops/evidence/osa-t16/review.md) found: (1) transparent index 255 could exceed the encoded color
table on low-color frames; (2) a fully transparent frame with disposal=2 could make Pillow 13 emit a second GIF
header mid-animation; (3) tests imported optional deps unconditionally and needed strengthening.

Fixes in `49541d31` (3 files, +479/-3): palette padded to 256 entries (768 bytes) / distinct unused palette-255
sentinel colors so index 255 is always in range and blank frames do not split the stream; `pytest.importorskip`
guards for optional deps; new tests for dispatch-to-ImageIO spy, alpha 127/128 threshold boundary, single-header
blank-frame sequence, raw color-table parsing, and moving-block pixel (2,3) transparency.

Independent tester re-verification (fresh clone at `49541d31`): `pytest -q` 9 passed, 0 failed; `git diff --check`
clean. Developer also reports a dev-extra-only venv gives 1 passed / 1 skipped with no collection error.

## Review round 2 (Codex REQUEST_CHANGES) and fix — commit `97e33ddd`

Second review (ops/evidence/osa-t16/review.md) found: (1) Pillow 8.0.0 (allowed floor) drops the final opaque
black frame after a blank frame when disposal=2 and background is unset; (2) forwarded `transparency`/`palette`
options can override the reserved index/table; (3) docstring seconds claim needs mode qualification.

Fixes in `97e33ddd` (3 files, +543/-4): transparent mode forces GIF background index 255 and raises the
extras floor to `Pillow>=8.3.2`; caller overrides of reserved transparency/palette/background options raise
`ValueError`; docstring qualifies duration/fps by mode; new regression tests for background index and rejected
options. Developer reports 11 passed on Python 3.13 / Pillow 13.0.0 and 11 passed on Python 3.10 / Pillow 8.3.2
(Pillow 8.0.0 has no wheels for those Pythons, documented).

Independent tester re-verification (fresh clone at `97e33ddd`, Pillow 13.0.0): `pytest -q` 11 passed;
`git diff --check` clean.
