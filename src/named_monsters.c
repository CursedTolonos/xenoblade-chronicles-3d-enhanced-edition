/* Xenoblade Chronicles 3D (EUR) - named monsters stay on both maps, with their level, once the party has been near them.

   The game itself only remembers which ones were beaten (a flag for each). The ones met are kept in MET, a bit for each, and
   saved in space the game leaves empty in Shulk's data (difficulty.c). A head is red until its monster was beaten for the first
   time, then grey: from then on the monster is only there now and then. */
typedef unsigned char u8;
typedef unsigned short u16;

typedef struct { float x, y, z; } Place;
typedef struct { float x, y; } Point;
void *find_table(const char *name);
int  get_flag(int flag);
int  get_u8(void *table, const char *column, int row);
int  story_chapter(void);
int  sprintf(char *to, const char *format, ...);
u8  *get_player(int);
int  same_floor(void *, float height);
int  on_this_floor(void *map, float height);
Place map_origin(void *map);
Point to_map(void *map, const Place *origin, const Place *place, float scale);
void *new_map_icon(void *map, int icon, int, const char *name, float x, float y);
void *mini_new_icon(int icon, int, const char *name, float x, float y);
void mini_icon_a(void *icon, int);
void mini_icon_b(void *icon, int, float, float, float);
void mini_icon_c(void *icon, int, float size);
void attach_pane(void *parent, void *child);

typedef struct { u16 enemy, from, to; short x, y, z; u8 map, flag, level, once; } Named;       /* MNU_namedmon, see build_data.py */
#define BEATEN     0x1d44                          /* + flag */
#define MET        ((u8 *)0x6b7b70)
#define NEXT       (*(u16 *)0x6b7aa4)
#define NEAR       45.0f
#define HEAD       26                              /* rows of SYS_iconlist, see build_data.py; then the grey one */
#define NUMBERS    28
#define LOADED     ((int *)0x57e958)               /* everybody loaded, a ring: +0 the objects, +4 first, +8 count, +12 room */
#define THIS_MAP   (*(u8 *)0x4c58ac)
#define SHOWN_MAP  (*(u8 *)0x4cd558)
typedef struct { void *icon; float x, z; } More;   /* icons that more_icons (big_map.s) keeps in their place */
#define MORE       ((More *)0x6b7c00)
#define MORE_COUNT (*(int *)0x6b7830)
#define MORE_MAX   85

static Named *first(int *count)
{
    u8 *table = find_table("MNU_namedmon");
    *count = *(u16 *)(table+16);
    return (Named *)(table+*(u16 *)(table+14));
}

void see_named(void)                               /* every frame: is the next of those loaded a named monster, and near? */
{
    int k = NEXT+1, *all = LOADED, count;
    if (k >= all[2]) k = 0;
    NEXT = k;
    if (!all[2]) return;
    k += all[1];
    if (k >= all[3]) k -= all[3];
    u8 *who = ((u8 **)all[0])[k], *leader = get_player(0);
    if (!who || !leader || !(*(int *)(who+0x68) & 4)) return;               /* 4 = an enemy */
    u8 *body = *(u8 **)(who+0xcc), *mine = *(u8 **)(leader+0xcc);
    if (!body || !mine) return;
    Named *n = first(&count);
    for (; count && n->enemy != *(u16 *)(who+0x94); count--) n++;
    if (!count) return;
    float *a = (float *)(body+940), *b = (float *)(mine+940), x = a[0]-b[0], y = a[1]-b[1], z = a[2]-b[2];
    if (x*x+y*y+z*z < NEAR*NEAR) MET[n->flag >> 3] |= 1 << (n->flag & 7);
}

static int seen(Named *n, int map)                 /* 0 = not on the map, 1 = met, 2 = beaten */
{
    int story = story_chapter();
    if (n->map != map || story < n->from || story > n->to) return 0;
    if (get_flag(BEATEN+n->flag)) return n->once ? 0 : 2;
    return MET[n->flag >> 3] >> (n->flag & 7) & 1;
}

static void look(u8 *icon, Named *n, int area_map, float w, float h, float x, float y)     /* the size of a head, size of a pixel */
{
    float *size = (float *)(icon+0x44);            /* +0x44 scale, +0x4c size */
    size[2] = w;
    size[3] = h;
    u8 *level = area_map ? new_map_icon(0, NUMBERS, -1, "level", 0, -11.5f*y) : mini_new_icon(NUMBERS, -1, "level", 0, -11.5f*y);
    if (!level) return;
    if (!area_map) mini_icon_a(level, 1);          /* on the bottom screen */
    size = (float *)(level+0x44);
    size[0] = size[1] = 1;
    size[2] = 16*x;
    size[3] = 10*y;
    float *corner = *(float **)(level+0xec), u = (n->level & 7)*.125f, v = (n->level >> 3)*(10/128.f);
    for (int i = 0; i < 4; i++, corner += 2) {
        corner[0] = i & 1 ? u+.125f : u;
        corner[1] = i & 2 ? v+10/128.f : v;
    }
    attach_pane(icon, level);
}

void named_on_mini_map(u8 *map)                    /* once a second, see needed_items.c */
{
    int count;
    Named *n = first(&count);
    char name[16];
    for (; count && MORE_COUNT < MORE_MAX; count--, n++) {
        int state = seen(n, THIS_MAP);
        if (!state || !same_floor(map, n->y)) continue;
        sprintf(name, "named%d", n->flag);
        void *icon = mini_new_icon(HEAD-1+state, -1, name, 0, 0);
        if (!icon) return;
        mini_icon_a(icon, 1);
        mini_icon_b(icon, 0, -67, -38, 0);
        mini_icon_c(icon, 1, 1.75f);
        look(icon, n, 0, 14, 14, 1, 1);
        attach_pane(*(void **)(map+0x14), icon);
        More *m = &MORE[MORE_COUNT++];
        m->icon = icon;
        m->x = n->x;
        m->z = n->z;
    }
}

void named_on_area_map(u8 *map)                    /* when the area map opens or shows another area or floor */
{
    int count, shown = SHOWN_MAP;
    Named *n = first(&count);
    char name[16];
    float scale = get_u8(*(void **)0x4c57c4, "minimap_rate", shown)*.1f;
    Place origin = map_origin(map);
    for (; count; count--, n++) {
        int state = seen(n, shown);
        if (!state || !on_this_floor(map, n->y)) continue;
        Place place = {n->x, n->y, n->z};
        Point at = to_map(map, &origin, &place, scale);
        sprintf(name, "named%d", n->flag);
        void *icon = new_map_icon(map, HEAD-1+state, -1, name, at.x, at.y);
        if (!icon) return;
        look(icon, n, 1, 36, 34, 2.53f, 2.375f);
        u8 *root = *(u8 **)(map+8);
        void *layer = (*(void *(**)(void *, const char *, int))(*(u8 **)root+0x38))(root, "ico_qst1", 1);
        if (layer) attach_pane(layer, icon);
    }
}
