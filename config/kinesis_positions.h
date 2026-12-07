/*
 * Key-position labels for the Pillz Mod Pro (Kinesis Advantage / Advantage2
 * layout), in keymap order. Names follow the *stock legend printed on the
 * keycap at that position*, not whatever the keymap currently binds there.
 *
 *  ╭──────────────────────────────────────────╮   ╭────────────────────────────────────────────────╮
 *  │ 0 ESC 1 F1 2 F2 3 F3 4 F4 5 F5 6 F6 7 F7 8 F8 │ 9 F9 10 F10 11 F11 12 F12 13 PSCR 14 SLCK 15 PAUS 16 KPAD 17 PROG │
 *  ╰──────────────────────────────────────────╯   ╰────────────────────────────────────────────────╯
 *  ╭───────────────────────────────╮                       ╭───────────────────────────────╮
 *  │ 18 =   19 1  20 2  21 3  22 4  23 5 │                 │ 24 6  25 7  26 8  27 9  28 0  29 -  │
 *  │ 30 TAB 31 Q  32 W  33 E  34 R  35 T │                 │ 36 Y  37 U  38 I  39 O  40 P  41 \  │
 *  │ 42 CAP 43 A  44 S  45 D  46 F  47 G │                 │ 48 H  49 J  50 K  51 L  52 ;  53 '  │
 *  │ 54 SFT 55 Z  56 X  57 C  58 V  59 B │                 │ 60 N  61 M  62 ,  63 .  64 /  65 SFT│
 *  │        66 `  67 INS 68 ←  69 →      │                 │       70 ↑  71 ↓  72 [  73 ]        │
 *  ╰─────────────────────────────────────╯                 ╰─────────────────────────────────────╯
 *                    ╭────────────────╮                 ╭────────────────╮
 *                    │ 74 CTL  75 ALT │                 │ 76 GUI  77 CTL │
 *                    │         78 HOM │                 │ 79 PGU         │
 *                    │ 80 BSP 81 DEL 82 END │     │ 83 PGD 84 ENT 85 SPC │
 *                    ╰──────────────────────╯     ╰──────────────────────╯
 *  Foot pedals (J9 header): 86 PED1  87 PED2  88 PED3
 *
 * KEYS_L / KEYS_R / THUMBS group the keys by hand. (The ported Glove80
 * home-row mods get their hold-trigger-key-positions from the Glove80 export,
 * translated by scripts/port_glove80.py.) scripts/check_positions.py verifies
 * that every position 0..88 is in exactly one group.
 */

#pragma once

/* Function row */
#define POS_ESC   0
#define POS_F1    1
#define POS_F2    2
#define POS_F3    3
#define POS_F4    4
#define POS_F5    5
#define POS_F6    6
#define POS_F7    7
#define POS_F8    8
#define POS_F9    9
#define POS_F10  10
#define POS_F11  11
#define POS_F12  12
#define POS_PSCR 13
#define POS_SLCK 14
#define POS_PAUS 15
#define POS_KPAD 16
#define POS_PROG 17

/* Number row */
#define POS_EQL  18
#define POS_N1   19
#define POS_N2   20
#define POS_N3   21
#define POS_N4   22
#define POS_N5   23
#define POS_N6   24
#define POS_N7   25
#define POS_N8   26
#define POS_N9   27
#define POS_N0   28
#define POS_MINS 29

/* Top alpha row */
#define POS_TAB  30
#define POS_Q    31
#define POS_W    32
#define POS_E    33
#define POS_R    34
#define POS_T    35
#define POS_Y    36
#define POS_U    37
#define POS_I    38
#define POS_O    39
#define POS_P    40
#define POS_BSLS 41

/* Home row */
#define POS_CAPS 42
#define POS_A    43
#define POS_S    44
#define POS_D    45
#define POS_F    46
#define POS_G    47
#define POS_H    48
#define POS_J    49
#define POS_K    50
#define POS_L    51
#define POS_SCLN 52
#define POS_QUOT 53

/* Bottom alpha row */
#define POS_LSFT 54
#define POS_Z    55
#define POS_X    56
#define POS_C    57
#define POS_V    58
#define POS_B    59
#define POS_N    60
#define POS_M    61
#define POS_COMM 62
#define POS_DOT  63
#define POS_SLSH 64
#define POS_RSFT 65

