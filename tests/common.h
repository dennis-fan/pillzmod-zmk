/*
 * Shared helpers for tests. Every test #includes the real keymap, then
 * replaces the mock kscan with one that has one row and 89 columns, so
 * "column" == keymap position and tests can press keys by POS_* name:
 *
 *     PRESS(POS_F, 10)     press F,   then wait 10 ms
 *     RELEASE(POS_F, 300)  release F, then wait 300 ms
 *     TAP(POS_F, 50)       press, 10 ms, release, then wait 50 ms
 *
 * (Not DN/UP: UP is ZMK's up-arrow keycode and the keymap uses it.)
 */
#pragma once

#include <dt-bindings/zmk/kscan_mock.h>
#include "../config/kinesis_positions.h"

#define PRESS(pos, ms) ZMK_MOCK_PRESS(0, pos, ms)
#define RELEASE(pos, ms) ZMK_MOCK_RELEASE(0, pos, ms)
#define TAP(pos, ms) PRESS(pos, 10) RELEASE(pos, ms)

#define KINESIS_MOCK_KSCAN(...)                                                \
    &kscan {                                                                   \
        rows = <1>;                                                            \
        columns = <KINESIS_KEY_COUNT>;                                         \
        events = <__VA_ARGS__>;                                                \
    };
