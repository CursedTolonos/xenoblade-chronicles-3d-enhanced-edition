/* Functions of the European game that the patches call. The linker must resolve these: written as .equ, the
   assembler would encode the address itself as the branch distance. */
new_map_icon  = 0x2699c4;  /* (map, icon id, -1, pane name, s0 = x, s1 = y) */
to_map        = 0x269ab8;  /* (map, origin, position, s0 = scale) -> s0, s1 */
map_origin    = 0x269af0;  /* (map) -> s0, s1, s2 */
on_this_floor = 0x269b68;  /* (map, s0 = height) */
attach_pane   = 0x2f4b20;  /* (parent, child) */
get_s16       = 0x2f4b44;
row_count     = 0x2f4c20;
part_done     = 0x2fccb8;  /* (state, route 0 = A, part) -> 0 or 1 */
quest_state   = 0x2fcee4;  /* (quest) -> state */
get_u16       = 0x2fd02c;  /* (table, column name, row) */
get_u8        = 0x2fd060;
get_flag      = 0x2fd104;  /* (flag id) */
sprintf       = 0x2fe90c;
find_table    = 0x31967c;
next_row      = 0x406110;
last_routine  = 0x406c18;
get_player    = 0x2f300c;  /* (0) -> party leader */
mini_new_icon = 0x2f30bc;  /* (icon id, -1, pane name, s0, s1) */
mini_icon_a   = 0x3043dc;
mini_icon_b   = 0x159cfc;
mini_icon_c   = 0x305948;
mini_attach   = 0x2f2fe4;  /* (parent, child) */
mini_resume   = 0x428c90;
get_time      = 0x2fb18c;  /* (u16 *hour, u16 *minute) */
people_list   = 0x2c3e14;  /* () -> list of the people loaded */
copy_bytes    = 0x31aa0c;  /* (to, from, count) */
get_pad       = 0x2fe044;  /* () -> buttons: +0 held, +4 pressed */
categories_open   = 0x186760;  /* (quest list) */
draw_quest_list   = 0x2eb1c0;  /* (quest list) */
row_colour_resume = 0x187bf0;
play_sound    = 0x2ff7c4;  /* (2 = select) */
story_pointer = 0x1ff5e4;  /* (CMenuSymbolMark) */
add_label     = 0x2c3ee4;  /* (CMenuSymbolMark, icon id, position, head matrix or 0, follows a person, 0) */
no_arrow      = 0x425530;  /* the end of the arrow's draw function, 0x42531c */
show_pointer  = 0x2c4264;  /* rest of 0x2c4224: r4 = arrow, r4, r5, r6, lr on the stack */
turn_setting  = 0x423d4c;  /* () -> 1 = the mini-map turns with the camera */
keep_near     = 0x2db618;  /* (list of objects, position, 0, s0 = distance) */
map_picture   = 0x42b5bc;  /* (mini-map) */
draw_layout   = 0x2ff414;  /* (layout, screen, 0, 1) */
square_explored = 0x4243f0; /* (map, floor, square; all counted from 1) */
to_graphics   = 0x128a48;  /* (address, size): write the processor's changes to memory for the graphics chip */
set_velocity  = 0x1b89a0;  /* (body): +0x3d0, +0x3d4, +0x3d8 = how far it moves this frame */
allowed_buttons = 0x2dd288; /* () -> buttons the field may use */
show_hints    = 0x2cdefc;  /* (panel, row, row, row, row, row, 0): rows of MNU_kyeassign, 0 = none */
pad_number    = 0x3488b8;  /* () -> the pad in use */
pad_data      = 0x3e1edc;  /* (pad) -> +0 = buttons held, before the field's filter */
member_placed = 0x23c734;  /* continue loading the party's panels */
gains_placed  = 0x23c818;
get_text      = 0x2fbe20;  /* (table, column name, row) -> text */
to_wide       = 0x2feef8;  /* (text, to, room) */
set_hint_icon = 0x2ce92c;  /* (button hints, file name, line) */
table_text    = 0x2ffe9c;  /* (table name, column name, row) -> text */
set_label     = 0x2ffe4c;  /* (layout, pane name, text, 0) */
table_field   = 0x318a68;  /* (table, column name, row) -> number, or a text's address */
place_cursor  = 0x264b0c;  /* the Options menu from here on: (menu) */
bar_size      = 0x2ead28;  /* (scroll bar, rows shown, rows in all) */
bar_place     = 0x2eacc4;  /* (scroll bar, first row shown) */
play_arrow    = 0x2e68cc;  /* (arrows left and right of a value) */
use_settings  = 0x28e5bc;  /* (64 bytes, 1) */
clear_bytes   = 0x315910;  /* (address, count) */
joined        = 0x2e4a84;  /* (character) -> 1 = in the party */
story_chapter = 0x2fd714;
character     = 0x2ebc38;  /* (character) -> its data */
live_character = 0x2e1f88; /* (character) -> the one walking around, or 0 */
game_set_level = 0x2aed0c; /* (its data, level) */
copy_status   = 0x2ae87c;  /* (to, from) */
with_equipment = 0x2e61f4; /* (its data, 0) */
game_add_coins = 0x3abe4c; /* (its data, count) */
game_add_exp  = 0x2dd308;  /* (its data, EXP, AP, SP) */
game_new_party = 0x346a48;
show_gain     = 0x23d398;  /* (party panel, EXP, AP, SP) */
fighter       = 0x2ce898;  /* (object) -> what fights, or 0 */
find_object   = 0x2ed0a8;  /* (handle) */
art_in_slot   = 0x2c7548;  /* (somebody's Arts, slot from 0) */
has_status    = 0x2c4fa8;  /* (states, status) */
battle        = 0x2ed160;
current_vision = 0x2ed12c; /* (battle) -> or 0 */
aim_hit       = 0x28af8c;  /* (battle, attacker, target, hit): draws the chances and sets where the hit comes from */
item_at       = 0x2e8c28;  /* (item type, place) -> the item in the bag, or 0 */
item_handler  = 0x2f9d34;
item_set      = 0x2f9bc8;  /* (place in the bag, item id, count) */
learn_art     = 0x3ab530;  /* (a character's data, pc_arts row) */
achievement   = 0x2f6dfc;
table_number  = 0x2fa8d4;  /* (table name, column, row) -> 0 to 255 */
box_text      = 0x2fb3d8;  /* (message box, text, second line or 0) */
box_buttons   = 0x2fb248;  /* (message box, 1 = to close) */
box_open      = 0x2fb21c;
load_arts_screen = 0x434f1c;
box_close     = 0x2fbc78;
open_area_map = 0x1b5c98;  /* () : if a menu may be opened now */
area_map_window = 0x20df1c; /* (parent, font) -> window */
time_window   = 0x1e9300;  /* the same */
time_changed  = 0x2fb0d8;  /* (u8 *picker): show the time it has now */
choice_window = 0x211e9c;  /* (question, choice, choice) */
message_window = 0x2fabdc; /* (text, 0, 0) */
pause_field   = 0x2fe410;  /* (1 = the world stands still, as in menus) */
skip_travel   = 0x2cca7c;  /* (landmark, 0) */
field_state   = 0x2db900;
other_pad     = 0x2ffe30;  /* (-1) */
bag_count     = 0x2f9f98;  /* (item) */
item_kind     = 0x2fd1f4;  /* (item) -> ITM_itemlist's itemType */
item_row      = 0x2f9b0c;  /* (item) -> ITM_itemlist's itemID */
collected     = 0x24d6fc;  /* (ITM_collectlist row) -> 1 = in the Collectopaedia */
orb_colour_rest = 0x280ecc; /* behind the "push" of 0x280ec8 */
bag_item      = 0x2e4aa4;  /* (list of the bag, place on the page) -> item */
bag_a         = 0x2ef5b4;  /* (the list's data): the A button */
bag_done      = 0x2f0908;  /* ends bag_a with the sound for a new window */
bag_steps_done = 0x2f13d0;
box_choices   = 0x2f9488;  /* (message box, yes, no) */
item_name     = 0x2f99b0;  /* (item) -> text */
money         = 0x2fa0e8;
same_floor    = 0x264630;  /* (any, s0 = height) -> 1 = the party is on this floor */
party_member  = 0x2ebc5c;  /* (place in the menu) -> character */
gear_at       = 0x2d8ef0;  /* (the equipment screen's items, cell of the page) -> item, or 0 */
item_type     = 0x2fd1f4;  /* (item) -> 2 = weapon, 3 = gem, 4 to 8 = armour from head to feet */
item_row      = 0x2f9b0c;  /* (item) -> its row in the table of its type */
list_gear     = 0x2333f8;  /* (rows, item type, character, item type): fills the list of gear */
put_on        = 0x2931ec;  /* (a character's data, part, place in the bag or -1) */
put_on_feet   = 0x2e8bbc;  /* (a character's data, place) */
worn_status   = 0x2e8b88;  /* (a character's data): its values for the one walking around */
list_landmarks = 0x43bd40; /* (the lower screen of the area map) */
dress         = 0x2e8a34;  /* (the one walking around, 0): loads the parts of the figure anew */
item_model    = 0x39a414;  /* (character, item, 0) -> model */
armour_model_2 = 0x2c2ce8; /* the second instructions of functions that look.s goes in front of */
worn_model_2  = 0x2c2cac;
paint_grid_2  = 0x2d80d4;
paint_list_2  = 0x2e7800;
store_take    = 0x157fd8;  /* (a store for pictures, size, alignment) -> memory, or 0 */
shared_store_take = 0x317b10; /* (number of a store, size, alignment) -> memory, or 0 */
party_now     = 0x2ebc20;  /* () -> [1 + place] = character, 0 = nobody */
party_window  = 0x1afb28;  /* (parent, font) -> window of the Party menu */
game_language = 0x319734;
title_says    = 0x18c4f8;  /* (title of a window, text) */
title_buttons = 0x2ed714;  /* (title of a window, number of the row of buttons at the bottom) */
title_opens   = 0x2f1720;  /* (title of a window), keeps r3 */
title_changes = 0x2d2c58;  /* the same: its text goes, */
title_closes  = 0x2ef594;  /* or all of it */
figure_gone   = 0x2cc51c;  /* (the equipment screen's figure) */
party_window_rest = 0x1eb8fc; /* what the window of the Party menu does in every frame, whatever its step */
make_labels   = 0x403b5c;  /* (labels of the area map) */
landmark_at_cursor = 0x4055d8; /* (map) -> landmark, or 0 */
on_screen     = 0x2fe8a8;  /* (pane) -> s0, s1 = place seen from the middle of the screen */
affinity      = 0x2d3720;  /* (character, character) */
set_colour    = 0x2ed31c;  /* (layout, pane name, RGBA) */
