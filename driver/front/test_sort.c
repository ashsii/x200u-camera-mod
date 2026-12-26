// Runs copy.c outside the camera: test_sort <quad frame, 16 bit, 8160x6144> <sorted out> <12.5 MP sum out>. Built and checked by test_sort.py
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "copy.c"
int prop(const char *n, int d) { (void)n; (void)d; return 1; }
int vlog(const char *f, ...) { __builtin_va_list a; __builtin_va_start(a, f); int r = vprintf(f, a); puts(""); return r; }
void *mem_new(u64 n) { return malloc(n); } void mem_free(void *p) { free(p); }
typeof(state) state; static int plain; int copy_orig(struct sp *i, struct sp *o) { (void)i; (void)o; plain++; return 1; }
struct img { struct vt *v; u32 fmt, st, rows; void *mem; int lock; };    // as in vivo's class, size and address are only there while locked
static u32 f_fmt(struct buf *b) { return ((struct img *)b)->fmt; } static u32 f_st(struct buf *b, u32 i) { (void)i; struct img *m = (struct img *)b; return m->lock ? m->st : 0; } static u32 f_rows(struct buf *b, u32 i) { (void)i; struct img *m = (struct img *)b; return m->lock ? m->rows : 0; }
static void *f_addr(struct buf *b, u32 i) { (void)i; struct img *m = (struct img *)b; return m->lock ? m->mem : 0; } static int f_lock(struct buf *b, str *s, int i) { (void)s; (void)i; ((struct img *)b)->lock++; return 1; } static int f_un(struct buf *b, str *s, int i) { (void)s; (void)i; ((struct img *)b)->lock--; return 1; }
static struct vt V = {.format = f_fmt, .lock = f_lock, .unlock = f_un, .addr = f_addr, .stride = f_st, .rows = f_rows};
static struct img mk(u32 f, u32 st, u32 r) { struct img i = {&V, f, st, r, malloc((u64)st * r + 4096), 0}; memset(i.mem, 0xEE, (u64)st * r + 4096); return i; }
static void put(const char *n, struct img *i) { FILE *f = fopen(n, "wb"); fwrite(i->mem, 1, (u64)i->st * i->rows, f); fclose(f); for (int k = 0; k < 4096; k++) if (((u8 *)i->mem)[(u64)i->st * i->rows + k] != 0xEE) { puts("WRITTEN PAST THE END"); exit(1); } }
int main(int c, char **v) {
    (void)c; u16 *q = malloc(W * H * 2ull); FILE *f = fopen(v[1], "rb"); if (fread(q, 2, W * H, f) != W * H) return 1; fclose(f);
    struct img a = mk(0x25, 10240, H), full = mk(0x20, W * 2, H), half = mk(0x20, W, H / 2); u8 *p = a.mem;
    #define LOADF for (int y = 0; y < H; y++) pack(q + (u64)y * W, p + y * 10240ull, W)
    struct sp A = {(void *)&a, 0}, F = {(void *)&full, 0}, D = {(void *)&half, 0};
    LOADF; u16 *z = malloc(W * 2); for (int y = 0; y < H; y += 97) { unpack(p + y * 10240ull, z, W); if (memcmp(z, q + (u64)y * W, W * 2)) { puts("PACK WRONG"); return 1; } }
    u64 t = now_us(); copy(&A, &A); copy(&A, &D); u64 t1 = now_us(); done(0); u64 t2 = now_us(); printf("default resolution: sum %d us, sort for the JPG %d us, state %llx, vivo's copy %d\n", (int)(t1 - t), (int)(t2 - t1), state.b, plain); put(v[3], &half);
    struct img s1 = a; s1.mem = malloc(10240ull * H); memcpy(s1.mem, a.mem, 10240ull * H);
    LOADF; t = now_us(); copy(&A, &A); copy(&A, &F); copy(&A, &D); done(0); printf("High Resolution: %d us, state %llx\n", (int)(now_us() - t), state.b); put(v[2], &full);
    int bad = 0; for (int y = 0; y < H; y++) { unpack((u8 *)s1.mem + y * 10240ull, z, W); bad += memcmp(z, (u8 *)full.mem + y * W * 2ull, W * 2) != 0; bad += memcmp((u8 *)a.mem + y * 10240ull, (u8 *)s1.mem + y * 10240ull, 10200) != 0; for (int x = 10200; x < 10240; x++) if (((u8 *)a.mem)[y * 10240ull + x] != 0xEE) { bad++; break; } }
    bad += a.lock | full.lock | half.lock; printf("lines that differ between the two ways, or written past their end: %d\n", bad); return bad != 0;
}
