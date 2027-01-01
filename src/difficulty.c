/* Xenoblade Chronicles 3D (EUR) - Casual Mode and Expert Mode, as in the Definitive Edition, and the Options menu.

   Both are ordinary settings, and so is Keep Battle Music (see battle_music.s): three more rows in the game's Options menu,
   kept in three unused bytes of the 64 the game saves for its settings. This file holds that menu's logic (the game had one
   copy of the same few lines for every row; the space of those copies is where the new code lives) and Expert Mode. Casual
   Mode is one multiplication, in difficulty.s.

   Expert Mode: EXP from quests, landmarks and achievements is held back for each character. With it, levels can be raised
   and lowered in rows below the setting. The amounts are saved in space the game leaves empty in each character's data. */
typedef unsigned char u8;
typedef unsigned short u16;

/* the game */
int  sprintf(char *to, const char *format, ...);
void set_label(void *layout, const char *pane, const char *text, int);
const char *table_text(const char *table, const char *column, int row);
int  table_field(void *table, const char *column, int row);
void place_cursor(u8 *menu);
void bar_size(u8 *bar, int shown, int rows);
void bar_place(u8 *bar, int first);
void play_arrow(u8 *arrow);
void play_sound(int);
void use_settings(const u8 *from, int);
void clear_bytes(u8 *at, int count);
void copy_bytes(void *to, const void *from, int count);
int  joined(int id);
int  story_chapter(void);
u8  *character(int id);             /* its data */
u8  *live_character(int id);        /* walking around, or 0 */
void game_set_level(u8 *data, int level);   /* from the start level up, one by one; teaches the arts */
void copy_status(u8 *to, const u8 *from);
void with_equipment(u8 *data, int);        /* works out the final values */
void game_add_coins(u8 *data, int count);  /* affinity coins: one for each level */
void game_add_exp(u8 *data, int exp, int ap, int sp);
void show_gain(void *panel, int exp, int ap, int sp);
void game_new_party(void);

#define SETTINGS     ((u8 *)0x57eb54)
#define CHOSEN       ((u8 *)0x610f50)     /* the menu's copy, until the changes are applied */
#define CASUAL       0x26
#define EXPERT       0x27
#define KEEP_MUSIC   0x28
#define CATEGORIES   ((const u16 *)0x4cda38)
#define NAMES        ((const u16 *)0x4cda5c)
#define CHOICES      ((const u16 *)0x4cda80)
#define COUNTS       ((const u8 *)0x4cdb58)
#define LINES        ((const u8 *)0x4cdb6a)
#define LEVEL_TABLE  (*(void **)0x4c5804)
#define PEOPLE_TABLE (*(void **)0x4c57b8)
#define HELD_BACK    ((int *)0x6b7b00)    /* EXP, one for each character */
#define LEVEL        ((u8 *)0x6b7b40)     /* chosen in the menu */
#define JUST_HELD    (*(int *)0x6b7b60)   /* while the game takes note of a reward: EXP of it that is held back */
#define MET          ((u8 *)0x6b7b70)     /* see named_monsters.c */
#define LOOK         ((u16 *)0x6b7a00)    /* see look.c */
#define HIGHEST      ((u8 *)0x6b7b50)     /* before a level was lowered: no second coin up to there */
#define OLD_ROWS     18
#define ROWS         21
#define TEXTS        124                  /* new lines in MNU_main: Difficulty, Casual Mode, Expert Mode, Levels */
#define MUSIC        128                  /* and: Music, Keep Battle Music */
#define PEOPLE       8
#define SHOWN        7

/* menu object: +28 layout, +41 state, +44 cursor, +45 first row shown, +46 rows left out at the top, +47 changing a value,
   +49 closing, +50 answer, +53 0 = title screen, +56 scroll bar, +144 arrows, +168 question */
#define LAYOUT(m)    (*(u8 **)((m)+28))
#define ROW(m)       ((m)[44]+(m)[45]+(m)[46])

const u8 setting_at[ROWS] = {28, 33, 35, 34, 36, 37, 0, 1, 2, 3, 4, 5, 6, 7, 17, 48, 50, 49, KEEP_MUSIC, CASUAL, EXPERT};

static const char NAME[] = "name", HELP[] = "help", MAIN[] = "MNU_main";

static int member(int id) { return joined(id) && !(id == 3 && story_chapter() >= 29); }

static u8 *status(int id) { u8 *p = live_character(id); return p ? p : character(id)+0x17c; }
#define TOTAL(s)     (*(int *)((s)+0x1600))         /* with EXP(s): all EXP ever earned; only for show */
#define EXP(s)       (*(int *)((s)+0x1604))
#define LEVEL_OF(s)  (*(int *)((s)+0x1650))

static int exp_for(int level) { return table_field(LEVEL_TABLE, "level_exp", level); }

static int left_after(int id, int level) {          /* EXP held back once the character has that level */
    u8 *s = status(id); int now = LEVEL_OF(s), left = HELD_BACK[id];
    if (level == now) return left;
    left += EXP(s);
    for (; now > level; now--) left += exp_for(now);
    while (now < level) left -= exp_for(++now);
    return left;
}

