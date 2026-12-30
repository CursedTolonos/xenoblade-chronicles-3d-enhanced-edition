@ Xenoblade Chronicles 3D (EUR) - where the game calls landmarks.c
    .syntax unified
    .arm
    .cpu mpcore

    .section .hook70, "ax"              @ 0x43c89c: (window), the last step of making the lower screen
    b     count_landmarks
