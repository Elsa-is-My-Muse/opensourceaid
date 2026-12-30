# osa-t16 round 3 review of drawsvg #16

**Verdict — APPROVE**

Reviewed `eadf725b..97e33ddd` on `osa/osa-t16`. Both round-two findings are resolved. I found no new blocking issues in the diff.

## Round-two findings

- **Disposal and blank intervals.** Both the `raster` and `all` extras require Pillow 8.3.2 or later. The writer sets the logical-screen background to 255, matching the transparency index reserved in each frame. The parser reads byte 11 and tests assert the encoded background is 255. The opaque black → blank → opaque black regression checks a single header, disposal 2, three delays of 100, 250 and 100 ms, and decoded alpha values of 255, 0 and 255. These checks would catch a missing final frame or an extended blank interval.
- **Reserved options.** Transparent mode rejects `transparency`, `palette` and `background` before encoding. Each error names the offending option. Tests cover transparency values 0 and 255, a short palette and background 0. The guard applies only to the opt-in writer.
- **Timing documentation.** The updated docstring distinguishes transparent GIF durations in seconds from values passed directly to ImageIO. The implementation converts scalar and per-frame durations to milliseconds for Pillow and uses FPS only when duration is absent.

## Full diff

The earlier fixes remain intact. Padded palettes keep index 255 in range on low-color frames. Distinct unused colors at that index prevent the blank-frame comparison from producing a second header. Regression tests inspect the encoded tables, check that a moving block clears its old location, and exercise the strict 127/128 alpha boundary. The ImageIO spy checks both default and explicitly disabled behavior. Optional imports are guarded, and the drawing test exercises the public `frame_animate_video` API requested in issue #16.

## Verification and limits

I checked the branch tip and reviewed the full diff, the changes since `49541d31`, and the supplied reports. `git diff --check eadf725b..97e33ddd` passed. I ran no tests or probes and made no changes to the drawsvg repository.

The independent tester reports 11 passes on Python 3.13 with Pillow 13.0.0. The developer reports 11 passes on Python 3.10 with Pillow 8.3.2 and one pass with one skip in the development-only environment. Pillow 8.0.0 was unavailable on the installed interpreters and falls below the new minimum. The supplied evidence covers Windows, raw GIF structure and Pillow decoding. Browser and third-party decoder playback remain unverified.
