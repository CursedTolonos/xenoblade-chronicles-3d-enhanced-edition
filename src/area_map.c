/* Xenoblade Chronicles 3D (EUR) - more on the area map: how much of the area's page of the Collectopaedia is there, as one more
   line of the legend, and what the heart-to-heart below the cursor needs.

   For the names of landmarks the area map makes 20 labels and uses as many as it needs. Two of those left over show a
   heart-to-heart: who, and when, and whether the two like each other enough. A label is hidden while its height is on no floor. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef struct { float x, y; } Point;
typedef struct { u8 *layout; int height; } Label;
typedef struct { u8 who, with, time, affinity; u16 from; } Heart;       /* see build_data.py; time 4 = night, affinity / 100, chapter */

void make_labels(u8 *labels);
int  landmark_at_cursor(u8 *map);
Point on_screen(u8 *pane);                         /* seen from the cursor */
int  affinity(int who, int with);
int  collected(int row);
void *find_table(const char *name);
int  row_count(void *table);
int  get_u8(void *table, const char *column, int row);
int  get_s16(void *table, const char *column, int row);
int  get_flag(int flag);
const char *table_text(const char *table, const char *column, int row);
const char *mod_text(int row);                     /* texts.c */
int  sprintf(char *to, const char *format, ...);
void set_label(void *layout, const char *pane, const char *text, int);
void set_colour(void *layout, const char *pane, unsigned colour);

#define FIRST     (*(u8 *)0x6b7abc)                /* of the two labels; NONE = all are in use */
#define NONE      255
#define SHOWN_MAP (*(u8 *)0x4cd558)
#define FLOORS    (*(void **)0x4cd55c)
#define NOWHERE   999999
#define NEAR      24                               /* as for landmarks */
#define WHITE     0xffffffff
#define SEEN      0x24af                           /* flags, + spot */
#define TOO_LOW   0xffa08cff

static u8 *pane(u8 *layout, const char *name)
{
    u8 *root = *(u8 **)(layout+16);
    return (*(u8 *(**)(u8 *, const char *, int))(*(u8 **)root+0x38))(root, name, 1);
}

static void show(u8 *pane, int on) { pane[0xbb] = (pane[0xbb] & 254) | on; }

void labels_made(u8 *labels)                       /* the area map opens or shows another area */
{
    make_labels(labels);
    int n = labels[0xa0];
    FIRST = NONE;
    if (n > 18) return;
    FIRST = n;
    labels[0xa0] = n+2;
    Label *label = (Label *)labels+n;
    for (int i = 0; i < 2; i++, label++) {
        label->height = NOWHERE;
        *(float *)(pane(label->layout, "txt_area01")+0x4c) = 320;
        show(pane(label->layout, "pic_areabs01"), 0);
        show(pane(label->layout, "pic_areabs02"), 0);
    }
}

static __attribute__((noinline)) void write(Label *label, const char *text, unsigned colour)
{
    set_label(label->layout, "txt_area01", text, 0);
    set_colour(label->layout, "txt_area01", colour);
    int width = 50;
    for (; *text; text++) if ((*text & 0xc0) != 0x80) width += 8;                    /* letters, not bytes */
    *(float *)(pane(label->layout, "pic_areabs00")+0x4c) = width;                    /* what is behind it */
}

static __attribute__((noinline)) int heart_texts(Label *label, int spot)              /* -> lines */
{
    u8 *table = find_table("MNU_heartpnt");
    if (!table) return 0;
    Heart *heart = (Heart *)(table+*(u16 *)(table+14))+spot-2;
    int chapter = get_flag(32), who = heart->who, with = heart->with;
    if (chapter < heart->from) {                   /* says nothing of who joins */
        write(label, mod_text(43), WHITE);
        return 1;
    }
    if (chapter >= 275) {                     /* Fiora is another character from then on */
        if (who == 3) who = 8;
        if (with == 3) with = 8;
    }
    int enough = affinity(who, with) >= heart->affinity*100;
    char text[64];
    sprintf(text, "%s & %s", table_text("BTL_pclist", "name", who), table_text("BTL_pclist", "name", with));
    write(label, text, WHITE);
    int seen = get_flag(SEEN+spot);                /* "Night: Affinity too low" or "high enough", "Already seen" */
    sprintf(text, mod_text(seen ? 46 : 44+enough), table_text("MNU_sysmes", "name", heart->time ? 34 : 35));
    write(label+1, text, seen | enough ? WHITE : TOO_LOW);
    return 2;
}

int under_cursor(u8 *map)                          /* the cursor moves -> the landmark there */
{
    int found = landmark_at_cursor(map), spot = 0;
    if (FIRST == NONE) return found;
    u8 *labels = map+16, *layer = pane(map-8, "ico_kizuna"), *at = 0;
    Label *label = (Label *)labels+FIRST;
    label[0].height = label[1].height = NOWHERE;
    float nearest = NEAR*NEAR;
    for (u8 *next = *(u8 **)(layer+0x14); next != layer+0x14; next = *(u8 **)next) {
        Point p = on_screen(next-4);
        float far = p.x*p.x+p.y*p.y;
        if (far < nearest) { nearest = far; at = next-4; }
    }
    if (!at) return found;
    for (const char *c = (char *)at+0xbc+9; *c; c++) spot = spot*10+*c-'0';          /* "pic_point" and its number, 2 for the first of the table */
    int lines = heart_texts(label, spot);
    for (int i = 0; i < lines; i++, label++) {
        float *place = (float *)(pane(label->layout, "nul_all")+44);
        place[0] = *(float *)(at+44);
        place[1] = *(float *)(at+48)-44-24*i;
        label->height = get_s16(FLOORS, "height", labels[0xa8])-1;
    }
    return found;
}

void collected_here(u8 *map)                       /* the area map opens or shows another area or floor */
{
    u8 *legend = *(u8 **)(map+0x31f4);
    void *table = find_table("ITM_collectlist");
    int have = 0, all = 0, area = SHOWN_MAP;
    char text[40];
    if (area == 14) area = 15;                     /* Prison Island has two maps and one page */
    for (int i = row_count(table); i; i--)
        if (get_u8(table, "mapID", i) == area) {
            all++;
            have += collected(i);
        }
    text[0] = 0;
    if (all) sprintf(text, "%s  %d/%d", table_text("MNU_collect", "name", 9), have, all);
    set_label(legend, "txt_ic10", text, 0);
    show(pane(legend, "pic_ic10"), all != 0);
}
