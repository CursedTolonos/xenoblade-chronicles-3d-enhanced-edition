@ Xenoblade Chronicles 3D (EUR) - Casual Mode and Expert Mode: where difficulty.c ties into the game.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ settings,      0x57eb54
    .equ CASUAL,        0x26
    .equ held_back,     0x6b7b00    @ see difficulty.c
    .equ highest,       0x6b7b50
    .equ met,           0x6b7b70
    .equ FLAGS,         0x3fb0      @ of a fighter; bit 1 = belongs to the party

    .section .hook24, "ax"          @ the Options menu
    b     menu_value
    .section .hook25, "ax"
    b     menu_up
    .section .hook26, "ax"
    b     menu_down
    .section .hook27, "ax"
    b     menu_left
    .section .hook28, "ax"
    b     menu_changed
    .section .hook29, "ax"
    b     menu_right
    .section .hook30, "ax"
    b     menu_draw
    .section .hook31, "ax"
    bl    menu_open_bar
    .section .hook32, "ax"
    bl    menu_apply
    .section .hook33, "ax"
    bl    menu_defaults
    .section .hook34, "ax"          @ 0x2858f4: the damage of a hit, both as foreseen and when it lands
    bl    casual_damage
    .section .hook35, "ax"          @ EXP for a quest, an achievement, a landmark
    bl    add_exp
    .section .hook36, "ax"
    bl    add_exp
    .section .hook37, "ax"
    bl    add_exp
    .section .hook45, "ax"          @ 0x24db18: the numbers for a gain
    bl    gain
    .section .hook38, "ax"          @ 0x34ef24: saving a character
    bl    save_one
    .section .hook39, "ax"          @ 0x350490 and 0x350d84: loading a character (two kinds of saves)
    bl    load_one
    .section .hook40, "ax"
    bl    load_one
    .section .hook41, "ax"          @ 0x34a328: a new game
    bl    new_party

    .section .hook42, "ax"          @ 0x2dd4b0 and 0x24dae4: the affinity coin for a new level
    bl    coin
    .section .hook43, "ax"
    bl    level_coin

    .section .text.coin, "ax"
coin:                               @ r8 = the character's data, r1 = 1
    mov   r0, r8
    b     level_coin

    .section .text.casual, "ax"
casual_damage:                      @ s0 = damage, r4 = the hit, r5 = target, r8 = attacker; r1-r3, s1, s2 are free
    ldr   r1, =settings
    ldrb  r1, [r1, #CASUAL]
    cmp   r1, #0
    beq   9f
    ldr   r3, =FLAGS
    ldr   r1, [r8, r3]
    ldr   r2, [r5, r3]
    eor   r2, r1, r2
    tst   r2, #2
    beq   9f                        @ both on the same side
    tst   r1, #2
    vldrne s1, DEALT
    vldreq s1, TAKEN
    vmul.f32 s1, s0, s1
    vldr  s2, LEAST
    vcmpe.f32 s1, s2
    vmrs  APSR_nzcv, fpscr
    vmovge.f32 s0, s1               @ below 1 it stays as it was: a hit still counts, none stays none
9:  vstr  s0, [r4, #92]
    bx    lr
DEALT: .float 1.5                   @ Casual Mode: damage by the party
TAKEN: .float 0.5                   @ and to the party
LEAST: .float 1.0
    .ltorg

    .section .text.save, "ax"
save_one:                           @ r0 = 64 bytes to clear at +705 of what is saved, r6 = the character
    mov   r2, r6
    b     save_held_back

    .section .text.load, "ax"
load_one:                           @ r4 = what was saved, r6 = the character; r0, r2, r3 are free
    ldr   r2, =held_back
    ldr   r3, [r4, #708]
    str   r3, [r2, r6, lsl #2]
    ldrb  r0, [r4, #712]
    ldr   r2, =highest
    strb  r0, [r2, r6]
    cmp   r6, #1                    @ in Shulk's: the named monsters met
    bne   9f
    ldr   r2, =met
    mov   r3, #28
1:  add   r0, r4, #716
    ldr   r0, [r0, r3]
    str   r0, [r2, r3]
    subs  r3, r3, #4
    bpl   1b
9:  push  {r12, lr}
    bl    look_load                 @ the look (look.s)
    pop   {r12, lr}
    ldrb  r0, [r4, #704]
    bx    lr
    .ltorg
