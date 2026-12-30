/* Xenoblade Chronicles 3D (EUR) - follow the next step of rebuilding Colony 6 like a quest: START on Housing, Commerce, Nature or
   Special on the reconstruction screen. Its line on the bottom screen counts the materials, a tap on it lists them with the place to
   find each, the flag and arrow lead to the nearest area with something still missing, and what lies around there glows gold.

   The game's number for the tracked quest holds 1502 + what is built: the status of such a "quest" is the level it has, 0 to 5.
   So it is saved like a tracked quest, a finished level leads on to the next one, and tables made for quests work for it, too. */
typedef unsigned char u8;
typedef unsigned short u16;

void *find_table(const char *name);
const char *table_text(const char *table, const char *column, int row);
const char *mod_text(int row);                     /* texts.c */
int  bag_count(int item);
int  item_kind(int item);
const char *item_name(int item);
int  colony_level(int what);                       /* sell_warning.c */
int  story_chapter(void);
int  money(void);
int  sprintf(char *to, const char *format, ...);
void message_window(const char *text, int, int);
u8  *get_pad(void);
void play_sound(int);
void dot(u8 *root, int icon, const char *parent, const char *name, float x, float y, float size, int shown);      /* reminder_dots.c */

#define PIECE      __attribute__((noinline))       /* small pieces fit into the free places */
#define FIRST      1502
#define TRACKED    ((u16 *)(*(u8 **)0x4c6560+80))
#define AREA       (*(u8 *)0x4c58ac)               /* the party is in */
#define COLONY_6   5
#define TITLE      ((char *)0x6b7840)              /* 48 bytes */
#define TEXT       ((char *)0x6b7870)              /* 400 bytes */
#define PAGE       (*(u8 *)0x6b7ab9)               /* of the list, to open next */
#define KEY_START  0x200
#define FLAG       7                               /* row of SYS_iconlist */
#define LINES      6                               /* the message window has room for */

typedef struct { u8 item[2], count; } Need;        /* CL6_materiallist: price / 100, then five of these; 20 bytes for each step */
typedef struct { u16 monster; u8 area, note; } Find;       /* MNU_col6find, see build_data.py. note: for a monster 1 = in rain, 2 = at
                                                      night, 3 = by day; else the level of Special that brings it to Colony 6 later */

static PIECE u8 *step_row(const char *name, int step)
{
    u8 *table = find_table(name);
    return table+*(u16 *)(table+14)+step*20;
}
#define NEEDS(step) ((Need *)(step_row("CL6_materiallist", step)+2))

PIECE int colony_step(void)                        /* the step that is tracked: 0 to 19, or -1 */
{
    int what = *TRACKED-FIRST;
    if ((unsigned)what > 3) return -1;
    int level = colony_level(what);
    if (level < 5) return what*5+level;
    *TRACKED = 0;                                  /* all built */
    return -1;
}

static PIECE int has(Need *n)                      /* how many of those it wants are in the bag */
{
    int have = bag_count(n->item[0] | n->item[1] << 8);
    return have < n->count ? have : n->count;
}

static PIECE int area_now(Find *f)                 /* the areas of Mechonis close late in the story, then Colony 6 has what was there */
{
    return !f->monster && f->note && story_chapter() >= (f->area < 19 ? 321 : 342) ? COLONY_6 : f->area;
}

int colony_misses(int item)
{
    int step = colony_step();
    if (step < 0) return 0;
    Need *n = NEEDS(step);
    for (int i = 5; i; i--, n++)
        if ((n->item[0] | n->item[1] << 8) == item) return has(n) < n->count;
    return 0;
}

int colony_way(int area)                           /* -> 1 = the tracked step has to do with this area, and not with the party's own */
{
    int step = colony_step(), any = 0, there = 0;
    if (step < 0) return 0;
    Need *n = NEEDS(step);
    Find *f = (Find *)step_row("MNU_col6find", step);
    for (int i = 5; i; i--, n++, f++) {
        if (has(n) == n->count) continue;
        int at = area_now(f);
        if (at == AREA) return 0;
        any = 1;
        if (at == area) there = 1;
    }
    return any ? there : area == COLONY_6;
}

const char *colony_title(void)                     /* its line on the bottom screen, or 0 */
{
    int step = colony_step(), have = 0, all = 0;
    if (step < 0) return 0;
    int what = step*205 >> 10, level = step-what*5+1;       /* step / 5 */
    Need *n = NEEDS(step);
    for (int i = 5; i; i--, n++) { have += has(n); all += n->count; }
    const char *name = table_text("MNU_col6", "name", 61+what);
    if (have == all && money() >= *(u16 *)step_row("CL6_materiallist", step)*100) sprintf(TITLE, mod_text(49), name, level);        /* "ready" */
    else sprintf(TITLE, mod_text(50), name, level, have, all);
    return TITLE;
}

static PIECE int entry(char *to, Need *n, Find *f)         /* a material -> how many lines it takes */
{
    int item = n->item[0] | n->item[1] << 8, have = has(n), area = area_now(f), lines = 1;
    to += sprintf(to, "\n%s  %d/%d", item_name(item), have, n->count);
    if (have == n->count) return 1;
    const char *place = table_text("FLD_maplist", "name", area);
    if (f->monster) {
        to += sprintf(to, "\n   %s, %s", table_text("BTL_enelist", "name", f->monster), place);
        if (f->note) sprintf(to, mod_text(51+f->note));       /* ", in rain", ", at night", ", by day" */
        lines = 2;
    } else if (area != f->area && colony_level(3) < f->note) {
        sprintf(to, mod_text(51), place, f->note);
        lines = 2;
    } else sprintf(to, "   %s", place);
    return lines;
}

void colony_list(void)                             /* the page PAGE; there is a second one if they need more lines */
{
    int step = colony_step(), page = 0, lines = 1, wanted = PAGE;
    PAGE = 0;
    if (step < 0) return;
    int price = *(u16 *)step_row("CL6_materiallist", step)*100, have = money();
    colony_title();
    char *end = TITLE;
    while (*end != ':') end++;
    *end = 0;
    end = TEXT+sprintf(TEXT, "%s   %d/%dG", TITLE, have < price ? have : price, price);
    Need *n = NEEDS(step);
    Find *f = (Find *)step_row("MNU_col6find", step);
    for (int i = 5; i; i--, n++, f++) {
        if (!n->count) continue;
        int more = entry(end, n, f);
        if (lines+more > LINES) { page++; lines = 1; }
        lines += more;
        if (page == wanted) while (*end) end++;
    }
    *end = 0;
    if (page > wanted) PAGE = wanted+1;
    message_window(TEXT, 0, 0);
}

void colony_key(u8 *screen)                        /* every frame while something can be chosen and no other button is pressed */
{
    int row = (signed char)screen[0x9d];
    if (*(int *)(get_pad()+4) & KEY_START && row < 4) {
        int full = colony_level(row) > 4;
        if (!full) *TRACKED = *TRACKED == FIRST+row ? 0 : FIRST+row;
        play_sound(full ? 5 : 2);
    }
    char parent[] = "nul_sel01", name[] = "c6_flag1";
    for (int i = 0; i < 4; i++, parent[8]++, name[7]++)
        dot(*(u8 **)(*(u8 **)(screen+0x4c)+0x10), FLAG, parent, name, 184, 0, 20, *TRACKED == FIRST+i);
}
