// Shared by merge.c and restore.c: vivo's ImageBuffer and the marker of a merged frame
typedef unsigned long long u64; typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef int i32;
typedef struct { u8 n; char s[23]; } str;                        // libc++ std::string, short form: length * 2, then the characters
struct buf; struct vt { void *f0[4]; u32 (*format)(struct buf *); void *f1[25]; int (*lock)(struct buf *, str *, int); int (*unlock)(struct buf *, str *, int);
    void *(*addr)(struct buf *, u32); u32 (*stride)(struct buf *, u32); u32 (*rows)(struct buf *, u32); };   // 0x20, 0xf0, 0xf8, 0x100, 0x108, 0x110
struct buf { struct vt *v; };
struct sp { struct buf *p; void *c; };                           // shared_ptr<ImageBuffer>
#define NAME ((str){8, "hr50"})
static inline u64 now_us(void) { u64 c, f; __asm__ volatile("isb\n mrs %0, cntvct_el0\n mrs %1, cntfrq_el0" : "=r"(c), "=r"(f)); return c * 1000000 / f; }
#define BLACK 1024
#define WHITE 16368
// 14-bit values never use the top two bits. A merged frame has them set in its first 8 pixels: 01 10 01 10 ...
static inline int marked(const u16 *p) { for (int i = 0; i < 8; i++) if (p[i] >> 14 != 1 + (i & 1)) return 0; return 1; }
static inline void mark(u16 *p) { for (int i = 0; i < 8; i++) p[i] = (p[i] & 0x3fff) | (1 + (i & 1)) << 14; }
extern int prop(const char *name, int dflt);
extern int vlog(const char *fmt, ...);                           // to the camera log
