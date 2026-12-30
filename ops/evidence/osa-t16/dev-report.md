# osa-t16 Developer Report — cduck/drawsvg issue #16 (Transparent gifs)

## Issue verification

Checked via `gh api` on 2026-12-30:

- `gh api repos/cduck/drawsvg/issues/16`: open, label `good first issue`, `assignees: []`, no linked PR/sub-issues. Title "Transparent gifs", author AKuederle.
- `gh api repos/cduck/drawsvg/issues/16/comments`: 3 comments.
  - Maintainer cduck (2020-05-30) proposed: `with draw.animate_video('example6.gif', draw_frame, duration=0.05, gif_transparency=True, gif_alpha_threshold=128) as anim:` (or a separate `animate_gif`).
  - Reporter posted a Pillow-based `convert_to_transparent_frame` sketch (adaptive P-mode with 255 colors, palette index 255 pasted for alpha == 0, `info["transparency"] = 255`, `save_all=True`, `append_images`, `disposal=2`, `optimize=False`).
  - Later comments: reporter had no time; maintainer said the sketch is a good starting point.
- `gh api repos/cduck/drawsvg/issues/16/timeline`: only comments + label event, no assignment, no cross-referenced/closed PR.
- Issue re-verified quickly; not assigned and no linked PR, so work proceeded.

## Repository / branch / commit

- Clone: `G:/test/work/upstream/drawsvg` (from `https://github.com/cduck/drawsvg.git`, default branch `master` at `eadf725bc332450dc197d6247d133a06def49510`, "Bump version to 2.5.1").
- Branch: `osa/osa-t16`
- Final commit: `97e33ddd69a2471837ca53009491b88fa70041a2` (amended twice: round-1 fixes replaced `f5c5fae0d15eaee571e38cfd80afd504b4a51224` with `49541d3169eb49652ae57a21a36fa7daf4a7160e`; round-2 fixes amend to `97e33ddd69a2471837ca53009491b88fa70041a2`)
  - Author/committer: `Elsa-is-My-Muse <chenkanghao001@outlook.com>` (set with `git -c user.name=... -c user.email=...`).
  - Message: `Add optional transparent GIF output to save_video`
  - No AI Co-Authored-By trailer.
- Nothing pushed, no fork/PR/comment on GitHub; local only.

## Important API note

The issue was filed against drawSvg 1.x when `draw.animate_video` existed. On current master (2.5.1), that function was renamed in the 2.x rewrite to `draw.frame_animate_video` (in `drawsvg/frame_animation.py`), and the actual GIF writing lives in `drawsvg/video.py` (`save_video` / `RasterVideo.from_frames`), not `drawsvg/raster.py`. `frame_animate_video(..., **video_args)` forwards its keyword arguments to `save_video`, so the maintainer's proposed call works as:

```python
with draw.frame_animate_video('example6.gif', draw_frame, duration=0.05,
                              gif_transparency=True, gif_alpha_threshold=128) as anim:
    ...
```

The `gif_transparency` / `gif_alpha_threshold` keywords are implemented in `drawsvg.video.save_video` (and therefore automatically available through `frame_animate_video`, `FrameAnimation.save_video`, and `RasterVideo.from_frames(video_args=...)`). No `animate_video` alias was added because the current public API uses `frame_animate_video`.

## Changed files (final commit)

