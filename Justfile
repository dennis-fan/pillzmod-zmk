# pillzmod-zmk task runner. Every recipe runs inside the official ZMK build
# container (zmkfirmware/zmk-build-arm), so local results match CI. In CI we
# are already inside that container, so commands run directly.
#
# Colima only shares $HOME with containers by default: keep the checkout
# under your home directory.

image := "zmkfirmware/zmk-build-arm:4.1"
in_ci := env("CI", "")
prep := "git config --global --add safe.directory '*' && west zephyr-export >/dev/null"
run := if in_ci != "" { "sh -c" } else { "docker run --rm -v " + justfile_directory() + ":/workspace -w /workspace " + image + " sh -c" }

[private]
default:
    @just --list --unsorted

# Fetch ZMK, Zephyr and modules into this directory (first run: a few minutes)
init:
    {{ run }} "git config --global --add safe.directory '*' && test -f config/west.yml && { [ -d .west ] || west init -l config; } && west update --fetch-opt=--filter=tree:0 && west zephyr-export"

# Re-sync after editing config/west.yml
update:
    {{ run }} "{{ prep }}; west update --fetch-opt=--filter=tree:0"

# Build firmware/*.uf2 for build.yaml targets (optionally filtered by artifact name)
build filter="":
    {{ run }} "{{ prep }} && python3 scripts/build.py {{ filter }}"

# Run the ZMK behaviour tests in tests/ (simulated keyboard, no hardware)
test filter="":
    {{ run }} "{{ prep }} && python3 scripts/run_tests.py {{ filter }}"

# Re-record test snapshots after an intentional behaviour change (review the diff!)
test-accept filter="":
    {{ run }} "{{ prep }} && python3 scripts/run_tests.py --accept {{ filter }}"

# Static checks: key positions, matrix vs original, keymap vs original, devicetree of last build
check:
    python3 scripts/check_positions.py
    python3 scripts/draw_layers.py --check
    python3 scripts/check_shield.py
    python3 scripts/check_keymap.py
    python3 scripts/check_essentials.py
    python3 scripts/check_builds.py
    python3 scripts/check_devicetree.py

# Port a Glove80 Layout Editor export into the keymap (no export: regenerate from reference/glove80/).
# Trial (ka2-keymap): the keymap is edited by hand, and this overwrites KA2 edits in the GENERATED block.
port export="":
    python3 scripts/port_glove80.py {{ export }}
    python3 scripts/draw_layers.py

# Redraw docs/layers.html (interactive layer view) from the keymap
layers:
    python3 scripts/draw_layers.py

# Everything CI runs
all: build test check

# Copy a board's firmware to its Nice!Nano: just flash lf|sea|reg (Program + Esc or double-tap reset first)
flash board:
    scripts/flash.sh firmware/pillzmod_pro-nice_nano-studio-{{ board }}.uf2

# Delete build output (keeps the west workspace)
clean:
    /bin/rm -rf .build firmware

# Shell inside the build container
shell:
    docker run --rm -it -v {{ justfile_directory() }}:/workspace -w /workspace {{ image }} bash
