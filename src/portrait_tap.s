@ Xenoblade Chronicles 3D (EUR) - a tap on somebody's portrait on the bottom screen opens their equipment (see map_taps.c)
@
@ The equipment screen belongs to the window of the Party menu, which goes through numbered steps: 0 loads, 1 and 2 show the
@ party and let the player choose somebody, 4 waits until the party is gone and shows the equipment, 8 leaves it again, 3 waits
@ until everything is gone and closes the window. For a tap, 0 is followed by 4 and 8 by 3.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ MEMBER,   0x6b7aba             @ u8 whose equipment the next window shows, 0 = the menu; the byte behind it: this window
    .equ PARTY,    0x4c94d2             @ u8 the characters as the menu lists them
    .equ NAME,     0x48be6c             @ "name", then the name of the table with the menus' texts
    .equ COUNT,    0x4c94a3             @ u8 how many

    .section .hook65, "ax"              @ 0x1eb1e4: everything is loaded; r4 = window, r5 = its step, r8 = the party's part
    bl    party_loaded
    .section .party_loaded, "ax"
party_loaded:
    ldr   r3, =MEMBER
    mov   r0, #0
    ldrb  r1, [r3]
    strh  r0, [r3]
    cmp   r1, #0
    beq   game_language                 @ the menu's own way
    ldr   r2, =COUNT
    ldrb  r2, [r2]
1:  cmp   r0, r2
    bhs   game_language                 @ a guest
    ldr   r12, =PARTY
    ldrb  r12, [r12, r0]
    cmp   r12, r1
    addne r0, r0, #1
    bne   1b
    strb  r1, [r3, #1]
    strb  r0, [r8, #0x64]               @ the one chosen
    mov   r3, #1
    strb  r3, [r8, #0x31]               @ the party is gone,
    add   r0, r4, #12032
    strb  r3, [r0, #236]                @ so are the figures
    mov   r0, #4
    strb  r0, [r5]
    ldr   r1, =NAME                     @ the figure takes a moment to load: say "Change Equipment" from the start
    add   r0, r1, #8
    mov   r2, #107
    bl    table_text
    mov   r1, r0
    add   r0, r4, #24
    bl    title_says
    mov   r1, #21
    add   r0, r4, #24
    bl    title_buttons
    add   r0, r4, #24
    bl    title_opens
    mov   r3, #1
    strb  r3, [r0, #0x36]               @ no need to wait for it
    b     party_window_rest
    .ltorg

    .section .hook66, "ax"              @ 0x1e9ea4: B in the equipment screen; r0 = the window's title
    bl    equipment_closes
    .section .equipment_closes, "ax"
equipment_closes:
    ldr   r1, =MEMBER
    ldrb  r1, [r1, #1]
    cmp   r1, #0
    beq   title_changes
    b     title_closes                  @ with its frame
    .ltorg

    .section .hook67, "ax"              @ 0x1eb51c: the equipment screen is gone; r5 = step
    bl    equipment_gone
    .section .equipment_gone, "ax"
equipment_gone:
    ldr   r1, =MEMBER
    ldrb  r1, [r1, #1]
    cmp   r1, #0
    beq   figure_gone
    bl    figure_gone
    mov   r0, #3
    strb  r0, [r5]
    b     party_window_rest
    .ltorg
