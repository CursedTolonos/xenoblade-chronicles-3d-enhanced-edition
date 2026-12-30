@ Xenoblade Chronicles 3D (EUR) - where the bag's list comes to sell_warning.c. r4 = the list's data
    .syntax unified
    .arm
    .cpu mpcore
    .fpu vfpv2

    .section .hook52, "ax"          @ 0x2efff0: A with the amount chosen
    bl    may_sell
    .section .hook53, "ax"          @ 0x2f1284: a question has closed
    bl    answered

    .section .may_sell, "ax"
may_sell:
    push  {r4, lr}
    mov   r0, r4
    bl    sell_question
    cmp   r0, #0
    pop   {r4, lr}
    bne   bag_done
    ldrb  r0, [r5, #0x45]
    bx    lr

    .section .answered, "ax"
answered:
    push  {r4, lr}
    mov   r0, r4
    bl    sell_answer
    cmp   r0, #0
    pop   {r4, lr}
    bne   bag_steps_done
    ldrb  r0, [r4, #0x560]
    bx    lr
