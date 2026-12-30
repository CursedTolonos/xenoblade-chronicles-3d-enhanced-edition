/* Xenoblade Chronicles 3D (EUR) - on the lower screen of the area map, beside the title of the list of landmarks: how many of the
   area's landmarks and secret areas have been found. */
typedef unsigned char u8;

void *find_table(const char *name);
int  row_count(void *table);
int  get_u8(void *table, const char *column, int row);
int  get_flag(int flag);
int  sprintf(char *to, const char *format, ...);
const char *mod_text(int row);                     /* texts.c */
void set_label(void *layout, const char *pane, const char *text, int);
void list_landmarks(void **window);                /* fills the list */

#define SHOWN_MAP (*(u8 *)0x4cd558)
#define FOUND     8392                             /* flags, + row of landmarklist */

static __attribute__((noinline)) char *count(char *to, const char *format, int kind)           /* 0 = landmark, 1 = secret area; -> the text's end */
{
    void *table = find_table("landmarklist");
    int found = 0, all = 0;
    for (int i = row_count(table); i; i--) {
        if (get_u8(table, "category", i) != kind || get_u8(table, "mapID", i) != SHOWN_MAP) continue;
        all++;
        if (get_flag(FOUND+i)) found++;
    }
    *to = 0;
    if (all) sprintf(to, format, found, all);
    while (*to) to++;
    return to;
}

void count_landmarks(void **window)                /* the lower screen is made, for each area anew */
{
    char text[40];
    count(count(text, "%d/%d", 0), mod_text(47), 1);
    set_label(*window, "txt_lndnum", text, 0);
    list_landmarks(window);
}
