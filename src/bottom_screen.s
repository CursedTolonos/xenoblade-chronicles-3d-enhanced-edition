@ Xenoblade Chronicles 3D (EUR) - the party in three columns along the bottom edge of the bottom screen.
@
@ The game stacks the party on the left: while it loads the panels of member i, it moves each of them i * 126 down.
@ Here they get a place next to each other instead, a little smaller, so that three fill the width of the screen.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2

    .section .hook19, "ax"          @ 0x23c68c: instead of moving the five layouts of a member down
    b     place_member
    .section .hook20, "ax"          @ 0x23c7fc: the same for the EXP, AP and SP gained
    b     place_gains
    .section .hook21, "ax"          @ 0x221880: the cursor that picks one of the party, every frame
    bl    place_cursor
    .section .hook22, "ax"          @ 0x221910: and when it moves
    bl    place_cursor

    .section .bottom_screen, "ax"
place_member:                       @ r4 = member's layouts, r6 = number
    vmov  s0, r6
    vcvt.f32.u32 s0, s0
    vldr  s1, column
    vmul.f32 s0, s0, s1
    adr   r2, places
    ldm   r2!, {r0, r1}             @ y, height
1:  ldr   r3, [r2], #4
    cmp   r3, #255
    addeq r5, sp, #56               @ as the game has it
    beq   member_placed
    vldmia r2!, {s1, s2}
    ldr   r3, [r4, r3]
    ldr   r3, [r3, #0x10]           @ the root of the layout
    vadd.f32 s1, s0, s1
    vstr  s1, [r3, #44]
    str   r0, [r3, #48]
    vstr  s2, [r3, #68]
    str   r1, [r3, #72]
    b     1b
place_gains:                        @ r0 = nul_all, r6 = member's number: above the member's panel
    vmov  s0, r6
    vcvt.f32.u32 s0, s0
    vldr  s1, gains_column
    vldr  s2, gains_left
    vldr  s3, gains_bottom
    vmla.f32 s2, s0, s1
    vstr  s2, [r0, #44]
    vstr  s3, [r0, #48]
    b     gains_placed
place_cursor:                       @ r0 = nul_crs_side, r4 = cursor: +0x29 = member's number
    push  {r4, lr}
    ldrb  r1, [r4, #0x29]
    vmov  s0, r1
    vcvt.f32.u32 s0, s0
    vldr  s1, column
    vldr  s2, cursor
    vmla.f32 s2, s0, s1
    vstr  s2, [r0, #44]
    adr   r1, cursor+4
    ldm   r1, {r1, r2, r3}
    str   r1, [r0, #48]
    str   r2, [r0, #68]
    str   r3, [r0, #72]
    ldr   r1, [r0, #0x18]           @ its last two parts are the arrows, up and down: the game moves them, so hide them
    ldr   r2, [r1, #4]
    ldrb  r3, [r1, #0xb7]
    bic   r3, r3, #1
    strb  r3, [r1, #0xb7]
    ldrb  r3, [r2, #0xb7]
    bic   r3, r3, #1
    strb  r3, [r2, #0xb7]
    ldr   r1, [r2, #4]              @ the third part, a glow with the shape of the right end, becomes the left end:
    ldr   r2, =0xc34d0000           @ at -205, turned by 180 degrees; the old rows had theirs outside the screen
    str   r2, [r1, #40]
    ldr   r2, =0x43340000
    str   r2, [r1, #60]
    mov   r2, #255
    strb  r2, [r1, #0xb4]
    pop   {r4, pc}
    .ltorg
cursor:       .float -141.7, -175.0, 0.485, 1.32    @ x, y, width, height
gains_column: .float 213.0
gains_left:   .float -487.0
gains_bottom: .float -99.0
column:       .float 168.0
places:       .float -281.0, 0.85
              .int 0                @ background: x and width of each layout
              .float -36.0, 0.626
              .int 8                @ the red one that warns of low HP
              .float -25.0, 0.626
              .int 0x18             @ portrait, HP, level, EXP
              .float -40.0, 0.85
              .int 0x20             @ tension
              .float -40.0, 0.85
              .int 0x28             @ highest and lowest tension
              .float -40.0, 0.85
              .int 255

@ The name of the tracked quest, with its flag, in the top left corner. The layout of the button hints has a sixth line
@ that the game never fills in.
    .equ quest_menu,    0x4c6560    @ u16 at [this] + 80 = the tracked quest
    .equ quest_tables,  0x57ab38    @ 28 tables JNL_quest...
    .equ first_quests,  0x4851fc    @ and the number of the first quest in each
    .equ str_title,     0x187e58
    .equ LINE_ICON,     0x9c        @ in the object with the button hints
    .equ LINE_TEXT,     0xa0
    .equ big_map_vars,  0x6b7800    @ u8 at +0 = the area it leads to if it is another one, u16 at +56 = for this quest
    .equ current_map,   0x4c58ac

    .section .quest_line, "ax"
    .global quest_line
quest_line:                         @ (button hints) -> 1 = shown
    push  {r4, r5, r6, r7, r8, lr}
    sub   sp, sp, #240
    mov   r4, r0
    ldr   r5, [r4, #LINE_TEXT]
    ldr   r6, [r4, #LINE_ICON]
    cmp   r5, #0
    cmpne r6, #0
    beq   8f
    ldr   r0, =quest_menu
    ldr   r0, [r0]
    cmp   r0, #0
    ldrhne r8, [r0, #80]
    cmpne r8, #0
    beq   7f
    mov   r7, #0
    cmp   r8, #1024                 @ no quest, but a step of rebuilding Colony 6?
    blo   1f
    bl    colony_title
    movs  r7, r0
    beq   7f
    b     5f
1:  ldr   r0, =quest_tables         @ which table has it?
    ldr   r0, [r0, r7, lsl #2]
    cmp   r0, #0
    beq   2f
    bl    row_count
    ldr   r1, =first_quests
    ldr   r1, [r1, r7, lsl #2]
    sub   r1, r8, r1
    cmp   r1, r0
    blo   3f
2:  add   r7, r7, #1
    cmp   r7, #28
    blo   1b
    b     7f
3:  ldr   r0, =quest_tables
    ldr   r0, [r0, r7, lsl #2]
    ldr   r1, =str_title
    mov   r2, r8
    bl    get_text
    cmp   r0, #0
    beq   7f
    mov   r7, r0
5:  ldr   r0, =big_map_vars         @ in another area? Then its name, too
    ldrb  r2, [r0]
    cmp   r2, #0
    beq   6f
    ldrh  r1, [r0, #56]             @ worked out about once a second: still for this quest and area?
    cmp   r1, r8
    bne   4f
    ldr   r1, =current_map
    ldrb  r1, [r1]
    cmp   r1, r2
    beq   4f
    adr   r0, area_table
    adr   r1, area_name
    bl    table_text
    mov   r3, r0
    add   r0, sp, #128
    adr   r1, both
    mov   r2, r7
    bl    sprintf
    add   r1, sp, #128
    mov   r0, r1
2:  ldrb  r2, [r1], #1
    cmp   r2, #0
    bne   2b
    sub   r1, r1, r0
    cmp   r1, #37                   @ as much as the line can hold
    movls r7, r0
    b     4f
6:  add   r0, sp, #128          @ not around at this time of day? Then from when
    mov   r1, r7
    mov   r2, r8
    bl    quest_time
    mov   r7, r0
4:  mov   r0, r7
    mov   r1, sp
    mov   r2, #64
    bl    to_wide
    ldr   r1, [r5]
    ldr   r3, [r1, #0x78]
    mov   r0, r5
    mov   r1, sp
    mov   r2, #0
    blx   r3                        @ set the text
    ldrb  r0, [r5, #0xbb]
    orr   r0, r0, #1
    strb  r0, [r5, #0xbb]
    ldr   r0, =0xff6ed6ff           @ gold
    str   r0, [r5, #0xdc]
    str   r0, [r5, #0xe0]
    adr   r1, line_heights          @ the text, and the four copies before it that make its outline
    mov   r2, #5
    ldr   r3, =0x43c80000           @ 400 wide
4:  ldr   r0, [r1], #4
    str   r0, [r5, #48]
    str   r3, [r5, #76]
    ldr   r5, [r5, #8]
    sub   r5, r5, #4
    subs  r2, r2, #1
    bne   4b
    ldrb  r0, [r6, #0xbb]
    tst   r0, #1
    bne   5f
    mov   r0, r4
    adr   r1, flag
    mov   r2, #5
    bl    set_hint_icon
    ldr   r0, =0xc1300000           @ -11
    str   r0, [r6, #48]
5:  mov   r0, #1
    b     9f
7:  ldrb  r0, [r5, #0xbb]
    bic   r0, r0, #1
    strb  r0, [r5, #0xbb]
    ldrb  r0, [r6, #0xbb]
    bic   r0, r0, #1
    strb  r0, [r6, #0xbb]
8:  mov   r0, #0
9:  add   sp, sp, #240
    pop   {r4, r5, r6, r7, r8, pc}
    .ltorg
line_heights: .float -12.5, -14.0, -11.0, -12.5, -12.5
flag:         .asciz "mf70_cf30_icon04"
    .align 2
area_table:   .asciz "FLD_maplist"
area_name:    .asciz "name"
    .align 2
both:         .asciz "%s (%s)"
