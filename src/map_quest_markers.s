@ Xenoblade Chronicles 3D (EUR) - side-quest markers on the area map.
@
@ The area map walks the game's marker list but only draws rows whose quest has qst_genre == 1
@ (story). Every other active row was skipped. These two hooks send the skipped rows to
@ side_quest, which draws them with the icons SYS_iconlist already reserves for side quests:
@   9  = red figure   (step of a quest you have accepted)
@   10 = white figure (quest that can be picked up)
@ This is the same rule the small on-screen minimap uses at 0x428ac4..0x428be4.
@ Unlike a story marker, a side quest must not hide the story destination ('ico_scene').
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2

    .equ str_type,       0x198478
    .equ str_quest_no,   0x406190
    .equ str_relate_no,  0x4061ac
    .equ str_quest_step, 0x2c3dac    @ 'quest'
    .equ str_ico_qst1,   0x4061b8
    .equ QUEST_FLAGS,    544

    .section .hook1, "ax"            @ 0x406088: quest is not story and has no related quest
    beq side_quest

    .section .hook2, "ax"            @ 0x4060a4: related quest is not story either
    bne side_quest

    .section .cave, "ax"
side_quest:                          @ r6 = row - 1, r8 = map, s18/s19 = position, sp+0 = table, sp+16 = pane name
    ldr   r1, =str_type              @ a person: the game only knows where the ones nearby are and puts the others at
    bl    3f                         @ their district's landmark, so leave them to map_target_spots.s if it knows better
    uxtb  r0, r0
    cmp   r0, #1
    bne   4f
    ldr   r1, =str_quest_step
    bl    3f
    uxtb  r4, r0
    ldr   r1, =str_quest_no
    bl    3f
    mov   r1, r4
    bl    person_known
    cmp   r0, #0
    bne   2f
4:  ldr   r1, =str_relate_no
    bl    3f
    mov   r5, #9
    cmp   r0, #0
    beq   1f
    mov   r4, r0
    add   r0, r0, #QUEST_FLAGS
    bl    get_flag
    tst   r0, #255
    moveq r5, #10
    beq   1f
    mov   r0, r4
    bl    quest_icon                 @ 9, or the flag for the quest being tracked
    mov   r5, r0
1:  vmov.f32 s0, s18
    vmov.f32 s1, s19
    add   r3, sp, #16
    mvn   r2, #0
    mov   r1, r5
    mov   r0, r8
    bl    new_map_icon
    movs  r4, r0
    beq   2f                         @ icon image not available: leave the row undrawn
    ldr   r0, [r8, #8]
    mov   r2, #1
    ldr   r1, [r0]
    ldr   r3, [r1, #0x38]
    ldr   r1, =str_ico_qst1
    blx   r3
    mov   r1, r4
    bl    attach_pane
2:  b     next_row
3:  ldr   r0, [sp]
    add   r2, r6, #1
    b     get_u16
    .ltorg
