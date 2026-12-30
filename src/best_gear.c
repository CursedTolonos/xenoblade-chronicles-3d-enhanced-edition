/* Xenoblade Chronicles 3D (EUR) - one button for the best equipment: in the list of the parts of the body, ZL puts on the strongest
   weapon and, for each part, the piece with the highest physical and ether defence.

   The game's own list of gear says what the character may wear, so its rules hold: skills for heavier armour, what the story keeps
   on, and what somebody else wears. Of two equal pieces the one worn stays, then the one with more gem slots counts. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef struct { short place; u8 slot, worn, by, kept, fits, page; } Row;

void *find_table(const char *name);
int  get_u8(void *table, const char *column, int row);
int  get_u16(void *table, const char *column, int row);
void play_sound(int);
u8  *character(int who);
int  party_member(int place);                      /* (place in the menu) -> character */
int  item_row(int item);
unsigned *item_at(int type, int place);            /* (item type, place in the bag) -> the item */
void list_gear(Row *rows, int type, int who, int); /* fills the game's list: up to 1024 rows, then their number */
void put_on(u8 *data, int part, int place);
void put_on_feet(u8 *data, int place);             /* Fiora's later ones are parts of her body, too */
void worn_status(u8 *data);                        /* the values of the one walking around */
void dressed(int who);                             /* look.c */

#define PEOPLE 8
#define NO     5
#define WEAPON 5                                   /* parts: 0 to 4 = head to feet, 5 = weapon */
#define LEVEL(data)  (*(int *)((data)+6092))
#define FIXED(data)  (*(int *)((data)+5996) == 1)  /* the story has chosen the equipment */
#define WORN(data)   ((u16 *)((data)+2))           /* items */
#define PLACES(data) ((short *)((data)+28))        /* their places in the bag, -1 = none */

static __attribute__((noinline)) int damage(void *table, int row)
{
    int low = get_u16(table, "dmg_low", row), high = get_u16(table, "dmg_hi", row);
    if (get_u8(table, "flag", row) & 4) {          /* a Monado grows with Shulk's level, up to 999 */
        int level = LEVEL(character(1));
        low = low*level*1434 >> 10;                /* 1.4 */
        high = high*level*3 >> 1;
        if (low > 999) low = 999;
        if (high > 999) high = 999;
    }
    return low+high;
}

static __attribute__((noinline)) int strength(int part, int item)
{
    int row = item_row(item);
    void *table = find_table(part == WEAPON ? "ITM_wpnlist" : "ITM_equiplist");
    int value = part == WEAPON ? damage(table, row) : get_u8(table, "arm_phy", row)+get_u8(table, "arm_eth", row);
    return value*8+get_u8(table, "jwl_slot", row);
}

static __attribute__((noinline)) int taken(int part, int place, int item)      /* also by somebody who is away */
{
    for (int who = PEOPLE; who; who--) {
        u8 *data = character(who);
        if (PLACES(data)[part] == place && WORN(data)[part] == item) return 1;
    }
    return 0;
}

static __attribute__((noinline)) int best_place(u8 *data, Row *row, int part)
{
    int type = part == WEAPON ? 2 : part+4, mine = PLACES(data)[part], best = mine, most = -1;
    list_gear(row, type, *(u16 *)data, type);
    for (int n = *(u16 *)(row+1024); n; n--, row++) {
        int item = *item_at(type, row->place) & 0xfff, value;
        if (!row->fits) continue;
        value = strength(part, item);
        if (row->place == mine) {
            if (row->kept) return mine;
            value |= 7;
        } else if (row->worn || taken(part, row->place, item)) continue;
        if (value > most) { most = value; best = row->place; }
    }
    return best;
}

int best_gear(u8 *screen)                          /* -> 1: something changed, the figure in the menu must be loaded anew */
{
    u8 *grid = screen+760;                         /* closed: its list is free until it opens */
    int who = party_member(screen[0xdc]), changed = 0;
    u8 *data = character(who);
    if (grid[0x379] || grid[384+52]) return 0;
    if (!FIXED(data))
        for (int part = 0; part <= WEAPON; part++) {
            int place = best_place(data, (Row *)(grid+0x382), part);
            if (place == PLACES(data)[part]) continue;
            if (part == 4) put_on_feet(data, place); else put_on(data, part, place);
            changed = 1;
        }
    if (!changed) { play_sound(NO); return 0; }
    worn_status(data);
    dressed(who);
    return 1;
}