1. `drawsvg/video.py`
   - Added `delay_import_pil()` with an informative ImportError if Pillow is missing.
   - Added `_convert_to_transparent_frame(im, Image, alpha_threshold=None)`: converts frame to RGBA, takes alpha channel, converts RGB to P-mode with `Image.ADAPTIVE` palette limited to 255 colors (indices 0..254), builds a LUT mask (`alpha == 0` when `alpha_threshold is None`, otherwise strict `alpha < alpha_threshold`), pastes palette index 255 into masked pixels, pads the RGB palette to a full 768 bytes (256 entries; adaptive quantization can otherwise return a short palette, e.g. 2 colors), and sets `im.info['transparency'] = 255` so index 255 is always inside the encoded color table.
   - Added `_set_transparent_palette_colors(frames)`: picks two distinct RGB colors that are absent from every frame's real palette (indices 0..254) and writes them into palette entry 255 — one for the first frame, one for all later frames. This works around Pillow's `_write_multiple_frames` behaviour where a fully transparent frame whose palette equals the first frame's palette makes the cleared-canvas bbox computation return `None`, which Pillow treats as a new global header and writes a second GIF header mid-stream. With the sentinels, the cleared-canvas palette (first frame) always differs from later frames' palettes, so Pillow emits normal frames in one stream, while durations still merge when Pillow detects identical consecutive frames.
   - Added `_frame_to_transparent_pil(...)` to accept numpy arrays (2D gray, 1/3/4 channel; non-uint8 clipped/rounded) or PIL images.
   - Added `_get_file_format(...)` and `_save_transparent_gif(...)`: validates output is GIF (raises `ValueError` for `gif_transparency=True` with a non-GIF target such as `format='mp4'`), rejects caller overrides of reserved Pillow options `transparency`, `palette`, and `background` with a clear `ValueError` (they could otherwise override the reserved index 255 / generated padded palettes), converts each frame, applies the palette sentinel helper, and saves via Pillow with `save_all=True`, `append_images=frames[1:]`, `disposal=2`, `optimize=False`, `format='GIF'`, forced `background=255` (so Pillow <8.3.2, which uses the background index rather than the transparency index for the disposal-2 cleared canvas, clears to the transparent sentinel index 255 instead of opaque index 0), default `loop=0` (overridable), and optional `duration`/`fps`. drawSvg's GIF `duration` is treated as seconds in transparent mode (matching README/examples, e.g. `0.05` -> 50 ms) and converted to Pillow milliseconds; list/tuple durations are scaled element-wise.
   - `save_video(...)`: pops `gif_transparency` (default `False`) and `gif_alpha_threshold` (default `None`) before forwarding remaining kwargs. When `gif_transparency` is false/absent, the existing `imageio.mimsave(file, frames, **kwargs)` path is completely unchanged. Docstring documents both new options, notes remaining options go to Pillow's GIF `save()` in transparent mode (and names the reserved options), and qualifies `duration`/`fps` units by mode (transparent mode converts seconds to milliseconds; ImageIO path forwards duration verbatim, and current ImageIO's Pillow GIF writer expects milliseconds).
2. `setup.py`
   - Added `Pillow>=8.3.2` to the `raster` and `all` extras with a comment that >=8.3.2 uses the transparency index for GIF disposal-2 clearing. No change to `install_requires`; `dev` extra remains pytest-only.
3. `test/test_gif_transparency.py` (new, 10 tests)
   - Module-level `pytest.importorskip` guards for `numpy`, `imageio`, and `PIL`; CairoSVG guard kept inside the drawing test.
   - `_parse_gif_structure(data)` helper parses GIF header, logical-screen background index, global/local color table sizes, GCE transparency index, disposal, and duration so tests validate the encoded stream, not only Pillow's own reader.
   - `test_save_video_transparent_gif_from_array_frames`: two 8x8 RGBA frames with transparent background and opaque red/green blocks; checks `transparency == 255`, transparent corner pixels (alpha 0), opaque block color/alpha, duration 50 ms, frame-2 transparency of pixel `(2, 3)` (opaque in frame 1, alpha 0 in frame 2), GCT/local tables 256 entries, background index 255, disposal 2.
   - `test_transparent_gif_color_tables_include_index_255`: two-frame low-color (black/red only) GIF; asserts both frames' active color tables have 256 entries (not e.g. 4) and transparency index 255 is in range.
   - `test_save_video_transparent_gif_to_file_like_object`: writes to `io.BytesIO` with `format='gif'`, `gif_alpha_threshold=128`; checks fully transparent row alpha 0, semi-transparent (alpha 100) row alpha 0, opaque row preserved.
   - `test_gif_alpha_threshold_only_transparent_below_threshold`: with threshold unset, only alpha == 0 is transparent.
   - `test_gif_alpha_threshold_boundary`: alpha 127 transparent vs alpha 128 opaque with `gif_alpha_threshold=128` (strict `<` check).
   - `test_gif_transparency_default_dispatches_to_imageio`: monkeypatches `imageio.mimsave` with a spy and makes `_save_transparent_gif` fail; verifies default call goes to ImageIO (and real output keeps alpha-100 pixel opaque), and explicit `gif_transparency=False` also dispatches to ImageIO with `gif_*` kwargs stripped.
   - `test_fully_transparent_frame_between_opaque_frames`: opaque black -> fully transparent black -> opaque black with per-frame durations `[0.1, 0.25, 0.1]`; asserts exactly one `GIF8` header, background index 255, 3 GCEs with disposal 2, transparency index 255, 256-entry tables, durations `[100, 250, 100]` ms, alphas `[255, 0, 255]`.
   - `test_transparent_gif_rejects_reserved_pillow_options`: verifies `transparency=0`, `transparency=255`, a caller-supplied short `palette`, and `background=0` each raise `ValueError` in transparent mode.
   - `test_transparent_gif_background_index_is_255`: checks the encoded logical-screen background index is 255 alongside a 256-entry GCT and valid transparency index.
   - `test_frame_animate_video_transparent_gif_drawing`: end-to-end `draw.frame_animate_video(..., duration=0.05, gif_transparency=True, gif_alpha_threshold=128)` with `Drawing`/`Rectangle` frames rasterized by CairoSVG; checks 3 frames, transparency index 255, transparent corners, opaque red block tracking motion, duration 50 ms. Skips if CairoSVG cannot be imported.

