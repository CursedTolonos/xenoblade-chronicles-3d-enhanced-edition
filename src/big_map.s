@ Xenoblade Chronicles 3D (EUR) - use the whole bottom screen for the map, and let the stylus move it.
@
@ The game already loads the complete picture of the area; a round mask shows a small part of it. Here the mask is
@ opened, so the map fills the screen behind the button hints and the party (see bottom_screen.s). As on the game's own
@ area map, the parts that nobody has explored yet are dark.
@   drag     look around; the view then stays where it is while the party moves on
@   tap      travel to a landmark, change the time (map_taps.c), or else back to the party
@   + and -  closer or further away; the two buttons below the sun or moon are panes of the clock's layout (mmclock.arc)
@ All positions below are in dots of the map picture; one dot is `rate` units in the world.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ current_map,   0x4c58ac
    .equ stylus,        0x4c1c60    @ u16 x, u16 y, u8 touching; the game itself never uses it

    .equ VARS,          0x6b7800    @ behind the game's own variables, in the last page they use; all 0 at the start
    .equ WAS_DOWN,      1
    .equ MOVED,         2
    .equ AWAY,          3           @ u8, 1 = the view was moved and stays at VIEW_X, VIEW_Z
    .equ LAST,          4           @ u16 x, y
    .equ START,         8
    .equ VIEW_X,        12
    .equ VIEW_Z,        16
    .equ PAN_X,         20          @ from the party to the centre of the view, to the right and down
    .equ PAN_Y,         24
    .equ MAP,           28
    .equ ZOOM,          32          @ s8, step chosen with the buttons: -1 to 2
    .equ SCALE1,        36          @ size of the map now, less 1: glides to the step's size
    .equ INVERSE1,      40          @ 1 / size, less 1
    .equ MORE_COUNT,    48          @ icons that do not fit into the game's own list of 16 or are no quests: icon, x, z
    .equ FOG_ROW,       52          @ row of squares to look at next
@   0 and 56: see GOAL and GOAL_QUEST in map_target_spots.s
    .equ MORE,          0x400       @ up to the end of the page
    .equ key_hints,     0x4c8c00    @ object with the button hints

    .equ RATE,          0x20        @ in the mini-map object
    .equ LAYERS,        0x844       @ 11 panes with the icons
    .equ PICTURE,       0x870
    .equ PARTY,         0x878
    .equ CAMERA,        0x87c

    .section .hook8, "ax"           @ 0x42bc9c: every frame, after the icons
    bl    map_frame
    .section .hook9, "ax"           @ 0x42b758: does the map turn with the camera?
    bl    map_turns
    .section .hook10, "ax"          @ 0x429d48: keep the people and things near the party
    bl    map_objects
    .section .hook11, "ax"          @ 0x429dac: distance at which the story's marker stops at the edge
    bl    edge_distance
    .section .hook12, "ax"          @ 0x428070: the same for quests
    bl    quest_distance
    .section .hook13, "ax"          @ 0x17cadc: the same for landmarks, squared
    bl    land_distance

    .section .hook14, "ax"          @ 0x45b9b0: draw the frame with the clock
    bl    draw_first
    .section .hook15, "ax"          @ 0x45b9d4: draw the map
    bl    draw_second

    .section .hook23, "ax"          @ 0x1e61d0: the game has chosen the button hints of this frame
    bl    hints_chosen

    .section .hook49, "ax"          @ 0x1b5d9c: the area map is about to open, bl 0x20df1c
    bl    map_window

    .section .big_map_draw, "ax"
