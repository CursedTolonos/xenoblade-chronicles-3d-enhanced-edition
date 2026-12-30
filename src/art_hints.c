/* Xenoblade Chronicles 3D (EUR) - Art bonus hints: a "!" on an Art while its bonus would work, as in the Definitive Edition.

   Eight small pictures lie over the Arts bar (build_data.py adds them to its cursor layout); here they fade in and out. An
   Art gets its "!" when it is ready and in range and the target is in the right state: seen from the back or the side,
   suffering Break or Topple, a Mechon, or the Art it follows was used. Monado Shield gets its "!" when it stops the attack
   that the current vision shows: a Talent Art of its own level or lower. Where the attacker stands is worked out by the
   game's own function, with a hit that never lands, so the hint is right whenever the bonus is. */
typedef unsigned char u8;
typedef unsigned short u16;

/* the game */
u8  *get_player(int);
u8  *fighter(u8 *object);                   /* what fights, or 0 */
u8  *find_object(int handle);
u8  *art_in_slot(u8 *arts, int slot);
int  has_status(u8 *states, int status);
u8  *battle(void);
u8  *current_vision(u8 *battle);            /* or 0; +12 = the enemy's Art */
void aim_hit(int battle, u8 *attacker, u8 *target, int *hit);

#define CALL(o, at)    (((int (**)(void *))*(void **)(o))[(at)/4](o))
#define WORD(p, at)    (*(int *)((p)+(at)))
#define HAS(f, status) has_status((f)+8, status)
enum { BACK = 1 << 25, SIDE = 1 << 26 };    /* of a hit */
enum { DAZE = 15, TOPPLE = 16, BREAK = 18, FOLLOW_UP = 193, SHIELD = 206 };

static int from_where(u8 *me, u8 *foe) {
    int hit[36];
    hit[16] = hit[29] = 0;                  /* +64 kind of attack: none; +116 result */
    hit[20] = (int)hit;                     /* +80 the Art: only its +64 is read */
    hit[30] = 64;                           /* +120: chances are already drawn */
    aim_hit((int)hit-0x28978+124, me, foe, hit);        /* it counts hits at 0x28978: count in here */
    return hit[29];
}

static int stops_vision(u8 *shield) {
    u8 *v = current_vision(battle()), *attack = v ? *(u8 **)(v+12) : 0;
    return attack && attack[0x46] == 1 && CALL(attack, 4) <= CALL(shield, 4);      /* a Talent Art; the levels */
}

static int bonus(u8 *art, u8 *me, u8 *foe, int side) {
    int gives = *(u16 *)(art+0x4c), needs = art[0x6a], kind = CALL(foe, 0x4c), mechon = kind == 1 || kind == 2;
    if (gives == TOPPLE && HAS(foe, BREAK)) return 1;
    if (gives == DAZE && HAS(foe, TOPPLE)) return 1;
    if (gives == SHIELD) return stops_vision(art);
    switch (needs) {
    case 2:  return side & SIDE;
    case 3:  return side & BACK;
    case 4:  return HAS(me, FOLLOW_UP);
    case 5:  return HAS(foe, TOPPLE);
    case 6:  return HAS(foe, DAZE);
    case 9:  return (kind == 1 || (mechon && WORD(me, 0x341c) & 0x8000)) && (art[0x6b] != 8 || HAS(foe, TOPPLE));
    case 25: return mechon && side & SIDE;
    }
    return 0;
}

u8 *art_hints(u8 *bar) {                    /* +0x84 cursor layout; +0x314 locked, +0x318 out of range, +0x31c recharging: a bit for each */
    u8 *layout = *(u8 **)(bar+0x84), *root = *(u8 **)(layout+16), *mark, *player = get_player(0), *me = 0, *foe = 0, *arts = 0;
    int busy = WORD(bar, 0x314) | WORD(bar, 0x318) | WORD(bar, 0x31c), side = 0, i, a;
    mark = ((u8 *(*)(u8 *, const char *, int))(*(void ***)root)[14])(root, "pic_hint1", 1);
    if (!mark) return layout;
    if (player && (i = CALL(player, 0x44)) && (foe = fighter(find_object(i))) && (me = fighter(player))) {
        side = from_where(me, foe); arts = (u8 *)CALL(me, 0x1e4);
    }
    for (i = 0; i < 8; i++) {
        u8 *art = arts ? art_in_slot(arts, i) : 0;
        a = mark[0xb8] + (art && *(u16 *)(art+0x78) && !(busy >> i & 1) && bonus(art, me, foe, side) ? 51 : -51);
        mark[0xb8] = a < 0 ? 0 : a > 255 ? 255 : a;
        mark = *(u8 **)(mark+4)-4;          /* the next pane */
    }
    return layout;
}
