"""Where the exits of each area lead. Places and story ranges come from the game's own exit marks (MNU_mappoint, type 5);
the destinations from the calls setMapJumpArea, setWarpArea and mapJump in script/en/XXXXf.sb. Areas as in FLD_maplist."""
EXITS = {                                        # (area, x, y, z of the mark): area behind it
    (2, -871, 112, -20): 3, (2, -829, 182, -360): 3,                                    # Colony 9
    (3, 56, -1, -1): 2, (3, -3, 23, -290): 2, (3, -413, 149, -128): 4,                  # Tephra Cave
    (4, -77, -5, 44): 3, (4, 3115, 253, 552): 5,                                        # Bionis' Leg
    (5, 306, -105, -871): 4, (5, -168, 200, -197): 6, (5, 123, -37, 901): 7,            # Colony 6
    (6, 239, 0, -264): 5,                                                               # Ether Mine
    (7, -24, 0, -165): 5, (7, 1370, 329, 619): 25,                                      # Satorl Marsh
    (8, -844, 25, -432): 25, (8, -595, -8, -1020): 16, (8, 1170, -23, -195): 9, (8, -265, -27, -820): 12,       # Makna Forest
    (9, 0, -16, -145): 8, (9, 13, 226, 72): 12,                                         # Frontier Village
    (11, -33, 3, 0): 12,                                                                # High Entia Tomb
    (12, 1834, 57, -99): 13, (12, 3054, 35, -2): 11, (12, 1834, 55, 113): 8, (12, -949, 350, 39): 14,           # Eryth Sea
    (13, -341, -6, 0): 12, (14, 258, -53, -260): 12, (15, 116, -35, 3): 25,             # Alcamoth, Prison Island
    (16, 86, 0, 125): 8, (16, -3700, -1861, -465): 17,                                  # Valak Mountain
    (17, 2350, 237, -980): 16, (17, -472, -85, 312): 18, (18, 165, 4, 16): 17,          # Sword Valley, Galahad Fortress
    (19, -1683, 161, 640): 21, (21, 328, -6, -513): 19, (21, -323, 2138, 1467): 24,     # Fallen Arm, Mechonis Field
    (23, -125, 1, 185): 24, (24, -590, 204, 0): 23, (24, 80, 652, 0): 27, (24, 251, -39, 0): 21, (27, 28, 1, 0): 24,    # Agniratha, Central Factory, Mechonis Core
    (25, -40, -11, 215): 7, (25, 481, 548, -13): 8, (25, 211, 137, -503): 15}           # Bionis' Interior
