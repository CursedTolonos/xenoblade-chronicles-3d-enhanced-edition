/* Xenoblade Chronicles 3D (EUR) - tap a landmark on the bottom screen to travel there, tap the sun or moon to change the time,
   tap the name of the tracked quest to change it to when the person it needs is around, or the tracked step of rebuilding Colony 6
   to see what it needs, tap a portrait to open that character's equipment (see portrait_tap.s).

   All go through the game's own function that opens the area map (0x1b5c98): it knows when a menu may be opened (not in
   fights, events or other menus) and makes the "no" sound. Where it would create the area map's window, map_window() below
   creates another one if a tap asked for it. The rules and texts for travelling are those of the area map (0x43bd40, 0x2cda04),
   the question is the window that the game's scripts use for a choice, and the travelling itself is skip travel. */
typedef unsigned char u8;
typedef unsigned short u16;

void open_area_map(void);                          /* if a menu may be opened now */
void *area_map_window(void *parent, void *font);
void *time_window(void *parent, void *font);
void *party_window(void *parent, void *font);
int *party_now(void);
void *choice_window(const char *question, const char *first, const char *second);
void message_window(const char *text, int, int);
void pause_field(int on);
void skip_travel(int landmark, int);
void *field_state(void);
int  story_chapter(void);
int  get_flag(int flag);
void *find_table(const char *name);
int  get_u8(void *table, const char *column, int row);
int  get_u16(void *table, const char *column, int row);
const char *table_text(const char *table, const char *column, int row);
int  sprintf(char *to, const char *format, ...);
u8  *get_pad(void);
int  other_pad(int);                               /* 1 = the buttons have other numbers */
void box_close(u8 *box);
void play_sound(int);
void get_time(u16 *hour, u16 *minute);
void time_changed(u8 *picker);                     /* show its new time */
void needed_items(void);
void see_named(void);
void reminder_dots(void);
void colony_list(void);                            /* colony_tracker.c */

#define FLOAT(p, at) (*(float *)((p)+(at)))
#define SIZE1       (*(float *)0x6b7824)           /* see big_map.s: size of the map, less 1 */
#define AWAY        (*(u8 *)0x6b7803)
#define WANTED      (*(u16 *)0x6b7b68)             /* what a tap asks for: a landmark, or the time */
#define ASKED       (*(u16 *)0x6b7b6a)             /* the landmark in the question on the screen */
#define ANSWER      (*(int *)0x6b7b6c)
#define TIME        0xffff
#define COLONY      0xfffe
#define MEMBER      0xfff0                         /* + character */
#define EQUIPMENT   (*(u8 *)0x6b7aba)              /* see portrait_tap.s: whose to show */
#define PAGE        (*(u8 *)0x6b7ab9)              /* see colony_tracker.c: the list goes on, */
#define MESSAGE     (*(u8 **)0x4c91f8)             /* once this window has been closed */
#define TRACKED     (*(u16 *)0x6b7838)             /* see map_target_spots.s: the tracked quest, */
#define WAIT        (*(u8 *)0x6b7aa0)              /* 3-hour slots until somebody it needs here is around, 0 = now */
#define WISH        (*(u8 *)0x6b7aa1)              /* the time to start with in the time window, + 1 */
#define TIME_WINDOW (*(u8 **)0x4c8ed8)             /* +176 the clock: +0x28 = 1: loaded, +44 hour */
#define PAUSED      (*(unsigned *)0x4c5e38 & 0x40000000)
#define QUESTION    (*(u8 **)0x4c91fc)             /* +88 answer: -1 = not yet, then 1 or 2; +112 box; +172 cursor; +196 step */

static int next_time(void)                         /* when the person comes */
{
    u16 hour, minute;
    get_time(&hour, &minute);
    return ((hour*86 >> 8)+WAIT & 7)*3;               /* the hour / 3, + WAIT */
}

const char *quest_time(char *text, const char *title, int quest)       /* the quest's line on the bottom screen */
{
    if (!WAIT || quest != TRACKED) return title;
    char *to = text;
    for (int n = 28; *title && (n || (*title & 0xc0) == 0x80); *to++ = *title++)      /* the line holds 36 letters; one may have two bytes */
        if ((*title & 0xc0) != 0x80) n--;
    if (*title) while ((*--to & 0xc0) == 0x80);        /* too long: a "..." for its last letter */
    sprintf(to, *title ? "\xe2\x80\xa6 (%d:00)" : " (%d:00)", next_time());
    return text;
}