static int rows(u8 *m) {
    int n = ROWS, id;
    if (m[53] && CHOSEN[EXPERT]) for (id = 1; id <= PEOPLE; id++) n += member(id);
    return n-m[46];
}

static int who(int row) {
    int id;
    for (id = 1; id < PEOPLE; id++) if (member(id) && row-- == ROWS) break;
    return id;
}

static u8 *pane(void *layout, const char *name) {
    u8 *root = *(u8 **)((u8 *)layout+16);
    return ((u8 *(*)(u8 *, const char *, int))(*(void ***)root)[14])(root, name, 1);
}

static void show(void *layout, const char *name, int on) { u8 *p = pane(layout, name); p[0xbb] = (p[0xbb] & ~1) | on; }

static const char *text(const char *column, int row) { return table_text(MAIN, column, row); }

static int category(int row) { return row < OLD_ROWS ? CATEGORIES[row] : row == OLD_ROWS ? MUSIC : row == OLD_ROWS+1 ? TEXTS : row == ROWS ? TEXTS+3 : 0; }

static int name_row(int row) { return row < OLD_ROWS ? NAMES[row] : row == OLD_ROWS ? MUSIC+1 : row < ROWS ? TEXTS+row-OLD_ROWS : TEXTS+3; }

static const char *row_name(int row) {
    return row < ROWS ? text(NAME, name_row(row)) : (const char *)table_field(PEOPLE_TABLE, NAME, who(row));
}

int menu_value(u8 *m, int row) { return row < ROWS ? CHOSEN[setting_at[row]] : LEVEL[who(row)]; }

void menu_draw(u8 *m) {
    void *layout = LAYOUT(m); char s[96]; int i, row, c, value;
    for (i = 1; i <= SHOWN; i++) {
        row = m[45]+m[46]+i-1; c = category(row);
        sprintf(s, "pic_cat%02d", i); show(layout, s, c != 0);
        if (c) { sprintf(s, "txt_cat%02d", i); set_label(layout, s, text(NAME, c), 0); }
        sprintf(s, "txt_head%02d", i); set_label(layout, s, row_name(row), 0);
        value = menu_value(m, row);
        sprintf(s, "%s %d", table_text("MNU_sysmes", NAME, 76), value);        /* "LV" */
        sprintf(s+16, "txt_btn%02d", i);
        set_label(layout, s+16, row < ROWS ? text(NAME, row < OLD_ROWS ? CHOICES[row*6+value] : 88-value) : s, 0);
        sprintf(s, "pic_bcln%02d", i); show(layout, s, row < OLD_ROWS ? LINES[row] : c != 0);
    }
    row = ROW(m);
    for (i = row; !(c = category(i)); i--);
    set_label(layout, "mgi_txt_cat0_00", text(NAME, c), 0);
    set_label(layout, "mgi_txt_head_00", row_name(row), 0);
    if (row >= ROWS) {
        i = who(row); value = LEVEL[i]; c = 0;
        if (value < 99) { u8 *p = status(i); c = exp_for(value+1); if (value == LEVEL_OF(p)) c -= EXP(p); }
        sprintf(s, text(HELP, TEXTS+3), left_after(i, value), c);
    }
    set_label(layout, "txt_comment", row < ROWS ? text(HELP, name_row(row)) : s, 0);
}

static void refresh(u8 *m) { bar_size(m+56, SHOWN, rows(m)); bar_place(m+56, m[45]); }

static void present_levels(u8 *m) { int id; for (id = 1; id <= PEOPLE; id++) LEVEL[id] = m[53] && member(id) ? LEVEL_OF(status(id)) : 0; }

void menu_open_bar(u8 *bar) { u8 *m = bar-56; present_levels(m); bar_size(bar, SHOWN, rows(m)); }

void menu_defaults(u8 *m) {                         /* "Restore default settings": all three off, so the level rows go */
    int last = rows(m)-SHOWN;
    present_levels(m);
    if (m[45] > last) m[45] = last;
    refresh(m); menu_draw(m); place_cursor(m);
}

static void change(u8 *m, int step) {
    int row = ROW(m), v; u8 *arrows = m+144; void *layout = *(void **)(m+152);
    show(layout, "pic_arw00_l01", step < 0); show(layout, "pic_arw00_r01", step > 0);
    if (row < ROWS) {
        int n = row < OLD_ROWS ? COUNTS[row] : 2; u8 *p = CHOSEN+setting_at[row];
        if (row >= 8 && row <= 11) step = -step;    /* speeds: listed from the fastest */
        v = *p+step; *p = v < 0 ? n-1 : v >= n ? 0 : v;
        if (row == ROWS-1) refresh(m);
    } else {
        int id = who(row); v = LEVEL[id]+step;
        if (v <= 99 && v >= table_field(PEOPLE_TABLE, "lv", id) && left_after(id, v) >= 0) LEVEL[id] = v;
    }
    menu_draw(m); play_arrow(arrows);
}

static int ready(u8 *m) { return (m[41] == 3 || m[41] == 9) && !m[49]; }

