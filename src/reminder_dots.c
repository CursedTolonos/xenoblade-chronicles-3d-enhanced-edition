/* Xenoblade Chronicles 3D (EUR) - a small gold dot on the main menu's "Arts and Skills", and inside it on "Arts" or "Skill Trees":
   somebody in the party can level up an Art on their palette with the AP they have, or has the affinity coins for a skill link
   they could set now.

   The rules are those of the game's own screens. Looking through everybody takes a while, so each frame looks at one member of the
   party with one other member, in the field as well: the menu then opens with the right dots. */
typedef unsigned char u8;
typedef unsigned short u16;

u8  *character(int who);                           /* what is saved of somebody */
u8  *live_character(int who);                      /* walking around, or 0: has the newest AP */
int  joined(int who);
int  get_flag(int flag);
int  story_chapter(void);
int  table_number(const char *table, const char *column, int row);
void *find_table(const char *name);
void *new_map_icon(void *map, int icon, int, const char *name, float x, float y);
void attach_pane(void *parent, void *child);

#define PIECE      static __attribute__((noinline))   /* small pieces fit into the free places */
#define LINK_TREE  ((u8 *)0x48be98)                /* [who*8 - 9 + partner]: which of the six sets of links is theirs */
#define PARTNER    (*(u8 *)0x6b7aa8)               /* whose turn it is */
#define WHO        (*(u8 *)0x6b7aaa)
#define ARTS       (*(u8 *)0x6b7aa9)               /* a bit for each character */
#define LINKS      ((u8 *)0x6b7ab0)                /* [character], a bit for each partner */
#define MENU       (*(u8 **)0x4c87d4)
#define MAIN_MENU  0x4a1084
#define ARTS_OPEN  0x3355                          /* flags: the game has explained Arts, skill links; it keeps them shut before */
#define LINKS_OPEN 0x3372
#define NEW_GAME_PLUS 0x3508                       /* there the links open again at step 56 of the story */
#define STORY      32
#define DOT        29                              /* row of SYS_iconlist, see build_data.py */

/* of a character, from build_data.py: +0 the shapes of the five links with each of 8 partners, +40 what the levels of each Art cost */
PIECE u8 *numbers(int who)
{
    u8 *table = find_table("MNU_remindot");
    return table+*(u16 *)(table+14)+(who-1)*60;
}

static int member(int who) { return joined(who) && !(who == 3 && story_chapter() >= 29); }      /* as the game has it */

PIECE int art_ready(int who)
{
    static const u8 steps[] = {0, 1, 2, 4, 8, 12, 18, 26, 36, 48};          /* what the next level costs, times 10 */
    u8 *him = character(who), *arts = him+0xe8+him[0xe4]*73;                /* 25 Arts: level, manuals read; from 50 on the palette */
    u8 *rates = numbers(who)+40, *status = live_character(who);
    if (!status) status = him+0x17c;
    int points = *(int *)(status+0x1608);
    for (int slot = 50; slot < 73; slot++) {                                /* n > 15: a talent Art, those have no levels */
        int art = arts[slot];
        if (!art) continue;
        int n = table_number("pc_arts", "idx", art), level = arts[n*2], read = arts[n*2+1];
        if (n > 15 || !level || level > 9 || (level == 4 && !(read & 1)) || (level == 7 && !(read & 2))) continue;
        int cost = steps[level]*rates[n]*10;
        if (cost && cost <= points) return 1;
    }
    return 0;
}

PIECE int link_ready(int who, int partner)
{
    int *mine = (int *)(character(who)+0x35dc), *his = (int *)(character(partner)+0x35dc), coins = mine[0x884/4];
    int *links = mine+(5+LINK_TREE[who*8-9+partner])*49;                    /* 11 sets of 49 numbers: 5 trees, 6 partners */
    for (int i = 5*49; i < 11*49; i += 49)
        for (int k = 8; k <= 40; k += 8)
            if (mine[i+k]) coins -= table_number("BTL_PSVskill", "point_SP", mine[i+k]);
    u8 *shapes = numbers(who)+(partner-1)*5-1;
    for (int k = 1; k <= 5; k++) {
        if (!(links[k*8+5] & 1) || links[k*8]) continue;                    /* closed, or taken */
        for (int i = 0; i < 5*49; i += 49)
            for (int j = 8; j <= 40; j += 8) {
                int skill = his[i+j], used = 0;
                if (!skill) continue;                                       /* not learned */
                for (int l = 8; l <= 40; l += 8) used |= links[l] == skill;
                if (!used && table_number("BTL_PSVskill", "shape", skill) == shapes[k] && table_number("BTL_PSVskill", "point_SP", skill) <= coins) return 1;
            }
    }
    return 0;
}

/* a picture that belongs to another pane of a screen, made when it is first shown */
__attribute__((noinline)) void dot(u8 *root, int icon, const char *above, const char *name, float x, float y, float size, int shown)
{
    void *(*find)(void *, const char *, int) = *(void *(**)(void *, const char *, int))(*(u8 **)root+0x38);
    u8 *pane = find(root, name, 1);
    if (!pane) {
        u8 *parent = find(root, above, 1);
        if (!parent || !shown) return;
        pane = new_map_icon(0, icon, -1, name, x, y);
        if (!pane) return;
        float *scale = (float *)(pane+0x44);                                /* +0x44 scale, +0x4c size */
        scale[2] = scale[3] = size;
        attach_pane(parent, pane);
    }
    pane[0xbb] = (pane[0xbb] & ~1) | shown;
}

void reminder_dots(void)                           /* every frame */
{
    int who = WHO, partner = PARTNER+1;
    if (partner > 8) {
        partner = 1;
        if (++who > 8) who = 1;
        WHO = who;
    }
    PARTNER = partner;
    int bit = 1 << (partner-1), here = who && member(who);
    if (partner == who) ARTS = here && art_ready(who) ? ARTS | bit : ARTS & ~bit;
    else LINKS[who] = here && member(partner) && link_ready(who, partner) ? LINKS[who] | bit : LINKS[who] & ~bit;

    u8 *menu = MENU;
    if (!menu || *(int *)menu != MAIN_MENU) return;
    u8 *layout = *(u8 **)(menu+0x74);
    if (!layout) return;
    u8 *root = *(u8 **)(layout+0x10);
    if (!root) return;
    int arts = ARTS && get_flag(ARTS_OPEN), links = 0;
    for (int i = 1; i <= 8; i++) links |= LINKS[i];
    links = links && get_flag(LINKS_OPEN) && (!get_flag(NEW_GAME_PLUS) || get_flag(STORY) >= 56);
    dot(root, DOT, "pic_base03", "dot_0", 15, 15, 14, arts | links);
    dot(root, DOT, "pic_base03_01", "dot_1", 12, 12, 12, arts);
    dot(root, DOT, "pic_base03_02", "dot_2", 12, 12, 12, links);
}
