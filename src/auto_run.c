/* Xenoblade Chronicles 3D (EUR) - tap Y twice to keep running without holding anything.

   While it is on, the object that steers the leader sees a circle pad pushed forwards; left and right still steer. Y, pulling
   back, a fight, a menu or an event stops it, and so does running against something for half a second. */
typedef unsigned char u8;
typedef unsigned u32;

#define AUTO   (*(u8 *)0x6b7a90)                   /* behind the variables of sprint.s; all 0 at the start */
#define TAP    (*(u8 *)0x6b7a91)                   /* frames left for the second tap */
#define HELD   (*(u8 *)0x6b7a92)
#define STUCK  (*(u8 *)0x6b7a93)
#define OLD_X  (*(float *)0x6b7a94)
#define OLD_Z  (*(float *)0x6b7a98)
#define KEY_Y  0x01000000
#define KEY_ZL 0x08000000

int auto_run(int held, u8 *body)                   /* each frame, for the leader -> the buttons, with Y while it is on */
{
    int y = (held & (KEY_Y | KEY_ZL)) == KEY_Y, tapped = y && !HELD;
    HELD = y;
    if (*(u32 *)(body+0x270) & 0x800) AUTO = TAP = 0;                     /* a fight */
    else if (tapped) {
        if (AUTO) AUTO = 0;
        else if (TAP) { AUTO = 1; TAP = STUCK = 0; }
        else TAP = 14;
    } else if (TAP) TAP--;
    if (!AUTO) return held;
    float x = *(float *)(body+940)-OLD_X, z = *(float *)(body+948)-OLD_Z;
    OLD_X += x;
    OLD_Z += z;
    if (x*x+z*z > .01f) STUCK = 0;
    else if (++STUCK > 15) AUTO = 0;
    return held | KEY_Y;
}

u8 *auto_pad(u8 *pad, u32 *who)                    /* the pad for an object that steers a body: +88, +89 the stick, +0xed it is there */
{
    signed char *stick = (signed char *)pad+88;
    if (AUTO && *who == 0x4a2614) {
        if (!pad[0xed]) stick[0] = stick[1] = 0;
        if (stick[1] < -25) AUTO = 0;
        else {
            pad[0xed] = 1;
            if (stick[1] < 50) stick[1] = 50;
        }
    }
    return pad;
}
