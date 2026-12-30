@ Xenoblade Chronicles 3D (EUR) - where the game calls area_map.c; collected_here is called in map_target_spots.s
    .syntax unified
    .arm
    .cpu mpcore

    .section .hook68, "ax"              @ 0x439c54: (labels)
    bl    labels_made

    .section .hook69, "ax"              @ 0x262030: (map) -> landmark
    bl    under_cursor