static void moved(u8 *m) { menu_draw(m); place_cursor(m); bar_place(m+56, m[45]); play_sound(1); }

static void up_down(u8 *m, int step) {
    int n = rows(m), at = m[44]+step, first = m[45];
    if (!ready(m)) return;
    if (m[220]) {                                   /* yes or no */
        if (!m[222]) return;
        m[50] ^= 1; place_cursor(m); play_sound(1); return;
    }
    if (m[47]) return;
    if (at < 0) { at = 0; if (--first < 0) { first = n-SHOWN; at = SHOWN-1; } }
    else if (at >= SHOWN) { at = SHOWN-1; if (++first > n-SHOWN) first = at = 0; }
    m[44] = at; m[45] = first; moved(m);
}

static void left_right(u8 *m, int step) {
    int last = rows(m)-SHOWN, first = m[45]+step*SHOWN, at;
    if (!ready(m) || m[220]) return;
    if (m[47]) { change(m, step); play_sound(1); return; }
    if (first < 0) { at = first+SHOWN-1; m[44] = at < 0 ? 0 : at; first = 0; }
    else if (first > last) { at = first-last; m[44] = at >= SHOWN ? SHOWN-1 : at; first = last; }
    m[45] = first; moved(m);
}

void menu_up(u8 *m)    { up_down(m, -1); }
void menu_down(u8 *m)  { up_down(m, 1); }
void menu_left(u8 *m)  { left_right(m, -1); }
void menu_right(u8 *m) { left_right(m, 1); }

static int new_level(int id) { int v = LEVEL[id]; return CHOSEN[EXPERT] && v && v != LEVEL_OF(status(id)) ? v : 0; }

int menu_changed(u8 *m) {
    int i;
    for (i = 0; i < ROWS; i++) if (CHOSEN[setting_at[i]] != SETTINGS[setting_at[i]]) return 1;
    for (i = 1; i <= PEOPLE; i++) if (new_level(i)) return 1;
    return 0;
}

static int sum(int a, int b) { a += b; return a > 99999999 ? 99999999 : a; }     /* the game's own limit */

static void set_level(int id, int level) {
    static const char column[5][4] = {"lv", "hp", "str", "agi", "eth"};
    u8 *data = character(id), *s = status(id), *base = s+0x1650; int left = left_after(id, level), top = LEVEL_OF(s), v[5], i;
    if (top < HIGHEST[id]) top = HIGHEST[id];
    /* for somebody walking around the game takes the values it starts from out of that one */
    for (i = 0; i < 5; i++) v[i] = table_field(PEOPLE_TABLE, column[i], id);
    *(int *)base = v[0]; ((float *)base)[4] = v[1]; for (i = 2; i < 5; i++) ((short *)base)[12+i] = v[i];
    TOTAL(s) = sum(TOTAL(s), EXP(s)); EXP(s) = 0;
    if (s != data+0x17c) copy_status(data+0x17c, s);
    game_set_level(data, level);
    ((float *)base)[1] = ((float *)base)[4];        /* full HP */
    with_equipment(data, 0);
    base += 0x194; ((float *)base)[1] = ((float *)base)[4];
    if (level > top) game_add_coins(data, level-top);
    HIGHEST[id] = top; HELD_BACK[id] = left;
}

void menu_apply(const u8 *from, int one) {
    int id, v;
    use_settings(from, one);
    for (id = 1; id <= PEOPLE; id++) if ((v = new_level(id))) set_level(id, v);
}

void level_coin(u8 *data, int count) { if (*(int *)(data+0x17cc) > HIGHEST[*(u16 *)data]) game_add_coins(data, count); }

void add_exp(u8 *data, int exp, int ap, int sp) {   /* EXP that does not come from a battle */
    int id = *(u16 *)data;
    if (SETTINGS[EXPERT] && (id != 3 || story_chapter() < 29)) {        /* the game's own rule for the first Fiora */
        u8 *s = status(id);
        HELD_BACK[id] = sum(HELD_BACK[id], exp); TOTAL(data+0x17c) = TOTAL(s) = sum(TOTAL(s), exp); JUST_HELD = exp; exp = 0;
    }
    game_add_exp(data, exp, ap, sp);
    JUST_HELD = 0;
}

void gain(void *panel, int exp, int ap, int sp) { show_gain(panel, exp+JUST_HELD, ap, sp); }      /* the numbers over the party's panels */

void new_party(void) { int i; for (i = 1; i < 14; i++) HELD_BACK[i] = HIGHEST[i] = 0; for (i = 0; i < 32; i++) MET[i] = 0; for (i = 0; i < 54; i++) LOOK[i] = 0; game_new_party(); }

void save_held_back(u8 *empty, int count, int id) {
    clear_bytes(empty, count); *(int *)(empty+3) = HELD_BACK[id]; empty[7] = HIGHEST[id];
    if (id == 1) for (int i = 0; i < 32; i++) empty[11+i] = MET[i];
    if (id < 9) copy_bytes(empty+43, LOOK+id*6, 12);
}
