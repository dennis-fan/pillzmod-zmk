# CLAUDE.md

Guide for agents working in this repo. Read this first; `README.md` is the
user-facing doc, `docs/TODO.md` is the backlog.

## What this is

ZMK firmware for three **Kinesis Advantage2** keyboards fitted with a
**Pillz Mod Pro** PCB and a **Nice!Nano v2** (nRF52840, Bluetooth), on upstream
ZMK `main` (Zephyr 4.1). The keymap is the owner's **Glove80 layout**
(TailorKey v4.2m, macOS), ported key by key to the KA2 by a script.

| Board | Build / firmware | Bluetooth name |
|---|---|---|
| LF | `pillzmod_pro-nice_nano-studio-lf` | `KA2-ZMK__LF` |
| SEA | `pillzmod_pro-nice_nano-studio-sea` | `KA2-ZMK__SEA` |
| REG | `pillzmod_pro-nice_nano-studio-reg` | `KA2-ZMK__REG` |

The three builds are identical except `CONFIG_ZMK_KEYBOARD_NAME` (set via
`cmake-args` in `build.yaml`, max 16 chars). All share USB VID:PID
`0x1D50:0x615E`.

## Toolchain

Everything runs in the `zmkfirmware/zmk-build-arm:4.1` container through
`just`; CI uses the same image. On the owner's Mac that means Colima.

