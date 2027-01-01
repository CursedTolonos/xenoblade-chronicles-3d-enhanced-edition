@ Xenoblade Chronicles 3D (EUR) - Keep Battle Music: the music of a fight goes on during a vision.
@ In a fight the game chooses the track anew all the time. While a vision is there, a flag makes it take "Visions of the Future".
@ With the setting on (a row in the Options menu, see difficulty.c), only this choice does not see the flag.
    .syntax unified
    .arm
    .cpu mpcore
    .equ keep_music,    0x57eb7c    @ settings + 0x28
    .equ VISION,        8

    .section .hook71, "ax"          @ 0x348f70: the last step of the choice
    bl    music_flags

    .section .text.music_flags, "ax"
music_flags:                        @ r11 = the flags; r0 to r3 are free -> r0 = what the choice sees
    ldr   r0, [r11]
    ldr   r1, =keep_music
    ldrb  r1, [r1]
    cmp   r1, #0
    bicne r0, r0, #VISION
    bx    lr
    .ltorg
