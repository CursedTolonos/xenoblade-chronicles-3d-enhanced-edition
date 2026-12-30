/* Xenoblade Chronicles 3D (EUR) - how long Break, Topple, Daze and Sleep still last, as in the Definitive Edition.

   Enemies with one of these show its icon beside their HP. build_data.py hangs a small gauge under that icon, made of copies of
   the enemies' own HP gauge; here it gets its length and the colour of the icon. */
typedef unsigned char u8;
typedef unsigned short u16;

#define FLOAT(p, at) (*(float *)((p)+(at)))
enum { SLEEP = 9, DAZE = 15, TOPPLE = 16, BREAK = 18 };

void status_time(u8 *icon, u8 *foe, int status) {
    u8 *bar = *(u8 **)(icon+0x18)-4, *s = foe+16;       /* its last part; the 104 statuses: +12 which, +28 seconds in all, +32 left */
    unsigned colour = status == BREAK ? 0xffaa6ef0 : status == TOPPLE ? 0xff46be5a : status == DAZE ? 0xff3cc8f0 : 0xfff06eaa;
    float left = 0, all = 1;
    int i;
    for (i = 0; i < 104; i++, s += 52)
        if (*(u16 *)(s+12) == status && FLOAT(s, 32) > left) { left = FLOAT(s, 32); all = FLOAT(s, 28); }
    FLOAT(bar, 76) = 32*left/all;
    for (i = 0; i < 4; i++) ((unsigned *)(bar+0xd8))[i] = colour;       /* its corners */
}
