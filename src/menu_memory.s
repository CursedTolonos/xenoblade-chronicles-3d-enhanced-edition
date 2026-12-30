@ Xenoblade Chronicles 3D (EUR) - room for the mod's marks in the menus
@
@ Each menu screen has a small store for its pictures that is just large enough for the game's own. A mark that no longer fits
@ there made the game stop (first seen in the Party menu). Now it comes from the store that all menus share; the game gives
@ such pieces back by itself when the screen is closed.
    .syntax unified
    .arm
    .cpu mpcore

    .section .hook62, "ax"              @ 0x166f08: (the screen's store, size, 4) -> the piece, or 0
    b     menu_memory
    .section .menu_memory, "ax"
menu_memory:
    push  {r1, lr}
    bl    store_take
    pop   {r1, lr}
    cmp   r0, #0
    bxne  lr
    ldr   r2, =0x4ce860                 @ the menus' layout library
    ldr   r2, [r2]
    ldr   r0, [r2, #0x1dc]              @ the number of the shared store
    ldr   r2, [r2, #460]
    b     shared_store_take
    .ltorg
