/* MoGrade 自编。仅使用公开 memlib 与 mm 的接口。 */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "mm.h"
#include "memlib.h"

#define REQUIRE(x) do { if (!(x)) return 1; } while(0)
static int valid(unsigned char *p, size_t n) {
    uintptr_t a = (uintptr_t)p;
    return p && !(a & 7) && a >= (uintptr_t)mem_heap_lo() &&
        a <= (uintptr_t)mem_heap_hi() && n - 1 <= (uintptr_t)mem_heap_hi() - a;
}

static int filled(unsigned char *p, size_t n, unsigned char v) {
    for (size_t i = 0; i < n; i++) if (p[i] != v) return 0;
    return 1;
}

static int exercise(int which) {
    unsigned char *p, *q, *r;
    size_t big = 512 * 1024;
    if (which == 1 || which == 8) {
        unsigned char *a[80] = {0};
        size_t sizes[80] = {0};
        for (int round = 0; round < (which == 1 ? 1 : 12); round++) {
            for (int i = 0; i < 80; i++) {
                if (!a[i]) {
                    size_t n = sizes[i] = 1 + (i * 111 + round * 43) % 1531;
                    a[i] = mm_malloc(n);
                    REQUIRE(valid(a[i], n));
                    memset(a[i], i + 1, n);
                }
            }
            for (int i = 0; i < 80; i++) {
                REQUIRE(filled(a[i], sizes[i], i + 1));
                if ((i+round)%3 == 0) {
                    mm_free(a[i]);
                    a[i] = NULL;
                }
            }
        }
    } else if (which == 2 || which == 6) {
        for (int i = 0; i < 64; i++) {
            p = mm_malloc(big);
            REQUIRE(valid(p, big));
            if (which == 2) mm_free(p);
            else REQUIRE(!mm_realloc(p, 0));
        }
    } else if (which == 3 || which == 4) {
        size_t n = (which == 3 ? 97 : 4097), m = (which == 3 ? 4097 : 97);
        p = mm_malloc(n);
        q = mm_malloc(120);
        REQUIRE(valid(p, n) && valid(q, 120));
        memset(p, 42, n);
        memset(q, 21, 120);
        r = mm_realloc(p, m);
        REQUIRE(valid(r, m) && filled(r, 97, 42));
        memset(r, 7, m);
        REQUIRE(filled(q, 120, 21));
    } else if (which == 5) {
        p = mm_realloc(NULL, 137);
        REQUIRE(valid(p, 137));
        memset(p, 27, 137);
        mm_free(p);
    } else if (which == 7) {
        /* Fill most of the 20 MiB simulated heap before requesting a larger block. */
        unsigned char *a[36];
        for (int i = 0; i < 36; i++) {
            a[i] = mm_malloc(big);
            REQUIRE(valid(a[i], big));
            memset(a[i], i, big);
        }
        for (int i = 8; i < 16; i++) mm_free(a[i]);
        p = mm_malloc(6 * big);
        REQUIRE(valid(p, 6 * big));
        memset(p, 69, 6 * big);
        for (int i = 0; i < 36; i++)
            if (i < 8 || i >= 16) REQUIRE(filled(a[i], big, i));
    } else return 2;
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    mem_init();
    REQUIRE(mm_init() == 0);
    int result = exercise(atoi(argv[1]));
    mem_deinit();
    if (result == 0) puts("OK");
    return result;
}