/* Arrow / bracket row */
#define POS_GRV  66
#define POS_INS  67
#define POS_LEFT 68
#define POS_RGHT 69
#define POS_UP   70
#define POS_DOWN 71
#define POS_LBRC 72
#define POS_RBRC 73

/* Thumb clusters */
#define POS_LCTL 74
#define POS_LALT 75
#define POS_RGUI 76
#define POS_RCTL 77
#define POS_HOME 78
#define POS_PGUP 79
#define POS_BSPC 80
#define POS_DEL  81
#define POS_END  82
#define POS_PGDN 83
#define POS_ENT  84
#define POS_SPC  85

/* Thumb clusters by shape, for building layers. Mirror-image on each side:
 *
 *        left thumb (LT_)                    right thumb (RT_)
 *          ╭─────────┬────────╮      ╭────────┬─────────╮
 *          │ TOP_OUT │ TOP_IN │      │ TOP_IN │ TOP_OUT │
 *  ╭───────┼─────────┼────────┤      ├────────┼─────────┼───────╮
 *  │       │         │  MID   │      │  MID   │         │       │
 *  │BIG_OUT│ BIG_IN  ├────────┤      ├────────┤ BIG_IN  │BIG_OUT│
 *  │       │         │  LOW   │      │  LOW   │         │       │
 *  ╰───────┴─────────┴────────╯      ╰────────┴─────────┴───────╯
 *
 * IN = towards the middle of the keyboard, OUT = towards the edge.
 */
#define POS_LT_TOP_OUT POS_LCTL  /* 74 */
#define POS_LT_TOP_IN  POS_LALT  /* 75 */
#define POS_LT_MID     POS_HOME  /* 78 */
#define POS_LT_LOW     POS_END   /* 82 */
#define POS_LT_BIG_OUT POS_BSPC  /* 80 */
#define POS_LT_BIG_IN  POS_DEL   /* 81 */

#define POS_RT_TOP_IN  POS_RGUI  /* 76 */
#define POS_RT_TOP_OUT POS_RCTL  /* 77 */
#define POS_RT_MID     POS_PGUP  /* 79 */
#define POS_RT_LOW     POS_PGDN  /* 83 */
#define POS_RT_BIG_IN  POS_ENT   /* 84 */
#define POS_RT_BIG_OUT POS_SPC   /* 85 */

/* Foot pedals */
#define POS_PED1 86
#define POS_PED2 87
#define POS_PED3 88

/* Pedals, left to right */
#define POS_PED_L POS_PED1  /* 86 */
#define POS_PED_M POS_PED2  /* 87 */
#define POS_PED_R POS_PED3  /* 88 */

#define KINESIS_KEY_COUNT 89

/* Hand groups */
#define KEYS_L                                                                 \
    POS_ESC POS_F1 POS_F2 POS_F3 POS_F4 POS_F5 POS_F6 POS_F7 POS_F8            \
    POS_EQL POS_N1 POS_N2 POS_N3 POS_N4 POS_N5                                 \
    POS_TAB POS_Q POS_W POS_E POS_R POS_T                                      \
    POS_CAPS POS_A POS_S POS_D POS_F POS_G                                     \
    POS_LSFT POS_Z POS_X POS_C POS_V POS_B                                     \
    POS_GRV POS_INS POS_LEFT POS_RGHT

#define KEYS_R                                                                 \
    POS_F9 POS_F10 POS_F11 POS_F12 POS_PSCR POS_SLCK POS_PAUS POS_KPAD POS_PROG \
    POS_N6 POS_N7 POS_N8 POS_N9 POS_N0 POS_MINS                                \
    POS_Y POS_U POS_I POS_O POS_P POS_BSLS                                     \
    POS_H POS_J POS_K POS_L POS_SCLN POS_QUOT                                  \
    POS_N POS_M POS_COMM POS_DOT POS_SLSH POS_RSFT                             \
    POS_UP POS_DOWN POS_LBRC POS_RBRC

/* Thumbs and pedals count as "the other hand" for both sides, so a home-row
 * mod held with either hand resolves to hold when combined with any of them
 * (e.g. hold F + Enter = Ctrl+Enter). */
#define THUMBS_L POS_LCTL POS_LALT POS_HOME POS_BSPC POS_DEL POS_END
#define THUMBS_R POS_RGUI POS_RCTL POS_PGUP POS_PGDN POS_ENT POS_SPC
#define PEDALS   POS_PED1 POS_PED2 POS_PED3
#define THUMBS   THUMBS_L THUMBS_R PEDALS