## Review findings addressed

### Round 1

1. **High — index 255 outside encoded color table.** Reproduced on the original commit: 2-color frame produced GCT size 4 entries while GCE transparency index was 255. Fixed by padding palette to 768 bytes in `_convert_to_transparent_frame`; after fix GCT/local tables are 256 entries and tests parse raw GIF bytes to assert `transparency < color_table_size`.
2. **High — second GIF header for fully transparent frame.** Reproduced on the original commit: opaque black -> transparent black -> opaque black yielded `GIF8` headers at offsets 0 and 80. Fixed with `_set_transparent_palette_colors` sentinels; after fix one header at offset 0, 3 frames with durations `[100, 250, 100]` ms and alphas `[255, 0, 255]`. Regression test added; moving-block test asserts pixel `(2, 3)` becomes transparent in frame two.
3. **Medium — optional deps break collection with `dev` extra alone.** Added module-level `pytest.importorskip` for numpy, imageio, PIL. Verified in a fresh venv with only `pip install -e ".[dev]"`: `pytest -q` -> `1 passed, 1 skipped` (test module skipped, no collection error).
4. Other notes: default-off test spies on `imageio.mimsave` dispatch; threshold boundary test 127 vs 128 added; `save_video` docstring documents Pillow pass-through for remaining options.

### Round 2

1. **High — final opaque frame disappears on Pillow 8.0.0.** Pillow 8.0.0's `_write_multiple_frames` (fetched source, tag 8.0.0, lines 451-459) builds the disposal-2 cleared canvas from `_get_background(im, im.encoderinfo.get("background", im.info.get("background")))`, defaulting to index 0; an opaque black frame after a blank frame matches the black canvas and is merged into the blank interval. Fixed by forcing `background=255` in transparent mode (cleared canvas becomes index 255, whose RGB is the first frame's unused sentinel color, so opaque black never matches) and by raising the extras floor to `Pillow>=8.3.2`, which uses the transparency index for this comparison. Verified the regression on Pillow 13.0.0 and on Pillow 8.3.2 (oldest wheel available for the installed Python 3.10): 11 passed on both, single header, background index 255, durations `[100, 250, 100]` ms, alphas `[255, 0, 255]`. Pillow 8.0.0 itself could NOT be installed here: `pip install --only-binary=:all: Pillow==8.0.0` failed on Python 3.10 (`ERROR: Could not find a version that satisfies the requirement Pillow==8.0.0 (from versions: 8.3.2, ...)`) and dry-run failed on Python 3.13 (available versions start at 10.4.0); no Python 3.8/3.9 interpreter is present, so 8.0.0 behavior is covered by the source trace + background=255 fix + raised floor, not executed.
2. **Medium — forwarded Pillow options can override reserved index/palette.** `_save_transparent_gif` now raises `ValueError` if `transparency`, `palette`, or `background` is passed with `gif_transparency=True`; generated palettes and indices cannot be overridden. Regression test covers `transparency=0`, `transparency=255`, a short `palette`, and `background=0`.
3. **Doc note.** `save_video` docstring now qualifies `duration` and `fps` units by mode: transparent mode converts seconds to milliseconds; the ImageIO path forwards duration verbatim.

