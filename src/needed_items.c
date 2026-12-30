/* Xenoblade Chronicles 3D (EUR) - items lying around glow gold instead of blue while they are needed: for a quest that has been
   accepted, for the tracked step of rebuilding Colony 6, or for the Collectopaedia if none has been entered and none is in the bag.

   Each orb takes its colours from a table for its kind (0 = blue, 1 = red). An orb of a needed item gets a kind of its own, GOLD:
   its table would be 0x80000 further on, which is how orb_colour (needed_items.s) knows it. Its sparks inherit the kind.
   On the bottom screen's map each of them is a small gold dot, as enemies are red ones. */
typedef unsigned char u8;
typedef unsigned short u16;

void *find_table(const char *name);
u8  *quest_state(int quest);
int  part_done(u8 *state, int route, int part);
int  bag_count(int item);
int  item_kind(int item);                          /* 10 = found lying around */
int  item_row(int item);                           /* in the list of its kind */
int  collected(int row);                           /* entered in the Collectopaedia */
int  colony_misses(int item);                      /* colony_tracker.c */

int  same_floor(void *, float height);             /* as the party */
int  sprintf(char *to, const char *format, ...);
void *mini_new_icon(int icon, int, const char *name, float x, float y);
void mini_icon_a(void *icon, int);
void mini_icon_b(void *icon, int, float, float, float);
void mini_icon_c(void *icon, int, float size);
void mini_attach(void *layer, void *icon);
void named_on_mini_map(u8 *map);

typedef struct { u16 item, quest; u8 count, part; } Goal;                   /* MNU_questitm, see build_data.py; part: route*4 + part */
typedef struct { short *orb; float x, y, z, wait; u16 item, count; unsigned bits; } Spot;
#define SPOTS (*(u8 **)0x57eae4)                   /* of the area: +4 the spots, from 1; +0x3804 their number */
#define NEXT  (*(u16 *)0x6b7aa2)
#define GOLD  0x4000
#define DOT   25                                   /* row of SYS_iconlist, see build_data.py */
typedef struct { void *icon; float x, z; } More;   /* icons that more_icons (big_map.s) keeps in their place */
#define MORE       ((More *)0x6b7c00)
#define MORE_COUNT (*(int *)0x6b7830)
#define MORE_MAX   85

/* how many an accepted quest wants in the bag, 0 = none; missing = 1: only if it still lacks some */
int quest_wants(int item, int missing)
{
    u8 *table = find_table("MNU_questitm");
    Goal *g = (Goal *)(table+*(u16 *)(table+14));
    int most = 0;
    for (int n = *(u16 *)(table+16); n; n--, g++) {
        if (g->item != item) continue;
        u8 *state = quest_state(g->quest);
        int step = *(int *)(state+4), route = g->part >> 2, part = g->part & 3;
        if (*state & 1 || step < 1 || step >= 250) continue;                 /* not accepted, or only to be reported */
        if ((*(signed char **)(state+0xc4))[part+route*4] >= 1) continue;     /* already handed over */
        if (missing && part_done(state, route, part)) continue;
        if (g->count > most) most = g->count;
    }
    return most;
}

int needed(int item)
{
    if (item_kind(item) == 10 && !collected(item_row(item)) && !bag_count(item)) return 1;
    return colony_misses(item) || quest_wants(item, 1);
}

void needed_items(void)                            /* every frame: the next four spots that have an orb */
{
    u8 *area = SPOTS;
    if (!area) return;
    Spot *spots = (Spot *)(area+4);
    int all = *(u16 *)(area+0x3804), i = NEXT;
    for (int looked = 0, tested = 0; looked < all && tested < 4; looked++) {
        if (++i > all) i = 1;
        short *orb = spots[i].orb;
        if (!orb || !spots[i].item) continue;
        tested++;
        orb[32] = needed(spots[i].item) ? orb[32] | GOLD : orb[32] & ~GOLD;
    }
    NEXT = i;
}

void needed_dots(u8 *map)                          /* once a second: the mini-map has just thrown its icons away */
{
    u8 *area = SPOTS;
    named_on_mini_map(map);
    if (!area) return;
    Spot *spots = (Spot *)(area+4);
    for (int i = *(u16 *)(area+0x3804); i && MORE_COUNT < MORE_MAX; i--) {
        Spot *s = spots+i;
        if (!s->orb || !s->item || !(s->orb[32] & GOLD) || !same_floor(map, s->y)) continue;
        char name[16];
        sprintf(name, "need%d", i);
        void *icon = mini_new_icon(DOT, -1, name, 0, 0);
        if (!icon) return;
        mini_icon_a(icon, 1);
        mini_icon_b(icon, 0, -67, -38, 0);
        mini_icon_c(icon, 1, 1.75f);
        mini_attach(*(void **)(map+0x14), icon);
        More *m = &MORE[MORE_COUNT++];
        m->icon = icon;
        m->x = s->x;
        m->z = s->z;
    }
}
