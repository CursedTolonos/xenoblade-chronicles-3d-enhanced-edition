/* Xenoblade Chronicles 3D (EUR) - Arts Manuals are used when the Arts screen opens, as in the Definitive Edition.

   The rules are those of the item menu (0x198d44): the character has to be in the party, a manual that teaches an Art needs
   an Art not known yet, the two others need one that is known and has not had them. Any other manual stays in the bag, to
   keep or to sell. The Arts screen then tells it in its own message box, with the item menu's words. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef struct { unsigned id : 12, type : 4, number : 11, : 5; u16 more; signed char count; u8 last; } item;

int  joined(int id);                /* in the party */
u8  *character(int id);             /* its data */
item *item_at(int type, int place); /* in the bag, 0 = no such place */
item *item_handler(item *);         /* the functions for its type */
void item_set(item *, int id, int count);
void learn_art(u8 *data, int art);
void achievement(int id);
u8   table_number(const char *table, const char *column, int row);
int  table_field(void *table, const char *column, int row);
const char *table_text(const char *table, const char *column, int row);
const char *mod_text(int row);                     /* texts.c */
int  sprintf(char *to, const char *format, ...);
void box_text(u8 *box, const char *line, const char *second);
void box_buttons(u8 *box, int which);
void box_open(u8 *box);

#define MANUALS     13                       /* item type */
#define PLACES      240
#define MANUAL_TABLE (*(void **)0x4c5838)    /* ITM_artslist */
#define STUDIED     (*(u8 *)0x6b7b64)        /* how many were used, until it is told */
#define LAST_LINE   (*(u8 *)0x6b7b65)
#define LAST_ART    (*(u16 *)0x6b7b66)
#define ONE_LINE    44                       /* bytes, longer texts do not always fit into one line of the box */
#define LEARNT      57                       /* MNU_battle: "has been learnt.", 58 and 59 "is now intermediate/advanced level." */

void study_manuals(void)
{
    STUDIED = 0;
    for (int i = 0; i < PLACES; i++) {
        item *it = item_at(MANUALS, i);
        if (!it || !it->id) continue;
        int kind = table_field(MANUAL_TABLE, "memory_type", it->number) & 255;
        int who = table_field(MANUAL_TABLE, "pc_type", it->number) & 255;
        int art = table_field(MANUAL_TABLE, "get_arts", it->number) & 255;
        if (kind < 1 || kind > 3 || !joined(who)) continue;
        u8 *data = character(who), *known = data+0xe8+data[0xe4]*73+table_number("pc_arts", "idx", art)*2;
        if (kind == 1) {
            if (known[0]) continue;
            learn_art(data, art);
        } else {
            int step = kind-1;                              /* 1 = intermediate, 2 = advanced, which includes the first */
            if (!known[0] || known[1] & step) continue;
            known[1] |= step*2-1;
            achievement(70);
            if (step == 2) achievement(71);
        }
        STUDIED++; LAST_ART = art; LAST_LINE = LEARNT-1+kind;
        if (it->count > 1) item_set(it, it->id, it->count-1);
        else { void *h = item_handler(it); (*(void (***)(void *, item *))h)[2](h, it); }
    }
}

/* the Arts screen has just opened and takes buttons from now on */
u8 *tell_studied(u8 *screen)
{
    if (STUDIED) {
        char text[96];
        u8 *box = screen+232;
        if (STUDIED == 1) {
            int name = sprintf(text, table_text("pc_arts", "name", LAST_ART));
            if (name+sprintf(text+name, " %s", table_text("MNU_battle", "name", LAST_LINE)) > ONE_LINE) text[name] = '\n';
        } else sprintf(text, mod_text(48), STUDIED);
        box_text(box, text, 0);
        box_buttons(box, 1);
        box_open(box);
        screen[0x2a6] = 1;                                  /* the buttons are for the box */
        STUDIED = 0;
    }
    return screen;
}
