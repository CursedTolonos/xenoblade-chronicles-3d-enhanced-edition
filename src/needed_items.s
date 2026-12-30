@ Xenoblade Chronicles 3D (EUR) - the gold colour of needed items, see needed_items.c.
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2

    .section .hook51, "ax"          @ 0x280ec8: the colour that a table gives for a time
    b     orb_colour

    .section .orb_colour, "ax"
orb_colour:                         @ (time, table, times, count) -> red << 24 | green << 16 | blue << 8 | alpha
    sub   r12, r1, #0x5f0000
    sub   r12, r12, #0xcf00
    sub   r12, r12, #0x70
    cmp   r12, #0x100               @ GOLD * 32 behind the four tables
    push  {r4, r5, r6, r7, r8, lr}
    bhs   orb_colour_rest
    sub   r1, r1, #0x80000
    bl    2f
    and   r1, r0, #0xff00           @ blue as red, red as blue
    and   r2, r0, #0xff000000
    bic   r0, r0, #0xff00
    bic   r0, r0, #0xff000000
    orr   r0, r0, r1, lsl #16
    orr   r0, r0, r2, lsr #16
    pop   {r4, r5, r6, r7, r8, pc}
2:  push  {r4, r5, r6, r7, r8, lr}
    b     orb_colour_rest
