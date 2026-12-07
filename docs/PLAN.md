# Port plan

> **Historical.** This is the plan for the original port to ZMK `main`. Since
> 2026-12-07 the keymap is the owner's Glove80 layout, ported by
> `scripts/port_glove80.py`; urob's timeless home-row mods (step 3) were
> replaced by TailorKey's. Current state: `CLAUDE.md`; backlog: `docs/TODO.md`.

> **Status (2026-12-04)**
>
> | Step | State |
> |---|---|
> | 0 Record current behaviour | Automated baseline done (`reference/dcpedit`, `check_keymap`). Hardware notes: **to do** (docs/TESTING.md). |
> | 1 Move shield to ZMK main | **Done.** Builds for `nice_nano//zmk`. `pro_micro_spi` risk resolved: still `&spi1`, same pins. |
> | 2 Local Docker build | **Done.** `just` + Colima/Docker. CI runs the same container. |
> | 3 Timeless home-row mods | **Done.** 8 behaviour tests, incl. one verified to fail without trigger positions. Typing test on hardware: **to do**. |
> | 4 Soft-off | **Done**, reset-button wake only (595 columns block key wake). Idle sleep left off. |
> | 5 Studio / GUI | **Done** in firmware (`display-name`s). Hardware Studio checks: **to do**. |
>
> Deviations from the plan below: the shield module lives in `module/` (the
> repo root is a west workspace whose Zephyr checkout would collide with
> `zephyr/module.yml`); Zephyr module allowlist needs `nanopb` for Studio; no
> optional urob modules added yet.

# Pillz Mod Pro → latest ZMK + timeless home row mods

Plan for porting the Pillz Mod Pro (Nice!Nano) ZMK firmware from dcpedit's fork to upstream ZMK `main`, adding urob's timeless home row mods, a local Docker build, soft-off, and an offline GUI editor. Includes the tests that gate each step.

_Researched 2026-12-04._

## Current state vs target

| | Today | Target |
|---|---|---|
| ZMK | dcpedit fork `pillzmod` branch: 8 commits ahead / 344 behind, Zephyr 3.5 | ZMK `main` (last commit 2026-11-28), Zephyr 4.1. Latest tag `v0.3.0` (Aug 2025) is stale; urob also tracks `main`. |
| Board | `nice_nano_v2` | `nice_nano//zmk` (hardware model v2 naming; extends upstream Zephyr `nice_nano`) |
| Shield | Lives inside the fork | Out-of-tree module in its own `zmk-config` repo |

Key finding: the fork's 8 commits **only add shield folders** (`pillzmod`, `pillzmod_pro`, `shift`), with no ZMK core changes. So the port is moving files, not rebasing.

Verified still present on ZMK `main`:
- `zmk,gpio-595` driver (`app/module/drivers/gpio/gpio_595.c`)
- `zmk_hid_indicators_get_current_profile()` (used by `leds.c`)
- `studio-rpc-usb-uart` snippet

Unverified: whether the `&pro_micro_spi` label still exists now that the Nice!Nano board definition comes from upstream Zephyr. **This is the main port risk.**

Source files: https://github.com/dcpedit/zmk/tree/pillzmod/app/boards/shields/pillzmod_pro

---

## Step 0: Record the current behavior (before changing anything)

- Export each layer (base, device/numpad, system) of the current keymap to YAML with keymap-drawer and commit it as the expected result.
- On the current firmware, press every key in a key tester, including Program-layer combos and the 3 pedals, and record the output per position.
- Record lock LED behavior (Caps/Num/Scroll) and Bluetooth behavior (pair, profiles 1–4, reconnect after sleep).

## Step 1: Move the shield into its own repo

