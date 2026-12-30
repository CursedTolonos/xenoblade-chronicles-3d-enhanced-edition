@ Xenoblade Chronicles 3D (EUR) - show where the current step's targets are, on the area map and the mini-map.
@
@ Table MNU_questpnt (added to bdat_menu_map.bin, sorted by map) reuses the MNU_mappoint columns. That file is
@ only loaded while the map menu is open, so bdat_common.bin has the part of each map as MNU_questm01 and so on. (The maps' own
@ files have no room for it in every language.)
@   map_id, sflg1/eflg1 = story range, quest_FLG = quest, posX/Y/Z,
@   COL6_FLG1_NO1 = step: 1,111,121,131 (or 112,122,132) for quests done in order: shown while the
@                   quest status equals it; 200 + n for "any order" quests: shown until part n is done;
@                   252: go back and report,
@   COL6_FLG1_NO2 + 256 * COL6_FLG2 = person to talk to (0 = none), COL6_FLG1 = the 3-hour slots that person is there.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ shown_map,     0x4cd558    @ u8, map open on the area map screen
    .equ current_map,   0x4c58ac    @ map the party is in
    .equ map_table,     0x4c57c4
    .equ quest_buffer,  0x57a760    @ shared result of quest_state, also used by the menus
    .equ str_map_rate,  0x48b0a4    @ 'minimap_rate'
    .equ str_map_id,    0x4059d8
    .equ str_sflg1,     0x4059e0
    .equ str_eflg1,     0x4059e8
    .equ str_step,      0x4059f0    @ 'COL6_FLG1_NO1'
    .equ str_hours,     0x405a00    @ 'COL6_FLG1'
    .equ str_who_lo,    0x405a0c    @ 'COL6_FLG1_NO2'
    .equ str_who_hi,    0x405a1c    @ 'COL6_FLG2'
    .equ str_quest,     0x405a38    @ 'quest_FLG'
    .equ str_posX,      0x405a44
    .equ str_posY,      0x405a4c
    .equ str_posZ,      0x405a54
    .equ str_height,    0x428708
    .equ str_ico_qst1,  0x4061b8
    .equ rate_scale,    0x4059d4    @ the 0.1 that 0x4056f8 multiplies minimap_rate by
    .equ QUEST_ICON,    9
    .equ TRACK_ICON,    7           @ the tracked quest, see quest_tracking.s
    .equ quest_menu,    0x4c6560    @ u16 at [this] + 80 = the tracked quest
    .equ MAX_ICONS,     96
    .equ MINI_MAX,      16          @ size of the mini-map's own icon list
    .equ big_map_vars,  0x6b7800    @ see big_map.s: +20, +24 = where the view is,
    .equ INVERSE1,      40          @ 1 / size of the map, less 1,
    .equ MORE_COUNT,    48          @ and a second icon list
    .equ MORE,          0x400
    .equ MORE_MAX,      85
    .equ GOAL,          0           @ u8, area the tracked quest leads to if it is not this one, else 0
    .equ GOAL_QUEST,    56          @ u16, the quest it belongs to
    .equ WAIT,          0x2a0       @ u8, 3-hour slots until somebody the tracked quest needs here is around, 0 = now
@ When the tracked quest has nothing to do on this map, the way leads to an exit. Two more tables, in bdat_common.bin:
@   MNU_questway  8 bytes:  quest, story from, to, step, area        = areas with something to do for each step
@   MNU_questout  14 bytes: area, other area, story from, to, x, y, z, areas on the way = exit to take

    .section .hook3, "ax"           @ 0x4077a4: call of the area map's last icon routine
    bl    target_spots
    .section .hook4, "ax"           @ 0x428c8c: end of the mini-map's icon list
    b     mini_targets

    .section .rules, "ax"
@ ---- shared rules: r11 = table, r4 = row, r8 = map id ----------------------------------------------------
col8:                               @ (-, column name) -> value in this row
    mov   r0, r11
    mov   r2, r4
    b     get_u8
