# Scout follow-up — next viable contribution targets from the 100-project pool

- **Scout run (UTC):** 2026-12-30T14:52Z – 2026-12-30T15:20Z
- **Inputs:** `ops/candidates.json` (100-project pool, 30 deep-evaluated, 10 shortlisted), `ops/tasks.json` (19 tasks), `ops/team.json`
- **Environment checked:** Windows 11 host + WSL2 Ubuntu 22.04 (`gcc/g++ 11.4`, `cmake 3.22`, `make 4.3`, `python3 3.10`); Windows tools: MinGW GCC 6.3, clang 16, cmake 3.28, ninja, MSVC VS2019, Go 1.27.5, Node 22.18, Python 3.13, OpenSSL 4.1. `libcheck` is **not** installed in WSL; no `arm-none-eabi` / RISC-V / Zig toolchains. `gh` 2.108.0 authenticated as `Elsa-is-My-Muse`.
- **Read-only:** no upstream comments, labels, assignments, pushes, or PRs were made; `ops/tasks.json` and repo files were not modified. Only this report was written.

## 1. Pool review summary

- Existing tasks/PR lanes already cover: CAN (python-can-isotp t01, cantools t10, python-udsoncan t11), AI agent tools (smolagents t02, MCP python-sdk t03), industrial/OPC UA (open62541 t04), embedded protobuf (nanopb t05), RT-Thread packages (t06 cancelled), platformio (t07 cancelled), telegraf/MQTT (t08 testing), EVerest (t09 cancelled), floci, devrescue, fluss, MetPy, drawsvg.
- Cancelled/blocked tasks were reviewed: t06 (no reproducible defect — transient CI, not re-proposed), t07 (competing PRs #5559/#5621 + human-signed CLA — not re-proposed), t09 (competing PR EVerest#2936 — not re-proposed), t14 (claim by @Sirwagya, blocked — unrelated to this list). **None of the proposals below duplicate any `repo#issue` in `ops/tasks.json`, including cancelled/blocked rows** (verified by script, see §5).
- The pool was scanned for open, unassigned, zero-comment issues across ~60 repositories (all `help wanted` / `good first issue` labels in high-value domains plus recent-issue sweeps for label-less trackers: paho.mqtt.c, paho.mqtt.python, libmodbus, tio, pyOCD, contiki-ng, FreeRTOS-Kernel, ThreadX, IRremoteESP8266, node-red, node-serialport, probe-rs, RT-Thread, python-can, and others).
- **Main finding:** most fresh, clean-looking bugs now have a paired open PR within hours/days (e.g. FastMCP PRs +1 for every 2026-12-30 issue; mobilityhouse/ocpp #802–#813 → PRs #803–#815; node-red #6139–#6241 → PRs; nanopb #1273 → #1266; open62541 #8896 → #8898; pyOCD #2130/#2103/#2102 → PRs; libmodbus #883/#867/#868/#874 → PRs; telegraf #20316 → PRs #20317/#20466; QMK tap-hold PRs by getreuer). The five proposals below are issues that at check time had **no assignee, no comment claiming them, and no linked/competing PR**, and whose upstream policy permits AI-assisted contribution (with explicit disclosure/CLA steps noted).
- Policy exclusions discovered (do not propose): `tinygo-org/tinygo` AGENTS.md forbids AI tools on `good first issue` issues (all clean tinygo issues are gfi); `modelcontextprotocol/servers` CONTRIBUTING accepts PRs from maintainers only; `jlowin/fastmcp` requires issue assignment/gates external PRs; `pre-commit/pre-commit` maintainer refuses LLM contributions; `EVerest/libocpp` is archived (superseded by EVerest mono-repo); `OWASP/legacy2mcp` has a one-claim/assignment rule with design-note gates; `edgexfoundry/device-modbus-go` #687 requires an ADR before code.

## 2. Ranked proposals (verified live 2026-12-30T15:16:14Z)

| Rank | Repo | Issue URL / # | Title | Value / rationale | Policy check | Claim / PR check | Proposed task title / priority | Risks |
|---:|---|---|---|---|---|---|---|---|
| 1 | eclipse-threadx/threadx | https://github.com/eclipse-threadx/threadx/issues/947 (#947) | tx_timer_deactivate stores the wrong remaining time for timers waiting in the expired list | RTOS C kernel timer bug; deterministic repro on Linux simulator (timer C re-activated from timer A's expiry runs 32 ticks late). Root cause in `_tx_timer_thread_entry` / `tx_timer_deactivate` / `tx_timer_info_get`, plus ISR and SMP variants. Bonus domain: RTOS/C. Host CMake/CTest regression suite exists (`test/tx/regression/threadx_timer_*`) with 99% line-coverage CI floor. | CONTRIBUTING.md §"AI-assisted contributions" **explicitly welcomes AI-assisted contributions** with attribution: file header line `Portions of this file were generated with AI assistance.` + commit trailer `Assisted-by: <product> (<model_and_version>)`; **ECA must be signed by the human** (PR CI checks ECA); PRs target `dev` branch; asks contributors to leave a comment on the issue stating intent (upstream comment requires owner approval). No issue-assignment gate. | Open, `assignees: []`, `comments: 0`, labels `[bug]`, no timeline cross-references/assignments (checked 15:16:14Z). Open-PR keyword searches `tx_timer_deactivate OR timer deactivate OR expired list` and `gh search prs 947` → 0 results (15:16:40Z, 15:17:23Z). Not in `tasks.json`. | "ThreadX: tx_timer_deactivate wrong remaining time for timers in expired list (#947)"; **priority 1**; kind development; repo `eclipse-threadx/threadx`, issue 947. | Issue filed 2026-12-30T15:00:49Z by maintainer fdesbiens (same reporter filed sibling #948 and has recent PR #949), so he may fix it himself → start quickly or check for a PR at dispatch. Reference host compiler is GCC 14; WSL has GCC 11.4 (verify `scripts/build_tx.sh` works or adjust). ECA is a human prerequisite. Test should be added to `test/tx/regression/` (and SMP/ISR variants noted in the issue). |
| 2 | eclipse-paho/paho.mqtt.c | https://github.com/eclipse-paho/paho.mqtt.c/issues/1677 (#1677) | PUBLISH with wildcard characters (+/#) in topic name accepted — MQTT-3.3.2-2 violation | MQTT 3.1.1/5.0 protocol-compliance bug in `src/MQTTPacket.c` (`MQTTPacket_publish()` reads the topic with `readUTFlen()` at ~line 586, no wildcard check; `MQTTPacket_send_publish()` at ~line 917 also lacks validation). A PUBLISH with topic `sensor/+/temp` or `sensor/#` is accepted; a broker/mosquitto-grade client should reject. Bonus domain: IoT/MQTT/C. Existing test harness has malformed/unexpected-packet tests (`test/test_malformed_packets.c`, `test_unexpected_packets.c`, Python MQTTV311/V5 test servers, CMake). | CONTRIBUTING.md: Eclipse **ECA signing + `Signed-off-by`** and commit email match (human prerequisite); PR against `develop`; tests required. No AI restriction in CONTRIBUTING (Eclipse Foundation GenAI handbook guidance applies — include AI disclosure/`Assisted-by`). No issue-assignment gate. SECURITY.md routes *vulnerabilities* to Eclipse Security, but this is already a public protocol-compliance issue (not a private vuln). | Open, `assignees: []`, `comments: 0`, no labels, no timeline cross-references (15:16:14Z). `gh search prs --repo eclipse-paho/paho.mqtt.c "wildcard"` and `"MQTT-3.3.2 OR topic name"` → 0 results; open-PR scan shows none touching publish topic validation (15:17:23Z). Not in `tasks.json`. | "paho.mqtt.c: reject wildcard characters (+/#) in PUBLISH topic names (MQTT-3.3.2-2) (#1677)"; **priority 1**; kind development. | Repo has 46 open PRs and an active contributor (Roman3349) touching the packet/validation area — check PRs again at dispatch. MQTT v5 topic-alias PUBLISH may legitimately have an empty topic name (only validate non-empty topics) and the fix must not break existing `test_mqtt4sync/async` tests. Issue is untriaged (no labels, from 2026-06-10); maintainer may want a scope confirmation, but change is small and spec-mandated. GCC 6.3 on Windows is old; use WSL GCC 11 or clang 16; OpenSSL 4.1 is available if SSL tests are enabled. |
| 3 | crankyoldgit/IRremoteESP8266 | https://github.com/crankyoldgit/IRremoteESP8266/issues/2309 (#2309) | DAIKIN128: IRac sends Dry as Cool (convertMode returns kDaikinDry) | Embedded C++ IoT (ESP8266/ESP32 IR AC control). `IRDaikin128::convertMode()` (`src/ir_Daikin.cpp:2616-2627`) returns `kDaikinDry` (DAIKIN 280-bit constant 2) for `kDry`, but for DAIKIN128 value 2 is `kDaikin128Cool`; the reverse `toCommonMode()` correctly uses `kDaikin128Dry`. Users selecting Dry through `IRac` get Cool. Existing host GoogleTest suite (`test/ir_Daikin_test.cpp`, `test/IRac_test.cpp`) runs with `make -C test run-ir_Daikin` / `run-IRac`. Bonus domain: embedded/C++/IoT. | `.github/CONTRIBUTING.md`: guidelines, not rules; PRs must reference issues and "write or ensure Unit Tests cover the change" (line 69) and pass CI (unit tests, cpplint, compile). **No AI-assistance clause found** (grep for assisted/generative/LLM/artificial/Copilot/Claude/disclosure returned nothing). No assignment gate. | Open, `assignees: []`, `comments: 0`, no labels, no timeline cross-references (15:16:14Z). Open-PR search `convertMode OR kDaikin128Dry OR DAIKIN128` → 0; `gh search prs 2309` → only unrelated merged #816 (15:17:23Z). Not in `tasks.json`. | "IRremoteESP8266: DAIKIN128 IRac convertMode maps Dry to Cool (#2309)"; **priority 2**; kind development. | Maintainer activity has slowed: last push 2026-08-23, 31 open PRs pending → merge latency risk (June–Aug 2026 PRs were still merged, so not dead). Test harness needs `lib/googletest` submodule (`make -C test install-googletest`) and `make` (missing on Windows PATH; use WSL or `mingw32-make`). Same reporter (teovar) filed #2310–#2313 in the same window; two already got PRs from others (#2315, #2318), so #2309/#2312/#2313 could attract competing PRs. |
| 4 | eclipse-paho/paho.mqtt.c | https://github.com/eclipse-paho/paho.mqtt.c/issues/1776 (#1776) | MQTTAsync_disconnect() with messages in flight completes up to ~3 s after its timeout or the last PUBACK | Real MQTTAsync timing bug in C client; issue includes a self-contained reproducer with an in-thread minimal MQTT server (pattern from `test/test_issue1541.c`) and measured results (timeout 10 s + PUBACK at 0.5 s → DISCONNECT at ~3.5 s; timeout 3.5 s no PUBACK → 6.0 s). Root cause visible in `src/MQTTAsyncUtils.c:1918` — `MQTTAsync_checkTimeouts()` throttles all checks with `if (MQTTTime_difftime(now, last) < 3000) goto exit;`, so pending disconnects are only serviced every 3 s. Fix is small and unit-testable (add regression test under `test/`). Bonus domain: IoT/MQTT/C. | Same Eclipse Paho CONTRIBUTING as #1677: ECA + `Signed-off-by`, PR against `develop`, tests required; no AI restriction (Eclipse GenAI disclosure guidance applies). No assignment gate. | Open, `assignees: []`, `comments: 0`, no labels, no timeline cross-references (15:16:14Z). `gh search prs --repo eclipse-paho/paho.mqtt.c "checkTimeouts OR disconnect timeout OR 1776"` → 0 results (15:17:23Z). Not in `tasks.json`. | "paho.mqtt.c: MQTTAsync disconnect completes up to ~3s late due to 3s checkTimeouts throttle (#1776)"; **priority 2**; kind development. | Same repo/maintainer lane as #1677 but different file (`MQTTAsyncUtils.c` vs `MQTTPacket.c`) — can run in parallel on separate branches, but review bottleneck is shared (maintainer icraggs + Roman3349's 46-PR queue). Care needed not to tighten timeout-check frequency in a way that busy-loops or changes unrelated timeout semantics; use a targeted next-deadline calc. Timing test can be flaky on loaded CI — assert bounds generously. |
| 5 | contiki-ng/contiki-ng | https://github.com/contiki-ng/contiki-ng/issues/3326 (#3326) | SICSLOWPAN_COMPRESSION_IPV6 (no compression) fails to compile: implicit declaration of uncompress_hdr_iphc | Embedded IoT C (6LoWPAN/Contiki-NG). Building with the documented "no compression" mode `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` fails with `-Werror=implicit-declaration`: `os/net/ipv6/sicslowpan.c:2009` calls `uncompress_hdr_iphc()` in a runtime `if(SICSLOWPAN_COMPRESSION > SICSLOWPAN_COMPRESSION_IPV6 && ...)` whose body is not preprocessor-guarded, while the function is only defined/declared under `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` (line 531 block; definition at 1101). Fix is a preprocessor guard around the IPHC branch (and option/config correctness check). Reproducible by compiling `examples/rpl-udp` with `TARGET=native DEFINES=SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6`. Bonus domain: embedded/IoT/C. | `CONTRIBUTING.md` → `doc/project/Contributing.md`: PRs via GitHub, one focus per PR, rebase on target branch, CI GitHub Actions tests mandatory for new features / strongly encouraged for bug fixes, merge team review, CI must pass. **No AI-assistance clause found.** No assignment gate. | Open, `assignees: []`, `comments: 0`, no labels, no timeline cross-references (15:16:14Z). Open-PR searches `uncompress_hdr_iphc OR SICSLOWPAN_CONF_COMPRESSION OR SICSLOWPAN_COMPRESSION_IPV6` and `gh search prs 3326` → 0 results (15:17:23Z). Not in `tasks.json`. | "Contiki-NG: fix build with SICSLOWPAN_COMPRESSION_IPV6 (no compression) (#3326)"; **priority 2**; kind development. | Small fix / modest value (compile-only config mode, not a runtime bug) — weight lower than #947/#1677. Repo has 100 open PRs; author 1bnBattuta filed a batch of Nov–Dec 2026 C bugs, nearly all with PRs within days (#3315→#3332, #3317→#3339, #3322–#3324→#3344–#3346, #3377→#3378), so a competing PR may appear; #3326 is the main one still unclaimed. Native target on Windows needs WSL; WSL `make TARGET=native` with GCC 11 should be checked (contiki-ng native build sometimes needs 32-bit/multilib packages). |

### Runner-ups (verified clean enough to queue if a top-5 slot fails, but with caveats)

| Repo | Issue | Why not top 5 | Status at 15:16:14Z |
|---|---|---|---|
| eclipse-threadx/threadx | #948 — "Stopping a long timer from an interrupt can lose its remaining time" | Same repo/maintainer as #947; repro needs interrupt injected at a narrow window ("Seen on Linux simulator with the interrupt injected at the point described") — harder deterministic test than #947. Could be a follow-on task to #947. | open, unassigned, 0 comments, no PR/claim |
| eclipse-paho/paho.mqtt.c | #1778 — "Automatic reconnect resends the initial clean start flag, so an MQTT 5 session can't be resumed" | Feature/API design (needs maintainer agreement on how to clear cleanstart on reconnect); less certain accept path. | open, unassigned, 0 comments, no PR/claim |
| open62541/open62541 | #8196 — "Subscriptions with sample time zero does not work if read callback function is used" | Repo already had task t04 (done); issue is 5 months old with no maintainer response (responsiveness risk); active subscription PR cluster by LogikerKit (#8779/#8787/#8789/#8743) could overlap or distract; needs custom C repro (libcheck not installed). Distinct industrial domain, substantive bug. | open, unassigned, 0 comments, no PR/claim |
| crankyoldgit/IRremoteESP8266 | #2312 (TCL112AC Quiet can't be turned off via IRac) / #2313 (HITACHI_AC1 setFan ignores speed in Heat/Fan) | Same repo/maintainer backlog as #2309; also by teovar, clean, same test harness. | open, unassigned, 0 comments, no PR/claim |
| wasm-micro-runtime/wasm-micro-runtime | #4966 — "Unify WAMR_BUILD_TARGET auto-detection across all CMake build files" | Comment by jeevan6996 (2026-07-17) says "I am interested in working on this… would like to confirm three scope details" — a soft claim/intent; not strictly claim-free. No PR. | open, unassigned, 1 comment (intent), no PR |
| qmk/qmk_firmware | #26646 — "Retro Tapping bugs with cross-layer holds, Swap Hands, and stale modifiers" (also #26567) | Authored by contributor getreuer who stated on #26567 "I have a working fix developed… have not yet opened a PR" and has been landing tap-hold fix PRs (#26532/#26542/#26546/#26553); effectively owned by author. | open, unassigned, 0 comments, no PR |
| serialport/node-serialport | #3155 — "Win32: wrong serialNumber for USB composite devices (MI_xx) — case-sensitive ContainerID comparison regression" | Fix is in native `@serialport/bindings-cpp` C++ Windows code; reproducing requires USB composite device/registry state (reporter has hardware), so local verification is weak. | open, unassigned, 0 comments, no PR |
| stephane/libmodbus | #895 — Windows SOCKET handle vs FD_SETSIZE `EINVAL` | Issue author explicitly ended with "Happy to prepare a PR." (author-claim). | open, unassigned, 0 comments, no libmodbus PR but author intent |

## 3. Policy evidence (fetched 2026-12-30T15:05Z–15:15Z)

- **eclipse-threadx/threadx** — `CONTRIBUTING.md`:
  - L50: "Pick something to work on. Open issues are fair game, including ones nobody has assigned. Please leave a comment on the issue saying you intend to work on it…"; L54: "Bug fixes and documentation corrections need no prior discussion. Send them straight in."
  - L100: Linux suites run `scripts/build_tx.sh` then `scripts/test_tx.sh` (CMake + Ninja, CTest serial); L104: kernel CI enforces 99% line coverage floor, new behaviour needs regression tests.
  - L125: "Pull requests must target the `dev` branch."
  - L160–169: "**AI-assisted contributions are welcome**, provided they are attributed." Attribution via file header + `Assisted-by:` trailer in commits; "the human contributor submitting the pull request is responsible"; ECA signature required (L37, L67, L132); L231–245 gives exact `Assisted-by: <product> (<model_and_version>) <email>` format (use `Claude Code`, reported model string; do **not** use `Co-Authored-By` for AI attribution).
  - Repo also ships `scripts/check_ai_disclosure.sh`, `scripts/count_assisted_by.sh`, `scripts/sdl_check.sh`.
  - Repo meta: pushed 2026-12-30T03:42:19Z, not archived, 6 open PRs.
- **eclipse-paho/paho.mqtt.c** — `CONTRIBUTING.md`:
  - L8–20: Eclipse ECA signing + GitHub username link + `Signed-off-by` + commit email must match Eclipse account; branch from `develop`; JUnit/tests must pass; PR to `develop`.
  - No AI-assistance clause in `CONTRIBUTING.md`; Eclipse Foundation GenAI handbook guidance applies (disclose AI assistance in PR/commit). `SECURITY.md`: suspected vulnerabilities go privately to Eclipse Security; #1677 is a public protocol-compliance bug already filed.
  - Repo meta: pushed 2026-12-14T11:29:30Z, not archived, 46 open PRs; no `AGENTS.md`.
- **crankyoldgit/IRremoteESP8266** — `.github/CONTRIBUTING.md`:
  - Guidelines "not rules" (L5); PRs: write/ensure unit tests cover the change (L69), pass GitHub Actions unit tests/cpplint/compile (L74), reference issues.
  - No AI-assistance clause found (`grep -in -E "assisted|generative|llm|artificial|chatgpt|copilot|claude|disclos"` → no matches).
  - Repo meta: pushed 2026-08-23T12:23:51Z, not archived, 31 open PRs; test harness in `test/` uses googletest submodule (`make install-googletest`, `make run-ir_Daikin`, `make run-IRac`).
- **contiki-ng/contiki-ng** — `doc/project/Contributing.md`:
  - L17–24: contributions via GitHub PR; one focus per PR; rebase/clean history; GitHub Actions tests mandatory for new features, strongly encouraged for bug fixes; L47–55: CI tests strict requirement before merging.
  - No AI-assistance clause found (`grep -in -E "AI|artificial|LLM|assign|agent|generat|disclos"` only generic lines).
  - Repo meta: pushed 2026-12-27T19:36:49Z, not archived, ~100 open PRs; `tests/01-compile-base`, `Makefile.compile-test`, `tests/check-test.sh` exist.

## 4. Exact commands and raw evidence

All live checks run from `G:/test/opensourceaid/ops` with `gh 2.108.0`:

```bash
# Issue state / assignee / comment count / labels (VERIFY_AT=2026-12-30T15:16:14Z)
for x in "eclipse-threadx/threadx 947" "eclipse-threadx/threadx 948" \
         "eclipse-paho/paho.mqtt.c 1677" "eclipse-paho/paho.mqtt.c 1776" \
         "eclipse-paho/paho.mqtt.c 1778" "crankyoldgit/IRremoteESP8266 2309" \
         "crankyoldgit/IRremoteESP8266 2312" "crankyoldgit/IRremoteESP8266 2313" \
         "contiki-ng/contiki-ng 3326" "open62541/open62541 8196" \
         "wasm-micro-runtime/wasm-micro-runtime 4966" \
         "qmk/qmk_firmware 26646" "serialport/node-serialport 3155" \
         "stephane/libmodbus 895"; do
  set -- $x
  gh api repos/$1/issues/$2 --jq '{state,assignees:[.assignees[].login],comments,created_at,updated_at,labels:[.labels[].name],html_url,title}'
  gh api repos/$1/issues/$2/timeline --paginate \
    --jq '[.[]|select(.event=="cross-referenced" or .event=="assigned" or .event=="connected")|"\(.event):\(.source.issue.html_url // .actor.login // "")"]|join(" | ")'
done

# Competing-PR searches (PRCHECK_AT=2026-12-30T15:16:40Z, SEARCH_AT=2026-12-30T15:17:23Z)
gh pr list -R eclipse-threadx/threadx --state open --search "timer" \
  --json number,title,author,createdAt --jq '.[]|"#\(.number) \(.author.login) \(.createdAt[:10]) \(.title)"'
gh pr list -R eclipse-threadx/threadx --state open --search "tx_timer_deactivate OR timer deactivate OR expired list" --json number,title --jq '.[]|"#\(.number) \(.title)"'
gh search prs --repo eclipse-threadx/threadx "947" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'

gh pr list -R eclipse-paho/paho.mqtt.c --state open --search "topic OR wildcard OR disconnect OR validate" \
  --json number,title,author,createdAt --jq '.[]|"#\(.number) \(.author.login) \(.createdAt[:10]) \(.title)"'
gh search prs --repo eclipse-paho/paho.mqtt.c "wildcard" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'
gh search prs --repo eclipse-paho/paho.mqtt.c "MQTT-3.3.2 OR topic name" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'
gh search prs --repo eclipse-paho/paho.mqtt.c "checkTimeouts OR disconnect timeout OR 1776" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'

gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search "DAIKIN128 OR convertMode OR TCL112 OR HITACHI" \
  --json number,title,author,createdAt --jq '.[]|"#\(.number) \(.author.login) \(.createdAt[:10]) \(.title)"'
gh pr list -R crankyoldgit/IRremoteESP8266 --state open --search "convertMode OR kDaikin128Dry OR DAIKIN128" --json number,title --jq '.[]|"#\(.number) \(.title)"'
gh search prs --repo crankyoldgit/IRremoteESP8266 "2309" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'

gh pr list -R contiki-ng/contiki-ng --state open --search "sicslowpan OR SICSLOWPAN" --json number,title,author,createdAt --jq '.[]|"#\(.number) \(.author.login) \(.createdAt[:10]) \(.title)"'
gh pr list -R contiki-ng/contiki-ng --state open --search "uncompress_hdr_iphc OR SICSLOWPAN_CONF_COMPRESSION OR SICSLOWPAN_COMPRESSION_IPV6" --json number,title --jq '.[]|"#\(.number) \(.title)"'
gh search prs --repo contiki-ng/contiki-ng "3326" --json number,title,state --jq '.[]|"#\(.number) \(.state) \(.title)"'

gh pr list -R open62541/open62541 --state open --search "subscription OR sampling" --limit 20 \
  --json number,title,author,createdAt --jq '.[]|"#\(.number) \(.author.login) \(.createdAt[:10]) \(.title)"'
```

Raw issue snapshots (jq output, 2026-12-30T15:16:14Z):

```json
{"assignees":[],"comments":0,"created_at":"2026-12-30T15:00:49Z","html_url":"https://github.com/eclipse-threadx/threadx/issues/947","labels":["bug"],"state":"open","title":"tx_timer_deactivate stores the wrong remaining time for timers waiting in the expired list","updated_at":"2026-12-30T15:00:49Z"}
{"assignees":[],"comments":0,"created_at":"2026-12-30T15:00:51Z","html_url":"https://github.com/eclipse-threadx/threadx/issues/948","labels":["bug"],"state":"open","title":"Stopping a long timer from an interrupt can lose its remaining time","updated_at":"2026-12-30T15:00:51Z"}
{"assignees":[],"comments":0,"created_at":"2026-06-10T02:27:51Z","html_url":"https://github.com/eclipse-paho/paho.mqtt.c/issues/1677","labels":[],"state":"open","title":"PUBLISH with wildcard characters (+/#) in topic name accepted — MQTT-3.3.2-2 violation","updated_at":"2026-06-10T02:27:51Z"}
{"assignees":[],"comments":0,"created_at":"2026-12-11T14:40:49Z","html_url":"https://github.com/eclipse-paho/paho.mqtt.c/issues/1776","labels":[],"state":"open","title":"MQTTAsync_disconnect() with messages in flight completes up to ~3 s after its timeout or the last PUBACK","updated_at":"2026-12-11T14:40:49Z"}
{"assignees":[],"comments":0,"created_at":"2026-12-06T23:21:05Z","html_url":"https://github.com/crankyoldgit/IRremoteESP8266/issues/2309","labels":[],"state":"open","title":"DAIKIN128: IRac sends Dry as Cool (convertMode returns kDaikinDry)","updated_at":"2026-12-06T23:21:05Z"}
{"assignees":[],"comments":0,"created_at":"2026-11-29T22:38:04Z","html_url":"https://github.com/contiki-ng/contiki-ng/issues/3326","labels":[],"state":"open","title":"SICSLOWPAN_COMPRESSION_IPV6 (no compression) fails to compile: implicit declaration of uncompress_hdr_iphc","updated_at":"2026-11-29T22:38:04Z"}
{"assignees":[],"comments":0,"created_at":"2026-07-16T10:27:57Z","html_url":"https://github.com/open62541/open62541/issues/8196","labels":[],"state":"open","title":"Subscriptions with sample time zero does not work if read callback function is used.","updated_at":"2026-07-16T10:28:58Z"}
```

Timeline query for all seven issues returned an **empty string** (no cross-referenced PR/issue, no assigned/connected event) at 2026-12-30T15:16:14Z.

Open-PR counts (2026-12-30T15:19Z): threadx 6, paho.mqtt.c 46, IRremoteESP8266 31, contiki-ng 100. Last pushes: threadx 2026-12-30T03:42:19Z; paho.mqtt.c 2026-12-14T11:29:30Z; IRremoteESP8266 2026-08-23T12:23:51Z; contiki-ng 2026-12-27T19:36:49Z.

Code evidence inspected via GitHub raw API:
- `eclipse-paho/paho.mqtt.c` `src/MQTTPacket.c`: `MQTTPacket_publish()` starts line 574, allocates/reads topic via `readUTFlen(&curdata, enddata, &pack->topiclen)` at line 586 — no wildcard validation; `MQTTPacket_send_publish()` at line 917 also has no topic validation (only length check). `src/MQTTProtocolClient.c` `MQTTProtocol_handlePublishes()` line 332 has no topic-name validation either.
- `eclipse-paho/paho.mqtt.c` `src/MQTTAsyncUtils.c` lines 1912–1925: `MQTTAsync_checkTimeouts()` has `if (MQTTTime_difftime(now, last) < (DIFF_TIME_TYPE)3000) goto exit;` at line 1918 before the `DISCONNECTING` → `MQTTAsync_checkDisconnect()` check at 1925.
- `crankyoldgit/IRremoteESP8266` `src/ir_Daikin.cpp` line 2616 `IRDaikin128::convertMode()` — `case stdAc::opmode_t::kDry: return kDaikinDry;` (line ~2620); reverse `toCommonMode()` at 2629 uses `kDaikin128Dry` (line ~2598 area uses `kDaikin128Cool`).
- `contiki-ng/contiki-ng` `os/net/ipv6/sicslowpan.c`: IPHC-only block opens `#if SICSLOWPAN_COMPRESSION >= SICSLOWPAN_COMPRESSION_IPHC` at line 531; `uncompress_hdr_iphc` defined at line 1101 inside it; line 2006 `if(SICSLOWPAN_COMPRESSION > SICSLOWPAN_COMPRESSION_IPV6 && (…IPHC dispatch…)) { … uncompress_hdr_iphc(buffer, buffer_size, frag_size) … }` is a runtime `if` not guarded by `#if`, causing the implicit-declaration error when `SICSLOWPAN_COMPRESSION == SICSLOWPAN_COMPRESSION_IPV6`.

Policy fetch commands:

```bash
gh api repos/eclipse-threadx/threadx/contents/CONTRIBUTING.md --jq '.content' | base64 -d
gh api repos/eclipse-threadx/threadx/contents/scripts/check_ai_disclosure.sh --jq '.content' | base64 -d
gh api repos/eclipse-paho/paho.mqtt.c/contents/CONTRIBUTING.md --jq '.content' | base64 -d
gh api repos/eclipse-paho/paho.mqtt.c/contents/SECURITY.md --jq '.content' | base64 -d
gh api repos/crankyoldgit/IRremoteESP8266/contents/.github/CONTRIBUTING.md --jq '.content' | base64 -d
gh api repos/contiki-ng/contiki-ng/contents/doc/project/Contributing.md --jq '.content' | base64 -d
gh api repos/open62541/open62541/contents/CONTRIBUTING.md --jq '.content' | base64 -d
```

## 5. Dedupe verification against `ops/tasks.json`

```bash
PYTHONIOENCODING=utf-8 python -I -c "
import json,io
t=json.load(io.open('G:/test/opensourceaid/ops/tasks.json',encoding='utf-8'))['tasks']
keys={(x.get('dedupe_key') or '').lower() for x in t}
cand=['eclipse-threadx/threadx#947','eclipse-threadx/threadx#948','eclipse-paho/paho.mqtt.c#1677',
      'eclipse-paho/paho.mqtt.c#1776','crankyoldgit/irremoteesp8266#2309',
      'contiki-ng/contiki-ng#3326','open62541/open62541#8196']
for c in cand: print(c, 'DUP' if c in keys else 'not-in-ledger')
"
```

Output (2026-12-30T15:17Z): all seven `not-in-ledger`. Ledger repos: `EVerest/EVerest, RT-Thread/packages, Unidata/MetPy, apache/fluss, brunnojob/devrescue, cantools/cantools, cduck/drawsvg, floci-io/floci, huggingface/smolagents, influxdata/telegraf, modelcontextprotocol/python-sdk, nanopb/nanopb, open62541/open62541, platformio/platformio-core, pylessard/python-can-isotp, pylessard/python-udsoncan`. (Note: open62541 appears in the ledger for completed task osa-t04 / issue #1413 only; proposal #8196 is a distinct issue.)

## 6. What was NOT verified

- No clones/builds/tests were run in this scouting task; feasibility statements are based on toolchain availability and the repos' documented test commands. Before dispatch, Developer should confirm in WSL: `scripts/build_tx.sh` under GCC 11.4 (ThreadX reference is GCC 14), paho.mqtt.c CMake configure/build with GCC 11, IRremote `make -C test install-googletest && make -C test run-ir_Daikin`, and contiki-ng native compile of `examples/rpl-udp` with the `SICSLOWPAN_CONF_COMPRESSION=SICSLOWPAN_COMPRESSION_IPV6` define.
- Issue/PR state is a point-in-time snapshot at 2026-12-30T15:16–15:17Z; several repos have high PR velocity, so re-run the §4 commands immediately before creating tasks or dispatching developers.
- Upstream comments (e.g. ThreadX's "leave a comment saying you intend to work on it") are upstream write actions and require recorded owner approval; the task can be developed locally and submitted only after owner approval per `team.json`.

## 7. Notable rejected / contested candidates (for audit trail)

- **jlowin/fastmcp** #8132/#8136/#8138/#8140/#8142/#8126/#8128 (2026-12-30, 0 comments) — each already has a paired open PR (#8133/#8137/#8139/#8141/#8143/#8127/#8129); CONTRIBUTING/AGENTS also gate on issue assignment.
- **modelcontextprotocol/servers** #6042/#6043/#6040 — CONTRIBUTING: "Pull requests against this repository are opened by the repository maintainers only"; non-maintainer PRs are closed.
- **tinygo-org/tinygo** #7692/#7678/#6858/#7332 (gfi) — AGENTS.md: "Never use AI tools to fix an issue labelled `good first issue`"; #7332/#6858 also have PRs (#7334/#6862/#6919); #7692 clean but policy-excluded.
- **node-red/node-red** #6154/#6158/#6142/#6139/#6241 — all already have PRs (#6155/#6159/#6148/#6144/#6245).
- **mobilityhouse/ocpp** #802–#813 — paired PRs #803–#815.
- **nanopb/nanopb** #1273 — PR #1266 (maintainer's).
- **open62541/open62541** #8896 → PR #8898; #8704 → PR #8767; #8086 → PR #8292.
- **eclipse-threadx/threadx** #702 → assigned + PRs #820/#872; #868 → PR #874.
- **pyocd/pyOCD** #2130/#2103/#2102/#2055 → PRs #2134/#2112/#2104/#2056/#2111.
- **stephane/libmodbus** #883/#867/#868/#874 → PRs #887/#881/#870/#896/#909/#881; #895 author offered PR.
- **FreeRTOS/FreeRTOS-Kernel** #1574/#1546/#1565/#1581/#1545/#1544/#1539/#1503–#1506/#1499 have PRs; #1542 (big-endian ARM_CRx_MPU) and #1595 (RV32E compile) are clean but need cross toolchains not installed.
- **contiki-ng** #3194/#3334/#3377/#3315–#3324/#3333/#3354/#3362/#3316 → PRs; #3326 selected.
- **influxdata/telegraf** #20315 claimed in comment; #20316 → PRs #20317/#20466; #17341/#16744/#17243 → PRs.
- **crankyoldgit/IRremoteESP8266** #2310 → PR #2315; #2311 → PR #2318; #2309/#2312/#2313 clean.
- **qmk/qmk_firmware** #26587 → PR #26588; #26589 → PRs #26593/#26617; #26549 → PRs #26532/#26551; #26552 → #26553; #26550 → #26546/#26551; #26548/#26567 → getreuer holds a working fix; #26646 clean but same author/area.
- **lorenzodonini/ocpp-go** fresh issues #444–#449 mostly paired with PRs (#450–#454, #440/#442, #437–#439); repo inactive since 2025-08-24 push → low maintainer responsiveness; #424/#382 are too trivial or already have PR #383.
- **EVerest/EVerest** #1875 references libiso15118 PR #86; **EVerest/libocpp** archived.
- **huggingface/smolagents** recent issues clean-ish (#3633/#3646) but repo covered by osa-t02 and AGENTS/PR assignment gate applies.
- **OWASP/legacy2mcp** #76 etc.: maintainer "one-claim rule" assignment gate and design-note requirement before code.
- **platformio/platformio-core**, **RT-Thread/packages**, **EVerest/EVerest**: cancelled tasks t07/t06/t09 not re-proposed (non-transient reasons).
