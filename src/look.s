@ Xenoblade Chronicles 3D (EUR) - where the game asks for a figure's parts, and the equipment screen's hooks (look.c)
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2
    .equ LOOK,     0x6b7a00             @ u16 [who * 6 + part]
    .equ ARMOUR,   636                  @ items from 637 on are armour: item = row of ITM_equiplist + 636
    .equ KEY_ZL,   0x08000000

@ r12 = the item shown by character \who in place of the one worn, flags: 0 = none. \n = part of the body
    .macro shown who, n
    ldr   r12, =LOOK
    add   r12, r12, \who, lsl #3
    add   r12, r12, \who, lsl #2
    add   r12, r12, \n, lsl #1
    ldrh  r12, [r12]
    cmp   r12, #0
    .endm

    .section .hook55, "ax"              @ 0x2c2ce4: (character, armour, 1 + part) -> its model
    b     look_armour
    .section .look_armour, "ax"
look_armour:
    cmp   r0, #8
    bhi   1f
    subs  r3, r2, #1
    bmi   1f
    shown r0, r3
    subne r1, r12, #ARMOUR
1:  mov   r3, #0
    push  {r4, r5, r6, r7, r8, r9, r10, lr}
    b     armour_model_2
    .ltorg

    .section .hook56, "ax"              @ 0x2c2ca8: (a character's data, part) -> the model of the item worn there
    b     look_item
    .section .look_item, "ax"
look_item:
    ldrh  r3, [r0]
    cmp   r3, #8
    bhi   1f
    shown r3, r1
    movne r0, r3
    movne r1, r12
    movne r2, #0
    bne   item_model
1:  add   r2, r0, r1, lsl #1
    b     worn_model_2
    .ltorg

    .section .hook57, "ax"              @ 0x29d47c: the weapon of a figure in the field; r5 = data, r6 = character
    bl    look_weapon
    .section .look_weapon, "ax"
look_weapon:
    ldrh  r0, [r5, #12]
    cmp   r6, #8
    bxhi  lr
    mov   r1, #5
    shown r6, r1
    movne r0, r12
    bx    lr
    .ltorg

    .section .hook63, "ax"              @ 0x290c2c: the weapon to load ahead; r8 = data, r4 = character
    bl    look_weapon_ahead
    .section .look_weapon_ahead, "ax"
look_weapon_ahead:
    ldrh  r0, [r8, #24]
    cmp   r4, #8
    bxhi  lr
    mov   r1, #5
    shown r4, r1
    movne r0, r12
    bx    lr
    .ltorg

    .section .hook58, "ax"              @ 0x202964: the weapon of a figure in a menu; r9 = character
    bl    look_menu_weapon
    .section .look_menu_weapon, "ax"
look_menu_weapon:
    uxth  r0, r0
    cmp   r9, #8
    bxhi  lr
    mov   r1, #5
    shown r9, r1
    movne r0, r12
    bx    lr
    .ltorg

    .section .hook59, "ax"              @ 0x1e9c68: the equipment screen, none of its other buttons pressed; r0 = pressed
    bl    look_idle
    .section .look_idle, "ax"
look_idle:
    tst   r0, #KEY_ZL
    beq   1f
    push  {r0, lr}
    ldr   r0, [sp, #12]                 @ the screen, kept in the caller's [sp, #4]
    bl    look_key
    cmp   r0, #0
    pop   {r0, lr}
    ldrne pc, =0x1e9fe0                 @ as after putting something on: the figure fades out and is loaded again
1:  tst   r0, #0x200
    bx    lr
    .ltorg

    .section .hook60, "ax"              @ 0x2d80d0: paints the list of gear
    b     look_paint_grid
    .section .look_paint_grid, "ax"
look_paint_grid:
    push  {r0, r1, r2, lr}
    bl    look_in_grid
    pop   {r0, r1, r2, lr}
    push  {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    b     paint_grid_2

    .section .hook61, "ax"              @ 0x2e77fc: paints the list of the parts of the body
    b     look_paint_list
    .section .look_paint_list, "ax"
look_paint_list:
    push  {r0, r1, r2, lr}
    bl    look_in_list
    pop   {r0, r1, r2, lr}
    push  {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    b     paint_list_2

    .section .look_load, "ax"           @ from load_one (difficulty.s): r4 = what was saved, r6 = the character
    .global look_load
look_load:
    cmp   r6, #8
    bxhi  lr
    ldr   r2, =LOOK
    add   r2, r2, r6, lsl #3
    add   r2, r2, r6, lsl #2
    ldr   r0, [r4, #748]
    str   r0, [r2]
    ldr   r0, [r4, #752]
    str   r0, [r2, #4]
    ldr   r0, [r4, #756]
    str   r0, [r2, #8]
    bx    lr
    .ltorg
