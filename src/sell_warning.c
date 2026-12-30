/* Xenoblade Chronicles 3D (EUR) - the shop asks before something goes that is still needed: for a quest that has been accepted, for
   the Collectopaedia or to rebuild Colony 6. It asks with the game's own question window, once the amount has been chosen and only
   if fewer would be left than needed.

   The list of the bag (its data: Bag) goes through steps: 25 = choosing the amount, 21 = a question opens, 22 = it waits,
   23 = it closes, then the game would open the window for the amount. sell_question comes when A is pressed in step 25,
   sell_answer when a question has closed. */
typedef unsigned char u8;
typedef unsigned short u16;

int  quest_wants(int item, int missing);           /* needed_items.c */
int  bag_count(int item);
int  item_kind(int item);
int  item_row(int item);
int  collected(int row);
int  get_flag(int flag);
void *find_table(const char *name);
const char *mod_text(int row);                     /* texts.c */
int  bag_item(void *list, int place);
void bag_a(u8 *bag);                               /* what the A button does */
void box_text(void *box, const char *text, const char *second);
void box_choices(void *box, const char *yes, const char *no);
void box_buttons(void *box, int);
void box_open(void *box);

#define ASKED (*(u8 *)0x6b7aa6)
#define YES   (*(u8 *)0x6b7aa7)
#define STEP(bag) (*(int *)((bag)+0x58))
#define AMOUNT_SHOWN(bag) ((bag)[0x430])           /* the window for the amount would cover the question */
#define TO_COLONY_6 (*(u8 *)(0x57b9bc+1152+175))   /* the quest "To Colony 6!", rebuilding starts after it */

int colony_level(int what)                         /* 0 housing, 1 commerce, 2 nature, 3 special */
{
    return get_flag(2046+what);
}

int colony_wants(int item)                         /* for all the levels that have not been built yet */
{
    if (TO_COLONY_6 < 253) return 0;
    u8 *table = find_table("CL6_materiallist"), *row = table+*(u16 *)(table+14);
    int all = 0;
    for (int what = 0; what < 4; what++) {
        int built = colony_level(what);
        for (int level = 0; level < 5; level++, row += 20)
            for (u8 *m = row+2; m < row+17; m += 3)
                if (level >= built && (m[0] | m[1] << 8) == item) all += m[2];
    }
    return all;
}

int sell_question(u8 *bag)                         /* -> 1 = it asks first */
{
    if (YES) return 0;
    int item = bag_item(bag+0x56c, bag[0x545]*5+bag[0x544]);
    int left = bag_count(item)-*(signed char *)(bag+0x549);
    int text = 40;                                 /* see texts.py */
    if ((left -= quest_wants(item, 0)) >= 0) {
        text = 41;
        if (item_kind(item) == 10 && !collected(item_row(item))) left--;
        if (left >= 0) {
            text = 42;
            if ((left -= colony_wants(item)) >= 0) return 0;
        }
    }
    void *box = bag+0x4cc;
    box_text(box, mod_text(text), 0);
    box_choices(box, mod_text(20), mod_text(21));
    box_buttons(box, 0);
    box_open(box);
    bag[0x560] = 1;                                /* the hand is on "No" */
    AMOUNT_SHOWN(bag) = 0;
    STEP(bag) = 21;
    return ASKED = 1;
}

int sell_answer(u8 *bag)                           /* -> 1 = it was our question */
{
    if (!ASKED) return 0;
    ASKED = 0;
    AMOUNT_SHOWN(bag) = 1;
    STEP(bag) = 25;
    if (!bag[0x560]) {
        YES = 1;
        bag_a(bag);
        YES = 0;
    }
    return 1;
}
