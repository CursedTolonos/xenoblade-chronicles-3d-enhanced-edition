@ Xenoblade Chronicles 3D (EUR) - hold Y while running or swimming to sprint.
@
@ Each frame the game works out how far a body moves (set_velocity). For the party this is then multiplied by a speed
@ that rises while Y is held and falls again afterwards. The running animation gets part of it, as playing speed.
@ Y also trades with people, who are targeted as soon as they are near: that now needs the leader to stand still.
@ Fights, and scenes in which something other than the circle pad steers the leader, stay as they are.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ sprint_vars,   0x6b7a80    @ behind those of big_map.s; all 0 at the start
    .equ EXTRA,         0           @ float, 0 = normal speed ... MOST
    .equ LEGS,          4           @ three floats: the playing speed given to each of the party, 0 = none yet
    .equ MOST,          0x3f800000  @ 1.0 = twice as fast
    .equ STEP,          0x3dcccccd  @ 0.1 each frame
    .equ LEG_SHARE,     0x3ee66666  @ 0.45 of it goes to the animation
    .equ ONE,           0x3f800000
    .equ KEY_Y,         0x01000000
    .equ KEY_ZL,        0x08000000  @ held to move the camera; then Y resets it
    .equ TARGET_HINT,   14          @ rows of MNU_kyeassign
    .equ SPRINT_HINT,   99          @ see build_data.py
    .equ player_stick,  0x4a2614    @ class of the object that steers a body with the circle pad
    .equ STATE,         0x270       @ in a body: 0x20 = in the air, 0x800 = fighting
    .equ PLAY_SPEED,    908
    .equ MOVE_X,        0x3d0
    .equ MOVE_Z,        0x3d8

    .section .hook16, "ax"          @ 0x2fd66c
    bl    sprint

    .section .hook17, "ax"          @ 0x3b79a0: buttons the field may use now
    bl    field_buttons

    .section .hook18, "ax"          @ 0x1e61cc: button hints while nothing is near
    bl    idle_hints

    .section .hook50, "ax"          @ 0x450a18: the pad for the object that steers a body; its last instruction
    b     steering_pad

    .section .steering_pad, "ax"
steering_pad:                       @ r0 = pad, r4 = the object
    mov   r1, r4
    pop   {r4, lr}
    b     auto_pad

    .section .sprint, "ax"
sprint:                             @ (body), also in r4
    push  {r3, r4, r5, r6, r7, lr}
    bl    set_velocity
    mov   r5, #0
1:  mov   r0, r5
    bl    get_player
    cmp   r0, #0
    ldrne r0, [r0, #0xcc]
    cmp   r0, r4
    beq   2f
    add   r5, r5, #1
    cmp   r5, #3
    blo   1b
    pop   {r3, r4, r5, r6, r7, pc}
2:  ldr   r6, =sprint_vars
    ldr   r7, [r4, #STATE]
    cmp   r5, #0
    bne   party_speed
    bl    buttons_held
    mov   r1, r4
    bl    auto_run
    and   r3, r0, #KEY_Y | KEY_ZL
    mov   r0, r4
    bl    steering
    vldr  s0, [r6, #EXTRA]
    ldr   r2, =STEP
    vmov  s1, r2
    cmp   r0, #0
    beq   slower
    tst   r7, #0x20
    bne   party_speed               @ keeps its speed during a jump
    cmp   r3, #KEY_Y
    bne   slower
    vadd.f32 s0, s0, s1
    ldr   r0, =MOST
    vmov  s1, r0
    vcmpe.f32 s0, s1
    vmrs  APSR_nzcv, fpscr
    vmovgt.f32 s0, s1
    b     3f
slower:
    vsub.f32 s0, s0, s1
    vcmpe.f32 s0, #0.0
    vmrs  APSR_nzcv, fpscr
    movlt r0, #0
    vmovlt s0, r0
3:  vstr  s0, [r6, #EXTRA]

party_speed:
    ldr   r0, [r6, #EXTRA]
    ldr   r1, [r4, #PLAY_SPEED]
    ldr   r2, =ONE
    add   r5, r6, r5, lsl #2
    cmp   r1, r2
    bne   4f
    cmp   r0, #0
    popeq {r3, r4, r5, r6, r7, pc}  @ nothing to do
    b     5f
4:  ldr   r3, [r5, #LEGS]
    cmp   r1, r3
    popne {r3, r4, r5, r6, r7, pc}  @ the game itself changed its speed
5:  vmov  s0, r0
    vmov  s1, r1
    vmov  s2, r2
    ldr   r3, =LEG_SHARE
    vmov  s3, r3
    vadd.f32 s4, s2, s0
    vdiv.f32 s4, s4, s1             @ the animation's part is already in it
    tst   r7, #0x20
    vmlaeq.f32 s2, s0, s3
    vstr  s2, [r4, #PLAY_SPEED]
    vstr  s2, [r5, #LEGS]
    vldr  s0, [r4, #MOVE_X]
    vldr  s1, [r4, #MOVE_Z]
    vmul.f32 s0, s0, s4
    vmul.f32 s1, s1, s4
    vstr  s0, [r4, #MOVE_X]
    vstr  s1, [r4, #MOVE_Z]
    pop   {r3, r4, r5, r6, r7, pc}
    .ltorg

    .section .field_buttons, "ax"
field_buttons:                      @ () -> buttons
    push  {r4, lr}
    bl    allowed_buttons
    mov   r4, r0
    mov   r0, #0
    bl    get_player
    cmp   r0, #0
    ldrne r0, [r0, #0xcc]
    cmpne r0, #0
    blne  steering
    cmp   r0, #0
    beq   9f
    bl    buttons_held
    tst   r0, #KEY_ZL
    biceq r4, r4, #KEY_Y
9:  mov   r0, r4
    pop   {r4, pc}

    .section .idle_hints, "ax"
idle_hints:                         @ (panel)
    push  {r1, r2, r3, lr}
    mov   r3, #0
    str   r3, [sp]
    str   r3, [sp, #4]
    str   r3, [sp, #8]
    mov   r1, #TARGET_HINT
    mov   r2, #SPRINT_HINT
    bl    show_hints
    add   sp, sp, #12
    pop   {pc}

buttons_held:                       @ () -> all buttons held down; get_pad only gives those that field_buttons allows
    push  {r4, lr}
    bl    pad_number
    bl    pad_data
    ldr   r0, [r0]
    pop   {r4, pc}

steering:                           @ (body) -> 1 = the circle pad moves it, and there is no fight; keeps r3
    ldr   r1, [r0, #8]
    cmp   r1, #0
    ldrne r2, [r1]
    ldrne r12, =player_stick
    cmpne r2, r12
    bne   9f                        @ not equal, or no object (then the first comparison said equal)
    cmp   r1, #0
    beq   9f
    ldr   r0, [r0, #STATE]
    tst   r0, #0x800
    bne   9f
    ldr   r1, [r1, #20]             @ how far it is pushed
    ldr   r2, =0x3dcccccd           @ the game's own limit, 0.1
    cmp   r1, r2
    movgt r0, #1
    bxgt  lr
9:  mov   r0, #0
    bx    lr
    .ltorg