/* the mini-map's landmarks, 15 at most: +0x4c id, +0x79 is on the map, +0x13c icon */
int map_tapped(u8 *map, int x, int y)              /* -> 1 = the tap was for something */
{
    int found = 0;
    if (PAUSED) return 0;                          /* a window or a menu is open */
    if (x >= 288) {                                /* the sun or moon; the two buttons below it never come here */
        if (y < 42) found = TIME;
    } else if (y < 26 && x < 230 && TRACKED >= 1502) found = COLONY;
    else if (WAIT && y < 26 && x < 230) {          /* the tracked quest */
        found = TIME;
        WISH = next_time()+1;
    } else if (y >= 184 && party_now()[1+(x*155 >> 14)]) found = MEMBER+party_now()[1+(x*155 >> 14)];     /* a portrait: 106 pixels each */
    else {
        float right = (x-157.5f)/.875f, up = (99-y)/.919f, nearest = 15*15;
        for (int i = 0; i < 15; i++) {
            u8 *icon = *(u8 **)(map+0x13c+i*4);
            if (!map[0x79+i] || !icon) continue;
            u8 *layer = *(u8 **)(icon+12);
            float dx = (FLOAT(icon, 44)+FLOAT(layer, 44))*(1+SIZE1)-right, dy = (FLOAT(icon, 48)+FLOAT(layer, 48))*(1+SIZE1)-up;
            float far = dx*dx+dy*dy;
            if (far < nearest) { nearest = far; found = ((u16 *)(map+0x4c))[i]; }
        }
    }
    if (!found) return 0;
    WANTED = found;
    open_area_map();
    WANTED = 0;
    if (!TIME_WINDOW) WISH = 0;                    /* not now */
    return 1;
}

void *map_window(void *parent, void *font)
{
    int to = WANTED;
    if (!to) return area_map_window(parent, font);
    if (to == TIME) return time_window(parent, font);
    if (to >= MEMBER && to < COLONY) {
        EQUIPMENT = to-MEMBER;
        play_sound(4);
        return party_window(parent, font);
    }
    if (to == COLONY) {
        PAGE = 0;
        colony_list();
        return 0;
    }
    void *list = find_table("landmarklist");
    int story = story_chapter();
    if (get_u8(list, "category", to) == 2) return 0;                    /* the name of a region */
    if (get_flag(0x3212) || *(int *)((u8 *)field_state()+0x214) & 0x48000
        || (story >= get_u16(list, "S_FLG_MIN1", to) && story <= get_u16(list, "S_FLG_MAX1", to))) {
        message_window(table_text("MNU_sysmes", "name", 21), 0, 0);     /* the game's message that this landmark cannot be used now */
        return 0;
    }
    char text[96];
    sprintf(text, "%s\n%s", table_text("MNU_map", "name", 7), table_text("landmarklist", "name", to));    /* "Skip to:" */
    if (choice_window(text, table_text("MNU_map", "name", 8), table_text("MNU_map", "name", 9))) {
        ASKED = to;
        ANSWER = 0;
        pause_field(1);
    }
    return 0;
}

void travel_answer(void)                           /* every frame */
{
    int to = ASKED;
    u8 *window = QUESTION;
    if (PAUSED || *(int *)0x4c87d4) *(u8 *)0x6b7a90 = 0;                 /* a menu, or the main menu: see auto_run.c */
    needed_items();
    see_named();
    reminder_dots();
    if (PAGE && !MESSAGE) colony_list();
    u8 *clock = TIME_WINDOW;
    if (!clock) WISH = 0;
    else if (WISH && clock[176+0x28]) {
        *(u16 *)(clock+176+44) = WISH-1;
        WISH = 0;
        time_changed(clock+176);
    }
    if (!to) return;
    if (window) {
        ANSWER = *(int *)(window+88);
        if (window[196] == 2 && *(int *)(get_pad()+4) & (other_pad(-1) ? 0x400000 : 0x20)) {     /* B: no */
            window[196] = 3;
            window[172+21] = 0;
            *(int *)(window+88) = 2;
            box_close(window+112);
            play_sound(6);
        }
        return;
    }
    ASKED = 0;
    pause_field(0);
    if (ANSWER == 1) {
        AWAY = 0;
        skip_travel(to, 0);
    }
}