New repo `zmk-config-pillzmod`, structured like [urob/zmk-config](https://github.com/urob/zmk-config):

```
config/
  west.yml               # pins ZMK main + zmk-helpers (+ optional modules)
  pillzmod_pro.keymap    # source of truth
  pillzmod_pro.conf
boards/shields/pillzmod_pro/   # copied from dcpedit fork
  Kconfig.shield, Kconfig.defconfig, pillzmod_pro.overlay,
  pillzmod_pro-layouts.dtsi, pillzmod_pro.zmk.yml, leds.c, CMakeLists.txt
zephyr/module.yml        # board_root: . so ZMK finds the shield
build.yaml               # board: nice_nano//zmk, shield: pillzmod_pro, snippet: studio-rpc-usb-uart
```

Changes for Zephyr 4.1:
- Check `&pro_micro_spi` (used for the 74HC595 column shifter). If it's gone, target `&spi1` directly with a pinctrl block.
- Check that `leds.c` still compiles (`SYS_INIT` signature, `gpio-leds` lookup).
- Milestone: stock keymap, every key, lock LEDs and Studio working **before** adding home row mods.

### Tests
| Test | Type | Passes when |
|---|---|---|
| Build matrix: shield with and without Studio | Automated (CI) | Both build, with no warnings about missing devicetree labels |
| Devicetree check on the generated `zephyr.dts` / `.config` | Automated script | `595@0` is enabled on SPI, chip-select is pro_micro pin 10, 15 row pins, 7 shifter columns, LED aliases on `gpio1` pins 1/2/7 |
| Matrix-to-key table compared with dcpedit's original | Automated diff | Identical apart from formatting |
| Keymap compared with the Step 0 YAML | Automated diff | Matches |
| Every key and pedal | Hardware | Same output as Step 0; no dead or doubled keys (doubles point to 595 timing) |
| Lock LEDs over USB and Bluetooth | Hardware | Correct LED lights; state follows the active Bluetooth profile |
| Studio connects, Program+Esc unlocks | Hardware | Layout renders with correct key positions |
| Bluetooth pair, switch profiles, clear | Hardware | Matches Step 0 |

## Step 2: Local Docker build

```bash
docker run --rm -it -v "$PWD":/workspace -w /workspace zmkfirmware/zmk-dev-arm:4.1 bash
west init -l config && west update && west zephyr-export
west build -s zmk/app -d build -b nice_nano//zmk -S studio-rpc-usb-uart -- \
  -DSHIELD=pillzmod_pro -DZMK_CONFIG=$PWD/config -DZMK_EXTRA_MODULES=$PWD
```

- Reuse urob's Zephyr module allowlist from his `west.yml` to skip several GB of unused modules.
- Wrap in a `justfile`: `just build`, `just flash` (waits for the `NICENANO` drive, then copies the `.uf2`), `just test`.
- Run the same `build.yaml` in GitHub Actions.
- Prerequisite: install Docker (OrbStack or Docker Desktop). It isn't installed on this Mac yet.

### Tests
| Test | Passes when |
|---|---|
| A fresh clone builds with `just build` | Works from an empty workspace, which proves the `west.yml` pins are complete |
| Local build matches the CI build | Same `.uf2` (or at least the same size and ZMK commit) |
| `just flash` | Copies the file and confirms the drive ejected; fails clearly after 3 minutes with no drive |
| Second build | Under a minute, which shows the download cache works |

## Step 3: Timeless home row mods

- Add [urob/zmk-helpers](https://github.com/urob/zmk-helpers) to `west.yml`, pinned to the same date as ZMK `main`.
- **Write a key-position file for the Kinesis.** This is the hand-written part. Define `KEYS_L`, `KEYS_R` and `THUMBS` for all 89 positions (86 keys + 3 pedals). zmk-helpers has no Kinesis Advantage file.
- Home row mods on A/S/D/F and J/K/L/; using urob's settings: `balanced` flavor, `require-prior-idle-ms` about 150, `hold-trigger-on-release`, a large `tapping-term-ms`, and opposite-hand `hold-trigger-key-positions` (thumbs count as the opposite hand).
- Keep the Program layer as it is: Studio unlock, BT_SEL 0–3, BT_CLR, bootloader.
- Optional urob modules, one at a time: auto-layer, adaptive-key, leader-key, tri-state, unicode.

### Tests: automated ZMK tests (simulated board, timed key presses → expected keystrokes)
| Case | Input | Expected |
|---|---|---|
| Quick tap | `F` down, up after 50ms | `f` |
| Normal hold | `F` held past the tapping term, then `J` | Shift held, then `J` |
| Same-hand roll | `F`↓ `D`↓ `F`↑ `D`↑ fast | `fd`, no mod |
| Cross-hand chord | `F`↓ `J`↓↑ `F`↑ | Shift+J |
| Fast typing (prior-idle) | `E` tap, then `F`↓ within 150ms, then `J` | `efj` |
| Hold-trigger-on-release | `F`↓ + `D`↓ (same hand), then `J` | Shift+Ctrl+J |
| Thumb or pedal as trigger | `F` held + thumb key, or + pedal | Mod applied |
| Program-layer regression | Program + `-` / Esc / F1 | Bootloader / Studio unlock / Bluetooth profile 1 |

Plus:
- **Hand-position file check (script):** every position 0–88 appears exactly once across L/R/thumbs.
- **Typing test (hardware):** about 500 words at normal speed with zero mods firing by mistake; Ctrl/Cmd shortcuts all work.

## Step 4: Soft-off, sleep, extras

- `CONFIG_ZMK_PM_SOFT_OFF=y` and `&soft_off` on the Program layer (for example Program + F12).
- `CONFIG_ZMK_SLEEP=y` with `CONFIG_ZMK_IDLE_SLEEP_TIMEOUT` (for example 900000 = 15 minutes).

### Tests
| Test | Type | Passes when |
|---|---|---|
| `&soft_off` | Hardware | Keyboard disappears from Bluetooth; a key press wakes it and it reconnects to the last profile |
| Power draw while off | Hardware (multimeter in series with the battery) | Microamps (roughly 10–50 µA) while off, versus milliamps while on |
| Idle sleep | Hardware | Disconnects after the timeout; a key press wakes it |
| Battery reporting | Hardware | Percentage shows in the macOS Bluetooth menu and rises while charging |
| Each optional extra | Automated | One ZMK test per behavior, added in the same change |

## Step 5: GUI editor (optional)

| Tool | Offline | Notes |
|---|---|---|
| **ZMK Studio desktop app** | Yes; connects over USB or Bluetooth | **Recommended.** Give the home row mod behaviors a `display-name` so they appear in Studio. |
| [keymap-editor](https://nickcoutsos.github.io/projects/keymap-editor) | Partly (local file, self-hosted) | Doesn't handle the macro-heavy zmk-helpers style. Not recommended. |
| keymap-drawer | Yes (CLI) | Generates a layout image; it can't edit |

Caveat: Studio saves changes **on the keyboard**, not in the `.keymap` file. Make permanent changes in the keymap file. Studio can't edit combos, macros or hold-tap timing.

### Tests
| Test | Passes when |
|---|---|
| Home row mod behaviors appear in Studio by `display-name` | Visible and assignable |
| Remap in Studio, then restart the keyboard | The change persists |
| Studio change vs reflash | Record which one wins and document how to reset settings |
| Desktop app over Bluetooth with Wi-Fi off | Works fully offline |

## CI (GitHub Actions)

On every push: build both versions, run all automated ZMK tests, the devicetree check, the hand-position check and the keymap comparison, and attach the `.uf2` files. **Don't flash a build that fails.** Run the hardware checklist (`TESTING.md`) after each step's first flash.

## Order and risk

1. Move the shield and build the stock keymap on `main`. Highest risk: SPI/595 changes from Zephyr 4.1.
2. Local Docker build and flash commands.
3. Key-position file → home row mods → typing test.
4. Soft-off, sleep, optional extras.
5. Studio `display-name`s and the desktop app.

## References
- ZMK releases: https://github.com/zmkfirmware/zmk/releases
- ZMK blog, Zephyr 4.1: https://zmk.dev/blog/2025/12/09/zephyr-4-1
- urob/zmk-config: https://github.com/urob/zmk-config (`config/west.yml` pins ZMK `main` as of 2026-11-16)
- urob/zmk-helpers: https://github.com/urob/zmk-helpers
- ZMK Studio docs: https://zmk.dev/docs/features/studio
- Keymap Editor: https://nickcoutsos.github.io/projects/keymap-editor
- Example of the `nice_nano//zmk` rename: https://github.com/rdlu/sofleii/releases