- `colima start` after a reboot (Docker isn't running otherwise).
- `just init` once, to fetch ZMK/Zephyr into the repo (gitignored).
- The checks and the two generators are plain Python 3 (stdlib only) and run
  on the host.

| Command | Does |
|---|---|
| `just build [filter]` | Build `build.yaml` targets → `firmware/*.uf2` (~30 s each) |
| `just test [filter]` | ZMK behaviour tests on a simulated keyboard (`tests/`) |
| `just test-accept [filter]` | Re-record snapshots. **Review the diff first** |
| `just check` | All static checks, including the two drift checks below |
| `just all` | build + test + check (what CI runs) |
| `just port [export.keymap]` | Port a Glove80 export into the keymap, then redraw the layer page |
| `just layers` | Redraw `docs/layers.html` from the keymap |
| `just flash lf\|sea\|reg` | Wait for the `NICENANO` drive and copy that board's firmware |

### Known failures and their fixes

These have all happened. Apply the fix directly; don't investigate first.

| Symptom | Cause | Fix |
|---|---|---|
| `failed to connect to the docker API at unix:///…/.colima/default/docker.sock` | Colima isn't running (e.g. after a reboot) | `colima start`, then rerun |
| `just build`: `CMake Error at /workspace/zephyr/cmake/modules/shields.cmake:134` (shield e.g. `raw_hid_adapter` not found), and `just test` reports `0/N test cases passed` | `config/west.yml` changed (usually after a `git pull`) but the local workspace still has the old modules | `just update`, then rerun build and test |
| `just check`: `draw_layers: docs/layers.html is out of date` | The keymap changed but the layer page wasn't redrawn | `just layers`, and commit `docs/layers.html` along with the keymap |

After any `git pull`, run `just update` before building if `config/west.yml`
is in the diff (`git diff --stat HEAD@{1} -- config/west.yml`).

## How the keymap is built

> **Trial on branch `ka2-keymap`:** `config/pillzmod_pro.keymap` is the
> source and is edited by hand, GENERATED block included, so the keymap can
> be tuned to how the KA2 feels. `port_glove80.py --check` is off in
> `just check` and CI. `just port` still works, but it overwrites KA2 edits
> in the block. `check_keymap.py` also requires 89 bindings on every layer.
> If the trial is dropped, the fallback is to keep the port and apply
> KA2 changes as overrides on top (not built yet). The description below is
> the port flow on `main`.

`config/pillzmod_pro.keymap` has two parts:

1. **GENERATED block**: everything between `/* BEGIN GENERATED` and
   `/* END GENERATED */`, written by `scripts/port_glove80.py` from
   `reference/glove80/glove80.keymap`. It holds the `LAYER_*` defines, the
   behaviours/macros the layers use (copied from the export), the combos and
   the ported layers. **Never edit it by hand**: change the export or the
   script, then `just port`. `port_glove80.py --check` fails if it drifts.
2. **Hand-written KA2-only parts**: the Keypad layer (`device_layer`), the
   System layer (`system_layer`, hold Program), the Nav layer (`nav_layer`,
   hold Enter), soft-off.
   `scripts/check_keymap.py` checks these, plus the base layer's function
   row and pedals, against dcpedit's stock keymap; every deliberate
   difference is listed in its `INTENTIONAL` dict.

Layer order: the ported Glove80 layers (0 HRM_macOS … 6 Mouse), then
7 Keypad, 8 System, 9 Nav (hold Enter: ⌘1–9 on U I O / J K L / M , . and
⌃← / ⌃→ on the Up / Down positions). Nav is a KA2 addition with no stock or
Glove80 counterpart; `check_keymap.py` lists it in `NEW`.

### The key map (Glove80 G0–G79 → KA2 K0–K88)

- **G numbers** are Glove80 ZMK positions, **K numbers** are this repo's
  positions (`config/kinesis_positions.h`, drawn in `docs/positions.png`).
- The map lives in `MAP` in `scripts/port_glove80.py` **and** in the tables
  of `docs/glove80-to-ka2.md`. The script refuses to run if they disagree,
  so change both together. `docs/glove80-to-ka2.html` draws it as arrows.
- Not ported: Glove80 function row G0–G9 (except the Lower layer's media keys,
  which go onto K1–K5 / K9–K13 in that layer only), Magic key G64, PgDn G79,
  the Magic layer. KA2-only keys K0–K17 and the pedals K86–K88 keep their stock
  bindings on the base layer and are `&trans` on the other ported layers.
- Home-row mods use the export's per-finger timing. Their
  `hold-trigger-key-positions` are translated through the map, plus the pedals.
- Program + T / Program + H (System layer) replace the Magic layer's
  Typing/HRM switch.

### Re-porting a new export

```sh
just port ~/Downloads/<export>.keymap   # copies it to reference/glove80/, regenerates, redraws
git diff config/pillzmod_pro.keymap     # review; the block header lists every dropped binding
just all                                # build + tests + checks
```

- The script **fails loudly** instead of dropping things silently. It fails on an
  unknown behaviour, a binding that refers to a layer that isn't ported, a layer
  that doesn't have 80 keys, or a map that disagrees with the docs.
  Behaviours defined in the export are copied automatically. ZMK built-ins are
  listed in `BUILTIN`, so add one there if a new export uses another built-in.
- Rules are constants at the top of the script: `SKIP_LAYERS`,
  `KA2_ONLY_BASE`, `FN_EXTRA`, `EXTRA_TRIGGERS`, `BUILTIN`.
- If the export **adds, removes or reorders layers**, also update the
  hard-coded layer numbers in `scripts/check_keymap.py` (`&tog 7`, `&mo 8`,
  `&to 1`, `&to 0`) and re-accept test snapshots that print layer numbers
  (see `docs/TODO.md`; making these derived is on the list).
- If home-row timing changes, the `hrm-*` test snapshots change. Check the
  new decisions make sense before `just test-accept`.

## Layer visualizer

`scripts/draw_layers.py` → `docs/layers.html`: one self-contained page
(no network) showing every layer on the real key shapes, from the shield's
physical layout. It shows tap legends, coloured hold labels (⌃ green,
⌥ blue, ⌘ pink, ⇧ yellow, layers green), base-layer fall-through on `&trans`,
the keys that reach each layer, and per-layer combos. Bindings are turned into
legends in `describe()`, which knows the TailorKey behaviour names. Anything
unknown is shown as raw binding text, so extend `describe()` when a new
behaviour appears. `draw_layers.py --check` fails if the page is stale.

To eyeball it without a browser tool:
`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=out.png --window-size=1500,1050 "file://$PWD/docs/layers.html#Cursor"`

## Checks and tests

- `check_positions.py`: every position 0–88 named and in one hand group;
  thumb/pedal shape names match the physical layout.
- `port_glove80.py --check` / `draw_layers.py --check`: generated files
  match their sources.
- `check_shield.py`: matrix/pins/74HC595/LEDs identical to dcpedit's shield.
- `check_keymap.py`: KA2-only keys vs stock (see above).
- `check_essentials.py`: **recovery keys must always be reachable** from
  the base layer: `&bootloader`, `&bt BT_SEL 0`–`3` (profiles 1–4) and
  `&bt BT_CLR` / `BT_CLR_ALL`. It follows the layer graph (hold/toggle/switch
  keys, including custom hold-taps and tap-dances), and a binding on the same
  key you hold to reach its layer doesn't count. Combos count if they're active
  on the base layer; Studio doesn't count. Today they're all on the System
  layer (hold Program): `-` bootloader, 1–4 profiles, 6 clear, 7 clear all
  (and Esc unlocks Studio). Never remove or bury these: the
  reset button is hard to reach, so a keymap without them can only be
  recovered by opening the case.
- `check_builds.py`: the LF/SEA/REG builds in `build.yaml` are identical
  except the keyboard name (all carry KeyPeek's Raw HID), so features never
  drift between boards.
- `check_devicetree.py`: generated devicetree of the last build (run after
  `just build`); keyboard name ≤ 16 chars.
- `tests/<case>/`: `native_sim.keymap` includes the real keymap and presses
  keys by `POS_*` name (`tests/common.h`); output is compared to
  `keycode_events.snapshot`. `hrm-*` cover home-row mods, `port-*` cover the
  port (Space/Cursor, Program+T/H, combos, Lower media keys, Gaming toggle).
  Test builds pass `-DCONFIG_ZMK_POINTING=y` (`scripts/run_tests.py`) for the
  Mouse layer.

## Flashing (owner's preferences)

- Flash **LF first**, use it, then SEA and REG.
- Enter the bootloader with **Program + `-`**. The reset button is inside the
  case and hard to reach. **Avoid `settings_reset`**: it has no keymap, so
  leaving it needs the reset button. To clear ZMK Studio keymap edits, use
  Program + Esc → Studio → *Restore Stock Settings* instead.
- Flashing normal firmware keeps the Bluetooth pairing, so there's usually no
  need to re-pair. **Exception:** if the flash changes the HID descriptor
  (e.g. adding KeyPeek's Raw HID), macOS keeps the old one cached; forget the
  device on the Mac, Program + 6 on that profile, and pair again. KeyPeek
  says "re-pair the keyboard to refresh the HID descriptor" when this happens.

## Hardware facts and gotchas

- Matrix columns go through a 74HC595 shift register powered from the
  Nice!Nano's switched VCC (`EXT_POWER`). ZMK cuts that VCC on power-down,
  so today only the reset button wakes from soft-off, and idle deep sleep is
  off. A firmware-only fix probably exists (keep `EXT_POWER` on as a
  wakeup source; see the README note), but it's **descoped**: the battery
  gain was judged not worth it. **Don't enable sleep**: a failed wake
  can only be recovered with the reset button, which is inside the case.
- The piezo (BZ1) and keypad LED have no Nice!Nano pin. The three lock LEDs use
  P1.01/P1.02/P1.07. Pedals are matrix keys (rows 0–2), not extra pins. Details
  are in the README.
- **macOS + Karabiner-Elements:** another keyboard repeating characters while
  a ZMK board is connected comes from Karabiner's caps-lock LED writes to the
  board. The fix is *Manipulate caps lock LED* off for `0x1D50:0x615E` (README →
  Troubleshooting).
- **Saved settings beat flashed firmware.** Anything saved on the board
  survives a flash and is loaded at boot on top of it:
  - **Bluetooth name:** ZMK's default dynamic name loads a saved name over the
    compiled one, so LF once kept advertising `KA2-ZMK__REG`. Fixed with
    `CONFIG_BT_DEVICE_NAME_DYNAMIC=n` (2026-12-07). KeyPeek over Bluetooth
    worked after that (it used to freeze the board).
  - **Studio keymap edits:** pressing Save in Studio stores changed keys that
    hide the flashed versions. Studio forces this storage on and the owner
    keeps Studio, so try edits in Studio without saving and put the keepers
    in the repo. If a flashed change doesn't show up, use *Restore Stock
    Settings*.
- **Program + any other row-13 key is masked:** F1, F4, F7, F10, PrtSc share
  matrix row 13 with Program. The function-row switches evidently have no diodes, and
  the 74HC595 never lets a column float, so while Program is held those keys
  never reach the firmware. That's why Bluetooth moved from Program +
  F1–F4/F9/F10 to Program + 1–4/6/7. It's confirmed by a USB
  debug log, and the firmware can't fix it. Don't put System-layer bindings
  on row 13 (`check_essentials.py` can't tell yet). Hardware options are in
  `docs/TODO.md`. To debug a
  key at the matrix level, build with `-S zmk-usb-logging
  -DCONFIG_ZMK_LOG_LEVEL_DBG=y` (drop the Studio snippet; both use USB serial)
  and read `/dev/cu.usbmodem*`.
- `scripts/flash.sh` copies with `cp -X` and treats the drive ejecting as
  success.

## Where things are

```
config/pillzmod_pro.keymap    GENERATED Glove80 port + hand-written KA2 layers
config/pillzmod_pro.conf      Studio, soft-off, mouse keys (CONFIG_ZMK_POINTING)
config/kinesis_positions.h    POS_* names (stock legends + thumb/pedal shape names)
build.yaml                    build matrix (3 named boards + settings_reset)
module/                       the pillzmod_pro shield (Zephyr module)
reference/dcpedit/            stock shield + keymap (baseline for checks)
reference/glove80/            the Glove80 export the layers are ported from
scripts/                      port_glove80, draw_layers, checks, run_tests, build, flash
docs/glove80-to-ka2.md/.html  the G→K map and port decisions
docs/layers.html              generated layer visualizer
docs/TODO.md                  backlog and future enhancements
docs/PLAN.md, TESTING.md      original port plan (historical) and hardware checklist
```