All previously fixed behaviour is retained (palette padding, sentinel colors, optional-dependency guards, dispatch test, threshold boundary, raw color-table/header tests, moving-block `(2, 3)` check).

## Environment setup (exact commands and outcomes)

```sh
git clone https://github.com/cduck/drawsvg.git G:/test/work/upstream/drawsvg
# -> cloned master at eadf725

cd G:/test/work/upstream/drawsvg && git checkout -b osa/osa-t16
# -> Switched to a new branch 'osa/osa-t16'

py -3.13 -m venv G:/test/work/venvs/drawsvg
# -> created venv with Python 3.13.7, pip 25.2

G:/test/work/venvs/drawsvg/Scripts/python.exe -m pip install -e ".[raster,dev]" Pillow
# -> Successfully installed Pillow-13.0.0 cairoSVG-2.9.1 cairocffi-1.7.1 cffi-2.1.1
#    cssselect2-0.10.1 defusedxml-0.7.1 drawsvg-2.5.1 imageio-2.39.0
#    imageio_ffmpeg-0.8.2 numpy-2.6.0 pytest-9.2.0 tinycss2-1.5.1 etc.
#    (editable install: drawsvg 2.5.1 -> G:\test\work\upstream\drawsvg)

py -3.13 -m venv G:/test/work/venvs/drawsvg-devtest
G:/test/work/venvs/drawsvg-devtest/Scripts/python.exe -m pip install -e ".[dev]"
# -> Successfully installed drawsvg-2.5.1 pytest-9.2.0 and pytest deps only

py -3.10 -m venv G:/test/work/venvs/drawsvg-pil800
G:/test/work/venvs/drawsvg-pil800/Scripts/python.exe -m pip install --only-binary=:all: "Pillow==8.0.0"
# -> ERROR: Could not find a version that satisfies the requirement Pillow==8.0.0
#    (from versions: 8.3.2, 8.4.0, 9.0.0, ...); ERROR: No matching distribution found

G:/test/work/venvs/drawsvg-pil800/Scripts/python.exe -m pip install -e ".[raster,dev]" "Pillow==8.3.2"
# -> Successfully installed Pillow-8.3.2 cairoSVG-2.9.1 ... imageio-2.38.0 numpy-2.2.6 pytest-9.2.0
#    (venv name says pil800, but Pillow 8.0.0 was unavailable; installed oldest available 8.3.2)
```

CairoSVG was importable and rasterized a tiny SVG to PNG in this environment (Cairo DLL present), so the end-to-end Drawing test ran rather than skipped.

## Test results

Baseline before changes:

```sh
cd G:/test/work/upstream/drawsvg && G:/test/work/venvs/drawsvg/Scripts/python.exe -m pytest -q
# -> 1 passed in 0.70s   (existing test/test_path_invert_y.py)
```

After round-2 fixes and commit amend:

```sh
cd G:/test/work/upstream/drawsvg && G:/test/work/venvs/drawsvg/Scripts/python.exe -m pytest -q
# -> 11 passed, 3 warnings in 1.68s      (Python 3.13.7, Pillow 13.0.0, imageio 2.39.0)

cd G:/test/work/upstream/drawsvg && G:/test/work/venvs/drawsvg-pil800/Scripts/python.exe -m pytest -q
# -> 11 passed, 3 warnings in 1.46s      (Python 3.10.11, Pillow 8.3.2, imageio 2.38.0)

cd G:/test/work/upstream/drawsvg && G:/test/work/venvs/drawsvg-devtest/Scripts/python.exe -m pytest -q
# -> 1 passed, 1 skipped in 0.19s        (dev extra only; gif test module importorskip)
```