col16:
    mov   r0, r11
    mov   r2, r4
    b     get_u16

row_open:                           @ -> 0 = skip, 1 = quest accepted here, 2 = past this map
    push  {r6, lr}
    ldr   r1, =str_map_id
    bl    col8
    cmp   r0, r8
    movhi r0, #2
    pophi {r6, pc}
    bne   5f
    ldr   r1, =str_quest
    bl    col16
    add   r0, r0, #544
    bl    get_flag
    ands  r0, r0, #255              @ status; 0 = not accepted, 252 = go back and report, 254 = finished
    beq   5f
    cmp   r0, #252
    beq   6f
    cmp   r0, #200
    bhs   5f
6:  mov   r0, #32                   @ story progress
    bl    get_flag
    uxth  r6, r0
    ldr   r1, =str_sflg1
    bl    col16
    cmp   r6, r0
    blo   5f
    ldr   r1, =str_eflg1
    bl    col16
    cmp   r0, r6
    movhs r0, #1
    pophs {r6, pc}
5:  mov   r0, #0
    pop   {r6, pc}

row_icon:                           @ -> icon for this row's quest
    push  {r6, lr}
    ldr   r1, =str_quest
    bl    col16
    pop   {r6, lr}
    b     quest_icon

row_step:                           @ -> 1 if this row belongs to an objective still to do
    push  {r5, r6, r7, lr}
    ldr   r1, =str_quest
    bl    col16
    mov   r6, r0
    ldr   r1, =str_step
    bl    col8
    mov   r7, r0
    add   r0, r6, #544
    bl    get_flag
    and   r0, r0, #255
    cmp   r0, r7
    moveq r0, #1
    popeq {r5, r6, r7, pc}
    sub   r1, r7, #200
    cmp   r1, #50                   @ not a part of an "any order" quest,
    cmplo r0, #200                  @ or all parts done and reporting back
    movhs r0, #0
    pophs {r5, r6, r7, pc}
    sub   sp, sp, #200              @ keep the menus' copy of quest_buffer intact
    ldr   r1, =quest_buffer
    mov   r0, sp
    mov   r2, #200
    bl    copy_bytes
    mov   r5, #0
    mov   r0, r6
    bl    quest_state
    cmp   r0, #0
    beq   2f
    mov   r1, #0
    sub   r2, r7, #200
    bl    part_done
    cmp   r0, #0
    moveq r5, #1
2:  ldr   r0, =quest_buffer
    mov   r1, sp
    mov   r2, #200
    bl    copy_bytes
    add   sp, sp, #200
    mov   r0, r5
    pop   {r5, r6, r7, pc}

