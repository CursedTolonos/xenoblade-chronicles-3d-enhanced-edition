@ Xenoblade Chronicles 3D (EUR) - Arts Manuals used by the Arts screen: where arts_manuals.c ties into it.
    .syntax unified
    .arm
    .section .hook47, "ax"          @ 0x1ad9f0: the Arts menu opens, bl 0x434f1c (r0 = the screen: loads its files)
    bl    before_arts_screen
    .section .hook48, "ax"          @ 0x435794: it has moved in, an unused instruction; r0 = the screen, needed after it
    bl    tell_studied

    .section .text.before_arts_screen, "ax"
before_arts_screen:
    push  {r4, lr}
    mov   r4, r0
    bl    study_manuals
    mov   r0, r4
    pop   {r4, lr}
    b     load_arts_screen