draw_first:                         @ r0 = layout, r4 = object: +0x68 = frame, +0x94 = map, +0xa3 = map is there
    ldr   r12, [r4, #0x94]          @ the map first, so that the sun or moon stays in front
    cmp   r12, #0
    beq   draw_layout
    ldrb  r12, [r4, #0xa3]
    cmp   r12, #0
    ldrne r0, [r4, #0x94]
    b     draw_layout
draw_second:
    ldr   r12, [r4, #0x68]
    cmp   r12, #0
    movne r0, r12
    b     draw_layout

    .section .big_map_reach, "ax"
map_turns:                          @ never
    mov   r0, #0
    bx    lr
edge_distance:                      @ -> s1; keeps s0
    ldr   r1, =0x447a0000           @ 1000
    vmov  s1, r1
    bx    lr
quest_distance:                     @ -> s2; keeps r0
    ldr   r1, =0x447a0000
    vmov  s2, r1
    bx    lr
land_distance:                      @ -> s0; keeps s1
    ldr   r0, =0x49742400           @ 1000 * 1000
    vmov  s0, r0
    bx    lr
map_objects:                        @ (list, position, 0, s0 = distance); r7 = mini-map object, s24 = 56
    push  {r4, lr}
    sub   sp, sp, #16
    ldr   r3, =VARS
    vldmia r1, {s1, s2, s3}
    vldr  s4, [r3, #PAN_X]
    vldr  s5, [r3, #PAN_Y]
    vldr  s7, [r3, #INVERSE1]
    vldr  s6, [r7, #RATE]
    vmla.f32 s1, s4, s6
    vmla.f32 s3, s5, s6
    mov   r1, sp
    vstmia r1, {s1, s2, s3}
    ldr   r3, =0x436b0000           @ 235
    vmov  s0, r3
    vmul.f32 s0, s0, s6
    vmla.f32 s0, s0, s7
    bl    keep_near
    ldr   r3, =0x447a0000           @ 1000: and all the exits
    vmov  s24, r3
    add   sp, sp, #16
    pop   {r4, pc}

    .section .big_map, "ax"
map_frame:                          @ (mini-map object)
    push  {r4, r5, r6, r7, r8, lr}
    vpush {d8, d9}
    mov   r4, r0
    bl    travel_answer
    ldr   r5, =VARS
    ldr   r0, =current_map
    ldr   r0, [r0]
    ldr   r1, [r5, #MAP]
    cmp   r0, r1
    strne r0, [r5, #MAP]
    movne r0, #0
    strbne r0, [r5, #AWAY]
@ ---- stylus ----
    ldr   r6, =stylus
    ldr   r7, [r6]                  @ x, y
    ldrb  r6, [r6, #4]
    ldrb  r0, [r5, #WAS_DOWN]       @ 2 = on a button
    cmp   r6, #0
    strbeq r6, [r5, #WAS_DOWN]
    beq   2f
    cmp   r0, #1
    bhi   5f
    strb  r6, [r5, #WAS_DOWN]
    beq   1f
    str   r7, [r5, #LAST]
    str   r7, [r5, #START]
    strb  r0, [r5, #MOVED]
    uxth  r1, r7
    lsr   r2, r7, #16
    sub   r2, r2, #42               @ the buttons: x from 288, y from 42 and from 72
    cmp   r1, #288
    blo   5f
    cmp   r2, #60
    bhs   5f
    mov   r1, #2
    strb  r1, [r5, #WAS_DOWN]
    strb  r1, [r5, #MOVED]
    ldrsb r1, [r5, #ZOOM]
    cmp   r2, #30
    addlo r1, r1, #1
    subhs r1, r1, #1
    add   r2, r1, #1
    cmp   r2, #3
    bhi   5f
    strb  r1, [r5, #ZOOM]
    mov   r0, #2
    bl    play_sound
    b     5f
1:  ldrsh r0, [r5, #START]
    ldrsh r1, [r5, #START+2]
    sxth  r2, r7
    asr   r3, r7, #16
    subs  r0, r2, r0
    rsblt r0, r0, #0
    subs  r1, r3, r1
    rsblt r1, r1, #0
    cmp   r0, r1
    movlt r0, r1
    cmp   r0, #5
    ldrb  r0, [r5, #MOVED]
    movge r0, #1
    strb  r0, [r5, #MOVED]
    cmp   r0, #0
    beq   5f
    ldrsh r0, [r5, #LAST]
    ldrsh r1, [r5, #LAST+2]
    str   r7, [r5, #LAST]
    sub   r0, r0, r2
    sub   r1, r1, r3
    vmov  s16, r0
    vmov  s17, r1
    vcvt.f32.s32 s16, s16
    vcvt.f32.s32 s17, s17
    ldrb  r0, [r5, #AWAY]
    cmp   r0, #0
    bne   3f
    bl    party_place
    beq   5f
    vstr  s0, [r5, #VIEW_X]
    vstr  s1, [r5, #VIEW_Z]
    mov   r0, #1
    strb  r0, [r5, #AWAY]
3:  vldr  s2, [r4, #RATE]
    vldr  s3, [r5, #INVERSE1]
    vmla.f32 s2, s2, s3
    ldr   r0, =0x3f968000           @ 1.176 dots per pixel, and 1.086
    vmov  s3, r0
    ldr   r0, =0x3f8b0000
    vmov  s4, r0
    vmul.f32 s16, s16, s3
    vmul.f32 s17, s17, s4
    vldr  s0, [r5, #VIEW_X]
    vldr  s1, [r5, #VIEW_Z]
    vmla.f32 s0, s16, s2
    vmla.f32 s1, s17, s2
    vstr  s0, [r5, #VIEW_X]
    vstr  s1, [r5, #VIEW_Z]
    b     5f
2:  cmp   r0, #0                    @ let go: a tap?
    beq   5f
    ldrb  r0, [r5, #MOVED]
    cmp   r0, #0
    bne   5f
    mov   r0, r4
    ldrh  r1, [r5, #START]
    ldrh  r2, [r5, #START+2]
    bl    map_tapped                @ a landmark, the sun or moon: map_taps.c
    cmp   r0, #0
    bne   5f
    ldrb  r0, [r5, #AWAY]
    cmp   r0, #0
    beq   5f
    mov   r0, #0
    strb  r0, [r5, #AWAY]
    mov   r0, #2
    bl    play_sound
5:
@ ---- how large the map is ----
    ldrsb r0, [r5, #ZOOM]
    adr   r1, sizes+4
    add   r1, r1, r0, lsl #2
    vldr  s1, [r1]
    vldr  s0, [r5, #SCALE1]
    vsub.f32 s1, s1, s0
    mov   r0, #0x3e800000           @ a quarter of the way in each frame
    vmov  s2, r0
    vmla.f32 s0, s1, s2
    vstr  s0, [r5, #SCALE1]
    mov   r0, #0x3f800000
    vmov  s2, r0
    vadd.f32 s18, s0, s2            @ s18 = size, s19 = 1 / size
    vdiv.f32 s19, s2, s18
    vsub.f32 s1, s19, s2
    vstr  s1, [r5, #INVERSE1]
@ ---- where the view is ----
    mov   r0, #0
    vmov  s16, r0
    vmov  s17, r0
    ldrb  r0, [r5, #AWAY]
    cmp   r0, #0
    beq   6f
    bl    party_place
    beq   6f
    vldr  s2, [r5, #VIEW_X]
    vldr  s3, [r5, #VIEW_Z]
    vldr  s4, [r4, #RATE]
    vsub.f32 s2, s2, s0
    vsub.f32 s3, s3, s1
    vdiv.f32 s16, s2, s4
    vdiv.f32 s17, s3, s4
6:  mov   r0, r4
    bl    map_picture               @ sets the part of the picture around the party
    ldr   r6, [r4, #PICTURE]
    cmp   r6, #0
    beq   9f
    mov   r0, r6
    ldr   r1, [r0]
    ldr   r2, [r1, #0x64]
    mov   r1, #0
    blx   r2
    ldr   r7, [r0, #0x40]           @ its two pictures, 28 bytes each: +8 = size; then move x, y, turn, scale x, y of each
    ldr   r1, =0x44200000           @ The game makes the pane as large as the picture of the area. Always 640 x 512 dots
    mov   r2, #0x44000000           @ cover the screen, also when it is far away or the area is small
    str   r1, [r6, #76]
    str   r2, [r6, #80]
    ldrh  r0, [r7, #8]
    vmov  s0, r0
    vcvt.f32.u32 s0, s0
    vmov  s1, r1
    vdiv.f32 s0, s1, s0
    vstr  s0, [r7, #56+12]
    ldrh  r0, [r7, #10]
    vmov  s0, r0
    vcvt.f32.u32 s0, s0
    vmov  s1, r2
    vdiv.f32 s0, s1, s0
    vstr  s0, [r7, #56+16]
    ldrb  r0, [r5, #AWAY]
    cmp   r0, #0
    beq   1f
    ldrh  r0, [r7, #8]
    add   r1, r7, #56
    add   r2, r5, #VIEW_X
    vmov.f32 s1, s16
    bl    move_view
    vmov.f32 s16, s1
    ldrh  r0, [r7, #10]
    add   r1, r7, #60
    add   r2, r5, #VIEW_Z
    vmov.f32 s1, s17
    bl    move_view
    vmov.f32 s17, s1
1:  vstr  s16, [r5, #PAN_X]
    vstr  s17, [r5, #PAN_Y]
@ ---- the mask and the place on the screen ----
    ldr   r8, [r6, #12]             @ nul_all
    ldr   r1, [r7, #56+32]
    mov   r0, #1
    cmp   r1, #0x40000000           @ more than 2: still as the layout file has it
    bls   1f
    mov   r0, #0
    str   r0, [r5, #MORE_COUNT]     @ icons of the map before
    mov   r0, #21
1:  bl    explored_parts
    ldr   r8, [r8, #12]             @ its parent; an animation moves nul_all itself, from the right to its place
    ldr   r1, =0xc0740000           @ -3.81 - 150.69 * size, 39.5 - 83.5 * size: the party is in the middle of the space
    ldr   r2, =0xc316b000           @ above the HP, at every size
    vmov  s0, r1
    vmov  s1, r2
    vmla.f32 s0, s18, s1
    ldr   r1, =0x421e0000
    ldr   r2, =0xc2a70000
    vmov  s2, r1
    vmov  s1, r2
    vmla.f32 s2, s18, s1
    vstr  s0, [r8, #44]
    vstr  s2, [r8, #48]
    ldr   r1, =0x3f4a3d71           @ 0.79
    vmov  s0, r1
    vmul.f32 s0, s0, s18
    vstr  s0, [r8, #68]
    vstr  s18, [r8, #72]
@ ---- icons, the party's arrow and the camera's cone ----
    vneg.f32 s16, s16
    add   r1, r4, #0x840
    add   r1, r1, #LAYERS-0x840
    mov   r2, #11
3:  ldr   r3, [r1], #4
    vstr  s16, [r3, #44]
    vstr  s17, [r3, #48]
    add   r3, r3, #20               @ every icon in it keeps its size on the screen
    ldr   r0, [r3]
4:  cmp   r0, r3
    vstrne s19, [r0, #64]
    vstrne s19, [r0, #68]
    ldrne r0, [r0]
    bne   4b
    subs  r2, r2, #1
    bne   3b
    ldr   r3, [r4, #CAMERA]
    vstr  s16, [r3, #44]
    vstr  s17, [r3, #48]
    vstr  s19, [r3, #68]
    vstr  s19, [r3, #72]
    ldr   r3, [r4, #PARTY]
    vstr  s19, [r3, #68]
    vstr  s19, [r3, #72]
    vldr  s0, [r6, #44]
    vldr  s1, [r6, #48]
    vadd.f32 s0, s0, s16
    vadd.f32 s1, s1, s17
    vstr  s0, [r3, #44]
    vstr  s1, [r3, #48]
    bl    more_icons
    bl    edge_icons
    bl    frame_parts
    bl    hint_lines
9:  vpop  {d8, d9}
    pop   {r4, r5, r6, r7, r8, pc}
move_view:                          @ (size of the picture, its place, VIEW_X or VIEW_Z, s1 = PAN) -> s1: not beyond its edge
    vmov  s2, r0
    vcvt.f32.u32 s2, s2
    vldr  s0, [r1]                  @ place: the party's distance from the middle, in sizes
    vmul.f32 s3, s0, s2
    vadd.f32 s0, s3, s1
    mov   r0, #0x3f000000           @ 0.5
    vmov  s4, r0
    vmul.f32 s4, s4, s2
    vcmpe.f32 s0, s4
    vmrs  APSR_nzcv, fpscr
    vmovgt.f32 s0, s4
    vneg.f32 s4, s4
    vcmpe.f32 s0, s4
    vmrs  APSR_nzcv, fpscr
    vmovlt.f32 s0, s4
    vdiv.f32 s4, s0, s2
    vstr  s4, [r1]
    vsub.f32 s0, s0, s3
    vsub.f32 s3, s0, s1             @ how much too far
    vmov.f32 s1, s0
    vldr  s4, [r4, #RATE]
    vldr  s0, [r2]
    vmla.f32 s0, s3, s4
    vstr  s0, [r2]
    bx    lr
party_place:                        @ -> Z = nobody, s0 = x, s1 = z
    push  {r4, lr}
    mov   r0, #0
    bl    get_player
    cmp   r0, #0
    popeq {r4, pc}
    ldr   r1, [r0]
    ldr   r1, [r1, #0xa8]
    blx   r1
    vldr  s0, [r0]
    vldr  s1, [r0, #8]
    cmp   r0, #0
    pop   {r4, pc}
sizes:
    .float -0.375, 0, 0.6, 1.4      @ less 1
    .ltorg

@ ---- unexplored parts ----
@ The game keeps a bit for each of 24 x 24 squares on each floor; a square is 128/3 dots. The mask is a picture of
@ 64 x 64 texels, 8 x 8 blocks in Z order, 4 bits of light and 4 bits of opacity. Only the opacity counts, and both
@ were the same: the opacity gets 3 x 3 texels for each of 21 x 21 squares.
    .equ map_table,     0x4c57c4
    .equ origin_name,   0x424138    @ "minimap_origin": square with the centre of the world, counted from 1
    .equ FLOOR,         0x39        @ in the mini-map object, like the two:
    .equ MIDDLE_X,      0x1c
    .equ MIDDLE_Y,      0x1e
    .equ DIM,           5

    .section .big_map_fog, "ax"
explored_parts:                     @ (rows to look at); r4 = mini-map object, r5 = VARS, r7 = pictures of the pane
    push  {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub   sp, sp, #28
    str   r0, [sp]
    ldr   r0, =map_table
    ldr   r0, [r0]
    ldr   r1, =origin_name
    ldr   r2, [r5, #MAP]
    and   r2, r2, #255
    bl    get_u16
    subs  r0, r0, #1
    movmi r1, #0                    @ none: the middle of the mask everywhere
    strmi r1, [r7, #56+32]
    strmi r1, [r7, #56+36]
    bmi   9f
    mov   r6, #0
1:  cmp   r0, #24
    subhs r0, r0, #24
    addhs r6, r6, #1
    bhs   1b
    mov   r8, r0                    @ r8 = column, r6 = row of the centre of the world
    ldrsh r0, [r4, #MIDDLE_X]
    ldrh  r1, [r7, #8]
    add   r2, r7, #56
    bl    mask_axis
    sub   r9, r8, r0                @ r9, r10 = first column and row in the mask
    sub   r9, r9, #10
    ldrsh r0, [r4, #MIDDLE_Y]
    ldrh  r1, [r7, #10]
    add   r2, r7, #60
    bl    mask_axis
    sub   r10, r6, r0
    sub   r10, r10, #10
    bl    party_place
    beq   9f
    vldr  s2, [r4, #RATE]
    ldr   r0, =0x3cc00000           @ 3/128
    vmov  s3, r0
    vdiv.f32 s2, s3, s2
    vmul.f32 s0, s0, s2
    vmul.f32 s1, s1, s2
    ldr   r0, =0x42c90000           @ 100.5: round down below 0 too
    vmov  s3, r0
    vadd.f32 s0, s0, s3
    vadd.f32 s1, s1, s3
    vcvt.s32.f32 s0, s0
    vcvt.s32.f32 s1, s1
    vmov  r0, s0
    vmov  r1, s1
    sub   r0, r0, #100
    sub   r1, r1, #100
    add   r8, r8, r0                @ r8, r6 = the party's square
    add   r6, r6, r1
    ldr   r0, [r5, #MAP]
    ldrb  r1, [r4, #FLOOR]
    str   r0, [sp, #4]
    str   r1, [sp, #8]
    str   r5, [sp, #12]
    mov   r0, #0
    str   r0, [sp, #16]             @ something changed
    ldr   r5, [r5, #FOG_ROW]
    bl    mask_texels
    mov   r7, r0
2:  add   r5, r5, #1                @ a row
    cmp   r5, #21
    movhs r5, #0
    mov   r11, #0
3:  add   r0, r9, r11               @ a square: column r0, row r1
    add   r1, r10, r5
    sub   r2, r0, r8
    sub   r3, r1, r6
    add   r2, r2, #1
    add   r3, r3, #1
    cmp   r2, #2                    @ around the party?
    cmpls r3, #2
    movls r4, #15
    bls   4f
    mov   r4, #DIM
    cmp   r0, #24
    cmplo r1, #24
    bhs   4f
    add   r1, r1, r1, lsl #1
    add   r2, r0, r1, lsl #3
    add   r2, r2, #1
    ldrb  r0, [sp, #4]
    ldr   r1, [sp, #8]
    bl    square_explored
    cmp   r0, #0
    movne r4, #15
4:  add   r12, r5, r5, lsl #1       @ its 9 texels: x r3, y r12, stored from the bottom up
    rsb   r12, r12, #63
    mov   r2, #3
    cmp   r5, #20
    moveq r2, #4                    @ the last ones also fill the 64th
5:  add   r3, r11, r11, lsl #1
    str   r2, [sp, #20]
    mov   lr, #3
    cmp   r11, #20
    moveq lr, #4
6:  and   r0, r12, #0x38
    and   r1, r3, #0x38
    lsl   r0, r0, #6
    add   r0, r0, r1, lsl #3
    and   r1, r3, #1
    add   r0, r0, r1
    and   r1, r3, #2
    add   r0, r0, r1, lsl #1
    and   r1, r3, #4
    add   r0, r0, r1, lsl #2
    and   r1, r12, #1
    add   r0, r0, r1, lsl #1
    and   r1, r12, #2
    add   r0, r0, r1, lsl #2
    and   r1, r12, #4
    add   r0, r0, r1, lsl #3
    ldrb  r1, [r7, r0]
    bic   r2, r1, #15
    orr   r2, r2, r4
    cmp   r1, r2
    strbne r2, [r7, r0]
    strne r7, [sp, #16]
    add   r3, r3, #1
    subs  lr, lr, #1
    bne   6b
    ldr   r2, [sp, #20]
    sub   r12, r12, #1
    subs  r2, r2, #1
    bne   5b
    add   r11, r11, #1
    cmp   r11, #21
    blo   3b
    ldr   r0, [sp]
    subs  r0, r0, #1
    str   r0, [sp]
    bgt   2b
    ldr   r0, [sp, #12]
    str   r5, [r0, #FOG_ROW]
    ldr   r0, [sp, #16]             @ the texels, if one changed
    cmp   r0, #0
    movne r1, #0x1000
    blne  to_graphics
9:  add   sp, sp, #28
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, pc}

mask_axis:                          @ (middle, size, place of picture 1) -> r0 = squares to the middle; sets the mask
    vmov  s0, r0
    vmov  s1, r1
    vcvt.f32.s32 s0, s0
    vcvt.f32.s32 s1, s1
    ldr   r1, =0x3a900000           @ 9/8192 = 3/64 of the mask for 128/3 dots
    vmov  s2, r1
    vldr  s3, [r2]
    vnmls.f32 s0, s3, s1            @ s0 = s3 * s1 - s0
    vldr  s3, [r2, #12]
    vmul.f32 s1, s1, s3             @ dots in the pane
    vmul.f32 s1, s1, s2
    vstr  s1, [r2, #32]             @ scale
    vmul.f32 s0, s0, s2
    add   r0, r0, r0, lsl #1
    asr   r0, r0, #7
    vmov  s1, r0
    vcvt.f32.s32 s1, s1
    ldr   r1, =0x3d400000           @ 3/64
    vmov  s2, r1
    vmla.f32 s0, s1, s2
    ldr   r1, =0x3c000000           @ 1/128: 10.5 squares are not quite half the mask
    vmov  s2, r1
    vsub.f32 s0, s0, s2
    vstr  s0, [r2, #20]
    bx    lr

mask_texels:                        @ r7 = pictures of the pane -> r0
    ldr   r1, [r7, #28]
    ldrh  r2, [r1, #18]             @ bit 0: the address in it is ready, else still from +12
    ldr   r0, [r1, #24]
    tst   r2, #1
    addeq r0, r0, r1
    addeq r0, r0, #12
    bx    lr

    .ltorg

    .section .big_map_icons, "ax"   @ r4 = mini-map object, r5 = VARS, s16 = -PAN_X, s17 = PAN_Y,
                                    @ s18 = size of the map, s19 = 1 / size
more_icons:                         @ keep the extra quest icons in their place while the party moves
    push  {r6, lr}
    ldr   r6, [r5, #MORE_COUNT]
    cmp   r6, #0
    beq   2f
    bl    party_place
    beq   2f
    vldr  s2, [r4, #RATE]
    add   r1, r5, #MORE
1:  ldr   r0, [r1], #12
    vldr  s3, [r1, #-8]
    vldr  s4, [r1, #-4]
    vsub.f32 s3, s3, s0
    vsub.f32 s4, s1, s4
    vdiv.f32 s3, s3, s2
    vdiv.f32 s4, s4, s2
    vcvt.s32.f32 s3, s3
    vcvt.s32.f32 s4, s4
    vcvt.f32.s32 s3, s3
    vcvt.f32.s32 s4, s4
    vstr  s3, [r0, #44]
    vstr  s4, [r0, #48]
    subs  r6, r6, #1
    bne   1b
2:  pop   {r6, pc}

edge_icons:                         @ the story's destination and the tracked quest stay visible at the edge
    push  {r4, r5, r6, lr}
    add   r5, r4, #0x810
    add   r5, r5, #0x10             @ = +380 + 0x6a4: count; panes at -0x110, "stays at the edge" at -0x10
    ldr   r6, [r5]
    cmp   r6, #16
    movhi r6, #16
1:  subs  r6, r6, #1
    blt   2f
    sub   r0, r5, #0x10
    ldrb  r0, [r0, r6]
    cmp   r0, #0
    beq   1b
    sub   r0, r5, #0x110
    ldr   r0, [r0, r6, lsl #2]
    bl    3f
    b     1b
2:  add   r5, r4, #0x860
    ldr   r5, [r5, #0xc]            @ last of the 11 layers: the story's markers
    add   r5, r5, #20
    ldr   r6, [r5]
4:  cmp   r6, r5
    popeq {r4, r5, r6, pc}
    sub   r0, r6, #4
    bl    3f
    ldr   r6, [r6]
    b     4b
3:  vldr  s0, [r0, #44]             @ r0 = icon -> from the centre of the view
    vldr  s1, [r0, #48]
    vadd.f32 s0, s0, s16
    vadd.f32 s1, s1, s17
    vmul.f32 s0, s0, s18
    vmul.f32 s1, s1, s18
    vcmpe.f32 s0, #0
    vmrs  APSR_nzcv, fpscr
    ldrle r1, =0x431b0000           @ 155 to the left
    ldrgt r1, =0x430e0000           @ 142 to the right: beside the sun or moon and the buttons
    vmov  s4, r1
    vabs.f32 s3, s0
    vcmpe.f32 s3, s4
    vmrs  APSR_nzcv, fpscr
    ble   5f
    vdiv.f32 s4, s4, s3             @ outside: onto the edge, in the same direction
    vmul.f32 s0, s0, s4
    vmul.f32 s1, s1, s4
5:  vcmpe.f32 s1, #0
    vmrs  APSR_nzcv, fpscr
    ldrgt r1, =0x42900000           @ 72 up: below the quest's name
    ldrle r1, =0x42ae0000           @ 87 down
    vmov  s4, r1
    vabs.f32 s3, s1
    vcmpe.f32 s3, s4
    vmrs  APSR_nzcv, fpscr
    ble   6f
    vdiv.f32 s4, s4, s3
    vmul.f32 s0, s0, s4
    vmul.f32 s1, s1, s4
6:  ldr   r1, =0xc2340000           @ more than 45 to the left and 14 up: behind the button hints, up to four lines
    vmov  s3, r1
    vcmpe.f32 s0, s3
    vmrs  APSR_nzcv, fpscr
    bge   7f
    ldr   r1, =0x41600000
    vmov  s4, r1
    vcmpe.f32 s1, s4
    vmrs  APSR_nzcv, fpscr
    ble   7f
    vdiv.f32 s3, s3, s0             @ closer, until it is beside or below them
    vdiv.f32 s4, s4, s1
    vcmpe.f32 s3, s4
    vmrs  APSR_nzcv, fpscr
    vmovgt.f32 s4, s3
    vmul.f32 s0, s0, s4
    vmul.f32 s1, s1, s4
7:  vmul.f32 s0, s0, s19
    vmul.f32 s1, s1, s19
    vsub.f32 s0, s0, s16
    vsub.f32 s1, s1, s17
    vstr  s0, [r0, #44]
    vstr  s1, [r0, #48]
    bx    lr
    .ltorg

    .section .big_map_frame, "ax"
frame_parts:                        @ the round frame with the clock; the sun or moon stays. Then the two buttons
    push  {r6, r7, r8, lr}
    ldr   r6, [r4, #-0x20]
    cmp   r6, #0
    beq   9f
    adr   r7, names
4:  ldrb  r0, [r7]
    cmp   r0, #0
    beq   9f
    ldr   r0, [r6, #0x10]
    ldr   r1, [r0]
    ldr   r3, [r1, #0x38]
    mov   r1, r7
    mov   r2, #1
    blx   r3
    cmp   r0, #0
    beq   5f
    ldrsb r1, [r7, #11]
    cmp   r1, #0
    bne   6f
    ldrb  r1, [r0, #0xbb]
    bic   r1, r1, #1
    strb  r1, [r0, #0xbb]
    b     5f
6:  ldrsb r2, [r5, #ZOOM]           @ a button: faint at the last step
    cmp   r1, r2
    movne r1, #255
    moveq r1, #90
    strb  r1, [r0, #0xb8]
5:  add   r7, r7, #12
    b     4b
9:  pop   {r6, r7, r8, pc}
names:                              @ 11 bytes each, then 0 = hide it, else the last step of this button
    .asciz "nul_base"
    .space 3
    .asciz "nul_hand"
    .space 3
    .asciz "pic_base01"
    .space 1
    .asciz "pic_base02"
    .space 1
    .asciz "pic_zoom0"
    .byte 0, 2
    .asciz "pic_zoom1"
    .byte 0, -1
    .space 4

@ The button hints move to the top left, and get the dark outline that their layout has prepared: four copies of
@ each text, one step to the left, right, up and down, just before it in the list. The game leaves them hidden.
@ In menus only the map's own turn comes, in fights the game renews the hints after it: so do this after both.
    .section .big_map_hints, "ax"
hints_chosen:                       @ r9 = button hints -> r0 = their layout
    push  {r4, lr}
    bl    hint_lines
    ldr   r0, [r9, #0x6c]
    pop   {r4, pc}
hint_lines:
    push  {r4, r6, r7, lr}
    ldr   r4, =key_hints
    ldr   r4, [r4]
    cmp   r4, #0
    beq   9f
    ldrb  r0, [r4, #0xa4]           @ loaded
    cmp   r0, #0
    ldrne r0, [r4, #0x6c]
    cmpne r0, #0
    beq   9f
    ldr   r0, [r0, #0x10]
    ldr   r0, [r0, #0x14]           @ first child: everything
    ldr   r1, =0xc3898000           @ -275, 250
    ldr   r2, =0x437a0000
    str   r1, [r0, #40]
    str   r2, [r0, #44]
    mov   r6, r0
    mov   r0, r4
    bl    quest_line                @ the tracked quest above them, see bottom_screen.s
    cmp   r0, #0
    ldrne r2, =0x43540000           @ 212: a line lower
    strne r2, [r6, #44]
    add   r4, r4, #0x78
    mov   r7, #6
1:  ldr   r0, [r4], #8              @ text
    cmp   r0, #0
    beq   5f
    ldrb  r1, [r0, #0xbb]
    and   r1, r1, #1
    mov   r6, #4
    mov   r2, r0
2:  ldr   r2, [r2, #8]              @ the one before
    sub   r2, r2, #4
    ldrb  r3, [r2, #0xbb]
    bic   r3, r3, #1
    orr   r3, r3, r1
    strb  r3, [r2, #0xbb]
    cmp   r1, #0
    beq   4f
    mov   r3, #0xff000000
    str   r3, [r2, #0xdc]
    str   r3, [r2, #0xe0]
    ldrh  r3, [r0, #0xfe]           @ length
    ldrh  r12, [r2, #0xfc]          @ room
    cmp   r12, r3, lsl #1
    bls   4f
    strh  r3, [r2, #0xfe]
    push  {r0, r1}
    ldr   r0, [r0, #0xd8]
    ldr   r1, [r2, #0xd8]
3:  ldrh  r12, [r0], #2
    strh  r12, [r1], #2
    subs  r3, r3, #1
    bge   3b
    pop   {r0, r1}
4:  subs  r6, r6, #1
    bne   2b
5:  subs  r7, r7, #1
    bne   1b
9:  pop   {r4, r6, r7, pc}
    .ltorg
