@ Xenoblade Chronicles 3D (EUR) - Art bonus hints: where art_hints.c ties into the Arts bar.
    .syntax unified
    .arm
    .section .hook44, "ax"          @ 0x1f7184: the bar is up to date, next its cursor layout (r0) is
    bl    bar_done

    .section .text.bar_done, "ax"
bar_done:                           @ r5 = the bar; r0-r3 are free
    mov   r0, r5
    b     art_hints
