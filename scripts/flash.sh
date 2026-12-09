#!/bin/sh
# Copy a .uf2 onto the Nice!Nano's bootloader drive (macOS / Linux).
#
# Put the board in bootloader mode first: Program + Esc on the
# keyboard, or double-tap the reset button. Waits up to 3 minutes for the drive.
set -eu

uf2="${1:?usage: flash.sh firmware/<name>.uf2}"
[ -f "$uf2" ] || { echo "No such file: $uf2 (run 'just build' first)" >&2; exit 1; }

find_drive() {
    for d in /Volumes/NICENANO /media/"${USER:-}"/NICENANO /run/media/"${USER:-}"/NICENANO; do
        [ -d "$d" ] && { echo "$d"; return 0; }
    done
    return 1
}

echo "Waiting for NICENANO drive (Program + Esc, or Program + '-' on older firmware, or double-tap reset)..."
i=0
until drive=$(find_drive); do
    i=$((i + 1))
    [ "$i" -gt 180 ] && { echo "Timed out after 3 minutes - no NICENANO drive appeared." >&2; exit 1; }
    sleep 1
done
sleep 1

echo "Flashing $uf2 -> $drive"
# The bootloader ejects the drive as soon as the image is written, so cp can
# report an error on the final metadata write; success is the drive vanishing.
/bin/cp -X "$uf2" "$drive/" 2>/dev/null || true

i=0
while [ -d "$drive" ]; do
    i=$((i + 1))
    [ "$i" -gt 15 ] && { echo "Drive still mounted after 15 s - flash may have failed." >&2; exit 1; }
    sleep 1
done
echo "Done: the board rebooted into the new firmware."
