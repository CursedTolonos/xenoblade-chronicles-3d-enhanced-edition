@ Xenoblade Chronicles 3D (EUR) - choose one quest to follow, with START in the Quest Log.
@
@ The game already remembers a "current quest" (u16 at [0x4c6560] + 80), forgets it when the quest is completed and
@ gives it its own mini-map icon, but nothing ever sets it and that icon is empty. START now sets or clears it,
@ the quest's name gets its own colour, and its targets use the "Next Destination" flag that both maps already have.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ quest_menu,    0x4c6560
    .equ log_list,      0x4cdcf8    @ +8 = quests listed, +12 = selected quest, +20 = its status
    .equ KEY_START,     0x200       @ also SELECT; X closes all menus
    .equ STORY_COLOUR,  0xc81e1eff  @ red, green, blue, alpha
    .equ TRACK_COLOUR,  0x1464aaff
    .equ QUEST_ICON,    9
    .equ TRACK_ICON,    7

    .section .hook5, "ax"           @ 0x1d57bc: Quest Log, no other button pressed
    beq   track_key
    .section .hook6, "ax"           @ 0x187bec: colour of a story quest's name
    b     row_colour

    .section .cave, "ax"
track_key:                          @ r4 = Quest Log; its caller's r4-r8 and lr are on the stack
    bl    get_pad
    ldr   r0, [r0, #4]              @ buttons pressed just now
    tst   r0, #KEY_START
    beq   9f
    add   r5, r4, #176
    mov   r0, r5
    bl    categories_open
    ldr   r3, =log_list
    ldr   r1, [r3, #8]
    cmp   r0, #0
    bne   9f
    cmp   r1, #0
    beq   9f
    ldr   r0, [r3, #20]
    cmp   r0, #254                  @ finished
    bhs   9f
    ldr   r1, [r3, #12]
    ldr   r3, =quest_menu
    ldr   r3, [r3]
    ldrh  r0, [r3, #80]
    cmp   r0, r1
    moveq r1, #0
    strh  r1, [r3, #80]
    mov   r0, r5
    bl    draw_quest_list
    mov   r0, #2
    bl    play_sound
9:  pop   {r4, r5, r6, r7, r8, pc}

row_colour:                         @ sp+44 = quest, r5 = 1: draw the name in the colour r10
    ldr   r10, =STORY_COLOUR
    ldr   r0, [sp, #44]
    bl    quest_icon
    cmp   r0, #TRACK_ICON
    ldreq r10, =TRACK_COLOUR
    moveq r5, #1
    b     row_colour_resume

    .global quest_icon
quest_icon:                         @ (quest) -> its icon on both maps
    ldr   r1, =quest_menu
    ldr   r1, [r1]
    ldrh  r1, [r1, #80]
    cmp   r0, r1
    moveq r0, #TRACK_ICON
    movne r0, #QUEST_ICON
    bx    lr
    .ltorg
