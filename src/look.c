/* Xenoblade Chronicles 3D (EUR) - choose your look: wear the strongest gear, but show the outfit you like.

   In the game's own list of gear, ZL lets a character show the piece under the hand instead of the one they wear. ZL on the same
   piece again, or on the one they really wear, ends that. The values stay those of what they wear. A small gold hanger marks the
   piece shown, in the list of gear and beside the part of the body.

   LOOK holds, for each character and part of the body, the item shown (0 = what is worn). It is saved in space the game leaves
   empty in each character's data (difficulty.c), so a piece may be sold and still be shown. Every figure, in the field, in fights,
   in scenes and in menus, gets its parts from five places in the program; there look.s puts these items in. */
typedef unsigned char u8;
typedef unsigned short u16;

void *find_table(const char *name);
int  get_u8(void *table, const char *column, int row);
int  sprintf(char *to, const char *format, ...);
void play_sound(int);
u8  *character(int who);
void *live_character(int who);
int  party_member(int place);                      /* (place in the menu) -> character */
int  gear_at(void *list, int cell);                /* (the list's items, cell of the page) -> item, or 0 */
int  item_type(int item);                          /* 2 = weapon, 3 = gem, 4 to 8 = armour from head to feet */
int  item_row(int item);                           /* its row in the table of its type */
void dress(void *live, int);                       /* the parts of a figure in the field anew */
void *mini_new_icon(int icon, int, const char *name, float x, float y);
void mini_icon_a(void *icon, int);
void attach_pane(void *parent, void *child);
int  best_gear(u8 *screen);                        /* best_gear.c */

#define LOOK    ((u16 *)0x6b7a00)                  /* [who*6+part], who = 1 to 8; part 0 to 4 = head to feet, 5 = weapon */
#define PARTS   6
#define PEOPLE  8
#define HANGER  30                                 /* row of SYS_iconlist, see build_data.py */
#define WORN(who) ((u16 *)(character(who)+2))      /* the items worn, in the same order */
#define EQUIP   118                                /* the game's sound for putting something on */
#define NO      5

__attribute__((noinline)) static void hanger(u8 *layout, char *above, char *name, float x, float y, int shown)
{
    u8 *root = *(u8 **)(layout+0x10);
    void *(*find)(void *, const char *, int) = *(void *(**)(void *, const char *, int))(*(u8 **)root+0x38);
    u8 *pane = find(root, name, 1);
    if (!pane) {
        u8 *parent = find(root, above, 1);
        if (!parent || !shown) return;
        pane = mini_new_icon(HANGER, -1, name, x, y);
        if (!pane) return;
        mini_icon_a(pane, 1);
        attach_pane(parent, pane);
    }
    pane[0xbb] = (pane[0xbb] & ~1) | shown;
}

static int part_of(int item)
{
    int t = item_type(item);
    return t == 2 ? 5 : t >= 4 && t <= 8 ? t-4 : -1;
}

void look_in_grid(u8 *grid)                        /* whenever the game paints the list of gear */
{
    char above[12], name[12];
    int who = party_member(grid[0x201]), item = 0;
    if (who > PEOPLE) return;
    for (int n = 1; n < 18; n++) {                 /* five cells in a row, but six numbers: 6 and 12 are not in use */
        if (n == 6 || n == 12) continue;
        int gear = gear_at(grid+0x382, item++), part = gear ? part_of(gear) : -1;
        sprintf(above, "pic_btnbs%02d", n); sprintf(name, "look_g%02d", n);
        hanger(*(u8 **)(grid+0x38), above, name, -11, -10, part >= 0 && LOOK[who*PARTS+part] == gear);
    }
}

void look_in_list(u8 *screen)                      /* whenever it paints the list of the parts of the body: weapon, head to feet */
{
    char above[] = "pic_btn00", name[] = "look_b0";
    int who = party_member(screen[0xdc]);
    if (who > PEOPLE) return;
    for (int i = 0; i < PARTS; i++, above[8]++, name[6]++)
        hanger(*(u8 **)(screen+0x34), above, name, 88, 2, LOOK[who*PARTS+(i ? i-1 : 5)] != 0);
}

__attribute__((noinline)) void dressed(int who)     /* something else is worn or shown */
{
    void *live = live_character(who);
    play_sound(EQUIP);
    if (live) dress(live, 0);
}

static __attribute__((noinline)) int in_hand(u8 *grid)                              /* -> item under the hand, if the hand may do something */
{
    int row = (signed char)grid[0x1f9];
    if (!grid[0x44] || grid[0x42] != 2 || grid[0x379] || grid[384+52] || grid[144+40] || row < 0) return 0;
    return gear_at(grid+0x382, row*5+grid[0x1f8]);
}

static __attribute__((noinline)) int fits(int who, int part, int item)
{
    char column[12];
    sprintf(column, part == 5 ? "equip_pc%d" : "pc%d", who);
    return get_u8(find_table(part == 5 ? "ITM_wpnlist" : "ITM_equiplist"), column, item_row(item));
}

int look_key(u8 *screen)                           /* ZL -> 1: the figure in the menu must be loaded anew */
{
    u8 *grid = screen+760;
    if (!grid[0x41]) return best_gear(screen);     /* the list of the parts of the body */
    int who = party_member(grid[0x201]), item = in_hand(grid), part;
    if (!item || who > PEOPLE || (part = part_of(item)) < 0) return 0;
    u16 *look = LOOK+who*PARTS+part, new = item == *look || item == WORN(who)[part] ? 0 : item;
    if (new == *look || !fits(who, part, item)) { play_sound(NO); return 0; }
    *look = new;
    dressed(who);
    look_in_grid(grid);
    return 1;
}
