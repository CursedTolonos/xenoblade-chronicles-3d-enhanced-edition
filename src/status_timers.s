@ Xenoblade Chronicles 3D (EUR) - Break, Topple, Daze and Sleep: where status_timers.c ties into the enemies' HP gauges.
    .syntax unified
    .arm
    .section .hook46, "ax"          @ 0x1f9bf8: the status icon of an enemy is chosen and in its place
    b     icon_done

    .section .text.icon_done, "ax"
icon_done:                          @ r5 = who fights, r6 = which of four statuses, 4 = none; r7 = the icon
    cmp   r6, #4
    bhs   1f
    add   r2, sp, r6
    ldrb  r2, [r2, #16]
    mov   r0, r7
    mov   r1, r5
    bl    status_time
1:  add   sp, sp, #20
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, pc}