row_pos:                            @ (3-hour slots ahead) -> r0 = 1, s0, s1, s2 = x, y, z, r1 = the person if loaded, or 0
    push  {r5, r6, r7, r9, r10, lr}
    sub   sp, sp, #8
    mov   r7, r0
    ldr   r1, =str_hours
    bl    col8
    mov   r5, r0
    ldr   r1, =str_who_lo
    bl    col8
    mov   r6, r0
    ldr   r1, =str_who_hi
    bl    col8
    orrs  r6, r6, r0, lsl #8
    beq   3f
    mov   r0, sp                    @ r5 = is the person around at this time of day?
    add   r1, sp, #4
    bl    get_time
    ldrh  r0, [sp]
    mov   r1, #86
    mul   r0, r0, r1                @ hour / 3
    add   r0, r7, r0, lsr #8
    and   r0, r0, #7
    lsr   r5, r5, r0
    and   r5, r5, #1
    cmp   r7, #0
    bne   2f
    ldr   r0, =current_map
    ldrb  r0, [r0]
    cmp   r0, r8
    bne   2f
    bl    people_list               @ loaded right now? Then use the live position
    ldr   r9, [r0, #4]
    ldr   r7, [r9]
1:  cmp   r7, r9
    beq   2f
    ldr   r10, [r7, #8]
    ldrh  r0, [r10, #148]
    cmp   r0, r6
    ldrne r7, [r7]
    bne   1b
    mov   r0, r10
    ldr   r1, [r0]
    ldr   r1, [r1, #0x15c]          @ near enough to be displayed?
    blx   r1
    orrs  r0, r0, r5
    beq   9f
    mov   r0, r10
    ldr   r1, [r0]
    ldr   r1, [r1, #0xa8]
    blx   r1
    vldmia r0, {s0, s1, s2}
    ldr   r0, [r0]
    mov   r1, r10
    cmp   r0, #0                    @ 0, 0, 0 = loaded but not placed yet
    bne   4f
2:  movs  r0, r5
    beq   9f
3:  ldr   r1, =str_posX
    bl    6f
    mov   r5, r0
    ldr   r1, =str_posY
    bl    6f
    mov   r6, r0
    ldr   r1, =str_posZ
    bl    6f
    vmov  s2, r0
    vmov  s1, r6
    vmov  s0, r5
    vcvt.f32.s32 s2, s2
    vcvt.f32.s32 s1, s1
    vcvt.f32.s32 s0, s0
    mov   r1, #0
4:  mov   r0, #1
9:  add   sp, sp, #8
    pop   {r5, r6, r7, r9, r10, pc}
6:  mov   r0, r11
    mov   r2, r4
    b     get_s16

    .global person_known
person_known:                       @ (quest, step) -> 1 if the table says where to find the person for this step
    push  {r4, r5, r6, r11, r12, lr}
    mov   r5, r0
    mov   r6, r1
    ldr   r0, =name
    bl    find_table
    movs  r11, r0
    beq   3f
    bl    row_count
    mov   r4, r0
1:  cmp   r4, #0
    ble   3f
    ldr   r1, =str_quest
    bl    col16
    cmp   r0, r5
    bne   2f
    ldr   r1, =str_step
    bl    col8
    cmp   r0, r6
    bne   2f
    ldr   r1, =str_hours
    bl    col8
    cmp   r0, #0
    movne r0, #1
    popne {r4, r5, r6, r11, r12, pc}
2:  sub   r4, r4, #1
    b     1b
3:  mov   r0, #0
    pop   {r4, r5, r6, r11, r12, pc}
    .section .mini_table, "ax"
mini_table:                         @ -> the table of the map the party is in, or 0
    push  {r4, lr}
    sub   sp, sp, #16
    ldr   r2, =current_map
    ldrb  r2, [r2]
    adr   r1, 1f
    mov   r0, sp
    bl    sprintf
    mov   r0, sp
    bl    find_table
    add   sp, sp, #16
    pop   {r4, pc}
1:  .asciz "MNU_questm%02d"
    .balign 4
    .ltorg

    .section .names, "ax"
name: .asciz "MNU_questpnt"
    .balign 4
pane: .asciz "pic_qpt%d"
    .balign 4
way_name: .asciz "MNU_questway"
    .balign 4
out_name: .asciz "MNU_questout"
    .balign 4

    .section .tracked, "ax"
    .global tracked_target
tracked_target:                     @ -> r0 = 1, s0, s1, s2 = nearest target of the tracked quest on this map,
                                    @ s3 = its distance squared, r1 = the person if loaded, or 0
    push  {r4, r5, r6, r7, r8, r9, r11, lr}
    vpush {d8, d9, d10, d11}
    ldr   r1, =big_map_vars
    mov   r0, #0
    strb  r0, [r1, #GOAL]
    strb  r0, [r1, #WAIT]
    ldr   r0, =quest_menu
    ldr   r0, [r0]
    ldrh  r0, [r0, #80]
    strh  r0, [r1, #GOAL_QUEST]
    cmp   r0, #0
    beq   9f
    bl    mini_table
    movs  r11, r0
    beq   other_area
    bl    row_count
    movs  r6, r0
    ble   other_area
    mov   r0, #0
    bl    get_player
    cmp   r0, #0
    beq   9f
    ldr   r1, [r0]
    ldr   r1, [r1, #0xa8]
    blx   r1
    vldr  s16, [r0]                 @ the party's x and z
    vldr  s17, [r0, #8]
    ldr   r8, =current_map
    ldrb  r8, [r8]
    mov   r7, #0                    @ r7 = 3-hour slots ahead: nobody out now, then where somebody comes out next
0:  mov   r5, #0                    @ r5 = found, r9 = the person
    mov   r1, #0x7f000000
    vmov  s18, r1
    mov   r4, #1
1:  bl    row_open
    cmp   r0, #1
    bhi   7f
    bne   8f
    bl    row_icon
    cmp   r0, #TRACK_ICON
    bne   8f
    bl    row_step
    cmp   r0, #0
    beq   8f
    mov   r0, r7
    bl    row_pos
    cmp   r0, #0
    beq   8f
    vsub.f32 s3, s0, s16
    vsub.f32 s4, s2, s17
    vmul.f32 s3, s3, s3
    vmla.f32 s3, s4, s4
    vcmpe.f32 s3, s18
    vmrs  APSR_nzcv, fpscr
    bge   8f
    mov   r5, #1
    mov   r9, r1
    vmov.f32 s18, s3
    vmov.f32 s19, s0
    vmov.f32 s20, s1
    vmov.f32 s21, s2
8:  add   r4, r4, #1
    cmp   r4, r6
    ble   1b
7:  cmp   r5, #0
    ldrne r1, =big_map_vars
    strbne r7, [r1, #WAIT]
    bne   6f
    add   r7, r7, #1
    cmp   r7, #8
    blo   0b
other_area:
    ldr   r0, =out_name
    bl    find_table
    movs  r9, r0
    beq   9f
    ldr   r0, =way_name
    bl    find_table
    movs  r11, r0
    beq   9f
    bl    row_count
    mov   r6, r0
    ldrh  r7, [r11, #14]
    add   r7, r11, r7               @ r7 = row r4
    mov   r4, #1
    mov   r0, #32
    bl    get_flag
    uxth  r8, r0                    @ story progress
    mov   r5, #255                  @ fewest areas on the way
1:  ldr   r0, =quest_menu
    ldr   r0, [r0]
    ldrh  r0, [r0, #80]
    ldrh  r1, [r7]
    cmp   r0, r1
    bne   8f
    ldrh  r0, [r7, #2]
    cmp   r8, r0
    ldrhhs r0, [r7, #4]
    cmphs r0, r8
    blo   8f
    bl    row_step
    cmp   r0, #0
    beq   8f
    ldrh  r0, [r7]
    cmp   r0, #1024                 @ no quest, but a step of rebuilding Colony 6?
    ldrbhs r0, [r7, #7]
    blhs  colony_way
    cmp   r0, #0
    beq   8f
    ldrb  r2, [r7, #7]              @ the area it leads to
    ldr   r0, =current_map
    ldrb  r0, [r0]
    cmp   r0, r2
    beq   8f
    ldr   r12, =big_map_vars
    ldrb  r1, [r12, #GOAL]
    cmp   r1, #0
    strbeq r2, [r12, #GOAL]
    ldrh  r1, [r9, #14]
    add   r1, r9, r1
    ldrh  r3, [r9, #16]
2:  subs  r3, r3, #1
    blt   8f
    ldrb  r12, [r1]
    cmp   r12, r0
    ldrbeq r12, [r1, #1]
    cmpeq r12, r2
    bne   3f
    ldrh  r12, [r1, #2]
    cmp   r8, r12
    ldrhhs r12, [r1, #4]
    cmphs r12, r8
    blo   3f
    ldrb  r12, [r1, #12]
    cmp   r12, r5
    bhs   8f
    mov   r5, r12
    ldr   r12, =big_map_vars
    strb  r2, [r12, #GOAL]
    ldrsh r12, [r1, #6]
    vmov  s19, r12
    ldrsh r12, [r1, #8]
    vmov  s20, r12
    ldrsh r12, [r1, #10]
    vmov  s21, r12
    vcvt.f32.s32 s19, s19
    vcvt.f32.s32 s20, s20
    vcvt.f32.s32 s21, s21
    b     8f
3:  add   r1, r1, #14
    b     2b
8:  add   r7, r7, #8
    add   r4, r4, #1
    cmp   r4, r6
    ble   1b
    mov   r1, #0x7f000000           @ no "distance": the game has no label of its own at an exit
    vmov  s18, r1
    mov   r9, #0
    cmp   r5, #255
    mov   r5, #1
    bne   6f
9:  mov   r5, #0
6:  mov   r0, r5
    mov   r1, r9
    vmov.f32 s0, s19
    vmov.f32 s1, s20
    vmov.f32 s2, s21
    vmov.f32 s3, s18
    vpop  {d8, d9, d10, d11}
    pop   {r4, r5, r6, r7, r8, r9, r11, pc}

    .section .area_map, "ax"
@ ---- area map -------------------------------------------------------------------------------------------
target_spots:                       @ r10 = map, r6 = rows, r5 = icons drawn, r9 = 1: the tracked quest, drawn last (on top)
    push  {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub   sp, sp, #84
    mov   r10, r0
    bl    last_routine
    mov   r0, r10
    bl    named_on_area_map
    mov   r0, r10
    bl    collected_here            @ area_map.c
    ldr   r0, =name
    bl    find_table
    movs  r11, r0
    beq   9f
    bl    row_count
    movs  r6, r0
    ble   9f
    ldr   r8, =shown_map
    ldrb  r8, [r8]
    mov   r9, #0
    str   r9, [sp, #72]             @ 3-hour slots ahead, as in tracked_target
0:  mov   r5, #0
    mov   r4, #1
1:  bl    row_open
    cmp   r0, #1
    bhi   7f
    bne   8f
    bl    row_icon
    add   r0, r0, r9, lsl #1
    cmp   r0, #QUEST_ICON
    bne   8f
    bl    row_step
    cmp   r0, #0
    beq   8f
    ldr   r0, [sp, #72]
    bl    row_pos
    cmp   r0, #0
    beq   8f
    add   r0, sp, #12
    vstmia r0, {s0, s1, s2}
    vmov.f32 s0, s1
    mov   r0, r10
    bl    on_this_floor
    cmp   r0, #0
    beq   8f
    add   r0, sp, #24
    ldr   r1, =pane
    mov   r2, r4
    bl    sprintf
    mov   r0, r10
    bl    map_origin
    add   r0, sp, #64
    vstmia r0, {s0, s1, s2}
    mov   r2, r8
    ldr   r0, =map_table
    ldr   r0, [r0]
    ldr   r1, =str_map_rate
    bl    get_u8
    vmov  s0, r0
    vcvt.f32.u32 s0, s0
    ldr   r0, =rate_scale
    vldr  s1, [r0]
    vmul.f32 s0, s0, s1
    add   r2, sp, #12
    add   r1, sp, #64
    mov   r0, r10
    bl    to_map
    add   r3, sp, #24
    mvn   r2, #0
    rsb   r1, r9, #QUEST_ICON
    sub   r1, r1, r9
    mov   r0, r10
    bl    new_map_icon
    movs  r7, r0
    beq   9f                        @ icon image not available
    ldr   r0, [r10, #8]
    mov   r2, #1
    ldr   r1, [r0]
    ldr   r3, [r1, #0x38]
    ldr   r1, =str_ico_qst1
    blx   r3
    cmp   r0, #0
    beq   9f
    mov   r1, r7
    bl    attach_pane
    add   r5, r5, #1
    cmp   r5, #MAX_ICONS
    bhs   7f
8:  add   r4, r4, #1
    cmp   r4, r6
    ble   1b
7:  cmp   r9, #0
    moveq r9, #1
    beq   0b
    cmp   r5, #0                    @ nobody out now
    ldreq r0, [sp, #72]
    addeq r0, r0, #1
    streq r0, [sp, #72]
    cmpeq r0, #8
    blo   0b
9:  add   sp, sp, #84
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ ---- mini-map -------------------------------------------------------------------------------------------
@ Runs inside 0x428330, which rebuilds the icon list about once a second. r9 = mini-map, sp+4 = the party's
@ floor, sp+28 = floor heights, sp+32 = 36 bytes for a name; r4-r11 and d8-d10 are restored right after.
@ First the nearest target of the tracked quest: like the story marker it stays visible on the edge of the screen.
@ Then pass 2 and 3 add everything within 130 and then 260 dots of the middle of the screen, so nearest go first. What
@ does not fit into the game's own list goes into the second one.
    .section .mini_map, "ax"
mini_targets:                       @ r6 = rows, r10 = pass, s18 = distance limit, squared
    ldr   r0, =big_map_vars
    mov   r1, #0
    str   r1, [r0, #MORE_COUNT]
    bl    mini_table
    movs  r11, r0
    beq   9f
    bl    row_count
    movs  r6, r0
    ble   9f
    mov   r0, #0
    bl    get_player
    cmp   r0, #0
    beq   9f
    ldr   r1, [r0]
    ldr   r1, [r1, #0xa8]
    blx   r1
    vldr  s16, [r0]                 @ the party's x and z
    vldr  s17, [r0, #8]
    ldr   r0, =big_map_vars
    vldr  s0, [r0, #20]
    vldr  s1, [r0, #24]
    vldr  s2, [r9, #8]
    vmla.f32 s16, s0, s2
    vmla.f32 s17, s1, s2
    ldr   r8, =current_map
    ldrb  r8, [r8]
    mov   r10, #1
    mov   r4, #0
    bl    tracked_target
    cmp   r0, #0
    vmov.f32 s19, s0
    vmov.f32 s20, s1
    vmov.f32 s21, s2
    bne   5f
    b     7f
0:  mov   r4, #1
1:  bl    row_open
    cmp   r0, #1
    bhi   7f
    bne   8f
    mov   r0, #0
    bl    row_pos
    cmp   r0, #0
    beq   8f
    vmov.f32 s19, s0
    vmov.f32 s20, s1
    vmov.f32 s21, s2
    vsub.f32 s0, s0, s16
    vsub.f32 s2, s2, s17
    vmul.f32 s0, s0, s0
    vmla.f32 s0, s2, s2
    vcmpe.f32 s0, s18
    vmrs  APSR_nzcv, fpscr
    bgt   8f
    ldr   r0, [r9, #0x6a4]          @ already an icon at this very spot?
    add   r1, r9, #0x5d0
    vmov  r2, s19
    vmov  r3, s21
3:  subs  r0, r0, #1
    blt   4f
    ldr   r7, [r1, #4]!
    ldr   r5, [r1, #8]
    add   r1, r1, #8
    cmp   r7, r2
    cmpeq r5, r3
    beq   8f
    b     3b
4:  ldr   r1, =big_map_vars         @ or in the second list?
    ldr   r0, [r1, #MORE_COUNT]
    add   r1, r1, #MORE
    vmov  r2, s19
    vmov  r3, s21
2:  subs  r0, r0, #1
    movlt r7, #1                    @ same floor as the party?
    blt   6f
    ldr   r7, [r1, #4]
    ldr   r5, [r1, #8]
    add   r1, r1, #12
    cmp   r7, r2
    cmpeq r5, r3
    beq   8f
    b     2b
6:  ldr   r0, [sp, #28]
    bl    row_count
    and   r0, r0, #255
    cmp   r7, r0
    bhi   8f
    ldr   r0, [sp, #28]
    ldr   r1, =str_height
    mov   r2, r7
    bl    get_s16
    vmov  s0, r0
    vcvt.f32.s32 s0, s0
    vcmpe.f32 s20, s0
    vmrs  APSR_nzcv, fpscr
    addge r7, r7, #1
    bge   6b
    ldr   r0, [sp, #4]
    cmp   r0, r7
    bne   8f
    bl    row_step
    cmp   r0, #0
    beq   8f
5:  ldr   r0, [r9, #0x6a4]
    cmp   r0, #MINI_MAX
    blo   3f
    ldr   r1, =big_map_vars
    ldr   r0, [r1, #MORE_COUNT]
    cmp   r0, #MORE_MAX
    bhs   9f
3:  add   r0, sp, #32
    ldr   r1, =pane
    mov   r2, r4
    bl    sprintf
    mov   r0, #TRACK_ICON
    cmp   r10, #1
    blne  row_icon
    mvn   r1, #0
    add   r2, sp, #32
    mov   r3, #0
    vmov  s0, r3
    vmov  s1, r3
    bl    mini_new_icon
    movs  r7, r0
    beq   9f
    mov   r1, #1
    bl    mini_icon_a
    ldr   r1, =0xc2860000           @ -67, -38, 0: the offsets 0x428c30 uses
    vmov  s0, r1
    ldr   r1, =0xc2180000
    vmov  s1, r1
    mov   r1, #0
    vmov  s2, r1
    mov   r0, r7
    bl    mini_icon_b
    ldr   r1, =0x3fe00000           @ 1.75
    vmov  s0, r1
    mov   r1, #1
    mov   r0, r7
    bl    mini_icon_c
    ldr   r0, [r9, #0x14]
    mov   r1, r7
    bl    mini_attach
    ldr   r0, [r9, #0x6a4]          @ add to the list
    cmp   r0, #MINI_MAX
    blo   3f
    ldr   r1, =big_map_vars
    ldr   r0, [r1, #MORE_COUNT]
    add   r2, r0, #1
    str   r2, [r1, #MORE_COUNT]
    add   r0, r0, r0, lsl #1
    add   r1, r1, r0, lsl #2
    str   r7, [r1, #MORE]!
    vstr  s19, [r1, #4]
    vstr  s21, [r1, #8]
    cmp   r10, #1
    moveq r4, r6
    b     8f
3:
    add   r1, r9, r0, lsl #2
    str   r7, [r1, #0x594]
    add   r2, r1, r0, lsl #3
    add   r2, r2, #0x5d0
    vstr  s19, [r2, #4]
    vstr  s20, [r2, #8]
    vstr  s21, [r2, #12]
    add   r1, r9, r0
    mov   r2, #0
    strb  r2, [r1, #0x4c8]          @ not the "current" quest
    cmp   r10, #1
    moveq r2, #1
    moveq r4, r6
    strb  r2, [r1, #0x694]          @ 1 = keep it on the edge when outside the circle
    add   r0, r0, #1
    str   r0, [r9, #0x6a4]
8:  add   r4, r4, #1
    cmp   r4, r6
    ble   1b
7:  add   r10, r10, #1
    cmp   r10, #3
    bhi   9f
    vaddeq.f32 s18, s18, s18        @ twice the distance = 4 times its square
    vaddeq.f32 s18, s18, s18
    beq   0b
    ldr   r1, =0x43020000           @ 130
    vmov  s1, r1
    vldr  s0, [r9, #8]
    vmul.f32 s0, s0, s1
    ldr   r1, =big_map_vars
    vldr  s1, [r1, #INVERSE1]
    vcmpe.f32 s1, #0                @ further on a smaller map, but not less on a larger one
    vmrs  APSR_nzcv, fpscr
    vmlagt.f32 s0, s0, s1
    vmul.f32 s18, s0, s0
    b     0b
9:  mov   r0, r9
    bl    needed_dots
    add   sp, sp, #108              @ the replaced instruction
    b     mini_resume
    .ltorg