All 11 tests passed in both full environments (1 pre-existing + 10 new), 0 failures, 0 skips. The 3 warnings are pre-existing ImageIO v3 deprecation warnings from `drawsvg/video.py:115` (`imageio.imread(png_data)` in `render_svg_frames`), unrelated to this change.

Additional ad-hoc probes run (not committed tests):

- Raw GIF inspection before palette fix: 2-color frame had GCT packed byte `0x81` (4 entries) with transparency index 255; opaque/blank/opaque stream had `GIF8` at offsets 0 and 80.
- Raw GIF inspection after fixes: 2-color frame has GCT 256 entries; opaque/blank/opaque has one `GIF8` at offset 0, logical-screen background index 255, 3 GCEs with transparency index 255 and disposal 2; two consecutive blank frames merge duration (blank 0.1 s + blank 0.1 s -> 200 ms) while preserving transparency.
- On Pillow 8.3.2 / Python 3.10 probe: opaque black -> blank -> opaque black gave `headers 1 bg 255` and frames `[(100, 255), (250, 0), (100, 255)]` (duration ms, alpha at center); `_frame_transparency` attribute does not exist in Pillow 8.3.2 but tests do not rely on it.
- Opaque RGB input with `gif_transparency=True` (no alpha channel / no transparent pixels): GIF saves successfully; pixels remain opaque.
- `gif_transparency=True` with `format='mp4'`: raises `ValueError: gif_transparency=True is only supported for GIF output (got 'mp4')`.
- Re-opening output with Pillow: frame 0 `info['transparency'] == 255`; every frame's `convert('RGBA')` reports alpha 0 at background coordinates and alpha 255 / expected RGB in the moving block (transparent pixels' RGB is the palette sentinel color, alpha is 0).
- Note on current ImageIO: `imageio` 2.39's default GIF writer already maps RGBA alpha 0 to *some* palette index when given RGBA arrays, but it does not reserve index 255 deterministically, has no alpha-threshold option, and does not use disposal=2/optimize=False; the new opt-in path provides the requested behavior without touching the default `imageio.mimsave` path. (Also observed: with imageio 2.39, `duration=0.05` on the default path yields 0 ms because ImageIO's Pillow writer expects ms, while the new transparent path converts drawSvg's documented seconds to 50 ms; default path was intentionally left unchanged and the docstring now documents the difference.)

## What was NOT verified

- Pillow 8.0.0 could not be installed on the available interpreters (no wheels for Python 3.10 or 3.13; no Python 3.8/3.9 present), so its runtime behavior was not executed; it is addressed by the Pillow 8.0.0 source trace, forced `background=255`, and the raised extras floor `Pillow>=8.3.2`. Pillow 8.3.2 (the new minimum) was executed and passes all tests.
- Not verified on Linux/macOS; Python versions executed are 3.13.7 and 3.10.11 only.
- Not verified in a real browser/viewer or third-party GIF decoders (only Pillow round-trip inspection plus raw byte parsing of headers, background index, GCE flags, color-table sizes, transparency index, alpha values, disposal, and frame durations).
- `Drawing.save_gif` / `Drawing.as_gif` / `Drawing.save_video` were not modified to accept an explicit `gif_transparency` argument (out of scope of the maintainer's proposed API); they reach the new path only if callers pass it through `video_args` on `RasterVideo.from_frames`, which was not separately tested.
- `animate_video` as a literal function name from the 2020 issue does not exist on current master (renamed `frame_animate_video` in 2.x); the equivalent current API was tested.
- No upstream CI, no GitHub push/PR, no maintainer review.
- Interaction with other ImageIO/Pillow-specific kwargs (e.g. `palettesize`, `quantizer`, `subrectangles`, `comment`) in the transparent path was not exhaustively tested; remaining kwargs are forwarded to Pillow (unknown options ignored by Pillow), while `transparency`, `palette`, and `background` are explicitly rejected.
- MP4/video output with GIF flags was only tested for the explicit ValueError on non-GIF `format`; other non-GIF output paths were not exercised.
- Multi-frame file size impact of the per-frame local color tables (256-entry palette per frame after the first) was not benchmarked.
