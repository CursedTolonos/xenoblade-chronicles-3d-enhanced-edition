@ Xenoblade Chronicles 3D (EUR) - lead the way to the tracked quest, the way the game leads to the main story.
@
@ CMenuSymbolMark (0x1ff5e4, about once a second) lets a 3D arrow at the top of the screen point to the story's next
@ destination, with the distance beside it. While a quest is tracked (see quest_tracking.s) and it has a target on
@ this map, the arrow shows the way there and the target gets the usual "!" from any distance (without tracking the
@ game shows it within 30). Otherwise the story keeps the arrow.
@ The arrow sat close to the top edge: tools/build_code.py moves it 16 pixels down and makes it 1.4 times as big,
@ this routine does the same for the number.
@ There it would lie over the name of an enemy: the game hides the arrow in battle, arrow_rule (each frame) also while
@ the leader has an enemy selected.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ TRACK_ICON,    7           @ as a label: only writes the distance
    .equ QUEST_ICON,    9

    .section .hook7, "ax"           @ 0x2001cc: call of the story's routine
    bl    quest_pointer

    .section .hook64, "ax"          @ 0x42539c: call of battle(), whose list of fighters decides
    bl    arrow_rule

    .section .pointer, "ax"
quest_pointer:                      @ (CMenuSymbolMark); its labels are 32 bytes each from +108, used ones counted at +621
    push  {r4, r5, r6, r7, lr}
    sub   sp, sp, #28
    mov   r4, r0
    ldr   r0, [r4, #0x8a8]
    cmp   r0, #0
    ldrne r0, [r0, #0x68]           @ layout mf70_cf10_dst
    cmpne r0, #0
    beq   2f
    ldr   r0, [r0, #0x10]           @ its root pane, then the only child: move and scale the number
    ldr   r0, [r0, #0x14]
    ldr   r1, =0xc2880000           @ -68: 181 * 1.2 - 68 = 149 of 228
    str   r1, [r0, #0x2c]
    ldr   r1, =0x3f733333           @ 0.95, was 0.79
    str   r1, [r0, #0x40]
    ldr   r1, =0x3f99999a           @ 1.2, was 1
    str   r1, [r0, #0x44]
2:  bl    tracked_target
    cmp   r0, #0
    beq   8f
    add   r0, sp, #8
    vstmia r0, {s0, s1, s2, s3}     @ position, distance squared
    mov   r6, #0                    @ r6 = 1: the label follows a person, r7 = where the head is
    mov   r7, #0
    movs  r5, r1
    mvneq r0, #0
    beq   1f
    mov   r0, r5
    mov   r1, #100
    ldr   r2, [r0]
    ldr   r2, [r2, #0x128]
    blx   r2
    mov   r7, r0
    mov   r6, #1
    ldr   r0, [r5, #0x7c]
1:  str   r0, [r4, #0x70]           @ the first label belongs to this person, so no second one for the same quest
    str   r6, [sp]
    mov   r0, #0
    str   r0, [sp, #4]
    mov   r3, r7
    add   r2, sp, #8
    mov   r1, #TRACK_ICON
    mov   r0, r4
    bl    add_label
    cmp   r5, #0                    @ close to a place without a person the game has its own label
    ldreq r0, [sp, #20]
    ldreq r1, =0x44610000           @ 30 * 30
    cmpeq r0, r1
    mov   r3, r7
    add   r2, sp, #8
    mov   r1, #QUEST_ICON
    mov   r0, r4
    blhs  add_label
    ldr   r0, [r4, #0x8a8]
    cmp   r0, #0
    beq   9f
    add   r1, sp, #8
    bl    3f
    b     9f
8:  mov   r0, r4
    bl    story_pointer
9:  add   sp, sp, #28
    pop   {r4, r5, r6, r7, pc}
3:  push  {r4, r5, r6, lr}          @ as 0x2c4224 does, but also while a story quest with its own markers is open
    mov   r4, r0
    add   r5, r4, #88
    ldm   r1, {r0, r2, r3}
    stm   r5, {r0, r2, r3}
    mov   r0, #1
    strb  r0, [r4, #0x64]
    b     show_pointer

    .section .arrowrule, "ax"
arrow_rule:
    push  {r4, lr}
    mov   r0, #0
    bl    get_player
    cmp   r0, #0
    beq   1f
    ldr   r1, [r0]
    ldr   r1, [r1, #0x44]           @ whom the leader has selected
    blx   r1
    cmp   r0, #0
    beq   1f
    bl    find_object
    bl    fighter                   @ people do not fight: their names are elsewhere
    cmp   r0, #0
    pop   {r4, lr}
    beq   battle
    b     no_arrow
1:  pop   {r4, lr}
    b     battle
