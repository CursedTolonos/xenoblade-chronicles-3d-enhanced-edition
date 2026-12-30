@ Xenoblade Chronicles 3D (EUR) - where the reconstruction screen comes to colony_tracker.c. r4 = the screen
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2

    .section .hook54, "ax"          @ 0x172ce0: choosing what to build, none of its buttons pressed
    b     colony_idle

    .section .colony_idle, "ax"
colony_idle:
    mov   r0, r4
    bl    colony_key
    add   sp, sp, #64
    pop   {r4, r5, r6, r7, r8, pc}
